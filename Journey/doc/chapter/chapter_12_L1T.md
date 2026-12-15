# [E0] Chapter 12, L1T: technical companion

The technical companion of `doc/chapter/chapter_12_L1T.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6), the conditions are
read with `conddb` from the global tags of the release.

What is new and explained here: the step `-s L1` and the emulator it runs, `SimL1Emulator`
(`L1Trigger/Configuration/python/SimL1Emulator_cff.py`); the function `triggerPrimitives` of
`python/digiReadout_cff.py`, which makes the calorimeter trigger primitives in front of it; the analyzers
`L1TCaloAnalyzer`, `L1TMuonAnalyzer`, `L1TGlobalAnalyzer` (`plugins/`, the tower grid and page layout shared in
`plugins/L1TDisplay.h`, configuration `common/l1tAnalyzer_cfg.py`) and `TrigPrimAnalyzer` (`plugins/TrigPrimAnalyzer.cc`,
`common/trigPrimAnalyzer_cfg.py`); the scripts `common/trigPrimLedger.py`, `common/l1tSettings.py`, `common/l1tTruth.py`,
`common/l1tLedger.py` and `12_L1T/yearCompare_12_L1T.py`. Explained elsewhere and only pointed to: `--era`,
`--conditions` and `--geometry` in `chapter_08_PU.md`; `--filein`, `--datatier`, `--eventcontent FEVTDEBUG`,
`--customise_commands`, `eventsToProcess`, the function `frontEnd` and `common/digiThresholds.py` in
`chapter_11_DIGI.md`; the mixing of the sixteen crossings in `chapter_10_SIM.md`.

From this chapter on only the mixed event is followed (Rule H): what the chapter says about the signal alone comes
from the truth the file still carries (the `PCaloHit`s of the signal, `mix:MergedTrackTruth`) or is quoted from
chapters 06, 07 and 11. History of the outputs: the chapter was written on the 2024 settings (11 November 2026) and
moved to 2025 (12 November, Rule I); since 21 November 2026 it runs on the sixteen crossings -12..3; since
5 December 2026 the calorimeter primitives are made here and the readout in chapter 13 (FED), with the same modules
and products as before the split (outputs of that version: `test/tmp/out_before_split/12_L1T/`). The last run of
`run_12_L1T.sh` is of 5 December 2026.

## Overview

```mermaid
flowchart LR
  in["11_DIGI/out/step3_DIGI_mixed_11_DIGI.root<br/>the unsuppressed frames, muon digis, truth"] --> drv
  drv["cmsDriver.py step4 -s L1<br/>+ triggerPrimitives of python/digiReadout_cff.py"] --> cfg["12_L1T/step4_L1_12_L1T_cfg.py"]
  cfg --> run["cmsRun: trigPrimTask (step 1), then SimL1Emulator<br/>Layer-1, Layer-2, muon TPs and TFs, uGMT, uGT (steps 2-6)"]
  run --> out["out/step4_L1_12_L1T.root"]
  out --> ana["common/l1tAnalyzer_cfg.py<br/>L1TCaloAnalyzer, L1TMuonAnalyzer, L1TGlobalAnalyzer"] --> pdf["l1t_12_L1T_{calo,muon,global}.pdf<br/>PNG pages, l1t_12_L1T.log"]
  out --> tpa["common/trigPrimAnalyzer_cfg.py<br/>TrigPrimAnalyzer"] --> tpl["trigPrim_12_L1T.pdf/.log"] --> tpled["common/trigPrimLedger.py"] --> tptxt["trigprim_12_L1T.txt"]
  cfg --> set["common/l1tSettings.py, common/digiThresholds.py"] --> settxt["settings_12_L1T.txt, thresholds_12_L1T.txt"]
  out --> tru["common/l1tTruth.py"] --> trutxt["truth_12_L1T.txt"]
  pdf --> led["common/l1tLedger.py"] --> ledtxt["ledger_12_L1T.txt"]
  out --> next["chapter 13 (readout, DIGI2RAW)"]
```

One `cmsDriver.py` command writes the L1 configuration, one `cmsRun` job runs it on the one event, and the analysis
reads the file: one job with the three Level-1 analyzers (the displays and the log of every step), one job with
`TrigPrimAnalyzer` (step 1 against the deposits of the signal), and four scripts that turn the configuration and the
logs into the text files the chapter quotes. The L1 file is the input of chapter 13.

### How to run

    ./12_L1T/run_12_L1T.sh          # the chapter: the L1 job, then the analysis, into 12_L1T/out/
    ./12_L1T/run_12_L1T_2024.sh     # the year comparison (Rule D5): the same on the 2024 settings, into 12_L1T/out2024/

`run_12_L1T.sh` takes `PU=60`, `BUNCHES=-12,3`, `EVENT=1:1:1` and `YEAR=2025` (global tag `auto:phase1_2025_realistic`,
era `Run3_2025`, geometry `DB:Extended`) from `common/jitjet_common.sh` and has one variable of its own, `REUSE=1`
(keep an existing `step4_L1_12_L1T.root`; `REUSE=0` remakes it); the common ones are `RUN=0` (only write the
configuration), `ANALYZE=0` (skip the analysis) and `PNG=0` (no PNG pages). The times of the last run are in
`12_L1T/run_12_L1T.log`: the L1 job 48 s (14:51:29 to 14:52:17), the three Level-1 analyzers 11 s, `TrigPrimAnalyzer`
9 s. `run_12_L1T_2024.sh` is described at the end of this overview.

### The cmsDriver.py command

Copied from the header of the generated configuration (`12_L1T/step4_L1_12_L1T_cfg.py`, "with command line options";
`$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
cmsDriver.py step4 --filein file:$J/test/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended \
  -n -1 -s L1 --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step4_L1_12_L1T.root \
  --customise_commands "from JitJetSW.Journey.digiReadout_cff import triggerPrimitives; process = triggerPrimitives(process)\nprocess.FEVTDEBUGoutput.outputCommands.append('keep *_simCaloStage2Layer1Summary_*_*')\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/12_L1T/step4_L1_12_L1T_cfg.py --no_exec
```

The arguments new in this chapter (the others: `chapter_08_PU.md` for `--conditions`, `--era`, `--geometry`;
`chapter_11_DIGI.md` for `--filein`, `--datatier`, `--eventcontent`, `--customise_commands`, `eventsToProcess`):

| argument | meaning |
|---|---|
| `step4` | the name of the configuration (free; `step3` was the DIGI of chapter 11) |
| `-s L1` | the step: `Configuration/StandardSequences/python/SimL1Emulator_cff.py`, which imports `L1Trigger/Configuration/python/SimL1Emulator_cff.py`, the task `SimL1EmulatorTask` with the 21 modules listed below; in production it runs in the DIGI job (`-s DIGI,L1,DIGI2RAW`) |
| `triggerPrimitives(process)` | `python/digiReadout_cff.py`: loads `ecalTriggerPrimitiveDigis_cff` and `hcaltpdigi_cff` (the two primitive producers of the production DIGI step, with the event-setup producers that Layer-1 needs: `HcalTrigTowerGeometryESProducer`, `CaloTPGTranscoder`, `HcalTPGCoderULUT`), puts the producers in a task `trigPrimTask` on `L1simulation_step`, and keeps the unsuppressed ECAL frames (`keep *_simEcalUnsuppressedDigis_*_*`) that the readout of chapter 13 reads |
| `keep *_simCaloStage2Layer1Summary_*_*` | the CICADA anomaly score (`BXVector<float>`, instance `CICADAScore`) is read by the global trigger inside the job but is not in `FEVTDEBUG`; the line keeps it for `L1TGlobalAnalyzer` |

The modules of the job, in the order of the hardware chain (after `out/settings_12_L1T.txt`, section 1, two per line; the parameter sets
of each are its section 2, the two producers of step 1 its section 3):

```
simEcalTriggerPrimitiveDigis  EcalTrigPrimProducer          simHcalTriggerPrimitiveDigis  HcalTrigPrimDigiProducer   (step 1, trigPrimTask)
simCaloStage2Layer1Digis      L1TCaloLayer1                 simCaloStage2Layer1Summary    L1TCaloSummary_CICADA_vXp1p2   (step 2)
simCaloStage2Digis            L1TStage2Layer2Producer                                                                   (step 3)
simDtTriggerPrimitiveDigis    DTTrigProd                    simCscTriggerPrimitiveDigis   CSCTriggerPrimitivesProducer
simCscTriggerPrimitiveDigisRun3 CSCTriggerPrimitivesProducer simMuonGEMPadDigis           GEMPadDigiProducer
simMuonGEMPadDigiClusters     GEMPadDigiClusterProducer     simTwinMuxDigis               L1TTwinMuxProducer
simBmtfDigis                  L1TMuonBarrelTrackProducer    simKBmtfStubs                 L1TMuonBarrelKalmanStubProducer
simKBmtfDigis                 L1TMuonBarrelKalmanTrackProducer simOmtfDigis               L1TMuonOverlapPhase1TrackProducer
simEmtfDigis                  L1TMuonEndCapTrackProducer    simEmtfShowers                L1TMuonEndCapShowerProducer    (step 4)
simGmtCaloSumDigis            L1TMuonCaloSumProducer        simGmtStage2Digis             L1TMuonProducer
simGmtShowerDigis             L1TMuonShowerProducer                                                                     (step 5)
simGtStage2Digis              L1TGlobalProducer             simGtExtFakeStage2Digis       L1TExtCondProducer
l1tZDCEtSums                  L1TZDCProducer                                                                            (step 6)
```

The schedule is `L1simulation_step`, `endjob_step`, `FEVTDEBUGoutput_step`: the output module writes the event whatever
the trigger decides; the accept is applied by chapter 13. The trigger is configured almost entirely from the global
tag; the L1 records of `150X_mcRun3_2025_realistic_v1`:

    conddb list 150X_mcRun3_2025_realistic_v1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(L1T|EcalTPG|HcalTP|HcalLut|HcalRespCorrs)' | awk '{print $1, $3}'

prints (the 19 `EcalTPG*` lines shortened to their count)

```
EcalTPG*Rcd: 19 records (9 tagged 2025, 7 2018_mc, 3 without a year)
HcalLutMetadataRcd HcalLutMetadata_2019_v1.0_mc
HcalRespCorrsRcd HcalRespCorrs_2025_MOY_v3_mc
HcalTPChannelParametersRcd HcalTPChannelParameters_2024_v2.0_mc
HcalTPParametersRcd HcalTPParameters_2019_v1.0_mc
L1TCaloParamsO2ORcd L1TCaloParams_static_CMSSW_9_2_10_2017_v1_8_2_updateHFSF_v6MET
L1TCaloParamsRcd L1TCaloParams_static_2024_v0_1_mc
L1TGlobalPrescalesVetosFractRcd L1TGlobalPrescalesVetosFract_passThrough_mc
L1TGlobalPrescalesVetosRcd L1TGlobalPrescalesVetos_passThrough_mc
L1TMuonBarrelParamsRcd L1TMuonBarrelParams_Stage2v1_2018_mc
L1TMuonEndCapForestRcd L1TMuonEndCapForest_v9_Run3_2023_mc
L1TMuonEndCapParamsRcd L1TMuonEndCapParams_Run3_2023_mc
L1TMuonGlobalParamsRcd L1TMuonGlobalParams_Stage2v0_2024_mc_v1
L1TMuonOverlapParamsRcd L1TMuonOverlapParams_static_2023_mc
L1TUtmTriggerMenuRcd L1Menu_Collisions2025_v1_0_0_xml
L1TriggerKeyListRcd L1TriggerKeyList_STARTUP_v3
L1TriggerKeyRcd L1TriggerKey_STARTUP_v3
```

(`L1TCaloParamsO2ORcd` is the prototype that Layer-2 compares the `L1TCaloParamsRcd` payload with; it has fewer nodes,
so the payload is used: "The numbers", Step 3, yellow.)

### The cmsRun jobs

```bash
cd 12_L1T/out
cmsRun ../step4_L1_12_L1T_cfg.py > step4_L1_12_L1T.log 2>&1
label="bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3"
cmsRun ../../common/l1tAnalyzer_cfg.py inputFiles=file:step4_L1_12_L1T.root maxEvents=1 eventsToProcess=1:1:1 \
  globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended pdfPrefix=l1t_12_L1T savePNG=1 \
  sampleLabel="chapter 12: the Level-1 trigger of 2025|$label" > l1t_12_L1T.log 2>&1
cmsRun ../../common/trigPrimAnalyzer_cfg.py inputFiles=file:step4_L1_12_L1T.root maxEvents=1 eventsToProcess=1:1:1 \
  globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended pdfFile=trigPrim_12_L1T.pdf \
  pngPrefix=trigPrim_12_L1T savePNG=1 mixed=1 sampleLabel="chapter 12, step 1: the trigger primitives|$label" > trigPrim_12_L1T.log 2>&1
python3 ../../common/trigPrimLedger.py . 12_L1T > trigprim_12_L1T.txt
python3 ../../common/digiThresholds.py ../step4_L1_12_L1T_cfg.py > thresholds_12_L1T.txt
python3 ../../common/l1tSettings.py ../step4_L1_12_L1T_cfg.py > settings_12_L1T.txt
python3 ../../common/l1tTruth.py . 12_L1T > truth_12_L1T.txt
python3 ../../common/l1tLedger.py . 12_L1T > ledger_12_L1T.txt
```

`l1tAnalyzer_cfg.py` runs the three analyzers one after the other (each opens and closes its own PDF in its
`analyze()`, since ROOT has one global PDF); it loads `hcaltpdigi_cff` like the L1 job, for the scale of the HCAL
primitives, and the geometry for the DT chambers. Its options besides those of the command: `jetPtMin=30` (the
`ak4GenJets` drawn as magenta circles), `genMuonPtMin=1`, `zoomJets=2` (the leading L1 jets drawn tower by tower),
`zMax=256` (top of the colour scale, GeV). `TrigPrimAnalyzer` decodes the sample of interest of every primitive to GeV
(ECAL `compressedEt() x 0.5`, HCAL through the `CaloTPGTranscoder`), sums the `PCaloHit`s `g4SimHits:EcalHitsEB/EE` of
the signal per trigger tower as E / cosh(eta) (`EcalTrigTowerConstituentsMap`), and prints the stored time samples and
the trigger-tower flags; with `mixed=1` it knows that only the signal's hits are in the file. The scripts:
`trigPrimLedger.py` puts its log in six sections, `l1tSettings.py` prints every parameter of every module of the
configuration, `l1tTruth.py` the `TrackingParticle`s behind every L1 muon (none here), `l1tLedger.py` the six sections
of the ledger from `l1t_12_L1T.log`. The PNG pages used by the chapter:

| page (`out/`) | figure |
|---|---|
| `l1t_12_L1T_calo_ecaltp_run1_event1.png`, `_calo_hcaltp_` | 12.2, step 1 on the tower grid |
| `l1t_12_L1T_calo_jet2_ecaltp_run1_event1.png`, `_jet2_hcaltp_` | 12.3, the b jet tower by tower (L1 jet 2) |
| `l1t_12_L1T_calo_jet1_hcaltp_run1_event1.png`, `_jet1_layer1_` | 12.5, step 2 on the bbar jet in the HF (L1 jet 1) |
| `l1t_12_L1T_calo_layer2_run1_event1.png` | 12.6, the towers and the four jets |
| `l1t_12_L1T_calo_jet2_layer1_run1_event1.png` | 12.7, the b jet as the firmware sees it |
| `l1t_12_L1T_muon_etaphi_run1_event1.png`, `_muon_rz_` | 12.8, steps 4 and 5 |
| `l1t_12_L1T_global.pdf`, page 2 | 12.9, the ladders of the menu |
| `l1t_12_L1T_global_objects_run1_event1.png` | 12.11, the event as the global trigger receives it |

The PNG pages are cropped in the .tex (`trim=0 0 475 0`) to drop the text panel on their right; figures 12.1 (the
chain), 12.4 (the rings, drawn from `ledger_12_L1T.txt`, section 2) and 12.10 (the funnel) are TikZ.

### The 2024 comparison run (Rule D5)

`./12_L1T/run_12_L1T_2024.sh` (variables `REUSE=1`, `ANALYZE=1`) writes four configurations next to the script and
its outputs into `12_L1T/out2024/`:

| configuration | what it is |
|---|---|
| `step3_DIGI_mixed_2024_12_L1T_cfg.py` | the mixed DIGI of chapter 11 (same playback of the chapter-10 mixing) with `--conditions auto:phase1_2024_realistic --era Run3_2024` -> `out2024/step3_DIGI_mixed_11_DIGI.root` (also read by `run_11_DIGI_2024.sh`) |
| `step4_L1_2024_12_L1T_cfg.py` | the L1 step of this chapter, the same three customise lines, on that file -> `out2024/step4_L1_12_L1T.root` (read by `run_13_FED_2024.sh`) |
| `step4_CICADA_input2024_v2p2p0_12_L1T_cfg.py`, `step4_CICADA_input2025_v2p1p2_12_L1T_cfg.py` | the L1 step on each year's input with the CICADA model of the other year (`process.simCaloStage2Layer1Summary.CICADAModelVersion`) |

then the same analyzers and scripts, and `12_L1T/yearCompare_12_L1T.py` -> `out2024/compare_12_L1T.txt`: (1) the
ledger lines that differ, (2) the ECAL primitives by tower ring, (3) the algorithms that fire, (4) the CICADA scores,
(5) the ECAL conditions by tower ring (`conddb dump` of the payloads of the two global tags), (6) the menus and the
fired algorithms classified. The settings that differ and the numbers are in "The numbers", "The 2024 and the 2025
settings".

## Step 1: the calorimeter trigger primitives

```mermaid
flowchart LR
  eb["simEcalUnsuppressedDigis<br/>EB, EE frames (chapter 11)"] --> etp["simEcalTriggerPrimitiveDigis<br/>EcalTrigPrimProducer<br/>SimCalorimetry/EcalTrigPrimProducers"]
  ecalc["19 EcalTPG*Rcd payloads<br/>(linearisation, weights, LUT, ...)"] --> etp
  hb["simHcalUnsuppressedDigis<br/>QIE11 HB/HE, QIE10 HF frames"] --> htp["simHcalTriggerPrimitiveDigis<br/>HcalTrigPrimDigiProducer<br/>SimCalorimetry/HcalTrigPrimProducers"]
  hcalc["HcalTPGCoderULUT, HcalTPChannelParameters,<br/>HcalRespCorrs (LUTrespcorrgain)"] --> htp
  etp --> l1["simCaloStage2Layer1Digis (step 2)"]
  htp --> l1
  etp --> sr["ttFlag: the selective readout of chapter 13"]
```

### The commands

The two producers are not in `SimL1Emulator`: `triggerPrimitives(process)` loads
`SimCalorimetry/EcalTrigPrimProducers/python/ecalTriggerPrimitiveDigis_cff.py` and
`SimCalorimetry/HcalTrigPrimProducers/python/hcaltpdigi_cff.py` and puts them in `trigPrimTask`, which runs when Layer-1
asks for their products. Their parameters (`out/thresholds_12_L1T.txt`, section 1; `out/settings_12_L1T.txt`,
section 3, lines 885-1036): ECAL `Label = simEcalUnsuppressedDigis`, `binOfMaximum = 6`
(`ecalTriggerPrimitiveDigis_cfi.py`, line 10); HCAL `inputLabel = simHcalUnsuppressedDigis` (`hcaltpdigi_cfi.py`, lines 114-117), `PeakFinderAlgorithm = 2`
(line 124), the HF with 2 samples and 1 presample under `run2_HF_2017` (lines 135-136), the last
modifiers `run3_HB` (line 140) and `run3_common` (line 143). Everything else is in the payloads of the global tag.
Production stores the primitives (`keep *_simEcalTriggerPrimitiveDigis_*_*`, `keep *_simHcalTriggerPrimitiveDigis_*_*`
in `SimCalorimetry/Configuration/python/SimCalorimetry_EventContent_cff.py`) and not the unsuppressed ECAL frames,
which is why chapter 11 keeps them (`frontEnd`) and this job makes the primitives.

### Our analysis code

`L1TCaloAnalyzer` draws the primitives on the 82 x 72 tower grid (`_calo_ecaltp`, `_calo_hcaltp`; an HF primitive over
the 2 or 4 towers it covers) and, for each of the two leading L1 jets, the 17 x 17 towers around the seed
(`_calo_jet<N>_ecaltp`, `_jet<N>_hcaltp`); its log lines `TP ECAL:` and `TP HCAL:` count them. `TrigPrimAnalyzer` and
`trigPrimLedger.py` give `trigprim_12_L1T.txt` (sections: 1 the primitives, 2 the time samples, 3 the trigger-tower
flags, 4 the primitives against the deposits of the signal, 5 the two generator jets, 6 the largest primitives).

The response of the ECAL primitive to a pulse of another bunch crossing (the grey box "Why sixteen crossings of pileup
add little to the ECAL" and the red box on the Phase-2 barrel). The script reads the pulse shape and the weights from
the global tag, builds the dense pulse as `SimCalorimetry/EcalSimAlgos/src/EcalShapeBase.cc` does (10 bins per ns,
quadratic interpolation), decodes the 7-bit signed weights as `EcalFenixAmplitudeFilter.cc` (line 108), and places
sample i of a pulse of crossing b at 25 (i - 6) - 25 b ns from its maximum (`binOfMaximum = 6`); the weights act on
samples 3 to 7. An optional argument names another weight tag (`EcalTPGWeightIdMap_beamv5_startup_mc` of the Phase-2
global tag gives the same group 0):

    python3 - <<'EOF'
    # ECAL trigger primitive: response to a pulse of bunch crossing b, relative to an in-time pulse
    import subprocess, re, sys
    def dump(tag):
        lst = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout)
        h = [l.split()[3] for l in lst.splitlines() if len(l.split()) > 3 and re.fullmatch('[0-9a-f]{40}', l.split()[3])][-1]
        return subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
    xml = dump('EcalSimPulseShapePhaseI')
    dt = float(re.search(r'<time-interval>(.*?)</time-interval>', xml).group(1))
    shape = [float(x) for x in re.findall(r'<item>(.*?)</item>', re.search(r'<barrel-shape>(.*?)</barrel-shape>', xml, re.S).group(1))]
    mx = max(shape); shape = [v / mx for v in shape]
    # the dense array of SimCalorimetry/EcalSimAlgos/src/EcalShapeBase.cc: 10 bins per time interval, quadratic interpolation
    dense = []
    for d in range(10 * len(shape)):
        xb = (d + 0.5) * dt / 10; ib = d // 10
        if ib == 0 or ib == len(shape) - 1:
            dense.append(shape[ib]); continue
        x = xb - (ib + 0.5) * dt; f1, f2, f3 = shape[ib - 1], shape[ib], shape[ib + 1]
        dense.append(f2 + (f3 - f1) / (2 * dt) * x + ((f1 + f3) / 2 - f2) / dt ** 2 * x * x)
    imax = max(range(len(dense)), key=lambda d: dense[d])
    def s(t):  # t in ns from the maximum of the pulse
        d = imax + int(round(t * 10 / dt))
        return dense[d] if 0 <= d < len(dense) else 0.0
    wtag = sys.argv[1] if len(sys.argv) > 1 else 'EcalTPGWeightIdMap_2018_mc'
    wxml = dump(wtag)
    print(wtag)
    groups = {}
    for g, body in re.findall(r'<first>(\d+)</first>\s*<second[^>]*>(.*?)</second>', wxml, re.S):
        ws = [int(v) for v in re.findall(r'<w\d->(\d+)</w\d->', body)]
        groups[int(g)] = [(w - 128 if w & 0x40 else w) / 64. for w in ws]   # EcalFenixAmplitudeFilter.cc line 108
    gxml = dump('EcalTPGWeightGroup_2018_mc')   # keys: EcalTriggerElectronicsId of the strip; TCC 37-72 = barrel
    use = {}
    for k, g in re.findall(r'<first>(\d+)</first>\s*<second>(\d+)</second>', gxml):
        use.setdefault(int(g), []).append('EB' if 37 <= int(k) >> 13 <= 72 else 'EE')
    print('EcalTPGWeightGroup_2018_mc: ' + ', '.join('group %d: %d EB and %d EE strips' % (g, u.count('EB'), u.count('EE')) for g, u in sorted(use.items())))
    print('pulse shape EcalSimPulseShapePhaseI (barrel), %d points every %.1f ns; maximum at %.1f ns' % (len(shape), dt, imax * dt / 10))
    for g, w in sorted(groups.items()):
        print('weight group %d: %s (sum %.3f) on samples 3..7' % (g, ' '.join('%.3f' % x for x in w), sum(w)))
        if g != 0: continue   # the response below uses the barrel pulse shape: group 0, the barrel strips
        # sample i (1..10) of a pulse of crossing b sits at 25*(i-6) - 25*b ns from its maximum (binOfMaximum = 6)
        amp = lambda b: sum(w[k] * s(25. * (3 + k - 6) - 25. * b) for k in range(5))
        r = {b: amp(b) / amp(0) for b in range(-12, 4)}
        print('  response by crossing: ' + ' '.join('%d:%+.3f' % (b, r[b]) for b in sorted(r)))
        early = sum(r[b] for b in range(-12, 0)); late = sum(r[b] for b in range(1, 4))
        print('  sum bx -12..-1 %+.3f, bx +1..+3 %+.3f; uniform pileup in bx -12..3: %.3f, in bx -3..3: %.3f, in bx -1..1: %.3f'
              % (early, late, 1 + early + late, sum(r[b] for b in range(-3, 4)), sum(r[b] for b in range(-1, 2))))
    EOF

prints

```
EcalTPGWeightIdMap_2018_mc
EcalTPGWeightGroup_2018_mc: group 0: 12240 EB and 0 EE strips, group 1: 0 EB and 2936 EE strips
pulse shape EcalSimPulseShapePhaseI (barrel), 500 points every 1.0 ns; maximum at 135.2 ns
weight group 0: -0.562 -0.547 0.250 0.484 0.375 (sum 0.000) on samples 3..7
  response by crossing: -12:-0.027 -11:-0.040 -10:-0.058 -9:-0.085 -8:-0.124 -7:-0.184 -6:-0.276 -5:-0.396 -4:-0.512 -3:-0.531 -2:-0.256 -1:+0.502 0:+1.000 1:+0.749 2:+0.294 3:+0.005
  sum bx -12..-1 -1.989, bx +1..+3 +1.048; uniform pileup in bx -12..3: 0.060, in bx -3..3: 1.764, in bx -1..1: 2.252
weight group 1: -0.656 -0.516 0.250 0.516 0.406 (sum 0.000) on samples 3..7
```

The HCAL weight of the primitive (`HcalTriggerPrimitiveAlgo.cc`, line 536: `((sampleTS << 8) - sampleTSminus1 *
theWeight) / 256`) is `auxi1` of the trigger-tower container of `HcalTPChannelParameters`, by |ieta|
(`HcalTrigTowerDetId::ietaAbs`, `DataFormats/HcalDetId/interface/HcalTrigTowerDetId.h`, line 52):

    python3 - <<'EOF'
    # The HCAL primitive weight (HcalTriggerPrimitiveAlgo.cc, line 536: (sampleTS << 8) - sampleTSminus1 x weight, / 256) per |ieta|,
    # from auxi1 of the trigger-tower container of the HcalTPChannelParameters payloads of the 2025 and the 2024 global tags
    import re, subprocess, collections
    def dump(tag):
        lst = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout)
        h = [l.split()[3] for l in lst.splitlines() if len(l.split()) > 3 and re.fullmatch('[0-9a-f]{40}', l.split()[3])][-1]
        return h, subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
    for tag in ('HcalTPChannelParameters_2024_v2.0_mc', 'HcalTPChannelParameters_2022_v1.1_mc'):
        h, xml = dump(tag)
        ht = re.search(r'<HTcontainer.*?</HTcontainer>', xml, re.S).group(0)
        w = collections.defaultdict(collections.Counter)
        for i, a in re.findall(r'<id->(\d+)</id->.*?<auxi1->(\d+)</auxi1->', ht, re.S):
            w[(int(i) >> 7) & 0x3F][int(a)] += 1          # HcalTrigTowerDetId::ietaAbs (DataFormats/HcalDetId, line 52)
        runs = []
        for a in sorted(k for k in w if k):   # the entries whose ietaAbs is 0 (weight 0) are left out
            txt = ' '.join('%d x%d' % (v, n) for v, n in sorted(w[a].items()))
            if runs and runs[-1][2] == txt: runs[-1][1] = a
            else: runs.append([a, a, txt])
        print('%s (%s...): %s' % (tag, h[:8], '; '.join('|ieta| %d-%d: %s' % tuple(r) for r in runs)))
    EOF

prints

```
HcalTPChannelParameters_2024_v2.0_mc (a36417cd...): |ieta| 1-20: 120 x144; |ieta| 21-28: 110 x144
HcalTPChannelParameters_2022_v1.1_mc (52f6186d...): |ieta| 1-20: 120 x144; |ieta| 21-28: 110 x144
```

## Step 2: calorimeter Layer-1

```mermaid
flowchart LR
  etp["simEcalTriggerPrimitiveDigis"] --> l1["simCaloStage2Layer1Digis<br/>L1TCaloLayer1 (UCTLayer1 ... UCTTower)<br/>L1Trigger/L1TCaloLayer1"]
  htp["simHcalTriggerPrimitiveDigis"] --> l1
  cp["L1TCaloParamsRcd: L1TCaloParams_static_2024_v0_1_mc<br/>layer1ECal/HCal/HFScaleFactors"] --> l1
  tr["CaloTPGTranscoder (HCAL scale)"] --> l1
  l1 --> tow["BXVector of l1t::CaloTower (5760 tower words)<br/>vector of L1CaloRegion"]
  l1 --> sum["simCaloStage2Layer1Summary<br/>L1TCaloSummary_CICADA_vXp1p2<br/>CICADAScore"]
  tow --> l2["simCaloStage2Digis (step 3)"]
```

### The commands

Nothing new on the command line. The parameters of `simCaloStage2Layer1Digis` (`out/settings_12_L1T.txt`, lines 29-42)
are the input labels and switches; the scale factors come from `L1TCaloParamsRcd` and are printed by the analyzer
(`caloParams layer1...` lines of `out/l1t_12_L1T.log`). The emulator reads only the crossing of the event
(`L1Trigger/L1TCaloLayer1/plugins/L1TCaloLayer1.cc`, line 245); the lookup tables are built in
`L1Trigger/L1TCaloLayer1/src/L1TCaloLayer1FetchLUTs.cc` (the HF halving at line 341). `simCaloStage2Layer1Summary` runs
the CICADA model `CICADAModel_v2p2p0` (`settings_12_L1T.txt`, line 44; set by `stage2L1Trigger_2025`).

### Our analysis code

`L1TCaloAnalyzer` draws the towers (`_calo_layer1`, and around each leading jet `_calo_jet<N>_layer1`) and prints the
ten largest towers with their 16-bit word (`Layer1 top tower` lines: `et`, `ecalTP`, `hcalTP`, `calibratedEm`,
`calibratedHad` in GeV; `tower word: et=... ratio=... flags=...` in counts, `flags` being bits 12-15 of the word).
`l1tLedger.py` puts them, with the in/out sums by detector, in section 1 of `ledger_12_L1T.txt`, and the ring-by-ring
sums from which figure 12.4 is drawn in section 2 (one grey bar per ring for ecalTP + hcalTP, one coloured bar for
layer1; 0.176 cm per ring, 0.026 cm per GeV).

## Step 3: calorimeter Layer-2

```mermaid
flowchart LR
  tow["simCaloStage2Layer1Digis<br/>5760 tower words"] --> l2["simCaloStage2Digis<br/>L1TStage2Layer2Producer<br/>L1Trigger/L1TCalorimeter"]
  cp["L1TCaloParamsRcd (2024_v0_1, 52 nodes)<br/>vs prototype L1TCaloParamsO2ORcd (42 nodes)"] --> l2
  l2 --> fw["Stage2Layer2JetAlgorithmFirmwareImp1<br/>EGamma, Tau, EtSum, JetSum ...FirmwareImp1"]
  fw --> out["BXVector of l1t::Jet, EGamma, Tau, EtSum<br/>(and the MP instances)"]
  out --> ugt["simGtStage2Digis (step 6)"]
```

### The commands

Nothing new on the command line. `simCaloStage2Digis` has `firmware` and `useStaticConfig = False`
(`out/settings_12_L1T.txt`, lines 149-153): it takes the `L1TCaloParamsRcd` payload unless it has fewer nodes than the
prototype of `L1TCaloParamsO2ORcd` (`L1Trigger/L1TCalorimeter/plugins/L1TStage2Layer2Producer.cc`, lines 263-279);
the payload has 52 nodes, the prototype 42, so the payload is used (Step 3, yellow, in "The numbers"). The jet
algorithm: the seed and window in `Stage2Layer2JetAlgorithmFirmwareImp1.cc`, the choice of pileup subtraction at
lines 172-175, the calibration at lines 713-728.

### Our analysis code

`L1TCaloAnalyzer` prints for every jet the `L1Jet` line: the emulator's `seedEt`, `rawEt` (the 9 x 9 window), `puEt`,
the ratio `calibration = et / (rawEt - puEt)`, the primitives and towers of the window, the nine phi rings with
`recomputedPu` (the estimate recomputed from the towers: equal to `puEt` for the four jets) and the distance to the
nearest generator jet; then the e/gamma, tau and sum lines. `l1tLedger.py` makes sections 3 and 4 of
`ledger_12_L1T.txt` from them. Pages: `_calo_layer2` (the windows and rings on the towers), `_calo_jet<N>_layer1`.

The jet calibration by hand: the lookup table of the payload, addressed as the firmware does, against the 2025 tables
of the release (the pitfall of the step). The script reads the payload with `conddb`, the LUT files from the data
package of the release, and the `L1Jet` lines of the log:

    python3 - <<'EOF'
    # The Layer-2 jet calibration of our four jets: the payload of the 2025 global tag against the 2025 LUTs of the release
    import subprocess, re, os
    import xml.etree.ElementTree as ET
    def payload(tag):
        lst = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout)
        h = [l.split()[3] for l in lst.splitlines() if len(l.split()) > 3 and re.fullmatch('[0-9a-f]{40}', l.split()[3])][-1]
        return h, ET.fromstring(subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout.encode())
    h, root = payload('L1TCaloParams_static_2024_v0_1_mc')
    nodes = root.find('.//pnode-').findall('item')
    def lut(i):   # CaloParamsHelper.h: jetPUS = 11, jetCalibration = 12, jetCompressEta = 20, jetCompressPt = 21, jetPUSUsePhiRingFlag = 47
        l = nodes[i].find('LUT-')
        return [int(x.text) for x in l.find('data-').findall('item')], int(l.findtext('nrBitsData-'))
    print('payload L1TCaloParams_static_2024_v0_1_mc (%s): %d nodes; jetPUS type "%s", jetPUSUsePhiRing %s; jet calibration "%s", LUT of %d entries'
          % (h, len(nodes), nodes[11].findtext('type-'), nodes[47].find('uparams-').findtext('item'), nodes[12].findtext('type-'), len(lut(12)[0])))
    D = os.environ['CMSSW_RELEASE_BASE'] + '/external/' + os.environ['SCRAM_ARCH'] + '/data/L1Trigger/L1TCalorimeter/data/'
    def readlut(f):
        v = {}
        for line in open(D + f):
            w = line.split('#')[0].split()
            if len(w) >= 2: v[int(w[0])] = int(w[1])
        return [v[i] for i in sorted(v)]
    pay = {'pt': lut(21), 'eta': lut(20), 'cal': lut(12)[0]}
    for f in ('lut_pt_compress_2017v1.txt', 'lut_eta_compress_2017v1.txt'):
        print('%-32s equal to the payload: %s' % (f, readlut(f) == pay['pt' if '_pt_' in f else 'eta'][0]))
    new = {'pt': (readlut('lut_pt_compress_2025v0.txt'), 6), 'eta': (readlut('lut_eta_compress_2025v0.txt'), 6),
           'cal': readlut('lut_calib_2025v0_HCALcMarchForiEtaleq28_ConservativeZS_L1NanoPUS_v2.txt')}
    print('2025v0 LUTs (caloParams_2025_v0_2_cfi.py, lines 44-46): calibration LUT of %d entries' % len(new['cal']))
    def calib(hw, ieta, L):   # Stage2Layer2JetAlgorithmFirmwareImp1.cc, lines 713-728
        a = abs(ieta); mpeta = a - 1 if a > 29 else a                       # CaloTools::mpEta
        ptBin = L['pt'][0][min(hw, 0x1FF) >> 1]; etaBin = L['eta'][0][mpeta]
        v = L['cal'][(etaBin << L['pt'][1]) | ptBin]
        mult = v & 0x3ff; add = (v >> 10) & 0xff; add = add - 256 if add > 127 else add
        return (((hw * mult) >> 9) + add) * 0.5, mult / 512., add * 0.5
    log = open('12_L1T/out/l1t_12_L1T.log').read()
    for m in re.finditer(r'L1Jet (\d): et=([\d.]+) eta=(\S+) .*? ieta=(-?\d+) .*?rawMinusPu=([\d.]+)', log):
        n, et, eta, ieta, rmp = m.group(1), float(m.group(2)), m.group(3), int(m.group(4)), float(m.group(5))
        hw = int(round(rmp / 0.5))
        e1, m1, c1 = calib(hw, ieta, pay); e2, m2, c2 = calib(hw, ieta, new)
        print('L1Jet %s ieta %3d: window - pileup %5.1f GeV = %3d counts | emulator %5.1f | payload LUT %5.1f (x%.3f %+.1f) | 2025v0 LUT %5.1f (x%.3f %+.1f)'
              % (n, ieta, rmp, hw, et, e1, m1, c1, e2, m2, c2))
    EOF

prints

```
payload L1TCaloParams_static_2024_v0_1_mc (9dd37deb698548abcb649d414742ad2f45d941cb): 52 nodes; jetPUS type "ChunkyDonut", jetPUSUsePhiRing 1; jet calibration "LUT", LUT of 2048 entries
lut_pt_compress_2017v1.txt       equal to the payload: True
lut_eta_compress_2017v1.txt      equal to the payload: True
2025v0 LUTs (caloParams_2025_v0_2_cfi.py, lines 44-46): calibration LUT of 4096 entries
L1Jet 0 ieta -34: window - pileup 116.5 GeV = 233 counts | emulator 122.5 | payload LUT 122.5 (x1.055 +0.0) | 2025v0 LUT 146.5 (x1.260 +0.0)
L1Jet 1 ieta -18: window - pileup  43.0 GeV =  86 counts | emulator  93.5 | payload LUT  93.5 (x1.998 +8.0) | 2025v0 LUT 100.5 (x1.998 +15.0)
L1Jet 2 ieta   8: window - pileup  16.0 GeV =  32 counts | emulator  39.0 | payload LUT  39.0 (x1.998 +7.5) | 2025v0 LUT  42.5 (x1.998 +11.0)
L1Jet 3 ieta   5: window - pileup  10.5 GeV =  21 counts | emulator  28.0 | payload LUT  28.0 (x1.998 +7.5) | 2025v0 LUT  30.5 (x1.998 +10.0)
```

The trigger-tower flags of the ECAL primitives and the seed towers of the two pileup jets (FWLite):

    python3 - <<'EOF'
    # The ECAL primitives flagged mid (1) or high (3) interest, and the Layer-1 tower of the seeds of the two pileup jets
    import ROOT
    from DataFormats.FWLite import Events, Handle
    ev = Events('12_L1T/out/step4_L1_12_L1T.root'); ev.toBegin(); ev.to(0)
    h = Handle('edm::SortedCollection<EcalTriggerPrimitiveDigi,edm::StrictWeakOrdering<EcalTriggerPrimitiveDigi> >'); ev.getByLabel('simEcalTriggerPrimitiveDigis', h)
    for tp in h.product():
        if tp.ttFlag() in (1, 3) or (tp.id().ieta(), tp.id().iphi()) in ((5, 40), (8, 68)):
            print('ECAL TP %s ieta %3d iphi %2d: ET %4.1f GeV ttFlag %d' % ('EB' if tp.id().subDet() == 1 else 'EE',
                  tp.id().ieta(), tp.id().iphi(), 0.5 * tp.compressedEt(), tp.ttFlag()))
    t = Handle('BXVector<l1t::CaloTower>'); ev.getByLabel('simCaloStage2Layer1Digis', t)
    c = t.product()
    for i in range(c.size(0)):
        tw = c.at(0, i)
        if (tw.hwEta(), tw.hwPhi()) in ((5, 40), (8, 68)):
            print('Layer-1 tower ieta %d iphi %d: ET %.1f GeV (ECAL %.1f, HCAL %.1f)' % (tw.hwEta(), tw.hwPhi(), 0.5 * tw.hwPt(), 0.5 * tw.hwEtEm(), 0.5 * tw.hwEtHad()))
    EOF

prints

```
ECAL TP EE ieta -18 iphi 50: ET  3.5 GeV ttFlag 1
ECAL TP EE ieta -19 iphi 48: ET  7.0 GeV ttFlag 3
ECAL TP EE ieta -19 iphi 49: ET  5.0 GeV ttFlag 3
ECAL TP EE ieta -19 iphi 50: ET  5.0 GeV ttFlag 3
ECAL TP EE ieta -26 iphi 40: ET  3.5 GeV ttFlag 1
ECAL TP EE ieta -28 iphi 51: ET  2.0 GeV ttFlag 1
ECAL TP EE ieta -28 iphi 52: ET  2.0 GeV ttFlag 1
ECAL TP EB ieta  -4 iphi 15: ET  2.5 GeV ttFlag 1
ECAL TP EB ieta  -5 iphi 24: ET  2.0 GeV ttFlag 1
ECAL TP EB ieta  -9 iphi 42: ET  2.0 GeV ttFlag 1
ECAL TP EB ieta -16 iphi 63: ET  2.0 GeV ttFlag 1
ECAL TP EB ieta -17 iphi 46: ET  2.5 GeV ttFlag 1
ECAL TP EE ieta  26 iphi 19: ET  2.5 GeV ttFlag 1
ECAL TP EE ieta  26 iphi 72: ET  3.0 GeV ttFlag 1
ECAL TP EB ieta   5 iphi 40: ET  4.5 GeV ttFlag 3
ECAL TP EB ieta   5 iphi 42: ET  3.0 GeV ttFlag 1
ECAL TP EB ieta   6 iphi 41: ET  2.0 GeV ttFlag 1
ECAL TP EB ieta   8 iphi 64: ET  2.0 GeV ttFlag 1
ECAL TP EB ieta   8 iphi 68: ET  0.0 GeV ttFlag 0
ECAL TP EB ieta  11 iphi 27: ET  2.5 GeV ttFlag 1
ECAL TP EB ieta  11 iphi 36: ET  2.5 GeV ttFlag 1
Layer-1 tower ieta 5 iphi 40: ET 5.0 GeV (ECAL 5.0, HCAL 0.0)
Layer-1 tower ieta 8 iphi 68: ET 15.5 GeV (ECAL 0.0, HCAL 15.5)
```

(16 EB and EE towers flagged mid interest, 10 + 6, and 4 high, 1 + 3, as in `trigprim_12_L1T.txt`, section 3; the one
barrel tower flagged high, (5,40), seeds the 28.0 GeV jet.)

## Step 4: muon trigger primitives and track finders

```mermaid
flowchart LR
  dt["simMuonDTDigis"] --> dtp["simDtTriggerPrimitiveDigis<br/>DTTrigProd<br/>L1Trigger/DTTrigger"]
  csc["simMuonCSCDigis"] --> ctp["simCscTriggerPrimitiveDigis<br/>CSCTriggerPrimitivesProducer<br/>L1Trigger/CSCTriggerPrimitives"]
  gem["simMuonGEMDigis"] --> pad["simMuonGEMPadDigis, simMuonGEMPadDigiClusters<br/>L1Trigger/L1TGEM"]
  pad --> ctp
  rpc["simMuonRPCDigis"] --> tm
  dtp --> tm["simTwinMuxDigis<br/>L1TTwinMuxProducer"] --> kst["simKBmtfStubs"] --> kb["simKBmtfDigis<br/>L1TMuonBarrelKalmanTrackProducer<br/>L1Trigger/L1TMuonBarrel"]
  tm --> bm["simBmtfDigis (pre-2021 BMTF)"]
  dtp --> om["simOmtfDigis<br/>L1TMuonOverlapPhase1TrackProducer<br/>L1Trigger/L1TMuonOverlapPhase1"]
  ctp --> om
  ctp --> em["simEmtfDigis<br/>L1TMuonEndCapTrackProducer<br/>L1Trigger/L1TMuonEndCap"]
  rpc --> em
  ctp --> sh["simEmtfShowers"]
  kb --> gmt["simGmtStage2Digis (step 5)"]
  om --> gmt
  em --> gmt
```

### The commands

Nothing new on the command line. The parameters (`out/settings_12_L1T.txt`): the CSC producer lines 161-407 (its
`showerParam` lines 297-304, `showerParams` lines 305-312), `simCscTriggerPrimitiveDigisRun3` lines 408-654, the
Kalman BMTF stubs in bunch crossings -2..2 (lines 688-689), the OMTF in crossing 0 (lines 744-745, patterns
`..._t17_classProb17_recalib2_minDP0_v3.xml`, line 755), the EMTF in -3..3 with stubs within 2 crossings (lines 764,
783-784). The muon payloads: `L1TMuonBarrelParams_Stage2v1_2018_mc`, `L1TMuonOverlapParams_static_2023_mc`,
`L1TMuonEndCapParams_Run3_2023_mc`, `L1TMuonEndCapForest_v9_Run3_2023_mc` (overview).

### Our analysis code

`L1TMuonAnalyzer` draws the stubs, the track-finder candidates and the uGMT muons in eta-phi and r-z
(`_muon_etaphi`, `_muon_rz`) and prints `DT TP:`, `EMTFHit:`, `TP counts:`, `EMTF input stubs:`, `EMTFTrack:`,
`TFCand:`, `uGMT muon:` and `GenMuon:` lines; `l1tLedger.py` makes section 5 of `ledger_12_L1T.txt`; `l1tTruth.py`
looks for the `TrackingParticle`s behind every L1 muon (there is none). Who made the stubs: the charged particles of the
same crossing with hits outside the tracker within Delta R < 0.3 of each stub (FWLite on the L1 file;
`EMTFHit::Phi_sim` is in degrees):

    python3 - <<'EOF'
    # The truth near the EMTF stubs: charged particles of the same bunch crossing with muon-chamber hits
    import math, ROOT
    from DataFormats.FWLite import Events, Handle
    ev = Events('12_L1T/out/step4_L1_12_L1T.root'); ev.toBegin(); ev.to(0)
    hh = Handle('std::vector<l1t::EMTFHit>'); ev.getByLabel('simEmtfDigis', hh)
    th = Handle('std::vector<TrackingParticle>'); ev.getByLabel(('mix', 'MergedTrackTruth'), th)
    tps = th.product()
    cand = []
    for tp in tps:
        if tp.charge() == 0 or tp.pt() < 0.8 or tp.numberOfHits() - tp.numberOfTrackerHits() <= 0: continue
        v = tp.vertex()
        pv = tp.parentVertex()   # the parent and the Geant4 process of the production vertex (201 = decay)
        parent = ' '.join('%+d (pT %.2f)' % (s.pdgId(), s.pt()) for s in pv.sourceTracks()) or 'none'
        cand.append((tp.eventId().bunchCrossing(), tp.eventId().event(), tp.pdgId(), tp.pt(), tp.eta(), tp.phi(),
                     tp.numberOfHits() - tp.numberOfTrackerHits(), math.hypot(v.x(), v.y()), v.z(),
                     parent, ','.join(str(g.processType()) for g in pv.g4Vertices())))
    print('%d TrackingParticles; %d charged with pT > 0.8 GeV and hits outside the tracker' % (tps.size(), len(cand)))
    for h in hh.product():
        if h.Neighbor(): continue
        print('stub endcap %+d ME%d/%d chamber %d bx %+d eta %.2f phi %.2f:' % (h.Endcap(), h.Station(), h.Ring(), h.Chamber(), h.BX(), h.Eta_sim(), math.radians(h.Phi_sim())))
        for bx, coll, pdg, pt, eta, phi, nmu, r, z, parent, proc in cand:
            dphi = (phi - math.radians(h.Phi_sim()) + math.pi) % (2 * math.pi) - math.pi
            dr = math.hypot(eta - h.Eta_sim(), dphi)
            if bx == h.BX() and dr < 0.3:
                print('   pdg %+d pT %.2f GeV, bx %+d collision %d, %d hits outside the tracker, dR %.2f, produced at r %.1f cm z %.1f cm,'
                      ' parent %s, Geant4 process %s' % (pdg, pt, bx, coll, nmu, dr, r, z, parent, proc))
    EOF

prints

```
211377 TrackingParticles; 29 charged with pT > 0.8 GeV and hits outside the tracker
stub endcap +1 ME1/1 chamber 4 bx -1 eta 2.46 phi 0.51:
stub endcap +1 ME1/1 chamber 3 bx +1 eta 2.00 phi 0.39:
   pdg -13 pT 1.25 GeV, bx +1 collision 24, 8 hits outside the tracker, dR 0.20, produced at r 92.6 cm z 282.9 cm, parent +211 (pT 1.33), Geant4 process 201
stub endcap +1 ME1/1 chamber 5 bx +1 eta 2.02 phi 0.73:
   pdg +13 pT 1.17 GeV, bx +1 collision 31, 8 hits outside the tracker, dR 0.20, produced at r 102.0 cm z 315.0 cm, parent -211 (pT 1.28), Geant4 process 201
stub endcap -1 ME1/1 chamber 7 bx -1 eta -2.10 phi 1.03:
stub endcap -1 ME1/1 chamber 6 bx +1 eta -1.97 phi 0.83:
```

(Geant4 process type 201 is the decay process: both muons come from pion decays in flight.)

## Step 5: the global muon trigger

```mermaid
flowchart LR
  kb["simKBmtfDigis:BMTF"] --> gmt["simGmtStage2Digis<br/>L1TMuonProducer<br/>L1Trigger/L1TMuon"]
  om["simOmtfDigis:OMTF"] --> gmt
  em["simEmtfDigis:EMTF"] --> gmt
  cs["simGmtCaloSumDigis<br/>L1TMuonCaloSumProducer"] --> gmt
  shw["simEmtfShowers:EMTF"] --> gs["simGmtShowerDigis<br/>L1TMuonShowerProducer"]
  gmt --> mu["BXVector of l1t::Muon (at most 8)<br/>imdMuonsBMTF, imdMuonsOMTF/EMTFNeg/Pos"]
  mu --> ugt["simGtStage2Digis (step 6)"]
  gs --> ugt
```

### The commands

Nothing new on the command line. `simGmtStage2Digis` (`out/settings_12_L1T.txt`, lines 833-844): `barrelTFInput =
simKBmtfDigis:BMTF`, `autoCancelMode = False`, `bmtfCancelMode = kftracks`, `emtfCancelMode = coordinate`,
`autoBxRange = True`; the units of the regional candidates in `L1Trigger/L1TMuon/src/MicroGMTConfiguration.cc` (phi in
576 steps, line 17) and `MicroGMTMatchQualFineLUT.cc` (eta step 0.010875, line 30); the payload
`L1TMuonGlobalParams_Stage2v0_2024_mc_v1`.

### Our analysis code

None new: the `uGMT muon:` lines of `L1TMuonAnalyzer` and the uGMT counts of section 5 of `ledger_12_L1T.txt`.

## Step 6: the global trigger

```mermaid
flowchart LR
  calo["simCaloStage2Digis<br/>jets, e/gamma, taus, sums"] --> gt["simGtStage2Digis<br/>L1TGlobalProducer<br/>L1Trigger/L1TGlobal"]
  mu["simGmtStage2Digis, simGmtShowerDigis"] --> gt
  cic["simCaloStage2Layer1Summary:CICADAScore"] --> gt
  ext["simGtExtFakeStage2Digis<br/>L1TExtCondProducer (BPTX bits)"] --> gt
  menu["L1TUtmTriggerMenuRcd<br/>L1Menu_Collisions2025_v1_0_0_xml"] --> gt
  ps["L1TGlobalPrescalesVetos(Fract)_passThrough_mc"] --> gt
  gt --> blk["BXVector of GlobalAlgBlk<br/>initial, prescaled, final; FinalOR"]
  gt --> om["GlobalObjectMapRecord<br/>the objects behind every condition"]
  blk --> ro["chapter 13: l1tAccept, the readout"]
  blk --> hlt["chapter 14: hltL1s* seeds"]
```

### The commands

Nothing new on the command line. `simGtStage2Digis` (`out/settings_12_L1T.txt`, lines 851-867):
`AlgorithmTriggersUnmasked = True`, `AlgorithmTriggersUnprescaled = True` (`L1Trigger/L1TGlobal/python/simGtStage2Digis_cfi.py`,
lines 20-21), `GetPrescaleColumnFromData = False`; `simGtExtFakeStage2Digis` sets the four BPTX bits
(`simGtExtFakeProd_cfi.py`, lines 7-10; settings lines 877-880).

### Our analysis code

`L1TGlobalAnalyzer` prints the menu (`menu:` line: name, version, scale set, number of algorithms and conditions), the
inputs of crossing 0 (`uGT inputs`), the CICADA score, the decision of every algorithm (`algo: bit=... initial=...
prescaled=... final=...`), the object map of every algorithm that fired (`fired:` lines) and the cuts of the conditions
that were true (`condition:` lines); it draws the objects (`_global_objects`) and the ladders of the single-object
families with their margins (`_global_ladders`, page 2 of `l1t_12_L1T_global.pdf`). `l1tLedger.py` makes section 6 of
`ledger_12_L1T.txt`.

The masses of the dijet-mass algorithm (the grey box "One algorithm, evaluated by hand"), from the `L1Jet` lines:

    python3 - <<'EOF'
    # The invariant mass of every pair of the four Layer-2 jets (massless jets: M^2/2 = ET1 ET2 (cosh deta - cos dphi))
    import re, math, itertools
    jets = [(int(n), float(et), float(eta), float(phi)) for n, et, eta, phi in
            re.findall(r'L1Jet (\d): et=([\d.]+) eta=(\S+) phi=(\S+)', open('12_L1T/out/l1t_12_L1T.log').read())]
    for (i, e1, h1, p1), (j, e2, h2, p2) in itertools.combinations(jets, 2):
        deta, dphi = abs(h1 - h2), abs((p1 - p2 + math.pi) % (2 * math.pi) - math.pi)
        f = math.cosh(deta) - math.cos(dphi)
        print('Jet[%d] %5.1f + Jet[%d] %5.1f: deta %.2f dphi %.2f cosh-cos %6.2f  M^2/2 %8.0f GeV^2  M %5.0f GeV'
              % (i, e1, j, e2, deta, dphi, f, e1 * e2 * f, math.sqrt(2 * e1 * e2 * f)))
    EOF

prints

```
Jet[0] 122.5 + Jet[1]  93.5: deta 2.22 dphi 2.98 cosh-cos   5.64  M^2/2    64572 GeV^2  M   359 GeV
Jet[0] 122.5 + Jet[2]  39.0: deta 4.39 dphi 1.41 cosh-cos  40.31  M^2/2   192575 GeV^2  M   621 GeV
Jet[0] 122.5 + Jet[3]  28.0: deta 4.13 dphi 2.44 cosh-cos  31.94  M^2/2   109541 GeV^2  M   468 GeV
Jet[1]  93.5 + Jet[2]  39.0: deta 2.17 dphi 1.57 cosh-cos   4.45  M^2/2    16238 GeV^2  M   180 GeV
Jet[1]  93.5 + Jet[3]  28.0: deta 1.91 dphi 0.87 cosh-cos   2.82  M^2/2     7380 GeV^2  M   121 GeV
Jet[2]  39.0 + Jet[3]  28.0: deta 0.26 dphi 2.44 cosh-cos   1.80  M^2/2     1961 GeV^2  M    63 GeV
```

The Level-1 seeds of the single-jet HLT paths (table 12.7) and their decision for our event, from the 2025 HLT menu of
the release (`HLT:@relval2025`, which chapter 14 runs) and the `algo:` lines of the log:

    python3 - <<'EOF'
    # The Level-1 seeds of the single-jet HLT paths of the 2025 menu of the release, and their decision for our event
    import os, re
    f = open(os.environ['CMSSW_RELEASE_BASE'] + '/src/HLTrigger/Configuration/python/HLT_2025v10_cff.py').read()
    seed = dict(re.findall(r'fragment\.(hltL1s\w+) = cms\.EDFilter\( "HLTL1TSeed",\s*saveTags = [^\n]*\n\s*L1SeedsLogicalExpression = cms\.string\( "([^"]*)" \)', f))
    fired = dict(re.findall(r'algo: bit=\d+ name=(\S+) initial=\d+ prescaled=\d+ final=(\d)', open('12_L1T/out/l1t_12_L1T.log').read()))
    paths = {}
    for name, body in re.findall(r'fragment\.(HLT_PFJet(?:Fwd)?\d+_v\d+) = cms\.Path\( (.*?) \)\n', f):
        s = [m for m in re.findall(r'fragment\.(hltL1s\w+)', body) if m in seed]
        paths.setdefault(seed[s[0]] if s else '?', []).append(name.rsplit('_v', 1)[0])
    for expr, ps in paths.items():
        print('%-60s fired: %-12s %s' % (expr, ' '.join(fired.get(a, '?') for a in re.findall(r'L1_\w+', expr)), ' '.join(ps)))
    EOF

prints

```
L1_ZeroBias                                                  fired: 1            HLT_PFJet40 HLT_PFJet60 HLT_PFJet80 HLT_PFJetFwd40 HLT_PFJetFwd60
L1_SingleJet90                                               fired: 1            HLT_PFJet110 HLT_PFJet140
L1_SingleJet120                                              fired: 1            HLT_PFJet200
L1_SingleJet160er2p5 OR L1_SingleJet180 OR L1_SingleJet200   fired: 0 0 0        HLT_PFJet260 HLT_PFJet320 HLT_PFJet400 HLT_PFJet450 HLT_PFJet500 HLT_PFJet550 HLT_PFJetFwd260 HLT_PFJetFwd320 HLT_PFJetFwd400 HLT_PFJetFwd450 HLT_PFJetFwd500
L1_SingleJet60_FWD2p5                                        fired: 1            HLT_PFJetFwd80
L1_SingleJet90_FWD2p5                                        fired: 1            HLT_PFJetFwd140
L1_SingleJet120_FWD2p5                                       fired: 1            HLT_PFJetFwd200
```

The three menus of the release's global tags (2023 is the one of the Phase-2 tag), their anomaly algorithms and CICADA
thresholds, and the algorithms that fired in one year only (`out2024/compare_12_L1T.txt`, section 3) against the menus:

    python3 - <<'EOF'
    # The three menus of the release's global tags (2023: Phase-2 tag, 2024, 2025): algorithms, anomaly algorithms, CICADA
    # thresholds, and the algorithms that fired in one year only (out2024/compare_12_L1T.txt, section 3) against the menus
    import re, subprocess
    def dump(tag):
        lst = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout)
        h = [l.split()[3] for l in lst.splitlines() if len(l.split()) > 3 and re.fullmatch('[0-9a-f]{40}', l.split()[3])][-1]
        return subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
    names = {}
    for year, tag in (('2023', 'L1Menu_Collisions2023_v1_2_0_xml'), ('2024', 'L1Menu_Collisions2024_v1_3_0_xml'), ('2025', 'L1Menu_Collisions2025_v1_0_0_xml')):
        xml = dump(tag)
        names[year] = set(re.findall(r'<name->(L1_\w+)</name->', xml))
        cic = sorted(re.findall(r'<name->L1_CICADA_(\w+)</name->\s*<expression->CICADA\[CICADA-CSCORE_(\d+)\]', xml), key=lambda x: int(x[1]))
        print('%s %s: %d algorithms, %d L1_CICADA_*, %d L1_AXO_*; CICADA thresholds: %s' % (year, tag, len(names[year]),
              sum(n.startswith('L1_CICADA_') for n in names[year]), sum(n.startswith('L1_AXO_') for n in names[year]),
              ' '.join('%s %s' % c for c in cic) or 'none'))
        if year == '2025':   # the muon quality cuts: a 16-bit mask of the allowed uGMT qualities
            for q in ('SNGL', 'DBLE', 'OPEN'):
                m = int(re.search(r'<name->MU-QLTY_%s</name->.*?<data->(\d+)</data->' % q, xml, re.S).group(1))
                print('  MU-QLTY_%s: %d = 0x%04X, qualities %s' % (q, m, m, ' '.join(str(b) for b in range(16) if m >> b & 1)))
    print('2025 against 2024: %d new, %d gone' % (len(names['2025'] - names['2024']), len(names['2024'] - names['2025'])))
    c = open('12_L1T/out2024/compare_12_L1T.txt').read()
    o25 = re.search(r'only 2025: (.*)', c).group(1).split(); o24 = re.search(r'only 2024: (.*)', c).group(1).split()
    print('fired only in 2025: %d, new in the 2025 menu %d, in both menus: %s' % (len(o25), sum(a not in names['2024'] for a in o25), ' '.join(a for a in o25 if a in names['2024'])))
    print('fired only in 2024: %d, gone from the 2025 menu: %s; in both menus: %s' % (len(o24), ' '.join(a for a in o24 if a not in names['2025']), ' '.join(a for a in o24 if a in names['2025'])))
    EOF

prints

```
2023 L1Menu_Collisions2023_v1_2_0_xml: 411 algorithms, 0 L1_CICADA_*, 0 L1_AXO_*; CICADA thresholds: none
2024 L1Menu_Collisions2024_v1_3_0_xml: 408 algorithms, 5 L1_CICADA_*, 5 L1_AXO_*; CICADA thresholds: VLoose 113 Loose 116 Medium 121 Tight 127 VTight 131
2025 L1Menu_Collisions2025_v1_0_0_xml: 465 algorithms, 8 L1_CICADA_*, 7 L1_AXO_*; CICADA thresholds: VLoose 50 Loose 60 Medium 70 Tight 80 VTight 90 VVTight 110 VVVTight 125 VVVVTight 135
  MU-QLTY_SNGL: 61440 = 0xF000, qualities 12 13 14 15
  MU-QLTY_DBLE: 65280 = 0xFF00, qualities 8 9 10 11 12 13 14 15
  MU-QLTY_OPEN: 65520 = 0xFFF0, qualities 4 5 6 7 8 9 10 11 12 13 14 15
2025 against 2024: 73 new, 16 gone
fired only in 2025: 28, new in the 2025 menu 25, in both menus: L1_ETMHF70 L1_ETMHF70_HTT60er L1_CICADA_VLoose
fired only in 2024: 4, gone from the 2025 menu: L1_DoubleIsoTau26er2p1_Jet55_RmOvlp_dR0p5 L1_DoubleIsoTau26er2p1_Jet70_RmOvlp_dR0p5; in both menus: L1_DoubleJet40er2p5 L1_HTT160er
```

## The output file

`edmDumpEventContent file:12_L1T/out/step4_L1_12_L1T.root` (31.9 MB for one event; the input of chapter 11 is 31.8 MB,
most of it the `TrackingParticle`s of the sixteen crossings). Copied from the input: everything of the chapter-11 file
(generator, SIM of the signal, digis, truth), the unsuppressed ECAL frames included (kept by `triggerPrimitives`).
New under the process `L1`, 52 products, 57.4 kB compressed in all:

| step | product (type, label, instance) | what it is |
|---|---|---|
| 1 | `EcalTriggerPrimitiveDigisSorted simEcalTriggerPrimitiveDigis` | 4032 ECAL primitives (EB 2448 + EE 1584), 5 samples each (sample of interest: index 2), 8-bit ET of 0.5 GeV, fine-grain bit, trigger-tower flag (10.6 kB) |
| 1 | `HcalTriggerPrimitiveDigisSorted simHcalTriggerPrimitiveDigis` | 4824 HCAL primitives (HB 2304, HE 1728, HF 792), 4 samples for HB/HE (2 presamples), 2 for the HF, 8-bit compressed ET and feature bits (9.9 kB) |
| 2 | `BXVector<l1t::CaloTower> simCaloStage2Layer1Digis`, `vector<L1CaloRegion> simCaloStage2Layer1Digis` | the 5760 tower words of crossing 0 (`hwPt`, `hwEtRatio`, `hwQual`, `hwEtEm`, `hwEtHad`) (4.0 kB); the 18 x 14 regions that CICADA reads (`L1TCaloLayer1/plugins/L1TCaloSummary.cc`, line 199) (1.0 kB) |
| 2 | `BXVector<float> simCaloStage2Layer1Summary:CICADAScore`, `l1extra::L1JetParticleCollection simCaloStage2Layer1Summary:Boosted` | the anomaly score (kept by the customise line); the boosted-jet candidates of the summary card |
| 3 | `BXVector<l1t::Jet/EGamma/Tau/EtSum> simCaloStage2Digis` (and instance `MP`), `BXVector<l1t::CaloTower> simCaloStage2Digis:MP`, `BXVector<l1t::CaloCluster> simCaloStage2Digis:MP` | what Layer-2 sends to the global trigger (at most 12 jets, 12 e/gamma, 12 taus, the sums), the towers and clusters of its main processor |
| 4 | `L1MuDTChambPhContainer`, `L1MuDTChambThContainer simDtTriggerPrimitiveDigis` | DT phi and theta segments |
| 4 | `CSCALCTDigi`, `CSCCLCTDigi`, `CSCCLCTPreTriggerDigi`, `CSCCorrelatedLCTDigi` (also `:MPCSORTED`), `CSCShowerDigi` (also `:Anode`, `:Cathode`) `simCscTriggerPrimitiveDigis`; `GEMCoPadDigi simCscTriggerPrimitiveDigis` | CSC anode and cathode patterns, stubs, shower flags, GEM coincidence pads |
| 4 | `GEMPadDigi simMuonGEMPadDigis`, `GEMPadDigiCluster simMuonGEMPadDigiClusters` | GEM pads and pad clusters |
| 4 | `BXVector<l1t::RegionalMuonCand> simKBmtfDigis:BMTF`, `simOmtfDigis:OMTF`, `simEmtfDigis:EMTF`, `simBmtfDigis:BMTF`, `simBmtfDigis:UnsortedBMTF`; `vector<l1t::EMTFHit>`, `vector<l1t::EMTFTrack> simEmtfDigis`; `BXVector<L1MuKBMTrack> simKBmtfDigis`; `L1MuBMTrack(Seg)` collections `simBmtfDigis:BMTF`; `BXVector<l1t::RegionalMuonShower> simEmtfShowers:EMTF` | the candidates of the track finders (local coordinates), the EMTF stubs and tracks, the barrel tracks, the EMTF showers |
| 5 | `BXVector<l1t::Muon> simGmtStage2Digis` (and `imdMuonsBMTF`, `imdMuonsOMTFNeg/Pos`, `imdMuonsEMTFNeg/Pos`); `BXVector<l1t::MuonShower> simGmtShowerDigis` | at most 8 muons with coordinates at the vertex, the intermediate lists per track finder; the muon showers |
| 6 | `BXVector<GlobalAlgBlk> simGtStage2Digis`, `GlobalObjectMapRecord simGtStage2Digis` | the decision (512 bits initial, after prescale, final; `getFinalOR`); per algorithm the conditions and the objects that satisfied them (7.6 kB) |
| 6 | `edm::TriggerResults TriggerResults` (process `L1`) | the bookkeeping of the paths of the job; the accept runs in chapter 13 |

The sizes (`GetZipBytes` of the branches of the process `L1`):

    python3 - 12_L1T/out/step4_L1_12_L1T.root 12 <<'EOF'
    import sys, os, ROOT
    tf = ROOT.TFile.Open(sys.argv[1]); t = tf.Get('Events')
    rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches() if b.GetName().endswith('_L1.')]
    allkb = sum(b.GetZipBytes('*') for b in t.GetListOfBranches()) / 1024.
    print('%s: %d bytes on disk, %d products of the process L1, %.1f kB compressed (all branches %.1f kB)'
          % (os.path.basename(sys.argv[1]), os.path.getsize(sys.argv[1]), len(rows), sum(r[0] for r in rows), allkb))
    for kb, n in sorted(rows, reverse=True)[:int(sys.argv[2]) if len(sys.argv) > 2 else 12]: print('  %7.1f kB  %s' % (kb, n))
    EOF

prints

```
step4_L1_12_L1T.root: 31932266 bytes on disk, 52 products of the process L1, 57.4 kB compressed (all branches 30890.8 kB)
     10.6 kB  EcalTriggerPrimitiveDigisSorted_simEcalTriggerPrimitiveDigis__L1.
      9.9 kB  HcalTriggerPrimitiveDigisSorted_simHcalTriggerPrimitiveDigis__L1.
      7.6 kB  GlobalObjectMapRecord_simGtStage2Digis__L1.
      4.3 kB  l1tCaloTowerBXVector_simCaloStage2Digis_MP_L1.
      4.0 kB  l1tCaloTowerBXVector_simCaloStage2Layer1Digis__L1.
      1.0 kB  L1CaloRegions_simCaloStage2Layer1Digis__L1.
      0.9 kB  CSCDetIdCSCCLCTPreTriggerDigiMuonDigiCollection_simCscTriggerPrimitiveDigis__L1.
      0.9 kB  l1tCaloClusterBXVector_simCaloStage2Digis_MP_L1.
      0.8 kB  GEMDetIdGEMPadDigiClusterMuonDigiCollection_simMuonGEMPadDigiClusters__L1.
      0.7 kB  GEMDetIdGEMPadDigiMuonDigiCollection_simMuonGEMPadDigis__L1.
      0.7 kB  CSCDetIdCSCCorrelatedLCTDigiMuonDigiCollection_simCscTriggerPrimitiveDigis_MPCSORTED_L1.
      0.7 kB  CSCDetIdCSCCorrelatedLCTDigiMuonDigiCollection_simCscTriggerPrimitiveDigis__L1.
```

## The numbers

Every number of the chapter with its source; the files are in `test/12_L1T/out/` unless named otherwise. The release
lines are printed with this helper (paste it first):

    R=$CMSSW_RELEASE_BASE/src
    show() { f=$1; shift; for r in "$@"; do echo "== ${f#$R/}:$r"; sed -n "${r/-/,}p" "$f"; done; }

### What this chapter is about, From the previous chapter

| number in the chapter | value | source |
|---|---|---|
| 40 million crossings per second, four microseconds, one crossing in four hundred, 100 kHz, a per cent at the HLT | design figures of the Level-1 trigger and the HLT, not computed by the book; the 25 ns spacing is `'BX':25` of the mixing scenarios (`Configuration/StandardSequences/python/Mixing.py`) | the hardware |
| digis of the mixed event; tracker; muon | 629 133; 440 664 (PXB 44 725 + PXF 22 048 + TIB 79 535 + TID 30 739 + TOB 93 705 + TEC 169 912); 7611 (DT 24 + CSC strips 7216 + CSC wires 263 + RPC 7 + GEM 101) | `11_DIGI/out/ledger_11_DIGI.txt`, lines 6-24 |
| collisions in the crossings -12..3: 995; 746 before, 64 in, 185 after | `pileup per bx (bx:n): -12:71 ... -1:54 0:64 1:63 2:62 3:60; sum 995` | `11_DIGI/out/counts_11_DIGI.txt`, line 12 |
| crystals, ten samples each | 75 848 = 61 200 EB + 14 648 EE | `11_DIGI/out/ledger_11_DIGI.txt`, lines 12-13 |
| "about fifty collections" | 52 products of the process `L1` | "The output file" |
| the settings of the job | `150X_mcRun3_2025_realistic_v1`, `Run3_2025`, `L1Menu_Collisions2025_v1_0_0`, CICADA `v2p2p0`, `L1TCaloParams_static_2024_v0_1_mc` | the overview (`conddb list`), `settings_12_L1T.txt` line 44 |

### Step 1: the calorimeter trigger primitives

| number in the chapter | value | source |
|---|---|---|
| tower grid, ring limits | ieta +-1..+-41, iphi 1..72; ECAL barrel to 17, HB to 16, endcaps to 28, tower 28 from 2.65, no ring 29, 0.087 per barrel tower | `L1Trigger/L1TCalorimeter/interface/CaloTools.h` lines 38-44, `src/CaloTools.cc` lines 194-197; the rings of `ledger_12_L1T.txt`, section 2 (no 29); the counts of `trigprim_12_L1T.txt`, section 1 (HB 2304 = 16 x 144) |
| HF primitive width; Layer-1 shares it between 2 (4) towers | 10 (20) degrees | `L1TCaloLayer1FetchLUTs.cc`, line 341; the analyzer draws an HF primitive over 2 or 4 towers |
| 4032 ECAL, 4032 HB + HE, 792 HF, 8856 primitives; 8 bits of 0.5 GeV, at most 255 counts | | `trigprim_12_L1T.txt`, section 1 ("of 2448", ...); the analyzer decodes `compressedEt() x 0.5` |
| nineteen ECAL TPG payloads | 19 `EcalTPG*Rcd` | the overview, `conddb list` |
| HCAL linearisation 1/16 GeV per count; weights 120/256 (|ieta| <= 20), 110/256 (21-28) | `lsb_ = 1. / 16` | `CalibCalorimetry/HcalTPGAlgos/src/HcaluLUTTPGCoder.cc` line 32; `HcalTriggerPrimitiveAlgo.cc` line 536; Step 1, "Our analysis code" (`hcalw`) |
| six feature bits; HF over two samples | `(fineGrainExt & 0x3F) << 8`; `numberOfSamplesHF = 2` | `DataFormats/HcalDigi/src/HcalTriggerPrimitiveSample.cc` line 11; `hcaltpdigi_cfi.py` lines 135-136 |
| weights (-0.56, -0.55, 0.25, 0.48, 0.38); 12 240 barrel strips; responses +0.50 (-1), -0.26 (-2), -0.53/-0.51/-0.40 (-3..-5), -0.03 (-12), +0.75/+0.29/+0.01 (+1..+3); sums -1.99, +1.05; 0.06; 2.25 | `oot` output (rounded) | Step 1, "Our analysis code" |
| table 12.1 | | `ledger_12_L1T.txt`, section 1 = `trigprim_12_L1T.txt`, section 1 |
| six tenths in the HF; 705 of 792 lit | 1064.5 / 1804.0 = 0.59 | table 12.1 |
| 120.7 GeV in 2799 towers; 34 towers 51.8 / 49.0 GeV; 52.6 GeV below 0.25 GeV in some 2700 towers (2799 - 34 - 39 = 2726); 39 towers 16.3 GeV; 561 of 595, 379.5 of 428.5 GeV | | `trigprim_12_L1T.txt`, section 4, line `ECAL deposits` |
| crossings -2..+2: ECAL 616.0, 356.0, [428.5], 420.5, 339.0; HF 804.5, [1064.5] | | `trigprim_12_L1T.txt`, section 2 |
| bbar jet: 115.9 GeV at eta -3.75; 89.0 GeV at -34, 13.0 GeV at -33; 178.75 GeV in the 9 x 9 towers | | `trigprim_12_L1T.txt`, sections 5 (`GenJet 2 ... hcalTP=178.75`) and 6 (top towers 0 and 3) |
| b jet: eta -1.59, none above 10.5 GeV, window 32.5 GeV ECAL + 23.0 GeV HCAL; 117.8 GeV, 37.5 GeV neutrino, 79.8 visible; 33.5 vs 41.6 GeV around its axis | | `l1t_12_L1T.log` line 160 (`window: ecalTP=32.5 hcalTP=23`); `trigprim_12_L1T.txt` sections 5, 6 (top tower 2: 10.5); `06_Decay/out/ledger_06_Decay.txt` line 20 (neutrino pT 37.5); `07_GenJet/out/ledger_07_GenJet.txt` line 40 (`pT=79.8`) |
| What 2025 changed: 1715 / 1804.0 against 1529 / 1701.5; EB 428 / 292.0 against 304 / 202.5; rings 26-28 59.0 against 78.0; HB 190 against 120, HE 225 against 261 | | `out2024/compare_12_L1T.txt`, sections (1) (lines 5-31) and (2) (`rings 26-28`) |
| the 2025 frames: more SiPM dark current; response corrections; same weights | HB 7.733 -> 14.857 uA (chapter 11); `HcalRespCorrs_2024_v1.0_mc` -> `HcalRespCorrs_2025_MOY_v3_mc` (`conddb list` of the two tags); `LUTrespcorrgain` in `HcaluLUTTPGCoder.cc` line 450; `hcalw` output | `chapter_11_DIGI.md`, "The 2024 and the 2025 settings" |

### Step 1, yellow: the last endcap rings trigger at a third of their 2024 response (release CMSSW_15_0_5, conddb)

The two global tags differ in nine `EcalTPG*` records, among them `EcalTPGLinearizationConst_2024_mc` ->
`EcalTPGLinearizationConst_TL470fb_moy_2025_mc`, and in the laser payload that the digitiser of chapter 11 reads
(`EcalLaserAPDPNRatios_2024_outliers_cleaned_3sigma_mc` -> `EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc`;
`EcalHitResponse.cc` applies it with `UseLCcorrection = True`, chapter 11). `12_L1T/yearCompare_12_L1T.py` dumps the
payloads of the two tags, averages by tower ring (barrel crystals from `EBDetId`, endcap crystals with the map
`Geometry/EcalMapping/data/EndCap_TTMap.txt` of the release) the light delivered, (p/p_ref)^alpha as in
`EcalLaserDbService::getLaserCorrection`, and the linearisation factor `mult_x12 / 2^shift_x12`:

    sed -n '/^-- (5)/,/^-- (6)/p' 12_L1T/out2024/compare_12_L1T.txt | grep -E 'ring +(1|17|23|24|25|26|27|28) \('
    grep -E 'rings 2[67]' 12_L1T/out2024/compare_12_L1T.txt

prints

```
  ring  1 ( 3600 crystals): 0.809 0.701 | 1.087 | 0.94
  ring 17 ( 3600 crystals): 0.652 0.557 | 1.132 | 0.96
  ring 23 ( 1320 crystals): 0.386 0.319 | 1.198 | 0.99
  ring 24 ( 1200 crystals): 0.336 0.253 | 1.230 | 0.92
  ring 25 ( 1080 crystals): 0.267 0.188 | 1.257 | 0.88
  ring 26 (  960 crystals): 0.179 0.110 | 1.300 | 0.77
  ring 27 (  600 crystals): 0.123 0.051 | 1.357 | 0.54
  ring 28 (  608 crystals): 0.094 0.022 | 1.394 | 0.34
  rings 26-28  53 / 78.0 / 4.0          74 / 59.0 / 3.5
  rings 27, 28 38 / 63.0 / 4.0          56 / 38.0 / 2.0
```

(columns: light delivered 2024, 2025 | linearisation 2025 / 2024 | primitive per GeV deposited 2025 / 2024; rings 1 to
23 all lie between 0.94 and 0.99; the last two lines are n / sum / largest of the ECAL primitives of the event, 2024
then 2025). Whether the 2025 trigger constants are meant to stop short of the transparency loss at high eta is not
established: both payloads are named `TL470fb_moy`.

### Step 1, red: the Phase-2 barrel keeps the Run-3 primitive and its weights (release CMSSW_15_0_5)

    show $R/SimCalorimetry/Configuration/python/ecalDigiSequence_cff.py 21-27 34-37
    show $R/SimCalorimetry/EcalEBTrigPrimProducers/plugins/EcalEBTrigPrimProducer.cc 55-67
    show $R/Configuration/StandardSequences/python/Mixing.py 184
    grep -l phase2_ecalTP_devel $R/Configuration/Eras/python/Era_*.py      # prints nothing
    conddb list 150X_mcRun4_realistic_v1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^EcalTPG(Linearization|Spike|WeightIdMap|WeightGroup|Pedestals)' | awk '{print $1, $3}'

prints

```
== SimCalorimetry/Configuration/python/ecalDigiSequence_cff.py:21-27
_phase2_ecalDigiTask = ecalDigiTask.copy()
_phase2_ecalDigiTask.add(simEcalEBTriggerPrimitiveDigis)
from Configuration.Eras.Modifier_phase2_common_cff import phase2_common
phase2_common.toReplaceWith(ecalDigiTask,_phase2_ecalDigiTask)
== SimCalorimetry/Configuration/python/ecalDigiSequence_cff.py:34-37
from Configuration.Eras.Modifier_phase2_ecalTP_devel_cff import phase2_ecalTP_devel
from SimCalorimetry.EcalEBTrigPrimProducers.ecalEBTriggerPrimitivePhase2Digis_cfi import *
_phase2_ecalDigiTask_devel2 =  cms.Task(simEcalEBTriggerPrimitivePhase2Digis)
phase2_ecalTP_devel.toReplaceWith(ecalDigiTask,_phase2_ecalDigiTask_devel2)
== SimCalorimetry/EcalEBTrigPrimProducers/plugins/EcalEBTrigPrimProducer.cc:55-67
  (ten esConsumes: EcalTPGLinearizationConst, Pedestals, CrystalStatus, WeightIdMap, WeightGroup, SlidingWindow,
   LutGroup, LutIdMap, TowerStatus, Spike)
== Configuration/StandardSequences/python/Mixing.py:184
addMixingScenario("AVE_200_BX_25ns",{'file': 'SimGeneral.MixingModule.mix_POISSON_average_cfi','BX':25, 'B': (-3,3), 'N': 200})
EcalTPGLinearizationConstRcd EcalTPGLinearizationConst_UL_2018_mc_EE_BTCP_116_SIC_1
EcalTPGPedestalsRcd EcalTPGPedestals_TL1000_upgradeTIA_8deg_mc
EcalTPGSpikeRcd EcalTPGSpike_80X_2016_plus15fb_mc
EcalTPGWeightGroupRcd EcalTPGWeightGroup_TL1000_upgradeTIA_8deg_mc
EcalTPGWeightIdMapRcd EcalTPGWeightIdMap_beamv5_startup_mc
```

`EcalTPGWeightIdMap_beamv5_startup_mc` gives the same group-0 weights, -0.562 -0.547 0.250 0.484 0.375 (the `oot` script
of Step 1 with this tag as argument); the 1.76 is its sum over the crossings -3..3 (`uniform pileup ... in bx -3..3:
1.764`). The default Phase-2 setup of the release is `Run4D110`
(`Configuration/Geometry/python/defaultPhase2ConditionsEra_cff.py`, line 5): era `Phase2C17I13M9`, global tag
`auto:phase2_realistic_T33` (`Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`, lines 3171-3176),
which is `phase2_realistic` = `150X_mcRun4_realistic_v1` with tracker tags appended
(`Configuration/AlCa/python/autoCondPhase2.py`, lines 150-162; `autoCond.py`, line 111).

### Step 1, red: no Phase-2 emulator for the HCAL and HF primitives (release CMSSW_15_0_5)

    show $R/L1Trigger/Configuration/python/SimL1Emulator_cff.py 29-30
    show $R/SimCalorimetry/HcalTrigPrimProducers/python/hcaltpdigi_cfi.py 140 143
    grep -n phase2 $R/SimCalorimetry/HcalTrigPrimProducers/python/hcaltpdigi_cfi.py      # prints nothing
    show $R/L1Trigger/L1CaloTrigger/python/l1tTowerCalibrationProducer_cfi.py 33
    show $R/L1Trigger/L1CaloTrigger/python/l1tPhase2CaloJetEmulator_cfi.py 6

prints

```
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:29-30
# At the moment, there is no emulator available for upgrade HF Trigger Primitives,
# so these missing (required!) inputs are presently ignored by downstream modules.
== SimCalorimetry/HcalTrigPrimProducers/python/hcaltpdigi_cfi.py:140
run3_HB.toModify(simHcalTriggerPrimitiveDigis, upgradeHB=True)
== SimCalorimetry/HcalTrigPrimProducers/python/hcaltpdigi_cfi.py:143
run3_common.toModify(simHcalTriggerPrimitiveDigis, applySaturationFix=True)
== L1Trigger/L1CaloTrigger/python/l1tTowerCalibrationProducer_cfi.py:33
    hcalDigis = cms.InputTag("simHcalTriggerPrimitiveDigis"),
== L1Trigger/L1CaloTrigger/python/l1tPhase2CaloJetEmulator_cfi.py:6
			hcalDigis = cms.InputTag("simHcalTriggerPrimitiveDigis"),
```

### Step 1, red: the HGCAL trigger is calibrated for an older HGCAL (release CMSSW_15_0_5)

    show $R/Configuration/Eras/python/Era_Phase2C9_cff.py 7
    show $R/Configuration/Eras/python/Era_Phase2C17I13M9_cff.py 7
    show $R/L1Trigger/L1THGCal/python/l1tHGCalTriggerGeometryESProducer_cfi.py 15-16 25-27
    show $R/L1Trigger/L1THGCal/python/l1tHGCalBackEndLayer1Producer_cfi.py 30-34
    show $R/L1Trigger/L1THGCal/python/egammaIdentification.py 102 235-237

prints

```
== Configuration/Eras/python/Era_Phase2C9_cff.py:7
Phase2C9 = cms.ModifierChain(Phase2, phase2_hgcalV10, phase2_hgcalV11)
== Configuration/Eras/python/Era_Phase2C17I13M9_cff.py:7
Phase2C17I13M9 = cms.ModifierChain(Phase2C11I13M9.copyAndExclude([phase2_hgcalV12]),phase2_hgcalV16)
== L1Trigger/L1THGCal/python/l1tHGCalTriggerGeometryESProducer_cfi.py:15-16
geometry = cms.PSet( TriggerGeometryName = cms.string('HGCalTriggerGeometryV9Imp2'),
                     L1TModulesMapping = cms.FileInPath("L1Trigger/L1THGCal/data/panel_mapping_V9_decentralized_jun19_0.txt"),
== L1Trigger/L1THGCal/python/l1tHGCalTriggerGeometryESProducer_cfi.py:25-27
phase2_hgcalV16.toModify(geometry,
                         DisconnectedLayers = cms.vuint32(disconnected_layers(CEE_LAYERS_V16))
                         )
== L1Trigger/L1THGCal/python/l1tHGCalBackEndLayer1Producer_cfi.py:30-34
# we still don't have layer calibrations for >=V9 geometry. Switching this off we
# use the dEdx calibrated energy of the TCs
phase2_hgcalV10.toModify(c2d_calib_pset,
                        applyLayerCalibration=False
                        )
== L1Trigger/L1THGCal/python/egammaIdentification.py:102
        "v10_3151":[ #trained using TPG software version 3.15.1
== L1Trigger/L1THGCal/python/egammaIdentification.py:235-237
phase2_hgcalV11.toModify(egamma_identification_histomax,
        Inputs=cms.vstring(input_features_histomax['v10_3151']),
        Weights=cms.vstring(bdt_weights_histomax['v10_3151']),
```

(`Phase2C11I13M9` = `Phase2C11I13` + `phase2_GE0`, `Phase2C11I13` = `Phase2C11` + `phase2_etlV4`, `Phase2C11` =
`Phase2C9` + `phase2_hgcalV12`: line 6 or 7 of the `Era_*_cff.py` files; the chain keeps `phase2_hgcalV10` and `V11`.)

### Step 2: calorimeter Layer-1

| number in the chapter | value | source |
|---|---|---|
| 18 cards | 3 crates x 6 cards | `L1Trigger/L1TCaloLayer1/src/UCTGeometry.hh`, lines 42-43 |
| 14 bins from below 3 GeV to above 70 GeV; table 12.2 | the `caloParams layer1...` lines | `l1t_12_L1T.log`, lines 7-52 (bins lines 7-9, ECAL factors 10-24, HCAL 25-39, HF 40-52) |
| 16-bit tower word: 9 bits of ET, 3 of ratio, flags | `etMask 0x1FF`, `erShift 9`, flags at bits 12-15 | `L1Trigger/L1TCaloLayer1/src/UCTTower.hh`, lines 11-18; `UCTTower.cc`, lines 64-95 (bit 13 when the ECAL is at least the HCAL), 108-112 (HF: bit 15 short/long fibre, bit 14 minimum bias) |
| zero below 3, 6, 9 GeV in rings 26, 27, 28; HCAL one-count zero for |ieta| <= 15 | | `l1t_12_L1T.log`, `ET < 3`, `ET < 6`, `ET < 9` rows of the ECAL factors (columns 26-28), `ET < 1` row of the HCAL factors |
| table 12.3 | | `ledger_12_L1T.txt`, section 1 |
| a fifth (361 of 1804); two thirds in the HF (246.5 / 361 = 0.68); HCAL 65; ECAL 49.5 net | | table 12.3 |
| rings 26-28: 59.0 GeV of ECAL, 7.5 GeV kept (ring -26 4.0, ring 26 3.5) | layer1 - hcalTP of the rings: -26 16.0 - 12.0, 26 7.5 - 4.0; rings 27, 28: layer1 = hcalTP | `ledger_12_L1T.txt`, section 2; `out2024/compare_12_L1T.txt`, section (2) |
| 1799 towers, 1443 GeV | | `ledger_12_L1T.txt`, section 1 |
| bbar jet: 89.0 -> 2 x 44.5; 13.0 -> 2 x 6.5; 178.75 -> 170.0 | | `ledger_12_L1T.txt`, section 1 (`Layer1 top tower 0, 1, 5, 6`); `l1t_12_L1T.log` line 159 (`hcalTP=178.75 layer1=170`) |
| b jet seed (-18,50): 3.5 x 1.26 -> 4.0 + 10.5; word et=29, ratio 1, flags 0 | | `ledger_12_L1T.txt`, section 1 (`Layer1 top tower 3`); scale factor ring 18, ET < 6 |
| (-19,50) flags 3; (-34,11) flags 5 | | `Layer1 top tower 7` and `0` |
| What 2025 changed: 1693 towers, 1350.5 GeV | | `out2024/compare_12_L1T.txt`, section (1), line 18 |

### Step 2, red: the Phase-2 towers subtract the pileup with a fit of 2019 (release CMSSW_15_0_5)

    show $R/L1Trigger/L1CaloTrigger/python/l1tTowerCalibrationProducer_cfi.py 4 34 57
    show $R/L1Trigger/Configuration/python/SimL1Emulator_cff.py 127

prints

```
== L1Trigger/L1CaloTrigger/python/l1tTowerCalibrationProducer_cfi.py:4
    # Choosen settings 6 March 2019, 10_3_X MTD samples
== L1Trigger/L1CaloTrigger/python/l1tTowerCalibrationProducer_cfi.py:34
	nHits_to_nvtx_params = cms.VPSet( # Parameters derived on 6 March 2019 on 10_3_X MTD samples
== L1Trigger/L1CaloTrigger/python/l1tTowerCalibrationProducer_cfi.py:57
	nvtx_to_PU_sub_params = cms.VPSet(
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:127
_phase2_siml1emulator.add(l1tTowerCalibration)
```

The "three times as much" at 200 collisions is the ratio of the collisions per crossing, 200 / 60, not a simulation.

### Step 3: calorimeter Layer-2

| number in the chapter | value | source |
|---|---|---|
| seed 4 GeV; phi ring; type "ChunkyDonut" | `jetSeedThreshold=4`, `jetPUSUsePhiRing=1`, `jetPUSType=ChunkyDonut`; `jet pileup estimate: PhiRing1` | `ledger_12_L1T.txt`, head (from `l1t_12_L1T.log`); `Stage2Layer2JetAlgorithmFirmwareImp1.cc` lines 172-175 |
| 0.78 x 0.78 | 9 x 0.087 | the tower size |
| multiplier 10 bits, at most 1023/512 = 1.998; addend | `& 0x3ff`, `>> 9`, `int8_t` of `>> 10` | `Stage2Layer2JetAlgorithmFirmwareImp1.cc` lines 713-728 |
| twelve jets | | the uGT input definition; `uGT inputs` line of `l1t_12_L1T.log` |
| e/gamma seed 2 GeV, neighbours 1 GeV | `egSeedThreshold=2`, `egNeighbourThreshold=1` | the `caloParams` line of `l1t_12_L1T.log` |
| sums: towers |ieta| <= 28; jets above 30 GeV, |ieta| <= 26 | `etSum` indices 0-4 | `ledger_12_L1T.txt`, head (`caloParams etSum`) |
| table 12.4: ET, eta, phi, seed, window, rings, pileup, left, x | | `ledger_12_L1T.txt`, section 3 (= `l1t_12_L1T.log` lines 159-162) |
| 56.0 / 8 = 7.0 GeV of the jet subtracted from itself | the window is part of the rings, x 9/72 = 1/8 | section 3 |
| 43.0 GeV = 86 counts, x1.998 +8.0 -> 187 counts = 93.5 GeV; 1.055 for the bbar jet; +7.5 for the pileup jets | | `jetcalib` output (Step 3, "Our analysis code") |
| 21 % below 117.8; 17 % above 79.8; Delta R 0.13 | 93.5 / 117.8 = 0.79; 93.5 / 79.8 = 1.17; `dR=0.126314` | `l1t_12_L1T.log` line 160 |
| 6 % above 115.9; 6.6 GeV | 122.5 / 115.9 = 1.057; 122.5 - 115.9 | section 3 |
| 4 jets, 9 e/gamma, 12 tau; tau 54.0 at (-1.57,-1.93); e/gamma 6.0 at eta 0.44 | | `ledger_12_L1T.txt`, section 4 |
| 39.0 GeV jet seeded by 15.5 GeV HCAL, nothing before | `hcalSamples=0,0,15.5,1` | `trigprim_12_L1T.txt`, section 6, top tower 1 |
| 28.0 GeV jet seeded by 5.0 GeV, the barrel tower flagged high | `ECAL TP EB ieta 5 iphi 40: ET 4.5 GeV ttFlag 3`, Layer-1 5.0 | `ttflag` output (Step 3) |
| HTT 132.5 (93.5 + 39.0), ETT 625, ETMHF 78.5 at phi -2.28 | `ETMHFphi=-2.28119` | `ledger_12_L1T.txt`, section 4; `l1t_12_L1T.log`, line 184 (`L1Sums:`) |
| neutrino 37.5 GeV at phi -2.10 | `genMetTrue` 37.46 GeV at -2.10 | `chapter_06_Decay.tex`, lines 183-184 |
| window 56.0 (b), 170 (bbar) | | section 3 |
| What 2025 changed: 120.0, 97.5, 40.0, 32.0; HTT 169.5; ETMHF 69.0 | | `out2024/compare_12_L1T.txt`, section (1), lines 214-230 and 232-234 |

### Step 3, yellow: the 2025 jets are calibrated with the parameters of 2024 (release CMSSW_15_0_5, conddb)

The payload of `L1TCaloParamsRcd` in the 2025 global tag, and what Layer-2 does with it:

    conddb list L1TCaloParams_static_2024_v0_1_mc | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^[0-9]'
    show $R/L1Trigger/L1TCalorimeter/plugins/L1TStage2Layer2Producer.cc 263-279
    show $R/L1Trigger/L1TCalorimeter/interface/CaloParamsHelper.h 79-80
    show $R/L1Trigger/L1TCalorimeter/src/CaloParamsHelper.cc 10-11
    show $R/L1Trigger/L1TCaloLayer1/src/L1TCaloLayer1FetchLUTs.cc 200 268
    show $R/L1Trigger/L1TCalorimeter/python/caloParams_2025_v0_2_cfi.py 44-46 57 79 114
    show $R/L1Trigger/Configuration/python/customiseSettings.py 4
    grep -rln caloParams_2025_v0_2 $R/L1Trigger/Configuration/python $R/L1Trigger/L1TCalorimeter/python $R/Configuration/Eras/python
    ls $CMSSW_RELEASE_BASE/external/$SCRAM_ARCH/data/L1Trigger/L1TCalorimeter/data/ | grep -E 'metPum|2023v0|2025v0'
    readlink -f $CMSSW_RELEASE_BASE/external/$SCRAM_ARCH/data/L1Trigger/L1TCalorimeter/data

prints

```
1            2024-06-26 17:54:21  9dd37deb698548abcb649d414742ad2f45d941cb  l1t::CaloParams
== L1Trigger/L1TCalorimeter/plugins/L1TStage2Layer2Producer.cc:263-279
    if (!m_useStaticConfig) {
      // fetch the latest greatest prototype (equivalent of static payload)
      ...
      if (((CaloParamsHelper*)candidate.get())->getNodes().size() <
          ((CaloParamsHelper*)prototype.get())->getNodes().size())
        m_params = new (m_params) CaloParamsHelper(*o2oProtoHandle.product());
      else
        m_params = new (m_params) CaloParamsHelper(*candidateHandle.product());
== L1Trigger/L1TCalorimeter/interface/CaloParamsHelper.h:79-80
      layer1ECalZS = 53,
      layer1HCalZS = 54,
== L1Trigger/L1TCalorimeter/src/CaloParamsHelper.cc:10-11
    if (pnode_.size() < NUM_CALOPARAMNODES) {
      pnode_.resize(NUM_CALOPARAMNODES);
== L1Trigger/L1TCaloLayer1/src/L1TCaloLayer1FetchLUTs.cc:200
            if (ecalZSF.size() >= 28 && ecalInput < ecalZSF.size() / 28 - 1)
== L1Trigger/L1TCaloLayer1/src/L1TCaloLayer1FetchLUTs.cc:268
            if (hcalZSF.size() >= 28 && hcalInput < hcalZSF.size() / 28 - 1)
== L1Trigger/L1TCalorimeter/python/caloParams_2025_v0_2_cfi.py:44-46
    jetCompressPtLUTFile       = cms.FileInPath("L1Trigger/L1TCalorimeter/data/lut_pt_compress_2025v0.txt"),
    jetCompressEtaLUTFile      = cms.FileInPath("L1Trigger/L1TCalorimeter/data/lut_eta_compress_2025v0.txt"),
    jetCalibrationLUTFile      = cms.FileInPath("L1Trigger/L1TCalorimeter/data/lut_calib_2025v0_HCALcMarchForiEtaleq28_ConservativeZS_L1NanoPUS_v2.txt"),
== L1Trigger/L1TCalorimeter/python/caloParams_2025_v0_2_cfi.py:57
    etSumMetPUSLUTFile      = cms.FileInPath("L1Trigger/L1TCalorimeter/data/metPumLUT_2023v0_puppiMet_fit.txt"),
== L1Trigger/L1TCalorimeter/python/caloParams_2025_v0_2_cfi.py:79
    layer1ECalZSFactors = cms.vdouble([
== L1Trigger/L1TCalorimeter/python/caloParams_2025_v0_2_cfi.py:114
    layer1HCalZSFactors = cms.vdouble([
== L1Trigger/Configuration/python/customiseSettings.py:4
def L1TSettingsToCaloParams_2025_v0_2(process):
L1Trigger/Configuration/python/customiseSettings.py
lut_calib_2025v0_HCALcMarchForiEtaleq28_ConservativeZS_L1NanoPUS_v1.txt
lut_calib_2025v0_HCALcMarchForiEtaleq28_ConservativeZS_L1NanoPUS_v2.txt
lut_eta_compress_2025v0.txt
lut_pt_compress_2025v0.txt
/cvmfs/cms.cern.ch/share/cms/data-L1Trigger-L1TCalorimeter/V01-03-00/L1Trigger/L1TCalorimeter/data
```

With `useStaticConfig = False` (`settings_12_L1T.txt`, line 152) Layer-2 compares the payload, 52 nodes, with the
prototype of `L1TCaloParamsO2ORcd`, `L1TCaloParams_static_CMSSW_9_2_10_2017_v1_8_2_updateHFSF_v6MET` (42 nodes,
`conddb dump` of its hash and a count of the `pnode` items), and takes the payload; `CaloParamsHelper.cc` resizes it to
55 nodes, so the zero-suppression nodes 53 and 54 are empty and the condition of `L1TCaloLayer1FetchLUTs.cc` lines 200
and 268 is false. The `jetcalib` output of Step 3 shows the rest: the payload's compression tables equal
`lut_pt_compress_2017v1.txt` and `lut_eta_compress_2017v1.txt`, its PUS type string is "ChunkyDonut" with the phi-ring
flag 1, and the 2025v0 tables give 146.5 and 100.5 GeV where the emulator gives 122.5 and 93.5; with 146.5 the margin
of `L1_SingleJet120` (122.5 - 120 = 2.5) becomes 26.5. The data package is `data-L1Trigger-L1TCalorimeter`
V01-03-00 (`readlink`); `metPumLUT_2023v0_puppiMet_fit.txt` (2025_v0_2 line 57, also named by the 2024_v0_1
python, line 57) and `lut_calib_2023v0_ECALZS_PhiRing.txt` (2024_v0_1 python, line 46) are not in it, so these two
pythons cannot be loaded as they are; the payload does not need them (its LUTs are stored in it).

### Step 3, red: the Phase-2 calorimeter H_T is always zero (release CMSSW_15_0_5)

    show $R/L1Trigger/Configuration/python/SimL1Emulator_cff.py 108 115 128-129
    show $R/L1Trigger/L1CaloTrigger/plugins/L1CaloJetProducer.cc 341
    show $R/L1Trigger/L1CaloTrigger/plugins/L1CaloJetHTTProducer.cc 78 84
    show $R/L1Trigger/Configuration/python/L1Trigger_EventContent_cff.py 210

prints

```
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:108
l1tCaloJet = l1tCaloJetProducer.clone (
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:115
    BXVCaloJetsInputTag = ("L1CaloJet", "CaloJets")
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:128-129
_phase2_siml1emulator.add(l1tCaloJet)
_phase2_siml1emulator.add(l1tCaloJetHTT)
== L1Trigger/L1CaloTrigger/plugins/L1CaloJetProducer.cc:341
  produces<BXVector<l1t::Jet>>("L1CaloJetCollectionBXV");
== L1Trigger/L1CaloTrigger/plugins/L1CaloJetHTTProducer.cc:78
  *CaloJetHTT = 0.;
== L1Trigger/L1CaloTrigger/plugins/L1CaloJetHTTProducer.cc:84
    if (bxvCaloJetsHandle.isValid()) {
== L1Trigger/Configuration/python/L1Trigger_EventContent_cff.py:210
        'keep *_l1tCaloJetHTT_*_*',
```

### Step 3, red: the Phase-2 jets are corrected with JECs of March 2022 (release CMSSW_15_0_5)

    show $R/L1Trigger/Phase2L1GT/python/l1tGTProducer_cff.py 16-17
    show $R/L1Trigger/Phase2L1ParticleFlow/python/l1pfJetMet_cff.py 11-19 29

prints

```
== L1Trigger/Phase2L1GT/python/l1tGTProducer_cff.py:16-17
    CL2JetsSC4 = cms.InputTag("l1tSC4PFL1PuppiCorrectedEmulator"),
    CL2JetsSC8 = cms.InputTag("l1tSC8PFL1PuppiCorrectedEmulator"),
== L1Trigger/Phase2L1ParticleFlow/python/l1pfJetMet_cff.py:11-19
l1tSC4PFL1PuppiCorrectedEmulator = l1SeedConePFJetEmulatorProducer.clone(L1PFObjects = 'l1tLayer2Deregionizer:Puppi',
                                                                          doCorrections = cms.bool(True),
                                                                          correctorFile = cms.string("L1Trigger/Phase2L1ParticleFlow/data/jecs/jecs_20220308.root"),
                                                                          correctorDir = cms.string('L1PuppiSC4EmuJets'))
l1tSC8PFL1PuppiCorrectedEmulator = l1SeedConePFJetEmulatorProducer.clone(L1PFObjects = 'l1tLayer2Deregionizer:Puppi',
                                                                          coneSize = cms.double(0.8),
                                                                          doCorrections = cms.bool(True),
                                                                          correctorFile = cms.string("L1Trigger/Phase2L1ParticleFlow/data/jecs/jecs_20220308.root"),
                                                                          correctorDir = cms.string('L1PuppiSC4EmuJets'))
== L1Trigger/Phase2L1ParticleFlow/python/l1pfJetMet_cff.py:29
# Using phase2_hgcalV10 to customize the config for all 106X samples, since there's no other modifier for it
```

### Step 4: muon trigger primitives and track finders

| number in the chapter | value | source |
|---|---|---|
| table 12.5: regions, processors, bunch crossings, modules | BMTF 12 wedges, OMTF and EMTF 6 sectors per side; Kalman stubs -2..2, OMTF 0, EMTF -3..3 within 2; OMTF patterns `t17`, `v3` | `settings_12_L1T.txt`, lines 688-689, 744-745, 755, 764, 783-784; the eta limits 0.83 and 1.24 are those of the track finders' coverage (design) |
| no generator muon above 1 GeV; no signal hit in a chamber | `truth: genMuons(pt>1)=0`; `MUON 838 PSimHits ... (signal: 0 PSimHits ...)` | `ledger_12_L1T.txt`, section 5; `10_SIM/out/ledger_10_SIM.txt`, line 53 |
| 7611 muon digis, linked hits mostly early | CSC strips 1274 early, 340 late, 41 in time, 5561 without link | `11_DIGI/out/ledger_11_DIGI.txt`, line 20 |
| 10 ALCT, 9 CLCT, 5 LCT, 72 GEM pads in 44 clusters, no DT, no RPC, no shower | | `ledger_12_L1T.txt`, section 5 |
| the five stubs (table) | `EMTFHit:` lines, rho and z rounded | `ledger_12_L1T.txt`, section 5 |
| 1.25 and 1.17 GeV muons, Delta R 0.20, born at z 2.83 and 3.15 m, pion decays in flight | | `stubtruth` output (Step 4) |
| library event 92's muon in crossing -11, 275 ns before | 11 x 25 ns | `chapter_11_DIGI.md`, "The numbers", Step 6 ("The muon of bx -11") |
| quality 12, 8, 4 or more for single, double, open | `MU-QLTY_SNGL` 0xF000, `DBLE` 0xFF00, `OPEN` 0xFFF0 | `menus` output (Step 6) |
| What 2025 changed: nothing | steps 4 and 5 identical | `out2024/compare_12_L1T.txt`, section (1): no line of section 5 differs |

### Step 4, yellow: the 2025 CSC shower thresholds are set but not read (release CMSSW_15_0_5)

    show $R/L1Trigger/CSCTriggerPrimitives/python/cscTriggerPrimitiveDigis_cfi.py 49 77-79     # line 76 is the comment "update shower thresholds for 2025 runs"
    show $R/L1Trigger/CSCTriggerPrimitives/python/params/showerParams.py 4 6-15 98
    show $R/L1Trigger/CSCTriggerPrimitives/src/CSCBaseboard.cc 6
    grep -n 'showerParam' 12_L1T/out/settings_12_L1T.txt | sed -n '1,16p' | cut -c1-120
    grep -o 'L1_\w*MuShower\w*' 12_L1T/out/l1t_12_L1T.log | sort -u

prints

```
== L1Trigger/CSCTriggerPrimitives/python/cscTriggerPrimitiveDigis_cfi.py:49
    showerParam = showerPSet.clone()
== L1Trigger/CSCTriggerPrimitives/python/cscTriggerPrimitiveDigis_cfi.py:77-79
from Configuration.Eras.Modifier_run3_CSC_2025_cff import run3_CSC_2025
run3_CSC_2025.toModify( cscTriggerPrimitiveDigis,
                      showerParams = showerPSet_2025.clone()
== L1Trigger/CSCTriggerPrimitives/python/params/showerParams.py:4
showerPSet = cms.PSet(
== L1Trigger/CSCTriggerPrimitives/python/params/showerParams.py:6-15
    ## 0: cathode-only (TMB/OTMB)   1: anode-only (from ALCT board)   2: cathode or anode   3: cathode and anode
== L1Trigger/CSCTriggerPrimitives/python/params/showerParams.py:98
showerPSet_2025 = cms.PSet(
== L1Trigger/CSCTriggerPrimitives/src/CSCBaseboard.cc:6
      showerParams_(conf.getParameterSet("showerParam")) {}
297:   showerParam.anodeShower.minLayersCentralTBin     5
299:   showerParam.anodeShower.showerThresholds         [140, 140, 140, 140, 140, 140, 7, 14, 18, ...
303:   showerParam.cathodeShower.showerThresholds       [100, 100, 100, 10000, 10000, 10000, 10000, ...
304:   showerParam.source                               [3, 1, 1, 3, 1, 3, 1, 3, 1]
307:   showerParams.anodeShower.showerThresholds        [1000, 1000, 1000, 1000, 1000, 1000, 7, 14, 18, ...
312:   showerParams.source                              [1, 1, 1, 1, 1, 1, 1, 1, 1]
L1_SingleMuShower_Nominal
L1_SingleMuShower_Tight
L1_TwoMuShower_Loose
```

(abridged: the comment lines 6-15 are condensed to one line; the `grep` prints the 16 `showerParam`/`showerParams`
lines of the first CSC producer, of which six are shown.) The nine chamber types of `source` are ME1/1, ME1/2, ME1/3,
ME2/1, ME2/2, ME3/1, ME3/2, ME4/1, ME4/2 (`showerParams.py`, the comments of lines 17-35); the thresholds come three per
type (loose, nominal, tight). The `_2024` run has the same `showerParam` and no `showerParams` (`out2024/settings_12_L1T.txt`).

### Step 4, yellow: the EMTF assigns pT with the 2017 engine (release CMSSW_15_0_5)

    show $R/L1Trigger/L1TMuonEndCap/python/simEmtfDigis_cfi.py 167
    show $R/L1Trigger/L1TMuonEndCap/src/EMTFSetup.cc 26-27

prints

```
== L1Trigger/L1TMuonEndCap/python/simEmtfDigis_cfi.py:167
stage2L1Trigger_2021.toModify(simEmtfDigis, RPCEnable = True, UseRun3CCLUT_OTMB = True, Era = 'Run3_2021')
== L1Trigger/L1TMuonEndCap/src/EMTFSetup.cc:26-27
  } else if (era() == "Run3_2021") {
    pt_assign_engine_ = std::make_unique<PtAssignmentEngine2017>();  //TODO - implement ver 2021
```

`stage2L1Trigger_2021` is in `Run3` and hence in `Run3_2025`; the payloads are in the overview (`conddb list`).

### Step 4, red: Phase-2 keeps the Run-3 track finders, on payloads of 2018 to 2022 (release CMSSW_15_0_5)

    show $R/L1Trigger/L1TMuon/python/simDigis_cff.py 111
    show $R/L1Trigger/Configuration/python/SimL1Emulator_cff.py 134-143
    conddb list 150X_mcRun4_realistic_v1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^L1TMuon' | awk '{print $1, $3}'

prints

```
== L1Trigger/L1TMuon/python/simDigis_cff.py:111
phase2_trigger.toReplaceWith(SimL1TMuonTask, cms.Task(SimL1TMuonCommonTask, simTwinMuxDigis, simBmtfDigis, simKBmtfStubs, simKBmtfDigis, simEmtfDigis, simOmtfDigis, simGmtCaloSumDigis, simGmtStage2Digis, ...))
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:134-143
from L1Trigger.L1TMuonOverlapPhase2.simOmtfPhase2Digis_cfi import *
_phase2_siml1emulator.add(simOmtfPhase2Digis)
...
_phase2_siml1emulator.add(simEmtfDigisPhase2)
L1TMuonBarrelParamsRcd L1TMuonBarrelParams_Stage2v1_2018_mc
L1TMuonEndCapForestRcd L1TMuonEndCapForest_v8_Run3_2022_mc
L1TMuonEndCapParamsRcd L1TMuonEndCapParams_Run3_2022_mc
L1TMuonGlobalParamsRcd L1TMuonGlobalParams_Stage2v0_2018_mc
L1TMuonOverlapParamsRcd L1TMuonOverlapParams_static_2023_mc
```

### Step 5: the global muon trigger

| number in the chapter | value | source |
|---|---|---|
| 108 candidates, 36 processors, 8 muons | 3 x (12 + 12 + 12) | table 12.5; the uGMT output |
| pT 0.5 GeV, eta 0.010875, phi 2 pi / 576 | | `MicroGMTMatchQualFineLUT.cc` line 30; `MicroGMTConfiguration.cc` lines 17-24 |
| cancel modes | `coordinate`, `kftracks` | `settings_12_L1T.txt`, lines 837, 840 |
| 180 algorithms with a muon | by name: Mu 180 | `out2024/compare_12_L1T.txt`, section (6) |
| none | `uGMT muons 0` | `ledger_12_L1T.txt`, section 5 |

### Step 5, yellow: two barrel track finders run, the uGMT reads one (release CMSSW_15_0_5)

    show $R/L1Trigger/L1TMuon/python/simDigis_cff.py 96
    show $R/L1Trigger/L1TMuon/python/simGmtStage2Digis_cfi.py 10 41 48 55 62
    edmDumpEventContent 12_L1T/out/step4_L1_12_L1T.root | grep RegionalMuonCand | grep '"BMTF"'

prints

```
== L1Trigger/L1TMuon/python/simDigis_cff.py:96
stage2L1Trigger.toReplaceWith(SimL1TMuonTask, cms.Task(SimL1TMuonCommonTask, simTwinMuxDigis, simBmtfDigis, simKBmtfStubs, simKBmtfDigis, simEmtfDigis, ...))
== L1Trigger/L1TMuon/python/simGmtStage2Digis_cfi.py:10
    barrelTFInput  = cms.InputTag("simKBmtfDigis", "BMTF"),
== L1Trigger/L1TMuon/python/simGmtStage2Digis_cfi.py:41
stage2L1Trigger.toModify(simGmtStage2Digis, barrelTFInput = cms.InputTag("simBmtfDigis", "BMTF"),
== L1Trigger/L1TMuon/python/simGmtStage2Digis_cfi.py:48
stage2L1Trigger_2017.toModify(simGmtStage2Digis, barrelTFInput = cms.InputTag("simBmtfDigis", "BMTF"),
== L1Trigger/L1TMuon/python/simGmtStage2Digis_cfi.py:55
stage2L1Trigger_2018.toModify(simGmtStage2Digis, barrelTFInput = cms.InputTag("simBmtfDigis", "BMTF"),
== L1Trigger/L1TMuon/python/simGmtStage2Digis_cfi.py:62
stage2L1Trigger_2021.toModify(simGmtStage2Digis, barrelTFInput = cms.InputTag("simKBmtfDigis", "BMTF"),
BXVector<l1t::RegionalMuonCand>       "simBmtfDigis"              "BMTF"            "L1"
BXVector<l1t::RegionalMuonCand>       "simKBmtfDigis"             "BMTF"            "L1"
```

The effective `barrelTFInput` of the job is `simKBmtfDigis:BMTF` (`settings_12_L1T.txt`, line 836).

### Step 6: the global trigger

| number in the chapter | value | source |
|---|---|---|
| 12 jets, 12 e/gamma, 12 tau, 8 muons; 512 bits | `NumberL1Muon 8`, `NumberL1EGamma 12`, `NumberL1Jet 12`, `NumberL1Tau 12`, `NumberPhysTriggers 512` | `L1Trigger/L1TGlobal/python/GlobalParameters_cff.py`, lines 21-37 (loaded by `SimL1Emulator_cff.py`, line 56) |
| 465 algorithms, 481 conditions; scale set of May 2024 | `nAlgorithms=465 nConditions=481 scaleSet=scales_2024_05_15` | `l1t_12_L1T.log`, line 200 |
| JET35[JET-ETA_2p52], 2.523; mass_inv ... MASS_MIN_800 | `JET-ETA_2p52[type 1: -2.523..2.523]` | `ledger_12_L1T.txt`, section 6 (expressions); `l1t_12_L1T.log`, line 264 (`condition: name=SingleJET_i224`) |
| 180 muon, 112 e/gamma, 30 tau, 119 jets and sums; 8 CICADA, 7 AXO; 15 introduced in 2024 (none in 2023) | | `out2024/compare_12_L1T.txt`, section (6); `menus` output (Step 6) |
| CICADA input: 18 x 14 regions | `252 calorimeter regions. 18 phi * 14 eta` | `L1Trigger/L1TCaloLayer1/plugins/L1TCaloSummary.cc`, line 199 |
| 54 fire; 8 without an object; 46 | | `ledger_12_L1T.txt`, section 6; `out2024/compare_12_L1T.txt`, section (6) |
| table 12.6: margins | 120 passed by 2.5, 180 failed by 57.5; 120er2p5 failed by 26.5; HTT 120 +12.5, 160 -27.5; ETMHF 70 +8.5, 80 -1.5; SingleEG8er2p5 -2.0; CICADA 55.1 vs 50, Loose 60 failed by 4.9 | `ledger_12_L1T.txt`, section 6, "the ladders"; `menus` output |
| table 12.6: who satisfies what | | `ledger_12_L1T.txt`, section 6, "the objects behind the conditions" |
| 22 algorithms on the two signal jets alone, 24 others | 4 + 2 + 6 + 3 + 7; 46 - 22 | table 12.6; `out2024/compare_12_L1T.txt`, section (6) |
| the dijet mass: Delta eta 2.22 / 4.39, Delta phi 2.98 / 1.41, 5.64 / 40.3, 64 600 / 192 600 GeV^2, 359 / 621 GeV; Min700 failed | | `mass` output (Step 6); `algo:` line of `..._Mass_Min700_ETMHF65 initial=0` |
| `fired:` line of `L1_SingleJet90`, bit 302 | | `l1t_12_L1T.log`, `fired: bit=302` (wrapped in two lines in the chapter) |
| margins 32.5 and 3.5 GeV; 33 GeV lower | 122.5 - 90, 93.5 - 90; 122.5 - 33 = 89.5 < 90, so only the b jet would remain | `ledger_12_L1T.txt`, section 6 |
| table 12.7 | | `seeds` output (Step 6) |
| What 2025 changed: 30 of 408, 22 on an object, 14 on the signal jets; 26 in both, 28 only 2025, 4 only 2024; 25 new; two double-tau gone; HTT160er, DoubleJet40er2p5 on 32.0 and 40.0 (28.0, 39.0); ETMHF 69.0; CICADA 82.3 vs 113 and more; 86.2 and 51.5 with the other model; 120.0; 30.0 and 32.5 | | `out2024/compare_12_L1T.txt`, sections (1), (3), (4), (6); `menus` output |

### Step 6, yellow: the simulation has no prescales, so every event is accepted (release CMSSW_15_0_5)

    show $R/L1Trigger/L1TGlobal/python/simGtStage2Digis_cfi.py 20-21
    show $R/L1Trigger/L1TGlobal/python/simGtExtFakeProd_cfi.py 7-10
    grep -E 'ZeroBias  |FinalOR' 12_L1T/out/ledger_12_L1T.txt | head -2

prints

```
== L1Trigger/L1TGlobal/python/simGtStage2Digis_cfi.py:20-21
    AlgorithmTriggersUnmasked = cms.bool(True),
    AlgorithmTriggersUnprescaled = cms.bool(True),
== L1Trigger/L1TGlobal/python/simGtExtFakeProd_cfi.py:7-10
                                  setBptxAND = cms.bool(True),
                                  setBptxPlus = cms.bool(True),
                                  setBptxMinus = cms.bool(True),
                                  setBptxOR = cms.bool(True),
FinalOR 1; 54 of 465 algorithms fire (54 after prescales and masks); CICADA score: 55.0781
   473 L1_ZeroBias                                                EXT_ZeroBias_BPTX_AND_VME
```

The prescale payloads `L1TGlobalPrescalesVetos_passThrough_mc` and `L1TGlobalPrescalesVetosFract_passThrough_mc` are
those of the overview's `conddb list`; the same in the 2024 and the Phase-2 tags.

### Step 6, red: the Phase-2 menu is "the first prototype menu" (release CMSSW_15_0_5)

    show $R/Configuration/Applications/python/ConfigBuilder.py 1597
    S=$R/L1Trigger/Configuration/python/Phase2GTMenus
    show $S/step1_2024.py 1
    cat $S/SeedDefinitions/step1_2024/*.py | grep -c 'algorithms.append'
    show $S/SeedDefinitions/step1_2024/l1tGTMenu_hadr_metSeeds_cff.py 23-28 43 46
    show $S/SeedDefinitions/step1_2024/l1tGTMenuObjects_cff.py 30-33

prints

```
== Configuration/Applications/python/ConfigBuilder.py:1597
            defaultMenuFile = "step1_2024"
== L1Trigger/Configuration/python/Phase2GTMenus/step1_2024.py:1
# The first prototype menu
40
== L1Trigger/Configuration/python/Phase2GTMenus/SeedDefinitions/step1_2024/l1tGTMenu_hadr_metSeeds_cff.py:23-28
SinglePuppiJet230 = l1tGTSingleObjectCond.clone(
    l1tGTsc4Jet.clone(),
    regionsMinPt = get_object_thrs(230, "CL2JetsSC4", "default"),
)
pSinglePuppiJet230 = cms.Path(SinglePuppiJet230)
algorithms.append(cms.PSet(expression = cms.string("pSinglePuppiJet230")))
== .../l1tGTMenu_hadr_metSeeds_cff.py:43
    collection1 = l1tGTsc4Jet_er5.clone(
== .../l1tGTMenu_hadr_metSeeds_cff.py:46
    collection2 = l1tGTsc4Jet_er5.clone(
== .../l1tGTMenuObjects_cff.py:30-33
l1tGTsc4Jet = cms.PSet(
    tag = cms.InputTag("l1tGTProducer", "CL2JetsSC4"),
    minEta = cms.double(-2.4),
    maxEta = cms.double( 2.4),
```

`get_object_thrs(230, ...)` converts the offline-equivalent 230 GeV into online thresholds with the scalings of
`l1tGTObject_scalings.py`. The bbar jet at eta -3.75 is outside |eta| < 2.4, the b jet has 117.8 GeV
(chapter 07).

### Step 6, red: a Phase-2 sample carries a Run-3 decision of the 2023 menu (release CMSSW_15_0_5)

    show $R/L1Trigger/Configuration/python/SimL1Emulator_cff.py 40-49 62 278-279
    show $R/Configuration/AlCa/python/autoCond.py 111
    conddb list 150X_mcRun4_realistic_v1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(L1TUtmTriggerMenu|L1TCaloParams|L1TGlobalPrescalesVetos)Rcd' | awk '{print $1, $3}'

prints

```
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:40-49
SimL1EmulatorCoreTask = cms.Task(
    SimL1TCalorimeterTask,
    ...
    SimL1TGlobalTask
)
SimL1EmulatorCore = cms.Sequence(SimL1EmulatorCoreTask)

SimL1EmulatorTask = cms.Task(SimL1EmulatorCoreTask)
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:62
_phase2_siml1emulator = SimL1EmulatorTask.copy()
== L1Trigger/Configuration/python/SimL1Emulator_cff.py:278-279
from Configuration.Eras.Modifier_phase2_trigger_cff import phase2_trigger
phase2_trigger.toReplaceWith( SimL1EmulatorTask , _phase2_siml1emulator)
== Configuration/AlCa/python/autoCond.py:111
    'phase2_realistic'             :    '150X_mcRun4_realistic_v1'
L1TCaloParamsRcd L1TCaloParams_static_2022_v0_2_mc
L1TGlobalPrescalesVetosRcd L1TGlobalPrescalesVetos_passThrough_mc
L1TUtmTriggerMenuRcd L1Menu_Collisions2023_v1_2_0_xml
```

The copied task holds the Run-3 calorimeter and global tasks (lines 40-49; their `simDigis_cff.py` files have no
Phase-2 modifier) and the muon task, which under `phase2_trigger` still lists the Run-3 finders and the uGMT
(`L1Trigger/L1TMuon/python/simDigis_cff.py`, line 111; Step 4, red). The Phase-2 workflow runs with
`auto:phase2_realistic_T33`, whose L1 records are those of `150X_mcRun4_realistic_v1` (Step 1, red, first box).

### The 2024 and the 2025 settings (Rule D5)

What differs between the two global tags for this chapter (the L1-related records; `conddb list` of
`150X_mcRun3_2024_realistic_v2` and `150X_mcRun3_2025_realistic_v1`, the lines that differ):

| record | 2024 | 2025 | where it acts |
|---|---|---|---|
| `L1TUtmTriggerMenuRcd` | `L1Menu_Collisions2024_v1_3_0_xml`: 408 algorithms | `L1Menu_Collisions2025_v1_0_0_xml`: 465 (73 new, 16 gone) | step 6 |
| 9 `EcalTPG*Rcd` | `CrystalStatus_2024`, `FineGrainStripEE_2022`, `LinearizationConst_2024`, `LutIdMap_2018`, `Pedestals_2024`, `PhysicsConst_2018`, `Spike_2022`, `StripStatus_2024`, `TowerStatus_2024` | the `2025_mc` (and `TL470fb_moy_2025_mc`) versions | step 1 |
| `HcalTPChannelParametersRcd` | `HcalTPChannelParameters_2022_v1.1_mc` | `HcalTPChannelParameters_2024_v2.0_mc` (same weights) | step 1 |
| `HcalRespCorrsRcd` | `HcalRespCorrs_2024_v1.0_mc` | `HcalRespCorrs_2025_MOY_v3_mc` | step 1 (the HCAL LUT) |
| CICADA model (`stage2L1Trigger_2025`) | `CICADAModel_v2p1p2` | `CICADAModel_v2p2p0` | step 2 |
| CSC `showerParams` (`run3_CSC_2025`) | absent | `showerPSet_2025`, read by no module | none |

The same in both: `L1TCaloParams_static_2024_v0_1_mc`, the five muon payloads, the pass-through prescales,
`HcalTPParameters_2019_v1.0_mc`, `HcalLutMetadata_2019_v1.0_mc`, the modules and every other parameter of
`settings_12_L1T.txt`. The input changed too: the frames of chapter 11 were made with the 2025 payloads (chapter 11
compares them). The event, step by step (`out2024/compare_12_L1T.txt`; GeV):

| | 2024 | 2025 |
|---|---|---|
| step 1: primitives with ET > 0, sum ET | 1529, 1701.5 | 1715, 1804.0 |
| ECAL EB; EE: n, sum ET, largest | 304, 202.5, 4.0; 143, 158.0, 7.0 | 428, 292.0, 4.5; 167, 136.5, 7.0 |
| ECAL rings 26-28: n, sum, largest | 53, 78.0, 4.0 | 74, 59.0, 3.5 |
| HCAL HB / HE / HF: n, sum ET | 120, 107.0 / 261, 192.0 / 701, 1042.0 | 190, 155.0 / 225, 156.0 / 705, 1064.5 |
| step 2: all in -> out (towers with ET > 0) | 1701.5 -> 1350.5 (1693) | 1804.0 -> 1443.0 (1799) |
| step 3: bbar jet: window, rings, pileup, ET | 166.0, 418, 52.0, 120.0 | 170.0, 429, 53.5, 122.5 |
| b jet: window, rings, pileup, ET | 56.0, 91, 11.0, 97.5 | 56.0, 107.5, 13.0, 93.5 |
| the two other jets | 40.0 (0.65, -0.41), 32.0 (0.48, -2.76) | 39.0 (0.65, -0.41), 28.0 (0.39, -2.85) |
| ETT / HTT / ETMHF | 546.5 / 169.5 / 69.0 | 625.0 / 132.5 / 78.5 |
| steps 4 and 5 | 5 CSC stubs, none in crossing 0, no candidate | identical |
| step 6: fired (on an object; signal jets alone) | 30 of 408 (22; 14) | 54 of 465 (46; 22) |
| CICADA score; thresholds | 82.3; 113, 116, 121, 127, 131 | 55.1; 50, 60, 70, 80, 90, 110, 125, 135 |
| `L1_SingleJet120`, `L1_SingleJet90` margins on the bbar jet | 0.0, 30.0 | 2.5, 32.5 |

The CICADA scores with the model of the other year (`out2024/compare_12_L1T.txt`, section (4)): 2024 input with the
2025 model 51.508, 2025 input with the 2024 model 86.188.

### Moved, condensed or dropped from the V1 chapter

- The ledger section (B4) went into Step 6: the decision, the 54 algorithms, `L1_SingleJet90` in detail (Rule G2-1),
  the funnel and the object display. The displays stay in their steps.
- "Open problems for Phase-2" (B5) became the nine red boxes; each was re-checked in the release and its evidence is
  above. Not kept, because they belong to other stages or could not be made into one-problem boxes: the
  "ballpark"/"to be tuned" PUPPI comments of `l1ctLayer1_cff.py`, the histogram vertex finder, the scalings file, the
  b-tagging input of `L1GTProducer.cc`, the hadron calibrations `110X` of `pfClustersFromCombinedCalo_cff.py`.
- Dropped tables and figures: "the trigger at a glance" (`tab:12_glance`, its entries are in the steps), the Layer-1
  display `fig:12_l1` (replaced by figure 12.6, which shows the towers with the jets), the calibration curve
  `fig:12_calib` (replaced by the multiplier and addend of the lookup table, reproduced by `jetcalib`), the uGMT table
  `tab:12_gmt` (empty for this event), the merged jet tables (`tab:12_alljets` into table 12.4), the ledger table
  `tab:12_ledger`.
- Dropped from the text: the history of the bx -1..1 version ("Until 21 November 2026 ...", the three-crossing kaon muon,
  1047.5 against 428.5 GeV, the twelve 2024 L1 jets in ring 28): it relied on `test/tmp/out_bx-1to1/`, which is not an
  output of the current chain; the 0.08 of the DCC zero suppression (chapter 13); the 387 GeV generator dijet mass (no
  output prints it); the "same in `HLT_GRun_cff.py`" remark (only `HLT_2025v10_cff.py` is checked now).
- Corrected against V1:
  - the out-of-time responses: -2: -0.256 (V1 -0.262), -1: +0.502 (+0.496), +1: +0.749 (+0.753), +2: +0.294 (+0.297);
    early sum -1.989 (-1.997), late +1.048 (+1.056); recomputed with the dense pulse of `EcalShapeBase.cc`;
  - the HGCAL trigger geometry is `HGCalTriggerGeometryV9Imp2`, not `V9Imp3`;
  - the jet calibration is a multiplier, capped at 1.998, plus an addend (8.0 GeV for the b jet), not one factor of
    2.17 (the "calibration" column of the log is the effective ratio);
  - the 2024 python `caloParams_2024_v0_1_cfi.py` does not reproduce the payload "with the same numbers": its PUS
    type and its calibration file differ, and that file is not in the release;
  - the HCAL change between the years is not the weights of `HcalTPChannelParameters` (the same, 120 and 110, in
    both payloads);
  - the ECAL loss of Layer-1 is 49.5 GeV net, 51.5 GeV in rings 26-28 against a small gain elsewhere (V1: "all in the
    last three rings");
  - the `fired:` line of `L1_SingleJet90` carries `final=1`;
  - `L1TCaloParamsO2ORcd` is read by Layer-2 (as a prototype), and the ETM threshold is a lookup table of the payload,
    not the file `metPumLUT_2023v0_puppiMet_fit.txt` (absent from the release).
