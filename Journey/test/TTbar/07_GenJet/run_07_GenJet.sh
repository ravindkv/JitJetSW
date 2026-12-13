#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 07, GenJet: the generator jets. The same GENJET step as the bbbar book (anti-kT
# R = 0.4 and 0.8, fastjet, with and without neutrinos, JitJetSW/Journey/python/genJet_cff.py as a USER step, process
# GENJET) on the full generator event of 06; the jets of the GEN step itself are dropped.
# Input (Rule E): test/TTbar/06_Decay/out/step1_GEN_06_Decay.root
# Output in test/TTbar/07_GenJet/out/: step2_GENJET_07_GenJet.root/.log/.driver.log (config
# test/TTbar/07_GenJet/step2_GENJET_07_GenJet_cfg.py). The jets of the stop for 30_TTbar: ak4GenJetsNoNu.
set -euo pipefail
CHAPTER=07_GenJet
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
JETPTMIN=${JETPTMIN:-3}
in=$(jitjet_prev 06_Decay step1_GEN_06_Decay.root)
out=step2_GENJET_${CHAPTER}.root
echo "anti-kT R = 0.4 / 0.8 (fastjet) on the status 1 particles of $(basename "$in"), jet pT > $JETPTMIN GeV"
run_driver "$CHDIR/step2_GENJET_${CHAPTER}_cfg.py" "$OUT/step2_GENJET_${CHAPTER}.log" step2 --filein "file:$in" \
  --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" -n -1 -s USER:JitJetSW/Journey/genJet_cff.genJetSequence \
  --processName GENJET --datatier GEN --eventcontent FEVTDEBUG --fileout "file:$out" \
  --outputCommands "drop *_ak4GenJets*_*_GEN,drop *_ak8GenJets*_*_GEN" \
  --customise_commands "for m in ('ak4GenJets', 'ak8GenJets', 'ak4GenJetsNoNu', 'ak8GenJetsNoNu'): getattr(process, m).jetPtMin = $JETPTMIN"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
