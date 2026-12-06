#!/usr/bin/env bash
# run_13_FED_2024.sh: the year comparison of chapter 13 (Rule I3 of the Constitution: a chapter moved to 2025 is compared
# with its 2024 output, and the evidence is kept). The chapter runs with the 2025 settings (run_13_FED.sh); this script
# makes the same event with the 2024 settings (auto:phase1_2024_realistic, Run3_2024), inside the repository, so that
# every 2024 number of chapter_13_FED.tex and its companion can be checked:
#   (1) the accept, the readout and DIGI2RAW on the 2024 Level-1 file that test/12_L1T/run_12_L1T_2024.sh made
#       (out2024/step4_L1_12_L1T.root: the same SimHits and collisions of chapter 10, digitised and triggered with the
#       2024 settings), readout() of python/digiReadout_cff.py as in run_13_FED.sh -> out2024/step5_RAW_13_FED.root
#   (2) the round trip, RAW2DIGI on it                                            -> out2024/unpack_13_FED.root
#   (3) the analyses of run_13_FED.sh                                             -> out2024/readout_13_FED.txt,
#       raw_13_FED.txt, thresholds_13_FED.txt, ledger_13_FED.txt, digiAnalyzer_13_FED.pdf
#   (4) the comparison of the two years (13_FED/yearCompare_13_FED.py: the '## ' lines of the two runs side by side)
#                                                                                 -> out2024/compare_13_FED.txt
# Input: test/12_L1T/out2024/ (run test/12_L1T/run_12_L1T_2024.sh first) and test/13_FED/out/ (run_13_FED.sh first).
# Configurations: test/13_FED/step5_RAW_2024_13_FED_cfg.py, unpack_2024_13_FED_cfg.py
# Variables: REUSE=1 (keep existing ROOT files), ANALYZE=0 (only the cmsRun jobs), PNG=0 (no PNG pages)
# Cost: about two minutes, and a minute of conddb.
set -euo pipefail
CHAPTER=13_FED
YEAR=2024
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
OUT=$CHDIR/out2024
mkdir -p "$OUT"
echo "   (the year comparison: $CONDITIONS, $ERA; output in $OUT)"
REUSE=${REUSE:-1}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$TEST/12_L1T/out2024/step4_L1_12_L1T.root
[[ -s $input ]] || { echo "Missing $input: run test/12_L1T/run_12_L1T_2024.sh first" >&2; exit 1; }
cfg=$CHDIR/step5_RAW_${YEAR}_${CHAPTER}_cfg.py
out=step5_RAW_${CHAPTER}.root
customise="from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"

# (1) the accept, the readout and DIGI2RAW (the same added lines as run_13_FED.sh)
if (( REUSE )) && [[ -s $OUT/$out ]]; then
  echo "(1) reusing $out"
else
  echo "(1) accept + readout + DIGI2RAW on event $EVENT of 12_L1T/out2024/$(basename "$input"), $YEAR settings"
  run_driver "$cfg" "$OUT/step5_RAW_${CHAPTER}.log" step5 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
    --geometry "$GEOMETRY" -n -1 -s DIGI2RAW --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG \
    --fileout "file:$out" --customise_commands "$customise"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
fi

# (2) the round trip
ucfg=$CHDIR/unpack_${YEAR}_${CHAPTER}_cfg.py
uout=unpack_${CHAPTER}.root
if (( REUSE )) && [[ -s $OUT/$uout ]]; then
  echo "(2) reusing $uout"
else
  echo "(2) RAW2DIGI on out2024/$out (the round trip)"
  ucust="process.FEVTDEBUGoutput.outputCommands = cms.untracked.vstring('drop *', 'keep *_*_*_RAW2DIGI')"
  ucust+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
  run_driver "$ucfg" "$OUT/unpack_${CHAPTER}.log" unpack --filein "file:$out" --conditions "$CONDITIONS" --era "$ERA" \
    --geometry "$GEOMETRY" -n -1 -s RAW2DIGI --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG \
    --fileout "file:$uout" --customise_commands "$ucust"
  (( RUN )) && { [[ -s $OUT/$uout ]] || { echo "No output produced: $OUT/$uout" >&2; exit 1; }; }
fi
(( RUN && ANALYZE )) || exit 0

# (3) the analyses of run_13_FED.sh on the 2024 run
a=digiAnalyzer_${CHAPTER}
find "${OUT:?}" -maxdepth 1 -name "${a:?}_*.png" -delete
run_cmsrun "$COMMON/digiAnalyzer_cfg.py" "$OUT/$a.log" inputFiles="file:$OUT/$out" outputFile="$a.root" maxEvents=1 eventsToProcess="$EVENT" \
  globalTag="$CONDITIONS" era="$ERA" geometry="$GEOMETRY" pdfFile="$a.pdf" pngPrefix="$a" savePNG="$PNG" calo=readout \
  sampleLabel="chapter 13, $YEAR settings (year comparison): the event as it is read out|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max"
python3 "$CHDIR/readout_${CHAPTER}.py" "$OUT" "$cfg" > "$OUT/readout_${CHAPTER}.txt" 2> "$OUT/readout_${CHAPTER}.log" || { tail -20 "$OUT/readout_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/rawData_${CHAPTER}.py" "$OUT" "$cfg" > "$OUT/raw_${CHAPTER}.txt" 2> "$OUT/raw_${CHAPTER}.log" || { tail -20 "$OUT/raw_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/digiThresholds.py" "$cfg" > "$OUT/thresholds_${CHAPTER}.txt" 2> "$OUT/thresholds_${CHAPTER}.log" || { tail -20 "$OUT/thresholds_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/ledger_${CHAPTER}.py" "$OUT" > "$OUT/ledger_${CHAPTER}.txt" 2> "$OUT/ledger_${CHAPTER}.log" || { tail -20 "$OUT/ledger_${CHAPTER}.log" >&2; exit 1; }

# (4) the comparison of the two years
python3 "$CHDIR/yearCompare_${CHAPTER}.py" "$TEST/$CHAPTER/out" "$OUT" > "$OUT/compare_${CHAPTER}.txt" 2> "$OUT/compare_${CHAPTER}.log" ||
  { tail -20 "$OUT/compare_${CHAPTER}.log" >&2; exit 1; }
echo "  The 2024 run: out2024/ledger_${CHAPTER}.txt, readout_${CHAPTER}.txt, raw_${CHAPTER}.txt; the comparison: out2024/compare_${CHAPTER}.txt"
