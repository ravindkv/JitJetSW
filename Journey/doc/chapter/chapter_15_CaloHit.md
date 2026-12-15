# [E-] Chapter 15, CaloHit: technical companion

The technical companion of `doc/chapter/chapter_15_CaloHit.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6). `conddb` needs the
same environment.

What is new here and explained here: the RECO job of the book (step7: `-s RAW2DIGI,L1Reco,RECO,RECOSIM`, the event
content `FEVTDEBUGHLT`), the function `keepReco` of `python/recoKeep_cff.py`, the analyzer `plugins/RecoDump.cc` with its
configuration `common/recoDump_cfg.py`, the FWLite helpers `common/recoCommon.py`, `common/recoParams.py` and
`common/recoDisplay.py`, used by every reconstruction chapter, and the scripts `15_CaloHit/caloHits_15_CaloHit.py` and
`15_CaloHit/caloPages_15_CaloHit.py`. Explained elsewhere and only pointed to: `--era`, `--conditions`, `--geometry` in
`chapter_08_PU.md`; `--filein`, `--fileout`, `--python_filename`, `--no_exec`, `--customise_commands` in the earlier
companions (`chapter_08_PU.md`, `chapter_13_FED.md`); `-s RAW2DIGI` and the unpackers in `chapter_13_FED.md` (Step 6);
the HLT configuration and its calorimeter modules in `chapter_14_HLT.md` (Step 2).

One sample, the mixed event. The RECO file was made on 11 December 2026 (log `out/step7_RECO_15_CaloHit.log`,
18:35:34 to 18:36:12). It is the input of every later chapter: do not rerun the job (`REUSE=0`) without rerunning them.

## Overview

```mermaid
flowchart LR
  in["14_HLT/out/step6_HLT_14_HLT.root<br/>raw event (rawDataCollector), HLT products,<br/>truth (genParticles, ak4GenJets, g4SimHits, TrackingParticles)"] --> drv
  drv["cmsDriver.py step7<br/>-s RAW2DIGI,L1Reco,RECO,RECOSIM<br/>+ keepReco, hbhereco.saveInfos"] --> cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"]
  cfg --> run["cmsRun: raw2digi_step, L1Reco_step,<br/>reconstruction_step, recosim_step"]
  run --> out["out/step7_RECO_15_CaloHit.root<br/>(the RECO file of the book)"]
  out --> cont["edmDumpEventContent"] --> contt["content_15_CaloHit.txt"]
  out --> dump["common/recoDump_cfg.py<br/>RecoDump (doCalo=1, withHLT=1)"] --> dumpr["dump_15_CaloHit.root<br/>tree recoDump/cells"]
  cfg --> par["common/recoParams.py"] --> part["params_15_CaloHit.txt"]
  out --> hits["15_CaloHit/caloHits_15_CaloHit.py"]
  dumpr --> hits --> hitst["hits_15_CaloHit.txt<br/>ledger_15_CaloHit.txt"]
  out --> pages["15_CaloHit/caloPages_15_CaloHit.py"]
  dumpr --> pages --> pdf["calo_15_CaloHit.pdf + 5 PNG pages"]
  out --> next["chapters 16-24 (and through the PAT job of 24, 25-29)"]
```

One `cmsDriver.py` command writes the configuration of the RECO job, one `cmsRun` job runs it on the one event, and
the analysis reads the file: `edmDumpEventContent` lists its products, `RecoDump` writes the position and the conditions
of every calorimeter channel with a frame or a rec-hit, `recoParams.py` prints the effective parameters of the modules,
and two FWLite scripts count (`caloHits_15_CaloHit.py`) and draw (`caloPages_15_CaloHit.py`).

### How to run

    ./15_CaloHit/run_15_CaloHit.sh            # the chapter: the RECO job (kept if it exists), then the analysis

`run_15_CaloHit.sh` takes `YEAR=2025` (and from it `CONDITIONS`, `ERA`), `GEOMETRY`, `EVENT=1:1:1`, `PU=60`,
`BUNCHES=-12,3` and `PTHATMIN` (the last three only in the labels of the pages) from `common/jitjet_common.sh`; its own
variable is `REUSE=1` (keep an existing RECO file; `REUSE=0` runs the job again, under a minute); the common ones are
`RUN=0` (only write the configuration) and `ANALYZE=0` (skip the analysis). The PNG pages are always made
(`recoDisplay.py`). There is no 2024 run: the chapter runs on the 2025 settings
from the start.

### The cmsDriver.py command

Copied from the header of the generated configuration (`$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
cmsDriver.py step7 --filein file:$J/test/14_HLT/out/step6_HLT_14_HLT.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 \
  -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT \
  --fileout file:step7_RECO_15_CaloHit.root \
  --customise_commands "from JitJetSW.Journey.recoKeep_cff import keepReco; process = keepReco(process)\nprocess.hbhereco.saveInfos = True\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py --no_exec
```

The arguments new in this chapter (the others: `chapter_08_PU.md`, `chapter_13_FED.md`):

| argument | meaning |
|---|---|
| `--filein` | the HLT file of chapter 14: the raw event of chapter 13 (`rawDataCollector`, 678 FEDs), the HLT decision and products (its calorimeter rec-hits `hltEcalRecHit`, `hltHbhereco`, `hltHfreco`, `hltHoreco` among them), the truth |
| `-s RAW2DIGI,L1Reco,RECO,RECOSIM` | `Configuration/StandardSequences/python/RawToDigi_cff.py`, `L1Reco_cff.py`, `Reconstruction_cff.py`, `RecoSim_cff.py`: the unpackers, the Level-1 objects as collections, the reconstruction, the truth associations. The first part of step 3 of the 2025 RelVals: `upgradeStepDict['RecoNano']` (`Configuration/PyReleaseValidation/python/relval_steps.py`, line 4881) runs `RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO,VALIDATION:...,DQM:...` in one job; the book makes PAT in chapter 24 (step8) and NANO in chapter 29 (step9) |
| `--datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT` | `Configuration/EventContent/python/EventContent_cff.py`: the RECO collections plus the raw data, the HLT products and the simulation; it drops the intermediate products (unpacked digis, uncalibrated ECAL rec-hits, seeds, track candidates, particle-flow rec-hits and clusters) |
| `keepReco` (`python/recoKeep_cff.py`, lines 49-51) | appends `keep *_<label>_*_RECO` for the labels `LABELS` (lines 19-47): for this chapter `ecalDigis`, `ecalPreshowerDigis`, `hcalDigis`, `ecalMultiFitUncalibRecHit`, `hfprereco`; for 16 the tracker clusters and rec-hits, the seeds, candidates, tracks and classifiers of every iteration; for 17 the unsorted vertices; for 18 the muon segments and tracks, superclusters, electron seeds, GSF tracks, conversions; for 19 the particle-flow rec-hits and clusters. A list, not `keep *_*_*_RECO`: Step 1, yellow |
| `process.hbhereco.saveInfos = True` | `HBHEPhase1Reconstructor` also writes `HBHEChannelInfo` per channel it reconstructs (charge, pedestal and gain of each of the 8 samples), for the MAHI example of Step 4 |

### The cmsRun job

    cd 15_CaloHit/out
    cmsRun ../step7_RECO_15_CaloHit_cfg.py > step7_RECO_15_CaloHit.log 2>&1

`step7_RECO_15_CaloHit_cfg.py`: `cms.Process('RECO', Run3_2025)`; it loads `RawToDigi_cff`, `L1Reco_cff`,
`Reconstruction_cff`, `RecoSim_cff`; the paths are `raw2digi_step`, `L1Reco_step`, `reconstruction_step`,
`recosim_step`, `endjob_step`, `FEVTDEBUGHLToutput_step`; then the three customise lines and the standard
`customiseLogErrorHarvesterUsingOutputCommands` and `customiseEarlyDelete`. The job ran on the processor
(the log reports `AlpakaServiceSerialSync succesfully initialised`).

### The analysis of the chapter: the display and the ledger (B4)

```bash
cd 15_CaloHit/out
edmDumpEventContent step7_RECO_15_CaloHit.root > content_15_CaloHit.txt
cmsRun ../../common/recoDump_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root outputFile=dump_15_CaloHit.root \
  globalTag=auto:phase1_2025_realistic era=Run3_2025 eventsToProcess=1:1:1 doCalo=1 withHLT=1
python3 ../../common/recoParams.py ../step7_RECO_15_CaloHit_cfg.py ecalDigis ecalPreshowerDigis hcalDigis \
  ecalMultiFitUncalibRecHit ecalRecHit ecalPreshowerRecHit hbhereco hfprereco hfreco horeco > params_15_CaloHit.txt
python3 ../caloHits_15_CaloHit.py step7_RECO_15_CaloHit.root dump_15_CaloHit.root ledger_15_CaloHit.txt \
  ../../13_FED/out/ledger_13_FED.txt > hits_15_CaloHit.txt
python3 ../caloPages_15_CaloHit.py step7_RECO_15_CaloHit.root dump_15_CaloHit.root calo_15_CaloHit.pdf \
  "chapter 15: the calorimeter rec-hits|bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3"
```

- `plugins/RecoDump.cc` (configuration `common/recoDump_cfg.py`; one analyzer for the chapters 15-19, switched by
  `doCalo`, `doTracker`, `doTracks`, `doMuons`). With `doCalo=1` it writes the tree `recoDump/cells`: one row per
  calorimeter channel that has a frame or a rec-hit (offline, and HLT with `withHLT=1`), with its position
  (`CaloGeometry`: `eta`, `phi`, `x`, `y`, `z`), its ECAL constants (`adc2gev` from `EcalADCToGeVConstant`, `ic` from
  `EcalIntercalibConstants`, `lc` the laser correction at the time of the event, `status` from `EcalChannelStatus`,
  `ped12`, `pedrms12` from `EcalPedestals` at gain 12, the gain ratios `g12o6`, `g6o1`, `shape` from `EcalPulseShapes`,
  `pfthr` from `EcalPFRecHitThresholds`) or HCAL constants (`respcorr` from `HcalRespCorrs`, `gain0`, `ped0` of
  capacitor 0, `pfnoise`, `pfseed` from `HcalPFCuts`, `hstatus` from `HcalChannelQuality`, the last two with the label
  `withTopo` that the HCAL producers use).
- `common/recoParams.py <cfg> <label>...` imports the configuration and prints `dumpPython()` of each module after the
  era and the customisations (the `cpu` case of a `SwitchProducer`).
- `common/recoCommon.py`: `Event(path)` (keep the object alive while its products are used), `get(type, label)`,
  `tree_rows(file, tree)` (rows as dicts), `signal_jets(event)` (the status-23 b quarks matched to the nearest
  `ak4GenJets`), `visible_pt`, `dr`, `et`, `CALO = {1: EB, 2: EE, 3: ES, 4: HB, 5: HE, 6: HF, 7: HO}`.
- `caloHits_15_CaloHit.py` (FWLite) prints the numbers of the steps into `hits_15_CaloHit.txt` (sections 1-9: unpacking,
  multifit, ECAL to GeV and preshower, MAHI, HF and HO, offline against HLT, the signal jets, the worked examples, the
  comparison with the simulated hits of the signal) and writes `ledger_15_CaloHit.txt` (B4).
- `caloPages_15_CaloHit.py` (`common/recoDisplay.py`: the page of the C++ analyzers, a drawing pad and a text panel;
  the PNGs made from the PDF by `pdftoppm -cropbox`) draws `calo_15_CaloHit.pdf`, pages 1 `etaphi`, 2 `ecalfit`, 3 `mahi`,
  4 `bjet`, 5 `bbarjet`, and the PNGs `calo_15_CaloHit_<page>_run1_event1.png`. The chapter includes pages 2 and 3 as PDF
  (simple graphs) and `bjet`, `bbarjet`, `etaphi` as PNG (dense maps).

## Step 1: the RECO job and the unpacking

```mermaid
flowchart LR
  raw["rawDataCollector<br/>(chapter 13, 678 FEDs)"] --> ecal["ecalDigis<br/>EcalRawToDigi<br/>EventFilter/EcalRawToDigi"]
  raw --> es["ecalPreshowerDigis<br/>ESRawToDigi<br/>EventFilter/ESRawToDigi"]
  raw --> hcal["hcalDigis<br/>HcalRawToDigi<br/>EventFilter/HcalRawToDigi"]
  raw --> trk["siPixelDigis, siStripDigis, muon unpackers<br/>(chapters 16, 18)"]
  raw --> l1["L1Reco: l1extraParticles, ...<br/>(L1Reco_cff)"]
  ecal --> s2["Step 2"]
  es --> s3["Step 3"]
  hcal --> s4["Steps 4, 5"]
```

### The commands

The cmsDriver command of the Overview. Release lines: `EventFilter/EcalRawToDigi/python/EcalUnpackerData_cfi.py`
(27-41: `orderedFedList` 601 ... 654); `Configuration/StandardSequences/python/RawToDigi_cff.py` (the unpackers of
`RAW2DIGI`). The yellow box: `RecoTracker/IterativeTracking/python/InitialStep_cff.py` (322-326 `initialStepClassifier1 =
TrackMVAClassifierPrompt.clone(... GBRForestLabel = 'MVASelectorIter0_13TeV' ...)`; 344-347 `trackingPhase1.toReplaceWith(
initialStep, initialStepClassifier1.clone(GBRForestLabel = 'MVASelectorInitialStep_Phase1', ...))`; 356-360
`trackdnn.toReplaceWith(initialStep, trackTfClassifier.clone(...))`; 435-446 `InitialStepTask` still lists
`initialStepClassifier1, initialStepClassifier2, initialStepClassifier3`); `FWCore/Framework/src/EventProcessor.cc`
(416-417, the option `deleteNonConsumedUnscheduledModules`: a module of a task that nothing consumes is deleted and
never runs);
`python/recoKeep_cff.py` (4-9: the observation of 11 December 2026 and the `Tracer` check, 742 modules).

### Our analysis code

Section 1 of `hits_15_CaloHit.txt`. The effective types of the two classifiers of the yellow box:

```bash
python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py initialStep initialStepClassifier1 2>/dev/null | grep -E '^--|type|GBRForestLabel'
```

prints

```
-- initialStep
   type TrackTfClassifier
-- initialStepClassifier1
   type TrackMVAClassifierPrompt
           GBRForestLabel = cms.string('MVASelectorIter0_13TeV')
```

and the `GBRWrapperRcd` labels of the 2025 global tag do not include it:

```bash
conddb list 150X_mcRun3_2025_realistic_v1 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -c 'GBRWrapperRcd'
conddb list 150X_mcRun3_2025_realistic_v1 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -c 'MVASelectorIter0_13TeV'
```

print 38 and 0: none of the 38 `GBRWrapperRcd` entries of the global tag carries the label `MVASelectorIter0_13TeV`.

## Step 2: ECAL, the amplitude of a pulse (multifit)

```mermaid
flowchart LR
  d["ecalDigis:ebDigis, eeDigis<br/>(Step 1)"] --> mf["ecalMultiFitUncalibRecHit<br/>EcalUncalibRecHitProducer<br/>+ EcalUncalibRecHitWorkerMultiFit<br/>RecoLocalCalo/EcalRecProducers"]
  gt["EcalPulseShapes, EcalPulseCovariances,<br/>EcalSamplesCorrelation, EcalPedestals,<br/>EcalTimeCalibConstants, EcalTimeOffsetConstant (:CC)"] --> mf
  mf --> u["EcalUncalibRecHitsEB, EcalUncalibRecHitsEE<br/>amplitude, outOfTimeAmplitude(bx), chi2, jitter"]
  u --> s3["ecalRecHit (Step 3)"]
```

### The commands

Nothing new on the command line. Release lines: `RecoLocalCalo/EcalRecProducers/python/ecalMultiFitUncalibRecHit_cfi.py`
(6 the comment "use CC timing method for Run3 and Phase 2 (carried over from Run3 era)", 8-20 `ecal_cctiming.toModify`:
`crossCorrelationMethod`, `EBtimeNconst = 25.5`, `EBtimeConstantTerm = 0.85`, the four barrel out-of-time thresholds 3.0
and 12.0, `timeCalibTag = timeOffsetTag = ':CC'`); `Configuration/Eras/python/Era_Run3_2025_cff.py` (8, 10: `ecal_cctiming`
in the chain); the effective values in `params_15_CaloHit.txt`, section `ecalMultiFitUncalibRecHit`: `activeBXs = -5..4`,
`dynamicPedestalsEB/EE = False`, `timealgo = 'crossCorrelationMethod'`, `amplitudeThresholdEB/EE = 10`,
`outOfTimeThresholdGain12pEB = 3.0`, `outOfTimeThresholdGain61pEB = 12.0`, the endcap ones 1000.

### Our analysis code

Sections 2 and 8 of `hits_15_CaloHit.txt`. The templates of the reconstruction against the pulse shape of the
digitiser:

```bash
python3 - 15_CaloHit/out/dump_15_CaloHit.root EcalSimPulseShapePhaseI <<'EOF'
import sys, re, subprocess, collections
sys.path.insert(0, 'common')
import recoCommon as rc
# the reconstruction template of every crystal with a frame (EcalPulseShapes, written by RecoDump into the dump tree)
seen = collections.defaultdict(collections.Counter)
for r in rc.tree_rows(sys.argv[1], 'cells'):
    if r['subdet'] in (1, 2): seen[rc.CALO[r['subdet']]][tuple(round(x, 4) for x in r['shape'])] += 1
# the pulse shape of the digitiser (EcalSimPulseShapePhaseI, 1 ns steps), sampled every 25 ns from 2 samples before its peak
iovs = subprocess.run(['conddb', 'list', sys.argv[2]], capture_output=True, text=True).stdout
h = re.findall(r'\b[0-9a-f]{40}\b', iovs)[-1]
xml = subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
for sub, key in (('EB', 'barrel-shape'), ('EE', 'endcap-shape')):
    sim = [float(x) for x in re.findall(r'<item>([^<]+)</item>', re.search(r'<%s>(.*?)</%s>' % (key, key), xml, re.S).group(1))]
    pk = max(range(len(sim)), key=lambda i: sim[i])
    s = [sim[pk + 25 * (k - 2)] / sim[pk] for k in range(12)]
    for t, n in seen[sub].items():
        print('%s template (EcalPulseShapes, %d crystals): %s' % (sub, n, ' '.join('%.4f' % x for x in t)))
        print('%s digitiser shape (%s %s, peak at %d ns): %s' % (sub, sys.argv[2], h[:8], pk, ' '.join('%.4f' % x for x in s)))
        print('   largest difference: %.4f of the peak' % max(abs(a - b) for a, b in zip(t, s)))
EOF
```

prints

```
EB template (EcalPulseShapes, 766 crystals): 0.0114 0.7582 1.0000 0.8877 0.6735 0.4743 0.3196 0.2151 0.1475 0.1011 0.0693 0.0475
EB digitiser shape (EcalSimPulseShapePhaseI a7df9019, peak at 135 ns): 0.0149 0.7742 1.0000 0.8821 0.6676 0.4696 0.3161 0.2133 0.1462 0.1002 0.0687 0.0471
   largest difference: 0.0160 of the peak
EE template (EcalPulseShapes, 623 crystals): 0.1164 0.7562 1.0000 0.8972 0.6868 0.4915 0.3441 0.2457 0.1741 0.1234 0.0874 0.0620
EE digitiser shape (EcalSimPulseShapePhaseI a7df9019, peak at 148 ns): 0.1172 0.7572 1.0000 0.8966 0.6861 0.4907 0.3433 0.2455 0.1740 0.1233 0.0873 0.0619
   largest difference: 0.0010 of the peak
```

## Step 3: ECAL, from ADC counts to GeV, and the preshower

```mermaid
flowchart LR
  u["ecalMultiFitUncalibRecHit<br/>(Step 2)"] --> rh["ecalRecHit<br/>EcalRecHitProducer<br/>+ EcalRecHitWorkerSimple<br/>RecoLocalCalo/EcalRecProducers"]
  gt["EcalADCToGeVConstant, EcalIntercalibConstants,<br/>EcalLaserAPDPNRatios, EcalChannelStatus"] --> rh
  ids["ecalDetIdToBeRecovered<br/>EcalDetIdToBeRecoveredProducer<br/>(SR flags, integrity, status 10-14)"] --> rec["EcalRecHitWorkerRecover<br/>(inside ecalRecHit)"]
  rh --> rec
  rec --> out["ecalRecHit:EcalRecHitsEB, EcalRecHitsEE"]
  es["ecalPreshowerDigis (Step 1)"] --> esr["ecalPreshowerRecHit<br/>ESRecHitProducer + ESRecHitSimAlgo<br/>RecoLocalCalo/EcalRecProducers, EcalRecAlgos"] --> eso["ecalPreshowerRecHit:EcalRecHitsES"]
```

### The commands

Nothing new on the command line. Release lines: `RecoLocalCalo/EcalRecProducers/python/ecalRecHit_cfi.py` (12-21
`ChannelStatusToBeExcluded`; 102-107 `ecal_cctiming`; 117-126 `phase2_ecal_devel`: no EE input, `killDeadChannels`
and recovery off); `RecoLocalCalo/EcalRecProducers/plugins/EcalRecHitWorkerSimple.cc` (148-152 an excluded status gives
no rec-hit; 199-210 the rec-hit is made with `icalconst * lasercalib` and flagged `kPoorCalib` outside
`EB/EELaserMIN/MAX`); `EcalDetIdToBeRecoveredProducer.cc` (187-235 the regions read in full, `SRF_FULL` or
`SRF_FORCED_MASK`; 265-284 status 10-12 single-channel, 13-14 tower recovery, only there); `EcalRecHitWorkerRecover.cc`
(177-185: with `killDeadChannels` and no recovery of an isolated channel, "insert trivial rechit with kDead flag", of zero
energy). The digitiser:
`SimCalorimetry/EcalSimProducers/src/EcalDigiProducer.cc` (505 `EcalIntercalibConstantsMC`, 530 `EcalADCToGeVConstant`,
557 and 563 `scale = agc x gain12 x MAXADC x s25notCont`, 569 `setFullScaleEnergy`),
`SimCalorimetry/EcalSimProducers/python/ecalNotContainmentSim_cff.py` (18 `EBs25notContainment = 0.9675`, 20
`EEs25notContainment = 0.968`). The effective `ecalRecHit` in `params_15_CaloHit.txt`: `EBLaserMIN/MAX = 0.5/3.0`,
`EELaserMIN/MAX = 0.5/8.0`, `killDeadChannels = True`, `recoverEBFE/EEFE = True`, `recoverEB/EEIsolatedChannels =
False`; `ecalPreshowerRecHit`: `ESRecoAlgo = 0` (`ESRecHitSimAlgo`). The yellow box:
`RecoLocalCalo/EcalRecAlgos/python/EcalSeverityLevelESProducer_cfi.py` (22 `kProblematic = ['kPoorReco', 'kPoorCalib',
'kNoisy', 'kSaturated']`); `RecoLocalCalo/CaloTowersCreator/python/calotowermaker_cfi.py` (52 `EEThreshold = 0.3`, 107
`EcalRecHitSeveritiesToBeExcluded = ['kTime', 'kWeird', 'kBad']`; the same values in the effective `towerMaker`,
`python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py towerMaker`).

### Our analysis code

Sections 3, 8 and 9 of `hits_15_CaloHit.txt`. The endcap rec-hits flagged `kPoorCalib`, and the selective-readout flag
of the towers of the barrel frames without a rec-hit:

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys, statistics, ROOT
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event(sys.argv[1])
cells = {r['detid']: r for r in rc.tree_rows(sys.argv[2], 'cells')}
T = 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >'
med = statistics.median
# the endcap rec-hits flagged kPoorCalib (bit 5: laser correction above EELaserMAX = 8) against the other endcap rec-hits
ee = ev.get(T % ('EcalRecHit', 'EcalRecHit'), ('ecalRecHit', 'EcalRecHitsEE'))
amp = {u.id().rawId(): u.amplitude() for u in ev.get(T % ('EcalUncalibratedRecHit', 'EcalUncalibratedRecHit'), ('ecalMultiFitUncalibRecHit', 'EcalUncalibRecHitsEE'))}
for name, hits in (('kPoorCalib', [r for r in ee if r.checkFlag(5)]), ('other EE', [r for r in ee if not r.checkFlag(5)])):
    c = [cells[r.id().rawId()] for r in hits]
    gev = [x['adc2gev'] * x['ic'] * x['lc'] for x in c]
    a3 = [(r, x) for r, x in zip(hits, c) if r.energy() > 0.3]   # EEThreshold of the calorimeter towers (towerMaker)
    print('%-10s %3d rec-hits, %.1f GeV of %.1f (E_T %.1f); |eta| %.2f-%.2f; laser %.1f-%.1f; GeV per ADC count %.2f-%.2f (median %.2f);'
          % (name, len(hits), sum(r.energy() for r in hits), sum(r.energy() for r in ee), sum(rc.et(r.energy(), x['eta']) for r, x in zip(hits, c)),
             min(abs(x['eta']) for x in c), max(abs(x['eta']) for x in c), min(x['lc'] for x in c), max(x['lc'] for x in c), min(gev), max(gev), med(gev)))
    print('   multifit amplitude median %.2f, max %.1f ADC counts; pedestal rms median %.2f counts; noise (rms x GeV per count) median %.2f GeV, max %.2f GeV;'
          % (med(amp[r.id().rawId()] for r in hits), max(amp[r.id().rawId()] for r in hits), med(x['pedrms12'] for x in c),
             med(x['pedrms12'] * g for x, g in zip(c, gev)), max(x['pedrms12'] * g for x, g in zip(c, gev))))
    print('   above 0.3 GeV: %d, %.1f GeV (E_T %.1f); above their ECAL PF threshold (median %.1f GeV): %d'
          % (len(a3), sum(r.energy() for r, _ in a3), sum(rc.et(r.energy(), x['eta']) for r, x in a3), med(x['pfthr'] for x in c),
             sum(r.energy() > x['pfthr'] for r, x in zip(hits, c))))
# the barrel frames without a rec-hit: channel status and the selective-readout flag of their trigger tower (1 = ZS, 3 = full)
srf = {f.id().rawId(): f.value() for f in ev.get(T % ('EBSrFlag', 'EBSrFlag'), 'ecalDigis')}
ebd = ev.get('EBDigiCollection', ('ecalDigis', 'ebDigis'))
have = {r.id().rawId() for r in ev.get(T % ('EcalRecHit', 'EcalRecHit'), ('ecalRecHit', 'EcalRecHitsEB'))}
for i in range(ebd.size()):
    d = ebd[i].id()
    if d not in have:
        e = ROOT.EBDetId(d)
        print('EB frame without a rec-hit (%d,%d): channel status %d, its tower (%d,%d) SR flag %d'
              % (e.ieta(), e.iphi(), cells[d]['status'], e.tower().ieta(), e.tower().iphi(), srf[e.tower().rawId()]))
EOF
```

prints

```
kPoorCalib 104 rec-hits, 157.3 GeV of 439.5 (E_T 23.2); |eta| 2.31-2.93; laser 8.1-103.3; GeV per ADC count 0.38-4.69 (median 1.19);
   multifit amplitude median 0.22, max 11.4 ADC counts; pedestal rms median 1.93 counts; noise (rms x GeV per count) median 2.30 GeV, max 9.07 GeV;
   above 0.3 GeV: 51, 156.6 GeV (E_T 23.1); above their ECAL PF threshold (median 7.9 GeV): 0
other EE   519 rec-hits, 282.2 GeV of 439.5 (E_T 86.3); |eta| 1.49-2.57; laser 1.2-8.0; GeV per ADC count 0.05-0.84 (median 0.12);
   multifit amplitude median 1.22, max 106.8 ADC counts; pedestal rms median 1.98 counts; noise (rms x GeV per count) median 0.24 GeV, max 1.74 GeV;
   above 0.3 GeV: 203, 264.1 GeV (E_T 79.7); above their ECAL PF threshold (median 0.8 GeV): 80
EB frame without a rec-hit (-24,127): channel status 3, its tower (-5,24) SR flag 3
EB frame without a rec-hit (-54,126): channel status 13, its tower (-11,24) SR flag 1
EB frame without a rec-hit (-54,130): channel status 13, its tower (-11,24) SR flag 1
EB frame without a rec-hit (-68,174): channel status 14, its tower (-14,33) SR flag 1
EB frame without a rec-hit (23,216): channel status 1, its tower (5,42) SR flag 3
EB frame without a rec-hit (54,188): channel status 3, its tower (11,36) SR flag 3
EB frame without a rec-hit (82,167): channel status 13, its tower (17,32) SR flag 1
```

## Step 4: the HCAL barrel and endcap (MAHI)

```mermaid
flowchart LR
  d["hcalDigis (QIE11)<br/>(Step 1)"] --> r["hbhereco<br/>HBHEPhase1Reconstructor<br/>+ SimpleHBHEPhase1Algo (MAHI, M0)<br/>RecoLocalCalo/HcalRecProducers, HcalRecAlgos"]
  gt["HcalRecoParams, HcalGains, HcalPedestals,<br/>HcalRespCorrs, HcalChannelQuality<br/>(HcalChannelPropertiesEP)"] --> r
  r --> rh["hbhereco: HBHERecHit<br/>energy (MAHI), eraw (M0), eaux, chi2"]
  r --> ci["hbhereco: HBHEChannelInfo<br/>(saveInfos = True)"]
```

### The commands

Nothing new on the command line. Release lines: `RecoLocalCalo/HcalRecProducers/python/HBHEMahiParameters_cfi.py` (12
`activeBXs = -3..4`, 9 `dynamicPed = False`, 10 `ts4Thresh = 0.0`, 22 `(run3_HB & run2_HE_2017).toModify(...,
chiSqSwitch = -1)`); `RecoLocalCalo/HcalRecProducers/src/HBHEPhase1Reconstructor.cc` (485-487: "Check if the database tells
us to drop this channel", `taggedBadByDb`); `CalibCalorimetry/HcalPlugins/src/HcalHardcodeCalibrations.cc` (598-602 the comment "removal of
(non-instrumented) layer "-1"("nose") = depth 1 from Upgrade HE, either from (i) HEP17 sector in 2017 or (ii) the entire
HE rin=18 from 2018 through Run 3", 615-619 status `0x8002`); `CondFormats/HcalObjects/interface/HcalChannelStatus.h`
(bit 1 `HcalCellMask`, bit 15 `HcalCellTrigMask`). The effective `hbhereco` in `params_15_CaloHit.txt`: `algorithm`
`SimpleHBHEPhase1Algo`, `activeBXs = -3..4`, `chiSqSwitch = -1`, `dynamicPed = False`, `applyTimeSlew = True`,
`samplesToAdd = 2`, `correctionPhaseNS = 6.0`, `useMahi = True`, `useM2 = useM3 = False`, `use8ts = True`,
`dropZSmarkedPassed = True`, `saveInfos = True`. The simulation does not read the channel quality:
`grep -l ChannelQuality` over `SimCalorimetry/HcalSimAlgos`, `SimCalorimetry/HcalSimProducers` and
`SimCalorimetry/HcalZeroSuppressionProducers` finds no file.

### Our analysis code

Sections 4 and 8 of `hits_15_CaloHit.txt`. The HE frames without a rec-hit, the response corrections and particle-flow
thresholds by depth, the $b$ jet in HB and HE, the cells only the offline writes:

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys, collections, statistics
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event(sys.argv[1])
cells = {r['detid']: r for r in rc.tree_rows(sys.argv[2], 'cells')}
T = 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >' % ('HBHERecHit', 'HBHERecHit')
bj = rc.signal_jets(ev)['b']
hbhe = ev.get(T, 'hbhereco')
# the HE frames without a rec-hit: their status word, where they are, how many in the cone of the b jet
q11 = ev.get('HcalDataFrameContainer<QIE11DataFrame>', 'hcalDigis')
hid = {h.id().rawId() for h in hbhe}
masked = [q11[i].id() for i in range(q11.size()) if q11[i].id() not in hid]
inb = [m for m in masked if rc.dr(cells[m]['eta'], cells[m]['phi'], bj.eta(), bj.phi()) < 0.4]
print('HE frames without a rec-hit: %d at |ieta| %s depth %s, status %s; within Delta R < 0.4 of the b jet: %d (ieta %s)' % (
    len(masked), sorted({abs(cells[m]['ieta']) for m in masked}), sorted({cells[m]['depth'] for m in masked}),
    sorted({hex(cells[m]['hstatus']) for m in masked}), len(inb), sorted({cells[m]['ieta'] for m in inb})))
# the response correction (HcalRespCorrs) and the PF thresholds (HcalPFCuts) of the cells with a rec-hit, by depth
for sub in (4, 5):
    for dep in range(1, 8):
        rows = [cells[h.id().rawId()] for h in hbhe if cells[h.id().rawId()]['subdet'] == sub and cells[h.id().rawId()]['depth'] == dep]
        if rows:
            rcs = [r['respcorr'] for r in rows]
            print('%s depth %d: %4d rec-hits, respcorr %.3f-%.3f (median %.3f); HcalPFCuts noise %s seed %s' % (
                rc.CALO[sub], dep, len(rows), min(rcs), max(rcs), statistics.median(rcs),
                dict(collections.Counter(round(r['pfnoise'], 3) for r in rows)), dict(collections.Counter(round(r['pfseed'], 3) for r in rows))))
# the E_T of the HB and HE rec-hits within Delta R < 0.4 of the b jet (the ledger table splits HBHE so)
for sub in (4, 5):
    cone = [(h, cells[h.id().rawId()]) for h in hbhe if cells[h.id().rawId()]['subdet'] == sub]
    cone = [(h, c) for h, c in cone if rc.dr(c['eta'], c['phi'], bj.eta(), bj.phi()) < 0.4]
    print('b jet, %s rec-hits within Delta R < 0.4: %d, E_T %.1f GeV' % (rc.CALO[sub], len(cone), sum(rc.et(h.energy(), c['eta']) for h, c in cone)))
# offline against HLT: the cells only the offline has
hlt = {h.id().rawId() for h in ev.get(T, 'hltHbhereco')}
only = [h for h in hbhe if h.id().rawId() not in hlt]
print('only offline: %d rec-hits, E == 0 for %d; offline rec-hits with E == 0: %d' % (len(only), sum(h.energy() == 0 for h in only), sum(h.energy() == 0 for h in hbhe)))
EOF
```

prints

```
HE frames without a rec-hit: 109 at |ieta| [18] depth [1], status ['0x8002']; within Delta R < 0.4 of the b jet: 9 (ieta [-18])
HB depth 1:  610 rec-hits, respcorr 1.546-2.210 (median 1.607); HcalPFCuts noise {0.6: 581, 1.2: 29} seed {1.0: 581, 1.5: 29}
HB depth 2:  719 rec-hits, respcorr 0.967-1.171 (median 0.991); HcalPFCuts noise {0.4: 719} seed {0.6: 719}
HB depth 3:  614 rec-hits, respcorr 0.904-0.954 (median 0.945); HcalPFCuts noise {0.4: 614} seed {0.6: 614}
HB depth 4:  575 rec-hits, respcorr 1.099-1.318 (median 1.171); HcalPFCuts noise {0.5: 575} seed {0.8: 575}
HE depth 1:  880 rec-hits, respcorr 0.329-0.757 (median 0.649); HcalPFCuts noise {0.2: 880} seed {0.3: 880}
HE depth 2: 1024 rec-hits, respcorr 0.476-1.078 (median 0.952); HcalPFCuts noise {0.5: 120, 0.3: 904} seed {0.8: 120, 0.5: 904}
HE depth 3:  846 rec-hits, respcorr 0.978-1.015 (median 1.000); HcalPFCuts noise {0.5: 83, 0.3: 763} seed {0.8: 83, 0.5: 763}
HE depth 4:  656 rec-hits, respcorr 0.983-1.091 (median 0.991); HcalPFCuts noise {0.5: 89, 0.3: 567} seed {0.8: 89, 0.5: 567}
HE depth 5:  517 rec-hits, respcorr 0.979-1.157 (median 0.986); HcalPFCuts noise {0.3: 517} seed {0.5: 517}
HE depth 6:  381 rec-hits, respcorr 0.991-1.257 (median 1.228); HcalPFCuts noise {0.3: 381} seed {0.5: 381}
HE depth 7:  144 rec-hits, respcorr 1.231-1.231 (median 1.231); HcalPFCuts noise {0.3: 144} seed {0.5: 144}
b jet, HB rec-hits within Delta R < 0.4: 20, E_T 3.9 GeV
b jet, HE rec-hits within Delta R < 0.4: 122, E_T 31.3 GeV
only offline: 366 rec-hits, E == 0 for 366; offline rec-hits with E == 0: 1110
```

The channel status of the 2025 payload:

```bash
python3 - HcalChannelQuality_2021_v1.0_mc <<'EOF'
import sys, re, subprocess, collections, ROOT
# the HCAL channel status of the 2025 global tag: status words per subdetector, and where the non-zero ones are
iovs = subprocess.run(['conddb', 'list', sys.argv[1]], capture_output=True, text=True).stdout
h = re.findall(r'\b[0-9a-f]{40}\b', iovs)[-1]
xml = subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
for sub in ('HB', 'HE', 'HO', 'HF'):
    block = re.search(r'<%scontainer.*?</%scontainer>' % (sub, sub), xml, re.S).group(0)
    items = [(int(i), int(s)) for i, s in re.findall(r'<mId>(\d+)</mId>\s*<mStatus>(\d+)</mStatus>', block)]
    words = collections.Counter(s for _, s in items)
    where = collections.Counter((abs(ROOT.HcalDetId(i).ieta()), ROOT.HcalDetId(i).depth()) for i, s in items if s)
    print('%s %s: %d channels, status words %s; non-zero at (|ieta|, depth) %s' % (sys.argv[1], sub, len(items),
          {hex(k): v for k, v in words.items()}, dict(where)))
EOF
```

prints

```
HcalChannelQuality_2021_v1.0_mc HB: 9216 channels, status words {'0x0': 9216}; non-zero at (|ieta|, depth) {}
HcalChannelQuality_2021_v1.0_mc HE: 14112 channels, status words {'0x0': 13968, '0x8002': 144}; non-zero at (|ieta|, depth) {(18, 1): 144}
HcalChannelQuality_2021_v1.0_mc HO: 2160 channels, status words {'0x0': 2160}; non-zero at (|ieta|, depth) {}
HcalChannelQuality_2021_v1.0_mc HF: 7488 channels, status words {'0x0': 7488}; non-zero at (|ieta|, depth) {}
```

The 109 HE frames without a rec-hit are at `ieta = -18` (56) and `+18` (53) (the V1 companion; the block above gives
the 9 of them within the cone of the $b$ jet).

## Step 5: HF and HO, no fit

```mermaid
flowchart LR
  d["hcalDigis (QIE10, HO)<br/>(Step 1)"] --> pre["hfprereco<br/>HFPreReconstructor<br/>RecoLocalCalo/HcalRecProducers"]
  pre --> hf["hfreco<br/>HFPhase1Reconstructor<br/>+ HFFlexibleTimeCheck<br/>RecoLocalCalo/HcalRecProducers, HcalRecAlgos"]
  gt["HcalGains, HcalRespCorrs, HcalChannelQuality,<br/>HFPhase1PMTParams"] --> hf
  hf --> hfo["hfreco: HFRecHit<br/>energy, time (TDC), flags"]
  d --> ho["horeco<br/>HcalHitReconstructor<br/>RecoLocalCalo/HcalRecProducers"] --> hoo["horeco: HORecHit"]
```

### The commands

Nothing new on the command line. Release lines: `RecoLocalCalo/HcalRecProducers/python/HFPhase1Reconstructor_cfi.py`
(4-10 `_slopes_S9S1_run1`, `_coeffs`, `_slopes_S9S1_run2`; 19 `useChannelQualityFromDB = True`; 29 `HFFlexibleTimeCheck`;
31-33 "Timing cuts: pass everything for now", `tlimits = (-1000, 1000, -1000, 1000)`; 37-51 `energyWeights`; 170-171
"As of March 2010, the R threshold is a simple fixed value: R>0.98, with separate params for |ieta|=29"; 176 `short_R =
0.8`; 187 `long_R = 0.98`; 199 `long_R_29 = 0.8  # should move from 0.98 to 0.8?`);
`DataFormats/METReco/interface/HcalPhase1FlagLabels.h` (the flag bits: 0 `HFLongShort`, 3 `HFS8S1Ratio`, 4 `HFPET`, 5
`HFSignalAsymmetry`, 6 `HFAnomalousHit`, 20 `TimingFromTDC`). The effective modules in `params_15_CaloHit.txt`:
`hfprereco.sumAllTimeSlices = False`; `hfreco.algorithm.Class = 'HFFlexibleTimeCheck'`, `tlimits` as above,
`setNoiseFlags = True`; `horeco.recoParamsFromDB = True`.

### Our analysis code

Sections 5 and 8 of `hits_15_CaloHit.txt`. The times of the HF rec-hits, and those below zero:

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event(sys.argv[1])
cells = {r['detid']: r for r in rc.tree_rows(sys.argv[2], 'cells')}
hf = ev.get('edm::SortedCollection<HFRecHit,edm::StrictWeakOrdering<HFRecHit> >', 'hfreco')
# the time of the HF rec-hits: from the TDC of the QIE10 when flag bit 20 (TimingFromTDC) is set
tdc = sorted(h.time() for h in hf if h.flagField(20, 1))
print('HF: %d rec-hits with a TDC time, from %.1f to %.1f ns (median %.1f); %d without, time %s' % (
    len(tdc), tdc[0], tdc[-1], tdc[len(tdc) // 2], hf.size() - len(tdc), sorted({round(h.time(), 1) for h in hf if not h.flagField(20, 1)})))
for lo, hi in ((0, 5), (5, 10), (10, 15), (15, 20)):
    s = [h for h in hf if h.flagField(20, 1) and lo <= h.time() < hi]
    print('   time in [%g, %g) ns: %4d rec-hits, %.1f GeV' % (lo, hi, len(s), sum(h.energy() for h in s)))
# no fit, no positivity: the rec-hits below zero (one sample minus its pedestal)
neg = [h for h in hf if h.energy() < 0]
print('HF rec-hits with E < 0: %d, %.1f GeV in all (E_T %.1f); the most negative %.2f GeV' % (len(neg), sum(h.energy() for h in neg),
      sum(rc.et(h.energy(), cells[h.id().rawId()]['eta']) for h in neg), min(h.energy() for h in neg)))
EOF
```

prints

```
HF: 1368 rec-hits with a TDC time, from 0.0 to 16.0 ns (median 7.4); 360 without, time [-100.0]
   time in [0, 5) ns:   30 rec-hits, 4199.4 GeV
   time in [5, 10) ns: 1312 rec-hits, 35609.8 GeV
   time in [10, 15) ns:   25 rec-hits, 127.2 GeV
   time in [15, 20) ns:    1 rec-hits, 4.5 GeV
HF rec-hits with E < 0: 96, -43.5 GeV in all (E_T -4.0); the most negative -1.55 GeV
```

## Step 6: the offline and the HLT rec-hits

```mermaid
flowchart LR
  raw["rawDataCollector"] --> off["offline: ecalDigis -> ecalMultiFitUncalibRecHit -> ecalRecHit<br/>hcalDigis -> hbhereco, hfprereco -> hfreco, horeco"]
  raw --> hlt["HLT (chapter 14): hltEcalDigisSoA -> hltEcalUncalibRecHitSoA (EcalUncalibRecHitProducerPortable@alpaka)<br/>-> hltEcalUncalibRecHit -> hltEcalRecHit (EcalRecHitProducer)<br/>hltHcalDigis -> hltHbheRecoSoA (HBHERecHitProducerPortable@alpaka) -> hltHbhereco (HcalRecHitSoAToLegacy)<br/>hltHfprereco -> hltHfreco, hltHoreco"]
  off --> cmp["caloHits_15_CaloHit.py section 6:<br/>matched by detector id"]
  hlt --> cmp
```

### The commands

Nothing new. Release lines: `HLTrigger/Configuration/python/HLT_GRun_cff.py` (the menu of chapter 14,
`chapter_14_HLT.md`): 6668 `hltEcalUncalibRecHitSoA`, 6699 `hltEcalUncalibRecHit`, 6722
`hltEcalRecHit`, 6727 `ChannelStatusToBeExcluded = ()`, 6728 `killDeadChannels = True`, 7454 `hltHbheRecoSoA`, 7464
`useEffectivePedestals = True`, 7468 `ts4Thresh = 0.0`, 7477 `hltHbhereco`, 7480 `hltHfprereco`, 7488 `hltHfreco`, 7548
`hltHoreco`; `RecoLocalCalo/HcalRecProducers/plugins/alpaka/Mahi.dev.cc` (614-617 a cell whose status / 32770 is non-zero
gets `chi2 = -9999`; 619-623 "check as in cpu version if mahi is not needed": `if (not(energym0_per_ts_gain0 >
ts4Thresh)) chi2 = -9999`); `RecoLocalCalo/HcalRecProducers/src/HcalRecHitSoAToLegacy.cc` (52-54 "skip bad channels",
`if (rechit.chi2() < 0)`).

### Our analysis code

Section 6 of `hits_15_CaloHit.txt`; the cells only the offline writes: the last line of the Step 4 block. With the
offline pedestals of `HBHEChannelInfo`, the charge minus pedestal of the sample of our crossing is not positive for 62
of the 366 cells (a check run once on 13 December 2026, not kept as a block): the HLT computes its threshold with the
effective pedestals, so the cell-by-cell cause of the other 304 is not reproduced here; the mechanism of the .tex is the
code above.

## The output file

`edmDumpEventContent file:15_CaloHit/out/step7_RECO_15_CaloHit.root` (`out/content_15_CaloHit.txt`; 56.6 MB for one
event). Copied from the input: everything of the HLT file of chapter 14 (3063 products of `HLT`, 67 of `DIGI`, 50 of
`L1`, 36 of `SIMFULL`, 12 of `DIGI2RAW`, 5 of `GEN`, 2 of `MIX`, 1 of `GENJET`). New: 866 products of the process
`RECO`, read by chapters 16-24. Those of this chapter, with the compressed size for our event (block below):

| product (type, label, instance) | what it is | kB |
|---|---|---|
| `HBHEChannelInfosSorted hbhereco` | the input of MAHI per channel (`saveInfos`): 6966 (H section 4) | 750.3 |
| `HBHERecHitsSorted hbhereco` | the HB and HE rec-hits: 2518 + 4448 (energy, `eraw` = M0, `eaux`, `chi2`, time) | 170.7 |
| `EcalRecHitsSorted ecalPreshowerRecHit:EcalRecHitsES` | the preshower rec-hits: 18 287 | 164.2 |
| `ESDigiCollection ecalPreshowerDigis` | the unpacked preshower digis (`keepReco`) | 122.1 |
| `QIE11DataFrameHcalDataFrameContainer hcalDigis`, `QIE10...` | the unpacked HCAL frames: 7075, 3456 (`keepReco`) | 120.6, 30.5 |
| `HFPreRecHitsSorted hfprereco` | the HF anode pairs: 1728 (`keepReco`) | 61.6 |
| `EcalUncalibratedRecHitsSorted ecalMultiFitUncalibRecHit:EcalUncalibRecHitsEB/EE` | the multifit amplitudes: 766, 623 (`keepReco`) | 24.7, 20.5 |
| `HFRecHitsSorted hfreco` | the HF rec-hits: 1728 | 23.4 |
| `HcalTriggerPrimitiveDigisSorted hcalDigis`, `EcalTriggerPrimitiveDigisSorted ecalDigis:EcalTriggerPrimitives` | the trigger primitives read back from the raw data | 10.0, 5.8 |
| `EBDigiCollection ecalDigis:ebDigis`, `EEDigiCollection ecalDigis:eeDigis` | the unpacked ECAL frames: 766, 623 (`keepReco`) | 8.1, 6.0 |
| `EcalRecHitsSorted ecalRecHit:EcalRecHitsEB/EE` | the ECAL rec-hits: 759, 623 | 8.0, 6.9 |
| `EBSrFlagsSorted ecalDigis` and the other products of `ecalDigis`, `ecalPreshowerDigis` | SR flags, headers, integrity errors | below 3 each |
| `HORecHitsSorted horeco` | the HO rec-hits: 11 | below 1 |

`FEVTDEBUGHLT` alone keeps `ecalRecHit`, `ecalPreshowerRecHit`, `hbhereco`, `hfreco`, `horeco`; `keepReco` adds the
digis, the uncalibrated rec-hits and `hfprereco`. The sizes:

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, os, ROOT
# the products of the RECO job: how many, and the compressed size of those of chapter 15 (the calorimeter labels)
tf = ROOT.TFile.Open(sys.argv[1]); t = tf.Get('Events')
br = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches()]
reco = [r for r in br if r[1].endswith('_RECO.')]
print('%s: %d bytes on disk, %d products, %d of them RECO (%.1f kB compressed)' % (os.path.basename(sys.argv[1]), os.path.getsize(sys.argv[1]), len(br), len(reco), sum(r[0] for r in reco)))
labels = ('_ecalDigis_', '_ecalPreshowerDigis_', '_hcalDigis_', '_ecalMultiFitUncalibRecHit_', '_ecalRecHit_', '_ecalPreshowerRecHit_', '_hbhereco_', '_hfprereco_', '_hfreco_', '_horeco_')
ours = sorted((r for r in reco if any(l in r[1] for l in labels)), reverse=True)
print('chapter-15 labels: %d products, %.1f kB' % (len(ours), sum(r[0] for r in ours)))
for kb, n in ours:
    if kb > 1.0: print('  %8.1f kB  %s' % (kb, n))
EOF
```

prints

```
step7_RECO_15_CaloHit.root: 56568151 bytes on disk, 4106 products, 866 of them RECO (17235.1 kB compressed)
chapter-15 labels: 51 products, 1552.2 kB
     750.3 kB  HBHEChannelInfosSorted_hbhereco__RECO.
     170.7 kB  HBHERecHitsSorted_hbhereco__RECO.
     164.2 kB  EcalRecHitsSorted_ecalPreshowerRecHit_EcalRecHitsES_RECO.
     122.1 kB  ESDigiCollection_ecalPreshowerDigis__RECO.
     120.6 kB  QIE11DataFrameHcalDataFrameContainer_hcalDigis__RECO.
      61.6 kB  HFPreRecHitsSorted_hfprereco__RECO.
      30.5 kB  QIE10DataFrameHcalDataFrameContainer_hcalDigis__RECO.
      24.7 kB  EcalUncalibratedRecHitsSorted_ecalMultiFitUncalibRecHit_EcalUncalibRecHitsEB_RECO.
      23.4 kB  HFRecHitsSorted_hfreco__RECO.
      20.5 kB  EcalUncalibratedRecHitsSorted_ecalMultiFitUncalibRecHit_EcalUncalibRecHitsEE_RECO.
      10.0 kB  HcalTriggerPrimitiveDigisSorted_hcalDigis__RECO.
       8.1 kB  EBDigiCollection_ecalDigis_ebDigis_RECO.
       8.0 kB  EcalRecHitsSorted_ecalRecHit_EcalRecHitsEB_RECO.
       6.9 kB  EcalRecHitsSorted_ecalRecHit_EcalRecHitsEE_RECO.
       6.0 kB  EEDigiCollection_ecalDigis_eeDigis_RECO.
       5.8 kB  EcalTriggerPrimitiveDigisSorted_ecalDigis_EcalTriggerPrimitives_RECO.
       2.6 kB  ESKCHIPBlocksSorted_ecalPreshowerDigis__RECO.
       2.6 kB  EBSrFlagsSorted_ecalDigis__RECO.
       2.6 kB  EcalDCCHeaderBlocksSorted_ecalDigis__RECO.
```

## The numbers

The files: `15_CaloHit/out/hits_15_CaloHit.txt` (H, with its section number), `15_CaloHit/out/ledger_15_CaloHit.txt`
(L), `15_CaloHit/out/params_15_CaloHit.txt` (P); the blocks of the steps above; the earlier chapters where named. The
payloads of the two global tags and their insertion dates:

```bash
python3 - 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1 <<'EOF'
import sys, re, subprocess
# the calorimeter payloads of chapter 15 in the 2025 and the Phase-2 global tags: record, label, tag, insertion of its last IOV
recs = ('EcalPulseShapes EcalPulseCovariances EcalSamplesCorrelation EcalPedestals EcalADCToGeVConstant EcalIntercalibConstants '
        'EcalIntercalibConstantsMC EcalLaserAPDPNRatios EcalChannelStatus EcalTimeCalibConstants EcalTimeOffsetConstant '
        'EcalPFRecHitThresholds ESIntercalibConstants ESMIPToGeVConstant HcalRecoParams HcalGains HcalRespCorrs HcalChannelQuality '
        'HcalPFCuts HFPhase1PMTParams').split()
def inserted(tag, cache={}):
    if tag not in cache:
        rows = [l.split() for l in subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout.splitlines()
                if re.search(r'\b[0-9a-f]{40}\b', l)]
        cache[tag] = '%s %s' % (rows[-1][1], [w for w in rows[-1] if re.fullmatch(r'[0-9a-f]{40}', w)][0][:8])
    return cache[tag]
for gt in sys.argv[1:]:
    print('==', gt)
    out = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', gt], capture_output=True, text=True).stdout)
    for l in out.splitlines():
        w = l.split()
        if len(w) >= 3 and w[0].endswith('Rcd') and w[0][:-3] in recs:
            print('  %-30s %-3s %-66s %s' % (w[0], w[1], w[2], inserted(w[2])))
EOF
```

prints

```
== 150X_mcRun3_2025_realistic_v1
  ESIntercalibConstantsRcd       -   ESIntercalibConstants_LG_UL_2018_mc                                2018-12-10 285d9605
  ESMIPToGeVConstantRcd          -   ESMIPToGeVConstant_HG_V02_mc                                       2010-06-06 d419ca39
  EcalADCToGeVConstantRcd        -   EcalADCToGeVConstant_UL_2018_v1_mc                                 2019-01-16 9ebe69ff
  EcalChannelStatusRcd           -   EcalChannelStatus_2025_mc                                          2024-10-25 819f2572
  EcalIntercalibConstantsMCRcd   -   EcalIntercalibConstants_MC_Digi_2018                               2019-02-01 370a2414
  EcalIntercalibConstantsRcd     -   EcalIntercalibConstants_MC_Reco_2018                               2019-02-01 7cce0ddc
  EcalLaserAPDPNRatiosRcd        -   EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc   2024-11-19 387461fb
  EcalPFRecHitThresholdsRcd      -   EcalPFRecHitThresholds_34sigma_TL235                               2020-05-15 6bf33ca1
  EcalPedestalsRcd               -   EcalPedestals_2025_at80fb_corrected_mc                             2024-11-14 00bfe8c7
  EcalPulseCovariancesRcd        -   EcalPulseCovariances_mc                                            2015-02-07 6e11c3a7
  EcalPulseShapesRcd             -   EcalPulseShapes_mc                                                 2015-02-07 d973e1d8
  EcalSamplesCorrelationRcd      -   EcalSamplesCorrelation_mc                                          2015-02-07 a9de2bd8
  EcalTimeCalibConstantsRcd      -   EcalTimeCalibConstants_mc                                          2009-06-09 0bb9abab
  EcalTimeCalibConstantsRcd      CC  EcalTimeCalibConstants_mc                                          2009-06-09 0bb9abab
  EcalTimeOffsetConstantRcd      -   EcalTimeOffsetConstant_v01_mc                                      2011-05-19 a37c60d2
  EcalTimeOffsetConstantRcd      CC  EcalTimeOffsetConstant_cctiming_v01_mc                             2023-07-19 5668c7ea
  HFPhase1PMTParamsRcd           -   HFPhase1PMTParams_2017_v1.0_mc                                     2016-09-12 45721dff
  HcalChannelQualityRcd          -   HcalChannelQuality_2021_v1.0_mc                                    2020-10-01 4ff6194a
  HcalGainsRcd                   -   HcalGains_2023_90fb_mc_v2                                          2023-01-18 ea36748d
  HcalPFCutsRcd                  -   HcalPFCuts_2025_mc                                                 2024-11-13 1b6d1aba
  HcalRecoParamsRcd              -   HcalRecoParams_2021_v1.1_mc                                        2020-08-07 d12d8fce
  HcalRespCorrsRcd               -   HcalRespCorrs_2025_MOY_v3_mc                                       2025-01-31 b3f74de2
== 150X_mcRun4_realistic_v1
  ESIntercalibConstantsRcd       -   ESIntercalibConstants_LG_UL_2018_mc                                2018-12-10 285d9605
  ESMIPToGeVConstantRcd          -   ESMIPToGeVConstant_HG_V02_mc                                       2010-06-06 d419ca39
  EcalADCToGeVConstantRcd        -   EcalADCToGeVConstant_2010_V2_Bon_mc                                2010-11-16 262a39b2
  EcalChannelStatusRcd           -   EcalChannelStatus_coll18_v2_mc                                     2018-05-28 2c1bdf15
  EcalIntercalibConstantsMCRcd   -   EcalIntercalibConstantsMC_TL1000_upgrade_8deg_mc                   2017-05-04 1a326045
  EcalIntercalibConstantsRcd     -   EcalIntercalibConstants_TL1000_upgrade_8deg_mc                     2017-05-04 fc17aa09
  EcalLaserAPDPNRatiosRcd        -   EcalLaserAPDPNRatios_TL1000_upgrade_8deg_mc                        2017-05-04 0d5d576c
  EcalPFRecHitThresholdsRcd      -   EcalPFRecHitThresholds_phase2_mixed                                2019-04-18 11b90184
  EcalPedestalsRcd               -   EcalPedestals_TL1000_upgradeTIA_8deg_mc                            2017-05-04 2a059c29
  EcalPulseCovariancesRcd        -   EcalPulseCovariances_mc                                            2015-02-07 6e11c3a7
  EcalPulseShapesRcd             -   EcalPulseShapes_mc                                                 2015-02-07 d973e1d8
  EcalSamplesCorrelationRcd      -   EcalSamplesCorrelation_mc                                          2015-02-07 a9de2bd8
  EcalTimeCalibConstantsRcd      -   EcalTimeCalibConstants_mc                                          2009-06-09 0bb9abab
  EcalTimeCalibConstantsRcd      CC  EcalTimeCalibConstants_mc                                          2009-06-09 0bb9abab
  EcalTimeOffsetConstantRcd      -   EcalTimeOffsetConstant_v01_mc                                      2011-05-19 a37c60d2
  EcalTimeOffsetConstantRcd      CC  EcalTimeOffsetConstant_cctiming_v01_mc                             2023-07-19 5668c7ea
  HFPhase1PMTParamsRcd           -   HFPhase1PMTParams_2017_v1.0_mc                                     2016-09-12 45721dff
  HcalChannelQualityRcd          -   HcalChannelQuality_v2.20_mc                                        2016-03-03 12b59316
  HcalGainsRcd                   -   HcalGains_v4.50_mc                                                 2015-02-06 ecb2aba3
  HcalPFCutsRcd                  -   HcalPFCuts_2023_V1.0_mc                                            2023-04-05 35418f79
  HcalRecoParamsRcd              -   HcalRecoParams_v9.0_mc                                             2014-11-11 4c9d26db
  HcalRespCorrsRcd               -   HcalRespCorrs_v5.00_mc                                             2015-09-01 d6ede01c
```

The effective Phase-2 configuration of the red boxes, built in python as `cmsDriver.py` would build it (era
`Phase2C17I13M9`, geometry `ExtendedRun4D110`, the default Phase-2 version `Run4D110` of
`Configuration/Geometry/python/defaultPhase2ConditionsEra_cff.py`, line 5; nothing runs), against the 2025 one:

```bash
for era in Phase2C17I13M9 Run3_2025; do python3 - $era <<'EOF'
# the calorimeter modules of the RECO job for one era, built in python as cmsDriver.py would build them (nothing runs)
import sys, hashlib, importlib, FWCore.ParameterSet.Config as cms
era = sys.argv[1]
geom = 'Configuration.Geometry.GeometryExtendedRun4D110Reco_cff' if era.startswith('Phase2') else 'Configuration.StandardSequences.GeometryRecoDB_cff'
p = cms.Process('RECO', getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % era), era))
for m in ('Configuration.StandardSequences.Services_cff', geom, 'Configuration.StandardSequences.MagneticField_cff',
          'Configuration.StandardSequences.RawToDigi_cff', 'Configuration.StandardSequences.Reconstruction_cff',
          'Configuration.StandardSequences.FrontierConditions_GlobalTag_cff'):
    p.load(m)
p.raw2digi_step = cms.Path(p.RawToDigi); p.reconstruction_step = cms.Path(p.reconstruction)
def mod(l):   # a SwitchProducer: its cpu case, as in the job
    m = getattr(p, l); return getattr(m, 'cpu', m) if type(m).__name__.startswith('SwitchProducer') else m
run = set()
class V:
    def enter(self, x):
        try: run.add(x.label_())
        except Exception: pass
    def leave(self, x): pass
for path in (p.raw2digi_step, p.reconstruction_step): path.visit(V())
a = mod('ecalMultiFitUncalibRecHit').algoPSet
print('== %s: multifit %s' % (era, ' '.join('%s=%s' % (k, getattr(a, k).value()) for k in ('activeBXs', 'timealgo', 'outOfTimeThresholdGain12pEB', 'outOfTimeThresholdGain12mEB', 'outOfTimeThresholdGain61pEB', 'outOfTimeThresholdGain61mEB', 'timeCalibTag', 'timeOffsetTag'))))
print('   ecalRecHit: EE input %s, timeCalibTag %s timeOffsetTag %s' % (mod('ecalRecHit').EEuncalibRecHitCollection.value(), mod('ecalRecHit').timeCalibTag.value(), mod('ecalRecHit').timeOffsetTag.value()))
print('   in the paths: %s' % ' '.join('%s=%s' % (l, l in run) for l in ('ecalPreshowerDigis', 'ecalPreshowerRecHit', 'ecalMultiFitUncalibRecHit', 'ecalUncalibRecHitPhase2', 'reducedEcalRecHitsES', 'hbhereco', 'hfreco', 'horeco')))
print('   es_hardcode: %d records %s, killHE %s, iLumi %g; es_prefer_hcalHardcode %s' % (len(p.es_hardcode.toGet),
      [r for r in ('RecoParams', 'RespCorrs', 'Gains', 'ChannelQuality', 'PFCuts', 'ElectronicsMap') if r in p.es_hardcode.toGet],
      p.es_hardcode.killHE.value(), p.es_hardcode.iLumi.value(), hasattr(p, 'es_prefer_hcalHardcode')))
print('   md5 of dumpPython: %s' % ' '.join('%s=%s' % (l, hashlib.md5(mod(l).dumpPython().encode()).hexdigest()[:8]) for l in ('hcalDigis', 'hbhereco', 'hfprereco', 'hfreco', 'horeco', 'ecalPreshowerRecHit')))
EOF
done
```

prints

```
== Phase2C17I13M9: multifit activeBXs=[-5, -4, -3, -2, -1, 0, 1, 2, 3, 4] timealgo=RatioMethod outOfTimeThresholdGain12pEB=5 outOfTimeThresholdGain12mEB=5 outOfTimeThresholdGain61pEB=5 outOfTimeThresholdGain61mEB=5 timeCalibTag=: timeOffsetTag=:
   ecalRecHit: EE input ecalMultiFitUncalibRecHit:EcalUncalibRecHitsEE, timeCalibTag : timeOffsetTag :
   in the paths: ecalPreshowerDigis=True ecalPreshowerRecHit=True ecalMultiFitUncalibRecHit=True ecalUncalibRecHitPhase2=False reducedEcalRecHitsES=False hbhereco=True hfreco=True horeco=True
   es_hardcode: 26 records ['RecoParams', 'RespCorrs', 'Gains', 'ChannelQuality', 'PFCuts'], killHE True, iLumi -1; es_prefer_hcalHardcode True
   md5 of dumpPython: hcalDigis=4c117117 hbhereco=cc5d6eb2 hfprereco=2cb56cb0 hfreco=a7c68a30 horeco=f568761f ecalPreshowerRecHit=acb715e6
== Run3_2025: multifit activeBXs=[-5, -4, -3, -2, -1, 0, 1, 2, 3, 4] timealgo=crossCorrelationMethod outOfTimeThresholdGain12pEB=3.0 outOfTimeThresholdGain12mEB=3.0 outOfTimeThresholdGain61pEB=12.0 outOfTimeThresholdGain61mEB=12.0 timeCalibTag=:CC timeOffsetTag=:CC
   ecalRecHit: EE input ecalMultiFitUncalibRecHit:EcalUncalibRecHitsEE, timeCalibTag :CC timeOffsetTag :CC
   in the paths: ecalPreshowerDigis=True ecalPreshowerRecHit=True ecalMultiFitUncalibRecHit=True ecalUncalibRecHitPhase2=False reducedEcalRecHitsES=True hbhereco=True hfreco=True horeco=True
   es_hardcode: 1 records [], killHE False, iLumi -1; es_prefer_hcalHardcode True
   md5 of dumpPython: hcalDigis=4c117117 hbhereco=cc5d6eb2 hfprereco=2cb56cb0 hfreco=a7c68a30 horeco=f568761f ecalPreshowerRecHit=acb715e6
```

### What this chapter is about, From the previous chapter

- 2952 GeV in the ECAL samples, four fifths (2337.5 / 2952.3 = 79 %) out of time: L section 2 (626.8 + 2325.5; 451.6 +
  1885.9). The HCAL fit removes half: 3816.4 / 7167.3 = 53 % (L section 2: 1069.5 + 6097.8; 408.9 + 3407.5). A pulse
  of some 300 ns: the template has twelve samples of 25 ns (H section 8).
- 678 blocks, 1734.1 kB: `chapter_13_FED.md` (table 13.2, `ledger_13_FED.txt`); `HLT_PFJet110` accepted:
  `chapter_14_HLT.md`; 995 collisions in bx -12..3, 64 in bx 0: `chapter_10_SIM.md`, `chapter_11_DIGI.md`.
- The two jets: H header lines (`b`: ak4GenJet pt 117.8, visible 80.3, eta -1.589, phi -2.084; `bbar`: 115.9, eta
  -3.746, phi 1.008). Chapters 12, 14 and 24 quote 79.8 GeV for the visible pt of the $b$ jet: the `ak4GenJetsNoNu` jet
  of chapter 7 (79.82); 80.3 here comes from `recoCommon.visible_pt`, the `ak4GenJets` jet without its neutrino. Both
  are right: clustered without the neutrino, the jet loses its edge pion [1359] of 0.51 GeV to jet [4]
  (`chapter_07_GenJet.tex`, plain-words box "Why 1.28 with the neutrino and 0.87 without").

### Step 1: the RECO job and the unpacking

- The steps and the `RecoNano` step of the RelVals: the cmsDriver table of the Overview; `relval_steps.py` line 4881.
- Under a minute: the log, 18:35:34 (file opened) to 18:36:12 (file closed). 866 `RECO` products:
  `content_15_CaloHit.txt` and the size block.
- FEDs 601-654: `EcalUnpackerData_cfi.py` 27-41. EB 766, EE 623, ES 18 287, HB 2518, HE 4557, HF 3456, HO 11; all
  1389 frames at gain 12 (gain id 1); 0 `markAndPass`: H section 1. The round trip: `chapter_13_FED.md`, Step 6.

### Step 1, yellow: keeping every RECO product stops the 2025 job (release CMSSW_15_0_5, conddb)

- `InitialStep_cff.py` 322-326, 344-360, 435-445; the effective types and the 38 `GBRWrapperRcd` labels without
  `MVASelectorIter0_13TeV`: Step 1 blocks. `EventProcessor.cc` 416-417.
- The failure and the 742 modules: `python/recoKeep_cff.py` 4-9 (the book's run of 11 December 2026 with
  `keep *_*_*_RECO`; not rerun for this companion: the RECO file feeds chapters 16-29 and must not change).

### Step 2: ECAL, the amplitude of a pulse (multifit)

- One template for the 766 barrel and one for the 623 endcap crystals; the endcap values 0.12 ... 0.06; the agreement
  0.016 and 0.001 with `EcalSimPulseShapePhaseI` (payload a7df9019 of the 2025 global tag): the template block.
- Parameters: P (`ecalMultiFitUncalibRecHit`), `ecalMultiFitUncalibRecHit_cfi.py` 6-20. The template and covariance
  payloads of 7 February 2015: the GT block (`EcalPulseShapes_mc` d973e1d8, `EcalPulseCovariances_mc` 6e11c3a7,
  `EcalSamplesCorrelation_mc` a9de2bd8).
- The worked crystal (samples, 106.8 counts, chi2 4.24, 1.18 / 2.42 / 1.94 counts in bx -5, -4, +3): H section 8 and
  figure 15.2 (`calo_15_CaloHit.pdf` page 2).
- 175.2 / 451.6 GeV (EB), 439.6 / 1885.9 GeV (EE), the out-of-time energy by crossing, chi2 medians 5.3 and 4.7, the
  naive 428.6 and 1615.0 GeV: H section 2; 428.6 / 175.2 = 2.4, 1615.0 / 439.6 = 3.7. Seven crossings before -5: the
  mixing window -12..3 (chapter 10). No collision in bx +4: the same window.
- Take-away: 2337.5 of 2952.3 GeV, 79 %: L section 2; 64 collisions in bx 0: chapter 11.

### Step 2, red: the Phase-2 barrel is fitted by the multifit of Run 3 (release CMSSW_15_0_5)

- `DataFormats/EcalDigi/interface/EcalConstants.h` 19-36 (`ecalph2::gains = {10, 1}`, `Samp_Period = 6.25`,
  `sampleSize = 16`).
- The Phase-2 block: `ecalMultiFitUncalibRecHit=True ecalUncalibRecHitPhase2=False`, `activeBXs` -5..4 in both eras.
- The barrel digitised with Run-3 electronics: `chapter_11_DIGI.md`, Step 4 red. `EcalPulseShapes_mc` in both global
  tags: the GT block. 200 collisions per crossing: `AVE_200_BX_25ns` (`relval_steps.py` 4617, `Configuration/StandardSequences/python/Mixing.py` 184:
  `'B': (-3,3), 'N': 200`).
- `RecoLocalCalo/Configuration/python/ecalLocalRecoSequence_cff.py` 51-54;
  `RecoLocalCalo/EcalRecProducers/plugins/EcalUncalibRecHitPhase2WeightsProducer.cc` 37-53 (16 `ampWeights`, sum
  2.1e-6: `python3 -c "print(sum([-0.121016, -0.119899, -0.120923, -0.0848959, 0.261041, 0.509881, 0.373591, 0.134899,
  -0.0233605, -0.0913195, -0.112452, -0.118596] + 4 * [-0.121737]))"`), 72 `BarrelDigis = simEcalUnsuppressedDigis`,
  128-133 (`amp_e = 1`, `t0_e = 0`, `EcalUncalibratedRecHit rhit(detId, amp, 0., t0, 0., 0)`: pedestal 0, chi2 0).

### Step 2, red: the ECAL timing of Run 3 does not reach Phase-2 (release CMSSW_15_0_5, conddb)

- The comments: `ecalMultiFitUncalibRecHit_cfi.py` 6, `ecalRecHit_cfi.py` 102. `Era_Run3_2025_cff.py` 8, 10;
  `Era_Phase2_cff.py` 23 (`Run3_noMkFit.copyAndExclude(...)`); `Era_Run3_noMkFit_cff.py` 6 (made from `Run3`).
- The effective values (Phase-2 block): `RatioMethod`, the four barrel thresholds 5, tags `:`; 2025:
  `crossCorrelationMethod`, 3.0 / 12.0, `:CC`.
- The tags (GT block): label `-` of `EcalTimeOffsetConstantRcd` = `EcalTimeOffsetConstant_v01_mc` (2011-05-19), label
  `CC` = `EcalTimeOffsetConstant_cctiming_v01_mc` (2023-07-19), in both global tags; `EcalTimeCalibConstants_mc`
  (2009-06-09) under both labels.

### Step 3: ECAL, from ADC counts to GeV, and the preshower

- 0.03894 and 0.06818 GeV: H section 3 (`adc2gev`) and section 8. The tag names: GT block. `TL470fb_moy_2025`: the tag
  name.
- The digitiser: `EcalDigiProducer.cc` 505, 530, 557, 563, 569; `ecalNotContainmentSim_cff.py` 18, 20. 0.03894 x
  0.9675 = 0.0377 GeV, 0.06818 x 0.968 = 0.0660 GeV; 1 / 0.9675 = 1.034.
- The worked crystal: 106.8 x 0.06818 x 0.9300 x 2.0133 = 13.64 GeV, E_T 5.14, laser 2.01: H section 8.
- IC 0.75-1.36 (EB), 0.38-2.06 (EE); laser 1.15-2.51 (median 1.46), 1.21-103 (median 2.02); noise 0.19 / 0.26 GeV;
  759 rec-hits, 172.3 GeV, E_T 126.0; 623, 439.5, 109.5; no negative rec-hit: H section 3.
- The seven frames: H section 3 (statuses 3, 13, 13, 14, 1, 3, 13 = `kNoisy`, `kDeadFE` x 3, `kNoDataNoTP`, `kDAC`,
  `kNoisy`; `CondFormats/EcalObjects/interface/EcalChannelStatusCode.h`); the SR flags of their towers (1 for the four
  dead ones, 3 for the other three): the Step 3 block. Simulated live: `chapter_11_DIGI.md`, Step 4 yellow. The `kDead`
  endcap rec-hit (status 11, `kNonRespondingIsolated`, E = 0): H section 3. 104 `kPoorCalib`: H section 3.
- The truth: H section 9 (6 crystals, 12.11 / 11.85 GeV; 21 crystals, 63.84 / 66.85 GeV; 12.780 / 13.636 GeV; the $b$
  jet 7.30 + 84.70 = 92.0 GeV in 26 + 249 = 275 crystals, rec-hits 7.67 + 88.46 = 96.1 GeV). Read in full: the
  selective readout of chapter 13 (Step 2 of `chapter_13_FED.md`).
- The preshower: 18 287 rec-hits, 4967.4 MeV, 449 above 1 MeV: H section 3; the payloads: GT block.
- Figure 15.3: `calo_15_CaloHit_bjet_run1_event1.png` (`calo_15_CaloHit.pdf` page 4).
- Take-away: "within 2 to 5 %": 11.85 / 12.11 = 0.979 (EB), 66.85 / 63.84 = 1.047 (EE), H section 9.

### Step 3, yellow: the darkest endcap crystals turn their noise into GeV (release CMSSW_15_0_5, conddb)

- All numbers (104 rec-hits, 157.3 of 439.5 GeV, E_T 23.2, |eta| 2.31-2.93, laser 8.1-103.3, 0.38-4.69 GeV per count,
  median 1.19 against 0.12, amplitude median 0.22 counts, pedestal rms 1.93 counts, noise median 2.30 and max 9.07 GeV,
  PF threshold median 7.9 GeV and none above, 51 above 0.3 GeV with 156.6 GeV): the Step 3 block.
- `EcalRecHitWorkerSimple.cc` 199-210; `EELaserMAX = 8.0`: P. `EcalSeverityLevelESProducer_cfi.py` 22;
  `calotowermaker_cfi.py` 52, 107 and the effective `towerMaker` (Step 3, the commands).
  `EcalPFRecHitThresholds_34sigma_TL235`: GT block.

### Step 3, red: the Phase-2 ECAL is calibrated as after 1000 fb-1, with constants of 2010 to 2018 (release CMSSW_15_0_5, conddb)

- `Configuration/AlCa/python/autoCond.py` 111 (`'phase2_realistic': '150X_mcRun4_realistic_v1'`).
- The tags and their insertion dates: GT block (`EcalLaserAPDPNRatios_TL1000_upgrade_8deg_mc`, `EcalPedestals_TL1000_
  upgradeTIA_8deg_mc`, `EcalIntercalibConstants_TL1000_upgrade_8deg_mc` 2017-05-04; `EcalADCToGeVConstant_2010_V2_Bon_mc`
  2010-11-16; `EcalChannelStatus_coll18_v2_mc` 2018-05-28; 2025: laser 2024-11-19, pedestals 2024-11-14).
- `SLHCUpgradeSimulations/Configuration/python/aging.py` 185-199 (`ageEcal`, `ecal_lumis = [300,1000,3000,4500]`, the
  tag templates; note that it builds the intercalibration names with `_v2`, the global tag has them without).
- The HCAL not aged: Step 4 red. `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py` 2096-2119
  (`Aging1000`, `Aging3000`).

### Step 3, red: a preshower and an endcap that the Phase-2 detector does not have (release CMSSW_15_0_5)

- `Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py` 22-31 (`SelectedCalos`: HCAL, ZDC, EcalBarrel,
  TOWER, HGCalEESensitive, HGCalHESiliconSensitive, HGCalHEScintillatorSensitive).
- The Phase-2 block: `ecalPreshowerDigis=True ecalPreshowerRecHit=True`, `ecalRecHit` EE input
  `ecalMultiFitUncalibRecHit:EcalUncalibRecHitsEE`, `reducedEcalRecHitsES=False`. The ES payloads in both tags: GT block.
- `RecoEcal/EgammaClusterProducers/python/reducedRecHitsSequence_cff.py` 172-176 (`phase2_common` removes
  `reducedEcalRecHitsES`); `ecalLocalRecoSequence_cff.py` 54; `ecalRecHit_cfi.py` 117-126.

### Step 4: the HCAL barrel and endcap (MAHI)

- Response corrections 0.33-2.21, medians by depth: the Step 4 block. Payload names: GT block.
- 144 cells `0x8002` at |ieta| 18 depth 1: the channel-status block; 109 written, 9 in the cone at ieta -18: the Step 4
  block; `HcalHardcodeCalibrations.cc` 598-619.
- Parameters: P (`hbhereco`), `HBHEMahiParameters_cfi.py` 12, 22.
- The worked cell (charges, pedestal 152 fC, 0.00068 GeV/fC, 15.60 + 6.15 = 21.75 GeV, M0 24.89, MAHI 24.20, chi2 1.37,
  next crossing 0.16 GeV): H section 8; 24.89 / 24.20 = 1.03; figure 15.4 (`calo_15_CaloHit.pdf` page 3).
- HB 2518, 660.6 GeV (E_T 478.6), M0 1069.5; HE 4448, 2690.3 (512.1), M0 6097.8; 70 and 847 above 1 GeV; 1110 at zero
  (2518 - 2232 + 4448 - 3624 = 1110; also the Step 4 block): H section 4. 409 = 1069.5 - 660.6, 3408 = 6097.8 - 2690.3.
- Take-away: 3816 of 7167 GeV, 53 %: L section 2.

### Step 4, red: the Phase-2 HCAL takes its calibration from C++ (release CMSSW_15_0_5, conddb)

- `Configuration/Eras/python/Era_Phase2_cff.py` 24 (`hcalHardcodeConditions`).
- `CalibCalorimetry/HcalPlugins/python/Hcal_Conditions_forGlobalTag_cff.py`: 16-19 (`es_hardcode`, `iLumi = -1.  # for
  Upgrade: fb-1`, `HBRecalibration = False  # True for Upgrade`), 112 (`gain = 0.0006252  # average from 2017 HEP17`),
  119 (`recoShape = 208`), 197 (`es_prefer_hcalHardcode`), 199-227 (`_toGet`, 27 records), 229-230 (`_toGet_noEmap`
  without `ElectronicsMap`), 233-237 (`hcalHardcodeConditions`), 256 (`phase2_hcal` -> `_toGet_noEmap`), 257
  (`phase2_hgcal` -> `killHE = True`); `Configuration/StandardSequences/python/AdditionalConditions_cff.py` 6 (loaded by
  every job). The Phase-2 block: 26 records with `RecoParams`, `RespCorrs`, `Gains`, `ChannelQuality`, `PFCuts`,
  `killHE True`, `iLumi -1`, `es_prefer_hcalHardcode True`; 2025: 1 record (`GainWidths`).
- `HcalRespCorrs_v5.00_mc` (2015-09-01), `HcalPFCuts_2023_V1.0_mc` (2023-04-05) in the Phase-2 global tag: GT block.
- `CalibCalorimetry/HcalPlugins/src/HcalHardcodeCalibrations.cc` 199-201 (`if (iLumi > 0.0)`), 658-672 (`corr = 1.0`,
  `0.5 / 1.2` for a depth 1 of one layer, `useLayer0Weight`, set by `run2_HCAL_2018` line 253 of the conditions file),
  545-549 (`makePFCut`); `CalibCalorimetry/HcalAlgos/src/HcalDbHardcode.cc` 187-196 (`cuts_Phase1[] = {0.1, 0.2, 0.3,
  0.3}`, `seeds_Phase1[] = {0.125, 0.25, 0.35, 0.35}`, "aging-independent (lumi=0) intialization for Phase2"), 199-211
  (the luminosity table, used only for iLumi 300, 1000, 3000, 4500).
- The 2025 HB thresholds 0.6 (1.2 for 29 cells), 0.4, 0.4, 0.5 GeV (`HcalPFCuts_2025_mc`): the Step 4 block.
- `hbhereco` identical in the two eras (md5 `cc5d6eb2`): the Phase-2 block; `activeBXs -3..4`: `HBHEMahiParameters_cfi.py`
  12. The Phase-2 HB digitisation: `chapter_11_DIGI.md`, Step 5 red.

### Step 5: HF and HO, no fit

- 3456 anodes, 1728 pre-rec-hits and rec-hits, 40 617.7 GeV, E_T 1329.6, depth 1 27 429.6, depth 2 13 188.1, flag 20
  on 1368, no noise flag, HO 11 rec-hits 2.21 GeV: H section 5. No zero suppression of the HF: `chapter_13_FED.md`, Step 3.
- TDC times 0-16 ns; 96 negative rec-hits, -43.5 GeV: the Step 5 block.
- The $\bar b$ jet, 34 rec-hits, E_T 152.9 GeV: H section 7; the tower (-34, 11): 1265.58 GeV, E_T 59.80: H section 8;
  its short fibres E_T 29.1 GeV: figure 15.5 (`calo_15_CaloHit_bbarjet_run1_event1.png`, `calo_15_CaloHit.pdf` page 5).
- The short fibres start 22 cm deeper: `Geometry/HcalCommonData/data/hcalforwardfibre.xml` 4 and 13 (`shiftSF = 11.0*cm`,
  `fibreShortL = fibreLongL - 2*shiftSF`, 164.9 - 22.0 = 142.9 cm); the same 22 cm is `gparHF[0]` of
  `hcalSimNumbering.xml` (line 65), the depth below which `SimG4CMS/Calo/src/HFShower.cc` (91) gives no light to the
  short fibres. The two anodes of a phototube: `DataFormats/HcalRecHit/interface/HFPreRecHit.h` 10-12 ("dual-anode
  readout. Groups the information provided by a single PMT"), 46 ("Quantities simply added from both anodes"); the
  frames of depths 3 and 4 are the second anodes of depths 1 and 2 (`HFPhase1Reconstructor_cfi.py` 21-25), paired by
  `HFPreReconstructor.cc` (128, 238-250). The window signal is the
  physics of the HF, not a release fact.

### Step 5, yellow: the HF time check is open and its noise cuts date from 2010 (release CMSSW_15_0_5)

- `HFPhase1Reconstructor_cfi.py` 4-10, 29, 31-33, 170-171, 187, 199 (Step 5, the commands); `tlimits` and
  `setNoiseFlags` in P.
- 1368 timed rec-hits between 0 and 16 ns, none flagged: the Step 5 block, H section 5.

### Step 5, red: the Phase-2 HF is the HF of 2025 with a gain written in python (release CMSSW_15_0_5, conddb)

- `hfprereco` (`2cb56cb0`) and `hfreco` (`a7c68a30`) identical in the two eras: the Phase-2 block.
- `Hcal_Conditions_forGlobalTag_cff.py` 167-170 (`hfUpgrade`, `gain = (0.14, 0.135)`; 249 `run2_HF_2017` sets
  `useHFUpgrade = True`), `HcalDbHardcode.cc` 100-105 (gain index 0 for depths 1 and 3, 1 for depths 2 and 4);
  `RespCorrs` hard-coded to 1 (Step 4 red). `HFPhase1PMTParams_2017_v1.0_mc`, 2016-09-12, in both global tags: GT block
  (the record is not in `_toGet`, so it comes from the global tag also in Phase-2).

### Step 6: the offline and the HLT rec-hits

- Table 15.1 and the text (0.01 GeV, identical HF and HO, 3 crystals with 0.8 GeV, 366 cells): H section 6. The statuses
  of the three crystals: Step 3. `HLT_GRun_cff.py` 6727, 7464; `Mahi.dev.cc` 619-623; `HcalRecHitSoAToLegacy.cc`
  52-54 (Step 6, the commands); the per-cell check: Step 6, our analysis code.

### Ledger and display

- Table 15.2 (`tab:15_ledger`): L sections 1-3; the $b$ jet split HB 3.9 (20 rec-hits) and HE 31.3 (122): the Step 4
  block (also the text panel of `calo_15_CaloHit.pdf` page 4); visible 80.3 GeV: H header.
- 2337.5 / 2952.3 and 3816.4 / 7167.3 GeV: L section 2. 7 crystals and 109 cells: L section 1. 64 collisions: chapter 11.
- Figure 15.6: `calo_15_CaloHit_etaphi_run1_event1.png` (`calo_15_CaloHit.pdf` page 1); its panel sums the E_T of the
  rec-hits with E > 0 (HF 1333.6 GeV), the ledger of all rec-hits (HF 1329.6): the difference, -4.0 GeV, is the E_T of
  the 96 negative HF rec-hits (Step 5 block).

### Moved, condensed or dropped from the V1 chapter

- The V1 section "The calorimeters, from the bytes to the rec-hits" (15.3.1-15.3.6) became the six steps: the RECO job
  (from V1 "From the previous chapter") and the unpacking into Step 1, the multifit into Step 2, the calibration and
  the preshower into Step 3, MAHI into Step 4, HF and HO into Step 5, offline against HLT into Step 6. The V1 table "at
  a glance" (`tab:15_glance`) was dropped (the same numbers as the ledger and the steps); the chain figure
  `fig:15_chain` is replaced by the six-step figure under the same label.
- Labels kept: `ch:15_CaloHit`, `sec:15_ecalfit`, `sec:15_ecalcalib`, `sec:15_mahi`, `sec:15_hf`, `sec:15_vshlt`,
  `fig:15_chain`, `fig:15_ecalfit`, `fig:15_bjet`, `fig:15_mahi`, `fig:15_bbarjet`, `fig:15_etaphi`, `tab:15_vshlt`,
  `tab:15_ledger`. Removed: `sec:15_numbers` (the V1 section; "the offline reconstruction is one cmsRun job, run in
  chapter 15" is now in `sec:15_reco`), `sec:15_unpack` (into `sec:15_reco`), `sec:15_ledger` (B4 has no label),
  `sec:15_phase2` (the section is gone, its problems are the red boxes), `tab:15_glance`. New: `sec:15_reco`.
- "Open problems for Phase-2" went into the red boxes: P1 (the Phase-2 ECAL electronics) and P2 (templates of 2015,
  crossings) into Step 2, "the Phase-2 barrel is fitted by the multifit of Run 3" (the `_ecalDevel` workflow detail
  dropped); P3 (timing) into Step 2, second red box; P4 split: the HCAL hard-coded conditions into Step 4, the ECAL aged
  to 1000 fb-1 into Step 3 (now with the ADC-to-GeV and channel-status tags of 2010 and 2018); P5 split: MAHI at 200
  collisions into Step 4, HF into Step 5 red (the 2010 cuts and the open time window of 2025 became the Step 5 yellow
  box); P6 (preshower) into Step 3, second red box, with the missing ECAL endcap. The opening sentence of V1 15.5 ("this
  section describes CMSSW_15_0_5 ... not the development branch") is Rule D6 and the first paragraph of this companion;
  the reference Phase-2 configuration is the block of "The numbers".
- Dropped from V1's Phase-2 section: the `_ecalDevel` workflow (`upgradeWorkflowComponents.py` 1841-1887, ECAL-only
  reconstruction), a detail of the Phase-2 development; "a -12..+3 variant at 200 collisions exists but no workflow
  names it" (`Configuration/StandardSequences/python/Mixing.py` 185; a statement about the validation workflows).
- New boxes (not in V1): Step 1 yellow (the V1 companion had the fact in the `keepReco` row), Step 3 yellow (V1 counted
  the 104 `kPoorCalib` rec-hits without their energy), Step 5 yellow.
- Corrected against V1:
  - "The digitiser of chapter 11 divided the light by the same constants, so that the reconstruction undoes, crystal by
    crystal, what the simulated detector did": the digitiser uses `EcalIntercalibConstants_MC_Digi_2018` (the
    reconstruction `..._MC_Reco_2018`) and the ADC-to-GeV constant times 0.9675 / 0.968 (`EcalDigiProducer.cc`
    505-569), so a rec-hit is on average 3 % above the deposit.
  - "the Phase-2 job uses RatioMethod, EcalTimeCalibConstants_mc (9 June 2009) and EcalTimeOffsetConstant_v01_mc":
    true, but our 2025 job also reads `EcalTimeCalibConstants_mc`, the `CC` label maps to the same tag; the difference
    is only the offset (GT block).
  - "26 HCAL records ... in Phase-2" and "the electronics map and the HF PMT parameters still come from the global tag":
    kept, now with the effective count from the Phase-2 block.
  - "the MAHI ... HE is gone (killHE, line 257)": kept; the HF gain lines are 167-170 of the conditions file, 100-105 of
    `HcalDbHardcode.cc` (V1: "line 170", "100-105").
  - The HCAL statement of V1 "1110 keep exactly zero" is kept; the V1 sentence "the HLT leaves out 366 HBHE cells whose
    MAHI energy is exactly zero" is now explained by the code of the portable MAHI and converter.
- Found wrong elsewhere (not edited here): `chapter_11_DIGI.tex` (Step 4, ECAL) gives the digitiser 34 MeV (barrel) and
  58 MeV (endcap) per count from `EcalCoder.cc` lines 23-24 and "a perfect crystal would give 3.72 / 0.034 = 110 counts
  ... 29.5 counts per GeV"; `EcalCoder.cc` line 23 is a default that `EcalDigiProducer.cc` 557-569 overwrites with the
  ADC-to-GeV constant of the global tag times 12 x 4095 x 0.9675 (0.968): 0.0377 and 0.0660 GeV per count at gain 12,
  26.5 counts per GeV in the barrel. `test/15_CaloHit/run_15_CaloHit.sh` (header lines 5-12, 15, 21-23, 28): the V1
  layout, "keep *_*_*_RECO, every product of the job" (the script uses `keepReco`) and "read by the chapters 16-23".
