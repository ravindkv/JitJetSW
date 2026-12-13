#!/usr/bin/env bash
# Chapter 20, PFBlock: the elements of particle flow (tracks, GSF tracks, superclusters, clusters of chapter 19), the
# links between them and the blocks they make. A reconstruction-step chapter (Rule L1: the layout of a checkpoint
# chapter, Rule G, for a stage that neither changes the energy nor decides whether the event is kept). Kind of stage: E0.
# The steps of doc/chapter/chapter_20_PFBlock.tex:
#   step 1  the elements              particleFlowBlock: the importers (GeneralTracksImporter with the pT-resolution
#                                     test of PFTrackAlgoTools, GSF, conversions, nuclear interactions, superclusters,
#                                     the clusters of chapter 19); pfTrack: the tracks extrapolated to the calorimeters
#   step 2  the links                 the linkers (linkDefinitions): track-ECAL at ECALShowerMax and track-HCAL at the
#                                     HCAL entrance and exit (KD-trees, the cell envelopes), HF_EM-HF_HAD, preshower-ECAL,
#                                     GSF, brems, ECAL-HCAL only beyond |eta| = 2.5
#   step 3  the blocks                PFBlockAlgo: the elements joined through their links (union-find), the distance of
#                                     every link stored in the block
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root and the cell dump
# of chapter 15 (the positions of the crystals and cells, for the pages); the track dump of chapter 17 (the collision of
# each track: its truth).
# The blocks are made in the offline reconstruction, ONE cmsRun job run in chapter 15. The extrapolated tracks (pfTrack)
# are not kept in the RECO file: a small job of this chapter (pfTracks_20_PFBlock_cfg.py) runs PFTrackProducer again on
# the products of the RECO job (pinned to ::RECO); pfBlocks_20_PFBlock.py checks that its tracks are those of the blocks.
# Output in test/20_PFBlock/out/:
#   pftrack_20_PFBlock.root, .log    pfTracks_20_PFBlock_cfg.py: pfTrack20 (reco::PFRecTrack: the trajectory points)
#   params_20_PFBlock.txt            the effective parameters of the modules (recoParams.py)
#   pfblocks_20_PFBlock.txt, ledger_20_PFBlock.txt   the numbers of the steps and the ledger (pfBlocks_20_PFBlock.py)
#   block_20_PFBlock.pdf, block_20_PFBlock_<page>_run1_event1.png
#                                    the pages (blockPages_20_PFBlock.py): elements, links, blocks, hf, sizes, etaphi
set -euo pipefail
CHAPTER=20_PFBlock
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
cells=$(jitjet_prev 15_CaloHit dump_15_CaloHit.root)
truth=$(jitjet_prev 17_Vertex dump_17_Vertex.root)
echo "  input (Rule E): $input"
echo "  cells (chapter 15): $cells"
echo "  truth of the tracks (chapter 17): $truth"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

run_cmsrun "$CHDIR/pfTracks_${CHAPTER}_cfg.py" "$OUT/pftrack_${CHAPTER}.log" inputFiles="file:$input" \
  outputFile="pftrack_${CHAPTER}.root" eventsToProcess="$EVENT"
python3 "$COMMON/recoParams.py" "$cfg" particleFlowBlock pfTrack pfTrackElec pfConversions pfDisplacedTrackerVertex \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/pfBlocks_${CHAPTER}.py" "$input" "$OUT/pftrack_${CHAPTER}.root" "$OUT/ledger_${CHAPTER}.txt" "$truth" \
  > "$OUT/pfblocks_${CHAPTER}.txt" 2> "$OUT/pfblocks_${CHAPTER}.log" \
  || { tail -20 "$OUT/pfblocks_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "block_${CHAPTER}_*.png" -delete
python3 "$CHDIR/blockPages_${CHAPTER}.py" "$input" "$OUT/pftrack_${CHAPTER}.root" "$cells" "$OUT/block_${CHAPTER}.pdf" \
  "chapter 20: the PF blocks|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/block_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/block_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/block_${CHAPTER}.log"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: pfblocks_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: block_${CHAPTER}.pdf"
