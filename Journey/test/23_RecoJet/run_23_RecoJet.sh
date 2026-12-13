#!/usr/bin/env bash
# Chapter 23, RecoJet: the particles clustered into jets: anti-kT jets of the PF candidates (PF, CHS, PUPPI), the jet
# areas and the energy density rho, the other jets of the RECO job (calorimeter, track, AK8), and our two jets against
# their generator jets. Kind of stage: a reconstruction step, the energy unchanged (E0). Layout of
# doc/chapter/chapter_23_RecoJet.tex: B1, B2, one section per step, B4, B5 (Rule L1):
#   step 1  anti-kT, R = 0.4                       ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi (FastjetJetProducer)
#   step 2  jet areas and rho                      the ghosts of FastJet; fixedGridRhoFastjetAll and its siblings
#   step 3  the other jets of the RECO job         ak4CaloJets (towerMaker), ak4TrackJets, ak8PFJetsPuppi (+ soft drop)
#   step 4  our two jets and their generator jets  the matching, the raw response, the composition; pileup jets
# Made by (CMSSW_15_0_5): RecoJets/JetProducers/python/ak4PFJets_cfi.py, PFJetParameters_cfi.py (jetPtMin 5 GeV,
#   doAreaFastjet, Ghost_EtaMax 5, GhostArea 0.01), ak4CaloJets_cfi.py, ak8PFJets_cfi.py,
#   RecoJets/JetProducers/python/fixedGridRhoProducerFastjet_cfi.py, RecoJets/Configuration/python/RecoPFJets_cff.py.
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root.
# The jets are made in the offline reconstruction, ONE cmsRun job run in chapter 15. A small job of this chapter
# (jets_23_RecoJet_cfg.py) clusters the AK4 jets again with jetPtMin = 0, to show that every candidate ends in one jet
# (the jets above the cuts of the RECO job are those of the RECO file).
# Output in test/23_RecoJet/out/:
#   jets_23_RecoJet.root, .log        jets_23_RecoJet_cfg.py (process JET23): the AK4 PF, CHS, PUPPI and calo jets, jetPtMin 0
#   params_23_RecoJet.txt             the effective parameters of the modules (recoParams.py)
#   recojets_23_RecoJet.txt, ledger_23_RecoJet.txt, jets_23_RecoJet.txt
#                                     the numbers of the steps, the ledger, and the table of jets, candidates, cells, towers
#   jet_23_RecoJet.pdf, jet_23_RecoJet_<page>_run1_event1.png
#                                     the pages (jetPages_23_RecoJet.py): bjet, ptmin, rho, calo, response, etaphi
set -euo pipefail
CHAPTER=23_RecoJet
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

run_cmsrun "$CHDIR/jets_${CHAPTER}_cfg.py" "$OUT/jets_${CHAPTER}.log" inputFiles="file:$input" \
  outputFile="jets_${CHAPTER}.root" eventsToProcess="$EVENT"
python3 "$COMMON/recoParams.py" "$cfg" ak4PFJets ak4PFJetsCHS ak4PFJetsPuppi ak4CaloJets ak4TrackJets ak8PFJetsPuppi \
  ak8PFJetsPuppiSoftDrop fixedGridRhoFastjetAll fixedGridRhoFastjetCentral fixedGridRhoFastjetCentralChargedPileUp \
  fixedGridRhoFastjetCentralNeutral fixedGridRhoFastjetAllCalo fixedGridRhoAll towerMaker \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/recoJets_${CHAPTER}.py" "$input" "$OUT/jets_${CHAPTER}.root" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/recojets_${CHAPTER}.txt" 2> "$OUT/recojets_${CHAPTER}.err" \
  || { tail -20 "$OUT/recojets_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "jet_${CHAPTER}_*.png" -delete
python3 "$CHDIR/jetPages_${CHAPTER}.py" "$input" "$OUT/jets_${CHAPTER}.txt" "$OUT/jet_${CHAPTER}.pdf" \
  "chapter 23: the jets|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/jet_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/jet_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/jet_${CHAPTER}.log"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: recojets_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: jet_${CHAPTER}.pdf"
