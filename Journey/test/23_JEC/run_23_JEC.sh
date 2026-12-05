#!/usr/bin/env bash
# Chapter 23, JEC: the factorised jet energy corrections of the global tag applied to the jets by PAT: L1FastJet,
# L2Relative, L3Absolute.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_23_JEC.tex: the five sections of Rule B,
# B3 in one subsection per ingredient.
# The ingredients (subsections of B3):
#   23.3.1  The PAT job and the payloads
#   23.3.2  L1FastJet: the pileup offset
#   23.3.3  L2Relative and L3Absolute: the response
#   23.3.4  PUPPI jets
# Made by (CMSSW_15_0_5):
#   patJetCorrFactors, patJetCorrFactorsPuppi (PhysicsTools/PatAlgos/python/recoLayer0/jetCorrFactors_cfi.py)
#   slimmedJets, slimmedJetsPuppi
#   the payloads JetCorrectorParametersCollection AK4PFchs and AK4PFPuppi of the global tag
#     150X_mcRun3_2025_realistic_v1
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# The job (planned): cmsDriver step7 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM ->
#   out/step7_MINIAOD_23_JEC.root
#   the PAT part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in relval_steps.py), run here on the RECO
#   file of 14: the jet corrections are applied by PAT, so the MiniAOD job belongs to the first chapter whose products
#   it makes; 24-28 read its file
# Output in test/23_JEC/out/ (planned):
#   step7_MINIAOD_23_JEC.root, .log, _cfg.driver.log    the PAT job (read by 24-28)
#   jec_23_JEC.log, jec_23_JEC.pdf + PNG
#   ledger_23_JEC.txt
# Analyzer (planned): plugins/JECAnalyzer.cc: the factors level by level (FactorizedJetCorrector, as in 13)
set -euo pipefail
CHAPTER=23_JEC
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the job, as in run_13_HLT.sh:
# cfg=$CHDIR/step7_MINIAOD_${CHAPTER}_cfg.py
# out=step7_MINIAOD_${CHAPTER}.root
# run_driver "$cfg" "$OUT/step7_MINIAOD_${CHAPTER}.log" step7 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
#   --geometry "$GEOMETRY" -n -1 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM \
#   --fileout "file:$out" --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
