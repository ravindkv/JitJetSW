#!/usr/bin/env bash
# Chapter 28, MiniAOD: the PAT objects and the slimming: packed PF candidates, slimmed jets and MET, pruned generator
# particles.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_28_MiniAOD.tex: the five sections of Rule B, B3 in
# one subsection per ingredient.
# The ingredients (subsections of B3):
#   28.3.1  The event content
#   28.3.2  Packed PF candidates
#   28.3.3  Slimmed jets, MET and the generator
# Made by (CMSSW_15_0_5):
#   packedPFCandidates (PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py)
#   slimmedJets, slimmedJetsPuppi (the cuts of selectedPatJets, selectedPatJetsPuppi in
#     PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py)
#   slimmedMETs, prunedGenParticles, packedGenParticles, slimmedGenJets
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root,
#   test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 24; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/28_MiniAOD/out/ (planned):
#   mini_28_MiniAOD.log, mini_28_MiniAOD.pdf + PNG
#   ledger_28_MiniAOD.txt
# Analyzer (planned): plugins/MiniAODAnalyzer.cc: RECO and MiniAOD side by side
set -euo pipefail
CHAPTER=28_MiniAOD
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
input2=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input2"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
