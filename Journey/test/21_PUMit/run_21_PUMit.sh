#!/usr/bin/env bash
# Chapter 21, PUMit: pileup mitigation: CHS removes the charged particles of the other vertices, PUPPI weights every
# particle.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_21_PUMit.tex: the five sections of Rule B, B3 in
# one subsection per ingredient.
# The ingredients (subsections of B3):
#   21.3.1  The pileup in our jets
#   21.3.2  Charged-hadron subtraction (CHS)
#   21.3.3  PUPPI: a weight for every particle
#   21.3.4  CHS and PUPPI side by side
# Made by (CMSSW_15_0_5):
#   pfNoPileUpJME (CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py) with primaryVertexAssociationJME (16)
#   puppi (CommonTools/PileupAlgos/python/Puppi_cff.py)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/21_PUMit/out/ (planned):
#   pu_21_PUMit.log, pu_21_PUMit.pdf + PNG
#   ledger_21_PUMit.txt
# Analyzer (planned): plugins/PUMitAnalyzer.cc
set -euo pipefail
CHAPTER=21_PUMit
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
