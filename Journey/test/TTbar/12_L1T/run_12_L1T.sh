#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 12, L1T: the Level-1 trigger of 2025, the same L1 step as the bbbar book
# (cmsDriver -s L1 with the trigger primitives in front, python/digiReadout_cff.py triggerPrimitives, and the CICADA
# score kept). The jets of the stop for 30_TTbar: the Level-1 jets of bunch crossing 0 (simCaloStage2Digis).
# Input (Rule E): test/TTbar/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root
# Output in test/TTbar/12_L1T/out/: step4_L1_12_L1T.root/.log/.driver.log (config step4_L1_12_L1T_cfg.py)
set -euo pipefail
CHAPTER=12_L1T
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 11_DIGI step3_DIGI_mixed_11_DIGI.root)
out=step4_L1_${CHAPTER}.root
customise="from JitJetSW.Journey.digiReadout_cff import triggerPrimitives; process = triggerPrimitives(process)"
customise+='\n'"process.FEVTDEBUGoutput.outputCommands.append('keep *_simCaloStage2Layer1Summary_*_*')"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
echo "trigger primitives + L1 on event $EVENT of $(basename "$input")"
run_driver "$CHDIR/step4_L1_${CHAPTER}_cfg.py" "$OUT/step4_L1_${CHAPTER}.log" step4 --filein "file:$input" --conditions "$CONDITIONS" \
  --era "$ERA" --geometry "$GEOMETRY" -n -1 -s L1 --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout "file:$out" \
  --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
