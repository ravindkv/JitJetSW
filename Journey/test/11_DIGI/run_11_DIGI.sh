#!/usr/bin/env bash
# Chapter 11, DIGI: the digitisation. The SimHits of chapter 10 go through the front-end electronics of the DIGI step
# (cmsDriver -s DIGI:pdigi_valid): the pixel and strip digitisers turn the energy loss in the sensors into ADC counts,
# the ECAL and HCAL digitisers into pulse shapes sampled in time slices with noise, the muon digitisers into wire /
# strip hits with their timing. The job stops where the front-ends stop: what every subdetector holds in its pipeline
# while the Level-1 trigger decides. The six modules of the production DIGI step that belong to the trigger and to the
# readout after the accept (the calorimeter trigger primitives, the ECAL selective readout, the preshower and HCAL zero
# suppression, the HCAL technical-trigger bits) are taken out (python/digiReadout_cff.py, frontEnd) and run in chapter
# 12; the unsuppressed ECAL frames, their input, are kept in the output. Two subdetectors suppress here all the same:
# the pixels (the threshold of the readout chip, as in the detector) and the strips (the digitiser applies the zero
# suppression of the front-end driver itself, the shortcut of every CMS simulation; chapter 13 explains it).
# Three samples:
#   (11a) signal    the signal event alone through the DIGI step (no pileup mixing)
#   (11b) pileup    one library collision (library event SKIP+1) alone through the DIGI step
#   (11a+11b) mixed the production case: the signal with PU = Poisson(PU) collisions per bunch crossing in BUNCHES mixed in
#                   (the MixingModule of chapter 10, now with its digitisers). The collisions are exactly the ones chapter 10
#                   mixed: the MixingModule runs in playback mode and reads the CrossingFramePlaybackInfoNew that the
#                   chapter 10 mixing job wrote (a Poisson draw would differ here, because the digitisers of the signal
#                   consume the same random engine before the number of collisions is drawn). At this stage signal and
#                   pileup are no longer separable in the calorimeters; in the tracker and muon system the DigiSimLinks
#                   still tell which digi came from the signal, from in-time pileup or from an out-of-time bunch crossing.
# Input (Rule E): test/10_SIM/out/step2_SIM_signal_10_SIM.root (signal), step2_SIM_pileup_10_SIM.root (library) and
#                 step3_MIX_10_SIM.root (the signal with the playback record of the chapter 10 mixing).
# Output in test/11_DIGI/out/:
#   step3_DIGI_<case>_11_DIGI.root, .log, .driver.log   case = signal, pileup, mixed (configs in test/11_DIGI/)
#   digiAnalyzer_<case>_11_DIGI.pdf, .root, .log        eta-phi and r-z pages of the digis with the counts (DigiAnalyzer) + PNG;
#                                                       the calorimeter frames unsuppressed (every channel), those with a pulse
#                                                       of at least ECAL_MIN_AMP / HCAL_MIN_AMP ADC counts drawn and summed
#   thresholds_11_DIGI.txt                              the thresholds and settings of every digitiser (common/digiThresholds.py)
#   ledger_11_DIGI.txt                                  the ledger of the three samples (common/digiLedger.py)
#   examples_11_DIGI.txt                                the worked examples of the chapter (11_DIGI/digiExamples_11_DIGI.py, FWLite)
#   counts_11_DIGI.txt                                  pileup per bx, the calorimeter frames and their noise, TrackingParticles
#                                                       (11_DIGI/digiFileCounts_11_DIGI.py, FWLite)
# Variables: PU=60 BUNCHES=-12,3 SKIP=746 (jitjet_common.sh) CASES="signal pileup mixed" REUSE=1 (keep existing DIGI files)
#            ECAL_MIN_AMP=15 HCAL_MIN_AMP=20 (the frames drawn and summed by the DigiAnalyzer, ADC counts above pedestal;
#            the noise of library event 747, which deposited almost nothing, passes them in 5 EB, 0 EE, 71 HB/HE, 2 HF frames)
set -euo pipefail
CHAPTER=11_DIGI
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
CASES=${CASES:-"signal pileup mixed"}
REUSE=${REUSE:-1}
ECAL_MIN_AMP=${ECAL_MIN_AMP:-15}
HCAL_MIN_AMP=${HCAL_MIN_AMP:-20}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
signal=$(jitjet_prev 10_SIM step2_SIM_signal_10_SIM.root)
library=$(jitjet_prev 10_SIM step2_SIM_pileup_10_SIM.root)
mixed=$(jitjet_prev 10_SIM step3_MIX_10_SIM.root)
pu_event=1:1:$((SKIP + 1))

run_digi() {  # run_digi <case> <input> <event> <pileup args...>
  local case=$1 in=$2 ev=$3
  shift 3
  local cfg=$CHDIR/step3_DIGI_${case}_${CHAPTER}_cfg.py out=step3_DIGI_${case}_${CHAPTER}.root log=$OUT/step3_DIGI_${case}_${CHAPTER}.log
  if (( REUSE )) && [[ -s $OUT/$out ]]; then echo "($case) reusing $out"; return 0; fi
  # the front-ends only: the trigger primitives of the DIGI step are left to chapter 12, the readout to chapter 13 (python/digiReadout_cff.py)
  local customise="from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)"
  customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$ev')"
  (( $# )) && customise+='\n'"process.mix.input.sequential = cms.untracked.bool(True)"'\n'"process.mix.playback = cms.untracked.bool(True)"
  echo "($case) DIGI:pdigi_valid (front-ends only) on event $ev of $(basename "$in") $*"
  run_driver "$cfg" "$log" step3 --filein "file:$in" "$@" --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" \
    -n -1 -s DIGI:pdigi_valid --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout "file:$out" --customise_commands "$customise"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
  return 0
}
# the three DIGI jobs in parallel: the mixed one takes much longer (PU x bunch crossings library events are read and digitised)
pids=()
if [[ " $CASES " == *" signal "* ]]; then run_digi signal "$signal" "$EVENT" > "$OUT/run_signal.log" 2>&1 & pids+=($!); fi
if [[ " $CASES " == *" pileup "* ]]; then run_digi pileup "$library" "$pu_event" > "$OUT/run_pileup.log" 2>&1 & pids+=($!); fi
if [[ " $CASES " == *" mixed "* ]]; then
  run_digi mixed "$mixed" "$EVENT" --pileup "AVE_60_BX_25ns,{'N': $PU, 'B': ($bx_min, $bx_max)}" --pileup_input "file:$library"
fi
for p in "${pids[@]}"; do wait "$p" || { cat "$OUT"/run_*.log >&2; exit 1; }; done
cat "$OUT"/run_signal.log "$OUT"/run_pileup.log 2> /dev/null || true
(( RUN && ANALYZE )) || exit 0

# ------------------------------------------------------------------------------------------ the digis drawn and counted
# The calorimeter frames are those of the front-ends, every channel (calo=unsuppressed): all are counted, those with a
# pulse of at least ECAL_MIN_AMP / HCAL_MIN_AMP ADC counts above their pedestal are drawn and summed (a cut of the drawing,
# not of the detector: what the readout keeps is decided in chapter 13).
draw() {  # draw <case> <event> <label>
  local case=$1 ev=$2 label=$3
  local a=digiAnalyzer_${case}_${CHAPTER}
  find "${OUT:?}" -maxdepth 1 -name "${a:?}_*.png" -delete
  run_cmsrun "$COMMON/digiAnalyzer_cfg.py" "$OUT/$a.log" inputFiles="file:$OUT/step3_DIGI_${case}_${CHAPTER}.root" outputFile="$a.root" \
    maxEvents=1 eventsToProcess="$ev" globalTag="$CONDITIONS" era="$ERA" geometry="$GEOMETRY" pdfFile="$a.pdf" pngPrefix="$a" savePNG="$PNG" \
    calo=unsuppressed ecalMinAmp="$ECAL_MIN_AMP" hcalMinAmp="$HCAL_MIN_AMP" sampleLabel="$label"
  grep -E '^== DigiAnalyzer|^  [A-Za-z]+: nDigis|^  total' "$OUT/$a.log"
}
cut="calorimeters: every channel, drawn if >= $ECAL_MIN_AMP (ECAL) / $HCAL_MIN_AMP (HCAL) ADC"
[[ " $CASES " == *" signal "* ]] && draw signal "$EVENT" "chapter $CHAPTER (11a): the signal digitised|bbbar, pTHat > $PTHATMIN GeV|$YEAR detector, 13.6 TeV, no pileup|$cut"
[[ " $CASES " == *" pileup "* ]] && draw pileup "$pu_event" "chapter $CHAPTER (11b): one pileup collision digitised|library event $((SKIP + 1))|SoftQCD inelastic, 13.6 TeV, $YEAR detector|$cut"
[[ " $CASES " == *" mixed "* ]] && draw mixed "$EVENT" "chapter $CHAPTER (11a+11b): signal + pileup digitised|PU = $PU per bx (Poisson), bx $bx_min..$bx_max|the collisions of the chapter 10 mixing (playback)|$cut"
python3 "$COMMON/digiThresholds.py" "$CHDIR/step3_DIGI_mixed_${CHAPTER}_cfg.py" > "$OUT/thresholds_${CHAPTER}.txt" 2> "$OUT/thresholds_${CHAPTER}.log" ||
  { tail -20 "$OUT/thresholds_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/digiLedger.py" "$OUT" "$CHAPTER" > "$OUT/ledger_${CHAPTER}.txt" 2> "$OUT/ledger_${CHAPTER}.log" || { tail -20 "$OUT/ledger_${CHAPTER}.log" >&2; exit 1; }
# the worked examples of the chapter (one data frame or one channel followed by hand, the silicon charges, the APV pulse):
# FWLite on the three DIGI files, no cmsRun
if [[ " $CASES " == *" signal "* && " $CASES " == *" mixed "* ]]; then
  python3 "$CHDIR/digiExamples_${CHAPTER}.py" "$OUT" > "$OUT/examples_${CHAPTER}.txt" 2> "$OUT/examples_${CHAPTER}.log" ||
    { tail -20 "$OUT/examples_${CHAPTER}.log" >&2; exit 1; }
fi
# the counts of the DIGI files that the analyzers do not print (pileup per bunch crossing, the calorimeter frames, their
# pedestals and noise, TrackingParticles by origin): FWLite, companion section 4.5
python3 "$CHDIR/digiFileCounts_${CHAPTER}.py" "$OUT" "$pu_event" > "$OUT/counts_${CHAPTER}.txt" 2> "$OUT/counts_${CHAPTER}.log" ||
  { tail -20 "$OUT/counts_${CHAPTER}.log" >&2; exit 1; }
echo "  Thresholds: thresholds_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; examples: examples_${CHAPTER}.txt; counts: counts_${CHAPTER}.txt"
