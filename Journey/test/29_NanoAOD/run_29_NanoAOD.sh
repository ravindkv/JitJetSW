#!/usr/bin/env bash
# Chapter 29, NanoAOD: the NANO step: flat tables, the jets above 15 GeV, the precision of the stored numbers.
# Kind of stage: removes energy, a little (E-). Layout of doc/chapter/chapter_29_NanoAOD.tex (Rule L2): the five
# sections of Rule B, B3 in one subsection per ingredient:
#   29.3.1  The NANO job and the tables       the tables of the file, their variables and their size
#   29.3.2  The precision of a number         the mantissa bits of each float; the rounding of the jets
#   29.3.3  Our event in NanoAOD              the jets, the MET, the trigger bits, the truth, the pileup
# Made by (CMSSW_15_0_5): the tables of PhysicsTools/NanoAOD/python/ (nano_cff.py): jetsAK4_Puppi_cff.py (Jet: AK4
#   PUPPI, pt > 15), jetsAK4_CHS_cff.py (JetCHS, not in the default sequence), met_cff.py, genparticles_cff.py,
#   jetMC_cff.py, triggerObjects_cff.py, vertices_cff.py, NanoAODOutputModule (the flat file)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root
# The job: cmsDriver step9 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM on the MiniAOD of 24 (the NANO part
#   of step 3 of the 2025 RelVals, upgradeStepDict['RecoNano'] in relval_steps.py; the RelVal writes NANOEDMAODSIM, the
#   EDM version, the book the flat NANOAODSIM that an analysis reads, chapter 30)
# Output in test/29_NanoAOD/out/:
#   step9_NANO_29_NanoAOD.root, .log, step9_NANO_29_NanoAOD_cfg.driver.log   the NANO job (read by 30)
#   step9_NANOfull_29_NanoAOD.root, fullPrecision_29_NanoAOD.log   the small job: the same NANO with every precision at
#                                          -1 (fullPrecision_29_NanoAOD_cfg.py), the reference of the rounding
#   size_29_NanoAOD.md, doc_29_NanoAOD.md   inspectNanoFile.py of the release: the size and the doc of every branch
#   params_29_NanoAOD.txt                  the effective parameters of the tables (recoParams.py on the cfg)
#   nano_29_NanoAOD.txt, ledger_29_NanoAOD.txt, vectors_29_NanoAOD.txt   the numbers, the ledger, the page input
#                                          (nano_29_NanoAOD.py: the flat file with PyROOT, the MiniAOD with FWLite)
#   nano_29_NanoAOD.pdf, nano_29_NanoAOD_<page>_run1_event1.png   the pages (nanoPages_29_NanoAOD.py): tables,
#                                          precision, event
set -euo pipefail
CHAPTER=29_NanoAOD
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
REUSE=${REUSE:-1}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
cfg=$CHDIR/step9_NANO_${CHAPTER}_cfg.py
out=step9_NANO_${CHAPTER}.root
if (( REUSE )) && [[ -s $OUT/$out ]]; then
  echo "reusing $out"
else
  echo "NANO on $(basename "$input")"
  run_driver "$cfg" "$OUT/step9_NANO_${CHAPTER}.log" step9 --filein "file:$input" --conditions "$CONDITIONS" \
    --era "$ERA" --geometry "$GEOMETRY" -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM \
    --fileout "file:$out"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
fi
(( RUN && ANALYZE )) || exit 0

run_cmsrun "$CHDIR/fullPrecision_${CHAPTER}_cfg.py" "$OUT/fullPrecision_${CHAPTER}.log" cfg="$cfg" \
  output="step9_NANOfull_${CHAPTER}.root"
grep "^fullPrecision:" "$OUT/fullPrecision_${CHAPTER}.log"
inspect=$CMSSW_RELEASE_BASE/src/PhysicsTools/NanoAOD/test/inspectNanoFile.py
python3 "$inspect" "$OUT/$out" --sizemd "$OUT/size_${CHAPTER}.md" --docmd "$OUT/doc_${CHAPTER}.md" \
  > "$OUT/inspect_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/inspect_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/recoParams.py" "$cfg" jetPuppiTable jetMCTable genJetTable genJetFlavourTable genParticleTable finalGenParticles \
  puppiMetTable rawPuppiMetTable pfmetTable metMCTable corrT1METJetPuppiTable vertexTable rhoTable puTable \
  triggerObjectTable l1bits \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/nano_${CHAPTER}.py" "$OUT/$out" "$OUT/step9_NANOfull_${CHAPTER}.root" "$input" "$cfg" \
  "$OUT/ledger_${CHAPTER}.txt" \
  "$OUT/vectors_${CHAPTER}.txt" > "$OUT/nano_${CHAPTER}.txt" 2> "$OUT/nano_${CHAPTER}.err" \
  || { tail -20 "$OUT/nano_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "nano_${CHAPTER}_*_run1_event1.png" -delete
python3 "$CHDIR/nanoPages_${CHAPTER}.py" "$OUT/vectors_${CHAPTER}.txt" "$OUT/nano_${CHAPTER}.pdf" \
  "chapter 29: NanoAOD|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/nanopages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/nanopages_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/nanopages_${CHAPTER}.log"
sed -n '/^-- 1/,/^##/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: nano_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: nano_${CHAPTER}.pdf"
