#!/usr/bin/env bash
# Chapter 16, Track: the offline tracking: the pixel and strip hits, the iterative track finding and the track
# selection (generalTracks).
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step, the energy unchanged (E0). Layout of doc/chapter/chapter_16_Track.tex: B1, B2,
# one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a
# keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  clusters and hits
#   step 2  one iteration, from seed to track
#   step 3  the iterations and the merged collection
#   step 4  the tracks of our jets and the truth
# Made by (CMSSW_15_0_5):
#   siPixelClusters (RecoLocalTracker/SiPixelClusterizer/python/SiPixelClusterizer_cfi.py), siPixelRecHits
#   siStripClusters (RecoLocalTracker/SiStripClusterizer/python/DefaultClusterizer_cff.py), siStripMatchedRecHits
#   the iterations of RecoTracker/IterativeTracking/python/iterativeTkConfig.py (_iterations_trackingPhase1:
#     InitialStep, LowPtQuadStep, HighPtTripletStep, LowPtTripletStep, DetachedQuadStep, DetachedTripletStep,
#     PixelPairStep, MixedTripletStep, PixelLessStep, TobTecStep, JetCoreRegionalStep) and the muon-seeded steps
#   generalTracks
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/16_Track/out/ (planned):
#   reco_16_Track.log, reco_16_Track.pdf + PNG
#   ledger_16_Track.txt
# Analyzer (planned): plugins/RecoTrackAnalyzer.cc, with the TrackingParticle association
set -euo pipefail
CHAPTER=16_Track
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
