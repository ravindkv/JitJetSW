#!/usr/bin/env bash
# Chapter 28, MiniAOD: the PAT objects and the slimming: packed PF candidates, slimmed jets and MET, pruned generator
# particles. Kind of stage: removes energy, a little (E-). Layout of doc/chapter/chapter_28_MiniAOD.tex (Rule L2): the
# five sections of Rule B, B3 in one subsection per ingredient:
#   28.3.1  The event content                      RECOSIM against MINIAODSIM: the products and their size
#   28.3.2  Packed PF candidates                   one per PF candidate: the rounding, the track details, the weights
#   28.3.3  Slimmed jets, MET and the generator    the jet thresholds; pruned and packed generator particles
# Made by (CMSSW_15_0_5), in the PAT job of chapter 24:
#   packedPFCandidates, lostTracks (PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py, lostTracks_cfi.py)
#   slimmedJets, slimmedJetsPuppi (the cuts of selectedPatJets, selectedPatJetsPuppi in
#     PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py)
#   slimmedMETs, prunedGenParticles, packedGenParticles, slimmedGenJets, offlineSlimmedPrimaryVertices
#   the content: MINIAODSIMEventContent (PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root,
#   test/15_CaloHit/out/step7_RECO_15_CaloHit.root
# No job of its own: the PAT job, which writes the MiniAOD, is run in chapter 24; this chapter explains the part of it
# that makes its collections and analyses them on that file.
# Output in test/28_MiniAOD/out/:
#   size_reco_28_MiniAOD.txt, size_mini_28_MiniAOD.txt   edmEventSize -v of the two files
#   params_28_MiniAOD.txt                  the effective parameters of the slimming (recoParams.py on the cfg of 24)
#   mini_28_MiniAOD.txt, ledger_28_MiniAOD.txt, vectors_28_MiniAOD.txt   the numbers, the ledger, the page input
#                                          (mini_28_MiniAOD.py, FWLite)
#   mini_28_MiniAOD.pdf, mini_28_MiniAOD_<page>_run1_event1.png   the pages (miniPages_28_MiniAOD.py): content, packed,
#                                          slim, event
set -euo pipefail
CHAPTER=28_MiniAOD
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
reco=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
echo "  input (Rule E): $reco"
(( ANALYZE )) || exit 0
edmEventSize -v "$reco" > "$OUT/size_reco_${CHAPTER}.txt" 2>&1
edmEventSize -v "$input" > "$OUT/size_mini_${CHAPTER}.txt" 2>&1
python3 "$COMMON/recoParams.py" "$TEST/24_JEC/step8_MINIAOD_24_JEC_cfg.py" packedPFCandidates lostTracks \
  selectedPatJets selectedPatJetsPuppi slimmedJets slimmedJetsPuppi slimmedGenJets prunedGenParticles \
  packedGenParticles offlineSlimmedPrimaryVertices slimmedElectrons slimmedPhotons slimmedMuons \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/mini_${CHAPTER}.py" "$input" "$reco" "$OUT/size_reco_${CHAPTER}.txt" "$OUT/size_mini_${CHAPTER}.txt" \
  "$OUT/ledger_${CHAPTER}.txt" "$OUT/vectors_${CHAPTER}.txt" > "$OUT/mini_${CHAPTER}.txt" 2> "$OUT/mini_${CHAPTER}.err" \
  || { tail -20 "$OUT/mini_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "mini_${CHAPTER}_*_run1_event1.png" -delete
python3 "$CHDIR/miniPages_${CHAPTER}.py" "$OUT/vectors_${CHAPTER}.txt" "$OUT/mini_${CHAPTER}.pdf" \
  "chapter 28: MiniAOD|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/minipages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/minipages_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/minipages_${CHAPTER}.log"
sed -n '/^-- 2/,/^##/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: mini_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: mini_${CHAPTER}.pdf"
