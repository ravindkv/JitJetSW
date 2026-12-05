#!/usr/bin/env bash
# Chapter 27, MiniAOD: the PAT objects and the slimming: packed PF candidates, slimmed jets and MET, pruned generator
# particles.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_27_MiniAOD.tex: the five sections of Rule B, B3 in
# one subsection per ingredient.
# The ingredients (subsections of B3):
#   27.3.1  The event content
#   27.3.2  Packed PF candidates
#   27.3.3  Slimmed jets, MET and the generator
# Made by (CMSSW_15_0_5):
#   packedPFCandidates (PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py)
#   slimmedJets, slimmedJetsPuppi (the cuts of selectedPatJets, selectedPatJetsPuppi in
#     PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py)
#   slimmedMETs, prunedGenParticles, packedGenParticles, slimmedGenJets
# ONE sample: the mixed event (Rule H). Input (Rule E): test/23_JEC/out/step7_MINIAOD_23_JEC.root,
#   test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/27_MiniAOD/out/ (planned):
#   mini_27_MiniAOD.log, mini_27_MiniAOD.pdf + PNG
#   ledger_27_MiniAOD.txt
# Analyzer (planned): plugins/MiniAODAnalyzer.cc: RECO and MiniAOD side by side
set -euo pipefail
CHAPTER=27_MiniAOD
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 23_JEC step7_MINIAOD_23_JEC.root)
echo "  input (Rule E): $input"
input2=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input2"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
