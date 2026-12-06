#!/usr/bin/env bash
# Chapter 30, Analysis: what an analysis does to the jet (jet ID, JER smearing, uncertainties) and the ledger of the
# whole journey.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_30_Analysis.tex: the five sections of
# Rule B, B3 in one subsection per ingredient.
# The ingredients (subsections of B3):
#   30.3.1  Jet identification
#   30.3.2  JER smearing in simulation
#   30.3.3  The uncertainties
#   30.3.4  The journey of the jet
# Made by (CMSSW_15_0_5):
#   the jetId of NanoAOD
#   SmearedPATJetProducer (PhysicsTools/PatUtils/plugins/SmearedJetProducer.cc) and the jet resolutions of the global
#     tag (to be checked)
#   the JEC uncertainty payloads of the global tag
# ONE sample: the mixed event (Rule H). Input (Rule E): test/29_NanoAOD/out/step9_NANO_29_NanoAOD.root
# No job of its own: the chapter reads the NanoAOD of 29 with python.
# Output in test/30_Analysis/out/ (planned):
#   analysis_30_Analysis.log, analysis_30_Analysis.pdf + PNG
#   ledger_30_Analysis.txt
# Analyzer (planned): test/30_Analysis/analysis_30_Analysis.py on the NanoAOD of 29
set -euo pipefail
CHAPTER=30_Analysis
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 29_NanoAOD step9_NANO_29_NanoAOD.root)
echo "  input (Rule E): $input"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
