#!/usr/bin/env bash
# Chapter 29, NanoAOD: the NANO step: flat tables, the jets above 15 GeV, the precision of the stored numbers.
# SKELETON (2 December 2026): the plan of the chapter; nothing is run yet. The script checks the environment and its
# input (Rule E) and stops; the job, the analyzers and the ledger are added when the chapter is written.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_29_NanoAOD.tex: the five sections of Rule B, B3 in
# one subsection per ingredient.
# The ingredients (subsections of B3):
#   29.3.1  The NANO job and the tables
#   29.3.2  The precision of a number
#   29.3.3  Our event in NanoAOD
# Made by (CMSSW_15_0_5):
#   the tables of PhysicsTools/NanoAOD/python/: jetsAK4_Puppi_cff.py (Jet: AK4 PUPPI, pt > 15), jetsAK4_CHS_cff.py,
#     MET, generator particles and jets, the trigger bits
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root
# The job (planned): cmsDriver step9 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM ->
#   out/step9_NANO_29_NanoAOD.root
#   the NANO part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in relval_steps.py), run on the MiniAOD
#   of 24; the RelVal writes NANOEDMAODSIM (the EDM version), the book the flat NANOAODSIM an analysis reads (30)
# Output in test/29_NanoAOD/out/ (planned):
#   step9_NANO_29_NanoAOD.root, .log, _cfg.driver.log   the NANO job (read by 30)
#   nano_29_NanoAOD.log, nano_29_NanoAOD.pdf + PNG
#   ledger_29_NanoAOD.txt
# Analyzer (planned): test/29_NanoAOD/nanoReader_29_NanoAOD.py: the flat file read with uproot or ROOT
set -euo pipefail
CHAPTER=29_NanoAOD
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
# TODO the job, as in run_14_HLT.sh:
# cfg=$CHDIR/step9_NANO_${CHAPTER}_cfg.py
# out=step9_NANO_${CHAPTER}.root
# run_driver "$cfg" "$OUT/step9_NANO_${CHAPTER}.log" step9 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
#   --geometry "$GEOMETRY" -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM \
#   --fileout "file:$out" --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
# TODO the analyzer (run_cmsrun) and the ledger
echo "Chapter $CHAPTER is a skeleton: nothing is run yet (the plan is in the header of run_$CHAPTER.sh)" >&2
exit 1
