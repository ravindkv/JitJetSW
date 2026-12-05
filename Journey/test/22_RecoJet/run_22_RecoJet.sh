#!/usr/bin/env bash
# Chapter 22, RecoJet: anti-kT jets of the PF candidates (PF, CHS, PUPPI), the jet areas and the energy density rho.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step, the energy unchanged (R0). Layout of doc/chapter/chapter_22_RecoJet.tex: B1,
# B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a
# keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  anti-kT, R = 0.4
#   step 2  jet areas and rho
#   step 3  our two jets and their generator jets
# Made by (CMSSW_15_0_5):
#   ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi (RecoJets/JetProducers/python/ak4PFJets_cfi.py; PFJetParameters_cfi.py:
#     jetPtMin 5 GeV, doAreaFastjet, Rho_EtaMax 4.4)
#   fixedGridRhoFastjetAll (fixedGridRhoProducerFastjet_cfi.py)
#   ak8PFJetsPuppi; ak4CaloJets (RecoJets/Configuration/python/RecoJets_cff.py) for the comparison with 13
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/22_RecoJet/out/ (planned):
#   jet_22_RecoJet.log, jet_22_RecoJet.pdf + PNG
#   ledger_22_RecoJet.txt
# Analyzer (planned): plugins/RecoJetAnalyzer.cc
set -euo pipefail
CHAPTER=22_RecoJet
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
