#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 25, BTag: the b tagging (UParT, DeepJet, ParticleNet) on the MiniAOD of 24.
# No job: as in the bbbar book this stage is a part of the job of 24_JEC (step8_MINIAOD_24_JEC.root), which holds its products.
# The jets of the stop, built by test/30_TTbar from that file: slimmedJetsPuppi as in 24 (b tagging changes no energy); the UParT BvsAll score of the jets of the b and bbar quarks is written next to the masses.
# Input (Rule E): test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root (the chain) and test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root
# Output in test/TTbar/25_BTag/out/: note_25_BTag.txt (what the stop reads; the link of the chain for the next stop)
set -euo pipefail
CHAPTER=25_BTag
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root > /dev/null
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
{
  echo "== TTbar stop $CHAPTER ($(date '+%Y-%m-%d %H:%M')): no job, the products are in $input"
  echo "the jets of the stop (30_TTbar): slimmedJetsPuppi as in 24 (b tagging changes no energy); the UParT BvsAll score of the jets of the b and bbar quarks is written next to the masses."
} > "$OUT/note_${CHAPTER}.txt"
cat "$OUT/note_${CHAPTER}.txt"
