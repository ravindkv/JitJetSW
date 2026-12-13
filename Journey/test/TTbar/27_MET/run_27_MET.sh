#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 27, MET: the missing transverse momentum (slimmedMETsPuppi) and the MET filters.
# No job: as in the bbbar book this stage is a part of the job of 24_JEC (step8_MINIAOD_24_JEC.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: the jets of stop 26: the MET is computed from the jets and changes none of them (the MET of the event is written next to the masses).
# Input (Rule E): test/TTbar/26_BReg/out/note_26_BReg.txt (the chain) and test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root
# Output in test/TTbar/27_MET/out/: note_27_MET.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=27_MET
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 26_BReg note_26_BReg.txt > /dev/null
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): the jets of stop 26: the MET is computed from the jets and changes none of them (the MET of the event is written next to the masses)."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
