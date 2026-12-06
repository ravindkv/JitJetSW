#!/usr/bin/env bash
# Chapter 13, FED: the readout after the Level-1 accept. The Level-1 trigger of chapter 12 accepted the event; its accept
# goes to every front-end, which sends the samples of the accepted crossing out of its pipeline to the back-end boards,
# the front-end drivers (FEDs). They drop what carries nothing (the ECAL selective readout steered by the trigger-tower
# flags of chapter 12, the preshower and HCAL zero suppression; the strips were suppressed by their digitiser in
# chapter 11, the shortcut of every CMS simulation, the pixels by their readout chip before the accept) and pack what
# is left into blocks of bytes, one per FED; the event builder joins the blocks into one raw event, the form in which
# the HLT of chapter 14 receives it. The one stage after the digitisation at which the event loses energy.
#   the job    cmsDriver -s DIGI2RAW on the L1 file of chapter 12, with readout() of python/digiReadout_cff.py:
#              readout_step (l1tAccept, then simEcalDigis = the ECAL selective readout, simEcalPreshowerDigis = the
#              preshower zero suppression, simHcalDigis = the HCAL zero suppression), then digi2raw_step (the packers
#              of every subdetector and of the Level-1 record, rawDataCollector = the event builder); only an accepted
#              event is written (SelectEvents = readout_step)
#   the check  cmsDriver -s RAW2DIGI on the raw event: the unpackers of the HLT and of the offline reconstruction turn the
#              bytes back into digis, which are compared with the digis that were packed (is the packing lossless?)
# The production chain makes the readout in the DIGI job and packs it in the DIGI2RAW step of the same job (step 2 of a
# RelVal); the book moves the readout here (python/digiReadout_cff.py: frontEnd in chapter 11, triggerPrimitives in
# chapter 12, readout here), with the same modules and parameters: none of them draws a random number, so their
# products are those of the DIGI job.
# ONE sample: the mixed event (Rule H). Input (Rule E): test/12_L1T/out/step4_L1_12_L1T.root
# Output in test/13_FED/out/:
#   step5_RAW_13_FED.root, .log, _cfg.driver.log       the DIGI2RAW job (config test/13_FED/step5_RAW_13_FED_cfg.py): the raw
#                                                      event (rawDataCollector) next to the digis held and the digis written
#   unpack_13_FED.root, .log, _cfg.driver.log          the RAW2DIGI job (config test/13_FED/unpack_13_FED_cfg.py): the raw
#                                                      event unpacked, only the products of RAW2DIGI kept
#   digiAnalyzer_13_FED.pdf, .root, .log + PNG         the event as it is read out (DigiAnalyzer, calo=readout)
#   readout_13_FED.txt                                 the suppression, subdetector by subdetector (13_FED/readout_13_FED.py)
#   raw_13_FED.txt                                     the raw event: the FEDs, their bytes, the bytes per digi, the round
#                                                      trip digis -> bytes -> digis (13_FED/rawData_13_FED.py)
#   thresholds_13_FED.txt                              the parameters of the readout modules and of the packers (common/digiThresholds.py)
#   ledger_13_FED.txt                                  the ledger: digis held and written, energy held and written, bytes
#                                                      (13_FED/ledger_13_FED.py)
# Variables: REUSE=1 (keep the existing ROOT files); PU, BUNCHES of jitjet_common.sh label the pages
set -euo pipefail
CHAPTER=13_FED
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
REUSE=${REUSE:-1}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 12_L1T step4_L1_12_L1T.root)
cfg=$CHDIR/step5_RAW_${CHAPTER}_cfg.py
out=step5_RAW_${CHAPTER}.root
# -s DIGI2RAW on its own file is not a production configuration (it runs behind the DIGI and L1 steps of the same job):
# readout() adds the readout path in front of it, remakes the three L1 products the packers read that the L1 file
# does not keep, removes the packer of the PPS pixels (no PPS in this chain), writes only an accepted event and keeps
# the unsuppressed ECAL frames next to the written ones (python/digiReadout_cff.py). The last line: the event of the book.
customise="from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"

if (( REUSE )) && [[ -s $OUT/$out ]]; then
  echo "reusing $out"
else
  echo "accept + readout + DIGI2RAW on event $EVENT of $(basename "$input")"
  run_driver "$cfg" "$OUT/step5_RAW_${CHAPTER}.log" step5 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
    --geometry "$GEOMETRY" -n -1 -s DIGI2RAW --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG \
    --fileout "file:$out" --customise_commands "$customise"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
fi

# the round trip: the raw event unpacked by the unpackers of the release (RawToDigi_cff, as in the HLT and in RECO),
# only their products kept
ucfg=$CHDIR/unpack_${CHAPTER}_cfg.py
uout=unpack_${CHAPTER}.root
if (( REUSE )) && [[ -s $OUT/$uout ]]; then
  echo "reusing $uout"
else
  echo "RAW2DIGI on $out (the round trip)"
  ucust="process.FEVTDEBUGoutput.outputCommands = cms.untracked.vstring('drop *', 'keep *_*_*_RAW2DIGI')"
  ucust+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
  run_driver "$ucfg" "$OUT/unpack_${CHAPTER}.log" unpack --filein "file:$out" --conditions "$CONDITIONS" --era "$ERA" \
    --geometry "$GEOMETRY" -n -1 -s RAW2DIGI --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG \
    --fileout "file:$uout" --customise_commands "$ucust"
  (( RUN )) && { [[ -s $OUT/$uout ]] || { echo "No output produced: $OUT/$uout" >&2; exit 1; }; }
fi
(( RUN && ANALYZE )) || exit 0

# ------------------------------------------------------------------------------------------ the readout drawn and counted
label="bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max"
a=digiAnalyzer_${CHAPTER}
find "${OUT:?}" -maxdepth 1 -name "${a:?}_*.png" -delete
run_cmsrun "$COMMON/digiAnalyzer_cfg.py" "$OUT/$a.log" inputFiles="file:$OUT/$out" outputFile="$a.root" maxEvents=1 eventsToProcess="$EVENT" \
  globalTag="$CONDITIONS" era="$ERA" geometry="$GEOMETRY" pdfFile="$a.pdf" pngPrefix="$a" savePNG="$PNG" calo=readout \
  sampleLabel="chapter 13: the event as it is read out|$label|after the accept: selective readout, zero suppression"
grep -E '^== DigiAnalyzer|^  [A-Za-z]+: nDigis|^  total' "$OUT/$a.log" | cut -c1-200
python3 "$CHDIR/readout_${CHAPTER}.py" "$OUT" "$cfg" > "$OUT/readout_${CHAPTER}.txt" 2> "$OUT/readout_${CHAPTER}.log" || { tail -20 "$OUT/readout_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/rawData_${CHAPTER}.py" "$OUT" "$cfg" > "$OUT/raw_${CHAPTER}.txt" 2> "$OUT/raw_${CHAPTER}.log" || { tail -20 "$OUT/raw_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/digiThresholds.py" "$cfg" > "$OUT/thresholds_${CHAPTER}.txt" 2> "$OUT/thresholds_${CHAPTER}.log" || { tail -20 "$OUT/thresholds_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/ledger_${CHAPTER}.py" "$OUT" > "$OUT/ledger_${CHAPTER}.txt" 2> "$OUT/ledger_${CHAPTER}.log" || { tail -20 "$OUT/ledger_${CHAPTER}.log" >&2; exit 1; }
echo "  readout: readout_${CHAPTER}.txt; raw event: raw_${CHAPTER}.txt; parameters: thresholds_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt"
