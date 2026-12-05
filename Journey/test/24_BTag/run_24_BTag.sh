#!/usr/bin/env bash
# Chapter 24, BTag: b tagging: the impact parameters, the secondary vertices and the neural networks (DeepJet,
# ParticleNet, UParT).
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step with a decision, the energy unchanged (R0). Layout of
# doc/chapter/chapter_24_BTag.tex: B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G)
# for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  the tracks that miss the vertex
#   step 2  the secondary vertices
#   step 3  the networks
#   step 4  the decision
# Made by (CMSSW_15_0_5):
#   inclusiveCandidateVertexFinder, inclusiveCandidateSecondaryVertices
#     (RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py)
#   pfDeepFlavourJetTags (RecoBTag/ONNXRuntime/python/pfDeepFlavour_cff.py)
#   pfParticleNetFromMiniAODAK4PuppiCentralJetTags (pfParticleNetFromMiniAODAK4_cff.py)
#   pfUnifiedParticleTransformerAK4JetTags (pfUnifiedParticleTransformerAK4_cff.py)
#   patJetFlavourAssociation (PhysicsTools/PatAlgos/python/mcMatchLayer0/jetFlavourId_cff.py): the hadron flavour from
#     ghost B hadrons
# ONE sample: the mixed event (Rule H). Input (Rule E): test/23_JEC/out/step7_MINIAOD_23_JEC.root,
#   test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/24_BTag/out/ (planned):
#   btag_24_BTag.log, btag_24_BTag.pdf + PNG
#   ledger_24_BTag.txt
# Analyzer (planned): plugins/BTagAnalyzer.cc
set -euo pipefail
CHAPTER=24_BTag
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 23_JEC step7_MINIAOD_23_JEC.root)
echo "  input (Rule E): $input"
input2=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input2"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
