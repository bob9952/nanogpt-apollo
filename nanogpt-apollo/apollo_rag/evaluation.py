"""Evaluate ranked evidence and answers using a local, source-anchored question set."""

import json
import re
from hashlib import sha256
from statistics import mean
from time import perf_counter, sleep

from .answers import answer_from_results, answer_system, select_passages
from .bundle import load_bundle
from .ollama import NUM_CTX
from .pack import DomainPackConfig, load_pack
from .retrieval import manual_heading_only, search


def load_cases(path):
    try:
        cases = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(cases, list) or not cases:
            raise ValueError
        identifiers = set()
        for case in cases:
            identifier = case["id"]
            if (
                not isinstance(identifier, str)
                or not re.fullmatch(r"[A-Z0-9-]+", identifier)
                or identifier in identifiers
                or not case["query"].strip()
                or not case["domain"].strip()
                or not case["review"].strip()
            ):
                raise ValueError
            identifiers.add(identifier)
            evidence = case.get("evidence", [])
            if not isinstance(evidence, list):
                raise ValueError
            alternatives = case.get("evidence_alternatives", [])
            if (
                not isinstance(alternatives, list)
                or alternatives
                and (len(alternatives) != len(evidence) or not all(isinstance(group, list) for group in alternatives))
            ):
                raise ValueError
            for path, start, end in [*evidence, *(span for group in alternatives for span in group)]:
                if (
                    not isinstance(path, str)
                    or not path
                    or type(start) is not int
                    or type(end) is not int
                    or not 1 <= start <= end
                ):
                    raise ValueError
            notes = case.get("evidence_notes")
            if notes is not None and (
                not isinstance(notes, list)
                or not evidence
                or len(notes) != len(evidence)
                or not all(isinstance(note, str) and note.strip() for note in notes)
            ):
                raise ValueError
            focus = case.get("focus", [])
            if (
                not isinstance(focus, list)
                or len(focus) > 3
                or not all(isinstance(query, str) and query.strip() for query in focus)
            ):
                raise ValueError
            reference = case.get("reference_answer")
            if reference is not None and (not isinstance(reference, str) or not reference.strip()):
                raise ValueError
    except (AttributeError, KeyError, OSError, TypeError, UnicodeError, ValueError):
        raise ValueError("Invalid benchmark cases file; use the checked-in Serbian cases as the template") from None
    return cases


def overlap(span, passage):
    path, first, last = span
    if passage["path"] != path:
        return 0
    return max(0, min(last, passage["line_end"]) - max(first, passage["line_start"]) + 1)


def matching_spans(spans, passages, alternatives=()):
    groups = alternatives or [[] for _ in spans]
    return [
        span
        for span, equivalent in zip(spans, groups, strict=True)
        if any(overlap(candidate, passage) for candidate in (span, *equivalent) for passage in passages)
    ]


def gold_passages(spans, chunks, notes=None):
    """Select corpus passages or use reviewed notes for the same source lines."""
    ranked = []
    seen = set()
    for index, span in enumerate(spans):
        candidates = [chunk for chunk in chunks if overlap(span, chunk) and not manual_heading_only(chunk)]
        if not candidates:
            continue
        winner = min(candidates, key=lambda chunk: (-overlap(span, chunk), chunk["token_count"], chunk["id"]))
        if notes is not None:
            note = notes[index]
            first, last = span[1:]
            if overlap(span, winner) != last - first + 1:
                continue
            winner = {
                **winner,
                "id": sha256(json.dumps([winner["id"], span, note]).encode("utf-8")).hexdigest(),
                "original_id": winner["id"],
                "line_start": first,
                "line_end": last,
                "text": note,
            }
        if winner["id"] not in seen:
            ranked.append(winner)
            seen.add(winner["id"])
    return ranked


def passage_record(passage):
    keys = (
        "id",
        "path",
        "line_start",
        "line_end",
        "page_start",
        "page_end",
        "section",
        "score",
        "vector_score",
        "citation",
        "text",
        "original_id",
        "search_focus",
        "excerpt",
        "support_rule",
        "scope",
    )
    return {key: passage[key] for key in keys if key in passage}


def evaluate(
    cases,
    corpus,
    collection,
    ollama,
    *,
    ranker="routed",
    kind="both",
    top_k=10,
    context_k=3,
    answers=False,
    gold_context=False,
    chroma_host="127.0.0.1",
    chroma_port=8000,
    progress=None,
    gold_notes=False,
    chat=None,
    delay=0.0,
    pack: DomainPackConfig | None = None,
):
    if not cases:
        raise ValueError("No benchmark cases selected")
    if delay < 0:
        raise ValueError("--delay must be >= 0 seconds")
    if not 1 <= context_k <= top_k <= 100:
        raise ValueError("Require 1 <= --context-k <= --top-k <= 100")
    cfg = pack or load_pack()
    routed = ranker == "routed"
    if routed and gold_context:
        raise ValueError("Use the hybrid ranker for fixed-evidence controls")
    if gold_context and (not answers or any(not case.get("evidence") for case in cases)):
        raise ValueError("--gold-context requires --answers and cases with reviewed evidence; choose --case IDs")
    if gold_notes and (not gold_context or any(not case.get("evidence_notes") for case in cases)):
        raise ValueError("--gold-notes requires --gold-context and reviewed notes for each selected case")
    manifest, chunks = load_bundle(corpus)
    chunks = [chunk for chunk in chunks if (kind == "both" or chunk["kind"] == kind) and not manual_heading_only(chunk)]
    paths = {chunk["path"] for chunk in chunks}
    controls = {}
    if gold_context:
        for case in cases:
            spans = case["evidence"]
            notes = case["evidence_notes"] if gold_notes else None
            controls[case["id"]] = gold_passages(spans, chunks, notes)
            if len(matching_spans(spans, controls[case["id"]])) != len(spans):
                raise ValueError(f"Case {case['id']} lacks its reviewed evidence in this corpus")

    generator = chat or ollama
    local_chat = chat is None
    models = ollama.models() if (answers and local_chat) else {}
    if answers and local_chat and ollama.chat_model not in models:
        raise ValueError("Chat model is missing or remote; choose a tag from ollama list")
    records = []
    ragchecker_rows = []
    last_answer_started = None
    embedding_digest = None
    for number, case in enumerate(cases, 1):
        if progress is not None:
            progress(number, len(cases), case["id"])
        started = perf_counter()
        query = case["query"]
        result = search(
            corpus,
            collection,
            query,
            ollama,
            kind=kind,
            ranker=ranker,
            top_k=top_k,
            chroma_host=chroma_host,
            chroma_port=chroma_port,
            pack=cfg,
        )
        if result["corpus_fingerprint"] != manifest["corpus_fingerprint"]:
            raise ValueError("Corpus changed during evaluation; rerun against a stable bundle")
        if records and result["embedding_digest"] != embedding_digest:
            raise ValueError("Embedding model changed during evaluation; rerun against a stable digest")
        embedding_digest = result["embedding_digest"]
        ranked = result["results"]
        evidence = case.get("evidence", [])
        alternatives = case.get("evidence_alternatives", [])
        covered = matching_spans(evidence, chunks, alternatives)
        groups = alternatives or [[] for _ in evidence]
        missing = sorted(
            {
                span[0]
                for span, equivalent in zip(evidence, groups, strict=True)
                if not any(candidate[0] in paths for candidate in (span, *equivalent))
            }
        )
        best = controls.get(case["id"], ranked[:context_k])
        answer = None
        context = []
        topics = result.get("search_focuses", ())
        if answers and (best or routed):
            if delay > 0 and last_answer_started is not None:
                remaining = delay - (perf_counter() - last_answer_started)
                if remaining > 0:
                    sleep(remaining)
            last_answer_started = perf_counter()
            answer = answer_from_results(
                query,
                best,
                generator,
                retrieval_seconds=result["elapsed_seconds"],
                started=started,
                search_focuses=topics,
                routed=routed,
                pack=cfg,
            )
            context = answer.pop("sources")
        elif best:
            context = select_passages(
                query,
                best,
                num_predict=generator.num_predict,
                num_ctx=getattr(generator, "num_ctx", NUM_CTX),
                topics=topics if routed else (),
                pack=cfg,
            )
        elif answers:
            answer = {"complete": False, "error": "No passages found", "text": ""}
        found = matching_spans(evidence, ranked, alternatives)
        used = matching_spans(evidence, context, alternatives)
        context_topics = {topic for passage in context for topic in passage.get("search_focus", ())}
        records.append(
            {
                "id": case["id"],
                "query": query,
                "domain": case["domain"],
                "review": case["review"],
                "reference_answer": case.get("reference_answer"),
                "expected_evidence": evidence,
                "missing_documents": missing,
                **({"evidence_alternatives": alternatives} if alternatives else {}),
                "indexed_evidence_spans": len(covered),
                "matched_first_5_spans": len(matching_spans(evidence, ranked[:5], alternatives)),
                "matched_ranked_spans": len(found),
                "matched_context_spans": len(used),
                "retrieval_seconds": result["elapsed_seconds"],
                "search_focuses": topics,
                **({"uncovered_topics": [topic for topic in topics if topic not in context_topics]} if routed else {}),
                "ranked": [passage_record(passage) for passage in ranked],
                "context": [passage_record(passage) for passage in context],
                "answer": answer,
            }
        )
        if (
            answer
            and answer["complete"]
            and answer.get("done_reason") != "length"
            and case.get("reference_answer")
            and (not evidence or len(covered) == len(evidence))
        ):
            ragchecker_rows.append(
                {
                    "query_id": case["id"],
                    "query": query,
                    "gt_answer": case["reference_answer"],
                    "response": answer["text"],
                    "retrieved_context": [{"doc_id": passage["id"], "text": passage["text"]} for passage in context],
                }
            )

    annotated = [r for r in records if r["expected_evidence"]]
    some_indexed = [r for r in annotated if r["indexed_evidence_spans"]]
    fully_indexed = [r for r in annotated if r["indexed_evidence_spans"] == len(r["expected_evidence"])]
    if answers and local_chat and ollama.models().get(ollama.chat_model) != models[ollama.chat_model]:
        raise ValueError("Chat model changed during evaluation; rerun against a stable digest")
    return {
        "collection": collection,
        "corpus_fingerprint": manifest["corpus_fingerprint"],
        "embedding_model": ollama.embed_model,
        "embedding_digest": embedding_digest,
        "embedding_dimension": ollama.dimension,
        "embedding_prefix": ollama.embed_prefix,
        "ranker": ranker,
        "top_k": top_k,
        "context_k": context_k,
        "kind": kind,
        "pack": cfg.domain_id,
        "gold_context": gold_context,
        "num_predict": generator.num_predict,
        "gold_notes": gold_notes,
        "case_set_sha256": sha256(json.dumps(cases, sort_keys=True).encode("utf-8")).hexdigest(),
        "answer_system_sha256": sha256(answer_system(routed, cfg).encode("utf-8")).hexdigest(),
        "chat_model": generator.chat_model if answers else None,
        "chat_digest": models.get(ollama.chat_model) if local_chat else "remote-openai-compatible",
        "summary": {
            "cases": len(records),
            "annotated_cases": len(annotated),
            "fully_indexed_annotated_cases": len(fully_indexed),
            "annotated_cases_with_hit_in_first_5": sum(r["matched_first_5_spans"] > 0 for r in annotated),
            "mean_ranked_span_recall": (
                mean(r["matched_ranked_spans"] / len(r["expected_evidence"]) for r in annotated) if annotated else None
            ),
            "mean_ranked_recall_for_indexed_spans": (
                mean(r["matched_ranked_spans"] / r["indexed_evidence_spans"] for r in some_indexed)
                if some_indexed
                else None
            ),
            "all_anchors_ranked_for_fully_indexed_cases": sum(
                r["matched_ranked_spans"] == len(r["expected_evidence"]) for r in fully_indexed
            ),
            "all_anchors_in_context_for_fully_indexed_cases": sum(
                r["matched_context_spans"] == len(r["expected_evidence"]) for r in fully_indexed
            ),
            "answer_errors": sum(bool(r["answer"] and r["answer"]["error"]) for r in records),
            "mean_retrieval_seconds": mean(r["retrieval_seconds"] for r in records),
        },
        "cases": records,
        "ragchecker": {"results": ragchecker_rows},
    }
