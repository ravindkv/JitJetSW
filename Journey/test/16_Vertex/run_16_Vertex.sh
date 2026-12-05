#!/usr/bin/env bash
# Chapter 16, Vertex: the beam spot, the primary vertices, the choice of the leading vertex and the association of
# tracks to vertices.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step with a decision, the energy unchanged (R0). Layout of
# doc/chapter/chapter_16_Vertex.tex: B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G)
# for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  the beam spot
#   step 2  the tracks clustered in z
#   step 3  the vertex fit
#   step 4  the leading vertex and the tracks it owns
# Made by (CMSSW_15_0_5):
#   offlineBeamSpot (global tag, BeamSpotObjectsRcd)
#   offlinePrimaryVertices (RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py: track selection,
#     deterministic annealing in z, adaptive vertex fitter), offlinePrimaryVerticesWithBS
#   primaryVertexAssociationJME (CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py), used by CHS and PUPPI in 21
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/16_Vertex/out/ (planned):
#   reco_16_Vertex.log, reco_16_Vertex.pdf + PNG
#   ledger_16_Vertex.txt
# Analyzer (planned): plugins/RecoVertexAnalyzer.cc, with the true collision vertices
set -euo pipefail
CHAPTER=16_Vertex
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
