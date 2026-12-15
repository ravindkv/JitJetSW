# [E0] Chapter 02, PS: technical companion

The technical companion of `doc/chapter/chapter_02_PS.tex` (Rule C of `ConstitutionV2.txt`): the overview of the chapter
and how to run it, then one section per step of the .tex with the Pythia8 parts and plugins, the commands and our
analysis code, the content of the output file, and every number the chapter quotes, copied from `test/02_PS/out/` (and
from `test/01_ME/out/`, `test/04_MPI/out/` for the comparisons). All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

Only what is new compared with chapter 01 is explained here. The `cmsDriver.py` arguments, the fragment and its
symlink, the walk-through of the generated configuration, `jitjet_common.sh`, the GenPartAnalyzer, `genLedger.py` and
the cross-section job `gen_xsec` are explained in `chapter_01_ME.md`.

## Overview

The chapter is chapter 01 with two Pythia8 switches turned on, `PartonLevel:ISR = on` and `PartonLevel:FSR = on`. One
`cmsDriver.py` command writes the GEN configuration, one `cmsRun` job makes the event, and the analyzer and the ledger
read it, as in chapter 01. The 1000-event job of chapter 01 is run again with the settings of this chapter and, new
here, keeps its events in a file, from which `genShowerStats.py` counts the branchings of every shower.

```mermaid
flowchart LR
  frag["BBbar_14TeV_TuneCP5_cfi.py<br/>generator fragment"] --> drv["cmsDriver.py -s GEN<br/>PartonLevel:ISR = on, FSR = on"]
  drv --> cfg["step1_GEN_02_PS_cfg.py<br/>1 event"]
  drv --> xcfg["xsec_GEN_02_PS_cfg.py<br/>1000 events, kept (XSEC_FILE=1)"]
  subgraph job["cmsRun step1_GEN_02_PS_cfg.py, process GEN"]
    gen["generator<br/>Pythia8ConcurrentGeneratorFilter<br/>hard process + ISR + FSR + remnants<br/>steps 1-4"] --> vtx["VtxSmeared<br/>BetafuncEvtVtxGenerator"]
    vtx --> sm["generatorSmeared<br/>34 particles"]
    sm --> gp["genParticles<br/>34 entries"]
    gp --> jets["ak4/ak8GenJets, NoNu<br/>parton jets, step 4"]
  end
  cfg --> job
  job --> root[("step1_GEN_02_PS.root")]
  root --> ana["GenPartAnalyzer<br/>drawStages=2, coneR=0.4"] --> pdf["genPartAnalyzer_02_PS.pdf<br/>the display, step 3"]
  root --> led["genLedger.py"] --> txt["ledger_02_PS.txt<br/>steps 3 and 4"]
  xcfg --> xroot[("xsec_GEN_02_PS.root<br/>xsec_GEN_02_PS.log: sigma")]
  xroot --> st["genShowerStats.py<br/>new"] --> stxt["showerStats_02_PS.txt<br/>steps 2 and 3"]
```

### How to run

    ./02_PS/run_02_PS.sh                     # the whole chapter: config, cmsRun, analyzer, ledger, 1000 events, shower statistics
    RUN=0 ./02_PS/run_02_PS.sh               # only write the two configurations
    ANALYZE=0 ./02_PS/run_02_PS.sh           # generate, no analyzer / ledger / shower statistics
    CONE_R=0 ./02_PS/run_02_PS.sh            # the display without the cones
    XSEC_EVENTS=10000 ./02_PS/run_02_PS.sh   # the statistics job with 10000 events instead of 1000

The script sets `CHAPTER=02_PS`, sources `common/jitjet_common.sh` (`jitjet_init`, `jitjet_build`: chapter_01_ME.md)
and calls three things; only the parts marked new differ from chapter 01:

```bash
#                                             ISR FSR MPI Had Decay maxStage
DRAW_STAGES=2 CONE_R=${CONE_R:-0.4} gen_stage on  on  off off off  2 "the parton shower (ISR + FSR)"
XSEC_FILE=1 gen_xsec                          on  on  off off off
python3 "$COMMON/genShowerStats.py" "$OUT/xsec_GEN_02_PS.root" --event 1:1:1 > "$OUT/showerStats_02_PS.txt"
```

- `gen_stage on on off off off 2 ...`: the GEN job with ISR and FSR on, then the GenPartAnalyzer and `genLedger.py`.
  New: `DRAW_STAGES=2` (only the page of stage 2, the shower, is drawn; stage 1 is the page of chapter 01 and is still
  analysed in the log) and `CONE_R=0.4` (the cones on the page, step 3).
- `XSEC_FILE=1 gen_xsec on on off off off`: new, the 1000 events are kept in `02_PS/out/xsec_GEN_02_PS.root`
  (`--fileout` instead of `--no_output`, step 2).
- `genShowerStats.py`: new, step 2.

### The commands

The two `cmsDriver.py` commands (the headers of `02_PS/step1_GEN_02_PS_cfg.py` and `02_PS/xsec_GEN_02_PS_cfg.py`; the
script passes the `--python_filename` as an absolute path):

    cmsDriver.py Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py \
      --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic \
      -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_02_PS.root \
      --customise_commands "process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 100', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = off', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off'])" \
      --python_filename 02_PS/step1_GEN_02_PS_cfg.py --no_exec
    cmsDriver.py Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py \
      --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic \
      -n 1000 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:xsec_GEN_02_PS.root \
      --customise_commands "<the same two statements>" \
      --python_filename 02_PS/xsec_GEN_02_PS_cfg.py --no_exec

Every argument is the one of chapter 01 (chapter_01_ME.md: `-s GEN`, `--beamspot`, `--conditions`, `--era`,
`--geometry`, `--datatier`, `--eventcontent`, `--fileout`, `--customise_commands`, `-n`, `--python_filename`,
`--no_exec`); the new values are `'PartonLevel:ISR = on'`, `'PartonLevel:FSR = on'` (step 1) and `--fileout
file:xsec_GEN_02_PS.root` instead of `--no_output` (step 2). `diff 01_ME/step1_GEN_01_ME_cfg.py
02_PS/step1_GEN_02_PS_cfg.py` shows only these two switches and the file names. The jobs and the analysis:

    cd 02_PS/out
    cmsRun ../step1_GEN_02_PS_cfg.py > step1_GEN_02_PS.log 2>&1        # about 10 s
    cmsRun ../xsec_GEN_02_PS_cfg.py > xsec_GEN_02_PS.log 2>&1          # 1000 events, about 1 min
    cmsRun ../../common/genPartAnalyzer_cfg.py inputFiles=file:$PWD/step1_GEN_02_PS.root outputFile=genPartAnalyzer_02_PS.root \
        maxEvents=1 eventsToProcess=1:1:1 maxStage=2 drawStages=2 pdfFile=genPartAnalyzer_02_PS.pdf \
        sampleLabel="chapter 02_PS: the parton shower (ISR + FSR)|ISR on, FSR on, MPI off|Hadronize off, Decay off|pTHatMin 100 GeV, 13.6 TeV" \
        coneR=0.4 > genPartAnalyzer_02_PS.log 2>&1
    python3 ../../common/genLedger.py step1_GEN_02_PS.root --event 1:1:1 > ledger_02_PS.txt 2> ledger_02_PS.log
    python3 ../../common/genShowerStats.py xsec_GEN_02_PS.root --event 1:1:1 > showerStats_02_PS.txt 2> showerStats_02_PS.log
    cd ../..

| file in `02_PS/out/` | produced by | content |
|---|---|---|
| `step1_GEN_02_PS.root`, `.log`, `_cfg.driver.log` | cmsRun, cmsDriver.py | the event (34 entries in `genParticles`), the Pythia8 log (settings table, Info listing, warning) |
| `xsec_GEN_02_PS.root`, `.log`, `_cfg.driver.log` | cmsRun, cmsDriver.py | 1000 events of the same settings and seeds (the first is the event of the book), the cross section |
| `genPartAnalyzer_02_PS.pdf` | GenPartAnalyzer | 1 page: the eta-phi display after the shower with the cones and the inset (figure 2.3, vector PDF) |
| `genPartAnalyzer_02_PS.root`, `.log` | GenPartAnalyzer | the TH2s of the stages; the b / bbar / net lines and the cone lines of stages 1 and 2 |
| `ledger_02_PS.txt`, `.log` | `genLedger.py` | the record by status group, the final state by region, the cones (steps 3 and 4) |
| `showerStats_02_PS.txt`, `.log` | `genShowerStats.py` | the branchings of the 1000 showers (steps 2 and 3) |

## Step 1: the shower evolution, its coupling and its cut-offs

```mermaid
flowchart LR
  cp5["pythia8CP5Settings<br/>Time/SpaceShower:alphaSvalue = 0.118<br/>alphaSorder = 2"] --> set
  sw["processParameters<br/>PartonLevel:ISR = on<br/>PartonLevel:FSR = on"] --> set
  def["Pythia8 defaults<br/>TimeShower:pTmin = 0.5<br/>SpaceShower:pT0Ref = 2.0, pTmin = 0.2"] --> set
  set["Pythia8 Settings"] --> pl["PartonLevel<br/>interleaved pT-ordered evolution"]
  hard["hard process<br/>Q = 113.3 GeV, factorisation scale"] --> pl
  pl --> isr["SimpleSpaceShower<br/>ISR, step 2"]
  pl --> fsr["SimpleTimeShower<br/>FSR, step 3<br/>pTmin raised to 0.611 at init"]
```

### The commands

| setting | meaning |
|---|---|
| `'PartonLevel:ISR = on'`, `'PartonLevel:FSR = on'` in `--customise_commands` | the two switches of the chapter (off in 01). `on` is the Pythia8 default, so neither appears in the "changes only" settings table of `step1_GEN_02_PS.log`, where the `off` of chapter 01 did appear |

The shower settings that matter (table 2.1) are not set by the script: the coupling comes from CP5, the rest are Pythia8
defaults. They can be read from the log and the Pythia8 documentation of the release:

    grep -n 'Shower\|Max pT scale\|Number of MPI' 02_PS/out/step1_GEN_02_PS.log
    grep -n 'name="TimeShower:pTmin"\|name="TimeShower:pTmaxMatch"' $PYTHIA8DATA/TimelikeShowers.xml
    grep -n 'name="SpaceShower:pT0Ref"\|name="SpaceShower:ecmPow"\|name="SpaceShower:pTmin"\|name="SpaceShower:pTmaxMatch"' $PYTHIA8DATA/SpacelikeShowers.xml
    grep -n 'name="PartonShowers:model"' $PYTHIA8DATA/PartonShowers.xml

### Our analysis code

None new.

## Step 2: the initial-state radiation, switched on and silent

```mermaid
flowchart LR
  in["incoming u-bar, u<br/>x1 = 0.0022, x2 = 0.390<br/>at Q = 113.3 GeV"] --> ss["SimpleSpaceShower<br/>backwards evolution<br/>damping pT0 = 2.0 GeV"]
  lha["LHAPDF 6.4.0<br/>NNPDF31_nnlo_as_0118<br/>PDF ratios"] --> ss
  ss -- "none in our event" --> st["status 41 incoming<br/>status 43 outgoing"]
  x["xsec_GEN_02_PS.root<br/>1000 events"] --> gs["genShowerStats.py<br/>FWLite"] --> out["showerStats_02_PS.txt"]
```

### The commands

| argument | meaning |
|---|---|
| `--fileout file:xsec_GEN_02_PS.root` (`XSEC_FILE=1` of `gen_xsec`) | the 1000-event job of chapter 01 keeps its events (10.9 MB) instead of `--no_output`, so that the showers of many events can be counted; the first event is the event of the book (same seeds) |

### Our analysis code

`common/genShowerStats.py` (FWLite, no `cmsRun`), new in this chapter:

    python3 common/genShowerStats.py 02_PS/out/xsec_GEN_02_PS.root --event 1:1:1

It reads `genParticles` of every event and counts, from the Pythia8 status codes:

- the ISR branchings: the entries with status 43 (one outgoing parton per initial-state branching);
- the FSR branchings: half the entries with status 51 (each final-state branching writes its two daughters with 51),
  including the FSR of the partons emitted by the ISR;
- the emissions of the b and of the bbar of the hard process: the branchings in which the quark or one of its copies has
  two status-51 daughters, one of the same flavour (`b -> b g`).

It prints the mean, the distribution and the number of events with none of each, the list of events without ISR, the
values of the event of the book, and the fraction of events without ISR in bins of the larger (`xmax`) and of the
smaller (`xmin`) momentum fraction of the incoming partons (`showerStats_02_PS.txt`, in full under "The numbers").

## Step 3: the final-state radiation of the b quark

```mermaid
flowchart LR
  hard["outgoing b, bbar<br/>status 23"] --> dip["colour dipoles<br/>b - incoming u (colour 102)<br/>bbar - incoming u-bar (101)"]
  dip --> ts["SimpleTimeShower<br/>FSR, cut-off 0.611 GeV"]
  ts --> s51["status 51<br/>produced by a branching"]
  ts --> s52["status 52 / 53<br/>recoiler copies"]
  s51 --> gp["genParticles"]
  s52 --> gp
  gp --> ana["GenPartAnalyzer<br/>drawStages=2, coneR=0.4, inset"]
  gp --> fw["FWLite snippet<br/>table 2.2, the b system"]
```

### The commands

None new (the FSR switch is the one of step 1).

### Our analysis code

The GenPartAnalyzer (`plugins/GenPartAnalyzer.cc`, chapter_01_ME.md) with two options used here for the first time:

| option | meaning |
|---|---|
| `drawStages=2` (`DRAW_STAGES` of `gen_part_pages`) | only the page of stage 2 (the shower) goes into the PDF; every stage up to `maxStage=2` is still analysed and printed in the log |
| `coneR=0.4` (`CONE_R`; default 0, off) | every page draws the cone Delta R < 0.4 around the b and the bbar system (all particles alive at the stage except neutrinos within 0.4 of the system direction): a dashed circle with its pT and n, the n and pT appended to the b / bbar header lines, and a log line `cone dR<0.4 (stage N) | around b: n=... pt=... members [idx]pdg:pt:dR = ...` per stage. The fuller cone (here the b cone, six partons) is drawn again in an inset placed in the corner of the frame that covers the fewest particles and no cone (`GenPartAnalyzer::drawZoom`): +-0.5 around the axis, every particle with its name and pT in a column on the right; the main frame then does not write their labels |

The analyzer assigns the shower to stage 2 (status 41-49 and 51-59) and follows the last copy of the b (status 52,
index 20) and of the bbar (status 23, index 4: it did not radiate). The display is drawn at the end of the shower,
before the primordial kT; the ledger cones are of the status-1 copies (step 4).

The record and the numbers of table 2.2 and of "Where the momentum went" come from this FWLite snippet, run from `test/`
(its output is under "The numbers"):

    python3 - <<'EOF'
    import math
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events('02_PS/out/step1_GEN_02_PS.root'):
        ev.getByLabel('genParticles', h); ps = h.product(); break
    def key(p): return (p.pdgId(), p.status(), p.pt(), p.eta())
    index = {key(ps[i]): i for i in range(ps.size())}
    print('%3s %6s %4s %8s %7s %7s %9s  %s' % ('i', 'pdg', 'st', 'pT', 'eta', 'phi', 'E', 'mothers -> daughters'))
    for i in range(ps.size()):
        p = ps[i]
        moms = [index[key(p.mother(k))] for k in range(p.numberOfMothers())]
        daus = [index[key(p.daughter(k))] for k in range(p.numberOfDaughters())]
        print('%3d %6d %4d %8.3f %7.3f %7.3f %9.2f  %s -> %s' % (i, p.pdgId(), p.status(), p.pt(), p.eta() if p.pt() > 1e-6 else float('nan'), p.phi(), p.energy(), moms, daus))
    def p4(idx): return [sum(getattr(ps[i], c)() for i in idx) for c in ('px', 'py', 'pz', 'energy')]
    def mass(v): return math.sqrt(max(v[3]**2 - v[0]**2 - v[1]**2 - v[2]**2, 0.))
    def p3(v): return math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
    def dr(a, b):
        d = abs(a.phi() - b.phi()); d = 2*math.pi - d if d > math.pi else d
        return math.hypot(a.eta() - b.eta(), d)
    sysb = [24, 25, 26, 27, 28, 29]; v = p4(sysb)
    print('b system %s: vector pT=%.2f scalar pT=%.2f E=%.2f mass=%.2f' % (sysb, math.hypot(v[0], v[1]), sum(ps[i].pt() for i in sysb), v[3], mass(v)))
    for i in sysb[1:]: print('  idx %d pdg %d pT=%.2f dR(b)=%.3f' % (i, ps[i].pdgId(), ps[i].pt(), dr(ps[i], ps[24])))
    w = p4(sysb + [23]); print('b system + bbar vector pT = %.2f' % math.hypot(w[0], w[1]))
    print('incoming u: E %.2f -> %.2f -> %.2f, x %.5f -> %.5f' % (ps[3].energy(), ps[8].energy(), ps[11].energy(), ps[3].energy()/6800., ps[11].energy()/6800.))
    for r, d1, d2 in [(5, 6, 7), (7, 9, 10), (10, 12, 13), (14, 15, 16), (15, 18, 19)]:
        a, b, s = p4([d1]), p4([d2]), p4([d1, d2])
        cos = sum(a[k]*b[k] for k in range(3)) / p3(a) / p3(b)
        kt = math.sqrt(max(p3(a)**2 - (sum(a[k]*s[k] for k in range(3)) / p3(s))**2, 0.))
        print('branching %2d -> %2d, %2d: pT %.2f -> %.2f, %.2f |sum|=%.2f  z=%.3f angle=%.4f rad dR=%.3f m=%.2f rel.kT=%.2f'
              % (r, d1, d2, ps[r].pt(), ps[d1].pt(), ps[d2].pt(), math.hypot(s[0], s[1]), a[3]/s[3], math.acos(cos), dr(ps[d1], ps[d2]), mass(s), kt))
    b, g = ps[6], ps[7]; beta = p3(p4([6])) / b.energy(); cos = sum(p4([6])[k]*p4([7])[k] for k in range(3)) / p3(p4([6])) / p3(p4([7]))
    print('first branching: E_b=%.2f E_g=%.2f m_b^2=%.2f 2 E_b E_g (1 - beta_b cos) = %.2f -> m = %.2f' % (b.energy(), g.energy(), b.mass()**2, 2*b.energy()*g.energy()*(1 - beta*cos), math.sqrt(b.mass()**2 + 2*b.energy()*g.energy()*(1 - beta*cos))))
    print('E: hard b %.2f, shower copies [12,16,17,18,19,20] %.2f, status-1 b side %.2f' % (ps[5].energy(), p4([12, 16, 17, 18, 19, 20])[3], v[3]))
    shw = [12, 16, 17, 18, 19, 20]; u = p4(shw); u4 = p4(shw + [4]); r = p4([30, 31, 32, 33])
    print('shower copies %s: vector pT=%.2f, with the bbar (4): %.5f; status-1 remnants [30..33]: vector pT=%.2f' % (shw, math.hypot(u[0], u[1]), math.hypot(u4[0], u4[1]), math.hypot(r[0], r[1])))
    EOF

"rel.kT" is the transverse momentum of the first daughter relative to the direction of the two daughters together
(the same for the second daughter), in the laboratory; `z` is the energy share of the first daughter.

## Step 4: the beam remnants and the record after the shower

```mermaid
flowchart LR
  shw["partons at the end of the shower<br/>status 51, 52"] --> br["Pythia8 BeamRemnants<br/>primordial kT (status 61)<br/>remnants: ud0 + u + u, ud0"]
  br --> hepmc["HepMC generator:unsmeared"] --> vtx["VtxSmeared"] --> sm["generatorSmeared<br/>34 particles, 22 vertices"]
  sm --> gp["genParticles<br/>34 entries, 11 status 1"]
  gp --> sel["genParticlesForJets<br/>11 partons"]
  sel --> jets["ak4GenJets, ak8GenJets<br/>b jet: 6 partons, 113.56 GeV<br/>bbar jet: 1 parton, 114.05 GeV"]
  gp --> led["genLedger.py<br/>final state by region"]
```

### The commands

None new.

### Our analysis code

None new: `genLedger.py` as in chapter 01 (table 2.3 is its "record by status group" and "by region" lines). The generator
jets and the HepMC record of the file (FWLite, the snippet of chapter_01_ME.md step 4 with the file of this chapter):

    python3 - <<'EOF'
    from DataFormats.FWLite import Events, Handle
    hj, hm, hh = Handle('std::vector<reco::GenJet>'), Handle('std::vector<reco::GenMET>'), Handle('edm::HepMCProduct')
    for ev in Events('file:02_PS/out/step1_GEN_02_PS.root'):
        for lab in ('ak4GenJets', 'ak8GenJets', 'ak4GenJetsNoNu', 'ak8GenJetsNoNu'):
            ev.getByLabel(lab, hj)
            print(lab, [(round(j.pt(), 2), round(j.eta(), 2), round(j.phi(), 2), round(j.energy(), 1), round(j.mass(), 2), j.numberOfDaughters()) for j in hj.product()])
        ev.getByLabel('ak4GenJets', hj)
        for j in hj.product(): print('   constituents', [(j.daughter(k).pdgId(), round(j.daughter(k).pt(), 2)) for k in range(j.numberOfDaughters())])
        for lab in ('genMetTrue', 'genMetCalo'):
            ev.getByLabel(lab, hm); m = hm.product()[0]
            print(lab, m.pt(), m.phi(), m.sumEt())
        ev.getByLabel('generatorSmeared', hh); e = hh.product().GetEvent()
        print('generatorSmeared particles', e.particles_size(), 'vertices', e.vertices_size())
    EOF

## The output file

`edmDumpEventContent file:02_PS/out/step1_GEN_02_PS.root` lists exactly the 31 products of chapter 01 (the output of
the two commands is identical; the list is in chapter_01_ME.md): the shower adds no product, it fills the same ones with
more. The file has 116486 bytes (chapter 01: 114675). What is new inside:

| product | chapter 01 | chapter 02 |
|---|---|---|
| `vector<reco::GenParticle> "genParticles"` | 14 entries, 6 status 1 | 34 entries (status 4: 2, 21: 2, 23: 2, 51: 10, 52: 3, 53: 2, 61: 2, 1: 11) |
| `edm::HepMCProduct "generatorSmeared"` | 14 particles, 7 vertices | 34 particles, 22 vertices |
| `vector<reco::GenJet> "ak4GenJets"` (and ak8, NoNu) | 2 jets of 1 constituent | 2 jets: the b jet of 6 partons (113.56 GeV, mass 13.82 GeV), the bbar alone (114.05 GeV) |
| `vector<reco::GenMET> "genMetCalo"` | 1.405 GeV | 0.600 GeV (the primordial kT of the visible partons, see step 3) |

New in `out/` is the file of the 1000 events, `xsec_GEN_02_PS.root` (10914265 bytes, the same 31 products per event),
read only by `genShowerStats.py`. The log `step1_GEN_02_PS.log` has the same parts as the log of chapter 01; what
differs is the Info listing (`Max pT scale for MPI = 1.360e+04, ISR = 1.133e+02, FSR = 1.133e+02`, `Number of MPI =
1, ISR = 0, FSRproc = 5`) and the settings table, which no longer lists `PartonLevel:ISR/FSR` (now at their default).

## The numbers

Every number quoted in `chapter_02_PS.tex`, with the file it comes from, in the order of the chapter.

### What this chapter is about, from the previous chapter

The hard process (x1 = 2.174e-3, x2 = 0.3901, sqrt(sHat) = 396.1 GeV, pTHat = 113.2 GeV, b at eta -1.44, phi -2.15,
bbar at eta -3.75, phi 0.99) is identical in `02_PS/out/step1_GEN_02_PS.log` (Info listing, lines 186-197) and
`01_ME/out/step1_GEN_01_ME.log`, and in the ledgers and analyzer logs below. The seed 123456789 is the `generator` default
of `IOMC/RandomEngine/python/IOMC_cff.py`. 15 entries with status 51-53 and 11 final-state partons: the ledger and the
record below. The overview numbers (2.2%, 46.9, 113.2, 113.6, 0.31, 34 entries) are those of the steps.

### Step 1: the Pythia8 log (`02_PS/out/step1_GEN_02_PS.log`)

Line 108, the warning (also in the logs of chapters 01 and 04-06):

     PYTHIA Warning in SimpleTimeShower::init: pTmin too low , raised to 0.611

The settings table, "changes only" (Now, Default, Min, Max), the rows of the showers and of the script (lines 114-145):

     | Beams:eCM                                     |                13600.000 |    14000.000         0.0             |
     | Check:epTolErr                                |                0.0100000 |   1.0000e-04                         |
     | HadronLevel:all                               |                      off |           on                         |
     | HadronLevel:Decay                             |                      off |           on                         |
     | HadronLevel:Hadronize                         |                      off |           on                         |
     | PartonLevel:MPI                               |                      off |           on                         |
     | PDF:pSet                                      | LHAPDF6:NNPDF31_nnlo_as_0118 |           13                     |
     | SigmaProcess:alphaSorder                      |                        2 |            1           0           3 |
     | SigmaProcess:alphaSvalue                      |                  0.11800 |      0.13000   0.0600000     0.25000 |
     | SpaceShower:alphaSorder                       |                        2 |            1           0           3 |
     | SpaceShower:alphaSvalue                       |                  0.11800 |      0.13650   0.0600000     0.25000 |
     | TimeShower:alphaSorder                        |                        2 |            1           0           3 |
     | TimeShower:alphaSvalue                        |                  0.11800 |      0.13650   0.0600000     0.25000 |

The Info listing of the event (lines 186-197):

     In 1: id =   -2, x =  2.174e-03, pdf =  1.145e+00 at Q2 =  1.284e+04.
     In 2: id =    2, x =  3.901e-01, pdf =  2.107e-01 at same Q2.
     Subprocess q qbar -> b bbar with code 124 is 2 -> 2.
     It has sHat =  1.569e+05,    tHat = -1.428e+05,    uHat = -1.409e+04,
           pTHat =  1.132e+02,   m3Hat =  4.800e+00,   m4Hat =  4.800e+00,
        thetaHat =  2.533e+00,  phiHat =  9.905e-01.
         alphaEM =  7.837e-03,  alphaS =  1.143e-01    at Q2 =  1.284e+04.
     Max pT scale for MPI =  1.360e+04, ISR =  1.133e+02, FSR =  1.133e+02.
     Number of MPI =     1, ISR =     0, FSRproc =     5, FSRreson =     0.

The same lines elsewhere: `01_ME/out/step1_GEN_01_ME.log` lines 198-199 `Max pT scale for MPI = 1.360e+04, ISR =
1.360e+04, FSR = 1.360e+04`, `Number of MPI = 1, ISR = 0, FSRproc = 0` (showers off); `04_MPI/out/step1_GEN_04_MPI.log`
lines 205-206 `Max pT scale for MPI = 1.133e+02, ISR = 1.133e+02, FSR = 1.133e+02`, `Number of MPI = 32, ISR = 28,
FSRproc = 64, FSRreson = 0`.

Derived in step 1: sqrt(Q2) = sqrt(113.22^2 + 4.8^2) = 113.3 GeV (chapter 01); the matrix element coupling at that scale
0.114 (`alphaS = 1.143e-01`, the same `alphaSvalue = 0.118`, `alphaSorder = 2` as both showers); 113.3 / 0.611 = 185.

Pythia 8.311 defaults (`$PYTHIA8DATA` = `$(scram tool tag pythia8 PYTHIA8_BASE)/share/Pythia8/xmldoc`):
`PartonShowers.xml` line 26 `PartonShowers:model` default 1, "Simple Showers"; `TimelikeShowers.xml` line 171
`TimeShower:alphaSvalue` default 0.1365 ("a crude tuning to LEP data"), line 181 `alphaSorder` default 1, line 253
`TimeShower:pTmin` default 0.5 (min 0.1, max 2.0), line 37 `TimeShower:pTmaxMatch` default 1 ("always use the
factorization scale for an internal process"); `SpacelikeShowers.xml` line 38 `SpaceShower:pTmaxMatch` default 0
(factorisation scale if the final state contains a quark, gluon or photon), line 168 `SpaceShower:alphaSvalue` default
0.1365, line 175 `alphaSorder` default 1, line 287 `pT0Ref` default 2.0, line 297 `ecmRef` default 7000.0, line 301
`ecmPow` default 0.0, line 305 `pTmin` default 0.2; `PDFSelection.xml` `PDF:pSet` default 13. The CP5 shower lines:
`Configuration/Generator/python/MCTunes2017/PythiaCP5Settings_cfi.py` lines 14-15 (`SpaceShower:alphaSorder=2`,
`SpaceShower:alphaSvalue=0.118`) and 20-21 (`TimeShower:alphaSorder=2`, `TimeShower:alphaSvalue=0.118`); the
`MCTunesRun3ECM13p6TeV` copy differs only in `SigmaTotal:sigmaEl` and `sigmaTot` (chapter_01_ME.md, "The release files").

### Step 2: the 1000 events (`02_PS/out/showerStats_02_PS.txt`, in full)

    == genShowerStats xsec_GEN_02_PS.root: 1000 events
    ISR branchings per event (status 43)     mean 3.34, none in 22 events (2.2%)
      distribution (value: events): 0: 22, 1: 101, 2: 203, 3: 220, 4: 226, 5: 133, 6: 69, 7: 23, 8: 2, 9: 1
    FSR branchings per event (status 51 / 2) mean 13.99, none in 1 events (0.1%)
      distribution (value: events): 0: 1, 1: 10, 2: 12, 3: 26, 4: 32, 5: 35, 6: 35, 7: 48, 8: 45, 9: 56, 10: 59, 11: 63, 12: 64, 13: 59, 14: 43, 15: 44, 16: 40, 17: 40, 18: 38, 19: 41, 20: 36, 21: 17, 22: 25, 23: 20, 24: 19, 25: 17, 26: 14, 27: 15, 28: 7, 29: 2, 30: 5, 31: 6, 32: 4, 33: 2, 34: 3, 35: 2, 36: 3, 37: 1, 38: 2, 40: 1, 41: 3, 42: 1, 43: 1, 44: 1, 46: 1, 47: 1
    b emissions (b -> b g) per event         mean 0.78, none in 355 events (35.5%)
      distribution (value: events): 0: 355, 1: 516, 2: 122, 3: 7
    bbar emissions per event                 mean 0.78, none in 354 events (35.4%)
      distribution (value: events): 0: 354, 1: 522, 2: 117, 3: 7
    b and bbar both without emission: 124 events (12.4%)
    events without ISR: 22: 1:1:1 1:1:28 1:1:38 1:1:72 1:1:119 1:1:274 1:1:290 1:1:305 1:1:314 1:1:330 1:1:408 1:1:486 1:1:555 1:1:563 1:1:616 1:1:656 1:1:657 1:1:689 1:1:812 1:1:863 1:1:957 1:1:993
    the event of the book 1:1:1: ISR 0, FSR 5, b emissions 1, bbar emissions 0, x = 0.0022 and 0.3901
    events without ISR in bins of xmax (the larger momentum fraction of the two incoming partons):
      xmax in [0.000, 0.100):  587 events,  11 without ISR (1.9%), mean ISR 3.44
      xmax in [0.100, 0.200):  228 events,   5 without ISR (2.2%), mean ISR 3.22
      xmax in [0.200, 0.300):  113 events,   5 without ISR (4.4%), mean ISR 3.19
      xmax in [0.300, 1.000):   72 events,   1 without ISR (1.4%), mean ISR 3.04
    events without ISR in bins of xmin (the smaller momentum fraction of the two incoming partons):
      xmin in [0.000, 0.003):  256 events,   9 without ISR (3.5%), mean ISR 3.07
      xmin in [0.003, 0.010):  429 events,  10 without ISR (2.3%), mean ISR 3.34
      xmin in [0.010, 0.030):  295 events,   3 without ISR (1.0%), mean ISR 3.56
      xmin in [0.030, 1.000):   20 events,   0 without ISR (0.0%), mean ISR 3.30

Quoted: mean ISR 3.34 (3.3), mean FSR 13.99 (14.0); 22 of 1000 without ISR (2.2%), 1:1:1 among them; the ISR distribution
of figure 2.2 (the first distribution line); xmax > 0.3: 1 of 72 (1.4%); in step 3: bbar without emission 35.4%, b 35.5%,
both 12.4%, bbar with one emission 522 / 1000 = 52.2%. The ISR damping of step 2, from `SpacelikeShowers.xml` lines
287-291 (factor `pT^2 / (pT0^2 + pT^2)`, coupling at `pT0^2 + pT^2`) and lines 271-276 (power law `pT0 = pT0Ref *
(ecmNow / ecmRef)^ecmPow`, default): pT0 = 2.0 * (13600 / 7000)^0 = 2.0 GeV; 36 / (4 + 36) = 0.90, 4 / (4 + 4) = 0.50,
1 / (4 + 1) = 0.20. Status codes 41 ("incoming on spacelike main branch") and 43 ("outgoing produced by a branching"):
`ParticleProperties.xml` lines 84 and 86. "transverse-momentum-ordered backwards evolution": `SpacelikeShowers.xml` line 7.

### Step 3: the record, the branchings, the b system (the FWLite snippet of step 3)

    i    pdg   st       pT     eta     phi         E  mothers -> daughters
    0   2212    4    0.000     nan   0.000   6800.00  [] -> [21, 30, 31, 32]
    1   2212    4    0.000     nan   0.000   6800.00  [] -> [22, 33]
    2     -2   21    0.000     nan   0.000     14.79  [21] -> [4, 5]
    3      2   21    0.000     nan   0.000   2652.93  [8] -> [4, 5]
    4     -5   23  113.221  -3.753   0.991   2415.66  [2, 3] -> [23]
    5      5   23  113.221  -1.439  -2.151    252.06  [2, 3] -> [6, 7]
    6      5   51   47.701  -1.363  -2.190     99.39  [5] -> [20]
    7     21   51   65.583  -1.503  -2.122    154.75  [5] -> [9, 10]
    8      2   53    0.000     nan   0.000   2655.02  [11] -> [3]
    9     21   51   61.699  -1.508  -2.144    146.15  [7] -> [14]
   10     21   51    4.114  -1.495  -1.797      9.64  [7] -> [12, 13]
   11      2   53    0.000     nan   0.000   2656.06  [22] -> [8]
   12      1   51    2.460  -1.316  -2.190      4.93  [10] -> [26]
   13     -1   51    7.661  -1.567  -1.945     19.15  [10] -> [17]
   14     21   52   55.600  -1.508  -2.144    131.71  [9] -> [15, 16]
   15     21   51   51.941  -1.518  -2.145    124.17  [14] -> [18, 19]
   16     21   51    5.018  -1.421  -2.074     10.99  [14] -> [28]
   17     -1   52    6.282  -1.566  -1.950     15.69  [13] -> [27]
   18     21   51   43.120  -1.525  -2.157    103.74  [15] -> [25]
   19     21   51    9.655  -1.456  -2.096     21.83  [15] -> [29]
   20      5   52   46.879  -1.366  -2.189     97.99  [6] -> [24]
   21     -2   61    0.470   4.142  -2.311     14.79  [0] -> [2]
   22      2   61    1.043  -8.535   0.577   2656.06  [1] -> [11]
   23     -5    1  114.048  -3.745   0.987   2413.90  [4] -> []
   24      5    1   47.036  -1.371  -2.190     98.72  [20] -> []
   25     21    1   43.231  -1.529  -2.158    104.42  [18] -> []
   26      1    1    2.469  -1.321  -2.190      4.97  [12] -> []
   27     -1    1    6.297  -1.570  -1.950     15.79  [17] -> []
   28     21    1    5.033  -1.425  -2.075     11.07  [16] -> []
   29     21    1    9.682  -1.461  -2.097     21.98  [19] -> []
   30   2101    1    0.739   9.665  -0.252   5817.65  [0] -> []
   31      2    1    0.556   7.308   1.338    415.16  [0] -> []
   32      2    1    0.527   7.648  -3.123    552.40  [0] -> []
   33   2101    1    1.043  -8.980  -2.564   4143.94  [1] -> []
    b system [24, 25, 26, 27, 28, 29]: vector pT=113.56 scalar pT=113.75 E=256.94 mass=13.82
      idx 25 pdg 21 pT=43.23 dR(b)=0.161
      idx 26 pdg 1 pT=2.47 dR(b)=0.050
      idx 27 pdg -1 pT=6.30 dR(b)=0.311
      idx 28 pdg 21 pT=5.03 dR(b)=0.127
      idx 29 pdg 21 pT=9.68 dR(b)=0.129
    b system + bbar vector pT = 0.60
    incoming u: E 2652.93 -> 2655.02 -> 2656.06, x 0.39014 -> 0.39060
    branching  5 ->  6,  7: pT 113.22 -> 47.70, 65.58 |sum|=113.22  z=0.391 angle=0.0706 rad dR=0.156 m=11.64 rel.kT=4.27
    branching  7 ->  9, 10: pT 65.58 -> 61.70, 4.11 |sum|=65.58  z=0.938 angle=0.1465 rad dR=0.347 m=5.49 rel.kT=1.32
    branching 10 -> 12, 13: pT 4.11 -> 2.46, 7.66 |sum|=10.07  z=0.205 angle=0.1569 rad dR=0.350 m=1.73 rel.kT=0.61
    branching 14 -> 15, 16: pT 55.60 -> 51.94, 5.02 |sum|=56.95  z=0.919 angle=0.0524 rad dR=0.120 m=1.94 rel.kT=0.53
    branching 15 -> 18, 19: pT 51.94 -> 43.12, 9.65 |sum|=52.76  z=0.826 angle=0.0394 rad dR=0.092 m=1.88 rel.kT=0.71
    first branching: E_b=99.39 E_g=154.75 m_b^2=23.04 2 E_b E_g (1 - beta_b cos) = 112.41 -> m = 11.64
    E: hard b 252.06, shower copies [12,16,17,18,19,20] 255.18, status-1 b side 256.94
    shower copies [12, 16, 17, 18, 19, 20]: vector pT=113.22, with the bbar (4): 0.00000; status-1 remnants [30..33]: vector pT=0.60

Status counts: 1: 11, 4: 2, 21: 2, 23: 2, 51: 10, 52: 3, 53: 2, 61: 2 (34; the ledger group "FSR (51-59)" = 15). The
five branchings of table 2.2 are read off the mother/daughter links: 5 -> 6, 7 (recoiler 3 -> 8); 7 -> 9, 10 (recoiler
8 -> 11); 10 -> 12, 13 (recoiler 9 -> 14); 14 -> 15, 16 (recoiler 13 -> 17); 15 -> 18, 19 (recoiler 6 -> 20). Derived
in the worked example: z = 99.39 / 254.15 = 0.391 (99.4 of 254.1 GeV), angle 0.0706 rad = 4.0 degrees, m^2 = 23.04 +
112.41 = 135.45 GeV^2, m = 11.64 GeV; rel. kT 4.27 GeV for the first branching, 0.53-1.32 GeV for the four others.
Status codes 51, 52, 53: `ParticleProperties.xml` lines 99-101. The colour columns of the hard-process listing
(`01_ME/out/step1_GEN_01_ME.log`, chapter_01_ME.md): ubar (0, 101), u (102, 0), bbar (0, 101), b (102, 0).

The analyzer log (`02_PS/out/genPartAnalyzer_02_PS.log`):

    == GenPartAnalyzer run:lumi:event 1:1:1 nGenParticles=34 nStatus1=11 hard b idx=5 hard bbar idx=4
      stage 1 (hardProcess): nParticles=2 | b quark (status 23): pt=113.221 eta=-1.43851 phi=-2.15105 idx=[5] | #bar{b} quark (status 23): pt=113.221 eta=-3.75298 phi=0.990547 idx=[4] | net b+bbar: |sum pT|=9.89808e-06 (px=-8.27802e-06 py=5.42645e-06) scalar sum pT=226.442
      cone dR<0.4 (stage 1) | around b: n=1 pt=113.221 eta=-1.43851 phi=-2.15105 scalar sum pT=113.221 members [idx]pdg:pt:dR = [5]5:113.221:1.11022e-15 | around bbar: n=1 pt=113.221 eta=-3.75298 phi=0.990547 scalar sum pT=113.221 members [idx]pdg:pt:dR = [4]-5:113.221:3.06422e-14
      stage 2 (partonShower): nParticles=7 | b quark (status 52): pt=46.8792 eta=-1.36616 phi=-2.18942 idx=[20] | #bar{b} quark (status 23): pt=113.221 eta=-3.75298 phi=0.990547 idx=[4] | net b+bbar: |sum pT|=66.4005 (px=34.8855 py=56.498) scalar sum pT=160.1
      cone dR<0.4 (stage 2) | around b: n=6 pt=113.221 eta=-1.45084 phi=-2.15105 scalar sum pT=113.414 members [idx]pdg:pt:dR = [20]5:46.8792:0 [18]21:43.1201:0.161834 [19]21:9.65485:0.129597 [17]-1:6.28181:0.311934 [16]21:5.01816:0.127676 [12]1:2.46026:0.0498073 | around bbar: n=1 pt=113.221 eta=-3.75298 phi=0.990547 scalar sum pT=113.221 members [idx]pdg:pt:dR = [4]-5:113.221:3.06422e-14

Quoted: b 46.9 (status 52), bbar 113.2 (status 23), net b+bbar 0.0 -> 66.4 GeV, scalar 226.4 -> 160.1 GeV; the display
cone around the b holds 113.2 GeV (the shower copies, before the primordial kT); the ledger cone (status 1) 113.6 GeV:
`ledger_02_PS.txt`, last lines (`b axis [24] ... n=6 E=256.9 GeV vector pT=113.6 GeV`; chapter 01: `n=1 ... vector
pT=113.6 GeV`). The b system plus the bbar: 0.60 GeV, balanced by the remnants (0.60 GeV); the shower copies with the
bbar balance exactly (0.00000).

### Step 4: the ledgers (`01_ME/out/ledger_01_ME.txt`, `02_PS/out/ledger_02_PS.txt`) and the jets

`02_PS/out/ledger_02_PS.txt` (the 01_ME ledger is in chapter_01_ME.md):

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
      by kind                 n    E[GeV]  pT[GeV]
      parton                 11   13600.0    230.7
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5               6     256.9    113.7      0.0
      2.5-3.0                 0       0.0      0.0      0.0
      3.0-5.2                 1    2413.9    114.0      0.0
      5.2-5.5                 0       0.0      0.0      0.0
      >5.5                    4   10929.2      2.9      0.0
      visible (|eta|<5.2, no neutrinos): n=7 E=2670.8 GeV pT=227.8 GeV; neutrinos: n=0 E=0.0 GeV pT=0.0 GeV
      cone Delta R < 0.4 around the last copy of each outgoing parton (status 1, no neutrinos):
        bbar axis [23] status 1 pT=114.0 eta=-3.74 phi=0.99: n=1 E=2413.9 GeV vector pT=114.0 GeV scalar pT=114.0 GeV
             members (pdg pT dR): -5 114.0 0.00
        b    axis [24] status 1 pT=47.0 eta=-1.37 phi=-2.19: n=6 E=256.9 GeV vector pT=113.6 GeV scalar pT=113.7 GeV
             members (pdg pT dR): 5 47.0 0.00, 21 43.2 0.16, 21 9.7 0.13, -1 6.3 0.31, 21 5.0 0.13, 1 2.5 0.05

Table 2.3: "before" from `ledger_01_ME.txt` (14 particles, 6 status 1, sumE 13600.0, sumPt 228.6; |eta| < 2.5: 1 / 253.1
/ 113.6; 3.0-5.2: 2 / 2423.7 / 113.0; > 5.5: 3 / 10923.1 / 2.1; visible n=3 E=2676.9), "after" from the ledger above. The
differences computed before rounding (FWLite on the status-1 particles of the two records, the regions of
`genLedger.py`): scalar pT 228.637 -> 230.662 (+2.024); |eta| < 2.5: E 253.145 -> 256.940 (+3.795), pT 113.560 ->
113.749 (+0.188); 3.0-5.2: E 2423.707 -> 2413.905 (-9.802), pT 112.963 -> 114.048 (+1.085); > 5.5: E 10923.144 ->
10929.153 (+6.009), pT 2.114 -> 2.865 (+0.751); visible E 2676.852 -> 2670.845 (-6.007). The +3.8 GeV of |eta| < 2.5:
the shower copies of the b side carry 255.18 GeV against 252.06 GeV for the hard b (+3.12 GeV, the energy the incoming
u gained, 2652.93 -> 2656.06 GeV), the status-1 copies 256.94 GeV (+1.76 GeV of primordial kT, against +1.09 GeV in
chapter 01: 252.06 -> 253.15). The bbar: 113.221 GeV (status 23) -> 114.048 GeV (status 1). The remnants of chapter 01
(ud_1 2103 6643.29 GeV, u 132.84 GeV at eta 6.47, u 9.10 GeV at eta 3.36; ud_0 4147.02 GeV) against those of this
chapter (ud_0 2101 5817.65 GeV at eta 9.67, u 415.16 at 7.31, u 552.40 at 7.65; ud_0 4143.94 GeV at -8.98): the
records above and in chapter_01_ME.md.

The jets and the HepMC record (the FWLite snippet of step 4):

    ak4GenJets [(114.05, -3.74, 0.99, 2413.9, 4.8, 1), (113.56, -1.46, -2.15, 256.9, 13.82, 6)]
       constituents [(-5, 114.05)]
       constituents [(5, 47.04), (21, 43.23), (21, 9.68), (-1, 6.3), (21, 5.03), (1, 2.47)]
    ak8GenJets [(114.05, -3.74, 0.99, 2413.9, 4.8, 1), (113.56, -1.46, -2.15, 256.9, 13.82, 6)]
    ak4GenJetsNoNu [(114.05, -3.74, 0.99, 2413.9, 4.8, 1), (113.56, -1.46, -2.15, 256.9, 13.82, 6)]
    ak8GenJetsNoNu [(114.05, -3.74, 0.99, 2413.9, 4.8, 1), (113.56, -1.46, -2.15, 256.9, 13.82, 6)]
    genMetTrue 4.213627276955512e-12 0.8298330307006836 230.66158653238722
    genMetCalo 0.6001260876655579 -2.7618541717529297 227.79608974954076
    generatorSmeared particles 34 vertices 22

(`step1_GEN_01_ME.root`: `generatorSmeared particles 14 vertices 7`.)

The cross section (`02_PS/out/xsec_GEN_02_PS.log`, lines 1235 and 1275; chapter 01: `01_ME/out/xsec_GEN_01_ME.log`,
348.6 +- 6.035 pb from 2913 trials):

     | q qbar -> b bbar                               124 |        2871       1000       1000 |   3.482e-07  6.127e-09 |
    Before Filter: total cross section = 3.482e+02 +- 6.127e+00 pb

The comparison with chapter 04 in the grey box (`04_MPI/out/genPartAnalyzer_04_MPI.log`, line 9, and
`04_MPI/out/step1_GEN_04_MPI.log`, line 206):

      stage 2 (partonShower): nParticles=14 | b quark (status 52): pt=91.5874 eta=-1.57249 phi=-2.08354 idx=[182] | #bar{b} quark (status 52): pt=118.574 eta=-3.72888 phi=1.01942 idx=[207] | net b+bbar: |sum pT|=27.2853 (px=17.1858 py=21.1929) scalar sum pT=210.162
     Number of MPI =    32, ISR =    28, FSRproc =    64, FSRreson =     0.

### The release files of the yellow and red boxes (`$CMSSW_RELEASE_BASE/src`, CMSSW_15_0_5)

Everything below was read in the release CMSSW_15_0_5 (`$CMSSW_RELEASE_BASE/src`, its Pythia8 8.311 external in
`$PYTHIA8DATA`), not in the CMSSW development branch (Rule D6).

#### Step 1, yellow: the shower-uncertainty weights wait for a Run-3 update

- `Configuration/Generator/python/PSweightsPythia/PythiaPSweightsSettings_cfi.py`: line 5 `'UncertaintyBands:doVariations = on'`;
  lines 9-44 `UncertaintyBands:List`, 12 global variations (`isrRedHi isr:muRfac=0.707` ... `fsrConLo fsr:muRfac=4.0`:
  reduced sqrt(2), default 2, conservative 4) and 32 decorrelated ones (line 8: "32 decorrelated variations of muR and
  non-singular terms (cNS) for each branching type"), 44 in all; line 50 `'UncertaintyBands:FSRpTmin2Fac = 20'`; line 51
  `'UncertaintyBands:ISRpTmin2Fac = 20' # for consistency with UL and P8.240 set to 20, to be optimized and changed for Run 3 re-MC`.
- Pythia8 `Variations.xml`: line 32 `UncertaintyBands:doVariations` default off; lines 81-87 `ISRpTmin2Fac` default 4.0,
  "Variations will not be performed for ISR branchings occurring below the threshold fixed by ISRpTmin2Fac times
  SpaceShower:pT0Ref^2"; lines 88-94 `FSRpTmin2Fac` default 4.0, the same with `TimeShower:pTmin^2`. Derived:
  sqrt(20 x 2.0^2) = sqrt(80) = 8.9 GeV, sqrt(4 x 2.0^2) = 4.0 GeV.
- `grep -rl PythiaPSweightsSettings $CMSSW_RELEASE_BASE/src/Configuration/Generator/python`: 6 files,
  `DisplacedSUSY_stopToBottom_M_800_500mm_TuneCP5_13TeV_pythia8_cff.py`, `..._14TeV_pythia8_cff.py`,
  `HTo2LongLivedTo4bMH-125_MFF-12_CTau-900mm_TuneCP5_14TeV_pythia8_cfi.py`,
  `Hadronizer_TuneCP5_13TeV_MLM_5f_max4j_LHE_pythia8_cff.py`, `Hadronizer_TuneCP5_13TeV_aMCatNLO_FXFX_5f_max2j_max1p_LHE_pythia8_cff.py`,
  `Hadronizer_TuneCP5_13TeV_powhegEmissionVeto2p_pythia8_cff.py`; not the fragment of the book. Pythia 8.311: the banner
  of `step1_GEN_02_PS.log` (line 8).

#### Step 1, red: two shower couplings among the Phase-2 samples

- `Configuration/Generator/python/Pythia8CUEP8M1Settings_cfi.py`, lines 5-9: `'Tune:pp 14'`, `'Tune:ee 7'`,
  `'MultipartonInteractions:pT0Ref=2.4024'`, `'MultipartonInteractions:ecmPow=0.25208'`,
  `'MultipartonInteractions:expPow=1.6'`: no shower parameter, so the Monash defaults of the settings table above
  (`TimeShower/SpaceShower:alphaSvalue` default 0.13650, `alphaSorder` default 1). 0.1365 / 0.118 = 1.157 (16%).
- The 52 `14TeV` fragments of `upgradeFragments` (`Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`,
  line 3255), 37 with CP5 and 12 with CUETP8M1: counted and listed in chapter_01_ME.md ("Step 1, yellow and red").
- The FSR cut-off with one-loop running: the Pythia8 check of step 3 below (`TimeShower:alphaSvalue = 0.1365`,
  `alphaSorder = 1`, the Pythia8 defaults: no warning, 0.5 GeV kept).

#### Step 2, red: the ISR cut-off does not follow the energy

- Pythia8 `SpacelikeShowers.xml`: lines 240-243 "There are two complementary ways of regularizing the small-pT divergence,
  a sharp cutoff and a smooth dampening. These can be combined as desired but it makes sense to coordinate with how the
  same issue is handled in multiparton interactions."; line 245 `SpaceShower:samePTasMPI` default off ("Regularize the
  pT -> 0 divergence using the same sharp cutoff and smooth dampening parameters as used to describe multiparton
  interactions"); line 271 `SpaceShower:pT0parametrization` default 0 (power law, line 275 `pT0 = pT0Ref * (ecmNow /
  ecmRef)^ecmPow`); line 287 `pT0Ref` default 2.0; line 297 `ecmRef` default 7000.0; line 301 `ecmPow` default 0.0.
- `grep -rn 'SpaceShower:pT0Ref\|SpaceShower:ecmPow\|samePTasMPI\|TimeShower:pTmin\|SpaceShower:pTmin' $CMSSW_RELEASE_BASE/src/Configuration/Generator/python`:
  nothing (checked 2026-12-13). None of these appears in the settings table of `step1_GEN_02_PS.log`.
- The MPI cut-off of CP5: `MCTunes2017/PythiaCP5Settings_cfi.py` line 7 `MultipartonInteractions:ecmPow=0.03344`,
  line 9 `pT0Ref=1.41` (1.442 GeV at 13.6 TeV, 1.443 GeV at 14 TeV: chapter_01_ME.md).
- The 200 pileup collisions of the Phase-2 workflows (`AVE_200_BX_25ns` with `MinBias_14TeV_pythia8_TuneCP5`,
  `Configuration/PyReleaseValidation/python/relval_steps.py` lines 4604-4617) are generated with the same CP5 file and the
  same ISR defaults.

#### Step 3, yellow: the FSR cut-off is raised in silence

- Pythia8 `Tunes.xml` lines 22-25: "if we assume jet universality, hadronization and final-state parton showers should
  be tuned to e+e- annihilation data, notably from LEP1"; line 251 `Tune:ee` option 7 "the Monash 2013 tune by Peter
  Skands at al., to both e+e- and pp/pbarp data". `TimelikeShowers.xml` line 171: `TimeShower:alphaSvalue` default 0.1365
  ("The default value corresponds to a crude tuning to LEP data"), line 181 `alphaSorder` default 1, line 253
  `TimeShower:pTmin` default 0.5.
- `MCTunes2017/PythiaCP5Settings_cfi.py` lines 6 (`'Tune:ee 7'`), 20-21 (`TimeShower:alphaSorder=2`,
  `TimeShower:alphaSvalue=0.118`); `grep -n 'StringZ\|StringPT\|StringFlav'` of the file: nothing (its variant
  `PythiaCP5CR1TuneSettings_cfi.py` lines 19-22 does set `StringZ:aLund`, `StringZ:bLund`, `StringFlav:probQQtoQ`,
  `StringFlav:probStoUD`).
- `02_PS/out/step1_GEN_02_PS.log` line 108: `PYTHIA Warning in SimpleTimeShower::init: pTmin too low , raised to 0.611`;
  the settings table (lines 114-145) has no `TimeShower:pTmin` row. `$(scram tool tag pythia8 PYTHIA8_BASE)/include/Pythia8/SimpleTimeShower.h`
  lines 207-209 name the constants `LAMBDA3MARGIN1ORD` and `LAMBDA3MARGIN2ORD` (the code that uses them is not in the
  external).
- A check done for this box with the Pythia 8.311 of the release, not part of the scripts of the chapter: Pythia8
  initialised alone (no CMSSW, no `cmsRun`) for the hard process of the book with only the FSR coupling and cut-off
  changed, counting the warning in the statistics that `pythia.stat()` prints:

        mkdir -p /tmp/$USER/ptmin && cd /tmp/$USER/ptmin
        cat > ptmin.cc <<'EOF'
        #include "Pythia8/Pythia.h"
        #include <iostream>
        using namespace Pythia8;
        int main(int argc, char* argv[]) {
          Pythia pythia("", false);
          pythia.readString("Beams:eCM = 13600.");
          pythia.readString("HardQCD:qqbar2bbbar = on");
          pythia.readString("PhaseSpace:pTHatMin = 100.");
          for (int i = 1; i < argc; ++i) pythia.readString(argv[i]);
          pythia.init();
          pythia.stat();
          return 0;
        }
        EOF
        P8=$(cd $CMSSW_BASE && scram tool tag pythia8 PYTHIA8_BASE)
        g++ -std=c++17 ptmin.cc -I$P8/include -L$P8/lib -Wl,-rpath,$P8/lib -lpythia8 -ldl -o ptmin
        for a in "0.118|2|0.4" "0.118|2|0.5" "0.118|2|0.55" "0.118|2|0.6" "0.118|2|0.62" "0.118|2|0.65" \
                 "0.118|1|0.5" "0.1365|2|0.5" "0.1365|1|0.5"; do
          IFS='|' read -r as ord pt <<< "$a"
          n=$(./ptmin "TimeShower:alphaSvalue = $as" "TimeShower:alphaSorder = $ord" "TimeShower:pTmin = $pt" 2>&1 | grep -c 'pTmin too low')
          echo "alphaS(MZ) $as, order $ord, pTmin $pt: warning lines $n"
        done
        cd - > /dev/null

  Result (2026-12-13): with 0.118 at second order (CP5) the warning for pTmin = 0.4, 0.5, 0.55 and 0.6 GeV, none for
  0.62 and 0.65 GeV; with first-order running (0.118, or 0.1365 = the Monash default, also with no setting at all) none
  at 0.5 GeV; with 0.1365 at second order the warning again: the second-order running is what raises the cut-off, to
  0.611 GeV for CP5 (the value printed by the CMSSW log, where the interface prints the message in full).

### Moved out of this chapter, or dropped

The V1 section "Open problems for Phase-2" of this chapter had five paragraphs. Under V2:

- "CP5 showers, a tune of the directory MCTunes2017, extrapolated": split into the red box of step 2 (the ISR cut-off)
  and the yellow box of step 3 (the FSR cut-off); the MPI cut-off `ecmPow` (1.442 -> 1.443 GeV) belongs to 04_MPI and is
  already in the red box "no tune for 14 TeV" of chapter 01.
- "The Run 3 copy of CP5 only changed two cross sections": the shower part (the CUETP8M1 fragments shower with the
  Monash coupling) is the red box of step 1; the copy itself is the yellow box of chapter 01 (one sentence in step 1
  here); the Phase-2 pileup made of `MinBias_14TeV_pythia8_TuneCP5` with `AVE_200_BX_25ns` (`relval_steps.py` lines
  4604-4617) belongs to 08_PU.
- "The shower-uncertainty weights carry a note that says it": now a yellow box (step 1), since the note asks for a Run-3
  change.
- "Pythia8CommonSettings has no version at all": not about the shower; `ParticleDecays:limitTau0`, `tau0Max` belong to
  06_Decay (as chapter 01 already noted), and the other lines (`Check:epTolErr`, `Main:timesAllowErrors`,
  `SLHA:minMassSM`, ...) show no problem that the release documents: dropped.
- "What the event itself says": its numbers (the silent bbar, 35.4%; the cone of the b) are in step 3.
