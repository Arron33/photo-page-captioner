#!/usr/bin/env bash
# ./run.sh build | eda | pages | testpages | captions [baseline vlm] | eval | loao | human [sheet|score] | caption <imgs> | all
# Prefix SPLIT=test to run captions/eval/loao/human on the held-out test set (outputs/test/).
# Containers run with --network none: photos never leave the machine.
set -euo pipefail
cd "$(dirname "$0")"
DATA="${DATA:-$(cd .. && pwd)/interview.data-science.titles-from-photo-content/data}"
DIR=outputs; [ "${SPLIT:-dev}" = "test" ] && DIR=outputs/test
mkdir -p outputs/test models/hf
RUN=(docker run --rm --network none -v "$DATA":/data:ro -v "$(pwd)/outputs":/app/outputs -v "$(pwd)/models":/models
     -v "$(pwd)/src":/app/src:ro -v "$(pwd)/scripts":/app/scripts:ro photo-page-captioner)
cmd="${1:-all}"; shift || true
case "$cmd" in
  build)     docker build -t photo-page-captioner . ;;
  eda)       "${RUN[@]}" scripts/eda.py --data /data --out outputs/eda ;;
  pages)     "${RUN[@]}" scripts/make_pages.py --data /data ;;
  testpages) "${RUN[@]}" scripts/make_pages.py --data /data --holdout outputs/pages.json \
               --out outputs/test/pages.json --per-album 10 --mixed 4 --seed 2025 ;;
  captions)  [ $# -eq 0 ] && set -- baseline vlm
             "${RUN[@]}" scripts/run_captions.py --pages "$DIR/pages.json" --out-dir "$DIR" --methods "$@" ;;
  eval)      "${RUN[@]}" scripts/evaluate.py --in-dir "$DIR" --out "$DIR/eval" ;;
  loao)      "${RUN[@]}" scripts/loao_baseline.py --pages "$DIR/pages.json" --out "$DIR/eval/loao_baseline.md" ;;
  human)     "${RUN[@]}" scripts/human_eval.py "${1:-sheet}" --in-dir "$DIR" ;;
  caption)   "${RUN[@]}" scripts/caption.py "$@" ;;
  all)       for s in build eda pages captions eval loao testpages; do "$0" "$s"; done
             for s in captions eval loao human; do SPLIT=test "$0" "$s"; done ;;
  *)         echo "unknown command $cmd"; exit 1 ;;
esac
