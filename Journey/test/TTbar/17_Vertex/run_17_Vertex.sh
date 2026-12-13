#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 17, Vertex: the primary vertices (offlinePrimaryVertices), vertex 0 and the
# tracks it owns. The vertices are made by the job of 15_CaloHit (step7_RECO_15_CaloHit.root); which vertex owns which
# track is computed inside the sorter and not kept, so this stop runs the small job of the bbbar book,
# test/17_Vertex/vertexAssoc_17_Vertex_cfg.py, on that file: the sorter again (pvRECO: the score of each vertex, the
# vertex and quality of each track) and the association of the jet and MET group (pvJME: the rules that CHS and PUPPI
# apply to the charged particles, chapter 22).
# The jets of the stop, built by test/30_TTbar: anti-kT R = 0.4 of the tracks that the JME association gives to vertex 0
# (trackRefsForJetsBeforeSorting: high purity, pT > 0.3 GeV, near a vertex), the charged particles of the hard collision
# as CHS and PUPPI will see them. In this event vertex 0 is a pileup collision 0.64 mm from ours: the sorter gave it the
# displaced tracks of our b jets; the JME rules give it back the tracks of our vertex (rank 1, within 2 mm of vertex 0).
# Input (Rule E): test/TTbar/16_Track/out/note_16_Track.txt (the chain) and test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
# Output in test/TTbar/17_Vertex/out/: assoc_17_Vertex.root/.log (the small job), note_17_Vertex.txt (what the stop
# reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=17_Vertex
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 16_Track note_16_Track.txt > /dev/null
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
if (( RUN )); then
  run_cmsrun "$TEST/17_Vertex/vertexAssoc_17_Vertex_cfg.py" "$OUT/assoc_${CHAPTER}.log" inputFiles="file:$input" \
    outputFile="assoc_${CHAPTER}.root" eventsToProcess="$EVENT"
  [[ -s $OUT/assoc_${CHAPTER}.root ]] || { echo "No output produced: $OUT/assoc_${CHAPTER}.root" >&2; exit 1; }
fi
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): the vertices of $input, the association of assoc_${CHAPTER}.root"
  echo "the jets of the stop (30_TTbar): anti-kT R = 0.4 of the tracks that the JME association (pvJME) gives to vertex 0: the charged particles of the hard collision as CHS and PUPPI see them."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
