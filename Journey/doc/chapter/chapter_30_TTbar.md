# [E+-] Chapter 30, TTbar: technical companion

A second event, an all-hadronic ttbar, taken through the 29 stops of the journey; the masses of the b jets, of the W
bosons and of the top quarks at every stop, in one figure. The Constitution (ConstitutionV1.txt) does not fully apply
to this chapter: no length target, no subsection per ingredient; one figure, and the table of the masses is the ledger.
The jobs of the 29 stops are `test/TTbar/<chapter>/run_<chapter>.sh` (all of them: `test/TTbar/runAll.sh`), writing to
`test/TTbar/<chapter>/out/`, with the chapter names and file names of the bbbar book; the pileup is that of the bbbar
journey (no library of its own). The masses are made by `test/30_TTbar/run_30_TTbar.sh` into `test/30_TTbar/out/`.
Every number of `doc/chapter/chapter_30_TTbar.tex` is listed in section 4. All commands are run from `test/` of an
initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

```
cd $J/test
./runAll.sh                          # the book; at 30_TTbar it runs TTbar/runAll.sh, then 30_TTbar/run_30_TTbar.sh
TTbar/runAll.sh                      # the 29 stops of the ttbar event (needs 08_PU, 09_G4, 10_SIM of the book)
30_TTbar/run_30_TTbar.sh             # the cells (five small jobs), the masses, the figure
RUN=0 30_TTbar/run_30_TTbar.sh       # the masses and the figure only
SCAN=1 TTbar/01_ME/run_01_ME.sh      # the seed scan again (section 4.1)
```

## 1. The cmsDriver.py commands

The generator fragment `Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py` (in `JitJetSW`, linked into
`$CMSSW_BASE/src/Configuration/GenProduction/python/`): Pythia8, CP5, `Top:gg2ttbar = on`, `Top:qqbar2ttbar = on`,
`6:m0 = 172.5`, `24:onMode = off`, `24:onIfAny = 1 2 3 4 5`; the scripts set 13.6 TeV, `PhaseSpace:pTHatMin = 0` and
the seed `GENSEED` (`test/common/jitjet_common.sh`, FAMILY=TTbar: 123456799). The settings of 2024 up to 07, of 2025
from 08 on (`auto:phase1_2024_realistic`/`Run3_2024`, `auto:phase1_2025_realistic`/`Run3_2025`), as in the book. Each
command below is the header of its config (`test/TTbar/<chapter>/<config>`), the `--customise_commands` cut at 600
characters; the full command is in the config and in its `*.driver.log`. The stops 03, 08 and 16-28 except 24 make no
cmsDriver config: 03 is 02 (nothing matched or merged), 08 runs the generator-level overlay of the book
(`common/pileupDraw_cfg.py`, `python/genJetPileup_cff.py`), the others read the files of 15 and 24.

**01_ME** (`test/TTbar/01_ME/step1_GEN_01_ME_cfg.py`)

```
cmsDriver.py Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_01_ME.root --customise_commands process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 0', 'PartonLevel:ISR = off', 'PartonLevel:FSR = off', 'PartonLevel:MPI = off', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off'])\nprocess.RandomNumberGe ...
```

**02_PS** (`test/TTbar/02_PS/step1_GEN_02_PS_cfg.py`)

```
cmsDriver.py Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_02_PS.root --customise_commands process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 0', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = off', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off'])\nprocess.RandomNumberGene ...
```

**04_MPI** (`test/TTbar/04_MPI/step1_GEN_04_MPI_cfg.py`)

```
cmsDriver.py Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_04_MPI.root --customise_commands process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 0', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = on', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off'])\nprocess.RandomNumberGene ...
```

**05_Had** (`test/TTbar/05_Had/step1_GEN_05_Had_cfg.py`)

```
cmsDriver.py Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_05_Had.root --customise_commands process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 0', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = on', 'HadronLevel:all = on', 'HadronLevel:Hadronize = on', 'HadronLevel:Decay = off'])\nprocess.RandomNumberGenera ...
```

**06_Decay** (`test/TTbar/06_Decay/step1_GEN_06_Decay_cfg.py`)

```
cmsDriver.py Configuration/GenProduction/python/TTbarAllHad_14TeV_TuneCP5_cfi.py --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_06_Decay.root --customise_commands process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 0', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = on', 'HadronLevel:all = on', 'HadronLevel:Hadronize = on', 'HadronLevel:Decay = on'])\nprocess.RandomNumberGener ...
```

**07_GenJet** (`test/TTbar/07_GenJet/step2_GENJET_07_GenJet_cfg.py`)

```
cmsDriver.py step2 --filein file:$J/test/TTbar/06_Decay/out/step1_GEN_06_Decay.root --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended -n -1 -s USER:JitJetSW/Journey/genJet_cff.genJetSequence --processName GENJET --datatier GEN --eventcontent FEVTDEBUG --fileout file:step2_GENJET_07_GenJet.root --outputCommands drop *_ak4GenJets*_*_GEN,drop *_ak8GenJets*_*_GEN --customise_commands for m in ('ak4GenJets', 'ak8GenJets', 'ak4GenJetsNoNu', 'ak8GenJetsNoNu'): getattr(process, m).jetPtMin = 3 --python_filename $J/test/TTbar/07_GenJet/step2_GENJET_07_GenJet_cfg.py --no_exec
```

**09_G4** (`test/TTbar/09_G4/step2_G4_signal_09_G4_cfg.py`)

```
cmsDriver.py step2 --filein file:$J/test/TTbar/07_GenJet/out/step2_GENJET_07_GenJet.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended --beamspot DBrealistic -n 1 -s SIM --datatier GEN-SIM --eventcontent FEVTDEBUG --fileout file:step2_G4_signal_09_G4.root --customise_commands process.g4SimHits.UseMagneticField = cms.bool(False)\nprocess.g4SimHits.Physics.type = cms.string('SimG4Core/Physics/JourneyTransportPhysics')\nprocess.g4SimHits.Physics.G4TransportWithMSC = cms.int32(0)\nprocess.g4SimHits.Physics.G4GammaGeneralProcess = cms.bool(False)\nprocess.g4SimHits.TrackerSD.Zer ...
```

**10_SIM** (`test/TTbar/10_SIM/step2_SIM_signal_10_SIM_cfg.py`)

```
cmsDriver.py step2 --filein file:$J/test/TTbar/09_G4/out/step2_G4_signal_09_G4.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended --beamspot DBrealistic -n 1 -s SIM --processName SIMFULL --datatier GEN-SIM --eventcontent FEVTDEBUG --outputCommands drop *_*_*_SIM --fileout file:step2_SIM_signal_10_SIM.root --customise_commands process.g4SimHits.UseMagneticField = cms.bool(True)\nprocess.g4SimHits.Physics.EMPhysics = cms.untracked.bool(True)\nprocess.g4SimHits.Physics.HadPhysics = cms.untracked.bool(True) --python_filename $J/test/TTbar/10_SIM/step2_SIM_signal_10_SIM_cfg.py - ...
```

**10_SIM** (`test/TTbar/10_SIM/step3_MIX_10_SIM_cfg.py`)

```
cmsDriver.py step3 --filein file:$J/test/TTbar/10_SIM/out/step2_SIM_signal_10_SIM.root --pileup AVE_60_BX_25ns,{'N': 60, 'B': (-12, 3)} --pileup_input file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s DIGI:pdigi_valid --processName MIX --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step3_MIX_10_SIM.root --outputCommands drop *_mix_*_*,keep CrossingFramePlaybackInfoNew_mix_*_* --customise_commands process.mix.input.sequential = cms.untracked.bool(True)\nprocess.source.eventsToProcess = cms.untracked.V ...
```

**11_DIGI** (`test/TTbar/11_DIGI/step3_DIGI_mixed_11_DIGI_cfg.py`)

```
cmsDriver.py step3 --filein file:$J/test/TTbar/10_SIM/out/step3_MIX_10_SIM.root --pileup AVE_60_BX_25ns,{'N': 60, 'B': (-12, 3)} --pileup_input file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s DIGI:pdigi_valid --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step3_DIGI_mixed_11_DIGI.root --customise_commands from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')\nprocess.mix.input.sequential = cms.untracke ...
```

**12_L1T** (`test/TTbar/12_L1T/step4_L1_12_L1T_cfg.py`)

```
cmsDriver.py step4 --filein file:$J/test/TTbar/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s L1 --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step4_L1_12_L1T.root --customise_commands from JitJetSW.Journey.digiReadout_cff import triggerPrimitives; process = triggerPrimitives(process)\nprocess.FEVTDEBUGoutput.outputCommands.append('keep *_simCaloStage2Layer1Summary_*_*')\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1') --python_filename $J/test/TTbar/12_L1T/step4_L1_12_L1T_cfg.py --no_ex ...
```

**13_FED** (`test/TTbar/13_FED/step5_RAW_13_FED_cfg.py`)

```
cmsDriver.py step5 --filein file:$J/test/TTbar/12_L1T/out/step4_L1_12_L1T.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s DIGI2RAW --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG --fileout file:step5_RAW_13_FED.root --customise_commands from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1') --python_filename $J/test/TTbar/13_FED/step5_RAW_13_FED_cfg.py --no_exec
```

**14_HLT** (`test/TTbar/14_HLT/step6_HLT_14_HLT_cfg.py`)

```
cmsDriver.py step6 --filein file:$J/test/TTbar/13_FED/out/step5_RAW_13_FED.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s HLT:@relval2025 --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT --fileout file:step6_HLT_14_HLT.root --customise_commands process.FEVTDEBUGHLToutput.outputCommands.extend(['keep *_hltFixedGridRhoFastjetAll_*_*', 'keep *_hltFixedGridRhoFastjetAllCalo_*_*', 'keep *_hltVerticesPF_*_*', 'keep *_hltDoubletRecoveryPFlowTrackSelectionHighPurity_*_*', 'keep recoPFClusters_hltParticleFlowCluster*_*_*', 'keep recoPFRecHits_hltParticleFlowRecHi ...
```

**15_CaloHit** (`test/TTbar/15_CaloHit/step7_RECO_15_CaloHit_cfg.py`)

```
cmsDriver.py step7 --filein file:$J/test/TTbar/14_HLT/out/step6_HLT_14_HLT.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT --fileout file:step7_RECO_15_CaloHit.root --customise_commands from JitJetSW.Journey.recoKeep_cff import keepReco; process = keepReco(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1') --python_filename $J/test/TTbar/15_CaloHit/step7_RECO_15_CaloHit_cfg.py --no_exec
```

**24_JEC** (`test/TTbar/24_JEC/step8_MINIAOD_24_JEC_cfg.py`)

```
cmsDriver.py step8 --filein file:$J/test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM --fileout file:step8_MINIAOD_24_JEC.root --customise_commands process.MINIAODSIMoutput.outputCommands.extend(['keep *_patJets_*_PAT', 'keep *_patJetsPuppi_*_PAT']) --python_filename $J/test/TTbar/24_JEC/step8_MINIAOD_24_JEC_cfg.py --no_exec
```

**29_NanoAOD** (`test/TTbar/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py`)

```
cmsDriver.py step9 --filein file:$J/test/TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM --fileout file:step9_NANO_29_NanoAOD.root --python_filename $J/test/TTbar/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py --no_exec
```

Times of the run of 12 December 2026 (`test/TTbar/runAll.log`): 02-29 from 15:44:50 to 15:54:10; 09 46 s, 10 (full
Geant4 and the mixing) 99 s, 11 40 s, 14 54 s, 15 75 s, 24 67 s, 29 34 s, the others under 25 s. The seed scan of 01
(SCAN=1, 12 seeds, four jobs at a time) from 15:42 to 15:44:12.

## 2. The cmsRun on the python configs

**The pileup of the bbbar journey.** 08: `common/pileupDraw_cfg.py` makes the draw of the MixingModule again with the
ttbar event (`test/TTbar/08_PU/out/draw_08_PU.txt`); the overlay of the stable particles of the in-time library events
(`python/genJetPileup_cff.py`) gives `ak4GenJetsNoNuPU` of `step2_GENJETPU_08_PU.root`. 10: the mixing of the DIGI step
without digitisers (`python/mixOnly_cff.py`) with the full-SIM library of the book (`test/10_SIM/out/
step2_SIM_pileup_10_SIM.root`), and `common/playbackCompare.py` compares its playback record with that of the book
(`test/TTbar/10_SIM/out/draw_10_SIM.txt`, section 4.3).

**17, the vertices.** The small job of chapter 17 on the RECO file of the ttbar event
(`test/TTbar/17_Vertex/run_17_Vertex.sh`):
```
cmsRun $J/test/17_Vertex/vertexAssoc_17_Vertex_cfg.py inputFiles=file:$J/test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=assoc_17_Vertex.root eventsToProcess=1:1:1
```
`pvRECO`: the sorter with its RECO settings (the score of each vertex, the vertex and quality of each track);
`pvJME`: the settings of `primaryVertexAssociationJME`, the association in the original order of the vertices
(`pvJME:original`), the tracks of stops 17 and 18.

**30, the cells.** `test/common/ttbarCells_cfg.py` runs the analyzer `TTbarCellDump` (section 3) on one file; five
jobs (`run_30_TTbar.sh`, `cells`):
```
cd $J/test/30_TTbar/out
C="globalTag=auto:phase1_2025_realistic era=Run3_2025"
cmsRun $J/test/common/ttbarCells_cfg.py kind=sim     inputFiles=file:$J/test/TTbar/10_SIM/out/step2_SIM_signal_10_SIM.root \
  outputFile=cells_sim_30_TTbar.root eventsToProcess=1:1:1-1:1:1 $C
cmsRun $J/test/common/ttbarCells_cfg.py kind=sim     inputFiles=file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root \
  outputFile=cells_simpu_30_TTbar.root eventsToProcess=1:1:747-1:1:810 $C      # the 64 in-time collisions, SKIP=746
cmsRun $J/test/common/ttbarCells_cfg.py kind=digi    inputFiles=file:$J/test/TTbar/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root \
  outputFile=cells_digi_30_TTbar.root eventsToProcess=1:1:1-1:1:1 $C
cmsRun $J/test/common/ttbarCells_cfg.py kind=readout inputFiles=file:$J/test/TTbar/13_FED/out/step5_RAW_13_FED.root \
  outputFile=cells_readout_30_TTbar.root eventsToProcess=1:1:1-1:1:1 $C
cmsRun $J/test/common/ttbarCells_cfg.py kind=rechit  inputFiles=file:$J/test/TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=cells_rechit_30_TTbar.root eventsToProcess=1:1:1-1:1:1 $C
```
The collections: sim `g4SimHits:EcalHitsEB/EE`, `g4SimHits:HcalHits`; digi `simEcalUnsuppressedDigis`,
`simHcalUnsuppressedDigis:HBHEQIE11/HFQIE10`; readout `simEcalDigis:ebDigis/eeDigis`, `simHcalDigis`; rechit
`ecalRecHit:EcalRecHitsEB/EE`, `hbhereco`, `hfreco`.

## 3. The analyzers

- `plugins/TTbarCellDump.cc` (EDAnalyzer, TFileService): one row per cell of ECAL, HB, HE, HF (tree `cells`: event,
  kind, sub 1 EB 2 EE 3 HB 4 HE 5 HF, detid, ieta, iphi, depth, eta, phi of the cell centre, e, raw, thr). sim: the
  SimHit energy, HCAL times the sampling factor of `hcalSimParameters` (HB/HE: the factor of |ieta|; HF: divided by
  `samplingFactor`), the ids relabelled with `HcalHitRelabeller`. digi and readout, "method 0": ECAL the sample 5 less
  the pedestal of its gain, times the gain ratio, `EcalADCToGeVConstant`, the intercalibration and the laser
  correction at the time of the event; HB/HE the charge of the samples SOI and SOI+1 less the effective pedestal
  (`effpedestal`, as MAHI) times `respcorrgain`; HF the charge of SOI less the pedestal times `respcorrgain`, the
  anodes of depth 3/4 summed into depth 1/2 (equal to `hfreco`). rechit: the energy. thr: `EcalPFRecHitThresholds`,
  `HcalPFCuts` ("withTopo"). HO, ES and ZDC are not dumped.
- `test/30_TTbar/ttbarMass_30_TTbar.py`: the jets of every stop (section 1 of the chapter), the matching
  (`patJetPartonMatch` rules: in order of decreasing quark pT, the nearest free jet within dR < 0.4 with
  |pT(jet) - pT(quark)| / pT(jet) < 3; dR only at 16-18), the masses; writes `masses_30_TTbar.txt` (stdout),
  `jets_30_TTbar.txt`, `ledger_30_TTbar.txt` and `WARNING_incomplete_30_TTbar.txt` (the quarks without a jet). The
  quarks: `common/ttbarTruth.py` (`six_quarks(gen, 'beforeFSR')`, the last copies before the final-state shower).
  Its checks: at 21 and 22 our clustering against `ak4PFJets` and `ak4PFJetsPuppi` (matched jets above 15 GeV).
  Its notes (section 4.4) hold the numbers of the text that are not masses: the cells, the L1 towers, the HLT paths,
  the vertices.
- `test/30_TTbar/ttbarPages_30_TTbar.py`: the figure `ttbar_30_TTbar.pdf` from `ledger_30_TTbar.txt` (three pads; the
  reference lines 4.8, 80.385, 172.5 GeV; grey: 10-13, 15; open markers at the floor: no jet).
- `test/common/ttbarTruth.py`: the tops, Ws and quarks of a generator file (`truth_01_ME.txt`); `--resolved` and
  `--clean`, the two tests of the seed scan (`TTbar/01_ME/run_01_ME.sh`, SCAN=1).

## 4. The tables

### 4.1 The seed scan (`test/TTbar/01_ME/out/seedScan_01_ME.txt`, in full)

```
== seed scan of 01_ME (2026-12-12 15:42): resolved = six quarks with pT > 30 GeV, |eta| < 2.4, dR > 0.4;
   clean = every quark its own jet at the full generator (0.7 < jet pT / quark pT < 1.3); rejected: none
seed 123456789: no (qbar- pT 20.1 < 30)
seed 123456790: no (qbar+ pT 29.3 < 30)
seed 123456791: no (q- pT 21.1 < 30; qbar- pT 27.5 < 30)
seed 123456792: resolved, not clean (bbar: jet pT / quark pT 0.31; qbar-: jet pT / quark pT 0.58)
seed 123456793: no (b pT 14.6 < 30; bbar pT 28.2 < 30; q+ pT 28.8 < 30; q- pT 7.5 < 30; dR(b,q-) 0.24 < 0.4)
seed 123456794: no (q+ pT 18.0 < 30; q- pT 13.8 < 30)
seed 123456795: no (q- pT 26.2 < 30)
seed 123456796: no (b |eta| 2.55 > 2.4; qbar+ |eta| 3.14 > 2.4; q- pT 18.7 < 30; q- |eta| 4.33 > 2.4; qbar- |eta| 3.20 > 2.4)
seed 123456797: no (q+ pT 22.8 < 30)
seed 123456798: no (qbar- pT 20.5 < 30)
seed 123456799: resolved, clean
seed 123456800: no (bbar |eta| 2.52 > 2.4; q+ pT 27.7 < 30; q+ |eta| 2.61 > 2.4; qbar- pT 22.3 < 30)
first resolved and clean seed: 123456799 (11-th seed)
```

The clean test of the two resolved seeds (`test/TTbar/01_ME/out/scan/clean_seed*.txt`):

```
#--------------------------------------------------------------------------
#                         FastJet release 3.4.1
#                 M. Cacciari, G.P. Salam and G. Soyez                  
#     A software package for jet finding and analysis at colliders      
#                           http://fastjet.fr                           
#	                                                                      
# Please cite EPJC72(2012)1896 [arXiv:1111.6097] if you use this package
# for scientific work and optionally PLB641(2006)57 [hep-ph/0512210].   
#                                                                       
# FastJet is provided without warranty under the GNU GPL v2 or higher.  
# It uses T. Chan's closest pair algorithm, S. Fortune's Voronoi code
# and 3rd party plugin jet algorithms. See COPYING file for details.
#--------------------------------------------------------------------------
== ttbarTruth step1_GENfull_seed123456792.root, event 1:1:1
        pdgId   st |       pT     eta     phi     mass |  pT last     eta     phi     mass
t           6   22 |   182.48  +1.855  +1.059  172.421 |   176.82  +1.587  +0.840  172.421
tbar       -6   22 |   182.48  +0.895  -2.083  172.437 |   190.79  +0.568  -1.701  172.437
W+         24   22 |   179.90  +1.488  +1.070   86.373 |   179.90  +1.488  +1.070   86.373
W-        -24   22 |   202.58  +0.583  -1.566   76.775 |   173.90  +0.582  -1.577   76.775
b           5   23 |    40.89  +0.800  -0.690    4.800 |    40.89  +0.800  -0.690    4.800
bbar       -5   23 |    29.11  -0.357  +2.663    4.800 |    14.87  -0.483  +0.650    4.800
q+          4   23 |   111.30  +1.346  +0.678    1.500 |    53.10  +1.383  +0.657    1.500
qbar+      -3   23 |    87.94  +1.458  +1.573    0.500 |    38.85  +1.389  +1.641    0.500
q-          3   23 |    92.76  +0.281  -1.248    0.500 |    36.19  +0.387  -1.128    0.500
qbar-      -4   23 |    91.15  +0.797  -1.911    1.500 |    83.89  +0.803  -1.871    1.500
masses of the hard process: m(W+) 86.373, m(W-) 76.775, m(t) 172.421, m(tbar) 172.437 GeV
the tops of the hard process: t pT 182.479 eta +1.8546 phi +1.0590, tbar pT 182.479 eta +0.8949 phi -2.0825
resolved (six quarks pT > 30, |eta| < 2.4, dR > 0.4): no (bbar pT 29.1 < 30)
  b      quark pT   40.9 | jet pT   40.9 (x1.00) dR 0.008
  bbar   quark pT   29.1 | jet pT    9.1 (x0.31) dR 0.354
  q+     quark pT  110.2 | jet pT  110.1 (x1.00) dR 0.015
  qbar+  quark pT   87.9 | jet pT   90.6 (x1.03) dR 0.031
  q-     quark pT   92.8 | jet pT   89.9 (x0.97) dR 0.038
  qbar-  quark pT   87.4 | jet pT   50.3 (x0.58) dR 0.032
clean (every quark its own jet, 0.7 < jet pT / quark pT < 1.3): no (bbar: jet pT / quark pT 0.31; qbar-: jet pT / quark pT 0.58)
```

```
#--------------------------------------------------------------------------
#                         FastJet release 3.4.1
#                 M. Cacciari, G.P. Salam and G. Soyez                  
#     A software package for jet finding and analysis at colliders      
#                           http://fastjet.fr                           
#	                                                                      
# Please cite EPJC72(2012)1896 [arXiv:1111.6097] if you use this package
# for scientific work and optionally PLB641(2006)57 [hep-ph/0512210].   
#                                                                       
# FastJet is provided without warranty under the GNU GPL v2 or higher.  
# It uses T. Chan's closest pair algorithm, S. Fortune's Voronoi code
# and 3rd party plugin jet algorithms. See COPYING file for details.
#--------------------------------------------------------------------------
== ttbarTruth step1_GENfull_seed123456799.root, event 1:1:1
        pdgId   st |       pT     eta     phi     mass |  pT last     eta     phi     mass
t           6   22 |    96.83  -1.306  -1.984  172.646 |    97.46  -1.296  -1.987  172.646
tbar       -6   22 |    96.83  -2.071  +1.158  172.048 |    94.29  -2.095  +1.200  172.048
W+         24   22 |    20.89  -1.833  +1.566   78.419 |    20.89  -1.833  +1.566   78.419
W-        -24   22 |    18.40  -2.638  -1.673   79.607 |    18.27  -2.645  -1.672   79.607
b           5   23 |   116.91  -0.783  -1.915    4.800 |   116.91  -0.783  -1.915    4.800
bbar       -5   23 |   112.14  -1.540  +1.244    4.800 |    66.33  -1.534  +1.273    4.800
q+          2   23 |    30.98  -0.443  -0.802    0.330 |    24.80  -0.467  -0.812    0.330
qbar+      -1   23 |    48.19  -0.900  +2.032    0.330 |    34.78  -0.925  +2.186    0.330
q-          1   23 |    39.18  -0.916  -2.972    0.330 |    38.25  -0.921  -2.948    0.330
qbar-      -2   23 |    38.53  -1.552  -0.304    0.330 |     2.73  -1.267  +0.209    0.330
masses of the hard process: m(W+) 78.419, m(W-) 79.607, m(t) 172.646, m(tbar) 172.048 GeV
the tops of the hard process: t pT 96.834 eta -1.3062 phi -1.9840, tbar pT 96.834 eta -2.0712 phi +1.1576
resolved (six quarks pT > 30, |eta| < 2.4, dR > 0.4): yes
  b      quark pT  116.9 | jet pT  100.4 (x0.86) dR 0.007
  bbar   quark pT  112.1 | jet pT  116.6 (x1.04) dR 0.009
  q+     quark pT   27.5 | jet pT   28.0 (x1.02) dR 0.020
  qbar+  quark pT   48.2 | jet pT   37.4 (x0.78) dR 0.124
  q-     quark pT   38.9 | jet pT   42.1 (x1.08) dR 0.032
  qbar-  quark pT   38.5 | jet pT   36.1 (x0.94) dR 0.033
clean (every quark its own jet, 0.7 < jet pT / quark pT < 1.3): yes
```

### 4.2 The hard process (`test/TTbar/01_ME/out/truth_01_ME.txt`, in full)

```
== ttbarTruth step1_GEN_01_ME.root, event 1:1:1
        pdgId   st |       pT     eta     phi     mass |  pT last     eta     phi     mass
t           6   22 |    96.83  -1.306  -1.984  172.646 |    95.75  -1.312  -1.989  172.646
tbar       -6   22 |    96.83  -2.071  +1.158  172.048 |    97.79  -2.064  +1.161  172.048
W+         24   22 |    21.56  -1.804  +1.558   78.419 |    21.56  -1.804  +1.558   78.419
W-        -24   22 |    17.66  -2.682  -1.580   79.607 |    17.66  -2.682  -1.580   79.607
b           5    1 |   115.88  -0.789  -1.916    4.800 |   115.88  -0.789  -1.916    4.800
bbar       -5    1 |   114.26  -1.526  +1.221    4.800 |   114.26  -1.526  +1.221    4.800
q+          2    1 |    30.87  -0.445  -0.795    0.330 |    30.87  -0.445  -0.795    0.330
qbar+      -1    1 |    48.54  -0.895  +2.026    0.330 |    48.54  -0.895  +2.026    0.330
q-          1    1 |    38.52  -0.931  -2.974    0.330 |    38.52  -0.931  -2.974    0.330
qbar-      -2    1 |    39.45  -1.534  -0.288    0.330 |    39.45  -1.534  -0.288    0.330
masses of the hard process: m(W+) 78.419, m(W-) 79.607, m(t) 172.646, m(tbar) 172.048 GeV
the tops of the hard process: t pT 96.834 eta -1.3062 phi -1.9840, tbar pT 96.834 eta -2.0712 phi +1.1576
resolved (six quarks pT > 30, |eta| < 2.4, dR > 0.4): yes
```

### 4.3 The pileup draw (`test/TTbar/10_SIM/out/draw_10_SIM.txt`, in full; `test/TTbar/08_PU/out/draw_08_PU.txt`)

```
A step3_MIX_10_SIM.root: bx -12.., collisions per bx 71 0 0 0 68 0 0 0 54 0 0 0 59 0 0 0 52 0 0 0 61 0 0 0 76 0 0 0 59 0 0 0 65 0 0 0 59 0 0 0 68 0 0 0 54 0 0 0 64 0 0 0 63 0 0 0 62 0 0 0 60 0 0 0, 995 in all, library events 1..995
B step3_MIX_10_SIM.root: bx -12.., collisions per bx 71 0 0 0 68 0 0 0 54 0 0 0 59 0 0 0 52 0 0 0 61 0 0 0 76 0 0 0 59 0 0 0 65 0 0 0 59 0 0 0 68 0 0 0 54 0 0 0 64 0 0 0 63 0 0 0 62 0 0 0 60 0 0 0, 995 in all, library events 1..995
the same draw: yes
```

```
== the draw for signal event 1:1:1: bunch crossings -12 .. 3
  bx  t [ns] collisions  library events
 -12    -300         71  1-71
 -11    -275         68  72-139
 -10    -250         54  140-193
  -9    -225         59  194-252
  -8    -200         52  253-304
  -7    -175         61  305-365
  -6    -150         76  366-441
  -5    -125         59  442-500
  -4    -100         65  501-565
  -3     -75         59  566-624
  -2     -50         68  625-692
  -1     -25         54  693-746
   0       0         64  747-810
   1      25         63  811-873
   2      50         62  874-935
   3      75         60  936-995
early (bx -12 .. -1): 746   in time (bx 0): 64, library events 747-810   late (bx 1 .. 3): 185   all: 995
library: 1000 events, every collision used at most once
skip 746 intime 64 total 995
```

The generated vertex of both events: z = 3.111935 cm (`genParticles:xyz0`, section 4.4, 17_Vertex).

### 4.4 The masses, the notes of the stops and the files read (`test/30_TTbar/out/masses_30_TTbar.txt`, in full)

The table of the masses is table 30.2 of the chapter and figure 30.1. The notes give: 09 the primaries; 10, 11, 13, 15
the energy of the cells by detector (the EB numbers of the text: 983, 2200, 380, 188 GeV); 12 the L1 jets and the
towers within dR < 0.4 of each quark (q+ 20 towers 17.5 GeV, largest 3.0; qbar- 12 towers 9.0 GeV, largest 2.0); 14
the HLT paths (76 of 733); 17 the vertices (z, errors, scores, the pileup collision at vertex 0), the track pT by the
vertex and quality the sorter gives it (b: vertex 0 BTrack 32.5, vertex 0 PrimaryDz 17.9, ours UsedInFit 2.5) and the
nearest jet of the tracks of the sorter's vertex 0 and of our vertex; 18 the two muons; 21, 22 the check against the
RECO jets; 22 the PUPPI weights (194 of 2697); 25-27 the b tag, the regression, the MET; 28 the factors of the
slimmed jets (the b jets with the regression); 29 the rawFactor and the regression of NanoAOD.

```
== ttbarMass_30_TTbar: the masses of the all-hadronic ttbar event 1:1:1 at every stop [GeV]
   jets: anti-kT R = 0.4; each of the six quarks of the top decays gets the nearest free jet within dR < 0.4 with |pT(jet) - pT(quark)| / pT(jet) < 3 (patJetPartonMatch; Delta R alone at the track stops 16-18)
stop               b    bbar      W+      W-       t    tbar objects  jets  the jets of the stop
01_ME           4.80    4.80   78.42   79.61  172.65  172.05       -     6  the six quarks of the top decays (no clustering)
02_PS           6.22    4.80   52.59   78.80  129.10  171.54      39    28  anti-kT 0.4 of the status 1 partons (showers)
03_MnM          6.22    4.80   52.59   78.80  129.10  171.54      39    28  as 02 (nothing matched or merged)
04_MPI          7.85    8.32   69.73   78.56  157.49  177.95     211   122  anti-kT 0.4 of the status 1 partons (+ MPI, remnants)
05_Had         10.23   21.13   69.45   87.46  154.76  188.96     395   155  anti-kT 0.4 of the primary hadrons
06_Decay       10.60   16.18   67.17   80.78  152.36  179.86     839   209  anti-kT 0.4 of the stable particles, neutrinos included
07_GenJet       9.73   16.18   67.17   80.78  143.21  179.86       -    37  ak4GenJetsNoNu (the CMS generator jets)
08_PU          33.66   48.92  134.85  148.98  240.34  286.95       -   263  ak4GenJetsNoNuPU (+ 64 in-time collisions)
09_G4          33.65   48.92  134.76  148.98  240.22  286.95    9570   305  anti-kT 0.4 of the Geant4 primaries (signal + in-time)
10_SIM         14.34   22.51   91.67  104.86  160.39  223.03   66434   228  anti-kT 0.4 of the calorimeter SimHits, calibrated scale
11_DIGI        24.74   27.83  141.04  136.86  242.77  286.43    9967   212  anti-kT 0.4 of the front-end frames above the PF threshold
12_L1T          0.00    0.00       -       -       -       -       -     8  the Level-1 jets (bx 0, massless)
13_FED         13.37   18.87   46.95   76.60  112.55  181.23    5392   216  anti-kT 0.4 of the read-out frames above the PF threshold
14_HLT         12.33   13.01   40.96   75.12  111.44  172.87       -   204  hltAK4PFJetsCorrected
15_CaloHit      7.83   13.29   29.34   42.09   74.24  117.31    3997   207  anti-kT 0.4 of the rec-hits above the PF threshold
16_Track       13.23   11.80   57.03   83.13  112.21  138.08    1728   111  anti-kT 0.4 of the high-purity tracks
17_Vertex       5.21    3.76   27.08   47.38   66.04   77.10     131    62  anti-kT 0.4 of the tracks of vertex 0 (JME association)
18_Lepton       5.20    3.76   27.08   47.38   66.04   77.10     131    62  as 17, the lepton tracks replaced by the leptons
19_PFCluster    6.31    9.13   24.21   43.23   68.10  118.43    1798   198  anti-kT 0.4 of the PF clusters (ECAL, HCAL, HF)
20_PFBlock     20.20   21.37   85.74  132.18  187.05  265.24    3522   205  anti-kT 0.4 of the block elements (tracks + clusters)
21_PFCand      17.70   16.79   70.27   92.66  150.78  196.82    2697   205  anti-kT 0.4 of the PF candidates
22_PUMit       10.92   10.05   42.05   58.29  105.93  142.45     194    71  anti-kT 0.4 of the PUPPI-weighted PF candidates
23_RecoJet     10.92   10.05   42.05   58.29  105.93  142.45       -    14  ak4PFJetsPuppi (raw)
24_JEC         12.02   11.53   46.15   65.14  116.68  160.81       -    11  slimmedJetsPuppi (L2L3-corrected)
25_BTag        12.02   11.53   46.15   65.14  116.68  160.81       -    11  as 24 (the b tag changes no energy)
26_BReg        11.31   14.52   46.15   65.14  113.70  177.54       -    11  as 24, the b and bbar jets regressed (UParT)
27_MET         11.31   14.52   46.15   65.14  113.70  177.54       -    11  as 26 (the MET changes no jet)
28_MiniAOD     11.30   14.49   46.10   65.11  113.60  177.28     194    71  anti-kT 0.4 of the packed candidates x PUPPI, x the factors of 26
29_NanoAOD     11.31   14.52   46.15   65.15  113.69  177.50       -    10  NanoAOD Jet (rounded), the b and bbar jets regressed

-- notes of the stops
09_G4        766 primaries of the signal, 8804 of the 64 in-time collisions
10_SIM       192789 cell rows, 66434 cells with energy; E: EB 983, EE 3005, HB 527, HE 3399, HF 38189 GeV
11_DIGI      93416 cell rows, 9967 cells with energy above the PF threshold; E: EB 2200, EE 3491, HB 566, HE 5279, HF 38017 GeV
12_L1T       8 Level-1 jets in bx 0 (massless), 8 before the demultiplexer (MP): 151.5, 79.5, 33.0, 32.0, 24.5, 24.0, 14.0, 1.5 GeV; the towers within dR < 0.4 of each quark (MP, bx 0): b: 19 towers 59.5 GeV, largest 18.5; bbar: 22 towers 92.0 GeV, largest 17.5; q+ (no jet): 20 towers 17.5 GeV, largest 3.0; qbar+: 24 towers 29.5 GeV, largest 5.0; q-: 18 towers 34.5 GeV, largest 14.0; qbar- (no jet): 12 towers 9.0 GeV, largest 2.0
13_FED       11317 cell rows, 5392 cells with energy above the PF threshold; E: EB 380, EE 703, HB 504, HE 5202, HF 38017 GeV
14_HLT       76 of 733 HLT paths accept the event, among them HLT_PFHT250_QuadPFJet30_PNet2BTagMean0p55_v7, HLT_PFHT280_QuadPFJet30_PNet1BTag0p20_PNet1Tauh0p50_v7, HLT_PFHT280_QuadPFJet30_v10, HLT_PFHT280_QuadPFJet30_PNet2BTagMean0p55_v10, HLT_PFHT280_QuadPFJet30_PNet2BTagMean0p60_v10
15_CaloHit   11180 cell rows, 3997 cells with energy above the PF threshold; E: EB 188, EE 190, HB 326, HE 2618, HF 38017 GeV
16_Track     1728 high-purity tracks
17_Vertex    131 tracks of vertex 0 (JME association); our vertex: rank 1 of 46, z 3.111879 +- 0.001083 cm (generated 3.111935), 94 tracks in its fit, score 1105; vertex 0: z 3.048046 +- 0.003591 cm, 15 tracks in its fit, score 2078, the nearest of the 64 in-time pileup collisions generated at z 3.0479 cm; the JME association gives vertex 0 131 of the 1482 tracks of the sorter; the track pT within dR < 0.4 of each quark by the vertex and quality the sorter gave it (RECO rules, >= 1 GeV): b: vertex 0 BTrack 32.5, vertex 0 PrimaryDz 17.9, other UsedInFit 10.3, other PrimaryDz 6.4, ours UsedInFit 2.5; bbar: other OtherDz 11.5, ours UsedInFit 10.0, other UsedInFit 9.2, vertex 0 PrimaryDz 8.8, vertex 0 UsedInFit 7.4, other PrimaryDz 1.8, ours PrimaryDz 1.3; q+: ours UsedInFit 11.1, other UsedInFit 9.3, other OtherDz 3.2; qbar+: ours UsedInFit 22.3, other UsedInFit 6.2, other PrimaryDz 1.0, other OtherDz 1.0; q-: ours PrimaryDz 24.4, other UsedInFit 10.1, ours UsedInFit 3.4, other PrimaryDz 3.4; qbar-: ours UsedInFit 17.9, other UsedInFit 10.9, other OtherDz 2.6, other PrimaryDz 1.6, vertex 0 UsedInFit 1.3; the nearest jet of the tracks of vertex 0 of the sorter: b 51.3 (dR 0.02), bbar 16.2 (dR 0.04), q+ 0.6 (dR 0.52), qbar+ 1.7 (dR 0.54), q- 0.4 (dR 0.14), qbar- 1.3 (dR 0.19); the nearest jet of the tracks of our vertex of the sorter: b 3.6 (dR 0.32), bbar 10.2 (dR 0.01), q+ 11.1 (dR 0.07), qbar+ 15.8 (dR 0.10), q- 27.7 (dR 0.05), qbar- 18.2 (dR 0.05)
18_Lepton    131 tracks of vertex 0 (JME association), 2 replaced by a muon, 0 by an electron
19_PFCluster ECAL 221, HCAL 212, HF 1365
20_PFBlock   elements: TRACK 1724, ECAL 221, HCAL 212, HFEM 668, HFHAD 697
21_PFCand    2697 PF candidates; 6 matched jets above 15 GeV, largest pT difference to the RECO jets 2.04e-06 GeV
22_PUMit     194 of 2697 PF candidates with a PUPPI weight > 0; 6 matched jets above 15 GeV, largest pT difference to the RECO jets 2.61e-06 GeV
25_BTag      b BvsAll 0.999; bbar BvsAll 0.992
26_BReg      b BvsAll 0.999; b regression UParT x0.941 (ptcorr 0.931 ptnu 1.112); bbar BvsAll 0.992; bbar regression UParT x1.260 (ptcorr 1.198 ptnu 1.206)
27_MET       b BvsAll 0.999; b regression UParT x0.941 (ptcorr 0.931 ptnu 1.112); bbar BvsAll 0.992; bbar regression UParT x1.260 (ptcorr 1.198 ptnu 1.206); PUPPI MET 27.3 GeV
28_MiniAOD   194 packed candidates with a PUPPI weight > 0; factors b x1.036, bbar x1.445, qbar+ x1.109, q- x1.110, qbar- x1.125, q+ x1.086
29_NanoAOD   regression b x0.941 (rawFactor 0.092, UParT ptcorr 0.931 ptnu 1.112); bbar x1.259 (rawFactor 0.129, UParT ptcorr 1.198 ptnu 1.206)

-- the files read
01_ME        TTbar/01_ME/out/step1_GEN_01_ME.root
02_PS        TTbar/02_PS/out/step1_GEN_02_PS.root
03_MnM       TTbar/03_MnM/out/step1_GEN_03_MnM.root
04_MPI       TTbar/04_MPI/out/step1_GEN_04_MPI.root
05_Had       TTbar/05_Had/out/step1_GEN_05_Had.root
06_Decay     TTbar/06_Decay/out/step1_GEN_06_Decay.root
07_GenJet    TTbar/07_GenJet/out/step2_GENJET_07_GenJet.root
08_PU        TTbar/08_PU/out/step2_GENJETPU_08_PU.root
09_G4        TTbar/09_G4/out/step2_G4_signal_09_G4.root
bbbar        09_G4/out/step2_G4_pileup_09_G4.root
10_SIM       30_TTbar/out/cells_sim_30_TTbar.root, 30_TTbar/out/cells_simpu_30_TTbar.root
11_DIGI      30_TTbar/out/cells_digi_30_TTbar.root
12_L1T       TTbar/12_L1T/out/step4_L1_12_L1T.root
13_FED       30_TTbar/out/cells_readout_30_TTbar.root
14_HLT       TTbar/14_HLT/out/step6_HLT_14_HLT.root
15_CaloHit   30_TTbar/out/cells_rechit_30_TTbar.root, TTbar/15_CaloHit/out/step7_RECO_15_CaloHit.root
17_Vertex    TTbar/17_Vertex/out/assoc_17_Vertex.root
24_JEC       TTbar/24_JEC/out/step8_MINIAOD_24_JEC.root
29_NanoAOD   TTbar/29_NanoAOD/out/step9_NANO_29_NanoAOD.root

WARNING: quarks without a jet: 12_L1T q+ qbar-
```

`WARNING_incomplete_30_TTbar.txt`:

```
quarks without a jet (dR < 0.4, dPt/Pt < 3): 12_L1T q+ qbar-
```

### 4.5 The jet of every quark at every stop (`test/30_TTbar/out/jets_30_TTbar.txt`, in full)

The numbers of the text on single jets: 02 the q+ jet 14.92 of 31.61 GeV, the b jet 82.56 of 116.11; 04 the q+ jet
28.29; 05 the b jets' masses 10.23, 21.13; 06 the qbar+ jet 37.42 of 48.19, the b jet 117.45; 07 the b jet 100.38;
08 the gains (b 128.25 - 100.38, bbar 143.99 - 116.57, W jets 20.5-33.3); 13 the q+ jet 13.71; 14 the q+ and qbar+
jets 14.51, 26.68; 15 the q+ and qbar- jets 8.76, 13.74; 16 the b jets 71.03, 52.91, the q+ jet 25.62; 17 the b jets
53.76, 27.28; 19 the q+ jet 6.94; 21, 22 and 24 the W jets; 26 the b jets 92.98, 146.43. The ECAL energy within
dR < 0.4 of qbar- at 10, 11, 13 (18, 67, 15 GeV) is the sum over the cells of the cell files (EB + EE: 3.0 + 14.9,
36.3 + 30.3, 2.1 + 13.3; 11 and 13 above the PF thresholds); the 11 jet of qbar-: 56.74 GeV at dR 0.315.

```
# the six quarks of the top decays and the jet each gets, stop by stop (ttbarMass_30_TTbar.py)
01_ME        b      quark pT  115.88 eta -0.789 phi -1.916 | jet pT  115.88 eta -0.789 phi -1.916 m   4.80 E  153.90 dR 0.000
01_ME        bbar   quark pT  114.26 eta -1.526 phi +1.221 | jet pT  114.26 eta -1.526 phi +1.221 m   4.80 E  275.25 dR 0.000
01_ME        q+     quark pT   30.87 eta -0.445 phi -0.795 | jet pT   30.87 eta -0.445 phi -0.795 m   0.33 E   33.98 dR 0.000
01_ME        qbar+  quark pT   48.54 eta -0.895 phi +2.026 | jet pT   48.54 eta -0.895 phi +2.026 m   0.33 E   69.33 dR 0.000
01_ME        q-     quark pT   38.52 eta -0.931 phi -2.974 | jet pT   38.52 eta -0.931 phi -2.974 m   0.33 E   56.47 dR 0.000
01_ME        qbar-  quark pT   39.45 eta -1.534 phi -0.288 | jet pT   39.45 eta -1.534 phi -0.288 m   0.33 E   95.69 dR 0.000
02_PS        b      quark pT  116.11 eta -0.796 phi -1.917 | jet pT   82.56 eta -0.883 phi -1.777 m   6.22 E  117.03 dR 0.164
02_PS        bbar   quark pT  114.66 eta -1.520 phi +1.226 | jet pT  114.66 eta -1.520 phi +1.226 m   4.80 E  274.74 dR 0.000
02_PS        q+     quark pT   31.61 eta -0.439 phi -0.835 | jet pT   14.92 eta -0.505 phi -0.985 m   0.00 E   16.87 dR 0.164
02_PS        qbar+  quark pT   44.37 eta -0.931 phi +2.067 | jet pT   44.37 eta -0.931 phi +2.067 m   0.33 E   65.05 dR 0.000
02_PS        q-     quark pT   38.31 eta -0.928 phi -2.977 | jet pT   38.31 eta -0.929 phi -2.977 m   1.63 E   56.08 dR 0.001
02_PS        qbar-  quark pT   39.29 eta -1.535 phi -0.285 | jet pT   38.94 eta -1.521 phi -0.297 m   2.37 E   93.42 dR 0.018
03_MnM       b      quark pT  116.11 eta -0.796 phi -1.917 | jet pT   82.56 eta -0.883 phi -1.777 m   6.22 E  117.03 dR 0.164
03_MnM       bbar   quark pT  114.66 eta -1.520 phi +1.226 | jet pT  114.66 eta -1.520 phi +1.226 m   4.80 E  274.74 dR 0.000
03_MnM       q+     quark pT   31.61 eta -0.439 phi -0.835 | jet pT   14.92 eta -0.505 phi -0.985 m   0.00 E   16.87 dR 0.164
03_MnM       qbar+  quark pT   44.37 eta -0.931 phi +2.067 | jet pT   44.37 eta -0.931 phi +2.067 m   0.33 E   65.05 dR 0.000
03_MnM       q-     quark pT   38.31 eta -0.928 phi -2.977 | jet pT   38.31 eta -0.929 phi -2.977 m   1.63 E   56.08 dR 0.001
03_MnM       qbar-  quark pT   39.29 eta -1.535 phi -0.285 | jet pT   38.94 eta -1.521 phi -0.297 m   2.37 E   93.42 dR 0.018
04_MPI       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  118.81 eta -0.788 phi -1.918 m   7.85 E  157.84 dR 0.006
04_MPI       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  114.93 eta -1.539 phi +1.245 m   8.32 E  280.36 dR 0.002
04_MPI       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   28.29 eta -0.452 phi -0.795 m   3.04 E   31.37 dR 0.011
04_MPI       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   40.17 eta -0.954 phi +2.136 m   5.55 E   60.14 dR 0.117
04_MPI       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   43.81 eta -0.910 phi -2.904 m   5.34 E   63.46 dR 0.067
04_MPI       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   33.60 eta -1.575 phi -0.329 m   0.00 E   84.61 dR 0.033
05_Had       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  116.90 eta -0.782 phi -1.913 m  10.23 E  154.88 dR 0.002
05_Had       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  116.79 eta -1.546 phi +1.253 m  21.13 E  287.19 dR 0.011
05_Had       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   28.55 eta -0.451 phi -0.806 m   5.13 E   31.92 dR 0.009
05_Had       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   38.28 eta -0.943 phi +2.144 m   9.83 E   57.42 dR 0.120
05_Had       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   44.07 eta -0.935 phi -2.936 m  12.55 E   65.98 dR 0.041
05_Had       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   38.24 eta -1.581 phi -0.308 m  11.58 E   97.53 dR 0.029
06_Decay     b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  117.45 eta -0.783 phi -1.913 m  10.60 E  155.70 dR 0.002
06_Decay     bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  116.57 eta -1.541 phi +1.252 m  16.18 E  285.05 dR 0.009
06_Decay     q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   28.00 eta -0.456 phi -0.787 m   3.82 E   31.20 dR 0.020
06_Decay     qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   37.42 eta -0.942 phi +2.149 m   6.85 E   55.68 dR 0.124
06_Decay     q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   42.13 eta -0.938 phi -2.949 m   7.62 E   62.52 dR 0.032
06_Decay     qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   36.07 eta -1.570 phi -0.332 m   7.19 E   90.68 dR 0.033
07_GenJet    b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  100.38 eta -0.788 phi -1.911 m   9.73 E  133.57 dR 0.007
07_GenJet    bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  116.57 eta -1.541 phi +1.252 m  16.18 E  285.05 dR 0.009
07_GenJet    q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   28.00 eta -0.456 phi -0.787 m   3.82 E   31.20 dR 0.020
07_GenJet    qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   37.42 eta -0.942 phi +2.149 m   6.85 E   55.68 dR 0.124
07_GenJet    q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   42.13 eta -0.938 phi -2.949 m   7.62 E   62.52 dR 0.032
07_GenJet    qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   36.07 eta -1.570 phi -0.332 m   7.19 E   90.68 dR 0.033
08_PU        b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  128.25 eta -0.805 phi -1.916 m  33.66 E  175.37 dR 0.022
08_PU        bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  143.99 eta -1.595 phi +1.254 m  48.92 E  372.62 dR 0.056
08_PU        q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   61.26 eta -0.462 phi -0.774 m  30.28 E   74.37 dR 0.033
08_PU        qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   57.94 eta -1.021 phi +2.157 m  22.55 E   93.61 dR 0.174
08_PU        q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   65.16 eta -0.977 phi -2.949 m  27.94 E  102.71 dR 0.066
08_PU        qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   67.25 eta -1.632 phi -0.312 m  32.43 E  181.50 dR 0.081
09_G4        b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  128.21 eta -0.805 phi -1.916 m  33.65 E  175.32 dR 0.022
09_G4        bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  143.99 eta -1.595 phi +1.254 m  48.92 E  372.62 dR 0.056
09_G4        q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   61.20 eta -0.462 phi -0.774 m  30.26 E   74.30 dR 0.033
09_G4        qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   57.91 eta -1.021 phi +2.157 m  22.55 E   93.57 dR 0.174
09_G4        q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   65.16 eta -0.977 phi -2.949 m  27.94 E  102.71 dR 0.066
09_G4        qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   67.25 eta -1.632 phi -0.312 m  32.43 E  181.50 dR 0.081
10_SIM       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   83.46 eta -0.774 phi -1.922 m  14.34 E  110.66 dR 0.011
10_SIM       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  130.12 eta -1.550 phi +1.208 m  22.51 E  321.27 dR 0.038
10_SIM       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   38.70 eta -0.431 phi -0.889 m   9.25 E   43.35 dR 0.088
10_SIM       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   48.33 eta -0.956 phi +2.157 m  10.71 E   72.91 dR 0.137
10_SIM       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   60.77 eta -0.905 phi -3.003 m  12.19 E   88.25 dR 0.034
10_SIM       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   40.56 eta -1.567 phi -0.329 m  10.97 E  101.97 dR 0.028
11_DIGI      b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  107.65 eta -0.812 phi -1.909 m  24.74 E  147.21 dR 0.030
11_DIGI      bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  138.67 eta -1.534 phi +1.208 m  27.83 E  337.45 dR 0.036
11_DIGI      q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   54.95 eta -0.263 phi -0.670 m  15.41 E   58.91 dR 0.223
11_DIGI      qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   76.95 eta -0.960 phi +2.150 m  19.31 E  116.87 dR 0.132
11_DIGI      q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   84.46 eta -0.915 phi -2.915 m  21.39 E  124.20 dR 0.056
11_DIGI      qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   56.74 eta -1.365 phi -0.557 m  15.21 E  119.31 dR 0.315
12_L1T       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   79.50 eta -0.826 phi -1.890 m   0.00 E  108.23 dR 0.051
12_L1T       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  151.50 eta -1.522 phi +1.262 m   0.00 E  363.74 dR 0.025
12_L1T       q+     quark pT   27.55 eta -0.443 phi -0.801 | no jet within dR < 0.4 and dPt/Pt < 3
12_L1T       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   24.00 eta -0.913 phi +2.218 m   0.00 E   34.73 dR 0.187
12_L1T       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   32.00 eta -0.913 phi -3.021 m   0.00 E   46.31 dR 0.049
12_L1T       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | no jet within dR < 0.4 and dPt/Pt < 3
13_FED       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   77.48 eta -0.800 phi -1.914 m  13.37 E  104.46 dR 0.017
13_FED       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  115.92 eta -1.550 phi +1.222 m  18.87 E  286.11 dR 0.024
13_FED       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   13.71 eta -0.569 phi -0.992 m   3.14 E   16.30 dR 0.229
13_FED       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   35.88 eta -1.006 phi +2.145 m   8.66 E   56.29 dR 0.155
13_FED       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   46.53 eta -0.915 phi -2.948 m   8.72 E   67.99 dR 0.023
13_FED       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.80 eta -1.523 phi -0.403 m   7.74 E   71.99 dR 0.103
14_HLT       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   98.07 eta -0.798 phi -1.909 m  12.33 E  131.58 dR 0.016
14_HLT       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  108.65 eta -1.555 phi +1.238 m  13.01 E  269.05 dR 0.016
14_HLT       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   14.51 eta -0.391 phi -0.698 m   2.44 E   15.83 dR 0.116
14_HLT       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   26.68 eta -0.931 phi +2.177 m   3.69 E   39.29 dR 0.148
14_HLT       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   44.04 eta -0.962 phi -2.930 m   6.91 E   66.43 dR 0.063
14_HLT       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   31.36 eta -1.541 phi -0.418 m   6.15 E   76.83 dR 0.115
15_CaloHit   b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   56.88 eta -0.791 phi -1.918 m   7.83 E   76.04 dR 0.009
15_CaloHit   bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT   92.04 eta -1.545 phi +1.214 m  13.29 E  226.04 dR 0.030
15_CaloHit   q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT    8.76 eta -0.474 phi -0.968 m   1.74 E    9.92 dR 0.169
15_CaloHit   qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   22.16 eta -0.944 phi +2.175 m   4.64 E   33.10 dR 0.149
15_CaloHit   q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   29.77 eta -0.924 phi -2.992 m   3.93 E   43.59 dR 0.022
15_CaloHit   qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   13.74 eta -1.548 phi -0.296 m   3.16 E   33.93 dR 0.009
16_Track     b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   71.03 eta -0.779 phi -1.907 m  13.23 E   94.64 dR 0.009
16_Track     bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT   52.91 eta -1.517 phi +1.286 m  11.80 E  126.96 dR 0.048
16_Track     q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   25.62 eta -0.478 phi -0.751 m   8.02 E   29.71 dR 0.061
16_Track     qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.66 eta -1.020 phi +2.169 m   6.83 E   43.88 dR 0.182
16_Track     q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   42.77 eta -0.953 phi -2.942 m   8.89 E   64.32 dR 0.048
16_Track     qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   36.93 eta -1.604 phi -0.350 m   9.99 E   96.08 dR 0.069
17_Vertex    b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   53.76 eta -0.775 phi -1.904 m   5.21 E   70.94 dR 0.014
17_Vertex    bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT   27.28 eta -1.507 phi +1.262 m   3.76 E   64.72 dR 0.037
17_Vertex    q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   11.07 eta -0.437 phi -0.729 m   0.88 E   12.17 dR 0.073
17_Vertex    qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   15.78 eta -0.925 phi +2.133 m   1.58 E   23.07 dR 0.104
17_Vertex    q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   28.16 eta -0.941 phi -2.928 m   3.13 E   41.71 dR 0.050
17_Vertex    qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   19.17 eta -1.558 phi -0.344 m   2.92 E   47.63 dR 0.040
18_Lepton    b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   53.76 eta -0.775 phi -1.904 m   5.20 E   70.94 dR 0.014
18_Lepton    bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT   27.28 eta -1.507 phi +1.262 m   3.76 E   64.72 dR 0.037
18_Lepton    q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   11.07 eta -0.437 phi -0.729 m   0.88 E   12.17 dR 0.073
18_Lepton    qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   15.78 eta -0.925 phi +2.133 m   1.58 E   23.07 dR 0.104
18_Lepton    q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   28.16 eta -0.941 phi -2.928 m   3.13 E   41.71 dR 0.050
18_Lepton    qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   19.17 eta -1.558 phi -0.344 m   2.92 E   47.63 dR 0.040
19_PFCluster b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   58.21 eta -0.790 phi -1.917 m   6.31 E   77.61 dR 0.008
19_PFCluster bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT   90.48 eta -1.563 phi +1.228 m   9.13 E  225.52 dR 0.028
19_PFCluster q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT    6.94 eta -0.455 phi -0.929 m   1.02 E    7.74 dR 0.128
19_PFCluster qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   19.65 eta -0.896 phi +2.215 m   2.65 E   28.21 dR 0.182
19_PFCluster q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   30.54 eta -0.927 phi -2.982 m   3.38 E   44.77 dR 0.016
19_PFCluster qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   13.87 eta -1.676 phi -0.369 m   2.96 E   38.48 dR 0.140
20_PFBlock   b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  129.24 eta -0.784 phi -1.911 m  20.20 E  172.25 dR 0.004
20_PFBlock   bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  140.74 eta -1.557 phi +1.240 m  21.37 E  349.47 dR 0.018
20_PFBlock   q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   31.20 eta -0.467 phi -0.815 m   8.87 E   35.77 dR 0.027
20_PFBlock   qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   51.69 eta -1.001 phi +2.178 m  12.03 E   80.71 dR 0.177
20_PFBlock   q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   73.30 eta -0.942 phi -2.959 m  12.85 E  109.09 dR 0.030
20_PFBlock   qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   55.21 eta -1.591 phi -0.376 m  14.53 E  141.85 dR 0.082
21_PFCand    b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT  102.94 eta -0.806 phi -1.908 m  17.70 E  139.37 dR 0.025
21_PFCand    bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  115.30 eta -1.554 phi +1.231 m  16.79 E  285.38 dR 0.019
21_PFCand    q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   28.57 eta -0.371 phi -0.685 m   8.49 E   31.72 dR 0.137
21_PFCand    qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   37.48 eta -0.984 phi +2.181 m   8.65 E   57.77 dR 0.171
21_PFCand    q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   47.87 eta -0.952 phi -2.932 m  10.22 E   71.99 dR 0.054
21_PFCand    qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   41.96 eta -1.563 phi -0.382 m  10.98 E  105.12 dR 0.079
22_PUMit     b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   89.79 eta -0.801 phi -1.914 m  10.92 E  120.66 dR 0.018
22_PUMit     bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  101.30 eta -1.549 phi +1.224 m  10.05 E  249.44 dR 0.022
22_PUMit     q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   16.25 eta -0.407 phi -0.751 m   2.70 E   17.82 dR 0.063
22_PUMit     qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   25.20 eta -0.924 phi +2.174 m   3.21 E   36.88 dR 0.144
22_PUMit     q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   31.79 eta -0.942 phi -2.932 m   3.78 E   47.12 dR 0.047
22_PUMit     qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   26.15 eta -1.521 phi -0.388 m   4.78 E   62.87 dR 0.089
23_RecoJet   b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   89.79 eta -0.801 phi -1.914 m  10.92 E  120.66 dR 0.018
23_RecoJet   bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  101.30 eta -1.549 phi +1.224 m  10.05 E  249.44 dR 0.022
23_RecoJet   q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   16.25 eta -0.407 phi -0.751 m   2.70 E   17.82 dR 0.063
23_RecoJet   qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   25.20 eta -0.924 phi +2.174 m   3.21 E   36.88 dR 0.144
23_RecoJet   q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   31.79 eta -0.942 phi -2.932 m   3.78 E   47.12 dR 0.047
23_RecoJet   qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   26.15 eta -1.521 phi -0.388 m   4.78 E   62.87 dR 0.089
24_JEC       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   98.82 eta -0.801 phi -1.914 m  12.02 E  132.80 dR 0.018
24_JEC       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  116.24 eta -1.549 phi +1.224 m  11.53 E  286.21 dR 0.022
24_JEC       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   17.64 eta -0.407 phi -0.751 m   2.93 E   19.34 dR 0.063
24_JEC       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.95 eta -0.924 phi +2.174 m   3.56 E   40.91 dR 0.144
24_JEC       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   35.28 eta -0.942 phi -2.932 m   4.20 E   52.29 dR 0.047
24_JEC       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.43 eta -1.521 phi -0.388 m   5.38 E   70.75 dR 0.089
25_BTag      b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   98.82 eta -0.801 phi -1.914 m  12.02 E  132.80 dR 0.018
25_BTag      bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  116.24 eta -1.549 phi +1.224 m  11.53 E  286.21 dR 0.022
25_BTag      q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   17.64 eta -0.407 phi -0.751 m   2.93 E   19.34 dR 0.063
25_BTag      qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.95 eta -0.924 phi +2.174 m   3.56 E   40.91 dR 0.144
25_BTag      q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   35.28 eta -0.942 phi -2.932 m   4.20 E   52.29 dR 0.047
25_BTag      qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.43 eta -1.521 phi -0.388 m   5.38 E   70.75 dR 0.089
26_BReg      b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   92.98 eta -0.801 phi -1.914 m  11.31 E  124.95 dR 0.018
26_BReg      bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  146.43 eta -1.549 phi +1.224 m  14.52 E  360.56 dR 0.022
26_BReg      q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   17.64 eta -0.407 phi -0.751 m   2.93 E   19.34 dR 0.063
26_BReg      qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.95 eta -0.924 phi +2.174 m   3.56 E   40.91 dR 0.144
26_BReg      q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   35.28 eta -0.942 phi -2.932 m   4.20 E   52.29 dR 0.047
26_BReg      qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.43 eta -1.521 phi -0.388 m   5.38 E   70.75 dR 0.089
27_MET       b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   92.98 eta -0.801 phi -1.914 m  11.31 E  124.95 dR 0.018
27_MET       bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  146.43 eta -1.549 phi +1.224 m  14.52 E  360.56 dR 0.022
27_MET       q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   17.64 eta -0.407 phi -0.751 m   2.93 E   19.34 dR 0.063
27_MET       qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.95 eta -0.924 phi +2.174 m   3.56 E   40.91 dR 0.144
27_MET       q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   35.28 eta -0.942 phi -2.932 m   4.20 E   52.29 dR 0.047
27_MET       qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.43 eta -1.521 phi -0.388 m   5.38 E   70.75 dR 0.089
28_MiniAOD   b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   92.93 eta -0.801 phi -1.914 m  11.30 E  124.88 dR 0.018
28_MiniAOD   bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  146.02 eta -1.549 phi +1.224 m  14.49 E  359.53 dR 0.022
28_MiniAOD   q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   17.63 eta -0.407 phi -0.751 m   2.93 E   19.33 dR 0.062
28_MiniAOD   qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.92 eta -0.924 phi +2.174 m   3.55 E   40.86 dR 0.144
28_MiniAOD   q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   35.27 eta -0.942 phi -2.932 m   4.20 E   52.28 dR 0.047
28_MiniAOD   qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.41 eta -1.521 phi -0.388 m   5.37 E   70.70 dR 0.089
29_NanoAOD   b      quark pT  116.91 eta -0.783 phi -1.915 | jet pT   92.95 eta -0.801 phi -1.914 m  11.31 E  124.91 dR 0.018
29_NanoAOD   bbar   quark pT  112.14 eta -1.540 phi +1.244 | jet pT  146.34 eta -1.549 phi +1.224 m  14.52 E  360.34 dR 0.022
29_NanoAOD   q+     quark pT   27.55 eta -0.443 phi -0.801 | jet pT   17.64 eta -0.407 phi -0.751 m   2.93 E   19.34 dR 0.063
29_NanoAOD   qbar+  quark pT   48.19 eta -0.900 phi +2.032 | jet pT   27.95 eta -0.924 phi +2.174 m   3.56 E   40.91 dR 0.144
29_NanoAOD   q-     quark pT   38.87 eta -0.916 phi -2.972 | jet pT   35.28 eta -0.942 phi -2.933 m   4.20 E   52.30 dR 0.047
29_NanoAOD   qbar-  quark pT   38.53 eta -1.552 phi -0.304 | jet pT   29.44 eta -1.521 phi -0.388 m   5.38 E   70.77 dR 0.089
```

### 4.6 The figure (`test/30_TTbar/out/ttbar_30_TTbar.pdf`, `ttbarpages_30_TTbar.log`)

```
  page: /afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/30_TTbar/out/ttbar_30_TTbar.pdf (29 stops)
```

### 4.7 The first resolved event (seed 123456792), not followed

Section 4.1: resolved, not clean (bbar 0.31, qbar- 0.58). Its journey was run on 12 December 2026 before the clean test
existed (`test/TTbar/runAll_seed123456792.log`); its outputs were replaced by those of seed 123456799. The numbers of
the open problems (PUPPI removes its b jet: 70.4 GeV of PF candidates within dR < 0.4 of the b quark, 1.0 GeV after
PUPPI; the displaced tracks in no vertex fit and nearer in z to pileup vertices) come from that run; to see them
again: `GENSEED=123456792 TTbar/runAll.sh` (from 02 on) and `RUN=1 30_TTbar/run_30_TTbar.sh`, then the jets of 21 and
22 in `jets_30_TTbar.txt`.

### 4.8 The release (relative to `$CMSSW_RELEASE_BASE/src`)

- `PhysicsTools/PatAlgos/python/mcMatchLayer0/jetMatch_cfi.py`, lines 6-16: `patJetPartonMatch`, `maxDeltaR = 0.4`,
  `maxDPtRel = 3.0`, `resolveAmbiguities = True`, `resolveByMatchQuality = False`.
- `CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`, lines 11-19: `primaryVertexAssociationJME`
  (`maxDzForPrimaryAssignment = 0.3`, `NumOfPUVtxsForCharged = 2`, `DzCutForChargedFromPUVtxs = 0.2`,
  `PtMaxCharged = 20.`, `EtaMinUseDz = 2.4`, `OnlyUseFirstDz = True`); from the python of the release: `preferHighRanked
  = False`, `useVertexFit = True`, `minJetPt = 25`, `maxJetDeltaR = 0.5`, `maxDistanceToJetAxis = 0.07`,
  `maxDzForJetAxisAssigment = 0.1`, `maxDxyForJetAxisAssigment = 0.1` (the same in `params_17_Vertex.txt` of the book).
- `CommonTools/RecoAlgos/src/PrimaryVertexAssignment.cc`: lines 72-75 the recovery of a split primary vertex (a track
  in the fit of vertex 1..NumOfPUVtxsForCharged within DzCutForChargedFromPUVtxs of vertex 0 in z goes to vertex 0),
  lines 136-174 the rule `BTrack`.
- The L1 jet seed: `jetSeedThreshold = 4` of the `L1TCaloParamsRcd` payload (chapter 12, "A Level-1 jet in four
  lines"); the towers and jets of the main processors: `simCaloStage2Digis:MP` of
  `test/TTbar/12_L1T/out/step4_L1_12_L1T.root`.
