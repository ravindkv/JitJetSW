# [E0] Chapter 07, GenJet: technical companion

The technical companion of `doc/chapter/chapter_07_GenJet.tex` (Rule C of `ConstitutionV2.txt`). It gives the
overview of the chapter and how to run it, then one section per step of the .tex with the plugins, the commands and
our analysis code, then the content of the output file. The last section lists every number the chapter quotes,
copied from `test/07_GenJet/out/` or read from its ROOT file with the two FWLite scripts below. All commands are run
from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

This is the first chapter that reads the file of another chapter with a `cmsDriver.py` step of its own. Only the
arguments not already explained in `chapter_01_ME.md` are explained here; the tools of chapters 01-06 get a pointer.

## Overview

1. One `cmsDriver.py` command writes the configuration of a `USER` step (process `GENJET`) that reads the GEN file of
   chapter 06.
2. One `cmsRun` job runs the jet input selection and the four anti-kT producers on the one event of that file.
3. The analyzer draws one page per jet collection, and `genLedger.py` writes the ledger with the jets.
4. The FWLite scripts of this companion (steps 2 and 3) read the numbers that neither of them prints.

```mermaid
flowchart LR
  in[("06_Decay/out/step1_GEN_06_Decay.root<br/>genParticles: 1846, 634 of status 1")] --> job
  drv["cmsDriver.py step2<br/>-s USER:JitJetSW/Journey/genJet_cff.genJetSequence"] --> cfg["07_GenJet/step2_GENJET_07_GenJet_cfg.py"]
  subgraph job["cmsRun, process GENJET"]
    sel["genParticlesForJets, genParticlesForJetsNoNu<br/>InputGenJetsParticleSelector<br/>step 1"] --> ak["ak4GenJets, ak8GenJets, ak4GenJetsNoNu, ak8GenJetsNoNu<br/>FastjetJetProducer, anti-kT<br/>steps 2-4"]
  end
  cfg --> job
  job --> root[("07_GenJet/out/step2_GENJET_07_GenJet.root")]
  root --> ana["GenJetAnalyzer (after GenPartAnalyzer)<br/>common/genJetAnalyzer_cfg.py"] --> pdf["genJetAnalyzer_07_GenJet_AK4, _AK4NoNu, _AK8.pdf<br/>figures 7.2 and 7.3; the log"]
  root --> led["common/genLedger.py --jets"] --> txt["ledger_07_GenJet.txt"]
  root --> fw["FWLite: antikt_07.py, extras_07.py<br/>(this companion)"] --> num["the numbers of steps 2-4"]
```

### How to run

    ./07_GenJet/run_07_GenJet.sh                     # everything: cmsDriver.py, cmsRun, GenJetAnalyzer, ledger
    JETPTMIN=10 ./07_GenJet/run_07_GenJet.sh         # jets with pT > 10 GeV instead of 3
    JETS=ak4GenJets,ak8GenJetsNoNu ./07_GenJet/run_07_GenJet.sh   # other collections drawn (all four are always produced)
    REGEN=0 ./07_GenJet/run_07_GenJet.sh             # keep step2_GENJET_07_GenJet.root, redo only the analysis
    RUN=0 ./07_GenJet/run_07_GenJet.sh               # only write 07_GenJet/step2_GENJET_07_GenJet_cfg.py
    ANALYZE=0 ./07_GenJet/run_07_GenJet.sh           # the GENJET step without the analyzer and the ledger

What the script does, and where each helper is explained:

- It sets `CHAPTER=07_GenJet`, sources `common/jitjet_common.sh` and calls `jitjet_init` and `jitjet_build` (see
  `chapter_01_ME.md`). Chapter 07 keeps the 2024 settings of Rule D5.
- `in=$(jitjet_prev 06_Decay step1_GEN_06_Decay.root)` gives the input (see `chapter_03_MnM.md`).
- `REGEN=0` keeps the GENJET file, as in `chapter_05_Had.md`. Chapters 08 and 09 read this file.
- `run_cmsrun <cfg> <log> key=value ...` (`common/jitjet_common.sh`, line 181) is new here. It runs `cmsRun` in
  `07_GenJet/out/` with the VarParsing options of an analyzer configuration, and stops with the tail of the log if the
  job fails.
- `pdf_pages_png` (line 189) converts nothing here: `PNG` is 0 for chapters 01-08, whose .tex include the PDF pages
  themselves.

### The cmsDriver.py command

The command of the chapter, as the script runs it (`run_driver`, `chapter_01_ME.md`). The header of
`07_GenJet/step2_GENJET_07_GenJet_cfg.py`, "with command line options", shows it with the absolute paths that the
script passes. `07_GenJet/out/step2_GENJET_07_GenJet_cfg.driver.log` is its output. Copy-pastable from `test/`:

    cmsDriver.py step2 --filein file:$PWD/06_Decay/out/step1_GEN_06_Decay.root \
      --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended -n -1 \
      -s USER:JitJetSW/Journey/genJet_cff.genJetSequence --processName GENJET \
      --datatier GEN --eventcontent FEVTDEBUG --fileout file:step2_GENJET_07_GenJet.root \
      --outputCommands "drop *_ak4GenJets*_*_GEN,drop *_ak8GenJets*_*_GEN" \
      --customise_commands "for m in ('ak4GenJets', 'ak8GenJets', 'ak4GenJetsNoNu', 'ak8GenJetsNoNu'): getattr(process, m).jetPtMin = 3" \
      --python_filename 07_GenJet/step2_GENJET_07_GenJet_cfg.py --no_exec

The arguments new in this chapter are in the table below. Two others are explained in their steps: `-s USER:...` in
step 1 and the `jetPtMin` loop of `--customise_commands` in step 2.

| argument | meaning |
|---|---|
| `step2` | the positional argument. In chapter 01 it was the generator fragment. Without a GEN step it is only the name of the configuration (`process.configurationMetadata.annotation = 'step2 nevts:-1'`), and any word works |
| `--filein file:.../step1_GEN_06_Decay.root` | the input. The source becomes a `PoolSource` that reads this file, instead of the `EmptySource` of a generator job. `file:` means a local file, not a dataset (Rule D2: the output of chapter 06 is the input of chapter 07) |
| `-n -1` | all events of the input (`process.maxEvents.input = -1`); the file holds one event |
| `--processName GENJET` | the name of the process. It is the fourth field of every product made here (`ak4GenJets__GENJET`); the copied input products keep `GEN`. Without it the process would take the name of the last step, `USER` (`Configuration/Applications/python/cmsDriverOptions.py`, lines 178-192) |
| `--outputCommands "drop *_ak4GenJets*_*_GEN,drop *_ak8GenJets*_*_GEN"` | two keep/drop statements appended to the event content. They drop the jets that the GEN step of chapter 06 had already made (`pgen` contains `genJetMET`, process `GEN`), so that the file holds one set of jets. The wildcard `ak4GenJets*` also covers `ak4GenJetsNoNu` and the `rho`, `sigma`, `rhos`, `sigmas` products of the four producers |

Not passed: `--beamspot` (there is no GEN step, so nothing is smeared) and a generator fragment. For `--conditions`,
`--era`, `--geometry`, `--datatier`, `--eventcontent`, `--fileout`, `--customise_commands`, `--python_filename` and
`--no_exec`, see `chapter_01_ME.md`: the values are those of chapter 01. The global tag and the geometry are loaded,
but no module of this job uses them.

### The cmsRun job

    cd 07_GenJet/out
    cmsRun ../step2_GENJET_07_GenJet_cfg.py > step2_GENJET_07_GenJet.log 2>&1     # a few seconds
    cd ../..

`07_GenJet/step2_GENJET_07_GenJet_cfg.py` has the shape described in `chapter_01_ME.md`, with these differences:

- `process = cms.Process('GENJET', Run3_2024)`.
- `process.load('JitJetSW.Journey.genJet_cff')` instead of `Generator_cff`, the vertex smearing and
  `genFilterSummary_cff`.
- `process.source = cms.Source("PoolSource", fileNames = ['file:.../step1_GEN_06_Decay.root'])`, and
  `process.maxEvents.input = -1`.
- No `generator` and no `ProductionFilterSequence`.
- The two lines `process.FEVTDEBUGoutput.outputCommands.append('drop *_ak4GenJets*_*_GEN')` (and the same for `ak8`).
- The paths `user_step = cms.Path(process.genJetSequence)`, `endjob_step` and `FEVTDEBUGoutput_step`.
- The call `associatePatAlgosToolsTask(process)`, which `cmsDriver.py` adds to every configuration; it does nothing
  here.
- The `jetPtMin` loop of `--customise_commands`.

The modules of `genJetSequence` sit in `cms.Task`s and run unscheduled, that is when the output module asks for their
products. The log `07_GenJet/out/step2_GENJET_07_GenJet.log` holds the open and close messages of the input file and
the banner of FastJet release 3.4.1, nothing else.

### The analysis commands

From `test/` (the script runs the same commands through `run_cmsrun`):

    cd 07_GenJet/out
    cmsRun ../../common/genJetAnalyzer_cfg.py inputFiles=file:$PWD/step2_GENJET_07_GenJet.root \
        outputFile=genJetAnalyzer_07_GenJet.root maxEvents=1 eventsToProcess=1:1:1 maxStage=5 \
        jets=ak4GenJets,ak4GenJetsNoNu,ak8GenJets \
        jetPdfFiles=genJetAnalyzer_07_GenJet_AK4.pdf,genJetAnalyzer_07_GenJet_AK4NoNu.pdf,genJetAnalyzer_07_GenJet_AK8.pdf \
        sampleLabel="chapter 07_GenJet: generator jets|anti-kT R = 0.4 / 0.8 on the status 1 particles|jet pT > 3 GeV|bbbar pTHat > 100 GeV, 13.6 TeV" \
        > genJetAnalyzer_07_GenJet.log 2>&1
    python3 ../../common/genLedger.py step2_GENJET_07_GenJet.root --event 1:1:1 --jets ak4GenJets,ak4GenJetsNoNu,ak8GenJets \
        > ledger_07_GenJet.txt 2> ledger_07_GenJet.log
    cd ../..

| file in `07_GenJet/out/` | produced by | content |
|---|---|---|
| `step2_GENJET_07_GenJet.root`, `.log`, `_cfg.driver.log` | `cmsRun`, `cmsDriver.py` | the GENJET file (section "The output file"), its log, the output of `cmsDriver.py` |
| `genJetAnalyzer_07_GenJet_AK4.pdf`, `_AK4NoNu.pdf`, `_AK8.pdf` | GenJetAnalyzer | one page per collection drawn (figures 7.2 and 7.3, vector PDF, Rule E1) |
| `genJetAnalyzer_07_GenJet.root` | GenJetAnalyzer, GenPartAnalyzer (TFileService) | per collection: `nJets`, `jetPt`, `jetEta`, `nConstituents`, `etaPhiPt`, `ptBjet`, `ptBbarJet`, `ptNetBBbarJets`, `responseB`; the histograms of the stages |
| `genJetAnalyzer_07_GenJet.log` | `cmsRun` | the five generator stages (GenPartAnalyzer) and the jets of every collection (GenJetAnalyzer) |
| `ledger_07_GenJet.txt`, `.log` | `genLedger.py` | the ledger with the jets; stderr (empty) |

## Step 1: the particles offered to the clustering

```mermaid
flowchart LR
  gp[("genParticles, process GEN<br/>reco::GenParticle, 1846")] --> sel["genParticlesForJets<br/>InputGenJetsParticleSelector<br/>RecoJets/JetProducers"]
  gp --> seln["genParticlesForJetsNoNu<br/>InputGenJetsParticleSelector<br/>also ignores 12, 14, 16"]
  sel --> v["reco::CandidatePtrVector<br/>634 pointers, not stored"]
  seln --> vn["reco::CandidatePtrVector<br/>633 pointers, not stored"]
  v --> ak["ak4GenJets, ak8GenJets<br/>step 2"]
  vn --> akn["ak4GenJetsNoNu, ak8GenJetsNoNu<br/>steps 3, 4"]
```

### The commands

| argument | meaning |
|---|---|
| `-s USER:JitJetSW/Journey/genJet_cff.genJetSequence` | the only step; `cmsDriver.py` adds `ENDJOB` ("USER:JitJetSW/Journey/genJet_cff.genJetSequence,ENDJOB" in the driver log). A `USER` step loads the python module `JitJetSW.Journey.genJet_cff` of the package and puts the named sequence into a path, `process.user_step = cms.Path(process.genJetSequence)` |

The sequence, `python/genJet_cff.py`, takes the standard modules that
`Configuration/StandardSequences/python/Generator_cff.py` runs inside the GEN step (as `genJetMET`, part of `pgen`,
lines 51-59):

```python
from RecoJets.Configuration.GenJetParticles_cff import genParticlesForJets, genParticlesForJetsNoNu
from RecoJets.JetProducers.ak4GenJets_cfi import ak4GenJets
from RecoJets.JetProducers.ak8GenJets_cfi import ak8GenJets
ak4GenJetsNoNu = ak4GenJets.clone(src='genParticlesForJetsNoNu')
ak8GenJetsNoNu = ak8GenJets.clone(src='genParticlesForJetsNoNu')
genJetInputTask = cms.Task(genParticlesForJets, genParticlesForJetsNoNu)
genJetTask = cms.Task(genJetInputTask, ak4GenJets, ak8GenJets, ak4GenJetsNoNu, ak8GenJetsNoNu)
genJetSequence = cms.Sequence(genJetTask)
```

The parameters of `genParticlesForJets` (`RecoJets/Configuration/python/GenJetParticles_cff.py`, lines 8-22):

- `src = genParticles`.
- `ignoreParticleIDs = (1000022, 1000012, 1000014, 1000016, 2000012, 2000014, 2000016, 1000039, 5100039, 4000012,
  4000014, 4000016, 9900012, 9900014, 9900016, 39)`.
- `partonicFinalState = False`, `excludeResonances = False`, `tausAsJets = False`.
- `excludeFromResonancePids = (12, 13, 14, 16)`, used only with `excludeResonances`.
- `genParticlesForJetsNoNu` adds `12, 14, 16` (line 25). `genParticlesForJetsNoMuNoNu` (`12, 13, 14, 16`, line 28) is
  defined, but no standard sequence runs it.

The C++ (`RecoJets/JetProducers/plugins/InputGenJetsParticleSelector.cc`):

- `ptMin(0.0)` is fixed in the constructor (line 56).
- Every `status() == 1` particle is selected (line 255), and the ignored ids are skipped (line 280).
- The rest is written as `edm::Ptr`s into `genParticles` (line 285).

### Our analysis code

None new for the input itself. The input by kind and by region is the final-state part of the ledger of
`common/genLedger.py` (explained in `chapter_01_ME.md`). The era check of the step uses python only, no `cmsRun`. It
runs one era per process, because a python session can hold the modifiers of one era only:

    for era in Run3_2024 Run3_2025 Phase2C17I13M9; do python3 - $era <<'EOF'
    import sys, hashlib, importlib, FWCore.ParameterSet.Config as cms
    era = sys.argv[1]; p = cms.Process('X', getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % era), era))
    p.load('Configuration.StandardSequences.Generator_cff'); p.load('PhysicsTools.PatAlgos.slimming.slimmedGenJets_cfi')
    txt = ''.join(getattr(p, m).dumpPython() for m in ('genParticlesForJets', 'genParticlesForJetsNoNu', 'ak4GenJets', 'ak8GenJets',
                  'ak4GenJetsNoNu', 'ak8GenJetsNoNu', 'slimmedGenJets', 'slimmedGenJetsAK8'))
    print(era, len(txt.splitlines()), 'lines', hashlib.md5(txt.encode()).hexdigest())
    EOF
    done

It covers the six modules of steps 1 and 2 and the two slimmers of the first yellow box of step 3.

## Step 2: the anti-kT algorithm and the 27 jets of our event

```mermaid
flowchart LR
  v["genParticlesForJets<br/>634 candidates"] --> ak4["ak4GenJets<br/>FastjetJetProducer, base VirtualJetProducer<br/>RecoJets/JetProducers"]
  ak4 --> fj["fastjet::ClusterSequence<br/>antikt_algorithm, R = 0.4, E_scheme<br/>FastJet 3.4.1"]
  fj --> cut{"jetPtMin = 3 GeV"}
  cut --> out["std::vector of reco::GenJet<br/>ak4GenJets, process GENJET<br/>27 jets, Ptrs to genParticles"]
  ak4 --> rho["rho, sigma, rhos, sigmas<br/>no area, no rho: empty"]
  v --> ak8["ak8GenJets<br/>the same with R = 0.8, step 4"]
```

### The commands

| argument | meaning |
|---|---|
| `--customise_commands "for m in ('ak4GenJets', 'ak8GenJets', 'ak4GenJetsNoNu', 'ak8GenJetsNoNu'): getattr(process, m).jetPtMin = 3"` | one python statement appended to the configuration (for the argument itself, see `chapter_01_ME.md`). It is a loop that sets `jetPtMin` of the four producers to `$JETPTMIN` of the script. The default is 3, the value of `GenJetParameters` anyway, so the loop only lets the threshold change without editing the sequence |

The producer and its parameters:

- `RecoJets/JetProducers/python/ak4GenJets_cfi.py` (lines 3-11): a `FastjetJetProducer` with `GenJetParameters`,
  `AnomalousCellParameters`, `jetAlgorithm = "AntiKt"` and `rParam = 0.4`. `AnomalousCellParameters` are limits on bad
  calorimeter cells, all `9999999`, so they cut nothing.
- `ak8GenJets_cfi.py`: `ak4GenJets.clone(rParam = 0.8)`. It also defines `ak8GenJetsSoftDrop` with `jetPtMin = 100.0`,
  which no standard sequence runs.
- `GenJetParameters_cfi.py`:
  - `src = genParticlesForJets`, `jetType = 'GenJet'`, `jetPtMin = 3.0` (line 7);
  - `inputEtMin = 0.0`, `inputEMin = 0.0` (lines 8-9);
  - `doAreaFastjet = False`, `doRhoFastjet = False` (lines 17-18);
  - `useDeterministicSeed = True`, `minSeed = 14327`: the seed of the ghosts of an area calculation, unused here.
- `RecoJets/JetProducers/plugins/VirtualJetProducer.cc`:
  - lines 189-190: `jetAlgorithm_ == "AntiKt"` gives `fastjet::JetDefinition(fastjet::antikt_algorithm, rParam_)`,
    with the default recombination `E_scheme`, four-momenta added (`fastjet/JetDefinition.hh`, lines 202 and 276);
  - lines 457-459: the input cuts `inputEtMin` and `inputEMin`;
  - line 290: `vertex_ = reco::Jet::Point(0, 0, 0)`. Lines 291-296 replace it by the primary vertex only for calo and
    PF jets, so a GenJet carries the origin as its vertex.

### Our analysis code

**GenJetAnalyzer** (`plugins/GenJetAnalyzer.cc`, configuration `common/genJetAnalyzer_cfg.py`) is new in this
chapter. For every event and every collection of `jets` it draws the eta-phi map of the jets over the status-1
particles:

- Every jet is a circle of radius R around its axis, drawn in eta. The axis is a star with the label `[index] pT`.
- The constituents of a jet are filled markers in the jet colour. The eight leading jets have a colour each
  (`jetColor`, line 496); the other jets are grey.
- The particles in no jet are grey open markers, and the particles beyond `etaMax` are crosses on the border.
- The hard-process b and bbar are followed to their last copy of the same flavour (status 71) and matched to the
  nearest jet within R (`reco::deltaR`, line 338). The b jet is drawn red, the bbar jet blue, and the quark directions
  as open stars.

The page title gives the collection, the process and the producer settings, read from the provenance of the file
(`producerOf`, lines 198-218): "ak4GenJets (process GENJET): anti-kT R = 0.4, jet pT > 3 GeV, input
genParticlesForJets". The header holds the numbers of the b and bbar jets, the pair (net pT, Delta phi, mass) and the
number of particles clustered. The right panel shows the run, lumi and event numbers and the sample label. The options
of `genJetAnalyzer_cfg.py`:

| option | default | meaning |
|---|---|---|
| `jets` | `ak4GenJets,ak4GenJetsNoNu,ak8GenJets` | the collections, one page each |
| `jetPdfFiles` | empty | one one-page PDF per collection, in the order of `jets` (this chapter). The generator stages are then only analysed and printed, not drawn (their pages are those of 01-06) |
| `pdfFile` | empty | without `jetPdfFiles`: all pages (the stages, then the jets) in one PDF |
| `maxStage` | 5 | GenPartAnalyzer runs first in the same job, on the stages 1 to `maxStage`. An always-true `HLTBool` filter between the two keeps the printout of the stages in front of the jets |
| `etaMax`, `labelPtMin` | 6.0, 5.0 | the eta range of the map; the jet pT above which the label is written (b and bbar jets always) |
| `printConstituents` | False | print the `genParticles` indices of every jet |
| `sampleLabel`, `eventsToProcess` | | as in `genPartAnalyzer_cfg.py` (`chapter_01_ME.md`) |

**The anti-kT by hand** (`antikt_07.py`, FWLite and numpy, written for this chapter). It transcribes the rules of the
grey box of step 2 literally, runs them on the input of one collection, and compares the result particle by particle
with the jets of the file. It prints the first merge of the event and the merges that build the two leading jets.
Run it from `test/` with `<R> <NoNu>` set to `0.4 0` (ak4GenJets), `0.4 1`, `0.8 0` or `0.8 1`:

    python3 - 07_GenJet/out/step2_GENJET_07_GenJet.root 0.4 0 <<'EOF'
    # anti-kT by hand: the rules of the grey box of step 2, on the input of one collection of the GENJET file
    import sys, math
    import numpy as np
    from DataFormats.FWLite import Events, Handle
    fname, R, nonu = sys.argv[1], float(sys.argv[2]), sys.argv[3] == '1'
    coll = {(0.4, False): 'ak4GenJets', (0.4, True): 'ak4GenJetsNoNu', (0.8, False): 'ak8GenJets', (0.8, True): 'ak8GenJetsNoNu'}[(R, nonu)]
    hG, hJ = Handle('std::vector<reco::GenParticle>'), Handle('std::vector<reco::GenJet>')
    ev = next(iter(Events(fname))); ev.getByLabel('genParticles', hG); gp = hG.product()
    idx = [i for i in range(gp.size()) if gp[i].status() == 1 and not (nonu and abs(gp[i].pdgId()) in (12, 14, 16))]
    P = np.array([[gp[i].px(), gp[i].py(), gp[i].pz(), gp[i].energy()] for i in idx])   # four-momenta (E-scheme)
    mem = [[i] for i in idx]
    def kin(p):                                    # pT^2, rapidity y (not eta), phi
        y = 0.5 * math.log((p[3] + p[2]) / (p[3] - p[2])) if p[3] > abs(p[2]) else math.copysign(1e5, p[2])
        return p[0]**2 + p[1]**2, y, math.atan2(p[1], p[0])
    n = len(idx); BIG = 1e300; on = np.ones(n, bool)
    pt2, y, ph = (np.array(v) for v in zip(*[kin(p) for p in P]))
    def drow(i):                                   # d_ij of object i to all others
        dphi = np.abs(ph - ph[i]); dphi = np.minimum(dphi, 2 * math.pi - dphi)
        d = np.minimum(1 / pt2, 1 / pt2[i]) * ((y - y[i])**2 + dphi**2) / R**2
        d[~on] = BIG; d[i] = BIG
        return d
    D = np.array([drow(i) for i in range(n)])
    merges, done = [], []                          # (step, d, members a, members b, pT a, pT b); (step, d_iB, P, members)
    for step in range(1, 2 * n):
        if not on.any(): break
        i, j = divmod(int(np.argmin(D)), n); diB = np.where(on, 1 / pt2, BIG); b = int(np.argmin(diB))
        if diB[b] <= D[i, j]:                      # the smallest number is a beam distance: b is complete
            done.append((step, diB[b], P[b].copy(), mem[b])); on[b] = False; D[b, :] = BIG; D[:, b] = BIG
        else:                                      # the smallest number is a pair distance: merge j into i
            merges.append((step, D[i, j], mem[i][:], mem[j][:], math.sqrt(pt2[i]), math.sqrt(pt2[j])))
            P[i] += P[j]; mem[i] += mem[j]; on[j] = False; D[j, :] = BIG; D[:, j] = BIG
            pt2[i], y[i], ph[i] = kin(P[i]); D[i] = drow(i); D[:, i] = D[i]
    jets = sorted([(math.hypot(p[0], p[1]), m, s) for s, d, p, m in done if math.hypot(p[0], p[1]) > 3.0], key=lambda t: -t[0])
    ev.getByLabel(coll, hJ); fj = hJ.product()
    same = sum(sorted(j.daughterPtr(c).key() for c in range(j.numberOfDaughters())) == sorted(m) for (pt, m, s), j in zip(jets, fj))
    print('%s: by hand %d steps, %d merges, %d complete objects, %d with pT > 3 GeV (%d constituents); FastJet %d jets (%d)'
          % (coll, len(merges) + len(done), len(merges), len(done), len(jets), sum(len(m) for _, m, _ in jets), fj.size(),
             sum(j.numberOfDaughters() for j in fj)))
    print('  same constituents: %d of %d jets; max |pT difference| %.1e GeV' % (same, fj.size(), max(abs(pt - j.pt()) for (pt, m, s), j in zip(jets, fj))))
    s, d, a, b_, pa, pb = merges[0]
    print('  first merge: %s pT %.3f + %s pT %.3f, d = %.4e GeV^-2 (d_iB = %.4e)' % (a, pa, b_, pb, d, 1 / pa**2))
    for k, (pt, m, s) in enumerate(jets[:2]):
        ms = [r for r in merges if set(r[2]) <= set(m)]
        print('  jet %d: pT %.3f, %d constituents, %d merges, complete at step %d' % (k, pt, len(m), len(ms), s))
        for r in ms[:5] + ms[-2:]:
            print('    step %3d  d = %.4e  %s (pT %.3f) + %s (pT %.3f)' % (r[0], r[1], r[2] if len(r[2]) < 3 else '%d particles' % len(r[2]), r[4],
                  r[3] if len(r[3]) < 3 else '%d particles' % len(r[3]), r[5]))
    EOF

It takes a few seconds per collection: the full 634 x 634 distance matrix is updated after every step. FastJet uses
faster strategies with the same result.

## Step 3: the b and bbar jets, and the neutrino

```mermaid
flowchart LR
  h["hard-process b, bbar<br/>genParticles of status 23"] --> last["last copy of the same flavour<br/>status 71: [824] b, [964] bbar"]
  last --> m{"GenJetAnalyzer<br/>nearest jet within R<br/>reco::deltaR"}
  j4["ak4GenJets, process GENJET"] --> m
  j4n["ak4GenJetsNoNu, process GENJET<br/>FastjetJetProducer on genParticlesForJetsNoNu"] --> m
  m --> bj["b jet: [0] 117.79 GeV, NoNu [1] 79.82 GeV<br/>bbar jet: [1], NoNu [0], 115.94 GeV"]
  bj --> fw["extras_07.py (FWLite)<br/>origin of the constituents, content by kind"]
```

### The commands

None new. `ak4GenJetsNoNu` is made by the same command, and the variable `JETS` of the script chooses which
collections the analyzer draws.

### Our analysis code

`extras_07.py` (FWLite, written for this chapter) extends the extras script of the V1 companion and reproduces its
numbers. It prints:

- for the two leading jets of each collection, the origin of every constituent: whether it is a decay product of the
  `B^-` [829] or the `B*+` [968], and which colour string (status 71-79 partons, first and last index) it comes from;
- the energies by kind that every `reco::GenJet` stores, in both sets;
- the distances of the edge pion [1359] and of the slow pion [1456] (step 2);
- the particles in no `ak4GenJets` jet and the jets by region (step 4);
- the particles of the merges of step 2, the quark chains and the B decays (B2), and the kaons of the bbar jet.

Run it from `test/`:

    python3 - 07_GenJet/out/step2_GENJET_07_GenJet.root <<'EOF'
    # the numbers of steps 2-4 that the analyzer log and the ledger do not print (FWLite on the GENJET file)
    import sys, math, collections
    from DataFormats.FWLite import Events, Handle
    hG, hJ = Handle('std::vector<reco::GenParticle>'), Handle('std::vector<reco::GenJet>')
    ev = next(iter(Events(sys.argv[1]))); ev.getByLabel('genParticles', hG); gp = hG.product()
    def jets(c): ev.getByLabel(c, hJ); return list(hJ.product())
    def dr(a, b, rap):                                   # Delta R in rapidity (FastJet) or pseudorapidity (reco::deltaR)
        u, v = (a.rapidity(), b.rapidity()) if rap else (a.eta(), b.eta())
        return math.hypot(u - v, math.remainder(a.phi() - b.phi(), 2 * math.pi))
    def strings_of(i):                                   # the status 71-79 partons (colour string) a stable particle comes from
        seen, stack, strs = set(), [i], set()
        while stack:
            j = stack.pop()
            if j in seen: continue
            seen.add(j); p = gp[j]
            if 71 <= p.status() <= 79: strs.add(j); continue
            if p.status() in (1, 2) or 81 <= p.status() <= 89: stack += [p.motherRef(m).key() for m in range(p.numberOfMothers())]
        return tuple(sorted(strs))
    def from_hadron(i, h):                               # does stable particle i descend from genParticles[h]?
        seen, stack = set(), [i]
        while stack:
            j = stack.pop()
            if j == h: return True
            if j in seen: continue
            seen.add(j); p = gp[j]
            if p.status() in (1, 2): stack += [p.motherRef(m).key() for m in range(p.numberOfMothers())]
        return False
    for c in ('ak4GenJets', 'ak4GenJetsNoNu', 'ak8GenJets', 'ak8GenJetsNoNu'):   # origin and content of the two b jets
        for jn, j in enumerate(jets(c)[:2]):
            byB, byS = collections.defaultdict(lambda: [0, 0.]), collections.defaultdict(lambda: [0, 0.])
            for k in (j.daughterPtr(i).key() for i in range(j.numberOfDaughters())):
                key = 'B decay' if any(from_hadron(k, h) for h in (829, 968)) else 'other'
                byB[key][0] += 1; byB[key][1] += gp[k].pt(); byS[strings_of(k)][0] += 1; byS[strings_of(k)][1] += gp[k].pt()
            print('%s [%d] pt %.3f eta %.3f y %.3f n %d' % (c, jn, j.pt(), j.eta(), j.rapidity(), j.numberOfDaughters()),
                  {k: (n, round(pt, 2)) for k, (n, pt) in byB.items()}, 'by string:', sorted(((n, round(pt, 2), (s[0], s[-1]) if s else ()) for s, (n, pt) in byS.items()), reverse=True))
            print('   E %.1f: charged had %.1f (%d) neutral had %.1f (%d) electrons %.1f (%d) photons %.1f (%d) muons %.1f (%d) | legacy em %.1f had %.1f invisible %.1f auxiliary %.1f'
                  % (j.energy(), j.chargedHadronEnergy(), j.chargedHadronMultiplicity(), j.neutralHadronEnergy(), j.neutralHadronMultiplicity(),
                     j.chargedEmEnergy(), j.chargedEmMultiplicity(), j.neutralEmEnergy(), j.neutralEmMultiplicity(), j.muonEnergy(), j.muonMultiplicity(),
                     j.emEnergy(), j.hadEnergy(), j.invisibleEnergy(), j.auxiliaryEnergy()))
    b, bn, j4 = jets('ak4GenJets')[0], jets('ak4GenJetsNoNu')[1], jets('ak4GenJets')[4]
    for name, jet in (('b jet', b), ('NoNu b jet', bn), ('jet [4]', j4)):          # the edge pion [1359]
        axis = sum((gp[k].p4() for k in (jet.daughterPtr(i).key() for i in range(jet.numberOfDaughters())) if k != 1359), type(b.p4())())
        d = math.hypot(0.5 * math.log((axis.E() + axis.Pz()) / (axis.E() - axis.Pz())) - gp[1359].rapidity(), math.remainder(axis.Phi() - gp[1359].phi(), 2 * math.pi))
        print('[1359] pi- pt %.3f to the %s without it (pT %.3f): dR_y %.4f, d_ij %.4e, d_iB %.4e' % (gp[1359].pt(), name, axis.Pt(), d, min(1 / axis.Pt()**2, 1 / gp[1359].pt()**2) * d * d / 0.16, 1 / axis.Pt()**2))
    p = gp[1456]
    print('[1456] pdg %d pt %.4f E %.3f y %.3f eta %.3f: dR to the b jet %.3f in y, %.3f in eta' % (p.pdgId(), p.pt(), p.energy(), p.rapidity(), p.eta(), dr(p, b, 1), dr(p, b, 0)))
    print('nu [1434] to the b jet %.4f, to the NoNu b jet %.4f; the two axes %.4f (in y)' % (dr(gp[1434], b, 1), dr(gp[1434], bn, 1), dr(b, bn, 1)))
    keys = {j.daughterPtr(i).key() for j in jets('ak4GenJets') for i in range(j.numberOfDaughters())}
    un = [gp[i] for i in range(gp.size()) if gp[i].status() == 1 and i not in keys]
    print('unclustered ak4: n=%d sumPt=%.1f sumE=%.1f maxPt=%.2f' % (len(un), sum(q.pt() for q in un), sum(q.energy() for q in un), max(q.pt() for q in un)),
          dict(collections.Counter('<0.5' if q.pt() < 0.5 else '0.5-1' if q.pt() < 1 else '1-2' if q.pt() < 2 else '>2' for q in un)),
          'beyond |eta| 6: %d of %d' % (sum(abs(q.eta()) > 6 for q in un), sum(abs(gp[i].eta()) > 6 for i in range(gp.size()) if gp[i].status() == 1)))
    for c, edges in (('ak4GenJets', (0, 2.5, 3.0, 4.0, 5.2, 99)), ('ak8GenJets', (0, 2.5, 3.0, 5.2, 99))):
        js = jets(c)
        print(c, 'by |eta|:', ', '.join('%.1f-%.1f: %d jets %.1f GeV' % (lo, hi, sum(lo <= abs(j.eta()) < hi for j in js), sum(j.pt() for j in js if lo <= abs(j.eta()) < hi))
                                    for lo, hi in zip(edges, edges[1:])))
    js = jets('ak8GenJetsNoNu'); print('ak8GenJetsNoNu: n=%d sumPt=%.1f constituents=%d' % (len(js), sum(j.pt() for j in js), sum(j.numberOfDaughters() for j in js)))
    for jn, j in enumerate(jets('ak4GenJets')):                                   # clustered particles beyond |eta| = 6
        for k in (j.daughterPtr(i).key() for i in range(j.numberOfDaughters())):
            if abs(gp[k].eta()) > 6: print('[%d] pdg %d pt %.3f eta %.2f y %.2f in ak4 jet [%d] (eta %.2f, y %.2f)' % (k, gp[k].pdgId(), gp[k].pt(), gp[k].eta(), gp[k].rapidity(), jn, j.eta(), j.rapidity()))
    for i in (1753, 1818, 1434, 1437, 1813, 1828, 1838, 1827, 1359):                  # the particles of the merges quoted in step 2
        p = gp[i]; print('[%d] pdg %d pt %.3f y %.5f phi %.5f' % (i, p.pdgId(), p.pt(), p.rapidity(), p.phi()))
    a, c = gp[1753], gp[1818]; print('first merge: dy %.5f dphi %.5f dR %.5f' % (abs(a.rapidity() - c.rapidity()), abs(math.remainder(a.phi() - c.phi(), 2 * math.pi)), dr(a, c, 1)))
    for q in (5, 4):                                                                 # B2: the quark chains, the B hadrons and their decays
        i, out = q, []
        while True:
            p = gp[i]; out.append('[%d] %d %.2f' % (i, p.status(), p.pt()))
            nxt = [p.daughterRef(k).key() for k in range(p.numberOfDaughters()) if p.daughter(k).pdgId() == p.pdgId()]
            if not nxt: break
            i = nxt[0]
        print('chain:', ' -> '.join(out))
    for b in (829, 968):
        p = gp[b]; print('[%d] pdg %d pt %.2f E %.1f ->' % (b, p.pdgId(), p.pt(), p.energy()), ', '.join('[%d] pdg %d pt %.2f E %.1f' % (p.daughterRef(k).key(),
              p.daughter(k).pdgId(), p.daughter(k).pt(), p.daughter(k).energy()) for k in range(p.numberOfDaughters())))
    print('b string partons:', ', '.join('[%d] pdg %d status %d' % (i, gp[i].pdgId(), gp[i].status()) for i in range(824, 829)))
    j = jets('ak4GenJets')[1]; print('bbar jet kaons:', ', '.join('[%d] pdg %d pt %.2f E %.2f' % (k, gp[k].pdgId(), gp[k].pt(), gp[k].energy())
                                       for k in (j.daughterPtr(c).key() for c in range(j.numberOfDaughters())) if abs(gp[k].pdgId()) in (310, 130, 321)))
    EOF

## Step 4: a larger radius, and what the jets leave out

```mermaid
flowchart LR
  v["genParticlesForJets<br/>634"] --> ak8["ak8GenJets<br/>FastjetJetProducer, R = 0.8"]
  vn["genParticlesForJetsNoNu<br/>633"] --> ak8n["ak8GenJetsNoNu<br/>FastjetJetProducer, R = 0.8"]
  ak8 --> o8["28 jets, 488 particles<br/>b jet 141.10 GeV"]
  ak8n --> o8n["28 jets, 487 particles<br/>b jet 103.32 GeV"]
  ak4["ak4GenJets"] --> un["395 particles in no jet<br/>extras_07.py"]
  ak4 --> led["genLedger.py --jets<br/>ledger_07_GenJet.txt"]
  o8 --> led
```

### The commands

None new. To draw the NoNu AK8 jets as well, run `JETS=ak4GenJets,ak4GenJetsNoNu,ak8GenJets,ak8GenJetsNoNu REGEN=0
./07_GenJet/run_07_GenJet.sh`. It adds one page, `genJetAnalyzer_07_GenJet_AK8NoNu.pdf`, which the chapter does not
use.

### Our analysis code

`common/genLedger.py` (explained in `chapter_01_ME.md`) has a new option, `--jets <collections>` (lines 217-227). For
every collection it adds the number of jets, the sum of their pT (each pT the magnitude of a vector sum), their energy,
the number of constituents, and the four leading jets. `extras_07.py` (step 3) prints the particles in no jet and the
jets by region.

## The output file

`edmDumpEventContent file:07_GenJet/out/step2_GENJET_07_GenJet.root` (272705 bytes; the input
`06_Decay/out/step1_GEN_06_Decay.root` has 266802):

    Type                                  Module                      Label      Process
    ----------------------------------------------------------------------------------------
    GenEventInfoProduct                   "generator"                 ""         "GEN"
    ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>    "genParticles"              "xyz0"     "GEN"
    edm::HepMCProduct                     "LHCTransport"              ""         "GEN"
    edm::HepMCProduct                     "generatorSmeared"          ""         "GEN"
    edm::RandomEngineStates               "randomEngineStateProducer"   ""         "GEN"
    edm::TriggerResults                   "TriggerResults"            ""         "GEN"
    float                                 "genParticles"              "t0"       "GEN"
    vector<int>                           "genParticles"              ""         "GEN"
    vector<reco::GenMET>                  "genMetCalo"                ""         "GEN"
    vector<reco::GenMET>                  "genMetTrue"                ""         "GEN"
    vector<reco::GenParticle>             "genParticles"              ""         "GEN"
    double                                "ak4GenJets"                "rho"      "GENJET"
    double                                "ak4GenJetsNoNu"            "rho"      "GENJET"
    double                                "ak8GenJets"                "rho"      "GENJET"
    double                                "ak8GenJetsNoNu"            "rho"      "GENJET"
    double                                "ak4GenJets"                "sigma"    "GENJET"
    double                                "ak4GenJetsNoNu"            "sigma"    "GENJET"
    double                                "ak8GenJets"                "sigma"    "GENJET"
    double                                "ak8GenJetsNoNu"            "sigma"    "GENJET"
    edm::TriggerResults                   "TriggerResults"            ""         "GENJET"
    vector<double>                        "ak4GenJets"                "rhos"     "GENJET"
    vector<double>                        "ak4GenJetsNoNu"            "rhos"     "GENJET"
    vector<double>                        "ak8GenJets"                "rhos"     "GENJET"
    vector<double>                        "ak8GenJetsNoNu"            "rhos"     "GENJET"
    vector<double>                        "ak4GenJets"                "sigmas"   "GENJET"
    vector<double>                        "ak4GenJetsNoNu"            "sigmas"   "GENJET"
    vector<double>                        "ak8GenJets"                "sigmas"   "GENJET"
    vector<double>                        "ak8GenJetsNoNu"            "sigmas"   "GENJET"
    vector<reco::GenJet>                  "ak4GenJets"                ""         "GENJET"
    vector<reco::GenJet>                  "ak4GenJetsNoNu"            ""         "GENJET"
    vector<reco::GenJet>                  "ak8GenJets"                ""         "GENJET"
    vector<reco::GenJet>                  "ak8GenJetsNoNu"            ""         "GENJET"

What is new and what is gone, against the input:

- **New:** the 21 products of process `GENJET`, the last 21 lines.
- **Gone:** the jets of process `GEN`, made by `genJetMET` of `pgen` in chapter 06, which the two `--outputCommands`
  drop. These are the same 4 `vector<reco::GenJet>` and their 16 `rho`, `sigma`, `rhos`, `sigmas` products
  (`edmDumpEventContent` of the input: 20 lines with `GenJets`).
- **Copied unchanged:** the other 11 products of `GEN`.

The sizes of the new products for our one event (`edmEventSize -v file:07_GenJet/out/step2_GENJET_07_GenJet.root`, in
bytes, uncompressed / compressed):

| product | uncompressed | compressed |
|---|---|---|
| `ak8GenJetsNoNu` | 13779 | 4760 |
| `ak8GenJets` | 13737 | 4702 |
| `ak4GenJetsNoNu` | 10128 | 4146 |
| `ak4GenJets` | 10086 | 4102 |
| `TriggerResults` of `GENJET` | 2468 | 2468 |
| each `rho`, `sigma`, `rhos`, `sigmas` | 2173 to 2335 | 2173 to 2335 |

The `rho`, `sigma`, `rhos` and `sigmas` products hold nothing (`doRhoFastjet = False`); their size is the fixed cost of
a branch. A `reco::GenJet` keeps its constituents as `edm::Ptr`s into `genParticles`, not as copies. The selections
`genParticlesForJets(NoNu)` are not kept (the event content drops them), so every constituent is traced back through
its `genParticles` index.

## The numbers

Every number quoted in `chapter_07_GenJet.tex`, with the file it comes from, in the order of the chapter.
`extras_07.py` and `antikt_07.py` were run on 2026-12-13.

### B1 and B2: the generator stages (`07_GenJet/out/genJetAnalyzer_07_GenJet.log`, GenPartAnalyzer; the same as chapter 06)

The log, without its "by scattering" lines:

    == GenPartAnalyzer run:lumi:event 1:1:1 nGenParticles=1846 nStatus1=634 hard b idx=5 hard bbar idx=4
      stage 1 (hardProcess): nParticles=2 | b quark (status 23): pt=113.221 eta=-1.43851 phi=-2.15105 idx=[5] | #bar{b} quark (status 23): pt=113.221 eta=-3.75298 phi=0.990547 idx=[4] | net b+bbar: |sum pT|=9.89808e-06 (px=-8.27802e-06 py=5.42645e-06) scalar sum pT=226.442
      stage 2 (partonShower): nParticles=14 | b quark (status 52): pt=91.5874 eta=-1.57249 phi=-2.08354 idx=[182] | #bar{b} quark (status 52): pt=118.574 eta=-3.72888 phi=1.01942 idx=[207] | net b+bbar: |sum pT|=27.2853 (px=17.1858 py=21.1929) scalar sum pT=210.162
      stage 3 (mpiBeamRemnants): nParticles=169 | b quark (status 62): pt=91.7437 eta=-1.56979 phi=-2.08372 idx=[515] | #bar{b} quark (status 62): pt=116.356 eta=-3.74787 phi=1.01139 idx=[514] | net b+bbar: |sum pT|=25.0768 (px=16.727 py=18.6829) scalar sum pT=208.1
      stage 4: b quark [824] pt=91.7437 -> primary hadron [829] pdg=-521 pt=94.2789 dR=0.00887172
      stage 4: bbar quark [964] pt=116.356 -> primary hadron [968] pdg=523 pt=114.174 dR=0.00134803
      stage 4 (hadronisation): nParticles=320 | b hadron B^{-}: pt=94.2789 eta=-1.56724 phi=-2.09222 idx=[829] | #bar{b} hadron B^{*+}: pt=114.174 eta=-3.74697 phi=1.01039 idx=[968] | net b+bbar: |sum pT|=20.302 (px=13.7251 py=14.9597) scalar sum pT=208.453
      stage 5 (hadronDecays): nParticles=634 | b hadron B^{-} decay products (n=9): pt=94.2789 eta=-1.56724 phi=-2.09222 idx=[1434,1435,1812,1813,1827,1828,1838,1839,...] | #bar{b} hadron B^{*+} decay products (n=16): pt=114.174 eta=-3.74697 phi=1.01039 idx=[1504,1753,1818,1819,1820,1821,1831,1832,...] | net b+bbar: |sum pT|=20.302 (px=13.7251 py=14.9597) scalar sum pT=208.453

`extras_07.py`, the quark chains (index, status, pT) and the two B decays:

    chain: [5] 23 113.22 -> [9] 44 112.58 -> [14] 44 122.83 -> [49] 52 105.99 -> [182] 52 91.59 -> [515] 62 91.74 -> [824] 71 91.74
    chain: [4] 23 113.22 -> [8] 44 119.74 -> [13] 44 118.60 -> [207] 52 118.57 -> [514] 62 116.36 -> [964] 71 116.36
    [829] pdg -521 pt 94.28 E 235.9 -> [1434] pdg -12 pt 37.46 E 95.5, [1435] pdg 11 pt 4.95 E 10.9, [1436] pdg 10421 pt 51.91 E 129.4
    [968] pdg 523 pt 114.17 E 2421.4 -> [1503] pdg 521 pt 112.62 E 2388.2, [1504] pdg 22 pt 1.56 E 33.2

Where the B2 numbers come from:

- The status-71 values of B2 (91.74, eta -1.57, phi -2.08; 116.36, eta -3.75, phi 1.01) are those of the
  GenJetAnalyzer header line (step 2 below).
- pdg 10421 is the D0*(2300)0, written `D_0^{*0}` in the .tex.
- 1846, 634, 13600.0 and 528.9 come from the ledger (step 1).
- The net pT of 25.1 (status 62) and 20.3 (B hadrons) against 0 come from stages 3, 4 and 1.
- The B2 statement on the eras is the era check of step 1.
- B1: 28 % above the quark is 117.79 / 91.74 = 1.284; 13 % below is 79.82 / 91.74 = 0.870 (step 3).

### Step 1: the final state offered to the clustering (`07_GenJet/out/ledger_07_GenJet.txt`)

    == genLedger step2_GENJET_07_GenJet.root event 1:1:1: 1846 particles in genParticles
    record by status group:
      hard process (21-29)            4
      MPI (31-39)                   124
      ISR (41-49)                   190
      FSR (51-59)                   192
      beam remnants (61-69)         233
      strings (71-79)               165
      decayed (status 2)            302
      final state (status 1)        634
    hard process: incoming pdg -2 (E=14.8 GeV, x=0.0022) + pdg 2 (E=2652.9 GeV, x=0.3901) -> sqrt(s_hat) = 396.1 GeV
      outgoing pdg -5: pT=113.2 eta=-3.75 phi=0.99 E=2415.7 GeV
      outgoing pdg 5: pT=113.2 eta=-1.44 phi=-2.15 E=252.1 GeV
    final state (status 1): n=634 sumE=13600.0 GeV sumPt=528.9 GeV
      by kind                 n    E[GeV]  pT[GeV]
      charged hadron        303    7167.7    259.1
      neutral hadron         56    3449.9     84.7
      photon                273    2875.9    142.7
      electron                1      10.9      5.0
      neutrino                1      95.5     37.5
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5             316     733.8    278.7     95.5
      2.5-3.0                55     193.1     24.6      0.0
      3.0-5.2               189    5019.6    197.4      0.0
      5.2-5.5                16     836.4      7.8      0.0
      >5.5                   58    6817.1     20.3      0.0
      visible (|eta|<5.2, no neutrinos): n=559 E=5851.0 GeV pT=463.4 GeV; neutrinos: n=1 E=95.5 GeV pT=37.5 GeV

The row |eta| > 5.2 of tables 7.1 and 7.5 is 16 + 58 = 74 particles, 836.4 + 6817.1 = 7653.5 GeV and
7.8 + 20.3 = 28.1 GeV. The K0S in the b jets (pdg 310): 3 in the b jet (`neutral had 25.9 (3)`, and the ledger cone of
step 2 has `310 8.0`, `310 0.9`), and 2 in the bbar jet (`bbar jet kaons` line of step 3). The 10 mm of Pythia8 are
explained in `chapter_06_Decay.md`. The era check of step 1:

    Run3_2024 160 lines 10b1bc3a3eab888ce9e070b6816fe999
    Run3_2025 160 lines 10b1bc3a3eab888ce9e070b6816fe999
    Phase2C17I13M9 160 lines 10b1bc3a3eab888ce9e070b6816fe999

`Phase2C17I13M9` is the era of the Phase-2 workflow `Run4D110`
(`Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`, line 3175). The date 2007 is line 5 of
`GenJetParticles_cff.py`: `# ShR 27 Mar 07: ...`.

### Step 2: the anti-kT by hand (`antikt_07.py`)

    ak4GenJets: by hand 634 steps, 446 merges, 188 complete objects, 27 with pT > 3 GeV (239 constituents); FastJet 27 jets (239)
      same constituents: 27 of 27 jets; max |pT difference| 6.1e-07 GeV
      first merge: [1753] pT 30.614 + [1818] pT 5.762, d = 4.7486e-07 GeV^-2 (d_iB = 1.0670e-03)
      jet 0: pT 117.788, 24 constituents, 23 merges, complete at step 41
        step   2  d = 1.2039e-06  [1434] (pT 37.457) + [1437] (pT 1.387)
        step  13  d = 3.1482e-06  [1434, 1437] (pT 38.844) + [1813] (pT 17.728)
        step  14  d = 2.9601e-06  3 particles (pT 56.570) + [1828] (pT 13.313)
        step  15  d = 2.2985e-06  4 particles (pT 69.882) + [1838] (pT 7.958)
        step  16  d = 2.6119e-06  5 particles (pT 77.837) + [1827] (pT 10.995)
        step  39  d = 6.8988e-05  22 particles (pT 116.815) + [1451] (pT 0.478)
        step  40  d = 7.2005e-05  23 particles (pT 117.268) + [1359] (pT 0.521)
      jet 1: pT 115.944, 18 constituents, 17 merges, complete at step 42
        step   1  d = 4.7486e-07  [1753] (pT 30.614) + [1818] (pT 5.762)
        step   3  d = 1.4574e-06  [1753, 1818] (pT 36.376) + [1841] (pT 12.873)
        step   4  d = 1.3453e-06  [1504] (pT 1.556) + 3 particles (pT 49.249)
        step   5  d = 2.2321e-06  4 particles (pT 50.805) + [1842] (pT 8.237)
        step   6  d = 2.1957e-06  5 particles (pT 59.041) + [1821] (pT 15.655)
        step  27  d = 1.8840e-05  16 particles (pT 114.016) + [1837] (pT 0.308)
        step  28  d = 1.9323e-05  [1282] (pT 1.643) + 17 particles (pT 114.323)
    ak4GenJetsNoNu: by hand 633 steps, 445 merges, 188 complete objects, 27 with pT > 3 GeV (238 constituents); FastJet 27 jets (238)
      same constituents: 27 of 27 jets; max |pT difference| 2.8e-06 GeV
    ak8GenJets: by hand 634 steps, 568 merges, 66 complete objects, 28 with pT > 3 GeV (488 constituents); FastJet 28 jets (488)
      same constituents: 28 of 28 jets; max |pT difference| 3.2e-06 GeV
      jet 0: pT 141.096, 55 constituents, 54 merges, complete at step 81
    ak8GenJetsNoNu: by hand 633 steps, 567 merges, 66 complete objects, 28 with pT > 3 GeV (487 constituents); FastJet 28 jets (487)
      same constituents: 28 of 28 jets; max |pT difference| 2.9e-06 GeV

`extras_07.py`, the particles of the merges quoted in the .tex and the first merge:

    [1753] pdg 211 pt 30.614 y -3.73712 phi 1.01459
    [1818] pdg 22 pt 5.762 y -3.74472 phi 1.01092
    [1434] pdg -12 pt 37.457 y -1.58828 phi -2.09791
    [1437] pdg 22 pt 1.387 y -1.60472 phi -2.09780
    [1813] pdg 22 pt 17.728 y -1.56570 phi -2.08296
    [1828] pdg 211 pt 13.313 y -1.54463 phi -2.08106
    [1838] pdg 310 pt 7.958 y -1.60387 phi -2.06030
    [1827] pdg -211 pt 10.995 y -1.53253 phi -2.06533
    [1359] pdg -211 pt 0.521 y -1.97360 phi -2.12838
    first merge: dy 0.00760 dphi 0.00367 dR 0.00844
    [1359] pi- pt 0.521 to the b jet without it (pT 117.268): dR_y 0.3980, d_ij 7.2005e-05, d_iB 7.2718e-05
    [1456] pdg 211 pt 0.0555 E 0.400 y -1.635 eta -2.598: dR to the b jet 0.324 in y, 1.059 in eta

Derived in the chapter:

- 634 steps = 446 merges + 188 complete objects. 188 - 27 = 161 objects stay below 3 GeV; they hold the
  634 - 239 = 395 particles in no jet.
- The first merge: d = (1/30.614^2) x 0.00844^2 / 0.16 = 4.75e-7 GeV^-2 and d_iB = 1/30.614^2 = 1.07e-3 GeV^-2.
- "all four from the B- decay": [1813], [1827], [1828] and [1838] are in the stage-5 list of the B- products above.
- The b jet has y = -1.580 and eta = -1.589 (first line of `extras_07.py` in step 3).
- `antikt_07.py` is 47 lines, the "fifty-line" transcription of the .tex.

### Step 2: the jets (`07_GenJet/out/genJetAnalyzer_07_GenJet.log`, GenJetAnalyzer, ak4GenJets)

    == GenJetAnalyzer run:lumi:event 1:1:1 nGenParticles=1846 nStatus1=634 | hard b: [5] pt=113.221 -> last copy [824] status=71 pt=91.7437 eta=-1.56979 phi=-2.08372 | hard bbar: [4] pt=113.221 -> last copy [964] status=71 pt=116.356 eta=-3.74787 phi=1.01139
      ak4GenJets (process GENJET, AntiKt R=0.4, jetPtMin=3 GeV, src=genParticlesForJets): nJets=27 nClustered=239/634 status 1 particles
        b quark -> jet [0] pt=117.788 eta=-1.58908 phi=-2.08403 nConst=24 dR=0.0192893 pt(jet)/pt(quark)=1.28389
        bbar quark -> jet [1] pt=115.944 eta=-3.74635 phi=1.00816 nConst=18 dR=0.00357334 pt(jet)/pt(quark)=0.996452
        net b jet + bbar jet: |sum pT|=6.06053 (px=4.01277 py=-4.54178) scalar sum pT=233.732 dphi=3.09219
        [0] pt=117.788 eta=-1.58908 phi=-2.08403 mass=16.7186 nConst=24
        [1] pt=115.944 eta=-3.74635 phi=1.00816 mass=7.32812 nConst=18
        [2] pt=13.759 eta=1.14207 phi=2.42033 mass=5.67954 nConst=11
        [3] pt=13.3261 eta=1.73863 phi=1.84424 mass=6.28552 nConst=12
        [4] pt=11.8909 eta=-2.12338 phi=-1.88194 mass=5.89159 nConst=11
        [5] pt=11.3556 eta=3.34487 phi=1.87412 mass=4.26183 nConst=10
        [6] pt=7.12342 eta=1.59135 phi=-0.786465 mass=1.5503 nConst=9
        [7] pt=6.3664 eta=-1.90769 phi=-1.24854 mass=2.25057 nConst=7
        [8] pt=6.1768 eta=-1.2832 phi=-0.71992 mass=2.3137 nConst=7
        [9] pt=5.67523 eta=-1.28875 phi=-1.96849 mass=3.56475 nConst=7
        [10] pt=5.61936 eta=-2.9572 phi=-1.0124 mass=1.50845 nConst=6
        [11] pt=5.2635 eta=2.33567 phi=2.94089 mass=3.82824 nConst=6
        [12] pt=5.21862 eta=2.66462 phi=-0.375172 mass=5.12055 nConst=12
        [13] pt=5.08595 eta=-4.70241 phi=0.201231 mass=2.02783 nConst=6
        [14] pt=5.06796 eta=1.26096 phi=-2.11261 mass=3.3597 nConst=11
        [15] pt=4.71421 eta=-3.4524 phi=0.497507 mass=1.47168 nConst=6
        [16] pt=4.62365 eta=4.41241 phi=1.53566 mass=0.81341 nConst=4
        [17] pt=4.59176 eta=-3.73795 phi=0.129922 mass=0.931667 nConst=9
        [18] pt=4.25842 eta=-0.984076 phi=2.58407 mass=1.93563 nConst=8
        [19] pt=3.99184 eta=-2.666 phi=1.92182 mass=2.51934 nConst=9
        [20] pt=3.83145 eta=-0.307395 phi=-0.138889 mass=1.23644 nConst=6
        [21] pt=3.69653 eta=-2.57501 phi=-2.92775 mass=1.79825 nConst=7
        [22] pt=3.67175 eta=-1.97064 phi=-0.730276 mass=2.02292 nConst=7
        [23] pt=3.60893 eta=-2.17915 phi=1.50712 mass=1.81199 nConst=7
        [24] pt=3.53882 eta=-0.840291 phi=-2.66439 mass=0.901041 nConst=7
        [25] pt=3.41077 eta=-1.35548 phi=-2.96583 mass=0.599044 nConst=5
        [26] pt=3.18283 eta=1.55384 phi=1.11998 mass=2.02762 nConst=7

Other sources for the numbers of step 2:

- The sums of the jet pT and energy come from the ledger:
  `jets ak4GenJets: n=27 sumPt=382.8 GeV sumE=3985.2 GeV constituents=239`.
- The page header of `genJetAnalyzer_07_GenJet_AK4.pdf` (`pdftotext`) reads "27 jets; 239 of 634 status 1 particles
  clustered; ... 38 beyond |eta| = 6 on the border (x)", "Delta phi = 3.09, m = 386.8 GeV", and
  "status 1, not in a jet (395)".
- x1 = 0.0022 and x2 = 0.39 are on the hard-process line of the ledger (`x=0.0022`, `x=0.3901`; chapter 01).

The first yellow box of step 2 uses the cone of the ledger. `genLedger.py --cone` has the default 0.4 and works in eta
(`delta_r` of `common/genLedger.py`, lines 74-78, uses `eta()`); it takes the status-1 particles without neutrinos
around the status-71 b:

    b    axis [824] status 71 pT=91.7 eta=-1.57 phi=-2.08: n=21 E=200.6 GeV vector pT=79.1 GeV scalar pT=79.5 GeV
         members (pdg pT dR): 22 17.7 0.00, 211 13.3 0.03, -211 11.0 0.04, 310 8.0 0.04, 22 5.8 0.09, 11 5.0 0.19, 22 3.5 0.14, 22 3.0 0.16, 22 2.4 0.26, 211 2.1 0.29, 22 2.0 0.35, 22 1.5 0.11, 22 1.4 0.04, 310 0.9 0.25, 211 0.5 0.36, 22 0.5 0.33, 22 0.3 0.21, 22 0.3 0.30, 22 0.2 0.08, -211 0.2 0.27, -211 0.1 0.28

The neutron of the box comes from `extras_07.py`:
`[1314] pdg 2112 pt 0.017 eta 6.63 y 2.59 in ak4 jet [12] (eta 2.66, y 2.33)`.

### Step 3: the b and bbar jets (`genJetAnalyzer_07_GenJet.log`, the NoNu and AK8 parts)

    ak4GenJetsNoNu (process GENJET, AntiKt R=0.4, jetPtMin=3 GeV, src=genParticlesForJetsNoNu): nJets=27 nClustered=238/634 status 1 particles
      b quark -> jet [1] pt=79.817 eta=-1.58604 phi=-2.07723 nConst=22 dR=0.0174989 pt(jet)/pt(quark)=0.87
      bbar quark -> jet [0] pt=115.944 eta=-3.74635 phi=1.00816 nConst=18 dR=0.00357334 pt(jet)/pt(quark)=0.996452
      net b jet + bbar jet: |sum pT|=36.5289 (px=23.1306 py=28.2725) scalar sum pT=195.761 dphi=3.08539
      [0] pt=115.944 eta=-3.74635 phi=1.00816 mass=7.32812 nConst=18
      [1] pt=79.817 eta=-1.58604 phi=-2.07723 mass=13.3627 nConst=22
      [2] pt=13.759 eta=1.14207 phi=2.42033 mass=5.67954 nConst=11
      [3] pt=13.3261 eta=1.73863 phi=1.84424 mass=6.28552 nConst=12
      [4] pt=12.3968 eta=-2.11993 phi=-1.89219 mass=6.0863 nConst=12
      (jets [5] to [26] as in ak4GenJets)
    ak8GenJets (process GENJET, AntiKt R=0.8, jetPtMin=3 GeV, src=genParticlesForJets): nJets=28 nClustered=488/634 status 1 particles
      b quark -> jet [0] pt=141.096 eta=-1.65098 phi=-2.05072 nConst=55 dR=0.087646 pt(jet)/pt(quark)=1.53793
      bbar quark -> jet [1] pt=121.012 eta=-3.75087 phi=0.989872 nConst=32 dR=0.021726 pt(jet)/pt(quark)=1.04001
      net b jet + bbar jet: |sum pT|=24.0294 (px=1.26595 py=-23.996) scalar sum pT=262.107 dphi=3.04059
      [0] pt=141.096 eta=-1.65098 phi=-2.05072 mass=47.2599 nConst=55
      [1] pt=121.012 eta=-3.75087 phi=0.989872 mass=18.999 nConst=32
      [2] pt=29.0512 eta=1.52067 phi=2.11488 mass=20.8926 nConst=37
      [3] pt=15.0248 eta=1.77447 phi=-0.779849 mass=9.79966 nConst=26
      [4] pt=14.8512 eta=-1.72505 phi=-0.880965 mass=8.96513 nConst=21
      [5] pt=13.5059 eta=3.37206 phi=1.78998 mass=6.39159 nConst=17
      [6] pt=11.7393 eta=-2.47116 phi=1.82228 mass=8.17709 nConst=26
      [7] pt=10.3019 eta=-1.2646 phi=2.83 mass=6.4513 nConst=24
      ...
      [16] pt=6.06806 eta=5.57772 phi=0.809369 mass=6.10309 nConst=13
      ...
      [18] pt=5.73071 eta=5.23285 phi=-2.55966 mass=3.71511 nConst=10
      ...
      [24] pt=4.33213 eta=6.12158 phi=-1.43913 mass=2.41877 nConst=8

The masses m_jj of table 7.2 come from the page headers of `_AK4.pdf`, `_AK4NoNu.pdf` and `_AK8.pdf`:

- "m = 386.8 GeV", "m = 319.7 GeV", "m = 439.5 GeV";
- "status 1, not in a jet (395)", "(396)", "(146)";
- "38 beyond |eta| = 6" on the AK4 pages and 39 on the AK8 page, which also counts the axis of jet [24] at eta = 6.12.

The ratios: 117.79 / 91.74 = 1.284, 117.79 / 113.22 = 1.040, 79.82 / 91.74 = 0.870, 141.10 / 91.74 = 1.538 and
141.10 / 113.22 = 1.246. The yellow box uses 1 - 79.82 / 117.79 = 32 %.

`extras_07.py`, the origin and content of the jets (string = first and last index of its status-71 partons):

    ak4GenJets [0] pt 117.788 eta -1.589 y -1.580 n 24 {'B decay': (9, 94.33), 'other': (15, 23.82)} by string: [(16, 111.79, (824, 828)), (4, 4.93, (1120, 1125)), (2, 0.53, (863, 874)), (1, 0.75, (845, 846)), (1, 0.15, (1098, 1099))]
       E 301.0: charged had 69.2 (7) neutral had 25.9 (3) electrons 10.9 (1) photons 99.5 (12) muons 0.0 (0) | legacy em 110.4 had 69.2 invisible 95.5 auxiliary 25.9
    ak4GenJets [1] pt 115.944 eta -3.746 y -3.744 n 18 {'B decay': (16, 114.22), 'other': (2, 1.79)} by string: [(17, 115.86, (963, 964)), (1, 0.15, (1148, 1149))]
       E 2457.4: charged had 935.9 (4) neutral had 854.9 (3) electrons 0.0 (0) photons 666.6 (11) muons 0.0 (0) | legacy em 666.6 had 1176.9 invisible 0.0 auxiliary 613.9
    ak4GenJetsNoNu [1] pt 79.817 eta -1.586 y -1.573 n 22 {'B decay': (8, 56.87), 'other': (14, 23.3)} by string: [(15, 74.33, (824, 828)), (3, 4.41, (1120, 1125)), (2, 0.53, (863, 874)), (1, 0.75, (845, 846)), (1, 0.15, (1098, 1099))]
       E 203.5: charged had 67.2 (6) neutral had 25.9 (3) electrons 10.9 (1) photons 99.5 (12) muons 0.0 (0) | legacy em 110.4 had 67.2 invisible 0.0 auxiliary 25.9
    ak8GenJets [0] pt 141.096 eta -1.651 y -1.602 n 55 {'B decay': (9, 94.33), 'other': (46, 48.39)} by string: [(17, 114.17, (824, 828)), (11, 15.56, (1120, 1125)), (8, 3.48, (863, 874)), (3, 3.16, (845, 846)), (3, 1.76, (1188, 1196)), (2, 1.32, (935, 936)), (2, 0.9, (1098, 1099)), (2, 0.9, (951, 952)), (2, 0.43, (923, 924)), (1, 0.37, (1167, 1169)), (1, 0.29, (1148, 1149)), (1, 0.19, (819, 820)), (1, 0.1, (800, 801)), (1, 0.08, (890, 901))]
       E 384.2: charged had 132.8 (25) neutral had 38.7 (6) electrons 10.9 (1) photons 106.2 (22) muons 0.0 (0) | legacy em 117.1 had 142.2 invisible 95.5 auxiliary 29.3
    ak8GenJets [1] pt 121.012 eta -3.751 y -3.739 n 32 {'B decay': (16, 114.22), 'other': (16, 7.56)} by string: [(17, 115.86, (963, 964)), ...]
    ak8GenJetsNoNu [1] pt 103.322 eta -1.674 y -1.609 n 53 {'B decay': (8, 56.87), 'other': (45, 47.97)} by string: [(16, 76.72, (824, 828)), ...]
    [1359] pi- pt 0.521 to the NoNu b jet without it (pT 79.817): dR_y 0.4035, d_ij 1.5974e-04, d_iB 1.5697e-04
    [1359] pi- pt 0.521 to the jet [4] without it (pT 11.891): dR_y 0.2502, d_ij 2.7679e-03, d_iB 7.0724e-03
    nu [1434] to the b jet 0.0162, to the NoNu b jet 0.0255; the two axes 0.0095 (in y)
    b string partons: [824] pdg 5 status 71, [825] pdg 21 status 71, [826] pdg 21 status 71, [827] pdg 21 status 71, [828] pdg -3 status 71
    bbar jet kaons: [1821] pdg 310 pt 15.65 E 338.45, [1841] pdg 310 pt 12.87 E 275.47, [1835] pdg 130 pt 11.78 E 240.99, [1282] pdg -321 pt 1.64 E 32.45

How the chapter reads these lines:

- **The b jet** is the 9 B- products (94.33 GeV), plus 16 - 9 = 7 further hadrons of the b string (111.79 - 94.33 =
  17.46 GeV), plus 8 particles of other strings (4.93 + 0.53 + 0.75 + 0.15 = 6.36 GeV). The b string has the partons
  [824-828]: the b, three gluons and an sbar (`b string partons` line).
- **The bbar jet** is the 16 B*+ products (114.22 GeV), one K- of 1.64 GeV ([1282], the 17th particle of the bbar
  string, 115.86 GeV) and one photon of 0.15 GeV.
- **Table 7.3** is the PF-like line: charged hadrons = `chargedHadronEnergy`, neutral hadrons = `neutralHadronEnergy`,
  photons = `neutralEmEnergy`, electron = `chargedEmEnergy`, neutrino = `invisibleEnergy` of the legacy set (no muon).
- **Fractions:** photons 99.5 / 301.0 = 33 % and neutrino 95.5 / 301.0 = 32 %. The bbar jet has 2457.4 / 301.0 = 8.2
  times the energy of the b jet. Hadrons are (935.9 + 854.9) / 2457.4 = 73 % of the bbar jet. Its neutral hadrons are
  the two K0S (338.45 + 275.47 = 613.9 GeV) and one K0L (241.0 GeV).
- **Second yellow box of step 3:** 1176.9 / 1790.8 = 66 %.
- **Edge pion:** it joins jet [4], which goes from 11.89 to 12.40 GeV (log above).

The ledger cone around the status-71 bbar gives the same 18 particles as the bbar jet:

    bbar axis [964] status 71 pT=116.4 eta=-3.75 phi=1.01: n=18 E=2457.4 GeV vector pT=115.9 GeV scalar pT=116.0 GeV

Table 7.4 takes the hard process from stage 1 (226.442, net 9.9e-6), the status-62 quarks from stage 3 (208.1,
25.0768), the B hadrons from stage 4 (208.453, 20.302), and the three jet pairs from the GenJetAnalyzer lines
(233.732 / 6.06053, 195.761 / 36.5289, 262.107 / 24.0294).

### Step 4: the larger radius and what the jets leave out

The AK8 numbers come from the log above and from `extras_07.py`:

- The b string in the AK8 b jet is 17 particles with 114.17 GeV, of which 17 - 9 = 8 non-B hadrons with
  114.17 - 94.33 = 19.84 GeV.
- The other strings give 55 - 17 = 38 particles with 15.56 + 3.48 + 3.16 + 1.76 + 1.32 + 0.90 + 0.90 + 0.43 + 0.37 +
  0.29 + 0.19 + 0.10 + 0.08 = 28.54 GeV; 28.54 / 6.36 = 4.5.
- The bbar jet gains 121.01 - 115.94 = 5.07 GeV.
- The AK8 b jet has y -1.602 and eta -1.651. The `ak8GenJetsNoNu` b jet has 103.322 GeV (53 constituents).
- `antikt_07.py` gives 66 complete objects for R = 0.8.
- Jets [2] to [7] of `ak8GenJets` have 10.30 to 29.05 GeV and 17 to 37 constituents.

The ledger:

    jets ak4GenJets: n=27 sumPt=382.8 GeV sumE=3985.2 GeV constituents=239
    jets ak4GenJetsNoNu: n=27 sumPt=345.3 GeV sumE=3889.7 GeV constituents=238
    jets ak8GenJets: n=28 sumPt=473.1 GeV sumE=7613.4 GeV constituents=488

`extras_07.py`, the particles in no jet and the regions:

    unclustered ak4: n=395 sumPt=144.6 sumE=9614.8 maxPt=2.34 {'0.5-1': 78, '1-2': 17, '<0.5': 298, '>2': 2} beyond |eta| 6: 37 of 38
    ak4GenJets by |eta|: 0.0-2.5: 17 jets 217.9 GeV, 2.5-3.0: 4 jets 18.5 GeV, 3.0-4.0: 4 jets 136.6 GeV, 4.0-5.2: 2 jets 9.7 GeV, 5.2-99.0: 0 jets 0.0 GeV
    ak8GenJets by |eta|: 0.0-2.5: 10 jets 249.4 GeV, 2.5-3.0: 5 jets 33.3 GeV, 3.0-5.2: 10 jets 174.4 GeV, 5.2-99.0: 3 jets 16.1 GeV
    ak8GenJetsNoNu: n=28 sumPt=435.8 constituents=487

How table 7.5 and the text use them:

- The particle columns of table 7.5 come from the ledger (step 1).
- The ak4 row 3.0-5.2 is 136.6 + 9.7 = 146.3 GeV (6 jets).
- The eta reach is -4.70 for ak4 (jet [13]) and 6.12 for ak8 (jet [24]).
- The three ak8 jets beyond 5.2 are [16] at 5.58, [18] at 5.23 and [24] at 6.12, with 6.07 + 5.73 + 4.33 = 16.1 GeV.
- The red box: 3.0-4.0 holds 4 jets with 136.6 GeV ([1] at -3.75, [5] at 3.34, [15] at -3.45, [17] at -3.74), and
  4.0-5.2 holds 2 jets with 9.7 GeV ([13] at -4.70, [16] at 4.41).

### The release files of the yellow and red boxes (`$CMSSW_RELEASE_BASE/src`, CMSSW_15_0_5)

Everything below was read on 2026-12-13 in the release CMSSW_15_0_5
(`/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/cmssw/CMSSW_15_0_5/src`) and in its FastJet external (`scram tool info
fastjet`: version 3.4.1-71044756ca7b67339b95a884df339811). Nothing was taken from the CMSSW development branch (Rule
D6).

#### Step 2, yellow: distances in y, matching in eta

- `fastjet/PseudoJet.hh` (FastJet 3.4.1), lines 203-215:
  - line 205: `plain_distance` "returns squared cylinder (rap-phi) distance between this jet and another";
  - lines 212-216: `delta_R` is "the cylinder (rap-phi) distance", `sqrt(Delta y^2 + Delta phi^2)`.
- `fastjet/JetDefinition.hh`, lines 150-153: `antikt_algorithm` has
  "dij = min(1/kti^2,1/ktj^2) Delta R_{ij}^2 / R^2, diB = 1/kti^2".
- `DataFormats/Math/interface/deltaR.h`, lines 16-31: `deltaR2(t1, t2)` takes `t1.eta()` and `t2.eta()`, and
  `deltaR` is its square root. `plugins/GenJetAnalyzer.cc` uses it for the quark-jet matching (line 338), and the
  circles of the page are drawn in eta.
- The event: `antikt_07.py` works in rapidity and reproduces the FastJet constituents of all four collections.
  `extras_07.py` puts [1456] at 0.324 in y and 1.059 in eta, and finds the neutron [1314] in jet [12].

#### Step 3, yellow: the GenJet of MiniAOD and NanoAOD has no neutrino

- `PhysicsTools/PatAlgos/python/slimming/slimmedGenJets_cfi.py`:
  - `slimmedGenJets` has `src = cms.InputTag("ak4GenJetsNoNu")` (line 4) and `cut = cms.string("")` (line 6);
  - `slimmedGenJetsAK8` has `src = cms.InputTag("ak8GenJetsNoNu")` (line 14), `cut = "pt > 80"`,
    `cutLoose = "pt > 10."` and `nLoose = 3` (lines 16-18);
  - the only modifiers are `pp_on_AA` and `genJetSubEvent` (lines 23-27), none for an era of Run 3 or Phase-2. The era
    check of step 1 includes both modules.
- `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py`:
  - line 642: `process.patJetGenJetMatch.matched = "slimmedGenJets"`;
  - line 416: `process.patJetGenJetMatchPuppi.matched = 'slimmedGenJets'`;
  - line 643: `patJetGenJetMatchAK8Puppi = dict(matched = "slimmedGenJetsAK8")`.
- `PhysicsTools/PatAlgos/python/mcMatchLayer0/jetMatch_cfi.py`, lines 18-28: a `GenJetMatcher` with
  `maxDeltaR = 0.4` (line 24) and the default `matched = "ak4GenJets"`, which line 642 above replaces in MiniAOD.
- `PhysicsTools/NanoAOD/python/jetMC_cff.py`:
  - lines 21-29: `genJetTable` with `src = cms.InputTag("slimmedGenJets")`, `cut = cms.string("pt > 10")` (line 23)
    and `doc = "slimmedGenJets, i.e. ak4 Jets made with visible genparticles"` (line 25);
  - line 18: `Jet_genJetIdx` only for a matched GenJet with `pt() > 10.`;
  - lines 58-62: `genJetAK8Table` from `slimmedGenJetsAK8`, `pt > 100.`, with the same "made with visible
    genparticles" doc.

#### Step 3, yellow: `hadEnergy()` misses the K0S

- `RecoJets/JetProducers/src/JetSpecific.cc`, `reco::makeSpecific` for GenJets (from line 341):
  - lines 360-381, "Legacy calo-like definitions": `case 22, 11` go to `m_EmEnergy`; `case 211, 321, 130, 2212, 2112`
    to `m_HadEnergy`; `case 13, 12, 14, 16` to `m_InvisibleEnergy`; `default` to `m_AuxiliaryEnergy` (line 380);
  - lines 383-413, "PF-like definitions": 11 is charged EM; 13 is muon; 211, 321, 2212, 3222, 3112, 3312 and 3334 are
    charged hadrons; 310, 130, 3122, 3212, 3322 and 2112 are neutral hadrons; 22 is neutral EM.
- `DataFormats/JetReco/interface/GenJet.h`:
  - line 47: `/// Invisible energy (mu, nu, ...)`;
  - line 49: `/// Anything else (undecayed Sigmas etc.)`, for `m_AuxiliaryEnergy`;
  - line 91: `auxiliaryEnergy()` "Returns other energy (undecayed Sigmas etc.)".
- The event: in `extras_07.py` above, the bbar jet has `legacy ... had 1176.9 ... auxiliary 613.9`, and the PF-like
  `charged had 935.9` and `neutral had 854.9`.

#### Step 4, red: the forward jets get tracks

- `CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`:
  - line 18: `primaryVertexAssociationJME.assignment.EtaMinUseDz = 2.4`;
  - lines 20-25: `phase2_common.toModify(primaryVertexAssociationJME.assignment, maxDzForPrimaryAssignment=0.1,
    EtaMinUseDz = 4.0)`.
- `CommonTools/PileupAlgos/python/Puppi_cff.py`:
  - line 33: `EtaMinUseDeltaZ = primaryVertexAssociationJME.assignment.EtaMinUseDz`;
  - line 77: `EtaMinUseDeltaZ = 4.0`, in the `phase2_common` modification of `puppi` that starts at line 74.
- `CommonTools/PileupAlgos/plugins/PuppiProducer.cc`, lines 285 and 289: the bare `DeltaZCut` decides for charged
  candidates with `std::abs(pReco.eta) >= fEtaMinUseDZ`.
- `Validation/RecoTrack/python/TrackingParticleSelectionsForEfficiency_cff.py`, lines 46-60: `_modifyForPhase1` sets
  `minRapidity = -3` and `maxRapidity = 3`, and `_modifyForPhase2` sets `-4.5` and `4.5` (`phase2_tracker.toModify`).
  Both carry the comment "extend eta to full acceptance".
- `Validation/RecoJets/plugins/JetTester.cc`:
  - lines 997-998: generator jets with `fabs(gjet->eta()) > 6.` are skipped ("Out of the detector");
  - lines 1056-1060: `fabs(gjet->eta()) < 1.5`, `< 3.0`, `< 6.0`;
  - lines 1105, 1144 and 1184: `fabs(GenEta) < 1.5`, `< 3.0`, `< 6.0`, for the B, E and F histograms of
    `PtRecoOverGen`.
- No configuration parameter sets these regions, and `Validation/RecoJets/python` contains no `phase2` string
  (`grep -il phase2 $CMSSW_RELEASE_BASE/src/Validation/RecoJets/python/*.py`: nothing).
- The validated generator jets are `ak4GenJetsNoNu` (`JetValidation_cfi.py`, lines 40, 70, 98), `slimmedGenJets`
  (lines 153, 164) and `slimmedGenJetsAK8` (line 175), with `matchGenPtThreshold = 20.0`.
- The event: the regions of `extras_07.py` (step 4 above).

#### Not an open problem

The V1 companion said that the jet validation "does not follow the new boundaries" of Phase-2. That claim is dropped:

- The barrel and endcap boundaries of the validation, 1.5 and 3.0 (above), are those of the Phase-2 calorimeters.
  `L1Trigger/Phase2L1ParticleFlow/python/l1ctLayer1_cff.py` has the `etaBoundaries` of the barrel at line 97 (-1.5,
  1.5), of HGCal at lines 121 and 126 (1.5 to 3.0), and of HF at lines 412-426 (3.0 to 5.5).
- What does not follow is the tracker, as the red box says.

The generator-jet definitions themselves do not depend on the era (the era check of step 1). Nothing changes for
Phase-2, so there is no box.

### Moved out of this chapter (V1 "Open problems for Phase-2")

- **The jet energy corrections and resolutions of the Phase-2 global tag:** `150X_mcRun4_realistic_v1`, with AK4PFPuppi,
  AK4PFchs and AK8PFPuppi from `Winter22Run3_V1_MC`, the Phase-2 HLT payload with one eta bin for
  3.0 < |eta| < 5.2, the resolutions all `JR_Spring16_25nsV6_MC`, and `JetResolution::getResolution` returning 1 out of
  range. These are payloads of the corrections and belong to chapter 24_JEC. They are taken from the V1 companion and
  were not re-verified in this migration.
- **The Phase-2 settings of Puppi:** `Puppi_cff.py` from line 74, with `EtaMinUseDeltaZ = 4.0` (line 77),
  `DeltaZCut = 0.1` (line 78) and the eta regions 0-2.5 and 2.5-3.5 (lines 81-82) and 3.5-10 (lines 91-92). They belong
  to the pileup mitigation, chapter 22_PUMit. Only the reach of the tracker is used here, as evidence for the red box.
- **The MiniAOD matching `maxDeltaR = 0.4` and the NanoAOD thresholds:** used here as evidence for the first yellow box
  of step 3. Their own discussion belongs to 24_JEC (the PAT job) and to 28_MiniAOD and 29_NanoAOD.
- **"No pileup-robust generator-jet definition":** dropped, because it is not a problem. `genParticles` holds the
  signal collision only, so the jets are free of pileup by construction. Chapter 08_PU adds the pileup to the
  clustering on purpose.
