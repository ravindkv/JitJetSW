#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 18, Lepton: the muons and the electron candidates, before particle flow.
# No job: as in the bbbar book this stage is a part of the job of 15_CaloHit (step7_RECO_15_CaloHit.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: the tracks of stop 17 with the identified leptons put in: a track of a muon (reco::Muon, global or tracker) replaced by the muon, a track of a GSF electron (gedGsfElectrons) by the electron, its brems recovered.
# Input (Rule E): test/TTbar/17_Vertex/out/note_17_Vertex.txt (the chain) and test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
# Output in test/TTbar/18_Lepton/out/: note_18_Lepton.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=18_Lepton
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 17_Vertex note_17_Vertex.txt > /dev/null
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): the tracks of stop 17 with the identified leptons put in: a track of a muon (reco::Muon, global or tracker) replaced by the muon, a track of a GSF electron (gedGsfElectrons) by the electron, its brems recovered."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
