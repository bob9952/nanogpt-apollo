#!/usr/bin/env bash
# One-shot Ubuntu pipeline: build SW3 cards -> prepare corpus -> index into Chroma.
#
# Usage:
#   bash scripts/rebuild_sw3.sh
#   bash scripts/rebuild_sw3.sh --ver POSTACG --corpus corpus-v8-sw3 --collection apollo-sw3-v8-bge-m3
#   bash scripts/rebuild_sw3.sh --skip-build   # when sw3-forms-v2 was synced from Windows
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VER="TEKO"
CORPUS_NAME="corpus-v8-sw3"
COLLECTION="apollo-sw3-v8-bge-m3"
SW3_DIR="$ROOT/data/private/sw3-forms-v2"
DDL_DIR="${APOLLO_DDL_DIR:-$ROOT/data/inputs/sw3_ddl}"
ERP_DIR="${APOLLO_ERP_DIR:-$ROOT/data/inputs/apollo-expanded-v6/erp}"
HM_DIR="${APOLLO_HELPMANUAL_DIR:-$ROOT/data/inputs/helpmanual-md}"
EMAIL_CARDS_DIR="${APOLLO_EMAIL_CARDS_DIR:-$ROOT/data/private/emails/qa-cards}"
EMBED_MODEL="${APOLLO_EMBED_MODEL:-bge-m3:latest}"
EMBED_DIM="${APOLLO_EMBED_DIM:-1024}"
EMBED_PREFIX="${APOLLO_EMBED_PREFIX:-none}"
SKIP_BUILD=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ver) VER="$2"; shift 2 ;;
    --corpus) CORPUS_NAME="$2"; shift 2 ;;
    --collection) COLLECTION="$2"; shift 2 ;;
    --ddl-dir) DDL_DIR="$2"; shift 2 ;;
    --erp-dir) ERP_DIR="$2"; shift 2 ;;
    --skip-build) SKIP_BUILD=1; shift ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

if [[ "$SKIP_BUILD" -eq 0 ]]; then
  echo "==> [1/3] Building SW3 cards (ver=$VER)..."
  mkdir -p "$ROOT/data/private"

  # Preserve a unified FTS5 sw3_lookup.sqlite (built by scripts/build_sw3_db.py)
  # so build_sw3_pilot.py --overwrite cannot replace it with the legacy 5-table DB.
  UNIFIED_BACKUP=""
  if [[ -f "$SW3_DIR/sw3_lookup.sqlite" ]]; then
    DB_BYTES=$(wc -c < "$SW3_DIR/sw3_lookup.sqlite" | tr -d '[:space:]')
    if [[ -f "$SW3_DIR/sw3_db_manifest.json" || "$DB_BYTES" -gt 5242880 ]]; then
      UNIFIED_BACKUP="$ROOT/data/private/.sw3_unified_backup.$$"
      mkdir -p "$UNIFIED_BACKUP"
      cp -p "$SW3_DIR/sw3_lookup.sqlite" "$UNIFIED_BACKUP/sw3_lookup.sqlite"
      [[ -f "$SW3_DIR/sw3_db_manifest.json" ]] && cp -p "$SW3_DIR/sw3_db_manifest.json" "$UNIFIED_BACKUP/sw3_db_manifest.json"
      restore_unified_db() {
        if [[ -n "${UNIFIED_BACKUP:-}" && -d "$UNIFIED_BACKUP" ]]; then
          mkdir -p "$SW3_DIR"
          mv -f "$UNIFIED_BACKUP/sw3_lookup.sqlite" "$SW3_DIR/sw3_lookup.sqlite"
          [[ -f "$UNIFIED_BACKUP/sw3_db_manifest.json" ]] && mv -f "$UNIFIED_BACKUP/sw3_db_manifest.json" "$SW3_DIR/sw3_db_manifest.json"
          rmdir "$UNIFIED_BACKUP" 2>/dev/null || true
        fi
      }
      trap restore_unified_db EXIT
    fi
  fi

  DDL_MOUNT=()
  DDL_ARG="/ddl-missing"
  if [[ -d "$DDL_DIR" ]]; then
    DDL_MOUNT=(-v "$DDL_DIR:/ddl:ro")
    DDL_ARG="/ddl"
  fi
  docker compose run --rm \
    --user "$(id -u):$(id -g)" \
    -e HOME=/tmp \
    -v "$ROOT/docs/slc001-data:/meta:ro" \
    "${DDL_MOUNT[@]}" \
    -v "$ROOT/data/private:/private" \
    -v "$ROOT/scripts:/scripts:ro" \
    --entrypoint python3 assistant \
    /scripts/build_sw3_pilot.py \
    --metadata-dir /meta --ddl-dir "$DDL_ARG" \
    --output /private/sw3-forms-v2 \
    --ver "$VER" --no-sql-in-corpus --overwrite

  if [[ -n "$UNIFIED_BACKUP" ]]; then
    restore_unified_db
    UNIFIED_BACKUP=""
    trap - EXIT
    echo "    Preserved unified sw3_lookup.sqlite (did not overwrite with legacy pilot DB)."
  fi
else
  echo "==> [1/3] Skipping SW3 build (--skip-build); using existing $SW3_DIR/source"
fi

echo "==> [2/3] Preparing $CORPUS_NAME..."
manuals=()
for f in "$ERP_DIR"/*.txt; do
  [[ -f "$f" ]] || continue
  base="$(basename "$f")"
  case "${base,,}" in
    *lovcen*|*osiguranje*) continue ;;
  esac
  manuals+=(--manual "/inputs/$base")
done
if [[ -d "$ROOT/knowledge/support-cards" ]]; then
  for f in "$ROOT/knowledge/support-cards"/*.md; do
    [[ -f "$f" && "$(basename "$f")" != "README.md" ]] || continue
    manuals+=(--manual "/cards/$(basename "$f")")
  done
fi
G5_MOUNT=()
if [[ -d "$ROOT/docs/g5-modules" ]]; then
  G5_MOUNT=(-v "$ROOT/docs/g5-modules:/g5docs:ro")
  while IFS= read -r -d '' f; do
    [[ "$(basename "$f")" == "README.md" ]] && continue
    rel="${f#"$ROOT/docs/g5-modules/"}"
    manuals+=(--manual "/g5docs/$rel")
  done < <(find "$ROOT/docs/g5-modules" -type f -name '*.md' -print0 | sort -z)
fi
G5_MANUAL_MOUNT=()
if [[ -d "$ROOT/docs/g5-manual" ]]; then
  G5_MANUAL_MOUNT=(-v "$ROOT/docs/g5-manual:/g5manual:ro")
  while IFS= read -r -d '' f; do
    [[ "$(basename "$f")" == "README.md" ]] && continue
    rel="${f#"$ROOT/docs/g5-manual/"}"
    manuals+=(--manual "/g5manual/$rel")
  done < <(find "$ROOT/docs/g5-manual" -type f -name '*.md' -print0 | sort -z)
fi
HM_MOUNT=()
if [[ -d "$HM_DIR" ]]; then
  HM_MOUNT=(-v "$HM_DIR:/hmdocs:ro")
  while IFS= read -r -d '' f; do
    [[ "$(basename "$f")" == "README.md" ]] && continue
    rel="${f#"$HM_DIR/"}"
    manuals+=(--manual "/hmdocs/$rel")
  done < <(find "$HM_DIR" -type f -name '*.md' -print0 | sort -z)
fi
EMAIL_CARDS_MOUNT=()
if [[ -d "$EMAIL_CARDS_DIR" ]]; then
  EMAIL_CARDS_MOUNT=(-v "$EMAIL_CARDS_DIR:/emailcards:ro")
  while IFS= read -r -d '' f; do
    [[ "$(basename "$f")" == "README.md" ]] && continue
    rel="${f#"$EMAIL_CARDS_DIR/"}"
    manuals+=(--manual "/emailcards/$rel")
  done < <(find "$EMAIL_CARDS_DIR" -type f -name '*.md' -print0 | sort -z)
fi

TMP_NAME="${CORPUS_NAME}.tmp.$$"
CARD_MOUNT=()
[[ -d "$ROOT/knowledge/support-cards" ]] && CARD_MOUNT=(-v "$ROOT/knowledge/support-cards:/cards:ro")

mkdir -p "$ROOT/data/private" "$ROOT/.cache/huggingface"

APOLLO_CORPUS_DIR="$ROOT/data/private" docker compose run --rm \
  --user "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  -e HF_HOME=/tokenizer-cache \
  -v "$ERP_DIR:/inputs:ro" \
  -v "$SW3_DIR/source:/sw3:ro" \
  "${CARD_MOUNT[@]}" \
  "${G5_MOUNT[@]}" \
  "${G5_MANUAL_MOUNT[@]}" \
  "${HM_MOUNT[@]}" \
  "${EMAIL_CARDS_MOUNT[@]}" \
  -v "$ROOT/data/private:/prepared" \
  -v "$ROOT/.cache/huggingface:/tokenizer-cache" \
  assistant prepare "${manuals[@]}" \
  --source-root /sw3 \
  --output "/prepared/$TMP_NAME" --max-file-bytes 2097152 \
  --tokenizer-cache /tokenizer-cache

rm -rf "$ROOT/data/private/$CORPUS_NAME"
mv "$ROOT/data/private/$TMP_NAME" "$ROOT/data/private/$CORPUS_NAME"

echo "==> [3/3] Indexing $CORPUS_NAME into Chroma ($COLLECTION)..."
APOLLO_CORPUS_DIR="$ROOT/data/private/$CORPUS_NAME" docker compose run --rm \
  --user "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  assistant index \
  --corpus /corpus --collection "$COLLECTION" --kind both \
  --embed-model "$EMBED_MODEL" --embed-dim "$EMBED_DIM" --embed-prefix "$EMBED_PREFIX"

echo "Done: $CORPUS_NAME -> $COLLECTION"
