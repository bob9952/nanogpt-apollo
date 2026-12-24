import argparse
import json
import os
import sys
from pathlib import Path

from .answers import ask, print_answer_details
from .chroma import chroma_errors, connect
from .evaluation import evaluate, load_cases
from .graph import ThreadMemoryStore, ask_graph
from .index import build_index
from .ollama import (
    CHAT_MODEL,
    DEFAULT_URL,
    DIMENSION,
    EMBED_MODEL,
    EMBED_PREFIX,
    EMBED_PREFIXES,
    NUM_CTX,
    NUM_PREDICT,
    Ollama,
)
from .pack import load_pack
from .prepare import prepare
from .ranking import RANKERS
from .remote import OpenAIChat, OpenAIEmbedder
from .retrieval import search
from .tokenizer import DEFAULT_CACHE
from .web import serve


def _build_parser():
    parser = argparse.ArgumentParser(description="Private, traceable Apollo ERP retrieval")
    commands = parser.add_subparsers(dest="command", required=True)

    prep = commands.add_parser("prepare", help="build traceable passages; no indexing or model training")
    prep.add_argument(
        "--manual", dest="manuals", action="append", type=Path, default=[], help="UTF-8 manual; repeat for each file"
    )
    prep.add_argument("--source-root", type=Path, help="read-only local source checkout")
    prep.add_argument("--output", type=Path, required=True, help="new directory outside the source checkout")
    prep.add_argument("--tokenizer-cache", type=Path, default=DEFAULT_CACHE)
    prep.add_argument("--max-file-bytes", type=int, default=1024 * 1024)
    prep.add_argument("--max-tokens", type=int, default=384)
    prep.add_argument("--overlap-tokens", type=int, default=64)

    for name, help_text in (
        ("doctor", "check Chroma heartbeat and required Ollama models; never download"),
        ("index", "embed a verified corpus into a resumable Chroma collection"),
        ("search", "show ranked passages and references; no generation"),
        ("ask", "retrieve evidence and stream a cited Serbian Latin answer"),
        ("serve", "run the lightweight HTTP web UI and feedback API"),
        ("evaluate", "measure retrieval and optionally generate answers on local benchmark cases"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--ollama-url", default=os.environ.get("OLLAMA_URL", DEFAULT_URL))
        command.add_argument("--chroma-host", default=os.environ.get("CHROMA_HOST", "127.0.0.1"))
        command.add_argument("--chroma-port", type=int, default=os.environ.get("CHROMA_PORT", "8000"))
        command.add_argument(
            "--embed-url",
            default=os.environ.get("APOLLO_EMBED_URL", ""),
            help="optional OpenAI-compatible embeddings base URL (e.g. Gemini API); uses local Ollama when omitted",
        )
        command.add_argument(
            "--embed-model",
            default=os.environ.get("APOLLO_EMBED_MODEL", EMBED_MODEL),
            help="embedding model name (Ollama tag or remote model)",
        )
        command.add_argument(
            "--embed-dim",
            type=int,
            default=os.environ.get("APOLLO_EMBED_DIM", str(DIMENSION)),
            help=f"embedding vector dimension (default {DIMENSION})",
        )
        command.add_argument(
            "--embed-prefix",
            choices=EMBED_PREFIXES,
            default=os.environ.get("APOLLO_EMBED_PREFIX", EMBED_PREFIX),
            help="embedding prefix scheme: e5 ('passage: '/'query: ') or none (e.g. bge-m3, gemini)",
        )
        if name in {"doctor", "ask", "serve", "evaluate"}:
            command.add_argument(
                "--model",
                default=os.environ.get("APOLLO_CHAT_MODEL", CHAT_MODEL),
                help="chat model name (Ollama tag or remote OpenAI-compatible model)",
            )
        if name in {"ask", "serve", "evaluate"}:
            command.add_argument(
                "--chat-url",
                default=os.environ.get("APOLLO_CHAT_URL", ""),
                help="optional OpenAI-compatible chat base URL (e.g. Gemini API or Modal vLLM)",
            )
            command.add_argument(
                "--fast-model",
                default=os.environ.get("APOLLO_FAST_MODEL", ""),
                help="optional cheaper/faster helper chat model for follow-up condensing and query rewrite",
            )
            command.add_argument(
                "--num-ctx",
                type=int,
                default=os.environ.get("APOLLO_NUM_CTX", str(NUM_CTX)),
                help=f"context window budget (default {NUM_CTX})",
            )
            command.add_argument(
                "--num-predict", type=int, default=NUM_PREDICT, help=f"max generated tokens (default {NUM_PREDICT})"
            )
        if name in {"ask", "serve"}:
            command.add_argument(
                "--engine",
                choices=("single", "langgraph"),
                default=os.environ.get("APOLLO_ENGINE", "single"),
                help="orchestration engine: 'single' (classic single-pass) or 'langgraph' (stateful + 1-retry + memory)",
            )
        if name == "doctor":
            continue
        command.add_argument("--corpus", type=Path, required=True)
        command.add_argument(
            "--collection", required=True, help="Chroma collection name; use a new name for changed corpus/model/scope"
        )
        command.add_argument("--kind", choices=("manual", "source", "both"), default="both")
        if name == "index":
            command.add_argument("--batch-size", type=int, default=16)
            continue
        command.add_argument(
            "--pack",
            default=os.environ.get("APOLLO_PACK") or None,
            help="domain pack YAML path (default: packs/apollo/pack.yaml; pass 'none' for empty generic pack)",
        )
        command.add_argument("--ranker", choices=RANKERS, default="routed")
        command.add_argument("--top-k", type=int, default=10 if name == "evaluate" else (5 if name == "serve" else 3))
        if name == "serve":
            command.add_argument("--host", default=os.environ.get("APOLLO_WEB_HOST", "127.0.0.1"))
            command.add_argument("--port", type=int, default=int(os.environ.get("APOLLO_WEB_PORT", "8787")))
            command.add_argument(
                "--feedback-log",
                type=Path,
                default=Path(os.environ.get("APOLLO_FEEDBACK_LOG", "data/private/feedback.jsonl")),
            )
            command.add_argument(
                "--lookup-db",
                type=Path,
                default=Path(os.environ["APOLLO_LOOKUP_DB"]) if os.environ.get("APOLLO_LOOKUP_DB") else None,
                help="optional path to sw3_lookup.sqlite for exact form/menu/SQL lookup in Web UI",
            )
            command.add_argument(
                "--threads-db",
                type=Path,
                default=Path(os.environ["APOLLO_THREADS_DB"]) if os.environ.get("APOLLO_THREADS_DB") else None,
                help="optional SQLite path for LangGraph multi-turn conversation memory",
            )
        elif name == "evaluate":
            command.add_argument("--cases", type=Path, required=True)
            command.add_argument(
                "--case", dest="case_ids", action="append", default=[], help="case ID; repeat to select more"
            )
            command.add_argument("--domain", help="filter by the benchmark case domain")
            command.add_argument("--context-k", type=int, default=3)
            command.add_argument("--answers", action="store_true", help="generate answers as well as search")
            command.add_argument(
                "--gold-context", action="store_true", help="generate using reviewed evidence directly"
            )
            command.add_argument(
                "--gold-notes", action="store_true", help="use reviewed source notes instead of whole passages"
            )
            command.add_argument(
                "--delay",
                type=float,
                default=0.0,
                help="minimum seconds between answer generation calls (e.g. 4.5 for 15 RPM)",
            )
        else:
            if name == "ask":
                command.add_argument(
                    "--lookup-db",
                    type=Path,
                    default=Path(os.environ["APOLLO_LOOKUP_DB"]) if os.environ.get("APOLLO_LOOKUP_DB") else None,
                    help="optional path to sw3_lookup.sqlite for exact form/menu/SQL lookup",
                )
                command.add_argument("--ver", default=None, help="optional company/menu version filter (e.g. TEKO)")
                command.add_argument("--thread-id", default=None, help="optional conversation thread ID for follow-ups")
                command.add_argument(
                    "--threads-db",
                    type=Path,
                    default=Path(os.environ["APOLLO_THREADS_DB"]) if os.environ.get("APOLLO_THREADS_DB") else None,
                    help="optional SQLite path for LangGraph multi-turn memory",
                )
            command.add_argument("query")
            command.add_argument(
                "--subquery",
                dest="subqueries",
                action="append",
                default=[],
                help="focused search to fuse with the main query; requires hybrid",
            )
    return parser


def _make_clients(args):
    endpoint = args.pop("ollama_url")
    embed_url = args.pop("embed_url", "").strip()
    chat_url = args.pop("chat_url", "").strip()
    fast_model = args.pop("fast_model", "").strip()
    chat_model = args.pop("model", CHAT_MODEL)
    embed_model = args.pop("embed_model", EMBED_MODEL)
    dimension = args.pop("embed_dim", DIMENSION)
    embed_prefix = args.pop("embed_prefix", EMBED_PREFIX)
    num_ctx = args.pop("num_ctx", NUM_CTX)
    num_predict = args.pop("num_predict", NUM_PREDICT)
    api_key = os.environ.get("APOLLO_CHAT_API_KEY") or os.environ.get("GEMINI_API_KEY") or ""
    embed_api_key = os.environ.get("APOLLO_EMBED_API_KEY") or api_key

    ollama = Ollama(
        endpoint,
        chat_model=chat_model,
        embed_model=embed_model,
        dimension=dimension,
        embed_prefix=embed_prefix,
        num_ctx=num_ctx,
        num_predict=num_predict,
    )
    embedder = (
        OpenAIEmbedder(
            embed_url,
            embed_model=embed_model,
            dimension=dimension,
            embed_prefix=embed_prefix,
            api_key=embed_api_key,
        )
        if embed_url
        else ollama
    )
    chat_client = (
        OpenAIChat(chat_url, chat_model=chat_model, api_key=api_key, num_ctx=num_ctx, num_predict=num_predict)
        if chat_url
        else None
    )
    fast_chat_client = (
        OpenAIChat(chat_url, chat_model=fast_model, api_key=api_key, num_ctx=num_ctx, num_predict=min(256, num_predict))
        if (chat_url and fast_model and fast_model != chat_model)
        else None
    )
    return ollama, embedder, chat_client, fast_chat_client, chat_model


def main(argv=None):
    args = vars(_build_parser().parse_args(argv))
    operation = args.pop("command")
    try:
        if operation == "prepare":
            manifest = prepare(**args)
            print(f"Prepared {manifest['document_count']} documents, {manifest['chunk_count']} chunks.")
            print(f"Corpus fingerprint: {manifest['corpus_fingerprint']}")
            return 0

        pack_arg = args.pop("pack", None)
        pack = load_pack(pack_arg) if operation in {"search", "ask", "serve", "evaluate"} else None
        ollama, embedder, chat_client, fast_chat_client, chat_model = _make_clients(args)
        try:
            if operation == "doctor":
                with chroma_errors():
                    heartbeat = connect(args["chroma_host"], args["chroma_port"]).heartbeat()
                print(f"Chroma heartbeat: {heartbeat}.")
                status = ollama.doctor()
                print(f"Ollama {status['version']} is ready.")
                for name, digest in status["models"].items():
                    print(f"{name}: {digest}")
            elif operation == "index":

                def progress(done, total):
                    print(f"Indexed or reused {done}/{total} chunks.", file=sys.stderr, flush=True)

                status = build_index(ollama=embedder, progress=progress, **args)
                print(
                    f"Indexed {status['chunk_count']} {status['kind']} chunks; "
                    f"{status['reused']} reused; {status['embedding_requests']} embedding requests."
                )
                print(f"Corpus fingerprint: {status['corpus_fingerprint']}")
            elif operation == "evaluate":
                cases = load_cases(args.pop("cases"))
                case_ids = set(args.pop("case_ids"))
                domain = args.pop("domain")
                if not case_ids <= {case["id"] for case in cases}:
                    raise ValueError("Unknown benchmark case ID; see the cases file")
                cases = [
                    case
                    for case in cases
                    if (not case_ids or case["id"] in case_ids) and (domain is None or case["domain"] == domain)
                ]
                if not cases:
                    raise ValueError("No benchmark cases match those filters")

                def progress(number, total, case_id):
                    print(f"Evaluating {number}/{total} {case_id}", file=sys.stderr, flush=True)

                report = evaluate(cases, ollama=embedder, chat=chat_client, progress=progress, pack=pack, **args)
                print(json.dumps(report, ensure_ascii=False, indent=2))
            elif operation == "serve":
                if chat_client is None and chat_model not in ollama.models():
                    raise ValueError(
                        "Chat model is missing or remote; use a local tag from ollama list or set --chat-url"
                    )
                host = args.pop("host")
                port = args.pop("port")
                threads_db = args.pop("threads_db", None)
                engine = args.get("engine", "single")
                mem_store = None
                if engine == "langgraph":
                    default_tdb = threads_db or Path(args["feedback_log"]).with_name("threads.sqlite")
                    mem_store = ThreadMemoryStore(default_tdb)
                serve(
                    host,
                    port,
                    {
                        **args,
                        "ollama": embedder,
                        "chat": chat_client,
                        "fast_chat": fast_chat_client,
                        "memory_store": mem_store,
                        "pack": pack,
                    },
                )
            elif operation == "ask":
                if chat_client is None and chat_model not in ollama.models():
                    raise ValueError(
                        "Chat model is missing or remote; use a local tag from ollama list or set --chat-url"
                    )
                engine = args.pop("engine", "single")
                thread_id = args.pop("thread_id", None)
                threads_db = args.pop("threads_db", None)
                if engine == "langgraph":
                    mem_store = ThreadMemoryStore(threads_db) if (thread_id or threads_db) else None
                    status = ask_graph(
                        ollama=embedder,
                        chat=chat_client,
                        fast_chat=fast_chat_client,
                        pack=pack,
                        thread_id=thread_id,
                        memory_store=mem_store,
                        on_text=lambda text: print(text, end="", flush=True),
                        **args,
                    )
                else:
                    status = ask(
                        ollama=embedder,
                        chat=chat_client,
                        pack=pack,
                        on_text=lambda text: print(text, end="", flush=True),
                        **args,
                    )
                print_answer_details(status)
                if status["error"]:
                    raise RuntimeError(status["error"])
            else:
                status = search(ollama=embedder, pack=pack, **args)
                for number, result in enumerate(status["results"], 1):
                    pages = f"pages {result['page_start']}-{result['page_end']} " if result["kind"] == "manual" else ""
                    cosine = f"{result['vector_score']:.6f}" if result["vector_score"] is not None else "n/a"
                    print(
                        f"[{number}] {result['kind']} {result['path']}:{result['line_start']}-{result['line_end']} "
                        f"{pages}score={result['score']:.6f} cosine={cosine} id={result['id']}"
                    )
                    if result.get("scope"):
                        print("    " + " | ".join(filter(None, (result.get("section"), result["scope"]))))
                    print(result["text"])
                    print()
                if status.get("uncovered_topics"):
                    print("Teme bez ciljanog dokaza: " + " | ".join(status["uncovered_topics"]))
                print(f"Retrieved {len(status['results'])} passages in {status['elapsed_seconds']:.3f}s.")
        finally:
            ollama.client.close()
            if embedder is not ollama:
                embedder.client.close()
            if chat_client is not None:
                chat_client.client.close()
            if fast_chat_client is not None:
                fast_chat_client.client.close()
    except (OSError, ValueError, RuntimeError):
        error = sys.exc_info()[1]
        if isinstance(error, ValueError | RuntimeError):
            print(f"{operation} failed: {error}", file=sys.stderr)
        else:
            print(f"{operation} failed: a local file operation failed; check input/output permissions", file=sys.stderr)
        return 1
    return 0
