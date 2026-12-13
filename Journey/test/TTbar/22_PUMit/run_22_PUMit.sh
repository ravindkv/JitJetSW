#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 22, PUMit: the pileup mitigation, CHS and PUPPI (the PUPPI weights of the RECO job, ValueMap puppi).
# No job: as in the bbbar book this stage is a part of the job of 15_CaloHit (step7_RECO_15_CaloHit.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: anti-kT R = 0.4 of the PF candidates weighted by PUPPI (each four-vector times its weight, the zero weights dropped).
# Input (Rule E): test/TTbar/21_PFCand/out/note_21_PFCand.txt (the chain) and test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
# Output in test/TTbar/22_PUMit/out/: note_22_PUMit.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=22_PUMit
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 21_PFCand note_21_PFCand.txt > /dev/null
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): anti-kT R = 0.4 of the PF candidates weighted by PUPPI (each four-vector times its weight, the zero weights dropped)."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
