# [E0] Chapter 14, HLT: technical companion

The technical companion of `doc/chapter/chapter_14_HLT.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`, `$J` is
`$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the
development branch). `HLT_GRun_cff.py` below is `HLTrigger/Configuration/python/HLT_GRun_cff.py`; its line numbers are
those of `HLT_2025v10_cff.py` too (the two files differ in five lines of names and table: `diff` gives 10 lines,
1, 3, 12, 87543, 87546).

What is new here and explained here: the HLT step (`-s HLT:@relval2025`), the menu `2025v10` and its path, filter,
seed and prescale modules, the HLT reconstruction (calo jets, pixel tracks and vertices, the HLT particle flow and its
jets, the HLT jet energy corrections), the datasets and streams; `python/hltL1Menu_cff.py` (`adaptSeedsToL1Menu`), the
four analyzers `HLTPathAnalyzer`, `HLTCaloAnalyzer`, `HLTTrackAnalyzer`, `HLTPFAnalyzer` (`plugins/`, with
`plugins/HLTDisplay.h`), their configuration `common/hltAnalyzer_cfg.py`, and the scripts `common/hltMenu.py` and
`common/hltLedger.py`. Explained elsewhere and only pointed to: `--era`, `--conditions`, `--geometry`: see
`chapter_08_PU.md`; the raw data, the FEDs, the packers and unpackers: see `chapter_13_FED.md`; the Level-1 menu, the
algorithms, the object map, the CICADA score: see `chapter_12_L1T.md`.

History of the outputs: since 21 November 2026 the chapter runs on bx -12..3 (the outputs of the bx -1..1 version are
in `test/tmp/out_bx-1to1/14_HLT/`); until 5 December 2026 the packing into raw data was the first part of this job
(`-s DIGI2RAW,HLT:@relval2025` on the L1 file of chapter 12, then chapter 13 of the book); it is now chapter 13 (FED),
and the decision is the same path for path (899 -> 898 paths in the job, the path `digi2raw_step` gone; 4783 -> 4780
modules; 3121 -> 3120 products of the process `HLT`; against `test/tmp/out_before_fed/13_HLT/`). The V1 version of this
chapter (Constitution V1: a ledger section and an "Open problems for Phase-2" section) is in the git history; what
moved where is listed at the end.

## Overview

```mermaid
flowchart LR
  raw["13_FED/out/step5_RAW_13_FED.root<br/>rawDataCollector (DIGI2RAW)"] --> drv
  l1log["12_L1T/out/l1t_12_L1T.log<br/>the 465 algo: lines"] --> drv
  drv["cmsDriver.py step6 -s HLT:@relval2025<br/>HLT_2025v10_cff.py (= GRun)<br/>+ python/hltL1Menu_cff.py adaptSeedsToL1Menu"] --> cfg["14_HLT/step6_HLT_14_HLT_cfg.py"]
  cfg --> run["cmsRun: process HLT, 898 paths<br/>HLTL1TSeed, HLTPrescaler, calo, pixel, mkFit,<br/>PFProducer, HLT1PFJet ... TriggerResults"]
  run --> out["out/step6_HLT_14_HLT.root (39.4 MB)"]
  out --> ana["common/hltAnalyzer_cfg.py:<br/>HLTPathAnalyzer, HLTCaloAnalyzer,<br/>HLTTrackAnalyzer, HLTPFAnalyzer<br/>(plugins/, HLTDisplay.h)"]
  ana --> pdf["hlt_14_HLT_{seed,calo,track,pf}.pdf/.png<br/>hlt_14_HLT.log"]
  cfg --> menu["common/hltMenu.py"] --> menut["menu_14_HLT.txt"]
  pdf --> led["common/hltLedger.py"] --> ledt["ledger_14_HLT.txt"]
  out --> next["chapter 15_CaloHit and the reconstruction"]
```

One `cmsDriver.py` command writes the HLT configuration, one `cmsRun` job runs it on the event, one `cmsRun` job runs
the four analyzers on its output, and two python scripts read the configuration (`hltMenu.py`) and the analyzer log
(`hltLedger.py`).

### How to run

    ./14_HLT/run_14_HLT.sh            # the chapter
    ./14_HLT/run_14_HLT_2024.sh       # the year comparison (Rule D5): the 2024 settings, into 14_HLT/out2024/

`run_14_HLT.sh` takes `PU`, `BUNCHES`, `YEAR=2025`, `EVENT=1:1:1` and the conditions from `common/jitjet_common.sh`.
Its own variables: `REUSE=1` (keep an existing `step6_HLT_14_HLT.root`; `REUSE=0` remakes it), `MENU=@relval2025` (the
menu of `-s HLT:<MENU>`; `MENU=GRun` gives the same modules under the table name `/dev/CMSSW_15_0_0/GRun/V62`); the
common ones are `RUN=0` (only write the configuration), `ANALYZE=0` (skip the analyzers) and `PNG=0` (no PNG pages).
Its inputs come through `jitjet_prev`: `13_FED/out/step5_RAW_13_FED.root` and `12_L1T/out/l1t_12_L1T.log`.
`run_14_HLT_2024.sh` is the same with `YEAR=2024` (`auto:phase1_2024_realistic` = `150X_mcRun3_2024_realistic_v2`,
`Run3_2024`), `OUT=14_HLT/out2024`, the configuration `14_HLT/step6_HLT_2024_14_HLT_cfg.py`, `MENU=GRun` (the release
has no 2024 physics menu: `HLT:@relval2024` is `Fake2`, three paths) and the inputs `13_FED/out2024/` and
`12_L1T/out2024/`; run `12_L1T/run_12_L1T_2024.sh` and `13_FED/run_13_FED_2024.sh` first.

### The cmsDriver.py command

From the header of `14_HLT/step6_HLT_14_HLT_cfg.py` ("with command line options"; the cmsDriver output is
`out/step6_HLT_14_HLT_cfg.driver.log`):

```bash
cmsDriver.py step6 --filein file:$J/test/13_FED/out/step5_RAW_13_FED.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended \
  -n -1 -s HLT:@relval2025 --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT --fileout file:step6_HLT_14_HLT.root \
  --customise_commands "from JitJetSW.Journey.hltL1Menu_cff import adaptSeedsToL1Menu; process = adaptSeedsToL1Menu(process, '$J/test/12_L1T/out/l1t_12_L1T.log')
process.FEVTDEBUGHLToutput.outputCommands.extend(['keep *_hltFixedGridRhoFastjetAll_*_*', 'keep *_hltFixedGridRhoFastjetAllCalo_*_*', 'keep *_hltVerticesPF_*_*', 'keep *_hltDoubletRecoveryPFlowTrackSelectionHighPurity_*_*', 'keep recoPFClusters_hltParticleFlowCluster*_*_*', 'keep recoPFRecHits_hltParticleFlowRecHit*_*_*', 'keep EcalRecHitsSorted_hltEcalRecHit_*_*', 'keep HBHERecHitsSorted_hltHbhereco_*_*', 'keep HFRecHitsSorted_hltHfreco_*_*', 'keep SiPixelClusteredmNewDetSetVector_hltSiPixelClusters_*_*', 'keep SiStripClusteredmNewDetSetVector_hltSiStripRawToClustersFacility_*_*', 'keep recoRecoChargedCandidates_*_*_HLT', 'keep recoMuons_*_*_HLT', 'keep recoTracks_hltL2Muons_*_*', 'keep triggerTriggerFilterObjectWithRefs_*_*_HLT'])
process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/14_HLT/step6_HLT_14_HLT_cfg.py --no_exec
```

(the script joins the customise lines with `\n`; cmsDriver executes each line on its own, so an import and its use
share a line). The arguments new in this chapter (the others: `chapter_08_PU.md`):

| argument | meaning |
|---|---|
| `step6` | the name of the configuration (`step4` was the L1 of chapter 12, `step5` the DIGI2RAW of chapter 13) |
| `--filein` | the raw event of chapter 13 (`rawDataCollector`, process `DIGI2RAW`) with the digis and the truth next to it; the HLT reads only `rawDataCollector` |
| `-s HLT:@relval2025` | the menu the release gives the 2025 simulation: `Configuration/HLT/python/autoHLT.py`, line 16, `'relval2025' : '2025v10'`, the file `HLTrigger/Configuration/python/HLT_2025v10_cff.py`, table `/frozen/2025/2e34/v1.0/HLT/V2`; line 15 `'relval2024' : 'Fake2'`, line 17 `'relvalRun4' : '75e33'` |
| `--datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT` | the input copied, plus the `HLTDebugFEVT` content of `HLTrigger/Configuration/python/HLTrigger_EventContent_cff.py` (calo and PF jets, pixel and full tracks, pixel vertices, PF candidates, `hltTriggerSummaryAOD`/`RAW`, the unpacked Level-1 record) |
| `--conditions auto:phase1_2025_realistic` | as in chapter 08; for the HLT: the HLT jet corrections, the PF calibration with label `HLT`, the HCAL PF thresholds, the online beam spot (Step 2, yellow) |
| customise 1: `adaptSeedsToL1Menu(process, <l1t_12_L1T.log>)` | `python/hltL1Menu_cff.py`: checks every algorithm named in an `HLTL1TSeed` against the 465 `algo:` lines of chapter 12; a missing one would stop the job (`HLTL1TSeed` throws). 2025: `0 seeds changed, 0 paths removed`; 2024 (408 algorithms): 30 missing, dropped from 21 OR seeds, 37 paths removed |
| customise 2: `outputCommands.extend([...])` | products the analyzers need that `FEVTDEBUGHLT` drops: the two rho, the PF vertices, the second iteration, the PF clusters and rec-hits, the calorimeter rec-hits, the clusters, the HLT muons, every `TriggerFilterObjectWithRefs` |
| customise 3: `eventsToProcess = '1:1:1'` | the event of the book |

### The cmsRun jobs

    cd 14_HLT/out
    cmsRun ../step6_HLT_14_HLT_cfg.py > step6_HLT_14_HLT.log 2>&1
    cmsRun $J/test/common/hltAnalyzer_cfg.py inputFiles=file:step6_HLT_14_HLT.root maxEvents=1 eventsToProcess=1:1:1 \
      globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended pdfPrefix=hlt_14_HLT savePNG=1 \
      sampleLabel="chapter 14: the High Level Trigger|bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3" \
      > hlt_14_HLT.log 2>&1
    python3 $J/test/common/hltMenu.py $J/test/14_HLT/step6_HLT_14_HLT_cfg.py > menu_14_HLT.txt
    python3 $J/test/common/hltLedger.py . 14_HLT > ledger_14_HLT.txt

What the HLT configuration holds: `process = cms.Process('HLT', Run3_2025)` (an analysis asks for
`TriggerResults::HLT`); `HLTrigger.Configuration.HLT_2025v10_cff` (87 551 lines: paths, sequences, modules,
event-setup producers and the `datasets` / `streams` PSets); the schedule of the menu with `endjob_step` and
`FEVTDEBUGHLToutput_step` appended; `customizeHLTforMC` (added by cmsDriver for simulation; it changes nothing in this
release) and `customiseEarlyDelete`. The menu has no `PrescaleService` (Step 1, yellow). Timing (`step6_HLT_14_HLT.log`): the
first message (`AlpakaServiceSerialSync succesfully initialised`) at 15:14:26, "Begin processing the 1st record" at
15:15:03 (the 4780 modules and the conditions), the input closed at 15:15:13: about 10 s for our event, on one core
without a graphics card (the `@alpaka` modules run their serial CPU back end).

The analyzers: `jetPtMin=30` (the `ak4GenJets` followed), `dzMax=0.1` (cm: a track "of" a vertex), `zMax=256` (colour
scale of the tower maps). They evaluate the corrections `AK4CaloHLT` and `AK4PFHLT` level by level with
`FactorizedJetCorrector` (they need the global tag; `plugins/HLTDisplay.h` sets eta, phi, pt, rho and area) and check
them against the corrected jets of the menu (`recomputedPt`). Each analyzer opens and closes its PDF in its own
`analyze()` (ROOT has one global PDF). The pages: `hlt_14_HLT_seed.pdf` (1: the Level-1 objects, 2: the ladders, 3: the
objects of the accepted paths), `_calo.pdf` (1: towers, 2-3: the two signal jets), `_track.pdf` (1: tracks in
eta-phi, 2: vertices along z), `_pf.pdf` (1: PF candidates, 2-3: the two signal jets); each page also as PNG
(`hlt_14_HLT_<analyzer>_<page>_run1_event1.png`). The chapter takes the simple pages from the PDF (seed 1-3, track 2,
pf 2-3) and the dense ones (tower maps, the 1392 candidates, the 270 tracks) from the PNG.

## Step 1: the raw event, the Level-1 seed and the prescale

```mermaid
flowchart LR
  raw["rawDataCollector<br/>(13_FED)"] --> tt["hltTriggerType<br/>HLTTriggerTypeFilter<br/>HLTrigger/special"]
  raw --> gt["hltGtStage2Digis<br/>L1TRawToDigi (FED 1404)<br/>EventFilter/L1TRawToDigi"]
  gt --> om["hltGtStage2ObjectMap<br/>L1TGlobalProducer<br/>L1Trigger/L1TGlobal"]
  raw --> bs["hltOnlineMetaDataDigis, hltOnlineBeamSpot<br/>OnlineMetaDataRawToDigi, BeamSpotOnlineProducer"]
  gt --> seed["hltL1sSingleJet90<br/>HLTL1TSeed<br/>HLTrigger/HLTfilters"]
  om --> seed
  seed --> pre["hltPrePFJet110<br/>HLTPrescaler<br/>HLTrigger/HLTcore"]
  pre --> step2["Step 2"]
```

### The commands

The path and its first filters in the menu (`HLT_GRun_cff.py`; the same lines in `HLT_2025v10_cff.py`):

    F=$CMSSW_RELEASE_BASE/src/HLTrigger/Configuration/python/HLT_2025v10_cff.py
    sed -n 86842p $F                     # fragment.HLT_PFJet110_v13 = cms.Path( ... )
    sed -n 86173p $F                     # HLTBeginSequence = hltTriggerType + HLTL1UnpackerSequence + HLTBeamSpot
    sed -n 6549,6552p $F                 # hltGtStage2Digis: L1TRawToDigi, FedIds 1404, stage2::GTSetup
    sed -n 36526,36531p $F               # hltL1sSingleJet90: HLTL1TSeed, L1SeedsLogicalExpression "L1_SingleJet90", saveTags
    sed -n 37518,37521p $F               # hltPrePFJet110: HLTPrescaler
    grep -c PrescaleService $F           # 0
    sed -n 42,45p $CMSSW_RELEASE_BASE/src/HLTrigger/HLTcore/plugins/HLTPrescaler.cc   # no service: prescaleFactor 1
    sed -n 84735,84742p $F               # hltPreDatasetJetMET0 / JetMET1: offset 0 / 1

The anatomy of the path (`out/menu_14_HLT.txt`, section 2; 174 distinct modules of 209 entries, identical in
`out2024/menu_14_HLT.txt`), head and tail:

```
-- HLT_PFJet110_v13: 174 modules
     0 hltTriggerType                         HLTTriggerTypeFilter
     1 hltGtStage2Digis                       L1TRawToDigi
     2 hltGtStage2ObjectMap                   L1TGlobalProducer
     3 hltOnlineMetaDataDigis                 OnlineMetaDataRawToDigi
     4 hltOnlineBeamSpot                      BeamSpotOnlineProducer
     5 hltL1sSingleJet90                      HLTL1TSeed            seed "L1_SingleJet90"
     6 hltPrePFJet110                         HLTPrescaler
   ...
   171 hltPFJetsCorrectedMatchedToCaloJets80  HLTPFJetsMatchedToFilteredCaloJetsProducer   maxDeltaR 0.5
   172 hltSinglePFJet110                      HLT1PFJet             MinPt 110 MinEta -1 MaxEta 5 input hltPFJetsCorrectedMatchedToCaloJets80
   173 hltBoolEnd                             HLTBool
```

The colour bands of figure 14.1 (the TikZ bar): modules 0-4 the L1 record, 5-6 seed and prescale, 7-21 calorimeter
hits, 22-34 calo jets, 35-52 muon hits and L2 muons, 53-62 silicon hits, 63-72 L3 muons, 73-77 pixel tracks and
vertices, 78-117 L3 muons, 118-141 full tracks and muon merging, 142-158 PF, 159-170 PF jets, 171-173 the last
filters; light blue (muons) 18 + 10 + 40 = 68 modules.

### Our analysis code

`plugins/HLTPathAnalyzer.cc` (`HLTConfigProvider` on the HLT process of the file; `TriggerResults`,
`hltTriggerSummaryAOD`, the `TriggerFilterObjectWithRefs` of the seeds, `rawDataCollector`): log lines `menu:`,
`rawdata`, `L1 unpacked:`, `L1Jet:`, `paths HLT_+DST_:`, `path:` (every path: accept, the stage that stopped it,
seed, last module and type), `seedObjects:`, `dataset:`, `stream:`, `filter:`, `cut:`, `ladder`, `accepted:`; pages
`hlt_14_HLT_seed.pdf` 1-3. `common/hltMenu.py` reads the configuration (`menu_14_HLT.txt`: section 1 the menu, 2 the
anatomy of the jet paths, 3 the parameters of the modules the chapter describes). `common/hltLedger.py` sorts the
`path:` lines into the kinds of table 14.1 and the accepted paths into "satisfied by" classes (signal jets, pileup
object, seed alone, no object, scouting) by matching the `filter:` objects to the generator jets.

## Step 2: calorimeter jets

```mermaid
flowchart LR
  raw["rawDataCollector"] --> ecal["hltEcalDigis... hltEcalUncalibRecHit<br/>EcalRawToDigiPortable@alpaka,<br/>EcalUncalibRecHitProducerPortable@alpaka"]
  ecal --> erh["hltEcalRecHit<br/>EcalRecHitProducer<br/>RecoLocalCalo/EcalRecProducers"]
  raw --> hcal["hltHcalDigis, hltHbheRecoSoA, hltHbhereco<br/>HBHERecHitProducerPortable@alpaka (MAHI)"]
  raw --> hf["hltHfprereco, hltHfreco<br/>HFPhase1Reconstructor"]
  erh --> tow["hltTowerMakerForAll<br/>CaloTowersCreator<br/>RecoLocalCalo/CaloTowersCreator"]
  hcal --> tow
  hf --> tow
  tow --> jets["hltAK4CaloJets<br/>FastjetJetProducer<br/>RecoJets/JetProducers"]
  jets --> id["hltAK4CaloJetsIDPassed<br/>HLTCaloJetIDProducer<br/>HLTrigger/JetMET"]
  tow --> rho["hltFixedGridRhoFastjetAllCalo<br/>FixedGridRhoProducerFastjet"]
  rho --> corr["hltAK4CaloFastJet/Relative/Absolute/ResidualCorrector<br/>L1FastjetCorrectorProducer, LXXXCorrectorProducer<br/>JetMETCorrections/Algorithms"]
  id --> cj["hltAK4CaloJetsCorrected(IDPassed)<br/>CorrectedCaloJetProducer<br/>JetMETCorrections/Modules"]
  corr --> cj
  cj --> cut["hltSingleAK4CaloJet80<br/>HLT1CaloJet<br/>HLTrigger/HLTfilters"]
```

### The commands

    F=$CMSSW_RELEASE_BASE/src/HLTrigger/Configuration/python/HLT_GRun_cff.py
    sed -n 6722,6760p $F      # hltEcalRecHit: killDeadChannels True (6728), ChannelStatusToBeExcluded empty, recovery off
    sed -n 7579,7654p $F      # hltTowerMakerForAll: thresholds, HOWeight 1e-99, usePFThresholdsFromDB True (7652)
    sed -n 7655,7739p $F      # hltAK4CaloJets: AntiKt, rParam 0.4, inputEtMin 0.3, doAreaFastjet False, doAreaDiskApprox True
    sed -n 7740,7754p $F      # hltAK4CaloJetsIDPassed: min_N90hits 2
    sed -n 7755,7777p $F      # rho (gridSpacing 0.55, maxRapidity 5.0) and the four correctors, algorithm AK4CaloHLT
    sed -n 37522,37533p $F    # hltSingleAK4CaloJet80: MinPt 80, MaxEta 5
    sed -n 1287,1319p $CMSSW_RELEASE_BASE/src/RecoLocalCalo/CaloTowersCreator/src/CaloTowersCreationAlgo.cc   # threshold = item->noiseThreshold() when cuts from DB
    conddb list 150X_mcRun3_2025_realistic_v1 | grep -E 'HLT|HcalPFCuts|PFCalibration'
    conddb list 150X_mcRun3_2024_realistic_v2 | grep -E 'HLT|HcalPFCuts|PFCalibration'
    conddb list JetCorrectorParametersCollection_Run3Winter24Digi_AK4CaloHLT     # one IOV, inserted 2024-04-10 21:01:26
    conddb list HcalPFCuts_2025_mc                                               # inserted 2024-11-13 05:21:00

The tower thresholds (`out/menu_14_HLT.txt`, section 3, `-- hltTowerMakerForAll (CaloTowersCreator)`): `EBThreshold
0.07`, `EBSumThreshold 0.2`, `EEThreshold 0.3`, `EESumThreshold 0.45`, `HBThreshold1 0.4`, `HBThreshold2 0.3`,
`HBThreshold 0.3`, `HEDThreshold1 0.1`, `HEDThreshold 0.2`, `HESThreshold1 0.1`, `HESThreshold 0.2`, `HF1Threshold
0.5`, `HF2Threshold 0.85`, `HOWeight 1e-99`; the HB and HE values are replaced by those of `HcalPFCutsRcd`
(`usePFThresholdsFromDB = True`; the payload values are not quoted in the chapter: `conddb dump` of `HcalPFCuts` has no
XML converter in this release).

### Our analysis code

`plugins/HLTCaloAnalyzer.cc`: log lines `rechits <region>:`, `towers <region>:`, `rho calo`, `jec calo:` (the
formulas and bins of the payload), `GenJet:`, `calo jets:`, `CaloJet N:` (raw pT, factors level by level, recomputed
and stored corrected pT, the generator jet within dR 0.4), `zoom gen jet` (the towers around the two signal jets, the
9 x 9 window of the nearest Level-1 jet of `hltGtStage2Digis`); pages `hlt_14_HLT_calo.pdf` 1-3. The ECAL frames
against the rec-hits (the four dead crystals) were counted with FWLite on `step6_HLT_14_HLT.root`, DetId by DetId,
`simEcalDigis:ebDigis/eeDigis` of process `DIGI2RAW` against `hltEcalRecHit:EcalRecHitsEB/EE`:

    python3 - 14_HLT/out/step6_HLT_14_HLT.root 14_HLT/out2024/step6_HLT_14_HLT.root <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    # the ECAL frames written by the readout of chapter 13 against the HLT rec-hits, DetId by DetId
    for f in sys.argv[1:]:
        for e in Events(f):
            for dig, rh, lab in (('EBDigiCollection', 'EcalRecHitsEB', 'ebDigis'), ('EEDigiCollection', 'EcalRecHitsEE', 'eeDigis')):
                hd, hr = Handle(dig), Handle('edm::SortedCollection<EcalRecHit,edm::StrictWeakOrdering<EcalRecHit> >')
                e.getByLabel(('simEcalDigis', lab, 'DIGI2RAW'), hd); e.getByLabel(('hltEcalRecHit', rh), hr)
                frames = set(int(hd.product()[i].id()) for i in range(hd.product().size()))
                hits = set(int(h.id().rawId()) for h in hr.product())
                print('%s %s: %d frames, %d rec-hits, %d frames without a rec-hit, %d rec-hits without a frame' % (
                    f.split('/')[1], rh, len(frames), len(hits), len(frames - hits), len(hits - frames)))
            break
    EOF

prints

```
out EcalRecHitsEB: 766 frames, 762 rec-hits, 4 frames without a rec-hit, 0 rec-hits without a frame
out EcalRecHitsEE: 623 frames, 623 rec-hits, 0 frames without a rec-hit, 0 rec-hits without a frame
out2024 EcalRecHitsEB: 1489 frames, 1481 rec-hits, 8 frames without a rec-hit, 0 rec-hits without a frame
out2024 EcalRecHitsEE: 1005 frames, 1001 rec-hits, 4 frames without a rec-hit, 0 rec-hits without a frame
```

The four
EB frames without a rec-hit look like any other (gain 12, pedestal 194 to 202, pulses of 10 to 16 counts above it):
EB (ieta, iphi) = (-54, 126), (-54, 130), (82, 167), status `kDeadFE` (13), and (-68, 174), status `kNoDataNoTP` (14), in
`EcalChannelStatus_2025_mc` (`conddb dump` of payload 819f2572cb85f7803e0a99b00d817733ca0a0af7; the frame-by-frame
check of the V1 companion, 5 December 2026, reproduced above for the counts). In 2024 (`EcalChannelStatus_2024_mc`)
the 8 EB frames are 7 `kDeadFE` and 1 `kNonRespondingIsolated`, the 4 EE frames 3 `kNoDataNoTP` and 1
`kNonRespondingIsolated`. `hltEcalRecHit` has `killDeadChannels = True` (line 6728), `ChannelStatusToBeExcluded` empty
and the recovery off; `flagsMapDBReco` maps these statuses to flags for which `EcalRecHitWorkerSimple::run`
(`RecoLocalCalo/EcalRecProducers/plugins/EcalRecHitWorkerSimple.cc`, lines 116-122 and 199) makes no rec-hit. That
the simulation writes them at all is the yellow box of Step 4 of `chapter_11_DIGI.md` (dead crystals are simulated
live; its evidence points here for the four frames), which the chapter cites (`sec:11_ecal`) instead of repeating it.

## Step 3: tracking and vertices

```mermaid
flowchart LR
  raw["rawDataCollector"] --> pc["hltSiPixelClustersSoA, hltSiPixelRecHitsSoA<br/>SiPixelRawToClusterPhase1@alpaka,<br/>SiPixelRecHitAlpakaPhase1@alpaka"]
  raw --> sc["hltSiStripRawToClustersFacility<br/>SiStripClusterizerFromRaw"]
  pc --> pt["hltPixelTracksSoA / hltPixelTracks<br/>CAHitNtupletAlpakaPhase1@alpaka<br/>RecoTracker/PixelSeeding"]
  pt --> pv["hltPixelVerticesSoA / hltPixelVertices<br/>PixelVertexProducerAlpakaPhase1@alpaka<br/>RecoVertex/PixelVertexFinding"]
  pv --> tr["hltTrimmedPixelVertices<br/>PixelVertexCollectionTrimmer<br/>RecoVertex/PixelVertexFinding"]
  tr --> seeds["hltIter0PFLowPixelSeedsFromPixelTracks<br/>SeedGeneratorFromProtoTracksEDProducer"]
  pt --> seeds
  seeds --> mk["hltIter0PFlowCkfTrackCandidatesMkFit<br/>MkFitProducer (RecoTracker/MkFit)<br/>-> TrackProducer, TrackCutClassifier"]
  sc --> mk
  mk --> dr["hltDoubletRecovery...<br/>HitPairEDProducer, CkfTrackCandidateMaker"]
  mk --> mt["hltMergedTracks<br/>TrackListMerger<br/>RecoTracker/FinalTrackSelectors"]
  dr --> mt
  mt --> vpf["hltVerticesPF (b-tag sequences)<br/>PrimaryVertexProducer, DA_vect"]
```

### The commands

    F=$CMSSW_RELEASE_BASE/src/HLTrigger/Configuration/python/HLT_GRun_cff.py
    sed -n 149,154p $F        # HLTPSetPvClusterComparerForIT: track_pt_min 1, track_pt_max 20, track_chi2_max 20, track_prob_min -1
    sed -n 8783,8810p $F      # hltPixelTracksSoA: ptmin 0.9, minHitsPerNtuplet 3
    sed -n 8833,8853p $F      # hltPixelVerticesSoA: PtMin 0.5, PtMax 75
    sed -n 8854,8860p $F      # hltTrimmedPixelVertices: maxVtx 100, fractionSumPt2 0.3, minSumPt2 0
    sed -n 10055,10064p $F    # iteration-0 seeds: InputVertexCollection hltTrimmedPixelVertices, originHalfLength 0.3 (10058), originRadius 0.1
    sed -n 19486,19535p $F    # hltVerticesPF: TrackLabel hltPFMuonMerging, DA_vect, AdaptiveVertexFitter
    S=$CMSSW_RELEASE_BASE/src/RecoVertex/PixelVertexFinding
    sed -n 50,76p $S/src/PVClusterComparer.cc                     # pTSquaredSum: skip pt < min and chi2/ndf > max, cap pt at max
    sed -n 68,84p $S/plugins/PixelVertexCollectionTrimmer.cc      # sort by FOM, keep FOM >= fractionSumPt2 x first

### Our analysis code

`plugins/HLTTrackAnalyzer.cc`: log lines `clusters:`, `tracks <iteration>:`, `truth:` (the simulated vertices from
`addPileupInfo` and `genParticles:xyz0`), `vertices <collection>:`, `vertex <collection> N:` (with the nearest
simulated collision), `vertices trimmed`, `signal vertex rank:`, `jet tracks:`, `tracks from the signal vertex`;
pages `hlt_14_HLT_track.pdf` 1-2. Two definitions differ and are both in the chapter: `near=` of a `vertex` line counts
the `hltMergedTracks` with `|dz(vertex position)| < 0.1 cm` (65 for the signal PF vertex; the bars of the right panel
of figure 14.5, `fig:14_track`), while `tracks from the signal vertex` counts those with `|vz - z| < 0.1 cm` (67 tracks, 122.8 GeV:
the black tracks of the left panel). The `sumPt2=` of a `vertex` line is the analyzer's own sum over those merged
tracks, without the cap: it is not the figure of merit of the trimming.

The figure of merit of the trimming, from the pixel tracks of each pixel vertex (the pitfall of the step and the
worked example; FWLite on the two files):

    python3 - 14_HLT/out/step6_HLT_14_HLT.root 14_HLT/out2024/step6_HLT_14_HLT.root <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    # the figure of merit of hltTrimmedPixelVertices (HLTPSetPvClusterComparerForIT, PVClusterComparer::pTSquaredSum):
    # the sum of pT^2 of the pixel tracks of the vertex with pT >= 1 GeV and chi2/ndf <= 20, each pT capped at 20 GeV
    for f in sys.argv[1:]:
        hv, ht = Handle('std::vector<reco::Vertex>'), Handle('std::vector<reco::Vertex>')
        for e in Events(f):
            e.getByLabel('hltPixelVertices', hv); e.getByLabel('hltTrimmedPixelVertices', ht)
            vs, tv = hv.product(), ht.product()
            rows = []
            for v in vs:
                terms = [min(t.pt(), 20.0) ** 2 for t in (v.trackRefAt(k) for k in range(v.tracksSize()))
                         if t.pt() >= 1.0 and t.normalizedChi2() <= 20.0]
                rows.append((sum(terms), max(terms + [0.0])))
            top = max(r[0] for r in rows)
            print('== %s: %d pixel vertices, largest FOM %.1f GeV^2 (x 0.3 = %.1f); kept: %s' % (
                f, vs.size(), top, 0.3 * top, ' '.join('%.3f' % v.z() for v in tv)))
            for i in range(4):
                s, m = rows[i]
                print('  pixel vertex %d z=%.3f tracks=%d FOM=%.1f (%.2f of the largest); largest track %.1f GeV^2 (pT %.1f GeV), without it %.1f' % (
                    i, vs[i].z(), vs[i].tracksSize(), s, s / top, m, m ** 0.5, s - m))
            break
    EOF

prints

```
== 14_HLT/out/step6_HLT_14_HLT.root: 27 pixel vertices, largest FOM 317.4 GeV^2 (x 0.3 = 95.2); kept: 3.109 2.248 2.560
  pixel vertex 0 z=3.109 tracks=49 FOM=317.4 (1.00 of the largest); largest track 204.4 GeV^2 (pT 14.3 GeV), without it 113.0
  pixel vertex 1 z=2.248 tracks=55 FOM=215.0 (0.68 of the largest); largest track 60.2 GeV^2 (pT 7.8 GeV), without it 154.8
  pixel vertex 2 z=2.560 tracks=32 FOM=137.9 (0.43 of the largest); largest track 31.7 GeV^2 (pT 5.6 GeV), without it 106.2
  pixel vertex 3 z=-1.834 tracks=53 FOM=85.8 (0.27 of the largest); largest track 14.6 GeV^2 (pT 3.8 GeV), without it 71.2
== 14_HLT/out2024/step6_HLT_14_HLT.root: 33 pixel vertices, largest FOM 531.3 GeV^2 (x 0.3 = 159.4); kept: 2.249 3.110
  pixel vertex 0 z=2.249 tracks=59 FOM=531.3 (1.00 of the largest); largest track 378.6 GeV^2 (pT 19.5 GeV), without it 152.7
  pixel vertex 1 z=3.110 tracks=39 FOM=184.5 (0.35 of the largest); largest track 105.7 GeV^2 (pT 10.3 GeV), without it 78.9
  pixel vertex 2 z=2.561 tracks=23 FOM=97.5 (0.18 of the largest); largest track 36.9 GeV^2 (pT 6.1 GeV), without it 60.6
  pixel vertex 3 z=-1.831 tracks=52 FOM=84.4 (0.16 of the largest); largest track 15.0 GeV^2 (pT 3.9 GeV), without it 69.4
```

The vertices are in the order of `hltPixelVertices`, which is already the order of the figure of merit; the kept
vertices are those above 0.3 of the first, as `PixelVertexCollectionTrimmer` does.

The tracks of the two jets of the text and the in-time collisions next to the signal (the b jet around its generator
jet, eta = -1.589, phi = -2.084; the barrel pileup jet around PF jet 2, (0.44, -2.84); the generator record holds only
the particles of the signal, so a pileup track has no generator particle near it):

    python3 - 14_HLT/out/step6_HLT_14_HLT.root <<'EOF'
    import sys, math
    from DataFormats.FWLite import Events, Handle
    # the full tracks of the HLT around the b jet and the barrel pileup jet, the generator particle nearest to each,
    # and the in-time collisions within 1 mm of the signal
    def dr(a, b, c, d):
        dp = abs(b - d); dp = 2 * math.pi - dp if dp > math.pi else dp
        return math.hypot(a - c, dp)
    for e in Events(sys.argv[1]):
        ht, hg, hp = Handle('std::vector<reco::Track>'), Handle('std::vector<reco::GenParticle>'), Handle('std::vector<PileupSummaryInfo>')
        e.getByLabel('hltMergedTracks', ht); e.getByLabel('genParticles', hg); e.getByLabel('addPileupInfo', hp)
        gen = [g for g in hg.product() if g.status() == 1 and g.charge() != 0]
        for name, eta0, phi0 in (('b jet (gen jet 1)', -1.589, -2.084), ('barrel pileup jet (PF jet 2)', 0.44, -2.84)):
            trk = [t for t in ht.product() if dr(t.eta(), t.phi(), eta0, phi0) < 0.4]
            print('== %s: %d tracks, sum pT %.1f GeV' % (name, len(trk), sum(t.pt() for t in trk)))
            for t in sorted(trk, key=lambda t: -t.pt()):
                g = min(gen, key=lambda g: dr(g.eta(), g.phi(), t.eta(), t.phi()))
                print('  pt=%6.2f eta=%6.3f phi=%6.3f vz=%6.3f dR=%.2f pixel=%d strip=%d | nearest charged gen: pt=%.2f pdg=%d dR=%.3f' % (
                    t.pt(), t.eta(), t.phi(), t.vz(), dr(t.eta(), t.phi(), eta0, phi0), t.hitPattern().numberOfValidPixelHits(),
                    t.hitPattern().numberOfValidStripHits(), g.pt(), g.pdgId(), dr(g.eta(), g.phi(), t.eta(), t.phi())))
        for p in hp.product():
            if p.getBunchCrossing() == 0:
                zs = list(p.getPU_zpositions())
                print('== in-time collisions within 1 mm of z = 3.112: %s' % ['k=%d z=%.3f' % (k, z) for k, z in enumerate(zs) if abs(z - 3.112) < 0.1])
        break
    EOF

prints

```
== b jet (gen jet 1): 9 tracks, sum pT 52.1 GeV
  pt= 13.20 eta=-1.544 phi=-2.081 vz= 3.091 dR=0.04 pixel=4 strip=16 | nearest charged gen: pt=13.31 pdg=211 dR=0.000
  pt= 11.19 eta=-1.565 phi=-2.086 vz= 3.099 dR=0.02 pixel=3 strip=6 | nearest charged gen: pt=13.31 pdg=211 dR=0.021
  pt= 11.03 eta=-1.532 phi=-2.066 vz= 3.091 dR=0.06 pixel=5 strip=15 | nearest charged gen: pt=11.00 pdg=-211 dR=0.000
  pt=  6.97 eta=-1.603 phi=-2.080 vz= 3.116 dR=0.01 pixel=3 strip=11 | nearest charged gen: pt=13.31 pdg=211 dR=0.058
  pt=  5.03 eta=-1.431 phi=-2.210 vz= 3.008 dR=0.20 pixel=3 strip=3 | nearest charged gen: pt=4.95 pdg=11 dR=0.000
  pt=  2.12 eta=-1.686 phi=-1.822 vz= 3.134 dR=0.28 pixel=4 strip=14 | nearest charged gen: pt=2.14 pdg=211 dR=0.002
  pt=  1.31 eta=-1.526 phi=-1.927 vz= 2.736 dR=0.17 pixel=4 strip=15 | nearest charged gen: pt=11.00 pdg=-211 dR=0.139
  pt=  0.74 eta=-1.582 phi=-2.348 vz= 2.907 dR=0.26 pixel=4 strip=3 | nearest charged gen: pt=0.48 pdg=211 dR=0.186
  pt=  0.54 eta=-1.601 phi=-2.187 vz= 2.873 dR=0.10 pixel=4 strip=21 | nearest charged gen: pt=13.31 pdg=211 dR=0.120
== barrel pileup jet (PF jet 2): 11 tracks, sum pT 28.1 GeV
  pt=  5.86 eta= 0.505 phi=-2.646 vz= 2.561 dR=0.20 pixel=4 strip=13 | nearest charged gen: pt=0.68 pdg=-321 dR=0.229
  pt=  5.23 eta= 0.365 phi=-2.971 vz= 2.596 dR=0.15 pixel=3 strip=16 | nearest charged gen: pt=0.68 pdg=-321 dR=0.204
  pt=  4.49 eta= 0.403 phi=-2.828 vz= 2.559 dR=0.04 pixel=4 strip=13 | nearest charged gen: pt=0.68 pdg=-321 dR=0.146
  pt=  4.42 eta= 0.395 phi=-2.866 vz= 2.565 dR=0.05 pixel=4 strip=7 | nearest charged gen: pt=0.68 pdg=-321 dR=0.148
  pt=  3.14 eta= 0.427 phi=-2.822 vz= 2.544 dR=0.02 pixel=4 strip=11 | nearest charged gen: pt=0.68 pdg=-321 dR=0.126
  pt=  1.51 eta= 0.529 phi=-2.895 vz= 2.429 dR=0.10 pixel=4 strip=13 | nearest charged gen: pt=0.68 pdg=-321 dR=0.028
  pt=  0.93 eta= 0.503 phi=-2.793 vz= 2.252 dR=0.08 pixel=5 strip=12 | nearest charged gen: pt=0.68 pdg=-321 dR=0.088
  pt=  0.78 eta= 0.546 phi=-2.895 vz= 3.221 dR=0.12 pixel=4 strip=4 | nearest charged gen: pt=0.68 pdg=-321 dR=0.023
  pt=  0.67 eta= 0.543 phi=-2.871 vz= 3.119 dR=0.11 pixel=4 strip=1 | nearest charged gen: pt=0.68 pdg=-321 dR=0.000
  pt=  0.53 eta= 0.556 phi= 3.069 vz= 2.572 dR=0.39 pixel=4 strip=8 | nearest charged gen: pt=0.68 pdg=-321 dR=0.343
  pt=  0.53 eta= 0.700 phi=-2.628 vz= 3.220 dR=0.34 pixel=4 strip=2 | nearest charged gen: pt=0.68 pdg=-321 dR=0.290
== in-time collisions within 1 mm of z = 3.112: ['k=3 z=3.206', 'k=33 z=3.048']
```

In the b jet: five tracks within 1 mm of the signal PF vertex (z = 3.1145: 13.20, 11.19, 11.03, 6.97, 2.12; 44.5 GeV);
the electron of the B- decay (5.03 GeV, the generator electron of 4.95 GeV at dR 0.000, vz 3.008, 1.1 mm from the
vertex); three soft tracks at vz = 2.74, 2.91, 2.87 cm with no generator particle within 0.1 (pileup). The 11.19 GeV
track is 0.021 from the 13.31 GeV pi+ and 0.039 from the 11.00 GeV pi- (both matched by tracks of their own, dR 0.000):
a duplicate or a secondary. In the barrel pileup jet: seven tracks at vz = 2.43-2.60 (5.86 + 5.23 + 4.49 + 4.42 + 3.14 +
1.51 + 0.53 = 25.2 GeV), library event 764 (pu17, z = 2.561 in `addPileupInfo`).

## Step 4: particle flow and PF jets

```mermaid
flowchart LR
  rh["the rec-hits of Step 2<br/>hltEcalRecHit, hltHbhereco, hltHfreco, ES"] --> prh["hltParticleFlowRecHit*<br/>PFRecHitProducer, PFRecHitSoAProducerHCAL@alpaka"]
  prh --> pcl["hltParticleFlowCluster*<br/>PFClusterProducer, PFClusterSoAProducer@alpaka,<br/>PFMultiDepthClusterProducer"]
  mt["hltPFMuonMerging (Step 3)"] --> lt["hltLightPFTracks<br/>LightPFTrackProducer"]
  pcl --> blk["hltParticleFlowBlock<br/>PFBlockProducer<br/>RecoParticleFlow/PFProducer"]
  lt --> blk
  blk --> pf["hltParticleFlow<br/>PFProducer"]
  pf --> jets["hltAK4PFJets<br/>FastjetJetProducer"]
  pf --> rho["hltFixedGridRhoFastjetAll<br/>FixedGridRhoProducerFastjet"]
  rho --> corr["hltAK4PFFastJet/Relative/Absolute/ResidualCorrector<br/>L1FastjetCorrectorProducer, LXXXCorrectorProducer"]
  jets --> cj["hltAK4PFJetsCorrected<br/>CorrectedPFJetProducer"]
  corr --> cj
  cj --> step5["Step 5"]
```

### The commands

    F=$CMSSW_RELEASE_BASE/src/HLTrigger/Configuration/python/HLT_GRun_cff.py
    L=$(grep -n '^fragment.hltParticleFlowBlock = ' $F | cut -d: -f1); sed -n "$L,$((L+50))p" $F | grep -E 'importerName|source|linkerName'
                              # four importers: hltLightPFTracks, hltParticleFlowClusterECALUnseeded, ...HCAL, ...HF
    sed -n 11266,11384p $F    # hltParticleFlow: calibrationsLabel "HLT" (11366), calibHF_use False (11377)
    sed -n 11385,11470p $F    # hltAK4PFJets: src hltParticleFlow, inputEtMin 0.0, doPVCorrection False
    sed -n 11494,11515p $F    # rho of the PF candidates and the four correctors, algorithm AK4PFHLT
    C=$CMSSW_RELEASE_BASE/src/CondFormats/JetMETObjects
    sed -n 330,332p $C/src/FactorizedJetCorrectorCalculator.cc; sed -n 436,441p $C/src/FactorizedJetCorrectorCalculator.cc
    sed -n 110,117p $C/interface/Utilities.h; sed -n 34,40p $C/src/SimpleJetCorrector.cc
    grep -n setJetPhi $CMSSW_RELEASE_BASE/src/JetMETCorrections/Algorithms/src/L1FastjetCorrectorImpl.cc \
                      $CMSSW_RELEASE_BASE/src/JetMETCorrections/Algorithms/src/LXXXCorrectorImpl.cc   # 73, 68
    grep -n setJetPhi $J/plugins/HLTDisplay.h                                                          # 121

### Our analysis code

`plugins/HLTPFAnalyzer.cc`: log lines `pfcands <kind>:`, `pfcands region`, `rho`, `jec pf:` (formulas, the eta x phi
cells), `pf jets:`, `PFJet N:` (composition, factors, `jecBin`, the generator jet), `zoom gen jet` (the constituents of
the two signal PF jets); pages `hlt_14_HLT_pf.pdf` 1-3.

## Step 5: the decision of the paths

```mermaid
flowchart LR
  cj["hltAK4PFJetsCorrected"] --> m["hltPFJetsCorrectedMatchedToCaloJets80<br/>HLTPFJetsMatchedToFilteredCaloJetsProducer<br/>HLTrigger/JetMET"]
  cc["hltSingleAK4CaloJet80 (Step 2)"] --> m
  m --> f["hltSinglePFJet110<br/>HLT1PFJet<br/>HLTrigger/HLTfilters"]
  f --> end1["hltBoolEnd<br/>HLTBool"]
  end1 --> tr["TriggerResults<br/>TriggerResultInserter (FWCore/Framework)"]
  f --> aod["hltTriggerSummaryAOD<br/>TriggerSummaryProducerAOD<br/>HLTrigger/HLTcore"]
  tr --> ds["Dataset_JetMET0: hltDatasetJetMET<br/>TriggerResultsFilter + hltPreDatasetJetMET0 (HLTPrescaler)"]
  ds --> st["stream PhysicsJetMET0"]
```

### The commands

    F=$CMSSW_RELEASE_BASE/src/HLTrigger/Configuration/python/HLT_GRun_cff.py
    sed -n 37534,37550p $F    # the PF-calo matching (maxDeltaR 0.5, 37538) and hltSinglePFJet110 (MinPt 110, MaxEta 5)
    sed -n 36800,36810p $F    # hltDiPFJetAve100ForHFJEC: minPtAve 100, minDphi 2.5, tag |eta| < 1.4, probe 2.7-5.5
    sed -n 84578,84590p $F    # hltDatasetJetMET: TriggerResultsFilter on the 150 paths of JetMET
    sed -n 87469,87470p $F    # Dataset_JetMET0, Dataset_JetMET1

### Our analysis code

`common/hltLedger.py` (section 5 of `ledger_14_HLT.txt`: the accepted paths by class, the started paths by kind with
the filter types that stopped them, the ladders, the datasets and streams that take the event). The ladders of figure
14.8 (`fig:14_ladders`) and the objects of figure 14.10 (`fig:14_objects`) are pages 2 and 3 of `hlt_14_HLT_seed.pdf` (`HLTPathAnalyzer`).

## The output file

`edmDumpEventContent file:14_HLT/out/step6_HLT_14_HLT.root`: 39.4 MB for one event, of which the input copied (the raw
event, the digis and the truth of the 995 collisions, 33.4 MB) and 3120 products of the process `HLT` (2976 in 2024,
with 37 paths removed). The ones the chapter uses, with the compressed size (one event: for the small collections the
size is mostly the overhead of the branch):

| product (type, label) | step | what it is | kB |
|---|---|---|---|
| `GlobalObjectMapRecord hltGtStage2ObjectMap`; `BXVector<l1t::Jet> hltGtStage2Digis:Jet` (and `EGamma`, `Tau`, `Muon`, `EtSum`) | 1 | the Level-1 record unpacked from FED 1404, and which objects satisfied each algorithm | 7.6; 0.4 |
| `EcalRecHitsSorted hltEcalRecHit:EcalRecHitsEB/EE`, `HBHERecHitsSorted hltHbhereco`, `HFRecHitsSorted hltHfreco` | 2 | the calorimeter rec-hits (kept by customise 2) | 7.1, 5.9; 77.5; 23.4 |
| `CaloTowersSorted hltTowerMakerForAll` | 2 | the towers | 71.4 |
| `vector<reco::CaloJet> hltAK4CaloJetsCorrected` (and `hltAK4CaloJets`, `...IDPassed`), `double hltFixedGridRhoFastjetAllCalo` | 2 | the AK4 calo jets, corrected and raw; rho | 13.6 |
| `vector<reco::Track> hltPixelTracks` (+ extras, hits) | 3 | 2251 pixel tracks | 189.7 + 8.7 + 33.2 |
| `vector<reco::Vertex> hltPixelVertices`, `hltTrimmedPixelVertices`, `hltVerticesPF` | 3 | 27, 3, 3 vertices | 2.2, 0.9, 1.2 |
| `vector<reco::Track> hltMergedTracks` (+ extras, hits) | 3 | 270 full tracks | 27.7 + 146.6 + 19.9 |
| `vector<reco::PFCandidate> hltParticleFlow` | 4 | 1392 PF candidates | 52.9 |
| `vector<reco::PFJet> hltAK4PFJetsCorrected` (and `hltAK4PFJets`), `double hltFixedGridRhoFastjetAll` | 4 | the AK4 PF jets; rho | 11.7 |
| `edm::TriggerResults TriggerResults` | 5 | one bit per path, and the index of the last module run | 0.5 |
| `trigger::TriggerEvent hltTriggerSummaryAOD` | 5 | the objects of every filter with `saveTags` | 13.2 |

The largest HLT products are the strip clusters (1076.4 kB) and the preshower PF clusters (379.3 kB), kept by
customise 2 for chapters 15-19. The sizes:

    python3 - 14_HLT/out/step6_HLT_14_HLT.root <<'EOF'
    import sys, os, ROOT
    f = sys.argv[1]
    tf = ROOT.TFile.Open(f); t = tf.Get('Events')            # keep the file open while the tree is read
    rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches() if b.GetName().endswith('_HLT.')]
    tot = sum(b.GetZipBytes('*') for b in t.GetListOfBranches()) / 1024.
    print('%s: %d bytes on disk, %d HLT products, %.1f kB compressed (all products %.1f kB)' % (
        os.path.basename(f), os.path.getsize(f), len(rows), sum(r[0] for r in rows), tot))
    for kb, n in sorted(rows, reverse=True)[:10]: print('  %8.1f kB  %s' % (kb, n))
    want = ('TriggerResults', 'hltTriggerSummaryAOD', 'hltGtStage2Digis_Jet_', 'hltGtStage2ObjectMap', 'hltTowerMakerForAll',
            'hltAK4CaloJetsCorrected_', 'hltPixelTracks_', 'hltPixelVertices_', 'hltTrimmedPixelVertices', 'hltMergedTracks_',
            'hltVerticesPF_', 'hltParticleFlow_', 'hltAK4PFJetsCorrected_', 'hltEcalRecHit_', 'hltHbhereco_', 'hltHfreco_')
    print('-- the products of the chapter')
    for kb, n in sorted(rows, reverse=True):
        if any(w in n for w in want): print('  %8.1f kB  %s' % (kb, n))
    EOF

prints (head)

```
step6_HLT_14_HLT.root: 39441865 bytes on disk, 3120 HLT products, 5424.6 kB compressed (all products 36627.8 kB)
    1076.4 kB  SiStripClusteredmNewDetSetVector_hltSiStripRawToClustersFacility__HLT.
     379.3 kB  recoPFClusters_hltParticleFlowClusterPSUnseeded__HLT.
     256.4 kB  SiPixelClusteredmNewDetSetVector_hltSiPixelClusters__HLT.
     189.7 kB  recoTracks_hltPixelTracks__HLT.
     ...
-- the products of the chapter
     189.7 kB  recoTracks_hltPixelTracks__HLT.
     146.6 kB  recoTrackExtras_hltMergedTracks__HLT.
      77.5 kB  HBHERecHitsSorted_hltHbhereco__HLT.
      71.4 kB  CaloTowersSorted_hltTowerMakerForAll__HLT.
      52.9 kB  recoPFCandidates_hltParticleFlow__HLT.
      ...
```

## The numbers

Every number of `chapter_14_HLT.tex`, by section, with its source. `ledger` is `14_HLT/out/ledger_14_HLT.txt`, `log`
is `14_HLT/out/hlt_14_HLT.log`, `menu` is `14_HLT/out/menu_14_HLT.txt`; the 2024 values are the same files in
`14_HLT/out2024/`.

### What this chapter is about, From the previous chapter

- 1734 kB raw event, 678 FEDs: `log` line 7, `rawdata: feds=678 bytes=1775760` (1775760 / 1024 = 1734.1 kB); `ledger`,
  section 1. Input file 33.4 MB: `ls -l 13_FED/out/step5_RAW_13_FED.root` (33445936 bytes). Output 39.4 MB:
  `ls -l 14_HLT/out/step6_HLT_14_HLT.root` (39441865 bytes; 2024 also 39.4 MB).
- 100 000 events per second, a per cent kept: the design figures of the trigger, as in chapter 12 (not a number of our
  event).
- 898 paths, 99 datasets, 68 streams, table `/frozen/2025/2e34/v1.0/HLT/V2`: `menu`, section 1 (`paths: 898 | AlCa=11
  DQM=3 DST=21 Dataset=99 HLT=733 ...`); 4780 distinct modules: `ledger` head, `menu modules: distinct=4780`.
- 54 of 465 Level-1 algorithms, `L1_SingleJet90` margins 32.5 and 3.5 GeV: `12_L1T/out/ledger_12_L1T.txt`; the L1 jets
  122.5 and 93.5: `log`, `L1Jet:` lines.
- 995 collisions, 64 in time, library events 747-810: `11_DIGI/out/ledger_11_DIGI.txt`, `08_PU/out/draw_08_PU.txt`.
- `@relval2025` -> `2025v10`: `autoHLT.py`, line 16; `Fake2` for 2024: line 15. `GRun` module for module: the `diff`
  above. `0 seeds changed, 0 paths removed`: `out/step6_HLT_14_HLT.log`, first line; 2024: `out2024/step6_HLT_14_HLT.log`,
  `hltL1Menu_cff: 408 L1 algorithms in the menu of chapter 12; 21 seeds changed, 37 paths removed`; 30 missing
  algorithms and 861 paths: `out2024/menu_14_HLT.txt`, section 1.

### Step 1: the raw event, the Level-1 seed and the prescale

- The five modules of `HLTBeginSequence`, FED 1404, line 86173, 6551: the commands of Step 1. 224 `HLTL1TSeed`, 893
  `HLTPrescaler`: `menu`, section 1. Line 36528 (`L1SeedsLogicalExpression`), 86842 (the path), 37540 (`hltSinglePFJet110`).
- 209 entries, 174 distinct modules: `log`, `path: name=HLT_PFJet110_v13 ... nModules=209`; `menu`, section 2.
- 54 algorithms, 4 jets, 9 e/gamma, 12 taus, no muon: `log` line 18, `L1 unpacked:`. 754 paths (733 + 21), 656 stopped by
  the seed, 0 by a prescale, 98 started: `ledger`, section 1, `paths HLT_ and DST_: 754; stopped by the L1 seed 656; by
  the prescale 0; start their reconstruction 98 (of which 65 stopped by a filter, 33 accept)`.
- The L1 jets 39.0 at (0.65, -0.41) and 28.0 at (0.39, -2.85): `log`, `L1Jet: et=39 eta=0.6525 phi=-0.410685`,
  `L1Jet: et=28 eta=0.3915 phi=-2.84669`.
- Plain words: `seedObjects: label=hltL1sSingleJet90 expression="L1_SingleJet90" n=2 | L1Jet(122.5,-3.74,1.00)
  L1Jet(93.5,-1.52,-1.98)`; `hltL1sSingleJet120 ... n=1 | L1Jet(122.5,...)` (122.5 - 120 = 2.5); `hltL1sZeroBias ...
  n=0`; `HLT_PFJet260` ... stopped by the seed: `ladder PFJet: ... 260(seed) ...` (`ledger`, section 5).
- 8 algorithms without an object, 22 satisfied by the two signal jets, 24 others: `chapter_12_L1T.tex`, lines 846-855
  and 982 (from `12_L1T/out/ledger_12_L1T.txt`, section 6); HTT 132.5, ETMHF 78.5: `ledger_12_L1T.txt`, line 193
  (`uGT inputs (bx 0): ... HTT=132.5 ... ETMHF=78.5`); CICADA 55.1: line 192. 41 + 3 paths
  opened and stopped: table 14.1, `ledger` section 5 (`missing energy, HT accepted 0, stopped 41`, `VBF accepted 0,
  stopped 3`).
- Table 14.1: `ledger`, section 5, "the paths whose L1 seed fired ... by kind" (the multijets, muons and electrons rows
  of the ledger are merged into one row of the table).
- What 2025 changed: `out2024/ledger_14_HLT.txt`, `L1 unpacked: ... algorithmsFired=30`, `paths HLT_ and DST_: 717;
  stopped by the L1 seed 648; ... start their reconstruction 69`; ETMHF 69.0: `12_L1T/out2024/compare_12_L1T.txt`, line 234; 25
  missing-energy paths: the `HLT1CaloMET 25` of table 14.1 (none in 2024: `out2024/ledger_14_HLT.txt`, section 5); raw
  event 1767.5 kB, ECAL 84.1 kB: `out2024/ledger_14_HLT.txt`, section 1 (2025: ECAL 53.3 kB).

### Step 1, yellow: the menu of the simulation has no prescales (release CMSSW_15_0_5)

- `grep -c PrescaleService HLT_2025v10_cff.py` gives 0; `menu`, section 1: `prescales: no PrescaleService: every
  HLTPrescaler has prescale 1`; `ledger` head: `prescaleColumns=0`.
- `HLTrigger/HLTcore/plugins/HLTPrescaler.cc`, lines 42-45: without the service, `LogDebug("NoPrescaleService") <<
  "PrescaleService unavailable, prescaleFactor=1!"`; line 123: `result = (prescaleFactor_ == 0) ? false : ((eventCount_
  + offsetCount_) % prescaleFactor_ == 0)`, always true for a factor 1.
- `HLT_GRun_cff.py`, lines 84735-84742: `hltPreDatasetJetMET0` with `offset = cms.uint32( 0 )`, `hltPreDatasetJetMET1`
  with `offset = cms.uint32( 1 )`; lines 84400-84428: `hltPreDatasetEphemeralHLTPhysics0..7` with offsets 0..7.
- Our event: `ledger`, section 5, datasets `JetMET0 17 of 150 paths`, `JetMET1 17 of 150 paths`, `EphemeralHLTPhysics0`
  ... `7` each `1 of 1 paths`; `HLT_PFJet40_v34`, `HLT_PFJet60_v34`, `HLT_PFJet80_v34` accepted (`ledger`, section 5).

### Step 1, red: the Phase-2 HLT reads simulated digis, not a raw event (release CMSSW_15_0_5)

- `Configuration/HLT/python/autoHLT.py`, line 17: `'relvalRun4' : '75e33'`.
- `HLTrigger/Configuration/python/HLT_75e33/modules/hltSiPixelClusters_cfi.py`, line 23: `src =
  cms.InputTag("simSiPixelDigis","Pixel")`; `hltSiPhase2Clusters_cfi.py`, line 5: `src = cms.InputTag("mix",
  "Tracker")`; `hltHgcalDigis_cfi.py`, lines 3-6: `cms.EDProducer("HGCalRawToDigiFake", bhDigis/eeDigis/fhDigis =
  simHGCalUnsuppressedDigis:HEback/EE/HEfront)`.
- `Configuration/PyReleaseValidation/python/relval_steps.py`, line 4728: `'-s':'DIGI:pdigi_valid,L1TrackTrigger,L1,
  L1P2GT,DIGI2RAW,HLT:%s'%(hltversion)`.
- Two thirds of our raw event is the tracker: strip 924440 + pixel 269320 of 1775760 bytes, 67.2 % (`log` lines 7, 15, 17).
- The packers: `chapter_13_FED.md` (`DigiToRaw_cff.py`, lines 22, 38-41).

### Step 2: calorimeter jets

- Line numbers: the commands of Step 2. `@alpaka` C++ types and `AlpakaServiceSerialSync`: `menu`, section 2, and
  `out/step6_HLT_14_HLT.log`.
- Table 14.2 (tower thresholds): `menu`, section 3 (above).
- Payload `JetCorrectorParametersCollection_Run3Winter24Digi_AK4CaloHLT`: `conddb list 150X_mcRun3_2025_realistic_v1`;
  82 eta bins, L3Absolute and L2L3Residual formula "1": `log`, `jec calo:` lines.
- 9713 rec-hits, 2556.5 GeV, the HF 1329.6, 40 617.7 GeV, table 14.3: `ledger`, section 2 (762 + 623 + 2367 + 4233 +
  1728 = 9713; 126.7 + 109.5 + 478.6 + 512.1 + 1329.6 = 2556.5).
- 4 dead crystals, `killDeadChannels` (6728): Step 2, our analysis code; `HLT_GRun_cff.py`, line 6728.
- 1958 towers with 2195.6 GeV: `ledger`, section 2. rho = 26.5: `rho calo (hltFixedGridRhoFastjetAllCalo): 26.544`;
  13 GeV for area 0.50: 26.544 x 0.503 = 13.4 (the area of the calo jets, `CaloJet` lines).
- 192 jets, 7 above 30 GeV raw, 4 corrected: `calo jets: raw=192 ... >30=4 >80=2`, and the `CaloJet` lines with `rawPt`
  above 30: 152.5, 64.7, 38.6, 33.9, 30.8, 30.4, 30.3 (`log`). The barrel jets 41.8 at (0.44, -2.88) and 34.9 at
  (0.68, -0.46): `CaloJet 6`, `CaloJet 11`.
- Table 14.4 and the plain words: `CaloJet 0: rawPt=152.5 eta=-3.72 phi=1.00 area=0.503 towers=16 n90=8 emf=0.29 |
  L1FastJet=0.7940 L2Relative=0.7835 ...`; `CaloJet 1: rawPt=64.7 eta=-1.57 phi=-2.07 area=0.503 towers=30 n90=18
  emf=0.54 | L1FastJet=0.8517 L2Relative=1.3986`; `CaloJet 2: rawPt=38.6 eta=-3.53 phi=-0.08 ... towers=15 emf=0.41 |
  L1FastJet=0.4405 L2Relative=0.5351`. The arithmetic: 64.7 x 0.8517 = 55.1 (9.6 subtracted), 1.3986 / 0.8517 = 1.642
  -> 90.4; 152.5 x 0.7940 = 121.1 (31.4 subtracted), 0.7835 / 0.7940 = 0.987 -> 119.5; 38.6 x 0.4405 = 17.0, 0.5351 /
  0.4405 = 1.215 -> 20.6; 30.3 x 1.3813 = 41.8, 25.3 x 1.3799 = 34.9. Generator jets 117.8 (visible 79.8) and 115.9:
  `07_GenJet/out/`. L1 jets 93.5, 122.5: chapter 12.
- Figure 14.4 (`fig:14_calozoom`): `zoom gen jet 1: ... centre ieta=-19 iphi=49 ... towersEt(9x9)=68.3 L1 jet 93.5 ieta=-18 iphi=50`, `zoom
  gen jet 2: ... centre ieta=-34 iphi=12 ... towersEt(9x9)=192.7 L1 jet 122.5 ieta=-34 iphi=12`; the Layer-1 windows
  56.0 and 170.0: `12_L1T/out/l1t_12_L1T.log`, `L1Jet` lines, `window: layer1=`.
- What 2025 changed: `out2024/hlt_14_HLT.log`, lines 1399-1407: `rechits EB: n=1481`, `towers barrel: n=703
  sumEt=373.5`, `towers all: n=2283 sumEt=2370.2`; `out2024/ledger_14_HLT.txt`, line 37: `rho calo
  (hltFixedGridRhoFastjetAllCalo): 29.869`; `out2024/hlt_14_HLT.log`: `CaloJet 1: rawPt=64.8 ... recomputedPt=88.9`,
  `CaloJet 0: rawPt=153.0 ... recomputedPt=116.4`. The 2025 values: `out/hlt_14_HLT.log`, lines 1458-1468.

### Step 2, yellow: the 2025 corrections of the HLT are those of 2024 (release CMSSW_15_0_5, conddb)

- `conddb list 150X_mcRun3_2025_realistic_v1` and `conddb list 150X_mcRun3_2024_realistic_v2` (both):
  `JetCorrectionsRecord AK4CaloHLT JetCorrectorParametersCollection_Run3Winter24Digi_AK4CaloHLT`, `AK4PFHLT
  ..._Run3Winter24Digi_AK4PFHLT` (also `AK8CaloHLT`, `AK8PFHLT`), `PFCalibrationRcd HLT
  PFCalibration_Run3_2024_online_v1`. `conddb list` of the tags: the JEC tags one IOV each, inserted 2024-04-10
  21:01:26 (AK4CaloHLT) and 21:03:39 (AK4PFHLT); `PFCalibration_Run3_2024_online_v1` inserted 2024-03-07.
- `HcalPFCutsRcd`: `HcalPFCuts_2025_mc` in the 2025 tag (inserted 2024-11-13 05:21:00), `HcalPFCuts_2023_V1.0_mc` in the
  2024 tag (2023-04-05).
- `HLT_GRun_cff.py`, line 7652: `usePFThresholdsFromDB = cms.bool( True )` in `hltTowerMakerForAll`;
  `RecoLocalCalo/CaloTowersCreator/src/CaloTowersCreationAlgo.cc`, lines 1287-1319: `if (hcalCuts == nullptr) { // this
  means cutsFromDB is false ... } else { ... threshold = item->noiseThreshold(); }` for HB and HE.
- The other changed conditions (ECAL pedestals, laser, channel status, HCAL gains and SiPM parameters): `chapter_11_DIGI.md`,
  "The 2024 and the 2025 settings".
- "The release does not test whether they still close": no file of the release compares them; our one event cannot
  (b calo jet 90.4 for a generator jet of 117.8). This is a statement of what is missing, not a measured non-closure.

### Step 2, red: no cheap cut before the expensive steps (release CMSSW_15_0_5)

- `HLTrigger/Configuration/python/HLT_75e33/paths/HLT_AK4PFPuppiJet520_cfi.py`: `HLTBeginSequence +
  hltL1SeedsForPuppiJetFilter + HLTRawToDigiSequence + HLTHgcalLocalRecoSequence + HLTLocalrecoSequence +
  HLTTrackingSequence + HLTMuonsSequence + HLTParticleFlowSequence + HLTAK4PFPuppiJetsReconstruction +
  hltSingleAK4PFPuppiJet520 + HLTEndSequence`.
- `HLT_75e33/modules/hltL1SeedsForPuppiJetFilter_cfi.py`, line 4: `PathStatusFilter`, `logicalExpression =
  cms.string('pSinglePuppiJet230')`; `hltSingleAK4PFPuppiJet520_cfi.py`, line 10: `MinPt = cms.double(520.0)` (line 4
  `MaxEta = 5.0`).
- `hltAk4CaloJetsForTrk` is read only by `hltOfflinePrimaryVertices_cfi.py` (line 25, `jets =
  cms.InputTag("hltAk4CaloJetsForTrk")`) and its own sequence: `grep -l hltAk4CaloJetsForTrk HLT_75e33/modules/*.py
  HLT_75e33/sequences/*.py` gives `hltAk4CaloJetsForTrk_cfi.py`, `hltOfflinePrimaryVertices_cfi.py`,
  `HLTInitialStepPVSequence_cfi.py`. The jet filters of the menu cut PUPPI jets (`HLT1PFJet`, `HLT2PFJetPFJet`).
- 200 collisions: `relval_steps.py`, line 4617, `'--pileup':'AVE_200_BX_25ns'` for the `Run4` data sets.
- Run 3: `hltSingleAK4CaloJet80` is module 32 of our path (`menu`, section 2).

### Step 3: tracking and vertices

- Line numbers and cuts: the commands of Step 3; table 14.5: `ledger`, section 3 (`clusters: pixel=17842 ...
  strip=99265`, `tracks pixel: n=2251 pt>1=1264 pt>10=99`, `vertices pixel: n=27`, `vertices trimmed ... n=3`, `tracks
  iter0: n=262`, `tracks doubletRecovery: n=8`, `tracks merged: n=270 pt>1=140`, `meanPixelHits=4.17
  meanStripHits=9.03`, `vertices PF: n=3`).
- The plain words: the figure-of-merit script above (317.4, 215.0, 137.9, 85.8; 95.2; 0.27); 8.6 and 5.5 mm: 3.109 -
  2.248 and 3.109 - 2.560 cm; library events 760 and 764: `vertices trimmed (seeds of iteration 0): n=3 | z=3.109(signal)
  z=2.248(pu13) z=2.560(pu17)`, pu k = library event 747 + k (`PileupSummaryInfo::getPU_EventID()` of bunch crossing 0);
  760 the busiest collision of the crossing: `chapter_08_PU.md`, line 204 (in time, library events 747-810: `max 826 =
  event 760` stable particles). V1 said "the busiest collision of the whole library, 754 primaries": the library has
  busier events (event 379, 857 stable particles, `chapter_08_PU.md`, line 633), so the statement is now about the
  crossing.
- Two pileup collisions within 1 mm, at 3.05 and 3.21: `truth: pileup collisions within 1 mm of the signal in z: 2`,
  FWLite on `addPileupInfo` (k = 33 at z = 3.048, k = 3 at 3.206). The first ten pixel vertices within 170 um, most
  within 30 um: `vertex pixel 0..9` lines, `dzSim` 0.0027, 0.0015, 0.0012, 0.0023, 0.0015, 0.0146, 0.0007, 0.0169, 0.0018,
  0.0029 cm. Signal pixel vertex z = 3.1093 with 49 tracks, simulated z = 3.1119 (`truth: signal vertex`). PF vertex
  z = 3.1145, `dzSim=0.0026`; 67 tracks, 122.8 GeV: `tracks from the signal vertex (|dz| < 0.1 cm of z=3.115): n=67
  sumPt=122.8`. "203 of the 270, three quarters, from pileup": 270 - 67 = 203 tracks farther than 1 mm from the signal PF vertex
  (at least: the 67 may include tracks of the two pileup collisions within 1 mm). V1 said "two thirds".
- The two jets: `jet tracks: gen jet 1 pt=117.8 eta=-1.59 chargedGenPt=32.6 | tracks dR<0.4: n=9 sumPt=52.1 | from the
  signal vertex (|dz|<0.1 cm): n=5 sumPt=44.5`; `jet tracks: gen jet 2 ... chargedGenPt=44.0 | tracks dR<0.4: n=0`; the
  track list of the b jet below ("The 2024 and the 2025 settings"); the electron of the B- decay, 5.0 GeV pT: chapter 6
  (`06_Decay/out/ledger_06_Decay.txt`). The barrel pileup jet: FWLite on `hltMergedTracks` within dR < 0.4 of (0.44,
  -2.84): 11 tracks, 28.1 GeV, the five hardest at z = 2.56, 2.60, 2.56, 2.57, 2.54 cm (library event 764).
- Figure 14.5 (right): the `near=` counts (65, 90, 38) of the `vertex PF` lines (see "Our analysis code" of Step 3).
- What 2025 changed: `out2024/ledger_14_HLT.txt`: `vertices pixel: n=33`, `vertices trimmed ... n=2 | z=2.249(pu13)
  z=3.110(signal)`, `tracks merged: n=216` (iter0 215, doubletRecovery 1), `vertices PF: n=2`.

### Step 3, yellow: one pixel track decides which collision is primary (release CMSSW_15_0_5)

- The figure-of-merit script above (both files): 2025 317.4 with 204.4 from a 14.3 GeV track, 113.0 without it, behind
  215.0 and 137.9; 2024 531.3 with 378.6 from a 19.5 GeV track (152.7 without it, below the signal's 184.5), the signal at
  0.35 of the first.
- `HLT_GRun_cff.py`, lines 149-154 (`track_pt_min = 1.0`, `track_pt_max = 20.0`, `track_chi2_max = 20.0`); lines
  8854-8860 (`fractionSumPt2 = 0.3`, `minSumPt2 = 0.0`, `maxVtx = 100`); line 10058 (`originHalfLength = 0.3`).
- `RecoVertex/PixelVertexFinding/src/PVClusterComparer.cc`, lines 50-76 (`pTSquaredSum`); `plugins/
  PixelVertexCollectionTrimmer.cc`, lines 68-84.
- "Would have built none of the signal's tracks": iteration 0 seeds only pixel tracks within 0.3 cm in z of a kept
  vertex; in 2024 the other kept vertex is at z = 2.249, 0.86 cm from the signal. (The doublet recovery seeds pixel pairs
  in regions of inactive modules and is not a substitute; what it would have recovered is not computed.)

### Step 3, red: the tracking builds every collision, without the timing layer (release CMSSW_15_0_5)

- `HLT_75e33/modules/hltInitialStepSeeds_cfi.py`, line 5 `InputVertexCollection = cms.InputTag("")`, line 13 `usePV =
  cms.bool(False)`.
- The only `PixelVertexCollectionTrimmer` of `HLT_75e33/modules/`: `hltPhase2L3FromL1TkMuonTrimmedPixelVertices_cfi.py`
  (`grep -l PixelVertexCollectionTrimmer HLT_75e33/modules/*.py`), in the muon sequence `HLTPhase2L3FromL1TkSequence`.
- `hltUnsortedOfflinePrimaryVertices_cfi.py`, line 16 `algorithm = cms.string('DA_vect')`, no `TrackTimesLabel`;
  `hltOfflinePrimaryVertices_cfi.py`, line 22 `useTiming = cms.bool(False)`.
- Offline: `RecoVertex/Configuration/python/RecoVertex_phase2_timing_cff.py`, line 5 `DA2D_vect`, line 12
  `TrackTimesLabel`, line 33 `assignment = dict(useTiming = True)`; the era: `Configuration/Eras/python/Era_Phase2_cff.py`,
  lines 17-18 and 24 (`phase2_timing`, `phase2_timing_layer`).
- No MTD module: no file of `HLT_75e33/modules/` is named after the MTD or `tofPID`
  (`ls HLT_75e33/modules | grep -ci 'mtd\|tofpid'` gives 0); `hltPfTICL_cfi.py`, line 32 `useMTDTiming = cms.bool(False)`.

### Step 4: particle flow and PF jets

- The four kinds of block elements: the `grep` of the importers (Step 4, the commands). Line numbers 11266, 11385, 11494,
  11499: the commands of Step 4.
- 1392 candidates, 2337.8 GeV, table 14.6, 779 in the HF, 244 of 539 charged, rho 31.7: `ledger`, section 4
  (`pfcands all: n=1392 sumPt=2337.8`, the kinds, `pfcands region tracker: n=539 ... charged n=244`, `region
  outside: n=74 ... charged n=17`, `region HF: n=779`, `rho (hltFixedGridRhoFastjetAll): 31.711`).
- 209 PF jets, 6 raw above 30, 4 corrected: `pf jets: raw=209 raw>10=93 raw>30=6 corrected=209 corrected>10=18 >30=4`.
  The barrel jets: `PFJet 2: pt=42.3 rawPt=41.8 eta=0.44 phi=-2.84 ... chf=0.67 | L2Relative=1.0126`, `PFJet 3: pt=33.1
  rawPt=33.5 eta=0.65 phi=-0.45 ... L2Relative=0.9896`; the six of 15-21 GeV: `PFJet 4` to `PFJet 9` (20.8, 20.7, 19.3,
  16.8, 16.6, 15.0); `PFJet 6: pt=19.3 rawPt=36.8 eta=-3.59 ... hfhf=0.94`.
- The plain words: `PFJet 1: pt=83.8 rawPt=79.5 eta=-1.57 phi=-2.08 ... n=22 ... | L1FastJet=0.8820 L2Relative=1.0533`;
  `zoom gen jet 1: ... constituents: h=9/52.1 ... gamma=13/27.8`; 79.5 x 0.8820 = 70.1 (9.4 subtracted), 1.0533 / 0.8820
  = 1.194; 83.8 / 79.8 = 1.05. `PFJet 0: pt=120.9 rawPt=146.5 eta=-3.76 ... n=17 | L1FastJet=0.8390 L2Relative=0.8254`;
  `zoom gen jet 2: ... h_HF=16/146.2 egamma_HF=1/1.3`; 146.5 x 0.8390 = 122.9 (23.6 subtracted), 0.8254 / 0.8390 = 0.984;
  120.9 / 115.9 = 1.04. The neutrino, 37.5 GeV: chapter 6 (`06_Decay/out/ledger_06_Decay.txt`). The HF cluster of 85.7
  GeV: page 3 of `hlt_14_HLT_pf.pdf`.
- What 2025 changed: `out2024/ledger_14_HLT.txt`, section 4 (`pfcands all: n=1444 sumPt=2388.2`, `rho ... 32.226`);
  `out2024/hlt_14_HLT.log`: `PFJet 1: pt=83.9 ...`, `PFJet 0: pt=121.0 ...`.

### Step 4, yellow: the PF corrections of the HLT need the phi of the jet (release CMSSW_15_0_5)

- `log` line 1608 and the next: `jec pf: level=L1FastJet records=118 ... binVar=JetEta,JetPhi ... split bins:
  [-1.566,-1.479]x[-3.15,-1.2] [-1.566,-1.479]x[-1.2,-0.8] [-1.566,-1.479]x[-0.8,3.15] ...`, the same for L2Relative; the
  other eta bins have one phi bin `[-3.15,3.15]` (82 - 18 + 3 x 18 = 118). The 2024 b PF jet: `out2024/hlt_14_HLT.log`,
  `PFJet 1: ... eta=-1.56 ... jecBin=eta[-1.566,-1.479]phi[-3.15,-1.2]`; 2025: `jecBin=eta[-1.653,-1.566]phi[-3.15,3.15]`.
- `JetMETCorrections/Algorithms/src/L1FastjetCorrectorImpl.cc`, line 73, and `LXXXCorrectorImpl.cc`, line 68:
  `values.setJetPhi(fJet.phi());`. `plugins/HLTDisplay.h`, line 121: `corrector_->setJetPhi(phi)`.
- `CondFormats/JetMETObjects/src/FactorizedJetCorrectorCalculator.cc`, lines 330-332: `if (!iValues.mIsJetPhiset)
  handleError("FactorizedJetCorrectorCalculator", "jet phi is not set"); result.push_back(iValues.mJetPhi);`; line 439:
  `mJetPhi = -9999;`. `interface/Utilities.h`, lines 110-117: `handleError` throws only `#ifdef STANDALONE`, else
  `edm::LogError`. `src/JetCorrectorParametersHelper.cc`, `binIndexN`: a value outside the bin boundaries returns -1;
  `src/SimpleJetCorrector.cc`, lines 34-40: `float result = 1.; ... if (bin < 0) return result;`.
- 79.5 and 146.5 GeV: the raw pT of `PFJet 1` and `PFJet 0`. Not run: the uncorrected result is read from the code, not
  from a job.

### Step 4, red: the Phase-2 HLT jets have one correction for the whole HF (release CMSSW_15_0_5, conddb)

- `HLT_75e33/modules/hltAK4PFPuppiJetCorrectorL1_cfi.py`: `L1FastjetCorrectorProducer`, `algorithm =
  cms.string('AK4PFPuppiHLT')`, `srcRho = hltFixedGridRhoFastjetAll`. `Configuration/AlCa/python/autoCond.py`, line 111:
  `'phase2_realistic' : '150X_mcRun4_realistic_v1'`.
- `conddb list 150X_mcRun4_realistic_v1`: `JetCorrectionsRecord AK4PFPuppiHLT
  JetCorrectorParametersCollection_Phase2Spring23ticlv4_MC_AK4PFPuppiHLT_v1`, `AK8PFPuppi
  JetCorrectorParametersCollection_Winter22Run3_V1_MC_AK8PFPuppi`, `AK4PF JetCorrectorParametersCollection_
  PhaseIIFall17_V5_MC_AK4PF`. `conddb list JetCorrectorParametersCollection_Phase2Spring23ticlv4_MC_AK4PFPuppiHLT_v1`:
  one IOV, inserted 2023-09-21 08:50:47, payload `1581021745b44b8b690b85a0b5c09713a30d2baf`.
- The payload, dumped and read (the XML converter exists for this class):

      conddb dump 1581021745b44b8b690b85a0b5c09713a30d2baf > /tmp/jec_ak4pfpuppihlt.xml
      python3 - /tmp/jec_ak4pfpuppihlt.xml <<'EOF'
      import sys, re
      # the levels of a JetCorrectorParametersCollection dumped by conddb (XML) and the eta bins of its first L2Relative
      x = open(sys.argv[1]).read()
      keys = re.findall(r'<first>(\d+)</first>', x)
      for k, lev, form in zip(keys, re.findall(r'<mLevel>(.*?)</mLevel>', x), re.findall(r'<mFormula>(.*?)</mFormula>', x)):
          print('key %s (%s): formula %s' % (k, {'1': 'L2Relative', '2': 'L3Absolute', '8': 'L2L3Residual', '10': 'L1FastJet'}.get(k, k), form))
      first = x.split('<first>2</first>')[0]
      b = re.findall(r'<mMin>.*?<item>([-\d.e+]+)</item>\s*</mMin>\s*<mMax>.*?<item>([-\d.e+]+)</item>\s*</mMax>', first, re.S)
      print('L2Relative: %d eta bins:' % len(b), ' '.join('[%.1f,%.1f]' % (float(a), float(c)) for a, c in b))
      EOF

  prints

      key 1 (L2Relative): formula max(0.0001,[0]+([1]/(pow(log10(x),2)+[2]))+([3]*exp(-[4]*(log10(x)-[5])*(log10(x)-[5]))))
      key 2 (L3Absolute): formula 1
      key 8 (L2L3Residual): formula 1
      key 10 (L1FastJet): formula 1
      L2Relative: 19 eta bins: [-5.2,-3.0] [-3.0,-2.9] [-2.9,-2.7] [-2.7,-2.5] [-2.5,-1.8] [-1.8,-1.3] [-1.3,-0.9] [-0.9,-0.4] [-0.4,0.0] [0.0,0.4] [0.4,0.8] [0.8,0.9] [0.9,1.3] [1.3,1.8] [1.8,2.5] [2.5,2.7] [2.7,2.9] [2.9,3.0] [3.0,5.2]

  (the keys are the `JetCorrectorParametersCollection` levels: 1 L2Relative, 2 L3Absolute, 8 L2L3Residual, 10
  L1FastJet; the `mLevel` string stored with key 8 reads `L2Relative`).
- "As offline": the offline `AK4PFPuppi` payload also has an `L1FastJet` with formula 1, and PAT applies no L1 level to
  PUPPI jets (`chapter_24_JEC.md`, section 1).
- `hltAK8PFPuppiJetCorrectorL1_cfi.py`, line 4: `algorithm = cms.string('AK8PFPuppi')`.
- Run 3: 82 bins (`jec calo:`), 118 cells (`jec pf:`), `log`.

### Step 4, red: PUPPI at the HLT counts pixel clusters, and in the HF it has no tracks (release CMSSW_15_0_5)

- `HLT_75e33/modules/hltPFPuppi_cfi.py`: line 11 `PUProxyValue = cms.InputTag("hltPixelClustersMultiplicity")`, line 66
  `usePUProxyValue = cms.bool(True)`; first PSet of `algos`: lines 22-26 `MinNeutralPt = (0.5105, 0.821)`,
  `MinNeutralPtSlope = (9.51e-06, 1.902e-05)`, `etaMax = (2.5, 3.5)`, `etaMin = (0.0, 2.5)`, line 35 `useCharged =
  True`; second: lines 41-45 `MinNeutralPt = (3.656)`, `MinNeutralPtSlope = (5.072e-05)`, `etaMax = (10.0)`, `etaMin =
  (3.5)`, line 54 `useCharged = False`. `grep -c '#' hltPFPuppi_cfi.py` gives 0.
- `CommonTools/PileupAlgos/interface/PuppiAlgo.h`, line 33: `neutralPt(double const iPUProxy) const { return
  cur_NeutralPtMin + iPUProxy * cur_NeutralPtSlope; }`; `src/PuppiAlgo.cc`, line 13: `// Slope vs #pv`.
- 17 HF particles in the bbar PF jet: `PFJet 0: ... n=17`, `zoom gen jet 2: ... h_HF=16 ... egamma_HF=1`.

### Step 4, red: the Phase-2 particle flow is calibrated with Run-3 offline conditions (release CMSSW_15_0_5, conddb)

- `HLT_GRun_cff.py`, line 11366 `calibrationsLabel = cms.string( "HLT" )`, line 11377 `calibHF_use = cms.bool( False )`;
  `conddb list 150X_mcRun3_2025_realistic_v1`: `PFCalibrationRcd HLT PFCalibration_Run3_2024_online_v1`.
- `HLT_75e33/modules/hltParticleFlowTmpBarrel_cfi.py`, line 121 `calibHF_use = cms.bool(False)`, line 122
  `calibrationsLabel = cms.string('')`; `conddb list 150X_mcRun4_realistic_v1`: `PFCalibrationRcd -
  PFCalibration_Run3_mc_offline`, `PFCalibrationRcd HLT PFCalibration_Run3Summer21_MC_hlt` (not read by the Phase-2
  menu), `HcalPFCutsRcd - HcalPFCuts_2023_V1.0_mc`.
- `CalibCalorimetry/HcalPlugins/python/Hcal_Conditions_forGlobalTag_cff.py`, line 197 `es_prefer_hcalHardcode =
  cms.ESPrefer("HcalHardcodeCalibrations", "es_hardcode")`, line 218 `'PFCuts'` in `_toGet`, lines 233-236
  `hcalHardcodeConditions.toModify(es_hardcode, toGet = _toGet, ...)`; `Era_Phase2_cff.py`, line 24 includes
  `hcalHardcodeConditions`. The hardcoded values are `HcalDbHardcode::makePFCut` (`CalibCalorimetry/HcalAlgos/src/
  HcalDbHardcode.cc`, line 181 on; not quoted in the chapter). The PF rec-hits of the Phase-2 HLT read them through
  `usePFThresholdsFromDB = cms.bool(True)` (`HLT_75e33/modules/hltParticleFlowRecHitHBHE_cfi.py`, line 31).

### Step 5: the decision of the paths

- Line numbers 37534, 37540, 84578, 84735, 36800: the commands of Steps 1 and 5. The calo cuts below the PF cuts (80
  for 110, 110 for 140, 170 for 200): `ledger`, section 5, `cut:` lines (`hltSingleCaloJet110 ... input=...`,
  `hltSinglePFJet140 ... input=hltPFJetsCorrectedMatchedToCaloJets110`, `hltSingleCaloJet170`, `hltSinglePFJet200`).
- JetMET0 with 150 paths, 99 datasets, 68 streams: `ledger`, section 5 (`JetMET0 17 of 150 paths`); `menu`, section 1.
- `HLT_PFJet110` by 10.9: `ladder PFJet: value=120.935 thresholds(stage): 40(accept) 60(accept) 80(accept) 110(accept)
  140(hltSinglePFJet140) 200(hltSingleCaloJet170) 260(seed) ...`; 140 - 120.9 = 19.1; `ladder PFJetFwd: ...
  140(hltSinglePFFwdJet140)`; `ladder AK8PFJet: value=125.82 ... 140(hltSinglePFJet140AK8)`, 140 - 125.8 = 14.2.
- MET 66.4: `filter: label=hltMET50 type=HLT1CaloMET n=1 | MET(66.4,0.00,-2.40)` (`log` line 1341); the 70 to 110 GeV
  of the missing-energy paths: `hltMET70` ... `hltMET110` (`filter:` lines with n=0); HT 168.2 and 159.2:
  `hltHT460Jet30 ... HT(168.2,...)` (line 1113), `hltPFHT180Jet30 ... HT(159.2,...)` (line 1353); `ladder PFHT: ...
  180(hltPFHT180Jet30) ...`; MHT 24.1: `filter: label=hltMHT50 type=HLTMhtFilter n=1 | MHT(24.1,0.00,-2.71)` (line
  1349; the filter stores the value whether it passes or not); the cut: `HLT_GRun_cff.py`, lines 39068-39072,
  `hltMHT50`, `minMht = 50.0` on `hltMht` (line 38894, `HLTHtMhtProducer` of `hltAK4CaloJetsCorrectedIDPassed`, jets
  above 20 GeV); `hltMET70`, line 38882, `MinPt = 70.0`. The 41 stopped paths by filter type: `ledger`, section 5
  (`HLT1CaloMET 25, HLTHtMhtFilter 9, HLTMhtFilter 5, HLTMuonRecHitClusterFilter 2`).
- Table 14.7: `ledger`, section 5, the `ladder` and `path:` lines; dijet averages (120.9 + 83.8) / 2 = 102.3 (PF) and
  (119.5 + 90.4) / 2 = 105.0 (calo) < 110 of `hltDiCaloJetAve110`.
- The plain words (HFJEC): `HLT_GRun_cff.py`, lines 36800-36809; `filter: label=hltDiPFJetAve100ForHFJEC
  type=HLTDiPFJetAveEtaFilter n=1 | Jet(120.9,-3.76,1.00)`; `ladder DiPFJetAve_HFJEC: value=102.345 thresholds(stage):
  60(hltDiPFJetAve60ForHFJEC) 80(...) 100(...) 160(...) 220(seed) 260(seed) 300(seed)`; Delta phi |1.00 - (-2.08)| =
  3.08; 1.57 - 1.4 = 0.17.
- The record: `log`, `path: name=HLT_PFJet110_v13 accept=1 stage=accept seedFired=1 last=hltBoolEnd lastType=HLTBool
  lastIndex=208 nModules=209 seed="L1_SingleJet90"` and the three `filter:` lines (`ledger`, section 5).
- Figure 14.9 (`fig:14_twojets`): the bars of `ledger`, section 6 (`gen 117.8: calo 64.7 -> 90.4, PF 79.5 -> 83.8`, `gen 115.9: calo
  152.5 -> 119.5, PF 146.5 -> 120.9`; L1 jets 122.5, 93.5), the visible 79.8 of chapter 7.
- 33 of 754, 65 stopped by a filter, table 14.8, the 16 + 2 + 11 + 4: `ledger`, section 5 (above in "Step 1"); the pileup
  jet of 42.3 recorded by `HLT_PFJet40`: `filter:` of `hltSinglePFJet40` (and figure 14.10). `HLT_Mu3_PFJet40` stopped by
  its seed: `path: name=HLT_Mu3_PFJet40_v29 accept=0 stage=seed`.
- 45 of 99 datasets, 31 of 68 streams, JetMET0/1 17 of 150: `ledger`, section 5, `accepted: paths=29 datasets=45
  streams=31` (29 `HLT_` paths; with the 4 `DST_`, 33) and the dataset list; `HLT_PFJet110: datasets JetMET0 JetMET1
  OnlineMonitor; streams DQM PhysicsJetMET0 PhysicsJetMET1` (`menu`, section 1).
- What 2025 changed: `out2024/ledger_14_HLT.txt`: `paths HLT_ and DST_: 717; ... 31 accept`, `accepted: paths=28
  datasets=44 streams=30`; `HLT_L1ETMHadSeeds` and `DST_PFScouting_CICADAVLoose` absent from its accepted list; the
  L1 values of 2024 (ETMHF 69.0, CICADA 82.3 against 113) and 2025 (78.5, 55.1 against 50): `12_L1T/out2024/compare_12_L1T.txt`
  (`ETMHF (with HF) 69.0` / `78.5`; `CICADA score: 82.2578` / `55.0781`), `12_L1T/out/ledger_12_L1T.txt`, line 217
  (`L1_CICADA_VLoose ... CICADA-CSCORE_50`), and `chapter_12_L1T.md`, line 1152 (the 2024 thresholds 113, 116, 121,
  127, 131; `L1_CICADA_VLoose` exists in the 2025 menu only); `ladder PFJet: value=121.0...` in 2024 (11.0).

### Step 5, red: an event like ours has no Phase-2 path (release CMSSW_15_0_5)

- `HLTrigger/Configuration/python/HLT_75e33_cff.py`, lines 353-421: the schedule, 54 entries: 32 `HLT_`, 16 `L1T_`, 4
  `MC_`, `HLTriggerFinalPath`, `HLTAnalyzerEndpath` (line 411: "### Removed temporarily until final decision on L1T tau
  Phase-2"). The `HLT_` paths with jets: `HLT_AK4PFPuppiJet520`, `HLT_PFPuppiHT1070`,
  `HLT_PFPuppiMETTypeOne140_PFPuppiMHT140`, `HLT_DoublePFPuppiJets128_DoublePFPuppiBTagDeepCSV_2p4` and `..._DeepFlavour_2p4`,
  `HLT_PFHT330PT30_QuadPFPuppiJet_75_60_45_40_TriplePFPuppiBTagDeepCSV_2p4` / `DeepFlavour`,
  `HLT_PFHT200PT30_QuadPFPuppiJet_70_40_30_30_TriplePFPuppiBTagDeepCSV_2p4` / `DeepFlavour`
  (`sed -n 353,421p HLT_75e33_cff.py | grep -o 'HLT_[A-Za-z0-9_]*'`): the six multijet paths are the two double-jet and
  the four quad-jet b-tag paths. Their jet cuts: `HLT_75e33/modules/hltDoublePFPuppiJets128MaxEta2p4_cfi.py` (lines 4,
  9, 10: MaxEta 2.4, MinN 2, MinPt 128); the quad-jet path `HLT_PFHT330PT30_QuadPFPuppiJet_75_60_45_40_
  TriplePFPuppiBTagDeepFlavour_2p4_cfi.py` cuts with `hltPFPuppiCentralJetQuad30MaxEta2p4`, `hlt1PFPuppiCentralJet75MaxEta2p4`
  ... `hlt4PFPuppiCentralJet40MaxEta2p4` (each `MaxEta = cms.double(2.4)`) and `hltHtMhtPFPuppiCentralJetsQuadC30MaxEta2p4`
  (`maxEtaJetHt = 2.4`). 733 `HLT_` paths in 2025: `menu`, section 1 (`HLT=733`).
- The single-jet seed takes jets with |eta| < 2.4: `L1Trigger/Configuration/python/Phase2GTMenus/SeedDefinitions/
  step1_2024/l1tGTMenuObjects_cff.py`, lines 30-34 (`l1tGTsc4Jet`, `minEta = -2.4`, `maxEta = 2.4`), used by
  `SinglePuppiJet230` (`l1tGTMenu_hadr_metSeeds_cff.py`, lines 22-26); the double-jet seed `DoublePuppiJet112112`
  (lines 29-37) uses the same objects. Only the VBF seed `DoublePuppiJet16035Mass620` (lines 41-50) uses
  `l1tGTsc4Jet_er5` (|eta| < 5, lines 38-40 of the objects file), and it needs a dijet mass above 620 GeV. V1 said "the
  Phase-2 Level-1 jet seeds stop at |eta| = 2.4": true of the single- and double-jet seeds only; the box now names the
  single-jet seed.
- This is the statement that `chapter_29_NanoAOD.tex` (line 348) cites; its section label is now `sec:14_decision`.

### The 2024 and the 2025 settings (Rule D5)

The script is `run_14_HLT.sh` with the 2024 settings (above). Unchanged for the HLT between the two global tags: the
jet corrections `AK4CaloHLT`, `AK4PFHLT`, `AK8CaloHLT`, `AK8PFHLT` (`..._Run3Winter24Digi_...`), the PF calibration with
label `HLT`, the ECAL PF thresholds (`EcalPFRecHitThresholds_34sigma_TL235`). Changed: the online beam spot
(`BeamSpotOnlineObjects_Realistic25ns_13p6TeVCollisions_Early2024_v1_mc` -> `..._Winter25_mc_v1`), the HCAL PF cuts
(`HcalPFCuts_2023_V1.0_mc` -> `HcalPFCuts_2025_mc`), the Level-1 menu and the detector conditions of chapter 11. The
numbers, step by step (`out2024/` and `out/`; GeV unless stated):

| | 2024 | 2025 | why (verified, or "not established") |
|---|---|---|---|
| raw event, kB (678 FEDs) / ECAL | 1767.5 / 84.1 | 1734.1 / 53.3 | ECAL barrel zero suppression (chapter 13) |
| Level-1 algorithms fired / L1 jets | 30 / 4 | 54 / 4 | chapter 12 |
| `HLT_` + `DST_` paths / stopped by the seed / started | 717 / 648 / 69 | 754 / 656 / 98 | 2025: `L1_ETMHF70` opens 25 `HLT1CaloMET` paths |
| stopped by a filter / accepted | 38 / 31 | 65 / 33 | |
| other paths accepted (`AlCa_`, `MC_`, `Dataset_`, `Status_`) | 68 | 70 | `AlCa_EcalPi0EBonly` and `Dataset_AlCaP0` in 2025 only; why the pi0 filter passes: not established |
| rec-hits EB / EE | 1481 / 1001 | 762 / 623 | the frames written (1489 / 1005, 766 / 623) less the dead crystals |
| rec-hits HB / HE / HF | 2146 / 3822 / 1728 | 2367 / 4233 / 1728 | the HCAL frames (chapters 11 and 13) |
| towers barrel / endcap / HF; sum E_T | 703 / 792 / 788; 2370.2 | 420 / 750 / 788; 2195.6 | fewer barrel ECAL rec-hits |
| rho calo / rho PF | 29.9 / 32.2 | 26.5 / 31.7 | |
| calo MET / PF MET | 86.2 / 70.3 | 66.4 / 55.4 | not established in detail |
| b calo jet: raw, x L1FastJet, x L2Relative -> corrected | 64.8, 0.832, 1.650 -> 88.9 | 64.7, 0.852, 1.642 -> 90.4 | same payload; the factors follow from raw pT and rho |
| bbar calo jet | 153.0, 0.769, 0.989 -> 116.4 | 152.5, 0.794, 0.987 -> 119.5 | idem |
| pixel tracks / pixel vertices / kept | 2276 / 33 / 2 | 2251 / 27 / 3 | |
| the first pixel vertex | library event 760, the signal second | the signal, then 760 and 764 | one pixel track (Step 3, yellow) |
| full tracks (iteration 0 + doublet recovery) / PF vertices | 216 (215 + 1) / 2 | 270 (262 + 8) / 3 | |
| PF candidates, sum pT | 1444, 2388.2 | 1392, 2337.8 | |
| b PF jet: raw, x L1FastJet, x L2Relative -> corrected | 78.7, 0.887, 1.202 -> 83.9 | 79.5, 0.882, 1.194 -> 83.8 | 2024: jet in a phi-split cell |
| bbar PF jet | 146.9, 0.837, 0.984 -> 121.0 | 146.5, 0.839, 0.984 -> 120.9 | |
| `HLT_PFJet110` / `HLT_PFJet140` / `HLT_AK8PFJet140` | by 11.0 / fails by 19.0 / AK8 123.6 | by 10.9 / 19.1 / AK8 125.8 | |
| datasets / streams | 44 / 30 | 45 / 31 | `AlCaP0` and the stream `ALCAP0` added |
| products of the process `HLT` / file | 2976 / 39.4 MB | 3120 / 39.4 MB | the 37 paths back |

The 2024 b jet has 8 tracks with 51.3 GeV (`out2024/ledger_14_HLT.txt`, `jet tracks:`), without the electron of the B-
decay (V1 companion, the 2024 track list).

### Moved, condensed or dropped from the V1 chapter

- **Section "Ledger and display" (B4) removed** (the chapter is [E0]): table 14.11 of V1 (`tab:14_ledger`) is gone; its
  top part is in the numbers of the steps, its middle (the two signal jets) is figure 14.9 (`fig:14_twojets`, now in
  Step 5), its bottom (the decision) is Step 5. The display (`fig:14_objects`) is in Step 5, with the comparison to
  `fig:12_objects` and `fig:13_display`. The paragraph "What the year changed" and table `tab:14_years` became the
  "What 2025 changed" sentences of the steps; the full table is above.
- **Section "Open problems for Phase-2" (B5, `sec:14_phase2`) removed**: each problem is now a red box in the step it
  concerns. "An event like ours has no Phase-2 path" -> Step 5 (label `sec:14_decision`; `chapter_29_NanoAOD.tex`, line
  348, cites `sec:14_phase2` and must be changed to `sec:14_decision`). "The Phase-2 HLT does not start from a raw event"
  -> Step 1 (shortened; the packers stay in chapter 13). "The pileup subtraction of the Phase-2 HLT jets is an identity"
  -> Step 4, retitled "one correction for the whole HF" (see "Corrected against V1"); `chapter_24_JEC.tex`, line 318,
  points to "open problems of chapter 14": the statement is now in that Step-4 red box. "The pileup estimate of PUPPI is
  a count of pixel clusters" -> Step 4, split into two boxes (PUPPI; the PF calibrations and HCAL thresholds). "The
  tracking reconstructs every collision, without the timing layer" -> Step 3. "No cheap cut before the expensive steps"
  -> Step 2. **Dropped**: "What the menu itself says" (the comments of `75e33`: line 411 on the Level-1 tau paths,
  `hltEgammaHoverEL1Seeded_cfi.py` lines 17 and 21, `HLTInitialStepSequence_cfi.py` lines 31-32, and the subset menu
  `75e33_timing`, `upgradeWorkflowComponents.py` line 1703): not a jet problem and not one problem; the remark that the
  Phase-2 seeds name a "first prototype" Level-1 menu (`step1_2024.py`, line 1; `pSinglePuppiJet230` at 160 GeV of L1
  pT in `step1_2023` and an offline-equivalent 230 GeV in `step1_2024`, `l1tGTMenu_hadr_metSeeds_cff.py`, line 25) is a
  Level-1 problem and is chapter 12's ("The Phase-2 menu is the first prototype menu"); the jet-seed |eta| < 2.4 is cited
  from there in Step 5. The Phase-2 AK4 PF jets of the tau paths (`PhaseIIFall17_V5_MC_AK4PF`, 2017) are now only in this
  companion (Step 4, red).
- **Condensed**: table `tab:14_glance` (the five steps at a glance) dropped, B1 is two paragraphs and the module bar;
  table `tab:14_vertices` (the first ten pixel vertices and their simulated collisions) replaced by one sentence (the
  `vertex pixel` lines above); table `tab:14_pfjets` (ten PF jets with fractions) replaced by two sentences (the
  `PFJet` lines); figure `fig:14_funnel` (the decision as bars) dropped, its numbers are in the text of Step 5; the
  plain-words box "How long it takes" moved to "The cmsRun jobs" above; the "plain words" on prescales became the yellow
  box of Step 1; the HCAL rec-hits against the trigger primitives (HB + HE 990.7 GeV of rec-hits against 311.0 GeV of
  primitives, "not established" in V1; `12_L1T/out/ledger_12_L1T.txt`, section 1) dropped from the chapter: two
  estimates of different things (rec-hits above zero suppression in 16 crossings against compressed primitives of one),
  which the HLT does not use; the comparison of rec-hits belongs to chapter 15 (`chapter_15_CaloHit.tex`, line 72, "3 EB
  rec-hits more at the HLT"). The four dead crystals are now a pointer to the yellow box of `sec:11_ecal`.
- **Labels**: removed `tab:14_glance`, `tab:14_vertices`, `tab:14_pfjets`, `fig:14_funnel`, `tab:14_ledger`,
  `tab:14_years`, `sec:14_step5`, `sec:14_phase2`; new `sec:14_seed`, `sec:14_calo`, `sec:14_track`, `sec:14_pf`,
  `sec:14_decision`. Figures from PDF pages now (Rule E): `fig:14_seed`, `fig:14_ladders`, `fig:14_objects` (seed.pdf
  pages 1-3), the right panel of `fig:14_track` (track.pdf page 2), `fig:14_pfzoom` (pf.pdf pages 2-3); PNG for the
  tower maps, the PF candidates and the tracks in eta-phi.
- **Corrected against V1**:
  - The 2024 primary vertex. V1 said that in 2024 vertex 760 "has a track of about 120 GeV (the analyzer's uncapped
    sumPt2 is 15 386 ...) ... and why the vertex still comes first in 2024 is not established". The analyzer's `sumPt2`
    sums the `hltMergedTracks` within 1 mm, not the pixel tracks of the vertex that the trimming ranks. The figure of
    merit of the menu, from the vertex's own pixel tracks (script of Step 3), is 531.3 GeV^2 for vertex 760, 378.6 of it
    from one pixel track of 19.5 GeV (below the cap), against 184.5 for the signal: established, and now the yellow box
    of Step 3. (No pixel track of vertex 760 has more than 19.5 GeV; the hardest pixel track within 1 mm of it, 41.2
    GeV, has chi2/ndf 35.9 and is not one of its tracks.)
  - The V1 plain words said the signal vertex has "67 tracks ... within a millimetre" and the figure caption "height =
    tracks within 1 mm": the bars of the figure are the `near=` counts (65 for the signal, |dz| to the vertex position),
    the 67 are `|vz - z|` (black tracks). Both definitions are now stated (Step 3, our analysis code), and the caption
    says which.
  - V1 said the PF vertices are "fitted from them" as a module of the path; `hltVerticesPF` is not in `HLT_PFJet110`
    (it runs in the ParticleNet b-tagging sequences, `HLT_GRun_cff.py`, line 86394) and fits `hltPFMuonMerging`.
  - V1 called the identity L1FastJet of the Phase-2 PUPPI payload "the pileup subtraction ... is an identity" as the
    problem; for PUPPI jets this is the offline convention too (`chapter_24_JEC.md`, section 1: the offline
    `AK4PFPuppi` L1FastJet has formula 1 and PAT applies no L1 level), so the box now names the real gap, one
    L2Relative bin for all of 3.0 < |eta| < 5.2, and the AK8 PUPPI label borrowed from offline Run 3. V1's
    "`ticl_v5` is already in the menu" was imprecise: `HLTIterTICLSequence_cfi.py`, lines 13-14, is a
    `ticl_v5.toReplaceWith`, a process modifier used by the `ticl_v5` upgrade workflow
    (`upgradeWorkflowComponents.py`, lines 777-805), not by the default Phase-2 era; dropped from the box.
  - V1 said library event 760 is "the busiest collision of the whole library, 754 primaries"; it is the busiest of our
    crossing (826 stable particles, `chapter_08_PU.md`, line 204), the library has busier events (event 379, 857 stable
    particles, line 633). The plain words of Step 3 now say "of our crossing".
  - V1 said the Phase-2 Level-1 jet seeds stop at |eta| = 2.4; the VBF seed `DoublePuppiJet16035Mass620` takes jets
    to |eta| = 5 (Step 5, red, above). The box now says it of the single-jet seed `pSinglePuppiJet230`.
  - V1 said the 11.2 GeV track of the b jet lies 0.04 from the 11.0 GeV pion; it lies 0.021 from the 13.3 GeV pion and
    0.039 from the 11.0 GeV one, both of which have their own track (Step 3, the jet-track script). The barrel pileup jet
    has 11 tracks with 28.1 GeV, seven of them (25.2 GeV) at z = 2.43-2.60 cm; V1's "all but two" was wrong (four are
    elsewhere: 2.25, 3.22, 3.12, 3.22 cm).
- **Not verifiable here**: the origin of the 11.2 GeV track in the b jet (no generator particle; duplicate or secondary);
  why `AlCa_EcalPi0EBonly` passes in 2025 only; the HCAL PF threshold values of `HcalPFCuts_2025_mc` and
  `HcalPFCuts_2023_V1.0_mc` (`conddb dump` has no XML converter for `HcalPFCuts` in this release); whether the 2024 HLT
  jet corrections close on 2025 simulation.
