#!/bin/bash
# Regenerate the numbers of Section 6. PYTHON needs kaggle-environments 1.32.7 and torch.
set -e
PY=${PYTHON:-python3}
export KMP_DUPLICATE_LIB_OK=TRUE OMP_NUM_THREADS=1
specs=()
while read id seat; do
  if [ "$id" = 113579891 ]; then dir=replay113579891; else dir=more/$id; fi
  specs+=("$dir/episode-$id-replay.json:$seat")
done < episodes.txt
$PY -I case_checks.py case_checks.json "${specs[@]}"
$PY -I games.py 50
$PY -I make_case_numbers.py case_checks.json games.json case_numbers.tex
