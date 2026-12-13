#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 28, MiniAOD: what the PAT job of 24 keeps: packed candidates, slimmed jets, pruned truth.
# No job: as in the bbbar book this stage is a part of the job of 24_JEC (step8_MINIAOD_24_JEC.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: anti-kT R = 0.4 of the packed PF candidates (packedPFCandidates, PUPPI weight of the packing) with the correction factors of the matched slimmedJetsPuppi jet of stop 26: the jets as an analysis would rebuild them from the stored candidates (the precision of the packing).
# Input (Rule E): test/TTbar/27_MET/out/note_27_MET.txt (the chain) and test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root
# Output in test/TTbar/28_MiniAOD/out/: note_28_MiniAOD.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=28_MiniAOD
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 27_MET note_27_MET.txt > /dev/null
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): anti-kT R = 0.4 of the packed PF candidates (packedPFCandidates, PUPPI weight of the packing) with the correction factors of the matched slimmedJetsPuppi jet of stop 26: the jets as an analysis would rebuild them from the stored candidates (the precision of the packing)."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
