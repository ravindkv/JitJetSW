#!/usr/bin/env bash
# Chapter 28, NanoAOD: the NANO step: flat tables, the jets above 15 GeV, the precision of the stored numbers.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_28_NanoAOD.tex: the five sections of Rule B, B3 in
# one subsection per ingredient.
# The ingredients (subsections of B3):
#   28.3.1  The NANO job and the tables
#   28.3.2  The precision of a number
#   28.3.3  Our event in NanoAOD
# Made by (CMSSW_15_0_5):
#   the tables of PhysicsTools/NanoAOD/python/: jetsAK4_Puppi_cff.py (Jet: AK4 PUPPI, pt > 15), jetsAK4_CHS_cff.py,
#     MET, generator particles and jets, the trigger bits
# ONE sample: the mixed event (Rule H). Input (Rule E): test/23_JEC/out/step7_MINIAOD_23_JEC.root
# The job (planned): cmsDriver step8 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM ->
#   out/step8_NANO_28_NanoAOD.root
#   the NANO part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in relval_steps.py), run on the MiniAOD
#   of 23; the RelVal writes NANOEDMAODSIM (the EDM version), the book the flat NANOAODSIM an analysis reads (29)
# Output in test/28_NanoAOD/out/ (planned):
#   step8_NANO_28_NanoAOD.root, .log, _cfg.driver.log   the NANO job (read by 29)
#   nano_28_NanoAOD.log, nano_28_NanoAOD.pdf + PNG
#   ledger_28_NanoAOD.txt
# Analyzer (planned): test/28_NanoAOD/nanoReader_28_NanoAOD.py: the flat file read with uproot or ROOT
set -euo pipefail
CHAPTER=28_NanoAOD
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 23_JEC step7_MINIAOD_23_JEC.root)
echo "  input (Rule E): $input"
# TODO the job, as in run_13_HLT.sh:
# cfg=$CHDIR/step8_NANO_${CHAPTER}_cfg.py
# out=step8_NANO_${CHAPTER}.root
# run_driver "$cfg" "$OUT/step8_NANO_${CHAPTER}.log" step8 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
#   --geometry "$GEOMETRY" -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM \
#   --fileout "file:$out" --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
