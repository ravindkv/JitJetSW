#!/usr/bin/env bash
# Chapter 17, Lepton: muons (standalone, global, tracker), ECAL superclusters, GSF electron tracks and conversions.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step, the energy unchanged (R0). Layout of doc/chapter/chapter_17_Lepton.tex: B1,
# B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a
# keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  muon chambers: segments and standalone muons
#   step 2  global and tracker muons
#   step 3  ECAL superclusters
#   step 4  GSF tracks and conversions
# Made by (CMSSW_15_0_5):
#   dt4DSegments, cscSegments, rpcRecHits, gemRecHits, standAloneMuons, globalMuons
#   muons1stStep (RecoMuon/MuonIdentification/python/muons1stStep_cfi.py)
#   particleFlowSuperClusterECAL (RecoEcal/EgammaClusterProducers/python/particleFlowSuperClusterECAL_cfi.py, the
#     mustache)
#   electronGsfTracks, conversions; the final gedGsfElectrons (gedGsfElectrons_cfi.py) come with particle flow (20)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/17_Lepton/out/ (planned):
#   reco_17_Lepton.log, reco_17_Lepton.pdf + PNG
#   ledger_17_Lepton.txt
# Analyzer (planned): plugins/RecoLeptonAnalyzer.cc
set -euo pipefail
CHAPTER=17_Lepton
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
