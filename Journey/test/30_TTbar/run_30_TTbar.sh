#!/usr/bin/env bash
# Chapter 30, TTbar: the journey of an all-hadronic ttbar event through the 29 stops of the book, told by one figure:
# the masses of the b and bbar jets, of the W+ and W-, of the t and tbar at every stop (one number per particle and
# stop). The Constitution does not fully apply to this chapter (the user, 12 December 2026): one chapter for the 29 stops,
# no ledger page per stop.
# The event: Pythia 8 gg/qqbar -> ttbar, m_t = 172.5 GeV, both W to quarks (Configuration/GenProduction/python/
# TTbarAllHad_14TeV_TuneCP5_cfi.py), CP5, 13.6 TeV, no pTHat cut, the generator seed of the first event with the six
# quarks resolved (pT > 30 GeV, |eta| < 2.4, Delta R > 0.4: test/TTbar/01_ME/out/seedScan_01_ME.txt), the pileup of the
# bbbar journey (the same 995 collisions in bx -12..3, no new library).
# The stops are made by test/TTbar/runAll.sh (test/TTbar/<stop>/run_<stop>.sh, the cmsRun jobs of the book with
# FAMILY=TTbar; 16-23 and 25-28 read the files of 15, 24, 29 and run no job). This script then:
#   1. dumps the calorimeter cells of the cell stops (plugins/TTbarCellDump.cc, common/ttbarCells_cfg.py):
#        cells_sim_30_TTbar.root      10: the SimHits of the ttbar event (TTbar/10_SIM step2_SIM_signal_10_SIM.root)
#        cells_simpu_30_TTbar.root    10: the SimHits of the 64 in-time collisions (bbbar 10_SIM library, 747-810)
#        cells_digi_30_TTbar.root     11: the front-end frames of the mixed event (TTbar/11_DIGI)
#        cells_readout_30_TTbar.root  13: the frames read out (TTbar/13_FED, simEcalDigis and simHcalDigis)
#        cells_rechit_30_TTbar.root   15: the rec-hits (TTbar/15_CaloHit)
#   2. makes the jets of every stop and matches them to the six quarks of the top decays, the masses
#        (ttbarMass_30_TTbar.py): masses_30_TTbar.txt (printout), jets_30_TTbar.txt, ledger_30_TTbar.txt
#   3. draws the figure (ttbarPages_30_TTbar.py): ttbar_30_TTbar.pdf (+ PNG)
# Output in test/30_TTbar/out/. Kind of stage: none of its own (the chapter follows the whole journey).
set -euo pipefail
CHAPTER=30_TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
jitjet_build

ttbar() {  # ttbar <stop> <file>: an output of the TTbar journey
  local f=$TEST/TTbar/$1/out/$2
  [[ -s $f ]] || { echo "Missing $f: run test/TTbar/runAll.sh first" >&2; exit 1; }
  readlink -f "$f"
}
sim=$(ttbar 10_SIM step2_SIM_signal_10_SIM.root)
library=$(jitjet_bbbar 10_SIM step2_SIM_pileup_10_SIM.root)
digi=$(ttbar 11_DIGI step3_DIGI_mixed_11_DIGI.root)
raw=$(ttbar 13_FED step5_RAW_13_FED.root)
reco=$(ttbar 15_CaloHit step7_RECO_15_CaloHit.root)
ttbar 29_NanoAOD step9_NANO_29_NanoAOD.root > /dev/null   # the last stop: the chain is complete
grep -q "the same draw: yes" "$(ttbar 10_SIM draw_10_SIM.txt)" ||
  { echo "The mixing of TTbar/10_SIM did not draw the collisions of the bbbar book" >&2; exit 1; }

cells() {  # cells <kind> <name> <file> [eventsToProcess]
  local kind=$1 name=$2 file=$3 range=${4:-1:1:1-1:1:1}
  run_cmsrun "$COMMON/ttbarCells_cfg.py" "$OUT/cells_${name}_${CHAPTER}.log" kind="$kind" inputFiles="file:$file" \
    outputFile="cells_${name}_${CHAPTER}.root" eventsToProcess="$range" globalTag="$CONDITIONS" era="$ERA"
}
if (( RUN )); then
  cells sim sim "$sim"
  cells sim simpu "$library" "1:1:$((SKIP + 1))-1:1:$((SKIP + NPU))"
  cells digi digi "$digi"
  cells readout readout "$raw"
  cells rechit rechit "$reco"
fi
(( ANALYZE )) || exit 0

python3 "$CHDIR/ttbarMass_${CHAPTER}.py" "$TEST" "$OUT" > "$OUT/masses_${CHAPTER}.txt" 2> "$OUT/masses_${CHAPTER}.err" \
  || { tail -20 "$OUT/masses_${CHAPTER}.err" >&2; exit 1; }
python3 "$CHDIR/ttbarPages_${CHAPTER}.py" "$OUT/ledger_${CHAPTER}.txt" "$OUT/ttbar_${CHAPTER}.pdf" \
  "chapter 30: TTbar|all-hadronic ttbar, m_{t} = 172.5 GeV, 13.6 TeV|PU = $PU per bx, bx ${BUNCHES/,/..}" \
  > "$OUT/ttbarpages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/ttbarpages_${CHAPTER}.log" >&2; exit 1; }
pdf_pages_png "$OUT/ttbar_${CHAPTER}.pdf"
sed -n '/^== ttbarMass/,/^$/p' "$OUT/masses_${CHAPTER}.txt"
echo "  Numbers: masses_${CHAPTER}.txt, jets_${CHAPTER}.txt; figure: ttbar_${CHAPTER}.pdf"
