#!/usr/bin/env bash
# Chapter 12, L1T: the Level-1 trigger, the first checkpoint of the journey. The front-end frames of chapter 11 go
# through the emulator of the Run-3 (stage-2) Level-1 trigger (cmsDriver -s L1 = the SimL1Emulator sequence of the era
# Run3_2025), which does not change the event: it decides, in six steps, whether the event is kept.
#   step 1  the calorimeter trigger primitives (simEcalTriggerPrimitiveDigis, simHcalTriggerPrimitiveDigis), made from
#           the unsuppressed frames of chapter 11: one transverse energy per trigger tower and bunch crossing, and for
#           the ECAL the trigger-tower flags that will steer the selective readout of chapter 13
#   step 2  calorimeter Layer-1 (simCaloStage2Layer1Digis): ECAL + HCAL of a tower calibrated and summed
#   step 3  calorimeter Layer-2 (simCaloStage2Digis): jets, e/gamma, taus, energy sums
#   step 4  the muon trigger primitives (simDtTriggerPrimitiveDigis, simCscTriggerPrimitiveDigis, simMuonGEMPadDigis)
#           and the muon track finders (simKBmtfDigis, simOmtfDigis, simEmtfDigis)
#   step 5  the global muon trigger (simGmtStage2Digis)
#   step 6  the global trigger (simGtStage2Digis): every algorithm of the menu, the FinalOR: the Level-1 accept
# What happens after the accept, the readout and the packing into raw data, is chapter 13 (FED).
# The production DIGI step makes the primitives in the DIGI job; the book moves them here (python/digiReadout_cff.py:
# frontEnd in chapter 11, triggerPrimitives here, readout in chapter 13), with the same modules and parameters: none
# of them draws a random number, so their products are those of the DIGI job.
# ONE sample: the event as CMS sees it, the signal with its PU = 60 bunch crossings. Chapter 11 (DIGI) is the last
# stage at which the signal and the pileup exist apart; from this chapter on only the mixed event is followed.
# Input (Rule E): test/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root
# Output in test/12_L1T/out/:
#   step4_L1_12_L1T.root, .log, _cfg.driver.log        the L1 step (config test/12_L1T/step4_L1_12_L1T_cfg.py); it keeps the
#                                                      unsuppressed ECAL frames for the readout of chapter 13
#   l1t_12_L1T.log                                     the three analyzers (L1TCaloAnalyzer, L1TMuonAnalyzer, L1TGlobalAnalyzer)
#   l1t_12_L1T_{calo,muon,global}.pdf + PNG            their pages: the eta-phi display of the event at every step
#   trigPrim_12_L1T.pdf, .log + PNG                    step 1 in detail (TrigPrimAnalyzer): the primitives against the deposits
#                                                      of the signal, the trigger-tower flags, the time samples
#   trigprim_12_L1T.txt                                its numbers (common/trigPrimLedger.py)
#   thresholds_12_L1T.txt                              the parameters of the two primitive producers (common/digiThresholds.py)
#   settings_12_L1T.txt                                the parameters of every module of the L1 step (common/l1tSettings.py)
#   truth_12_L1T.txt                                   who made the L1 muons: the simulated particles behind them (common/l1tTruth.py)
#   ledger_12_L1T.txt                                  the ledger, step by step (common/l1tLedger.py)
# Variables: REUSE=1 (keep an existing L1 file); PU, BUNCHES of jitjet_common.sh label the pages
set -euo pipefail
CHAPTER=12_L1T
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
REUSE=${REUSE:-1}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 11_DIGI step3_DIGI_mixed_11_DIGI.root)
cfg=$CHDIR/step4_L1_${CHAPTER}_cfg.py
out=step4_L1_${CHAPTER}.root
# -s L1 alone is not a production configuration (the L1 emulator always runs behind the DIGI step): three lines are
# added. (1) The trigger primitives in front of the emulator (python/digiReadout_cff.py, triggerPrimitives; it also loads
# the HCAL trigger-tower geometry and the decoder of the HCAL trigger-primitive scale that Layer-1 needs, and keeps the
# unsuppressed ECAL frames, which the readout of chapter 13 reads). (2) The anomaly score of CICADA (simCaloStage2Layer1Summary), which the
# eight L1_CICADA_* algorithms of the menu cut on, is not in the event content. (3) The event of the book.
customise="from JitJetSW.Journey.digiReadout_cff import triggerPrimitives; process = triggerPrimitives(process)"
customise+='\n'"process.FEVTDEBUGoutput.outputCommands.append('keep *_simCaloStage2Layer1Summary_*_*')"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"

if (( REUSE )) && [[ -s $OUT/$out ]]; then
  echo "reusing $out"
else
  echo "trigger primitives + L1 on event $EVENT of $(basename "$input")"
  run_driver "$cfg" "$OUT/step4_L1_${CHAPTER}.log" step4 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" \
    -n -1 -s L1 --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout "file:$out" --customise_commands "$customise"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
fi
(( RUN && ANALYZE )) || exit 0

# ------------------------------------------------------------------------------------------ the six steps drawn and counted
a=l1t_${CHAPTER}
label="bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max"
# the pages of an earlier run (the number of jet pages depends on the event)
find "${OUT:?}" -maxdepth 1 -name "${a:?}_*.png" -delete
run_cmsrun "$COMMON/l1tAnalyzer_cfg.py" "$OUT/$a.log" inputFiles="file:$OUT/$out" maxEvents=1 eventsToProcess="$EVENT" \
  globalTag="$CONDITIONS" era="$ERA" geometry="$GEOMETRY" pdfPrefix="$a" savePNG="$PNG" sampleLabel="chapter 12: the Level-1 trigger of $YEAR|$label"
grep -E '^== L1T|^  TP (ECAL|HCAL):|^  Layer1 all|^  L1Jet [01]:|^  counts|^  TF counts|^  uGMT counts|^  decision' "$OUT/$a.log" | cut -c1-200
# step 1 in detail: the primitives against the energy the signal deposited (its PCaloHits, the only ones in the file),
# the trigger-tower flags (which steer the selective readout of chapter 13), the time samples
a=trigPrim_${CHAPTER}
find "${OUT:?}" -maxdepth 1 -name "${a:?}_*.png" -delete
run_cmsrun "$COMMON/trigPrimAnalyzer_cfg.py" "$OUT/$a.log" inputFiles="file:$OUT/$out" maxEvents=1 eventsToProcess="$EVENT" \
  globalTag="$CONDITIONS" era="$ERA" geometry="$GEOMETRY" pdfFile="$a.pdf" pngPrefix="$a" savePNG="$PNG" mixed=1 \
  sampleLabel="chapter 12, step 1: the trigger primitives|$label"
grep -E '^== TrigPrimAnalyzer|^  TP (ECAL|HCAL):' "$OUT/$a.log"
python3 "$COMMON/trigPrimLedger.py" "$OUT" "$CHAPTER" > "$OUT/trigprim_${CHAPTER}.txt" 2> "$OUT/trigprim_${CHAPTER}.log" || { tail -20 "$OUT/trigprim_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/digiThresholds.py" "$cfg" > "$OUT/thresholds_${CHAPTER}.txt" 2> "$OUT/thresholds_${CHAPTER}.log" || { tail -20 "$OUT/thresholds_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/l1tSettings.py" "$cfg" > "$OUT/settings_${CHAPTER}.txt" 2> "$OUT/settings_${CHAPTER}.log" || { tail -20 "$OUT/settings_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/l1tTruth.py" "$OUT" "$CHAPTER" > "$OUT/truth_${CHAPTER}.txt" 2> "$OUT/truth_${CHAPTER}.log" || { tail -20 "$OUT/truth_${CHAPTER}.log" >&2; exit 1; }
python3 "$COMMON/l1tLedger.py" "$OUT" "$CHAPTER" > "$OUT/ledger_${CHAPTER}.txt" 2> "$OUT/ledger_${CHAPTER}.log" || { tail -20 "$OUT/ledger_${CHAPTER}.log" >&2; exit 1; }
echo "  Settings: settings_${CHAPTER}.txt, thresholds_${CHAPTER}.txt; truth of the L1 muons: truth_${CHAPTER}.txt; primitives: trigprim_${CHAPTER}.txt;"
echo "  ledger: ledger_${CHAPTER}.txt"
