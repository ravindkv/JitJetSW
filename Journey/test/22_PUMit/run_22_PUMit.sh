#!/usr/bin/env bash
# Chapter 22, PUMit: pileup mitigation on the particle-flow candidates of chapter 21: CHS removes the charged hadrons of
# the other vertices, PUPPI gives every particle a weight. Kind of stage: removes much energy (E--). Layout of
# doc/chapter/chapter_22_PUMit.tex: the five sections of Rule B, B3 in one subsection per ingredient (Rule L2):
#   22.3.1  The pileup in our jets                 the charged hadrons of the cones by their collision (truth); rho
#   22.3.2  Charged-hadron subtraction (CHS)       pfPileUpJME (PFPileUpAlgo) on goodOfflinePrimaryVertices
#   22.3.3  PUPPI: a weight for every particle     puppi (PuppiProducer): the class of each particle, alpha, the median
#                                                  and RMS of the pileup, the weight and its cuts
#   22.3.4  CHS and PUPPI side by side             the ledger and the jets ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi
# Made by (CMSSW_15_0_5): goodOfflinePrimaryVertices, particleFlowPtrs, pfPileUpJME, pfNoPileUpJME
#   (CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py), puppi (CommonTools/PileupAlgos/python/Puppi_cff.py).
#   In 2025 neither reads primaryVertexAssociationJME (chapter 17): useVertexAssociation = False in both.
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root; the track dump
# of chapter 17 (the truth of the tracks).
# The modules run in the offline reconstruction, ONE cmsRun job run in chapter 15. The RECO file keeps the PUPPI weights
# and the jets, not the CHS candidates nor the diagnostics of PUPPI: a small job of this chapter (pumit_22_PUMit_cfg.py)
# runs the same modules again on the RECO file, with puppiDiagnostics = True, and clusters the CHS and PUPPI jets again
# (puMit_22_PUMit.py checks that weights and jets are those of the RECO job).
# Output in test/22_PUMit/out/:
#   pumit_22_PUMit.root, .log         pumit_22_PUMit_cfg.py (process PU22): CHS, PUPPI with its diagnostics, the jets
#   params_22_PUMit.txt               the effective parameters of the modules (recoParams.py)
#   pumit_22_PUMit.txt, ledger_22_PUMit.txt, cands_22_PUMit.txt
#                                     the numbers of the ingredients, the ledger, and the table of every candidate
#   pu_22_PUMit.pdf, pu_22_PUMit_<page>_run1_event1.png
#                                     the pages (puPages_22_PUMit.py): zview, chs, alpha, weights, hf, etaphi
set -euo pipefail
CHAPTER=22_PUMit
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
truth=$(jitjet_prev 17_Vertex dump_17_Vertex.root)
echo "  input (Rule E): $input"
echo "  truth of the tracks (chapter 17): $truth"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

run_cmsrun "$CHDIR/pumit_${CHAPTER}_cfg.py" "$OUT/pumit_${CHAPTER}.log" inputFiles="file:$input" \
  outputFile="pumit_${CHAPTER}.root" eventsToProcess="$EVENT"
python3 "$COMMON/recoParams.py" "$cfg" goodOfflinePrimaryVertices particleFlowPtrs pfPileUpJME pfNoPileUpJME puppi \
  ak4PFJetsCHS ak4PFJetsPuppi > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" \
  || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/puMit_${CHAPTER}.py" "$input" "$OUT/pumit_${CHAPTER}.root" "$truth" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/pumit_${CHAPTER}.txt" 2> "$OUT/pumit_${CHAPTER}.err" || { tail -20 "$OUT/pumit_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "pu_${CHAPTER}_*.png" -delete
python3 "$CHDIR/puPages_${CHAPTER}.py" "$input" "$OUT/cands_${CHAPTER}.txt" "$OUT/pu_${CHAPTER}.pdf" \
  "chapter 22: pileup mitigation|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/pu_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/pu_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/pu_${CHAPTER}.log"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: pumit_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: pu_${CHAPTER}.pdf"
