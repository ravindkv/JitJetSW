# [E+-] Chapter 11, DIGI: technical companion

The technical companion of `doc/chapter/chapter_11_DIGI.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6).

What is new here and explained here: the `DIGI` step (`-s DIGI:pdigi_valid`) and its digitisers, the cut of the step
at the front-ends (`python/digiReadout_cff.py`, function `frontEnd`), the playback of the chapter-10 mixing, the
`DigiAnalyzer` (`plugins/DigiAnalyzer.cc`) and the scripts `common/digiThresholds.py`, `common/digiLedger.py`,
`11_DIGI/digiExamples_11_DIGI.py` and `11_DIGI/digiFileCounts_11_DIGI.py`. Explained elsewhere and only pointed to:
`--era`, `--conditions`, `--beamspot` and `--geometry` in `chapter_08_PU.md`; `--pileup`, `--pileup_input`, the
`MixingModule`, its secondary source and its random draw in `chapter_10_SIM.md` (Step 6).

This is the last chapter with the three samples (Rule H): from chapter 12 on only the mixed event is followed, so
everything a later chapter needs about the signal alone is computed here. History of the outputs: since 21 November
2026 the chapter mixes bx -12..3 (the outputs of the bx -1..1 version are in `test/tmp/out_bx-1to1/11_DIGI/out/`);
since 5 December 2026 the job stops at the front-ends and the trigger primitives and the readout are made by chapters
12 and 13 (the outputs before the split are in `test/tmp/out_before_split/11_DIGI/`).

## Overview

```mermaid
flowchart LR
  sig["10_SIM/out/step2_SIM_signal_10_SIM.root<br/>(11a) the signal"] --> drv
  lib["10_SIM/out/step2_SIM_pileup_10_SIM.root<br/>the library; event 747 = (11b)"] --> drv
  mixin["10_SIM/out/step3_MIX_10_SIM.root<br/>signal + CrossingFramePlaybackInfoNew<br/>(11a+11b)"] --> drv
  drv["cmsDriver.py step3 -s DIGI:pdigi_valid<br/>+ frontEnd of python/digiReadout_cff.py"] --> cfg["11_DIGI/step3_DIGI_CASE_11_DIGI_cfg.py"]
  cfg --> run["cmsRun: mix (MixingModule) with the<br/>pixel, strip, ecal, hcal digitisers,<br/>then simMuonDT/CSC/RPC/GEMDigis"]
  run --> out["out/step3_DIGI_CASE_11_DIGI.root"]
  out --> ana["DigiAnalyzer<br/>plugins/DigiAnalyzer.cc"] --> pdf["digiAnalyzer_CASE_11_DIGI<br/>.pdf .png .log"]
  pdf --> led["common/digiLedger.py"] --> ledger["ledger_11_DIGI.txt"]
  cfg --> thr["common/digiThresholds.py"] --> thrt["thresholds_11_DIGI.txt"]
  out --> ex["11_DIGI/digiExamples_11_DIGI.py"] --> ext["examples_11_DIGI.txt"]
  out --> cnt["11_DIGI/digiFileCounts_11_DIGI.py"] --> cntt["counts_11_DIGI.txt"]
  out --> next["chapters 12_L1T and 13_FED"]
```

Three `cmsDriver.py` commands write the DIGI configurations (CASE = signal, pileup, mixed), three `cmsRun` jobs run
them on one event each, and the analysis reads the three files: the `DigiAnalyzer` draws and counts the digis, the
ledger puts the three logs side by side, two FWLite scripts give the worked examples and the frame and truth counts.
The mixed file is the input of chapters 12 (trigger primitives, Level-1) and 13 (readout, DIGI2RAW).

### How to run

    ./11_DIGI/run_11_DIGI.sh          # the chapter: three DIGI jobs in parallel, then the analysis
    ./11_DIGI/run_11_DIGI_2024.sh     # the year comparison (Rule D5): the same on the 2024 settings, into 11_DIGI/out2024/

`run_11_DIGI.sh` takes `PU=60`, `BUNCHES=-12,3`, `SKIP=746`, `NPU=64` and `YEAR=2025` from `common/jitjet_common.sh`
(chapters 08-14) and has these variables of its own: `CASES="signal pileup mixed"`, `REUSE=1` (keep existing DIGI
files), `ECAL_MIN_AMP=15` and `HCAL_MIN_AMP=20` (the cuts of the drawing, ADC counts above pedestal); the common ones
are `RUN=0` (only write the configurations), `ANALYZE=0` (skip the analysis) and `PNG=0` (no PNG pages; the default is
1 for chapters 09-14). Library event 747 is `SKIP + 1`. `run_11_DIGI_2024.sh` sets `YEAR=2024`
(`auto:phase1_2024_realistic`, `Run3_2024`), writes into `out2024/`, digitises the signal and library event 747 with
the commands below (configurations `step3_DIGI_{signal,pileup}_2024_11_DIGI_cfg.py`), links the 2024 mixed file that
`12_L1T/run_12_L1T_2024.sh` makes (`12_L1T/out2024/step3_DIGI_mixed_11_DIGI.root`: the mixed configuration of this
chapter on the 2024 settings, same playback; run that script first) and runs the same analysis; its variables are
`REUSE=1`, `ANALYZE=1`, `PNG=0`, `ECAL_MIN_AMP=15`, `HCAL_MIN_AMP=20`. The times are in `11_DIGI/run_11_DIGI.log`:
the DIGI jobs take 21 s (signal, pileup) and 41 s (mixed, 995 library events read), the analyzers under half a minute
each without the PNG pages.

### The cmsDriver.py commands

Copied from the headers of the generated configurations (`11_DIGI/step3_DIGI_<case>_11_DIGI_cfg.py`, "with command
line options"; `$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
# (11a) the signal alone
cmsDriver.py step3 --filein file:$J/test/10_SIM/out/step2_SIM_signal_10_SIM.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended \
  -n -1 -s DIGI:pdigi_valid --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step3_DIGI_signal_11_DIGI.root \
  --customise_commands "from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')" \
  --python_filename $J/test/11_DIGI/step3_DIGI_signal_11_DIGI_cfg.py --no_exec

# (11b) library event 747 alone
cmsDriver.py step3 --filein file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended \
  -n -1 -s DIGI:pdigi_valid --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step3_DIGI_pileup_11_DIGI.root \
  --customise_commands "from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:747')" \
  --python_filename $J/test/11_DIGI/step3_DIGI_pileup_11_DIGI_cfg.py --no_exec

# (11a+11b) the signal with PU = 60 per bunch crossing in bx -12..3, the collisions of the chapter-10 mixing (playback)
cmsDriver.py step3 --filein file:$J/test/10_SIM/out/step3_MIX_10_SIM.root \
  --pileup "AVE_60_BX_25ns,{'N': 60, 'B': (-12, 3)}" --pileup_input file:$J/test/10_SIM/out/step2_SIM_pileup_10_SIM.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended \
  -n -1 -s DIGI:pdigi_valid --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --fileout file:step3_DIGI_mixed_11_DIGI.root \
  --customise_commands "from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)\nprocess.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')\nprocess.mix.input.sequential = cms.untracked.bool(True)\nprocess.mix.playback = cms.untracked.bool(True)" \
  --python_filename $J/test/11_DIGI/step3_DIGI_mixed_11_DIGI_cfg.py --no_exec
```

The arguments new in this chapter (the others: `chapter_08_PU.md`, `chapter_10_SIM.md`):

| argument | meaning |
|---|---|
| `-s DIGI:pdigi_valid` | the step: the sequence `pdigi_valid` of `Configuration/StandardSequences/python/Digi_cff.py` (below) |
| `--filein` | the SIM file of the signal (11a), the library (11b), or the chapter-10 mixing output `step3_MIX_10_SIM.root`, the signal plus the `CrossingFramePlaybackInfoNew` of its mixing (11a+11b) |
| `--datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG` | the full debug content: every digi and link collection, the SIM products of the signal, the truth |
| `--customise_commands` | python appended to the configuration: `frontEnd(process)` (below), the event (`eventsToProcess` 1:1:1 or 1:1:747), and for (11a+11b) `process.mix.input.sequential = True` (the library is read from its first event) and `process.mix.playback = True` (Step 1) |
| `--conditions auto:phase1_2025_realistic --era Run3_2025` | as in chapter 08; here the global tag matters: the digitisers read pedestals, noise, gains, laser transparencies, Lorentz angles and SiPM parameters from it, and the 2024 and 2025 tags differ for six of them (The numbers, "The 2024 and the 2025 settings"); `Run3_2025` adds nothing used by this step to `Run3_2024` |
| `--pileup`, `--pileup_input` | as in chapter 10 (Step 6 of its companion): Poisson mean 60 in bx -12..3, the library as secondary source; only for (11a+11b). Without `--pileup` cmsDriver loads `mixNoPU_cfi`, the same module with no secondary source |

### The cmsRun jobs

    cd 11_DIGI/out
    cmsRun ../step3_DIGI_signal_11_DIGI_cfg.py > step3_DIGI_signal_11_DIGI.log 2>&1
    cmsRun ../step3_DIGI_pileup_11_DIGI_cfg.py > step3_DIGI_pileup_11_DIGI.log 2>&1
    cmsRun ../step3_DIGI_mixed_11_DIGI_cfg.py  > step3_DIGI_mixed_11_DIGI.log  2>&1

What the configuration holds (`step3_DIGI_mixed_11_DIGI_cfg.py`): `process = cms.Process('DIGI', Run3_2025)`; the
`MixingModule` from `SimGeneral.MixingModule.mix_POISSON_average_cfi` (for (11a) and (11b) `mixNoPU_cfi`) with
`process.mix.digitizers = cms.PSet(process.theDigitizersValid)`, `bunchspace = 25`, `minBunch = -12`, `maxBunch = 3`,
`input.nbPileupEvents.averageNumber = 60`; the `RandomNumberGeneratorService`, in which `mix` has one engine (seed
12345) shared by every digitiser inside it, the muon digitisers each their own; `Digi_cff`, `GeometryRecoDB_cff`,
`MagneticField_cff`, the global tag; a `PoolSource` whose `inputCommands` drop the generator jets, particles and MET
(remade under `DIGI` by `fixGenInfoTask`); the path `digitisation_step = cms.Path(process.pdigi_valid)` and the
`FEVTDEBUG` output.

What `pdigi_valid` runs (`Configuration/StandardSequences/python/Digi_cff.py`): `generatorSmeared` (passed through),
`randomEngineStateProducer`, `mix`, the calorimeter task of `SimCalorimetry/Configuration/python/SimCalorimetry_cff.py`
(trigger primitives, selective readout and zero suppression: all taken out by `frontEnd`), the muon task of
`SimMuon/Configuration/python/SimMuon_cff.py` (`simMuonCSCDigis`, `simMuonDTDigis`, `simMuonRPCDigis`,
`simMuonGEMDigis`), the PPS task, `addPileupInfo`, `genPUProtons`, `fixGenInfoTask` and the pruning of the links and
the truth (`prunedDigiSimLinks`, `prunedTrackingParticles`). The pixel, strip, ECAL and HCAL digitisers are not modules
of the path: they are the parameter sets of `process.mix.digitizers` (`SimGeneral/MixingModule/python/digitizers_cfi.py`:
`pixel`, `strip`, `ecal`, `hcal`, `puVtx`, `mergedtruth`; `castor` removed by `run3_common`), accumulators that run
inside the `MixingModule` on the signal hits and on the pileup hits of every bunch crossing. `theDigitizersValid`
differs from `theDigitizers` only in the truth: it keeps the `TrackingParticle`s of the pileup too
(`mergedtruth.select.signalOnlyTP = False`).

What `frontEnd` (`python/digiReadout_cff.py`) changes: it deletes the six modules of the calorimeter task that belong
to the trigger and to the readout after the accept (`simEcalTriggerPrimitiveDigis`, `simHcalTriggerPrimitiveDigis`,
`simEcalDigis`, `simEcalPreshowerDigis`, `simHcalDigis`, `simHcalTTPDigis`) and adds `keep *_simEcalUnsuppressedDigis_*_*`
to the output, the frames of every crystal and the ES frames, which `FEVTDEBUG` does not keep
(`SimCalorimetry/Configuration/python/SimCalorimetry_EventContent_cff.py`, line 45 for the HCAL, line 36 for the ES
under premixing, line 51 for the EB under `run3_ecal_devel`). None of the six modules draws a random number, so the
digitisers draw what they draw in the production DIGI step: the tracker and muon digis are those of the version
before the split, digi for digi.

### The analysis of the chapter: the display and the ledger (B4)

    cd 11_DIGI/out
    cmsRun ../../common/digiAnalyzer_cfg.py inputFiles=file:$J/test/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root \
      outputFile=digiAnalyzer_mixed_11_DIGI.root maxEvents=1 eventsToProcess=1:1:1 \
      globalTag=auto:phase1_2025_realistic era=Run3_2025 geometry=DB:Extended \
      pdfFile=digiAnalyzer_mixed_11_DIGI.pdf pngPrefix=digiAnalyzer_mixed_11_DIGI savePNG=1 \
      calo=unsuppressed ecalMinAmp=15 hcalMinAmp=20 \
      sampleLabel="chapter 11_DIGI (11a+11b): signal + pileup digitised|PU = 60 per bx (Poisson), bx -12..3|the collisions of the chapter 10 mixing (playback)|calorimeters: every channel, drawn if >= 15 (ECAL) / 20 (HCAL) ADC" \
      > digiAnalyzer_mixed_11_DIGI.log 2>&1
    python3 ../../common/digiThresholds.py ../step3_DIGI_mixed_11_DIGI_cfg.py > thresholds_11_DIGI.txt
    python3 ../../common/digiLedger.py . 11_DIGI > ledger_11_DIGI.txt
    python3 ../digiExamples_11_DIGI.py . > examples_11_DIGI.txt 2> examples_11_DIGI.log
    python3 ../digiFileCounts_11_DIGI.py . 747 > counts_11_DIGI.txt 2> counts_11_DIGI.log

(the same `cmsRun` for `signal` with `eventsToProcess=1:1:1` and for `pileup` with `eventsToProcess=1:1:747`, each with
its own `sampleLabel`; the exact lines are in `11_DIGI/run_11_DIGI.log`).

The `DigiAnalyzer` reads the digi collections of "The output file", places every digi at its pixel or strip (module
topology), crystal or tower (`CaloGeometry`), wire or strip (muon geometries) and draws two pages, eta-phi (from the
signal vertex `genParticles:xyz0`) and r-z. Tracker and muon digis are attributed through their links: for every
channel the link with the largest charge fraction decides; `EncodedEventId` bx 0 event 0 is the signal, bx 0 event > 0
in-time pileup, bx < 0 early, bx > 0 late, no link "noise". The calorimeter frames are read from
`simEcalUnsuppressedDigis` and `simHcalUnsuppressedDigis` (`calo=unsuppressed`; chapter 13 uses `calo=readout`). Every
frame is counted (`nDigis`); its amplitude above pedestal decides whether it is drawn and summed (`above`,
`sumAmplitude`): ECAL, the largest of the 10 samples (gain-12 equivalent) minus the mean of the first 3; ES, the largest
of the 3 minus the first; HCAL, the two samples from the sample of interest (`hcalNSumTS = 2`) minus the mean of the
earlier ones (5 in HB/HE, 1 in the HF). The cuts `ecalMinAmp = 15` and `hcalMinAmp = 20` are cuts of the drawing, not
of the detector. Tracker and muon digis are thinned for the drawing (`maxDrawn = 8000` per subdetector); the counts are
exact. The signal `ak4GenJets` above 30 GeV are drawn as circles of radius 0.4.

| file | content |
|---|---|
| `digiAnalyzer_<case>_11_DIGI.pdf` | 2 pages: eta-phi, r-z (A4 MediaBox with a CropBox) |
| `digiAnalyzer_<case>_11_DIGI_etaphi_run1_event<E>.png`, `..._rz_...png` | the same pages as PNG (E = 1, or 747 for the pileup collision): figures 11.5-11.7 of the chapter |
| `digiAnalyzer_<case>_11_DIGI.log` | per subdetector `nDigis`, `signal / inTime / early / late / noLink` (tracker, muon) or `above`, `minAmp`, `sumAmplitude[ADC]` (calorimeters); the pileup per bunch crossing; the total |
| `thresholds_11_DIGI.txt` | every threshold-like parameter of the digitisers of the mixed configuration, then the full parameter sets |
| `ledger_11_DIGI.txt` | the three logs side by side (table 11.2 of the chapter) |
| `examples_11_DIGI.txt` | the worked examples (`digiExamples_11_DIGI.py`, FWLite; in full in "The numbers") |
| `counts_11_DIGI.txt` | `digiFileCounts_11_DIGI.py` (FWLite): pileup per bunch crossing, the calorimeter frames with the pedestal and noise of the ECAL ones, the ES frames, the `TrackingParticle`s by origin |

## Step 1: the mixing and the time windows

```mermaid
flowchart LR
  pb["CrossingFramePlaybackInfoNew<br/>of step3_MIX_10_SIM.root"] --> mix
  lib["library step2_SIM_pileup_10_SIM.root<br/>secondary source, sequential"] --> mix
  mix["mix: MixingModule<br/>SimGeneral/MixingModule<br/>playback = True, bx -12..3"] --> adj["Adjuster<br/>tof + 25 ns x bx, EncodedEventId"]
  adj --> cf["CrossingFrame per collection<br/>(transient)"] --> dig["accumulators in mix.digitizers<br/>pixel, strip, ecal, hcal"]
  mix --> pu["addPileupInfo: PileupInformation<br/>SimGeneral/PileupInformation"]
  mix --> tp["mix.digitizers.mergedtruth<br/>TrackingTruthAccumulator<br/>SimGeneral/TrackingAnalysis"]
```

### The commands

Nothing new on the command line beyond the customise lines of the overview: `process.mix.playback = True` makes
`MixingModule` read the `CrossingFramePlaybackInfoNew` of its input (`SimGeneral/MixingModule/plugins/MixingModule.cc`,
lines 416-425) instead of drawing the number of collisions per crossing and the library events again. Why the draw
cannot be repeated here is the yellow block of Step 6 of `chapter_10_SIM.md` ("the draw depends on the digitisers"); the
number seen in this chapter is in "The numbers", "Why playback". The window and the time shift: `minBunch = -12`,
`maxBunch = 3` (`mix_probFunction_25ns_PoissonOOTPU_cfi.py`, lines 11-12, the window of every Run-3 profile of the
release); `Adjuster.cc`, lines 30 and 44 (`timeOffset = bcr * bunchSpace`, `setTof(timeOfFlight() + timeOffset)`).

### Our analysis code

The hits that went into the digitisers, summed per subdetector from the station-TRK line of the chapter-10
`SimHitAnalyzer` logs (the bunch-crossing one is the `CrossingFrame` content):

    python3 - 10_SIM/out/simHits_signal_10_SIM.log 10_SIM/out/simHits_pileup_10_SIM.log 10_SIM/out/step3_MIX_10_SIM.log <<'EOF'
    import sys, re, collections
    for f in sys.argv[1:]:
        lines = open(f).read().splitlines()
        for i, l in enumerate(lines):
            if 'station TRK:' in l:
                c = collections.Counter()
                for sd, n in re.findall(r'(\w+)/\d+=(\d+)', lines[i + 1]): c[sd] += int(n)
                print(f.split('/')[-1], l.split(':', 1)[1].split(',')[0].strip(), '|',
                      ' '.join('%s %d' % (k, c[k]) for k in ('PXB', 'PXF', 'TIB', 'TID', 'TOB', 'TEC')),
                      '| pixels %d, strips %d' % (c['PXB'] + c['PXF'], sum(c.values()) - c['PXB'] - c['PXF']))
                break
    EOF

prints

```
simHits_signal_10_SIM.log 10272 PSimHits | PXB 929 PXF 973 TIB 1182 TID 975 TOB 1022 TEC 5191 | pixels 1902, strips 8370
simHits_pileup_10_SIM.log 136 PSimHits | PXB 8 PXF 19 TIB 0 TID 30 TOB 15 TEC 64 | pixels 27, strips 109
step3_MIX_10_SIM.log 2106681 PSimHits | PXB 243250 PXF 173112 TIB 336230 TID 180698 TOB 333155 TEC 840236 | pixels 416362, strips 1690319
```

The pileup per bunch crossing and the `TrackingParticle`s by origin are lines of `counts_11_DIGI.txt` (in "The
numbers"). The Phase-2 window of the red block is read from a Phase-2 DIGI configuration written by `cmsDriver.py
--no_exec` in a temporary directory (nothing runs, nothing is written in `test/`):

    TMPDIR=${TMPDIR:-/tmp} bash <<'XEOF'
    d=$(mktemp -d) && cd $d
    cmsDriver.py step2 -s DIGI:pdigi_valid --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
      --geometry ExtendedRun4D110 --datatier GEN-SIM-DIGI --eventcontent FEVTDEBUG --filein file:dummy.root -n 1 \
      --pileup AVE_200_BX_25ns --pileup_input file:dummy_pu.root --no_exec --python_filename ph2_cfg.py > driver.log 2>&1
    python3 - ph2_cfg.py <<'EOF'
    import sys, importlib.util
    spec = importlib.util.spec_from_file_location('ph2', sys.argv[1]); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); p = m.process; dg = p.mix.digitizers
    print('mix: minBunch', p.mix.minBunch.value(), 'maxBunch', p.mix.maxBunch.value(),
          'averageNumber', p.mix.input.nbPileupEvents.averageNumber.value())
    print('digitizers:', ', '.join('%s=%s' % (k, getattr(dg, k).accumulatorType.value()) for k in sorted(dg.parameterNames_())))
    px = dg.pixel.PixelDigitizerAlgorithm
    print('inner pixel: threshold', px.ThresholdInElectrons_Barrel.value(), 'smearing', px.AddThresholdSmearing.value(),
          'AddNoise', px.AddNoise.value(), 'AddInefficiency', px.AddInefficiency.value(), 'UseReweighting', px.UseReweighting.value())
    e = dg.ecal
    print('ECAL:', e.accumulatorType.value(), 'doEB', e.doEB.value(), 'doEE', e.doEE.value(), 'doES', e.doES.value(),
          'binOfMaximum', e.binOfMaximum.value(), 'photoelectrons/GeV EB', e.simHitToPhotoelectronsBarrel.value())
    n = p.HGCAL_noise_fC
    print('HGCal: noise_fC', ['%.4f' % v for v in n.values], '= electrons', [round(v / 1.602e-4) for v in n.values],
          'scaleByDose', n.scaleByDose.value(), '| charge collection', list(p.HGCAL_chargeCollectionEfficiencies.values),
          '| adcThreshold_fC', dg.hgceeDigitizer.digiCfg.feCfg.adcThreshold_fC.value())
    print('MTD: ETL meVPerMIP', dg.fastTimingLayer.endcapDigitizer.DeviceSimulation.meVPerMIP.value(),
          'IntegratedLuminosity', dg.fastTimingLayer.endcapDigitizer.DeviceSimulation.IntegratedLuminosity.value(),
          '| BTL DarkCountRate', dg.fastTimingLayer.barrelDigitizer.ElectronicsSimulation.DarkCountRate.value())
    print('HCAL: killHE', dg.hcal.killHE.value(), '| es_prefers', list(p.es_prefers_().keys()),
          '| es_hardcode iLumi', p.es_hardcode.iLumi.value(), 'hbUpgrade gain', list(p.es_hardcode.hbUpgrade.gain),
          'zsThreshold', p.es_hardcode.hbUpgrade.zsThreshold.value(), 'doRadiationDamage', p.es_hardcode.hbUpgrade.doRadiationDamage.value())
    print('muon task:', p.muonDigiTask.dumpPython().strip())
    print('RPC doBkgNoise', p.simMuonRPCDigis.doBkgNoise.value(), '| GEM instLumi', p.simMuonGEMDigis.instLumi.value(),
          'simulateBkgNoise', p.simMuonGEMDigis.simulateBkgNoise.value(), '| CSC doNeutrons', p.simMuonCSCDigis.doNeutrons.value())
    EOF
    XEOF

prints

```
mix: minBunch -3 maxBunch 3 averageNumber 200.0
digitizers: MC_fastTimingLayer=MtdTruthAccumulator, calotruth=CaloTruthAccumulator, ecal=EcalDigiProducer, ecalTime=EcalTimeDigiProducer, fastTimingLayer=MTDDigiProducer, hcal=HcalDigiProducer, hgceeDigitizer=HGCDigiProducer, hgchebackDigitizer=HGCDigiProducer, hgchefrontDigitizer=HGCDigiProducer, mergedtruth=TrackingTruthAccumulator, pixel=Phase2TrackerDigitizer, puVtx=PileupVertexAccumulator
inner pixel: threshold 1000.0 smearing False AddNoise False AddInefficiency False UseReweighting False
ECAL: EcalDigiProducer doEB True doEE False doES False binOfMaximum 6 photoelectrons/GeV EB 2250.0
HGCal: noise_fC ['0.3204', '0.3845', '0.3204'] = electrons [2000, 2400, 2000] scaleByDose False | charge collection [1.0, 1.0, 1.0] | adcThreshold_fC 0.672
MTD: ETL meVPerMIP 0.015 IntegratedLuminosity 1000.0 | BTL DarkCountRate 10.0
HCAL: killHE True | es_prefers ['es_prefer_fake_BadStrips', 'es_prefer_hcalHardcode'] | es_hardcode iLumi -1.0 hbUpgrade gain [0.0006252] zsThreshold 16 doRadiationDamage True
muon task: cms.Task(process.muonGEMDigiTask, process.simMuonCSCDigis, process.simMuonDTDigis, process.simMuonRPCDigis)
RPC doBkgNoise False | GEM instLumi 5 simulateBkgNoise False | CSC doNeutrons False
```

## Step 2: the pixels

```mermaid
flowchart LR
  hits["PSimHits TrackerHitsPixelBarrel/Endcap<br/>Low/HighTof, all crossings"] --> acc
  par["SiPixelSimParameters_cfi.py<br/>SimGeneral/MixingModule/python"] --> acc
  db["global tag: SiPixelLorentzAngleSim,<br/>SiPixel2DTemplateDBObject (reweighting),<br/>SiPixelQuality, gains"] --> acc
  acc["mix.digitizers.pixel<br/>SiPixelDigitizer + SiPixelDigitizerAlgorithm<br/>SimTracker/SiPixelDigitizer"] --> d["simSiPixelDigis<br/>DetSetVector of PixelDigi"]
  acc --> l["simSiPixelDigis<br/>DetSetVector of PixelDigiSimLink"]
  acc --> f["simSiPixelDigis<br/>PixelFEDChannel"]
```

### The commands

Nothing new on the command line. The parameters quoted in the chapter are printed by `digiThresholds.py` (the
`[mix.digitizers.pixel]` lines of `thresholds_11_DIGI.txt`, in "The numbers"); their release lines are in
`SimGeneral/MixingModule/python/SiPixelSimParameters_cfi.py`: Run-3 thresholds 43-46 (`_modifyPixelDigitizerForRun3`,
applied by `run3_common` at line 133), smearing 72-73, noise 76, readout noise 59, time window 92 and 95, the response
25-37 (`_modifyPixelDigitizerForPhase1Pixel`, applied by `phase1Pixel` at line 122), `UseReweighting = True` 38.
3.61 eV per pair and the diffusion: `SimTracker/SiPixelDigitizer/plugins/SiPixelDigitizerAlgorithm.cc`, lines 202-204;
the time cut, lines 841-842; the response `missCalibrate`, from line 2193.

### Our analysis code

The split of the mixed tracker digis by the bunch crossing of their largest link fraction (pixels and strips), and the
CSC strip links of Step 6:

    python3 - 11_DIGI/out/step3_DIGI_mixed_11_DIGI.root <<'EOF'
    import sys, collections, ROOT
    from DataFormats.FWLite import Events, Handle
    ROOT.gSystem.Load('libDataFormatsMuonDetId')
    def by_bx(digis, links, chan):
        out = collections.Counter()
        L = {ds.id: ds for ds in links}
        for ds in digis:
            best = {}
            if ds.id in L:
                for l in L[ds.id].data:
                    c = l.channel()
                    if c not in best or l.fraction() > best[c].fraction(): best[c] = l
            for d in ds.data:
                l = best.get(chan(d))
                if l is None: out['no link'] += 1
                else:
                    e = l.eventId(); out['signal' if (e.bunchCrossing(), e.event()) == (0, 0) else e.bunchCrossing()] += 1
        return out
    show = lambda c: ' '.join('%s:%d' % (k, c[k]) for k in sorted((k for k in c if isinstance(k, int))) ) + \
                     ' signal:%d no link:%d' % (c['signal'], c['no link'])
    h = {k: Handle(t) for k, t in (('pd', 'edm::DetSetVector<PixelDigi>'), ('pl', 'edm::DetSetVector<PixelDigiSimLink>'),
                                   ('sd', 'edm::DetSetVector<SiStripDigi>'), ('sl', 'edm::DetSetVector<StripDigiSimLink>'),
                                   ('cl', 'edm::DetSetVector<StripDigiSimLink>'))}
    for ev in Events('file:' + sys.argv[1]):
        ev.getByLabel('simSiPixelDigis', h['pd']); ev.getByLabel('simSiPixelDigis', h['pl'])
        ev.getByLabel(('simSiStripDigis', 'ZeroSuppressed'), h['sd']); ev.getByLabel('simSiStripDigis', h['sl'])
        ev.getByLabel(('simMuonCSCDigis', 'MuonCSCStripDigiSimLinks'), h['cl'])
        print('pixel digis by bx of the largest link fraction:', show(by_bx(h['pd'].product(), h['pl'].product(), lambda d: d.channel())))
        print('strip digis by bx of the largest link fraction:', show(by_bx(h['sd'].product(), h['sl'].product(), lambda d: d.strip())))
        pairs, ch = set(), collections.defaultdict(collections.Counter)
        for ds in h['cl'].product():
            cid = ROOT.CSCDetId(ds.id)
            for l in ds.data:
                e = l.eventId(); key = (e.bunchCrossing(), e.event())
                pairs.add((ds.id, l.channel(), key))
                if cid.endcap() == 2 and (cid.station(), cid.ring(), cid.chamber()) in ((1, 1, 20), (2, 1, 10), (3, 1, 11), (4, 1, 11)):
                    ch['ME%d/%d chamber %d' % (cid.station(), cid.ring(), cid.chamber())][key] += 1
        print('CSC strip links (layer, strip, collision) by bx:', ' '.join('%d:%d' % kv for kv in sorted(collections.Counter(p[2][0] for p in pairs).items())))
        for k in sorted(ch): print('  negative endcap %s: links by (bx, collision in bx) %s' % (k, dict(sorted(ch[k].items()))))
    EOF

prints

```
pixel digis by bx of the largest link fraction: -11:103 -9:21 -8:4 -4:200 -3:5 -2:125 -1:1748 0:59922 signal:4626 no link:19
strip digis by bx of the largest link fraction: -12:219 -11:224 -10:228 -9:126 -8:103 -7:79 -6:263 -5:114 -4:195 -3:797 -2:6290 -1:90157 0:240017 1:6671 2:86 signal:19024 no link:9298
CSC strip links (layer, strip, collision) by bx: -12:67 -11:310 -10:36 -9:83 -8:88 -7:240 -6:119 -5:125 -4:128 -1:125 0:41 1:207 2:82 3:57
  negative endcap ME1/1 chamber 20: links by (bx, collision in bx) {(-11, 21): 31, (2, 41): 32}
  negative endcap ME2/1 chamber 10: links by (bx, collision in bx) {(-11, 21): 24, (-10, 52): 36, (1, 56): 10}
  negative endcap ME3/1 chamber 11: links by (bx, collision in bx) {(-11, 21): 45}
  negative endcap ME4/1 chamber 11: links by (bx, collision in bx) {(-11, 21): 50}
```

The Lorentz angle and the other payloads of the year comparison are read with `conddb` (block "payloads" in "The 2024
and the 2025 settings"); the comparison of the simulation and reconstruction Lorentz-angle tags is in the evidence of
the yellow block. The silicon worked example (charge per micrometre, ADC distribution, response curve) is section 1 of
`examples_11_DIGI.txt` (`digiExamples_11_DIGI.py`).

## Step 3: the strips

```mermaid
flowchart LR
  hits["PSimHits TrackerHitsTIB/TID/TOB/TEC<br/>Low/HighTof, all crossings"] --> acc
  par["SiStripSimParameters_cfi.py<br/>APVShapeDeco_320.txt"] --> acc
  db["global tag: SiStripNoises, SiStripThreshold,<br/>SiStripLorentzAngleSim, SiStripBadChannel,<br/>pedestals, gains"] --> acc
  acc["mix.digitizers.strip<br/>SiStripDigitizer + SiStripDigitizerAlgorithm<br/>SimTracker/SiStripDigitizer"] --> zs["SiStripFedZeroSuppression<br/>algorithm 4, in the digitiser"]
  zs --> d["simSiStripDigis:ZeroSuppressed<br/>DetSetVector of SiStripDigi"]
  acc --> l["simSiStripDigis<br/>DetSetVector of StripDigiSimLink"]
```

### The commands

Nothing new on the command line. Release lines (`SimGeneral/MixingModule/python/SiStripSimParameters_cfi.py`):
`APVpeakmode = False` 6, cross-talk `CouplingConstantRunIIDecIB1` 63, `ZeroSuppression = True` 92, `NoiseSigmaThreshold`
97, `electronPerAdcDec = 247` 98, `FedAlgorithm = 4` 100, `SingleStripNoise` 105, `CommonModeNoise` 106,
`TOFCutForDeconvolution = 50` 117, `APVShapeDeco_320.txt` under `run2_common` 154-157. The time cut:
`SimTracker/SiStripDigitizer/plugins/SiStripDigitizerAlgorithm.cc`, lines 192-193 (`fabs(tof - cosmicShift - r/30) <
tofCut`); the zero-suppressed mode 455-519, the virgin-raw mode 521-616; the pulse: `SiLinearChargeDivider.cc`, lines
178-185 (`TimeResponse`). The thresholds of algorithm 4: `CondFormats/SiStripObjects/interface/SiStripThreshold.h`,
lines 60-61, used by `RecoLocalTracker/SiStripZeroSuppression/src/SiStripFedZeroSuppression.cc`, lines 428-445.

### Our analysis code

The strip line of the links block of Step 2; the strip worked example (charge per micrometre, linked and unlinked ADC,
clusters) and the APV pulse read at the crossings are sections 1 and 2 of `examples_11_DIGI.txt`. The payloads of the
yellow block:

    bash <<'XEOF'
    H() { conddb list $1 2>/dev/null | awk 'length($4) == 40 {h = $4} END {print h}'; }
    for t in SiStripThreshold_Ideal_31X_v2 SiStripLorentzAngle_IdealSim_31X_v2 SiStripLorentzAngleDeco_StartUp_31X_v2 \
             SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000 EcalChannelStatus_2025_mc EcalSimPulseShapePhaseI; do
      echo "$t inserted $(conddb list $t 2>/dev/null | awk 'length($4) == 40 {print $2}')"; done
    python3 - <(conddb dump $(H SiStripThreshold_Ideal_31X_v2)) <(conddb dump $(H SiStripLorentzAngle_IdealSim_31X_v2)) \
      <(conddb dump $(H SiStripLorentzAngleDeco_StartUp_31X_v2)) <(conddb dump $(H EcalChannelStatus_2025_mc)) \
      <(conddb dump $(H EcalSimPulseShapePhaseI)) <<'EOF'
    import sys, re, collections
    thr, lasim, lareco, status, shape = [open(f).read() for f in sys.argv[1:6]]
    c = collections.Counter(zip(re.findall(r'<FirstStrip-and-Hth>(\d+)<', thr), re.findall(r'<lowTh>(\d+)<', thr)))
    print('SiStripThreshold (FirstStrip-and-Hth, lowTh): modules', dict(c), '-> high / low threshold in units of the noise:',
          [(int(h) / 5.0, int(l) / 5.0) for h, l in c])
    for name, t in (('sim', lasim), ('reco', lareco)):
        d = collections.defaultdict(list)
        for i, v in re.findall(r'<first>(\d+)</first>\s*<second>([^<]+)</second>', t):
            d[{3: 'TIB', 4: 'TID', 5: 'TOB', 6: 'TEC'}[(int(i) >> 25) & 0x7]].append(float(v))
        print('strip tan(LA) per tesla, %-4s:' % name, ' '.join('%s mean %.4f range %.4f-%.4f' % (k, sum(v) / len(v), min(v), max(v))
                                                     for k, v in sorted(d.items())))
    names = {10: 'fixed gain 0', 11: 'non-responding', 12: 'dead VFE', 13: 'dead FE', 14: 'no data, no TP'}
    for part, body in zip(('EB', 'EE'), status.split('<ee-')):
        codes = collections.Counter(int(s) & 0x1F for s in re.findall(r'<status->(\d+)</status->', body))
        print('EcalChannelStatus_2025_mc %s: %d channels, dead (codes 10-14) %d:' % (part, sum(codes.values()),
              sum(codes[k] for k in names)), ', '.join('%s %d' % (names[k], codes[k]) for k in names if codes[k]))
    for part in ('barrel', 'endcap'):
        v = [float(x) for x in re.findall(r'<item>([^<]+)</item>', re.search(r'<%s-shape[^>]*>(.*?)</%s-shape>' % (part, part), shape, re.S).group(1))]
        k = v.index(max(v))
        print('EcalSimPulseShapePhaseI %s: %d values 1 ns apart, maximum at %d ns; after the peak:' % (part, len(v), k),
              ' '.join('+%d ns %.4f' % (dt, v[k + dt]) for dt in (25, 50, 100, 200, 300, 325) if k + dt < len(v)),
              '| last value at +%d ns: %.4f' % (len(v) - 1 - k, v[-1]))
    EOF
    XEOF

prints (the `INFO` lines of `conddb` removed)

```
SiStripThreshold_Ideal_31X_v2 inserted 2009-06-09
SiStripLorentzAngle_IdealSim_31X_v2 inserted 2009-06-09
SiStripLorentzAngleDeco_StartUp_31X_v2 inserted 2011-05-10
SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000 inserted 2019-06-07
EcalChannelStatus_2025_mc inserted 2024-10-25
EcalSimPulseShapePhaseI inserted 2018-07-27
SiStripThreshold (FirstStrip-and-Hth, lowTh): modules {('25', '10'): 15148} -> high / low threshold in units of the noise: [(5.0, 2.0)]
strip tan(LA) per tesla, sim : TEC mean 0.0211 range 0.0178-0.0232 TIB mean 0.0178 range 0.0178-0.0178 TID mean 0.0178 range 0.0178-0.0178 TOB mean 0.0232 range 0.0232-0.0232
strip tan(LA) per tesla, reco: TEC mean 0.0211 range 0.0038-0.0388 TIB mean 0.0178 range 0.0053-0.0295 TID mean 0.0178 range 0.0070-0.0304 TOB mean 0.0232 range 0.0072-0.0413
EcalChannelStatus_2025_mc EB: 61200 channels, dead (codes 10-14) 665: fixed gain 0 3, non-responding 67, dead VFE 45, dead FE 475, no data, no TP 75
EcalChannelStatus_2025_mc EE: 14648 channels, dead (codes 10-14) 291: non-responding 56, dead VFE 10, dead FE 50, no data, no TP 175
EcalSimPulseShapePhaseI barrel: 500 values 1 ns apart, maximum at 135 ns; after the peak: +25 ns 0.8821 +50 ns 0.6676 +100 ns 0.3161 +200 ns 0.0687 +300 ns 0.0152 +325 ns 0.0104 | last value at +364 ns: 0.0058
EcalSimPulseShapePhaseI endcap: 500 values 1 ns apart, maximum at 148 ns; after the peak: +25 ns 0.8846 +50 ns 0.6769 +100 ns 0.3387 +200 ns 0.0862 +300 ns 0.0217 +325 ns 0.0154 | last value at +351 ns: 0.0108
```

(the same block serves the ECAL evidence of Step 4: channel status and pulse shape). The strip bad components of the
two years:

    bash <<'XEOF'
    H() { conddb list $1 2>/dev/null | awk 'length($4) == 40 {h = $4} END {print h}'; }
    for t in SiStripBadComponents_realisticMC_for2024_v4_mc SiStripBadComponents_realisticMC_for2025_v1_mc; do
      echo "$t: $(conddb dump $(H $t) 2>/dev/null | grep -c '<detid>') modules with bad components"; done
    XEOF

prints

```
SiStripBadComponents_realisticMC_for2024_v4_mc: 1570 modules with bad components
SiStripBadComponents_realisticMC_for2025_v1_mc: 1605 modules with bad components
```

## Step 4: the ECAL and the preshower

```mermaid
flowchart LR
  hits["PCaloHits EcalHitsEB/EE/ES<br/>all crossings, bx -32..10 accepted"] --> acc
  par["ecalDigiParameters_cff.py<br/>ecalSimParameterMap_cff.py<br/>SimCalorimetry/EcalSimProducers/python"] --> acc
  db["global tag: EcalLaserAPDPNRatios, EcalPedestals,<br/>EcalSimPulseShape, intercalibrations, ES pedestals"] --> acc
  acc["mix.digitizers.ecal<br/>EcalDigiProducer<br/>SimCalorimetry/EcalSimProducers"] --> resp["EcalHitResponse, EcalCoder, ESDigitizer<br/>SimCalorimetry/EcalSimAlgos"]
  resp --> eb["simEcalUnsuppressedDigis<br/>EBDigiCollection, EEDigiCollection"]
  resp --> es["simEcalUnsuppressedDigis<br/>ESDigiCollection"]
```

### The commands

Nothing new on the command line; `frontEnd` adds `keep *_simEcalUnsuppressedDigis_*_*` to the output (overview).
Release lines: `ecalSimParameterMap_cff.py` 5 (`binOfMaximum = 6`), 6 (EE 1800), 9 (EB 2250), 11
(`doPhotostatistics`); `ecalDigiParameters_cff.py` 7 (`UseLCcorrection = True`); `EcalHitResponse.cc` 28-29 (bunch range
-32..10) and 180-191 (the photoelectrons divided by the laser correction); `EcalCoder.cc` 23-24 (default full scale 1668.3 and
2859.9 GeV, replaced at the first event by `EcalDigiProducer.cc` 557-569: ADC-to-GeV of the global tag x 12 x 4095 x
`EBs25notContainment` 0.9675 / `EEs25notContainment` 0.968, `ecalNotContainmentSim_cff.py` 18, 20) and 109
(`LSB = Emax / (MAXADC * gain)`); `ESDigitizer.cc` 48-62 (the noisy-strip probability:
`zsThresh` 3 at gain 1, 4 at gain 2, `gsl_sf_erf_Q`); `DataFormats/EcalDetId/interface/ESDetId.h` 68-90 (32 strips x
1072 sensors x 2 planes x 2 sides = 137 216 strips).

### Our analysis code

The ECAL frames of the worked example are section 3 of `examples_11_DIGI.txt`; the frame counts, pedestals and noise of
the three samples are in `counts_11_DIGI.txt`. The laser ratios and pedestal widths of the two years come from the
payload block of "The 2024 and the 2025 settings"; the channel status and the pulse shape from the `payloads2` block of
Step 3. The search behind "no file of the ECAL simulation reads the channel status":

    grep -rl EcalChannelStatus $CMSSW_RELEASE_BASE/src/SimCalorimetry/EcalSimAlgos \
      $CMSSW_RELEASE_BASE/src/SimCalorimetry/EcalSimProducers $CMSSW_RELEASE_BASE/src/SimGeneral/MixingModule/python | wc -l

prints `0`.

## Step 5: the HCAL

```mermaid
flowchart LR
  hits["PCaloHits HcalHits<br/>all crossings, bx -10..10 accepted"] --> acc
  par["hcalSimParameters_cfi.py<br/>hcalUnsuppressedDigis_cfi.py<br/>SimCalorimetry/HcalSimProducers/python"] --> acc
  db["global tag: HcalSiPMParameters, gains,<br/>pedestals, QIE data"] --> acc
  acc["mix.digitizers.hcal<br/>HcalDigiProducer + HcalDigitizer<br/>SimCalorimetry/HcalSimProducers"] --> alg["HcalSiPMHitResponse, HcalAmplifier,<br/>HcalTDC, QIE coders<br/>SimCalorimetry/HcalSimAlgos"]
  alg --> q11["simHcalUnsuppressedDigis<br/>QIE11 HBHE, 10 slices + TDC"]
  alg --> q10["simHcalUnsuppressedDigis<br/>QIE10 HF, 3 slices"]
  alg --> ho["simHcalUnsuppressedDigis<br/>HO frames"]
```

### The commands

Nothing new on the command line. Release lines (`SimCalorimetry/HcalSimProducers/python/hcalSimParameters_cfi.py`): HB
59-77 (sampling factors 66-69), HE 78-95 (sampling factors 84-87), `run3_HB` 175-182 (TDC threshold 18.7 at line 179;
`run2_HE_2018` sets the HE one at line 171), `run3_common` 184-200 (HB/HE frame 10 with the sample of interest at 6,
185-193; HF sampling factor 0.37, 194-199). `hcalUnsuppressedDigis_cfi.py`: `doEmpty = True` 18, `DelivLuminosity = 0`
24, darkening 27-29, `killHE` under `phase2_hgcal` 67-70. `SimCalorimetry/HcalSimAlgos/src/HcalSimParameters.cc`, lines
64-73: the photoelectrons per GeV are `samplingFactor / fCtoGeV / photoelectronsToAnalog` from the conditions, so the
`simHitToPhotoelectrons = 2000` of the python is not used for the HB and HE. `HcalSiPMHitResponse.cc`, line 155: the
dark current added as photoelectrons. `SimCalorimetry/HcalSimAlgos/interface/HcalTDCParameters.h`: 6 bits, 50 bins per
25 ns, codes 62 (already above) and 63 (never crossed).

### Our analysis code

The HCAL frames of figure 11.4 and the median frame are section 4 of `examples_11_DIGI.txt`; the dark current of the
two years comes from the payload block of "The 2024 and the 2025 settings".

## Step 6: the muon chambers

```mermaid
flowchart LR
  hits["PSimHits MuonDTHits, MuonCSCHits,<br/>MuonRPCHits, MuonGEMHits<br/>(CrossingFrames of mix)"] --> dt & csc & rpc & gem
  dt["simMuonDTDigis<br/>DTDigitizer<br/>SimMuon/DTDigitizer"] --> dtd["DTDigi + DTDigiSimLink"]
  csc["simMuonCSCDigis<br/>CSCDigiProducer<br/>SimMuon/CSCDigitizer"] --> cscd["CSC strip, wire, comparator digis<br/>+ strip and wire links"]
  rpc["simMuonRPCDigis<br/>RPCDigiProducer<br/>SimMuon/RPCDigitizer"] --> rpcd["RPCDigi + RPCDigiSimLink"]
  gem["simMuonGEMDigis<br/>GEMDigiProducer<br/>SimMuon/GEMDigitizer"] --> gemd["GEMDigi + GEMDigiSimLink"]
```

### The commands

Nothing new on the command line. Release lines: `SimMuon/DTDigitizer/python/muonDTDigis_cfi.py` (19 `Smearing = 2.4`,
21 `deadTime = 150`, 29 `offset = 500`, 34 `LinksTimeWindow = 10`, `IdealModelConstantDriftVelocity = 0.0055` cm/ns);
`SimMuon/CSCDigitizer/python/muonCSCDigis_cfi.py` (10 `nScaBins = 8`, 12 `pedestal = 600`, 14 `signalStartTime = -250`,
32 `signalStopTime = 500`, 48 `doNeutrons = False` with its parameter set commented out 49-57, 78 `stripConditions =
'Database'`); `SimMuon/CSCDigitizer/src/CSCStripElectronicsSim.cc` (42 `sca_time_bin_size(50.)`, 240-280
`channelsToRead`: the whole board of 16 strips and the neighbouring board within 3 strips of an edge);
`SimMuon/RPCDigitizer/python/muonRPCDigis_cfi.py` (20 `averageEfficiency = 0.95`, 28 `doBkgNoise = True`, 63 Phase-2
`doBkgNoise = False`, 93-94 `phase2_muon`); `SimMuon/GEMDigitizer/python/muonGEMDigis_cfi.py` (10 `instLumi = 1.5`, 13
`2.0` under `run3_common`, 16 `5` under `phase2_common`); `SimMuon/GEMDigitizer/plugins/GEMDigiProducer.cc` (90
`averageEfficiency` 0.98, 95-96 `minBunch -5`, `maxBunch 3`, 101 `simulateBkgNoise` false, 106 intrinsic noise false,
120 "the 9_2_X release setting"). The `pedestal = 600` of the CSC python is read only with `stripConditions =
'Configurable'` (`CSCDigiProducer.cc`, lines 33-36): the pedestals, gains and noise come from the global tag, and the
samples of the median strip sit at 1007 to 1012 counts (`examples_11_DIGI.txt`, section 5), not at 600.

### Our analysis code

The CSC strip links by bunch crossing and the four chambers of the decay-in-flight muon are printed by the links block
of Step 2; the DT digis by the bunch crossing of their link:

    python3 - 11_DIGI/out/step3_DIGI_mixed_11_DIGI.root <<'EOF'
    import sys, collections, ROOT
    from DataFormats.FWLite import Events, Handle
    ROOT.gSystem.Load('libSimDataFormatsDigiSimLinks')
    ROOT.gInterpreter.Declare('''
    #include "SimDataFormats/DigiSimLinks/interface/DTDigiSimLinkCollection.h"
    std::vector<std::pair<int,int>> dtLinkBx(const DTDigiSimLinkCollection& c) {
      std::vector<std::pair<int,int>> out;
      for (auto it = c.begin(); it != c.end(); ++it)
        for (auto l = (*it).second.first; l != (*it).second.second; ++l)
          out.emplace_back(l->eventId().bunchCrossing(), l->wire() * 1000 + l->number());
      return out; }''')
    h = Handle('MuonDigiCollection<DTLayerId,DTDigiSimLink>')
    for ev in Events('file:' + sys.argv[1]):
        ev.getByLabel('simMuonDTDigis', h)
        v = ROOT.dtLinkBx(h.product())
        print('DT digi links by bx:', dict(sorted(collections.Counter(p.first for p in v).items())), 'links', v.size())
    EOF

prints

```
DT digi links by bx: {-12: 9, -11: 1, -10: 2, -8: 6, -7: 4, -3: 1, 2: 1} links 24
```

(`MuonDigiCollection` cannot be iterated from PyROOT; the small C++ helper declared through `ROOT.gInterpreter` does
it, as in `digiExamples_11_DIGI.py`). The DT times, the CSC chambers and samples, the wire time bins and the RPC and GEM
bunch crossings are section 5 of `examples_11_DIGI.txt`.

## The output file

`edmDumpEventContent file:11_DIGI/out/step3_DIGI_mixed_11_DIGI.root` (31.8 MB for one event; the (11a) file is 2.6 MB,
the (11b) file 1.2 MB). Copied from the input: the SIM products of the signal (`SimTrack`, `SimVertex`, every `PSimHit`
and `PCaloHit` collection, process `SIMFULL`), the generator record (`GEN`, `GENJET`) and the playback record of
chapter 10 (`CrossingFramePlaybackInfoNew mix`, process `MIX`). New under the process `DIGI`, with the compressed size
in the mixed file (block below):

| product (type, label, instance) | what it is | kB |
|---|---|---|
| `edm::DetSetVector<PixelDigi> simSiPixelDigis` | the pixel digis (channel, ADC) | 242.6 |
| `edm::DetSetVector<PixelDigiSimLink> simSiPixelDigis`, `prunedDigiSimLinks:siPixel` | per channel the (EncodedEventId, track) pairs and their charge fraction | 641.7 |
| `edmNew::DetSetVector<PixelFEDChannel> simSiPixelDigis` | the pixel FED channels killed | |
| `edm::DetSetVector<SiStripDigi> simSiStripDigis:ZeroSuppressed` | the strip digis after the FED zero suppression | 744.4 |
| `edm::DetSetVector<SiStripRawDigi> simSiStripDigis:VirginRaw, ProcessedRaw, ScopeMode, StripAmplitudes, StripAmplitudesPostAPV, StripAPVBaselines` | the raw modes, empty in this configuration | |
| `edm::DetSetVector<StripDigiSimLink> simSiStripDigis`, `prunedDigiSimLinks:siStrip` | the strip links | 3211.0, 43.5 |
| `EBDigiCollection simEcalUnsuppressedDigis` (and instance `APD`), `EEDigiCollection simEcalUnsuppressedDigis` | the ten-sample frames of every crystal, 61 200 + 14 648, kept by `frontEnd` | 515.1, 113.1 |
| `ESDigiCollection simEcalUnsuppressedDigis` | the preshower frames (3 samples) of the strips with a hit and of the noisy strips | 521.5 |
| `HcalDataFrameContainer<QIE11DataFrame> simHcalUnsuppressedDigis:HBHEQIE11DigiCollection` | HB + HE frames of every channel, 15 840 | 248.0 |
| `HcalDataFrameContainer<QIE10DataFrame> simHcalUnsuppressedDigis:HFQIE10DigiCollection` | HF frames, 3456 | 27.3 |
| `SortedCollection<HODataFrame> simHcalUnsuppressedDigis` | HO frames, 2160 (the legacy `HBHEDataFrame`, `HFDataFrame` collections and `ZDCDataFrame` are empty) | |
| `MuonDigiCollection<DTLayerId,DTDigi>`, `<DTLayerId,DTDigiSimLink> simMuonDTDigis` | DT wire digis (TDC time) and links | |
| `MuonDigiCollection<CSCDetId,CSCStripDigi/CSCWireDigi/CSCComparatorDigi> simMuonCSCDigis`, `edm::DetSetVector<StripDigiSimLink> simMuonCSCDigis:MuonCSCStripDigiSimLinks/MuonCSCWireDigiSimLinks` | CSC strip (8 samples), wire-group and comparator digis and links | 64.6 (strips) |
| `MuonDigiCollection<RPCDetId,RPCDigi> simMuonRPCDigis`, `edm::DetSetVector<RPCDigiSimLink> simMuonRPCDigis:RPCDigiSimLink` | RPC strip digis (strip, bx) and links | |
| `MuonDigiCollection<GEMDetId,GEMDigi> simMuonGEMDigis`, `edm::DetSetVector<GEMDigiSimLink> simMuonGEMDigis:GEM` | GEM strip digis and links | |
| `vector<PileupSummaryInfo> addPileupInfo`, `int addPileupInfo:bunchSpacing` | per bunch crossing the number of collisions mixed | |
| `vector<TrackingParticle>`, `vector<TrackingVertex> mix:MergedTrackTruth`, `prunedTrackingParticles` | the truth of the signal and of every pileup collision, with `EncodedEventId` | 18 638.9, 4734.9 |
| `vector<pair<int,bitset<6> > > mix:AffectedAPVList` | the APVs affected by highly ionising particles (strip digitiser) | |
| `CrossingFramePlaybackInfoNew mix` | the playback record of this job (identical to the chapter-10 one) | |
| `reco::GenJet ak4GenJets` etc., `genParticles`, `genMetTrue`, `genMetCalo`, `genPUProtons` | the generator objects remade under `DIGI` | 38.8 (genParticles) |
| `edm::HepMCProduct generatorSmeared`, `edm::RandomEngineStates randomEngineStateProducer`, `TriggerResults` | pass-through and bookkeeping | |

Not in the file: the `CrossingFrame`s (transient), the pileup `SimTrack`s and hits, the trigger primitives (chapter
12) and the suppressed calorimeter frames `simEcalDigis`, `simEcalPreshowerDigis`, `simHcalDigis` (chapter 13). The
sizes:

    python3 - 11_DIGI/out/step3_DIGI_mixed_11_DIGI.root 11_DIGI/out/step3_DIGI_signal_11_DIGI.root 11_DIGI/out/step3_DIGI_pileup_11_DIGI.root <<'EOF'
    import sys, os, ROOT
    for f in sys.argv[1:]:
        tf = ROOT.TFile.Open(f); t = tf.Get('Events')
        rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches() if b.GetName().endswith(('_DIGI.', '_MIX.'))]
        print('%s: %d bytes on disk, %d DIGI + MIX products, %.1f kB compressed' % (os.path.basename(f), os.path.getsize(f), len(rows), sum(r[0] for r in rows)))
        for kb, n in sorted(rows, reverse=True)[:14]: print('  %8.1f kB  %s' % (kb, n))
    EOF

prints

```
step3_DIGI_mixed_11_DIGI.root: 31797405 bytes on disk, 73 DIGI + MIX products, 29875.2 kB compressed
   18638.9 kB  TrackingParticles_mix_MergedTrackTruth_DIGI.
    4734.9 kB  TrackingVertexs_mix_MergedTrackTruth_DIGI.
    3211.0 kB  StripDigiSimLinkedmDetSetVector_simSiStripDigis__DIGI.
     744.4 kB  SiStripDigiedmDetSetVector_simSiStripDigis_ZeroSuppressed_DIGI.
     641.7 kB  PixelDigiSimLinkedmDetSetVector_simSiPixelDigis__DIGI.
     521.5 kB  ESDigiCollection_simEcalUnsuppressedDigis__DIGI.
     515.1 kB  EBDigiCollection_simEcalUnsuppressedDigis__DIGI.
     248.0 kB  QIE11DataFrameHcalDataFrameContainer_simHcalUnsuppressedDigis_HBHEQIE11DigiCollection_DIGI.
     242.6 kB  PixelDigiedmDetSetVector_simSiPixelDigis__DIGI.
     113.1 kB  EEDigiCollection_simEcalUnsuppressedDigis__DIGI.
      64.6 kB  CSCDetIdCSCStripDigiMuonDigiCollection_simMuonCSCDigis_MuonCSCStripDigi_DIGI.
      43.5 kB  StripDigiSimLinkedmDetSetVector_prunedDigiSimLinks_siStrip_DIGI.
      38.8 kB  recoGenParticles_genParticles__DIGI.
      27.3 kB  QIE10DataFrameHcalDataFrameContainer_simHcalUnsuppressedDigis_HFQIE10DigiCollection_DIGI.
step3_DIGI_signal_11_DIGI.root: 2576246 bytes on disk, 71 DIGI + MIX products, 1355.6 kB compressed
     508.1 kB  EBDigiCollection_simEcalUnsuppressedDigis__DIGI.
     225.2 kB  QIE11DataFrameHcalDataFrameContainer_simHcalUnsuppressedDigis_HBHEQIE11DigiCollection_DIGI.
     108.2 kB  EEDigiCollection_simEcalUnsuppressedDigis__DIGI.
     102.3 kB  StripDigiSimLinkedmDetSetVector_simSiStripDigis__DIGI.
      97.8 kB  SiStripDigiedmDetSetVector_simSiStripDigis_ZeroSuppressed_DIGI.
      92.9 kB  TrackingParticles_mix_MergedTrackTruth_DIGI.
      40.6 kB  PixelDigiSimLinkedmDetSetVector_simSiPixelDigis__DIGI.
      38.8 kB  recoGenParticles_genParticles__DIGI.
      21.1 kB  TrackingVertexs_mix_MergedTrackTruth_DIGI.
      20.5 kB  PixelDigiedmDetSetVector_simSiPixelDigis__DIGI.
      18.1 kB  HODataFramesSorted_simHcalUnsuppressedDigis__DIGI.
      16.2 kB  QIE10DataFrameHcalDataFrameContainer_simHcalUnsuppressedDigis_HFQIE10DigiCollection_DIGI.
      13.4 kB  StripDigiSimLinkedmDetSetVector_prunedDigiSimLinks_siStrip_DIGI.
       9.4 kB  ESDigiCollection_simEcalUnsuppressedDigis__DIGI.
step3_DIGI_pileup_11_DIGI.root: 1205133 bytes on disk, 71 DIGI + MIX products, 956.0 kB compressed
     508.3 kB  EBDigiCollection_simEcalUnsuppressedDigis__DIGI.
     224.4 kB  QIE11DataFrameHcalDataFrameContainer_simHcalUnsuppressedDigis_HBHEQIE11DigiCollection_DIGI.
     107.7 kB  EEDigiCollection_simEcalUnsuppressedDigis__DIGI.
      44.0 kB  SiStripDigiedmDetSetVector_simSiStripDigis_ZeroSuppressed_DIGI.
      18.0 kB  HODataFramesSorted_simHcalUnsuppressedDigis__DIGI.
      15.2 kB  QIE10DataFrameHcalDataFrameContainer_simHcalUnsuppressedDigis_HFQIE10DigiCollection_DIGI.
       7.1 kB  RPCDigiSimLinkedmDetSetVector_simMuonRPCDigis_RPCDigiSimLink_DIGI.
       3.0 kB  GEMDigiSimLinkedmDetSetVector_simMuonGEMDigis_GEM_DIGI.
       2.5 kB  TrackingParticles_mix_MergedTrackTruth_DIGI.
       2.1 kB  recoGenParticles_genParticles__DIGI.
       2.1 kB  StripDigiSimLinkedmDetSetVector_simSiStripDigis__DIGI.
       1.9 kB  ESDigiCollection_simEcalUnsuppressedDigis__DIGI.
       1.0 kB  edmRandomEngineStates_randomEngineStateProducer__DIGI.
       1.0 kB  PixelDigiSimLinkedmDetSetVector_simSiPixelDigis__DIGI.
```

Two thirds of the mixed file is the truth of the pileup (`TrackingParticle`s and `TrackingVertex`es, 23.4 MB of 29.9);
the ECAL and HCAL frames of every channel are the same size in all three samples (EB 508-515 kB, QIE11 224-248 kB).

## The numbers

Every number of `chapter_11_DIGI.tex`, by section, with its source.

### What this chapter is about, From the previous chapter

- The signal and library event 747 in: the simhits block of Step 1 (10 272 = 1902 pixel + 8370 strip hits; 136
  for event 747) and the chapter-10 logs: `10_SIM/out/simHits_signal_10_SIM.log` (ECAL 24 262 PCaloHits in 12 804
  cells, EB 5521, EE 6214, ES 1069; `EB=68 EE=294 ES=0.245` GeV; HCAL 2531 PCaloHits in 1353 cells, HB 173, HE 648, HO
  1, HF 531; `HB=0.217 HE=1.66 HO=3.73e-06 HF=1849`, the HF in photoelectrons of the shower library; MUON 0): 26 793
  PCaloHits in 14 157 cells. Event 747, `simHits_pileup_10_SIM.log`: EB 60, EE 61, ES 10, HB 1, HE 17, HF 54 cells;
  `EB=0.232 EE=0.86 ES=0.00141 HB=0.000649 HE=0.0413 HF=98`; 22 primaries; MUON 0. That event 747 is single-diffractive
  is chapter 10's (its companion).
- The bunch crossing: the simhits block (2 106 681 hits) and `10_SIM/out/step3_MIX_10_SIM.log`, line "hits by kind of
  the primary": 10 272 signal, 125 625 in time, 1 588 361 early, 382 423 late; 995 collisions = 746 + 64 + 185.
- The truth: `counts_11_DIGI.txt`, `TrackingParticles`: 999 (signal); 211 377 (mixed) = 999 + 12 385 in time + 197 993
  out of time (160 205 early, 37 788 late).
- Table 11.1 (where the suppression happens): the readout chain of chapter 13 (`chapter_13_FED.md`); the strip
  shortcut: `SiStripDigitizerAlgorithm.cc` 455-519.

`counts_11_DIGI.txt` in full:

```
== signal run 1 event 1
  pileup per bx (bx:n): 0:0; sum 0
  ECAL frames held by the front-ends (every crystal; ES: the strips with a hit and the noisy ones; first three samples at gain 12): EB 61200 (pedestal 200.0, noise 3.34 ADC), EE 14648 (pedestal 200.0, noise 1.98 ADC), ES 1247 (sample 1: mean 1308.4, spread over the strips 86.90 ADC)
  HCAL frames held by the front-ends (every channel): HBHE(QIE11) 15840, HF(QIE10) 3456, HO 2160
  TrackingParticles (mix:MergedTrackTruth): 999 (signal 999, in-time pileup 0, out-of-time 0: early 0, late 0)
== pileup run 1 event 747
  pileup per bx (bx:n): 0:0; sum 0
  ECAL frames held by the front-ends (every crystal; ES: the strips with a hit and the noisy ones; first three samples at gain 12): EB 61200 (pedestal 200.0, noise 3.33 ADC), EE 14648 (pedestal 200.0, noise 1.98 ADC), ES 202 (sample 1: mean 1319.7, spread over the strips 90.50 ADC)
  HCAL frames held by the front-ends (every channel): HBHE(QIE11) 15840, HF(QIE10) 3456, HO 2160
  TrackingParticles (mix:MergedTrackTruth): 21 (signal 21, in-time pileup 0, out-of-time 0: early 0, late 0)
== mixed run 1 event 1
  pileup per bx (bx:n): -12:71 -11:68 -10:54 -9:59 -8:52 -7:61 -6:76 -5:59 -4:65 -3:59 -2:68 -1:54 0:64 1:63 2:62 3:60; sum 995
  ECAL frames held by the front-ends (every crystal; ES: the strips with a hit and the noisy ones; first three samples at gain 12): EB 61200 (pedestal 201.0, noise 3.76 ADC), EE 14648 (pedestal 202.2, noise 2.98 ADC), ES 83554 (sample 1: mean 1315.0, spread over the strips 94.31 ADC)
  HCAL frames held by the front-ends (every channel): HBHE(QIE11) 15840, HF(QIE10) 3456, HO 2160
  TrackingParticles (mix:MergedTrackTruth): 211377 (signal 999, in-time pileup 12385, out-of-time 197993: early 160205, late 37788)
```

### Step 1: the mixing and the time windows

- Window: `--pileup` and `mix_probFunction_25ns_PoissonOOTPU_cfi.py` 11-12; collisions per crossing from
  `counts_11_DIGI.txt` (71 68 54 59 52 61 76 59 65 59 68 54 | 64 | 63 62 60); bx -12 and -11: 71 + 68 = 139 collisions
  that the HCAL (bunch range -10..10, `CaloHitResponse.cc` 33-34) never sees.
- Time windows (figure 11.2): pixels `TofLowerCut / TofUpperCut = -12.5 / 12.5` (`thresholds_11_DIGI.txt`;
  `SiPixelDigitizerAlgorithm.cc` 841-842); strips 50 ns and the APV pulse above 0.01 from 28.4 ns before to 30.5 ns
  after the peak (`examples_11_DIGI.txt`, section 2); ECAL 10 samples, `binOfMaximum = 6`, bunch range -32..10
  (`EcalHitResponse.cc` 28-29); the ECAL pulse 0.0152 of its height 300 ns after the peak (barrel, `payloads2` block);
  HB/HE `readoutFrameSize = 10`, `binOfMaximum = 6`, HF 3 and 2; GEM: every hit gets its own bx
  (`SimMuon/GEMDigitizer/src/GEMSignalModel.cc`, 48-80); CSC -250..+500 ns; DT: the 24 digis of the event, 289.062 to
  711.719 ns minus the 500 ns offset = -211 to +212 ns (`examples_11_DIGI.txt`, section 5).
- 94 % out of time: (1 588 361 + 382 423) / 2 106 681 = 0.936. Digis per hit: pixels 66 773 / 416 362 = 0.16 (signal
  4800 / 1902 = 2.5), strips 373 891 / 1 690 319 = 0.22 (simhits block, ledger).
- The year: the mixing reads no payload; `addPileupInfo` and the `TrackingParticle` counts are the same in
  `out2024/counts_11_DIGI.txt`.

### Step 1, red: PU 200 is mixed in seven crossings, not sixteen (release CMSSW_15_0_5)

- `Configuration/PyReleaseValidation/python/relval_steps.py`, lines 4616-4617: the `'Run4'` data sets use
  `AVE_200_BX_25ns` (the 2022-2025 ones `Run3_Flat55To75_PoissonOOTPU`, 4611-4613).
- `Configuration/StandardSequences/python/Mixing.py`, line 184: `AVE_200_BX_25ns` = `N 200`, `B (-3, 3)`; lines 185-186
  `AVE_200_BX_25ns_m12p3` and `_m6p6`. `grep -rln 'm12p3\|m6p6'` over `Configuration/PyReleaseValidation/python`,
  `Configuration/StandardSequences/python` and `SimGeneral/MixingModule/python` returns `Mixing.py` only: no workflow
  uses them. No file of these directories gives a reason for -3..3.
- The effective process: the Phase-2 block of Step 1, `mix: minBunch -3 maxBunch 3 averageNumber 200.0`.
- Run 3: `mix_probFunction_25ns_PoissonOOTPU_cfi.py` 11-12 (-12..3), imported by the 2025 profile
  `Run3_2025_LHC_Simulation_fill12p5h_levelling9h_nb2340_xSec80mb_il2p23_cfi.py` (line 9).
- What a -3..3 window would miss in our event: the CSC strip links of the links block, bx -12 to -4: 67 + 310 + 36 +
  83 + 88 + 240 + 119 + 125 + 128 = 1196 of the 1321 early links (1196 + 125 of bx -1); the DT links of the DT block,
  bx -12 to -7: 9 + 1 + 2 + 6 + 4 = 22 of the 24 DT digis.

### Step 1, red: the timing layer is digitised at a fixed age (release CMSSW_15_0_5)

- `SimFastTiming/FastTimingCommon/python/mtdDigitizer_cfi.py`: line 25 `TestBeamMIPTimeRes = 4.293` ("0.048[ns]*sqrt(8000.)"),
  line 35 `DarkCountRate = 10.` "[GHz]", line 70 `IntegratedLuminosity = 1000.0`, line 71
  `FluenceVsRadius`, line 72 `LGADGainVsFluence`; `SimFastTiming/FastTimingCommon/src/ETLDeviceSim.cc`, lines 105-106:
  `fluence = integratedLum_ * fluence_.evaluate(radius)`, `gain = lgadGain_.evaluate(fluence)`. (`applyDegradation`,
  line 74, acts only on hits outside the active pads, lines 113-120, and is not quoted.)
- The effective process (Phase-2 block): `ETL ... IntegratedLuminosity 1000.0 | BTL DarkCountRate 10.0`.
- `SLHCUpgradeSimulations/Configuration/python/aging.py`: `grep -n -i 'mtd\|tracker\|muon'` returns nothing.

### Step 2: the pixels

- Sensor 285 um: `examples_11_DIGI.txt` section 1 (largest local |dz| of the PXB hits) and
  `Geometry/TrackerCommonData/data/PhaseI/pixbarladder.xml`, line 13 (`SensorThick = 0.285*mm`); readout chip 80 x 52
  (`trackerStructureTopology.xml`, `PixelROCRows`, `PixelROCCols`); the 100 x 150 um pitch is the Phase-1 design value,
  not read from a file.
- 3.61 eV per pair, 3.7 um per 300 um: `SiPixelDigitizerAlgorithm.cc` 202-204.
- Thresholds, smearing, noise, window, ADC: `thresholds_11_DIGI.txt` (`ThresholdInElectrons_BPix 1600`, `_L1 2000`,
  `ThresholdSmearing_BPix 245`, `_FPix 210`, `NoiseInElectrons 175`, `ReadoutNoiseInElec 350`, `TofLowerCut -12.5`,
  `TofUpperCut 12.5`, `AdcFullScale 255`) and `SiPixelSimParameters_cfi.py` (lines above); the response
  148 + 203 tanh(0.00171 v - 0.711) with v = (charge - offset) / 47 (layer 1: 50 electrons and offset -670): lines 25-37.
- The worked example: 592 full crossings in the PXB, median 84.2 electrons per um, so 84 x 285 = 24 000 at right angles
  (the script: 23 993); 24 000 / 1600 = 15, 24 000 / 175 = 137 ("140"), 1600 / 175 = 9.1 ("nine"); 24 000 / 2.5 = 9600
  per pixel, ADC 78 on the curve (10 000 e -> 80); median pixel ADC 69, 170 at 255; full scale at 35 592 ("35 600")
  electrons. Lorentz drift: 0.0358 x 3.8 x 285 = 39 um (layer 1), 0.0709 x 3.8 x 285 = 77 um (layers 3, 4), the 2025
  payload (block "payloads").
- The digis: ledger, signal PXB 3011 + PXF 1789 = 4800, all linked; mixed 66 773 = 4626 signal + 59 922 in time + 2206
  early + 0 late + 19 no link; by bunch crossing (links block): 1748 bx -1, 125 bx -2, 200 bx -4, 133 = 103 + 21 + 4 + 5
  from bx -11, -9, -8, -3.
- What 2025 changed: 4982 + 7 unlinked (2024, `out2024/ledger_11_DIGI.txt`) against 4800 + 0; tan(LA) 0.0707 -> 0.0358
  (payload block). Every digitiser in `mix` draws from the one engine of `mix`: a payload that changes how many random
  numbers one digitiser draws shifts the sequence for all the others, so the 7 unlinked pixel digis of 2024 are a
  different draw, not a change of the noise configuration (identical `thresholds_11_DIGI.txt` in both years).

### Step 2, yellow: the 2025 pixel Lorentz angle is a payload of 2019 (release CMSSW_15_0_5, conddb)

- `conddb list 150X_mcRun3_2025_realistic_v1`: `SiPixelLorentzAngleSimRcd` -> `SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000`;
  `SiPixelLorentzAngleRcd` -> `SiPixelLorentzAngle_phase1_EoR3_HV800_Tr2000`; `SiPixel2DTemplateDBObjectRcd` ->
  `SiPixel2DTemplateDBObject_phase1_EoR3_HV800_Tr2000_bugfix4_num` / `_bugfix_den`. The 2024 tag:
  `SiPixelLorentzAngleSim_phase1_38T_2022_v7_fix_mc`.
- The insertion date: the `payloads2` block (`SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000 inserted 2019-06-07`).
  The date is the database insertion time of the payload, not a statement of what it describes; "before Run 3 began"
  compares it with the start of Run 3 in 2022.
- The values of the two years: the payload block (BPix L1 0.0707 -> 0.0358, L2 0.0709 -> 0.0542, L3/L4 0.0839 ->
  0.0709, FPix 0.0770 -> 0.0639); 4982 -> 4800 linked pixel digis (ledgers). The share of the angle and of the
  reweighting templates in the 182 is not established.
- Simulation against reconstruction:

      bash <<'XEOF'
      H() { conddb list $1 2>/dev/null | awk 'length($4) == 40 {h = $4} END {print h}'; }
      for t in SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000 SiPixelLorentzAngle_phase1_EoR3_HV800_Tr2000; do
        echo "$t inserted $(conddb list $t 2>/dev/null | awk 'length($4) == 40 {print $2}')"; done
      python3 - <(conddb dump $(H SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000) 2>/dev/null) \
                <(conddb dump $(H SiPixelLorentzAngle_phase1_EoR3_HV800_Tr2000) 2>/dev/null) <<'EOF'
      import sys, re, collections
      sim, reco = [dict(re.findall(r'<first>(\d+)</first>\s*<second>([^<]+)</second>', open(f).read())) for f in sys.argv[1:3]]
      same = sum(1 for k in sim if k in reco and abs(float(sim[k]) - float(reco[k])) < 1e-6)
      print('pixel tan(LA) per tesla: sim tag %d modules, reco tag %d modules, %d with the same value' % (len(sim), len(reco), same))
      for name, d in (('sim ', sim), ('reco', reco)):
          la = collections.defaultdict(list)
          for i, v in d.items():
              i = int(i); la['BPix L%d' % ((i >> 20) & 0xF) if (i >> 25) & 0x7 == 1 else 'FPix'].append(float(v))
          print(name, ' '.join('%s %.4f (%.4f-%.4f)' % (k, sum(v) / len(v), min(v), max(v)) for k, v in sorted(la.items())))
      EOF
      XEOF

  prints

```
SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000 inserted 2019-06-07
SiPixelLorentzAngle_phase1_EoR3_HV800_Tr2000 inserted 2019-06-07
pixel tan(LA) per tesla: sim tag 1856 modules, reco tag 1856 modules, 768 with the same value
sim  BPix L1 0.0358 (0.0358-0.0358) BPix L2 0.0542 (0.0542-0.0542) BPix L3 0.0709 (0.0709-0.0709) BPix L4 0.0709 (0.0709-0.0709) FPix 0.0639 (0.0571-0.0683)
reco BPix L1 0.0358 (0.0358-0.0358) BPix L2 0.0549 (0.0549-0.0549) BPix L3 0.0681 (0.0681-0.0681) BPix L4 0.0679 (0.0679-0.0679) FPix 0.0639 (0.0571-0.0683)
```

### Step 2, red: an ideal inner pixel without radiation damage (release CMSSW_15_0_5)

- `SimGeneral/MixingModule/python/pixelDigitizer_cfi.py`, line 30: `phase2_tracker.toReplaceWith(pixelDigitizer, ...)`.
- `SimTracker/SiPhase2Digitizer/python/phase2TrackerDigitizer_cfi.py`, `PixelDigitizerAlgorithmCommon`: line 4
  `ElectronPerAdc = 1500`, 6 `ThresholdInElectrons_Barrel = 1000`, 8 `AddThresholdSmearing = False`, 13
  `NoiseInElectrons = 0`, 15 `AdcFullScale = 15` (4 bits), 16-17 `TofUpperCut = 20`, `TofLowerCut = -5`, 20
  `AddNoise = False`, 36 `AddInefficiency = False`, 38 `UseReweighting = False`; line 87 (the `PixelDigitizerAlgorithm`
  clone) `UseReweighting = cms.bool(False), # will be True for realistic simulations`.
- `SimTracker/SiPhase2Digitizer/plugins/Phase2TrackerDigitizerAlgorithm.cc`, line 138: the reweighting exists.
- `grep -rn 'UseReweighting *= *cms.bool(True)'` over `SimTracker/SiPhase2Digitizer/python`,
  `SLHCUpgradeSimulations/Configuration/python`, `Configuration/PyReleaseValidation/python` and
  `Configuration/StandardSequences/python`: nothing.
- Run 3: `SiPixelSimParameters_cfi.py` 38 (`UseReweighting = True` in `_modifyPixelDigitizerForPhase1Pixel`), 122
  (`phase1Pixel.toModify`); `Configuration/Eras/python/Era_Phase2_cff.py`, line 23: `Run3_noMkFit.copyAndExclude([phase1Pixel, ...])`.
- The effective process (Phase-2 block): `inner pixel: threshold 1000.0 smearing False AddNoise False AddInefficiency
  False UseReweighting False`; `aging.py`: no tracker entry (grep above).

### Step 3: the strips

- Thickness 290 um (TIB, TID), 470 um (TOB, TEC): `examples_11_DIGI.txt` section 1. 80-200 um pitch: the strip design
  values, not read from a file.
- Cross-talk 0.8361 / 0.0703 (`CouplingConstantRunIIDecIB1 [0.8361, 0.0703, 0.0117]`, `thresholds_11_DIGI.txt`); 247
  electrons per count; the noise payload `SiStripNoise_Run3extrapolation_extended_v1_mc` and the threshold payload
  (global tag; `payloads2` block: 15 148 modules at 5 and 2 times the noise).
- Signal: 8370 strip hits; linked strip digis 19 418 = 2.3 per hit, 6473 clusters of 3.00 strips, 990 at 254 or 255;
  TIB 93.5 electrons per um, 93.5 x 290 = 27 115 ("27 000") = 110 counts; linked median 64; unlinked 12 184, median 18,
  maximum 85 (`examples_11_DIGI.txt` section 1). The 2-sigma probability 0.0228; a strip and one of its two
  neighbours both above it: 2 x 0.0228^2 = 0.001 per strip.
- Mixed: 373 891 = 19 024 + 240 017 + 98 795 (26.4 %) + 6757 + 9298 (ledger); by bunch crossing (links block): 90 157
  bx -1, 6290 bx -2, 2348 the ten others (219 + 224 + 228 + 126 + 103 + 79 + 263 + 114 + 195 + 797); late 6671 bx +1 +
  86 bx +2. The pulse: 0.121 at +25 ns (bx -1), 0.065 at -25 ns (bx +1), -0.108 at about 50 ns (`examples_11_DIGI.txt`
  section 2).
- What 2025 changed: 19 513 / 12 256 (2024) against 19 418 / 12 184; bad components 1570 -> 1605 modules (`badstrips`
  block).

### Step 3, yellow: the strips are simulated with ideal payloads of 2009 (release CMSSW_15_0_5, conddb)

- `conddb list 150X_mcRun3_2025_realistic_v1`: `SiStripThresholdRcd` -> `SiStripThreshold_Ideal_31X_v2`;
  `SiStripLorentzAngleSimRcd` -> `SiStripLorentzAngle_IdealSim_31X_v2`; `SiStripLorentzAngleRcd` (label
  `deconvolution`) -> `SiStripLorentzAngleDeco_StartUp_31X_v2`.
- The `payloads2` block of Step 3: inserted 2009-06-09 (both sim tags; the reconstruction one 2011-05-10); thresholds
  `(25, 10)` for all 15 148 modules -> 5.0 and 2.0 times the noise (`SiStripThreshold.h` 60-61); sim tan(LA) per tesla
  TIB 0.0178, TID 0.0178, TOB 0.0232 flat, TEC 0.0178-0.0232; reconstruction TIB 0.0053-0.0295, TID 0.0070-0.0304, TOB
  0.0072-0.0413, TEC 0.0038-0.0388 with the same means ("0.004 to 0.041").

### Step 3, red: the outer tracker settings are "to be confirmed" (release CMSSW_15_0_5)

- `SimGeneral/MixingModule/python/digitizers_cfi.py`, lines 113-115: `phase2_tracker.toModify(theDigitizers, strip = None)`;
  the effective digitiser list (Phase-2 block) has no `strip`.
- `SimTracker/SiPhase2Digitizer/python/phase2TrackerDigitizer_cfi.py`: `SigmaCoeff = 1.80` "to be confirmed with
  simulations in CMSSW_6.X" (lines 119 PS pixel, 159 PS strip, 198 2S); PS pixel `NoiseInElectrons = 200` "30% of the
  readout noise (should be changed in future)" (108); PS strip `ThresholdInElectrons = 4800.` "(0.4 MIP = 0.4 * 16000 e)"
  (141; 0.4 x 16 000 = 6400); `NoiseInElectrons = 1010` "(4.75 sigma=>occupancy =1e-6)" (148; 2S: 1263, line 187); 2S
  `HitDetectionMode = 0` "SquareWindow" (212), `CBCDeadTime = 0.0` (214).

### Step 4: the ECAL and the preshower

- Photoelectrons per GeV 2250 / 1800, sample 6: `ecalSimParameterMap_cff.py` 5-9; laser correction on:
  `ecalDigiParameters_cff.py` 7, `EcalHitResponse.cc` 180-191; tags from the global tag list.
- The pulse (figure 11.4 and the text): `payloads2` block, barrel 0.8821 at +25 ns ("0.88 one sample after"), 0.3161
  at +100 ns ("0.32 four samples after").
- Full scale and LSB: the ADC-to-GeV constants of the 2025 tag (`EcalADCToGeVConstant_UL_2018_v1_mc`), 0.03894 (EB) and
  0.06818 GeV (EE), read per crystal as `adc2gev` in `15_CaloHit/out/dump_15_CaloHit.root` (chapter_15_CaloHit.md);
  0.03894 x 0.9675 = 0.0377 GeV per count at gain 12 ("37.7 MeV"), 0.06818 x 0.968 = 0.0660 ("66.0 MeV"); full scale
  0.03894 x 12 x 4095 x 0.9675 = 1851 GeV, 0.06818 x 12 x 4095 x 0.968 = 3243 GeV; 1 / 0.0377 = 26.5 counts per GeV.
  (Until 2026-12-13 this chapter quoted the `EcalCoder.cc` default, 34 / 58 MeV and 29.5 per GeV, which the digitiser
  replaces; found in the migration of chapter 15.)
- The worked crystal (-82, 239): `examples_11_DIGI.txt` section 3: deposit 3.719 GeV, samples 204 201 200 200 250 265 253
  241 231 219, all gain id 1 (gain 12); pedestal (204 + 201 + 200) / 3 = 201.7; amplitude 63.3 = 17.0 per GeV; 3.719 /
  0.0377 = 99 counts for a perfect crystal; 17 crystals above 0.5 GeV, median 17.7 per GeV; 17.7 / 26.5 = 0.67. 15
  counts: 15 x 0.0377 = 0.57 GeV in a perfect crystal, 15 / 17.0 = 0.88 ("0.9") GeV in this one.
- EB: 5521 cells (chapter 10), 5218 crystals in time with 67.08 GeV; 17 frames >= 15 counts, 8 with a deposit; noise
  3.34 (`examples`, `counts`); event 747: 5 frames (ledger). EE: 6117 crystals with 288.62 GeV, 17 frames, all with a
  deposit, noise 1.98; crystals > 1 GeV: 19 at 1.4-2.0 (13.5 per GeV, 7-107 counts), 3 at 2.0-2.5 and 12 at 2.5-3.1
  (1.5 per GeV, at most 7 counts, deposits up to 5.81 GeV); 3 + 12 = 15 at |eta| > 2. A perfect endcap crystal:
  1 / 0.0582 = 17.2 per GeV. 67.08 + 288.62 = 355.7 GeV. The b jet at |eta| about 1.6: the five largest EE frames of
  section 3 (ix 28-34, iy 7-13, z = -1), at |eta| 1.58-1.66 with r = 2.862 cm x hypot(ix - 50.5, iy - 50.5) at
  z = 317 cm (the approximation of the payload block).
- APD/PN 0.218 ("0.22") and 0.013: the payload block (2025). Mixed: 247 EB and 61 EE frames, 4932 / 388 = 12.7 and
  1644 / 675 = 2.4; noise 3.34 -> 3.76 and 1.98 -> 2.98 (`counts`); ES 1247 and 83 554 frames of 137 216 strips
  (`ESDetId.h`), 83 554 / 137 216 = 0.61; the noisy-strip estimate gsl_sf_erf_Q(3) x 137 216 = 0.00135 x 137 216 = 185,
  observed 1247 - 1069 = 178 (signal) and 202 - 10 = 192 (event 747).
- What 2025 changed: the payload block (laser, pedestals), the ledgers and examples of both years (table in "The 2024
  and the 2025 settings").

### Step 4, yellow: dead crystals are simulated live (release CMSSW_15_0_5, conddb)

- `conddb list 150X_mcRun3_2025_realistic_v1`: `EcalChannelStatusRcd` -> `EcalChannelStatus_2025_mc`.
- The `payloads2` block: EB 665 dead (status codes 10-14 under the mask 0x1F: fixed gain 0 3, non-responding 67, dead
  VFE 45, dead FE 475, no data no TP 75), EE 291 (56, 10, 50, 175): 956. Codes and mask:
  `CondFormats/EcalObjects/interface/EcalChannelStatusCode.h` (10 `kFixedG0`, 11 `kNonRespondingIsolated`, 12
  `kDeadVFE`, 13 `kDeadFE`, 14 `kNoDataNoTP`).
- No reader in the simulation: the grep of Step 4 (`0` files in `SimCalorimetry/EcalSimAlgos`,
  `SimCalorimetry/EcalSimProducers`, `SimGeneral/MixingModule/python`).
- The four written frames on such crystals: `chapter_14_HLT.tex` and its companion (three on dead front-ends, one with
  no data), from the readout of chapter 13.
- The reconstruction drops them: `RecoLocalCalo/EcalRecProducers/python/ecalRecHit_cfi.py`, line 23
  `killDeadChannels = cms.bool(True)` (set `False` only under `fastSim`, line 96, and `phase2_ecal_devel`, line 121).

### Step 4, red: the Phase-2 barrel is digitised with the Run-3 electronics (release CMSSW_15_0_5)

- `SimGeneral/MixingModule/python/ecalDigitizer_cfi.py`: line 37 `phase2_hgcal.toModify(ecalDigitizer, doEE = False)`, 40
  `phase2_common.toModify(ecalDigitizer, doES = False)`, 43-45 `phase2_ecal_devel.toReplaceWith(ecalDigitizer,
  ecalDigitizer_Ph2)`.
- The era: `Phase2C17I13M9._isOrContains(phase2_ecal_devel)` is `False`; the effective process (Phase-2 block): `ECAL:
  EcalDigiProducer doEB True doEE False doES False binOfMaximum 6 photoelectrons/GeV EB 2250.0`.
- `DataFormats/EcalDigi/interface/EcalConstants.h`: 19-20 `NGAINS = 2`, gains {10, 1}; 31 `Samp_Period = 6.25`; 36
  `sampleSize = 16`; 50-53 the Run-3 25 ns and 10 samples.
- `SimCalorimetry/EcalSimProducers/python/ecalDigiParameters_Ph2_cff.py`, line 7: "Phase2 noise correlation matrices with
  fake numbers to simply test the code flow".

### Step 4, red: HGCal runs at begin of life, through a "legacy" branch (release CMSSW_15_0_5)

- `SimCalorimetry/HGCalSimProducers/python/hgcalDigitizer_cfi.py`: 11 `nonAgedNoises_v9 = [2000.0,2400.0,2000.0] #
  120,200,300 um (in electrons)`, 25 `scaleByDose = cms.bool(False)`, 192-194 `HGCal_setEndOfLifeNoise(...,
  byDoseFactor=1)`, 208-217 `HGCal_setEndOfLifeNoise_4000` (`byDoseFactor=1.333`), 304 `doseParams_3000fb_fluka-3.7.20.txt`.
- `SimCalorimetry/HGCalSimProducers/plugins/HGCDigitizerBase.cc`, lines 175-178: the branch `else if (noise_fC_[...] !=
  0)` with "this is kept for legacy compatibility with the TDR simulation", "probably should simply be removed in a
  future iteration", "gainIdx is kept at 0, fixed".
- `SLHCUpgradeSimulations/Configuration/python/aging.py`: 69-71 `agedHGCal` -> `HGCal_setEndOfLifeNoise(process,
  byDose=True, byDoseAlgo=algo)` (default `byDoseFactor=1`); called at 255, 263, 271 (`customise_aging_3000`,
  `_3000_ultimate`, `_4500_ultimate`). `grep -rln HGCal_setEndOfLifeNoise_4000` over
  `SLHCUpgradeSimulations/Configuration/python`, `Configuration/PyReleaseValidation/python`,
  `SimCalorimetry/HGCalSimProducers/python` and `Configuration/StandardSequences/python`: only `hgcalDigitizer_cfi.py`.
- The effective process (Phase-2 block): `noise_fC 0.3204 0.3845 0.3204 = electrons 2000 2400 2000, scaleByDose False,
  charge collection 1 1 1`.

### Step 5: the HCAL

- Sampling factors 124.45-143.52 (HB, lines 66-69) and 186.12-210.55 (HE, lines 84-87) of `hcalSimParameters_cfi.py`
  ("124.5 to 143.5", "186.1 to 210.6"); HF 0.37 and 6 photoelectrons per unit (`hf1.samplingFactor 0.37`,
  `hf1.simHitToPhotoelectrons 6.0`, `thresholds_11_DIGI.txt`).
- Frames: `examples_11_DIGI.txt` section 4: HE (-18, 50) depth 3, codes 7 11 8 7 5 118 93 51 35 34, TDC 63 23 63 63 63 6
  62 62 62 62 (23 x 0.5 = 11.5 ns, 6 x 0.5 = 3 ns); HF (-34, 11) depth 1, 2 122 20; median frame HB (16, 38) depth 1, 15
  16 22 17 20 22 17 25 18 18; median of the smallest sample 11 (2025), 6 (2024).
- Counts: ledger, HB 76 + HE 186 = 262 of 15 840 for 173 + 648 = 821 cells with a hit; event 747 HB 66 + HE 5 = 71
  (0.0413 + 0.000649 = 0.04 GeV); HF 50, HO 0; mixed 303 / 901 / 810, ratios 9493 / 1883 = 5.0, 35 790 / 7658 = 4.7,
  26 433 / 1877 = 14.1.
- What 2025 changed: SiPM dark current HB 7.733 -> 14.857 uA, HE 0.943 -> 2.694 uA (payload block); 747 HB 12 -> 66,
  signal HB 25 -> 76 (ledgers of both years).

### Step 5, yellow: no darkening of the scintillator is simulated in 2025 (release CMSSW_15_0_5)

- `SimCalorimetry/HcalSimProducers/python/hcalUnsuppressedDigis_cfi.py`: 24 `DelivLuminosity = cms.double(0)`, 27-29
  `HBDarkening`, `HEDarkening`, `HFDarkening = cms.bool(False)`. `grep -rn 'Darkening\|DelivLuminosity'` over
  `SimCalorimetry/HcalSimProducers/python` returns these four lines only: no modifier changes them;
  `thresholds_11_DIGI.txt` (2024 and 2025) prints them as `False` and `0`.
- `CalibCalorimetry/HcalPlugins/python/HBHEDarkening_cff.py`, lines 9-20: the luminosity by year, the last "2023".
- `SLHCUpgradeSimulations/Configuration/python/aging.py`: 37-52 (the darkening customisation), 129-140 (`ageHcal`).
- The aged dark current: the payload block (HB 14.857 uA in 2025).

### Step 5, red: the Phase-2 HB runs on hard-coded begin-of-life conditions (release CMSSW_15_0_5)

- `Configuration/StandardSequences/python/Digi_cff.py`, lines 79-87: `es_hardcode` and `es_prefer_hcalHardcode` under the
  modifier `hcalHardcodeConditions` (in `Phase2C17I13M9`).
- `CalibCalorimetry/HcalPlugins/python/Hcal_Conditions_forGlobalTag_cff.py`: 18 `iLumi = cms.double(-1.)`, 109-125
  `hbUpgrade` (112 gain "average from 2017 HEP17", 114 `zsThreshold = 16`, 125 `doRadiationDamage = True`), 197 the
  `ESPrefer`, 199+ `toGet`, 233-235 `hcalHardcodeConditions.toModify`.
- `CalibCalorimetry/HcalAlgos/src/HcalHardcodeParameters.cc`, lines 56-58: the radiation damage only for `intlumi > 0`.
- `aging.py`, line 84: "todo: determine ZS threshold adjustments" (in `ageSiPM`, line 80).
- The effective process (Phase-2 block): `killHE True`, `es_prefers [..., 'es_prefer_hcalHardcode']`, `iLumi -1.0`,
  `hbUpgrade gain [0.0006252] zsThreshold 16 doRadiationDamage True`.

### Step 6: the muon chambers

- Signal and event 747: RPC 8 noise digis each, nothing else (ledger). Mixed 7611 = 24 + 7216 + 263 + 7 + 101.
- DT: 24 digis, 23 early + 1 late (ledger); times 289.062 to 711.719 ns (`examples_11_DIGI.txt` section 5).
- CSC strips: 7216 in 47 chambers (ME1/1a = ring 4 counted apart; the packer folds it onto ME1/1, `CSCDigiToRawAccept.cc`
  lines 4-10, and chapter 13 counts 44 chambers, 36 for the wires), 48 to 288 each, in multiples of 16 (section 5); 41 / 1274 / 340 / 5561 (ledger);
  median pulse 5 counts, the largest (endcap 1, ME1/4 = ME1/1a, chamber 8 layer 3 strip 2) 1021 952 2887 4095 4095 4095
  4095 4095; wires 263 in 41 chambers, first time bins 0-13.
- The muon of bx -11: the links block, chambers ME1/1 20, ME2/1 10, ME3/1 11, ME4/1 11 of the negative endcap all with
  `(-11, 21)`; collision 21 of bx -11 is library event 71 + 21 = 92 (71 collisions in bx -12). Its origin: in the bx
  -1..1 version, where library event 92 was collision 21 of bx 0, the truth file of chapter 12
  (`test/tmp/out_bx-1to1/12_L1T/out/truth_12_L1T.txt`) lists `MUON pdgId 13 pt 2.78 eta -2.083 ... bx 0, collision 21 |
  produced at r 58.52 cm, z -214.4 cm`: a decay in flight. Which particle decayed is not in that file.
- RPC 7 (bx -3 to +4, none linked), GEM 101 (80 early, 21 late; bx -12 to +3).
- What 2025 changed: nothing (`out2024/ledger_11_DIGI.txt`: the same muon counts).

### Step 6, yellow: no neutron background in the CSC and GEM chambers (release CMSSW_15_0_5)

- `SimMuon/CSCDigitizer/python/muonCSCDigis_cfi.py`: 48 `doNeutrons = cms.bool(False)`, the `neutrons` parameter set
  commented out 49-57; `SimMuon/CSCDigitizer/src/CSCDigitizer.cc`, 25-26 (the neutron simulation built only with
  `doNeutrons`).
- `SimMuon/GEMDigitizer/plugins/GEMDigiProducer.cc`: 101 `simulateBkgNoise` false, 120 "the 9_2_X release setting";
  `SimMuon/GEMDigitizer/python/muonGEMDigis_cfi.py`, 13 `run3_common.toModify(simMuonGEMDigis, instLumi = 2.0)`; among
  the GEM models the luminosity is read only by the background model (`SimMuon/GEMDigitizer/src/GEMBkgModel.cc`, lines
  22, 78, 90; `grep -rn instLumi` over `SimMuon/GEMDigitizer/src` and `plugins`), which is off.
- `thresholds_11_DIGI.txt`: `simulateBkgNoise False`, RPC `doBkgNoise True`.

### Step 6, red: the Phase-2 chambers have no background at all (release CMSSW_15_0_5)

- `SimMuon/RPCDigitizer/python/muonRPCDigis_cfi.py`: 63 `doBkgNoise = cms.bool(False)` in the Phase-2 producer, 93-94
  `phase2_muon.toReplaceWith`.
- `SimMuon/GEMDigitizer/python/muonGEMDigis_cfi.py`, 16: `phase2_common.toModify(simMuonGEMDigis, instLumi = 5)`.
- `SimMuon/Configuration/python/SimMuon_cff.py`: 27 "while GE0 is in development, just turn off ME0 tasks", 28, 37
  (`phase2_GE0`).
- The effective process (Phase-2 block): `muon task: cms.Task(process.muonGEMDigiTask, process.simMuonCSCDigis,
  process.simMuonDTDigis, process.simMuonRPCDigis)`, `RPC doBkgNoise False | GEM instLumi 5 simulateBkgNoise False |
  CSC doNeutrons False`.

### Ledger and display

- 3.5 hits -> digis: 36 402 / 10 272 = 3.54 (signal), 440 664 / 2 106 681 = 0.21 (mixed).
- (11a): 134 961 = 36 402 tracker + 61 200 + 14 648 + 1247 + 9072 + 6768 + 2160 + 3456 + 8 RPC; tracker 24 218 linked +
  12 184 unlinked. (11b): tracker 12 477 = 319 linked + 12 158 unlinked (97 %); all noise 12 166 = 12 158 + 8 RPC.
  (11a+11b): 440 664 = 23 650 (5.4 %) + 299 939 (68.1 %) + 101 001 (22.9 %) + 6757 + 9317; the signal lost 24 218 -
  23 650 = 568; 299 939 / 64 = 4687 per in-time collision; 23 650 / 4687 = 5.0.
- The ledger, `ledger_11_DIGI.txt` in full:

```
== digiLedger 11_DIGI
signal: run:lumi:event 1:1:1 vertex=(0.0276598,-0.0169037,3.11193) cm | bx 0: 0 pileup events
pileup: run:lumi:event 1:1:747 vertex=(0.0276303,-0.0177769,2.1553) cm | bx 0: 0 pileup events
mixed: run:lumi:event 1:1:1 vertex=(0.0276598,-0.0169037,3.11193) cm | bx -12: 71 pileup events | bx -11: 68 pileup events | bx -10: 54 pileup events | bx -9: 59 pileup events | bx -8: 52 pileup events | bx -7: 61 pileup events | bx -6: 76 pileup events | bx -5: 59 pileup events | bx -4: 65 pileup events | bx -3: 59 pileup events | bx -2: 68 pileup events | bx -1: 54 pileup events | bx 0: 64 pileup events | bx 1: 63 pileup events | bx 2: 62 pileup events | bx 3: 60 pileup events
subdet         (11a)      (11b)  (11a+11b) | mixed by origin: signal / in-time / early / late / no link ; calorimeters: frames >= cut (11a) (11b) (11a+11b), their sum amplitude [ADC] (11a) (11b) (11a+11b)
PXB             3011         38      44725 | 2826 / 40191 / 1689 / 0 / 19
PXF             1789         44      22048 | 1800 / 19731 / 517 / 0 / 0
TIB             5360       2266      79535 | 3038 / 52206 / 21242 / 1393 / 1656
TID             2558        818      30739 | 1727 / 20673 / 7070 / 753 / 516
TOB             6778       3984      93705 | 2733 / 56495 / 29601 / 1416 / 3460
TEC            16906       5327     169912 | 11526 / 110643 / 40882 / 3195 / 3666
EB             61200      61200      61200 | >= 15 ADC: 17 5 247, amplitude 388 80 4932
EE             14648      14648      14648 | >= 15 ADC: 17 0 61, amplitude 675 0 1644
ES              1247        202      83554 | >= 15 ADC: 377 21 7420, amplitude 12134 343 256334
HB              9072       9072       9072 | >= 20 ADC: 76 66 303, amplitude 1883 1522 9493
HE              6768       6768       6768 | >= 20 ADC: 186 5 901, amplitude 7658 173 35790
HO              2160       2160       2160 | >= 20 ADC: 0 0 1, amplitude 0 0 22
HF              3456       3456       3456 | >= 20 ADC: 50 2 810, amplitude 1877 59 26433
DT                 -          -         24 | 0 / 0 / 23 / 1 / 0
CSCstrip           -          -       7216 | 0 / 41 / 1274 / 340 / 5561
CSCwire            -          -        263 | 0 / 0 / 0 / 0 / 263
RPC                8          8          7 | 0 / 0 / 0 / 0 / 7
GEM                -          -        101 | 0 / 0 / 80 / 21 / 0
total         134961     109991     629133 | 
```

- The positions of the jets ((eta, phi) = (-1.6, -2.1) and eta = -3.75) and the 571 primaries are chapters 07 and 09.

### The thresholds: the lines of `thresholds_11_DIGI.txt` quoted in the chapter

The parameters of the V1 table "the cuts of the digitisers", now quoted in the steps:

```
[mix.digitizers.pixel]        ThresholdInElectrons_BPix 1600.0  ThresholdInElectrons_BPix_L1 2000.0  ThresholdInElectrons_BPix_L2 1600.0
                              ThresholdInElectrons_FPix 1600.0  ThresholdSmearing_BPix 245.0 (L1 245, L2 245)  ThresholdSmearing_FPix 210.0
                              AddThresholdSmearing True  NoiseInElectrons 175.0  ReadoutNoiseInElec 350.0  AddNoise True  AddNoisyPixels True
                              ElectronPerAdc 135.0  AdcFullScale 255  TofLowerCut -12.5  TofUpperCut 12.5  AddPixelInefficiency True
                              DeadModules_DB True  killModules True  KillBadFEDChannels True  UseReweighting True  DoPixelAging False
[mix.digitizers.strip]        APVpeakmode False  TOFCutForDeconvolution 50.0  TOFCutForPeak 100.0  RealPedestals True  SingleStripNoise True
                              CommonModeNoise True  cmnRMStib 5.92  cmnRMStid 3.08  cmnRMStob 1.08  cmnRMStec 2.44  electronPerAdcDec 247.0
                              electronPerAdcPeak 262.0  ZeroSuppression True  FedAlgorithm 4  NoiseSigmaThreshold 2.0  Noise True
                              APVShapeDecoFile SimTracker/SiStripDigitizer/data/APVShapeDeco_320.txt  includeAPVSimulation False
[mix.digitizers.ecal]         simHitToPhotoelectronsBarrel 2250.0  simHitToPhotoelectronsEndcap 1800.0  binOfMaximum 6  doPhotostatistics True
                              doENoise True  doESNoise True  ConstantTerm 0.003  applyConstantTerm True  EBCorrNoiseMatrixG12 [1.0, 0.71073, ...]
[mix.digitizers.hcal]         hb.simHitToPhotoelectrons 2000.0  hb.samplingFactors [125.44, ...]  hb.readoutFrameSize 10  hb.binOfMaximum 6
                              hb.doSiPMSmearing True  hb.threshold_currentTDC 18.7  hb.timeSmearing True  he.samplingFactors [210.55, 197.93, 186.12, ...]
                              he.readoutFrameSize 10  he.binOfMaximum 6  he.threshold_currentTDC 18.7  hf1.simHitToPhotoelectrons 6.0
                              hf1.samplingFactor 0.37  hf1.readoutFrameSize 3  hf1.binOfMaximum 2  hf1.photoelectronsToAnalog 2.79
                              hf2.photoelectronsToAnalog 1.843  doNoise True  doEmpty True  doThermalNoise True  doIonFeedback True  doTimeSlew True
                              HBDarkening False  HEDarkening False  HFDarkening False  DelivLuminosity 0  killHE False
[mix (bunch crossings)]       bunchspace 25  minBunch -12  maxBunch 3  input.nbPileupEvents.averageNumber 60.0  input.type poisson
                              input.sequential True  playback True
[simMuonDTDigis]              Smearing 2.4  deadTime 150.0  LinksTimeWindow 10.0  pset.TOFCorrection 3
[simMuonCSCDigis]             strips.pedestal 600.0  strips.pedestalSigma 1.5  strips.gain 2.0  strips.me11gain 4.0  strips.nScaBins 8
                              strips.doNoise True  strips.doCorrelatedNoise True  strips.doSuppression False  strips.peakTimeSigma 3.0
                              strips.bunchTimingOffsets [0.0, 37.53, 37.66, 55.4, ...]  wires.doNoise True
[simMuonRPCDigis]             Noise True  doBkgNoise True  digiModelConfig.averageEfficiency 0.95  digiModelConfig.timingRPCOffset 50.0
[simMuonGEMDigis]             averageEfficiency 0.98  averageNoiseRate 0.001  simulateIntrinsicNoise False  simulateBkgNoise False
                              simulateNoiseCLS True  minBunch -5  maxBunch 3
```

(a selection of `thresholds_11_DIGI.txt`; the CSC `signalStartTime` / `signalStopTime` are in `muonCSCDigis_cfi.py`,
which `digiThresholds.py` does not match. The `strips.bunchTimingOffsets` are the `run2_common` values of
`muonCSCDigis_cfi.py` 84-89, whose comment says "if running in Run 2" but which the Run-3 eras keep: `Run3_2025`
contains `run2_common`.)

### The 2024 and the 2025 settings (Rule D5)

The chapter runs with `YEAR=2025`: `auto:phase1_2025_realistic` = `150X_mcRun3_2025_realistic_v1`, era `Run3_2025`.
`run_11_DIGI_2024.sh` repeats it with `150X_mcRun3_2024_realistic_v2` and `Run3_2024` into `11_DIGI/out2024/`.

What did not change: `process.dumpPython()` of the mixed configuration is identical with both eras except the name of
the global tag (none of `run3_GEM_2025`, `run3_CSC_2025`, `run3_SiPixel_2025`, `stage2L1Trigger_2025`, `ecal_cctiming`,
which `Run3_2025` adds to `Run3_2024`, is used by a module of this step); `thresholds_11_DIGI.txt` is identical; the
input SimHits, the mixing (`addPileupInfo`), the truth (999 / 21 / 211 377), the muon digis and the ES frames of (11a)
and (11b) are identical; every crystal and every HCAL channel has a frame in both.

What changed: the payloads. The six records the digitisers read with another tag (`conddb diff
150X_mcRun3_2024_realistic_v2 150X_mcRun3_2025_realistic_v1`):

| record | 2024 tag | 2025 tag | read by | the two payloads |
|---|---|---|---|---|
| `EcalPedestalsRcd` | `EcalPedestals_2024_corrected_mc` | `EcalPedestals_2025_at80fb_corrected_mc` | the ECAL noise (`EcalCoder.cc`, 99-102) | RMS at gain 12: EB 2.847 -> 3.314, EE 1.963 -> 1.981 |
| `EcalLaserAPDPNRatiosRcd` | `EcalLaserAPDPNRatios_2024_outliers_cleaned_3sigma_mc` | `EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc` | the light yield (`UseLCcorrection = True`, `EcalHitResponse.cc` 180-191) | `p2`: EB 0.827 -> 0.755; EE 1.4-2.0 0.626 -> 0.544, 2.0-2.5 0.290 -> 0.218, 2.5-3.0 0.041 -> 0.013 |
| `HcalSiPMParametersRcd` | `HcalSiPMParameters_2024_50fb_v1.0_mc` | `HcalSiPMParameters_2025_MOY_mc` | the dark current (`HcalSiPMHitResponse.cc` 155) | HB 7.733 -> 14.857 uA, HE 0.943 -> 2.694 uA |
| `SiPixelLorentzAngleSimRcd` | `SiPixelLorentzAngleSim_phase1_38T_2022_v7_fix_mc` | `SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000` | the pixel drift | BPix L1 0.0707 -> 0.0358, L2 0.0709 -> 0.0542, L3/L4 0.0839 -> 0.0709, FPix 0.0770 -> 0.0639 |
| `SiPixel2DTemplateDBObjectRcd` (`numerator`, `denominator`) | `SiPixel2DTemplateDBObject_phase1_38T_2022_v7_fix(_denominator)_mc` | `..._phase1_EoR3_HV800_Tr2000_bugfix4_num`, `_bugfix_den` | the radiation-damage reweighting (`UseReweighting = True`) | not quantified |
| `SiStripBadChannelRcd` | `SiStripBadComponents_realisticMC_for2024_v4_mc` | `SiStripBadComponents_realisticMC_for2025_v1_mc` | the strips killed by the digitiser | 1570 -> 1605 modules (`badstrips` block) |

The records of the selective readout, the HCAL zero suppression and the trigger primitives that changed too
(`EcalSRSettings`, `HcalZSThresholds`, the `EcalTPG*`, `HcalRespCorrs`, `HcalTPChannelParameters`) are read by the jobs
of chapters 12 and 13 and compared in their companions. `EcalChannelStatus` changed as well and has no reader here
(Step 4, yellow).

The payloads (block "payloads"; `H` takes the payload hash of the last IOV of a tag):

    bash <<'XEOF'
    H() { conddb list $1 2>/dev/null | awk 'length($4) == 40 {h = $4} END {print h}'; }
    for Y in 2024 2025; do
      if [ $Y = 2024 ]; then LAS=EcalLaserAPDPNRatios_2024_outliers_cleaned_3sigma_mc; PED=EcalPedestals_2024_corrected_mc
           SIPM=HcalSiPMParameters_2024_50fb_v1.0_mc; PLA=SiPixelLorentzAngleSim_phase1_38T_2022_v7_fix_mc
      else LAS=EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc; PED=EcalPedestals_2025_at80fb_corrected_mc
           SIPM=HcalSiPMParameters_2025_MOY_mc; PLA=SiPixelLorentzAngleSim_phase1_EoR3_HV800_Tr2000; fi
      python3 - $Y <(conddb dump $(H $LAS)) <(conddb dump $(H $PED)) <(conddb dump $(H $SIPM)) <(conddb dump $(H $PLA)) <<'EOF'
    import sys, re, math, collections, ROOT
    ROOT.gSystem.Load('libDataFormatsEcalDetId')
    year, las, ped, sipm, pla = sys.argv[1], *[open(f).read() for f in sys.argv[2:6]]
    eb, ee = las.split('<ee-')
    p2 = lambda t: [float(x) for x in re.findall(r'<p2>([^<]+)</p2>', t)]
    reg = collections.defaultdict(list)
    for i, v in enumerate(p2(ee)):
        d = ROOT.EEDetId.unhashIndex(i)
        r = 2.862 * math.hypot(d.ix() - 50.5, d.iy() - 50.5)          # cm, crystal pitch at z = 317 cm
        eta = -math.log(math.tan(math.atan2(r, 317.) / 2))
        reg['1.4-2.0' if eta < 2 else '2.0-2.5' if eta < 2.5 else '2.5-3.0'].append(v)
    print(year, 'laser APD/PN p2: EB %.3f' % (sum(p2(eb)) / len(p2(eb))),
          ' '.join('EE %s %.3f (%d)' % (k, sum(v) / len(v), len(v)) for k, v in sorted(reg.items())))
    pb, pe = ped.split('<ee-')
    rms = lambda t: [float(x) for x in re.findall(r'<rms-x12>([^<]+)</rms-x12>', t)]
    print(year, 'pedestal RMS at gain 12: EB %.3f EE %.3f ADC' % (sum(rms(pb)) / len(rms(pb)), sum(rms(pe)) / len(rms(pe))))
    for sd in ('HB', 'HE'):
        body = re.search(r'<%scontainer[^>]*>(.*?)</%scontainer>' % (sd, sd), sipm, re.S).group(1)
        dc = [float(x) for x in re.findall(r'<darkCurrent->([^<]+)</darkCurrent->', body) if float(x) > 0]
        print(year, 'SiPM dark current %s: %.3f uA over %d channels' % (sd, sum(dc) / len(dc), len(dc)))
    la = collections.defaultdict(list)
    for i, v in re.findall(r'<first>(\d+)</first>\s*<second>([^<]+)</second>', pla):
        i = int(i); sub = (i >> 25) & 0x7
        la['BPix L%d' % ((i >> 20) & 0xF) if sub == 1 else 'FPix'].append(float(v))
    print(year, 'pixel tan(LA) per tesla:', ' '.join('%s %.4f' % (k, sum(v) / len(v)) for k, v in sorted(la.items())))
    EOF
    done
    XEOF

prints (the `INFO` lines of `conddb` removed)

```
2024 laser APD/PN p2: EB 0.827 EE 1.4-2.0 0.626 (9608) EE 2.0-2.5 0.290 (3784) EE 2.5-3.0 0.041 (1256)
2024 pedestal RMS at gain 12: EB 2.847 EE 1.963 ADC
2024 SiPM dark current HB: 7.733 uA over 9072 channels
2024 SiPM dark current HE: 0.943 uA over 6768 channels
2024 pixel tan(LA) per tesla: BPix L1 0.0707 BPix L2 0.0709 BPix L3 0.0839 BPix L4 0.0839 FPix 0.0770
2025 laser APD/PN p2: EB 0.755 EE 1.4-2.0 0.544 (9608) EE 2.0-2.5 0.218 (3784) EE 2.5-3.0 0.013 (1256)
2025 pedestal RMS at gain 12: EB 3.314 EE 1.981 ADC
2025 SiPM dark current HB: 14.857 uA over 9072 channels
2025 SiPM dark current HE: 2.694 uA over 6768 channels
2025 pixel tan(LA) per tesla: BPix L1 0.0358 BPix L2 0.0542 BPix L3 0.0709 BPix L4 0.0709 FPix 0.0639
```

The numbers, 2024 -> 2025 ((11a) / (11b) / (11a+11b); 2024 from `out2024/ledger_11_DIGI.txt`, `examples_11_DIGI.txt`,
`counts_11_DIGI.txt`):

| quantity | 2024 | 2025 | why |
|---|---|---|---|
| pixel digis linked (11a) | 4982 | 4800 | smaller Lorentz angle and new reweighting templates (the share of each not established) |
| pixel digis without a link (11a) | 7 | 0 | same configuration; a different random draw |
| strip digis linked / unlinked (11a) | 19 513 / 12 256 | 19 418 / 12 184 | bad components; random noise |
| tracker digis | 36 758 / 12 768 / 446 563 | 36 402 / 12 477 / 440 664 | |
| mixed tracker: signal / in-time / early / late / no link | 23 929 / 304 495 / 101 897 / 6756 / 9486 | 23 650 / 299 939 / 101 001 / 6757 / 9317 | |
| EB noise, rms of the first three samples | 2.87 / 2.86 / 3.52 | 3.34 / 3.33 / 3.76 | `EcalPedestals` RMS 2.85 -> 3.31; (11a+11b) plus the early pulses |
| EE noise | 1.97 / 1.96 / 5.64 | 1.98 / 1.98 / 2.98 | (11a+11b): the early pileup at 2.5 < abs(eta) < 3 gives less light in 2025 |
| EB crystal (-82, 239), 3.719 GeV | 71.3 counts, 19.2 per GeV | 63.3 counts, 17.0 per GeV | APD/PN -9 % on average |
| EB, median counts per GeV of the 17 crystals > 0.5 GeV | 19.4 | 17.7 | the same |
| EE, counts per GeV of the crystals > 1 GeV at abs(eta) 1.4-2.0 / 2.0-2.5 / 2.5-3.1 | 15.2 / 1.7 / 2.4 | 13.5 / 1.5 / 1.5 | APD/PN of the rings |
| EB frames >= 15 counts | 13 / 0 / 316 | 17 / 5 / 247 | more noise passes alone; the thin pileup loses more to the darkening |
| EE frames >= 15 counts | 19 / 0 / 132 | 17 / 0 / 61 | darker crystals |
| ES frames; >= 15 counts | 1247 / 202 / 83 547; 377 / 21 / 7350 | 1247 / 202 / 83 554; 377 / 21 / 7420 | ES payloads unchanged; noise draw (mixed) |
| HB frames >= 20 codes | 25 / 12 / 290 | 76 / 66 / 303 | dark current x1.9 |
| HE frames >= 20 codes | 186 / 4 / 925 | 186 / 5 / 901 | dark current x2.9, but small |
| HO / HF frames >= 20 codes | 0 / 0 / 1 and 46 / 3 / 798 | 0 / 0 / 1 and 50 / 2 / 810 | HF payloads unchanged; noise draw |
| HB/HE median of the smallest sample (11a) | 6 | 11 | dark current |
| all digis | 135 317 / 110 282 / 635 025 | 134 961 / 109 991 / 629 133 | tracker digis and ES frames |

### The worked examples: `examples_11_DIGI.txt` in full

The output of `11_DIGI/digiExamples_11_DIGI.py` (FWLite on the signal and mixed DIGI files and the APV pulse file of the
release; the muon collections through a small C++ helper declared with `ROOT.gInterpreter`):

```
== digiExamples 11_DIGI: worked examples from /afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/11_DIGI/out

-- 1. The silicon: the PSimHits of the signal, the digis made of them
  PXB PSimHits=  929  thickness(max |dz local|)=285 um  crossings of the full thickness=592: charge median=48008 e (25%: 34430, 75%: 73814) | per um of path: median 84.2 e (25%: 77.6) -> at normal incidence 23993 e
  PXF PSimHits=  973  thickness(max |dz local|)=290 um  crossings of the full thickness=726: charge median=27594 e (25%: 24603, 75%: 32718) | per um of path: median 82.8 e (25%: 74.0) -> at normal incidence 24015 e
  TIB PSimHits= 1182  thickness(max |dz local|)=290 um  crossings of the full thickness=983: charge median=46627 e (25%: 33841, 75%: 66749) | per um of path: median 93.5 e (25%: 80.3) -> at normal incidence 27122 e
  TID PSimHits=  975  thickness(max |dz local|)=290 um  crossings of the full thickness=854: charge median=29232 e (25%: 24414, 75%: 40292) | per um of path: median 88.2 e (25%: 76.3) -> at normal incidence 25571 e
  TOB PSimHits= 1022  thickness(max |dz local|)=470 um  crossings of the full thickness=710: charge median=71194 e (25%: 54397, 75%: 104233) | per um of path: median 90.5 e (25%: 80.5) -> at normal incidence 42516 e
  TEC PSimHits= 5191  thickness(max |dz local|)=470 um  crossings of the full thickness=1958: charge median=51076 e (25%: 42988, 75%: 69989) | per um of path: median 88.5 e (25%: 79.5) -> at normal incidence 41610 e
  pixel digis=4800  ADC median=69  25%=46 75%=105  at full scale (255)=170  below 50=1348
  pixel ADC response (BPix L2-4, FPix):   1600 e -> ADC  31 ; layer 1: ADC  34
  pixel ADC response (BPix L2-4, FPix):   2000 e -> ADC  33 ; layer 1: ADC  36
  pixel ADC response (BPix L2-4, FPix):   5000 e -> ADC  49 ; layer 1: ADC  51
  pixel ADC response (BPix L2-4, FPix):  10000 e -> ADC  80 ; layer 1: ADC  80
  pixel ADC response (BPix L2-4, FPix):  15000 e -> ADC 115 ; layer 1: ADC 112
  pixel ADC response (BPix L2-4, FPix):  20000 e -> ADC 151 ; layer 1: ADC 147
  pixel ADC response (BPix L2-4, FPix):  25000 e -> ADC 188 ; layer 1: ADC 181
  pixel ADC response (BPix L2-4, FPix):  30000 e -> ADC 222 ; layer 1: ADC 214
  pixel ADC response (BPix L2-4, FPix):  40000 e -> ADC 255 ; layer 1: ADC 255
  pixel ADC reaches 255 at 35592 e (L2-4, FPix)
  strip digis linked=19418 ADC median=64 25%=33 75%=106 (>=254: 990) | not linked=12184 ADC median=18 25%=15 75%=21 max=85
  linked strip clusters (runs of adjacent linked strips)=6473, strips per cluster=3.00

-- 2. The APV25 deconvolution pulse of the release (SimTracker/SiStripDigitizer/data/APVShapeDeco_320.txt)
  2001 values, resolution 0.1 ns, maximum at index 500
  SiLinearChargeDivider::TimeResponse: the charge is multiplied by shape[t0 + (r/c - tof)/resolution]; a hit of bunch crossing -1 has tof shifted by -25 ns, i.e. it is read 25 ns AFTER its peak
  read -30.0 ns after the peak: 0.004
  read -25.0 ns after the peak: 0.065
  read -20.0 ns after the peak: 0.239
  read -15.0 ns after the peak: 0.465
  read -12.5 ns after the peak: 0.582
  read -10.0 ns after the peak: 0.695
  read  -5.0 ns after the peak: 0.902
  read  +0.0 ns after the peak: 1.000
  read  +5.0 ns after the peak: 0.921
  read +10.0 ns after the peak: 0.742
  read +12.5 ns after the peak: 0.635
  read +15.0 ns after the peak: 0.523
  read +20.0 ns after the peak: 0.302
  read +25.0 ns after the peak: 0.121
  read +30.0 ns after the peak: 0.007
  read +40.0 ns after the peak: -0.091
  read +50.0 ns after the peak: -0.108
  curve (t after the peak [ns], shape): (-40.0,0.004) (-37.5,0.004) (-35.0,0.004) (-32.5,0.004) (-30.0,0.004) (-27.5,0.018) (-25.0,0.065) (-22.5,0.141) (-20.0,0.239) (-17.5,0.349) (-15.0,0.465) (-12.5,0.582) (-10.0,0.695) (-7.5,0.802) (-5.0,0.902) (-2.5,0.975) (0.0,1.000) (2.5,0.979) (5.0,0.921) (7.5,0.840) (10.0,0.742) (12.5,0.635) (15.0,0.523) (17.5,0.412) (20.0,0.302) (22.5,0.203) (25.0,0.121) (27.5,0.056) (30.0,0.007) (32.5,-0.030) (35.0,-0.057) (37.5,-0.077) (40.0,-0.091) (42.5,-0.100) (45.0,-0.105) (47.5,-0.108) (50.0,-0.108) (52.5,-0.107) (55.0,-0.104) (57.5,-0.101) (60.0,-0.097) (62.5,-0.092) (65.0,-0.087) (67.5,-0.083) (70.0,-0.078) (72.5,-0.073) (75.0,-0.068) (77.5,-0.064) (80.0,-0.059)
  rises above 0.01 at 28.4 ns before the peak; crosses zero 30.5 ns after the peak; minimum -0.108 at 49.2 ns

-- 3. The ECAL data frames of the signal as the front-ends hold them (simEcalUnsuppressedDigis: every crystal), and
      the energy the particles left in the crystal (what the readout of chapter 13 keeps of them is in readout_13_FED.txt)
  EB: 61200 frames, 10 samples each; gain ids of all samples: {1: 612000}; first three samples of all frames: mean 200.0, rms 3.34 ADC
    ieta=-82 iphi=239 amplitude=63.3 ADC (max - mean of first 3) deposit (0-100 ns)=3.719 GeV -> 17.0 ADC/GeV | samples [204, 201, 200, 200, 250, 265, 253, 241, 231, 219] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ieta=54 iphi=142 amplitude=56.3 ADC (max - mean of first 3) deposit (0-100 ns)=3.184 GeV -> 17.7 ADC/GeV | samples [205, 202, 204, 202, 245, 260, 251, 242, 230, 222] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ieta=60 iphi=162 amplitude=31.3 ADC (max - mean of first 3) deposit (0-100 ns)=1.388 GeV -> 22.6 ADC/GeV | samples [195, 197, 198, 197, 220, 228, 219, 213, 211, 204] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ieta=-44 iphi=219 amplitude=29.3 ADC (max - mean of first 3) deposit (0-100 ns)=1.599 GeV -> 18.4 ADC/GeV | samples [195, 193, 193, 194, 215, 223, 218, 212, 204, 204] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ieta=-82 iphi=258 amplitude=18.7 ADC (max - mean of first 3) deposit (0-100 ns)=0.455 GeV -> 41.0 ADC/GeV | samples [196, 196, 194, 202, 206, 207, 212, 214, 210, 209] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    crystals with a deposit > 0.5 GeV: 17, ADC per GeV median 17.7 (deposits 0.57-3.72 GeV)
    crystals with an in-time deposit: 5218 (67.08 GeV); frames with an amplitude >= 15 ADC: 17, of them with a deposit: 8
    deposit > 0.1 GeV: 113 crystals, 8 of them with an amplitude >= 15 ADC
    deposit > 0.5 GeV: 17 crystals, 7 of them with an amplitude >= 15 ADC
    deposit > 1.0 GeV: 6 crystals, 5 of them with an amplitude >= 15 ADC
  EE: 14648 frames, 10 samples each; gain ids of all samples: {1: 146480}; first three samples of all frames: mean 200.0, rms 1.98 ADC
    ix=31 iy=7 z=-1 amplitude=107.3 ADC (max - mean of first 3) deposit (0-100 ns)=7.882 GeV -> 13.6 ADC/GeV | samples [199, 201, 202, 215, 283, 308, 298, 276, 253, 235] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ix=28 iy=13 z=-1 amplitude=107.3 ADC (max - mean of first 3) deposit (0-100 ns)=12.780 GeV -> 8.4 ADC/GeV | samples [195, 197, 198, 213, 281, 304, 294, 271, 253, 238] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ix=30 iy=8 z=-1 amplitude=67.7 ADC (max - mean of first 3) deposit (0-100 ns)=4.129 GeV -> 16.4 ADC/GeV | samples [198, 201, 202, 210, 253, 268, 262, 246, 233, 222] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ix=30 iy=7 z=-1 amplitude=47.0 ADC (max - mean of first 3) deposit (0-100 ns)=3.485 GeV -> 13.5 ADC/GeV | samples [203, 202, 201, 207, 236, 249, 243, 232, 224, 214] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ix=34 iy=10 z=-1 amplitude=45.0 ADC (max - mean of first 3) deposit (0-100 ns)=4.517 GeV -> 10.0 ADC/GeV | samples [202, 202, 199, 204, 236, 246, 243, 233, 224, 215] gains [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    crystals with a deposit > 0.5 GeV: 78, ADC per GeV median 6.9 (deposits 0.50-12.78 GeV)
    crystals with an in-time deposit: 6117 (288.62 GeV); frames with an amplitude >= 15 ADC: 17, of them with a deposit: 17
    deposit > 0.1 GeV: 553 crystals, 17 of them with an amplitude >= 15 ADC
    deposit > 0.5 GeV: 78 crystals, 17 of them with an amplitude >= 15 ADC
    deposit > 1.0 GeV: 34 crystals, 17 of them with an amplitude >= 15 ADC
    EE crystals > 1 GeV at 1.4 <= |eta| < 2.0: 19, deposits 1.03-12.78 GeV, amplitude 7-107 ADC, ADC per GeV median 13.5
    EE crystals > 1 GeV at 2.0 <= |eta| < 2.5: 3, deposits 1.11-1.85 GeV, amplitude 1-7 ADC, ADC per GeV median 1.5
    EE crystals > 1 GeV at 2.5 <= |eta| < 3.1: 12, deposits 1.02-5.81 GeV, amplitude 0-7 ADC, ADC per GeV median 1.5

-- 4. The HCAL frames of the signal as the front-ends hold them (simHcalUnsuppressedDigis: every channel)
  HB/HE QIE11: 15840 frames of 10 time slices, sample of interest at index [5]; median of the smallest sample of each frame: 11
    subdet=2 ieta=-18 iphi=50 depth=3  ADC [7, 11, 8, 7, 5, 118, 93, 51, 35, 34]  TDC [63, 23, 63, 63, 63, 6, 62, 62, 62, 62]
    subdet=2 ieta=-18 iphi=48 depth=1  ADC [8, 12, 8, 6, 8, 109, 84, 44, 29, 21]  TDC [63, 63, 63, 63, 63, 6, 62, 62, 62, 62]
    subdet=2 ieta=-19 iphi=48 depth=1  ADC [3, 6, 7, 6, 8, 100, 77, 38, 19, 13]  TDC [63, 63, 63, 63, 63, 7, 62, 62, 62, 49]
    subdet=2 ieta=-18 iphi=48 depth=2  ADC [6, 8, 9, 14, 11, 88, 66, 33, 19, 14]  TDC [63, 63, 63, 34, 63, 6, 62, 62, 62, 62]
    median frame (by max - min): subdet=1 ieta=16 iphi=38 depth=1  ADC [15, 16, 22, 17, 20, 22, 17, 25, 18, 18]  TDC [63, 63, 19, 63, 20, 62, 34, 9, 44, 62]
  HF QIE10: 3456 frames of 3 time slices, sample of interest at index [1]; median of the smallest sample of each frame: 3
    subdet=4 ieta=-34 iphi=11 depth=1  ADC [2, 122, 20]  TDC [-1, -1, -1]
    subdet=4 ieta=-34 iphi=11 depth=3  ADC [5, 121, 18]  TDC [-1, -1, -1]
    subdet=4 ieta=-34 iphi=11 depth=2  ADC [3, 103, 15]  TDC [-1, -1, -1]
    subdet=4 ieta=-34 iphi=11 depth=4  ADC [3, 100, 12]  TDC [-1, -1, -1]
    median frame (by max - min): subdet=4 ieta=-31 iphi=43 depth=4  ADC [3, 2, 4]  TDC [-1, -1, -1]

-- 5. The muon digis of the mixed event (simMuon*Digis); the iteration is done by a small C++ helper
  DT digis=24 (wheel station sector superlayer layer wire time[ns]):
    -2 1 4 2 1 5 289.062
    2 1 5 1 3 2 289.062
    -2 1 4 2 4 5 338.281
    -2 1 6 1 4 16 344.531
    2 2 4 1 2 29 352.344
    2 1 10 1 4 5 365.625
    2 2 4 1 1 29 395.312
    -2 1 4 3 1 30 404.688
    -2 1 6 1 1 23 408.594
    -2 1 4 2 3 5 435.938
    2 1 5 1 1 2 446.875
    -2 1 4 3 2 31 473.438
    -2 1 4 2 2 5 476.562
    -2 1 6 1 1 15 501.562
    2 1 10 1 3 5 518.75
    -2 1 6 1 3 15 557.812
    2 1 5 1 2 3 558.594
    0 1 6 3 4 38 587.5
    2 1 10 1 1 5 600.781
    0 1 10 3 3 18 643.75
    -2 1 6 1 2 16 645.312
    2 1 10 1 2 6 678.906
    -2 1 6 1 2 24 681.25
    2 2 1 1 3 56 711.719
  CSC strip digis=7216 in 47 chambers (endcap station ring chamber: strips)
    1 1 1 26: 112 strip digis in layers 1,2,3,4,5
    1 1 1 27: 208 strip digis in layers 1,2,3,4,5,6
    1 1 1 3: 176 strip digis in layers 1,2,3,4,5,6
    1 1 1 31: 160 strip digis in layers 1,2,3,4,5,6
    1 1 1 36: 192 strip digis in layers 1,2,3,4,5,6
    1 1 1 4: 160 strip digis in layers 1,2,3,4,5,6
    1 1 1 5: 128 strip digis in layers 1,2,3,4,5,6
    1 1 4 11: 192 strip digis in layers 1,2,3,4,5,6
    1 1 4 15: 192 strip digis in layers 1,2,3,4,5,6
    1 1 4 21: 160 strip digis in layers 1,2,3,4,5,6
    1 1 4 23: 112 strip digis in layers 1,2,3,4,5,6
    1 1 4 4: 96 strip digis in layers 1,2,3,4,5,6
    1 1 4 5: 160 strip digis in layers 1,2,3,4,5,6
    1 1 4 7: 64 strip digis in layers 1,2,3,4
    1 1 4 8: 144 strip digis in layers 1,2,3,4,5,6
    1 1 4 9: 112 strip digis in layers 2,3,4,5,6
    1 2 1 1: 80 strip digis in layers 1,2,3,4,5
    1 2 1 5: 144 strip digis in layers 1,2,3,4,5,6
    1 2 1 8: 192 strip digis in layers 1,2,3,4,5,6
    2 1 1 19: 96 strip digis in layers 1,2,3,4,5,6
    2 1 1 20: 288 strip digis in layers 1,2,3,4,5,6
    2 1 1 26: 176 strip digis in layers 1,2,3,4,5,6
    2 1 1 30: 176 strip digis in layers 1,2,3,4,5,6
    2 1 1 31: 256 strip digis in layers 1,2,3,4,5,6
    2 1 1 4: 160 strip digis in layers 1,2,3,4,5,6
    2 1 1 6: 192 strip digis in layers 1,2,3,4,5,6
    2 1 1 7: 176 strip digis in layers 1,2,3,4,5,6
    2 1 2 25: 144 strip digis in layers 1,2,3,4,5,6
    2 1 4 12: 192 strip digis in layers 1,2,3,4,5,6
    2 1 4 14: 160 strip digis in layers 1,2,3,4,5,6
    2 1 4 16: 96 strip digis in layers 1,2,3,4,5,6
    2 1 4 18: 144 strip digis in layers 1,2,3,4,5,6
    2 1 4 19: 288 strip digis in layers 1,2,3,4,5,6
    2 1 4 2: 192 strip digis in layers 1,2,3,4,5,6
    2 1 4 25: 96 strip digis in layers 1,2,3,4,5,6
    2 1 4 27: 128 strip digis in layers 1,2,3,4,5,6
    2 1 4 3: 192 strip digis in layers 1,2,3,4,5,6
    2 1 4 33: 128 strip digis in layers 1,2,3,4,5,6
    2 1 4 9: 192 strip digis in layers 1,2,3,4,5,6
    2 2 1 10: 256 strip digis in layers 1,2,3,4,5,6
    2 2 1 11: 48 strip digis in layers 1,2,6
    2 2 1 16: 96 strip digis in layers 1,2,3,4,5,6
    2 2 1 3: 160 strip digis in layers 1,2,3,4,5,6
    2 2 1 4: 96 strip digis in layers 1,2,3,4,5,6
    2 2 1 7: 112 strip digis in layers 2,3,4,5,6
    2 3 1 11: 96 strip digis in layers 1,2,3,4,5,6
    2 4 1 11: 96 strip digis in layers 1,2,3,4,5,6
  CSC strip with the largest pulse: endcap 1 ME1/4 chamber 8 layer 3 strip 2, 8 samples (50 ns each): 1021 952 2887 4095 4095 4095 4095 4095
  CSC strip pulse heights (max - min of the 8 samples): median 5, 90% 18, max 3143
  a median strip: ME1/4 chamber 14 layer 3 strip 27: 1012 1009 1007 1009 1010 1007 1009 1012
  CSC wire digis=263 in 41 chambers; first time bin: {'0': 19, '1': 57, '2': 24, '3': 24, '4': 22, '5': 2, '6': 5, '7': 17, '8': 16, '9': 38, '10': 22, '11': 16, '13': 1}
  RPC digis=7 (region station ring strip bx): -1 1 2 15 0; 0 1 2 53 1; 0 2 -1 6 -3; 1 3 2 24 4; -1 3 3 28 -3; -1 3 3 22 -2; -1 4 2 27 0
  GEM digis=101 (region station chamber layer strip bx): -1 1 32 1 362 -6; -1 1 32 1 363 -6; -1 1 32 1 364 -6; -1 1 11 1 120 -1; -1 1 11 1 121 -1; 1 1 26 1 292 -4; 1 1 26 1 293 -4; 1 1 26 1 294 -4; -1 1 30 1 204 -7; -1 1 30 1 205 -7; -1 1 30 1 206 -7; -1 1 30 1 220 -8; 1 1 20 1 206 -2; 1 1 20 1 207 -2; 1 1 36 1 159 -6; 1 1 36 1 160 -6; 1 1 5 1 290 1; 1 1 5 1 291 1; -1 1 6 1 311 1; -1 1 6 1 312 1; 1 1 27 1 370 -6; 1 1 27 1 371 -6; 1 1 4 1 27 1; 1 1 4 1 28 1; 1 1 26 1 383 -6; -1 1 7 1 56 -1; -1 1 7 1 57 -1; 1 1 9 1 149 -4; 1 1 9 1 150 -4; 1 1 9 1 151 -4; 1 1 9 1 152 -4; -1 1 20 1 213 -11; -1 1 20 1 214 -11; -1 1 20 1 215 -11; -1 1 2 1 163 -7; -1 1 2 1 164 -7; -1 1 2 1 164 -6; -1 1 2 1 165 -6; -1 1 2 1 172 -10; -1 1 2 1 173 -10; -1 1 2 1 174 -10; -1 1 2 1 175 -10; 1 1 7 1 127 -11; 1 1 7 1 128 -11; -1 1 12 1 220 -9; -1 1 12 1 221 -9; 1 1 15 1 89 2; 1 1 15 1 90 2; 1 1 15 1 91 2; -1 1 20 2 315 3; -1 1 20 2 316 3; -1 1 20 2 317 3; 1 1 21 2 353 -3; 1 1 21 2 354 -3; 1 1 21 2 355 -3; 1 1 21 2 356 -4; 1 1 21 2 356 -3; 1 1 21 2 357 -3; 1 1 21 2 358 -3; -1 1 31 2 370 -6; -1 1 31 2 371 -6; -1 1 31 2 372 -6; -1 1 32 2 380 -6; -1 1 32 2 381 -6; -1 1 32 2 382 -6; 1 1 26 2 307 -3; 1 1 26 2 308 -3; -1 1 30 2 184 -7; -1 1 30 2 185 -7; -1 1 30 2 186 -7; 1 1 36 2 168 -4; 1 1 36 2 169 -4; 1 1 2 2 304 -11; 1 1 5 2 276 1; 1 1 5 2 277 1; -1 1 6 2 305 1; -1 1 6 2 306 1; 1 1 27 2 361 -6; 1 1 27 2 362 -6; 1 1 27 2 363 -6; 1 1 4 2 17 1; 1 1 4 2 18 1; -1 1 7 2 63 -2; -1 1 7 2 64 -2; -1 1 7 2 65 -2; -1 1 7 2 65 0; 1 1 9 2 129 -4; 1 1 9 2 130 -4; 1 1 9 2 131 -4; -1 1 20 2 210 -12; -1 1 2 2 165 -11; -1 1 2 2 166 -11; 1 1 7 2 116 -10; 1 1 7 2 117 -10; 1 1 7 2 118 -10; -1 1 12 2 226 -10; -1 1 12 2 227 -10; 1 1 15 2 73 1; 1 1 15 2 74 1; 1 1 15 2 75 1; -1 2 16 1 116 -7
```

### Why playback

The chapter-10 mixing (`mixOnly_cff`, no digitiser) drew 71 68 54 59 52 61 76 59 65 59 68 54 | 64 | 63 62 60 collisions
in bx -12..3 with seed 12345 (`test/08_PU/out/draw_08_PU.txt`, `10_SIM/out/step3_MIX_10_SIM.log`). The same seed in a
DIGI job draws otherwise because the digitisers of the signal take their random numbers from the engine of `mix` before
`PileUp::CalculatePileup` is called (`Mixing/Base/src/BMixingModule.cc`, lines 292-299; the mechanism is the yellow
block of Step 6 of `chapter_10_SIM.md`). Seen in this book: the bx -1..1 version of this chapter, run without playback,
drew 65 / 67 / 56 collisions in bx -1 / 0 / +1 instead of the 71 / 68 / 54 of chapter 10 (an earlier run; its output is
not among the kept files of `test/tmp/out_bx-1to1/11_DIGI/out/`, which are those of the playback run, so the number
rests on the first version of this companion). With `playback = True` the module mixes exactly library events 1-746,
747-810 and 811-995, as `addPileupInfo` confirms (`counts_11_DIGI.txt`).

### Moved, condensed or dropped from the V1 chapter

- "The numbers of the event" (sections 3.1-3.6 of V1) went into the steps: the windows into Step 1, the pixel and strip
  examples into Steps 2 and 3, the ECAL, HCAL and muon examples into Steps 4-6, the three samples side by side into
  "Ledger and display".
- "Open problems for Phase-2" went into the red blocks of the steps (one or two per step); the ECAL ageing customisation
  (`aging.py` 185-207: five ECAL records, PF thresholds) and the HCAL ZS of the hard-coded conditions
  (`HcalDbHardcode.cc` 218-221) stay here only. The premixing remark of V1 ("no noisy pixels, no calorimeter noise" in
  stage 1) was not verified and is dropped.
- The tables "the digitisation at a glance" and "the cuts of the digitisers" are gone: their entries are in the steps
  (with the release lines) and in the thresholds lines above.
- The long TikZ chain of modules is replaced by the six-step figure 11.1 and the mermaid charts of this companion.
- The bx -1..1 history (12 DT digis on the same wires 275 ns earlier, the 65 / 67 / 56 draw, the muon formerly in time
  and found by the Level-1 trigger) stays in this companion ("Why playback", Step 6 numbers).
- Corrected against V1: "about half a GeV in the crystal of the worked example" (15 counts are 0.88 GeV there, 0.57 GeV
  in a perfect crystal); "the muon of a kaon decay" (the truth file shows a decay in flight, not its parent); "133 from
  five other early crossings" (four: bx -11, -9, -8, -3); the pixel "noise" digis are "digis without a link".
- Dropped from the chapter as belonging to other chapters: the ECAL trigger-primitive comparison (chapter 12), the
  forward proton of 6799.8 GeV and the 351 GeV of library event 747 (chapters 09 and 10).
