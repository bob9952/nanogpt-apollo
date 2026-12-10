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
  DDL_MOUNT=()
  DDL_ARG="/ddl-missing"
  if [[ -d "$DDL_DIR" ]]; then
    DDL_MOUNT=(-v "$DDL_DIR:/ddl:ro")
    DDL_ARG="/ddl"
  fi
  docker compose run --rm \
    -v "$ROOT/docs/slc001-data:/meta:ro" \
    "${DDL_MOUNT[@]}" \
    -v "$ROOT/data/private:/private" \
    -v "$ROOT/scripts:/scripts:ro" \
    --entrypoint python3 assistant \
    /scripts/build_sw3_pilot.py \
    --metadata-dir /meta --ddl-dir "$DDL_ARG" \
    --output /private/sw3-forms-v2 \
    --ver "$VER" --no-sql-in-corpus --overwrite
else
  echo "==> [1/3] Skipping SW3 build (--skip-build); using existing $SW3_DIR/source"
fi

echo "==> [2/3] Preparing $CORPUS_NAME..."
manuals=()
for f in "$ERP_DIR"/*.txt; do
  [[ -f "$f" ]] || continue
  manuals+=(--manual "/inputs/$(basename "$f")")
done
if [[ -d "$ROOT/knowledge/support-cards" ]]; then
  for f in "$ROOT/knowledge/support-cards"/*.md; do
    [[ -f "$f" && "$(basename "$f")" != "README.md" ]] || continue
    manuals+=(--manual "/cards/$(basename "$f")")
  done
fi

TMP_NAME="${CORPUS_NAME}.tmp.$$"
CARD_MOUNT=()
[[ -d "$ROOT/knowledge/support-cards" ]] && CARD_MOUNT=(-v "$ROOT/knowledge/support-cards:/cards:ro")

APOLLO_CORPUS_DIR="$ROOT/data/private" docker compose run --rm \
  -v "$ERP_DIR:/inputs:ro" \
  -v "$SW3_DIR/source:/sw3:ro" \
  "${CARD_MOUNT[@]}" \
  -v "$ROOT/data/private:/prepared" \
  -v "$ROOT/.cache/huggingface:/tokenizer-cache" \
  assistant prepare "${manuals[@]}" \
  --source-root /sw3 \
  --output "/prepared/$TMP_NAME" --max-file-bytes 2097152 \
  --tokenizer-cache /tokenizer-cache

rm -rf "$ROOT/data/private/$CORPUS_NAME"
mv "$ROOT/data/private/$TMP_NAME" "$ROOT/data/private/$CORPUS_NAME"

echo "==> [3/3] Indexing $CORPUS_NAME into Chroma ($COLLECTION)..."
APOLLO_CORPUS_DIR="$ROOT/data/private/$CORPUS_NAME" docker compose run --rm assistant index \
  --corpus /corpus --collection "$COLLECTION" --kind both \
  --embed-model "$EMBED_MODEL" --embed-dim "$EMBED_DIM" --embed-prefix "$EMBED_PREFIX"

echo "Done: $CORPUS_NAME -> $COLLECTION"
