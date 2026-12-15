# [E-] Chapter 13, FED: technical companion

The technical companion of `doc/chapter/chapter_13_FED.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6). `conddb` needs the
same environment.

What is new here and explained here: the readout after the Level-1 accept (`python/digiReadout_cff.py`, function
`readout`), the `DIGI2RAW` step and its packers, the event builder `rawDataCollector`, the `RAW2DIGI` step and its
unpackers, and the scripts `13_FED/readout_13_FED.py`, `13_FED/rawData_13_FED.py`, `13_FED/ledger_13_FED.py` and
`13_FED/yearCompare_13_FED.py`. Explained elsewhere and only pointed to: `--era`, `--conditions`, `--geometry` in
`chapter_08_PU.md`; the `DigiAnalyzer` (`plugins/DigiAnalyzer.cc`) and `common/digiThresholds.py` in
`chapter_11_DIGI.md`; the trigger primitives, the Level-1 emulator and its products in `chapter_12_L1T.md`.

One sample, the mixed event (Rule D4). History of the outputs: until 5 December 2026 the readout was the last step of
the L1 job of chapter 12 (function `triggerAndReadout`) and the packing the first part of the HLT job; since then the
readout and `DIGI2RAW` are this chapter and the HLT is chapter 14 (the comment at the head of
`python/digiReadout_cff.py`). The modules, the parameters and the outputs are the same; the outputs of the earlier layout
are in `test/tmp/out_before_split/` (its `13_HLT/out/ledger_13_HLT.txt`: 678 FEDs, 1734.1 kB, EE 623 frames, as here).

## Overview

```mermaid
flowchart LR
  in["12_L1T/out/step4_L1_12_L1T.root<br/>digis held by the front-ends,<br/>trigger primitives, Level-1 decision"] --> drv
  drv["cmsDriver.py step5 -s DIGI2RAW<br/>+ readout() of python/digiReadout_cff.py"] --> cfg["13_FED/step5_RAW_13_FED_cfg.py"]
  cfg --> run["cmsRun: readout_step (l1tAccept, simEcalDigis,<br/>simEcalPreshowerDigis, simHcalDigis)<br/>then digi2raw_step (packers, rawDataCollector)"]
  run --> out["out/step5_RAW_13_FED.root<br/>the raw event + the digis held and written"]
  out --> un["cmsDriver.py unpack -s RAW2DIGI<br/>13_FED/unpack_13_FED_cfg.py"] --> uout["out/unpack_13_FED.root"]
  out --> ana["DigiAnalyzer calo=readout"] --> pdf["digiAnalyzer_13_FED .pdf .png .log"]
  out --> ro["13_FED/readout_13_FED.py"] --> rot["readout_13_FED.txt"]
  out --> rd["13_FED/rawData_13_FED.py"]
  uout --> rd --> rdt["raw_13_FED.txt"]
  cfg --> thr["common/digiThresholds.py"] --> thrt["thresholds_13_FED.txt"]
  rot --> led["13_FED/ledger_13_FED.py"]
  rdt --> led --> ledt["ledger_13_FED.txt"]
  out --> next["chapter 14_HLT"]
```

Two `cmsDriver.py` commands write the configurations of the readout and of the unpacking, two `cmsRun` jobs run them
on the one event, and the analysis reads the two files: the `DigiAnalyzer` draws the event as it is read out, two FWLite
scripts count what the readout kept (`readout_13_FED.py`) and what the raw event holds and gives back
(`rawData_13_FED.py`), and the ledger collects their `## ` lines. The raw event is the input of chapter 14.

### How to run

    ./13_FED/run_13_FED.sh          # the chapter: the DIGI2RAW and RAW2DIGI jobs, then the analysis
    ./13_FED/run_13_FED_2024.sh     # the year comparison (Rule D5): the same on the 2024 settings, into 13_FED/out2024/

`run_13_FED.sh` takes `YEAR=2025` (and from it `CONDITIONS`, `ERA`), `GEOMETRY`, `EVENT=1:1:1`, `PU=60` and
`BUNCHES=-12,3` (labels of the pages) from `common/jitjet_common.sh`; its own variable is `REUSE=1` (keep existing ROOT
files); the common ones are `RUN=0` (only write the configurations), `ANALYZE=0` (skip the analysis) and `PNG=0` (no
PNG pages; the default is 1 for chapters 09-14). `run_13_FED_2024.sh` runs the same two jobs with
`--conditions auto:phase1_2024_realistic --era Run3_2024` on `12_L1T/out2024/step4_L1_12_L1T.root` (made by
`12_L1T/run_12_L1T_2024.sh`), configurations `step5_RAW_2024_13_FED_cfg.py` and `unpack_2024_13_FED_cfg.py`, the same
analysis into `13_FED/out2024/`, and `yearCompare_13_FED.py out out2024 > out2024/compare_13_FED.txt`.

### The cmsDriver.py commands

Copied from the headers of the generated configurations (`$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
cmsDriver.py step5 --filein file:$J/test/12_L1T/out/step4_L1_12_L1T.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s DIGI2RAW \
  --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG --fileout file:step5_RAW_13_FED.root \
  --customise_commands "from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/13_FED/step5_RAW_13_FED_cfg.py --no_exec

cmsDriver.py unpack --filein file:step5_RAW_13_FED.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s RAW2DIGI \
  --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG --fileout file:unpack_13_FED.root \
  --customise_commands "process.FEVTDEBUGoutput.outputCommands = cms.untracked.vstring('drop *', 'keep *_*_*_RAW2DIGI')\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/13_FED/unpack_13_FED_cfg.py --no_exec
```

The arguments new in this chapter (the others: `chapter_08_PU.md`, `chapter_11_DIGI.md`):

| argument | meaning |
|---|---|
| `-s DIGI2RAW` | the path `digi2raw_step = cms.Path(process.DigiToRaw)` of `Configuration/StandardSequences/python/DigiToRaw_cff.py`: the packers of every subdetector and of the Level-1 trigger, then `rawDataCollector` (Step 5) |
| `--filein` (step5) | the L1 file of chapter 12: the digis as the front-ends hold them (`simEcalUnsuppressedDigis`, `simHcalUnsuppressedDigis`, the tracker and muon digis), the trigger primitives (`simEcalTriggerPrimitiveDigis`, `simHcalTriggerPrimitiveDigis`, `simCscTriggerPrimitiveDigis`, ...) and the Level-1 products (`simGtStage2Digis`: the accept) |
| `--datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUG` | everything is kept: the digis held and written next to the raw event |
| `--customise_commands` (step5) | `readout(process)` (below) and the event |
| `--conditions auto:phase1_2025_realistic` | `150X_mcRun3_2025_realistic_v1`; the readout reads `EcalSRSettingsRcd` (`EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc`; the label `fullReadout`, `EcalSRSettings_fullReadout_v01_mc`, is for the premixing), `ESThresholdsRcd` (`ESThresholds_LG_V03_mc`), `HcalZSThresholdsRcd` (`HcalZSThresholds_2025_MOY_mc`); the packers read the electronics maps (`SiStripFedCablingRcd`, `SiPixelFedCablingMapRcd`, `EcalMappingElectronicsRcd`, `HcalElectronicsMapRcd`, `CSCChamberMapRcd`, `DTReadOutMappingRcd`, `RPCEMapRcd`, `GEMChMapRcd`) |
| `--era Run3_2025` | the packers of Run 3: `run3_GEM` adds `gemPacker` (lines 50-52) and sets format 2020 of `cscpacker`; `run3_common` removes the CASTOR packer (line 32) |
| `-s RAW2DIGI` | the unpackers of the offline reconstruction (`Configuration/StandardSequences/python/RawToDigi_cff.py`; the HLT of chapter 14 runs its own on the same bytes); `drop *, keep *_*_*_RAW2DIGI` keeps only what they make |

### The cmsRun jobs

    cd 13_FED/out
    cmsRun ../step5_RAW_13_FED_cfg.py > step5_RAW_13_FED.log 2>&1
    cmsRun ../unpack_13_FED_cfg.py    > unpack_13_FED.log 2>&1

What `readout(process)` of `python/digiReadout_cff.py` does to the `DIGI2RAW` configuration:

1. loads `SimCalorimetry/EcalSelectiveReadoutProducers/python/ecalDigis_cfi.py` (`simEcalDigis`),
   `SimCalorimetry/EcalZeroSuppressionProducers/python/ecalPreshowerDigis_cfi.py` (`simEcalPreshowerDigis`) and
   `SimCalorimetry/HcalZeroSuppressionProducers/python/hcalDigisRealistic_cfi.py` (`simHcalDigis`), the three modules the
   production `DIGI` step runs, unchanged;
2. defines `l1tAccept = cms.EDFilter('TriggerResultsFilter', triggerConditions = ['L1_*'], hltResults = '',
   l1tResults = 'simGtStage2Digis', l1tIgnoreMaskAndPrescale = False, throw = True)` and the path
   `readout_step = cms.Path(l1tAccept + simEcalDigis + simEcalPreshowerDigis + simHcalDigis)`, put in the schedule
   before `digi2raw_step` (schedule: `readout_step, digi2raw_step, endjob_step, FEVTDEBUGoutput_step`);
3. remakes at the head of `digi2raw_step` the three Level-1 products the packers read and the L1 file does not keep:
   `l1tZDCEtSums` (`L1TZDCProducer`), `simTwinMuxDigis` (`L1TTwinMuxProducer`, with `twinmuxParamsSource` and
   `fakeTwinMuxParams`) and `simGtExtFakeStage2Digis` (`L1TExtCondProducer`), configured as in the L1 job:
   `digi2raw_step = cms.Path(l1tZDCEtSums + simTwinMuxDigis + simGtExtFakeStage2Digis + DigiToRaw)`;
4. removes `ctppsPixelRawData` (no PPS digis in this chain);
5. sets `SelectEvents = ['readout_step']` on the output module: only an accepted event is written;
6. keeps `simEcalUnsuppressedDigis`, the frames held, for the analysis.

The `RAW2DIGI` configuration is the plain `cmsDriver` one: `raw2digi_step = cms.Path(process.RawToDigi)`.

### The analysis of the chapter: the display and the ledger (B4)

```bash
cd 13_FED/out
cmsRun ../../common/digiAnalyzer_cfg.py inputFiles=file:step5_RAW_13_FED.root outputFile=digiAnalyzer_13_FED.root \
  maxEvents=1 eventsToProcess=1:1:1 globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended \
  pdfFile=digiAnalyzer_13_FED.pdf pngPrefix=digiAnalyzer_13_FED savePNG=1 calo=readout \
  sampleLabel="chapter 13: the event as it is read out|bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3|after the accept: selective readout, zero suppression"
python3 ../readout_13_FED.py . ../step5_RAW_13_FED_cfg.py > readout_13_FED.txt
python3 ../rawData_13_FED.py . ../step5_RAW_13_FED_cfg.py > raw_13_FED.txt
python3 ../../common/digiThresholds.py ../step5_RAW_13_FED_cfg.py > thresholds_13_FED.txt
python3 ../ledger_13_FED.py . > ledger_13_FED.txt
```

- `DigiAnalyzer` (chapter 11) with `calo=readout`: the calorimeter frames are read from `simEcalDigis`,
  `simEcalPreshowerDigis` and `simHcalDigis`, the frames the readout writes, and drawn with any amplitude (the cuts of
  chapter 11 are off); the tracker and muon digis as in chapter 11. Page 1, `digiAnalyzer_13_FED_etaphi_run1_event1.png`,
  is figure 13.5 (`fig:13_display`); page 2 (r-z) is not used.
- `readout_13_FED.py` (FWLite): the accept (`simGtStage2Digis`, the `TriggerResults` of `DIGI2RAW`); the ECAL selective
  readout: the trigger-tower flags, the SR flags, the units read in full and why, the frames held and written, the
  filter of the DCC replayed on every frame held with the weights and thresholds of the payload (read with `conddb
  list` and `conddb dump` from the global tag of the configuration), the energy the filter sees, the in-time deposits
  of the signal (its `PCaloHit`s with `0 <= time < 100` ns) written or not; the preshower and HCAL frames; the digis that
  reach the packers unchanged.
- `rawData_13_FED.py` (FWLite): the raw event by subsystem (FED numbers parsed from `FEDNumbering.h`), the largest and
  smallest FEDs, the bytes per digi, the round trip collection by collection, the muon chambers digi by digi against the
  rule of each packer (read from the configuration), the Level-1 record packed and unpacked. `MuonDigiCollection` cannot
  be iterated from PyROOT: templated helpers are declared through `ROOT.gInterpreter.Declare`.
- `ledger_13_FED.py`: the ledger from the `## ` lines of the two text files.

## Step 1: the accept and the tracker

```mermaid
flowchart LR
  gt["simGtStage2Digis<br/>(chapter 12)"] --> acc["l1tAccept<br/>TriggerResultsFilter<br/>HLTrigger/HLTfilters"]
  acc -->|"FinalOR = 1"| ro["readout_step continues<br/>(Steps 2, 3)"]
  pix["simSiPixelDigis<br/>(chapter 11)"] --> pp["siPixelRawData<br/>SiPixelDigiToRaw<br/>EventFilter/SiPixelRawToDigi"]
  str["simSiStripDigis:ZeroSuppressed<br/>(FED algorithm 4 run by the digitiser)"] --> sp["SiStripDigiToRaw<br/>SiStripDigiToRawModule<br/>EventFilter/SiStripRawToDigi"]
  pp --> col["rawDataCollector (Step 5)"]
  sp --> col
```

### The commands

Nothing new on the command line. Release lines: `HLTrigger/HLTfilters/plugins/TriggerResultsFilter.cc` (the filter);
`EventFilter/SiStripRawToDigi/python/SiStripDigiToRaw_cfi.py` (5 `InputDigis = simSiStripDigis:ZeroSuppressed`, 6
`FedReadoutMode = 'ZERO_SUPPRESSED'`); `RecoLocalTracker/SiStripZeroSuppression/src/SiStripFedZeroSuppression.cc`
(49-64 the case `FedAlgorithm = 4`, 108-109 `highThresh = getHth() * noise + 0.5`, `lowThresh = getLth() * noise + 0.5`);
`RecoLocalTracker/SiStripZeroSuppression/interface/SiStripFedZeroSuppression.h` (46-50 `truncate`: an ADC above 253
becomes 254, 1023 becomes 255); `SimTracker/SiStripDigitizer/plugins/SiStripDigitizerAlgorithm.cc` (490: the digitiser
calls `suppress`); `DataFormats/FEDRawData/interface/FEDNumbering.h` (29-30 `MINSiStripFEDID = 50`, `MAXSiStripFEDID =
489`).

### Our analysis code

The accept is section 1 of `readout_13_FED.txt`, the tracker digis section 5. The strip cabling of the yellow block:

```bash
python3 - SiStripFedCabling_Ideal_31X_v2:1 SiStripFedCabling_v1_prompt:390057 <<'EOF'
import sys, re, subprocess
for arg in sys.argv[1:]:
    tag, since = arg.split(':')
    iovs = subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout
    row = [l.split() for l in iovs.splitlines() if l.split()[:1] == [since]][-1]
    h = [w for w in row if re.fullmatch(r'[0-9a-f]{40}', w)][0]
    xml = subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
    block = re.search(r'<feds->(.*?)</feds->', xml, re.S).group(1)
    feds = [int(x) for x in re.findall(r'<item>(\d+)</item>', block)]
    print('%-32s IOV since %-7s inserted %s %s payload %s: %d FEDs, numbers %d-%d' % (tag, since, row[1], row[2], h[:8], len(feds), min(feds), max(feds)))
EOF
```

prints

```
SiStripFedCabling_Ideal_31X_v2   IOV since 1       inserted 2009-06-09 10:05:55 payload 0a45d44f: 381 FEDs, numbers 50-430
SiStripFedCabling_v1_prompt      IOV since 390057  inserted 2025-03-27 16:17:49 payload 0cd6971f: 436 FEDs, numbers 50-489
```

## Step 2: the ECAL selective readout

```mermaid
flowchart LR
  tp["simEcalTriggerPrimitiveDigis<br/>(chapter 12): ttFlag per tower"] --> sr
  held["simEcalUnsuppressedDigis<br/>61 200 EB + 14 648 EE frames"] --> sr
  sr["simEcalDigis<br/>EcalSelectiveReadoutProducer<br/>SimCalorimetry/EcalSelectiveReadoutProducers<br/>(SRP + DCC filter)"] --> w["ebDigis 766, eeDigis 623<br/>ebSrFlags, eeSrFlags"]
  db["EcalSRSettingsRcd<br/>EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc"] --> sr
  w --> pk["ecalPacker<br/>EcalDigiToRaw<br/>EventFilter/EcalDigiToRaw"] --> col["rawDataCollector"]
```

### The commands

Nothing new on the command line. Release lines:
`SimCalorimetry/EcalSelectiveReadoutProducers/python/ecalDigis_cfi.py` (26 `configFromCondDB = True`, 29
`UseFullReadout = False`, 76-78 `premix_stage1`: full readout); `SimCalorimetry/EcalSelectiveReadoutAlgos/src/EcalSelectiveReadoutSuppressor.cc`
(58 `firstFIRSample = ecalDccZs1stSample`, 83-87 `thrUnit = adcToGeV / 4`, one per subdetector, 189-202
`internalThreshold` = `lround(threshold / thrUnit)`, 209-251 `accept`: the loop over the samples `firstFIRSample - 1 ..
firstFIRSample + 4` (0-based), 245 the 8-bit shift, 251 `acc >= thr || gain12saturated`, 427 `lround(weights[i] *
(1 << 10))`); `SimCalorimetry/Configuration/python/ecalDigiSequence_cff.py` (12 the task, 20-27 `phase2_common`, 29-31
`phase2_ecal_devel`); `EventFilter/EcalDigiToRaw/src/TowerBlockFormatter.cc` (109-117: `2 + 2 * nsamples` bytes per
crystal rounded up to words of 8 bytes, 24 bytes for 10 samples).

### Our analysis code

The selective readout is section 2 of `readout_13_FED.txt`. The two crystals of the worked example and of figure 13.3
(`fig:13_fir`):

```bash
python3 - 13_FED/out/step5_RAW_13_FED.root <<'EOF'
import sys, ROOT
from DataFormats.FWLite import Events, Handle
fir = [-383, -383, -372, 279, 479, 380]                   # lround(1024 x the weights of the payload), samples 2-7
def get(ev, typ, label):
    h = Handle(typ); ev.getByLabel(label, h); return h.product()
for ev in Events('file:' + sys.argv[1]):
    held = get(ev, 'EBDigiCollection', ('simEcalUnsuppressedDigis', ''))
    written = get(ev, 'EBDigiCollection', ('simEcalDigis', 'ebDigis'))
    srf = get(ev, 'edm::SortedCollection<EBSrFlag,edm::StrictWeakOrdering<EBSrFlag> >', ('simEcalDigis', 'ebSrFlags'))
    wr = set(int(written[i].id()) for i in range(written.size()))
    for i in range(held.size()):
        df = ROOT.EBDataFrame(held[i]); d = ROOT.EBDetId(df.id())
        if (d.ieta(), d.iphi()) not in ((-82, 239), (-74, 240)): continue
        s = [df.sample(j).adc() for j in range(10)]
        acc = sum(s[1 + k] * w for k, w in enumerate(fir))
        q = ((acc + (1 << 30)) >> 8) - (1 << 22)
        tt = d.tower()
        flag = [f.value() for f in srf if f.id() == tt]
        print('EB crystal (%d,%d): samples %s gains %s' % (d.ieta(), d.iphi(), s, [df.sample(j).gainId() for j in range(10)]))
        print('  filter: sum of products %d, >> 8 -> %d quarters = %.2f counts (threshold 38 quarters); tower %s, SR flag %s, written %s'
              % (acc, q, q / 4., (tt.ieta(), tt.iphi()), flag, int(df.id()) in wr))
EOF
```

prints

```
EB crystal (-82,239): samples [197, 198, 199, 209, 252, 269, 263, 249, 234, 221] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  filter: sum of products 69300, >> 8 -> 270 quarters = 67.50 counts (threshold 38 quarters); tower (-17, 46), SR flag [3], written True
EB crystal (-74,240): samples [211, 208, 206, 204, 214, 208, 210, 208, 204, 202] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  filter: sum of products 4688, >> 8 -> 18 quarters = 4.50 counts (threshold 38 quarters); tower (-15, 46), SR flag [1], written False
```

(gain id 1 is gain 12.) The deposits of the signal in these two crystals, 3.719 and 0.669 GeV, come from its
`PCaloHit`s with `0 <= time < 100` ns (`g4SimHits:EcalHitsEB`); the five largest barrel deposits not written:

```bash
python3 - 13_FED/out/step5_RAW_13_FED.root <<'EOF'
import sys, ROOT, collections
from DataFormats.FWLite import Events, Handle
def get(ev, typ, label):
    h = Handle(typ); ev.getByLabel(label, h); return h.product()
for ev in Events('file:' + sys.argv[1]):
    written = get(ev, 'EBDigiCollection', ('simEcalDigis', 'ebDigis'))
    wr = set(int(written[i].id()) for i in range(written.size()))
    dep = collections.Counter()
    for h in get(ev, 'std::vector<PCaloHit>', ('g4SimHits', 'EcalHitsEB')):
        if 0 <= h.time() < 100: dep[h.id()] += h.energy()
    for r in ((-82, 239), (-74, 240)):
        print('deposit of (%d,%d): %.3f GeV' % (r + (dep[ROOT.EBDetId(r[0], r[1]).rawId()],)))
    for e, r in sorted(((e, r) for r, e in dep.items() if r not in wr), reverse=True)[:5]:
        print('not written: (%d,%d) %.3f GeV' % (ROOT.EBDetId(r).ieta(), ROOT.EBDetId(r).iphi(), e))
EOF
```

prints

```
deposit of (-82,239): 3.719 GeV
deposit of (-74,240): 0.669 GeV
not written: (-74,240) 0.669 GeV
not written: (-44,312) 0.607 GeV
not written: (-71,206) 0.578 GeV
not written: (-16,343) 0.575 GeV
not written: (58,146) 0.568 GeV
```

The selective-readout settings of the 2025, 2024 and Phase-2 global tags (the yellow and red blocks):

```bash
python3 - 150X_mcRun3_2025_realistic_v1 150X_mcRun3_2024_realistic_v2 150X_mcRun4_realistic_v1 <<'EOF'
import sys, re, subprocess
def run(*a): return subprocess.run(['conddb'] + list(a), capture_output=True, text=True).stdout
for gt in sys.argv[1:]:
    tag = [l.split()[-1] for l in run('list', gt).splitlines() if l.split()[:2] == ['EcalSRSettingsRcd', '-']][0]
    iov = [l.split() for l in run('list', tag).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)][-1]
    xml = run('dump', iov[3])
    f = lambda k: [float(x) for x in re.findall(r'<item>([-0-9.e+]+)</item>', re.search(r'<%s-[^>]*>(.*?)</%s->' % (k, k), xml, re.S).group(1))]
    s = lambda k: float(re.search(r'<%s->([-0-9.e+]+)</%s->' % (k, k), xml).group(1))
    w, thr, eb, ee = f('dccNormalizedWeights'), f('srpLowInterestChannelZS'), s('ebDccAdcToGeV'), s('eeDccAdcToGeV')
    print('%s -> %s (inserted %s)' % (gt, tag, iov[1]))
    print('   weights %s (x1024: %s), first sample %d; ADC->GeV EB %.4f EE %.4f; deltaEta %d deltaPhi %d; actions %s; symetricZS %d'
          % (' '.join('%.4f' % x for x in w), ' '.join(str(round(x * 1024)) for x in w), f('ecalDccZs1stSample')[0], eb, ee,
             f('deltaEta')[0], f('deltaPhi')[0], ' '.join(str(int(x)) for x in f('actions')), f('symetricZS')[0]))
    print('   low-interest threshold EB %.4f GeV = %.2f counts = %d quarters; EE %.4f GeV = %.2f counts = %d quarters'
          % (thr[0], thr[0] / eb, round(thr[0] / eb * 4), thr[1], thr[1] / ee, round(thr[1] / ee * 4)))
EOF
```

prints

```
150X_mcRun3_2025_realistic_v1 -> EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc (inserted 2024-11-05)
   weights -0.3740 -0.3740 -0.3629 0.2721 0.4681 0.3707 (x1024: -383 -383 -372 279 479 380), first sample 2; ADC->GeV EB 0.0350 EE 0.0600; deltaEta 1 deltaPhi 1; actions 1 3 3 3 5 7 7 7; symetricZS 0
   low-interest threshold EB 0.3325 GeV = 9.50 counts = 38 quarters; EE 0.3600 GeV = 6.00 counts = 24 quarters
150X_mcRun3_2024_realistic_v2 -> EcalSRSettings_2023_EBZS6.5_EEZS6.0_DCC2_mc (inserted 2022-12-21)
   weights -0.3740 -0.3740 -0.3629 0.2721 0.4681 0.3707 (x1024: -383 -383 -372 279 479 380), first sample 2; ADC->GeV EB 0.0350 EE 0.0600; deltaEta 1 deltaPhi 1; actions 1 3 3 3 5 7 7 7; symetricZS 0
   low-interest threshold EB 0.2275 GeV = 6.50 counts = 26 quarters; EE 0.3600 GeV = 6.00 counts = 24 quarters
150X_mcRun4_realistic_v1 -> EcalSRSettings_TL1000_upgrade_8deg_mc (inserted 2019-04-29)
   weights -0.3740 -0.3740 -0.3629 0.2721 0.4681 0.3707 (x1024: -383 -383 -372 279 479 380), first sample 2; ADC->GeV EB 0.0350 EE 0.0600; deltaEta 1 deltaPhi 1; actions 1 3 3 3 5 7 7 7; symetricZS 0
   low-interest threshold EB 0.2450 GeV = 7.00 counts = 28 quarters; EE 0.4200 GeV = 7.00 counts = 28 quarters
```

The `actions` map the interest classes (low, single, neighbour, centre, then the same four ``forced'') to the SR flag
values: 1 zero suppression, 3 full readout, 5 and 7 their forced versions (`EcalSelectiveReadoutSuppressor.cc`,
`setSettings`, lines 57-95). `150X_mcRun4_realistic_v1` is `autoCond['phase2_realistic_T33']`, the global tag of the
default Phase-2 version `Run4D110` (`Configuration/Geometry/python/defaultPhase2ConditionsEra_cff.py`). The flag
thresholds: `conddb list 150X_mcRun3_2025_realistic_v1 | grep PhysicsConst` gives
`EcalTPGPhysicsConst_2025_mc_EB_4.0_2.0_EE_4.0_2.0`, the 2024 tag `EcalTPGPhysicsConst_2018_mc_EB_4.0_2.0_EE_4.0_2.0`
(mid interest from 2 GeV, high from 4 GeV: the EB_4.0_2.0 of the tag name; `chapter_12_L1T.md` explains the flags).

## Step 3: the preshower and the HCAL

```mermaid
flowchart LR
  esh["simEcalUnsuppressedDigis (ES)<br/>83 554 frames"] --> esz["simEcalPreshowerDigis<br/>ESZeroSuppressionProducer<br/>SimCalorimetry/EcalZeroSuppressionProducers"]
  esdb["ESThresholdsRcd ts2 = 6<br/>ESPedestalsRcd"] --> esz
  esz --> esw["18 287 frames"] --> esp["esDigiToRaw<br/>ESDigiToRaw<br/>EventFilter/ESDigiToRaw"]
  hh["simHcalUnsuppressedDigis<br/>HBHE 15 840, HF 3456, HO 2160"] --> hz["simHcalDigis<br/>HcalRealisticZS<br/>SimCalorimetry/HcalZeroSuppressionProducers"]
  hdb["HcalZSThresholdsRcd<br/>HcalZSThresholds_2025_MOY_mc"] --> hz
  hz --> hw["HBHE 7075, HF 3456, HO 11"] --> hu["hcalRawDatauHTR<br/>HcalDigiToRawuHTR (HB, HE, HF)"] & hv["hcalRawDataVME<br/>HcalDigiToRaw (HO)<br/>EventFilter/HcalRawToDigi"]
```

### The commands

Nothing new on the command line. Release lines:
`SimCalorimetry/EcalZeroSuppressionProducers/src/ESZeroSuppressionProducer.cc` (40: `sample(1).adc() > ts2Threshold +
pedestal mean`); `SimCalorimetry/HcalZeroSuppressionProducers/python/hcalDigisRealistic_cfi.py` (14-17 the levels of the
python, 20-23 the regions, 24 `useConfigZSvalues = 0`, 28-31 `run2_HF_2017` HF region [1,2], 43-48 `run3_common`:
`use1ts = True`, HB and HE region [5,6] "SOI in 10TS", 51-60 `premix_stage1`: `markAndPass`);
`SimCalorimetry/HcalZeroSuppressionProducers/plugins/HcalRealisticZS.cc` (95 `if useConfigZSvalues` builds the
algorithm with the levels, 108 otherwise without); `SimCalorimetry/HcalZeroSuppressionProducers/src/HcalZSAlgoRealistic.cc`
(39-43 thresholds -1 and `usingDBvalues = true`, 49, 68, 83 a negative threshold is replaced by
`getHcalZSThreshold(id)`, 86-91 QIE11: the code of one slice with `use1ts`, `sum >= threshold`; the QIE10 and HO
versions sum two slices); `EventFilter/HcalRawToDigi/python/HcalDigiToRaw_cfi.py` (4-10 `hcalRawDataVME`, 20-26
`run2_HCAL_2017` blanks its HBHE, HF and TRIG inputs and adds `hcalRawDatauHTR`, which has no HO input,
`plugins/HcalDigiToRawuHTR.cc`, lines 297-301).

### Our analysis code

The preshower and HCAL frames are sections 3 and 4 of `readout_13_FED.txt`. The payloads:

```bash
python3 - HcalZSThresholds_2025_MOY_mc HcalZSThresholds_2024_50fb_v1.0_mc <<'EOF'
import sys, re, subprocess, collections
for tag in sys.argv[1:]:
    iovs = subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout
    h = re.findall(r'\b([0-9a-f]{40})\b', iovs)[-1]
    xml = subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
    print(tag, 'payload', h[:8])
    for sub in ('HB', 'HE', 'HO', 'HF'):
        block = re.search(r'<%scontainer.*?</%scontainer>' % (sub, sub), xml, re.S).group(0)
        items = re.findall(r'<mId>(\d+)</mId>\s*<mLevel>(-?\d+)</mLevel>', block)
        bydepth = collections.defaultdict(collections.Counter)
        for i, lev in items:
            bydepth[(int(i) >> 20) & 0xF][int(lev)] += 1          # HcalDetId: the depth in bits 20-23; depth 0 = empty slot
        inuse = [int(l) for i, l in items if (int(i) >> 20) & 0xF]
        print('  %s entries %d; by depth {level: channels}: %s; mean over the %d channels %.1f' % (
            sub, len(items), {d: dict(c) for d, c in sorted(bydepth.items())}, len(inuse), sum(inuse) / len(inuse)))
EOF
```

prints

```
HcalZSThresholds_2025_MOY_mc payload 1cdde44d
  HB entries 9216; by depth {level: channels}: {0: {0: 144}, 1: {23: 2304}, 2: {23: 2304}, 3: {28: 2160, 23: 144}, 4: {28: 2160}}; mean over the 9072 channels 25.4
  HE entries 14112; by depth {level: channels}: {0: {0: 7344}, 1: {9: 1080}, 2: {9: 1224}, 3: {9: 1224}, 4: {9: 1152}, 5: {9: 1008}, 6: {9: 864}, 7: {9: 216}}; mean over the 6768 channels 9.0
  HO entries 2160; by depth {level: channels}: {4: {24: 2160}}; mean over the 2160 channels 24.0
  HF entries 7488; by depth {level: channels}: {0: {0: 4032}, 1: {-9999: 864}, 2: {-9999: 864}, 3: {-9999: 864}, 4: {-9999: 864}}; mean over the 3456 channels -9999.0
HcalZSThresholds_2024_50fb_v1.0_mc payload 4c038c8d
  HB entries 9216; by depth {level: channels}: {0: {0: 144}, 1: {18: 2304}, 2: {18: 2304}, 3: {20: 2160, 18: 144}, 4: {20: 2160}}; mean over the 9072 channels 19.0
  HE entries 14112; by depth {level: channels}: {0: {0: 7344}, 1: {7: 1080}, 2: {6: 144, 7: 1080}, 3: {6: 144, 7: 1080}, 4: {6: 144, 7: 1008}, 5: {6: 144, 7: 864}, 6: {7: 864}, 7: {7: 216}}; mean over the 6768 channels 6.9
  HO entries 2160; by depth {level: channels}: {4: {24: 2160}}; mean over the 2160 channels 24.0
  HF entries 7488; by depth {level: channels}: {0: {0: 4032}, 1: {-9999: 864}, 2: {-9999: 864}, 3: {-9999: 864}, 4: {-9999: 864}}; mean over the 3456 channels -9999.0
```

The channel counts in use (9072 HB, 6768 HE, 2160 HO, 3456 HF) are those of the frames held (`readout_13_FED.txt`,
section 4). The preshower threshold, the same in both global tags:

```bash
conddb list 150X_mcRun3_2025_realistic_v1 | grep -E 'ESThresholds|ESPedestals'
conddb list ESThresholds_LG_V03_mc
conddb dump $(conddb list ESThresholds_LG_V03_mc | grep -oE '\b[0-9a-f]{40}\b' | tail -1) | grep -E '<ts2-|<zs-'
```

gives `ESThresholds_LG_V03_mc` (inserted 2015-09-25) and `ESPedestals_LG_UL_2018_mc`, and `<ts2->6.000000000e+00</ts2->`,
`<zs->0.000000000e+00</zs->`.

## Step 4: the muon chambers

```mermaid
flowchart LR
  csc["simMuonCSCDigis<br/>strips 7216, wires 263, comparators 223"] --> cp
  pre["simCscTriggerPrimitiveDigis<br/>pre-triggers, ALCT, CLCT (chapter 12)"] --> cp
  cp["cscpacker<br/>CSCDigiToRawModule<br/>EventFilter/CSCRawToDigi<br/>(CSCDigiToRawAccept)"] --> col["rawDataCollector"]
  gem["simMuonGEMDigis 101"] --> gp["gemPacker<br/>GEMDigiToRawModule<br/>EventFilter/GEMRawToDigi"] --> col
  dt["simMuonDTDigis 24"] --> dp["dtpacker<br/>DTuROSDigiToRaw<br/>EventFilter/DTRawToDigi"] --> col
  rpc["simMuonRPCDigis 7"] --> rp["rpcpacker<br/>RPCPackingModule<br/>EventFilter/RPCRawToDigi"] --> col
```

### The commands

Nothing new on the command line. Release lines: `EventFilter/CSCRawToDigi/src/CSCDigiToRawAccept.cc` (4-10
`chamberID`: ring 4 folded onto ring 1, 30-52 the pre-trigger window around the nominal crossing);
`DataFormats/CSCDigi/interface/CSCConstants.h` (147 `LCT_CENTRAL_BX = 8`, 154 `ALCT_CENTRAL_BX = 3`, 161
`CLCT_CENTRAL_BX = 7`); `EventFilter/CSCRawToDigi/python/cscPacker_cfi.py` (8-10 the comment on the packing with
triggers, 11-13 `run2_common` format 2013, 16-20 `run3_GEM` format 2020, `useCSCShowers`, `useGEMs`);
`EventFilter/CSCRawToDigi/plugins/CSCDigiToRawModule.cc` (113-116 the three formats, 117-119 `usePreTriggers`,
`packEverything` "Set to true to disable trigger-related constraints on readout data");
`EventFilter/GEMRawToDigi/python/gemPacker_cfi.py` (10 `run3_GEM`: `simulatePulseStretching = True`, 11 `phase2_GEM`:
`False`); `EventFilter/GEMRawToDigi/plugins/GEMDigiToRawModule.cc` (120-125: a digi outside `minBunch..maxBunch` is
skipped, the others moved to bx 0); `EventFilter/RPCRawToDigi/plugins/RPCDigiMerger.cc` (50-55 the default windows).
The effective values are in `thresholds_13_FED.txt`, sections 1 and 2.

### Our analysis code

The muon readout is section 4 of `raw_13_FED.txt`. The chambers counted both ways (open item of the migration: chapter
11 says 47 chambers for the strip digis, this chapter 44):

```bash
python3 - 13_FED/out/step5_RAW_13_FED.root <<'EOF'
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gInterpreter.Declare('''
#include <map>
template <class C> std::map<unsigned int, int> jjPerId(const C& c) {
  std::map<unsigned int, int> m;
  for (auto it = c.begin(); it != c.end(); ++it) { auto r = (*it).second; m[(*it).first.rawId()] += r.second - r.first; }
  return m; }''')
def chamber(raw, fold):
    d = ROOT.CSCDetId(int(raw)).chamberId()
    return (d.endcap(), d.station(), 1 if (fold and d.ring() == 4) else d.ring(), d.chamber())
for ev in Events('file:' + sys.argv[1]):
    for typ, inst in (('CSCStripDigi', 'MuonCSCStripDigi'), ('CSCWireDigi', 'MuonCSCWireDigi'), ('CSCComparatorDigi', 'MuonCSCComparatorDigi')):
        h = Handle('MuonDigiCollection<CSCDetId,%s>' % typ)
        ev.getByLabel(('simMuonCSCDigis', inst), h)
        m = {int(p.first): int(p.second) for p in ROOT.jjPerId(h.product())}
        apart, folded = set(chamber(k, False) for k in m), set(chamber(k, True) for k in m)
        both = sorted(c for c in apart if c[2] == 4 and (c[0], c[1], 1, c[3]) in apart)
        print('%-18s %4d digis in %d chambers (ME1/1a folded onto ME1/1, as the packer) or %d (ring 4 apart); ME1/1 chambers with digis in both halves: %s'
              % (typ, sum(m.values()), len(folded), len(apart), ['ME%s1/1/%d' % ('+' if c[0] == 1 else '-', c[3]) for c in both]))
EOF
```

prints

```
CSCStripDigi       7216 digis in 44 chambers (ME1/1a folded onto ME1/1, as the packer) or 47 (ring 4 apart); ME1/1 chambers with digis in both halves: ['ME+1/1/4', 'ME+1/1/5', 'ME-1/1/19']
CSCWireDigi         263 digis in 36 chambers (ME1/1a folded onto ME1/1, as the packer) or 41 (ring 4 apart); ME1/1 chambers with digis in both halves: ['ME+1/1/4', 'ME+1/1/5', 'ME+1/1/31', 'ME-1/1/19', 'ME-1/1/31']
CSCComparatorDigi   223 digis in 39 chambers (ME1/1a folded onto ME1/1, as the packer) or 42 (ring 4 apart); ME1/1 chambers with digis in both halves: ['ME+1/1/4', 'ME+1/1/5', 'ME-1/1/19']
```

So both counts are right: `examples_11_DIGI.txt` (chapter 11: 47 strip, 41 wire chambers) keeps ring 4 apart,
`rawData_13_FED.py` folds it as `CSCDigiToRawAccept::chamberID` does (44, 36, 39).

## Step 5: DIGI2RAW, the raw event

```mermaid
flowchart LR
  pk["the packers of DigiToRawTask<br/>siPixelRawData, SiStripDigiToRaw, ecalPacker, esDigiToRaw,<br/>hcalRawDatauHTR, hcalRawDataVME, cscpacker, dtpacker,<br/>rpcpacker, gemPacker"] --> col
  l1["Level-1 packers (L1TDigiToRaw, EventFilter/L1TRawToDigi)<br/>caloLayer1RawFed1354/1356/1358, caloStage2Raw,<br/>bmtfStage2Raw, gmtStage2Raw, gtStage2Raw"] --> col
  om["omtfStage2Raw<br/>OmtfPacker"] -.->|"not in RawCollectionList"| x["dropped"]
  col["rawDataCollector<br/>RawDataCollectorByLabel<br/>EventFilter/RawDataCollector"] --> raw["FEDRawDataCollection:<br/>678 FEDs, 1 775 760 bytes"]
```

### The commands

Nothing new on the command line. Release lines: `Configuration/StandardSequences/python/DigiToRaw_cff.py` (22 the task,
32 `run3_common` removes CASTOR, 38-41 `phase2_tracker` removes the pixel and strip packers `# FIXME`, 44-53 the GEM
packer, 55-56 `phase2_muon` removes `rpcpacker`, 61-62 `phase2_ecal_devel` removes `L1TDigiToRawTask`, `ecalPacker`,
`esDigiToRaw`, `cscpacker`); `L1Trigger/Configuration/python/L1TDigiToRaw_cff.py` (16-20 the Level-1 blocks added to
`rawDataCollector`, 61 "# Missing: muon EMTF", 62 the Stage-2 task with `omtfStage2Raw`);
`EventFilter/RawDataCollector/python/rawDataCollector_cfi.py` (5-19 the list, 28 `hcalRawDatauHTR`, 36 `gemPacker`, 44
`phase2_tracker` removes the strips); `EventFilter/L1TRawToDigi/plugins/OmtfPacker.cc` (150 FEDs 1380, 1381);
`EventFilter/L1TRawToDigi/python/emtfStage2Digis_cfi.py` (7 FEDs 1384, 1385); the TwinMux FEDs 1395, 1391, 1390, 1393,
1394 of `twinMuxStage2Digis` (printed from `unpack_13_FED_cfg.py`); `DataFormats/FEDRawData/interface/FEDNumbering.h`
(26 `MAXFEDID = 4096`, then the ranges per subsystem); `DataFormats/FEDRawData/src/fed_header.h`, `fed_trailer.h`
(20-23: two 32-bit words each, 8 bytes). `RecoLocalTracker/SiPixelClusterizer/python/SiPixelClusterizer_cfi.py` (36-40: under `phase2_tracker`
`siPixelClusters.src = 'simSiPixelDigis:Pixel'`, `# FIXME`).

### Our analysis code

The raw event is sections 1-3 of `raw_13_FED.txt`. The HCAL and Level-1 FEDs in groups:

```bash
python3 - 13_FED/out/step5_RAW_13_FED.root <<'EOF'
import sys
from DataFormats.FWLite import Events, Handle
h = Handle('FEDRawDataCollection')
groups = [('HCAL VME (HO)', 700, 731), ('HCAL uTCA (uHTR)', 1100, 1199), ('Level-1 calo layer 1', 1354, 1358), ('Level-1 calo layer 2', 1360, 1367),
          ('Level-1 BMTF', 1376, 1377), ('Level-1 OMTF', 1380, 1381), ('Level-1 EMTF', 1384, 1385), ('Level-1 TwinMux', 1390, 1395),
          ('Level-1 uGMT', 1402, 1402), ('Level-1 uGT', 1404, 1404), ('anything in 1377-1401', 1377, 1401)]
for ev in Events('file:' + sys.argv[1]):
    ev.getByLabel('rawDataCollector', h); raw = h.product()
    for name, lo, hi in groups:
        feds = [(f, raw.FEDData(f).size()) for f in range(lo, hi + 1) if raw.FEDData(f).size()]
        print('%-22s FEDs %d-%d: %2d with data, %6d bytes %s' % (name, lo, hi, len(feds), sum(n for f, n in feds), feds if len(feds) < 8 else ''))
EOF
```

prints

```
HCAL VME (HO)          FEDs 700-731: 32 with data,   3920 bytes
HCAL uTCA (uHTR)       FEDs 1100-1199: 12 with data, 254592 bytes
Level-1 calo layer 1   FEDs 1354-1358:  3 with data,  14640 bytes [(1354, 4880), (1356, 4880), (1358, 4880)]
Level-1 calo layer 2   FEDs 1360-1367:  1 with data,    272 bytes [(1366, 272)]
Level-1 BMTF           FEDs 1376-1377:  1 with data,  10976 bytes [(1376, 10976)]
Level-1 OMTF           FEDs 1380-1381:  0 with data,      0 bytes []
Level-1 EMTF           FEDs 1384-1385:  0 with data,      0 bytes []
Level-1 TwinMux        FEDs 1390-1395:  0 with data,      0 bytes []
Level-1 uGMT           FEDs 1402-1402:  1 with data,    184 bytes [(1402, 184)]
Level-1 uGT            FEDs 1404-1404:  1 with data,   1400 bytes [(1404, 1400)]
anything in 1377-1401  FEDs 1377-1401:  0 with data,      0 bytes []
```

The packers of the effective process for an era (Run 3 and Phase-2; no `cmsDriver`, the configuration is loaded in
python; one era per python process, since the modifiers of a process cannot be changed once one exists):

```bash
for era in Run3_2025 Phase2C17I13M9; do python3 - $era <<'EOF'
import sys, importlib
import FWCore.ParameterSet.Config as cms
name = sys.argv[1]
era = getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % name), name)
p = cms.Process('T', era)
p.load('Configuration.StandardSequences.DigiToRaw_cff')
print(name, 'DigiToRawTask:', ' '.join(sorted(p.DigiToRawTask.moduleNames())))
print('  cscpacker formatVersion', p.cscpacker.formatVersion.value(), 'usePreTriggers', p.cscpacker.usePreTriggers.value(),
      'packEverything', p.cscpacker.packEverything.value(), 'preTrigger window', p.cscpacker.preTriggerWindowMin.value(), p.cscpacker.preTriggerWindowMax.value(),
      'alct/clct', p.cscpacker.alctWindowMin.value(), p.cscpacker.alctWindowMax.value(), p.cscpacker.clctWindowMin.value(), p.cscpacker.clctWindowMax.value())
p.load('SimCalorimetry.Configuration.ecalDigiSequence_cff')
print('  ecalDigiTask', ' '.join(sorted(p.ecalDigiTask.moduleNames())))
EOF
done
```

prints

```
Run3_2025 DigiToRawTask: SiStripDigiToRaw bmtfStage2Raw caloLayer1RawFed1354 caloLayer1RawFed1356 caloLayer1RawFed1358 caloStage2Raw cscpacker ctppsPixelRawData dtpacker ecalPacker esDigiToRaw gemPacker gmtStage2Raw gtStage2Raw hcalRawDataVME hcalRawDatauHTR omtfStage2Raw rawDataCollector rpcpacker siPixelRawData
  cscpacker formatVersion 2020 usePreTriggers True packEverything False preTrigger window -3 1 alct/clct -3 3 -3 3
  ecalDigiTask simEcalDigis simEcalPreshowerDigis simEcalTriggerPrimitiveDigis
Phase2C17I13M9 DigiToRawTask: bmtfStage2Raw caloLayer1RawFed1354 caloLayer1RawFed1356 caloLayer1RawFed1358 caloStage2Raw cscpacker dtpacker ecalPacker esDigiToRaw gemPacker gmtStage2Raw gtStage2Raw hcalRawDataVME hcalRawDatauHTR omtfStage2Raw rawDataCollector
  cscpacker formatVersion 2020 usePreTriggers True packEverything False preTrigger window -3 1 alct/clct -3 3 -3 3
  ecalDigiTask simEcalDigis simEcalEBTriggerPrimitiveDigis simEcalPreshowerDigis simEcalTriggerPrimitiveDigis
```

(`ctppsPixelRawData` is in the Run-3 task and removed by `readout()`; the eight Level-1 packers are
`caloLayer1RawFed1354/1356/1358`, `caloStage2Raw`, `bmtfStage2Raw`, `omtfStage2Raw`, `gmtStage2Raw`, `gtStage2Raw`.)
The event builder's list of our configuration (`print([t.value() for t in process.rawDataCollector.RawCollectionList])`
after `exec` of `13_FED/step5_RAW_13_FED_cfg.py`): `SiStripDigiToRaw, castorRawData, cscpacker:CSCRawData,
csctfpacker:CSCTFRawData, dtpacker, dttfpacker, ecalPacker, esDigiToRaw, gctDigiToRaw, hcalRawDataVME, l1GtEvmPack,
l1GtPack, rpcpacker, siPixelRawData, hcalRawDatauHTR, gemPacker, ctppsTotemRawData, ctppsPixelRawData,
caloLayer1RawFed1354, caloLayer1RawFed1356, caloLayer1RawFed1358, bmtfStage2Raw, caloStage2Raw, gmtStage2Raw,
gtStage2Raw`: no `omtfStage2Raw` (the legacy labels of the list find nothing and are skipped).

## Step 6: the round trip, from the bytes back to digis

```mermaid
flowchart LR
  raw["rawDataCollector<br/>(step5_RAW_13_FED.root)"] --> u["RawToDigi (-s RAW2DIGI)"]
  u --> a["siPixelDigis SiPixelRawToDigi, siStripDigis SiStripRawToDigiModule<br/>ecalDigis EcalRawToDigi (cpu case of a SwitchProducerCUDA),<br/>ecalPreshowerDigis ESRawToDigi,<br/>hcalDigis HcalRawToDigi, gtStage2Digis L1TRawToDigi"]
  u --> m["muonCSCDigis CSCDCCUnpacker, muonDTDigis DTuROSRawToDigi,<br/>muonGEMDigis GEMRawToDigiModule (EventFilter/*RawToDigi)"]
  sim["simMuonRPCDigis"] --> rpc["muonRPCDigis<br/>RPCDigiMerger<br/>EventFilter/RPCRawToDigi<br/>(link inputs empty: its MC branch)"]
  a & m & rpc --> cmp["13_FED/rawData_13_FED.py:<br/>packed vs unpacked, digi by digi"]
```

### The commands

    cmsRun ../unpack_13_FED_cfg.py > unpack_13_FED.log 2>&1      # from 13_FED/out

Release lines: `Configuration/StandardSequences/python/RawToDigi_cff.py` (28 `muonRPCDigis` from
`RPCRawToDigi_cfi.py`, 88 its `InputLabel`); `EventFilter/RPCRawToDigi/python/RPCRawToDigi_cfi.py` (9
`run3_RPC.toReplaceWith(muonRPCDigis, rpcDigiMerger)`); `EventFilter/RPCRawToDigi/plugins/RPCDigiMerger.cc` (45-48
the four input tags, the three link tags empty by default, 66 "Check if its Data": all three link tokens uninitialized
means Monte Carlo, 110-160 "its MC": `simMuonRPCDigis` with the windows of TwinMux in the barrel, OMTF in RE1/3 and RE2/3,
CPPF in the other endcap chambers); `EventFilter/CSCRawToDigi/src/CSCComparatorData.cc` (73 `for (int tbin = 0; tbin < ntbins_ - 2;
++tbin)`, 79-80 "The next two time samples are the other two bits in the triad", 210 and 288 the same bound).

### Our analysis code

The round trip is sections 4 and 5 of `raw_13_FED.txt`. The RPC merger of the unpacking job:

```bash
python3 - 13_FED/unpack_13_FED_cfg.py <<'EOF'
import sys
ns = {}
cfg = sys.argv[1]; sys.argv = ['x']
exec(open(cfg).read(), ns)
print(ns['process'].muonRPCDigis.dumpPython())
EOF
```

prints `RPCDigiMerger` with `inputTagCPPFDigis = ""`, `inputTagOMTFDigis = ""`, `inputTagTwinMuxDigis = ""`,
`inputTagSimRPCDigis = "simMuonRPCDigis"`, windows TwinMux -2..2, OMTF -3..4, CPPF -2..2.

## The output file

`edmDumpEventContent file:13_FED/out/step5_RAW_13_FED.root` (33.4 MB for one event, 33 445 936 bytes). Copied from the
input: everything of the L1 file of chapter 12 (the digis held, the primitives, the Level-1 products, the SIM and GEN
content). New under the process `DIGI2RAW`, with the compressed size (block below):

| product (type, label, instance) | what it is | kB |
|---|---|---|
| `FEDRawDataCollection rawDataCollector` | the raw event: 678 FEDs with data, 1 775 760 bytes (1734.1 kB) before ROOT compression | 1177.9 |
| `ESDigiCollection simEcalPreshowerDigis` | the preshower strips written: 18 287 | 124.1 |
| `QIE11DataFrameHcalDataFrameContainer simHcalDigis:HBHEQIE11DigiCollection` | the HB and HE frames kept: 7075 | 109.2 |
| `QIE10DataFrameHcalDataFrameContainer simHcalDigis:HFQIE10DigiCollection` | the HF frames: 3456 | 27.3 |
| `EBDigiCollection simEcalDigis:ebDigis`, `EEDigiCollection simEcalDigis:eeDigis` | the ECAL frames written: 766 + 623 | 8.1, 6.0 |
| `EBSrFlagsSorted simEcalDigis:ebSrFlags`, `EESrFlagsSorted simEcalDigis:eeSrFlags` | the SR flag of each trigger tower (2448) and supercrystal (624): 1 zero suppression, 3 full readout | 2.7, 0.9 |
| `HODataFramesSorted simHcalDigis` | the HO frames kept: 11 (the legacy `HBHEDataFramesSorted`, `HFDataFramesSorted` are empty) | 0.5 |
| `edm::TriggerResults TriggerResults` (`DIGI2RAW`) | `readout_step` (the accept) and `digi2raw_step` | 0.3 |

Not in the file: the `FEDRawDataCollection` of each packer (only the event builder's is kept) and the three remade
Level-1 products. `unpack_13_FED.root` (1 759 714 bytes) holds only the 322 products of `RAW2DIGI`, the largest
`siStripDigis:ZeroSuppressed` (744.4 kB), `siPixelDigis` (242.6), `ecalPreshowerDigis` (122.1), `hcalDigis` (QIE11
120.6, QIE10 30.5), `muonCSCDigis:MuonCSCStripDigi` (14.6), `ecalDigis:ebDigis/eeDigis` (8.1, 6.0); the unpacked Level-1
objects (`gtStage2Digis`, `caloStage2Digis`, `caloLayer1Digis`, `gmtStage2Digis`, `bmtfDigis`) are chapter 14's input
too. The sizes:

```bash
python3 - 13_FED/out/step5_RAW_13_FED.root 13_FED/out/unpack_13_FED.root <<'EOF'
import sys, os, ROOT
for f, proc in zip(sys.argv[1:], ('_DIGI2RAW.', '_RAW2DIGI.')):
    tf = ROOT.TFile.Open(f); t = tf.Get('Events')
    rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches() if b.GetName().endswith(proc)]
    print('%s: %d bytes on disk, %d %s products, %.1f kB compressed' % (os.path.basename(f), os.path.getsize(f), len(rows), proc.strip('_.'), sum(r[0] for r in rows)))
    for kb, n in sorted(rows, reverse=True)[:12]: print('  %8.1f kB  %s' % (kb, n))
EOF
```

prints (first lines)

```
step5_RAW_13_FED.root: 33445936 bytes on disk, 12 DIGI2RAW products, 1457.5 kB compressed
    1177.9 kB  FEDRawDataCollection_rawDataCollector__DIGI2RAW.
     124.1 kB  ESDigiCollection_simEcalPreshowerDigis__DIGI2RAW.
     109.2 kB  QIE11DataFrameHcalDataFrameContainer_simHcalDigis_HBHEQIE11DigiCollection_DIGI2RAW.
      27.3 kB  QIE10DataFrameHcalDataFrameContainer_simHcalDigis_HFQIE10DigiCollection_DIGI2RAW.
       8.1 kB  EBDigiCollection_simEcalDigis_ebDigis_DIGI2RAW.
       6.0 kB  EEDigiCollection_simEcalDigis_eeDigis_DIGI2RAW.
       2.7 kB  EBSrFlagsSorted_simEcalDigis_ebSrFlags_DIGI2RAW.
       0.9 kB  EESrFlagsSorted_simEcalDigis_eeSrFlags_DIGI2RAW.
       0.5 kB  HODataFramesSorted_simHcalDigis__DIGI2RAW.
       0.3 kB  edmTriggerResults_TriggerResults__DIGI2RAW.
       0.3 kB  HBHEDataFramesSorted_simHcalDigis__DIGI2RAW.
       0.3 kB  HFDataFramesSorted_simHcalDigis__DIGI2RAW.
unpack_13_FED.root: 1759714 bytes on disk, 322 RAW2DIGI products, 1424.6 kB compressed
     744.4 kB  SiStripDigiedmDetSetVector_siStripDigis_ZeroSuppressed_RAW2DIGI.
     242.6 kB  PixelDigiedmDetSetVector_siPixelDigis__RAW2DIGI.
```

## The numbers

The files: `13_FED/out/readout_13_FED.txt` (R), `13_FED/out/raw_13_FED.txt` (X), `13_FED/out/ledger_13_FED.txt` (L),
`13_FED/out/thresholds_13_FED.txt` (T), `13_FED/out2024/readout_13_FED.txt` (R24), `13_FED/out2024/raw_13_FED.txt`
(X24), `13_FED/out2024/compare_13_FED.txt` (C); the blocks above; the chapter-11 and chapter-12 outputs where named. The
derived numbers (sums, shares, the ECAL energy not written) come from this block:

```bash
python3 - 13_FED/out 13_FED/out2024 <<'EOF'
import sys, re
def tags(path):
    d = {}
    for line in open(path):
        if line.startswith('## '):
            w = line.split()
            for kv in w[3:] if '=' not in w[2] else w[2:]:
                k, v = kv.split('=', 1)
                key = (w[1], w[2] if '=' not in w[2] else '', k)
                try: d[key] = float(v)
                except ValueError: d[key] = v
    return d
out, out24 = sys.argv[1], sys.argv[2]
r, x, r24, x24 = (tags(p) for p in (out + '/readout_13_FED.txt', out + '/raw_13_FED.txt', out24 + '/readout_13_FED.txt', out24 + '/raw_13_FED.txt'))
eb, ee = r[('signal', 'EB', 'deposit')], r[('signal', 'EE', 'deposit')]
ebw, eew = r[('signal', 'EB', 'written_deposit')], r[('signal', 'EE', 'written_deposit')]
print('ECAL signal in time %.2f GeV, written %.2f GeV (%.0f %%), not written %.2f GeV in %d crystals' % (
    eb + ee, ebw + eew, 100 * (ebw + eew) / (eb + ee), eb + ee - ebw - eew,
    r[('signal', 'EB', 'crystals')] + r[('signal', 'EE', 'crystals')] - r[('signal', 'EB', 'written')] - r[('signal', 'EE', 'written')]))
txt = open(out + '/readout_13_FED.txt').read()
bins = {}
for part, block in zip(('EB', 'EE'), txt.split('EE: selective-readout flags')):
    for thr, n, e, nw, ew in re.findall(r'signal deposit > ([0-9.]+) GeV: (\d+) crystals \(([0-9.]+) GeV\), (\d+) of them written \(([0-9.]+) GeV', block):
        bins[(part, thr)] = (float(e), float(ew))
nw01 = {p: bins[(p, '0.1')][0] - bins[(p, '0.1')][1] for p in ('EB', 'EE')}
nw1 = {p: bins[(p, '1.0')][0] - bins[(p, '1.0')][1] for p in ('EB', 'EE')}
print('not written: > 1 GeV %.2f (EE %.2f); 0.1-1 GeV %.2f (EE %.2f); < 0.1 GeV %.2f; written > 1 GeV %.2f' % (
    sum(nw1.values()), nw1['EE'], sum(nw01.values()) - sum(nw1.values()), nw01['EE'] - nw1['EE'],
    eb + ee - ebw - eew - sum(nw01.values()), bins[('EB', '1.0')][1] + bins[('EE', '1.0')][1]))
print('2024: ECAL signal written %.2f GeV (EB %.2f, EE %.2f)' % (r24[('signal', 'EB', 'written_deposit')] + r24[('signal', 'EE', 'written_deposit')],
      r24[('signal', 'EB', 'written_deposit')], r24[('signal', 'EE', 'written_deposit')]))
hbhe, hbhe24 = r[('frames', 'HB', 'written')] + r[('frames', 'HE', 'written')], r24[('frames', 'HB', 'written')] + r24[('frames', 'HE', 'written')]
print('HB + HE frames written: 2025 %d, 2024 %d; without a signal cell (821 HB + HE cells with a hit, chapter 11): >= %d' % (hbhe, hbhe24, hbhe - 821))
trk = r[('digis', 'pixel', 'written')] + r[('digis', 'strip', 'written')]
allw = 472483                                   # ledger_13_FED.txt, "## all written"
tb = x[('raw', 'strip', 'bytes')] + x[('raw', 'pixel', 'bytes')]
print('tracker digis %d = %.1f %% of %d written; tracker bytes %d = %.1f %% of %d' % (trk, 100. * trk / allw, allw, tb, 100. * tb / x[('raw', 'all', 'bytes')], x[('raw', 'all', 'bytes')]))
print('ECAL read in full: 75848 x 24 bytes = %d bytes = %.1f kB' % (75848 * 24, 75848 * 24 / 1024.))
print('raw event 2024 - 2025: %d bytes = %.1f kB; ECAL %.2f -> %.2f kB, pixel %.2f -> %.2f, HCAL %.2f -> %.2f' % (
    x24[('raw', 'all', 'bytes')] - x[('raw', 'all', 'bytes')], (x24[('raw', 'all', 'bytes')] - x[('raw', 'all', 'bytes')]) / 1024.,
    x24[('raw', 'ECAL', 'bytes')] / 1024., x[('raw', 'ECAL', 'bytes')] / 1024., x24[('raw', 'pixel', 'bytes')] / 1024., x[('raw', 'pixel', 'bytes')] / 1024.,
    x24[('raw', 'HCAL', 'bytes')] / 1024., x[('raw', 'HCAL', 'bytes')] / 1024.))
print('muon digis written (comparators apart): %d of %d' % (sum(x[('roundtrip', k, 'written')] for k in ('CSC_strip', 'CSC_wire', 'DT', 'RPC', 'GEM')),
      sum(x[('roundtrip', k, 'packed')] for k in ('CSC_strip', 'CSC_wire', 'DT', 'RPC', 'GEM'))))
print('DCC threshold in deposited energy: 9.5 counts / 17.7 counts per GeV = %.2f GeV; 6 counts / 1.5 counts per GeV = %.1f GeV' % (9.5 / 17.7, 6 / 1.5))
EOF
```

prints

```
ECAL signal in time 355.69 GeV, written 123.03 GeV (35 %), not written 232.66 GeV in 10767 crystals
not written: > 1 GeV 24.86 (EE 24.86); 0.1-1 GeV 112.94 (EE 93.36); < 0.1 GeV 94.86; written > 1 GeV 75.95
2024: ECAL signal written 159.57 GeV (EB 27.14, EE 132.43)
HB + HE frames written: 2025 7075, 2024 6501; without a signal cell (821 HB + HE cells with a hit, chapter 11): >= 6254
tracker digis 440664 = 93.3 % of 472483 written; tracker bytes 1193760 = 67.2 % of 1775760
ECAL read in full: 75848 x 24 bytes = 1820352 bytes = 1777.7 kB
raw event 2024 - 2025: 34120 bytes = 33.3 kB; ECAL 84.12 -> 53.27 kB, pixel 273.86 -> 263.01, HCAL 240.25 -> 252.45
muon digis written (comparators apart): 1601 of 7611
DCC threshold in deposited energy: 9.5 counts / 17.7 counts per GeV = 0.54 GeV; 6 counts / 1.5 counts per GeV = 4.0 GeV
```

### What this chapter is about, From the previous chapter

- FinalOR 1, 54 algorithms: R section 1 (`## accept finalOR=1 fired=54`), X section 5.
- 678 FEDs, 1734.1 kB: X section 1. 629 133 held, 472 483 written, 75.1 %: L section 1.
- 355.7 GeV and 123.0 GeV: the derived block (67.08 + 288.62, 20.58 + 102.45; R section 2).
- "some hundred thousand per second": chapter 12 (`chapter_12_L1T.tex`, its first paragraph: "some 100 kHz").
- 995 collisions in bx -12..+3, 64 in time: chapters 10 and 11 (`chapter_11_DIGI.md`, Step 1).
- 88 of 191 numbers differ: last line of C.

### Step 1: the accept and the tracker

- `readout_step` accepted, `digi2raw_step` ran: R section 1.
- 66 773 pixel and 373 891 strip digis, all written: R section 5, L section 1; 440 664, 93 % (93.3) of the digis, two
  thirds (67.2 %) of the bytes: the derived block.
- 9298 strip digis without a link, 12 184 noise strips of the signal alone: `chapter_11_DIGI.md`, Step 3 numbers; the factors 5 and 2:
  the `SiStripThreshold` line of its Step 3 payload block (the 9298 are the strip part of the 9317 "noise" of the mixed event, `ledger_11_DIGI.txt`).
- 2024: 69 592 pixel, 376 971 strip digis: C (`digis pixel held`, `digis strip held`).
- The algorithm, the rounding, the truncation: the release lines of Step 1.

### Step 1, yellow: the strip readout of the simulation is cabled as in 2009 (release CMSSW_15_0_5, conddb)

- `conddb list 150X_mcRun3_2025_realistic_v1 | grep SiStripFedCabling`: `SiStripFedCablingRcd` ->
  `SiStripFedCabling_Ideal_31X_v2` (also in `150X_mcRun3_2024_realistic_v2`).
- `conddb list 150X_dataRun3_v4 | grep SiStripFedCabling`: `SiStripFedCabling_v1_prompt`; `150X_dataRun3_v4` is
  `autoCond['run3_data']` of `Configuration/AlCa/python/autoCond.py` in the release.
- The cabling block of Step 1: 381 FEDs (50-430), inserted 2009-06-09; since run 390057 (2025-03-27) 436 FEDs
  (50-489); `FEDNumbering.h` 29-30: 50-489. X section 1: strip 381 FEDs, numbers 50-430.
- "a payload of the same day": `chapter_11_DIGI.md`, Step 3 yellow (`SiStripThreshold_Ideal_31X_v2`, 2009-06-09).

### Step 2: the ECAL selective readout

- 75 848 crystals = 61 200 + 14 648 frames held: R section 2.
- The flag thresholds 2 and 4 GeV and the tags: Step 2 block (conddb) and `chapter_12_L1T.md`.
- `configFromCondDB = True` (line 26), the weights, 1024, 8 bits, gain, 35 MeV, 9.5 counts, 38 quarters, 60 MeV,
  0.36 GeV, 6 counts, the actions: the release lines and the SR block of Step 2; R header (`## srsettings`).
- The two crystals: the worked-example block of Step 2 (samples, 69 300, 270 quarters, 67.5 counts, tower (-17,46)
  flag 3; 4688, 18 quarters, tower (-15,46) flag 1, not written; deposits 3.719 and 0.669 GeV); "the worked example of
  chapter 11" with 3.72 GeV: `chapter_11_DIGI.md`, Step 4 (the signal-alone frame there differs from the mixed one here).
- 10 mid, 1 high (5,40) with 4.5 GeV, 18 towers (high itself 1, mid itself 10, next to a high one 7; (6,41) is mid and a
  neighbour), 450 + 316 = 766 of 61 200; EE 6 mid, 3 high, 18 supercrystals, 401 + 222 = 623 of 14 648; the replay
  (dropped at or above 0; EE 1 written below, partial supercrystal): R section 2.
- (-17,46) on the b jet; the 28.0 GeV Level-1 jet at ieta 5, iphi 40 without a GenJet: `12_L1T/out/ledger_12_L1T.txt`,
  section 3 ("28.0 0.39 -2.85 5 40 ... -").
- The signal: 5218 crystals, 67.08 GeV, 123 written, 20.58 GeV, 643 without signal; > 1 GeV 6 (6, 3 in full); > 0.5
  GeV 17 (12); > 0.1 GeV 113 (22); EE 6117, 288.62, 445, 102.45; > 1 GeV 34, 21 written (|eta| 1.55-2.53, 17 in full),
  13 not (|eta| 2.47-2.88, 1.02-5.81 GeV, 24.86 GeV, amplitude 1-6 ADC): R section 2. Figure 13.4: the same lines
  (EB all 67.08/20.58, > 1 GeV 12.11/12.11; EE 288.62/102.45, 88.70/63.84).
- 2024: `EcalSRSettings_2023_EBZS6.5_EEZS6.0_DCC2_mc`, 0.2275 GeV, 26 quarters: the SR block and C (`srsettings`,
  `zs EB`); flags 2024 EB mid 6, EE mid 17, high 5: C (`ttflags`); 1489 frames, 325 in 13 towers (high (6,41) with 4.0
  GeV), 1164 by the filter: C and R24 section 2; EE 30 supercrystals, 1005 frames: C; signal written 159.6 GeV (27.14 +
  132.43), 28 of 34 above 1 GeV: the derived block, R24 section 2.

### Step 2, yellow: the threshold in GeV is a threshold in ADC counts (release CMSSW_15_0_5, conddb)

- `EcalSelectiveReadoutSuppressor.cc`: 83-87 `thrUnit[BARREL] = ebDccAdcToGeV / 4`, `thrUnit[ENDCAP] = eeDccAdcToGeV / 4`
  (one constant per subdetector, no per-crystal calibration), 189-202 `internalThreshold = lround(thresholdInGeV /
  thrUnit)`; 209-251 the comparison is on the integer sum of ADC counts.
- The payload: `ebDccAdcToGeV 0.035`, `eeDccAdcToGeV 0.06`, tag name `..._EBZS9.5_EEZS6.0_...` (SR block of Step 2).
- 17.7 counts per GeV (median of the 17 barrel crystals with more than 0.5 GeV) and 1.5 counts per GeV for the 15 endcap
  crystals at |eta| > 2: `chapter_11_DIGI.tex` Step 4 / `chapter_11_DIGI.md` Step 4 numbers. 9.5 / 17.7 = 0.54 GeV, 6 /
  1.5 = 4.0 GeV: the derived block.
- The 13 endcap crystals not written: R section 2.

### Step 2, red: the Phase-2 barrel is read out by the selective readout of Run 3 (release CMSSW_15_0_5, conddb)

- `SimCalorimetry/Configuration/python/ecalDigiSequence_cff.py` 12, 20-27 (`phase2_common`: the copy of the task plus
  `simEcalEBTriggerPrimitiveDigis`), 29-31 (`phase2_ecal_devel`: an empty task); the effective `ecalDigiTask` of
  `Phase2C17I13M9` (eraPackers block of Step 5): `simEcalDigis simEcalEBTriggerPrimitiveDigis simEcalPreshowerDigis
  simEcalTriggerPrimitiveDigis`.
- `Configuration/StandardSequences/python/DigiToRaw_cff.py` 61-62: `phase2_ecal_devel` removes `L1TDigiToRawTask`,
  `ecalPacker`, `esDigiToRaw`, `cscpacker`; the era `Phase2C17I13M9` does not contain `phase2_ecal_devel`: its effective task (eraPackers
  block) still holds `ecalPacker`, `esDigiToRaw`, `cscpacker` and the Level-1 packers (chapter 11, Step 4 red, says the same
  for the digitisation).
- `EcalSRSettings_TL1000_upgrade_8deg_mc`, inserted 2019-04-29: 0.245 GeV (7 counts) and 0.42 GeV (7 counts), the same
  weights, regions and actions: the SR block of Step 2.
- 200 collisions in bx -3..3: `chapter_11_DIGI.md`, Step 1 red. The barrel digitised with the Run-3 electronics:
  chapter 11, Step 4 red.

### Step 3: the preshower and the HCAL

- 137 216 strips, ts2 = 6, `ESThresholds_LG_V03_mc` (2015-09-25), `ESPedestals_LG_UL_2018_mc`: Step 3 block and
  release lines; the 137 216 strips: `chapter_11_DIGI.tex` Step 4.
- The sixth of the ten slices: `HBregion = HEregion = [5,6]` under `run3_common`, the loop `i = 5` (0-based) of
  `HcalZSAlgoRealistic.cc` 86-91.
- 23 and 28 (25.4), 9, 24, -9999: the HCAL ZS block; 2024: 18 and 20 (19.0), 7 and 6 in 576 channels (6.9): same
  block.
- ES 18 287 of 83 554; 1069 strips, 245.27 MeV, 871 written, 228.85 MeV (93 %): R section 3, L section 2.
- HB 2518 / 9072, HE 4557 / 6768, HO 11 / 2160, HF 3456 / 3456: R section 4. 821 HB and HE cells (173 + 648 of the
  signal alone): `chapter_11_DIGI.md`, Step 5 numbers. 6254: the derived block.
- 2024: HB 2419, HE 4082 (6501), HO 12, ES 18 188: C. The dark current: `chapter_11_DIGI.tex` Step 5 ("doubles").

### Step 3, yellow: the zero-suppression levels in the python are not the levels (release CMSSW_15_0_5)

- `hcalDigisRealistic_cfi.py`: 14-17 `HBlevel = 8`, `HElevel = 9`, `HOlevel = 24`, `HFlevel = -9999`; 24
  `useConfigZSvalues = 0`; the comment of lines 1-6 ("to use the channel-by-channel ZS values from DB, set
  useConfigZSvalues = cms.int32(0) - default").
- `HcalRealisticZS.cc`: 92-94 "this constructor will be called if useConfigZSvalues is set to 1 ... which means that
  channel-by-channel ZS thresholds from DB will NOT be used", 95 the branch with the levels, 108 the constructor
  without them.
- `HcalZSAlgoRealistic.cc`: 39-43 `thresholdHB_ = -1` ... `thresholdHF_ = -1`, `usingDBvalues = true`; 49, 68, 83
  `if ((usingDBvalues) && (threshold < 0) && (m_dbService != nullptr)) threshold = getHcalZSThreshold(id)`.
- T sections 1 and 2 list `HBlevel 8`, `useConfigZSvalues 0` (and in section 2 `HElevel 9`, `HFlevel -9999`, `HOlevel 24`).
- The payload levels: the HCAL ZS block (HF -9999 in all 3456 channels).

### Step 4: the muon chambers

- The windows and switches: T sections 1 and 2 and the release lines of Step 4; the RPC windows: Step 6 block.
- 7216 strip digis in 44 chambers, 47 with ring 4 apart; wires 36 (41), comparators 39 (42): the CSC chamber block of
  Step 4; `11_DIGI/out/examples_11_DIGI.txt` lines 115 and 166 ("7216 in 47 chambers", "263 in 41 chambers").
- 8 chambers with a pre-trigger in -3..+1, 1456 strip digis; wires 9 of 36, 79 of 263; comparators 9 of 39, 77 of 223;
  DT 24 of 24; RPC 4 of 7; GEM 101 -> 38, by bx (-12: 1, -11: 8, -10: 9, -9: 2, -8: 1, -7: 9, -6: 19, -4: 13, i.e. 62
  early; 39 in -3..+4): X section 4. 1601 of 7611: the derived block.
- 5561 board neighbours, 1274 early, 340 late, 41 in-time, none of the signal: `chapter_11_DIGI.md`, Step 6 numbers, and
  `digiAnalyzer_13_FED.log` (`CSCstrip: nDigis=7216 signal=0 inTime=41 early=1274 late=340 noLink=5561`).
- 2024 identical: C (`digis CSC_strip held` ..., `roundtrip CSC_*`, `raw CSC bytes` all equal).

### Step 4, red: the CSC chambers are read with the trigger rule and the format of Run 3 (release CMSSW_15_0_5)

- `EventFilter/CSCRawToDigi/plugins/CSCDigiToRawModule.cc` 113-116: `formatVersion` "Set to 2005 for pre-LS1 CSC data
  format, 2013 - post-LS1 Run2 CSC data format, 2020 - Run3 CSC data format"; `src/CSCDigiToRaw.cc` 36 the same three.
- `EventFilter/CSCRawToDigi/python/cscPacker_cfi.py` 8-10 (the comment), 11-13, 16-20; no other modifier in the file.
- The effective Phase-2 `cscpacker` (eraPackers block of Step 5): format 2020, `usePreTriggers True`, `packEverything
  False`, windows -3 1 and -3 3 -3 3, identical to Run 3.

### Step 5: DIGI2RAW, the raw event

- The FED table (table 13.2): X sections 1 and 3 (FEDs, bytes, kB, shares, FED numbers, bytes per digi); the packers:
  the eraPackers block and the release lines; 8 bytes of header and trailer: `fed_header.h`, `fed_trailer.h`, lines 20-23.
- 24 bytes per crystal: `TowerBlockFormatter.cc` 109-117; 1389 frames, 4032 primitives: X sections 3 and 4.
- 1777.7 kB for all 75 848 crystals: the derived block (tower headers not counted).
- Largest FED 1135 with 22 504 bytes; smallest 790, 791, 832 with 48 bytes: X sections 1 and 2. The 12 uTCA FEDs with
  254 592 bytes, 32 VME FEDs with 3920 bytes, the Level-1 FEDs 1354/1356/1358, 1366, 1376, 1402, 1404 with 27 472
  bytes: the FED-group block.
- 1177.9 kB on disk: the sizes block of "The output file".
- 2024: 1 809 880 bytes, 33.3 kB more; ECAL 84.1 kB (86 144 bytes), pixels 273.9, HCAL 240.3 (246 016 bytes = 240.25
  kB): C and the derived block.

### Step 5, yellow: the simulated raw event has no muon track-finder links (release CMSSW_15_0_5)

- `L1Trigger/Configuration/python/L1TDigiToRaw_cff.py` 16-20 (`caloLayer1RawFed1354/1356/1358`, `bmtfStage2Raw`,
  `caloStage2Raw`, `gmtStage2Raw`, `gtStage2Raw` added to `rawDataCollector.RawCollectionList`), 61 "# Missing: muon
  EMTF", 62 `L1TDigiToRawTask = (caloLayer1Raw, caloStage2Raw, bmtfStage2Raw, omtfStage2Raw, gmtStage2Raw, gtStage2Raw)`.
- `EventFilter/RawDataCollector/python/rawDataCollector_cfi.py` 5-19: no `omtfStage2Raw`; the effective list of our
  configuration (Step 5): no `omtfStage2Raw`. The effective Run-3 task (eraPackers block): no TwinMux, CPPF or EMTF packer.
- FED numbers: `OmtfPacker.cc` 150 (1380, 1381); `emtfStage2Digis_cfi.py` 7 (1384, 1385); `twinMuxStage2Digis.feds`
  (1395, 1391, 1390, 1393, 1394). The FED-group block: nothing in 1377-1401.
- `RPCDigiMerger.cc` 66, 110: the data branch needs the link inputs (Step 6 lines).

### Step 5, red: the Phase-2 tracker, HGCAL and MTD have no raw data (release CMSSW_15_0_5)

- `DigiToRaw_cff.py` 38-41 (comments, `# FIXME`), 55-56 (`phase2_muon` removes `rpcpacker`); the task line 22 has no
  HGCAL, MTD or Phase-2 Level-1 packer.
- The effective `DigiToRaw` task of `Phase2C17I13M9` (eraPackers block of Step 5): `bmtfStage2Raw`,
  `caloLayer1RawFed1354/1356/1358`, `caloStage2Raw`, `cscpacker`, `dtpacker`, `ecalPacker`, `esDigiToRaw`,
  `gemPacker`, `gmtStage2Raw`, `gtStage2Raw`, `hcalRawDataVME`, `hcalRawDatauHTR`, `omtfStage2Raw`, `rawDataCollector`.
- The preshower removed in Phase-2 (`doES = False` under `phase2_common`): chapter 11, Step 4 red.
- `RecoLocalTracker/SiPixelClusterizer/python/SiPixelClusterizer_cfi.py` 36-40 (`# Need these until phase2 pixel templates
  are used`, `phase2_tracker.toModify(siPixelClusters, # FIXME`, `src = 'simSiPixelDigis:Pixel'`). Two thirds of the
  raw event: the derived block (67.2 %).

### Step 6: the round trip, from the bytes back to digis

- Every count of the round trip (66 773, 373 891, 766 + 623, 4032, 2448, 18 287, 7075 + 3456 + 11; 54 algorithms and
  FinalOR in `simGtStage2Digis` and `gtStage2Digis`): X sections 4 and 5.
- The CSC details (1456 + 464 with all samples zero; ME1/1a relabelled, comparator strip + 64; the missing comparator
  `604050597 62 0 10`, time bins written 2..10, unpacked 2..9): X section 4 and `rawData_13_FED.py` (`fold11`).
- The RPC: X section 4 ("muonRPCDigis is RPCDigiMerger ...") and the Step 6 block.

### Step 6, yellow: a late CSC comparator is packed but not unpacked (release CMSSW_15_0_5)

- `EventFilter/CSCRawToDigi/src/CSCComparatorData.cc` 73 `for (int tbin = 0; tbin < ntbins_ - 2; ++tbin)`, 79-80 "we
  have a hit. The next two time samples are the other two bits in the triad"; 210 and 288 `tbin < ntbins_ - 2` in the
  other accessors.
- X section 4: comparators written 77, unpacked 76, identical 76, missing 1 (time bin 10); "time bins of the comparators
  written by the rule: 2..10, unpacked: 2..9". With the last bin unpacked 9 = ntbins - 3, the board reads 12 bins.

### Ledger and display

- Table 13.3 (`tab:13_ledger`): L sections 1-3; 1389 = 766 + 623; 21 456 = 9072 + 6768 + 2160 + 3456; 10 542 = 2518 +
  4557 + 11 + 3456; 40 and 27 crystals above 1 GeV (6 + 34, 6 + 21): R section 2.
- 35 %, 76.0 GeV, 232.7 GeV in 10 767 crystals, 94.9 / 112.9 (93.4 EE) / 24.9 GeV: the derived block.
- 60 collisions: the Poisson mean of the mixing (chapter 10). The jet energy corrections: chapter 24.
- Figure 13.5: `13_FED/out/digiAnalyzer_13_FED_etaphi_run1_event1.png`; what it draws is counted in
  `digiAnalyzer_13_FED.log` (EB 766, EE 623, ES 18 287, HB 2518, HE 4557, HO 11, HF 3456, the muon digis held; total
  478 493); the b-jet circle at (-1.6, -2.1) and the HF: chapter 11.

### Moved, condensed or dropped from the V1 chapter

- The V1 sections "The readout, subdetector by subdetector" (13.3.1-13.3.8) became the six steps: the accept and the
  tracker into Step 1 (with a schematic of the strip algorithm, figure 13.2), the ECAL into Step 2 (a second worked
  crystal and figure 13.3 added), the preshower and HCAL into Step 3, the muons into Step 4, DIGI2RAW into Step 5, the
  round trip into Step 6. "What the year changed" (13.3.8) was split into the "What 2025 changed" sentences of Steps 1-5.
- Removed tables and figures: "The readout at a glance" (`tab:13_glance`), "What the readout keeps, subdetector by
  subdetector" (`tab:13_readout`, the same numbers as the ledger), "The packers of DIGI2RAW" (`tab:13_packers`, merged
  into `tab:13_raw` as a column), the bar chart of the raw event (`fig:13_raw`, the same numbers as `tab:13_raw`). The
  long chain figure `fig:13_chain` is replaced by the six-step figure under the same label. Kept labels:
  `ch:13_FED`, `tab:13_raw`, `fig:13_display` (used by chapter 14), `fig:13_ecal`, `tab:13_muon`, `tab:13_ledger`,
  `sec:13_accept`, `sec:13_ecal`, `sec:13_esh`, `sec:13_muon`, `sec:13_raw`, `sec:13_roundtrip`; removed:
  `sec:13_ingredients`, `sec:13_tracker`, `sec:13_year`, `tab:13_glance`, `tab:13_readout`, `tab:13_packers`,
  `fig:13_raw`; new: `fig:13_stripzs`, `fig:13_fir`.
- "Open problems for Phase-2" went into the red blocks: the tracker/HGCAL/MTD packers (Step 5, now with the effective
  Phase-2 task), the Phase-2 selective readout (Step 2), the CSC rule (Step 4, now with the three formats of the
  packer). The `phase2_ecal_devel` removal of the ECAL, preshower, CSC and Level-1 packers is a sentence of the Step 2
  red block. The RPC problem of V1 ("removed in Phase-2, and in Run 3 nothing reads it back") became the Step 5 yellow
  block (the missing track-finder links, the cause) and a sentence of Step 6; the Phase-2 RPC packer removal is a
  sentence of the Step 5 red block.
- Dropped from V1's Phase-2 problems after verification: "the HCAL zero suppression reads `HcalZSThresholds_v3.0_mc`,
  inserted on 23 July 2015": the tag is in the Phase-2 global tag, but under `hcalHardcodeConditions` the Phase-2 DIGI
  prefers the hard-coded conditions, ZS thresholds included (chapter 11, Step 5 red, which already says it); the
  premixing remark (`UseFullReadout = True`, `markAndPass`, no preshower ZS under `premix_stage1`) is a design choice of
  the premixed libraries, whose readout runs in stage 2, not a problem.
- Dropped as not verified here: "Five Level-1 track segments of the CSC were made in chapter 12, none in the accepted
  crossing" (a chapter-12 number) and the reason given for the wide readout windows.
- New yellow blocks (not in V1): the 2009 strip cabling (Step 1), the threshold in ADC counts (Step 2), the HCAL levels
  of the python (Step 3), the missing track-finder links (Step 5), the late CSC comparator (Step 6; in V1 a sentence of
  13.3.7).
- Corrected against V1:
  - "without the selective readout its 75 848 frames would take close to 3 MB": 24 bytes per crystal
    (`TowerBlockFormatter.cc` 109-117) make 1777.7 kB (V1 multiplied by the 39.3 bytes per written frame, which include
    the headers, SR flags and primitives shared by few frames).
  - "113.0 GeV in crystals with 0.1 to 1 GeV": 112.9 GeV (the derived block; the sum 94.9 + 112.9 + 24.9 = 232.7).
  - "the HF has no threshold (HFlevel -9999)" and "HF none": the python level is not used; the payload gives every HF
    channel -9999 (Step 3 yellow).
  - The V1 companion listed "`FEDRawDataCollection` of each packer" in the output file: only `rawDataCollector` is kept.
  - The muon readout and the GEM: "the GEM chambers ... the 39 in the window become 38" is kept; "the RPC hits reach the
    reconstruction ... while the legacy packer still writes its three FEDs" is kept and completed (Step 6).
- The open items of the migration: (1) 44 vs 47 CSC chambers: both right, 44 folds ME1/1a onto ME1/1 as the packer does,
  47 counts the two halves of ME+1/1/4, ME+1/1/5 and ME-1/1/19 apart (Step 4 block; the same for the wires, 36 vs 41,
  which chapter 11 quotes as 41). (2) The barrel threshold 0.2275 -> 0.3325 GeV: verified in the two payloads (SR block
  of Step 2) and in C; it is in Step 2.
