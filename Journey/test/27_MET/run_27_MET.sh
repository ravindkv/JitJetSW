#!/usr/bin/env bash
# Chapter 27, MET: the missing transverse momentum of PF and PUPPI, the Type-1 correction and the MET filters.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_27_MET.tex (Rule L2): the five sections of
# Rule B, B3 in one subsection per ingredient:
#   27.3.1  Raw MET: minus the sum of all particles   pfMet against genMetTrue; the candidates in groups
#   27.3.2  PUPPI MET                                 the weights of puppiNoLep in the sum; DeepMET
#   27.3.3  Type-1: the jet corrections propagated    the jets above 15 GeV, (L123 - L1) x raw; the variants
#   27.3.4  MET filters                               the 27 Flag_ paths of the PAT job; the ECAL laser filter again
# Made by (CMSSW_15_0_5):
#   pfMet, puppiNoLep, pfMetPuppi (RecoMET/Configuration/python/RecoPFMET_cff.py), in the RECO job of chapter 15;
#   genMetTrue (RecoMET/METProducers/python/genMetTrue_cfi.py), in the DIGI job of chapter 11 (process DIGI)
#   patMETs, patMETsPuppi, slimmedMETs, slimmedMETsPuppi, the Type-1 (patPFMetT1T2Corr, patPFMetT1T2CorrPuppi,
#   PhysicsTools/PatUtils/python/patPFMETCorrections_cff.py), the MET flags
#   (PhysicsTools/PatAlgos/python/slimming/metFilterPaths_cff.py, RecoMET/METFilters/python/metFilters_cff.py), in the
#   PAT job of chapter 24
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root,
#   test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# The MET is made in the RECO and PAT jobs; this chapter makes each MET again by hand from its inputs on those files.
# The small job (Rule L): laser_27_MET_cfg.py runs the filter of Flag_ecalLaserCorrFilter, the one flag our event fails,
# again with Debug = True on the RECO file, to print the crystals behind the decision.
# Output in test/27_MET/out/:
#   laser_27_MET.log                       the small job: the rec-hits, their laser correction and energy
#   params_27_MET.txt                      the effective parameters (recoParams.py on the cfg of 15 and of 24)
#   met_27_MET.txt, ledger_27_MET.txt, vectors_27_MET.txt   the numbers, the ledger, the vectors of the pages
#                                          (met_27_MET.py, FWLite)
#   met_27_MET.pdf, met_27_MET_<page>_run1_event1.png       the pages (metPages_27_MET.py): raw, puppi, type1,
#                                          filters, event
set -euo pipefail
CHAPTER=27_MET
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
reco=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $reco"
cells=$(jitjet_prev 15_CaloHit dump_15_CaloHit.root)
(( RUN )) || exit 0
run_cmsrun "$CHDIR/laser_${CHAPTER}_cfg.py" "$OUT/laser_${CHAPTER}.log" gt="$CONDITIONS" input="file:$reco"
(( ANALYZE )) || exit 0
{
  python3 "$COMMON/recoParams.py" "$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py" pfMet puppiNoLep pfMetPuppi
  python3 "$COMMON/recoParams.py" "$TEST/11_DIGI/step3_DIGI_mixed_11_DIGI_cfg.py" genMetTrue genParticlesForMETAllVisible \
    genMetCalo
  python3 "$COMMON/recoParams.py" "$TEST/24_JEC/step8_MINIAOD_24_JEC_cfg.py" basicJetsForMet jetSelectorForMet \
    patPFMetT1T2Corr basicJetsForMetPuppi patPFMetT1T2CorrPuppi patMETs patMETsPuppi slimmedMETs slimmedMETsPuppi \
    deepMETsResponseTune ecalLaserCorrFilter
} > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/met_${CHAPTER}.py" "$input" "$reco" "$OUT/laser_${CHAPTER}.log" "$OUT/ledger_${CHAPTER}.txt" \
  "$OUT/vectors_${CHAPTER}.txt" "$cells" > "$OUT/met_${CHAPTER}.txt" 2> "$OUT/met_${CHAPTER}.err" \
  || { tail -20 "$OUT/met_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "met_${CHAPTER}_*_run1_event1.png" -delete
python3 "$CHDIR/metPages_${CHAPTER}.py" "$OUT/vectors_${CHAPTER}.txt" "$OUT/met_${CHAPTER}.pdf" \
  "chapter 27: missing transverse momentum|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/metpages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/metpages_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/metpages_${CHAPTER}.log"
sed -n '/^-- 2/,/^##/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: met_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: met_${CHAPTER}.pdf"
