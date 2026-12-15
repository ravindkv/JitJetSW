#!/usr/bin/env bash
# Chapter 17, Vertex: the beam spot, the primary vertices, the choice of the leading vertex and the association of
# tracks to vertices. A reconstruction-step chapter (Rule L1: the layout of a checkpoint chapter, Rule G, for a stage
# that neither changes the energy nor decides whether the event is kept). Kind of stage: E0.
# The steps of doc/chapter/chapter_17_Vertex.tex:
#   step 1  the beam spot                        offlineBeamSpot (BeamSpotObjectsRcd of the global tag)
#   step 2  the tracks clustered in z            unsortedOfflinePrimaryVertices: the track selection (TkFilterParameters)
#                                                and the deterministic annealing in z (DA_vect)
#   step 3  the vertex fit                       the adaptive vertex fitter, with and without the beam spot
#                                                (offlinePrimaryVerticesWithBS); the vertices against the true collisions
#   step 4  the leading vertex and its tracks    offlinePrimaryVertices (RecoChargedRefCandidatePrimaryVertexSorter: the
#                                                score of each vertex) and the association of the tracks to the vertices
#                                                with the rules of primaryVertexAssociationJME (CHS and PUPPI, chapter 22)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root.
# The vertices are made in the offline reconstruction, ONE cmsRun job run in chapter 15. The RECO file keeps the score and the
# association, not the track list the sorter starts from (trackRefsForJetsBeforeSorting): a small job of this chapter (vertexAssoc_17_Vertex_cfg.py) runs the sorter again on
# the products of the RECO job (pinned to ::RECO), and checks that it gives the same sorted collection.
# Output in test/17_Vertex/out/:
#   dump_17_Vertex.root, .log       plugins/RecoDump.cc (test/common/recoDump_cfg.py, doTracks): the tracks of
#                                   generalTracks with their TrackingParticle (quickTrackAssociatorByHits): the collision
#                                   each track comes from
#   assoc_17_Vertex.root, .log      vertexAssoc_17_Vertex_cfg.py: pvRECO (the sorter of RECO: score, association),
#                                   goodOfflinePrimaryVertices, pvJME (the rules of primaryVertexAssociationJME)
#   params_17_Vertex.txt            the effective parameters of the modules (recoParams.py)
#   vertices_17_Vertex.txt, ledger_17_Vertex.txt   the numbers of the steps and the ledger (vertices_17_Vertex.py)
#   vertex_17_Vertex.pdf, vertex_17_Vertex_<page>_run1_event1.png
#                                   the pages (vertexPages_17_Vertex.py): beamspot, zview, zoom, match
set -euo pipefail
CHAPTER=17_Vertex
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

run_cmsrun "$COMMON/recoDump_cfg.py" "$OUT/dump_${CHAPTER}.log" inputFiles="file:$input" outputFile="dump_${CHAPTER}.root" \
  globalTag="$CONDITIONS" era="$ERA" eventsToProcess="$EVENT" doTracks=1
run_cmsrun "$CHDIR/vertexAssoc_${CHAPTER}_cfg.py" "$OUT/assoc_${CHAPTER}.log" inputFiles="file:$input" \
  outputFile="assoc_${CHAPTER}.root" eventsToProcess="$EVENT"
python3 "$COMMON/recoParams.py" "$cfg" offlineBeamSpot unsortedOfflinePrimaryVertices offlinePrimaryVertices \
  offlinePrimaryVerticesWithBS trackWithVertexRefSelectorBeforeSorting trackRefsForJetsBeforeSorting > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" \
  || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/recoParams.py" "$CHDIR/vertexAssoc_${CHAPTER}_cfg.py" goodOfflinePrimaryVertices pvJME \
  >> "$OUT/params_${CHAPTER}.txt" 2>> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/vertices_${CHAPTER}.py" "$input" "$OUT/dump_${CHAPTER}.root" "$OUT/assoc_${CHAPTER}.root" \
  "$OUT/ledger_${CHAPTER}.txt" > "$OUT/vertices_${CHAPTER}.txt" 2> "$OUT/vertices_${CHAPTER}.log" \
  || { tail -20 "$OUT/vertices_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "vertex_${CHAPTER}_*.png" -delete
python3 "$CHDIR/vertexPages_${CHAPTER}.py" "$input" "$OUT/dump_${CHAPTER}.root" "$OUT/assoc_${CHAPTER}.root" \
  "$OUT/vertex_${CHAPTER}.pdf" \
  "chapter 17: the vertices|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/vertex_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/vertex_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/vertex_${CHAPTER}.log"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: vertices_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: vertex_${CHAPTER}.pdf"
