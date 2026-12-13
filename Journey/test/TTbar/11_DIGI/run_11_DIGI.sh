#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 11, DIGI: the digitisation of the mixed event, as the "mixed" case of the bbbar
# book: DIGI:pdigi_valid with the front-ends only (python/digiReadout_cff.py, frontEnd: the trigger primitives are made in
# 12, the readout in 13), the MixingModule in playback mode on the record of stop 10, the full-SIM library of the bbbar
# journey. The signal-only and pileup-only samples of the book are not made (the masses follow the mixed event).
# Input (Rule E): test/TTbar/10_SIM/out/step3_MIX_10_SIM.root; the library test/10_SIM/out/step2_SIM_pileup_10_SIM.root
# Output in test/TTbar/11_DIGI/out/: step3_DIGI_mixed_11_DIGI.root/.log/.driver.log (config step3_DIGI_mixed_11_DIGI_cfg.py)
set -euo pipefail
CHAPTER=11_DIGI
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
mixed=$(jitjet_prev 10_SIM step3_MIX_10_SIM.root)
library=$(jitjet_bbbar 10_SIM step2_SIM_pileup_10_SIM.root)
out=step3_DIGI_mixed_${CHAPTER}.root
customise="from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
customise+='\n'"process.mix.input.sequential = cms.untracked.bool(True)"'\n'"process.mix.playback = cms.untracked.bool(True)"
echo "DIGI:pdigi_valid (front-ends only) on event $EVENT of $(basename "$mixed"), PU = $PU in bx $bx_min..$bx_max (playback)"
run_driver "$CHDIR/step3_DIGI_mixed_${CHAPTER}_cfg.py" "$OUT/step3_DIGI_mixed_${CHAPTER}.log" step3 --filein "file:$mixed" \
  --pileup "AVE_60_BX_25ns,{'N': $PU, 'B': ($bx_min, $bx_max)}" --pileup_input "file:$library" --conditions "$CONDITIONS" \
  --era "$ERA" --geometry "$GEOMETRY" -n -1 -s DIGI:pdigi_valid --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG \
  --fileout "file:$out" --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
