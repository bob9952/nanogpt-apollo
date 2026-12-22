# Apollo RAG — Architecture Walkthrough

This document explains every file in `apollo_rag/` in plain language so you can trace any query from start to finish and compare it directly with standard LangChain / LangGraph RAG tutorials.

## 1. The 6 RAG Boxes (apollo_rag vs. LangChain / LangGraph)

Every RAG system is just 6 small stages. Here is how `apollo_rag` maps 1-to-1 to the LangChain / LangGraph mental model:

| Stage | LangChain / LangGraph name | File(s) in `apollo_rag/` | What goes in → What comes out |
|---|---|---|---|
| **1. Load & Clean** | `DocumentLoader` | `inputs.py`, `prepare.py`, `provenance.py` | Raw `.txt`/`.md`/`.sql` files → cleaned lines with SHA-256 hashes & secret filtering |
| **2. Split** | `TextSplitter` | `chunks.py`, `tokenizer.py`, `bundle.py` | Cleaned lines → token-bounded chunks (`chunks.jsonl` + `manifest.json`) |
| **3. Embed** | `Embeddings` | `ollama.py` (`Ollama`), `remote.py` (`OpenAIEmbedder`) | Chunk/query text → normalized vectors (`bge-m3` 1024-d or Gemini Embedding) |
| **4. Vector Store** | `VectorStore` | `chroma.py`, `index.py` | `chunks.jsonl` + vectors → persistent ChromaDB collection on `:8000` |
| **5. Retrieve & Rerank** | `EnsembleRetriever` + `Reranker` | `retrieval.py`, `ranking.py`, `rerank.py`, `text.py` | User question → top-5 `[P1]`–`[P5]` chunks (Dense + BM25 RRF + Stage-2 rubric + dedup) |
| **6. Prompt & Generate** | `ChatModel` + `Chain` / `Graph` | `answers.py`, `remote.py` (`OpenAIChat`), `ollama.py` | Top-5 chunks + system prompt → cited Serbian answer (`gemini-3.5-flash-lite` or local Ollama) |

Plus **3 supporting layers** that keep the core clean and usable:

| Layer | File(s) | Purpose |
|---|---|---|
| **Domain Pack (Config)** | `pack.py`, `packs/apollo/pack.yaml` | All Apollo-specific rules (prompts, Serbian/English aliases, stopwords, form-code regexes, manual scopes, niche-domain penalties). Core code stays generic; swap the YAML pack to change domain. |
| **Exact DB Lookup** | `lookup.py`, `scripts/build_sw3_pilot.py` | Offline SQLite store (`sw3_lookup.sqlite`) for exact menu paths, `SLC001` fields, and PL/pgSQL functions without stuffing 300k raw SQL chunks into Chroma. |
| **Interfaces & Eval** | `cli.py`, `web.py`, `static/*`, `evaluation.py`, `scripts/judge_rag_eval.py` | CLI commands (`prepare`, `index`, `search`, `ask`, `serve`, `evaluate`), Web UI on `127.0.0.1:8787` with 👍/👎 feedback logging, and automated 35-case evaluation + LLM judge. |

---

## 2. End-to-End Data Flow

```text
OFFLINE (runs when manuals, G5 module docs, or support cards change)
  manuals (.txt) + docs/g5-modules/*.md + knowledge/support-cards/*.md + SW3 compact cards
        │
        ▼  prepare.py (inputs.py -> chunks.py -> tokenizer.py)
  data/private/corpus-vN/   [chunks.jsonl + manifest.json]
        │
        ▼  index.py (ollama.py bge-m3 -> chroma.py)
  ChromaDB collection (127.0.0.1:8000)

ONLINE (runs per user question in CLI or Web UI)
  User question (or pasted customer email)
        │
        ├─► if long/multi-line email: answers.py rewrite_query() distills 1 crisp search query
        ▼
  retrieval.py (ranker="routed", reads packs/apollo/pack.yaml)
    1. Split into up to 3 sub-topics (query_topics)
    2. Dense search in Chroma (bge-m3) + BM25 lexical search (ranking.py)
    3. Reciprocal Rank Fusion + exact form-code boost (with wx_ -> G4 canonicalization)
    4. Stage-2 CPU rubric (rerank.py: section bonus, niche-domain & source-without-code penalties)
    5. Deduplicate near-identical manual paragraphs -> top-5 passages [P1]..[P5]
        │
        ▼
  answers.py (select_passages fits num_ctx -> remote.py OpenAIChat gemini-3.5-flash-lite)
        │
        ▼
  Cited Serbian answer + expandable [P1]..[P5] sources + 👍/👎 saved to data/private/feedback.jsonl
```

---

## 3. How Apollo G4 Forms Map to G5 PostgreSQL Schemas

Oracle Forms Builder 10 forms (e.g. `LIT001M001`) were migrated to Apollo G5 Webix as **PostgreSQL schemas** (1 schema = 1 Oracle package, 1 `.sql` file = 1 function):

- **`p_wx_<form>pf1`** — **Master / form-level package.** Contains `when_new_form_instance()` which initializes the form when opened:
  1. Checks user/form permissions (`fs_lib2.user_limit_2` → `CSS023` read-only mode disables `insert`/`update`/`delete`).
  2. Sets default filters (`set_default_where`), initial field values (`set_value`), block/item properties (`set_block_property`, `set_item_attrib`), registers triggers (`set_trigger_row_changed`, `set_trigger_on_check_delete`), and runs initial `execute_query()`.
- **`p_wx_<form>p1`, `p2`, `p3`, ...** — **Block-level packages.** Each block has standard CRUD (`load_data`, `insert_data`, `update_data`, `delete_data`) plus event handlers (`post_change`, `<field>_post_change`, `<field>_when_validate_item`, `row_changed`, `button_<name>`).
- **`wx_lib3.json_slc001`** — Loads UI component metadata (`SLC001`: labels, hints, LOVs, visibility) by walking the `scm004` version chain (`POSTACG → TEKO → FIX1 → FIX → BASE`) across code fallback steps.
- **`slc002` + `slc011`** — Menu items (`frm` stores unprefixed G4 codes like `CDC006M004`, while G5 loads `wx_cdc006m004*`) and localized menu folder breadcrumbs.
