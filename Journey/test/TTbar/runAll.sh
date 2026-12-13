#!/usr/bin/env bash
# runAll.sh of the TTbar journey (chapter 30_TTbar): the cmsRun jobs of the all-hadronic ttbar event, stop by stop, with
# the same chapters and file names as the bbbar journey of the book (test/<chapter>), each reading the output of the
# previous stop (Rule E). Each stop is test/TTbar/<chapter>/run_<chapter>.sh, writing to test/TTbar/<chapter>/out/; the
# log of this run is test/TTbar/runAll.log. The pileup is borrowed from the bbbar journey (its minimum-bias library at
# generator level in 08, its full-SIM library in 10 and 11): run test/runAll.sh (08_PU, 09_G4, 10_SIM) first.
# The masses of every stop are made afterwards by test/30_TTbar/run_30_TTbar.sh, which reads all of these outputs.
#   ./runAll.sh                       every stop (01-29)
#   CHAPTERS="12_L1T 13_FED" ./runAll.sh   a subset (their inputs must exist)
#   FROM=09_G4 ./runAll.sh            from a stop on
# Run from an initialized CMSSW_15_0_5 environment (cd CMSSW_15_0_5/src && cmsenv). Cost on one core: about ten minutes
# (02-29 in 9 min 20 s on 12 December 2026: the full Geant4 of the event and the mixing 1.6 min, the mixed DIGI 40 s, RECO
# and PAT about a minute each, the others under a minute; the stops 16 and 18-23 and 25-28 run no job, 17 the small
# association job of the bbbar book). The seed scan of 01 (SCAN=1) is not part of it: two minutes for the 12 seeds of
# 12 December 2026, four jobs at a time.
set -euo pipefail
dir=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
all="01_ME 02_PS 03_MnM 04_MPI 05_Had 06_Decay 07_GenJet 08_PU 09_G4 10_SIM 11_DIGI 12_L1T 13_FED 14_HLT 15_CaloHit
16_Track 17_Vertex 18_Lepton 19_PFCluster 20_PFBlock 21_PFCand 22_PUMit 23_RecoJet 24_JEC 25_BTag 26_BReg 27_MET
28_MiniAOD 29_NanoAOD"
chapters=${CHAPTERS:-$all}
if [[ -n ${FROM:-} ]]; then
  chapters=${all#*$FROM}; chapters="$FROM$chapters"
fi
log=$dir/runAll.log
echo "TTbar/runAll.sh $(date '+%Y-%m-%d %H:%M:%S'): stops $chapters" | tee -a "$log"
for ch in $chapters; do
  script=$dir/$ch/run_$ch.sh
  [[ -x $script ]] || { echo "Missing $script" | tee -a "$log" >&2; exit 1; }
  start=$(date +%s)
  "$script" 2>&1 | tee -a "$log"
  status=${PIPESTATUS[0]}
  echo "== TTbar stop $ch finished with status $status after $(( ($(date +%s) - start) / 60 )) min ($(date '+%H:%M:%S'))" | tee -a "$log"
  (( status == 0 )) || exit "$status"
done
echo "TTbar/runAll.sh done $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$log"
