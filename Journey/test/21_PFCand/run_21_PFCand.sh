#!/usr/bin/env bash
# Chapter 21, PFCand: the particle-flow algorithm: muons, electrons, charged hadrons, photons and neutral hadrons, the
# hadron calibration.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_21_PFCand.tex: the five sections of Rule
# B, B3 in one subsection per ingredient.
# The ingredients (subsections of B3):
#   21.3.1  Muons and electrons first
#   21.3.2  Charged hadrons: the track replaces the calorimeter
#   21.3.3  The calibration of the hadron energy
#   21.3.4  Photons and neutral hadrons: the excess
#   21.3.5  HF candidates and the cleaning
# Made by (CMSSW_15_0_5):
#   particleFlowTmp (PFProducer, RecoParticleFlow/PFProducer/python/particleFlow_cff.py), particleFlow
#   gedGsfElectrons, gedPhotons
#   the hadron calibration (PFEnergyCalibration: the payload or the python, to be checked)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/21_PFCand/out/ (planned):
#   pf_21_PFCand.log, pf_21_PFCand.pdf + PNG
#   ledger_21_PFCand.txt
# Analyzer (planned): plugins/PFCandAnalyzer.cc
set -euo pipefail
CHAPTER=21_PFCand
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
