#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 08, PU: pileup at generator level, BORROWED from the bbbar journey. No minimum-bias
# library is made here: the ttbar event gets the pileup of the bbbar book, the library of test/08_PU (1000 collisions,
# seeds 20241/20242) and the same draw of the MixingModule (mix seed 12345, Poisson(PU = 60) per bunch crossing in bx
# -12..3, the library in sequence). The draw does not depend on the signal event: this script makes it again with the
# ttbar event (common/pileupDraw_cfg.py -> out/draw_08_PU.txt) and checks that it puts the same library events in time,
# SKIP + 1 .. SKIP + NPU (WARNING_intime_08_PU.txt otherwise), so that the ttbar event carries exactly the pileup of the
# bbbar event at every later stop.
#   the overlay: the stable particles of the NPU in-time collisions are added to the ttbar final state
#   (python/genJetPileup_cff.py, the MixingModule on the HepMC record only) and the anti-kT clustering of 07 runs on the
#   sum (ak4GenJetsPU), as in test/08_PU (no pages)
# Input (Rule E): test/TTbar/07_GenJet/out/step2_GENJET_07_GenJet.root (signal), test/08_PU/out/step1_GEN_MinBias_08_PU.root
# (the pileup library of the bbbar journey)
# Output in test/TTbar/08_PU/out/: draw_08_PU.root/.log/.txt, step2_GENJETPU_08_PU.root (genParticlesPU, collisionId 0 =
# signal, and the jets of the overlay), genJetPileup_08_PU.root/.log
set -euo pipefail
CHAPTER=08_PU
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
MIXSEED=${MIXSEED:-12345}
JETS=${JETS:-ak4GenJetsPU}
JETPTMIN=${JETPTMIN:-3}
signal=$(jitjet_prev 07_GenJet step2_GENJET_07_GenJet.root)
lib=$(jitjet_bbbar 08_PU step1_GEN_MinBias_08_PU.root)
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
(( RUN )) || exit 0
echo "the draw of the bbbar book with the ttbar event: Poisson($PU) per bunch crossing in $bx_min..$bx_max, mix seed $MIXSEED"
run_cmsrun "$COMMON/pileupDraw_cfg.py" "$OUT/draw_${CHAPTER}.log" inputFiles="file:$signal" pileupFiles="file:$lib" \
  eventsToProcess="$EVENT" nPileup="$PU" minBunch="$bx_min" maxBunch="$bx_max" mixSeed="$MIXSEED" outputFile="draw_${CHAPTER}.root"
python3 "$COMMON/pileupDraw.py" "$OUT/draw_${CHAPTER}.root" --bunches="$BUNCHES" --library 1000 > "$OUT/draw_${CHAPTER}.txt" \
  2>> "$OUT/draw_${CHAPTER}.log" || { tail -20 "$OUT/draw_${CHAPTER}.log" >&2; exit 1; }
grep -E "^early|^library" "$OUT/draw_${CHAPTER}.txt"
read -r early intime total < <(awk '/^skip / { print $2, $4, $6 }' "$OUT/draw_${CHAPTER}.txt")
rm -f "$OUT/WARNING_intime_${CHAPTER}.txt"
if [[ $early != "$SKIP" || $intime != "$NPU" ]]; then
  echo "WARNING: the draw puts library events $((early + 1))-$((early + intime)) in time, not $((SKIP + 1))-$((SKIP + NPU)) as in the bbbar book" | tee "$OUT/WARNING_intime_${CHAPTER}.txt"
else
  echo "  the same draw as the bbbar book: library events $((SKIP + 1))-$((SKIP + NPU)) in time"
fi
prefix=genJetPileup_${CHAPTER}
echo "signal event $EVENT + $NPU in-time collisions (library events $((SKIP + 1))-$((SKIP + NPU))), anti-kT on the sum: $JETS"
run_cmsrun "$COMMON/genJetPileup_cfg.py" "$OUT/$prefix.log" inputFiles="file:$signal" pileupFiles="file:$lib" eventsToProcess="$EVENT" \
  nPileup="$NPU" skipPileup="$SKIP" pileupType=fixed pileupSeed=20243 jetPtMin="$JETPTMIN" jets="$JETS" \
  outputFile="$prefix.root" edmOutput="step2_GENJETPU_${CHAPTER}.root" maxEvents=-1
[[ -s $OUT/step2_GENJETPU_${CHAPTER}.root ]] || { echo "No output produced: step2_GENJETPU_${CHAPTER}.root" >&2; exit 1; }
