# [E-] Chapter 15, CaloHit: technical companion

The offline local reconstruction of the calorimeters: the raw data unpacked, the ECAL and HCAL pulses fitted (the
out-of-time pileup subtracted), calibrated to GeV. ONE sample, the mixed event (Rule H of the Constitution). The RECO
job of the book runs here, once; chapters 16-23 read its output. Script: `test/15_CaloHit/run_15_CaloHit.sh`;
everything it produces goes to `test/15_CaloHit/out/`. Every number of `doc/chapter/chapter_15_CaloHit.tex` is listed
in section 4. All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with
`J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E): `test/14_HLT/out/step6_HLT_14_HLT.root`.

## 1. The cmsDriver.py commands

`test/15_CaloHit/run_15_CaloHit.sh` (variables: `REUSE=1` keeps an existing RECO file, `REUSE=0` runs it again, about
one minute; `ANALYZE=0` runs only the job; `jitjet_common.sh` sets `CONDITIONS`, `ERA`, `GEOMETRY`, `EVENT`):

```
cmsDriver.py step7 --filein file:$J/test/14_HLT/out/step6_HLT_14_HLT.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 \
  -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT \
  --fileout file:step7_RECO_15_CaloHit.root \
  --customise_commands "from JitJetSW.Journey.recoKeep_cff import keepReco; process = keepReco(process)
process.hbhereco.saveInfos = True
process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py
```

| argument | meaning |
|---|---|
| `--filein` | the HLT file of chapter 14: the raw event of chapter 13 (`rawDataCollector`, 678 FEDs), the HLT decision and products, the truth (genParticles, ak4GenJets, the g4SimHits of the signal, the TrackingParticles of the mixing) |
| `--conditions auto:phase1_2025_realistic` | `150X_mcRun3_2025_realistic_v1` (Rule I, (I4c): 2025 from the start) |
| `--era Run3_2025` | the reconstruction of 2025 (e.g. `ecal_cctiming`: the cross-correlation time of the ECAL) |
| `-s RAW2DIGI,L1Reco,RECO,RECOSIM` | the first part of step 3 of the 2025 RelVals (`upgradeStepDict['RecoNano']`, `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`), which also runs PAT and NANO; the book makes PAT in chapter 24 and NANO in chapter 29 |
| `--eventcontent FEVTDEBUGHLT` | keeps the raw data, the HLT products and the truth next to the RECO collections |
| `keepReco` (`python/recoKeep_cff.py`) | adds `keep *_<label>_*_RECO` for an explicit list of labels that FEVTDEBUGHLT drops and that 15-19 show: the unpacked calorimeter digis, `ecalMultiFitUncalibRecHit`, `hfprereco`, the tracker clusters and rec-hits, the seeds, candidates, tracks and classifiers of every tracking iteration (the displaced regional step added on 2026-12-11 for chapter 16; no number of this chapter changed), the unsorted vertices, the muon segments and standalone/global muons, the ECAL superclusters, electron seeds and GSF tracks, the conversions, the particle-flow rec-hits and clusters. A list, not `keep *_*_*_RECO`: the latter makes the output module ask for products of modules that sit in the Run-3 tasks but are never consumed, and one of them (`initialStepClassifier1`) needs a GBRForest (`MVASelectorIter0_13TeV`) that the 2025 global tag does not have. Every label was checked with the `Tracer` service (742 modules run on 2026-12-11) |
| `hbhereco.saveInfos = True` | `HBHEPhase1Reconstructor` also writes `HBHEChannelInfo` per channel reconstructed (charge, pedestal and gain of each of the 8 samples), for the MAHI example |

## 2. The cmsRun on the python config

```
cd $J/test/15_CaloHit/out
cmsRun ../step7_RECO_15_CaloHit_cfg.py > step7_RECO_15_CaloHit.log 2>&1
```

### Walk-through of `step7_RECO_15_CaloHit_cfg.py`

- `process.load('Configuration.StandardSequences.RawToDigi_cff')`, `L1Reco_cff`, `Reconstruction_cff`,
  `RecoSim_cff`: the four steps; the paths `raw2digi_step`, `L1Reco_step`, `reconstruction_step`, `recosim_step`, then
  `endjob_step` and `FEVTDEBUGHLToutput_step`.
- The modules of this chapter (effective parameters in `out/params_15_CaloHit.txt`, by
  `python3 ../common/recoParams.py <cfg> <module>...`, which prints `dumpPython()` of each module after the era and the
  customisations, the `cpu` case of a SwitchProducer):
  `ecalDigis` (`EcalRawToDigi`, FEDs 601-654), `ecalPreshowerDigis` (`ESRawToDigi`), `hcalDigis` (`HcalRawToDigi`),
  `ecalMultiFitUncalibRecHit` (`EcalUncalibRecHitProducer`, `EcalUncalibRecHitWorkerMultiFit`), `ecalRecHit`
  (`EcalRecHitProducer`, `EcalRecHitWorkerSimple`, recovery `EcalRecHitWorkerRecover`), `ecalPreshowerRecHit`
  (`ESRecHitProducer`, `ESRecoAlgo = 0`: `ESRecHitSimAlgo`), `hbhereco` (`HBHEPhase1Reconstructor`,
  `SimpleHBHEPhase1Algo` with MAHI), `hfprereco` (`HFPreReconstructor`), `hfreco` (`HFPhase1Reconstructor`,
  `HFFlexibleTimeCheck`), `horeco` (`HcalHitReconstructor`).
- The HCAL channels dropped by the database: `HcalSeverityLevelComputer` of the ES producer `hcalRecAlgos`,
  `DropChannelStatusBits = ['HcalCellMask', 'HcalCellOff', 'HcalCellDead']`.

### The content of the output ROOT file

`out/content_15_CaloHit.txt` (`edmDumpEventContent`): 866 products of the process `RECO`, next to 3063 of `HLT`, 67 of
`DIGI`, 50 of `L1`, 36 of `SIMFULL`, 12 of `DIGI2RAW`, 5 of `GEN`, 2 of `MIX`, 1 of `GENJET`. Those of this chapter:
`ecalDigis:ebDigis/eeDigis`, `ecalPreshowerDigis`, `hcalDigis` (QIE11, QIE10, HO frames),
`ecalMultiFitUncalibRecHit:EcalUncalibRecHitsEB/EE`, `ecalRecHit:EcalRecHitsEB/EE`,
`ecalPreshowerRecHit:EcalRecHitsES`, `hbhereco` (`HBHERecHit` and `HBHEChannelInfo`), `hfprereco`, `hfreco`, `horeco`.

## 3. The analyzer configs

```
cmsRun ../../common/recoDump_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root outputFile=dump_15_CaloHit.root \
  globalTag=auto:phase1_2025_realistic era=Run3_2025 eventsToProcess=1:1:1 doCalo=1 withHLT=1
python3 ../caloHits_15_CaloHit.py step7_RECO_15_CaloHit.root dump_15_CaloHit.root ledger_15_CaloHit.txt \
  ../../13_FED/out/ledger_13_FED.txt > hits_15_CaloHit.txt
python3 ../caloPages_15_CaloHit.py step7_RECO_15_CaloHit.root dump_15_CaloHit.root calo_15_CaloHit.pdf "<label>"
```

- `recoDump_cfg.py` runs `plugins/RecoDump.cc` (one analyzer for the chapters 15-19, switched by `doCalo`,
  `doTracker`, `doTracks`, `doMuons`). With `doCalo` it writes the tree `recoDump/cells`: one row per calorimeter
  channel that has a frame or a rec-hit (offline, and HLT with `withHLT`), with its position (`CaloGeometry`), its ECAL
  constants (`EcalADCToGeVConstant`, `EcalIntercalibConstants`, the laser correction at the time of the event,
  `EcalChannelStatus`, `EcalPedestals` at gain 12, the gain ratios, `EcalPulseShapes`, `EcalPFRecHitThresholds`) or
  HCAL constants (`HcalRespCorrs`, the gain and pedestal of capacitor 0, `HcalPFCuts`, `HcalChannelQuality`, the last
  two with the label `withTopo` that the HCAL producers use).
- `caloHits_15_CaloHit.py` (FWLite, `test/common/recoCommon.py`) prints the numbers of the subsections (section 4.2)
  and writes the ledger (section 4.1).
- `caloPages_15_CaloHit.py` (`test/common/recoDisplay.py`: the page of the C++ analyzers, 1400 x 900, a drawing pad and
  a text panel; the PNGs made from the PDF by `pdftoppm -cropbox`) draws `calo_15_CaloHit.pdf` and the PNGs
  `calo_15_CaloHit_<page>_run1_event1.png`, pages `etaphi`, `ecalfit`, `mahi`, `bjet`, `bbarjet`.

## 4. The tables

### 4.1 The ledger (`ledger_15_CaloHit.txt`, in full)

```
== ledger_15_CaloHit: the calorimeters reconstructed offline (RECO), event 1:1:1, the mixed event

-- 1. Frames: written by the readout (13_FED) -> unpacked here (RAW2DIGI) -> rec-hits
       written  unpacked  rec-hits   frames without a rec-hit
EB         766       766       759   channel status on the excluded list (EcalChannelStatus)
EE         623       623       623   
ES       18287     18287     18287   
HB        2518      2518      2518   
HE        4557      4557      4448   channel tagged bad in the database (HcalChannelQuality)
HF        3456      3456      1728   two anodes per rec-hit (hfprereco pairs them)
HO          11        11        11   

-- 2. Energy [GeV]: what arrives in the samples, what the fit takes away as out-of-time pileup, the rec-hits
       before the fit      out of time     rec-hits E          E_T        HLT E
EB              626.8            451.6          172.3        126.0        173.1   (multifit: in time 175.2 + out of time, bx -5..-1 and +1..+4)
EE             2325.5           1885.9          439.5        109.5        439.5   (multifit: in time 439.6 + out of time, bx -5..-1 and +1..+4)
HB             1069.5            408.9          660.6        478.6            -   (before: M0, two samples; out of time: M0 - MAHI)
HE             6097.8           3407.5         2690.3        512.1            -   (before: M0, two samples; out of time: M0 - MAHI)
HBHE                                           3350.9        990.6       3350.9
HF                  -                -        40617.7       1329.6      40617.7   (no fit: the charge of the sample of the crossing, the anodes of a PMT combined)
HO                  -                -            2.2          1.7          2.2   (no fit: the charge of a window of samples (HcalRecoParams), as at the HLT)
ES                  -                -         4.9674       1.1269            -   (preshower: the sum over the three samples, in GeV)
all                                           44582.5       2557.4   (EB, EE, HB, HE, HF, HO)

-- 3. The two jets of the signal: E_T of the rec-hits within Delta R < 0.4 of the generator jet [GeV]
b    jet: EB 4.0  EE 34.9  HBHE 35.2  | all 74.1
bbar jet: HF 152.9  | all 152.9
## ledger EB=172.3 EE=439.5 HB=660.6 HE=2690.3 HF=40617.7 HO=2.21 ET_all=2557.4
```

The sums quoted in the chapter: ECAL in the samples 626.8 + 2325.5 = 2952.3 GeV, out of time 451.6 + 1885.9 =
2337.5 GeV (79 %); HCAL M0 1069.5 + 6097.8 = 7167.3 GeV, out of time 408.9 + 3407.5 = 3816.4 GeV. The b jet in
the truth check (section 9 of the numbers): 7.30 + 84.70 = 92.0 GeV deposited by the signal in 26 + 249 = 275
crystals, rec-hits 7.67 + 88.46 = 96.1 GeV.

### 4.2 The numbers of the subsections (`hits_15_CaloHit.txt`, in full)

```
== caloHits_15_CaloHit: the calorimeters reconstructed offline, event 1:1:1
signal jet b    ak4GenJet pt 117.8 (visible 80.3) eta -1.589 phi -2.084
signal jet bbar ak4GenJet pt 115.9 (visible 115.9) eta -3.746 phi 1.008

-- 1. The raw data unpacked (RAW2DIGI)
unpacked: EB 766 EE 623 ES 18287 | QIE11 7075 (HB 2518, HE 4557) QIE10 (HF) 3456 HO 11
ECAL frames by their highest gain id (1 = x12, 2 = x6, 3 = x1): EB {1: 766} EE {1: 623}
QIE11 frames marked "mark and pass" by the zero suppression: 0

-- 2. ECAL, the amplitude of a pulse: the multifit (ecalMultiFitUncalibRecHit)
EB: 766 uncalibrated rec-hits, in-time amplitude 175.2 GeV (with the constants of section 3), out-of-time 451.6 GeV
   out-of-time by bunch crossing [GeV]: bx-5=60.9 bx-4=21.3 bx-3=23.5 bx-2=35.0 bx-1=84.2 bx+1=114.6 bx+2=48.1 bx+3=27.3 bx+4=36.7
   chi2: median 5.3, 90% 11.4; amplitude > 10 ADC: 101
   the naive estimate (highest sample - pedestal, every frame): 428.6 GeV
EE: 623 uncalibrated rec-hits, in-time amplitude 439.6 GeV (with the constants of section 3), out-of-time 1885.9 GeV
   out-of-time by bunch crossing [GeV]: bx-5=454.1 bx-4=154.7 bx-3=69.4 bx-2=124.9 bx-1=278.7 bx+1=345.0 bx+2=208.3 bx+3=145.9 bx+4=104.9
   chi2: median 4.7, 90% 11.0; amplitude > 10 ADC: 40
   the naive estimate (highest sample - pedestal, every frame): 1615.0 GeV

-- 3. ECAL, from ADC counts to GeV (ecalRecHit), and the preshower (ecalPreshowerRecHit)
EB: 759 rec-hits of 766 frames; sum E 172.3 GeV (positive 172.3, negative 0.0, 0 hits < 0), sum E_T 126.0 GeV, max E 3.50 GeV
   flags: kGood=759
   frame without a rec-hit: detid 838873215 ieta/ix -24 iphi/iy 127 channel status 3
   frame without a rec-hit: detid 838888574 ieta/ix -54 iphi/iy 126 channel status 13
   frame without a rec-hit: detid 838888578 ieta/ix -54 iphi/iy 130 channel status 13
   frame without a rec-hit: detid 838895790 ieta/ix -68 iphi/iy 174 channel status 14
   frame without a rec-hit: detid 838938328 ieta/ix 23 iphi/iy 216 channel status 1
   frame without a rec-hit: detid 838954172 ieta/ix 54 iphi/iy 188 channel status 3
   frame without a rec-hit: detid 838968487 ieta/ix 82 iphi/iy 167 channel status 13
   adc2gev  min 0.0389 median 0.0389 max 0.0389
   ic       min 0.7503 median 1.0237 max 1.3635
   lc       min 1.1474 median 1.4598 max 2.5069
   pfthr    min 0.3313 median 0.3573 max 0.4848
   noise of a crystal (pedestal rms at gain 12 x the constants): median 0.186 GeV
EE: 623 rec-hits of 623 frames; sum E 439.5 GeV (positive 439.5, negative 0.0, 0 hits < 0), sum E_T 109.5 GeV, max E 13.86 GeV
   flags: kGood=622 kPoorCalib=104 kDead=1
   rec-hit flagged dead/recovered: detid 872420238 ix/ieta 39 iy/iphi 14 channel status 11, E 0.000 GeV
   adc2gev  min 0.0682 median 0.0682 max 0.0682
   ic       min 0.3754 median 0.9140 max 2.0615
   lc       min 1.2079 median 2.0188 max 103.2591
   pfthr    min 0.2482 median 0.8177 max 54.2256
   noise of a crystal (pedestal rms at gain 12 x the constants): median 0.264 GeV
ES: 18287 rec-hits of 18287 digis, sum E 4967.4 MeV (positive 4967.4), 449 above 1 MeV

-- 4. HCAL barrel and endcap: MAHI (hbhereco)
HBHEChannelInfo (the input of the reconstructor, one per frame it reconstructs): 6966
HB: 2518 rec-hits, MAHI sum E 660.6 GeV (E_T 478.6), M0 (charge of 2 samples from the bunch crossing) 1069.5 GeV, MAHI of the next crossing 336.0 GeV; E > 0: 2232, E > 1 GeV: 70
   frames without a rec-hit: 0; their HcalChannelQuality status words: 
   particle-flow noise thresholds of these cells (HcalPFCuts, chapter 19): [0.4, 0.5, 0.6, 1.2] GeV
HE: 4448 rec-hits, MAHI sum E 2690.3 GeV (E_T 512.1), M0 (charge of 2 samples from the bunch crossing) 6097.8 GeV, MAHI of the next crossing 1744.1 GeV; E > 0: 3624, E > 1 GeV: 847
   frames without a rec-hit: 109; their HcalChannelQuality status words: 0x8002 (109 frames)
   particle-flow noise thresholds of these cells (HcalPFCuts, chapter 19): [0.2, 0.3, 0.5] GeV

-- 5. HF and HO
HF: 3456 QIE10 frames -> 1728 pre-rec-hits (a pair of anodes) -> 1728 rec-hits; sum E 40617.7 GeV, E_T 1329.6 GeV
   E by depth (1: long fibres, 2: short fibres; the anodes of the PMTs combined): d1=27429.6 d2=13188.1
   flag bits set (DataFormats/METReco/interface/HcalPhase1FlagLabels.h: 0 HFLongShort, 3 HFS8S1Ratio, 4 HFPET, 5 HFSignalAsymmetry, 6 HFAnomalousHit, 20 TimingFromTDC): {20: 1368}
   rec-hits above 50 GeV: 196; with a noise flag (bits 0, 3, 4, 5, 6): 0
HO: 11 frames -> 11 rec-hits, sum E 2.21 GeV: 0.07 0.26 0.30 0.16 0.13 0.21 -0.00 0.17 0.01 0.89 -0.01

-- 6. Offline and HLT side by side
EB   offline   759 hits     172.3 GeV (E_T   126.0) | HLT   762 hits     173.1 GeV (E_T   126.7) | both 759, equal energy 716; only offline 0 (0.0 GeV), only HLT 3 (0.8 GeV)
     offline - HLT on the common hits: sum -0.01 GeV, largest -0.00 and +0.00 GeV
EE   offline   623 hits     439.5 GeV (E_T   109.5) | HLT   623 hits     439.5 GeV (E_T   109.5) | both 623, equal energy 573; only offline 0 (0.0 GeV), only HLT 0 (0.0 GeV)
     offline - HLT on the common hits: sum -0.01 GeV, largest -0.01 and +0.01 GeV
HBHE offline  6966 hits    3350.9 GeV (E_T   990.6) | HLT  6600 hits    3350.9 GeV (E_T   990.6) | both 6600, equal energy 6596; only offline 366 (0.0 GeV), only HLT 0 (0.0 GeV)
     offline - HLT on the common hits: sum -0.00 GeV, largest -0.00 and +0.00 GeV
HF   offline  1728 hits   40617.7 GeV (E_T  1329.6) | HLT  1728 hits   40617.7 GeV (E_T  1329.6) | both 1728, equal energy 1728; only offline 0 (0.0 GeV), only HLT 0 (0.0 GeV)
     offline - HLT on the common hits: sum 0.00 GeV, largest +0.00 and +0.00 GeV
HO   offline    11 hits       2.2 GeV (E_T     1.7) | HLT    11 hits       2.2 GeV (E_T     1.7) | both 11, equal energy 11; only offline 0 (0.0 GeV), only HLT 0 (0.0 GeV)
     offline - HLT on the common hits: sum 0.00 GeV, largest +0.00 and +0.00 GeV

-- 7. The rec-hits of the two signal jets (Delta R < 0.4 of the generator jet)
b    jet: EB 29 hits E_T 4.0; EE 261 hits E_T 34.9; HBHE 142 hits E_T 35.2; HF 0 hits E_T 0.0; HO 0 hits E_T 0.0 | all E_T 74.1 GeV
bbar jet: EB 0 hits E_T 0.0; EE 0 hits E_T 0.0; HBHE 0 hits E_T 0.0; HF 34 hits E_T 152.9; HO 0 hits E_T 0.0 | all E_T 152.9 GeV

-- 8. Worked examples
ECAL crystal of the b jet with the most energy: EE detid 872418829 (ix/ieta 28, iy/iphi 13), eta -1.632 phi -2.110
   samples (ADC, gain id): 203/1 204/1 203/1 212/1 281/1 307/1 296/1 275/1 255/1 238/1
   pedestal at gain 12 200.00 ADC (rms 1.96), gain ratios 12/6 2.000 6/1 6.000
   pulse-shape template (12 samples, EcalPulseShapes): 0.1164 0.7562 1.0000 0.8972 0.6868 0.4915 0.3441 0.2457 0.1741 0.1234 0.0874 0.0620
   multifit: amplitude 106.80 ADC, chi2 4.24, jitter 0.017 (x 25 ns), out-of-time amplitudes [ADC]: bx-5=1.18 bx-4=2.42 bx-3=0.00 bx-2=0.00 bx-1=0.00 bx+1=0.00 bx+2=0.00 bx+3=1.94 bx+4=0.00
   constants: ADCToGeV 0.06818, intercalibration 0.93004, laser correction 2.01334 -> 0.12767 GeV per ADC count
   rec-hit: E 13.636 GeV (amplitude x constants = 13.636), time 0.42 ns, E_T 5.136 GeV
HCAL cell of the b jet with the most energy: HE ieta -18 iphi 50 depth 3, eta -1.523 phi -1.963
   samples: 8, sample of the bunch crossing (SOI) 3
   charge per sample [fC]: 163.7 105.0 241.0 23187.8 9239.8 2435.6 987.3 1026.1
   pedestal per sample [fC]: 153.7 153.5 152.7 151.8 153.7 153.5 152.7 151.8
   gain per sample [GeV/fC]: 0.00068 0.00068 0.00068 0.00068 0.00068 0.00068 0.00068 0.00068
   (charge - pedestal) x gain [GeV]: 0.01 -0.03 0.06 15.60 6.15 1.55 0.57 0.59
   rec-hit: MAHI 24.197 GeV, M0 24.885 GeV, MAHI of the next crossing 0.160 GeV, chi2 1.37, time 1.00 ns; respcorr 0.9917
HF cell of the bbar jet with the most energy: ieta -34 iphi 11 depth 1, eta -3.745: E 1265.58 GeV, E_T 59.80 GeV, time 4.50 ns

-- 9. Against the truth: the in-time deposits of the signal in the ECAL crystals (its PCaloHits, 0 <= t < 100 ns, as in 13_FED; the pileup hits are not in the file)
EB: crystals with a signal deposit > 0.5 GeV and a rec-hit: 12, deposit 16.38 GeV, rec-hit 16.48 GeV, ratio 1.006
EB: crystals with a signal deposit > 1.0 GeV and a rec-hit: 6, deposit 12.11 GeV, rec-hit 11.85 GeV, ratio 0.979
EB: crystals with a signal deposit > 2.0 GeV and a rec-hit: 2, deposit 6.90 GeV, rec-hit 6.90 GeV, ratio 1.000
EB: b jet (Delta R < 0.4): signal deposit 7.30 GeV in 26 crystals, of them with a rec-hit 7.30 GeV; rec-hits of these crystals 7.67 GeV
EE: crystals with a signal deposit > 0.5 GeV and a rec-hit: 40, deposit 77.12 GeV, rec-hit 79.41 GeV, ratio 1.030
EE: crystals with a signal deposit > 1.0 GeV and a rec-hit: 21, deposit 63.84 GeV, rec-hit 66.85 GeV, ratio 1.047
EE: crystals with a signal deposit > 2.0 GeV and a rec-hit: 12, deposit 49.97 GeV, rec-hit 52.80 GeV, ratio 1.057
EE: b jet (Delta R < 0.4): signal deposit 84.70 GeV in 249 crystals, of them with a rec-hit 84.70 GeV; rec-hits of these crystals 88.46 GeV
   the crystal of the worked example: signal deposit 12.780 GeV, rec-hit 13.636 GeV
```

The ECAL channel statuses of the frames without a rec-hit (`CondFormats/EcalObjects/interface/EcalChannelStatusCode.h`):
1 `kDAC`, 3 `kNoisy`, 11 `kNonRespondingIsolated`, 13 `kDeadFE`, 14 `kNoDataNoTP`. The HCAL status word `0x8002`
(`CondFormats/HcalObjects/interface/HcalChannelStatus.h`): bit 1 `HcalCellMask`, bit 15 `HcalCellTrigMask`; the 109
cells are HE depth 1 at `ieta = -18` (56) and `+18` (53).

### 4.3 The parameters (`params_15_CaloHit.txt`)

The values quoted in the chapter: `ecalMultiFitUncalibRecHit.algoPSet`: `activeBXs = -5..4`,
`dynamicPedestalsEB/EE = False`, `timealgo = 'crossCorrelationMethod'`, `amplitudeThresholdEB/EE = 10`,
`outOfTimeThresholdGain12pEB = 3.0`, `outOfTimeThresholdGain61pEB = 12.0`, `...EE = 1000`. `ecalRecHit`:
`ChannelStatusToBeExcluded = [kDAC, kNoisy, kNNoisy, kFixedG6, kFixedG1, kFixedG0, kNonRespondingIsolated, kDeadVFE,
kDeadFE, kNoDataNoTP]`, `killDeadChannels = True`, `EBLaserMIN/MAX = 0.5/3.0`, `EELaserMIN/MAX = 0.5/8.0`,
`recoverEBFE/EEFE = True`. `hltEcalRecHit` (chapter 14 config): `ChannelStatusToBeExcluded = []`. `hbhereco.algorithm`:
`activeBXs = -3..4`, `chiSqSwitch = -1`, `dynamicPed = False`, `applyTimeSlew = True`, `samplesToAdd = 2`,
`correctionPhaseNS = 6.0`, `useMahi = True`, `useM2 = useM3 = False`; `hbhereco.use8ts = True`,
`dropZSmarkedPassed = True`. `hfprereco`: `sumAllTimeSlices = False`. `hfreco.algorithm`: `Class =
'HFFlexibleTimeCheck'`, `tlimits = (-1000, 1000, -1000, 1000)`, `energyWeights` (26 values), `setNoiseFlags = True`.
`horeco`: `recoParamsFromDB = True`. `hltHbhereco`: `HcalRecHitSoAToLegacy` from `hltHbheRecoSoA`.

### 4.4 The pages

`out/calo_15_CaloHit.pdf` and its PNGs: `etaphi` (figure 15.6), `ecalfit` (15.2), `bjet` (15.3), `mahi` (15.4),
`bbarjet` (15.5).

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The section was built from the effective configurations of the default Phase-2 RECO job (Run4D110, generated and
never run: `cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9
--geometry ExtendedRun4D110 --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root
--fileout file:p2.root --no_exec`; for the HCAL conditions of the HLT also the Phase-2 DIGI+HLT job, `cmsDriver.py
step2 -s DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:@relvalRun4` with the same era, conditions and
geometry) and of the 2025 job of this chapter, compared with `dumpPython()`, and from
`conddb list` of the two global tags. The claims, in the order of the section, each checked against the file and line
quoted in the chapter:

1. Opening: default Phase-2 version Run4D110 = geometry ExtendedRun4D110, GT auto:phase2_realistic_T33, era Phase2C17I13M9; phase2_realistic -> 150X_mcRun4_realistic_v1 (T33 overrides tracker tags only); 2025 GT 150X_mcRun3_2025_realistic_v1
2. Opening: the Phase-2 era is built on Run3_noMkFit (made from Run3), not on Run3_2025
3. P1: Phase-2 ECAL barrel electronics: 6.25 ns sampling, 16 samples, gains 10 and 1 (Run-3: 25 ns, 10 samples)
4. P1: the Phase-2 weights producer replaces the multifit only under phase2_ecal_devel; the preshower is excluded only there
5. P1: only the _ecalDevel workflow adds phase2_ecal_devel; it runs ECAL-only reco after removing trigger & downstream steps
6. P1: default Phase-2 RECO runs ecalMultiFitUncalibRecHit, not ecalUncalibRecHitPhase2
7. P1: fixed weights in the C++ (16 values), sum ~2e-6; amplitude error 1, pedestal 0, chi2 0; input simEcalUnsuppressedDigis
8. P1: under phase2_ecal_devel ecalRecHit takes no EE input and switches off dead-channel killing and recovery
9. P2: activeBXs -5..+4 in both effective multifit configurations
10. P2: same pulse-shape, covariance and sample-correlation tags in both GTs; effective payloads inserted 2015-02-07
11. P2: Phase-2 relval pileup AVE_200_BX_25ns mixes crossings -3..+3; a -12..+3 variant exists but no workflow names it
12. P3: the comment 'use CC timing method for Run3 and Phase 2 (carried over from Run3 era)' and the ecal_cctiming settings
13. P3: ecal_cctiming is added by Run3_2025 only (not by the Phase-2 era)
14. P3: effective timing settings: Phase-2 RatioMethod, OOT barrel thresholds 5, default tags; 2025 crossCorrelationMethod, 3/12, ':CC'
15. P3: time-calibration tags and insertion times (default label in both GTs; ':CC' offset label -> cctiming_v01)
16. P4: hcalHardcodeConditions in the Phase-2 era; the HCAL conditions file is loaded by every job
17. P4: effective ES config: Phase-2 es_hardcode toGet = 26 records (no ElectronicsMap), iLumi -1, es_prefer_hcalHardcode, also in the Phase-2 DIGI+HLT job; 2025 toGet = GainWidths only
18. P4: Phase-2 GT lists HcalRespCorrs_v5.00_mc and HcalPFCuts_2023_V1.0_mc; 2025 reads HcalRespCorrs_2025_MOY_v3_mc
19. P4: with iLumi <= 0 no recalibration objects are built; response corrections are 1 except the layer-0 weight 0.5/1.2
20. P4: MAHI pulse shape from the hardcoded recoShape; HF gain index by depth parity
21. P4: ECAL tags of the Phase-2 GT are the TL1000 names that aging.py builds; insertion 2017-05-04
22. P4: aged HCAL only via the Aging1000 / Aging3000 workflows
23. P5: hbhereco, hfprereco, hfreco, horeco, hcalDigis identical between Phase-2 and 2025
24. P5: MAHI activeBXs -3..4; killHE under phase2_hgcal
25. P5: HF reconstruction comments and values
26. P5: HFPhase1PMTParams tag same in both GTs, inserted 2016-09-12
27. P6: D110 reco geometry: HCAL, ZDC, EcalBarrel, TOWER, HGCal; no EE, no preshower
28. P6: preshower modules still scheduled in Phase-2; ecalRecHit still has EE inputs; 12 ES records with the same tags
29. P6: phase2_common removes only reducedEcalRecHitsES
