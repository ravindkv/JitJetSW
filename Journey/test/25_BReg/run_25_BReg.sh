#!/usr/bin/env bash
# Chapter 25, BReg: the flavour-aware jet energy regression of UParT and ParticleNet: the visible correction and the
# neutrino correction.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds energy (E+). Layout of doc/chapter/chapter_25_BReg.tex: the five sections of Rule B, B3 in one
# subsection per ingredient.
# The ingredients (subsections of B3):
#   25.3.1  What the jet is missing
#   25.3.2  The regression of UParT and ParticleNet
#   25.3.3  The numbers of our two jets
# Made by (CMSSW_15_0_5):
#   pfUnifiedParticleTransformerAK4JetTags: ptcorr, ptnu, ptreslow, ptreshigh
#   pfParticleNetFromMiniAODAK4PuppiCentralJetTags, pfParticleNetFromMiniAODAK4PuppiForwardJetTags: ptcorr, ptnu
#   the NanoAOD variables UParTAK4RegPtRawCorr, UParTAK4RegPtRawCorrNeutrino, PNetRegPtRawCorr,
#     PNetRegPtRawCorrNeutrino (PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/23_JEC/out/step7_MINIAOD_23_JEC.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/25_BReg/out/ (planned):
#   breg_25_BReg.log, breg_25_BReg.pdf + PNG
#   ledger_25_BReg.txt
# Analyzer (planned): plugins/BRegAnalyzer.cc
set -euo pipefail
CHAPTER=25_BReg
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 23_JEC step7_MINIAOD_23_JEC.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
