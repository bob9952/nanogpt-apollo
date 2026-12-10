"""Score generated answers in an evaluation JSON report using an LLM judge (temperature=0).

Follows the deterministic reference-answer judging pattern (score 0-100 + verdict + brief reason),
paced with --delay so it stays safely under free-tier RPM limits (e.g. 15 RPM -> --delay 4.5).

Usage (inside Docker or local venv with APOLLO_CHAT_URL + GEMINI_API_KEY set):
    python3 scripts/judge_rag_eval.py data/evaluation/v8-sw3-gemini-35.json --delay 4.5
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from statistics import mean
from time import perf_counter, sleep

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apollo_rag.remote import OpenAIChat  # noqa: E402

JUDGE_SYSTEM = (
    "You are a strict ERP support evaluator. Score the assistant's Serbian answer against the "
    "reference answer and review rubric on a 0 to 100 integer scale:\n"
    "- 80-100 (pass): covers the core form/procedure/checks from the reference without inventing facts.\n"
    "- 40-79 (partial): partially correct or misses a key symptom/check, but no harmful fabrication.\n"
    "- 0-39 (fail): wrong form/procedure, hallucinated facts, or completely misses the question.\n"
    "Respond with ONLY a single JSON object: "
    '{"score": <int 0-100>, "verdict": "pass"|"partial"|"fail", "reason": "<one short sentence>"}'
)

JSON_OBJECT = re.compile(r"\{[^{}]*\}", re.DOTALL)


def parse_judge_json(raw):
    text = raw.strip()
    match = JSON_OBJECT.search(text)
    if not match:
        raise ValueError(f"Judge did not return JSON: {text[:120]!r}")
    data = json.loads(match.group(0))
    score = int(data["score"])
    if not 0 <= score <= 100:
        raise ValueError(f"Judge score out of range: {score}")
    verdict = str(data.get("verdict") or ("pass" if score >= 80 else "partial" if score >= 40 else "fail")).lower()
    if verdict not in {"pass", "partial", "fail"}:
        verdict = "pass" if score >= 80 else "partial" if score >= 40 else "fail"
    return {"score": score, "verdict": verdict, "reason": str(data.get("reason") or "").strip()}


def judge_prompt(case):
    parts = [
        f"Question:\n{case['query']}",
        f"Reference answer:\n{case['reference_answer']}",
    ]
    if case.get("review"):
        parts.append(f"Review rubric:\n{case['review']}")
    parts.append(f"Assistant answer:\n{case['answer']['text']}")
    return "\n\n".join(parts)


def score_report(report, chat, *, delay=4.5, case_ids=(), progress=None):
    wanted = set(case_ids)
    targets = [
        case
        for case in report.get("cases", [])
        if (not wanted or case["id"] in wanted)
        and case.get("reference_answer")
        and case.get("answer")
        and case["answer"].get("text")
    ]
    scored = []
    last_started = None
    for idx, case in enumerate(targets, 1):
        if progress:
            progress(idx, len(targets), case["id"])
        if delay > 0 and last_started is not None:
            remaining = delay - (perf_counter() - last_started)
            if remaining > 0:
                sleep(remaining)
        last_started = perf_counter()
        chunks = [rec["response"] for rec in chat.generate(judge_prompt(case), JUDGE_SYSTEM) if rec.get("response")]
        try:
            verdict = parse_judge_json("".join(chunks))
        except (ValueError, KeyError, TypeError) as error:
            verdict = {"score": 0, "verdict": "fail", "reason": f"parse error: {error}"}
        scored.append({"id": case["id"], **verdict})
    summary = {
        "judge_model": chat.chat_model,
        "scored_cases": len(scored),
        "mean_score": round(mean(item["score"] for item in scored), 1) if scored else None,
        "pass": sum(item["verdict"] == "pass" for item in scored),
        "partial": sum(item["verdict"] == "partial" for item in scored),
        "fail": sum(item["verdict"] == "fail" for item in scored),
    }
    return {"summary": summary, "cases": scored}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Score an apollo_rag evaluation JSON report with an LLM judge")
    parser.add_argument("report", type=Path, help="evaluation JSON produced by apollo_rag evaluate --answers")
    parser.add_argument("--chat-url", default=os.environ.get("APOLLO_CHAT_URL", ""))
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--delay", type=float, default=4.5, help="seconds between judge calls (default 4.5 for 15 RPM)")
    parser.add_argument("--case", dest="case_ids", action="append", default=[], help="score only selected case IDs")
    parser.add_argument("--output", type=Path, help="optional path to save full judge JSON")
    args = parser.parse_args(argv)
    if not args.chat_url.strip():
        print("Set --chat-url or APOLLO_CHAT_URL", file=sys.stderr)
        return 2
    api_key = os.environ.get("APOLLO_CHAT_API_KEY") or os.environ.get("GEMINI_API_KEY") or ""
    report = json.loads(args.report.read_text(encoding="utf-8"))
    with OpenAIChat(
        args.chat_url.strip(), chat_model=args.model, api_key=api_key, num_ctx=8192, num_predict=512
    ) as chat:
        result = score_report(
            report,
            chat,
            delay=args.delay,
            case_ids=args.case_ids,
            progress=lambda i, n, cid: print(f"Judging {i}/{n} {cid}", file=sys.stderr, flush=True),
        )
    s = result["summary"]
    print(
        f"\nJudge: {s['judge_model']} | Scored: {s['scored_cases']} | Mean: {s['mean_score']}/100 "
        f"| pass={s['pass']} partial={s['partial']} fail={s['fail']}"
    )
    for item in sorted(result["cases"], key=lambda r: r["score"]):
        print(f"  {item['score']:3d} [{item['verdict']:7s}] {item['id']:14s} {item['reason']}")
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nSaved {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
