#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 23, RecoJet: the jets of the book, ak4PFJetsPuppi, their areas and rho.
# No job: as in the bbbar book this stage is a part of the job of 15_CaloHit (step7_RECO_15_CaloHit.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: ak4PFJetsPuppi of the RECO job, raw (the jets the book continues with).
# Input (Rule E): test/TTbar/22_PUMit/out/note_22_PUMit.txt (the chain) and test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
# Output in test/TTbar/23_RecoJet/out/: note_23_RecoJet.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=23_RecoJet
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 22_PUMit note_22_PUMit.txt > /dev/null
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): ak4PFJetsPuppi of the RECO job, raw (the jets the book continues with)."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
