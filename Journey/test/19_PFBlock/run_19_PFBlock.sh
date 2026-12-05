#!/usr/bin/env bash
# Chapter 19, PFBlock: the elements of particle flow and the links between them: the blocks.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: a reconstruction step, the energy unchanged (R0). Layout of doc/chapter/chapter_19_PFBlock.tex: B1,
# B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a
# keep-or-drop decision (proposed Rule L, not yet in the Constitution).
# The steps:
#   step 1  the elements
#   step 2  the links
#   step 3  the blocks
# Made by (CMSSW_15_0_5):
#   particleFlowBlock (RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py: elementImporters, linkDefinitions)
#   pfTrack, particleFlowDisplacedVertex, the conversions and the superclusters of 17
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_CaloHit/out/step6_RECO_14_CaloHit.root
# No job of its own: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14;
# this chapter explains the part of it that makes its collections and analyses them on that file.
# Output in test/19_PFBlock/out/ (planned):
#   pf_19_PFBlock.log, pf_19_PFBlock.pdf + PNG
#   ledger_19_PFBlock.txt
# Analyzer (planned): plugins/PFBlockAnalyzer.cc
set -euo pipefail
CHAPTER=19_PFBlock
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 14_CaloHit step6_RECO_14_CaloHit.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
