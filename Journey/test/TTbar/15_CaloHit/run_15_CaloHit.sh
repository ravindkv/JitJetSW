#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 15, CaloHit: the offline reconstruction, the same RECO job as the bbbar book
# (cmsDriver step7 -s RAW2DIGI,L1Reco,RECO,RECOSIM, FEVTDEBUGHLT, with the extra products of python/recoKeep_cff.py), the
# one job that the stops 16-23 read. The cells of the stop for 30_TTbar: the calorimeter rec-hits (EB, EE, HBHE, HF).
# Input (Rule E): test/TTbar/14_HLT/out/step6_HLT_14_HLT.root
# Output in test/TTbar/15_CaloHit/out/: step7_RECO_15_CaloHit.root/.log/.driver.log (config step7_RECO_15_CaloHit_cfg.py)
set -euo pipefail
CHAPTER=15_CaloHit
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_HLT step6_HLT_14_HLT.root)
out=step7_RECO_${CHAPTER}.root
customise="from JitJetSW.Journey.recoKeep_cff import keepReco; process = keepReco(process)"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
echo "RECO on event $EVENT of $(basename "$input")"
run_driver "$CHDIR/step7_RECO_${CHAPTER}_cfg.py" "$OUT/step7_RECO_${CHAPTER}.log" step7 --filein "file:$input" --conditions "$CONDITIONS" \
  --era "$ERA" --geometry "$GEOMETRY" -n -1 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT \
  --fileout "file:$out" --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
