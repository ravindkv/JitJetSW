#!/usr/bin/env bash
# Chapter 26, BReg: the flavour-aware jet energy regression of UParT and ParticleNet: the visible correction and the
# neutrino correction. Kind of stage: adds energy (E+). Layout of doc/chapter/chapter_26_BReg.tex (Rule L2): the five
# sections of Rule B, B3 in one subsection per ingredient:
#   26.3.1  What the jet is missing        the neutrino of the B- decay, the response of the raw jet, the JEC of 24
#   26.3.2  The regression of UParT and ParticleNet   ptcorr (visible), ptnu (neutrinos), ptreslow/ptreshigh (16/84 %)
#   26.3.3  The numbers of our two jets    raw x ptcorr x ptnu against the generator jets with and without neutrinos
# Made by (CMSSW_15_0_5), in the PAT job of chapter 24 with the b tagging of chapter 25:
#   pfUnifiedParticleTransformerAK4JetTags (and ...V1JetTags): ptcorr, ptnu, ptreslow, ptreshigh
#   pfParticleNetFromMiniAODAK4PuppiCentralJetTags, pfParticleNetFromMiniAODAK4PuppiForwardJetTags,
#   pfParticleNetFromMiniAODAK4CHSCentralJetTags: the same four outputs
#   the NanoAOD variables UParTAK4RegPtRawCorr, UParTAK4RegPtRawCorrNeutrino, UParTAK4RegPtRawRes, PNetRegPtRawCorr,
#   PNetRegPtRawCorrNeutrino, PNetRegPtRawRes (PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py, chapter 29)
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root; the truth (the
#   generator jets with and without neutrinos, the neutrino, genMetTrue) from test/15_CaloHit/out/step7_RECO_15_CaloHit.root.
# No job of its own: the outputs of the networks are stored in the jets of the MiniAOD.
# Output in test/26_BReg/out/:
#   params_26_BReg.txt                 the effective parameters of the networks (recoParams.py on the cfg of 24)
#   breg_26_BReg.txt, ledger_26_BReg.txt, jets_26_BReg.txt   the numbers, the ledger, the table of the pages
#                                      (breg_26_BReg.py, FWLite)
#   breg_26_BReg.pdf, breg_26_BReg_<page>_run1_event1.png    the pages (bregPages_26_BReg.py): miss, reg, num, event
set -euo pipefail
CHAPTER=26_BReg
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
reco=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
(( ANALYZE )) || exit 0
python3 "$COMMON/recoParams.py" "$TEST/24_JEC/step8_MINIAOD_24_JEC_cfg.py" \
  pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags \
  pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour \
  > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/breg_${CHAPTER}.py" "$input" "$reco" "$OUT/ledger_${CHAPTER}.txt" "$OUT/jets_${CHAPTER}.txt" \
  > "$OUT/breg_${CHAPTER}.txt" 2> "$OUT/breg_${CHAPTER}.err" || { tail -20 "$OUT/breg_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "breg_${CHAPTER}_*_run1_event1.png" -delete
python3 "$CHDIR/bregPages_${CHAPTER}.py" "$OUT/jets_${CHAPTER}.txt" "$OUT/breg_${CHAPTER}.pdf" \
  "chapter 26: b-jet regression|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/bregpages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/bregpages_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/bregpages_${CHAPTER}.log"
sed -n '/^-- 1/,/^##/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: breg_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: breg_${CHAPTER}.pdf"
