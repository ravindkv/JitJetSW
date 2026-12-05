#!/usr/bin/env bash
# Chapter 26, MET: the missing transverse momentum of PF and PUPPI, the Type-1 correction and the MET filters.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_26_MET.tex: the five sections of Rule B,
# B3 in one subsection per ingredient.
# The ingredients (subsections of B3):
#   26.3.1  Raw MET: minus the sum of all particles
#   26.3.2  PUPPI MET
#   26.3.3  Type-1: the jet corrections propagated
#   26.3.4  MET filters
# Made by (CMSSW_15_0_5):
#   pfMet (RecoMET/Configuration/python/RecoPFMET_cff.py), genMetTrue (RecoMET/METProducers/python/genMetTrue_cfi.py)
#   slimmedMETs, slimmedMETsPuppi; the Type-1 correction (PhysicsTools/PatUtils/python/patPFMETCorrections_cff.py)
#   the MET filters (RecoMET/METFilters/python/metFilters_cff.py)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/23_JEC/out/step7_MINIAOD_23_JEC.root,
#   test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/26_MET/out/ (planned):
#   met_26_MET.log, met_26_MET.pdf + PNG
#   ledger_26_MET.txt
# Analyzer (planned): plugins/METAnalyzer.cc
set -euo pipefail
CHAPTER=26_MET
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 23_JEC step7_MINIAOD_23_JEC.root)
echo "  input (Rule E): $input"
input2=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input2"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
