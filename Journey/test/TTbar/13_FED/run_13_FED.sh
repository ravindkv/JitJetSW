#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 13, FED: the readout after the Level-1 accept, the same DIGI2RAW job as the bbbar
# book (python/digiReadout_cff.py readout: the ECAL selective readout, the preshower and HCAL zero suppression, the packers,
# the event builder; only an accepted event is written). The round trip of the book (RAW2DIGI) is not repeated.
# Input (Rule E): test/TTbar/12_L1T/out/step4_L1_12_L1T.root
# Output in test/TTbar/13_FED/out/: step5_RAW_13_FED.root/.log/.driver.log (config step5_RAW_13_FED_cfg.py). If the Level-1
# trigger rejects the event, the file is empty and the script stops: the journey of this event ends at 12.
set -euo pipefail
CHAPTER=13_FED
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
input=$(jitjet_prev 12_L1T step4_L1_12_L1T.root)
out=step5_RAW_${CHAPTER}.root
customise="from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
echo "accept + readout + DIGI2RAW on event $EVENT of $(basename "$input")"
run_driver "$CHDIR/step5_RAW_${CHAPTER}_cfg.py" "$OUT/step5_RAW_${CHAPTER}.log" step5 --filein "file:$input" --conditions "$CONDITIONS" \
  --era "$ERA" --geometry "$GEOMETRY" -n -1 -s DIGI2RAW --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG \
  --fileout "file:$out" --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
n=$(edmFileUtil -e "file:$OUT/$out" 2>/dev/null | grep -oE "[0-9]+ events" | head -1 | cut -d' ' -f1)
[[ ${n:-0} -ge 1 ]] || { echo "The Level-1 trigger did not accept the event: $out is empty" >&2; exit 1; }
echo "  accepted by the Level-1 trigger: $n event in $out"
