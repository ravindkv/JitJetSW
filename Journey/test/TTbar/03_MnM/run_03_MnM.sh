#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 03, MnM: matching and merging. The t tbar event is a leading-order 2 -> 2 process
# of Pythia8 alone (no external matrix element, no extra-jet samples), so nothing is matched or merged: as in the bbbar
# book the stage exists but is empty. No cmsRun: the check of the configuration of 02 is written to the log and the output
# of 02 is linked as the output of this stop (Rule E).
# Output in test/TTbar/03_MnM/out/: mnm_03_MnM.log, step1_GEN_03_MnM.root -> ../../02_PS/out/step1_GEN_02_PS.root
set -euo pipefail
CHAPTER=03_MnM
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
in=$(jitjet_prev 02_PS step1_GEN_02_PS.root)
cfg=$FAMDIR/02_PS/step1_GEN_02_PS_cfg.py
log=$FAMDIR/02_PS/out/step1_GEN_02_PS.log
{
  echo "== TTbar 03 MnM, $(date '+%Y-%m-%d %H:%M'): is any matching or merging configured for the ttbar event?"
  echo "-- generator fragment and Pythia8 parameters of $cfg"
  grep -nE "processParameters|Top:|6:m0|24:on|pTHatMin|PartonLevel|HadronLevel|Merging|JetMatching|LHE|UserHooks" "$cfg" || true
  echo "-- matching / merging settings in the Pythia8 banner of $log"
  if grep -qiE "Merging:|JetMatching|UserHooks" "$log"; then
    grep -niE "Merging:|JetMatching|UserHooks" "$log"
  else
    echo "   none: no Merging:*, JetMatching or UserHooks setting is active; the MnM stage does nothing to this event"
  fi
  echo "-- output of this stop = output of 02 (nothing changed): $OUT/step1_GEN_03_MnM.root"
} > "$OUT/mnm_03_MnM.log" 2>&1
ln -sfn "$in" "$OUT/step1_GEN_03_MnM.root"
tail -2 "$OUT/mnm_03_MnM.log"
