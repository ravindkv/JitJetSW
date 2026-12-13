#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 19, PFCluster: the particle-flow clusters (ECAL, HCAL, HF).
# No job: as in the bbbar book this stage is a part of the job of 15_CaloHit (step7_RECO_15_CaloHit.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: anti-kT R = 0.4 of the PF clusters particleFlowClusterECAL, particleFlowClusterHCAL and particleFlowClusterHF (massless, at the cluster position): what the calorimeters measure after the PF thresholds and the ECAL cluster corrections.
# Input (Rule E): test/TTbar/18_Lepton/out/note_18_Lepton.txt (the chain) and test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
# Output in test/TTbar/19_PFCluster/out/: note_19_PFCluster.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=19_PFCluster
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 18_Lepton note_18_Lepton.txt > /dev/null
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): anti-kT R = 0.4 of the PF clusters particleFlowClusterECAL, particleFlowClusterHCAL and particleFlowClusterHF (massless, at the cluster position): what the calorimeters measure after the PF thresholds and the ECAL cluster corrections."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
