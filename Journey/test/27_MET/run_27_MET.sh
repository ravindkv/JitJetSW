#!/usr/bin/env bash
# Chapter 27, MET: the missing transverse momentum of PF and PUPPI, the Type-1 correction and the MET filters.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_27_MET.tex: the five sections of Rule B,
# B3 in one subsection per ingredient.
# The ingredients (subsections of B3):
#   27.3.1  Raw MET: minus the sum of all particles
#   27.3.2  PUPPI MET
#   27.3.3  Type-1: the jet corrections propagated
#   27.3.4  MET filters
# Made by (CMSSW_15_0_5):
#   pfMet (RecoMET/Configuration/python/RecoPFMET_cff.py), genMetTrue (RecoMET/METProducers/python/genMetTrue_cfi.py)
#   slimmedMETs, slimmedMETsPuppi; the Type-1 correction (PhysicsTools/PatUtils/python/patPFMETCorrections_cff.py)
#   the MET filters (RecoMET/METFilters/python/metFilters_cff.py)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root,
#   test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 24; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/27_MET/out/ (planned):
#   met_27_MET.log, met_27_MET.pdf + PNG
#   ledger_27_MET.txt
# Analyzer (planned): plugins/METAnalyzer.cc
set -euo pipefail
CHAPTER=27_MET
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
input2=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input2"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
