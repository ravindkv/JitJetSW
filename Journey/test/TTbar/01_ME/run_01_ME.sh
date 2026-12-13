#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 01, ME: the hard process g g / q qbar -> t tbar with both tops decaying
# hadronically, t -> W+ b -> q qbar' b and tbar -> W- bbar -> q qbar' bbar (Pythia8 resonance decays, done at the process
# level), with ISR, FSR, MPI, hadronisation and decays off: the six quarks are the "jets" of this stop.
# The event: the bbbar book follows the first event of the default seeds. Here the event must give each of the six quarks
# a jet at every stop, so that the figure of 30_TTbar has one number per particle and stop. Two tests choose it:
#   RESOLVED (this stop): the six quarks of the matrix element have pT > 30 GeV, |eta| < 2.4, Delta R > 0.4 from each
#     other (common/ttbarTruth.py --resolved);
#   CLEAN (the full generator, the configuration of 06_Decay): every quark makes its own jet, the nearest anti-kT 0.4 jet
#     of the stable particles (no neutrinos) within Delta R < 0.4 is no other quark's and carries 0.7-1.3 of the quark's
#     pT (common/ttbarTruth.py --clean). The first resolved seed, 123456792, is not clean: its bbar gives most of its pT
#     to a gluon radiated at a large angle (its jet keeps 0.31 of it), its qbar- loses 42% (12 December 2026).
#   The reconstruction can still lose a jet (a soft b jet whose displaced tracks PUPPI gives to the pileup): 30_TTbar
#     reports it (WARNING_incomplete_30_TTbar.txt); such a seed goes into SCAN_REJECT and the scan is run again.
# The Pythia8 random engine is not reseeded between events (one engine per stream), so the k-th event of a job is not
# the same hard process at every generator stage; the TTbar journey therefore takes the FIRST seed, from the cmsDriver
# default 123456789 on, whose ONE event passes both tests: GENSEED of common/jitjet_common.sh (FAMILY=TTbar), the same
# seed in 01-06, so that the hard process is the same at every stage, and the event is 1:1:1 everywhere.
# SCAN=1 scans the seeds again (one cmsRun per seed, SCAN_JOBS at a time, at most SCAN_MAX seeds; the full generator job
# only for the resolved seeds) into out/scan/ and writes out/seedScan_01_ME.txt; without it the script checks that the
# event of GENSEED is resolved (WARNING_event_01_ME.txt otherwise).
# Fragment: Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py (Top:gg2ttbar, Top:qqbar2ttbar,
# 6:m0 = 172.5, 24:onMode W -> quarks, CP5), 13.6 TeV, PhaseSpace:pTHatMin = 0 (no cut).
# Output in test/TTbar/01_ME/out/: step1_GEN_01_ME.root/.log/.driver.log (config test/TTbar/01_ME/step1_GEN_01_ME_cfg.py),
# truth_01_ME.txt (the tops, Ws and quarks of the event, common/ttbarTruth.py), seedScan_01_ME.txt (SCAN=1)
set -euo pipefail
CHAPTER=01_ME
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_build
SCAN=${SCAN:-0}
SCAN_MAX=${SCAN_MAX:-60}
SCAN_JOBS=${SCAN_JOBS:-4}
SCAN_REJECT=${SCAN_REJECT:-}   # seeds that pass both tests but lose a jet in the reconstruction (30_TTbar)
seed0=123456789
desc="the matrix element g g / q qbar -> t tbar -> b q qbar' bbar q qbar'"

if (( SCAN )); then
  echo "Seed scan: the first seed from $seed0 on whose one event is resolved and clean (at most $SCAN_MAX seeds, $SCAN_JOBS at a time)"
  RUN=0 gen_stage off off off off off 1 "$desc" > /dev/null   # the configuration of this stop, written once
  cfg=$CHDIR/step1_GEN_${CHAPTER}_cfg.py
  full=$FAMDIR/06_Decay/step1_GEN_06_Decay_cfg.py   # the full generator (written by TTbar/06_Decay/run_06_Decay.sh)
  [[ -s $full ]] || { echo "Missing $full: run TTbar/06_Decay/run_06_Decay.sh once (RUN=0 is enough)" >&2; exit 1; }
  scan=$OUT/scan
  rm -rf "$scan"; mkdir -p "$scan"
  table=$OUT/seedScan_${CHAPTER}.txt
  {
    echo "== seed scan of $CHAPTER ($(date '+%Y-%m-%d %H:%M')): resolved = six quarks with pT > 30 GeV, |eta| < 2.4, dR > 0.4;"
    echo "   clean = every quark its own jet at the full generator (0.7 < jet pT / quark pT < 1.3); rejected: ${SCAN_REJECT:-none}"
  } > "$table"
  found=
  start=0
  while (( start < SCAN_MAX )) && [[ -z $found ]]; do
    pids=()
    for (( i = start; i < start + SCAN_JOBS && i < SCAN_MAX; ++i )); do
      s=$((seed0 + i))
      cat > "$scan/seed_${s}_cfg.py" <<EOF
exec(open('$cfg').read())
process.RandomNumberGeneratorService.generator.initialSeed = $s
process.FEVTDEBUGoutput.fileName = 'file:step1_GEN_seed$s.root'
EOF
      (cd "$scan" && cmsRun "seed_${s}_cfg.py" > "seed_$s.log" 2>&1) & pids+=($!)
    done
    for p in "${pids[@]}"; do wait "$p" || { echo "cmsRun failed in the seed scan (see $scan)" >&2; exit 1; }; done
    for (( i = start; i < start + SCAN_JOBS && i < SCAN_MAX; ++i )); do
      s=$((seed0 + i))
      if python3 "$COMMON/ttbarTruth.py" "$scan/step1_GEN_seed$s.root" --resolved > "$scan/truth_seed$s.txt" 2>&1; then
        [[ -z $found ]] || { echo "seed $s: resolved (not checked further)" >> "$table"; continue; }
        printf '%s\n' "exec(open('$full').read())" \
          "process.RandomNumberGeneratorService.generator.initialSeed = $s" \
          "process.FEVTDEBUGoutput.fileName = 'file:step1_GENfull_seed$s.root'" > "$scan/full_${s}_cfg.py"
        (cd "$scan" && cmsRun "full_${s}_cfg.py" > "full_$s.log" 2>&1) || { echo "cmsRun failed: $scan/full_$s.log" >&2; exit 1; }
        if python3 "$COMMON/ttbarTruth.py" "$scan/step1_GENfull_seed$s.root" --clean > "$scan/clean_seed$s.txt" 2>&1; then
          if [[ " $SCAN_REJECT " == *" $s "* ]]; then
            echo "seed $s: resolved, clean, rejected (SCAN_REJECT)" >> "$table"
          else
            echo "seed $s: resolved, clean" >> "$table"
            found=$s
          fi
        else
          echo "seed $s: resolved, not clean ($(grep '^clean' "$scan/clean_seed$s.txt" | sed 's/^clean[^:]*: no (//; s/)$//'))" >> "$table"
        fi
      else
        echo "seed $s: $(grep '^resolved' "$scan/truth_seed$s.txt" | sed 's/^resolved[^:]*: //')" >> "$table"
      fi
    done
    start=$((start + SCAN_JOBS))
  done
  [[ -n $found ]] || { echo "No resolved and clean event in $SCAN_MAX seeds" | tee -a "$table" >&2; exit 1; }
  echo "first resolved and clean seed: $found ($((found - seed0 + 1))-th seed)" | tee -a "$table"
  if [[ $found != "$GENSEED" ]]; then
    echo "  GENSEED of jitjet_common.sh is $GENSEED: set it to $found (FAMILY=TTbar) and rerun the TTbar journey"
  fi
  GENSEED=$found
  rm -f "$scan"/*.root   # the scan keeps its configurations, logs and truth printouts only
fi

echo "generator seed $GENSEED"
#         ISR FSR MPI Had Decay pages
gen_stage off off off off off  1 "$desc"
(( RUN )) || exit 0
rm -f "$OUT/WARNING_event_${CHAPTER}.txt"
if ! python3 "$COMMON/ttbarTruth.py" "$OUT/step1_GEN_${CHAPTER}.root" --event "$EVENT" --resolved > "$OUT/truth_${CHAPTER}.txt" 2>&1; then
  echo "WARNING: the event of seed $GENSEED is not resolved ($(grep '^resolved' "$OUT/truth_${CHAPTER}.txt")); run SCAN=1 $0" |
    tee "$OUT/WARNING_event_${CHAPTER}.txt"
fi
grep -E '^masses|^the tops|^resolved' "$OUT/truth_${CHAPTER}.txt" | sed 's/^/  /'
