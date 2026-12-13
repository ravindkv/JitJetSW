#!/usr/bin/env bash
# Chapter 18, Lepton: the muons (segments, standalone, global and tracker muons) and the electron candidates (ECAL
# superclusters, electron seeds, GSF tracks, conversions). A reconstruction-step chapter (Rule L1: the layout of a
# checkpoint chapter, Rule G, for a stage that neither changes the energy nor decides whether the event is kept).
# Kind of stage: E0.
# The steps of doc/chapter/chapter_18_Lepton.tex:
#   step 1  the muon chambers                    dt4DSegments, cscSegments, gemRecHits, rpcRecHits; standAloneMuons
#   step 2  global and tracker muons             globalMuons (tracker track + standalone track, refitted),
#                                                muons1stStep (MuonIdProducer: the tracker muons), muons (MuonProducer:
#                                                the identification bits); the truth of both halves (muonSimClassifier,
#                                                the TrackingParticle of the tracker track)
#   step 3  ECAL superclusters and seeds         particleFlowSuperClusterECAL (the mustache), ecalDrivenElectronSeeds
#                                                (H/E < 0.15, pixel hits matched to the supercluster),
#                                                trackerDrivenElectronSeeds (generalTracks that point at the ECAL)
#   step 4  GSF tracks and conversions           electronCkfTrackCandidates, electronGsfTracks, allConversions; the
#                                                electron of the B and its bremsstrahlung (Geant4)
# The final electrons, photons and particle-flow muons are made with particle flow (gedGsfElectrons, gedPhotons,
# chapter 21).
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root.
# No job of its own: the offline reconstruction is ONE cmsRun job, run in chapter 15; this chapter explains the part
# of it that makes its collections and analyses them on that file.
# Output in test/18_Lepton/out/:
#   dump_18_Lepton.root, .log       plugins/RecoDump.cc (test/common/recoDump_cfg.py, doTracks, doMuons): the tracks
#                                   with their TrackingParticle, the charged TrackingParticles of crossing 0, the muon
#                                   segments and hits (tree mu)
#   params_18_Lepton.txt            the effective parameters of the modules (recoParams.py)
#   leptons_18_Lepton.txt, ledger_18_Lepton.txt   the numbers of the steps and the ledger (leptons_18_Lepton.py)
#   lepton_18_Lepton.pdf, lepton_18_Lepton_<page>_run1_event1.png
#                                   the pages (leptonPages_18_Lepton.py): muon, brem, ecal
set -euo pipefail
CHAPTER=18_Lepton
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
cells=$(jitjet_prev 15_CaloHit dump_15_CaloHit.root)
echo "  input (Rule E): $input"
echo "  cells (chapter 15): $cells"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

run_cmsrun "$COMMON/recoDump_cfg.py" "$OUT/dump_${CHAPTER}.log" inputFiles="file:$input" outputFile="dump_${CHAPTER}.root" \
  globalTag="$CONDITIONS" era="$ERA" eventsToProcess="$EVENT" doTracks=1 doMuons=1
python3 "$COMMON/recoParams.py" "$cfg" dt4DSegments cscSegments standAloneMuons globalMuons muons1stStep muons \
  particleFlowSuperClusterECAL ecalDrivenElectronSeeds trackerDrivenElectronSeeds electronMergedSeeds \
  electronCkfTrackCandidates electronGsfTracks allConversions muonSimClassifier \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/leptons_${CHAPTER}.py" "$input" "$OUT/dump_${CHAPTER}.root" "$cells" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/leptons_${CHAPTER}.txt" 2> "$OUT/leptons_${CHAPTER}.log" || { tail -20 "$OUT/leptons_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "lepton_${CHAPTER}_*.png" -delete
python3 "$CHDIR/leptonPages_${CHAPTER}.py" "$input" "$OUT/dump_${CHAPTER}.root" "$cells" "$OUT/lepton_${CHAPTER}.pdf" \
  "chapter 18: the leptons|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/lepton_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/lepton_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/lepton_${CHAPTER}.log"
sed -n '/^-- 2/,$p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: leptons_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: lepton_${CHAPTER}.pdf"
