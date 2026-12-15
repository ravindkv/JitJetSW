# [E0] Chapter 03, MnM: technical companion

The technical companion of `doc/chapter/chapter_03_MnM.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, one section per step of the .tex with the plugins, the commands and our analysis code, the
output file, and every number the chapter quotes with its source. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

Matching and merging do nothing to the event of the book (Rule G3): it is one leading-order `q qbar -> b bbar`
scattering made by Pythia8 alone, with no event file and no samples of higher multiplicity to combine. The chapter
runs no `cmsDriver.py` and no `cmsRun`; everything about the GEN configuration, the generator module and the analysis
tools is in `chapter_01_ME.md`, the parton shower in `chapter_02_PS.md`. Only what is new is written here.

## Overview

The script checks the configuration, the Pythia8 log and the file of chapter 02, writes the check to a log, and
links the file of chapter 02 as the output of this chapter.

```mermaid
flowchart LR
  cfg2["02_PS/step1_GEN_02_PS_cfg.py<br/>configuration of chapter 02"] --> c1
  log2["02_PS/out/step1_GEN_02_PS.log<br/>Pythia8 settings, changes only"] --> c2
  root2[("02_PS/out/step1_GEN_02_PS.root")] --> c3
  subgraph job["run_03_MnM.sh, no cmsRun"]
    c1["check 1: grep of the configuration<br/>JetMatching, Merging, LHE, UserHooks"]
    c2["check 2: grep of the Pythia8 banner<br/>Merging:, JetMatching, UserHooks"]
    c3["check 3: FWLite<br/>status-23 partons of event 1:1:1"]
  end
  c1 --> mlog["03_MnM/out/mnm_03_MnM.log"]
  c2 --> mlog
  c3 --> mlog
  root2 -.->|"ln -sfn"| root3[("03_MnM/out/step1_GEN_03_MnM.root<br/>symbolic link")]
  root3 --> ch4["04_MPI/run_04_MPI.sh<br/>jitjet_prev: checks that it exists"]
```

### How to run

    ./03_MnM/run_03_MnM.sh            # after ./02_PS/run_02_PS.sh; only grep and FWLite, no cmsRun

The script has no variables of its own; `EVENT` (1:1:1) and the paths come from `jitjet_init` (see
`chapter_01_ME.md`). Walk-through of `03_MnM/run_03_MnM.sh`:

1. `CHAPTER=03_MnM; source .../common/jitjet_common.sh; jitjet_init` (see `chapter_01_ME.md`).
2. `in=$(jitjet_prev 02_PS step1_GEN_02_PS.root)`: new here. `jitjet_prev <chapter> <file>` (`common/jitjet_common.sh`,
   line 151) returns the absolute path of the output of an earlier chapter and stops with `Missing input ...: run
   02_PS/run_02_PS.sh first` if it does not exist (Rule D2).
3. A block `{ ... } > "$OUT/mnm_03_MnM.log"` with the three checks of step 1 below.
4. `ln -sfn "$in" "$OUT/step1_GEN_03_MnM.root"`: the output of this chapter is a symbolic link to its input.

Chapter 04 does not read this file: `04_MPI/run_04_MPI.sh` (line 21) calls `jitjet_prev 03_MnM
step1_GEN_03_MnM.root > /dev/null` to keep the chain, then reruns the GEN configuration of chapters 01-02 with the
multiparton interactions on (Rule D2: 01-06 are one Pythia 8 configuration with the same seeds).

## Step 1: matching and merging, and why our event needs none

```mermaid
flowchart LR
  gen["generator<br/>Pythia8ConcurrentGeneratorFilter<br/>GeneratorInterface/Pythia8Interface"] --> init["Pythia8Hadronizer::<br/>initializeForInternalPartons"]
  init --> sw{"JetMatching:merge = on?<br/>Merging:Process not void?<br/>Pythia8Hadronizer.cc 494-519"}
  sw -->|"no: our event"| nohook["no matching or merging hook"]
  sw -->|"yes"| hook["JetMatchingMadgraph or<br/>amcnlo_unitarised_interface"]
  init --> sh["SpaceShower:pTmaxMatch = 0<br/>TimeShower:pTmaxMatch = 1<br/>defaults: showers start at Q = 113.3 GeV"]
  nohook --> info["GenEventInfoProduct<br/>weight 1, nMEPartons -1, no DJR"]
```

### The commands

No `cmsDriver.py` or `cmsRun`. The three checks of `run_03_MnM.sh`, by hand (from `test/`):

    # (1) the generator configuration of chapter 02: any matching / merging / LHE setting?
    grep -nE "processParameters|HardQCD|pTHatMin|PartonLevel|HadronLevel|Merging|JetMatching|LHE|UserHooks|ExternalDecays" \
      02_PS/step1_GEN_02_PS_cfg.py

    # (2) the Pythia8 banner of chapter 02 lists every setting changed from its default: any Merging:, JetMatching, UserHooks?
    grep -niE "Merging:|JetMatching|UserHooks" 02_PS/out/step1_GEN_02_PS.log || echo "none"

    # (3) the outgoing partons of the hard process (Pythia8 status 23) of event 1:1:1, with FWLite
    python3 - 02_PS/out/step1_GEN_02_PS.root 1:1:1 <<'PY'
    import sys
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(sys.argv[1]):
        a = ev.eventAuxiliary()
        if '%d:%d:%d' % (a.run(), a.luminosityBlock(), a.event()) != sys.argv[2]:
            continue
        ev.getByLabel('genParticles', h)
        out = [p for p in h.product() if p.status() == 23]
        print('   %d outgoing partons of the hard process: %s' % (len(out), ', '.join('pdg %d pT %.1f' % (p.pdgId(), p.pt()) for p in out)))
        break
    PY

    # the starting scale of the showers, in the "PYTHIA Info Listing" of event 1
    grep -n "Max pT scale\|Number of MPI" 02_PS/out/step1_GEN_02_PS.log

The first grep prints the matching lines of the configuration with their line numbers; the second prints nothing for
this event (Pythia8 lists only the settings that differ from its defaults, under "Settings (changes only)"); the third
prints the two b quarks.

### Our analysis code

New: the fourth check of the chapter, the fields of `GenEventInfoProduct` that a matched sample fills
(`SimDataFormats/GeneratorProducts/interface/GenEventInfoProduct.h`: `nMEPartons()`, `nMEPartonsFiltered()`,
`DJRValues()`, the differential jet rates), read from the output of the chapter:

    python3 - <<'PY'
    from DataFormats.FWLite import Events, Handle
    h = Handle('GenEventInfoProduct')
    for ev in Events('file:03_MnM/out/step1_GEN_03_MnM.root'):
        ev.getByLabel('generator', h); g = h.product()
        print('weight', g.weight(), 'qScale', g.qScale(), 'nweights', g.weights().size(),
              'binningValues', [g.binningValues()[i] for i in range(g.binningValues().size())],
              'nMEPartons', g.nMEPartons(), 'nMEPartonsFiltered', g.nMEPartonsFiltered(),
              'DJRValues', [g.DJRValues()[i] for i in range(g.DJRValues().size())], 'hasDJRValues', g.hasDJRValues())
    PY

## Step 2: what a sample with matching would do

```mermaid
flowchart LR
  gp[("gridpack<br/>/cvmfs/cms.cern.ch/phys_generator/gridpacks/")] --> lhe["externalLHEProducer<br/>ExternalLHEProducer, GeneratorInterface/LHEInterface<br/>run_generic_tarball_cvmfs.sh"]
  lhe --> lep["LHEEventProduct, LHERunInfoProduct<br/>beam energies EBMUP"]
  lep --> had["generator<br/>Pythia8ConcurrentHadronizerFilter<br/>initializeForExternalPartons, Beams:frameType 5"]
  had --> sw{"JetMatching:merge / Merging:Process<br/>Pythia8Hadronizer.cc 661-686"}
  sw -->|"MLM, FxFx"| jm["Pythia8::JetMatchingMadgraph<br/>veto after shower and MPI"]
  sw -->|"CKKW-L"| ck["Pythia8::amcnlo_unitarised_interface<br/>merging weight"]
  jm --> info["GenEventInfoProduct<br/>nMEPartons, DJR values"]
  ck --> info
  jm --> xs["GenXSecAnalyzer<br/>cross section after matching"]
```

### The commands

The book runs none of this. For comparison, the matched sample of the release validation
`TTbar012Jets_NLO_Mad_py8_Evt_13` (`Configuration/PyReleaseValidation/python/relval_steps.py`, line 1834:
`lhegensim(...)` with `step1LHEGenSimDefault`, lines 1789-1797), with the arguments of that step written as a
`cmsDriver.py` command (not run by the book: the LHE step runs MadGraph5_aMC@NLO from the gridpack):

    cmsDriver.py Configuration/Generator/python/TTbar012Jets_5f_NLO_FXFX_Madgraph_LHE_13TeV_cfi.py \
      --conditions auto:run2_mc --era Run2_2016 --beamspot Realistic25ns13TeV2016Collision \
      -n 10 -s LHE,GEN,SIM --datatier GEN-SIM,LHE --eventcontent FEVTDEBUG,LHE \
      --python_filename ttbar012j_fxfx_cfg.py --no_exec

| argument | meaning |
|---|---|
| `-s LHE,GEN,SIM` | the `LHE` step runs the module `externalLHEProducer` of the fragment (`ConfigBuilder.py` line 1033, `LHEDefaultSeq='externalLHEProducer'`), before the `GEN` step; `SIM` is chapter 09 |
| `--datatier GEN-SIM,LHE`, `--eventcontent FEVTDEBUG,LHE` | one output module per tier: the LHE products are also written on their own |
| `--conditions auto:run2_mc --era Run2_2016 --beamspot Realistic25ns13TeV2016Collision` | the Run-2 settings of the release validation (the yellow block "the beam energy of a matched sample is that of the gridpack"); the book uses `auto:phase1_2024_realistic` for 01-07 (`chapter_01_ME.md`) |

The fragment holds the two new modules: `externalLHEProducer = cms.EDProducer("ExternalLHEProducer", args =
cms.vstring('<gridpack>'), nEvents = ..., scriptName = cms.FileInPath('GeneratorInterface/LHEInterface/data/run_generic_tarball_cvmfs.sh'),
...)` and `generator = cms.EDFilter("Pythia8HadronizerFilter", ...)` with the block `JetMatchingParameters` (lines 6-13
and 18 of `TTbar012Jets_5f_NLO_FXFX_Madgraph_LHE_13TeV_cfi.py`).

### Our analysis code

None new: the release evidence of this step is collected with the `grep` commands of "The numbers".

## The output file

No job and nothing new: `03_MnM/out/step1_GEN_03_MnM.root` is a symbolic link to `02_PS/out/step1_GEN_02_PS.root`
(116486 bytes, 1 event), whose products are the 31 of the GEN file of chapter 01 (`edmDumpEventContent` of the two
files is identical; the list is in `chapter_01_ME.md`, "The output file"), with 34 entries in `genParticles` instead of
14.

    ls -l 03_MnM/out/
    edmDumpEventContent file:03_MnM/out/step1_GEN_03_MnM.root

A matched sample would add the products of the LHE step (`GeneratorInterface/LHEInterface/plugins/ExternalLHEProducer.cc`,
lines 163-166): `LHEEventProduct` `externalLHEProducer` (the parton-level event), `LHERunInfoProduct` (per run: the
beams, the processes, the header with the run card) and `LHEXMLStringProduct` `externalLHEProducer:LHEScriptOutput`;
and it would fill `nMEPartons`, `nMEPartonsFiltered` and `DJRValues` of `GenEventInfoProduct`.

## The numbers

Every number quoted in `chapter_03_MnM.tex`, with the file it comes from, in the order of the chapter.

### B2: the event that comes in (`02_PS/out/`)

`02_PS/out/ledger_02_PS.txt` (the lines used):

    == genLedger step1_GEN_02_PS.root event 1:1:1: 34 particles in genParticles
    record by status group:
      hard process (21-29)            4
      FSR (51-59)                    15
      beam remnants (61-69)           2
      final state (status 1)         11
    hard process: incoming pdg -2 (E=14.8 GeV, x=0.0022) + pdg 2 (E=2652.9 GeV, x=0.3901) -> sqrt(s_hat) = 396.1 GeV
      outgoing pdg -5: pT=113.2 eta=-3.75 phi=0.99 E=2415.7 GeV
      outgoing pdg 5: pT=113.2 eta=-1.44 phi=-2.15 E=252.1 GeV
    final state (status 1): n=11 sumE=13600.0 GeV sumPt=230.7 GeV
      visible (|eta|<5.2, no neutrinos): n=7 E=2670.8 GeV pT=227.8 GeV; neutrinos: n=0 E=0.0 GeV pT=0.0 GeV

The 34 entries: 2 beam protons (status 4) + 4 + 15 + 2 + 11. `02_PS/out/genPartAnalyzer_02_PS.log`, stage 2: `b quark
(status 52): pt=46.8792 eta=-1.36616` (the b after the shower, 46.9 GeV). `02_PS/out/showerStats_02_PS.txt`: `the event
of the book 1:1:1: ISR 0, FSR 5, b emissions 1, bbar emissions 0` (five branchings, all on the b side).
`02_PS/out/step1_GEN_02_PS.log`, lines 196-197:

    Max pT scale for MPI =  1.360e+04, ISR =  1.133e+02, FSR =  1.133e+02.
    Number of MPI =     1, ISR =     0, FSRproc =     5, FSRreson =     0.

### Step 1: the check (`03_MnM/out/mnm_03_MnM.log`, in full; the long paths shortened to `.../test/`)

    == Chapter 03 MnM, 2026-11-07 09:39: is any matching or merging configured for the event of the book?
    -- generator fragment and Pythia8 parameters of .../test/02_PS/step1_GEN_02_PS_cfg.py
    5:# with command line options: Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_02_PS.root --customise_commands process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 100', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = off', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off']) --python_filename .../test/02_PS/step1_GEN_02_PS_cfg.py --no_exec
    100:            'processParameters'
    102:        processParameters = cms.vstring(
    103:            'HardQCD:gg2bbbar = off ',
    104:            'HardQCD:qqbar2bbbar = on ',
    105:            'PhaseSpace:pTHatMin = 30. '
    134:            'Beams:setProductionScalesFromLHEF = off',
    170:process.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 100', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = off', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off'])
    -- matching / merging settings in the Pythia8 banner of .../test/02_PS/out/step1_GEN_02_PS.log (changed settings are listed by Pythia8)
       none: no Merging:*, JetMatching or UserHooks setting is active; the MnM stage does nothing to this event
    -- the hard process is a single LO 2 -> 2 scattering: number of outgoing hard partons (status 23) in event 1:1:1
       2 outgoing partons of the hard process: pdg -5 pT 113.2, pdg 5 pT 113.2
    -- output of this chapter = output of chapter 02 (nothing changed): .../test/03_MnM/out/step1_GEN_03_MnM.root

The generator module: `02_PS/step1_GEN_02_PS_cfg.py` line 95, `process.generator = cms.EDFilter("Pythia8ConcurrentGeneratorFilter", ...`.

### Step 1: the 32 settings changed from the Pythia8 defaults (`02_PS/out/step1_GEN_02_PS.log`, lines 110-147)

    sed -n '110,147p' 02_PS/out/step1_GEN_02_PS.log | grep -cE '^ \| [A-Z][A-Za-z]+:'      # 32

The table of chapter 01 (`chapter_01_ME.md`, "The Pythia8 settings table") without `PartonLevel:ISR` and
`PartonLevel:FSR`, which are on, their defaults: `Beams:eCM`, `Check:epTolErr`, `ColourReconnection:range`,
`HadronLevel:all/Decay/Hadronize`, `HardQCD:qqbar2bbbar`, `Main:timesAllowErrors`, seven `MultipartonInteractions:`,
`Next:numberShowEvent`, `ParticleDecays:allowPhotonRadiation/limitTau0`, `PartonLevel:MPI`, `PDF:pSet`,
`PhaseSpace:pTHatMin`, two `SigmaProcess:`, four `SigmaTotal:`, `SLHA:minMassSM`, two `SpaceShower:`, two `TimeShower:`.
No `JetMatching:`, `Merging:` or `pTmaxMatch` line.

### Step 1: the starting scale of the showers (Pythia 8.311, `$PYTHIA8DATA`)

- `SpacelikeShowers.xml` line 38: `SpaceShower:pTmaxMatch` default 0, option 0 "if the final state of the hard process
  (not counting subsequent resonance decays) contains at least one quark (u, d, s, c ,b), gluon or photon then pT_max
  is chosen to be the factorization scale for internal processes and the scale value for Les Houches input ... The
  reasoning is that in the former set of processes the ISR emission of yet another quark, gluon or photon could lead to
  double-counting"; option 1 "always use the factorization scale for an internal process and the scale value for Les
  Houches input, i.e. the lower value. This should avoid double-counting, but may leave out some emissions that ought
  to have been simulated. (Also known as wimpy showers.)".
- `TimelikeShowers.xml` line 37: `TimeShower:pTmaxMatch` default 1 (the same option texts).
- The factorisation scale of the event, Q = 113.3 GeV: `GenEventInfoProduct::qScale()` = 113.3225 (below), as in
  `chapter_01_ME.md` (Q^2 = pTHat^2 + m_b^2 = 113.22^2 + 4.8^2); pTHat = 113.2 GeV (`binningValues`, below).

### Step 1: `GenEventInfoProduct` of the output file (FWLite, "Our analysis code" of step 1)

    weight 1.0 qScale 113.32249886299387 nweights 1 binningValues [113.22079644903242] nMEPartons -1 nMEPartonsFiltered -1 DJRValues [] hasDJRValues False

`Pythia8Hadronizer.cc` (`GeneratorInterface/Pythia8Interface/plugins/`): `generatePartonsAndHadronize()` (line 787, our
generator) sets `DJR.resize(0); nME = -1; nMEFiltered = -1;` (lines 788-790); `finalizeEvent()` writes them,
`eventInfo()->setDJR(DJR); setNMEPartons(nME); setNMEPartonsFiltered(nMEFiltered)` (lines 1045-1047), and the binning
value pTHat only without an event file (lines 1038-1043, "in pythia pthat is used to subdivide samples").

### Step 1: the switches CMSSW reads (`Pythia8Hadronizer.cc`, lines 494-519, in `initializeForInternalPartons()`)

    bool internalMatching = fMasterGen->settings.flag("JetMatching:merge");
    bool internalMerging = !(fMasterGen->settings.word("Merging:Process") == "void");
    if (internalMatching && internalMerging) { throw ... " Only one jet matching/merging scheme can be used at a time. \n"; }
    if (internalMatching) { ... fJetMatchingPy8InternalHook.reset(new Pythia8::JetMatchingMadgraph); ... }
    if (internalMerging) { ... fMergingHook.reset(new Pythia8::amcnlo_unitarised_interface(scheme)); ... }

The four Pythia8 modules are one class (lines 1145-1157): `Pythia8GeneratorFilter` and `Pythia8ConcurrentGeneratorFilter`
(internal partons, `initializeForInternalPartons()`, line 398), `Pythia8HadronizerFilter` and
`Pythia8ConcurrentHadronizerFilter` (an event file, `initializeForExternalPartons()`, line 592, the same block at lines
661-686).

### Step 2: the matching settings of the release (table 3.2)

Found with `grep -l JetMatching $CMSSW_RELEASE_BASE/src/Configuration/Generator/python/*.py`: 22 fragments, all
`*_13TeV_*`, all `comEnergy = cms.double(13000.)`, all `JetMatching:setMad = off`; 11 `Pythia8ConcurrentHadronizerFilter`,
11 `Pythia8HadronizerFilter`; tunes 9 `MCTunes2017.PythiaCP5Settings` (the 2017 file, see the yellow block of step 1 of
`chapter_01_ME.md`), 13 `Pythia8CUEP8M1Settings`. Merging scales: 14 MLM fragments `qCut = 20.`; 8 FxFx fragments
(`doFxFx = on`): `qCut = 30.`, `qCutME = 10.` (3: `..._CP5_..._max2j_max0p_...`, `..._CUETP8M1_..._max1j_max1p_...`,
`..._CUETP8M1_..._max2j_max0p_...`) and `qCut = 40.`, `qCutME = 20.` (5: the `max2j_max1p` ones and
`TTbar012Jets_5f_NLO_FXFX_Madgraph_LHE_13TeV_cfi.py`). `grep -l "Merging:"` in `Configuration/Generator/python/*.py`
and `*/*.py`: none.

MLM, `Configuration/Generator/python/Hadronizer_TuneCP5_13TeV_MLM_5f_max4j_LHE_pythia8_cff.py` (line 1: "# Copied from
https://github.com/cms-sw/genproductions for RelVal June 5, 2014"; line 8 `Pythia8ConcurrentHadronizerFilter`, line 13
`comEnergy = cms.double(13000.)`), lines 19-29:

    'JetMatching:setMad = off',
    'JetMatching:scheme = 1',
    'JetMatching:merge = on',
    'JetMatching:jetAlgorithm = 2',
    'JetMatching:etaJetMax = 5.',
    'JetMatching:coneRadius = 1.',
    'JetMatching:slowJetPower = 1',
    'JetMatching:qCut = 20.', #this is the actual merging scale
    'JetMatching:nQmatch = 5', #4 corresponds to 4-flavour scheme (no matching of b-quarks), 5 for 5-flavour scheme
    'JetMatching:nJetMax = 4', #number of partons in born matrix element for highest multiplicity
    'JetMatching:doShowerKt = off', #off for MLM matching, turn on for shower-kT matching

FxFx, `Configuration/Generator/python/Hadronizer_TuneCP5_13TeV_aMCatNLO_FXFX_5f_max2j_max1p_LHE_pythia8_cff.py`
(imports `Pythia8aMCatNLOSettings_cfi`, line 5), lines 20-31:

    'JetMatching:setMad = off',
    'JetMatching:scheme = 1',
    'JetMatching:merge = on',
    'JetMatching:jetAlgorithm = 2',
    'JetMatching:etaJetMax = 999.',
    'JetMatching:coneRadius = 1.',
    'JetMatching:slowJetPower = 1',
    'JetMatching:qCut = 40.', #this is the actual merging scale
    'JetMatching:doFxFx = on',
    'JetMatching:qCutME = 20.',#this must match the ptj cut in the lhe generation step
    'JetMatching:nQmatch = 5', #4 corresponds to 4-flavour scheme (no matching of b-quarks), 5 for 5-flavour scheme
    'JetMatching:nJetMax = 2', #number of partons in born matrix element for highest multiplicity

`Configuration/Generator/python/Pythia8aMCatNLOSettings_cfi.py` line 5 `'SpaceShower:pTmaxMatch = 1'`, line 8
`'TimeShower:pTmaxMatch = 1'`.

Pythia 8.311 defaults (`$PYTHIA8DATA/JetMatching.xml`, `$PYTHIA8DATA/CKKWLMerging.xml`):

| setting | default | file, line |
|---|---|---|
| `JetMatching:setMad` | on ("the merging parameters are set according to the values in the LHEF header") | JetMatching.xml 69 |
| `JetMatching:merge` | off ("Master switch to activate parton-jet matching") | JetMatching.xml 101 |
| `JetMatching:scheme` | 1 (Madgraph-like, `JetMatchingMadgraph`) | JetMatching.xml 107 |
| `JetMatching:jetAlgorithm` | 1 (1 `CellJet` cone, 2 `SlowJet`) | JetMatching.xml 122 |
| `JetMatching:slowJetPower` | -1 (-1 anti-kT, 0 C/A, 1 kT) | JetMatching.xml 131 |
| `JetMatching:coneRadius` | 0.7 | JetMatching.xml 173 |
| `JetMatching:etaJetMax` | 2.5 | JetMatching.xml 179 |
| `JetMatching:nJetMax` | -1 | JetMatching.xml 226 |
| `JetMatching:qCut` | 10.0 ("kT scale for merging shower products into jets") | JetMatching.xml 297 |
| `JetMatching:nQmatch` | 5 ("All quarks (except top) are treated as light quarks for matching") | JetMatching.xml 301 |
| `JetMatching:doFxFx` | off | JetMatching.xml 337 |
| `JetMatching:qCutME` | 10.0 | JetMatching.xml 350 |
| `Merging:Process` | void | CKKWLMerging.xml 252 |

### Step 2: the sample with matching in CMSSW

- `GeneratorInterface/LHEInterface/plugins/ExternalLHEProducer.cc` lines 163-166: `produces<LHEXMLStringProduct,
  edm::Transition::BeginRun>("LHEScriptOutput")`, `produces<LHEEventProduct>()`, `produces<LHERunInfoProduct,
  edm::Transition::BeginRun>()`. `TTbar012Jets_5f_NLO_FXFX_Madgraph_LHE_13TeV_cfi.py` line 11:
  `scriptName = cms.FileInPath('GeneratorInterface/LHEInterface/data/run_generic_tarball_cvmfs.sh')`.
- `Pythia8Hadronizer.cc`: `hadronize()` (line 899, an event file) takes the merging weight (lines 913-915), drops an
  event of weight zero (lines 918-920, "protect against 0-weight from ckkw or similar"), stores the jet rates and the
  number of matrix-element partons of the matching hook (lines 925-934), counts the kept event
  (`lheEvent()->count(lhef::LHERunInfo::kAccepted, 1.0, mergeweight)`, line 939) and multiplies the event weight by
  the merging weight (lines 956-957). `GeneratorInterface/Core/plugins/GenXSecAnalyzer.cc` line 85 "computation of
  cross section after matching", line 129 "statistics from jet matching".
- Where the veto acts: `include/Pythia8Plugins/JetMatching.h` of Pythia 8.311 (the external, next to `$PYTHIA8DATA`)
  line 143 `canVetoPartonLevelEarly() { return doMerge; }` (`class JetMatching`, line 85; inherited by `class JetMatchingMadgraph`, line 274);
  `$PYTHIA8DATA/UserHooks.xml` lines 315-320: the veto of `canVetoPartonLevelEarly` comes "after showers and
  multiparton interactions, but before the beam remnants and resonance decays have been added".

### Step 2, yellow: the beam energy of a matched sample is that of the gridpack

- `Pythia8Hadronizer.cc`: `comEnergy` appears at lines 148 (member), 229 (read from the configuration) and 417 only:
  `fMasterGen->settings.parm("Beams:eCM", comEnergy)` in `initializeForInternalPartons()`, when there is no LHE file.
  In `initializeForExternalPartons()`: line 729 `lhaUP->loadRunInfo(lheRunInfo())`, line 735
  `fMasterGen->settings.mode("Beams:frameType", 5)` (or line 722, frameType 4, a LHE file read directly);
  `GeneratorInterface/Pythia8Interface/plugins/LHAupLesHouches.cc` lines 19-20 `setBeamA(heprup.IDBMUP.first,
  heprup.EBMUP.first, ...)`, `setBeamB(...)`. `$PYTHIA8DATA/BeamParameters.xml`: `Beams:frameType` option 4 "the beam
  and event information is stored in a Les Houches Event File", option 5 "obtained by a pointer to an LHAup class
  instance".
- The gridpacks named in `Configuration/Generator/python` (`grep -oh "phys_generator/gridpacks/[^'\" ]*" *.py */*.py |
  sort -u`): 20 paths, 19 under `.../13TeV/...` (`2017/13TeV/`, `UL/13TeV/`, `slc6_amd64_gcc630/13TeV/`,
  `slc7_amd64_gcc820/13TeV/`), 1 `RunIII/5p36TeV/starlight`. The eight MLM / FxFx ones:
  `2017/13TeV/madgraph/V5_2.6.0/Validation/tt012j_5f_ckm_NLO_FXFX_..._CMSSW_7_1_30_tarball.tar.xz`,
  `2017/13TeV/madgraph/V5_2.6.1/DYellell012j_5f_NLO_FXFX/..._CMSSW_10_6_4_tarball.tar.xz`, and under
  `UL/13TeV/madgraph/V5_2.6.5/`: `WJetsToLNu` (madgraphMLM), `dyellell01234j_5f_LO_MLM_v2`, `dyellell012j_5f_LO_MLM`,
  `dyellell012j_5f_NLO_FXFX` (`CMSSW_9_3_8`), `tt012j_5f_ckm_NLO_FXFX`, `wellnu012j_5f_LO_MLM` (`CMSSW_9_3_16`).
- `relval_steps.py`: line 1659 `step1GenDefaults` (`'--conditions':'auto:run2_mc'`), inherited by
  `step1HadronizerDefaults` (line 1667, the hadronizer steps of lines 1724-1784); line 1671 `step1LHEDefaults`
  (`'-s':'LHE'`, `auto:run2_mc`; the MLM / FxFx LHE steps of lines 1679-1685); lines 1789-1797 `step1LHEGenSimDefault`
  (`auto:run2_mc`, `Run2_2016`, `Realistic25ns13TeV2016Collision`), and its 2017 / 2018 variants (lines 1808, 1815);
  no LHE step is merged with Run-3 settings (`grep` of these names together with `phase1_202[2-5]` or `Run3`: none).
  The only LHE workflows with Run-3 settings are the three Starlight samples of lines 1336-1338 (heavy-ion and UPC).

### Step 2, yellow: the merging scale is not checked against the gridpack

- All 22 fragments: `JetMatching:setMad = off`; the 8 FxFx ones: `qCutME = 10.` or `20.` with the comment "this must match
  the ptj cut in the lhe generation step".
- `include/Pythia8Plugins/JetMatching.h` (Pythia 8.311), `JetMatchingMadgraph::initAfterBeams`: lines 1053-1061 read
  `JetMatching:setMad` and parse and print the run card (`infoPtr->header("MGRunCard")`, `par.printParams()`); lines
  1064-1069, only `if (setMad)`: `settingsPtr->parm("JetMatching:qCut", par.getParam("xqcut"))` and the other
  parameters; lines 1093-1101: `qCutME` and `qCut` are then read from the settings, i.e. from the fragment.
- `Configuration/Generator/python/Hadronizer_MgmMatch{Tune4C,TuneCUETP8M1}_13TeV_madgraph_pythia8*_cff.py`: 10 files,
  all `MEMAIN_qcut = cms.double(-1)` and `comEnergy = cms.double(13000.)`;
  `GeneratorInterface/PartonShowerVeto/src/JetMatchingMadgraph.cc` lines 194-203 (`updateOrDie`: a negative parameter
  is read from the header, and "The MGParamCMS header does not specify the jet matching parameter ..." is thrown if
  it is missing), line 245 `updateOrDie(mgInfoCMS, memain_.qcut, "qcut")`.

### Step 2, red: no merged sample in the Phase-2 validation

- `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`: `class UpgradeFragment` line 3250,
  `upgradeFragments = OrderedDict([` line 3255, entries on lines 3256-3407 (`])` on line 3408): 152 fragments; 52 with
  `14TeV` in the name; none with `LHE`, `MLM`, `FXFX`, `madgraph`, `amcatnlo` or `powheg` (case-insensitive grep: 0).
  `upgradeProperties['Run4']['Run4D110']` (line 3171): `'GT': 'auto:phase2_realistic_T33'`, `'Era': 'Phase2C17I13M9'`.
- `relval_upgrade.py` lines 23-26: `for year in upgradeKeys:` ... `for frag,info in upgradeFragments.items():`;
  `relval_Run4.py` line 32 `numWFIB.extend([29634.0]) #Run4D110`.
- `relval_steps.py` line 4617: `elif 'Run4' in ds: PUDataSets[ds]={'-n':10,'--pileup':'AVE_200_BX_25ns', ...}`.
- The 22 matching fragments and the 20 gridpacks of `Configuration/Generator/python`: see the yellow blocks above.

### Step 2, red: merging scales fixed at their 13 TeV values

- The scales: "The matching settings of the release" above (14 MLM `qCut = 20.`; 8 FxFx `qCut = 30./40.`,
  `qCutME = 10./20.`); the MLM header line 1.
- `Configuration/Generator/python/Herwig7Settings/Herwig7MGMergingSettings_cfi.py` line 64:
  `'set FxFxHandler:ETClus 20*GeV', # Note this is the default, but this parameter should be tuned in future`; used by
  `DYToLL012Jets_5FS_TuneCH3_13TeV_amcatnloFxFx_herwig7_cff.py` (`MergeMode FxFx`) and
  `DYToLL01234Jets_5FS_TuneCH3_13TeV_madgraphMLM_herwig7_cff.py` (`MergeMode TreeMG5`).
- `grep -ln "toModify\|toReplaceWith" Configuration/Generator/python/*.py Configuration/Generator/python/*/*.py
  GeneratorInterface/*/python/*.py` (in `$CMSSW_RELEASE_BASE/src`): no file.

### What V1 had and this version does not

Everything above was read in CMSSW_15_0_5 (`$CMSSW_RELEASE_BASE/src`, its Pythia 8.311 external), not in the CMSSW
development branch (Rule D6); the searches were limited to the package directories named above.

- `UncertaintyBands:ISRpTmin2Fac = 20 # for consistency with UL and P8.240 set to 20, to be optimized and changed for
  Run 3 re-MC` (`Configuration/Generator/python/PSweightsPythia/PythiaPSweightsSettings_cfi.py` line 51, imported by 6
  fragments, 2 of them matching ones): a setting of the parton-shower variations, left to chapter 02.
- The 13.6 TeV and 14 TeV tunes: in the yellow and red blocks of step 1 of `chapter_01_ME.md`.
- Dropped: the forward reach of the matching (MLM `etaJetMax = 5.`, FxFx `999.`, now only in table 3.2), the Pythia6 +
  Alpgen test configuration at 14 TeV, the count of gridpack paths over the whole release (replaced by the 20 paths of
  `Configuration/Generator/python`), the Ledger and display section and the display of chapter 02 (an [E0] chapter has
  no B4; the numbers that pass unchanged are in the take-away of step 1).
