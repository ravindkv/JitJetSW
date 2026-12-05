#!/usr/bin/env bash
# Chapter 18, PFCluster: the particle-flow rec-hits (thresholds), the topological clusters, the sharing of energy
# between showers and the ECAL cluster corrections.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_18_PFCluster.tex: the five sections of
# Rule B, B3 in one subsection per ingredient.
# The ingredients (subsections of B3):
#   18.3.1  The particle-flow rec-hits and their thresholds
#   18.3.2  Topological clusters and seeds
#   18.3.3  Sharing the energy between showers
#   18.3.4  The ECAL cluster corrections
#   18.3.5  HCAL, HF and preshower clusters
# Made by (CMSSW_15_0_5):
#   particleFlowRecHitECAL (RecoParticleFlow/PFClusterProducer/python/particleFlowRecHitECAL_cfi.py),
#     particleFlowRecHitHBHE, particleFlowRecHitHF, particleFlowRecHitPS
#   particleFlowClusterECALUncorrected, particleFlowClusterECAL (particleFlowClusterECAL_cff.py)
#   particleFlowClusterHBHE (particleFlowClusterHBHE_cfi.py), particleFlowClusterHCAL, particleFlowClusterHF,
#     particleFlowClusterPS
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/18_PFCluster/out/ (planned):
#   pf_18_PFCluster.log, pf_18_PFCluster.pdf + PNG
#   ledger_18_PFCluster.txt
# Analyzer (planned): plugins/PFClusterAnalyzer.cc
set -euo pipefail
CHAPTER=18_PFCluster
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
