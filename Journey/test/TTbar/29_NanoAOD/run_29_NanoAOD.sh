#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 29, NanoAOD: the NANO job of the book (cmsDriver step9 -s NANO, the flat
# NANOAODSIM) on the MiniAOD of 24. The jets of the stop for 30_TTbar: the Jet table (AK4 PUPPI, pT > 15 GeV, the numbers
# rounded to their mantissa bits), with the regression of UParT for the b jets (Jet_UParTAK4RegPtRawCorr, ...Neutrino).
# Input (Rule E): test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root (the stops 25-28 read it too)
# Output in test/TTbar/29_NanoAOD/out/: step9_NANO_29_NanoAOD.root/.log/.driver.log (config step9_NANO_29_NanoAOD_cfg.py)
set -euo pipefail
CHAPTER=29_NanoAOD
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
jitjet_prev 28_MiniAOD note_28_MiniAOD.txt > /dev/null   # the chain (Rule E)
out=step9_NANO_${CHAPTER}.root
echo "NANO on $(basename "$input")"
run_driver "$CHDIR/step9_NANO_${CHAPTER}_cfg.py" "$OUT/step9_NANO_${CHAPTER}.log" step9 --filein "file:$input" \
  --conditions "$CONDITIONS" --era "$ERA" --geometry "$GEOMETRY" -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM \
  --fileout "file:$out"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
