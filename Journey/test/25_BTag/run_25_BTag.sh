#!/usr/bin/env bash
# Chapter 25, BTag: b tagging: the impact parameters, the secondary vertices and the neural networks (DeepJet,
# ParticleNet, UParT). Kind of stage: a reconstruction step, the energy unchanged (E0): a score, not an energy. Layout of
# doc/chapter/chapter_25_BTag.tex (Rule L1): B1, B2, one section per step, B4, B5:
#   step 1  the tracks that miss the vertex      pfImpactParameterTagInfos: the impact parameters and their significance
#   step 2  the secondary vertices               the inclusive vertex finder (RECO), slimmedSecondaryVertices (MiniAOD)
#   step 3  the networks                         DeepJet, ParticleNet, UParT: what they are given, what they say
#   step 4  the decision                         the discriminators of every jet; the hadron flavour of the truth
# Made by (CMSSW_15_0_5): inclusiveCandidateVertexFinder .. inclusiveCandidateSecondaryVertices
#   (RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py, the RECO job of 15), slimmedSecondaryVertices and
#   the taggers of the PAT job of 24 (PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py: pfDeepFlavour*,
#   pfParticleNetFromMiniAODAK4Puppi*, pfUnifiedParticleTransformerAK4*), patJetFlavourAssociation (the hadron flavour
#   from ghost B hadrons, PhysicsTools/PatAlgos/python/mcMatchLayer0/jetFlavourId_cff.py).
# ONE sample: the mixed event (Rule H). Input (Rule E): test/24_JEC/out/step8_MINIAOD_24_JEC.root; the truth from
#   test/15_CaloHit/out/step7_RECO_15_CaloHit.root (generator particles, TrackingParticles) and the hit association of
#   the tracks of chapter 16 (test/16_Track/out/dump_16_Track.root).
# The small job (Rule L): btagInfos_25_BTag_cfg.py makes the b tagging of the PAT job again on the MiniAOD and keeps the
#   tag infos (the inputs of the taggers), which the MiniAOD does not store; its scores are checked against the stored ones.
# Output in test/25_BTag/out/:
#   btagInfos_25_BTag.root, .log            the small job
#   params_25_BTag.txt                      the effective parameters of the modules (recoParams.py on the cfg of 24 and 15)
#   btag_25_BTag.txt, ledger_25_BTag.txt, tracks_25_BTag.txt   the numbers of the steps, the ledger, the table of the
#                                           pages (btag_25_BTag.py, FWLite)
#   btag_25_BTag.pdf, btag_25_BTag_<page>_run1_event1.png      the pages (btagPages_25_BTag.py): xy, rz, scores, discr, etaphi
set -euo pipefail
CHAPTER=25_BTag
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../common/jitjet_common.sh"
jitjet_init
bx_min=${BUNCHES%,*}; bx_max=${BUNCHES#*,}
input=$(jitjet_prev 24_JEC step8_MINIAOD_24_JEC.root)
echo "  input (Rule E): $input"
reco=$(jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root)
dump=$(jitjet_prev 16_Track dump_16_Track.root)
(( RUN )) || exit 0
run_cmsrun "$CHDIR/btagInfos_${CHAPTER}_cfg.py" "$OUT/btagInfos_${CHAPTER}.log" gt="$CONDITIONS" input="file:$input" \
  output="btagInfos_${CHAPTER}.root"
(( ANALYZE )) || exit 0
{
  python3 "$COMMON/recoParams.py" "$TEST/24_JEC/step8_MINIAOD_24_JEC_cfg.py" \
    pfImpactParameterTagInfosSlimmedPuppiWithDeepTags pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags \
    pfDeepFlavourTagInfosSlimmedPuppiWithDeepTags pfDeepFlavourJetTagsSlimmedPuppiWithDeepTags \
    pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags \
    pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags \
    pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags \
    pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags \
    pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags \
    pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags \
    pfUnifiedParticleTransformerAK4DiscriminatorsJetTagsSlimmedPuppiWithDeepTags \
    pfImpactParameterTagInfosPuppi pfTrackCountingHighEffBJetTagsPuppi patJetFlavourAssociationPuppi slimmedSecondaryVertices
  python3 "$COMMON/recoParams.py" "$TEST/15_CaloHit/step7_RECO_15_CaloHit_cfg.py" inclusiveCandidateVertexFinder \
    candidateVertexMerger candidateVertexArbitrator inclusiveCandidateSecondaryVertices
} > "$OUT/params_${CHAPTER}.txt" 2> "$OUT/params_${CHAPTER}.log" || { tail -20 "$OUT/params_${CHAPTER}.log" >&2; exit 1; }
python3 "$CHDIR/btag_${CHAPTER}.py" "$OUT/btagInfos_${CHAPTER}.root" "$reco" "$OUT/ledger_${CHAPTER}.txt" \
  "$OUT/tracks_${CHAPTER}.txt" "$dump" > "$OUT/btag_${CHAPTER}.txt" 2> "$OUT/btag_${CHAPTER}.err" \
  || { tail -20 "$OUT/btag_${CHAPTER}.err" >&2; exit 1; }
find "${OUT:?}" -maxdepth 1 -name "btag_${CHAPTER}_*_run1_event1.png" -delete
python3 "$CHDIR/btagPages_${CHAPTER}.py" "$OUT/tracks_${CHAPTER}.txt" "$OUT/btag_${CHAPTER}.pdf" \
  "chapter 25: b tagging|bbbar, pTHat > $PTHATMIN GeV, 13.6 TeV|with PU = $PU per bx, bx $bx_min..$bx_max" \
  > "$OUT/btagpages_${CHAPTER}.log" 2>&1 || { tail -20 "$OUT/btagpages_${CHAPTER}.log" >&2; exit 1; }
cat "$OUT/btagpages_${CHAPTER}.log"
sed -n '/^-- 2/,/^##/p' "$OUT/ledger_${CHAPTER}.txt"
echo "  Numbers: btag_${CHAPTER}.txt; ledger: ledger_${CHAPTER}.txt; pages: btag_${CHAPTER}.pdf"
