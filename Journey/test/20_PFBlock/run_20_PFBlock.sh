#!/usr/bin/env bash
# Chapter 20, PFBlock: the elements of particle flow and the links between them: the blocks.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step, the energy unchanged (E0). Layout of doc/chapter/chapter_20_PFBlock.tex: B1,
# B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a
# keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  the elements
#   step 2  the links
#   step 3  the blocks
# Made by (CMSSW_15_0_5):
#   particleFlowBlock (RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py: elementImporters, linkDefinitions)
#   pfTrack, particleFlowDisplacedVertex, the conversions and the superclusters of 18
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/20_PFBlock/out/ (planned):
#   pf_20_PFBlock.log, pf_20_PFBlock.pdf + PNG
#   ledger_20_PFBlock.txt
# Analyzer (planned): plugins/PFBlockAnalyzer.cc
set -euo pipefail
CHAPTER=20_PFBlock
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
