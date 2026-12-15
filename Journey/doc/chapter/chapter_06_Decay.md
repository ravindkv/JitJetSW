# [E-] Chapter 06, Decay: technical companion

The technical companion of `doc/chapter/chapter_06_Decay.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the parts of Pythia8 and the plugins, the NEW
settings and our NEW analysis code, the NEW content of the output file, and every number the chapter quotes, copied from
`test/06_Decay/out/`, from FWLite reads of its GEN file, or from the release. All commands are run from `test/` of an
initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

Only what is new since chapters 01-05 is explained here. The GEN job, every `cmsDriver.py` argument, the `cmsRun`
walk-through, `GenPartAnalyzer` and `genLedger.py` are in `chapter_01_ME.md`; the Pythia8 switches of the earlier stages
in `chapter_02_PS.md` (ISR, FSR), `chapter_04_MPI.md` (MPI) and `chapter_05_Had.md` (Hadronize); the options of the
chapter scripts `CONE_R` / `coneR` in `chapter_02_PS.md`, `DRAW_STAGES` / `drawStages` in `chapter_04_MPI.md`, `REGEN` in
`chapter_05_Had.md`, `jitjet_prev` in `chapter_03_MnM.md`. What is new: one Pythia8 switch, `HadronLevel:Decay = on`,
the three `ParticleDecays` lines of `pythia8CommonSettings` that act from now on, stage 5 of the analyzer, and the FWLite
reads of the decays.

## Overview

The same GEN job as chapter 05 with the fifth Pythia8 switch on: Pythia8 decays the unstable hadrons after the
hadronisation, and the rest of the `pgen` sequence (vertex smearing, `genParticles`, generator jets and MET) runs on the
complete event. The analyzer draws stage 5, the ledger counts the new kinds of particles, and three FWLite reads give the
decay chains, the species and the flight paths.

```mermaid
flowchart LR
  frag["BBbar_14TeV_TuneCP5_cfi.py<br/>pythia8CommonSettings:<br/>ParticleDecays:limitTau0 = on, tau0Max = 10"] --> drv["cmsDriver.py -s GEN<br/>+ HadronLevel:Decay = on"]
  drv --> cfg["06_Decay/step1_GEN_06_Decay_cfg.py"]
  subgraph job["cmsRun step1_GEN_06_Decay_cfg.py, process GEN"]
    gen["generator<br/>Pythia8ConcurrentGeneratorFilter<br/>parton level and strings as in 05<br/>+ HadronLevel decays: steps 1, 2"] --> vtx["VtxSmeared<br/>BetafuncEvtVtxGenerator"]
    vtx --> sm["generatorSmeared<br/>1846 particles, 1037 vertices"]
    sm --> gp["genParticles<br/>302 status 2, 634 status 1"]
    gp --> jets["ak4/ak8GenJets, NoNu<br/>chapter 07"]
    gp --> met["genMetTrue<br/>37.46 GeV: the neutrino"]
  end
  cfg --> job
  job --> root[("step1_GEN_06_Decay.root")]
  root --> ana["GenPartAnalyzer<br/>maxStage=5 drawStages=5 coneR=0.4"] --> pdf["genPartAnalyzer_06_Decay.pdf<br/>the display of B4"]
  root --> led["genLedger.py"] --> txt["ledger_06_Decay.txt<br/>the ledger of B4"]
  root --> fw["FWLite reads of this companion<br/>species, decay chains, flights"] --> num["the numbers of steps 1-3"]
  root --> next["chapters 07, 08, 09"]
```

### How to run

    ./06_Decay/run_06_Decay.sh               # needs 05_Had/out/step1_GEN_05_Had.root (Rule D2); about 1 min
    REGEN=0 ./06_Decay/run_06_Decay.sh       # keep the GEN file (chapter 07 reads it), redo only the analyzer and the ledger
    CONE_R=0 ./06_Decay/run_06_Decay.sh      # the display without the cones
    RUN=0 ./06_Decay/run_06_Decay.sh         # only write 06_Decay/step1_GEN_06_Decay_cfg.py

The script sets `CHAPTER=06_Decay`, sources `common/jitjet_common.sh` and calls `jitjet_init` (the 2024 settings of
chapters 01-07, Rule D5), `jitjet_build`, `jitjet_prev 05_Had step1_GEN_05_Had.root` (stops if chapter 05 has not run:
the chapters are run in order; the GEN job itself reads no file, it repeats the Pythia8 configuration of 05 with the same
seeds), and

    DRAW_STAGES=5 CONE_R=${CONE_R:-0.4} gen_stage on on on on on 5 "hadron decays (the full generator event)"

ISR, FSR, MPI, Hadronize and, new, Decay on; stages 1-5 analysed, stage 5 drawn. The display pages with the cones were
made on 13 November 2026 with `REGEN=0` on the GEN file of the same day (the dates of `out/`: the GEN files 13 November,
the analyzer and the ledger 14 November).

### The cmsDriver.py command

The header of `06_Decay/step1_GEN_06_Decay_cfg.py` ("with command line options"; `06_Decay/out/step1_GEN_06_Decay_cfg.driver.log`
is its output):

    cmsDriver.py Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py \
      --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic \
      -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_06_Decay.root \
      --customise_commands "process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 100', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = on', 'HadronLevel:all = on', 'HadronLevel:Hadronize = on', 'HadronLevel:Decay = on'])" \
      --python_filename 06_Decay/step1_GEN_06_Decay_cfg.py --no_exec

| argument | meaning |
|---|---|
| `'HadronLevel:Decay = on'` in `--customise_commands` | NEW: Pythia8 decays the unstable particles after the hadronisation (steps 1 and 2); `on` is the Pythia8 default, which is why the settings table of the log no longer lists it (chapter 05 listed `off`) |
| every other argument | as in chapter 01 (`chapter_01_ME.md`: the fragment, `-s GEN`, `--conditions`, `--era`, `--beamspot`, `--geometry`, `--datatier`, `--eventcontent`, `--fileout`, `-n`, `--python_filename --no_exec`, `--customise_commands`); the switches `PartonLevel:ISR/FSR` (`chapter_02_PS.md`), `PartonLevel:MPI` (`chapter_04_MPI.md`), `HadronLevel:all/Hadronize` (`chapter_05_Had.md`) |

`diff 05_Had/step1_GEN_05_Had_cfg.py 06_Decay/step1_GEN_06_Decay_cfg.py` gives three lines: the header, the `fileName`
of the output module and the customise line, each with `HadronLevel:Decay = on` or the new file name.

### The cmsRun job

    cd 06_Decay/out && cmsRun ../step1_GEN_06_Decay_cfg.py > step1_GEN_06_Decay.log 2>&1 && cd ../..

The configuration has the shape described in `chapter_01_ME.md`. One part of the log is explained here because it
concerns the decays: after the settings of the generator, the log prints a second, short settings table
(`Next:numberShowEvent`, `ParticleDecays:allowPhotonRadiation`, `ParticleDecays:limitTau0`, `ProcessLevel:all = off`) and a
second particle-data table. They belong to a second Pythia8 instance, the decayer `fDecayer` of
`GeneratorInterface/Pythia8Interface/plugins/Pythia8Hadronizer.cc` (lines 574-578: `ProcessLevel:all = false // trick`,
`ProcessLevel:resonanceDecays = true`, `fDecayer->init()`), which `residualDecay()` (line 977) uses to decay the status-1
particles that an external decay program (EvtGen) added to the event; it is initialised in every GEN job of the book
and does nothing here, since the fragment has no `ExternalDecays` block. It carries the `ParticleDecays` settings of
`pythia8CommonSettings`, so it would apply the same boundary of 10 mm.

### The analysis of the chapter: the display and the ledger (B4)

    cd 06_Decay/out
    cmsRun ../../common/genPartAnalyzer_cfg.py inputFiles=file:$PWD/step1_GEN_06_Decay.root outputFile=genPartAnalyzer_06_Decay.root \
        maxEvents=1 eventsToProcess=1:1:1 maxStage=5 drawStages=5 pdfFile=genPartAnalyzer_06_Decay.pdf \
        sampleLabel="chapter 06_Decay: hadron decays (the full generator event)|ISR on, FSR on, MPI on|Hadronize on, Decay on|pTHatMin 100 GeV, 13.6 TeV" \
        coneR=0.4 > genPartAnalyzer_06_Decay.log 2>&1
    python3 ../../common/genLedger.py step1_GEN_06_Decay.root --event 1:1:1 > ledger_06_Decay.txt 2> ledger_06_Decay.log
    cd ../..

New in `GenPartAnalyzer` (`plugins/GenPartAnalyzer.cc`, header comments): stage 5, `hadronDecays`, the particles with a
decayed hadron or lepton as mother. The b and bbar systems are the stable decay products of the primary b hadron that
stage 4 matched to the last quark copy (the `B-` [829] and the `B*+` [968]); their pT and the net b + bbar pT are printed
on the page and to the log. The legend has four origins at stage 5: b system, bbar system, primary hadron (a hadron of
the strings that did not decay), decay product (any other stable particle). With `coneR=0.4` both cones get an inset,
since each holds at least three particles, and a neutrino is drawn in the inset with its label in parentheses: it is not
counted in the cone. New in `genLedger.py` (`common/genLedger.py`): the kinds `photon`, `electron` and `neutrino`, the
record group `decayed (status 2)`, the column `E_nu` of the regions, and the `neutrinos` part of the visible line.

| file in `06_Decay/out/` | produced by | content |
|---|---|---|
| `genPartAnalyzer_06_Decay.pdf` | GenPartAnalyzer | 1 page, stage 5: the 634 stable particles, the cones and their insets; the figure of B4 (vector PDF, Rule E1) |
| `genPartAnalyzer_06_Decay.root` | GenPartAnalyzer (TFileService) | the TH2 (eta, phi, weight pT) per stage |
| `genPartAnalyzer_06_Decay.log` | cmsRun | the b / bbar line of every stage 1-5 and the cone lines (section "The numbers") |
| `ledger_06_Decay.txt`, `ledger_06_Decay.log` | `genLedger.py` | the ledger (section "The numbers"); stderr, empty |

## Step 1: who decays in Pythia8, who is left to Geant4

```mermaid
flowchart LR
  had["HadronLevel<br/>a hadron or lepton, status 1"] --> c1{"canDecay?<br/>channels in ParticleData.xml"}
  c1 -- no --> st["status 1<br/>left for Geant4"]
  c1 -- yes --> c2{"mayDecay?<br/>default: tau0 below 1000 mm"}
  c2 -- "no: pi+-, K+-, K0L, mu, n" --> st
  c2 -- yes --> c3{"limitTau0 = on:<br/>tau0 below tau0Max = 10 mm?"}
  c3 -- "no: K0S, Lambda, Sigma+-, Xi, Omega" --> st
  c3 -- "yes: pi0, eta, rho, K*, D, B" --> dec["ParticleDecays::decay<br/>status 2, daughters appended"]
  dec --> had
  com["pythia8CommonSettings<br/>Pythia8CommonSettings_cfi.py, lines 10-12"] --> c3
```

### The commands

| setting | meaning |
|---|---|
| `HadronLevel:Decay = on` | NEW (above): the decays are run |
| `ParticleDecays:limitTau0 = on` | in every configuration since chapter 01 (`pythia8CommonSettings`, line 10), acting from this chapter on: only species with `tau0 < tau0Max` are decayed (Pythia8 default `off`, `ParticleDecays.xml` line 43) |
| `ParticleDecays:tau0Max = 10` | line 11: the boundary, in mm/c (the Pythia8 default, `ParticleDecays.xml` line 47, hence not in the settings table of the log) |
| `ParticleDecays:allowPhotonRadiation = on` | line 12: QED radiation in two-body decays to a lepton pair (`ParticleDecays.xml` lines 262-277; default `off` "to avoid double-counting of emissions if you link to an external QED-radiation program"); no such decay in our event |

The `mayDecay` default (`ParticleDecays.xml` lines 31-36): "By default this is defined as true for all particles with
tau0 below 1000 mm, and false for ones above ... This means that mu+-, pi+-, K+-, K0_L and n/nbar always remain stable
unless decays are explicity switched on, e.g. `211:mayDecay = true`" (also `ParticleDataScheme.xml` lines 126-127).

### Our analysis code

The species counts of table 6.1 and figure 6.4 (FWLite, from `test/`):

    python3 - 06_Decay/out/step1_GEN_06_Decay.root <<'EOF'
    import sys, collections
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events('file:' + sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        for st in (2, 1):
            c = collections.Counter(p.pdgId() for p in P if p.status() == st)
            print('status', st, sum(c.values()), sorted(c.items(), key=lambda x: -x[1]))
    EOF

The proper lifetimes and the gap of the particle table (Pythia 8.311, `$PYTHIA8DATA/ParticleData.xml`):

    python3 - <<'EOF'
    import re, os
    txt = open(os.path.join(os.environ['PYTHIA8DATA'], 'ParticleData.xml')).read()
    rows = sorted((float(a['tau0']), a['id'], a['name']) for a in
                  (dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))) for m in re.finditer(r'<particle\s+([^>]*)>', txt))
                  if float(a.get('tau0', '0')) > 0)
    for t, i, n in rows:
        if 1e-3 < t < 1e5: print('%12.5g %8s %s' % (t, i, n))
    print('species with 0.6 < tau0 < 24 mm:', sum(1 for r in rows if 0.6 < r[0] < 24))
    EOF

## Step 2: the decays of the two b hadrons

```mermaid
flowchart LR
  pd["ParticleData.xml, Pythia 8.311<br/>B+- channels from line 2335<br/>no ExternalDecays block"] --> dec
  had["B- [829], B*+ [968]<br/>primary hadrons of chapter 05"] --> dec["Pythia8 ParticleDecays<br/>channel, kinematics,<br/>decay vertex from p/m and tau"]
  dec --> tree["decay chains<br/>B-: 9 stable, B*+: 16 stable"]
  tree --> hep["HepMC vertices<br/>generator:unsmeared"] --> vtx["VtxSmeared"] --> gp["genParticles<br/>vx, vy, vz of every daughter"]
  gp --> met["genMetTrue<br/>GenMETProducer"]
```

### The commands

None new. The decay table is Pythia8's own: the configuration has no `ExternalDecays` parameter set, and the log prints
"no particle data has been changed from its default value". For comparison, what a fragment adds to hand the B and D
hadrons to EvtGen (`Configuration/Generator/python/Hadronizer_TuneCP5_13TeV_aMCatNLO_FXFX_5f_max2j_max1p_LHE_pythia8_evtgen_cff.py`,
lines 13-21, the yellow block):

    ExternalDecays = cms.PSet(
        EvtGen130 = cms.untracked.PSet(
            decay_table = cms.string('GeneratorInterface/EvtGenInterface/data/DECAY_2010.DEC'),
            particle_property_file = cms.FileInPath('GeneratorInterface/EvtGenInterface/data/evt.pdl'),
            list_forced_decays = cms.vstring(),
            operates_on_particles = cms.vint32()
            ),
        parameterSets = cms.vstring('EvtGen130')
        ),

### Our analysis code

The decay chains, the flight paths and the generator MET (FWLite; indices are positions in `genParticles`, lengths in
mm; the daughters are found in the collection by pdg id and momentum):

    python3 - 06_Decay/out/step1_GEN_06_Decay.root <<'EOF'
    import sys, math
    from DataFormats.FWLite import Events, Handle
    h, hm = Handle('std::vector<reco::GenParticle>'), Handle('std::vector<reco::GenMET>')
    for ev in Events('file:' + sys.argv[1]):
        ev.getByLabel('genParticles', h); P = h.product()
        key = {(q.pdgId(), round(q.px(), 9), round(q.py(), 9), round(q.pz(), 9)): i for i, q in enumerate(P)}
        idx = lambda p: key[(p.pdgId(), round(p.px(), 9), round(p.py(), 9), round(p.pz(), 9))]
        v = lambda p: (p.vx() * 10, p.vy() * 10, p.vz() * 10)
        dist = lambda a, b: math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))
        def tree(i, d=0):
            p = P[i]; x = v(p)
            print('%s[%d] pdg=%d st=%d pt=%.2f eta=%.2f E=%.2f m=%.3f r=%.3f z=%.3f' % ('  ' * d, i, p.pdgId(), p.status(),
                  p.pt(), p.eta(), p.energy(), p.mass(), math.hypot(x[0], x[1]), x[2]))
            for k in range(p.numberOfDaughters()): tree(idx(p.daughter(k)), d + 1)
        tree(829); tree(968)                                            # the B- and the B*+
        for i in (829, 1503, 1725, 1817):                               # B-, B+, D0, D0bar
            p = P[i]; print(i, p.pdgId(), 'p/m=%.1f flight=%.3f' % (p.p() / p.mass(), dist(v(p), v(p.daughter(0)))))
        fl = [dist(v(p), v(p.daughter(0))) for p in P if p.status() == 2]
        print(len(fl), sum(x > 0.01 for x in fl), sum(x > 1 for x in fl), sum(x > 10 for x in fl))
        ev.getByLabel('genMetTrue', hm); m = hm.product()[0]; print('genMetTrue %.2f %.2f %.1f' % (m.pt(), m.phi(), m.sumEt()))
    EOF

## Step 3: the complete generator event

```mermaid
flowchart LR
  gp["genParticles<br/>634 status 1"] --> led["genLedger.py<br/>by kind, by region"]
  gp --> fw["FWLite<br/>photons by mother"]
  gp --> sel["genParticlesForJets<br/>InputGenJetsParticleSelector<br/>chapter 07"]
  sm["generatorSmeared<br/>1846 particles, 1037 vertices"] --> pu["chapter 08<br/>the pileup overlay"]
  sm --> g4["chapter 09<br/>the hand-over to Geant4"]
```

### The commands

No new switch. One setting of `pythia8CommonSettings`, in every configuration since chapter 01, acts on the complete
event (`Configuration/Generator/python/Pythia8CommonSettings_cfi.py` line 7; the settings table of the log, line 124):

| setting | meaning |
|---|---|
| `Check:epTolErr = 0.01` | the largest summed deviation of E, px, py, pz between the beams and the final state, as a fraction of the initial energy, above which Pythia8 counts the event as aborted; Pythia8 default `1e-4` (`$PYTHIA8DATA/ErrorChecks.xml` line 83); at 13.6 TeV: 136 GeV instead of 1.36 GeV |
| `Check:epTolWarn` (not set) | the same deviation, counted as a warning only; default `1e-6` (`ErrorChecks.xml` line 95), 13.6 MeV here |

### Our analysis code

The conservation of energy and momentum in `genParticles` (the "check of the complete event" of step 3):

    python3 - 05_Had/out/step1_GEN_05_Had.root 06_Decay/out/step1_GEN_06_Decay.root <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    for f in sys.argv[1:]:
        h = Handle('std::vector<reco::GenParticle>')
        for ev in Events('file:' + f):
            ev.getByLabel('genParticles', h); P = h.product()
            beams = [p for p in P if p.status() == 4]; fin = [p for p in P if p.status() == 1]
            d = [sum(getattr(p, c)() for p in fin) - sum(getattr(p, c)() for p in beams) for c in ('energy', 'px', 'py', 'pz')]
            eb = sum(p.energy() for p in beams)
            print(f, len(fin), ['%.3g' % x for x in d], 'summed %.3g GeV, fraction %.3g' % (sum(map(abs, d)), sum(map(abs, d)) / eb))
    EOF

The photons by mother (the "photons" numbers of step 3), and the content of `generatorSmeared` and of the MET compared
with chapter 05:

    python3 - 05_Had/out/step1_GEN_05_Had.root 06_Decay/out/step1_GEN_06_Decay.root <<'EOF'
    import sys, collections
    from DataFormats.FWLite import Events, Handle
    for f in sys.argv[1:]:
        h, hh, hm = Handle('std::vector<reco::GenParticle>'), Handle('edm::HepMCProduct'), Handle('std::vector<reco::GenMET>')
        for ev in Events('file:' + f):
            ev.getByLabel('genParticles', h); P = h.product()
            ev.getByLabel('generatorSmeared', hh); g = hh.product().GetEvent()
            print(f, P.size(), g.particles_size(), g.vertices_size())
            for lab in ('genMetTrue', 'genMetCalo'):
                ev.getByLabel(lab, hm); m = hm.product()[0]; print(' ', lab, m.pt(), m.phi(), m.sumEt())
            ph = [p for p in P if p.status() == 1 and p.pdgId() == 22]
            if ph:
                print('  photons', len(ph), sum(p.energy() for p in ph), collections.Counter(p.mother(0).pdgId() for p in ph),
                      'from pi0 E', sum(p.energy() for p in ph if p.mother(0).pdgId() == 111))
    EOF

## The output file

`edmDumpEventContent file:06_Decay/out/step1_GEN_06_Decay.root` gives the same 31 products as chapters 01 and 05 (the list
in `chapter_01_ME.md`; the dumps of 05 and 06 are identical): no product is new. What changes is their content:

| product | chapter 05 | chapter 06 |
|---|---|---|
| `vector<reco::GenParticle> genParticles` | 1230 entries | 1846 entries (302 status 2, 634 status 1) |
| `edm::HepMCProduct generatorSmeared` | 1230 particles, 735 vertices | 1846 particles, 1037 vertices (one more per decay) |
| `vector<reco::GenMET> genMetTrue` | pT 3.41e-09 GeV, sumEt 505.7 GeV | pT 37.46 GeV at phi -2.10 (the antineutrino), sumEt 491.5 GeV |
| `vector<reco::GenMET> genMetCalo` | pT 5.89 GeV, phi -0.58, sumEt 475.2 GeV | pT 35.36 GeV, phi -1.92, sumEt 460.6 GeV |
| `vector<reco::GenJet>` (AK4, AK8, NoNu) | the hadrons of 05 | the stable particles of 06; chapter 07 |
| the file | 211495 bytes | 266802 bytes |

The log differs from that of chapter 05 by one line only, apart from the times: the settings table of 05 lists
`HadronLevel:Decay off`, that of 06 does not list it (`on` is the default). The Info listing and the hard-process
listing are identical (`diff`, after removing the two lines with the date).

## The numbers

Every number quoted in `chapter_06_Decay.tex`, with the file it comes from, in the order of the chapter.

### What this chapter is about, From the previous chapter

- `06_Decay/out/step1_GEN_06_Decay.log`, Info listing: `Number of MPI = 32, ISR = 28, FSRproc = 64, FSRreson = 0` (the
  hard interaction is counted among the 32; the analyzer log says "of 31 interactions" for the MPI). Settings table:
  `ParticleDecays:allowPhotonRadiation on`, `ParticleDecays:limitTau0 on` (defaults off); `no particle data has been
  changed from its default value`.
- The record by status group, the same in `05_Had/out/ledger_05_Had.txt` and `06_Decay/out/ledger_06_Decay.txt`: hard
  process 4, MPI 124, ISR 190, FSR 192, beam remnants 233, strings 165; 05: final state 320 (1230 entries); 06: decayed
  302, final state 634 (1846 entries; the two beam protons, status 4, are the remaining 2).
- `06_Decay/out/genPartAnalyzer_06_Decay.log`, stage 4: `b hadron B^{-}: pt=94.2789 eta=-1.56724 phi=-2.09222 idx=[829]`,
  `#bar{b} hadron B^{*+}: pt=114.174 eta=-3.74697 phi=1.01039 idx=[968]`, `nParticles=320`; the stage-2, 3 and 4 lines
  are those of `05_Had/out/genPartAnalyzer_05_Had.log`.
- The legend of the stage-5 page: b system (9), bbar system (16), primary hadron (132), decay product (477); 634 drawn.
  Derived: 320 - 132 = 188 primary hadrons decayed; 302 - 188 = 114 decays of decay products; 1846 - 1230 = 616 new
  entries = 502 stable (634 - 132) + 114 decayed.
- The invisible energy: the antineutrino, E = 95.51 GeV (step 2).

### Step 1: lifetimes, settings, species

Pythia 8.311, `$PYTHIA8DATA/ParticleData.xml` (`tau0` in mm; a species with a width has `mWidth` and no `tau0`), with
the line of the particle:

    pi0 (111) tau0=2.55313e-05 (l. 824)   rho0, rho+ (113, 213) mWidth=0.14910 (l. 831, 876)   eta (221) tau0=1.51e-07 (l. 894)
    omega (223) mWidth=0.00849             K0 (311) tau0=1e-6 (l. 944)    K*0 (313) mWidth=0.04870    K*+ (323) mWidth=0.05080
    eta' (331) mWidth=0.00020              phi (333) mWidth=0.00426       D+ (411) tau0=0.3118       D*+ (413) tau0=2.36e-09
    D0 (421) tau0=0.1229 (l. 1140)         D*0 (423) none                 D*_00 (10421) m0=2.31800 mWidth=0.27000 (l. 4589)
    B+ (521) m0=5.27925 tau0=0.4911 (l. 2335)    B*+ (523) m0=5.32520, no width, no tau0 (l. 3074)
    Delta (1114, 2114, 2224) mWidth=0.117  Sigma*0, Sigma*+ mWidth=0.036   Sigma*- mWidth=0.0394      Sigma0 (3212) tau0=2.22e-08
    K_S0 (310) tau0=26.842 (l. 934)        Lambda0 (3122) tau0=78.9      Sigma+ (3222) tau0=24.04   Sigma- (3112) tau0=44.34
    Xi- (3312) 49.1   Xi0 (3322) 87.1      Omega- (3334) 24.61            K_L0 (130) tau0=15330      pi+ (211) 7804.5   K+ (321) 3713
    mu- (13) tau0=6.58654e+05              n0 (2112) tau0=2.655e+14       tau- (15) 0.08711

The script of step 1 (species between 1 micron and 100 m, sorted by `tau0`): Omega_c0 0.021, Xi_c0 0.0336, Lambda_c+
0.0599, tau 0.08711, Xi_cc / Omega_cc 0.1, D0 0.1229, Xi_c+ 0.132, B_c+ 0.138, D_s+ 0.1499, D+ 0.3118, Xi_b / Omega_b and
the bc, bb baryons 0.364, B_s0 0.439, Lambda_b0 0.44, B0 0.4587, B+ 0.4911, then Sigma+ 24.04, Omega- 24.61, K_S0 26.842,
Sigma- 44.34, Xi- 49.1, Lambda0 78.9, Xi0 87.1, K+ 3713, pi+ 7804.5, K_L0 15330; "species with 0.6 < tau0 < 24 mm: 0".
Derived: 24.04 / 0.4911 = 49 (the gap), 10 / 0.4911 = 20.4, 24.04 / 10 = 2.4. The resonances: `HBARC = 0.19732698`
(GeV fm, `include/Pythia8/PythiaStdlib.h` line 154 of the Pythia8 external), c tau(rho) = 0.19733 / 0.14910 = 1.32 fm.
The range "0.02 to 0.5 mm" of the charm and bottom hadrons: Omega_c0 0.021 to B+ 0.4911.

Pythia8 documentation (`$PYTHIA8DATA`): `ParticleDecays.xml` lines 20-49 (the checks before a decay: (i) `canDecay`, (ii)
`mayDecay`, lines 31-36 quoted above, (iii) `limitTau0` line 43 default off, `tau0Max` line 47 default 10, "expressed in
mm/c"), lines 85-93 (`limitCylinder`, `xyMax`, `zMax` in mm: used by the red block), lines 260-277 (QED radiation:
"So far PYTHIA does not have any generic machinery for handling QED radiation in normal particle decays", only two-body
decays to a lepton pair; `allowPhotonRadiation` default off). `Configuration/Generator/python/Pythia8CommonSettings_cfi.py`
lines 5-12: `Tune:preferLHAPDF = 2`, `Main:timesAllowErrors = 10000`, `Check:epTolErr = 0.01`,
`Beams:setProductionScalesFromLHEF = off`, `SLHA:minMassSM = 1000.`, `ParticleDecays:limitTau0 = on`,
`ParticleDecays:tau0Max = 10`, `ParticleDecays:allowPhotonRadiation = on`.

The species counts (script of step 1), table 6.1 and figure 6.4:

    status 2: 302  pi0 131 | rho0 25, rho+ 21, rho- 14 (60) | K0bar 21, K0 12 (33) | omega 18 | eta 17
                   K*- 7, K*0bar 6, K*0 4, K*+ 2 | eta' 3 | phi 1  (K*, omega, eta, eta', phi: 19 + 18 + 17 + 3 + 1 = 58)
                   Delta0 2, Delta-bar (-1114) 1, Delta++ 1, Delta- 1, Sigma*-bar 1, Sigma*0 1, Sigma*+bar 1, Sigma*0bar 1,
                   Sigma0bar 1 (10) | D0bar 2, D0 2, D*+ 1, D*_00 1, D*0bar 1 (7) | B- 1, B*+ 1, B+ 1 (3)
    status 1: 634  gamma 273 | pi- 134, pi+ 127 (261) | K0L 22 | K+ 16, K- 13 (29) | K0S 13 | p 8, pbar 3 (11)
                   n 7, nbar 6 (13) | Lambdabar 5, Lambda 3 (8) | pdg -3112 2 (Pythia8's Sigmabar+, tau0 44.34) | nu_ebar 1 | e- 1

### Step 1, red: the stable particle is set by the fragment, not by the era (release CMSSW_15_0_5)

- `Configuration/Generator/python/Pythia8CommonSettings_cfi.py` lines 10-11 (above). `grep -l
  "Pythia8CommonSettings_cfi import" $CMSSW_RELEASE_BASE/src/Configuration/Generator/python/*.py | wc -l`: 262, of which
  63 with `14TeV` in the name. No `toModify` / `toReplaceWith` of the generator in `Configuration/Generator/python`; in
  `Configuration/StandardSequences/python`, `GeneratorInterface/Core/python` and `GeneratorInterface/Pythia8Interface/python`
  the only file naming `pythia8CommonSettings` is `FxFxEWK.py`, which imports it (lines 26, 46). (The same check is
  quoted in the git history of `chapter_01_ME.md`, from which this open problem was moved.)
- `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py` line 3305:
  `('QCD_Pt20toInf_MuEnrichedPt15_14TeV_TuneCP5_cff', UpgradeFragment(Kby(19565, 217391),'QCD_Pt20toInfMuEnrichPt15_14'))`,
  in `upgradeFragments` (line 3255).
- `Configuration/Generator/python/QCD_Pt20toInf_MuEnrichedPt15_14TeV_TuneCP5_cff.py`: line 11 `comEnergy = 14000.0`; lines
  19-27 `'ParticleDecays:limitTau0 = off'`, `'ParticleDecays:limitCylinder = on'`, `'ParticleDecays:xyMax = 2000'`,
  `'ParticleDecays:zMax = 4000'`, `'HardQCD:all = on'`, `'PhaseSpace:pTHatMin = 20'`, `'130:mayDecay = on'`,
  `'211:mayDecay = on'`, `'321:mayDecay = on'`; lines 37-47 `mugenfilter` (`MCSmartSingleParticleFilter`, muon pT > 15 GeV,
  |eta| < 2.5, `MaxDecayRadius` 2000 mm, `MinDecayZ` / `MaxDecayZ` -4000 / 4000 mm, `Status` 1); line 53 annotation
  "QCD dijet production, pThat > 20 GeV, with INCLUSIVE muon preselection (pt(mu) > 15 GeV), 13 TeV, TuneCUETP8M1".
  `QCD_Pt-20toInf_MuEnrichedPt15_TuneCUETP8M1_13TeV_pythia8_cff.py`: the same lines 19-27 and 53, with `comEnergy = 13000.0`
  and the CUETP8M1 block (`diff` of lines 15-30: only the tune lines). The 14 TeV CUETP8M1 copy
  `QCD_Pt-20toInf_MuEnrichedPt15_TuneCUETP8M1_14TeV_pythia8_cff.py` has `limitTau0 = off` too (line 19).
- The Pythia8 meaning: with `limitTau0 = off` the strange species (tau0 below 1000 mm, `mayDecay` true) are decayed by
  Pythia8; `limitCylinder` keeps only decays with a vertex at rho < xyMax and |z| < zMax (`ParticleDecays.xml` lines
  85-93); `mayDecay = on` adds pi+-, K+- and K0L (lines 31-36).
- `RecoJets` / `RecoMET`: the generator jets and `genMetTrue` take the status-1 particles (`chapter_01_ME.md`, step 4;
  `chapter_07_GenJet` for the jets), so in that sample they are built from the decay products.

### Step 2: the decay chains (script of step 2, `06_Decay/out/step1_GEN_06_Decay.root`)

E, pT in GeV, r and z the production vertex in mm; the collision (`genParticles:xyz0`) is at (0.2766, -0.1690, 31.1193) mm.

    [829] pdg=-521 st=2 pt=94.28 eta=-1.57 E=235.85 m=5.279 r=0.324 z=31.119          B-
      [1434] pdg=-12 st=1 pt=37.46 eta=-1.59 E=95.51 r=3.155 z=23.944                 nu_ebar (phi -2.098)
      [1435] pdg=11 st=1 pt=4.95 eta=-1.43 E=10.95 r=3.155 z=23.944                   e-
      [1436] pdg=10421 st=2 pt=51.91 eta=-1.56 E=129.40 m=2.326 r=3.155 z=23.944      D*_0(2300)0
        [1725] pdg=421 st=2 pt=34.02 eta=-1.56 E=84.73 m=1.865 r=3.155 z=23.944       D0
          [1810] pdg=-323 st=2 pt=18.95 eta=-1.56 E=47.27 r=3.196 z=23.852            K*-
            [1826] pdg=-311 st=2 pt=7.96 eta=-1.61 E=20.63 r=3.196 z=23.852           K0bar
              [1838] pdg=310 st=1 pt=7.96 eta=-1.61 E=20.63 r=3.196 z=23.852          K0S
            [1827] pdg=-211 st=1 pt=11.00 eta=-1.53 E=26.64 r=3.196 z=23.852          pi-
          [1811] pdg=213 st=2 pt=15.07 eta=-1.56 E=37.46 r=3.196 z=23.852             rho+
            [1828] pdg=211 st=1 pt=13.31 eta=-1.54 E=32.62 r=3.196 z=23.852           pi+
            [1829] pdg=111 st=2 pt=1.76 eta=-1.67 E=4.85 r=3.196 z=23.852             pi0
              [1839] pdg=22 st=1 pt=0.30 eta=-1.60 E=0.78 r=3.196 z=23.851            gamma
              [1840] pdg=22 st=1 pt=1.46 eta=-1.68 E=4.07 r=3.196 z=23.851            gamma
        [1726] pdg=111 st=2 pt=17.89 eta=-1.57 E=44.67 r=3.155 z=23.944               pi0
          [1812] pdg=22 st=1 pt=0.16 eta=-1.52 E=0.39 r=3.158 z=23.938                gamma
          [1813] pdg=22 st=1 pt=17.73 eta=-1.57 E=44.27 r=3.158 z=23.938              gamma
     stable n=9 sumE=235.85 vector pT=94.28 invisible E=95.51

    [968] pdg=523 st=2 pt=114.17 eta=-3.75 E=2421.40 m=5.325 r=0.324 z=31.119         B*+
      [1503] pdg=521 st=2 pt=112.62 eta=-3.75 E=2388.20 m=5.279 r=0.324 z=31.119      B+
        [1752] pdg=-423 st=2 pt=48.13 eta=-3.76 E=1033.83 r=5.544 z=-86.041           D*0bar
          [1817] pdg=-421 st=2 pt=42.37 eta=-3.76 E=911.91 m=1.865 r=5.544 z=-86.041  D0bar
            [1830] pdg=-311 st=2 E=275.47 r=12.077 z=-226.582 -> [1841] K0S E=275.47
            [1831] pi- E=95.92, [1832] pi+ E=164.63 (r=12.077 z=-226.582)
            [1833] pi0 E=197.23 -> gamma 178.99, gamma 18.24;  [1834] pi0 E=178.66 -> gamma 132.89, gamma 45.77
          [1818] gamma E=121.92 r=5.544 z=-86.041
        [1753] pi+ pt=30.61 E=642.92;  [1754] pi0 E=110.29 -> gamma 58.38, gamma 51.91
        [1755] K0 E=338.45 -> [1821] K0S E=338.45;  [1756] K*0bar E=262.71 -> [1822] K0bar -> [1835] K0L E=240.99, [1823] pi0 E=21.73 -> gamma 16.32, gamma 5.41
      [1504] pdg=22 st=1 pt=1.56 eta=-3.75 E=33.20 r=0.324 z=31.119                   gamma of B*+ -> B+ gamma
     stable n=16 sumE=2421.40 vector pT=114.17 invisible E=0.00 (10 gamma, 2 K0S, 1 K0L, 2 pi+, 1 pi-)

Flight paths (distance between the production vertex of the particle and that of its first daughter):

    [829]  pdg=-521 p=235.8  m=5.279 p/m=44.7   flight=7.828 mm   decay vertex r=3.155 z=23.944
    [1503] pdg=521  p=2388.2 m=5.279 p/m=452.4  flight=117.290 mm decay vertex r=5.544 z=-86.041
    [1725] pdg=421  p=84.7   m=1.865 p/m=45.4   flight=0.100 mm
    [1817] pdg=-421 p=911.9  m=1.865 p/m=489.0  flight=140.693 mm decay vertex r=12.077 z=-226.582, 257.983 mm from the collision
    status 2: 302 decays; flight > 0.01 mm: 17, > 1 mm: 4 ([829] 7.828, [889] D0bar 1.546, [1503] 117.290, [1817] 140.693),
    > 10 mm: 2; the largest 140.69 mm

Derived (chapter, "How far they fly" and figure 6.3): B-: p = sqrt(235.85^2 - 5.279^2) = 235.79 GeV, p/m = 44.67,
<L> = 44.67 x 0.4911 = 21.9 mm; B+: 452.4 x 0.4911 = 222.2 mm; D0bar: 489.0 x 0.1229 = 60.10 mm, 140.693 / 60.10 = 2.34,
exp(-2.341) = 0.096. The B*+: m(B*+) - m(B+) = 5.32520 - 5.27925 = 0.04595 GeV; E* = (5.3252^2 - 5.27925^2) / (2 x 5.3252) =
0.04575 GeV; gamma = 2421.40 / 5.3252 = 454.7; 2 gamma E* = 41.6 GeV (the largest lab energy, for a photon emitted forward;
the photon of the event, [1504], 33.20 GeV). The neutrino fractions: 95.51 / 235.85 = 40.5% of the energy, 37.46 / 94.28 =
39.7% of the pT.

Generator MET (script of step 2 and of step 3): `genMetTrue` pt = 37.46 GeV, phi = -2.10, sumEt = 491.5 GeV (chapter 05:
pt = 3.41e-09 GeV); `genMetCalo` pt = 35.36 GeV, phi = -1.92, sumEt = 460.6 GeV. The generator jets around the B- (chapter
07): `ak4GenJets` pT 117.79 GeV with the antineutrino among its 24 constituents, `ak4GenJetsNoNu` pT 79.82 GeV (22).

The decay table of the B-: `ParticleData.xml` line 2335 (`id="521"`, B+ / B-), the channels with `onMode` 1 or 2 sum to
0.9999; those with `12 -11` (written for the B+: nu_e e+) are 16 channels summing to 0.1129; the largest `12 -11 -423`
(D*0, 0.0617), then `12 -11 -421` (0.0224), `12 -11 -20423` (0.009), `12 -11 -10423` (0.0056).

### Step 2, yellow: the B decay table depends on the fragment (release CMSSW_15_0_5)

- `Configuration/Generator/python/TTbar_14TeV_TuneCP5_cfi.py`, `MinBias_14TeV_pythia8_TuneCP5_cfi.py`: `grep -c
  ExternalDecays` gives 0.
- EvtGen fragments in `Configuration/Generator/python`: `grep -rlE "^[^#]*decay_table *= *cms" --include=*.py . | wc -l`
  gives 39; `grep -rhE "^[^#]*decay_table *= *cms" --include=*.py . | grep -oE "DECAY[A-Za-z0-9_]*\.DEC" | sort | uniq -c`:
  23 `DECAY_2010.DEC`, 8 `DECAY_2014_NOLONGLIFE.DEC`, 8 `DECAY_NOLONGLIFE.DEC`.
- The six files named `*13p6TeV*`: `B0ToJpsiK0s_JMM_Filter_DGamma0_TuneCP5_13p6TeV-pythia8-evtgen_cfi.py` (line 24),
  `LbToJpsiLambda_JMM_Filter_DGamma0_TuneCP5_13p6TeV-pythia8-evtgen_cfi.py` (line 25),
  `LbToJpsiXiK0sPi_JMM_Filter_DGamma0_TuneCP5_13p6TeV-pythia8-evtgen_cfi.py` (line 20),
  `DStarToD0Pi_D0ToKsPiPi_inclusive_SoftQCD_TuneCP5_13p6TeV-pythia8-evtgen.py` (line 19): `DECAY_2014_NOLONGLIFE.DEC`;
  `XiMinus_13p6TeV_SoftQCDInel_TuneCP5_cfi.py`, `OmegaMinus_13p6TeV_SoftQCDInel_TuneCP5_cfi.py`: no EvtGen.
- `Hadronizer_TuneCP5_13TeV_aMCatNLO_FXFX_5f_max2j_max1p_LHE_pythia8_evtgen_cff.py` line 15: `decay_table =
  cms.string('GeneratorInterface/EvtGenInterface/data/DECAY_2010.DEC')` (the block quoted in step 2).
- `GeneratorInterface/EvtGenInterface/plugins/EvtGen/EvtGenInterface.cc`: line 60 `SetDefault_m_PDGs()`, 191 active
  `m_PDGs.push_back` in lines 60-285 (`sed -n 60,285p EvtGenInterface.cc | sed 's#//.*##' | grep -c "m_PDGs.push_back"`);
  line 299 `bool usePhotos = fPSet->getUntrackedParameter<bool>("use_internal_photos", true);`; the default list is used
  when `operates_on_particles` is empty or `{0}` (lines 387-404). EvtGen 2.0.0:
  `$CMSSW_RELEASE_BASE/config/toolbox/el9_amd64_gcc12/tools/selected/evtgen.xml` (`version="2.0.0-..."`).
- The tables, `edmFileInPath GeneratorInterface/EvtGenInterface/data/DECAY_2010.DEC` ->
  `$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/GeneratorInterface/EvtGenInterface/data/` (the data package
  V02-11-00, `cmsswdata.xml` of the toolbox). Semileptonic fractions of the `Decay B-` block, the sum of the channels with
  `e-` and `anti-nu_e` (19 channels each):

      awk '/^Decay B-$/{on=1;next} on&&/^Enddecay/{exit} on{sub(/#.*/,""); if($0 ~ / e- / && $0 ~ /anti-nu_e/) s+=$1} END{print s}' <table>
      DECAY_2010.DEC 0.097975   DECAY_2014_NOLONGLIFE.DEC 0.107171   DECAY_2020.DEC 0.107171   DECAY_NOLONGLIFE.DEC 0.107171

  Pythia8: 0.1129 (above). Rounded in the chapter: 11.3%, 10.7%, 9.8%.
- Pythia8 QED radiation in decays: `ParticleDecays.xml` lines 262-270 (two-body decays to a lepton pair only).
- Chapters 26 and 27: the neutrino of the B in 26_BReg and 27_MET (Rule G2-3 of `ConstitutionV2.txt`).

### Step 2, red: decay tables of PDG 2011 and 2014 (release CMSSW_15_0_5)

In the data directory above:

    diff DECAY_2014.DEC DECAY_2020.DEC                     # only "0a1,20": the 20-line EvtGen licence header
    cmp $EVTGEN_BASE/share/EvtGen/DECAY.DEC DECAY_2020.DEC  # identical; EVTGEN_BASE from evtgen.xml:
                                                            # /cvmfs/cms.cern.ch/el9_amd64_gcc12/external/evtgen/2.0.0-e4a6eca2058f3ba55c6b4a07949aab35
    cmp DECAY.DEC DECAY_2020.DEC                            # identical
    grep -oE "PDG ?20[0-9]{2}" DECAY_2020.DEC | sed 's/ //' | sort | uniq -c
        # PDG2000 2, PDG2004 1, PDG2008 12, PDG2010 1, PDG2011 2018, PDG2014 105, PDG2015 3
    grep -oE "PDG ?20[0-9]{2}" DECAY_2010.DEC | sed 's/ //' | sort | uniq -c
        # PDG2000 2, PDG2004 1, PDG2008 12, PDG2010 1, PDG2011 2235

`DECAY_2020.DEC` lines 2620-2624: `Decay B-` / `# Updated to PDG 2008` / `#                  b -> c semileptonic` / `#` /
`0.0569   D*0     e-      anti-nu_e     PHOTOS  HQET2 1.207 0.920 1.406 0.853; # 1.0 * PDG2014`.
The Phase-2 list, `upgradeWorkflowComponents.py` line 3255, `upgradeFragments`: 152 fragments, 52 with `14TeV` in the
name; 15 of the 52 have `ExternalDecays`: 4 Tauola (`H200ChargedTaus_Tauola_14TeV_cfi`,
`ZTT_Tauola_All_hadronic_14TeV_TuneCP5_cfi`, `QQH1352T_Tauola_14TeV_TuneCUETP8M1_cfi`, `DYToTauTau_M-50_14TeV_pythia8_tauola_cff`)
and 11 EvtGen: `DECAY_2010.DEC` for `B0ToKstarMuMu`, `BsToEleEle`, `BsToJpsiGamma`, `BsToJpsiPhi_mumuKK`, `BsToMuMu`,
`BsToPhiPhi_KKKK`, `BuMixing_BMuonFilter_forSTEAM` (all `_14TeV_TuneCP5_cfi`); `DECAY_2014_NOLONGLIFE.DEC` for
`BdToKstarEleEle_14TeV_TuneCP5_cfi`, `BuToJPsiPrimeKToJPsiPiPiK_14TeV_TuneCP5_pythia8_cfi`,
`Chib1PToUpsilon1SGamma_MuFilter_TuneCP5_14TeV-pythia8_evtgen_cfi`, `ChicToJpsiGamma_MuFilter_TuneCP5_14TeV_pythia8_evtgen_cfi`
(a python read of the list and of the fragments, the active `decay_table` line of each).

### Step 3: the composition and the file

- `06_Decay/out/ledger_06_Decay.txt`, "by kind": charged hadron 303, 7167.7 GeV; neutral hadron 56, 3449.9 GeV; photon 273,
  2875.9 GeV; electron 1, 10.9 GeV; neutrino 1, 95.5 GeV. `05_Had/out/ledger_05_Had.txt`: charged hadron 169, neutral
  hadron 151.
- Photons by mother (script of step 3): 273, E = 2875.9 GeV; from pi0 262 (E = 2703.2 GeV), from eta 8, one each from
  the B*+ (523), a D*0bar (-423) and a Sigma0bar (-3212).
- Derived: photons + charged pions (273 + 261) / 634 = 84%; photon energy 2875.9 / 13600 = 21%.
- The check of the complete event: `Check:epTolErr = 0.01` (`Pythia8CommonSettings_cfi.py` line 7; log line 124:
  `Check:epTolErr | 0.0100000 | 1.0000e-04`), Pythia8 default 1e-4 (`ErrorChecks.xml` line 83, "Maximum allowed summed
  deviation of E, p_x, p_y and p_z between the incoming beams and the final state, as a fraction of the initial energy,
  above which the event is counted as aborted", with the remark on round-off errors with "a very long tail" at LHC),
  `Check:epTolWarn` default 1e-6 (line 95). Derived: 0.01 x 13600 = 136 GeV, 1e-4 x 13600 = 1.36 GeV. The conservation
  script of step 3: chapter 06, beams E = 13600.0001 GeV, 634 final, dE, dpx, dpy, dpz = -0.000565, 7.16e-06, -2.51e-06,
  0.000136 GeV, summed 0.00071 GeV = 0.7 MeV, fraction 5.22e-08; chapter 05 (320 final): summed 0.000524 GeV, fraction
  3.85e-08.
- `generatorSmeared` 1846 particles, 1037 vertices (chapter 05: 1230, 735); the file sizes 211495 and 266802 bytes
  (`ls -l`), "211 to 267 kB".

### Ledger and display: the ledger after the decays (`06_Decay/out/ledger_06_Decay.txt`, in full)

    == genLedger step1_GEN_06_Decay.root event 1:1:1: 1846 particles in genParticles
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
      cone Delta R < 0.4 around the last copy of each outgoing parton (status 1, no neutrinos):
        bbar axis [964] status 71 pT=116.4 eta=-3.75 phi=1.01: n=18 E=2457.4 GeV vector pT=115.9 GeV scalar pT=116.0 GeV
             members (pdg pT dR): 211 30.6 0.01, 310 15.7 0.03, 310 12.9 0.01, 130 11.8 0.07, 22 8.2 0.03, 211 7.5 0.04, 22 6.4 0.06, 22 5.8 0.00, -211 4.3 0.06, 22 2.9 0.07, 22 2.5 0.04, 22 2.3 0.06, -321 1.6 0.18, 22 1.6 0.02, 22 0.8 0.07, 22 0.7 0.13, 22 0.3 0.20, 22 0.1 0.14
        b    axis [824] status 71 pT=91.7 eta=-1.57 phi=-2.08: n=21 E=200.6 GeV vector pT=79.1 GeV scalar pT=79.5 GeV
             members (pdg pT dR): 22 17.7 0.00, 211 13.3 0.03, -211 11.0 0.04, 310 8.0 0.04, 22 5.8 0.09, 11 5.0 0.19, 22 3.5 0.14, 22 3.0 0.16, 22 2.4 0.26, 211 2.1 0.29, 22 2.0 0.35, 22 1.5 0.11, 22 1.4 0.04, 310 0.9 0.25, 211 0.5 0.36, 22 0.5 0.33, 22 0.3 0.21, 22 0.3 0.30, 22 0.2 0.08, -211 0.2 0.27, -211 0.1 0.28

### Ledger and display: the ledger before the decays (`05_Had/out/ledger_05_Had.txt`, the "before" column)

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
        bbar axis [964] status 71 pT=116.4 eta=-3.75 phi=1.01: n=2 E=2465.3 GeV vector pT=116.0 GeV scalar pT=116.0 GeV
             members (pdg pT dR): 523 114.2 0.00, -323 1.8 0.18
        b    axis [824] status 71 pT=91.7 eta=-1.57 phi=-2.08: n=9 E=290.6 GeV vector pT=114.4 GeV scalar pT=114.7 GeV
             members (pdg pT dR): -521 94.3 0.01, 111 7.2 0.08, 111 6.5 0.15, 111 2.8 0.27, 111 2.0 0.36, 311 0.9 0.25, 111 0.5 0.26, -313 0.3 0.40, -211 0.1 0.28

Differences in the table and the text: record 1230 -> 1846 (+616); stable 320 -> 634 (+314); decayed 0 -> 302; sumPt
505.7 -> 528.9 (+23.2); |eta| < 2.5: 684.6 -> 733.8 GeV (+49.2), of which the neutrino 95.5: visible there 733.8 - 95.5 =
638.3 GeV, 684.6 - 638.3 = 46.3 GeV less; |eta| >= 5.5: 7010.1 -> 6817.1 GeV (-193.0); visible 5779.2 -> 5851.0 GeV
(+71.8); invisible 0 -> 95.5 GeV. The cone rows from the unrounded FWLite sums (the cone script of `chapter_05_Had.md`
run on the 06 file, indices 829 and 968): b cone 9 hadrons, 290.560 GeV, vector pT 114.446 GeV (chapter 05) -> 21 stable
particles, 200.624 GeV, 79.121 GeV (+12, -89.936, -35.325); bbar cone 2, 2465.317, 115.983 -> 18, 2457.411, 115.944
(+16, -7.906, -0.039).

### Ledger and display: the analyzer (`06_Decay/out/genPartAnalyzer_06_Decay.log`, stage 5, and the page)

    == GenPartAnalyzer run:lumi:event 1:1:1 nGenParticles=1846 nStatus1=634 hard b idx=5 hard bbar idx=4
      stage 5 (hadronDecays): nParticles=634 | b hadron B^{-} decay products (n=9): pt=94.2789 eta=-1.56724 phi=-2.09222 idx=[1434,1435,1812,1813,1827,1828,1838,1839,...] | #bar{b} hadron B^{*+} decay products (n=16): pt=114.174 eta=-3.74697 phi=1.01039 idx=[1504,1753,1818,1819,1820,1821,1831,1832,...] | net b+bbar: |sum pT|=20.302 (px=13.7251 py=14.9597) scalar sum pT=208.453
      cone dR<0.4 (stage 5) | around b: n=21 pt=79.1207 eta=-1.58026 phi=-2.07815 scalar sum pT=79.467 members [idx]pdg:pt:dR = [1813]22:17.7277:0.00938886 [1828]211:13.3128:0.0251742 [1827]-211:10.9951:0.0438498 [1838]310:7.95839:0.0499624 [1438]22:5.77836:0.0854139 [1435]11:4.95115:0.179882 [1440]22:3.51683:0.147643 [1439]22:3.0324:0.16388 [1442]22:2.3646:0.251945 [1374]211:2.14455:0.29478 [1586]22:1.96827:0.356353 [1840]22:1.46305:0.115927 [1437]22:1.38732:0.0378915 [1236]310:0.906323:0.244158 [1451]211:0.478113:0.355992 [1441]22:0.470439:0.323616 [1839]22:0.301431:0.201592 [1593]22:0.292582:0.310631 [1812]22:0.163679:0.08783 [1348]-211:0.154445:0.274446 [804]-211:0.0993873:0.285037 | around bbar: n=18 pt=115.944 eta=-3.74635 phi=1.00816 scalar sum pT=116.011 members [idx]pdg:pt:dR = [1753]211:30.6144:0.0106927 [1821]310:15.6545:0.0340961 [1841]310:12.873:0.00906361 [1835]130:11.7772:0.0673147 [1842]22:8.23657:0.0256749 [1832]211:7.51836:0.0450077 [1844]22:6.40256:0.0549173 [1818]22:5.76164:0.00230666 [1831]-211:4.27048:0.0579937 [1819]22:2.94065:0.0676758 [1820]22:2.52864:0.0392866 [1845]22:2.2628:0.0541929 [1282]-321:1.64258:0.18046 [1504]22:1.55608:0.023542 [1843]22:0.817201:0.07345 [1836]22:0.696542:0.134685 [1837]22:0.307863:0.198276 [1797]22:0.149714:0.141523

The page: 634 particles drawn, 38 with |eta| > 6 on the border; legend b system (9), bbar system (16), primary hadron
(132), decay product (477); net b+bbar |pT| = 20.30 GeV (px = 13.73, py = 14.96), sum |pT| = 208.45 GeV, Delta phi(b,
bbar) = 3.10; b system eta -1.57, phi -2.09; bbar system eta -3.75, phi 1.01; the insets list the 12 hardest particles
within 1.25 x 0.4 of each axis, "+N more" for the others.

The members of the cones (FWLite, the mothers walked up to the first string parton; "product" = a stable descendant of
the B- or the B*+). The b cone: 8 of the 9 products of the B- (dR 0.009 to 0.202; the antineutrino at dR 0.022, pT 37.46,
not counted) and 13 others, 8 photons, 4 charged pions and a K0S: the K0S 0.906 [1236] from the K0 [834] of the b string,
the pi- 0.099 [804] a primary hadron, the pi+ 2.145 [1374] from the Delta++ [1146] (pT 2.80, Delta R = 0.51 from the B- in
chapter 05, outside the cone then), the pi+ 0.478 [1451] from an eta [878], the pi- 0.154 [1348] from a rho0 [1108], the
photons 1.968 [1586] and 0.293 [1593] from the pi0 [1131] and [1147] that were in the chapter-05 cone. The bbar cone: the
16 products of the B*+, all within dR 0.198 and 14 within 0.073 (dR 0.002, 0.009, 0.011, 0.024, 0.026, 0.034, 0.039,
0.045, 0.054, 0.055, 0.058, 0.067, 0.068, 0.073, 0.135, 0.198), the K- 1.643 [1282] from the K*- [967] of chapter 05, and a
photon 0.150 [1797] from a pi0 of an eta. Chapter 05 ledger: the b cone 114.4 GeV, the bbar cone 116.0 GeV (above); the
antineutrino pT 37.46 GeV ("close to the 37.5 GeV").

### Moved, condensed or dropped from the V1 chapter

- V1 "Open problems for Phase-2", "Which decay tables": now the yellow and red blocks of step 2 (evidence above).
- V1 "The lifetime boundary and the displaced vertices": the boundary itself (`limitTau0`, `tau0Max`, 262 fragments, no
  era modifier, the item moved here from chapter 01) is the red block of step 1, with the muon-enriched Phase-2 relval as
  the case that undoes it; the radius `RDecLenCut = 2.9` cm of `g4SimHits_cfi.py`, `LDecLenCut` and the first Phase-2
  inner-tracker layer at 27.5 and 32.5 mm belong to the hand-over to Geant4 and are an open problem of chapter 09 ("The
  40 MeV cut and the decay cylinder" in `chapter_09_G4.tex`), not repeated here. The vertex smearing of the Phase-2 relvals
  (`DBrealisticHLLHC`, the 13 TeV block `HLLHCVtxSmearingParameters`) is in the red blocks of step 4 of chapter 01.
- V1 "The age of the common settings": the CP5 cross sections of 13 TeV are the yellow block of step 1 of chapter 01;
  `Check:epTolErr` is now a paragraph of step 3 (the check of the complete event, our event conserved to 0.7 MeV;
  no box: no sample of the release is known to be affected); `Main:timesAllowErrors`, `SLHA:minMassSM`, `Tune:preferLHAPDF`, `Beams:setProductionScalesFromLHEF`
  concern the whole generator, not the decays, and are not repeated; `ParticleDecays:allowPhotonRadiation` is explained
  in step 1 (no effect on our event) and in the yellow block of step 2 (Pythia8 against PHOTOS).
