# [E--] Chapter 10, SIM: technical companion

The technical companion of `doc/chapter/chapter_10_SIM.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules of the step, the NEW arguments and our
NEW analysis code, the NEW content of the output files, and every number the chapter quotes, copied from
`test/10_SIM/out/`, from FWLite reads of its files, or from the release. All commands are run from `test/` of an
initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`), with
`J=$CMSSW_BASE/src/JitJetSW/Journey`.

Only what is new since chapters 01-09 is explained here. The arguments `--conditions`, `--era`, `--geometry`,
`--beamspot` and the 2025 settings: see `chapter_08_PU.md`. The Geant4 step (`-s SIM`, `--datatier GEN-SIM`,
`--eventcontent FEVTDEBUG`, the physics list `JourneyTransportPhysics` and its customise lines, the biglib-free `cmsRun`,
`common/simAnalyzer_cfg.py` and `plugins/SimAnalyzer.cc`, `common/g4Ledger.py`): see `chapter_09_G4.md`. What is new:
the physics switches of the four stages, the process name `SIMFULL` and the drop of the transport-only products, the
full-physics library, the `MixingModule` (`--pileup`, `--pileup_input`, `-s DIGI`, `python/mixOnly_cff.py`), the
`SimHitAnalyzer` (`plugins/SimHitAnalyzer.cc`, `common/simHitAnalyzer_cfg.py`, `python/simHitAnalyzer_cff.py`), the
ledger `common/simLedger.py` and the FWLite script `test/10_SIM/simExtras_10_SIM.py`.

## Overview

Five Geant4 jobs and one mixing job. The signal of chapter 09 is simulated four times, one physics ingredient more each
time (stages `B`, `B_Decay`, `B_Decay_EM`, `signal`; steps 1-4 of the chapter); the last stage is the production `SIM`
step and the file every later chapter uses. The 1000 library collisions of chapter 09 go through the same full Geant4
(step 6). The mixing job is the `MixingModule` of a DIGI step with its digitisers removed: it overlays 995 library
collisions on the signal in the bunch crossings -12 to +3 and writes the record of that draw for chapter 11. The
analyzers draw the stages (`SimAnalyzer`, as in chapter 09) and the three samples station by station (`SimHitAnalyzer`,
step 5); the ledger and the FWLite extras give the numbers.

```mermaid
flowchart LR
  sig9[("09_G4/out/step2_G4_signal_09_G4.root<br/>571 primaries, process SIM")] --> st
  lib9[("09_G4/out/step2_G4_pileup_09_G4.root<br/>1000 collisions, process SIM")] --> lj
  subgraph st["4 x cmsRun step2_SIM_stage_10_SIM_cfg.py, process SIMFULL"]
    B["B: g4SimHits OscarMTProducer<br/>field on, JourneyTransportPhysics<br/>step 1"] --> D["B_Decay: FTFP_BERT_EMM<br/>EM off, Had off<br/>step 2"]
    D --> E["B_Decay_EM: EM on<br/>step 3"] --> S["signal: EM on, Had on<br/>= production SIM, step 4"]
  end
  subgraph lj["cmsRun step2_SIM_pileup_10_SIM_cfg.py, process SIMFULL"]
    L["g4SimHits, full physics<br/>seed 20243"]
  end
  S --> sigf[("step2_SIM_signal_10_SIM.root (10a)")]
  L --> libf[("step2_SIM_pileup_10_SIM.root (10b)")]
  subgraph mx["cmsRun step3_MIX_10_SIM_cfg.py, process MIX"]
    M["mix: MixingModule<br/>digitizers = PSet() (mixOnly_cff)<br/>bx -12..3, Poisson 60, sequential"] --> SHA["SimHitAnalyzer on the CrossingFrames"]
  end
  sigf --> mx
  libf --> mx
  mx --> mixf[("step3_MIX_10_SIM.root<br/>CrossingFramePlaybackInfoNew: chapter 11")]
  st --> sa["SimAnalyzer per stage<br/>simAnalyzer_stage_10_SIM.pdf/.log"]
  sigf --> shs["SimHitAnalyzer (10a)<br/>signal/station/"]
  libf --> shp["SimHitAnalyzer (10b) event 747<br/>pileup/station/"]
  SHA --> shm["mixed/station/, simHits_mixed_10_SIM.log"]
  sa --> led["common/simLedger.py<br/>ledger_10_SIM.txt"]
  shs --> led
  shp --> led
  shm --> led
  sigf --> ext["simExtras_10_SIM.py<br/>extras_10_SIM.txt"]
```

### How to run

```bash
cd $J/test && ./10_SIM/run_10_SIM.sh                 # about 38 min from scratch (33 min of them the library)
ANALYZE=0 ./10_SIM/run_10_SIM.sh                       # the SIM jobs and the mixing with its playback record, no pages
RUN=0 ./10_SIM/run_10_SIM.sh                           # write every configuration, run nothing
```

Variables (defaults): `PU=60 BUNCHES=-12,3 SKIP=746 NPU=64` (the pileup convention of the book, `common/jitjet_common.sh`:
the window and the draw of chapter 08), `PUSEED=20241` (the Geant4 seed of the library is `PUSEED + 2`),
`STAGES="B B_Decay B_Decay_EM signal"`, `CASES="signal pileup mixed"`, `REUSE=1` (an existing SIM file is not re-run),
`STATIONS=` (a subset of `TRK,ECAL,HCAL,MUON,ALL`), `HIGHLIGHT=1 HIGHLIGHT_PTMIN=2 PRINTHITS=0` (the `SimHitAnalyzer`
options of step 5), `RUN=0`, `ANALYZE=0`. The script runs the library in the background while the four stages run
(`run_pileup.log`), checks after the mixing that the in-time collisions are library events `SKIP+1` to `SKIP+NPU` (else
it writes `WARNING_intime_10_SIM.txt`), and ends with the ledger and the extras.

### The cmsDriver.py commands

The six commands of `run_10_SIM.sh`, copied from the headers of the generated configurations
(`test/10_SIM/step2_SIM_<stage>_10_SIM_cfg.py`, `step2_SIM_pileup_10_SIM_cfg.py`, `step3_MIX_10_SIM_cfg.py`; the
`cmsDriver.py` output is in `out/<config>.driver.log`). Each step below explains its NEW arguments.

```bash
cd $J/test
IN=$J/test/09_G4/out/step2_G4_signal_09_G4.root       # the transport-only signal of chapter 09
LIB=$J/test/09_G4/out/step2_G4_pileup_09_G4.root      # the transport-only library of chapter 09
COMMON="--conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended --beamspot DBrealistic \
  -s SIM --processName SIMFULL --datatier GEN-SIM --eventcontent FEVTDEBUG --outputCommands drop *_*_*_SIM"

# step 1, stage B: field on, still the transport-only physics list
cmsDriver.py step2 --filein file:$IN $COMMON -n 1 --fileout file:step2_SIM_B_10_SIM.root \
  --customise_commands "process.g4SimHits.UseMagneticField = cms.bool(True)\nprocess.g4SimHits.Physics.type = cms.string('SimG4Core/Physics/JourneyTransportPhysics')\nprocess.g4SimHits.Physics.G4TransportWithMSC = cms.int32(0)\nprocess.g4SimHits.Physics.G4GammaGeneralProcess = cms.bool(False)\nprocess.g4SimHits.TrackerSD.ZeroEnergyLoss = cms.bool(True)" \
  --python_filename $J/test/10_SIM/step2_SIM_B_10_SIM_cfg.py --no_exec

# step 2, stage B_Decay: + decays in flight (FTFP_BERT_EMM with its EM and hadronic constructors off)
cmsDriver.py step2 --filein file:$IN $COMMON -n 1 --fileout file:step2_SIM_B_Decay_10_SIM.root \
  --customise_commands "process.g4SimHits.UseMagneticField = cms.bool(True)\nprocess.g4SimHits.Physics.EMPhysics = cms.untracked.bool(False)\nprocess.g4SimHits.Physics.HadPhysics = cms.untracked.bool(False)\nprocess.g4SimHits.Physics.G4TransportWithMSC = cms.int32(0)\nprocess.g4SimHits.Physics.G4GammaGeneralProcess = cms.bool(False)\nprocess.g4SimHits.TrackerSD.ZeroEnergyLoss = cms.bool(True)" \
  --python_filename $J/test/10_SIM/step2_SIM_B_Decay_10_SIM_cfg.py --no_exec

# step 3, stage B_Decay_EM: + electromagnetic physics
cmsDriver.py step2 --filein file:$IN $COMMON -n 1 --fileout file:step2_SIM_B_Decay_EM_10_SIM.root \
  --customise_commands "process.g4SimHits.UseMagneticField = cms.bool(True)\nprocess.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)\nprocess.g4SimHits.Physics.HadPhysics = cms.untracked.bool(False)" \
  --python_filename $J/test/10_SIM/step2_SIM_B_Decay_EM_10_SIM_cfg.py --no_exec

# step 4, stage signal: + hadronic physics = the full SIM step (10a), the file chapters 10 and 11 use
cmsDriver.py step2 --filein file:$IN $COMMON -n 1 --fileout file:step2_SIM_signal_10_SIM.root \
  --customise_commands "process.g4SimHits.UseMagneticField = cms.bool(True)\nprocess.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)\nprocess.g4SimHits.Physics.HadPhysics = cms.untracked.bool(True)" \
  --python_filename $J/test/10_SIM/step2_SIM_signal_10_SIM_cfg.py --no_exec

# step 6, (10b) the library: all 1000 collisions, full physics, its own Geant4 seed
cmsDriver.py step2 --filein file:$LIB $COMMON -n -1 --fileout file:step2_SIM_pileup_10_SIM.root \
  --customise_commands "process.g4SimHits.UseMagneticField = cms.bool(True)\nprocess.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)\nprocess.g4SimHits.Physics.HadPhysics = cms.untracked.bool(True)\nprocess.RandomNumberGeneratorService.g4SimHits.initialSeed = 20243" \
  --python_filename $J/test/10_SIM/step2_SIM_pileup_10_SIM_cfg.py --no_exec

# step 6, (10a+10b) the mixing at SimHit level: the MixingModule of the DIGI step without digitisers
cmsDriver.py step3 --filein file:$J/test/10_SIM/out/step2_SIM_signal_10_SIM.root \
  --pileup "AVE_60_BX_25ns,{'N': 60, 'B': (-12, 3)}" --pileup_input file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s DIGI:pdigi_valid --processName MIX \
  --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step3_MIX_10_SIM.root \
  --outputCommands "drop *_mix_*_*,keep CrossingFramePlaybackInfoNew_mix_*_*" \
  --customise_commands "process.mix.input.sequential = cms.untracked.bool(True)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')\nfrom JitJetSW.Journey.mixOnly_cff import mixOnly; process = mixOnly(process, outputDir='$J/test/10_SIM/out/mixed', sampleLabel='chapter 10_SIM (10a+10b)|signal + pileup at SimHit level|PU = 60 per bx (Poisson), bx -12..3|library in sequence, no digitisers|2025 detector, 13.6 TeV', prefix='simHits_mixed_10_SIM', highlight=1, highlightPtMin=2, savePNG=True, printHits=False)" \
  --python_filename $J/test/10_SIM/step3_MIX_10_SIM_cfg.py --no_exec
```

The arguments common to the four stages and the library that are new since chapter 09:

| argument | meaning |
|---|---|
| `--filein file:...` | the transport-only file of chapter 09 (signal or library); its generator record is read, its SIM products are dropped from the output |
| `--processName SIMFULL` | the input already holds a process `SIM` (chapter 09), and `cmsRun` refuses two processes of the same name in one file |
| `--outputCommands "drop *_*_*_SIM"` | the transport-only `SimTrack`s, `SimVertex`s, `PSimHit`s and `PCaloHit`s are not copied: the output holds one set of simulation products, those of its own physics |
| `--customise_commands` | the physics switches of the stage, explained in steps 1-4 |

### The cmsRun jobs and their time

```bash
cd $J/test/10_SIM/out
env LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/biglib/' | paste -sd:) \
  cmsRun ../step2_SIM_B_10_SIM_cfg.py > step2_SIM_B_10_SIM.log 2>&1         # JourneyTransportPhysics: no biglib (chapter_09_G4.md)
cmsRun ../step2_SIM_B_Decay_10_SIM_cfg.py    > step2_SIM_B_Decay_10_SIM.log 2>&1
cmsRun ../step2_SIM_B_Decay_EM_10_SIM_cfg.py > step2_SIM_B_Decay_EM_10_SIM.log 2>&1
cmsRun ../step2_SIM_signal_10_SIM_cfg.py     > step2_SIM_signal_10_SIM.log 2>&1
cmsRun ../step2_SIM_pileup_10_SIM_cfg.py     > step2_SIM_pileup_10_SIM.log 2>&1     # 1000 events, about 33 minutes
cmsRun ../step3_MIX_10_SIM_cfg.py            > step3_MIX_10_SIM.log 2>&1            # the mixing, writes mixed/<station>/ and step3_MIX_10_SIM.root
```

All logs carry the banner `Geant4 version Name: geant4-11-02-patch-02 [MT] (21-June-2024)`, the `geant4core` tool
`11.2.2-52b9dc70f3ca8efebf82b291217bc6c2` of `$CMSSW_RELEASE_BASE/config/toolbox/el9_amd64_gcc12/tools/selected/geant4core.xml`.
The wall-clock times, from the time stamps of the logs (one thread each on a shared lxplus node with a load average of
5 to 27, so they vary by tens of per cent; the table "The jobs of run_10_SIM.sh" of the V1 chapter, moved here):

| job | configuration | time |
|---|---|---|
| the four stages (signal), 12 November 2026 | `step2_SIM_<stage>_10_SIM_cfg.py` | 52 to 71 s each, the event itself 12 s (`step2_SIM_signal_10_SIM.log`: `Begin processing ... 10:15:10`, `Closed file ... 10:15:22`) |
| the library (10b), 21 November 2026 | `step2_SIM_pileup_10_SIM_cfg.py` | 33 min: 76 s start-up, 1.9 s per collision (12:58:12 to 13:29:55) |
| `SimAnalyzer`, per stage | `common/simAnalyzer_cfg.py` | 6 to 10 s |
| `SimHitAnalyzer` (10a), (10b) | `common/simHitAnalyzer_cfg.py` | 17 s, 13 s |
| the mixing, `ANALYZE=0` | `step3_MIX_10_SIM_cfg.py` | 10 s |
| the mixing with its pages | the same | 3 min 31 s (19:37:43 to 19:41:14; of which `TRK` 1 min 38 s, `ALL` 1 min 35 s) |
| the ledger, the extras | `simLedger.py`, `simExtras_10_SIM.py` | 1 s, 8 s |
| the chapter from scratch | `run_10_SIM.sh` | about 38 min (`ANALYZE=0`: 35 min) |

The pages are PDF pages rendered to PNG by `pdftoppm -cropbox` (`plugins/PdfPng.h`, Rule E3-2). Before that, ROOT's own
PNG painted every marker once more, about 1.5 ms per marker and view, and the mixed pages took 4 h 39 min (run of
21 November 2026, 13:41, logs kept in `test/tmp/out_rootpng_10_SIM/`).

### The analysis of the chapter: the display and the ledger (B4)

The display of B4 is the `etaphi` page of the station `ALL` of the `SimHitAnalyzer` (step 5) for the signal and for the
mixed event. The ledger is `common/simLedger.py` (new in this chapter; no ROOT needed): it parses the `SimAnalyzer` logs
of the four stages (with the transport-only log of chapter 09 as first line: `nReaching`, `nSecondaries`,
`decay/EM/hadronic`, `nHits`, `sumELoss`, `nCells`, the `E by subdetector` and the b-system entries) and the `station`
blocks of the three `SimHitAnalyzer` logs:

```bash
cd $J/test/10_SIM/out
python3 ../../common/simLedger.py $J/test/10_SIM/out 10_SIM $J/test/09_G4/out/simAnalyzer_signal_09_G4.log > ledger_10_SIM.txt
```

## Step 1: the magnetic field bends the charged particles

```mermaid
flowchart LR
  in[("09_G4 signal, process SIM")] --> g4
  subgraph g4["g4SimHits (OscarMTProducer, SimG4Core/Application)"]
    fm["CMSFieldManager (SimG4Core/MagneticField)<br/>stepper CMSTDormandPrince45<br/>ConfigureForTrack: tracker / default / simple"] --> pl["JourneyTransportPhysics (plugins/)<br/>transport only"]
    pl --> sd["TkAccumulatingSensitiveDetector (SimG4CMS/Tracker)<br/>ZeroEnergyLoss = True"]
  end
  es["VolumeBasedMagneticFieldESProducerFromDB (MagneticField/GeomBuilder)<br/>MFGeometry_160812, MFConfig_160812_Run2_3_8T"] --> fm
  g4 --> out[("step2_SIM_B_10_SIM.root")]
  out --> sa["SimAnalyzer (plugins/SimAnalyzer.cc)<br/>simStage=2"]
```

### The commands

The customise lines of stage `B` (`stage_switches` and `run_sim` of `run_10_SIM.sh`):

| line | effect |
|---|---|
| `process.g4SimHits.UseMagneticField = cms.bool(True)` | the field map of the global tag is used (chapter 09 had `False`); `True` is the default, line 87 of `SimG4Core/Application/python/g4SimHits_cfi.py` |
| `Physics.type = 'SimG4Core/Physics/JourneyTransportPhysics'`, `G4TransportWithMSC = 0`, `G4GammaGeneralProcess = False`, `TrackerSD.ZeroEnergyLoss = True` | as in chapter 09 (`chapter_09_G4.md`): no process but the transportation, and the tracker records crossings with zero energy loss |

### Our analysis code

`common/simAnalyzer_cfg.py` with `simStage=2` (the options are in `chapter_09_G4.md`; `simStage=N` highlights the
stage in the right panel of every page: 1 transport, 2 + B, 3 + decays, 4 + EM, 5 + hadronic):

```bash
cd $J/test/10_SIM/out
for stage in B B_Decay B_Decay_EM signal; do
  case $stage in B) sw="B field on, Decay off|EM off, Had off"; n=2;; B_Decay) sw="B field on, Decay on|EM off, Had off"; n=3;;
    B_Decay_EM) sw="B field on, Decay on|EM on, Had off"; n=4;; signal) sw="B field on, Decay on|EM on, Had on"; n=5;; esac
  gen=0; [[ $stage == signal ]] && gen=5
  cmsRun ../../common/simAnalyzer_cfg.py inputFiles=file:$J/test/10_SIM/out/step2_SIM_${stage}_10_SIM.root \
    outputFile=simAnalyzer_${stage}_10_SIM.root maxEvents=1 eventsToProcess=1:1:1 simStage=$n genStages=$gen \
    globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended pdfFile=simAnalyzer_${stage}_10_SIM.pdf \
    sampleLabel="chapter 10_SIM: stage $stage|$sw|bbbar pTHat > 100 GeV, 13.6 TeV" > simAnalyzer_${stage}_10_SIM.log 2>&1
  pdftoppm -cropbox -r 110 -png simAnalyzer_${stage}_10_SIM.pdf simAnalyzer_${stage}_10_SIM_page
done
```

The pages of steps 1-4: 1 the primaries handed to Geant4, 2 the primaries at the tracker/calorimeter boundary, 3 the
secondaries by creator process, 4 the tracker and muon `PSimHit`s by subdetector, 5 the `PCaloHit`s summed per cell;
for `signal` the five generator pages of chapters 01-06 come first (`_page-01..05`), the SIM pages are `_page-06..10`.

`test/10_SIM/simExtras_10_SIM.py` (new; FWLite on the transport-only file of chapter 09, the four stage files, the
library and `simHits_mixed_10_SIM.log`; nothing is rerun) writes `out/extras_10_SIM.txt` in eight sections, one or two
per step: (1) the field, (2) the decays in flight, (3) conversions and bremsstrahlung, (4) nuclear interactions, (5) the
b and bbar systems in the calorimeters, (6) the followed photon in two runs, (7) the vertices and primaries of the 995
mixed collisions, (8) the library collisions at |z| = 203 m. It is the last command of `run_10_SIM.sh`:

```bash
cd $J/test && python3 10_SIM/simExtras_10_SIM.py > 10_SIM/out/extras_10_SIM.txt 2> 10_SIM/out/extras_10_SIM.log
```

A hit or a cell is attributed to a primary through the `SimTrack` / `SimVertex` parents, as the analyzers do; the b and
bbar systems are the status-1 descendants of the B- [829] and the B*+ [968] of `genParticles`, matched to the primaries
by the barcodes of `genParticles`. The creator process of a vertex is `SimVertex::processType()` mapped as in
`plugins/SimAnalyzer.cc`. The regions of a vertex: beam pipe r < 2.2 cm; pixel volume r < 20 cm, |z| < 55 cm; strip
volume r < 110 cm, |z| < 280 cm (the tracker volume of the conversion and interaction fractions); calorimeters r > 129
cm or |z| > 317.5 cm; preshower 303.5 < |z| < 317.5 cm; the rest "between the tracker and the calorimeters".

## Step 2: the decays in flight

```mermaid
flowchart LR
  in[("09_G4 signal")] --> g4
  subgraph g4["g4SimHits (OscarMTProducer)"]
    pl["FTFPCMS_BERT_EMM (SimG4Core/PhysicsLists/plugins)<br/>EMPhysics = False, HadPhysics = False<br/>G4DecayPhysics always"] --> st["StackingAction (SimG4Core/Application)<br/>SaveAllPrimaryDecayProductsAndConversions<br/>TrackNeutrino = False"]
  end
  g4 --> out[("step2_SIM_B_Decay_10_SIM.root")]
  out --> sa["SimAnalyzer, simStage=3"]
  out --> ex["simExtras_10_SIM.py (2)"]
```

### The commands

| line | effect |
|---|---|
| `process.g4SimHits.Physics.EMPhysics = cms.untracked.bool(False)`, `HadPhysics = cms.untracked.bool(False)` | the production list `FTFP_BERT_EMM` of `g4SimHits_cfi.py` (`Physics.type` untouched) with its electromagnetic constructor `CMSEmStandardPhysics` and its hadronic constructors off; `SimG4Core/PhysicsLists/plugins/FTFPCMS_BERT_EMM.cc` reads the two untracked flags and registers `G4DecayPhysics` in any case |
| `G4TransportWithMSC = 0`, `G4GammaGeneralProcess = False` | no coupling of the transportation to the multiple scattering and no general photon process when there is no EM physics (the defaults `2` / `True` refer to processes that do not exist) |
| `TrackerSD.ZeroEnergyLoss = True` | without ionisation no hit would be recorded (chapter 09) |

### Our analysis code

`SimAnalyzer` with `simStage=3`; section (2) of `extras_10_SIM.txt`.

## Step 3: the electromagnetic physics: energy loss, conversions, showers

```mermaid
flowchart LR
  in[("09_G4 signal")] --> g4
  subgraph g4["g4SimHits (OscarMTProducer)"]
    pl["FTFPCMS_BERT_EMM, EMPhysics = True<br/>CMSEmStandardPhysics (SimG4Core/PhysicsLists/src)<br/>+ G4EmExtraPhysics"] --> cuts["production cuts per region<br/>*ProdCuts.xml of the geometry payload"]
    cuts --> tsd["TkAccumulatingSensitiveDetector<br/>energy loss recorded"]
    cuts --> csd["ECalSD, HCalSD (SimG4CMS/Calo)<br/>CaloSD.EminHits"]
  end
  g4 --> out[("step2_SIM_B_Decay_EM_10_SIM.root")]
  out --> sa["SimAnalyzer, simStage=4"]
  out --> ex["simExtras_10_SIM.py (3), (6)"]
```

### The commands

| line | effect |
|---|---|
| `process.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)`, `HadPhysics = cms.untracked.bool(False)` | the EM constructors on; the transportation options and `ZeroEnergyLoss` keep their defaults (`G4TransportWithMSC = 2`, `G4GammaGeneralProcess = True`, `ZeroEnergyLoss = False`) |

### Our analysis code

`SimAnalyzer` with `simStage=4`; sections (3) and (6) of `extras_10_SIM.txt`.

## Step 4: the hadronic physics: the full simulation

```mermaid
flowchart LR
  in[("09_G4 signal")] --> g4
  subgraph g4["g4SimHits (OscarMTProducer) = the production SIM step"]
    pl["FTFPCMS_BERT_EMM: EM + G4HadronElasticPhysics<br/>CMSHadronPhysicsFTFP_BERT (EminFTFP 3, EmaxBERT 6, EmaxBERTpi 12)<br/>G4StoppingPhysics, G4IonPhysics"] --> st["StackingAction: Russian roulette<br/>gamma below 5 MeV, neutrons below 10 MeV"]
    st --> sd["TrackerSD, ECalSD, HCalSD (Birks), MuonSD"]
  end
  g4 --> out[("step2_SIM_signal_10_SIM.root (10a)<br/>chapters 10, 11")]
  out --> sa["SimAnalyzer, simStage=5, genStages=5"]
  out --> ex["simExtras_10_SIM.py (4), (5)"]
```

### The commands

| line | effect |
|---|---|
| `process.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)`, `HadPhysics = cms.untracked.bool(True)` | both are the defaults: this stage is the production `SIM` step, with only `UseMagneticField = True` (also the default) written out |

### Our analysis code

`SimAnalyzer` with `simStage=5 genStages=5`; sections (4) and (5) of `extras_10_SIM.txt`.

## Step 5: the hits of the signal, detector by detector

```mermaid
flowchart LR
  in[("step2_SIM_signal_10_SIM.root")] --> sha
  geo["GeometryRecoDB (trackerGeometryDB, CaloGeometry, muon geometries)<br/>global tag 150X_mcRun3_2025_realistic_v1"] --> sha
  subgraph sha["SimHitAnalyzer (plugins/SimHitAnalyzer.cc), common/simHitAnalyzer_cfg.py"]
    st["stations TRK, ECAL, HCAL, MUON, ALL<br/>views rz, xy, etaphi (+ rzUpDown for ALL)"] --> hl["highlight: the leading primary per kind<br/>labelled, cells circled, never joined"]
  end
  sha --> pdf["signal/station/simHits_signal_10_SIM_station_run1_event1.pdf<br/>+ PNG via pdftoppm (plugins/PdfPng.h)"]
  sha --> log["simHits_signal_10_SIM.log"]
  in2[("step2_SIM_pileup_10_SIM.root, event 747")] --> sha2["the same, (10b)"] --> pdf2["pileup/station/"]
```

### The commands

The `SimHitAnalyzer` is new in this chapter. The two runs on the SIM files (the mixed sample is drawn inside the mixing
job, step 6):

```bash
cd $J/test/10_SIM/out
ARGS="era=Run3_2025 globalTag=auto:phase1_2025_realistic geometry=DB:Extended highlight=1 highlightPtMin=2 savePNG=1 printHits=0 maxEvents=-1"
cmsRun ../../common/simHitAnalyzer_cfg.py inputFiles=file:$J/test/10_SIM/out/step2_SIM_signal_10_SIM.root outputDir=$J/test/10_SIM/out/signal \
  prefix=simHits_signal_10_SIM eventsToProcess=1:1:1 $ARGS \
  sampleLabel="chapter 10_SIM (10a)|the signal: bbbar, pTHat > 100 GeV|full Geant4 physics|2025 detector, no pileup" > simHits_signal_10_SIM.log 2>&1
cmsRun ../../common/simHitAnalyzer_cfg.py inputFiles=file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root outputDir=$J/test/10_SIM/out/pileup \
  prefix=simHits_pileup_10_SIM eventsToProcess=1:1:747 $ARGS \
  sampleLabel="chapter 10_SIM (10b)|one pileup collision, event 747|full Geant4 physics|SoftQCD inelastic, 13.6 TeV|2025 detector, no signal" > simHits_pileup_10_SIM.log 2>&1
```

| option | meaning |
|---|---|
| `era`, `globalTag`, `geometry` | the reco geometry (`GeometryRecoDB`) that places the hits and draws the detector elements in grey (the defaults of the config are the Phase-2 ones, `Phase2C17I13M9`, `auto:phase2_realistic_T33`, `ExtendedRun4D110`, so the script passes the 2025 values) |
| `outputDir`, `prefix` | one directory per station, `<outputDir>/<station>/<prefix>_<station>_run1_event1.pdf` and `_<view>_run1_event1.png` |
| `eventsToProcess` | the event: `1:1:1` for the signal, `1:1:747` (library event `SKIP+1`) for the pileup sample |
| `stations` | a subset of `TRK,ECAL,HCAL,MUON,ALL` (default all) |
| `highlight=1`, `highlightPtMin=2` | label the leading primary of every kind above 2 GeV of pT next to its hits and circle its calorimeter cells; hits are never joined into lines (they come from a whole family of descendants; tracks belong to the reconstruction) |
| `savePNG=1` | every page also as PNG, rendered from the closed PDF by `pdftoppm -cropbox` (`plugins/PdfPng.h`, 1396 x 872 pixels) |
| `printHits=1` | print every primary with its hits per station (not used) |
| `hcalTestNumbering` | the HCAL hits carry the test numbering of the simulation (`DataFormats/HcalDetId/src/HcalTestNumbering.cc`), converted to cells |

### Our analysis code

`plugins/SimHitAnalyzer.cc` reads the `PSimHit` and `PCaloHit` collections of `g4SimHits` (or, in the mixing job, the
`CrossingFrame`s `mix:g4SimHits<Collection>`), places every hit with the reco geometry (tracker hits from the local
position on their module, with the tracker alignment of the global tag; calorimeter hits at the centre of their
cell), attributes it to the primary it descends from through the `SimTrack` / `SimVertex` parents and colours it by the
kind of that primary (charged hadron, neutral hadron, photon, e±, "no stored ancestor" for a hit whose track was not
written out). Per station it writes one PDF with the r-z, x-y (barrel elements) and eta-phi pages; `ALL` adds `rzUpDown`
(r signed by the half of the detector, |r| < 300 cm). The log has per station: hits and cells, hits by subdetector and
layer, hits by kind (cells and their energy for the calorimeters), primaries with hits, the energy by subdetector, the
followed primaries, one line per view. Set in `python/simHitAnalyzer_cff.py`, not on the command line: `rUpDownMax=300`
for `ALL`, `binPileupAbove=100000` and `pileupBins=120` for the mixing job (Rule E3-2: a station with more pileup hits and
cells than that, TRK, ECAL and ALL of the mixed event, draws its pileup binned, one box per bin whose area is
log10(1 + N) / log10(1 + Nmax), filled by the three bunch-crossing classes as nested squares in proportion to their
counts).

The tracker hit times and the calorimeter hit times quoted in step 5 are read with the FWLite block of "The numbers",
step 5; the HF energies with the HF scan of the same section.

## Step 6: the pileup library and the mixing

```mermaid
flowchart LR
  lib9[("09_G4 library, 1000 collisions")] --> g4l["g4SimHits, full physics<br/>initialSeed 20243"] --> lib[("step2_SIM_pileup_10_SIM.root (10b), 226 MB")]
  sig[("step2_SIM_signal_10_SIM.root (10a)")] --> mix
  lib --> src
  subgraph mix["mix: MixingModule (SimGeneral/MixingModule/plugins), mix_POISSON_average_cfi"]
    src["EmbeddedRootSource (IOPool/Input), sequential = True<br/>PileUp::CalculatePileup (Mixing/Base): Poisson 60 per bx, bx -12..3"] --> cf["CrossingFrame per collection<br/>times + 25 ns x bx, EncodedEventId"]
    dg["digitizers = PSet() (python/mixOnly_cff.py)"]
  end
  cf --> sha["SimHitAnalyzer on mix:g4SimHits... (python/simHitAnalyzer_cff.py)"] --> pages["mixed/station/, simHits_mixed_10_SIM.log"]
  mix --> pb["CrossingFramePlaybackInfoNew mix"] --> out[("step3_MIX_10_SIM.root -> chapter 11, playback")]
```

### The commands

The library job differs from the signal stage by the input (`--filein file:$LIB`), `-n -1` (all 1000 events) and one
customise line:

| line | effect |
|---|---|
| `process.RandomNumberGeneratorService.g4SimHits.initialSeed = 20243` | the Geant4 seed of the library, `PUSEED + 2`, so that its showers do not reuse the random sequence of the signal |

The arguments of the mixing job (`step3`) that are new:

| argument | meaning |
|---|---|
| `--filein file:.../step2_SIM_signal_10_SIM.root` | the full-physics signal (10a) |
| `--pileup "AVE_60_BX_25ns,{'N': 60, 'B': (-12, 3)}"` | the scenario `AVE_60_BX_25ns` of `Configuration/StandardSequences/python/Mixing.py` (line 162: `mix_POISSON_average_cfi`, `BX 25`, `B (-12,3)`, `N 60`), with the dictionary written out so that `PU` and `BUNCHES` of the script decide: `process.mix.input.nbPileupEvents.averageNumber = 60`, `minBunch = -12`, `maxBunch = 3` (lines 109-112 of `step3_MIX_10_SIM_cfg.py`) |
| `--pileup_input file:.../step2_SIM_pileup_10_SIM.root` | the library (10b), read by the secondary source of the module `mix` |
| `-s DIGI:pdigi_valid` | the DIGI step; its sequence is replaced by `mixOnly` with the module `mix` alone |
| `--processName MIX` | the process name of the mixing job (the input holds `GEN`, `GENJET`, `SIMFULL`) |
| `--datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG` | the full content of the input is copied to the output, except what the `inputCommands` of the DIGI step's source drop (lines 33-51 of `step3_MIX_10_SIM_cfg.py`: `genParticles`, `genMet*`, the `GENJET` jets) |
| `--outputCommands "drop *_mix_*_*,keep CrossingFramePlaybackInfoNew_mix_*_*"` | nothing of the module `mix` is written except the `CrossingFramePlaybackInfoNew` (the `CrossingFrame`s are transient anyway) |
| `--customise_commands` | `process.mix.input.sequential = True` (the library is read from its first event on, in order; the default picks a random start); `process.source.eventsToProcess = '1:1:1'`; `mixOnly(process, outputDir=..., sampleLabel=..., prefix=..., highlight=1, highlightPtMin=2, savePNG=True, printHits=False)`. With `ANALYZE=0` the script writes `mixOnly(process)`: the mixing and its playback record only |

The random engine of `mix` keeps the seed of the release, `initialSeed = 12345` (`IOMC/RandomEngine/python/IOMC_cff.py`,
line 33), the seed of the generator-level draw of chapter 08 (`MIXSEED`, `chapter_08_PU.md`).

### Our analysis code

`python/mixOnly_cff.py` (new): `process.mix.digitizers = cms.PSet()` (no digitiser, no `TrackingTruth` accumulator);
the `EDAlias`es of `SimGeneral/MixingModule/python/aliases_cfi.py` that point at products of the digitisers inside
`mix` (`simSiPixelDigis`, `simSiStripDigis`, `simEcalUnsuppressedDigis`, `simHcalUnsuppressedDigis`, ...) are deleted,
they would fail the alias check at start-up; `process.digitisation_step = cms.Path(process.mix)`; with `outputDir`
given, `addSimHitAnalyzer` of `python/simHitAnalyzer_cff.py` puts the `SimHitAnalyzer` on an `EndPath`, reading the
`CrossingFrame` products `mix:g4SimHits<Collection>` (it asks the `MixingModule` for the crossing frames of every
hit collection and of the `SimTrack`s / `SimVertex`s: `mixObjects.mixSH.crossingFrames`, `mixCH.crossingFrames`,
`mixTracks.makeCrossingFrame`, lines 98-101 of the cff; by default only those its digitisers need are built). In the mixed sample it draws the signal hits by kind on top and
the pileup underneath coloured by bunch crossing (olive early, blue in time, red late; a calorimeter cell takes the
colour of the origin with most of its energy), and its log lists every mixed collision with its bunch crossing,
primaries, `SimTrack`s, `SimVertex`s, vertex z and time, and the "events per bx" line. The script extracts the analyzer
lines from the job log and checks the in-time collisions against `SKIP` / `NPU`:

```bash
cd $J/test/10_SIM/out
grep -E "^SimHitAnalyzer|^  pileup mixed|^    pileup event|^  station|^    hits by|^    primaries with hits|^    energy by|^    signal and pileup|^    followed|^    view " \
  step3_MIX_10_SIM.log > simHits_mixed_10_SIM.log
```

## The output file

The stage files and the library have the same content: the generator record of chapters 06-08 (process `GEN`) and the
generator jets of chapter 07 (`GENJET`), as in chapter 09, and the NEW simulation products of process `SIMFULL`, the
same labels and types as the transport-only products of process `SIM` of chapter 09, which are dropped. The `SIMFULL`
lines of `edmDumpEventContent file:10_SIM/out/step2_SIM_signal_10_SIM.root`:

```
edm::RandomEngineStates               "randomEngineStateProducer"   ""                "SIMFULL"
edm::TriggerResults                   "TriggerResults"            ""                "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "CaloHitsTk"      "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "EcalHitsEB"      "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "EcalHitsEE"      "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "EcalHitsES"      "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "HcalHits"        "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "TotemHitsT2Scint"   "SIMFULL"
vector<PCaloHit>                      "g4SimHits"                 "ZDCHITS"         "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "BCM1FHits"       "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "BHMHits"         "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "BSCHits"         "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "CTPPSPixelHits"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "CTPPSTimingHits"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "MuonCSCHits"     "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "MuonDTHits"      "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "MuonGEMHits"     "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "MuonME0Hits"     "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "MuonRPCHits"     "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "PLTHits"         "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TotemHitsRP"     "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TotemHitsT1"     "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsPixelBarrelHighTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsPixelBarrelLowTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsPixelEndcapHighTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsPixelEndcapLowTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTECHighTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTECLowTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTIBHighTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTIBLowTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTIDHighTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTIDLowTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTOBHighTof"   "SIMFULL"
vector<PSimHit>                       "g4SimHits"                 "TrackerHitsTOBLowTof"   "SIMFULL"
vector<SimTrack>                      "g4SimHits"                 ""                "SIMFULL"
vector<SimVertex>                     "g4SimHits"                 ""                "SIMFULL"
```

Sizes for our event (`edmEventSize -v file:10_SIM/out/step2_SIM_signal_10_SIM.root`, uncompressed / compressed bytes):
`TrackerHitsTECLowTof` 532 375 / 200 551, `SimTracks` 485 659 / 160 460, `EcalHitsEE` 510 117 / 153 366, `EcalHitsEB`
235 109 / 80 680, `TrackerHitsTIBLowTof` 122 303 / 48 720, `TrackerHitsTOBLowTof` 104 831 / 42 317,
`TrackerHitsPixelEndcapLowTof` 102 239 / 41 971, `TrackerHitsPixelBarrelLowTof` 97 767 / 41 370, `TrackerHitsTIDLowTof`
102 231 / 40 296, `SimVertexs` 59 083 / 27 921, `HcalHits` 83 337 / 26 874, `EcalHitsES` 38 277 / 15 618,
`TrackerHitsTECHighTof` 12 493 / 6861; all branches 3 442 236 / 1 183 491. Files: `step2_SIM_signal_10_SIM.root`
1 193 880 bytes, `step2_SIM_pileup_10_SIM.root` 225 737 667 bytes (1000 events). A one-event file is dominated by fixed
costs; the bytes per hit of the large collections are the meaningful numbers (TEC: 200 551 / 5191 = 39 bytes per hit
on disk).

`step3_MIX_10_SIM.root` (`edmDumpEventContent`): the `GEN` products `generator`, `LHCTransport`, `generatorSmeared`,
`randomEngineStateProducer`, `TriggerResults` and the `TriggerResults` of `GENJET` (the `genParticles`, `genMet*` and the
`GENJET` jets are dropped by the `inputCommands` of the source, lines 33-51 of the configuration), all the `SIMFULL` products above, and two NEW ones:

```
CrossingFramePlaybackInfoNew     "mix"                       ""                "MIX"
edm::TriggerResults              "TriggerResults"            ""                "MIX"
```

`CrossingFramePlaybackInfoNew_mix__MIX` takes 32 793 bytes uncompressed, 3592 on disk (`edmEventSize -v`); the file is
1 156 100 bytes. It records, per bunch crossing, which library events were mixed: the input of the playback of chapter 11.

## The numbers

Every number of the .tex, with its source. `ledger_10_SIM.txt` and `extras_10_SIM.txt` are listed in full at the end;
the FWLite blocks below are run from `test/` and print exactly the numbers quoted.

### What this chapter is about, From the previous chapter

| quoted | from |
|---|---|
| 571 primaries of 634 stable particles, 6923 GeV, 471.7 GeV of pT | `09_G4/out/ledger_09_G4.txt`, line `1:1:1` of (9a) |
| 557 at the boundary, 6734 crossings, 459 HF cells, 1511 HF counts | `ledger_10_SIM.txt`, line `Transport (09)` |
| library events 747-810 in time, `SKIP = 746`, `NPU = 64` | `common/jitjet_common.sh`; the `events per bx` line of `simHits_mixed_10_SIM.log` |
| b system 8 of 9, 56.8 GeV at (-1.55, -2.09); bbar 16 of 16, 114.2 GeV at (-3.75, 1.01) | page 1 line of `simAnalyzer_B_10_SIM.log`: `b system: n=8/9 pt=56.8234 eta=-1.55313 phi=-2.08847 \| bbar system: n=16/16 pt=114.174 eta=-3.74697 phi=1.01039` |
| vertex (0.028, -0.017, 3.11) cm | the same line, `PV=(0.0276598,-0.0169037,3.11193)` |
| the 2024 settings gave the same files | section "The 2024 and the 2025 settings" below |
| ECAL 362 GeV, HB+HE 1.9 GeV, 1849 HF counts | page 5 line of `simAnalyzer_signal_10_SIM.log`: `EB=67.989(5521) EE=293.66(6214) ES=0.245266(1069) HB=0.217328(173) HE=1.66239(648) HO=3.73269e-06(1) HF=1849(531)` (energy and cells) |
| chain figure: 7019 crossings, 41 decays, 230 conversions, 1355 secondaries, 464 653 SimTracks, 746/64/185, 2 106 681 tracker hits | steps 1-6 below |

### Step 1: the field (`extras_10_SIM.txt`, section 1; `simAnalyzer_B_10_SIM.log`)

| quoted | from |
|---|---|
| looper threshold 0.735 GeV, R = 0.88 m x pT | 0.3 x 3.8 T x 1.29 m / 2; 1 / (0.3 x 3.8) = 0.877 m/GeV; r = 1.29 m the EB face (`simHits_signal_10_SIM.log` element extents) |
| 277 charged primaries, 159 in \|eta\| < 2.5, 114 below 0.735 GeV, median 0.48 GeV, "almost three quarters" | extras (1): `charged primaries with \|eta\| < 2.5: 159; pT < 0.735 GeV: 114; median pT 0.48 GeV`; 114 / 159 = 72 % |
| 54 in the barrel (\|eta\| < 1.48), 53 reach | extras (1): `with pT < 0.735 GeV and \|eta\| < 1.479 ...: 54, of which reaching: 53` |
| 552 instead of 557; the five lost (four pions 0.03-0.2 GeV at 2.5 < \|eta\| < 5.4, one pi- 0.45 GeV at eta = -1.01) | extras (1), the five lines `pi+- charge ...` |
| 6734 -> 7019, 276 of the 285 new from the slow charged primaries, neutral 3283 | extras (1): `transport 2480, B 2756`; 2756 - 2480 = 276; 7019 - 6734 = 285; `neutral ... transport 3283, B 3283` |
| the pi+: pT 13.31 GeV, eta -1.545, r = 123.3 cm, z = -272.8 cm, 0.0518 rad, 6.4 cm | extras (1), line `pi+ followed` |
| R = 11.7 m, 0.0528 rad, 2 % weaker, sagitta 1.3 cm | 13.31 / (0.3 x 3.8) = 11.68 m; asin(1.233 / (2 x 11.68)) = 0.0528; 0.0518 / 0.0528 = 0.981; 1.1^2 / (8 x 11.68) = 0.0130 m |
| b system 56.6 GeV at the boundary, (-1.56, -2.06); 19 not reaching | `simAnalyzer_B_10_SIM.log`, page 2: `nReaching=552 nNotReaching=19 \| b system at the boundary: n=8/8 pt=56.6345 eta=-1.55618 phi=-2.06419` |

The release parameters of step 1 (all under `$CMSSW_RELEASE_BASE/src`):

| parameter | value | file (line) |
|---|---|---|
| `UseMagneticField` | `True` | `SimG4Core/Application/python/g4SimHits_cfi.py` (87) |
| `MagneticField.ConfGlobalMFM` | the block | same (142-177) |
| `Stepper` | `CMSTDormandPrince45` | same |
| `EnergyThTracker`, `RmaxTracker`, `ZmaxTracker` | `0.2` GeV, `8000` mm, `11000` mm | same (153-155) |
| `DeltaOneStep`, `DeltaOneStepTracker` | `0.001` mm, `1e-4` mm | same (157, 158) |
| `DeltaChord`, `DeltaChordTracker` | `0.002` mm, `0.001` mm | same (160, 161) |
| `EnergyThSimple`, `DeltaChordSimple` | `0.015` GeV, `0.1` mm | same (168, 169) |
| the choice per track | tracker chord finder if `Ekin > EnergyThTracker` and `isInsideTracker` (r < `RmaxTracker`, \|z\| < `ZmaxTracker`); simple one if `Ekin <= EnergyThSimple` or in vacuum; else the default | `SimG4Core/MagneticField/src/CMSFieldManager.cc` (140-153, 186-191) |
| the field map | `MFGeometry_160812` (`MFGeometryFileRcd`), `MFConfig_160812_Run2_3_8T` (`MagFieldConfigRcd`, label `3.8T`; the record also holds 0T to 4T) | `conddb list 150X_mcRun3_2025_realistic_v1` (`auto:phase1_2025_realistic`, `Configuration/AlCa/python/autoCond.py` line 107) |

### Step 1, yellow: the tracker chord tolerance is never read (release CMSSW_15_0_5)

`SimG4Core/MagneticField/src/CMSFieldManager.cc`, lines 61-62:

```
  m_dChord = p.getParameter<double>("DeltaChord") * CLHEP::mm;
  m_dChordTracker = p.getParameter<double>("DeltaChord") * CLHEP::mm;
```

and line 210, in `setChordFinderForTracker()`: `m_currChordFinder->SetDeltaChord(m_dChordTracker);`. The parameter
`DeltaChordTracker = cms.double(0.001)` is defined at line 161 of `g4SimHits_cfi.py` (and is in the effective
configuration of `Run3_2025` and of `Phase2C17I13M9`, dumped below) but is read by no file of
`SimG4Core/MagneticField`, `SimG4Core/Application/{python,src,interface}` or `SimG4Core/Configuration/python` (grep of
those directories; it appears only in the cfi). The other tracker tolerances are read from their own parameters (lines
64, 66: `DeltaOneStepTracker`, `DeltaIntersectionTracker`). Check:

```bash
sed -n 59,67p $CMSSW_RELEASE_BASE/src/SimG4Core/MagneticField/src/CMSFieldManager.cc
grep -rn "DeltaChordTracker" $CMSSW_RELEASE_BASE/src/SimG4Core/MagneticField $CMSSW_RELEASE_BASE/src/SimG4Core/Application/python
```

The effect on our event (2 um instead of 1 um for every track above 0.2 GeV inside r < 8 m, |z| < 11 m) was not
measured: it would need a rerun of the stage, which the chapter does not do.

### Step 2: the decays (`extras_10_SIM.txt`, section 2)

| quoted | from |
|---|---|
| 41 decays, 66 daughters | extras (2): `41 decay vertices with a stored daughter, 66 daughters`; also `nSimVertices=70` - 29 generator vertices = 41 |
| 12 pi -> mu, 3 K -> mu, 10 K0S (7 to pi+ pi-, 3 to pi0 pi0), seven pi0 -> gamma gamma vertices, 7 Lambda/Lambdabar, 2 Sigma-bar | extras (2), the decay lines (6 + 1 vertices of `111`: one with a single stored photon) |
| 10 beam pipe, 12 pixel, 18 strips, 1 calorimeters | extras (2), the location lines |
| 552 -> 507 | `simAnalyzer_B_Decay_10_SIM.log`, page 2: `nReaching=507` |
| the K0S: E 20.6 GeV, pT 7.96 GeV, m = 0.498 GeV, r = 80.2 cm, z = -188.5 cm | extras (2): `b system: K0S of pT 7.96 GeV (E 20.63) decayed at r = 80.2 cm, z = -188.5 cm into pi+- pi+-` |
| beta gamma = 41, mean flight 1.1 m, 2.08 m, 15 % | p = 20.62 GeV, m(K0S) = 0.4976 GeV, c tau = 2.684 cm (PDG): 41.4 x 2.684 = 111 cm; sqrt(80.2^2 + (188.5 + 3.11)^2) = 207.7 cm = 1.87 mean flights, exp(-1.87) = 0.15 |
| c tau of pi, K, K0S, Lambda: 7.8 m, 3.7 m, 2.7 cm, 7.9 cm | PDG |
| 7 of 8 at the boundary, 48.7 GeV | `simAnalyzer_B_Decay_10_SIM.log`, page 2: `b system at the boundary: n=7/8 pt=48.6762` |
| `SaveAllPrimaryDecayProductsAndConversions = True`, `TrackNeutrino = False` | `g4SimHits_cfi.py` (316, 308) |
| `G4DecayPhysics` registered whatever `EMPhysics`, `HadPhysics` | `SimG4Core/PhysicsLists/plugins/FTFPCMS_BERT_EMM.cc` (the constructor) |

### Step 3: the EM physics (`extras_10_SIM.txt`, sections 3 and 6; `simAnalyzer_B_Decay_EM_10_SIM.log`)

| quoted | from |
|---|---|
| 666 EM secondaries: 430 e+e- of 230 conversions, 213 bremsstrahlung, 20 delta rays, 3 Compton | `simAnalyzer_B_Decay_EM_10_SIM.log`, page 3; extras (3), stage B_Decay_EM |
| conversions 1 + 16 + 121 + 41 + 4 + 47 | extras (3), stage B_Decay_EM, location line |
| 29 photons, 18 converted (EM stage), 15 (full) | extras (3), the lines `0.0 <= \|eta\| < 2.5: 29, converted ...: 18` and `: 15` |
| t = 0.9 to 1.2 X0 | 1 - exp(-7t/9) = 15/29, 18/29: t = -(9/7) ln(14/29) = 0.94, -(9/7) ln(11/29) = 1.25 |
| 1.17 GeV, 0.15 MeV per crossing (0.23 full) | 1.16607 GeV / 7861 hits; 2.33358 GeV / 10 272 hits |
| 0.12 MeV for a MIP in 300 um of silicon | 1.664 MeV cm2/g x 2.329 g/cm3 (PDG) x 0.03 cm = 0.116 MeV |
| X0 = 0.89 cm, R_M ~ 2 cm, E_c ~ 9 MeV (PbWO4), crystals 22-23 cm, 2.2 / 2.9 cm | PDG; the CMS ECAL crystal dimensions |
| shower maximum 8.5 X0, 7.6 cm | ln(44 000 / 9) = 8.49; 8.49 x 0.89 cm = 7.56 cm |
| 8467 cells, EB 46.8, EE 190.5 GeV; 522 muon hits; HB 0.15 GeV; b system 77.9 GeV | `simAnalyzer_B_Decay_EM_10_SIM.log`, pages 4, 5: `muon=522`, `EB=46.7952(3009) EE=190.504(3567) HB=0.150422(52)`, `E_ECAL=77.9357` |
| the photon: E 44.27, pT 17.73, eta -1.566; converts r = 112 cm, z = -254 cm / r = 3.0 cm, z = -3.7 cm | extras (3), both stages, line `followed gamma` |
| table of the photon (156 / 466 crystals, 42.79 / 39.45 GeV, 28.57 / 7.80, 38.11 / 18.56, 6 / 38, 0 / 171 tracker hits) | extras (6), both stages |
| 11 % never reached a crystal | 100 % - 89 % (extras (6), stage signal) |
| 733 secondaries, 49 of the b system | `simAnalyzer_B_Decay_EM_10_SIM.log`, page 3: `nSecondaries=733 ... b system: n=49` |

The release parameters of step 3:

| parameter | value | file (line) |
|---|---|---|
| msc defaults | range factor 0.2, `fMinimal` | `SimG4Core/PhysicsLists/src/CMSEmStandardPhysics.cc` (56-57) |
| msc in `HcalRegion`, `HGCalRegion` | Urban model, `G4MscRangeFactor` 0.04, `UseSafety` ("e-/e+ msc for HCAL and HGCAL using the Urban model") | same (112-113, 142-152; added per region at 173-177, or 185-189 without `G4TransportWithMSC`) |
| production cuts (gamma / e- / e+) | `TrackerDeadRegion` 1 mm, `TrackerSensRegion` 0.1 mm, `TrackerPixelDeadRegion` 1 mm, `TrackerPixelSensRegion` 0.01 mm | `Geometry/TrackerSimData/data/PhaseI/trackerProdCuts.xml` (13-16, 63-66, 72-75, 86-89) |
| | `EcalRegion` 1 mm, `APDRegion` 0.005 mm | `Geometry/EcalSimData/data/EcalProdCuts.xml` (6-17) |
| the files of the 2024/2025 geometry | the nine `*ProdCuts.xml` included by `Geometry/CMSCommonData/data/dd4hep/cmsExtendedGeometry2024.xml` (213-214, 373-379) | the source of the geometry payload of the global tag (chapter 09) |
| `DefaultCutValue`, `G4TrackingCut` | `1.0` cm, `0.025` MeV | `g4SimHits_cfi.py` (192, 195) |
| `CaloSD.EminHits` | `(0.015, 0.010, 0.0, 0.0, 0.0)` MeV, i.e. 15 keV EB, 10 keV EE (`CaloSD.cc` 86-99: `eminHits[k] * CLHEP::MeV`) | `g4SimHits_cfi.py` (385) |

All the production regions of the 2024/2025 geometry (the table 10.3 of the V1 chapter, moved here; `CMSCutsRegion`,
`ProdCutsForGamma`, `ProdCutsForElectrons`, `ProdCutsForPositrons` with their `PartSelector`s):

| file | region: volumes -> gamma / e- / e+ |
| --- | --- |
| `Geometry/TrackerSimData/data/PhaseI/trackerProdCuts.xml` | `TrackerDeadRegion`: `//Tracker` -> 1 mm; `TrackerSensRegion`: 44 strip `*Active*` volumes -> 0.1 mm; `TrackerPixelDeadRegion`: `PixelBarrel`, `PixelForwardZplus/Zminus` -> 1 mm; `TrackerPixelSensRegion`: `PixelBarrelActiveFull0-3`, `PixelForwardSensor*` -> 0.01 mm |
| `Geometry/TrackerSimData/data/trackerProdCutsBEAM.xml` | `BeamPipe`: `BeamTube1` -> 0.01 mm; `BeamPipeOutside`: `BEAM.*` -> 1 mm; `BeamPipeVacuum`: `BeamVacuum.*` -> 1 mm |
| `Geometry/EcalSimData/data/EcalProdCuts.xml` | `EcalRegion`: `ECAL` -> 1 mm; `APDRegion`: `EAPD.*`, `EATJ.*` -> 0.005 mm |
| `Geometry/EcalSimData/data/ESProdCuts.xml` | `PreshowerRegion`: `SF` -> 1 mm; `PreshowerSensRegion`: `SFSX`, `SFSY` -> 0.1 mm |
| `Geometry/HcalSimData/data/HcalProdCuts/2021/v2/HcalProdCuts.xml` | `HcalRegion`: `CALO`, `MBAT`, `MBBT.*` (the HO), `VCAL` -> 1 mm |
| `Geometry/MuonSimData/data/muonProdCuts/2021/v3/muonProdCuts.xml` | `Muon`: `MUON` -> 100 / 10 / 10 mm; `MuonIron`: `MGNT`, `YB*`, `COI*`, ... (17 selectors) -> 1 mm; `MuonChamber`: `MB.*N`, `MB.*P`, `ME.*Space`, `RR.*`, `GE.*` -> 1 / 0.002 / 0.002 mm; `MuonSensitive_DT-CSC` -> 25 mm / 1 mm / 2.5 m; `MuonSensitive_RPC` -> 8.5 m / 8 mm / 2.5 m (comment "10 keV for gamma/e-, 1 MeV for e+") |
| `Geometry/ForwardSimData/data/ForwardShieldProdCuts.xml`, `bhmProdCuts/2021/v1/bhmProdCuts.xml`, `zdcProdCuts/2021/v3/zdcProdCuts.xml` | `QuadRegion` -> 10 / 1 / 1 mm; `BHMRegion` -> 10 / 1 / 1 mm; `ZDCRegion` (`ZDC`, `RPD`) -> 1 mm |

### Step 3, red: a 30 um production cut in the whole HGCal (release CMSSW_15_0_5)

`Geometry/HGCalSimData/data/hgcProdCutsv15.xml`, lines 5-14: `SpecPar hgcalprodcuts`, `PartSelector` `//HGCal`,
`//HGCalEE`, `//HGCalHEsil`, `//HGCalHEmix`, `CMSCutsRegion = HGCalRegion`, `ProdCutsForElectrons`, `Protons`,
`Positrons`, `Gamma` all `0.03*mm`. Included by `Geometry/CMSCommonData/python/cmsExtendedGeometryRun4D110XML_cfi.py`
(the geometry D110 of the default Phase-2 era), line 119, next to `HcalProdCuts/2030/v1/HcalProdCuts.xml` (line 117:
`HcalRegion`, 1 mm for e-, e+, gamma, protons, lines 9-13 of that file) and `EcalProdCuts.xml` (line 118). The 773 EM
secondaries are `simAnalyzer_signal_10_SIM.log`, page 3. "1400 collisions per event at PU 200": 200 per crossing in
the seven crossings -3..3 of the Phase-2 window (`AVE_200_BX_25ns`, `chapter_08_PU.md`). The CPU cost was not measured
(no Phase-2 job in the book).

```bash
cat $CMSSW_RELEASE_BASE/src/Geometry/HGCalSimData/data/hgcProdCutsv15.xml
sed -n 114,124p $CMSSW_RELEASE_BASE/src/Geometry/CMSCommonData/python/cmsExtendedGeometryRun4D110XML_cfi.py
```

### Step 4: the hadronic physics (`extras_10_SIM.txt`, sections 4 and 5; `simAnalyzer_signal_10_SIM.log`)

| quoted | from |
|---|---|
| 385 inelastic, 1 elastic; 1355 secondaries in 739 new vertices; decays 196; 773 EM | `simAnalyzer_signal_10_SIM.log`, page 3: `nSecondaries=1355 decay=196 EM=773 hadronic=386 ... hadron elastic=1 hadron inelastic=385`; `nSimVertices=768` - 29 = 739 |
| 142 vertices: 4 + 13 + 85 + 26 + 14 | extras (4), location line (14 = 9 calorimeters + 5 preshower) |
| 178 pi, 62 pi0, 60 n, 58 p, from 102 pi, 10 p, 10 n | extras (4), `their secondaries by kind`, `parents` |
| 73 hadrons, 19 (26 %) interact in the tracker, 0.3 lambda_I | extras (4): `0.0 <= \|eta\| < 2.5: 73, with a nuclear interaction inside the tracker volume: 19 (26 %)`; -ln(1 - 19/73) = 0.30 |
| 2933 more tracker hits, 10 272, 2232 without a stored track | 10 272 - 7339; `simAnalyzer_signal_10_SIM.log`, page 4: `noSimTrack=2232` |
| HB 0.22, HE 1.66 GeV; 310 at the boundary | page 5 and page 2 of the same log |
| lambda_I 20 cm (PbWO4), 16 cm (brass); two hadrons in three | PDG; 1 - exp(-23 / 20.3) = 0.68 |
| sampling factors about 125 (HB), 186 to 211 (HE) | `SimCalorimetry/HcalSimProducers/python/hcalSimParameters_cfi.py`, `hb.samplingFactors` (66-70: 124.45-143.52), `he.samplingFactors` (85-88: 186.12-210.55) |
| b system: 140.3 GeV in 8 primaries (44.3, 32.6, 26.6, 20.6, 10.9, 4.1, 0.8, 0.4); 3 of 8 at the boundary, 24.4 GeV | extras (5); `simAnalyzer_signal_10_SIM.log`, page 2: `n=3/8 pt=24.3503` |
| ECAL 63.6 GeV (6.23 in 364 EB, 57.32 in 895 EE, 0.02 ES); HCAL 0.386 GeV in 122 cells | extras (5): `EB 6.229 (364 cells), EE 57.323 (895 cells), ES 0.024 (96 cells), HB 0.010 (17 cells), HE 0.376 (105 cells)`; 0.010 + 0.376; 17 + 105 |
| about 73 GeV | 0.010 x 125 + 0.376 x 190 = 72.7 |
| bbar: 2421 GeV in 16 primaries, 9.9 GeV ECAL, 987 HF counts | extras (5): `E = 2421.4 GeV`, `EB 0.540 ... EE 9.353 ... ES 0.012 ... HF 987.000` |
| figure: 1452 cells of the b system, 671 of the bbar; 26 793 hits in 14 157 cells | page 5 of the log: `nHits=26793 nCells=14157`, `nCells=1452`, `nCells=671` |

The release parameters of step 4:

| parameter | value | file (line) |
|---|---|---|
| `EminFTFP`, `EmaxBERT`, `EmaxBERTpi` | `3.`, `6.`, `12.` GeV | `g4SimHits_cfi.py` (217-221) |
| the constructors | `CMSEmStandardPhysics`, `G4EmExtraPhysics`, `G4DecayPhysics`, `G4HadronElasticPhysics`, `CMSHadronPhysicsFTFP_BERT(minFTFP, maxBERT, maxBERTpi, ...)`, `G4StoppingPhysics`, `G4IonPhysics` | `SimG4Core/PhysicsLists/plugins/FTFPCMS_BERT_EMM.cc` |
| `RusRoGammaEnergyLimit`, `RusRo{Ecal,Hcal,MuonIron,PreShower,Castor,ZDC,World}Gamma` | `5.0` MeV, `0.3` | `g4SimHits_cfi.py` (317-325) |
| `RusRoNeutronEnergyLimit`, `RusRo{...}Neutron` | `10.0` MeV, `0.1` | same (326-334) |
| the roulette | `if (prob < 1.0 && Ekin < elim)`: survive with `prob`, weight `currentWeight / prob` | `SimG4Core/Application/src/StackingAction.cc` (341-347) |
| `HCalSD.UseBirkLaw`, `BirkC3`, `BirkC2`, `BirkC1`, comment | `True`, `1.75`, `0.142`, `0.0060`, "Values of Birks constants from NIM 80 (1970) 239-244: as implemented in Geant3 required correction due to biased computation of enery deposition" | `g4SimHits_cfi.py` (426-432) |
| `ECalSD.UseBirkLaw`, `BirkL3Parametrization`, `BirkSlope`, `BirkCut`, `BirkC1` | `True`, `True`, `0.253694`, `0.1`, `0.03333` | same (403-409) |

### Step 4, red: no Russian roulette in the HGCal (release CMSSW_15_0_5)

`g4SimHits_cfi.py` line 324 `RusRoHGcalGamma = cms.double(1.3)`, line 333 `RusRoHGcalNeutron = cms.double(1.1)`.
`SimG4Core/Application/src/StackingAction.cc` line 341: `if (prob < 1.0 && aTrack->GetKineticEnergy() < elim) {`;
line 399: `if ((gRusRoHGcal < 1.0 || nRusRoHGcal < 1.0) && rname == "HGCalRegion") { regionHGcal = reg; }`, so with 1.3
and 1.1 the region is not even registered. The effective configurations (dump below): `RusRoHGcalGamma = 1.3`,
`RusRoHGcalNeutron = 1.1`, `RusRoEcalGamma = 0.3`, `RusRoEcalNeutron = 0.1` in both `Run3_2025` and `Phase2C17I13M9`
(the `StackingAction` blocks are identical). The CPU cost was not measured.

```bash
sed -n 316,335p $CMSSW_RELEASE_BASE/src/SimG4Core/Application/python/g4SimHits_cfi.py
sed -n 339,347p $CMSSW_RELEASE_BASE/src/SimG4Core/Application/src/StackingAction.cc
sed -n 398,400p $CMSSW_RELEASE_BASE/src/SimG4Core/Application/src/StackingAction.cc
```

### Step 4, red: Birks constants of 1970 for the HGCal tiles (release CMSSW_15_0_5)

| item | value | file (line) |
|---|---|---|
| `HGCScintSD.EminHit`, `UseBirkLaw`, `BirkC3`, `BirkC2`, `BirkC1` | `0.0`, `True`, `1.75`, `0.142`, `0.0060` | `g4SimHits_cfi.py` (567-574) |
| the same in the Phase-2 dump | `HGCScintSD = cms.PSet(BirkC1 = 0.006, BirkC2 = 0.142, BirkC3 = 1.75, ..., UseBirkLaw = True)` | the dump below; no modifier of `g4SimHits_cfi.py` touches `HGCScintSD` or `HCalSD` |
| the material of the tiles | `HGCalHEScintillatorSensitive` made of `materials:H_Scintillator` | `Geometry/HGCalCommonData/data/hgcalHEmix/v17/hgcalHEmix.xml` (128, 133), in D110 |
| `H_Scintillator`, `Scintillator` | both `density="1.032*g/cm3"`, Carbon 0.91512109, Hydrogen 0.084878906 (C 0.915, H 0.085 in the chapter) | `Geometry/CMSCommonData/data/materials/2021/v1/materials.xml` (1931, 3466), the materials file of D110 (line 8 of its `_cfi.py`) |
| the Birks parameters of `HGCScintSD` | read at lines 54-57, applied as a weight at line 139 | `SimG4CMS/Calo/src/HGCScintSD.cc` |
| other scintillators with the same constants | `TotemT2ScintSD` (1.75, 0.142, 0.006); `AHCalSD` (1.75, 0.142, 0.0052) | `g4SimHits_cfi.py` (601-605, 664-668) |

### Step 5: the hits of the signal (`simHits_signal_10_SIM.log`; FWLite)

| quoted | from |
|---|---|
| 10 272 tracker hits (PXB 929, PXF 973, TIB 1182, TID 975, TOB 1022, TEC 5191), 293 of 571 primaries | `simAnalyzer_signal_10_SIM.log` page 4 (by subdetector); `ledger_10_SIM.txt`, sample signal, `TRK` |
| PXB 397, 221, 179, 132 | `simHits_signal_10_SIM.log`, station `TRK`: `PXB/1=397 PXB/2=221 PXB/3=179 PXB/4=132` |
| by kind 4999 / 890 / 2013 / 138 / 2232 | `ledger_10_SIM.txt`, `TRK by kind` |
| 171 hits of the photon, 203 of the K0S, followed primaries (pi+ 13.3, K0S 15.7, gamma 17.7, e- 5.0, HF pi+ 30.6 GeV of pT) | `simHits_signal_10_SIM.log`, line `followed primaries` of `TRK`, `HCAL` (the "GeV" of a label is the pT of the primary) |
| the K0S: E 338.5 GeV, eta -3.77, interaction at r = 2.2 cm, z = -43.7 cm | extras (4), line `followed K0S of the bbar jet` |
| the electron: pT 5.0, E 10.95 GeV | extras (3), line `followed e` |
| 10 063 LowTof, 209 HighTof (36-499 ns); 1862 of 7273 EB hits (3.3 of 68.0 GeV) later than 25 ns | the FWLite block below |
| ECAL 24 262 hits in 12 804 cells (EB 5521, EE 6214, ES 1069), 366 primaries; 162 / 144 / 47.4 / 7.1 GeV | `ledger_10_SIM.txt`, `ECAL` and `by kind`; the hits: FWLite below (7273 + 15 867 + 1122) |
| photon 270 cells 42.0 GeV, pi+ 35 cells 3.4 GeV | `simHits_signal_10_SIM.log`, line `followed primaries` of `ECAL`: `#pi^{+} 13.3 GeV (#eta -1.54), 3.43 GeV in 35 cells; ... #gamma 17.7 GeV (#eta -1.57), 42.03 GeV in 270 cells` |
| HCAL 2531 hits in 1353 cells (HB 173, HE 648, HO 1, HF 531), 266 primaries; 809 of 1849 HF counts in 19 cells | `ledger_10_SIM.txt`, `HCAL`; `simHits_signal_10_SIM.log`, `HCAL`: `#pi^{+} 30.6 GeV (#eta -3.74), 809 (HF units) in 19 HF cells` |
| 512 of 571 with a hit; 59 others | `ledger_10_SIM.txt`, `ALL`; 571 - 512 |
| `TrackerSD.EnergyThresholdForPersistencyInGeV` 0.2, `CaloSD.EminTrack` 1.0 GeV, `TmaxHits` (500, 500, 500, 500, 2000) ns | `g4SimHits_cfi.py` (367, 382, 387); the tracker cut is compared with the kinetic energy, `SimG4CMS/Tracker/src/TkAccumulatingSensitiveDetector.cc` line 153 |
| the HF front face at \|z\| = 1115 cm (figure of step 5) | `simHits_signal_10_SIM.log`, element extents: `HF: r = 14.5344 - 122.904, \|z\| = 1115 - 1137` |
| the HF library: `HFShowerLibrary_run3_v7.root` by `run3_HFSL` of `Run3` | `Geometry/HcalSimData/python/HFParameters_cff.py` (44-45: `FileName`, `FileVersion = 3`, `EqualizeTimeShift = True`); `Configuration/Eras/python/Era_Run3_cff.py` (23) |
| sixteen energies 2-1000 GeV; the top bin reused above 1000 GeV | `SimG4CMS/Calo/src/HFShowerLibrary.cc`: `BranchEvt` empty (new format), `loadEventInfo` (560-568: `nMomBin_ = 16`, `pmom_ = {2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 250, 350, 500, 1000}` GeV), interpolation below the top bin, `extrapolate` (656-669: `int(E/1000) + 1` records of the top bin) |
| one count per photon (``1 GeV'') | `SimG4CMS/Calo/src/HCalSD.cc`, `getFromHFLibrary` (737-777: `edepositEM` or `edepositHAD = 1. * CLHEP::GeV` per library hit) |
| the hardest primary aimed at the HF: 643 GeV, none above 1000 GeV | the HF scan below (also extras (4): the followed pi+ of the bbar jet, `E = 642.9 GeV`) |

The tracker and calorimeter hit times of the signal (FWLite, from `test/`):

    python3 - 10_SIM/out/step2_SIM_signal_10_SIM.root <<'EOF'
    import sys, ROOT
    from DataFormats.FWLite import Events, Handle
    ROOT.gErrorIgnoreLevel = ROOT.kError
    hs, hc = Handle('std::vector<PSimHit>'), Handle('std::vector<PCaloHit>')
    ev = next(iter(Events('file:' + sys.argv[1])))
    tot = {'Low': 0, 'High': 0}
    for det in ('PixelBarrel', 'PixelEndcap', 'TIB', 'TID', 'TOB', 'TEC'):
        out = []
        for tof in ('Low', 'High'):
            ev.getByLabel('g4SimHits', 'TrackerHits%s%sTof' % (det, tof), hs)
            hits = list(hs.product()); tot[tof] += len(hits)
            t = [h.timeOfFlight() for h in hits]
            out.append('%sTof %5d hits, tof %.1f-%.1f ns' % (tof, len(hits), min(t), max(t)))
        print('%-12s %s;  %s' % (det, out[0], out[1]))
    print('tracker hits: LowTof %d, HighTof %d' % (tot['Low'], tot['High']))
    for c in ('EcalHitsEB', 'EcalHitsEE', 'EcalHitsES', 'HcalHits'):
        ev.getByLabel('g4SimHits', c, hc)
        hits = list(hc.product())
        late = [h for h in hits if h.time() > 25.]
        print('%-10s %5d hits, E %.3f, tmax %.1f ns; later than 25 ns: %d hits, E %.2f'
              % (c, len(hits), sum(h.energy() for h in hits), max(h.time() for h in hits), len(late), sum(h.energy() for h in late)))
    EOF

Its output:

```
PixelBarrel  LowTof   915 hits, tof 0.2-21.8 ns;  HighTof    14 hits, tof 36.9-469.5 ns
PixelEndcap  LowTof   958 hits, tof 1.1-26.8 ns;  HighTof    15 hits, tof 37.2-257.0 ns
TIB          LowTof  1152 hits, tof 1.0-35.8 ns;  HighTof    30 hits, tof 36.3-252.2 ns
TID          LowTof   959 hits, tof 2.8-35.7 ns;  HighTof    16 hits, tof 39.8-83.8 ns
TOB          LowTof   984 hits, tof 2.3-36.1 ns;  HighTof    38 hits, tof 37.1-499.0 ns
TEC          LowTof  5095 hits, tof 4.3-36.2 ns;  HighTof    96 hits, tof 36.2-441.0 ns
tracker hits: LowTof 10063, HighTof 209
EcalHitsEB  7273 hits, E 67.989, tmax 481.5 ns; later than 25 ns: 1862 hits, E 3.34
EcalHitsEE 15867 hits, E 293.660, tmax 497.0 ns; later than 25 ns: 2005 hits, E 8.00
EcalHitsES  1122 hits, E 0.245, tmax 25.5 ns; later than 25 ns: 3 hits, E 0.00
HcalHits    2531 hits, E 1850.880, tmax 498.9 ns; later than 25 ns: 1795 hits, E 1849.29
```

("Later than about 36 ns" in the chapter is the boundary that these ranges show: every LowTof hit is at most 36.2 ns,
every HighTof hit at least 36.2 ns.)

The HF scan: the primaries aimed at the HF (2.9 < |eta| < 5.2, muons excepted) of the signal, of the in-time
collisions and of the 995 mixed library collisions, and the highest energy among them (FWLite, from `test/`, about 10 s):

    python3 - 10_SIM/out/step2_SIM_signal_10_SIM.root 10_SIM/out/step2_SIM_pileup_10_SIM.root <<'EOF'
    import sys, math, ROOT
    from DataFormats.FWLite import Events, Handle
    ROOT.gErrorIgnoreLevel = ROOT.kError
    h = Handle('std::vector<SimTrack>')
    def scan(fn, first=1, last=10**9):          # primaries aimed at the HF (2.9 < |eta| < 5.2), muons excepted
        n = nhf = nhi = 0; emax = 0.
        for ev in Events('file:' + fn):
            k = ev.eventAuxiliary().event()
            if k < first or k > last: continue
            ev.getByLabel('g4SimHits', h)
            for t in h.product():
                if t.genpartIndex() <= 0: continue
                p = t.momentum(); pt = math.hypot(p.Px(), p.Py())
                if pt <= 0: continue
                if 2.9 < abs(math.asinh(p.Pz() / pt)) < 5.2 and abs(t.type()) != 13:
                    nhf += 1; emax = max(emax, p.E()); nhi += p.E() >= 1000.
            n += 1
        return n, nhf, nhi, emax
    for name, args in (('signal', (sys.argv[1],)), ('in time, library 747-810', (sys.argv[2], 747, 810)), ('library 1-995', (sys.argv[2], 1, 995))):
        print('%-25s %4d events: %5d primaries aimed at the HF, %d of them above 1000 GeV, the highest %.0f GeV' % ((name,) + scan(*args)))
    EOF

Its output:

```
signal                       1 events:   198 primaries aimed at the HF, 0 of them above 1000 GeV, the highest 643 GeV
in time, library 747-810    64 events:  3408 primaries aimed at the HF, 0 of them above 1000 GeV, the highest 198 GeV
library 1-995              995 events: 60200 primaries aimed at the HF, 0 of them above 1000 GeV, the highest 497 GeV
```

The extrapolation of the library above 1 TeV therefore does not touch our event; the library file of the release
(`$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/SimG4CMS/Calo/data/HFShowerLibrary_run3_v7.root`) has the tree
`HFSimHits` with the branches `emParticles`, `hadParticles` and 159 999 entries. The Phase-2 era uses the same library
(`HFLibraryFileBlock` identical in the two dumps below; `Phase2` is built on `Run3_noMkFit`,
`Configuration/Eras/python/Era_Phase2_cff.py` line 23, which keeps `run3_HFSL`); the HF of D110 is built from the same
XML (chapter 09). Not a red block: nothing in the release says the library should differ for Phase-2.

### Step 5, red: no hit threshold for the new calorimeters (release CMSSW_15_0_5)

| item | value | file (line) |
|---|---|---|
| `CaloSD.HCNames`, `EminHits`, `TmaxHits` | `('EcalHitsEB','EcalHitsEE','EcalHitsES','HcalHits','ZDCHITS')`, `(0.015, 0.010, 0.0, 0.0, 0.0)` MeV, `(500, 500, 500, 500, 2000)` ns; identical in the Phase-2 dump | `g4SimHits_cfi.py` (384-387) |
| a collection not in `HCNames` | `eminHit(0.)` (line 43), `tmaxHit = TmaxHit` = 1000 ns (line 59); the list is searched at lines 86-99 | `SimG4CMS/Calo/src/CaloSD.cc` |
| `CaloHits` of the Phase-2 era | `CalibrationHGCHitsEE`, `HEback`, `HEfront`, `CaloHitsTk`, `EcalHitsEB`, `HFNoseHits`, `HGCHitsEE`, `HEback`, `HEfront`, `HcalHits`, `ZDCHITS` (no `EcalHitsEE`, `EcalHitsES`) | the dump below (diff) |
| `HGCSD.TimeSliceUnit`, `EminHit` | `0.001` ns, `0.0` | `g4SimHits_cfi.py` (547, 549); read in `SimG4CMS/Calo/src/HGCalSD.cc` (42, 62) |
| `HGCScintSD.EminHit`; its time slice | `0.0` (567); takes `HGCSD.TimeSliceUnit` | `g4SimHits_cfi.py`; `SimG4CMS/Calo/src/HGCScintSD.cc` (41, 51) |
| `ECalSD.TimeSliceUnit` | `1` ns (Run 3); `0.001` with `StoreLayerTimeSim = True` in the Phase-2 dump (`phase2_timing`) | `g4SimHits_cfi.py` (412) |
| 3430 GeV in the ECAL from the 64 in-time collisions | the library block of step 6 below: `bx 0 ... ECAL 3429.7 GeV` |

### Step 5, red: no MTD hit makes its track persistent (release CMSSW_15_0_5)

`g4SimHits_cfi.py`, lines 536-544: `MtdSD = cms.PSet(... TimeSliceUnit = cms.double(0.01), ... EnergyThresholdForPersistencyInGeV = cms.double(1e9), # keep temporarily old behaviour`
and `EnergyThresholdForHistoryInGeV = cms.double(1e9) # keep temporarily old behaviour)`. `SimG4CMS/Forward/src/MtdSD.cc`,
lines 47-48: `energyCut = ...("EnergyThresholdForPersistencyInGeV") * CLHEP::GeV;     //default must be 0.5`,
`energyHistoryCut = ...("EnergyThresholdForHistoryInGeV") * CLHEP::GeV;  //default must be 0.05`, then
`setCuts(energyCut, energyHistoryCut)` (line 50). `SimG4CMS/Forward/src/TimingSD.cc`: defaults `1.e+9` (lines 53-54),
`setCuts` (90-96), and lines 163-165: `if (incidentEnergy > energyCut) { info = cmsTrackInformation(theTrack); info->setStoreTrack(); ...}`.
The Phase-2 dump: `EnergyThresholdForPersistencyInGeV = cms.double(1000000000.0)`, the same for the history. The
tracker value 0.2 GeV: `TrackerSD.EnergyThresholdForPersistencyInGeV`, line 367.

```bash
sed -n 536,544p $CMSSW_RELEASE_BASE/src/SimG4Core/Application/python/g4SimHits_cfi.py
sed -n 47,50p $CMSSW_RELEASE_BASE/src/SimG4CMS/Forward/src/MtdSD.cc
sed -n 159,172p $CMSSW_RELEASE_BASE/src/SimG4CMS/Forward/src/TimingSD.cc
```

### Step 5, red: the HF fibres cannot age in Geant4 (release CMSSW_15_0_5)

| item | value | file (line) |
|---|---|---|
| `HCalSD.HBDarkening`, `HEDarkening`, `HFDarkening`; `HFDarkeningParameterBlock` | `False`, `False`, `False`; the dose table (`SimG4CMS/Calo/python/HFDarkeningParams_cff.py`) | `g4SimHits_cfi.py` (446-448, 456); `False` in the Phase-2 dump |
| `HCalSD` reads `HFDarkening` tracked | `bool agingFlagHF = m_HC.getParameter<bool>("HFDarkening");` (96); the darkening is built only if the flag is on (251-252) and applied as a weight (347-360) | `SimG4CMS/Calo/src/HCalSD.cc` |
| `ageHcal` | `hcaldigi.DelivLuminosity` (131); comment "these lines need to be further activated by turning on 'complete' aging for HF" (133); `g4SimHits.HCalSD.InstLuminosity`, `DelivLuminosity` (134-136); then `ageHB`, `ageHE`, `ageHF` (the digitiser, `ageHF` lines 57-62: `hcaldigi.HFDarkening = cms.bool(turnon)`), `ageSiPM` | `SLHCUpgradeSimulations/Configuration/python/aging.py` |
| `hf_complete_aging` | `process.g4SimHits.HCalSD.HFDarkening = cms.untracked.bool(True)` (180), `hcaldigi.HFDarkening = cms.untracked.bool(False)` (182) | same (178-183) |
| who calls `hf_complete_aging` | nobody: `customise_aging_300/1000/3000` (lines 240-258) call `ageHcal`, `turn_off_HE_aging`, `ageEcal`, `agedHGCal`, `agedHFNose`; grep of `SLHCUpgradeSimulations/Configuration/python` and `Configuration/PyReleaseValidation/python` finds the name only at its definition | |
| tracked against untracked | "Parameter '...' is designated as tracked in the code, but is designated as untracked in the configuration file" (`StatusMismatch`) | `FWCore/ParameterSet/src/ParameterSet.cc` (233-241) |
| the digitiser reads its flag tracked too | `bool agingFlagHF = ps.getParameter<bool>("HFDarkening");` | `SimCalorimetry/HcalSimProducers/src/HcalDigitizer.cc` (127) |

```bash
sed -n 129,147p $CMSSW_RELEASE_BASE/src/SLHCUpgradeSimulations/Configuration/python/aging.py
sed -n 178,183p $CMSSW_RELEASE_BASE/src/SLHCUpgradeSimulations/Configuration/python/aging.py
grep -rn "hf_complete_aging" $CMSSW_RELEASE_BASE/src/SLHCUpgradeSimulations/Configuration/python $CMSSW_RELEASE_BASE/src/Configuration/PyReleaseValidation/python
sed -n 92,97p $CMSSW_RELEASE_BASE/src/SimG4CMS/Calo/src/HCalSD.cc
```

### Step 6: the pileup (`simHits_pileup_10_SIM.log`, `simHits_mixed_10_SIM.log`, `extras_10_SIM.txt` sections 7-8; FWLite)

| quoted | from |
|---|---|
| library: 150 266 primaries, 464 653 SimTracks, 2 101 876 tracker hits | the library block below, first line |
| event 747: 22 primaries (21 from the vertex + one PPS proton of 6799.8 GeV), 55 SimTracks, 136 tracker hits, 131 ECAL cells with 1.1 GeV, 72 HCAL cells | `09_G4/out/ledger_09_G4.txt`, line `1:1:747` of (9b): `21 ... \| 1 (6799.8)`; `ledger_10_SIM.txt`, sample pileup; the 1.1 GeV: `EB=0.232 GeV EE=0.86 GeV ES=0.00141 GeV` of `simHits_pileup_10_SIM.log` |
| z = -203 m | `SimTransport/PPSProtonTransport/python/CommonParameters_cfi.py` (`PPSRegionStart_45/56 = 203`); the vertices at z = -20300 cm of extras (8) |
| the draw 71 ... 54 / 64 / 63 62 60; library events 1-746, 747-810, 811-995 | `simHits_mixed_10_SIM.log`: `events per bx: -12:71 -11:68 -10:54 -9:59 -8:52 -7:61 -6:76 -5:59 -4:65 -3:59 -2:68 -1:54 0:64 1:63 2:62 3:60`; cumulative sums; the draw of chapter 08 (`08_PU/out/draw_08_PU.txt`) |
| 149 894 primaries (114 093, 8804, 26 997), 1 to 754, median 90 | `simHits_mixed_10_SIM.log` (`pileup mixed in ...`); extras (7), line `all` |
| vertices r.m.s. 3.58 cm, 13 within 1 mm of the signal vertex | extras (7), first line |
| tracker 2 096 409 = 1 588 361 + 125 625 + 382 423; about 2000 per collision | `ledger_10_SIM.txt`, mixed `TRK by kind`; 2129, 1963, 2067 per collision |
| 0.49 %, 7.6 % | 10 272 / 2 106 681; 10 272 / (10 272 + 125 625) |
| PXB layer 1: 89 824 hits, 397 of the signal | `simHits_mixed_10_SIM.log`, station `ALL`, `PXB/1=89824`; `simHits_signal_10_SIM.log` `PXB/1=397` |
| bx -12..-4: 1 216 638 tracker hits, 575 of 838 muon hits | the library block below, line `bx -12..-4` |
| every EB and EE crystal hit (61 200, 14 648) | `simHits_mixed_10_SIM.log`, `EB=61200 EE=14648`, against the detector elements of `simHits_signal_10_SIM.log` (`EB=61200 EE=14648`) |
| pileup 158 148 cells with 56 400 GeV; signal 12 804 cells, 362 GeV; 699 cells with 150 GeV | `ledger_10_SIM.txt`, mixed `ECAL` (`699 cells dominated by the signal, 158148 by pileup`; 52 900 + 797 + 2730 = 56 427; 21.8 + 11.6 + 111 + 6.07 = 150) |
| in time: 3430 GeV deposited, 6980 cells with 797 GeV dominated | the library block below (`bx 0 ... ECAL 3429.7 GeV`); `ledger_10_SIM.txt`, `pileup, in-time (bx 0)=6980(797 GeV)` |
| photon 37 crystals with 41.7 GeV | `simHits_mixed_10_SIM.log`, `followed primaries` of `ECAL`: `#gamma 17.7 GeV (#eta -1.57), 41.69 GeV in 37 cells` |
| HCAL 15 791 cells, 69 of the signal; the HF pi+ 2 of 19 cells | `ledger_10_SIM.txt`; `simHits_mixed_10_SIM.log`, `HCAL`: `#pi^{+} 30.6 GeV (#eta -3.74), 311 (HF units) in 2 HF cells` |
| muon 838 hits, 639 early | `ledger_10_SIM.txt`, `MUON` |
| 353 of 571 primaries | `ledger_10_SIM.txt`, mixed `ALL` |
| `AVE_60_BX_25ns` | `Configuration/StandardSequences/python/Mixing.py` line 162: `addMixingScenario("AVE_60_BX_25ns",{'file': 'SimGeneral.MixingModule.mix_POISSON_average_cfi','BX':25, 'B': (-12,3), 'N': 60})` |
| seed 12345 | `IOMC/RandomEngine/python/IOMC_cff.py` lines 32-33 (`mix = cms.PSet(initialSeed = cms.untracked.uint32(12345), ...`) |
| premixing keeps the muon SimHits | `SimGeneral/MixingModule/python/mixObjects_cfi.py`: `pcrossingFrames = cms.untracked.vstring()` (50), `premix_stage1.toModify(mixSimHits, pcrossingFrames = [...]` (52-58: the CSC, DT, RPC hits), `+ MuonGEMHits` with `run3_GEM` (247-249); `premix_stage1`, `premix_stage2`: `Configuration/ProcessModifiers/python/premix_stage{1,2}_cff.py` |
| the Phase-2 window (bx -3..3) | `chapter_08_PU.md` (`AVE_200_BX_25ns`, `Mixing.py`) |

Tracker and muon hits and ECAL energies of the library by the classes of the draw (FWLite, from `test/`, about 10 s):

    python3 - 10_SIM/out/step2_SIM_pileup_10_SIM.root <<'EOF'
    import sys, ROOT
    from DataFormats.FWLite import Events, Handle
    ROOT.gErrorIgnoreLevel = ROOT.kError
    nbx = [71, 68, 54, 59, 52, 61, 76, 59, 65, 59, 68, 54, 64, 63, 62, 60]      # the draw, bx -12 .. +3
    first = [1 + sum(nbx[:i]) for i in range(16)]                               # first library event of each bx
    classes = [('bx -12..-1', 1, 746), ('bx 0', 747, 810), ('bx +1..+3', 811, 995), ('bx -12..-4', 1, first[9] - 1)]
    trk = ['TrackerHits%s%sTof' % (d, t) for d in ('PixelBarrel', 'PixelEndcap', 'TIB', 'TID', 'TOB', 'TEC') for t in ('Low', 'High')]
    muo = ['MuonDTHits', 'MuonCSCHits', 'MuonRPCHits', 'MuonGEMHits']
    ht, hs, hc = Handle('std::vector<SimTrack>'), Handle('std::vector<PSimHit>'), Handle('std::vector<PCaloHit>')
    s = {c[0]: dict(n=0, prim=0, tracks=0, trk=0, muon=0, eb=0., ee=0., es=0.) for c in classes}
    allev = dict(n=0, prim=0, tracks=0, trk=0)
    for ev in Events('file:' + sys.argv[1]):
        k = ev.eventAuxiliary().event()
        ev.getByLabel('g4SimHits', ht); tracks = ht.product()
        prim = sum(1 for t in tracks if t.genpartIndex() > 0)
        ntrk = 0
        for c in trk:
            ev.getByLabel('g4SimHits', c, hs); ntrk += hs.product().size()
        allev['n'] += 1; allev['prim'] += prim; allev['tracks'] += tracks.size(); allev['trk'] += ntrk
        mine = [c[0] for c in classes if c[1] <= k <= c[2]]
        if not mine: continue
        nmu = 0
        for c in muo:
            ev.getByLabel('g4SimHits', c, hs); nmu += hs.product().size()
        e = {}
        for c, key in (('EcalHitsEB', 'eb'), ('EcalHitsEE', 'ee'), ('EcalHitsES', 'es')):
            ev.getByLabel('g4SimHits', c, hc); e[key] = sum(h.energy() for h in hc.product())
        for m in mine:
            d = s[m]; d['n'] += 1; d['prim'] += prim; d['tracks'] += tracks.size(); d['trk'] += ntrk; d['muon'] += nmu
            for key in e: d[key] += e[key]
    print('library: %(n)d collisions, %(prim)d primaries, %(tracks)d SimTracks, %(trk)d tracker hits' % allev)
    for name, a, b in classes:
        d = s[name]
        print('%-10s (library events %3d-%3d): %3d collisions, %6d primaries, %6d SimTracks, %7d tracker hits, %3d muon hits, ECAL %.1f GeV (EB %.1f, EE %.1f, ES %.1f)'
              % (name, a, b, d['n'], d['prim'], d['tracks'], d['trk'], d['muon'], d['eb'] + d['ee'] + d['es'], d['eb'], d['ee'], d['es']))
    EOF

Its output:

```
library: 1000 collisions, 150266 primaries, 464653 SimTracks, 2101876 tracker hits
bx -12..-1 (library events   1-746): 746 collisions, 114093 primaries, 354098 SimTracks, 1588361 tracker hits, 639 muon hits, ECAL 42577.5 GeV (EB 9134.5, EE 33410.2, ES 32.7)
bx 0       (library events 747-810):  64 collisions,   8804 primaries,  26785 SimTracks,  125625 tracker hits,  75 muon hits, ECAL 3429.7 GeV (EB 776.5, EE 2650.6, ES 2.6)
bx +1..+3  (library events 811-995): 185 collisions,  26997 primaries,  82779 SimTracks,  382423 tracker hits, 124 muon hits, ECAL 10229.6 GeV (EB 2157.0, EE 8064.7, ES 7.8)
bx -12..-4 (library events   1-565): 565 collisions,  87150 primaries, 270105 SimTracks, 1216638 tracker hits, 575 muon hits, ECAL 32662.2 GeV (EB 6973.4, EE 25663.8, ES 24.9)
```

The class sums equal the mixed log (1 588 361 / 125 625 / 382 423 tracker hits, 639 / 75 / 124 muon hits, 114 093 /
8804 / 26 997 primaries): the `MixingModule` copies the library hits unchanged and only shifts their times. The ECAL
sum of the 995 collisions, 42 577.5 + 3429.7 + 10 229.6 = 56 236.8 GeV, plus the signal's 361.9 GeV gives the 56 600 GeV
of the mixed ledger (the log: `EB=12136 GeV EE=44419 GeV ES=43.4 GeV`, 56 598 GeV).

### Step 6, yellow: the draw depends on the digitisers (release CMSSW_15_0_5)

| item | value | file (line) |
|---|---|---|
| the order | `BMixingModule::produce` (284) calls `initializeEvent(e, setup)` (292), `addSignals(e, setup)` (296), `doPileUp(e, setup)` (299) | `Mixing/Base/src/BMixingModule.cc` |
| `addSignals` | `accumulateEvent(e, setup)`: every digitiser (`digiAccumulators_`) accumulates the signal (360-372, 682-688) | `SimGeneral/MixingModule/plugins/MixingModule.cc` |
| the draw | `PileUp::CalculatePileup` (419), on the engine of the module (`rng->getEngine(streamID)`, 404-409; `setRandomEngine`, 412) | `Mixing/Base/src/PileUp.cc` |
| the playback | `MixingModule.cc` (416-483, cited by `chapter_11_DIGI.md`); chapter 11 sets `process.mix.playback = cms.untracked.bool(True)` | |
| the effect seen in the book | with the digitisers and the window bx -1..1, the same seed gave 65 / 67 / 56 collisions instead of 71 / 68 / 54 (an earlier run of chapter 11, `chapter_11_DIGI.md`, "Why playback") | |

```bash
sed -n 284,300p $CMSSW_RELEASE_BASE/src/Mixing/Base/src/BMixingModule.cc
sed -n 360,372p $CMSSW_RELEASE_BASE/src/SimGeneral/MixingModule/plugins/MixingModule.cc
sed -n 404,432p $CMSSW_RELEASE_BASE/src/Mixing/Base/src/PileUp.cc
```

### Ledger and display: `ledger_10_SIM.txt` (in full)

```
== simLedger 10_SIM (/afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/10_SIM/out)
-- the Geant4 physics switched on stage by stage (SimAnalyzer, event 1)
stage            primaries reachCal secondaries (decay/EM/had)          trk+mu hits eLoss[GeV]  caloCell E EB/EE/HB/HE/HF               b system: pt0 ptCal E_ECAL E_HCAL
Transport (09)    571/634       557           0 (0/0/0)                        6734          0       459 0/0/0.00/0.00/1511             56.8234 56.8234 0 0
B                 571/634       552           0 (0/0/0)                        7019          0       454 0/0/0.00/0.00/1533             56.8234 56.6345 0 0
B_Decay           571/634       507          66 (66/0/0)                       7304          0       451 0/0/0.00/0.00/1607             56.8234 48.6762 0 0
B_Decay_EM        571/634       378         733 (67/666/0)                     7861    1.16607      8467 47/191/0.15/1.34/1599          56.8234 25.9738 77.9357 0.0421658
signal            571/634       310        1355 (196/773/386)                 10272    2.33358     14157 68/294/0.22/1.66/1849          56.8234 24.3503 63.5766 0.385802
-- the three samples, station by station (SimHitAnalyzer)
sample signal: SimHitAnalyzer run 1 event 1: 1926 SimTracks, 571 primaries handed to Geant4, PV = (0.0276598, -0.0169037, 3.11193) cm
  TRK   10272 PSimHits, 0 PCaloHits in 0 cells
        by kind: charged hadron=4999 neutral hadron=890 photon=2013 e^{#pm}=138 no stored ancestor=2232
        primaries with hits: 293 of 571
  ECAL  0 PSimHits, 24262 PCaloHits in 12804 cells
        by kind: charged hadron=5343(144 GeV) neutral hadron=1810(47.4 GeV) photon=5287(162 GeV) e^{#pm}=342(7.11 GeV) no stored ancestor=22(0.871 GeV)
        primaries with hits: 366 of 571
  HCAL  0 PSimHits, 2531 PCaloHits in 1353 cells
        by kind: charged hadron=930(1.28e+03 GeV) neutral hadron=215(314 GeV) photon=158(206 GeV) e^{#pm}=2(0.000731 GeV) no stored ancestor=48(53 GeV)
        primaries with hits: 266 of 571
  MUON  0 PSimHits, 0 PCaloHits in 0 cells
        by kind:
        primaries with hits: 0 of 571
  ALL   10272 PSimHits, 26793 PCaloHits in 14157 cells
        by kind: charged hadron=11272(1.42e+03 GeV) neutral hadron=2915(362 GeV) photon=7458(368 GeV) e^{#pm}=482(7.11 GeV) no stored ancestor=2302(53.9 GeV)
        primaries with hits: 512 of 571
sample pileup: SimHitAnalyzer run 1 event 747: 55 SimTracks, 22 primaries handed to Geant4, PV = (0.0276303, -0.0177769, 2.1553) cm
  TRK   136 PSimHits, 0 PCaloHits in 0 cells
        by kind: charged hadron=69 photon=40 no stored ancestor=27
        primaries with hits: 6 of 22
  ECAL  0 PSimHits, 173 PCaloHits in 131 cells
        by kind: charged hadron=70(0.798 GeV) photon=60(0.293 GeV) no stored ancestor=1(0.00266 GeV)
        primaries with hits: 8 of 22
  HCAL  0 PSimHits, 90 PCaloHits in 72 cells
        by kind: charged hadron=66(87 GeV) photon=6(11 GeV)
        primaries with hits: 13 of 22
  MUON  0 PSimHits, 0 PCaloHits in 0 cells
        by kind:
        primaries with hits: 0 of 22
  ALL   136 PSimHits, 263 PCaloHits in 203 cells
        by kind: charged hadron=205(87.8 GeV) photon=106(11.3 GeV) no stored ancestor=28(0.00266 GeV)
        primaries with hits: 18 of 22
sample mixed: SimHitAnalyzer run 1 event 1: 1926 SimTracks, 571 primaries handed to Geant4, PV = (0.0276598, -0.0169037, 3.11193) cm
  pileup mixed in (CrossingFrame, bunch crossings -12 .. 3): 995 events (early 746, in-time 64, late 185), 149894 primaries (114093, 8804, 26997), 463662 SimTracks; events per bx: -12:71 -11:68 -10:54 -9:59 -8:52 -7:61 -6:76 -5:59 -4:65 -3:59 -2:68 -1:54 0:64 1:63 2:62 3:60
  TRK   2106681 PSimHits, 0 PCaloHits in 0 cells (signal: 10272 PSimHits, 0 PCaloHits)
        by kind: charged hadron=4999 neutral hadron=890 photon=2013 e^{#pm}=138 no stored ancestor=2232 pileup, early (bx < 0)=1588361 pileup, in-time (bx 0)=125625 pileup, late (bx > 0)=382423
        primaries with hits: 293 of 571
  ECAL  0 PSimHits, 4377663 PCaloHits in 158847 cells (signal: 0 PSimHits, 24262 PCaloHits; 699 cells dominated by the signal, 158148 by pileup)
        by kind: charged hadron=237(21.8 GeV) neutral hadron=101(11.6 GeV) photon=341(111 GeV) e^{#pm}=20(6.07 GeV) pileup, early (bx < 0)=129238(5.29e+04 GeV) pileup, in-time (bx 0)=6980(797 GeV) pileup, late (bx > 0)=21930(2.73e+03 GeV)
        primaries with hits: 182 of 571
  HCAL  0 PSimHits, 459290 PCaloHits in 15791 cells (signal: 0 PSimHits, 2531 PCaloHits; 69 cells dominated by the signal, 15722 by pileup)
        by kind: charged hadron=60(313 GeV) neutral hadron=7(58.1 GeV) photon=1(0.0024 GeV) no stored ancestor=1(0.000496 GeV) pileup, early (bx < 0)=13395(2.46e+05 GeV) pileup, in-time (bx 0)=553(28.2 GeV) pileup, late (bx > 0)=1774(406 GeV)
        primaries with hits: 38 of 571
  MUON  838 PSimHits, 0 PCaloHits in 0 cells (signal: 0 PSimHits, 0 PCaloHits)
        by kind: pileup, early (bx < 0)=639 pileup, in-time (bx 0)=75 pileup, late (bx > 0)=124
        primaries with hits: 0 of 571
  ALL   2107519 PSimHits, 4836953 PCaloHits in 174638 cells (signal: 10272 PSimHits, 26793 PCaloHits; 768 cells dominated by the signal, 173870 by pileup)
        by kind: charged hadron=5296(334 GeV) neutral hadron=998(69.7 GeV) photon=2355(111 GeV) e^{#pm}=158(6.07 GeV) no stored ancestor=2233(0.000496 GeV) pileup, early (bx < 0)=1731633(2.98e+05 GeV) pileup, in-time (bx 0)=133233(825 GeV) pileup, late (bx > 0)=406251(3.14e+03 GeV)
        primaries with hits: 353 of 571
```

The table of the stages (B4) is the first block of the ledger, rounded: boundary, secondaries, tracker and muon hits
(page 4: `tracker=7339 muon=522` for `B_Decay_EM`; the ledger column `trk+mu hits` adds them), the summed energy loss
(1.17, 2.33 GeV), cells, EB/EE/HB/HE/HF, and the b system (`pt0 ptCal E_ECAL`: 56.8, 56.6, 48.7, 26.0 / 77.9, 24.4 / 63.6).
The HO, left out of the table, is at most 0.00293 GeV (`HO=0.00293081(1)`, page 5 of `simAnalyzer_B_Decay_EM_10_SIM.log`).
The column "all" of the mixed event in the ledger of the SimHits adds the signal and the pileup: 571 + 149 894 = 150 465
primaries, 1926 + 463 662 = 465 588 `SimTrack`s (the pileup `SimTrack`s are not split by crossing in the log).

Reading the "by kind" lines: for the tracker and muon stations the numbers are hits; for the calorimeters they are cells
(attributed to the kind of the primary, or the bunch-crossing class, that deposited most of the cell's energy) with the
energy of those cells in parentheses. The HCAL "GeV" add the visible energy of HB, HE, HO and the HF counts. The B4
numbers: the signal ECAL energy 67.989 + 293.66 + 0.245 = 361.9 GeV and HCAL 0.217 + 1.662 + 0.000 + 1849 = 1851
(page 5 of `simAnalyzer_signal_10_SIM.log`); the mixed ECAL 56 600 (see step 6). The mixed HCAL: 43.7 + 280 + 0.0614 GeV
+ 246 009 HF counts = 246 333 (line `energy by subdetector` of the mixed `HCAL` station), 246 300 in the table; the
signal-dominated cells 313 + 58.1 + 0.0024 + 0.0005 = 371; in time 28.2, late 406, so the early crossings hold
246 333 - 371 - 28 - 406 = 245 527, 245 500 in the table (the log prints it as `2.46e+05`; V1 had added that rounded
value and quoted 246 800 for the total). The ECAL split the same way: 56 598 - 150 - 797 - 2730 = 52 920 for the early
crossings (`5.29e+04`), 52 900 in the table. 11 040
= 10 272 + 768 signal hits and cells of 2 282 157 = 2 107 519 + 174 638 (one in 207); the 64 in-time collisions handed
over with 3815.0 GeV of pT (`09_G4/out/ledger_09_G4.txt`, `total(64)`). The display: the `etaphi` pages of
`signal/ALL/` and `mixed/ALL/` (`simHits_signal_10_SIM_ALL_etaphi_run1_event1.png`,
`simHits_mixed_10_SIM_ALL_etaphi_run1_event1.png`); the early crossings dominate 129 238 of 158 847 ECAL cells and
13 395 of 15 791 HCAL cells; of the bbar jet two HF cells are left (`#pi^{+} 30.6 GeV ... 311 (HF units) in 2 HF cells`,
`K_{L}^{0} 11.8 GeV ... 54 (HF units) in 1 HF cells` of the mixed `HCAL` station).

### Ledger and display: `extras_10_SIM.txt` (in full)

```
== simExtras 10_SIM: FWLite on the SIM files of chapters 09 and 10 (event 1)
  transport (09)  09_G4/out/step2_G4_signal_09_G4.root: 571 SimTracks, 29 SimVertices, 571 primaries
  B               10_SIM/out/step2_SIM_B_10_SIM.root: 571 SimTracks, 29 SimVertices, 571 primaries
  B_Decay         10_SIM/out/step2_SIM_B_Decay_10_SIM.root: 637 SimTracks, 70 SimVertices, 571 primaries
  B_Decay_EM      10_SIM/out/step2_SIM_B_Decay_EM_10_SIM.root: 1304 SimTracks, 474 SimVertices, 571 primaries
  signal          10_SIM/out/step2_SIM_signal_10_SIM.root: 1926 SimTracks, 768 SimVertices, 571 primaries

-- (1) the field (stage B against the transport-only run of chapter 09)
  primaries reaching the boundary: transport 557, B 552; reaching without field but not with it: 5
    pi+-   charge -1  pT = 0.031 GeV  eta = +2.55
    pi+-   charge +1  pT = 0.034 GeV  eta = +3.75
    pi+-   charge +1  pT = 0.039 GeV  eta = +4.20
    pi+-   charge +1  pT = 0.216 GeV  eta = -5.32
    pi+-   charge -1  pT = 0.453 GeV  eta = -1.01
  charged primaries: 277; with pT < 0.735 GeV and |eta| < 1.479 (would curl inside r = 1.29 m): 54, of which reaching: 53
  charged primaries with |eta| < 2.5: 159; pT < 0.735 GeV: 114; median pT 0.48 GeV
  tracker hits of the charged, pT < 0.735  primaries: transport  2480, B  2756
  tracker hits of the charged, pT >= 0.735 primaries: transport   971, B   980
  tracker hits of the neutral              primaries: transport  3283, B  3283
  pi+ followed: pT = 13.31 GeV, eta = -1.545, phi at the vertex -2.0811, boundary point r = 123.3 cm z = -272.8 cm phi -2.1328: dphi = -0.0518 rad (-6.38 cm at that r)

-- (2) the decays in flight (stage B_Decay)
  41 decay vertices with a stored daughter, 66 daughters
    pi+-     -> mu                        12
    K0S      -> pi+- pi+-                  7
    111      -> gamma gamma                6
    K0S      -> 111 111                    3
    Lambdabar -> pbar pi+-                  3
    Lambda   -> p pi+-                     3
    K+-      -> mu                         3
    Sigma-bar -> nbar pi+-                  2
    Lambdabar -> 111 nbar                   1
    111      -> gamma                      1
    decay vertex strip volume (20 < r < 110 cm)    18
    decay vertex pixel volume (r < 20 cm)          12
    decay vertex beam pipe (r < 2.2 cm)            10
    decay vertex in the calorimeters (r > 129 cm or |z| > 317 cm)   1
  b system: K0S of pT 7.96 GeV (E 20.63) decayed at r = 80.2 cm, z = -188.5 cm into pi+- pi+-

-- (3) the electromagnetic physics (stage B_Decay_EM)
  conversion: 230 vertices, 430 stored secondaries; strip volume (20 < r < 110 cm) 121, in the calorimeters (r > 129 cm or |z| > 317 cm) 47, between the tracker and the calorimeters 41, pixel volume (r < 20 cm) 16, in the preshower (303.5 < |z| < 317.5 cm) 4, beam pipe (r < 2.2 cm) 1
    of which conversions of a primary photon: 187
  bremsstrahlung: 153 vertices, 213 stored secondaries; strip volume (20 < r < 110 cm) 109, between the tracker and the calorimeters 38, pixel volume (r < 20 cm) 3, in the calorimeters (r > 129 cm or |z| > 317 cm) 2, in the preshower (303.5 < |z| < 317.5 cm) 1
  primary photons with E > 1 GeV, 0.0 <= |eta| < 1.0: 3, converted inside the tracker volume: 2 (67 %)
  primary photons with E > 1 GeV, 1.0 <= |eta| < 2.5: 26, converted inside the tracker volume: 16 (62 %)
  primary photons with E > 1 GeV, 0.0 <= |eta| < 2.5: 29, converted inside the tracker volume: 18 (62 %)
  followed gamma: pT = 17.73 GeV, eta = -1.566, E = 44.27 GeV; converts at r = 112.3 cm, z = -253.9 cm (between the tracker and the calorimeters)
  followed e: pT = 4.95 GeV, eta = -1.431, E = 10.95 GeV

-- (3) the electromagnetic physics (stage signal)
  conversion: 268 vertices, 488 stored secondaries; strip volume (20 < r < 110 cm) 134, in the calorimeters (r > 129 cm or |z| > 317 cm) 51, between the tracker and the calorimeters 47, pixel volume (r < 20 cm) 27, in the preshower (303.5 < |z| < 317.5 cm) 7, beam pipe (r < 2.2 cm) 2
    of which conversions of a primary photon: 186
  bremsstrahlung: 189 vertices, 275 stored secondaries; strip volume (20 < r < 110 cm) 136, between the tracker and the calorimeters 44, pixel volume (r < 20 cm) 7, in the calorimeters (r > 129 cm or |z| > 317 cm) 2
  primary photons with E > 1 GeV, 0.0 <= |eta| < 1.0: 3, converted inside the tracker volume: 0 (0 %)
  primary photons with E > 1 GeV, 1.0 <= |eta| < 2.5: 26, converted inside the tracker volume: 15 (58 %)
  primary photons with E > 1 GeV, 0.0 <= |eta| < 2.5: 29, converted inside the tracker volume: 15 (52 %)
  followed gamma: pT = 17.73 GeV, eta = -1.566, E = 44.27 GeV; converts at r = 3.0 cm, z = -3.7 cm (pixel volume (r < 20 cm))
  followed e: pT = 4.95 GeV, eta = -1.431, E = 10.95 GeV

-- (4) the hadronic physics (stage signal)
  hadronic vertices with a stored secondary: 142, 386 secondaries; strip volume (20 < r < 110 cm) 85, between the tracker and the calorimeters 26, pixel volume (r < 20 cm) 13, in the calorimeters (r > 129 cm or |z| > 317 cm) 9, in the preshower (303.5 < |z| < 317.5 cm) 5, beam pipe (r < 2.2 cm) 4
  their secondaries by kind: pi+- 178, 111 62, n 60, p 58, K+- 6, K0S 5, K0L 4, 221 4
  parents: pi+- 102, p 10, n 10, K+- 8, K0L 4, nbar 4
  primary charged pi/K/p with pT > 0.5 GeV, 0.0 <= |eta| < 1.0: 14, with a nuclear interaction inside the tracker volume: 3 (21 %)
  primary charged pi/K/p with pT > 0.5 GeV, 1.0 <= |eta| < 2.5: 59, with a nuclear interaction inside the tracker volume: 16 (27 %)
  primary charged pi/K/p with pT > 0.5 GeV, 0.0 <= |eta| < 2.5: 73, with a nuclear interaction inside the tracker volume: 19 (26 %)
  followed K0S of the bbar jet: pT = 15.65 GeV, E = 338.5 GeV, eta = -3.766; vertices it ends in or creates: hadron inelastic at r = 2.2 cm, z = -43.7 cm
  followed pi+- of the bbar jet: pT = 30.61 GeV, E = 642.9 GeV, eta = -3.737; vertices it ends in or creates: none

-- check: HcalHits of the signal by subdetector (test numbering): HB 0.2173, HE 1.6624, HF 1849.0000, HO 0.0000

-- (5) the b system (B- decay products) and the bbar system (B*+ decay products), stage signal
  b system: 8 primaries, E = 140.3 GeV: gamma 44.3, pi+- 32.6, pi+- 26.6, K0S 20.6, e 10.9, gamma 4.1, gamma 0.8, gamma 0.4
    deposits: EB 6.229 (364 cells), EE 57.323 (895 cells), ES 0.024 (96 cells), HB 0.010 (17 cells), HE 0.376 (105 cells)
  bbar system: 16 primaries, E = 2421.4 GeV: pi+- 642.9, K0S 338.5, K0S 275.5, K0L 241.0, gamma 179.0, pi+- 164.6, gamma 132.9, gamma 121.9, pi+- 95.9, gamma 58.4, gamma 51.9, gamma 45.8, gamma 33.2, gamma 18.2, gamma 16.3, gamma 5.4
    deposits: EB 0.540 (119 cells), EE 9.353 (418 cells), ES 0.012 (52 cells), HB 0.000 (2 cells), HE 0.025 (14 cells), HF 987.000 (68 cells)

-- (6) the followed photon: its own deposits in the EB/EE crystals (stage B_Decay_EM)
  photon pT 17.73 E 44.27: 156 EB/EE cells, 42.79 GeV (97 % of E); hottest 28.57 GeV (67 %), 5 hottest 38.11 GeV (89 %), 90 % in 6 cells; cells above 1 GeV: 4; ES 0.0002 GeV; tracker hits of its descendants (stored tracks) 0

-- (6) the followed photon: its own deposits in the EB/EE crystals (stage signal)
  photon pT 17.73 E 44.27: 466 EB/EE cells, 39.45 GeV (89 % of E); hottest 7.80 GeV (20 %), 5 hottest 18.56 GeV (47 %), 90 % in 38 cells; cells above 1 GeV: 10; ES 0.0039 GeV; tracker hits of its descendants (stored tracks) 171

-- (7) the mixed collisions (simHits_mixed_10_SIM.log, lines "pileup event")
  984 collisions with |z| < 1 m: mean z = 0.38 cm, rms 3.58 cm, min -12.42, max 12.86; within |z - 3.11| < 0.1 cm of the signal vertex: 13
  outside: bx -12 pileup event 12 at z = -20300 cm (1 primary)
  outside: bx -11 pileup event 53 at z = -20300 cm (2 primary)
  outside: bx -10 pileup event 40 at z = 20300 cm (1 primary)
  outside: bx -9 pileup event 3 at z = 20300 cm (1 primary)
  outside: bx -4 pileup event 2 at z = 20300 cm (2 primary)
  outside: bx -2 pileup event 8 at z = 20300 cm (1 primary)
  outside: bx -2 pileup event 60 at z = -20300 cm (2 primary)
  outside: bx +0 pileup event 28 at z = 20300 cm (2 primary)
  outside: bx +1 pileup event 23 at z = -20300 cm (2 primary)
  outside: bx +2 pileup event 6 at z = -20300 cm (1 primary)
  outside: bx +3 pileup event 35 at z = -20300 cm (2 primary)
  bx -12: 71 collisions, primaries per collision: min 1, median 69, max 537, sum 10012
  bx -11: 68 collisions, primaries per collision: min 2, median 114.5, max 470, sum 10414
  bx -10: 54 collisions, primaries per collision: min 1, median 148.5, max 574, sum 10634
  bx -9: 59 collisions, primaries per collision: min 1, median 100, max 623, sum 8452
  bx -8: 52 collisions, primaries per collision: min 2, median 78, max 736, sum 7926
  bx -7: 61 collisions, primaries per collision: min 2, median 65, max 481, sum 7045
  bx -6: 76 collisions, primaries per collision: min 3, median 100, max 752, sum 13204
  bx -5: 59 collisions, primaries per collision: min 4, median 161, max 734, sum 10446
  bx -4: 65 collisions, primaries per collision: min 2, median 90, max 610, sum 9017
  bx -3: 59 collisions, primaries per collision: min 3, median 99, max 607, sum 9161
  bx -2: 68 collisions, primaries per collision: min 1, median 104, max 542, sum 9813
  bx -1: 54 collisions, primaries per collision: min 2, median 80, max 610, sum 7969
  bx +0: 64 collisions, primaries per collision: min 2, median 84, max 754, sum 8804
  bx +1: 63 collisions, primaries per collision: min 2, median 104, max 535, sum 10972
  bx +2: 62 collisions, primaries per collision: min 1, median 77.5, max 589, sum 8118
  bx +3: 60 collisions, primaries per collision: min 2, median 76.5, max 675, sum 7907
  early (bx < 0) : 746 collisions, primaries per collision: min 1, median 93.5, max 752, sum 114093
  in time (bx 0) : 64 collisions, primaries per collision: min 2, median 84, max 754, sum 8804
  late (bx > 0)  : 185 collisions, primaries per collision: min 1, median 84, max 675, sum 26997
  all            : 995 collisions, primaries per collision: min 1, median 90, max 754, sum 149894

-- (8) the library collisions with a vertex at |z| = 203 m (step2_SIM_pileup_10_SIM.root, all library events scanned)
  library event 12: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = -20300 cm
  library event 124: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = -20300 cm
  library event 124: SimTrack pdg 2212, E = 5539 GeV, primary True, vertex z = 20300 cm
  library event 179: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = 20300 cm
  library event 196: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = 20300 cm
  library event 502: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = 20300 cm
  library event 502: SimTrack pdg 2212, E = 3268 GeV, primary True, vertex z = -20300 cm
  library event 632: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = 20300 cm
  library event 684: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = -20300 cm
  library event 684: SimTrack pdg 2212, E = 3605 GeV, primary True, vertex z = 20300 cm
  library event 774: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = 20300 cm
  library event 774: SimTrack pdg 2212, E = 4783 GeV, primary True, vertex z = -20300 cm
  library event 833: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = -20300 cm
  library event 833: SimTrack pdg 2212, E = 5577 GeV, primary True, vertex z = 20300 cm
  library event 879: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = -20300 cm
  library event 970: SimTrack pdg 2212, E = 6800 GeV, primary True, vertex z = -20300 cm
  library event 970: SimTrack pdg 2212, E = 5811 GeV, primary True, vertex z = 20300 cm
  library events with a primary at |z| > 100 m: 318 of 1000 (360 such primaries); with nothing else for Geant4: 11 (12 124 179 196 502 632 684 774 833 879 970)
```

### The Phase-2 configuration: how it was dumped

"Phase-2" is the default Phase-2 era of the release, `Phase2C17I13M9` with geometry D110 (`Configuration/Eras/python/
Era_Phase2_cff.py`, line 23: `Phase2 = cms.ModifierChain(Run3_noMkFit.copyAndExclude([phase1Pixel, ...]), phase2_common, ...)`).
The effective `g4SimHits` of both eras, after all modifiers, from two configurations written with `--no_exec` in a
scratch directory (no job is run):

```bash
mkdir -p /tmp/$USER/dump10 && cd /tmp/$USER/dump10
cmsDriver.py step2 --filein file:dummy.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended \
  --beamspot DBrealistic -n 1 -s SIM --datatier GEN-SIM --eventcontent FEVTDEBUG --python_filename sim_run3_cfg.py --no_exec
cmsDriver.py step2 --filein file:dummy.root --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 \
  --beamspot DBrealisticHLLHC -n 1 -s SIM --datatier GEN-SIM --eventcontent FEVTDEBUG --python_filename sim_ph2_cfg.py --no_exec
cat > dump.py <<'EOF'
import sys, importlib.util
spec = importlib.util.spec_from_file_location("cfg", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(getattr(m.process, sys.argv[2] if len(sys.argv) > 2 else 'g4SimHits').dumpPython())
EOF
python3 dump.py sim_run3_cfg.py > g4_run3.txt; python3 dump.py sim_ph2_cfg.py > g4_ph2.txt
diff g4_run3.txt g4_ph2.txt
```

The diff (836 against 841 lines) has only: the `CaloHits` list (Phase-2 adds `CalibrationHGCHitsEE/HEback/HEfront`,
`HFNoseHits`, `HGCHitsEE/HEback/HEfront`; drops `EcalHitsEE`, `EcalHitsES`, `TotemHitsT2Scint`);
`SaveCaloBoundaryInformation` `True` (three places); `ECalSD.StoreLayerTimeSim` `True` and `TimeSliceUnit` 1 -> 0.001;
`LHCTransport` `True` -> `False`; `MuonSD.HaveDemoChambers` `True` -> `False`; `OnlySDs` (- BSC, Totem, TotemT2Scint;
+ HFNose, HGCScintillator, HGCal, Mtd); `TrackHits` (- `BSCHits`, `TotemHitsRP`, `TotemHitsT1`; + `FastTimerHitsBarrel`,
`FastTimerHitsEndcap`, `HFNoseHits`); `g4GeometryDD4hepSource` `True` -> `False`. Everything else, the field stepper and
its tolerances (`DeltaChordTracker = 0.001` in both), `Physics`, `StackingAction`, `CaloSD`, `HCalSD` (Birks,
darkening), `HGCSD`, `HGCScintSD`, `MtdSD`, `SteppingAction`, `TrackerSD`, `HFShower` and `HFLibraryFileBlock`
(`SimG4CMS/Calo/data/HFShowerLibrary_run3_v7.root`, `FileVersion 3`), is identical.

### The 2024 and the 2025 settings

The chapter runs with `YEAR=2025` (`common/jitjet_common.sh`): `auto:phase1_2025_realistic` =
`150X_mcRun3_2025_realistic_v1`, era `Run3_2025`, for the five SIM jobs, the mixing job and the analyzers. The
geometry, the field map and the simulated beam spot are the same tags as in 2024 (`chapter_08_PU.md`,
`chapter_09_G4.md`); the five modifiers that `Run3_2025` adds to `Run3_2024` occur neither in `g4SimHits_cfi.py` nor in
`SimGeneral/MixingModule/python/`. The rerun with the 2025 settings (12 November 2026, `REUSE=0`) against the 2024 run
(7 November 2026), both with the 250-event library and the window bx -1..1 of that time (the rerun of 21 November 2026
on bx -12..3 used the 2025 settings only, and the first 250 events of the new library are the old ones):

| compared | result |
|---|---|
| `ledger_10_SIM.txt` | identical |
| `simAnalyzer_{B,B_Decay,B_Decay_EM,signal}_10_SIM.log` | identical apart from time stamps and the era / global-tag lines |
| `simHits_mixed_10_SIM.log` (counts per station, per bunch crossing, per origin) | identical |
| `simHits_signal_10_SIM.log`, `simHits_pileup_10_SIM.log` | identical except the six lines of the tracker layer ranges: the hit positions are drawn with the aligned tracker geometry (`TrackerAlignment_Run3MC_2023_rereco_v1` in 2024, `TrackerAlignment_Run3MC_2025_EOY_v1` in 2025: 10 um in the median, 0.33 mm in the TEC) |
| `step2_SIM_{B,B_Decay,B_Decay_EM,signal}_10_SIM.root` (FWLite, per collection: counts and sums of energies, times, positions, track ids) | 31 collections each, 0 differences |
| `step2_SIM_pileup_10_SIM.root` | 250 events, 7750 collections, 0 differences |
| `step3_MIX_10_SIM.root`, `CrossingFramePlaybackInfoNew` | identical |

### Moved, condensed, dropped or corrected from the V1 chapter

- **Structure.** The V1 sections "The numbers of the event" (eight subsections) and "Open problems for Phase-2" became
  six steps: field, decays, EM, hadronic (the four stages), the hits of the signal (V1 "The signal station by station"),
  and the pileup (V1 "The pileup library and one collision", "The mixing" and "Where the pileup goes", merged). The
  stage table moved to B4 (it is the ledger of the physics); the ledger of the SimHits and the display stay in B4.
- **Moved here from the .tex.** The table "The jobs of run_10_SIM.sh" (Overview, "The cmsRun jobs and their time"), the
  table of the production cuts (step 3 above), the 2024/2025 comparison (above), the glance table of B1 (dropped; it
  repeated the steps and was the one overfull line of the book). The two grey boxes of B1 went into step 1 ("What Geant4
  does with a particle", which now also says which particles are written out) and into the parameters of steps 3 and 5
  (production cuts, persistency). The grey box "Why the DIGI job replays this draw" became the yellow block of step 6.
- **Corrected.** V1 said that a chord may miss the path by 1 um in the tracker (`DeltaChordTracker`); the release reads
  `DeltaChord` for it (`CMSFieldManager.cc` line 62): 2 um everywhere, now the yellow block of step 1. V1 said that every
  hit knows its primary; 2232 tracker hits of the signal name a track that is not written out. The HCAL energy of the
  mixed event in the ledger table was 246 800 (V1 added the rounded `2.46e+05` of the early crossings); the log's own sum
  is 246 333, now 246 300, and the early crossings 245 500.
- **Dropped open problems.** "Physics list and Geant4 version" (the electromagnetic section of the HGCal gets the finer
  multiple scattering of the sampling calorimeters, `CMSEmStandardPhysics.cc` lines 142-152: a sensible choice, not a
  problem; now one sentence in step 3); "The time windows and the timing detectors" (500 ns and 2000 ns, the same in
  every era; the MTD part kept as its own red block); "The HF shower library is the Run-3 one" (a fact, not a problem:
  the HF does not change; the 1 TeV reach of the library is now a sentence of step 5, with the HF scan showing that
  nothing of our event reaches it); "The mixing window of Phase-2 is shorter than that of Run 3" (the window belongs to
  chapter 08; step 6 keeps the number that only this chapter has, 1 216 638 tracker hits and 575 muon hits of the
  crossings older than 75 ns); "What premixing keeps of the SimHits" (condensed into the grey box of step 6).
- **New FWLite blocks.** The signal hit times, the HF scan and the library sums replace the "companion's scratch"
  scripts of V1 sections 4.4 and 4.5; their outputs agree with the V1 numbers.
