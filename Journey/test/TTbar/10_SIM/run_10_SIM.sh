#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 10, SIM: the detector simulation. The primaries of stop 09 are transported with
# the full Geant4 physics (FTFP_BERT_EMM, 3.8 T, the 2025 geometry), as the "signal" stage of the bbbar book (process
# SIMFULL on the transport-only file, its products dropped); the three intermediate stages of the book (B, B_Decay,
# B_Decay_EM) are not repeated. Then the mixing at SimHit level, as in the bbbar book (the MixingModule of the DIGI step
# without digitisers, python/mixOnly_cff.py, PU = 60 per bx, Poisson, bx -12..3, the library in sequence), with the FULL-SIM
# LIBRARY OF THE BBBAR JOURNEY (test/10_SIM/out/step2_SIM_pileup_10_SIM.root): no premixing and no library of its own.
# The job writes the signal with the playback record of the draw (step3_MIX_10_SIM.root), the input of the mixed DIGI of
# stop 11, and the draw is compared with the one of the bbbar book (common/playbackCompare.py -> out/draw_10_SIM.txt;
# WARNING_intime_10_SIM.txt if the collisions differ).
# Input (Rule E): test/TTbar/09_G4/out/step2_G4_signal_09_G4.root; the library test/10_SIM/out/step2_SIM_pileup_10_SIM.root
# Output in test/TTbar/10_SIM/out/: step2_SIM_signal_10_SIM.root/.log/.driver.log, step3_MIX_10_SIM.root/.log/.driver.log,
# draw_10_SIM.txt
set -euo pipefail
CHAPTER=10_SIM
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
signal_in=$(jitjet_prev 09_G4 step2_G4_signal_09_G4.root)
library=$(jitjet_bbbar 10_SIM step2_SIM_pileup_10_SIM.root)
out=step2_SIM_signal_${CHAPTER}.root
c="process.g4SimHits.UseMagneticField = cms.bool(True)"
c+='\n'"process.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)"
c+='\n'"process.g4SimHits.Physics.HadPhysics = cms.untracked.bool(True)"
echo "full Geant4 (B field, decays, EM, hadronic) on $(basename "$signal_in")"
run_driver "$CHDIR/step2_SIM_signal_${CHAPTER}_cfg.py" "$OUT/step2_SIM_signal_${CHAPTER}.log" step2 --filein "file:$signal_in" \
  --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" --beamspot "$BEAMSPOT" -n "$EVENTS" -s SIM --processName SIMFULL \
  --datatier GEN-SIM --eventcontent FEVTDEBUG --outputCommands "drop *_*_*_SIM" --fileout "file:$out" --customise_commands "$c"
(( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
customise="process.mix.input.sequential = cms.untracked.bool(True)"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
customise+='\n'"from JitJetSW.Journey.mixOnly_cff import mixOnly; process = mixOnly(process)"
echo "MixingModule only: PU=$PU (Poisson) in bunch crossings $bx_min..$bx_max from the bbbar library $(basename "$library")"
run_driver "$CHDIR/step3_MIX_${CHAPTER}_cfg.py" "$OUT/step3_MIX_${CHAPTER}.log" step3 --filein "file:$OUT/$out" \
  --pileup "AVE_60_BX_25ns,{'N': $PU, 'B': ($bx_min, $bx_max)}" --pileup_input "file:$library" \
  --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" -n -1 -s DIGI:pdigi_valid --processName MIX --datatier GEN-SIM-DIGI \
  --eventcontent FEVTDEBUG --fileout "file:step3_MIX_${CHAPTER}.root" --outputCommands "drop *_mix_*_*,keep CrossingFramePlaybackInfoNew_mix_*_*" \
  --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/step3_MIX_${CHAPTER}.root ]] || { echo "No output produced: $OUT/step3_MIX_${CHAPTER}.root" >&2; exit 1; }
rm -f "$OUT/WARNING_intime_${CHAPTER}.txt"
if python3 "$COMMON/playbackCompare.py" "$OUT/step3_MIX_${CHAPTER}.root" "$(jitjet_bbbar 10_SIM step3_MIX_10_SIM.root)" > "$OUT/draw_${CHAPTER}.txt" 2>&1; then
  echo "  the mixing draws the collisions of the bbbar book: $(grep '^A ' "$OUT/draw_${CHAPTER}.txt" | cut -d: -f2-)"
else
  echo "WARNING: the mixing of the ttbar event differs from the bbbar book (draw_${CHAPTER}.txt)" | tee "$OUT/WARNING_intime_${CHAPTER}.txt"
fi
