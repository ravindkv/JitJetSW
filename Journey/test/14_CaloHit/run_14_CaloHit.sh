#!/usr/bin/env bash
# Chapter 14, CaloHit: the offline local reconstruction of the calorimeters: the raw data unpacked, the ECAL and HCAL
# pulses fitted (out-of-time pileup subtracted), calibrated to GeV and zero-suppressed.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_14_CaloHit.tex: the five sections of Rule B, B3 in
# one subsection per ingredient.
# The ingredients (subsections of B3):
#   14.3.1  Unpacking the raw data
#   14.3.2  ECAL: the amplitude of a pulse (multifit)
#   14.3.3  ECAL: from ADC counts to GeV
#   14.3.4  HCAL barrel and endcap: MAHI
#   14.3.5  HF and HO
#   14.3.6  Offline and HLT side by side
# Made by (CMSSW_15_0_5):
#   ecalDigis, hcalDigis (RAW2DIGI)
#   ecalMultiFitUncalibRecHit (RecoLocalCalo/EcalRecProducers/python/ecalMultiFitUncalibRecHit_cfi.py)
#   ecalRecHit (ecalRecHit_cfi.py), ecalPreshowerRecHit
#   hbheprereco (MAHI, RecoLocalCalo/HcalRecProducers/python/HBHEMahiParameters_cfi.py)
#   hfreco (HFPhase1Reconstructor_cfi.py), horeco (RecoLocalCalo/Configuration/python/hcalLocalReco_cff.py)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/13_HLT/out/step5_HLT_13_HLT.root
# The job (planned): cmsDriver step6 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent
#   FEVTDEBUGHLT -> out/step6_RECO_14_CaloHit.root
#   the first part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in
#   Configuration/PyReleaseValidation/python/relval_steps.py runs RECO, PAT and NANO in one job, event contents
#   RECOSIM, MINIAODSIM, NANOEDMAODSIM); the book splits it at the same boundaries: RECO here, PAT in 23_JEC, NANO in
#   28_NanoAOD. FEVTDEBUGHLT keeps the raw data, the HLT products and the truth of the mixing (TrackingParticles,
#   genJets) next to the RECO collections, for 15-22
# Output in test/14_CaloHit/out/ (planned):
#   step6_RECO_14_CaloHit.root, .log, _cfg.driver.log      the RECO job (read by 15-23)
#   reco_14_CaloHit.log, reco_14_CaloHit.pdf + PNG        the analyzer
#   ledger_14_CaloHit.txt                                 the ledger
# Analyzer (planned): plugins/RecoCaloAnalyzer.cc: the rec-hits per subdetector, eta-phi pages; layout of
#   plugins/HLTDisplay.h
set -euo pipefail
CHAPTER=14_CaloHit
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 13_HLT step5_HLT_13_HLT.root)
echo "  input (Rule E): $input"
# TODO the job, as in run_13_HLT.sh:
# cfg=$CHDIR/step6_RECO_${CHAPTER}_cfg.py
# out=step6_RECO_${CHAPTER}.root
# run_driver "$cfg" "$OUT/step6_RECO_${CHAPTER}.log" step6 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
#   --geometry "$GEOMETRY" -n -1 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT \
#   --fileout "file:$out" --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
