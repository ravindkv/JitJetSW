#!/usr/bin/env bash
# Chapter 16, Track: the offline tracking: the pixel and strip clusters, the iterative track finding and the track
# selection (generalTracks). A reconstruction-step chapter (Rule L1: the layout of a checkpoint chapter, Rule G,
# for a stage that neither changes the energy nor decides whether the event is kept). Kind of stage: E0.
# The steps of doc/chapter/chapter_16_Track.tex:
#   step 1  clusters and hits                         siPixelClustersPreSplitting, siPixelClusters, siStripClusters,
#                                                     siPixelRecHits, siStripMatchedRecHits
#   step 2  one iteration, from seed to track         initialStep: regions, CA quadruplets, seeds, mkFit, the Kalman fit,
#                                                     the DNN classifier (TrackTfClassifier)
#   step 3  the iterations and the merged collection  the eleven iterations of iterativeTkConfig.py (2025: with
#                                                     displacedRegionalStep), the masks, earlyGeneralTracks,
#                                                     the duplicate merging, generalTracks
#   step 4  the tracks of our jets and the truth      quickTrackAssociatorByHits: efficiency, fakes, duplicates; the jets
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root.
# No job of its own: the offline reconstruction is ONE cmsRun job (RAW2DIGI,L1Reco,RECO,RECOSIM), run in chapter 15;
# this chapter explains the part of it that makes the tracks, on that file.
# Output in test/16_Track/out/:
#   dump_16_Track.root, .log        plugins/RecoDump.cc (test/common/recoDump_cfg.py, doTracker, doTracks): the clusters
#                                   with their TrackingParticle (ClusterTPAssociation) and the iterations that mask them,
#                                   the tracks of generalTracks with their TrackingParticle and hits, the charged in-time
#                                   TrackingParticles with their track (quickTrackAssociatorByHits)
#   params_16_Track.txt             the effective parameters of the modules of the steps (recoParams.py)
#   tracks_16_Track.txt, ledger_16_Track.txt   the numbers of the steps and the ledger (tracks_16_Track.py, FWLite)
#   track_16_Track.pdf, track_16_Track_<page>_run1_event1.png
#                                   the pages (trackPages_16_Track.py): clusters, followed, iterations, bjet, etaphi
set -euo pipefail
CHAPTER=16_Track
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

run_cmsrun "$COMMON/recoDump_cfg.py" "$OUT/dump_${CHAPTER}.log" inputFiles="file:$input" outputFile="dump_${CHAPTER}.root" \
  globalTag="$CONDITIONS" era="$ERA" eventsToProcess="$EVENT" doTracker=1 doTracks=1
python3 "$COMMON/recoParams.py" "$cfg" siPixelClustersPreSplitting siPixelClusters siPixelRecHits siStripClusters \
  siStripMatchedRecHits trackerClusterCheck initialStepSeedLayers initialStepTrackingRegions initialStepHitDoublets \
  initialStepHitQuadruplets initialStepSeeds initialStepTrackCandidatesMkFit initialStepTrackCandidates initialStepTracks \
  initialStep lowPtQuadStepClusters lowPtQuadStepTrackingRegions highPtTripletStepTrackingRegions \
  lowPtTripletStepTrackingRegions detachedQuadStepTrackingRegions detachedTripletStepTrackingRegions \
  pixelPairStepTrackingRegions mixedTripletStepTrackingRegionsA pixelLessStepTrackingRegions tobTecStepTrackingRegionsPair \
  jetsForCoreTracking displacedRegionalStepSeeds earlyGeneralTracks preDuplicateMergingGeneralTracks \
  duplicateTrackCandidates duplicateTrackClassifier generalTracks > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" \
  || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/tracks_${CHAPTER}.py" "$input" "$OUT/dump_${CHAPTER}.root" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/tracks_${CHAPTER}.txt" 2> "$OUT/tracks_${CHAPTER}.log" || { tail -20 "$OUT/tracks_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "track_${CHAPTER}_*.png" -delete
python3 "$CHDIR/trackPages_${CHAPTER}.py" "$input" "$OUT/dump_${CHAPTER}.root" "$OUT/track_${CHAPTER}.pdf" \
  "chapter 16: the tracks|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/track_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/track_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/track_${CHAPTER}.log"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: tracks_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: track_${CHAPTER}.pdf"
