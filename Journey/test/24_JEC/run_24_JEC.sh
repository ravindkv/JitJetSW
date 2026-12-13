#!/usr/bin/env bash
# Chapter 24, JEC: the factorised jet energy corrections of the global tag applied to the jets by PAT: L1FastJet,
# L2Relative, L3Absolute. Kind of stage: adds and removes energy (E+-). Layout of doc/chapter/chapter_24_JEC.tex: the
# five sections of Rule B, B3 in one subsection per ingredient (Rule L2):
#   24.3.1  The PAT job and the payloads           cmsDriver step8 -s PAT; JetCorrectorDBReader: the payloads to text
#   24.3.2  L1FastJet: the pileup offset           rho x area x a function of eta and pT; CHS jets only
#   24.3.3  L2Relative and L3Absolute: the response   a function of eta and pT from simulation; L3Absolute = 1
#   24.3.4  PUPPI jets                             L2Relative and L3Absolute only
# Made by (CMSSW_15_0_5): patJetCorrFactors, patJetCorrFactorsPuppi (PhysicsTools/PatAlgos/python/recoLayer0/
#   jetCorrFactors_cfi.py, slimming/miniAOD_tools.py), patJets, slimmedJets, slimmedJetsPuppi; the payloads
#   JetCorrectorParametersCollection AK4PFchs and AK4PFPuppi of the global tag (auto:phase1_2025_realistic).
# ONE sample: the mixed event (Rule H). Input (Rule E): test/15_CaloHit/out/step7_RECO_15_CaloHit.root.
# The job: cmsDriver step8 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM, the PAT part of step 3 of the 2025
#   RelVals (upgradeStepDict['RecoNano'] in Configuration/PyReleaseValidation/python/relval_steps.py), run here on the
#   RECO file of 15. The jet corrections are applied by PAT, so the MiniAOD job belongs to this chapter; 25-29 read its
#   file. The output keeps, besides MINIAODSIM, the PAT jets before the selection (patJets, patJetsPuppi).
# Output in test/24_JEC/out/:
#   step8_MINIAOD_24_JEC.root, .log, step8_MINIAOD_24_JEC_cfg.driver.log      the PAT job (read by 25-29)
#   jec_24_JEC_<level>_<label>.txt, jecPayloads_24_JEC.log                     the payloads of the global tag, as text
#   gt_24_JEC.txt                       the JEC tags of the global tag and their insertion time (conddb, if reachable)
#   params_24_JEC.txt                   the effective parameters of the PAT modules (recoParams.py)
#   jec_24_JEC.txt, ledger_24_JEC.txt, jets_24_JEC.txt    the numbers of the subsections, the ledger, the jet table
#                                       (jec_24_JEC.py, FWLite)
#   jec_24_JEC.pdf, jec_24_JEC_<page>_run1_event1.png     the pages (jecPages_24_JEC.py): l1, l2pt, l2eta, steps, etaphi
# Variables: REUSE=1 (keep an existing MiniAOD file; REUSE=0 runs the PAT job again, ~2 min)
set -euo pipefail
CHAPTER=24_JEC
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
REUSE=${REUSE:-1}
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $input"
cfg=$CHDIR/step8_MINIAOD_${CHAPTER}_cfg.py
out=step8_MINIAOD_${CHAPTER}.root
customise="process.MINIAODSIMoutput.outputCommands.extend(['keep *_patJets_*_PAT', 'keep *_patJetsPuppi_*_PAT'])"
if (( REUSE )) && [[ -s $OUT/$out ]]; then
  echo "reusing $out"
else
  echo "PAT on $(basename "$input")"
  run_driver "$cfg" "$OUT/step8_MINIAOD_${CHAPTER}.log" step8 --filein "file:$input" --conditions "$CONDITIONS" \
    --era "$ERA" --geometry "$GEOMETRY" -n -1 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM \
    --fileout "file:$out" --customise_commands "$customise"
  (( RUN )) && { [[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }; }
fi
(( RUN && ANALYZE )) || exit 0

# the payloads of the global tag, as text (the same as patJetCorrFactors reads)
find "${OUT:?}" -maxdepth 1 -name "jec_${CHAPTER}_*_AK4PF*.txt" -delete
run_cmsrun "$CHDIR/jecPayloads_${CHAPTER}_cfg.py" "$OUT/jecPayloads_${CHAPTER}.log" gt="$CONDITIONS" \
  prefix="jec_${CHAPTER}" labels=AK4PFchs,AK4PFPuppi
# the tags behind the labels (conddb needs the conditions database: skipped with a note if it is not reachable)
gt=$(python3 -c "from Configuration.AlCa.autoCond import autoCond; print(autoCond['${CONDITIONS#auto:}'])" 2>/dev/null \
  || echo "$CONDITIONS")
{
  echo "== global tag $CONDITIONS = $gt: the jet corrections of the offline jets (conddb list; record, label, tag)"
  if timeout 300 conddb list "$gt" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' > "$OUT/gt_${CHAPTER}.full"; then
    awk '$1 == "JetCorrectionsRecord" && $2 ~ /^AK(4PFchs|4PFPuppi|8PFPuppi|4PF|4Calo)$/ {print $1, $2, $3}' "$OUT/gt_${CHAPTER}.full"
    for tag in $(awk '$1 == "JetCorrectionsRecord" && $2 ~ /^AK4PF(chs|Puppi)$/ {print $3}' "$OUT/gt_${CHAPTER}.full"); do
      echo "== $tag"; timeout 300 conddb list "$tag" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -v " INFO: "
    done
  fi
  grep -q JetCorrectionsRecord "$OUT/gt_${CHAPTER}.full" || echo "conddb not reachable: $(head -1 "$OUT/gt_${CHAPTER}.full")"
} > "$OUT/gt_${CHAPTER}.txt"
rm -f "$OUT/gt_${CHAPTER}.full"
python3 "$COMMON/recoParams.py" "$cfg" patJetCorrFactors patJetCorrFactorsPuppi patJets patJetsPuppi selectedPatJets \
  selectedPatJetsPuppi slimmedJets slimmedJetsPuppi updatedPatJetCorrFactorsTransientCorrectedSlimmedDeepFlavour \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/jec_${CHAPTER}.py" "$OUT/$out" "$input" "$OUT/jec_${CHAPTER}" "$OUT/ledger_${CHAPTER}.txt" \
  > "$OUT/jec_${CHAPTER}.txt" 2> "$OUT/jec_${CHAPTER}.err" || { tail -20 "$OUT/jec_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "jec_${CHAPTER}_*_run1_event1.png" -delete
python3 "$CHDIR/jecPages_${CHAPTER}.py" "$OUT/jets_${CHAPTER}.txt" "$OUT/jec_${CHAPTER}" "$OUT/jec_${CHAPTER}.pdf" \
  "chapter 24: the corrections|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/jecpages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/jecpages_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/jecpages_${CHAPTER}.log"
sed -n '/^-- 1/,/^$/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: jec_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: jec_${CHAPTER}.pdf"
