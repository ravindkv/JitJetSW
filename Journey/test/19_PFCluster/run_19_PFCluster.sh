#!/usr/bin/env bash
# Chapter 19, PFCluster: the calorimeter rec-hits of chapter 15 turned into particle-flow clusters: the PF thresholds,
# the seeds and the topological clusters, the sharing of the energy between showers, the ECAL cluster corrections, the
# HCAL depths, the HF and the preshower.
# Kind of stage: adds and removes energy (E+-): the thresholds remove energy (in the HB 59 % of the rec-hit energy, in
# the EE 62 %), the ECAL regression adds it (+26 % on the clusters of the barrel, +22 % in the endcaps), and the HF
# PF rec-hits of the rings 29-32 are scaled by 1.07.
# Layout of doc/chapter/chapter_19_PFCluster.tex (Rule L2): the five sections of Rule B, B3 in one subsection per step:
#   19.3.1  The particle-flow rec-hits and their thresholds   particleFlowRecHitECAL, HBHE, HF, HO, PS
#   19.3.2  Seeds and topological clusters                    the seed finder and the topological clusterizer of
#                                                             particleFlowClusterECALUncorrected, HBHE, HF, HO, PS
#   19.3.3  Sharing the energy between showers                Basic2DGenericPFlowClusterizer (Gaussian shower model)
#   19.3.4  The ECAL cluster corrections                      particleFlowClusterECAL (PFClusterEMEnergyCorrector)
#   19.3.5  HCAL depths, HF, HO and preshower                 particleFlowClusterHCAL (PFMultiDepthClusterizer),
#                                                             particleFlowClusterHF, HO, PS
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root and the cell
# dump of chapter 15 (test/15_CaloHit/out/dump_15_CaloHit.root: the position and the PF thresholds of every cell).
# No job of its own: the offline reconstruction is ONE cmsRun job, run in chapter 15; this chapter explains the part
# of it that makes its collections and analyses them on that file (the PF rec-hits are kept in it by keepReco,
# python/recoKeep_cff.py). The topological clusters are not written by the job: they are rebuilt from the PF rec-hits
# by pfClusters_19_PFCluster.py and checked against the PF clusters (the same seeds and the same cells).
# Output in test/19_PFCluster/out/:
#   params_19_PFCluster.txt          the effective parameters of the modules (recoParams.py)
#   pfclusters_19_PFCluster.txt, ledger_19_PFCluster.txt   the numbers of the subsections and the ledger
#                                    (pfClusters_19_PFCluster.py, FWLite; the Geant4 truth of the signal for the ECAL)
#   pf_19_PFCluster.pdf, pf_19_PFCluster_<page>_run1_event1.png
#                                    the pages (pfPages_19_PFCluster.py): threshold, ecal, hcal, ecalcorr, hf, etaphi
set -euo pipefail
CHAPTER=19_PFCluster
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
cells=$(jitjet_prev 15_CaloHit dump_15_CaloHit.root)
echo "  input (Rule E): $input"
echo "  cells (chapter 15): $cells"
(( RUN && ANALYZE )) || exit 0
cfg=$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py

python3 "$COMMON/recoParams.py" "$cfg" particleFlowRecHitECAL particleFlowRecHitHBHE particleFlowRecHitHF \
  particleFlowRecHitHO particleFlowRecHitPS particleFlowClusterECALUncorrected particleFlowClusterECAL \
  particleFlowClusterHBHE particleFlowClusterHCAL particleFlowClusterHF particleFlowClusterHO particleFlowClusterPS \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/pfClusters_${CHAPTER}.py" "$input" "$cells" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/pfclusters_${CHAPTER}.txt" 2> "$OUT/pfclusters_${CHAPTER}.log" \
  || { tail -20 "$OUT/pfclusters_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "pf_${CHAPTER}_*.png" -delete
python3 "$CHDIR/pfPages_${CHAPTER}.py" "$input" "$cells" "$OUT/pf_${CHAPTER}.pdf" \
  "chapter 19: the PF clusters|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/pf_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/pf_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/pf_${CHAPTER}.log"
sed -n '/^-- 1/,$p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: pfclusters_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: pf_${CHAPTER}.pdf"
