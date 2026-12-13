#!/usr/bin/env bash
# Chapter 21, PFCand: the particle-flow algorithm turns the blocks of chapter 20 into candidates: muons and electrons
# first, then charged hadrons (the track replaces the calorimeter), the hadron calibration, and photons and neutral
# hadrons from what the tracks do not explain; the HF towers become candidates of their own. Kind of stage: adds and
# removes energy (E+-). Layout of doc/chapter/chapter_21_PFCand.tex: the five sections of Rule B, B3 in one subsection
# per ingredient (Rule L2):
#   21.3.1  Muons and electrons first              PFMuonAlgo (muons1stStep), particleFlowEGamma + PFEGammaFilters
#   21.3.2  Charged hadrons: the track replaces    PFAlgo::createCandidatesHCAL: the momenta against the calibrated
#           the calorimeter                        calorimeter energy; rejectTracks_Step45, rejectTracks_Bad
#   21.3.3  The calibration of the hadron energy   PFEnergyCalibration::energyEmHad with the payload PFCalibrationRcd
#   21.3.4  Photons and neutral hadrons: the       the excess over the tracks, and the clusters without a track
#           excess
#   21.3.5  HF candidates                          one candidate per HF tower (calibHF_use = False)
# Made by (CMSSW_15_0_5): particleFlowTmp (PFProducer), particleFlow (PFLinker), particleFlowEGamma, gedGsfElectrons,
#   gedPhotons; the hadron calibration from the global tag (useCalibrationsFromDB = True).
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root; the extrapolated
# tracks of chapter 20 (pftrack_20_PFBlock.root: the blocks are rebuilt in python with the code of chapter 20) and the
# track dump of chapter 17 (the truth of the tracks).
# The candidates are made in the offline reconstruction, ONE cmsRun job run in chapter 15: no job of its own. The
# payload of the hadron calibration is dumped with conddb (the tag of PFCalibrationRcd in the global tag of the job)
# and evaluated in python by calibFunctions_21_PFCand.py, which redoes PFEnergyCalibration::energyEmHad and checks it
# against the neutral hadrons of the event.
# Output in test/21_PFCand/out/:
#   params_21_PFCand.txt              the effective parameters of the modules (recoParams.py)
#   pfcalib_21_PFCand.xml, .log       the payload of PFCalibrationRcd (conddb dump)
#   calibfunc_21_PFCand.txt           the calibration functions and the check against the job (calibFunctions)
#   pfcands_21_PFCand.txt, ledger_21_PFCand.txt, balance_21_PFCand.txt, calib_21_PFCand.txt
#                                     the numbers of the ingredients, the ledger, and the tables of two pages
#   cand_21_PFCand.pdf, cand_21_PFCand_<page>_run1_event1.png
#                                     the pages (candPages_21_PFCand.py): types, bjet, balance, calib, hf, etaphi
set -euo pipefail
CHAPTER=21_PFCand
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
pftrack=$(jitjet_prev 20_PFBlock pftrack_20_PFBlock.root)
truth=$(jitjet_prev 17_Vertex dump_17_Vertex.root)
echo "  input (Rule E): $input"
echo "  extrapolated tracks (chapter 20): $pftrack"
echo "  truth of the tracks (chapter 17): $truth"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

python3 "$COMMON/recoParams.py" "$cfg" particleFlowTmp particleFlow particleFlowEGamma gedGsfElectrons gedPhotons \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }

# the payload of the hadron calibration: global tag -> tag of PFCalibrationRcd -> payload hash -> XML
gt=$CONDITIONS
[[ $gt == auto:* ]] && gt=$(python3 -c "from Configuration.AlCa.autoCond import autoCond; print(autoCond['${gt#auto:}'])")
tag=$(conddb --nocolors list "$gt" 2>/dev/null | awk '$1 == "PFCalibrationRcd" && $2 == "-" {print $3}')
hash=$(conddb --nocolors list "$tag" 2>/dev/null | awk '$4 ~ /^[0-9a-f]{40}$/ {h = $4} END {print h}')
[[ -n $tag && -n $hash ]] || { echo "no PFCalibrationRcd payload found for $gt" >&2; exit 1; }
echo "  hadron calibration: $gt -> $tag -> $hash"
{ echo "global tag $gt, tag $tag, payload $hash"; conddb --nocolors dump "$hash" 2>&1 >"$OUT/pfcalib_${CHAPTER}.xml"; } \
  > "$OUT/pfcalib_${CHAPTER}.log"
python3 "$CHDIR/calibFunctions_${CHAPTER}.py" "$OUT/pfcalib_${CHAPTER}.xml" "$input" > "$OUT/calibfunc_${CHAPTER}.txt" \
  2>&1 || { tail -20 "$OUT/calibfunc_${CHAPTER}.txt" >&2; exit 1; }

python3 "$CHDIR/pfCands_${CHAPTER}.py" "$input" "$pftrack" "$truth" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/pfcands_${CHAPTER}.txt" 2> "$OUT/pfcands_${CHAPTER}.log" \
  || { tail -20 "$OUT/pfcands_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "cand_${CHAPTER}_*.png" -delete
python3 "$CHDIR/candPages_${CHAPTER}.py" "$input" "$OUT/pfcalib_${CHAPTER}.xml" "$OUT/balance_${CHAPTER}.txt" \
  "$OUT/calib_${CHAPTER}.txt" "$OUT/cand_${CHAPTER}.pdf" \
  "chapter 21: the PF candidates|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/cand_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/cand_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/cand_${CHAPTER}.log"
tail -1 "$OUT/calibfunc_${CHAPTER}.txt"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: pfcands_${CHAPTER}.txt, calibfunc_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: cand_${CHAPTER}.pdf"
