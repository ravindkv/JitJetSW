#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 14, HLT: the High Level Trigger, the same HLT job as the bbbar book
# (HLT:@relval2025 = 2025v10 on the raw event of 13, FEVTDEBUGHLT with the same extra keep rules). One line of the book is
# left out: the check of the menu seeds against the L1 menu of 12 (python/hltL1Menu_cff.py), which needs the analyzer log
# of 12 and changes nothing with the 2025 L1 menu ("0 seeds changed" in the bbbar book). The jets of the stop for
# 30_TTbar: hltAK4PFJetsCorrected. The event is followed further whatever the HLT decides (the book follows its event too).
# Input (Rule E): test/TTbar/13_FED/out/step5_RAW_13_FED.root
# Output in test/TTbar/14_HLT/out/: step6_HLT_14_HLT.root/.log/.driver.log (config step6_HLT_14_HLT_cfg.py)
set -euo pipefail
CHAPTER=14_HLT
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
MENU=${MENU:-@relval2025}
input=$(jitjet_prev 13_FED step5_RAW_13_FED.root)
out=step6_HLT_${CHAPTER}.root
keep="'keep *_hltFixedGridRhoFastjetAll_*_*', 'keep *_hltFixedGridRhoFastjetAllCalo_*_*', 'keep *_hltVerticesPF_*_*'"
keep+=", 'keep *_hltDoubletRecoveryPFlowTrackSelectionHighPurity_*_*', 'keep recoPFClusters_hltParticleFlowCluster*_*_*'"
keep+=", 'keep recoPFRecHits_hltParticleFlowRecHit*_*_*', 'keep EcalRecHitsSorted_hltEcalRecHit_*_*'"
keep+=", 'keep HBHERecHitsSorted_hltHbhereco_*_*', 'keep HFRecHitsSorted_hltHfreco_*_*'"
keep+=", 'keep SiPixelClusteredmNewDetSetVector_hltSiPixelClusters_*_*'"
keep+=", 'keep SiStripClusteredmNewDetSetVector_hltSiStripRawToClustersFacility_*_*'"
keep+=", 'keep recoRecoChargedCandidates_*_*_HLT', 'keep recoMuons_*_*_HLT', 'keep recoTracks_hltL2Muons_*_*'"
keep+=", 'keep triggerTriggerFilterObjectWithRefs_*_*_HLT'"
customise="process.FEVTDEBUGHLToutput.outputCommands.extend([$keep])"
customise+='\n'"process.source.eventsToProcess = cms.untracked.VEventRange('$EVENT')"
echo "HLT:$MENU on event $EVENT of $(basename "$input")"
run_driver "$CHDIR/step6_HLT_${CHAPTER}_cfg.py" "$OUT/step6_HLT_${CHAPTER}.log" step6 --filein "file:$input" --conditions "$CONDITIONS" \
  --era "$ERA" --geometry "$GEOMETRY" -n -1 -s "HLT:$MENU" --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT \
  --fileout "file:$out" --customise_commands "$customise"
(( RUN )) || exit 0
[[ -s $OUT/$out ]] || { echo "No output produced: $OUT/$out" >&2; exit 1; }
