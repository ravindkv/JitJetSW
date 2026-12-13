#!/usr/bin/env bash
# runAll.sh: the whole journey of the ONE bbbar event, chapter by chapter (Rule E: every chapter reads the output of the
# previous one). Each chapter is test/<chapter>/run_<chapter>.sh, writing to test/<chapter>/out/; the log of this run is
# test/runAll.log. Run from an initialized CMSSW_15_0_5 environment (cd CMSSW_15_0_5/src && cmsenv).
#   ./runAll.sh                      all the chapters (01-29, then 30_TTbar: the TTbar journey, TTbar/runAll.sh, and the
#                                    masses of its stops)
#   CHAPTERS="09_G4 10_SIM" ./runAll.sh      a subset (their inputs must exist)
#   FROM=08_PU ./runAll.sh           from a chapter on
# Rough cost on one core: chapters 01-08 a few minutes, 09 about 5 minutes, 10 about 40 minutes (the library of 1000
# collisions through Geant4, half an hour; the pages 5 minutes, their PNGs rendered from the PDFs by pdftoppm,
# plugins/PdfPng.h: ROOT's own PNGs of the mixed event took four and a half hours), 11 about six minutes (the PU = 60 DIGI
# step, bx -12..3), 12 one minute, 13 two minutes (the readout, DIGI2RAW and the unpacking), 14 two minutes (the HLT
# menu), 15 two minutes (the RECO job of the book, one minute, and its pages), 16-23 a few minutes each (FWLite
# analyses of the RECO file of 15, Rule L, with the small jobs of 17, 20, 22 and 23, under a minute each), 24 two
# minutes (the PAT job of the book, one minute, the payloads of the jet corrections and the pages), 25-28 one to two
# minutes each (FWLite analyses of the RECO file of 15 and the MiniAOD of 24, with the small jobs of 25 and 27), 29 two
# minutes (the NANO job of the book and its full-precision twin, half a minute each, and the pages), 30 about 15
# minutes (the 29 stops of the ttbar event, TTbar/runAll.log, then its cells and masses, two minutes).
set -euo pipefail
test_dir=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
all="01_ME 02_PS 03_MnM 04_MPI 05_Had 06_Decay 07_GenJet 08_PU 09_G4 10_SIM 11_DIGI 12_L1T 13_FED 14_HLT 15_CaloHit
16_Track 17_Vertex 18_Lepton 19_PFCluster 20_PFBlock 21_PFCand 22_PUMit 23_RecoJet 24_JEC 25_BTag 26_BReg 27_MET
28_MiniAOD 29_NanoAOD 30_TTbar"
chapters=${CHAPTERS:-$all}
if [[ -n ${FROM:-} ]]; then
  chapters=${all#*$FROM}; chapters="$FROM$chapters"
fi
log=$test_dir/runAll.log
echo "runAll.sh $(date '+%Y-%m-%d %H:%M:%S'): chapters $chapters" | tee -a "$log"
for ch in $chapters; do
  script=$test_dir/$ch/run_$ch.sh
  [[ -x $script ]] || { echo "Missing $script" | tee -a "$log" >&2; exit 1; }
  start=$(date +%s)
  if [[ $ch == 30_TTbar ]]; then   # the 29 stops of the second event first (it borrows the pileup of 08-10)
    "$test_dir/TTbar/runAll.sh" 2>&1 | tee -a "$log"
    status=${PIPESTATUS[0]}
    (( status == 0 )) || exit "$status"
  fi
  "$script" 2>&1 | tee -a "$log"
  status=${PIPESTATUS[0]}
  echo "== chapter $ch finished with status $status after $(( ($(date +%s) - start) / 60 )) min ($(date '+%H:%M:%S'))" | tee -a "$log"
  (( status == 0 )) || exit "$status"
done
echo "runAll.sh done $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$log"
