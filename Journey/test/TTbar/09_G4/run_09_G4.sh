#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 09, G4: the hand-over to Geant4. The same transport-only SIM step as the bbbar
# book (no magnetic field, no decays, no EM and no hadronic physics: JourneyTransportPhysics; 2025 settings) on the ttbar
# event, so that the file holds the primaries Geant4 accepted (|eta| < 5.5, p > 40 MeV, no neutrinos).
# The pileup is not handed to Geant4 again: its primaries are those of the bbbar journey, test/09_G4/out/
# step2_G4_pileup_09_G4.root (the 1000 library collisions; 30_TTbar takes the in-time ones, library events
# SKIP+1..SKIP+NPU).
# Input (Rule E): test/TTbar/07_GenJet/out/step2_GENJET_07_GenJet.root
# Output in test/TTbar/09_G4/out/: step2_G4_signal_09_G4.root/.log/.driver.log (config step2_G4_signal_09_G4_cfg.py,
# process SIM)
set -euo pipefail
CHAPTER=09_G4
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
signal=$(jitjet_prev 07_GenJet step2_GENJET_07_GenJet.root)
jitjet_bbbar 09_G4 step2_G4_pileup_09_G4.root > /dev/null   # the pileup primaries of the stop (read by 30_TTbar)
transport="process.g4SimHits.UseMagneticField = cms.bool(False)"
transport+='\n'"process.g4SimHits.Physics.type = cms.string('SimG4Core/Physics/JourneyTransportPhysics')"
transport+='\n'"process.g4SimHits.Physics.G4TransportWithMSC = cms.int32(0)"
transport+='\n'"process.g4SimHits.Physics.G4GammaGeneralProcess = cms.bool(False)"
transport+='\n'"process.g4SimHits.TrackerSD.ZeroEnergyLoss = cms.bool(True)"
CMSRUN_PREFIX="env LD_LIBRARY_PATH=$(sim_ld_library_path)"
out=step2_G4_signal_${CHAPTER}.root
echo "transport-only Geant4 on $(basename "$signal")"
run_driver "$CHDIR/step2_G4_signal_${CHAPTER}_cfg.py" "$OUT/step2_G4_signal_${CHAPTER}.log" step2 --filein "file:$signal" \
  --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" --beamspot "$BEAMSPOT" -n "$EVENTS" -s SIM --datatier GEN-SIM \
  --eventcontent FEVTDEBUG --fileout "file:$out" --customise_commands "$transport"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
