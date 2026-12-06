# [E-] Chapter 13, FED: technical companion

The readout after the Level-1 accept: what the back-end boards (front-end drivers, FEDs) keep of the accepted crossing,
subdetector by subdetector, the packing into the raw event (`DIGI2RAW`) and the round trip back to digis (`RAW2DIGI`).
ONE sample, the mixed event (Rule H of the Constitution). Every number of `doc/chapter/chapter_13_FED.tex` is in
`test/13_FED/out/` (2025, the chapter) and `test/13_FED/out2024/` (2024, Rule I3), and is listed in section 4.

Until 5 December 2026 the readout was step 7 of chapter 12 (the L1 job, function `triggerAndReadout` of
`python/digiReadout_cff.py`, analysed by `test/12_L1T/readout_12_L1T.py`) and the packing was the first part of the
HLT job of chapter 13 (`-s DIGI2RAW,HLT:@relval2025`); the HLT is now chapter 14. The modules, the parameters and the
outputs are the same: the frames written (EB 766, EE 623, ES 18 287, HCAL 7075 + 3456 + 11), the 678 FEDs and their
1 775 760 bytes, the HLT decision of chapter 14 (`test/tmp/out_before_fed/` keeps the outputs of the earlier layout).
The old `readout_12_L1T.txt` counted 400 + 223 EE frames (read in full + zero suppression) by `EEDetId::sc()`; the
readout units of the DCC follow the electronics mapping, and one frame of a partial supercrystal belongs to a unit read
in full: 401 + 222 (section 4.2).

## 1. The cmsDriver.py commands

`test/13_FED/run_13_FED.sh` (variables: `REUSE=1` keeps the ROOT files, `ANALYZE=0` runs only the jobs, `PNG=0` no PNG
pages; `jitjet_common.sh` sets `CONDITIONS`, `ERA`, `GEOMETRY`, `EVENT`):

```
cmsDriver.py step5 --filein file:$J/test/12_L1T/out/step4_L1_12_L1T.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s DIGI2RAW \
  --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG --fileout file:step5_RAW_13_FED.root \
  --customise_commands "from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)
process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/13_FED/step5_RAW_13_FED_cfg.py

cmsDriver.py unpack --filein file:step5_RAW_13_FED.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s RAW2DIGI \
  --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG --fileout file:unpack_13_FED.root \
  --customise_commands "process.FEVTDEBUGoutput.outputCommands = cms.untracked.vstring('drop *', 'keep *_*_*_RAW2DIGI')
process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/13_FED/unpack_13_FED_cfg.py
```

| argument | meaning |
|---|---|
| `--filein` | the input (Rule E): the L1 file of chapter 12, which holds the digis of chapter 11 as the front-ends hold them (the tracker suppressed, every calorimeter channel: `simEcalUnsuppressedDigis`, `simHcalUnsuppressedDigis`, the muon digis), the trigger primitives (`simEcalTriggerPrimitiveDigis`, `simHcalTriggerPrimitiveDigis`, `simCscTriggerPrimitiveDigis`, ...) and the Level-1 products (`simGtStage2Digis`: the accept) |
| `--conditions auto:phase1_2025_realistic` | `150X_mcRun3_2025_realistic_v1` (Rule I). The readout reads `EcalSRSettingsRcd` (`EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc`, label `''`; the tag also has `EcalSRSettings_fullReadout_v01_mc` under the label `fullReadout`, used by the premixing), `ESThresholdsRcd` (`ESThresholds_LG_V03_mc`), `HcalZSThresholdsRcd` (`HcalZSThresholds_2025_MOY_mc`); the packers read the electronics maps (`EcalMappingElectronicsRcd`, `HcalElectronicsMapRcd`, `SiStripFedCablingRcd`, `SiPixelFedCablingMapRcd`, `CSCChamberMapRcd`, `DTReadOutMappingRcd`, `RPCEMapRcd`, `GEMChMapRcd`) |
| `--era Run3_2025` | the packers of Run 3: `run3_GEM` adds `gemPacker` and sets `useGEMs` of `cscpacker`; `run3_common` removes the CASTOR packer (`Configuration/StandardSequences/python/DigiToRaw_cff.py`, lines 32, 50-52) |
| `-s DIGI2RAW` | the path `digi2raw_step = cms.Path(process.DigiToRaw)`: the packers of every subdetector and of the Level-1 trigger, then `rawDataCollector` |
| `--eventcontent FEVTDEBUG` | everything is kept: the digis held and written next to the raw event (`readout()` also keeps `simEcalUnsuppressedDigis`) |
| `--customise_commands` (`readout`) | see section 2 |
| `-s RAW2DIGI` | the unpackers of the release (`Configuration/StandardSequences/python/RawToDigi_cff.py`, the same C++ types as the unpackers at the head of the HLT paths); `drop *, keep *_*_*_RAW2DIGI` keeps only what they make |

### The 2024 comparison run (Rule I3)

`test/13_FED/run_13_FED_2024.sh` runs the same two jobs with `--conditions auto:phase1_2024_realistic --era Run3_2024`
on `test/12_L1T/out2024/step4_L1_12_L1T.root` (made by `test/12_L1T/run_12_L1T_2024.sh`), configurations
`step5_RAW_2024_13_FED_cfg.py` and `unpack_2024_13_FED_cfg.py`, output in `test/13_FED/out2024/`, the same analyses,
and `yearCompare_13_FED.py` -> `out2024/compare_13_FED.txt`. The 2024 tag reads
`EcalSRSettings_2023_EBZS6.5_EEZS6.0_DCC2_mc` and `HcalZSThresholds_2024_50fb_v1.0_mc`; `ESThresholds_LG_V03_mc` in
both years.

## 2. The cmsRun on the python config

```
cd $J/test/13_FED/out
cmsRun ../step5_RAW_13_FED_cfg.py > step5_RAW_13_FED.log 2>&1      # a few seconds for the event, about a minute in all
cmsRun ../unpack_13_FED_cfg.py    > unpack_13_FED.log 2>&1
```

### Walk-through of `step5_RAW_13_FED_cfg.py`

- `process.load('Configuration.StandardSequences.DigiToRaw_cff')`: the task `DigiToRaw` (table 13.4 of the chapter:
  `siPixelRawData`, `SiStripDigiToRaw`, `ecalPacker`, `esDigiToRaw`, `hcalRawDatauHTR` and `hcalRawDataVME`, `cscpacker`,
  `dtpacker`, `rpcpacker`, `gemPacker`, the Level-1 packers `caloLayer1RawFed1354/1356/1358`, `caloStage2Raw`,
  `bmtfStage2Raw`, `omtfStage2Raw`, `gmtStage2Raw`, `gtStage2Raw`, ..., `ctppsRawData`, `rawDataCollector`).
- the schedule `digi2raw_step, endjob_step, FEVTDEBUGoutput_step`.
- the customise line, `readout(process)` of `python/digiReadout_cff.py`:
  1. loads `SimCalorimetry/EcalSelectiveReadoutProducers/python/ecalDigis_cfi.py` (`simEcalDigis`,
     `EcalSelectiveReadoutProducer`), `SimCalorimetry/EcalZeroSuppressionProducers/python/ecalPreshowerDigis_cfi.py`
     (`simEcalPreshowerDigis`, `ESZeroSuppressionProducer`) and
     `SimCalorimetry/HcalZeroSuppressionProducers/python/hcalDigisRealistic_cfi.py` (`simHcalDigis`, `HcalRealisticZS`),
     the three modules the production `DIGI` step runs in `calDigiTask`, unchanged;
  2. defines the filter `l1tAccept = cms.EDFilter('TriggerResultsFilter', triggerConditions = ['L1_*'], hltResults = '',
     l1tResults = 'simGtStage2Digis', l1tIgnoreMaskAndPrescale = False, throw = True)` (the FinalOR: an event passes if
     one algorithm of the menu fired, its final decision, after mask and prescale) and the path
     `readout_step = cms.Path(l1tAccept + simEcalDigis + simEcalPreshowerDigis + simHcalDigis)`, inserted in the
     schedule before `digi2raw_step`;
  3. remakes at the head of `digi2raw_step` the three Level-1 products the packers read and the L1 file of chapter 12
     does not keep: `simGtExtFakeStage2Digis` (the external conditions of the global trigger, `L1TExtCondProducer`),
     `simTwinMuxDigis` (with `twinmuxParamsSource`, `fakeTwinMuxParams`) and `l1tZDCEtSums`, with the configurations
     of the L1 job;
  4. removes `ctppsPixelRawData` (no PPS in this chain: the packer would fail on the missing PPS digis);
  5. sets `SelectEvents = readout_step` on the output module: only an accepted event is written;
  6. keeps `simEcalUnsuppressedDigis` (the frames held), for the analyses of this chapter.
- the last customise line selects the event of the book.

### The content of the output ROOT file

`step5_RAW_13_FED.root` (33.4 MB) holds the input (the digis of chapter 11, the products of the L1 job) and, from the
process `DIGI2RAW`:

| product | what it is |
|---|---|
| `EBDigiCollection simEcalDigis:ebDigis`, `EEDigiCollection simEcalDigis:eeDigis` | the ECAL frames written (10 samples with the gain): 766 + 623 |
| `EBSrFlagsSorted simEcalDigis:ebSrFlags`, `EESrFlagsSorted simEcalDigis:eeSrFlags` | the selective-readout flag of each trigger tower (2448) / supercrystal (624): 1 = zero suppression, 3 = full readout |
| `ESDigiCollection simEcalPreshowerDigis` | the preshower strips written: 18 287 |
| `QIE11DigiCollection simHcalDigis:HBHEQIE11DigiCollection`, `QIE10DigiCollection simHcalDigis:HFQIE10DigiCollection`, `HODigiCollection simHcalDigis` | the HCAL frames kept: 7075, 3456, 11 |
| `edm::TriggerResults TriggerResults` (process `DIGI2RAW`) | `readout_step` (the accept) and `digi2raw_step` |
| `FEDRawDataCollection rawDataCollector` | the raw event: 678 FEDs with data, 1 775 760 bytes |
| `FEDRawDataCollection` of each packer (`siPixelRawData`, `SiStripDigiToRaw`, `ecalPacker`, ...) | the blocks of each packer before the event builder |

`unpack_13_FED.root` holds only the products of `RAW2DIGI`: `siPixelDigis`, `siStripDigis:ZeroSuppressed`,
`ecalDigis:ebDigis/eeDigis/EcalTriggerPrimitives` and the SR flags, `ecalPreshowerDigis`, `hcalDigis`, `muonCSCDigis`,
`muonDTDigis`, `muonRPCDigis`, `muonGEMDigis`, `gtStage2Digis`, ...

## 3. The analyzer configs

```
cd $J/test/13_FED/out
cmsRun $J/test/common/digiAnalyzer_cfg.py inputFiles=file:step5_RAW_13_FED.root outputFile=digiAnalyzer_13_FED.root \
  maxEvents=1 eventsToProcess=1:1:1 globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended \
  pdfFile=digiAnalyzer_13_FED.pdf pngPrefix=digiAnalyzer_13_FED savePNG=1 calo=readout \
  sampleLabel="chapter 13: the event as it is read out|..."
python3 $J/test/13_FED/readout_13_FED.py . ../step5_RAW_13_FED_cfg.py > readout_13_FED.txt
python3 $J/test/13_FED/rawData_13_FED.py . ../step5_RAW_13_FED_cfg.py > raw_13_FED.txt
python3 $J/test/common/digiThresholds.py ../step5_RAW_13_FED_cfg.py > thresholds_13_FED.txt
python3 $J/test/13_FED/ledger_13_FED.py . > ledger_13_FED.txt
```

- `DigiAnalyzer` (`plugins/DigiAnalyzer.cc`, the analyzer of chapter 11) with `calo=readout`: the calorimeter frames
  are read from `simEcalDigis`, `simEcalPreshowerDigis` and `simHcalDigis`, the frames the readout writes; the rest as in
  chapter 11. Output: `digiAnalyzer_13_FED.pdf`, `_etaphi_run1_event1.png` (the display of the chapter), `_rz_run1_event1.png`,
  `.log`, `.root`.
- `readout_13_FED.py` (FWLite, no cmsRun): the accept; the ECAL selective readout (the trigger-tower flags, the SR
  flags, the towers read in full and why, the frames held and written, the zero suppression replayed with the weights
  and thresholds of the payload, which it reads with `conddb list` and `conddb dump` from the global tag of the
  configuration; the energy the filter sees; the in-time deposits of the signal, its `PCaloHit`s, written or not); the
  preshower and HCAL; the digis that reach the packers unchanged. Lines starting with `## ` repeat the numbers for the
  ledger.
- `rawData_13_FED.py` (FWLite): the raw event by subsystem (FED numbers parsed from `FEDNumbering.h` of the release),
  the largest FEDs, the round trip collection by collection (pixels, strips, ECAL frames, primitives and SR flags,
  preshower, HCAL; the muon chambers digi by digi against the rule of each packer, read from the configuration), the
  Level-1 record packed and unpacked, the bytes per digi.
- `digiThresholds.py`: the parameters of the readout modules and of the packers.
- `ledger_13_FED.py`: the ledger from the `## ` lines of the two text files.
- `yearCompare_13_FED.py` (2024 run): every `## ` number of the two runs side by side.

## 4. The tables

### 4.1 The ledger (`ledger_13_FED.txt`, in full)

```
== ledger_13_FED: the readout after the Level-1 accept, the raw event
accept: FinalOR=1, 54 algorithms fired (chapter 12)

-- 1. The digis: held by the front-ends (chapter 11) -> written by the readout -> unpacked from the raw event
                                    held   written  unpacked    identical   what decides
pixels                             66773     66773     66773        66773   the readout chip, before the accept (chapter 11)
strips                            373891    373891    373891       373891   the FED algorithm, run by the digitiser (chapter 11)
ECAL barrel (EB)                   61200       766       766          766   the DCC: selective readout
ECAL endcaps (EE)                  14648       623       623          623   the DCC: selective readout
preshower (ES)                     83554     18287     18287        18287   the ES FED: zero suppression
HCAL barrel (HB)                    9072      2518                          the uHTR: zero suppression
HCAL endcap (HE)                    6768      4557                          the uHTR: zero suppression
HCAL forward (HF)                   3456      3456      3456         3456   none: read in full
HCAL outer (HO)                     2160        11        11           11   the uHTR: zero suppression
   HB + HE (QIE11) unpacked                   7075      7075         7075
CSC strip digis                     7216      1456      1920         1456   the packer: chambers with a CLCT pre-trigger (8 of 44); + 464 strips with zero samples
CSC wire digis                       263        79        79           79   the packer: chambers with an ALCT (9 of 36)
CSC comparator digis (*)             223        77        76           76   the packer: chambers with a CLCT (9 of 39)
DT digis                              24        24        24           24   none
RPC digis                              7         4         4            4   the windows of the trigger links (bx -2..+2)
GEM digis                            101        38        38           38   the packer: bx -3..+4, written at bx 0
all (*: comparators not counted)    629133    472483                          75.1 % of the digis written

-- 2. The energy
ECAL EB, the energy its zero-suppression filter sees (the weights of the DCC: in time, pedestal and out-of-time pileup subtracted):
   held   -200.3 GeV  (positive 2622.2, negative -2822.6)
   written 166.6 GeV  (positive 181.4, negative -14.8)
   dropped -366.9 GeV  (positive 2440.8, negative -2807.7)
   the signal (its in-time deposits): 67.08 GeV in 5218 crystals, written 20.58 GeV in 123 crystals (31 %)
ECAL EE, the energy its zero-suppression filter sees (the weights of the DCC: in time, pedestal and out-of-time pileup subtracted):
   held    -23.7 GeV  (positive 889.0, negative -912.7)
   written 165.7 GeV  (positive 184.7, negative -19.0)
   dropped -189.4 GeV  (positive 704.3, negative -893.7)
   the signal (its in-time deposits): 288.62 GeV in 6117 crystals, written 102.45 GeV in 445 crystals (35 %)
preshower, the signal: 245.27 MeV in 1069 strips, written 228.85 MeV in 871 strips (93 %)
HCAL: frames only (the zero suppression compares the code of one sample with the level of the channel; the energy scale is in the
   conditions, not in the file): HB 9072 -> 2518, HE 6768 -> 4557, HO 2160 -> 11, HF 3456 -> 3456 (read in full)
tracker: unchanged here (the pixels and the strips arrive suppressed from chapter 11)

-- 3. The raw event (rawDataCollector)
subsystem            FEDs         kB   share
strip                 381      902.8   52.1%
pixel                 108      263.0   15.2%
HCAL                   44      252.5   14.6%
preshower              40      155.6    9.0%
CSC                    36       77.9    4.5%
ECAL                   54       53.3    3.1%
Level-1 trigger         7       26.8    1.5%
GEM                     2        1.7    0.1%
DT                      3        0.5    0.0%
RPC                     3        0.2    0.0%
all                   678     1734.1
```

### 4.2 The readout (`readout_13_FED.txt`, without the `## ` lines)

```
== readout_13_FED: step5_RAW_13_FED.root
the zero suppression of the DCC: global tag 150X_mcRun3_2025_realistic_v1, payload EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc (conddb dump): weights ['-0.3740', '-0.3740', '-0.3629', '0.2721', '0.4681', '0.3707'] on the samples 2-7 (x1024: [-383, -383, -372, 279, 479, 380]), 0.0350 GeV per ADC count in EB, 0.0600 in EE; low-interest thresholds EB 0.3325 GeV, EE 0.3600 GeV; symmetric 0

-- 1. The accept
  global trigger, bunch crossing 0: FinalOR=1 (algorithms with a final decision: 54)
  path readout_step             accepted
  path digi2raw_step            accepted

-- 2. The ECAL selective readout (simEcalDigis), steered by the trigger-tower flags of the primitives of chapter 12
  trigger-tower flags of the EB primitives (2448 towers): low(0)=2437 mid(1)=10 high(3)=1 other=0
  trigger-tower flags of the EE primitives (1584 towers): low(0)=1575 mid(1)=6 high(3)=3 other=0

  EB: selective-readout flags of the 2448 trigger towers (value: n; 0 suppress, 1 zero suppression, 3 read in full) [(1, 2430), (3, 18)]; read in full: 18
    EB tower read in full: ieta=-4 iphi=15 ecalTP=2.5 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=-5 iphi=24 ecalTP=2.0 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=-9 iphi=42 ecalTP=2.0 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=-16 iphi=63 ecalTP=2.0 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=-17 iphi=46 ecalTP=2.5 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=4 iphi=39 ecalTP=0.0 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=4 iphi=40 ecalTP=0.0 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=4 iphi=41 ecalTP=1.0 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=5 iphi=39 ecalTP=0.0 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=5 iphi=40 ecalTP=4.5 GeV ttFlag=3 (high itself)
    EB tower read in full: ieta=5 iphi=41 ecalTP=0.5 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=5 iphi=42 ecalTP=3.0 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=6 iphi=39 ecalTP=0.0 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=6 iphi=40 ecalTP=0.0 GeV ttFlag=0 (next to a high one)
    EB tower read in full: ieta=6 iphi=41 ecalTP=2.0 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=8 iphi=64 ecalTP=2.0 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=11 iphi=27 ecalTP=2.5 GeV ttFlag=1 (mid itself)
    EB tower read in full: ieta=11 iphi=36 ecalTP=2.5 GeV ttFlag=1 (mid itself)
    EB towers read in full: 18 = high itself 1, mid itself 10, next to a high one 7
    frames held by the front-ends 61200, written 766: 450 in the 18 trigger towers read in full, 316 passed the zero suppression elsewhere
    the zero suppression replayed (the filter of the DCC on every frame held): threshold 0.3325 GeV = 38/4 = 9.50 ADC counts; frames written by it: output 38 to 108; frames dropped: output -461 to 37; dropped at or above the threshold: 0 (the replay agrees with the DCC); written because a sample left gain 12: 0
    energy seen by the DCC filter, GeV: held -200.3 (positive 2622.2, negative -2822.6); written 166.6 (positive 181.4, negative -14.8); dropped -366.9 (positive 2440.8, negative -2807.7)
    dropped frames with more than 0.2 GeV in the filter: 2038, 488.7 GeV
    frames with an amplitude >= 15 ADC (max - pedestal): 247, of them written 149
    frames with an amplitude >= 30 ADC (max - pedestal): 13, of them written 11
    crystals with an in-time deposit of the signal: 5218 (67.08 GeV), of them written: 123 (20.58 GeV); written frames with no deposit of the signal: 643
    signal deposit > 0.1 GeV: 113 crystals (38.58 GeV), 22 of them written (19.00 GeV; 11 in a full-readout unit)
    signal deposit > 0.5 GeV: 17 crystals (19.38 GeV), 12 of them written (16.38 GeV; 5 in a full-readout unit)
    signal deposit > 1.0 GeV: 6 crystals (12.11 GeV), 6 of them written (12.11 GeV; 3 in a full-readout unit)

  EE: selective-readout flags of the 624 supercrystals (value: n; 0 suppress, 1 zero suppression, 3 read in full) [(1, 606), (3, 18)]; read in full: 18
    frames held by the front-ends 14648, written 623: 401 in the 18 supercrystals read in full, 222 passed the zero suppression elsewhere
    the zero suppression replayed (the filter of the DCC on every frame held): threshold 0.3600 GeV = 24/4 = 6.00 ADC counts; frames written by it: output 24 to 105; frames dropped: output -162 to 23; dropped at or above the threshold: 0 (the replay agrees with the DCC); written because a sample left gain 12: 0
    written with an output below the threshold: 1 frames, all of units read in full through the electronics mapping (partial supercrystals; EEDetId::sc() gives another supercrystal)
    energy seen by the DCC filter, GeV: held -23.7 (positive 889.0, negative -912.7); written 165.7 (positive 184.7, negative -19.0); dropped -189.4 (positive 704.3, negative -893.7)
    dropped frames with more than 0.2 GeV in the filter: 896, 229.2 GeV
    frames with an amplitude >= 15 ADC (max - pedestal): 61, of them written 45
    frames with an amplitude >= 30 ADC (max - pedestal): 11, of them written 9
    crystals with an in-time deposit of the signal: 6117 (288.62 GeV), of them written: 445 (102.45 GeV); written frames with no deposit of the signal: 178
    signal deposit > 0.1 GeV: 553 crystals (214.31 GeV), 126 of them written (96.09 GeV; 103 in a full-readout unit)
    signal deposit > 0.5 GeV: 78 crystals (118.96 GeV), 40 of them written (77.12 GeV; 28 in a full-readout unit)
    signal deposit > 1.0 GeV: 34 crystals (88.70 GeV), 21 of them written (63.84 GeV; 17 in a full-readout unit)
    EE crystals with a signal deposit > 1 GeV written: 21, |eta| 1.55-2.53 (approx.), deposits 1.03-12.78 GeV (sum 63.84), amplitude 7-104 ADC
    EE crystals with a signal deposit > 1 GeV NOT written: 13, |eta| 2.47-2.88 (approx.), deposits 1.02-5.81 GeV (sum 24.86), amplitude 1-6 ADC

-- 3. The preshower zero suppression (simEcalPreshowerDigis)
  ES strips: 137216; frames held (strips with a hit, and noise-only frames where the noise passes 3 sigma): 83554; written: 18287
  strips with an in-time deposit of the signal: 1069 (245.27 MeV), of them written: 871 (228.85 MeV)

-- 4. The HCAL zero suppression (simHcalDigis)
  HCAL held -> written: HBHE(QIE11) 15840 -> 7075 (HB 9072 -> 2518, HE 6768 -> 4557), HF(QIE10) 3456 -> 3456, HO 2160 -> 11

-- 5. The digis that reach the packers as the digitisers of chapter 11 made them
  pixels: 66773 digis (suppressed by the readout chip before the accept)
  strips: 373891 digis (the zero suppression of the FED, applied by the digitiser of chapter 11)
  CSC strip         7216 digis (simMuonCSCDigis:MuonCSCStripDigi)
  CSC wire           263 digis (simMuonCSCDigis:MuonCSCWireDigi)
  CSC comparator     223 digis (simMuonCSCDigis:MuonCSCComparatorDigi)
  DT                  24 digis (simMuonDTDigis:)
  RPC                  7 digis (simMuonRPCDigis:)
  GEM                101 digis (simMuonGEMDigis:)

-- 6. What the readout sends (frames held by the front-ends -> frames read out)
  pixels: 66773 digis (suppressed before the accept)
  strips: 373891 digis (zero suppression of the FED, applied by the digitiser)
  ECAL: EB 766 of 61200, EE 623 of 14648 frames; ES 18287 of 83554 held
  HCAL: HBHE 7075 of 15840, HF 3456 of 3456, HO 11 of 2160 frames
  muons: CSC strip 7216, CSC wire 263, CSC comparator 223, DT 24, RPC 7, GEM 101
  all: 629133 digis and frames held, 478493 read out (the muon digis, 7611 without the comparator digis, as they reach the packers)
```

How the chapter reads it.

- The barrel: 18 trigger towers read in full give 18 x 25 = 450 frames; 316 more pass the filter: 766 of 61 200. The
  replay of the filter (integer weights round(w x 1024) = -383, -383, -372, 279, 479, 380 on the samples 2-7, sum >> 8,
  threshold round(0.3325 / (0.035 / 4)) = 38 quarters of a count) gives the decision of the DCC for every frame held.
- The endcaps: 18 supercrystals read in full, 401 frames, plus 222 elsewhere. One frame written with a filter output
  below the threshold lies in a readout unit read in full through the electronics mapping (`EcalSelectiveReadout`
  uses `EcalElectronicsMapping` for the readout units of the endcaps; a partial supercrystal at the edge is read through
  a neighbouring channel), while `EEDetId::sc()` assigns it to another supercrystal; the earlier analysis of chapter 12
  counted it among the zero-suppressed ones (400 + 223).
- The energy of the signal not written, by deposit (the differences of the lines `signal deposit > x`): EB below 0.1
  GeV 28.50 held, 1.58 written; 0.1-1 GeV 26.47 held, 6.89 written; above 1 GeV 12.11, all written. EE below 0.1 GeV
  74.31 held, 6.36 written; 0.1-1 GeV 125.61 held, 32.25 written; above 1 GeV 88.70 held, 63.84 written. Not written:
  94.87 GeV below 0.1 GeV, 113.0 GeV between 0.1 and 1 GeV (EE 93.36), 24.86 GeV above 1 GeV (the 13 EE crystals), 232.67 in
  all, in 5095 + 5672 = 10 767 crystals.

The parameters (`thresholds_13_FED.txt`, section 2; `conddb dump` of the payloads):

| | value | where |
|---|---|---|
| ECAL selective readout | weights -0.374 -0.374 -0.3629 0.2721 0.4681 0.3707 on samples 2-7 (`ecalDccZs1stSample = 2`), `ebDccAdcToGeV` 0.035, `eeDccAdcToGeV` 0.06, `srpLowInterestChannelZS` 0.3325 / 0.36 GeV, `srpHighInterestChannelZS` -1e9 (no suppression in a unit read in full), `deltaEta = deltaPhi = 1`, `actions` 1 3 3 3 5 7 7 7, `symetricZS` 0 | `EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc`; `configFromCondDB = True` in `ecalDigis_cfi.py`; the filter: `SimCalorimetry/EcalSelectiveReadoutAlgos/src/EcalSelectiveReadoutSuppressor.cc` (`accept`) |
| tower classes | mid from 2 GeV, high from 4 GeV | `EcalTPGPhysicsConst_2025_mc_EB_4.0_2.0_EE_4.0_2.0` (companion of chapter 12) |
| preshower | 6 ADC counts on the second sample (`ts2 = 6`, `zs = 0`) | `ESThresholds_LG_V03_mc` |
| HCAL | per channel; HB 25.4, HE 9.0 on average over the channels in use, HO 24; HF none (`HFlevel -9999`); `use1ts True`, `HBregion = HEregion = [5, 6]`: the code of time slice 5; `HBlevel 8`, `HElevel 9`, `HOlevel 24` of the python unused (`useConfigZSvalues = 0`, `HcalZSAlgoRealistic.cc`, lines 27-44, 82-93) | `HcalZSThresholds_2025_MOY_mc` (2024: `HcalZSThresholds_2024_50fb_v1.0_mc`, 19.0 and 6.9) |
| strips (the box of 13.3.2) | `FedAlgorithm = 4`, factors 5 and 2 of `SiStripThreshold_Ideal_31X_v2`, applied in the digitiser | `SimTracker/SiStripDigitizer/plugins/SiStripDigitizerAlgorithm.cc`, lines 455-492; companion of chapter 11, section 4.9 |
| `cscpacker` | `formatVersion 2020`, `usePreTriggers True`, `packEverything False`, `packByCFEB False`, `preTriggerWindowMin/Max -3/1`, `alctWindowMin/Max -3/3`, `clctWindowMin/Max -3/3`, `useGEMs True`, `useCSCShowers True` | `EventFilter/CSCRawToDigi/python/cscPacker_cfi.py`; the rule: `EventFilter/CSCRawToDigi/src/CSCDigiToRaw.cc`, lines 72-160, `CSCDigiToRawAccept.cc` (`bx = getBX() - nominalBX`, the central crossings `CLCT_CENTRAL_BX = 7`, `ALCT_CENTRAL_BX = 3` of `DataFormats/CSCDigi/interface/CSCConstants.h`) |
| `gemPacker` | `minBunch -3`, `maxBunch 4`, `simulatePulseStretching True` | `EventFilter/GEMRawToDigi/plugins/GEMDigiToRawModule.cc`, lines 113-136 (a digi of bx -3..4 is written at bx 0) |
| `muonRPCDigis` | `RPCDigiMerger`: `bxMinTwinMux/MaxTwinMux -2/2`, `bxMinOMTF/MaxOMTF -3/4`, `bxMinCPPF/MaxCPPF -2/2`, `inputTagSimRPCDigis simMuonRPCDigis`, the three link tags empty | `EventFilter/RPCRawToDigi/python/RPCRawToDigi_cfi.py`, line 9 (`run3_RPC.toReplaceWith(muonRPCDigis, rpcDigiMerger)`); `plugins/RPCDigiMerger.cc`, lines 110-160 (the branch "its MC": barrel TwinMux, RE+-1/3 and RE+-2/3 OMTF, the other endcap rings CPPF) |
| `SiStripDigiToRaw` | `FedReadoutMode ZERO_SUPPRESSED` | `EventFilter/SiStripRawToDigi/python/SiStripDigiToRaw_cfi.py` |

### 4.3 The raw event and the round trip (`raw_13_FED.txt`, without the `## ` lines)

```
== rawData_13_FED: step5_RAW_13_FED.root, unpack_13_FED.root (FED numbers: /cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/cmssw/CMSSW_15_0_5/src/DataFormats/FEDRawData/interface/FEDNumbering.h)

-- 1. The raw event: 678 FEDs with data, 1775760 bytes = 1734.1 kB (1 kB = 1024 bytes)
subsystem            FEDs        bytes         kB   share   FED numbers
strip                 381       924440      902.8   52.1%   50-430
pixel                 108       269320      263.0   15.2%   1200-1338
HCAL                   44       258512      252.5   14.6%   700-1137
preshower              40       159288      155.6    9.0%   520-574
CSC                    36        79776       77.9    4.5%   831-869
ECAL                   54        54544       53.3    3.1%   601-654
Level-1 trigger         7        27472       26.8    1.5%   1354-1404
GEM                     2         1720        1.7    0.1%   1467-1468
DT                      3          496        0.5    0.0%   1369-1371
RPC                     3          192        0.2    0.0%   790-792
the smallest blocks: FED 790 (RPC) 48, FED 791 (RPC) 48, FED 832 (CSC) 48 bytes (a header and a trailer of 8 bytes each and little else)

-- 2. The ten largest FEDs
  FED 1135  HCAL               22504 bytes
  FED 1131  HCAL               22480 bytes
  FED 1120  HCAL               22384 bytes
  FED 1125  HCAL               22360 bytes
  FED 1121  HCAL               22336 bytes
  FED 1137  HCAL               22312 bytes
  FED 1130  HCAL               22216 bytes
  FED 1134  HCAL               22152 bytes
  FED 1124  HCAL               21368 bytes
  FED 1122  HCAL               18160 bytes

-- 4. The round trip: the digis that were packed against the digis that the unpackers of the release make from the bytes
      (identical = same channel and same content: samples, ADC, TDC, time)
  pixel digis                packed   66773  unpacked   66773  identical   66773  only packed      0  only unpacked      0  LOSSLESS
  strip digis                packed  373891  unpacked  373891  identical  373891  only packed      0  only unpacked      0  LOSSLESS
  ECAL barrel frames         packed     766  unpacked     766  identical     766  only packed      0  only unpacked      0  LOSSLESS
  ECAL endcap frames         packed     623  unpacked     623  identical     623  only packed      0  only unpacked      0  LOSSLESS
  preshower frames           packed   18287  unpacked   18287  identical   18287  only packed      0  only unpacked      0  LOSSLESS
  ECAL trigger primitives    packed    4032  unpacked    4032  identical    4032  only packed      0  only unpacked      0  LOSSLESS
  ECAL barrel SR flags       packed    2448  unpacked    2448  identical    2448  only packed      0  only unpacked      0  LOSSLESS
  HCAL HB+HE frames (QIE11)  packed    7075  unpacked    7075  identical    7075  only packed      0  only unpacked      0  LOSSLESS
  HCAL HF frames (QIE10)     packed    3456  unpacked    3456  identical    3456  only packed      0  only unpacked      0  LOSSLESS
  HCAL HO frames             packed      11  unpacked      11  identical      11  only packed      0  only unpacked      0  LOSSLESS

  the muon chambers, digi by digi (held = the digis of the front-ends, chapter 11; written = the digis the rule of the packer
  keeps; identical = same channel and same content):
  CSC strip: digis in 44 chambers; 8 chambers with a CLCT pre-trigger in bx -3..+1; 8 chambers in the raw event
  CSC strip       held  7216, written by the rule  1456 (chambers with a CLCT pre-trigger in bx -3..+1), unpacked  1920: identical  1456, missing    0, unpacked but not held  464
      464 of them with all samples zero: the other strips of the boards read out
      chambers held but not read (strip digis): ME-1/1/19: 384, ME-1/1/20: 288, ME-1/1/31: 256, ME-2/1/10: 256, ME+1/1/27: 208, ME+1/1/11: 192, ME+1/1/15: 192, ME+1/1/36: 192, ME+2/1/8: 192, ME-1/1/2: 192, ME-1/1/3: 192, ME-1/1/9: 192
      chambers read: ME+1/1/23, ME+1/1/3, ME+1/1/4, ME+1/1/5, ME-1/1/6, ME-1/1/7, ME-2/1/3, ME-2/1/4
  CSC wire: digis in 36 chambers; 9 chambers with an ALCT in bx -3..+3; 9 chambers in the raw event
  CSC wire        held   263, written by the rule    79 (chambers with an ALCT in bx -3..+3), unpacked    79: identical    79, missing    0, unpacked but not held    0
  CSC comparator: digis in 39 chambers; 9 chambers with a CLCT in bx -3..+3; 9 chambers in the raw event
      missing: ['604050597 62 0 10']
  CSC comparator  held   223, written by the rule    77 (chambers with a CLCT in bx -3..+3), unpacked    76: identical    76, missing    1, unpacked but not held    0
      time bins of the comparators written by the rule: 2..10, unpacked: 2..9 (the unpacker reads a comparator from three consecutive time bins and stops two bins before the end of the readout window: src/CSCComparatorData.cc)
  DT              held    24, written by the rule    24 (all digis; content: wire, TDC counts), unpacked    24: identical    24, missing    0, unpacked but not held    0
  RPC: muonRPCDigis is RPCDigiMerger: in the simulation it takes simMuonRPCDigis, not the bytes (windows: TwinMux bx -2..+2, OMTF -3..+4, CPPF -2..+2)
  RPC             held     7, written by the rule     4 (in the windows of the trigger links), unpacked     4: identical     4, missing    0, unpacked but not held    0
      held: bx +0, bx +1, bx -3, bx +4, bx -3, bx -2, bx +0
  GEM: held digis by bx: -12: 1, -11: 8, -10: 9, -9: 2, -8: 1, -7: 9, -6: 19, -4: 13, -3: 8, -2: 5, -1: 4, +0: 1, +1: 15, +2: 3, +3: 3; written: bx -3..+4, moved to bx 0 (one per strip)
  GEM             held   101, written by the rule    38 (bx -3..+4, at bx 0), unpacked    38: identical    38, missing    0, unpacked but not held    0

-- 5. The Level-1 record: the global trigger packed (simGtStage2Digis) and unpacked (gtStage2Digis)
  simGtStage2Digis   FinalOR=1, 54 algorithms fired (final), bits [296, 298, 301, 302, 303, 306, 307, 313, 314, 315, 316, 317]...
  gtStage2Digis      FinalOR=1, 54 algorithms fired (final), bits [296, 298, 301, 302, 303, 306, 307, 313, 314, 315, 316, 317]...

-- 3. Bytes per digi: the bytes of a subsystem divided by the digis (frames) it packed
  pixel         269320 bytes /   66773 pixel digis = 4.0 bytes each
  strip         924440 bytes /  373891 strip digis = 2.5 bytes each
  ECAL           54544 bytes /    1389 EB + EE frames (10 samples) = 39.3 bytes each
  preshower     159288 bytes /   18287 strips (3 samples) = 8.7 bytes each
  HCAL          258512 bytes /   10542 frames = 24.5 bytes each
  CSC            79776 bytes /    1612 strip + wire + comparator digis written = 49.5 bytes each
  GEM             1720 bytes /      38 digis written = 45.3 bytes each
```

How the chapter reads it.

- Section 1: 678 FEDs, 1 775 760 bytes = 1734.1 kB; the strips 52.1 %. Without the selective readout: 75 848 ECAL frames x
  39.3 bytes = 2.98 x 10^6 bytes (the bytes per frame of section 3).
- Section 4: lossless for the tracker, the calorimeters and the ECAL primitives and SR flags. The muons, digi by digi:
  CSC strips: 44 chambers hold strip digis, 8 have a CLCT pre-trigger in bx -3..+1, the same 8 are in the raw event;
  the 1456 strip digis of those chambers come back identical, with 464 strips with all samples zero (the other strips
  of the boards read out). CSC wires and comparators: the wires and comparators of ME1/1a (ring 4) come back under ME1/1
  (ring 1), the comparators with strip + 64; after the same folding of the held digis (`fold11` of the script) they are
  identical, except one comparator in time bin 10, which the unpacker does not decode (`CSCComparatorData.cc`: the loop
  `for (int tbin = 0; tbin < ntbins_ - 2; ++tbin)` reads a comparator from three consecutive time bins). DT: all 24
  identical. RPC: `muonRPCDigis` returns the 4 simulated digis inside the windows of the links (bx 0, +1, -2, 0); the 3
  outside (bx -3 in the barrel, +4 and -3 in endcap rings CPPF reads) are dropped. GEM: the 39 digis of bx -3..+4
  become 38 (two on one strip), at bx 0.
- The origin of the CSC strip digis (chapter 11, `ledger_11_DIGI.txt`): signal 0, in-time 41, early 1274, late 340,
  no link 5561.

### 4.4 The year (`out2024/compare_13_FED.txt`: the numbers that differ)

```
== yearCompare_13_FED: /afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/13_FED/out (2025) against /afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/13_FED/out2024 (2024)
                                                                       2025                   2024
srsettings tag                                       EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc EcalSRSettings_2023_EBZS6.5_EEZS6.0_DCC2_mc   <- differs
srsettings eb_thr_gev                                                0.3325                 0.2275   <- differs
accept fired                                                             54                     30   <- differs
ttflags EB low                                                         2437                   2441   <- differs
ttflags EB mid                                                           10                      6   <- differs
ttflags EE low                                                         1575                   1562   <- differs
ttflags EE mid                                                            6                     17   <- differs
ttflags EE high                                                           3                      5   <- differs
srfull EB towers                                                         18                     13   <- differs
srfull EB mid_itself                                                     10                      6   <- differs
srfull EB next_to_a_high_one                                              7                      6   <- differs
frames EB written                                                       766                   1489   <- differs
frames EB infull                                                        450                    325   <- differs
frames EB zs                                                            316                   1164   <- differs
zs EB threshold_quarter                                                  38                     26   <- differs
zs EB threshold_adc                                                    9.50                   6.50   <- differs
zs EB threshold_gev                                                  0.3325                 0.2275   <- differs
efir EB held                                                        -200.33                -176.74   <- differs
efir EB held_pos                                                    2622.24                2376.66   <- differs
efir EB held_neg                                                   -2822.57               -2553.40   <- differs
efir EB written                                                      166.58                 398.90   <- differs
efir EB written_pos                                                  181.41                 408.42   <- differs
efir EB written_neg                                                  -14.83                  -9.53   <- differs
efir EB dropped                                                     -366.91                -575.64   <- differs
efir EB dropped_pos                                                 2440.82                1968.23   <- differs
efir EB dropped_neg                                                -2807.74               -2543.87   <- differs
signal EB written                                                       123                    218   <- differs
signal EB written_deposit                                            20.583                 27.140   <- differs
signal EB nosignal_written                                              643                   1271   <- differs
srfull EE supercrystals                                                  18                     30   <- differs
frames EE written                                                       623                   1005   <- differs
frames EE infull                                                        401                    652   <- differs
frames EE zs                                                            222                    353   <- differs
zs EE below_written                                                       1                      2   <- differs
efir EE held                                                         -23.68                   6.13   <- differs
efir EE held_pos                                                     889.02                1026.63   <- differs
efir EE held_neg                                                    -912.70               -1020.49   <- differs
efir EE written                                                      165.67                 276.34   <- differs
efir EE written_pos                                                  184.71                 319.87   <- differs
efir EE written_neg                                                  -19.03                 -43.53   <- differs
efir EE dropped                                                     -189.36                -270.21   <- differs
efir EE dropped_pos                                                  704.31                 706.75   <- differs
efir EE dropped_neg                                                 -893.67                -976.96   <- differs
signal EE written                                                       445                    769   <- differs
signal EE written_deposit                                           102.446                132.426   <- differs
signal EE nosignal_written                                              178                    236   <- differs
frames ES held                                                        83554                  83547   <- differs
frames ES written                                                     18287                  18188   <- differs
signal ES written                                                       871                    865   <- differs
signal ES written_deposit_mev                                       228.851                227.908   <- differs
frames HB written                                                      2518                   2419   <- differs
frames HE written                                                      4557                   4082   <- differs
frames HO written                                                        11                     12   <- differs
digis pixel held                                                      66773                  69592   <- differs
digis pixel written                                                   66773                  69592   <- differs
digis strip held                                                     373891                 376971   <- differs
digis strip written                                                  373891                 376971   <- differs
all held                                                             629133                 635025   <- differs
all written                                                          472483                 478815   <- differs
raw strip bytes                                                      924440                 929096   <- differs
raw pixel bytes                                                      269320                 280432   <- differs
raw HCAL bytes                                                       258512                 246016   <- differs
raw preshower bytes                                                  159288                 158536   <- differs
raw ECAL bytes                                                        54544                  86144   <- differs
raw all bytes                                                       1775760                1809880   <- differs
roundtrip pixel_digis packed                                          66773                  69592   <- differs
roundtrip pixel_digis unpacked                                        66773                  69592   <- differs
roundtrip pixel_digis identical                                       66773                  69592   <- differs
roundtrip strip_digis packed                                         373891                 376971   <- differs
roundtrip strip_digis unpacked                                       373891                 376971   <- differs
roundtrip strip_digis identical                                      373891                 376971   <- differs
roundtrip ECAL_barrel_frames packed                                     766                   1489   <- differs
roundtrip ECAL_barrel_frames unpacked                                   766                   1489   <- differs
roundtrip ECAL_barrel_frames identical                                  766                   1489   <- differs
roundtrip ECAL_endcap_frames packed                                     623                   1005   <- differs
roundtrip ECAL_endcap_frames unpacked                                   623                   1005   <- differs
roundtrip ECAL_endcap_frames identical                                  623                   1005   <- differs
roundtrip preshower_frames packed                                     18287                  18188   <- differs
roundtrip preshower_frames unpacked                                   18287                  18188   <- differs
roundtrip preshower_frames identical                                  18287                  18188   <- differs
roundtrip HCAL_HB+HE_frames_(QIE11) packed                             7075                   6501   <- differs
roundtrip HCAL_HB+HE_frames_(QIE11) unpacked                           7075                   6501   <- differs
roundtrip HCAL_HB+HE_frames_(QIE11) identical                          7075                   6501   <- differs
roundtrip HCAL_HO_frames packed                                          11                     12   <- differs
roundtrip HCAL_HO_frames unpacked                                        11                     12   <- differs
roundtrip HCAL_HO_frames identical                                       11                     12   <- differs
gt simGtStage2Digis fired                                                54                     30   <- differs
gt gtStage2Digis fired                                                   54                     30   <- differs
88 of 191 numbers differ
```

Numbers quoted in 13.3.8 from the 2024 run: `out2024/readout_13_FED.txt` (EB towers read in full 13: high (6,41) 4.0
GeV, mid 6, neighbours 6; EE 30 supercrystals; signal written EB 218 crystals 27.14 GeV, EE 769 crystals 132.43 GeV,
EE crystals above 1 GeV written 28 of 34, not written 6 with 12.55 GeV), `out2024/raw_13_FED.txt` (1 809 880 bytes =
1767.5 kB; ECAL 86 144 = 84.1 kB, pixels 280 432 = 273.9 kB, HCAL 246 016 = 240.3 kB). The HCAL levels of 2024 (19.0,
6.9) and the dark current of the 2025 SiPMs: companion of chapter 11 and the earlier companion of chapter 12 (git
history, section "The 2024 and the 2025 settings"). The muon numbers are the same in both years.

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

| statement | file, line / command |
|---|---|
| no pixel and strip packers in Phase-2 | `Configuration/StandardSequences/python/DigiToRaw_cff.py`: 38-41 (`phase2_tracker.toReplaceWith(DigiToRawTask, DigiToRawTask.copyAndExclude([siPixelRawData,SiStripDigiToRaw])) # FIXME`); no HGCAL or MTD packer in the task, line 22 |
| no RPC packer in Phase-2 | same file, 55-56 (`phase2_muon`) |
| `phase2_ecal_devel` removes `L1TDigiToRawTask`, `ecalPacker`, `esDigiToRaw`, `cscpacker` | same file, 61-62; not in the era: `Phase2C17I13M9` includes `phase2_tracker` and `phase2_muon`, not `phase2_ecal_devel` (checked by walking the modifier chain of the era in python) |
| the Run-3 readout in the Phase-2 DIGI | `SimCalorimetry/Configuration/python/ecalDigiSequence_cff.py`: 12, 21-27; `SimCalorimetry/EcalSelectiveReadoutProducers/python/ecalDigis_cfi.py`: 78 (`premix_stage1`: `UseFullReadout = True`); `SimCalorimetry/HcalZeroSuppressionProducers/python/hcalDigisRealistic_cfi.py`: 54 (`markAndPass`) |
| the Phase-2 payloads | `conddb list 150X_mcRun4_realistic_v1` (the global tag of `auto:phase2_realistic_T33`): `EcalSRSettingsRcd` `EcalSRSettings_TL1000_upgrade_8deg_mc` (one IOV, inserted 2019-04-29; `conddb dump`: the same weights, `srpLowInterestChannelZS` 0.245 / 0.42 GeV, `ebDccAdcToGeV` 0.035, `eeDccAdcToGeV` 0.06, `deltaEta = deltaPhi = 1`); `HcalZSThresholdsRcd` `HcalZSThresholds_v3.0_mc` (inserted 2015-07-23); `ESThresholdsRcd` `ESThresholds_LG_V03_mc` |
| the CSC packer has no Phase-2 modifier | `EventFilter/CSCRawToDigi/python/cscPacker_cfi.py`: modifiers `run2_common` (line 12) and `run3_GEM` (line 17) only |
