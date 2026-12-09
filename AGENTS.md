# Apollo application workflow

These instructions apply to work in `nanogpt-apollo/` and related Apollo ERP exports.

## Apollo development & Ubuntu runtime

- Use the checked-out application code for local edits and inspection (`nanogpt-apollo/.venv/Scripts/pytest.exe -q` runs unit tests locally on Windows).
- Run Docker Compose, Chroma indexing, Ollama inference, and benchmark evaluations on the Ubuntu CPU-only server through PuTTY:
  - Running containers: `nanogpt-apollo-chroma-1` (`127.0.0.1:8000`) and host `ollama` (`11434`).
  - Embeddings are configurable via `--embed-model`, `--embed-dim`, and `--embed-prefix` (`e5` or `none`), or `APOLLO_EMBED_MODEL` / `APOLLO_EMBED_DIM` / `APOLLO_EMBED_PREFIX` in `.env`. Changing embedders does **not** require re-running `prepare`, only `index` into a new `--collection` name.
  - Chat LLM is selectable via `--model <ollama-tag>`.
- Keep private manuals, database/SVN exports, and generated corpus and index data out of Git. Preserve upstream reference submodules (`nanochat`, `modded-nanogpt`, `LLMs-from-scratch`, `examples`, `serbia-law`).
- Run the nearest relevant existing check. Add a regression test only when it protects meaningful behavior or captures a reproduced bug, or when required. Report which checks are still pending on Ubuntu.
- For retrieval changes, inspect retrieved passages (`search` / `evaluate`) before judging generated answers. Keep assistant answers in Serbian Latin and distinguish documented rules from unknown live ERP configuration.

## Apollo ERP architecture (PostgreSQL SW3 & SVN)

- **Why PostgreSQL has ~1,000+ schemas:** Apollo was migrated from Oracle Forms / Oracle PL/SQL packages to PostgreSQL. Because PostgreSQL has no packages, **each Oracle package became a PostgreSQL schema**, and each package procedure/function is a `.sql` function inside that schema:
  - `json_apollo` (plus `base_json_apollo`, `fs_lib2`, `fs_lib3`, `func_and_proc`, `glb`, `mess`): core runtime and utility schemas (`execute_query`, `post_change`, bindings, etc.).
  - `p_wx_<form>pf1`: master form schema; contains `when_new_form_instance()` which loads components and starts the form.
  - `p_wx_<form>p1`, `p2`, `p3`, ...: block schemas belonging to that master form.
- **UI & navigation tables (G4 vs G5 Webix naming):**
  - Menu metadata (`slc002` + `slc011`, resolved along `scm004(ver, ver_p)` in `wx_lib3.json_menu_main_inner`): **`slc002.frm` still uses the unprefixed G4 form code** (e.g. `CDC006M004`, `LIN001M001`, `LIT002M001`; `CDC006M001` is mapped to `CDC006M004`).
  - Form components (`slc001`, loaded by `wx_lib3.json_slc001`): **G5 Webix rows use the lowercase `wx_` prefix per block** (e.g. `wx_cdc006m004p1`, `wx_cdc006m004p2`, `wx_cdc006m004p3`, plus LOV sub-rows `wx_<block>_<field>`), whereas unprefixed `FRM` rows belong to legacy G4 Oracle Forms.
  - Variant fallback order in `wx_lib3.json_slc001` (walked up the `scm004` version tree): (1) `(doc, docmode)` resolved from `cdc012` via `docgrp = code1`, (2) `('610', '1')` default template for `wx_cdc006m004%`, (3) menu `(code1, code2)`, (4) `('!', '!')` wildcard defaults.
- **Local reference sources (keep out of Git, read selectively to save tokens):**
  - Partial/full PostgreSQL DDL dump: `D:\ddl_exports\sw3_07122026\<schema>\<function>.sql`
  - Frontend / Webix SVN branch: `https://desktop-vhlnvqf:8443/svn/apollo/branches/scaleway-app-test/app_test`
- **Token discipline on exports & SVN:** Never scan or dump all 1,000+ schema folders into chat context. Filter by exact form code (e.g. `*cdc006m004*`) or delegate bounded lookups to `code-explorer` using `Model="flash"`.
