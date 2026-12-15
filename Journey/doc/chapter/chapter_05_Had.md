# [E0] Chapter 05, Had: technical companion

The technical companion of `doc/chapter/chapter_05_Had.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the parts of Pythia8, the settings and our
analysis code, the new content of the output file, and every number the chapter quotes, with its file. All commands are
run from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

Only what is new is explained here. The `cmsDriver.py` arguments, the `cmsRun` job, the GenPartAnalyzer and
`genLedger.py` are explained in `chapter_01_ME.md`; the cones (`CONE_R`, `coneR`) and the one-page PDF (`DRAW_STAGES`,
`drawStages`) in `chapter_02_PS.md`; `jitjet_prev` in `chapter_03_MnM.md`; the attribution of partons to their scattering
(the "by scattering" and "UE" lines of the analyzer log) in `chapter_04_MPI.md`.

## Overview

The same GEN job as chapter 04 with one more switch: `HadronLevel:Hadronize = on` (and `HadronLevel:all = on`), the
decays still off. Pythia8 regenerates the same parton level (same seeds) and hands it to its hadron level, which ties the
partons into colour singlets (step 1), fragments them (step 2), among them the two strings that hold the b and the bbar
(step 3). Two analysis tools of every generator chapter read the file, and short FWLite scripts of this companion
make the tables of the .tex.

```mermaid
flowchart LR
  frag["BBbar_14TeV_TuneCP5_cfi.py<br/>+ HadronLevel:Hadronize = on<br/>HadronLevel:Decay = off"] --> drv["cmsDriver.py -s GEN"]
  drv --> cfg["step1_GEN_05_Had_cfg.py"]
  subgraph job["cmsRun step1_GEN_05_Had_cfg.py, process GEN"]
    subgraph py["generator: Pythia8ConcurrentGeneratorFilter"]
      pl["PartonLevel<br/>ISR, FSR, MPI, BeamRemnants<br/>ColourReconnection mode 0<br/>(chapters 02-04)"] --> hl["HadronLevel<br/>step 1: ColConfig, singlets<br/>step 2: StringFragmentation,<br/>MiniStringFragmentation<br/>step 3: the b strings"]
    end
    hl --> vtx["VtxSmeared, generatorSmeared"] --> gp["genParticles<br/>1230 entries, 320 status 1"]
    gp --> jets["ak4/ak8GenJets<br/>now of primary hadrons"]
  end
  cfg --> job
  job --> root[("step1_GEN_05_Had.root")]
  root --> ana["GenPartAnalyzer<br/>maxStage=4 drawStages=4 coneR=0.4"] --> pdf["genPartAnalyzer_05_Had.pdf<br/>figure of step 3"]
  root --> led["genLedger.py"] --> txt["ledger_05_Had.txt<br/>regions, charge, cones"]
  root --> fw["FWLite scripts of this companion<br/>strings, species, b strings, cones, mothers"]
```

### How to run

    ./05_Had/run_05_Had.sh              # the whole chapter: cmsDriver.py, cmsRun, GenPartAnalyzer, ledger
    RUN=0 ./05_Had/run_05_Had.sh        # only write 05_Had/step1_GEN_05_Had_cfg.py
    ANALYZE=0 ./05_Had/run_05_Had.sh    # generate, no analyzer / ledger
    REGEN=0 ./05_Had/run_05_Had.sh      # keep out/step1_GEN_05_Had.root, redo only the analyzer page and the ledger
    CONE_R=0 ./05_Had/run_05_Had.sh     # the display without the cones

The script sets `CHAPTER=05_Had`, sources `common/jitjet_common.sh` and calls `jitjet_init`, `jitjet_build` (see
`chapter_01_ME.md`), `jitjet_prev 04_MPI step1_GEN_04_MPI.root` (see `chapter_03_MnM.md`: it only checks that chapter 04
was run, Rule D2; the event is regenerated with the same seeds, nothing is read from that file) and

    DRAW_STAGES=4 CONE_R=${CONE_R:-0.4} gen_stage on on on on off 4 "hadronisation (Lund strings)"

that is ISR, FSR, MPI and Hadronize on, Decay off, the analyzer stages 1-4 analysed and only stage 4 drawn. New here:
`REGEN=0` (`gen_stage` of `common/jitjet_common.sh`, lines 220-225): the GEN job is skipped if its file exists, and only
the GenPartAnalyzer and `genLedger.py` are run again.

### The cmsDriver.py command

The header of `05_Had/step1_GEN_05_Had_cfg.py` ("with command line options"; output `05_Had/out/step1_GEN_05_Had_cfg.driver.log`):

    cmsDriver.py Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py \
      --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic \
      -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_05_Had.root \
      --customise_commands "process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 100', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = on', 'HadronLevel:all = on', 'HadronLevel:Hadronize = on', 'HadronLevel:Decay = off'])" \
      --python_filename 05_Had/step1_GEN_05_Had_cfg.py --no_exec

Every argument is that of chapter 01 (`chapter_01_ME.md`, "The cmsDriver.py command"); the only change with respect to
chapter 04 is in `--customise_commands`, explained in step 2 below (`HadronLevel:all = on`, `HadronLevel:Hadronize = on`).

### The cmsRun job

    cd 05_Had/out
    cmsRun ../step1_GEN_05_Had_cfg.py > step1_GEN_05_Had.log 2>&1     # about 10 s
    cd ../..

The configuration has the shape described in `chapter_01_ME.md` ("The cmsRun job"); nothing in it is new except the
`extend([...])` line at its end (line 170).

### The analysis of the chapter

    cd 05_Had/out
    cmsRun ../../common/genPartAnalyzer_cfg.py inputFiles=file:$PWD/step1_GEN_05_Had.root outputFile=genPartAnalyzer_05_Had.root \
        maxEvents=1 eventsToProcess=1:1:1 maxStage=4 drawStages=4 pdfFile=genPartAnalyzer_05_Had.pdf \
        sampleLabel="chapter 05_Had: hadronisation (Lund strings)|ISR on, FSR on, MPI on|Hadronize on, Decay off|pTHatMin 100 GeV, 13.6 TeV" \
        coneR=0.4 > genPartAnalyzer_05_Had.log 2>&1
    python3 ../../common/genLedger.py step1_GEN_05_Had.root --event 1:1:1 > ledger_05_Had.txt 2> ledger_05_Had.log
    cd ../..

New in the GenPartAnalyzer at stage 4 (`plugins/GenPartAnalyzer.cc`, lines 616-650): the last copy of the b (and of the
bbar) quark, the copy without a same-flavour daughter, is matched to the nearest primary hadron in Delta R with the right
b content (`bContent`); the two lines `stage 4: b quark [824] ... -> primary hadron [829] pdg=-521 ...` of the log. The
matching does not use the mother links of the hadron (the yellow box of step 3). New in `genLedger.py`: the status group
"strings (71-79)" and the final state "by kind" as charged and neutral hadrons instead of partons.

| file in `05_Had/out/` | produced by | content |
|---|---|---|
| `genPartAnalyzer_05_Had.pdf` | GenPartAnalyzer | 1 page (stage 4): the 320 primary hadrons, the B- and B*+, the cones and the inset of the B- cone; figure 5.3 (vector PDF, Rule E1) |
| `genPartAnalyzer_05_Had.root` | GenPartAnalyzer (TFileService) | the TH2 (eta, phi, weight pT) of each stage |
| `genPartAnalyzer_05_Had.log` | cmsRun | stages 1-4: the b / bbar line, the scattering counts, the cones, the quark-to-hadron matching |
| `ledger_05_Had.txt` | `genLedger.py` | the record by status group, the final state by kind and region, the cones (table 5.2 and step 3) |
| `ledger_05_Had.log` | `genLedger.py` (stderr) | empty |

## Step 1: colour reconnection and the colour strings

```mermaid
flowchart LR
  pl["PartonLevel: ISR, FSR, MPI<br/>32 scatterings"] --> br["BeamRemnants<br/>colour of the remnants"]
  br --> cr["ColourReconnection, mode 0<br/>range = 5.176 (CP5)<br/>pT0,rec = 7.45 GeV"]
  cr --> rec["169 partons<br/>status 62 (156), 63 (13)"]
  rec --> fs["HadronLevel::findSinglets<br/>ColConfig, ColourTracing"]
  fs --> c71["copies, status 71 (120)"]
  fs --> c73["joins below mJoin = 0.3 GeV<br/>status 73 (45)"]
  c71 --> sg["26 colour singlets"]
  c73 --> sg
  sg --> ord["21 q-qbar strings"]
  sg --> jun["2 junction strings<br/>JunctionSplitting"]
  sg --> mini["3 ministrings<br/>below mStringMin = 1 GeV"]
```

### The commands

No new argument. The settings of the step are those already listed in the "changes only" table of the log since chapter
04 (`ColourReconnection:range = 5.176`, from CP5; `MultipartonInteractions:pT0Ref = 1.41`, `ecmPow = 0.03344`, which give
`pT0 = 1.44` in the MPI initialisation) and Pythia8 defaults not printed: `ColourReconnection:reconnect = on`,
`ColourReconnection:mode = 0`, `FragmentationSystems:mJoin = 0.3`, `HadronLevel:mStringMin = 1.` The colour
reconnection belongs to the parton level of Pythia8 (`PartonLevel.h` line 201 and `BeamRemnants.h` lines 45-84 hold the
`colourReconnectionPtr`), so it already acted in chapter 04; the hadron level (`HadronLevel.h`: `ColConfig colConfig`
line 120, `ColourTracing colTrace` line 151, `findSinglets` line 168) only follows the colour lines it left.

### Our analysis code

`check05.py` groups the 320 primary hadrons by the set of their mothers: in `genParticles` every primary hadron has as
mothers all the partons of its string (step 3, yellow box), so one set of mothers is one string. It also prints the
status counts, the mothers of the heavy hadrons and the energy balance of each string. It runs from `test/`, like every
command of this companion:

    python3 - 05_Had/out/step1_GEN_05_Had.root <<'EOF'     # check05.py
    # FWLite checks of test/05_Had/out/step1_GEN_05_Had.root for the V2 chapter 05_Had
    import sys, collections, math
    from DataFormats.FWLite import Events, Handle
    from ROOT import TLorentzVector
    h = Handle('std::vector<reco::GenParticle>')
    f = sys.argv[1]
    for ev in Events(f):
        ev.getByLabel('genParticles', h); P = h.product()
        key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
        idx = {key(p): i for i, p in enumerate(P)}
        print('n genParticles', P.size())
        print('status counts:', sorted(collections.Counter(p.status() for p in P).items()))
        fin = [i for i, p in enumerate(P) if p.status() == 1]
        print('final', len(fin), 'sumE %.2f sumPt %.2f summass %.2f charged %d' % (sum(P[i].energy() for i in fin), sum(P[i].pt() for i in fin), sum(P[i].mass() for i in fin), sum(P[i].charge() != 0 for i in fin)))
        # mothers of heavy hadrons
        for i in fin:
            p = P[i]; a = abs(p.pdgId())
            if 400 <= a < 600 or 4000 < a < 6000:
                ms = [idx[key(p.mother(k))] for k in range(p.numberOfMothers())]
                print('heavy [%d] pdg %d pt %.3f E %.2f nMothers %d mother0 [%d] pdg %d st %d ; mothers pdg %s' % (i, p.pdgId(), p.pt(), p.energy(), len(ms), ms[0], P[ms[0]].pdgId(), P[ms[0]].status(), [P[m].pdgId() for m in ms]))
        # mother multiplicity of primary hadrons, and mother(0) kinds
        nm = collections.Counter(P[i].numberOfMothers() for i in fin)
        print('primary hadrons by number of mothers:', sorted(nm.items()))
        m0 = collections.Counter('gluon' if P[i].mother(0).pdgId() == 21 else 'quark/diquark' for i in fin)
        print('mother(0) kind:', dict(m0))
        # strings
        strings = collections.OrderedDict()
        for i in fin:
            p = P[i]
            strings.setdefault(tuple(sorted(idx[key(p.mother(k))] for k in range(p.numberOfMothers()))), []).append(i)
        print('strings', len(strings))
        rows = []
        for k, had in strings.items():
            v = TLorentzVector(); vh = TLorentzVector()
            for m in k: v += TLorentzVector(P[m].px(), P[m].py(), P[m].pz(), P[m].energy())
            for j in had: vh += TLorentzVector(P[j].px(), P[j].py(), P[j].pz(), P[j].energy())
            ends = [P[m].pdgId() for m in k if abs(P[m].pdgId()) != 21]
            ng = sum(abs(P[m].pdgId()) == 21 for m in k)
            rows.append((v.M(), len(k), ng, ends, v.E(), len(had), vh.E() - v.E(), sum(P[j].charge() != 0 for j in had)))
        for r in sorted(rows): print('M %7.1f nparton %2d gluons %2d ends %-14s E %7.1f nhad %2d dE %.5f ncharged %d' % r)
        print('max |dE| over strings (GeV): %.5f' % max(abs(r[6]) for r in rows))
        break
    EOF

```python
# check05.py: status counts, mothers of the heavy hadrons, the strings (one set of mothers = one string)
import sys, collections
from DataFormats.FWLite import Events, Handle
from ROOT import TLorentzVector
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); P = h.product()
    key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
    idx = {key(p): i for i, p in enumerate(P)}
    print('n genParticles', P.size())
    print('status counts:', sorted(collections.Counter(p.status() for p in P).items()))
    fin = [i for i, p in enumerate(P) if p.status() == 1]
    print('final', len(fin), 'sumE %.2f sumPt %.2f summass %.2f charged %d' % (sum(P[i].energy() for i in fin),
          sum(P[i].pt() for i in fin), sum(P[i].mass() for i in fin), sum(P[i].charge() != 0 for i in fin)))
    for i in fin:
        p = P[i]; a = abs(p.pdgId())
        if 400 <= a < 600 or 4000 < a < 6000:
            ms = [idx[key(p.mother(k))] for k in range(p.numberOfMothers())]
            print('heavy [%d] pdg %d pt %.3f E %.2f nMothers %d mother0 [%d] pdg %d st %d ; mothers pdg %s' % (i, p.pdgId(),
                  p.pt(), p.energy(), len(ms), ms[0], P[ms[0]].pdgId(), P[ms[0]].status(), [P[m].pdgId() for m in ms]))
    print('primary hadrons by number of mothers:', sorted(collections.Counter(P[i].numberOfMothers() for i in fin).items()))
    print('mother(0) kind:', dict(collections.Counter('gluon' if P[i].mother(0).pdgId() == 21 else 'quark/diquark' for i in fin)))
    strings = collections.OrderedDict()
    for i in fin:
        strings.setdefault(tuple(sorted(idx[key(P[i].mother(k))] for k in range(P[i].numberOfMothers()))), []).append(i)
    print('strings', len(strings))
    rows = []
    for k, had in strings.items():
        v = TLorentzVector(); vh = TLorentzVector()
        for m in k: v += TLorentzVector(P[m].px(), P[m].py(), P[m].pz(), P[m].energy())
        for j in had: vh += TLorentzVector(P[j].px(), P[j].py(), P[j].pz(), P[j].energy())
        ends = [P[m].pdgId() for m in k if abs(P[m].pdgId()) != 21]
        rows.append((v.M(), len(k), sum(abs(P[m].pdgId()) == 21 for m in k), ends, v.E(), len(had), vh.E() - v.E(),
                     sum(P[j].charge() != 0 for j in had)))
    for r in sorted(rows): print('M %7.1f nparton %2d gluons %2d ends %-14s E %7.1f nhad %2d dE %.5f ncharged %d' % r)
    print('max |dE| over strings (GeV): %.5f' % max(abs(r[6]) for r in rows))
    break
```

The origin of the three quark ends of the two junction strings and their baryons (`junction.py`, same call):

```python
# junction.py: the quark ends of the junction strings, followed back to their status-62/63 parton, and their baryons
import sys, collections
from DataFormats.FWLite import Events, Handle
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); P = h.product()
    key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
    idx = {key(p): i for i, p in enumerate(P)}
    def origin(i):
        p = P[i]
        if p.status() in (62, 63): return [(p.pdgId(), p.status(), round(p.energy(), 1), round(p.eta(), 2))]
        return sum((origin(idx[key(p.mother(k))]) for k in range(p.numberOfMothers())), [])
    strings = collections.OrderedDict()
    for i, p in enumerate(P):
        if p.status() == 1:
            strings.setdefault(tuple(sorted(idx[key(p.mother(k))] for k in range(p.numberOfMothers()))), []).append(i)
    for k, had in strings.items():
        ends = [m for m in k if abs(P[m].pdgId()) != 21]
        if len(ends) == 3:
            print('junction string ends', [P[m].pdgId() for m in ends], 'nhad', len(had))
            for m in ends: print('   end', P[m].pdgId(), P[m].status(), '<-', origin(m))
            print('   baryons among its hadrons:', [P[j].pdgId() for j in had if abs(P[j].pdgId()) > 1000])
    break
```

## Step 2: the string breaks: the Lund model and the primary hadrons

```mermaid
flowchart LR
  sg["a colour singlet<br/>ColSinglet"] --> m{"mass above ends<br/>+ mStringMin?"}
  m -- yes --> sf["StringFragmentation<br/>from both ends inwards"]
  m -- no --> ms["MiniStringFragmentation<br/>one or two hadrons"]
  sf --> fl["StringFlav: probStoUD 0.217,<br/>probQQtoQ 0.081,<br/>mesonUDvector 0.5"]
  sf --> z["StringZ: f(z), aLund 0.68,<br/>bLund 0.98"]
  sf --> pt["StringPT: sigma 0.335 GeV"]
  sf --> fj["final joining<br/>stopMass 1 GeV"]
  fl --> had["primary hadrons, status 1<br/>(HadronLevel:Decay = off)"]
  z --> had
  pt --> had
  fj --> had
  ms --> had
  had --> gp["genParticles: 320"]
```

### The commands

| setting | meaning |
|---|---|
| `HadronLevel:all = on`, `HadronLevel:Hadronize = on` (in `--customise_commands`) | the switch of the chapter: the hadron level runs, with the string fragmentation. Both are the Pythia8 defaults (`MasterSwitches.xml` lines 153, 163), so they leave the "changes only" table of the log, where chapter 04 listed them as `off` (`diff` of the two tables: these two lines are the only difference) |
| `HadronLevel:Decay = off` | unchanged from chapter 04: the primary hadrons are the final state (status 1) |

The fragmentation parameters are not set by any file of the job: CP5 (`MCTunes2017/PythiaCP5Settings_cfi.py`, 21 lines),
`Pythia8CommonSettings_cfi.py` (8 lines) and the fragment have no `StringZ`, `StringPT`, `StringFlav` or
`StringFragmentation` line, and the "changes only" table of `step1_GEN_05_Had.log` lists none. They are the defaults of
Pythia 8.311 (`$PYTHIA8DATA`), the values of `Tune:ee 7` (Monash 2013):

| parameter | value | file, line |
|---|---|---|
| `StringZ:aLund` | 0.68 | `Fragmentation.xml` 54 |
| `StringZ:bLund` | 0.98 GeV^-2 | `Fragmentation.xml` 58 |
| `StringZ:rFactC` | 1.32 | `Fragmentation.xml` 125 |
| `StringZ:rFactB` | 0.855 | `Fragmentation.xml` 129 (step 3) |
| `StringPT:sigma` | 0.335 GeV | `Fragmentation.xml` 263 |
| `StringFragmentation:stopMass` | 1.0 GeV | `Fragmentation.xml` 340 |
| `HadronLevel:mStringMin` | 1.0 GeV | `Fragmentation.xml` 384 |
| `FragmentationSystems:mJoin` | 0.3 GeV | `Fragmentation.xml` 392 |
| `StringFlav:probStoUD` | 0.217 | `FlavourSelection.xml` 26 |
| `StringFlav:probQQtoQ` | 0.081 | `FlavourSelection.xml` 31 |
| `StringFlav:mesonUDvector` | 0.50 | `FlavourSelection.xml` 76 |
| `StringFlav:mesonSvector` | 0.55 | `FlavourSelection.xml` 80 |
| `StringFlav:mesonCvector` | 0.88 | `FlavourSelection.xml` 83 |
| `StringFlav:mesonBvector` | 2.20 | `FlavourSelection.xml` 86 (step 3) |
| `ColourReconnection:mode` | 0 | `ColourReconnection.xml` 67 |
| `ColourReconnection:range` | 1.8 (CP5: 5.176) | `ColourReconnection.xml` 124 |
| `Tune:ee` | 7 (Monash 2013) | `Tunes.xml` 205, 251 |

### Our analysis code

`species05.py` counts the primary hadrons by species and class (table 5.1), the pT spectrum and the masses of the parton
level; `baryons.py` the baryons, the antibaryons and the strange mesons; `lund.py` scans the Lund function (no input file):

    python3 - 05_Had/out/step1_GEN_05_Had.root <<'EOF'     # species05.py
    # species05.py: the primary hadrons (status 1) of step1_GEN_05_Had.root by species and class, the pT spectrum, the masses
    import sys, collections
    from DataFormats.FWLite import Events, Handle
    names = {211:'pi+-',111:'pi0',221:'eta',331:"eta'",113:'rho0',213:'rho+-',223:'omega',333:'phi',321:'K+-',311:'K0',313:'K*0',323:'K*+-',
             2212:'p',2112:'n',2224:'Delta++',2214:'Delta+',2114:'Delta0',1114:'Delta-',3122:'Lambda',3222:'Sigma+',3212:'Sigma0',3112:'Sigma-',
             3224:'Sigma*+',3214:'Sigma*0',3114:'Sigma*-',411:'D+-',421:'D0',413:'D*+-',521:'B+-',523:'B*+-'}
    def hclass(a):
        if a in (211, 111): return 'pion'
        if a in (221, 331, 113, 213, 223, 333): return 'light meson resonance'
        if a in (321, 311, 130, 310): return 'kaon'
        if a in (313, 323): return 'K*'
        if a in (2212, 2112): return 'nucleon'
        if 1000 < a < 4000: return 'other light baryon'
        if 400 <= a < 500 or 4000 < a < 5000: return 'charm hadron'
        if 500 <= a < 600 or 5000 < a < 6000: return 'bottom hadron'
        return 'other'
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        for s in (62, 63):
            q = [p for p in P if p.status() == s]
            print('status %d: n=%d E=%.1f pt=%.1f summass=%.2f' % (s, len(q), sum(p.energy() for p in q), sum(p.pt() for p in q), sum(p.mass() for p in q)))
        q62 = [p for p in P if p.status() == 62]
        print('status 62 masses: b quarks %.2f, %d other quarks %.2f' % (sum(p.mass() for p in q62 if abs(p.pdgId()) == 5),
              sum(0 < abs(p.pdgId()) < 5 for p in q62), sum(p.mass() for p in q62 if 0 < abs(p.pdgId()) < 5)))
        fin = [p for p in P if p.status() == 1]
        for k, v in collections.Counter(names.get(abs(p.pdgId()), str(abs(p.pdgId()))) for p in fin).most_common(): print('  %-8s %4d' % (k, v))
        cls = collections.defaultdict(lambda: [0, 0., 0.])
        for p in fin:
            c = cls[hclass(abs(p.pdgId()))]; c[0] += 1; c[1] += p.energy(); c[2] += p.pt()
        for k, v in sorted(cls.items(), key=lambda x: -x[1][0]): print('  %-24s %4d  E=%8.1f pT=%7.1f' % (k, v[0], v[1], v[2]))
        bins = [0, 0.5, 1, 2, 5, 10, 20, 50, 200]
        print('pT bins:', [(bins[i], bins[i + 1], sum(bins[i] <= p.pt() < bins[i + 1] for p in fin)) for i in range(len(bins) - 1)])
        for p in fin:
            if abs(p.pdgId()) in (421, 413): print('charm pdg %d pt %.3f eta %.3f' % (p.pdgId(), p.pt(), p.eta()))
        break
    EOF
    python3 - 05_Had/out/step1_GEN_05_Had.root <<'EOF'     # baryons.py
    import sys
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        fin = [p for p in P if p.status() == 1]
        bar = [p for p in fin if p.pdgId() > 1000]; abar = [p for p in fin if p.pdgId() < -1000]
        print('baryons %d antibaryons %d net %d' % (len(bar), len(abar), len(bar) - len(abar)))
        print('charge sum %.1f' % sum(p.charge() for p in fin))
        strange = [p for p in fin if abs(p.pdgId()) in (321, 311, 310, 130, 313, 323)]
        print('kaons + K*: %d' % len(strange))
        break
    EOF
    python3 - <<'EOF'     # lund.py
    # Lund symmetric fragmentation function f(z) = z^-(1 + rQ b mQ^2) (1-z)^a exp(-b mT^2 / z), Pythia 8.311 defaults
    import math
    a, b = 0.68, 0.98
    def stats(mT2, bowler):
        n = 200000; zs = [(i + 0.5) / n for i in range(n)]
        f = [z ** -(1 + bowler) * (1 - z) ** a * math.exp(-b * mT2 / z) for z in zs]
        s = sum(f); mean = sum(z * w for z, w in zip(zs, f)) / s
        peak = zs[max(range(n), key=lambda i: f[i])]
        return peak, mean
    print('light, mT = 0.5 GeV  : peak %.3f mean %.3f' % stats(0.25, 0.0))
    print('pion,  mT^2 = 0.14^2+0.335^2 : peak %.3f mean %.3f' % stats(0.14**2 + 0.335**2, 0.0))
    print('B, mT = mB = 5.279, Bowler rb b mb^2 = %.2f : peak %.3f mean %.3f' % ((0.855 * 0.98 * 4.8**2,) + stats(5.279**2, 0.855 * 0.98 * 4.8**2)))
    print('B without Bowler                : peak %.3f mean %.3f' % stats(5.279**2, 0.0))
    EOF

```python
# species05.py: the primary hadrons (status 1) by species and class, the pT spectrum, the masses of the parton level
import sys, collections
from DataFormats.FWLite import Events, Handle
names = {211:'pi+-',111:'pi0',221:'eta',331:"eta'",113:'rho0',213:'rho+-',223:'omega',333:'phi',321:'K+-',311:'K0',313:'K*0',323:'K*+-',
         2212:'p',2112:'n',2224:'Delta++',2214:'Delta+',2114:'Delta0',1114:'Delta-',3122:'Lambda',3222:'Sigma+',3212:'Sigma0',3112:'Sigma-',
         3224:'Sigma*+',3214:'Sigma*0',3114:'Sigma*-',411:'D+-',421:'D0',413:'D*+-',521:'B+-',523:'B*+-'}
def hclass(a):
    if a in (211, 111): return 'pion'
    if a in (221, 331, 113, 213, 223, 333): return 'light meson resonance'
    if a in (321, 311, 130, 310): return 'kaon'
    if a in (313, 323): return 'K*'
    if a in (2212, 2112): return 'nucleon'
    if 1000 < a < 4000: return 'other light baryon'
    if 400 <= a < 500 or 4000 < a < 5000: return 'charm hadron'
    if 500 <= a < 600 or 5000 < a < 6000: return 'bottom hadron'
    return 'other'
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); P = h.product()
    for s in (62, 63):
        q = [p for p in P if p.status() == s]
        print('status %d: n=%d E=%.1f pt=%.1f summass=%.2f' % (s, len(q), sum(p.energy() for p in q), sum(p.pt() for p in q), sum(p.mass() for p in q)))
    q62 = [p for p in P if p.status() == 62]
    print('status 62 masses: b quarks %.2f, %d other quarks %.2f' % (sum(p.mass() for p in q62 if abs(p.pdgId()) == 5),
          sum(0 < abs(p.pdgId()) < 5 for p in q62), sum(p.mass() for p in q62 if 0 < abs(p.pdgId()) < 5)))
    fin = [p for p in P if p.status() == 1]
    for k, v in collections.Counter(names.get(abs(p.pdgId()), str(abs(p.pdgId()))) for p in fin).most_common(): print('  %-8s %4d' % (k, v))
    cls = collections.defaultdict(lambda: [0, 0., 0.])
    for p in fin:
        c = cls[hclass(abs(p.pdgId()))]; c[0] += 1; c[1] += p.energy(); c[2] += p.pt()
    for k, v in sorted(cls.items(), key=lambda x: -x[1][0]): print('  %-24s %4d  E=%8.1f pT=%7.1f' % (k, v[0], v[1], v[2]))
    bins = [0, 0.5, 1, 2, 5, 10, 20, 50, 200]
    print('pT bins:', [(bins[i], bins[i + 1], sum(bins[i] <= p.pt() < bins[i + 1] for p in fin)) for i in range(len(bins) - 1)])
    for p in fin:
        if abs(p.pdgId()) in (421, 413): print('charm pdg %d pt %.3f eta %.3f' % (p.pdgId(), p.pt(), p.eta()))
    break
```

```python
# baryons.py: baryons and antibaryons, the charge sum, the kaons and K* among the primary hadrons
import sys
from DataFormats.FWLite import Events, Handle
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); fin = [p for p in h.product() if p.status() == 1]
    nb = sum(p.pdgId() > 1000 for p in fin); na = sum(p.pdgId() < -1000 for p in fin)
    print('baryons %d antibaryons %d net %d' % (nb, na, nb - na))
    print('charge sum %.1f' % sum(p.charge() for p in fin))
    print('kaons + K*: %d' % sum(abs(p.pdgId()) in (321, 311, 310, 130, 313, 323) for p in fin))
    break
```

```python
# lund.py: peak and mean of f(z) = z^-(1 + rQ b mQ^2) (1-z)^a exp(-b mT^2 / z), Pythia 8.311 defaults
import math
a, b = 0.68, 0.98
def stats(mT2, bowler):
    n = 200000; zs = [(i + 0.5) / n for i in range(n)]
    f = [z ** -(1 + bowler) * (1 - z) ** a * math.exp(-b * mT2 / z) for z in zs]
    s = sum(f); mean = sum(z * w for z, w in zip(zs, f)) / s
    return zs[max(range(n), key=lambda i: f[i])], mean
print('light, mT = 0.5 GeV  : peak %.3f mean %.3f' % stats(0.25, 0.0))
print('B, mT = mB = 5.279, Bowler rb b mb^2 = %.2f : peak %.3f mean %.3f' % ((0.855 * 0.98 * 4.8**2,) + stats(5.279**2, 0.855 * 0.98 * 4.8**2)))
print('B without Bowler                : peak %.3f mean %.3f' % stats(5.279**2, 0.0))
```

The multiplicity figure (figure 5.2) is TikZ in the .tex, drawn from the 26 rows of `check05.py` (step 1): x = log10 of the
string mass, y = the number of hadrons; squares for strings with gluons, triangles for the junctions.

## Step 3: the b quark becomes a b hadron

```mermaid
flowchart LR
  q["last copy of the b quark<br/>status 71, index 824<br/>pT 91.74 GeV"] --> sf["StringFragmentation<br/>at the b end of b ggg sbar"]
  sf --> z["StringZ: Lund f(z) x Bowler<br/>rFactB = 0.855, m_b = 4.8 GeV"]
  sf --> fl["StringFlav<br/>mesonBvector = 2.2"]
  z --> B["B- (index 829)<br/>pT 94.28 GeV"]
  fl --> B
  qb["last copy of the bbar<br/>status 71, index 964"] --> sf2["d bbar string"] --> Bs["B*+ (index 968)<br/>pT 114.17 GeV"]
  B --> ana["GenPartAnalyzer stage 4<br/>nearest hadron with b content"]
  Bs --> ana
  B --> led["genLedger.py cones<br/>Delta R < 0.4"]
  Bs --> led
```

### The commands

None new: `rFactB` and `mesonBvector` are defaults (table of step 2); the cones are the analyzer option `coneR=0.4`
(`CONE_R`, see `chapter_02_PS.md`) and the default `--cone 0.4` of `genLedger.py` (see `chapter_01_ME.md`).

### Our analysis code

`bstrings05.py` prints the two strings of the hard process (table 5.3); `cones0506.py` (the same script serves chapter
06) the stable particles within Delta R < 0.6 of the two b hadrons; `mothers06.py` the status and the mothers of the two
b hadrons in the file of chapter 06 (the yellow box); `bmass.py` their masses and rapidities:

    python3 - 05_Had/out/step1_GEN_05_Had.root <<'EOF'     # bstrings05.py
    # bstrings05.py: the strings of the b and the bbar of the hard process: partons, mass, energy, hadrons, x_E
    import sys
    from DataFormats.FWLite import Events, Handle
    from ROOT import TLorentzVector
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
        idx = {key(p): i for i, p in enumerate(P)}
        for i, q in enumerate(P):
            if abs(q.pdgId()) != 5 or q.status() != 71: continue
            had = [idx[key(q.daughter(k))] for k in range(q.numberOfDaughters())]       # the hadrons of the string
            partons = [idx[key(P[had[0]].mother(k))] for k in range(P[had[0]].numberOfMothers())]
            v = TLorentzVector()
            for m in partons: v += TLorentzVector(P[m].px(), P[m].py(), P[m].pz(), P[m].energy())
            print('quark [%d] pdg %d pt %.3f E %.2f | string partons %s M %.1f E %.1f' % (i, q.pdgId(), q.pt(), q.energy(), [P[m].pdgId() for m in partons], v.M(), v.E()))
            for j in had:
                p = P[j]
                print('   hadron [%d] pdg %6d pt %7.3f E %8.2f eta %6.3f  x_E %.3f' % (j, p.pdgId(), p.pt(), p.energy(), p.eta(), p.energy() / q.energy()))
        break
    EOF
    python3 - 05_Had/out/step1_GEN_05_Had.root 829 968 <<'EOF'     # cones0506.py (B- index, B*+ index)
    # cones0506.py: the stable particles within Delta R < 0.6 of the two b hadrons, the stable descendants of each hadron
    import sys, math
    from DataFormats.FWLite import Events, Handle
    def dR(a, b):
        d = abs(a.phi() - b.phi()); d = min(d, 2 * math.pi - d); return math.hypot(a.eta() - b.eta(), d)
    h = Handle('std::vector<reco::GenParticle>')
    f, iB, iBbar = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for ev in Events(f):
        ev.getByLabel('genParticles', h); P = h.product()
        key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
        idx = {key(p): i for i, p in enumerate(P)}
        def stable_desc(i, out):
            p = P[i]
            if p.status() == 1: out.add(i); return
            for j in range(p.numberOfDaughters()): stable_desc(idx[key(p.daughter(j))], out)
        for name, ib in (('b', iB), ('bbar', iBbar)):
            B = P[ib]; prod = set(); stable_desc(ib, prod)
            print(name, 'hadron', B.pdgId(), 'status', B.status(), 'mothers', [(B.mother(k).pdgId(), B.mother(k).status()) for k in range(B.numberOfMothers())])
            rows = sorted((dR(B, p), i, p) for i, p in enumerate(P) if p.status() == 1 and dR(B, p) < 0.6)
            for d, i, p in rows:
                print('%s [%4d] pdg %6d pt %7.3f dR %.3f %s' % (name, i, p.pdgId(), p.pt(), d, 'product' if i in prod else ''))
    EOF
    python3 - 06_Decay/out/step1_GEN_06_Decay.root <<'EOF'     # mothers06.py
    import sys
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        for i in (829, 968):
            B = P[i]
            print(i, B.pdgId(), 'status', B.status(), 'pt %.3f' % B.pt(), 'mothers', [(B.mother(k).pdgId(), B.mother(k).status()) for k in range(B.numberOfMothers())])
        break
    EOF
    python3 - 05_Had/out/step1_GEN_05_Had.root <<'EOF'     # bmass.py
    # bmass.py: mass and rapidity of the two b hadrons (indices 829, 968)
    import sys
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        for i in (829, 968):
            p = P[i]; print(i, p.pdgId(), 'm %.3f E %.2f pt %.3f eta %.3f y %.3f' % (p.mass(), p.energy(), p.pt(), p.eta(), p.rapidity()))
        break
    EOF

```python
# bstrings05.py: the strings of the b and the bbar of the hard process: partons, mass, energy, hadrons, x_E
import sys
from DataFormats.FWLite import Events, Handle
from ROOT import TLorentzVector
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); P = h.product()
    key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
    idx = {key(p): i for i, p in enumerate(P)}
    for i, q in enumerate(P):
        if abs(q.pdgId()) != 5 or q.status() != 71: continue
        had = [idx[key(q.daughter(k))] for k in range(q.numberOfDaughters())]       # the hadrons of the string
        partons = [idx[key(P[had[0]].mother(k))] for k in range(P[had[0]].numberOfMothers())]
        v = TLorentzVector()
        for m in partons: v += TLorentzVector(P[m].px(), P[m].py(), P[m].pz(), P[m].energy())
        print('quark [%d] pdg %d pt %.3f E %.2f | string partons %s M %.1f E %.1f' % (i, q.pdgId(), q.pt(), q.energy(), [P[m].pdgId() for m in partons], v.M(), v.E()))
        for j in had:
            p = P[j]
            print('   hadron [%d] pdg %6d pt %7.3f E %8.2f eta %6.3f  x_E %.3f' % (j, p.pdgId(), p.pt(), p.energy(), p.eta(), p.energy() / q.energy()))
    break
```

```python
# cones0506.py: the stable particles within Delta R < 0.6 of the two b hadrons, the stable descendants of each hadron
import sys, math
from DataFormats.FWLite import Events, Handle
def dR(a, b):
    d = abs(a.phi() - b.phi()); d = min(d, 2 * math.pi - d); return math.hypot(a.eta() - b.eta(), d)
h = Handle('std::vector<reco::GenParticle>')
f, iB, iBbar = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for ev in Events(f):
    ev.getByLabel('genParticles', h); P = h.product()
    key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
    idx = {key(p): i for i, p in enumerate(P)}
    def stable_desc(i, out):
        p = P[i]
        if p.status() == 1: out.add(i); return
        for j in range(p.numberOfDaughters()): stable_desc(idx[key(p.daughter(j))], out)
    for name, ib in (('b', iB), ('bbar', iBbar)):
        B = P[ib]; prod = set(); stable_desc(ib, prod)
        print(name, 'hadron', B.pdgId(), 'status', B.status(), 'mothers', [(B.mother(k).pdgId(), B.mother(k).status()) for k in range(B.numberOfMothers())])
        rows = sorted((dR(B, p), i, p) for i, p in enumerate(P) if p.status() == 1 and dR(B, p) < 0.6)
        for d, i, p in rows:
            print('%s [%4d] pdg %6d pt %7.3f dR %.3f %s' % (name, i, p.pdgId(), p.pt(), d, 'product' if i in prod else ''))
```

```python
# mothers06.py: status and mothers of the two b hadrons (indices 829, 968) in the decayed file of chapter 06
import sys
from DataFormats.FWLite import Events, Handle
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); P = h.product()
    for i in (829, 968):
        B = P[i]
        print(i, B.pdgId(), 'status', B.status(), 'pt %.3f' % B.pt(), 'mothers', [(B.mother(k).pdgId(), B.mother(k).status()) for k in range(B.numberOfMothers())])
    break
```

```python
# bmass.py: mass and rapidity of the two b hadrons (indices 829, 968)
import sys
from DataFormats.FWLite import Events, Handle
h = Handle('std::vector<reco::GenParticle>')
for ev in Events(sys.argv[1]):
    ev.getByLabel('genParticles', h); P = h.product()
    for i in (829, 968):
        p = P[i]; print(i, p.pdgId(), 'm %.3f E %.2f pt %.3f eta %.3f y %.3f' % (p.mass(), p.energy(), p.pt(), p.eta(), p.rapidity()))
    break
```

## The output file

The product list of `05_Had/out/step1_GEN_05_Had.root` is that of chapter 04, product by product
(`diff <(edmDumpEventContent 04_MPI/out/step1_GEN_04_MPI.root) <(edmDumpEventContent 05_Had/out/step1_GEN_05_Had.root)`
is empty; the list itself is in `chapter_01_ME.md`). What is new is the content (`edmEventSize -v`, bytes per event,
uncompressed / compressed; FWLite counts):

| product | chapter 04 | chapter 05 |
|---|---|---|
| `recoGenParticles_genParticles__GEN` | 745 entries, 149614 / 18706 | 1230 entries (+165 status 71/73, +320 status 1, -169 status-1 partons now 62/63), 265103 / 27552 |
| `edmHepMCProduct_generatorSmeared__GEN` | 745 particles, 544 vertices, 171900 / 43997 | 1230 particles, 735 vertices, 259583 / 68389 |
| `recoGenJets_ak4GenJets__GEN` | 22 jets of partons, 6713 / 2993 | 28 jets of primary hadrons, 8543 / 3501 (the jets are the subject of chapter 07, on the decayed event) |
| `recoGenJets_ak8GenJets__GEN` | 23 jets, 7634 / 3101 | 26 jets, 9935 / 3751 |
| file size | 173975 bytes | 211495 bytes |

There is no status 2 in the file: nothing decays. The log `05_Had/out/step1_GEN_05_Had.log` has the content described in
`chapter_01_ME.md`, with the MPI initialisation of chapter 04 (`sigmaNonDiffractive = 55.42 mb`, `pT0 = 1.44`) and the
"changes only" table without the two `HadronLevel` lines; it has no hadronisation warning or error (the error statistics
list only `MultipartonInteractions::init: maximum increased`, `SimpleSpaceShower::pT2nextQCD: weight above unity` and
`SimpleTimeShower::init: pTmin too low`).

## The numbers

Every number quoted in `chapter_05_Had.tex`, with the file it comes from, in the order of the chapter. The FWLite outputs
below were made on 13 December 2026 on the file of 13 November 2026 (`step1_GEN_05_Had.root`, 211495 bytes).

### B1 and B2: the parton level (`04_MPI/out/ledger_04_MPI.txt`, `05_Had/out/genPartAnalyzer_05_Had.log`)

`04_MPI/out/ledger_04_MPI.txt`, in full:

    == genLedger step1_GEN_04_MPI.root event 1:1:1: 745 particles in genParticles
    record by status group:
      hard process (21-29)            4
      MPI (31-39)                   124
      ISR (41-49)                   190
      FSR (51-59)                   192
      beam remnants (61-69)          64
      final state (status 1)        169
    hard process: incoming pdg -2 (E=14.8 GeV, x=0.0022) + pdg 2 (E=2652.9 GeV, x=0.3901) -> sqrt(s_hat) = 396.1 GeV
      outgoing pdg -5: pT=113.2 eta=-3.75 phi=0.99 E=2415.7 GeV
      outgoing pdg 5: pT=113.2 eta=-1.44 phi=-2.15 E=252.1 GeV
    final state (status 1): n=169 sumE=13600.0 GeV sumPt=481.2 GeV
      by kind                 n    E[GeV]  pT[GeV]
      parton                169   13600.0    481.2
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5              80     642.1    254.5      0.0
      2.5-3.0                17     190.5     22.3      0.0
      3.0-5.2                50    4907.4    183.0      0.0
      5.2-5.5                 3     245.3      2.5      0.0
      >5.5                   19    7614.7     18.9      0.0
      visible (|eta|<5.2, no neutrinos): n=147 E=5740.0 GeV pT=459.8 GeV; neutrinos: n=0 E=0.0 GeV pT=0.0 GeV
      cone Delta R < 0.4 around the last copy of each outgoing parton (status 1, no neutrinos):
        bbar axis [514] status 1 pT=116.4 eta=-3.75 phi=1.01: n=2 E=2485.9 GeV vector pT=117.1 GeV scalar pT=117.1 GeV
             members (pdg pT dR): -5 116.4 0.00, -4 0.8 0.13
        b    axis [515] status 1 pT=91.7 eta=-1.57 phi=-2.08: n=9 E=325.3 GeV vector pT=127.3 GeV scalar pT=127.5 GeV
             members (pdg pT dR): 5 91.7 0.00, 21 15.4 0.07, 21 5.3 0.30, -2 3.7 0.27, -3 3.5 0.19, 21 2.9 0.36, 21 2.3 0.39, 21 1.7 0.34, 21 0.9 0.35

`05_Had/out/genPartAnalyzer_05_Had.log`, the lines of stages 3 and 4 (the same parton level as chapter 04):

    == GenPartAnalyzer run:lumi:event 1:1:1 nGenParticles=1230 nStatus1=320 hard b idx=5 hard bbar idx=4
      stage 3 (mpiBeamRemnants): nParticles=169 | b quark (status 62): pt=91.7437 eta=-1.56979 phi=-2.08372 idx=[515] | #bar{b} quark (status 62): pt=116.356 eta=-3.74787 phi=1.01139 idx=[514] | net b+bbar: |sum pT|=25.0768 (px=16.727 py=18.6829) scalar sum pT=208.1
      by scattering (stage 3): hard process 14, MPI 142 (of 31 interactions), beam remnants 13, none 0 | by origin drawn: hard process 2; hard-process ISR 1; hard-process FSR 11; MPI parton 61; MPI ISR 25; MPI FSR 56; beam remnant 13; (the b and bbar copies are counted under their origin)
      cone dR<0.4 (stage 3) | around b: n=9 pt=127.253 eta=-1.58967 phi=-2.09225 scalar sum pT=127.526 hard process: n=6 pt=120.48 scalar sum pT=120.616 UE (MPI + remnants): n=3 scalar sum pT=6.9105 members [...] | around bbar: n=2 pt=117.121 eta=-3.74775 phi=1.01223 scalar sum pT=117.127 hard process: n=1 pt=116.356 scalar sum pT=116.356 UE (MPI + remnants): n=1 scalar sum pT=0.770667 members [...]
      stage 4: b quark [824] pt=91.7437 -> primary hadron [829] pdg=-521 pt=94.2789 dR=0.00887172
      stage 4: bbar quark [964] pt=116.356 -> primary hadron [968] pdg=523 pt=114.174 dR=0.00134803
      stage 4 (hadronisation): nParticles=320 | b hadron B^{-}: pt=94.2789 eta=-1.56724 phi=-2.09222 idx=[829] | #bar{b} hadron B^{*+}: pt=114.174 eta=-3.74697 phi=1.01039 idx=[968] | net b+bbar: |sum pT|=20.302 (px=13.7251 py=14.9597) scalar sum pT=208.453
      cone dR<0.4 (stage 4) | around b: n=9 pt=114.446 eta=-1.58091 phi=-2.08909 scalar sum pT=114.654 members [idx]pdg:pt:dR = [829]-521:94.2789:2.22045e-16 [830]111:7.16559:0.0763584 [832]111:6.54856:0.154071 [833]111:2.83494:0.260293 [1131]111:1.97535:0.362117 [834]311:0.906323:0.244158 [1147]111:0.496996:0.269733 [959]-313:0.347957:0.389463 [804]-211:0.0993873:0.285037 | around bbar: n=2 pt=115.983 eta=-3.74922 phi=1.00843 scalar sum pT=115.997 members [idx]pdg:pt:dR = [968]523:114.174:5.06262e-14 [967]-323:1.82287:0.178355

B2: 169 partons = 14 of the hard process (the two b quarks, 1 ISR and 11 FSR partons: "12 ISR and FSR partons") + 142 of
the 31 MPI + 13 remnants; the b cone 127.3 GeV with 6.9 GeV of UE, the bbar cone 117.1 GeV. The same partons in the file
of this chapter (`species05.py`, step 2): status 62 n=156, E=11817.0, pT=474.7; status 63 n=13, E=1783.0, pT=6.5; together
169, 13600.0 GeV, 481.2 GeV. The status counts (`check05.py`): `(71, 120), (73, 45)`, 165 entries; 745 -> 1230 entries
(both ledgers). 169 charged and 151 neutral hadrons (`ledger_05_Had.txt`, "by kind"). The B- of 94.3 GeV and the B*+ of
114.2 GeV of B1: the stage-4 line above.

### Step 1: colour reconnection, the strings (`step1_GEN_05_Had.log`, `check05.py`, `junction.py`)

From `step1_GEN_05_Had.log`: `PYTHIA Warning in SimpleTimeShower::init: pTmin too low , raised to 0.611` (line 108; the
default `TimeShower:pTmin` 0.5, `TimelikeShowers.xml` line 253); `pT0 =  1.44 gives sigmaInteraction =   500.67 mb:
accepted` (line 114); `ColourReconnection:range | 5.17600 | 1.80000` (settings table); `Number of MPI = 32` (line 204: the
hard process and 31 MPI). Derived: pT0,rec = 5.176 x 1.44 = 7.45 GeV; P_merge(pT = 7.45) = 1/2; P_merge(2 GeV) =
7.45^2 / (7.45^2 + 2^2) = 55.5 / 59.5 = 0.93. The kappa of about 1 GeV/fm is the textbook string tension, not a parameter
of the job.

`check05.py` output (the strings ordered by mass):

    n genParticles 1230
    status counts: [(1, 320), (4, 2), (21, 2), (23, 2), (31, 62), (33, 62), (41, 28), (42, 28), (43, 28), (44, 106), (51, 128), (52, 55), (53, 9), (61, 64), (62, 156), (63, 13), (71, 120), (73, 45)]
    final 320 sumE 13600.00 sumPt 505.73 summass 176.72 charged 169
    heavy [829] pdg -521 pt 94.279 E 235.85 nMothers 5 mother0 [824] pdg 5 st 71 ; mothers pdg [5, 21, 21, 21, -3]
    heavy [889] pdg -421 pt 2.045 E 16.69 nMothers 12 mother0 [863] pdg 3 st 71 ; mothers pdg [3, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, -4]
    heavy [902] pdg 413 pt 1.885 E 19.52 nMothers 12 mother0 [890] pdg 4 st 71 ; mothers pdg [4, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, -2]
    heavy [968] pdg 523 pt 114.174 E 2421.40 nMothers 2 mother0 [963] pdg 1 st 71 ; mothers pdg [1, -5]
    primary hadrons by number of mothers: [(2, 114), (3, 29), (5, 6), (6, 22), (9, 33), (12, 36), (19, 38), (20, 42)]
    mother(0) kind: {'quark/diquark': 298, 'gluon': 22}
    strings 26
    M     1.0 nparton  2 gluons  0 ends [2, -1]        E    38.1 nhad  2 dE 0.00001 ncharged 1
    M     1.3 nparton  2 gluons  0 ends [1, -2]        E     5.4 nhad  2 dE -0.00000 ncharged 1
    M     1.5 nparton  2 gluons  0 ends [1, -3]        E   274.8 nhad  2 dE 0.00006 ncharged 2
    M     2.1 nparton  2 gluons  0 ends [2, -2]        E    16.8 nhad  3 dE -0.00000 ncharged 2
    M     2.2 nparton  2 gluons  0 ends [1, -2]        E     8.6 nhad  2 dE -0.00000 ncharged 1
    M     2.6 nparton  2 gluons  0 ends [2, -3]        E   134.3 nhad  3 dE 0.00001 ncharged 3
    M     3.7 nparton  3 gluons  1 ends [2, -2]        E     5.4 nhad  4 dE -0.00000 ncharged 4
    M     5.8 nparton  2 gluons  0 ends [1, -1]        E    18.2 nhad  3 dE 0.00000 ncharged 2
    M     9.1 nparton  3 gluons  1 ends [3, -3]        E    23.3 nhad  7 dE -0.00000 ncharged 4
    M    12.1 nparton  2 gluons  0 ends [3, -2]        E   138.8 nhad  7 dE 0.00005 ncharged 3
    M    12.8 nparton  5 gluons  3 ends [5, -3]        E   285.1 nhad  6 dE -0.00002 ncharged 2      <-- the b string
    M    17.2 nparton  2 gluons  0 ends [2, -2]        E  1519.2 nhad  7 dE -0.00033 ncharged 4
    M    28.6 nparton 12 gluons 10 ends [3, -4]        E    58.6 nhad 15 dE 0.00000 ncharged 5
    M    31.5 nparton 12 gluons 10 ends [4, -2]        E   610.7 nhad 21 dE 0.00004 ncharged 12
    M    49.5 nparton  2 gluons  0 ends [2, -1]        E    49.6 nhad 10 dE -0.00000 ncharged 7
    M    68.0 nparton  2 gluons  0 ends [2, -3]        E    82.4 nhad 14 dE -0.00002 ncharged 11
    M    84.8 nparton  2 gluons  0 ends [2, -2]        E   278.1 nhad 10 dE 0.00004 ncharged 6
    M    99.6 nparton  2 gluons  0 ends [1, -5]        E  2471.2 nhad  4 dE -0.00039 ncharged 4      <-- the bbar string
    M   110.6 nparton 19 gluons 17 ends [2, -2]        E   310.6 nhad 38 dE -0.00000 ncharged 16
    M   160.8 nparton  2 gluons  0 ends [3, -1]        E   203.4 nhad  8 dE -0.00000 ncharged 4
    M   174.3 nparton 20 gluons 18 ends [2, -1]        E  3630.7 nhad 42 dE 0.00033 ncharged 23
    M   231.5 nparton  2 gluons  0 ends [2, -1]        E   365.8 nhad 20 dE -0.00000 ncharged 7
    M   265.4 nparton  6 gluons  3 ends [3, 2, 1]      E   332.9 nhad 22 dE -0.00001 ncharged 11     (junction, uds)
    M   632.4 nparton  2 gluons  0 ends [1, -2]        E   635.7 nhad 17 dE -0.00010 ncharged 5
    M   731.3 nparton  3 gluons  0 ends [2, 2, 1]      E   738.5 nhad 18 dE -0.00002 ncharged 11     (junction, uud)
    M  1083.9 nparton  9 gluons  7 ends [2, -2]        E  1363.7 nhad 33 dE 0.00011 ncharged 18
    max |dE| over strings (GeV): 0.00039

Read off: 26 strings = 21 ordinary + 2 junctions + 3 ministrings; 2 to 42 hadrons; mean 320 / 26 = 12.3; chains of 10, 17
and 18 gluons; the most energetic 3630.7 GeV (u dbar, 18 gluons, 42 hadrons), the heaviest 1083.9 GeV (7 gluons, 33
hadrons); the b string b ggg sbar, 12.8 GeV; the bbar string d bbar, 99.6 GeV. The ministrings: mass minus the
constituent masses of the ends (u, d 0.325 GeV, s 0.50 GeV, `ParticleData::constituentMass`, `ParticleDataScheme.xml`
lines 960-964) is 1.0 - 0.65 = 0.35, 1.3 - 0.65 = 0.65
and 1.5 - 0.825 = 0.675 GeV, below `mStringMin` = 1 GeV; the 2.2 GeV d ubar pair (2.2 - 0.65 = 1.55 GeV) is an ordinary
string that ends in two hadrons. Status 71 and 73: `ParticleProperties.xml` lines 124 ("copied partons to collect into
contiguous colour singlet") and 127 ("combination of very nearby partons into one"); `mJoin`: `Fragmentation.xml` line
392. The record has no status 79 ("copy of particle with new colour indices after the colour reconnection",
`ParticleProperties.xml` line 138).

`junction.py` output:

    junction string ends [3, 2, 1] nhad 22
       end 3 71 <- [(3, 62, 15.7, -1.95)]
       end 2 71 <- [(2, 63, 1.4, -2.76)]
       end 1 71 <- [(1, 63, 265.2, 6.74)]
       baryons among its hadrons: [2112, -2212, 2224]
    junction string ends [2, 2, 1] nhad 18
       end 2 71 <- [(2, 63, 416.1, 7.03)]
       end 2 71 <- [(2, 62, 4.4, 1.72)]
       end 1 71 <- [(1, 62, 317.9, -4.79)]
       baryons among its hadrons: [1114, -3112, 2212]

Each junction string has at least one beam-remnant end (status 63) and makes two baryons and one antibaryon (net +1).

### Step 2: the breaks, the species, the regions (`species05.py`, `baryons.py`, `lund.py`, both ledgers)

The parameters: the table of step 2 above. Derived: a hadron gets two kicks, <pT^2> = 2 sigma^2 (`Fragmentation.xml`
lines 263-270: "a normal hadron receives pT contributions for two string breakings"), r.m.s. sqrt(2) x 0.335 = 0.47 GeV.
A break makes only d, u, s quarks: `StringFlav::pickLightQ` (`$PYTHIA8DATA/../../../include/Pythia8/FragmentationFlavZpT.h`,
lines 114-118, "Pick a light d, u or s quark according to fixed ratios"). `Tunes.xml` line 251: option 7 of `Tune:ee`,
"the Monash 2013 tune by Peter Skands at al. to both e+e- and pp/pbarp data".

`lund.py` output:

    light, mT = 0.5 GeV  : peak 0.208 mean 0.395
    B, mT = mB = 5.279, Bowler rb b mb^2 = 19.31 : peak 0.930 mean 0.888
    B without Bowler                : peak 0.975 mean 0.947

`species05.py` output:

    status 62: n=156 E=11817.0 pt=474.7 summass=26.34
    status 63: n=13 E=1783.0 pt=6.5 summass=4.46
    status 62 masses: b quarks 9.60, 39 other quarks 16.74
      pi+-       86
      pi0        46
      rho+-      34
      rho0       25
      K+-        22
      omega      18
      K0         17
      eta        14
      n          10
      p           9
      K*0         9
      K*+-        8
      eta'        3
      Lambda      3
      Sigma-      2
      Delta0      2
      Delta-      2
      Sigma*0     2
      B+-         1
      D0          1
      D*+-        1
      B*+-        1
      Sigma*+     1
      Sigma*-     1
      Delta++     1
      Sigma0      1
      pion                      132  E=  2736.5 pT=  108.5
      light meson resonance      94  E=  3169.2 pT=   99.0
      kaon                       39  E=  1173.6 pT=   39.0
      nucleon                    19  E=  2888.6 pT=   18.0
      K*                         17  E=   414.8 pT=   13.1
      other light baryon         15  E=   523.8 pT=   15.7
      bottom hadron               2  E=  2657.3 pT=  208.5
      charm hadron                2  E=    36.2 pT=    3.9
    pT bins: [(0, 0.5, 124), (0.5, 1, 102), (1, 2, 64), (2, 5, 22), (5, 10, 6), (10, 20, 0), (20, 50, 0), (50, 200, 2)]
    charm pdg -421 pt 2.045 eta -2.782
    charm pdg 413 pt 1.885 eta -3.023

`baryons.py` output:

    baryons 18 antibaryons 16 net 2
    charge sum 2.0
    kaons + K*: 56

Totals of the .tex: mesons 132 + 94 + 39 + 17 + 2 + 2 = 286, baryons 19 + 15 = 34 (18 baryons, 16 antibaryons); "other
light baryons" = Lambda 3, Sigma (Sigma-, Sigma0) 3, Sigma* 4, Delta 5. Strangeness: 0.217 / 2.217 = 9.8% per break;
1 - (1 - 0.098)^2 = 0.186 = 19% of the mesons expected; 56 / 286 = 19.6% = 20% found. Vectors: 0.5 / 1.5 = 33% expected;
rho and omega 34 + 25 + 18 = 77 of the 226 light mesons without open strangeness (pi 132, eta 14, eta' 3, rho 59,
omega 18): 77 / 226 = 34%. pT < 0.5 GeV: 124; < 1 GeV: 124 + 102 = 226; > 5 GeV: 6 + 2 = 8; > 10 GeV: 2. The two charm
hadrons: their mothers include a c and a cbar quark of status 71 (`check05.py`, the heavy lines). The scalar sum pT 481.2
-> 505.7 GeV: +24.5 GeV; +151 particles; 24.5 / 151 = 0.16 GeV per added particle.

Energy and mass: max |dE| over the 26 strings 0.39 MeV (`check05.py`), quoted as < 0.4 MeV; sum of masses of the parton
level 9.60 (two b) + 16.74 (39 other quarks) + 4.46 (13 remnants) = 30.80 GeV, of the hadrons 176.72 GeV
(`check05.py`), difference 145.9 = 146 GeV. `stopMass`: `Fragmentation.xml` lines 340-344 ("W_min = m_q1 + m_q2 +
stopMass"). `Check:epTolErr = 0.01` (`Pythia8CommonSettings_cfi.py` line 7; settings table `Check:epTolErr | 0.0100000 |
1.0000e-04`); `ErrorChecks.xml` lines 83-87: "as a fraction of the initial energy, above which the event is counted as
aborted"; the error statistics of the log list no `Pythia::check` error.

The regions (table 5.2): `ledger_04_MPI.txt` above and `ledger_05_Had.txt`:

    == genLedger step1_GEN_05_Had.root event 1:1:1: 1230 particles in genParticles
    record by status group:
      hard process (21-29)            4
      MPI (31-39)                   124
      ISR (41-49)                   190
      FSR (51-59)                   192
      beam remnants (61-69)         233
      strings (71-79)               165
      final state (status 1)        320
    hard process: incoming pdg -2 (E=14.8 GeV, x=0.0022) + pdg 2 (E=2652.9 GeV, x=0.3901) -> sqrt(s_hat) = 396.1 GeV
      outgoing pdg -5: pT=113.2 eta=-3.75 phi=0.99 E=2415.7 GeV
      outgoing pdg 5: pT=113.2 eta=-1.44 phi=-2.15 E=252.1 GeV
    final state (status 1): n=320 sumE=13600.0 GeV sumPt=505.7 GeV
      by kind                 n    E[GeV]  pT[GeV]
      charged hadron        169    8863.8    355.0
      neutral hadron        151    4736.2    150.7
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5             141     684.6    259.9      0.0
      2.5-3.0                30     196.8     24.6      0.0
      3.0-5.2                94    4897.9    192.4      0.0
      5.2-5.5                15     810.7      7.9      0.0
      >5.5                   40    7010.1     20.9      0.0
      visible (|eta|<5.2, no neutrinos): n=265 E=5779.2 GeV pT=476.9 GeV; neutrinos: n=0 E=0.0 GeV pT=0.0 GeV
      cone Delta R < 0.4 around the last copy of each outgoing parton (status 1, no neutrinos):
        bbar axis [964] status 71 pT=116.4 eta=-3.75 phi=1.01: n=2 E=2465.3 GeV vector pT=116.0 GeV scalar pT=116.0 GeV
             members (pdg pT dR): 523 114.2 0.00, -323 1.8 0.18
        b    axis [824] status 71 pT=91.7 eta=-1.57 phi=-2.08: n=9 E=290.6 GeV vector pT=114.4 GeV scalar pT=114.7 GeV
             members (pdg pT dR): -521 94.3 0.01, 111 7.2 0.08, 111 6.5 0.15, 111 2.8 0.27, 111 2.0 0.36, 311 0.9 0.25, 111 0.5 0.26, -313 0.3 0.40, -211 0.1 0.28

Differences quoted in the text: |eta| > 5.5: 7010.1 - 7614.7 = -604.6 GeV; 5.2-5.5: 810.7 - 245.3 = +565.4 GeV, 15
hadrons instead of 3 partons; |eta| < 2.5: +61 particles, 684.6 - 642.1 = +42.5 GeV; visible 5740.0 -> 5779.2 GeV
(+39.2 GeV, 0.7%); 46 pi0 (`species05.py`).

### Step 3: the b hadrons and the cones (`bstrings05.py`, `cones0506.py`, `mothers06.py`, `lund.py`)

`bstrings05.py` output:

    quark [824] pdg 5 pt 91.744 E 230.04 | string partons [5, 21, 21, 21, -3] M 12.8 E 285.1
       hadron [829] pdg   -521 pt  94.279 E   235.85 eta -1.567  x_E 1.025
       hadron [830] pdg    111 pt   7.166 E    19.20 eta -1.642  x_E 0.083
       hadron [831] pdg    211 pt   2.389 E     4.15 eta -1.150  x_E 0.018
       hadron [832] pdg    111 pt   6.549 E    17.25 eta -1.624  x_E 0.075
       hadron [833] pdg    111 pt   2.835 E     6.16 eta -1.411  x_E 0.027
       hadron [834] pdg    311 pt   0.906 E     2.48 eta -1.642  x_E 0.011
    quark [964] pdg -5 pt 116.356 E 2469.92 | string partons [1, -5] M 99.6 E 2471.2
       hadron [965] pdg   -211 pt   0.955 E     1.22 eta  0.711  x_E 0.000
       hadron [966] pdg    321 pt   0.518 E     4.62 eta -2.872  x_E 0.002
       hadron [967] pdg   -323 pt   1.823 E    43.91 eta -3.874  x_E 0.018
       hadron [968] pdg    523 pt 114.174 E  2421.40 eta -3.747  x_E 0.980

Derived: x_E(B-) = 235.85 / 230.04 = 1.025; E(B-) / E(b string) = 235.85 / 285.1 = 0.827 = 83%; x_E(B*+) = 2421.40 /
2469.92 = 0.980; the three light hadrons of the bbar string 1.22 + 4.62 + 43.91 = 49.75 = 50 GeV; the five of the b string
pT 0.906 to 7.166 GeV. Delta R to the quark 0.00887 and 0.00135 (analyzer log, stage 4). pT: 94.2789 - 91.7437 = +2.54,
114.174 - 116.356 = -2.18; |pT(b) + pT(bbar)| 25.0768 -> 20.302 GeV. m_B^2 = 5.279^2 = 27.87 GeV^2 (the B- mass of
the file, `bmass.py` below); b m_B^2 = 0.98 x 27.87 = 27.3; r_b b m_b^2 = 0.855 x 0.98 x 4.8^2 = 19.31; m_b = 4.8 GeV
(`m3Hat = 4.800e+00` of the hard process in the log). Peak and mean: `lund.py` above. Vector fraction for b mesons
2.2 / 3.2 = 69%, for light mesons 0.5 / 1.5 = 33%. Bowler factor: `Fragmentation.xml` lines 116-131.

`cones0506.py` output (05):

    b hadron -521 status 1 mothers [(5, 71), (21, 71), (21, 71), (21, 71), (-3, 71)]
    b [ 829] pdg   -521 pt  94.279 dR 0.000 product
    b [ 830] pdg    111 pt   7.166 dR 0.076
    b [ 832] pdg    111 pt   6.549 dR 0.154
    b [ 834] pdg    311 pt   0.906 dR 0.244
    b [ 833] pdg    111 pt   2.835 dR 0.260
    b [1147] pdg    111 pt   0.497 dR 0.270
    b [ 804] pdg   -211 pt   0.099 dR 0.285
    b [1131] pdg    111 pt   1.975 dR 0.362
    b [ 959] pdg   -313 pt   0.348 dR 0.389
    b [ 831] pdg    211 pt   2.389 dR 0.418
    b [ 940] pdg   -321 pt   0.943 dR 0.438
    b [ 852] pdg   -311 pt   0.749 dR 0.448
    b [1129] pdg  -2212 pt   5.303 dR 0.453
    b [ 879] pdg    213 pt   2.394 dR 0.456
    b [1130] pdg    113 pt   1.357 dR 0.480
    b [1145] pdg   -211 pt   0.964 dR 0.494
    b [1146] pdg   2224 pt   2.795 dR 0.508
    b [1127] pdg    111 pt   0.970 dR 0.520
    b [ 962] pdg   -211 pt   0.864 dR 0.574
    b [1107] pdg    211 pt   0.741 dR 0.587
    b [ 878] pdg    221 pt   0.860 dR 0.600
    bbar hadron 523 status 1 mothers [(1, 71), (-5, 71)]
    bbar [ 968] pdg    523 pt 114.174 dR 0.000 product
    bbar [ 967] pdg   -323 pt   1.823 dR 0.178
    bbar [1216] pdg    211 pt   1.981 dR 0.521
    bbar [1212] pdg    113 pt   1.169 dR 0.554
    bbar [1214] pdg   -213 pt   0.756 dR 0.560

The cones (the stage-4 cone line of the analyzer log and the cone lines of the two ledgers): b cone 9 partons, 325.3 GeV,
vector pT 127.3 GeV -> 9 hadrons, 290.6 GeV, 114.4 GeV (-12.8 GeV of pT); bbar cone 2 partons, 117.1 GeV -> 2 hadrons,
116.0 GeV (-1.1 GeV). The eight light hadrons in the B- cone: 7.17 + 6.55 + 2.83 + 1.98 + 0.91 + 0.50 + 0.35 + 0.10 =
20.4 GeV (five pi0 7.2, 6.5, 2.8, 2.0, 0.5; a K0, a K*bar0, a pi-). Just outside: pbar 5.30 at 0.453, Delta++ 2.80 at
0.508, rho+ 2.39 at 0.456, pi+ 2.39 at 0.418 (index 831, a hadron of the b string, `bstrings05.py`): 5.30 + 2.80 + 2.39
+ 2.39 = 12.9 GeV, about the 12.8 GeV the cone lost. The display (figure 5.3): `genPartAnalyzer_05_Had.pdf`, header "320
particles drawn ..., 25 with |eta| > 6 drawn on the border", the inset "+4 more".

`mothers06.py` output (the file of chapter 06):

    829 -521 status 2 pt 94.279 mothers [(5, 71), (21, 71), (21, 71), (21, 71), (-3, 71)]
    968 523 status 2 pt 114.174 mothers [(1, 71), (-5, 71)]

`bmass.py` output (the masses and rapidities of the two b hadrons; the rapidity of the B*+ is quoted in the red box of
step 3):

    829 -521 m 5.279 E 235.85 pt 94.279 eta -1.567 y -1.566
    968 523 m 5.325 E 2421.40 pt 114.174 eta -3.747 y -3.746

### The release files of the yellow and red boxes (`$CMSSW_RELEASE_BASE/src`, CMSSW_15_0_5)

Everything below was read in the release CMSSW_15_0_5 (`$CMSSW_RELEASE_BASE/src` =
`/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/cmssw/CMSSW_15_0_5/src`), its externals (`config/toolbox/el9_amd64_gcc12/tools/selected/`:
`pythia8.xml` version `311-62f197bacb831a8defc23e576ff6b2ab`, `herwig7.xml` version `7.2.2-574799262b99269d60b48d6a114feb6d`;
`$PYTHIA8DATA` = `/cvmfs/cms.cern.ch/el9_amd64_gcc12/external/pythia8/311-62f197bacb831a8defc23e576ff6b2ab/share/Pythia8/xmldoc`),
not in the CMSSW development branch (Rule D6). The greps were bounded to the package directories named (checked
2026-12-13).

Step 1, red (colour reconnection is extrapolated, not tuned, to 14 TeV):

- `Configuration/Generator/python/MCTunes2017/PythiaCP5Settings_cfi.py` and `MCTunesRun3ECM13p6TeV/PythiaCP5Settings_cfi.py`:
  both `ColourReconnection:range=5.176`; the two files differ only in `SigmaTotal:sigmaEl` (21.89 / 22.08) and
  `SigmaTotal:sigmaTot` (100.309 / 101.037) (see `chapter_01_ME.md`).
- `ColourReconnection.xml` line 110 ("in such a way as to give the smallest total string length"), lines 115-120 (the
  merging probability `pT0_Rec^2 / (pT0_Rec^2 + pT^2)`, line 118, "where pT0_Rec is range times pT0, the latter being
  the same energy-dependent dampening parameter as used for MPIs"), line 67 (`mode`: 0 "The MPI-based original Pythia 8
  scheme", 1 "The new more QCD based scheme", 2 "The new gluon-move model"), line 124 (`range` default 1.8). The QCD
  colour rules and junctions of mode 1: lines 36-41 of the introduction. pT0 = 1.41 x (13600/7000)^0.03344 = 1.4417 GeV
  and 1.41 x (14000/7000)^0.03344 = 1.4431 GeV (`chapter_01_ME.md`); x 5.176 = 7.462 and 7.469 GeV.
- The alternative CR tunes: `MCTunes2017/PythiaCP5CR1TuneSettings_cfi.py` (line 14 `ColourReconnection:mode=1`),
  `MCTunes2017/PythiaCP5CR2TuneSettings_cfi.py` (`mode=2`), `MCTunesRun3ECM13p6TeV/PythiaCP5CR1Settings_cfi.py`,
  `MCTunesRun3ECM13p6TeV/PythiaCP5CR2Settings_cfi.py`.
  `grep -rln "CP5CR1\|CP5CR2\|CP5TuneUp\|CP5TuneDown" Configuration/Generator/python Configuration/PyReleaseValidation/python`
  returns only the six tune files themselves (the four CR files and `PythiaCP5TuneUpSettings_cfi.py`,
  `PythiaCP5TuneDownSettings_cfi.py`): no fragment and no workflow imports them.
- Pythia 8.311 headers (`.../pythia8/311-.../include/Pythia8/`): `PartonLevel.h` line 201 `ColRecPtr colourReconnectionPtr{}`;
  `BeamRemnants.h` lines 45, 49, 84 (the CR pointer of the beam remnants).

Step 2, red (the same e+e- strings everywhere):

- `grep -rln 'StringZ\|rFactB\|StringPT\|StringFlav' Configuration/Generator/python`: `MCTunes2017/PythiaCP5CR1TuneSettings_cfi.py`,
  `MCTunesRun3ECM13p6TeV/PythiaCP5CR1Settings_cfi.py`, `UpsMM_8TeV_TuneCUETP8M1_cfi.py`. CR1 lines 19-22:
  `StringZ:aLund=0.38`, `StringZ:bLund=0.64`, `StringFlav:probQQtoQ=0.078`, `StringFlav:probStoUD=0.2`.
  `UpsMM_8TeV_TuneCUETP8M1_cfi.py` (`comEnergy = 8000.0`) lines 19-23: `StringFlav:mesonBvector = 3.000` with the comment
  "relative production vector/pseudoscalar for charm mesons - needs work", and four `mesonBL1...` values.
- `Pythia8CommonSettings_cfi.py` (lines 5-12, 8 settings) and `MCTunes2017/PythiaCP5Settings_cfi.py` (21 settings,
  `Tune:pp 14` line 5, `Tune:ee 7` line 6) have no string parameter; `Pythia8CUEP8M1Settings_cfi.py` lines 5-6:
  `Tune:pp 14`, `Tune:ee 7`. The 14 TeV Phase-2 fragments and their tune blocks: `chapter_01_ME.md` (52 fragments with
  `14TeV` in `upgradeFragments`, 37 CP5, 12 CUETP8M1, 2 Pythia6, 1 ExHuME).
- `Configuration/PyReleaseValidation/python/relval_steps.py` line 4617: `'--pileup':'AVE_200_BX_25ns','--pileup_input':'das:/RelValMinBias_14TeV/%s/GEN-SIM'`.
- The forward region of the event: `ledger_05_Had.txt`, `3.0-5.2  94  4897.9`.

Step 2, red (no second hadronisation model in the Phase-2 workflows):

- `herwig7.xml` of the toolbox: version 7.2.2; `/cvmfs/cms.cern.ch/el9_amd64_gcc12/external/herwig7/7.2.2-574799262b99269d60b48d6a114feb6d/share/Herwig/defaults/Hadronization.in`
  line 21: `create Herwig::ClusterHadronizationHandler ClusterHadHandler`; the tune
  `Configuration/Generator/python/Herwig7Settings/Herwig7CH3TuneSettings_cfi.py`.
- `relval_steps.py` line 1708 `steps['QCD_Pt-30_13TeV_aMCatNLO_herwig7']=genvalid(...)`, lines 1910-1913
  `TTbar_13TeV_Pow_herwig7`, `DYToLL012Jets_5FS_TuneCH3_13TeV_amcatnloFxFx_herwig7`,
  `DYToLL01234Jets_5FS_TuneCH3_13TeV_madgraphMLM_herwig7`, `DY_TuneCH3_13TeV_herwig_madgraph_matchbox`, all `genvalid`.
- `grep -ci herwig Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`: 0 (`upgradeFragments` starts at
  line 3255).

Step 3, yellow (the first mother of a hadron is not its quark):

- `PhysicsTools/HepMCCandAlgos/plugins/GenParticleProducer.cc` lines 345-362, `fillDaughters`: for every particle,
  `productionVertex->particles_in` are looped over (lines 351-355) and each is added with
  `cands[index].addMother(GenParticleRef(ref, m))` (line 359), in the order of the HepMC vertex.
- Our file: `check05.py` (the heavy lines and "primary hadrons by number of mothers", "mother(0) kind") and `mothers06.py`
  above: B- mothers [5, 21, 21, 21, -3], B*+ mothers [1, -5] (mother(0) a d quark), Dbar0 mother(0) an s quark (pdg 3);
  114 hadrons with 2 mothers, the 42 hadrons of the longest string with 20; 22 hadrons with a gluon as mother(0); the
  same mothers, status 2, in the file of chapter 06.
- `plugins/GenPartAnalyzer.cc` lines 616-650 (our analyzer matches by Delta R and b content, not by the mothers).

Step 3, red (no b-fragmentation uncertainty):

- `StringZ:rFactB` default 0.855 (`Fragmentation.xml` line 129); not in any file of `Configuration/Generator/python`
  (the `grep` of step 2 above: only CR1, which sets `aLund` and `bLund`, and the 8 TeV Upsilon fragment, which sets
  `mesonB...`). `MCTunes2017/PythiaCP5TuneUpSettings_cfi.py`: `pT0Ref=1.407`, `coreRadius=0.6671`,
  `coreFraction=0.4281`, `ColourReconnection:range=4.881`; `PythiaCP5TuneDownSettings_cfi.py`: `pT0Ref=1.46`,
  `coreRadius=0.6879`, `coreFraction=0.7253`, `ColourReconnection:range=4.691` (no string parameter).
- `HadronizationVariations.xml` line 8 ("This feature is still experimental and is under active development"), line 25
  (`VariationFrag:List`), lines 47-57 (`frag:aLund` 47, `frag:bLund` 50, `frag:rFactC` 53, `frag:rFactB` 55, `frag:ptSigma` 57).
  `grep -rln VariationFrag Configuration/Generator/python GeneratorInterface/Pythia8Interface`: nothing.
- `Validation/RecoTrack/python/TrackingParticleSelectionsForEfficiency_cff.py` lines 12 and 16 (`minRapidity = -2.5`,
  `maxRapidity = 2.5`), lines 34-35 (`_modifyForPhase2Efficiency`: `-3.5`, `3.5`, "within efficient eta range in phase-2").

### Moved, condensed or dropped from V1

- V1 "Open problems for Phase-2", three paragraphs, became the four red boxes: (1) "The hadronisation of CP5 is Pythia8 as
  delivered" -> the parameter facts moved into step 2 (text and the table above) and the red boxes of step 2 (the same
  strings everywhere) and step 3 (rFactB); the "since when" remark (no history on cvmfs) was dropped; (2) "Hadronisation
  does not know the collider energy" -> the red boxes of steps 1 (CR at 14 TeV) and 2 (the 14 TeV fragments and PU 200,
  their counts now a pointer to `chapter_01_ME.md`); (3) "What the Phase-2 JEC will need": (i) Herwig7 -> red box 2 of
  step 2, (ii) b fragmentation and the tracking region -> red box of step 3, (iii) the forward region and `hf.xml` of D110 ->
  one clause of red box 1 of step 2 (the D110 geometry file list was dropped: it is a detector fact, for the chapters of
  the detector).
- V1 "Ledger and display": the region, charge and mass rows -> table 5.2 and step 2; the b, bbar and cone rows -> step 3;
  the display -> figure 5.3 of step 3. The plain-words box "What a detector will see of this stage" became the last
  sentences of "Where the hadrons go".
- Corrected: V1 said that the Bowler term makes small z impossible; the scan (`lund.py`) shows that the mass term does,
  and that the Bowler factor softens the function (peak 0.975 -> 0.93). V1 said that colour reconnection happens before
  the strings in this chapter; it is done by the parton level of Pythia8 (the headers above), so it is already in the
  event of chapter 04.
- Not a box: `Check:epTolErr = 0.01` (1% of the collision energy, 136 GeV) is quoted in the text of step 2 only; the V1
  open problems of chapters 02 and 06 discuss the common settings, where it belongs.
