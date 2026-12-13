#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 24, JEC: the PAT job of the book (cmsDriver step8 -s PAT, MINIAODSIM, the jet
# energy corrections of the global tag applied by PAT; patJets and patJetsPuppi kept), the input of 25-29. The jets of
# the stop for 30_TTbar: slimmedJetsPuppi (L2Relative x L3Absolute on the raw PUPPI jets).
# Input (Rule E): test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
# Output in test/TTbar/24_JEC/out/: step8_MINIAOD_24_JEC.root/.log/.driver.log (config step8_MINIAOD_24_JEC_cfg.py)
set -euo pipefail
CHAPTER=24_JEC
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
jitjet_prev 23_RecoJet note_23_RecoJet.txt > /dev/null   # the chain (Rule E): the stops 16-23 read the RECO file of 15
out=step8_MINIAOD_${CHAPTER}.root
customise="process.MINIAODSIMoutput.outputCommands.extend(['keep *_patJets_*_PAT', 'keep *_patJetsPuppi_*_PAT'])"
echo "PAT on $(basename "$input")"
run_driver "$CHDIR/step8_MINIAOD_${CHAPTER}_cfg.py" "$OUT/step8_MINIAOD_${CHAPTER}.log" step8 --filein "file:$input" \
  --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" -n -1 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM \
  --fileout "file:$out" --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
