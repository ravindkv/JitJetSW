#!/usr/bin/env bash
# Chapter 15, CaloHit: the offline local reconstruction of the calorimeters: the raw data unpacked, the ECAL and HCAL
# pulses fitted (out-of-time pileup subtracted), calibrated to GeV and zero-suppressed. A detector chapter (Rule J),
# the first of the way back: from the bytes of chapter 13 to energies.
# Kind of stage: removes energy (E-). Layout of doc/chapter/chapter_15_CaloHit.tex: the five sections of Rule B, B3 in
# one subsection per ingredient:
#   15.3.1  Unpacking the raw data                       ecalDigis, ecalPreshowerDigis, hcalDigis (RAW2DIGI)
#   15.3.2  ECAL: the amplitude of a pulse (multifit)    ecalMultiFitUncalibRecHit
#   15.3.3  ECAL: from ADC counts to GeV                 ecalRecHit, ecalPreshowerRecHit
#   15.3.4  HCAL barrel and endcap: MAHI                 hbhereco (HBHEPhase1Reconstructor, HBHEMahiParameters_cfi.py)
#   15.3.5  HF and HO                                    hfprereco, hfreco, horeco
#   15.3.6  Offline and HLT side by side                 the rec-hits of 14_HLT (step 2) against the offline ones
# ONE sample: the mixed event (Rule H). Input (Rule E): test/14_HLT/out/step6_HLT_14_HLT.root (the raw event of
# 13_FED with the HLT decision, the digis and the truth of the earlier chapters next to it)
# The job: the offline reconstruction of the book, ONE cmsRun job, run here and read by the chapters 16-29:
#   cmsDriver step7 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT
#   -> out/step7_RECO_15_CaloHit.root
#   the first part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in
#   Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py runs RECO, PAT and NANO in one job); the book
#   splits it at the same boundaries: RECO here, PAT in 24_JEC, NANO in 29_NanoAOD. FEVTDEBUGHLT keeps the raw data, the
#   HLT products and the truth of the mixing (TrackingParticles, genJets) next to the RECO collections. Two customise
#   lines, which change no reconstructed number: (1) keepReco of python/recoKeep_cff.py, a list of labels (not
#   keep *_*_*_RECO, which stops the 2025 job: chapter 15, step 1, yellow box) for what FEVTDEBUGHLT drops: the unpacked calorimeter digis, the uncalibrated ECAL rec-hits, the seeds and candidates of the tracking iterations and
#   the particle-flow rec-hits that 15, 16 and 19 show; one event, so the file stays small); (2) hbhereco.saveInfos:
#   the HBHE reconstructor also writes its input per channel (HBHEChannelInfo: the charge, pedestal and gain of every
#   time sample), for the MAHI example of chapter 15, step 4
# Output in test/15_CaloHit/out/:
#   step7_RECO_15_CaloHit.root, .log, _cfg.driver.log      the RECO job (read by 16-29)
#   content_15_CaloHit.txt                                edmDumpEventContent of the RECO file
#   dump_15_CaloHit.root, .log                            plugins/RecoDump.cc (test/common/recoDump_cfg.py, doCalo):
#                                                         the position and the conditions of every cell with a frame or a
#                                                         rec-hit (ADC to GeV, intercalibration, laser, pedestals, pulse
#                                                         shape, channel status, particle-flow thresholds)
#   params_15_CaloHit.txt                                 the effective parameters of the modules of 15.3 (recoParams.py)
#   hits_15_CaloHit.txt, ledger_15_CaloHit.txt            the numbers of the subsections and the ledger
#                                                         (caloHits_15_CaloHit.py, FWLite)
#   calo_15_CaloHit.pdf, calo_15_CaloHit_<page>_run1_event1.png
#                                                         the pages (caloPages_15_CaloHit.py): etaphi, ecalfit, mahi,
#                                                         bjet, bbarjet
# Variables: REUSE=1 (keep an existing RECO file; REUSE=0 runs it again, ~1 min)
set -euo pipefail
CHAPTER=15_CaloHit
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build
REUSE=${REUSE:-1}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 14_HLT step6_HLT_14_HLT.root)
echo "  input (Rule E): $input"
cfg=$CHDIR/step7_RECO_${CHAPTER}_cfg.py
out=step7_RECO_${CHAPTER}.root
customise="from JitJetSW.Journey.recoKeep_cff import keepReco; process = keepReco(process)"
customise+='\n'"process.hbhereco.saveInfos = True"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
if (( REUSE )) && [[ -s $OUT/$out ]]; then
  echo "reusing $out"
else
  echo "RECO on event $EVENT of $(basename "$input")"
  run_driver "$cfg" "$OUT/step7_RECO_${CHAPTER}.log" step7 --filein "file:$input" --conditions "$CONDITIONS" --era "$ERA" \
    --geometry "$GEOMETRY" -n -1 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT \
    --fileout "file:$out" --customise_commands "$customise"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
fi
(( RUN && ANALYZE )) || exit 0

# the products of the RECO file (by process), for the companions of 15-29
edmDumpEventContent "$OUT/$out" > "$OUT/content_${CHAPTER}.txt"
awk 'NR > 2 {print $NF}' "$OUT/content_${CHAPTER}.txt" | sort | uniq -c | sed 's/^/  products of process /'

# ------------------------------------------------------------------------------------------ positions and conditions
run_cmsrun "$COMMON/recoDump_cfg.py" "$OUT/dump_${CHAPTER}.log" inputFiles="file:$OUT/$out" outputFile="dump_${CHAPTER}.root" \
  globalTag="$CONDITIONS" era="$ERA" eventsToProcess="$EVENT" doCalo=1 withHLT=1
python3 "$COMMON/recoParams.py" "$cfg" ecalDigis ecalPreshowerDigis hcalDigis ecalMultiFitUncalibRecHit ecalRecHit \
  ecalPreshowerRecHit hbhereco hfprereco hfreco horeco > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" \
  || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }

# ------------------------------------------------------------------------------------------ the numbers and the pages
python3 "$CHDIR/caloHits_${CHAPTER}.py" "$OUT/$out" "$OUT/dump_${CHAPTER}.root" "$OUT/ledger_${CHAPTER}.txt" \
  "$(jitjet_prev 13_FED ledger_13_FED.txt)" > "$OUT/hits_${CHAPTER}.txt" 2> "$OUT/hits_${CHAPTER}.log" \
  || { tail -20 "$OUT/hits_${CHAPTER}.log" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "calo_${CHAPTER}_*.png" -delete
python3 "$CHDIR/caloPages_${CHAPTER}.py" "$OUT/$out" "$OUT/dump_${CHAPTER}.root" "$OUT/calo_${CHAPTER}.pdf" \
  "chapter 15: the calorimeter rec-hits|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/calo_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/calo_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/calo_${CHAPTER}.log"
sed -n '/^-- 2. Energy/,/^all/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: hits_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: calo_${CHAPTER}.pdf"
