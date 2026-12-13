#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 26, BReg: the b-jet energy regression of UParT and ParticleNet on the MiniAOD of 24.
# No job: as in the bbbar book this stage is a part of the job of 24_JEC (step8_MINIAOD_24_JEC.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: slimmedJetsPuppi of 24 with the jets of the b and bbar quarks replaced by their regressed four-vectors, raw x ptcorr x ptnu of UParT (ParticleNet where UParT gives none, as NanoAOD), as in chapter 26.
# Input (Rule E): test/TTbar/25_BTag/out/note_25_BTag.txt (the chain) and test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root
# Output in test/TTbar/26_BReg/out/: note_26_BReg.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=26_BReg
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 25_BTag note_25_BTag.txt > /dev/null
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): slimmedJetsPuppi of 24 with the jets of the b and bbar quarks replaced by their regressed four-vectors, raw x ptcorr x ptnu of UParT (ParticleNet where UParT gives none, as NanoAOD), as in chapter 26."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
