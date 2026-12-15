# [E++] Chapter 04, MPI: technical companion

The technical companion of `doc/chapter/chapter_04_MPI.tex` (Rule C of `ConstitutionV2.txt`): the overview of the chapter
and how to run it, then one section per step of the .tex with the Pythia8 parts, the commands and our analysis code, the
new content of the output file, and every number the chapter quotes, copied from `test/04_MPI/out/` or computed by the
FWLite scripts below. All commands are run from `test/` of an initialized CMSSW_15_0_5
(`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

Only what is new with respect to chapters 01-03 is explained here: the `cmsDriver.py` arguments, the `cmsRun` job, the
`GenPartAnalyzer` and `genLedger.py` are in `chapter_01_ME.md`; the analyzer options `drawStages` and `coneR` and the
cones of `genLedger.py` in `chapter_02_PS.md`; `jitjet_prev` in `chapter_03_MnM.md`.

## Overview

One `cmsDriver.py` command writes the GEN configuration of chapter 02 with one more Pythia8 switch,
`PartonLevel:MPI = on`; one `cmsRun` job runs it on one event; the `GenPartAnalyzer` reads the file twice (the display
of the end of the parton level, stage 3, and the page of the shower, stage 2, for the comparison with chapter 02) and
`genLedger.py` writes the ledger. There is no cross-section job (the cross section of the hard process is that of
chapter 01).

```mermaid
flowchart LR
  prev[("03_MnM/out/step1_GEN_03_MnM.root<br/>a link to the file of chapter 02")] -. "jitjet_prev: the chain check" .-> drv
  frag["BBbar_14TeV_TuneCP5_cfi.py<br/>generator fragment"] --> drv["cmsDriver.py -s GEN<br/>PartonLevel:MPI = on"]
  drv --> cfg["step1_GEN_04_MPI_cfg.py"]
  subgraph job["cmsRun step1_GEN_04_MPI_cfg.py, process GEN"]
    gen["generator<br/>Pythia8ConcurrentGeneratorFilter<br/>steps 1-3: MPI, showers, remnants"] --> rest["VtxSmeared, generatorSmeared,<br/>genParticles, GenJets, GenMET,<br/>LHCTransport (chapter_01_ME.md)"]
  end
  cfg --> job
  job --> root[("step1_GEN_04_MPI.root")]
  root --> ana3["GenPartAnalyzer<br/>maxStage=3 drawStages=3 coneR=0.4"] --> pdf3["genPartAnalyzer_04_MPI.pdf<br/>the display of B4"]
  root --> ana2["GenPartAnalyzer<br/>maxStage=3 drawStages=2 coneR=0.4"] --> pdf2["genPartAnalyzer_04_MPI_shower.pdf<br/>figure 4.3(b), step 2"]
  root --> led["genLedger.py"] --> txt["ledger_04_MPI.txt<br/>the ledger of B4"]
  root --> fw["FWLite scripts of this companion<br/>steps 1-3"]
```

### How to run

    ./04_MPI/run_04_MPI.sh              # the whole chapter: cmsDriver.py, cmsRun, two GenPartAnalyzer pages, ledger
    RUN=0 ./04_MPI/run_04_MPI.sh        # only write 04_MPI/step1_GEN_04_MPI_cfg.py
    ANALYZE=0 ./04_MPI/run_04_MPI.sh    # generate, no analyzer / ledger
    REGEN=0 ./04_MPI/run_04_MPI.sh      # keep out/step1_GEN_04_MPI.root, redo only the two pages and the ledger
    CONE_R=0 ./04_MPI/run_04_MPI.sh     # the pages without the cones (default here 0.4, as in chapter 02)

`RUN`, `ANALYZE`: see `chapter_01_ME.md`; `CONE_R`, `DRAW_STAGES`: see `chapter_02_PS.md`. New here: `REGEN=0` (a
variable of `gen_stage` in `common/jitjet_common.sh`) skips the GEN job when its file exists, so that only the analysis
is redone; the GEN file is the same either way (same seeds). The script, after `jitjet_init` and `jitjet_build`
(`chapter_01_ME.md`), calls:

- `jitjet_prev 03_MnM step1_GEN_03_MnM.root`: stops if chapter 03 has not been run (`chapter_03_MnM.md`); the file is
  not read, the generator chapters regenerate the event from one configuration (Rule D2).
- `DRAW_STAGES=3 CONE_R=0.4 gen_stage on on on off off 3 "multiparton interactions and beam remnants"`: ISR, FSR and
  **MPI on**, hadronisation and decays off, stages 1-3 analysed, only the page of stage 3 drawn.
- `CONE_R=0.4 gen_part_pages genPartAnalyzer_04_MPI_shower 2`: the analyzer once more on the same file, the page of
  stage 2 only (step 2).

### The cmsDriver.py command

The header of `04_MPI/step1_GEN_04_MPI_cfg.py` ("with command line options"; output `04_MPI/out/step1_GEN_04_MPI_cfg.driver.log`):

    cmsDriver.py Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py \
      --conditions auto:phase1_2024_realistic --era Run3_2024 --geometry DB:Extended --beamspot DBrealistic \
      -n 1 -s GEN --datatier GEN --eventcontent FEVTDEBUG --fileout file:step1_GEN_04_MPI.root \
      --customise_commands "process.generator.comEnergy = cms.double(13600.0)\nprocess.generator.PythiaParameters.processParameters.extend(['PhaseSpace:pTHatMin = 100', 'PartonLevel:ISR = on', 'PartonLevel:FSR = on', 'PartonLevel:MPI = on', 'HadronLevel:all = off', 'HadronLevel:Hadronize = off', 'HadronLevel:Decay = off'])" \
      --python_filename 04_MPI/step1_GEN_04_MPI_cfg.py --no_exec

Every argument is that of `chapter_01_ME.md`; the only change with respect to chapter 02 is `'PartonLevel:MPI = on'`
(step 1). The script writes the `--python_filename` as an absolute path (as in the header); the relative one above
gives the same file when run from `test/`.

### The cmsRun job

    cd 04_MPI/out
    cmsRun ../step1_GEN_04_MPI_cfg.py > step1_GEN_04_MPI.log 2>&1
    cd ../..

The configuration has the shape described in `chapter_01_ME.md`. New in the log: the block "PYTHIA Multiparton
Interactions Initialization" (sigmaNonDiffractive, pT0, sigmaInteraction), the warning `MultipartonInteractions::init:
maximum increased by factor 1.090` (the upper estimate of the MPI sampling was raised at initialisation), the warning
`SimpleSpaceShower::pT2nextQCD: weight above unity` during the event (printed once, counted 2 times in the "Error and
Warning Messages Statistics"), and in the Info Listing the impact parameter, the enhancement factor and the counts
`Number of MPI = 32, ISR = 28, FSRproc = 64` ("The numbers").

### The analysis of the chapter: the display and the ledger (B4)

    cd 04_MPI/out
    cmsRun ../../common/genPartAnalyzer_cfg.py inputFiles=file:$PWD/step1_GEN_04_MPI.root outputFile=genPartAnalyzer_04_MPI.root \
        maxEvents=1 eventsToProcess=1:1:1 maxStage=3 drawStages=3 pdfFile=genPartAnalyzer_04_MPI.pdf coneR=0.4 \
        sampleLabel="chapter 04_MPI: multiparton interactions and beam remnants|ISR on, FSR on, MPI on|Hadronize off, Decay off|pTHatMin 100 GeV, 13.6 TeV" \
        > genPartAnalyzer_04_MPI.log 2>&1
    cmsRun ../../common/genPartAnalyzer_cfg.py inputFiles=file:$PWD/step1_GEN_04_MPI.root outputFile=genPartAnalyzer_04_MPI_shower.root \
        maxEvents=1 eventsToProcess=1:1:1 maxStage=3 drawStages=2 pdfFile=genPartAnalyzer_04_MPI_shower.pdf coneR=0.4 \
        sampleLabel="chapter 04_MPI: multiparton interactions and beam remnants|ISR on, FSR on, MPI on|Hadronize off, Decay off|pTHatMin 100 GeV, 13.6 TeV" \
        > genPartAnalyzer_04_MPI_shower.log 2>&1
    python3 ../../common/genLedger.py step1_GEN_04_MPI.root --event 1:1:1 > ledger_04_MPI.txt 2> ledger_04_MPI.log
    cd ../..

New in the `GenPartAnalyzer` (`plugins/GenPartAnalyzer.cc`) for a record with MPI (status 31-39), nothing to configure:

- every parton is attributed to the scattering it belongs to (`scatteringOf`): the hard process, one of the MPI, or a
  beam remnant (a final parton whose mother is a beam proton). The walk goes up the mothers through copies, radiators
  and emissions and, from an incoming parton, down the chain of incoming partons to the scattering it initiates: the
  walk of the FWLite function `origin` of step 2. An ISR emission of an MPI is therefore produced at stage 3, not 2.
- the markers show both: the ISR / FSR of the hard process keep their colours (orange / green, the same partons on the
  pages of stage 2 and 3), everything of an MPI is cyan (squares the outgoing partons of the interactions, triangles
  their ISR and FSR), the remnants grey diamonds; the header of stage 3 counts the drawn partons by scattering.
- the cone of stage 3 gives its underlying-event part (UE: MPI and remnants, scalar pT sum), printed as
  `hard process: n=... UE (MPI + remnants): n=... scalar sum pT=...` with the scattering of every member
  (`1 hard, 3 MPI, 6 remnant`).
- with hadronisation off a final parton is written with status 1; the analyzer takes it for the copy with the
  primordial kT (Pythia8 status 62/63, as in chapter 05), produced at stage 3.

| file in `04_MPI/out/` | produced by | content |
|---|---|---|
| `genPartAnalyzer_04_MPI.pdf` | GenPartAnalyzer, `drawStages=3` | 1 page: the 169 partons of the end of the parton level by scattering (b, bbar, 1 hard-process ISR, 11 hard-process FSR, 61 MPI partons, 25 MPI ISR, 56 MPI FSR, 13 remnants; 16 beyond abs(eta) 6 on the border), the cones with their UE part, the inset of the b cone; figure 4.4 (vector PDF, Rule E1) |
| `genPartAnalyzer_04_MPI_shower.pdf` | GenPartAnalyzer, `drawStages=2` | 1 page: the hard process and its own showers (14 partons), the cones; figure 4.3(b), cut to the eta-phi frame with `trim=0 0 170 0,clip` next to `02_PS/out/genPartAnalyzer_02_PS.pdf` |
| `genPartAnalyzer_04_MPI.root`, `..._shower.root` | GenPartAnalyzer (TFileService) | per stage: `etaPhiPt` (TH2, weight pT), `ptB`, `ptBbar`, `ptNet` |
| `genPartAnalyzer_04_MPI.log`, `..._shower.log` | cmsRun | per stage 1-3: the b and bbar copies, the drawn partons by scattering and by origin, the cones with their members (identical stage lines in both logs) |
| `ledger_04_MPI.txt` | `genLedger.py` | the ledger (section "The numbers") |
| `ledger_04_MPI.log` | `genLedger.py` (stderr) | empty |
| `step1_GEN_04_MPI.root`, `.log`, `_cfg.driver.log` | cmsDriver.py, cmsRun | the event; the Pythia8 log; the cmsDriver output |

## Step 1: the multiparton interactions

```mermaid
flowchart LR
  cp5["pythia8CP5Settings<br/>pT0Ref 1.41, ecmPow 0.03344<br/>bProfile 2, coreRadius 0.7634, coreFraction 0.63"] --> init
  st["SigmaTotal:mode 0<br/>sigmaTot 100.309, sigmaEl 21.89 mb"] --> nd["SigmaTotal + SaS diffraction<br/>sigmaND = 55.42 mb"]
  nd --> init["MultipartonInteractions::init<br/>pT0 = 1.44 GeV<br/>sigmaInteraction = 500.67 mb"]
  hard["hard process<br/>pTHat 113.2 GeV"] --> bimp["impact parameter b = 0.31<br/>enhancement factor 3.709"]
  init --> gen["MultipartonInteractions<br/>pT-ordered trials, (1/sigmaND) dsigma/dpT2<br/>down to pTmin 0.2 GeV"]
  bimp --> gen
  gen --> rec["31 MPI: status 31 (in), 33 (out)<br/>124 entries of genParticles"]
```

### The commands

| setting | meaning |
|---|---|
| `'PartonLevel:MPI = on'` (in `--customise_commands`, written by `gen_customise` of `common/jitjet_common.sh` from the third argument of `gen_stage`) | the only setting that differs from chapter 02: Pythia8 generates the multiparton interactions, the primordial kT of every scattering and the full beam remnants. The MPI parameters are those of the tune block already in the fragment (`pythia8CP5Settings`, `chapter_01_ME.md`, step 1); the script sets none of them (table 4.1 of the chapter, from the settings table of the log) |

### Our analysis code

The 31 interactions, their flavours and the momentum fractions of their incoming partons (FWLite, from `test/`):

    python3 - <<'EOF'
    import collections
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    events = Events('04_MPI/out/step1_GEN_04_MPI.root')
    for ev in events:
        ev.getByLabel('genParticles', h); P = h.product()
        print('status codes:', sorted(collections.Counter(p.status() for p in P).items()))
        inc = [p for p in P if p.status() == 31]; out = [p for p in P if p.status() == 33]
        print('MPI: status 31', len(inc), '-> interactions', len(inc) // 2, '; outgoing flavours',
              sorted(collections.Counter(abs(p.pdgId()) for p in out).items()), '; incoming flavours',
              sorted(collections.Counter(abs(p.pdgId()) for p in inc).items()))
        g = collections.defaultdict(list)                      # the two outgoing partons of one MPI share their mothers
        for p in out:
            g[tuple(sorted((p.mother(i).pt(), p.mother(i).pz()) for i in range(p.numberOfMothers())))].append(p)
        for pair in sorted(g.values(), key=lambda q: -max(x.pt() for x in q)):
            print('   MPI pT=%5.2f  %s  eta=%s' % (max(x.pt() for x in pair), sorted(x.pdgId() for x in pair), [round(x.eta(), 2) for x in pair]))
        xs = sorted(p.energy() / 6800. for p in inc); print('x of the MPI initiators: min %.2e median %.2e max %.2e' % (xs[0], xs[len(xs) // 2], xs[-1]))
    EOF

The histogram of figure 4.2 is drawn in TikZ (`\histbar`) from the "MPI pT" lines.

## Step 2: the interleaved evolution with the showers

```mermaid
flowchart LR
  hard["hard process<br/>scale 113.3 GeV"] --> pick
  subgraph loop["PartonLevel: one evolution in falling pT"]
    mpi["MultipartonInteractions<br/>next MPI pT"] --> pick{"the highest<br/>pT wins"}
    isr["SimpleSpaceShower<br/>next ISR pT"] --> pick
    fsr["SimpleTimeShower<br/>next FSR pT"] --> pick
    pick --> upd["update the event<br/>status 31-33, 41-44, 51-53"]
    upd -. "next step" .-> mpi
    upd -. "next step" .-> isr
    upd -. "next step" .-> fsr
  end
  upd --> out["28 ISR, 64 FSR branchings<br/>2 + 10 in the shower of the hard process<br/>26 + 54 in the showers of the MPI"]
```

### The commands

None new: `PartonLevel:ISR = on` and `PartonLevel:FSR = on` as in `chapter_02_PS.md`. The second analyzer job
(`gen_part_pages genPartAnalyzer_04_MPI_shower 2`, the second `cmsRun` of the Overview) draws the page of stage 2 with
`maxStage=3 drawStages=2` (`drawStages`: `chapter_02_PS.md`): in a sample with MPI it holds only the hard process and
its own showers, and the legend keeps the three stages of the sample.

### Our analysis code

The origin of every parton (the scattering it belongs to), the emissions by scattering, the final state by origin and
the trees below the two ISR emissions of the hard process (FWLite, from `test/`). The `origin` function is the walk of
`scatteringOf` in the plugin: up the outgoing line (copies, radiators, emissions) and, from an incoming parton (status
41, 42, 53, 61), down to the incoming parton it branched into, until the status-21/23 or 31/33 parton of a scattering.
An earlier version walked only up the mothers, so that every initial-state emission of an MPI and its radiation counted
as "hard+shower" (57 / 99 partons instead of 14 / 142).

    python3 - <<'EOF'
    import collections
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    events = Events('04_MPI/out/step1_GEN_04_MPI.root')
    for ev in events:
        ev.getByLabel('genParticles', h); P = h.product()
        def origin(p):                                         # the scattering a parton belongs to
            if p.numberOfMothers() and p.mother(0).status() == 4 and p.status() == 1: return 'remnant'
            while p.status() not in (21, 23, 31, 33):          # up the outgoing line (copies, radiators, emissions)
                if p.status() in (41, 42, 53, 61):             # an incoming parton: down to the scattering it initiates
                    p = [p.daughter(i) for i in range(p.numberOfDaughters()) if p.daughter(i).status() in (21, 31, 41, 42, 53, 61)][0]
                else: p = p.mother(0)
            return 'MPI' if p.status() in (31, 33) else 'hard+shower'
        rad = {(q.mother(0).pt(), q.mother(0).pz(), q.mother(0).pdgId()): q.mother(0) for q in P if q.status() == 51}
        print('ISR emissions (status 43) by scattering', dict(collections.Counter(origin(q) for q in P if q.status() == 43)),
              '; FSR branchings by scattering', dict(collections.Counter(origin(m) for m in rad.values())))
        F = [p for p in P if p.status() == 1]
        for sel, name in ((lambda p: True, 'all'), (lambda p: abs(p.eta()) < 2.5, '|eta|<2.5')):
            c = collections.defaultdict(lambda: [0, 0., 0.])
            for p in F:
                if sel(p): o = origin(p); c[o][0] += 1; c[o][1] += p.energy(); c[o][2] += p.pt()
            for o in c: print('%-10s %-12s n=%4d E=%9.1f pT=%7.1f' % (name, o, *c[o]))
        print('sum E=%.3f px=%.3f py=%.3f' % (sum(p.energy() for p in F), sum(p.px() for p in F), sum(p.py() for p in F)))
        key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
        idx = {key(p): i for i, p in enumerate(P)}
        def desc(i, d=0):                                      # the tree below an entry
            p = P[i]; print('  ' * d + '[%d] pdg %d st %d pt %.2f eta %.2f phi %.2f' % (i, p.pdgId(), p.status(), p.pt(), p.eta(), p.phi()))
            for j in range(p.numberOfDaughters()): desc(idx[key(p.daughter(j))], d + 1)
        for i in [i for i in range(len(P)) if P[i].status() == 43 and origin(P[i]) == 'hard+shower']: desc(i)
    EOF

An ISR emission (status 43) is counted once per branching, an FSR branching once per radiator (the mother of the
status-51 pair), as in `genShowerStats.py` of `chapter_02_PS.md`.

## Step 3: the primordial kT and the beam remnants

```mermaid
flowchart LR
  ev["end of the evolution<br/>32 scatterings"] --> kt["BeamRemnants: primordial kT<br/>primordialKTsoft 0.9, primordialKThard 1.8<br/>halfScaleForKT 1.5 GeV (defaults)"]
  kt --> rem["BeamRemnants: remnant flavours<br/>valence quarks + companions<br/>longitudinal sharing"]
  rem --> kin["overall kinematics and colour flow<br/>(couples the two beams)"]
  kin --> cr["ColourReconnection<br/>mode 0, range 5.176"]
  cr --> hepmc["HepMC generator:unsmeared"] --> gp["genParticles<br/>status 61 (64 entries)<br/>final partons status 1 (169)"]
```

### The commands

None new: the primordial kT, the remnants and the colour reconnection come with `PartonLevel:MPI = on` (with the MPI
off, chapters 01-02 have two status-61 copies and a minimal remnant); `BeamRemnants:*` stays at the Pythia8 defaults
(not in the settings table of the log), `ColourReconnection:range = 5.176` comes from CP5.

### Our analysis code

The primordial kT by scattering and the remnants by beam (FWLite, from `test/`). The beam of an entry is the beam
proton (status 4) at the top of its mothers; an incoming parton (status 61) is attributed to its scattering by the
downward walk of step 2.

    python3 - <<'EOF'
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    events = Events('04_MPI/out/step1_GEN_04_MPI.root')
    for ev in events:
        ev.getByLabel('genParticles', h); P = h.product()
        def down(p):                                           # from an incoming parton down to the scattering it initiates
            while p.status() not in (21, 31):
                p = [p.daughter(i) for i in range(p.numberOfDaughters()) if p.daughter(i).status() in (21, 31, 41, 42, 53, 61)][0]
            return p
        def beam(p):                                           # the beam proton (status 4) at the top of the mothers
            while p.status() != 4: p = p.mother(0)
            return 'A' if p.pz() > 0 else 'B'
        k61 = [p for p in P if p.status() == 61]
        k = sorted(p.pt() for p in k61)
        print('primordial kT (status 61): n %d mean %.3f median %.3f max %.3f' % (len(k), sum(k) / len(k), k[len(k) // 2], k[-1]))
        hard = [p for p in k61 if down(p).status() == 21]; mpi = [p.pt() for p in k61 if down(p).status() == 31]
        print('  of the hard process:', [(p.pdgId(), beam(p), round(p.pt(), 3), round(p.energy(), 2), round(p.energy() / 6800., 4)) for p in hard])
        print('  of the MPI: n %d mean %.3f' % (len(mpi), sum(mpi) / len(mpi)))
        for side in 'AB':
            ini = [p for p in k61 if beam(p) == side]
            rem = [p for p in P if p.status() == 1 and p.mother(0).status() == 4 and beam(p) == side]
            Ei, Er = sum(p.energy() for p in ini), sum(p.energy() for p in rem)
            print('beam %s: %d incoming partons E=%.2f (sum of x %.4f); %d remnants E=%.2f %s; sum %.2f' % (
                side, len(ini), Ei, Ei / 6800., len(rem), Er, sorted(p.pdgId() for p in rem), Ei + Er))
        for p in P:
            if p.status() == 1 and p.mother(0).status() == 4: print('   remnant pdg %3d pt=%6.3f eta=%6.2f E=%8.2f' % (p.pdgId(), p.pt(), p.eta(), p.energy()))
        for i in (182, 207, 515, 514): print('idx %d pdg %d status %d pt=%.3f' % (i, P[i].pdgId(), P[i].status(), P[i].pt()))
    EOF

## The output file

The same products as the file of chapter 02 (`edmDumpEventContent` of `02_PS/out/step1_GEN_02_PS.root` and
`04_MPI/out/step1_GEN_04_MPI.root` give identical lists; the list is in `chapter_01_ME.md`): nothing is added or
dropped, the products grow. `edmEventSize -v` (uncompressed / compressed bytes) and FWLite:

| product | chapter 02 | chapter 04 |
|---|---|---|
| file size | 116486 bytes | 173975 bytes |
| `recoGenParticles_genParticles__GEN` | 34 entries, 9051 / 3357 bytes | 745 entries, 149614 / 18706 bytes |
| `edmHepMCProduct_generatorSmeared__GEN` | 9997 / 4722 bytes | 171900 / 43997 bytes |
| `ints_genParticles__GEN` (barcodes) | 2263 / 2206 bytes | 5107 / 3502 bytes |
| `recoGenJets_ak4GenJets__GEN` | 2 jets (114.0, 113.6 GeV) | 22 jets (127.3, 116.4, 15.5 GeV, ...) |
| `recoGenJets_ak8GenJets__GEN` | 2 jets | 23 jets (138.7, 122.7, 20.5 GeV, ...) |

The generator jets of this file cluster partons (the MPI, the radiation and the remnants make 20 more jets above
`jetPtMin = 3`);
the jets of the book are those of chapter 07, made from the stable particles of chapter 06. New status codes in
`genParticles` (the "status codes" line of step 1; meanings from `ParticleProperties.xml`): 31 and 33 (incoming and
outgoing partons of the MPI), 41-44 (the ISR, which the draw of chapter 02 did not have), 53 ("copy of recoiler when this
is incoming parton", 9 entries), and 61 for all 64 incoming partons instead of 2.

## The numbers

Every number quoted in `chapter_04_MPI.tex`, with the file it comes from, in the order of the chapter.

### B1 and B2

From the ledgers below: 169 / 11 final-state partons; visible energy 2670.8 -> 5740.0 GeV; scalar pT +250.5 GeV; record of
chapter 02: 34 entries, 11 final; hard process (status 21-23): x = 0.0022 and 0.3901, sqrt(s_hat) = 396.1 GeV, b and bbar pT
113.2 GeV at eta -1.44 and -3.75 (the same "hard process" lines in `ledger_02_PS.txt` and `ledger_04_MPI.txt`); the b of
chapter 02 at 46.9 GeV after five FSR emissions (`02_PS/out/genPartAnalyzer_02_PS.log`, `step1_GEN_02_PS.log`
`FSRproc = 5`). `03_MnM/out/step1_GEN_03_MnM.root` is a symbolic link to `../../02_PS/out/step1_GEN_02_PS.root`
(`03_MnM/run_03_MnM.sh`, line 42).

### Step 1: the Pythia8 log (`04_MPI/out/step1_GEN_04_MPI.log`)

    *-------  PYTHIA Multiparton Interactions Initialization  ---------*
    |                   sigmaNonDiffractive =    55.42 mb              |
    |    pT0 =  1.44 gives sigmaInteraction =   500.67 mb: accepted    |
    PYTHIA Warning in MultipartonInteractions::init: maximum increased by factor 1.090

    Beam A: id =   2212, pz =  6.800e+03, e =  6.800e+03, m =  9.383e-01.
    Beam B: id =   2212, pz = -6.800e+03, e =  6.800e+03, m =  9.383e-01.
    In 1: id =   -2, x =  2.174e-03, pdf =  1.145e+00 at Q2 =  1.284e+04.
    In 2: id =    2, x =  3.901e-01, pdf =  2.107e-01 at same Q2.
    Subprocess q qbar -> b bbar with code 124 is 2 -> 2.
    It has sHat =  1.569e+05,    tHat = -1.428e+05,    uHat = -1.409e+04,
          pTHat =  1.132e+02,   m3Hat =  4.800e+00,   m4Hat =  4.800e+00,
       thetaHat =  2.533e+00,  phiHat =  9.905e-01.
        alphaEM =  7.837e-03,  alphaS =  1.143e-01    at Q2 =  1.284e+04.
    Impact parameter b =  3.136e-01 gives enhancement factor =  3.709e+00.
    Max pT scale for MPI =  1.133e+02, ISR =  1.133e+02, FSR =  1.133e+02.
    Number of MPI =    32, ISR =    28, FSRproc =    64, FSRreson =     0.

The settings changed from the Pythia8 8.311 defaults (the same log; the MPI, colour-reconnection and cross-section
lines of table 4.1; the full table is in the log and in `chapter_01_ME.md`):

    | ColourReconnection:range                      |                  5.17600 |      1.80000         0.0    10.00000 |
    | MultipartonInteractions:alphaSorder           |                        2 |            1           0           3 |
    | MultipartonInteractions:alphaSvalue           |                  0.11800 |      0.13000   0.0600000     0.25000 |
    | MultipartonInteractions:bProfile              |                        2 |            3           0           4 |
    | MultipartonInteractions:coreFraction          |                  0.63000 |      0.50000         0.0     1.00000 |
    | MultipartonInteractions:coreRadius            |                  0.76340 |      0.40000     0.10000     1.00000 |
    | MultipartonInteractions:ecmPow                |                0.0334400 |      0.21500         0.0     0.50000 |
    | MultipartonInteractions:pT0Ref                |                  1.41000 |      2.28000     0.50000    10.00000 |
    | SigmaTotal:mode                               |                        0 |            1           0           4 |
    | SigmaTotal:sigmaEl                            |                 21.89000 |     25.00000         0.0             |
    | SigmaTotal:sigmaTot                           |                100.30900 |    100.00000         0.0             |
    | SigmaTotal:zeroAXB                            |                      off |           on                         |

`MultipartonInteractions:ecmRef` (default 7000.0, `MultipartonInteractions.xml` line 217), `pTmin` (default 0.2, line
228), `ColourReconnection:mode` (default 0) and every `BeamRemnants:*` are not in the table, i.e. at their defaults. The
same lines in `02_PS/out/step1_GEN_02_PS.log` (MPI off): `Max pT scale for MPI = 1.360e+04, ISR = 1.133e+02, FSR =
1.133e+02.` and `Number of MPI = 1, ISR = 0, FSRproc = 5, FSRreson = 0.` (the "1" is the hard process).

### Step 1: the regulator, the non-diffractive cross section, the mean number of interactions (derived)

    pT0 = pT0Ref (sqrt(s) / ecmRef)^ecmPow       (MultipartonInteractions.xml, lines 195 and 635)
      CP5 (1.41, 0.03344):      7 TeV 1.4100   13 TeV 1.4395   13.6 TeV 1.4417 ("pT0 = 1.44")   14 TeV 1.4431 GeV
      Monash (2.28, 0.215):                    13 TeV 2.6046   13.6 TeV 2.6300                  14 TeV 2.6464 GeV
      CUETP8M1 (2.4024, 0.25208):              13 TeV 2.8081   13.6 TeV 2.8402                  14 TeV 2.8611 GeV
    python3 -c "for e in (7000.,13000.,13600.,14000.): print(e, 1.41*(e/7000.)**0.03344, 2.28*(e/7000.)**0.215, 2.4024*(e/7000.)**0.25208)"
    13.6 -> 14 TeV: CP5 +0.097 %, Monash +0.62 %, CUETP8M1 +0.73 %; 13 -> 14 TeV: CP5 +0.25 %, CUETP8M1 +1.9 %
    CUETP8M1 / CP5 at 13.6 TeV: 2.8402 / 1.4417 = 1.97 ("twice"); ecmPow 0.215 / 0.03344 = 6.4 ("six times smaller")

    mean number of interactions of a non-diffractive collision: sigmaInteraction / sigmaND = 500.67 / 55.42 = 9.03
    expected at the impact parameter of the event: 3.709 x 9.03 = 33.5; observed 31 (+ the hard process = 32)

The rate: `MultipartonInteractions.xml` line 657, `d(Prob)/d(pT2) = (1/sigma_ND) * N/(pT^2 + r * pT0^2)^2 * ("Sudakov")`;
line 684, "Based on the hard pT scale of the first interaction, and enhancement/depletion factor is picked, which
multiplies the rate of subsequent interactions". `EventInformation.xml`, `Info::bMPI()`: b "rescaled so that the
average should be unity for minimum-bias events"; `Info::enhanceMPI()`: "the average is normalized to be unity for
minimum-bias events" (and, `enhanceMPIavg`, "normalized to average value unity for nondiffractive events"). The 33.5
neglects the rescaling of the PDFs by the momentum already taken out (`BeamRemnants.xml`, Introduction), hence "about 33".

The non-diffractive cross section: `TotalCrossSections.xml` lines 125-127, "the total cross section subtracted by the
elastic and various diffractive ones gives the inelastic nondiffractive cross section"; line 90, `SigmaTotal:mode = 0`
"set as fixed values"; `SigmaDiffractive:mode` default 1 (SaS, line 108), damped (`SigmaDiffractive:dampen` default on,
`sigma_new(s) = sigma_old(s) * sigma_max / (sigma_old(s) + sigma_max)`: a function of s only; "a reduced diffractive cross
section automatically translates into an increased nondiffractive one, such that the total (and elastic) cross section
remains fixed"). The diffractive cross sections at 13.6 TeV with the same CP5 block, from the process table of the
minimum-bias job of chapter 08 (`08_PU/out/step1_GEN_MinBias_08_PU.log`, lines 105-109):

    | non-diffractive                                101 |   5.542e+01 |
    | A B -> X B single diffractive                  103 |   6.432e+00 |
    | A B -> A X single diffractive                  104 |   6.432e+00 |
    | A B -> X X double diffractive                  105 |   8.848e+00 |
    | A B -> A X B central diffractive               106 |   1.285e+00 |

    diffractive: 6.432 + 6.432 + 8.848 + 1.285 = 22.997 mb ("23.00")
    check: 100.309 - 21.89 - 22.997 = 55.422 mb = sigmaNonDiffractive of both logs (55.42)
    13.6 TeV block: 101.037 - 22.08 - 22.997 = 55.960 mb; 55.960 / 55.422 = 1.0097
    500.67 / 55.960 = 8.947 ("8.95") against 9.034 ("9.03"): +0.96 % with the 2017 block ("1.0 %")

The minimum-bias comparison (`08_PU/out/genstats_08_PU.txt`): `== 1000 events, beam energy 6800 GeV`, `process shares: ND
722 (72.2%), SD 161 (16.1%), DD 105 (10.5%), CD 12 (1.2%)`, `interactions mean 6.59 median 3.00 min 1.00 max 45.00`
(`common/minBiasGenStats.py`: interactions = 1 + (status-31 partons) / 2, the count of this chapter); 31 / 6.59 = 4.7
("more than four times").

### Step 1: the 31 multiparton interactions (the FWLite script of step 1)

    status codes: [(1, 169), (4, 2), (21, 2), (23, 2), (31, 62), (33, 62), (41, 28), (42, 28), (43, 28), (44, 106), (51, 128), (52, 55), (53, 9), (61, 64)]
    MPI: status 31 62 -> interactions 31 ; outgoing flavours [(1, 7), (2, 11), (3, 4), (4, 1), (21, 39)] ; incoming flavours [(1, 7), (2, 11), (3, 4), (4, 1), (21, 39)]
       MPI pT= 6.65  [3, 21]  eta=[1.32, -1.62]
       MPI pT= 6.13  [21, 21]  eta=[1.41, 3.28]
       MPI pT= 4.39  [21, 21]  eta=[-1.99, -0.05]
       MPI pT= 4.10  [1, 21]  eta=[4.7, -5.04]
       MPI pT= 4.01  [21, 21]  eta=[1.91, 2.21]
       MPI pT= 3.58  [21, 21]  eta=[3.08, -4.7]
       MPI pT= 2.57  [21, 21]  eta=[-0.11, -2.42]
       MPI pT= 2.45  [2, 21]  eta=[2.83, -3.87]
       MPI pT= 2.23  [21, 21]  eta=[6.81, 2.29]
       MPI pT= 2.05  [1, 21]  eta=[-2.98, -3.12]
       MPI pT= 1.95  [-2, -1]  eta=[-0.89, -2.88]
       MPI pT= 1.93  [-4, 21]  eta=[4.14, -3.25]
       MPI pT= 1.03  [-1, 21]  eta=[6.05, 4.29]
       MPI pT= 0.98  [-2, 21]  eta=[-2.65, -5.65]
       MPI pT= 0.97  [2, 21]  eta=[7.66, 5.23]
       MPI pT= 0.87  [1, 21]  eta=[6.48, 3.45]
       MPI pT= 0.81  [-1, 3]  eta=[5.17, -6.1]
       MPI pT= 0.80  [2, 3]  eta=[-5.01, -8.27]
       MPI pT= 0.77  [2, 21]  eta=[6.46, 5.27]
       MPI pT= 0.73  [-3, 2]  eta=[5.18, -4.01]
       MPI pT= 0.67  [2, 21]  eta=[6.72, -3.41]
       MPI pT= 0.56  [-2, 1]  eta=[1.87, 2.2]
       MPI pT= 0.51  [21, 21]  eta=[4.07, 0.75]
       MPI pT= 0.51  [21, 21]  eta=[-3.0, 2.44]
       MPI pT= 0.50  [21, 21]  eta=[0.05, -5.47]
       MPI pT= 0.48  [2, 21]  eta=[3.6, -4.6]
       MPI pT= 0.37  [21, 21]  eta=[4.22, 6.75]
       MPI pT= 0.37  [-2, 21]  eta=[6.48, -3.57]
       MPI pT= 0.30  [21, 21]  eta=[2.95, 4.46]
       MPI pT= 0.24  [21, 21]  eta=[6.61, -6.38]
       MPI pT= 0.24  [21, 21]  eta=[-6.81, 5.53]
    x of the MPI initiators: min 2.87e-07 median 2.96e-03 max 2.39e-01

Histogram of figure 4.2 (pT of the pair): < 0.5 GeV: 7; 0.5-1: 11; 1-2: 3; 2-4: 5; > 4: 5 (31 in total; 18 below 1 GeV,
5 above 4 GeV; the pair printed `0.50` has pT = 0.4975 GeV and is in the first bin). The hardest, `[3, 21]`, is s g -> s g
(flavour is conserved in a 2 -> 2 QCD scattering with a quark and a gluon out). The median x of the 62 initiators is the
mean of the two middle values, 2.94e-03 (the script prints the upper one); the chapter writes 2.9e-3. Status 31 and 33
are 62 each: the 124 entries of the "MPI (31-39)" line of the ledger.

### Step 2: the emissions by scattering and the two showers

The FWLite script of step 2:

    ISR emissions (status 43) by scattering {'hard+shower': 2, 'MPI': 26} ; FSR branchings by scattering {'hard+shower': 10, 'MPI': 54}
    all        hard+shower  n=  14 E=   2862.2 pT=  266.8
    all        MPI          n= 142 E=   8954.8 pT=  207.9
    all        remnant      n=  13 E=   1783.0 pT=    6.5
    |eta|<2.5  hard+shower  n=  13 E=    392.3 pT=  150.5
    |eta|<2.5  MPI          n=  66 E=    249.3 pT=  103.8
    |eta|<2.5  remnant      n=   1 E=      0.5 pT=    0.3
    sum E=13600.000 px=-0.000 py=0.000

and the trees of the two ISR emissions of the hard process (status 43, chain leading to the hard process), abridged:

    [10] pdg 21 st 43 pt 8.58 eta -1.93 phi -1.55            the first ISR gluon, Delta R = 0.64 from the b at stage 2
      ... [214] sbar 3.50 -> [516]; [372] g 1.74 -> [527]; [373] g 5.32 -> [519]; [235] g 15.35 -> [520]; [236] g 2.92 -> [523]
      ... and [522] s 4.40, [524] g 7.57, [518] g 0.55 outside the b cone
    [16] pdg 21 st 43 pt 15.41 eta 1.61 phi 1.71             the second ISR gluon
      [205] 51 -> [285] 52 -> [326] g 12.05 (status 52, eta 1.60) -> [517] g 12.35 (status 1, eta 1.57)

[10] branches into gluons and an s sbar pair; its radiator line ends in a g -> s sbar splitting, so none of its final
partons keeps the ISR label (they are drawn as hard-process FSR), and five of them are the five partons next to the b in
the b cone of stage 2 (`[235]` 15.35, `[373]` 5.32, `[214]` 3.50, `[236]` 2.92, `[372]` 1.74 GeV). [16] ends as the one
"hard-process ISR" parton of the pages, 12.0 GeV at stage 2 (12.3 GeV at stage 3).

The stage-2 lines of the two analyzer logs (`04_MPI/out/genPartAnalyzer_04_MPI_shower.log`, identical in
`genPartAnalyzer_04_MPI.log`; `02_PS/out/genPartAnalyzer_02_PS.log`, run with `coneR=0.4`):

    04: stage 2 (partonShower): nParticles=14 | b quark (status 52): pt=91.5874 eta=-1.57249 phi=-2.08354 idx=[182] | #bar{b} quark (status 52): pt=118.574 eta=-3.72888 phi=1.01942 idx=[207] | net b+bbar: |sum pT|=27.2853 (px=17.1858 py=21.1929) scalar sum pT=210.162
    04: by scattering (stage 2): hard process 14, MPI 0 (of 31 interactions), beam remnants 0, none 0 | by origin drawn: hard process 2; hard-process ISR 1; hard-process FSR 11
    04: cone dR<0.4 (stage 2) | around b: n=6 pt=120.27 eta=-1.58969 phi=-2.08609 scalar sum pT=120.405 members [idx]pdg:pt:dR:scattering(1 hard, 3 MPI, 6 remnant) = [182]5:91.5874:4.44089e-16:1 [235]21:15.3477:0.0675868:1 [373]21:5.31642:0.295817:1 [214]-3:3.50206:0.195194:1 [236]21:2.91632:0.363979:1 [372]21:1.73549:0.340223:1 | around bbar: n=1 pt=118.574 ... = [207]-5:118.574:4.44089e-14:1
    02: stage 2 (partonShower): nParticles=7 | b quark (status 52): pt=46.8792 eta=-1.36616 phi=-2.18942 idx=[20] | #bar{b} quark (status 23): pt=113.221 eta=-3.75298 phi=0.990547 idx=[4] | net b+bbar: |sum pT|=66.4005 (px=34.8855 py=56.498) scalar sum pT=160.1
    02: cone dR<0.4 (stage 2) | around b: n=6 pt=113.221 eta=-1.45084 phi=-2.15105 scalar sum pT=113.414 members [idx]pdg:pt:dR = [20]5:46.8792:0 [18]21:43.1201:0.161834 [19]21:9.65485:0.129597 [17]-1:6.28181:0.311934 [16]21:5.01816:0.127676 [12]1:2.46026:0.0498073 | around bbar: n=1 pt=113.221 ... = [4]-5:113.221:3.06422e-14

Table 4.2: differences 91.59 - 46.88 = +44.71, 118.57 - 113.22 = +5.35, 27.29 - 66.40 = -39.12, 120.27 - 113.22 = +7.05;
the emission counts from the two "Number of MPI" lines; 2 + 26 = 28 and 10 + 54 = 64. `05_Had/out/step1_GEN_05_Had.log` has
the same MPI initialisation and the same `Number of MPI = 32, ISR = 28, FSRproc = 64` (chapters 05 and 06 identical at
parton level).

### Step 3: the primordial kT and the beam remnants (the FWLite script of step 3)

    primordial kT (status 61): n 64 mean 1.085 median 0.773 max 3.889
      of the hard process: [(-2, 'A', 0.584, 53.51, 0.0079), (2, 'B', 2.755, 2808.71, 0.413)]
      of the MPI: n 62 mean 1.066
    beam A: 32 incoming partons E=5764.66 (sum of x 0.8477); 7 remnants E=1034.28 [-3, -1, -1, 1, 1, 2, 2]; sum 6798.94
    beam B: 32 incoming partons E=6052.36 (sum of x 0.8901); 6 remnants E=748.70 [-2, -2, -2, 1, 2, 2]; sum 6801.06
       remnant pdg   2 pt= 0.737 eta=  7.03 E=  416.11
       remnant pdg  -1 pt= 0.565 eta=  4.52 E=   25.93
       remnant pdg   1 pt= 0.626 eta=  6.74 E=  265.17
       remnant pdg   2 pt= 0.630 eta=  3.55 E=   10.97
       remnant pdg  -3 pt= 0.867 eta=  6.22 E=  217.72
       remnant pdg   1 pt= 0.707 eta=  5.08 E=   57.11
       remnant pdg  -1 pt= 0.402 eta=  5.32 E=   41.27
       remnant pdg   2 pt= 0.298 eta= -7.69 E=  324.54
       remnant pdg   1 pt= 0.295 eta= -0.65 E=    0.49
       remnant pdg  -2 pt= 0.204 eta= -4.37 E=    8.08
       remnant pdg  -2 pt= 0.496 eta= -7.25 E=  350.24
       remnant pdg  -2 pt= 0.518 eta= -5.51 E=   63.96
       remnant pdg   2 pt= 0.169 eta= -2.76 E=    1.39
    idx 182 pdg 5 status 52 pt=91.587
    idx 207 pdg -5 status 52 pt=118.574
    idx 515 pdg 5 status 1 pt=91.744
    idx 514 pdg -5 status 1 pt=116.356

The width of the primordial kT (`BeamRemnants.xml`, "Primordial kT": `sigma = (sigma_soft * Q_half + sigma_hard * Q) /
(Q_half + Q) * m / (m + m_half * y_damp)`, Q "the hard-process renormalization scale for the hardest process and the pT
scale for subsequent multiparton interactions"; defaults `primordialKTsoft` 0.9, `primordialKThard` 1.8,
`halfScaleForKT` 1.5, `halfMassForKT` 1.0, `reducedKTatHighY` 0.5): hard process, Q = 113.3 GeV (the renormalization
scale of the log, Q2 = 1.284e4): (0.9 x 1.5 + 1.8 x 113.3) / (1.5 + 113.3) = 205.29 / 114.8 = 1.788 GeV ("1.79"); an MPI
of pT = 0.5 GeV: (1.35 + 0.9) / 2.0 = 1.125 GeV, before the mass damping m / (m + m_half y_damp).

Derived: the b moves 91.744 - 91.587 = +0.157 GeV ("0.15"), the bbar 116.356 - 118.574 = -2.218 GeV ("2.2"); net b+bbar
27.29 -> 25.08 GeV (the analyzer log, stage 2 and 3). The x of the hard initiators: 53.51 / 6800 = 0.0079 (beam A, the
sea ubar, 0.00217 at the hard scattering) and 2808.71 / 6800 = 0.413 (beam B, the valence u, 0.390 at the hard
scattering); the difference is the momentum the ISR chain gave away. Beam by beam the sums are 6798.94 and 6801.06 GeV:
`BeamRemnants.xml` (Introduction), the `BeamRemnants` class assigns "the relative longitudinal momentum sharing among
the remnants, and constructing the overall kinematics and colour flow. This step couples the two sides of an event";
the event total is 5764.66 + 1034.28 + 6052.36 + 748.70 = 13600.00 GeV. The remnants: 1034.28 + 748.70 = 1782.98 GeV
("1783.0"), 1783.0 / 13600 = 13.1 % ("13 %"); chapter 01: 80 % (`chapter_01_ME.md`, "Step 3"). The incoming partons of
the hard process carry 53.51 + 2808.71 = 2862.2 GeV, the energy of its 14 final partons; those of the MPI 11817.0 -
2862.2 = 8954.8 GeV. Eleven remnants with abs(eta) > 3.5 (all but eta -0.65 and -2.76); the two hardest 416.11 GeV (eta
7.03) and 350.24 GeV (eta -7.25). Chapter 01 remnants: ud_1 (2103) and ud_0 (2101) diquarks (`chapter_01_ME.md`). The
companion rule: `BeamRemnants.xml`, `BeamRemnants:companionPower`, "When a sea quark has been found, a companion antisea
quark ought to be nearby in x". In `05_Had/out/step1_GEN_05_Had.root` the same 13 partons carry status 63 and the 156
others status 62; the stage-3 line of `05_Had/out/genPartAnalyzer_05_Had.log`:

    stage 3 (mpiBeamRemnants): nParticles=169 | b quark (status 62): pt=91.7437 eta=-1.56979 phi=-2.08372 idx=[515] | #bar{b} quark (status 62): pt=116.356 eta=-3.74787 phi=1.01139 idx=[514] | net b+bbar: |sum pT|=25.0768 (px=16.727 py=18.6829) scalar sum pT=208.1

Colour reconnection: `ColourReconnection.xml`: "The colour flows in the separate subprocesses defined in the
multiparton-interactions scenario are tied together via the assignment of colour flow in the beam remnant"; mode 0 "The
MPI-based original Pythia 8 scheme", `range` default 1.8; "the partons of the lower-pT system are added to the strings
defined by the higher-pT system in such a way as to give the smallest total string length". `reco::GenParticle` has no
colour member (the record of `chapter_01_ME.md`, step 3).

### Ledger and display: the ledger (`04_MPI/out/ledger_04_MPI.txt`, in full)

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

The "before" column is `02_PS/out/ledger_02_PS.txt`:

    == genLedger step1_GEN_02_PS.root event 1:1:1: 34 particles in genParticles
    record by status group:
      hard process (21-29)            4
      FSR (51-59)                    15
      beam remnants (61-69)           2
      final state (status 1)         11
    final state (status 1): n=11 sumE=13600.0 GeV sumPt=230.7 GeV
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

Differences (04 minus 02): record +711 entries; final state +158 partons, 0.0 GeV, +250.5 GeV pT; |eta|<2.5 +74 / +385.2 /
+140.8; 2.5-3.0 +17 / +190.5 / +22.3; 3.0-5.2 +49 / +2493.5 / +69.0; 5.2-5.5 +3 / +245.3 / +2.5; >5.5 +15 / -3314.5 / +16.0;
visible +140 / +3069.2 / +232.0 ("more than three TeV"); b cone +3 / +68.4 / +13.7; bbar cone +1 / +72.0 / +3.1.

### Ledger and display: the analyzer log (`04_MPI/out/genPartAnalyzer_04_MPI.log`, stage 3)

    == GenPartAnalyzer run:lumi:event 1:1:1 nGenParticles=745 nStatus1=169 hard b idx=5 hard bbar idx=4
      stage 3 (mpiBeamRemnants): nParticles=169 | b quark (status 1): pt=91.7437 eta=-1.56979 phi=-2.08372 idx=[515] | #bar{b} quark (status 1): pt=116.356 eta=-3.74787 phi=1.01139 idx=[514] | net b+bbar: |sum pT|=25.0768 (px=16.727 py=18.6829) scalar sum pT=208.1
      by scattering (stage 3): hard process 14, MPI 142 (of 31 interactions), beam remnants 13, none 0 | by origin drawn: hard process 2; hard-process ISR 1; hard-process FSR 11; MPI parton 61; MPI ISR 25; MPI FSR 56; beam remnant 13
      cone dR<0.4 (stage 3) | around b: n=9 pt=127.253 eta=-1.58967 phi=-2.09225 scalar sum pT=127.526 hard process: n=6 pt=120.48 scalar sum pT=120.616 UE (MPI + remnants): n=3 scalar sum pT=6.9105 members [idx]pdg:pt:dR:scattering(1 hard, 3 MPI, 6 remnant) = [515]5:91.7437:4.44089e-16:1 [520]21:15.3744:0.0674676:1 [519]21:5.33019:0.295186:1 [548]-2:3.72603:0.267234:3 [516]-3:3.50953:0.194818:1 [523]21:2.91884:0.363519:1 [581]21:2.2518:0.386309:3 [527]21:1.73925:0.339568:1 [640]21:0.932667:0.350387:3 | around bbar: n=2 pt=117.121 eta=-3.74775 phi=1.01223 scalar sum pT=117.127 hard process: n=1 pt=116.356 scalar sum pT=116.356 UE (MPI + remnants): n=1 scalar sum pT=0.770667 members [idx]pdg:pt:dR:scattering(1 hard, 3 MPI, 6 remnant) = [514]-5:116.356:5.68434e-14:1 [637]-4:0.770667:0.130228:3

The page prints the header "169 particles drawn: hard process + showers 14, MPI + showers 142, beam remnants 13, 16 with
|eta| > 6 drawn on the border (x)" and the legend b system (1), bbar system (1), hard-process ISR (1), hard-process FSR
(11), MPI parton (61), MPI ISR (25), MPI FSR (56), beam remnant (13). Derived: UE share of the b cone 6.91 / 127.53 = 5.4 %
("5 %"), of the bbar cone 0.77 / 117.13 = 0.66 % ("less than one per cent"); b cone against chapter 02: 127.3 - 113.6 =
+13.7 GeV = 6.8 (UE, 127.25 - 120.48, vector) + 6.9 (shower, 120.48 - 113.6); UE in the tracker (103.8 + 0.3) / 254.5 =
41 % ("two fifths").

The UE partons of the cones, by ancestry (FWLite, from `test/`; indices of `genParticles`):

    python3 - <<'EOF'
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    events = Events('04_MPI/out/step1_GEN_04_MPI.root')
    for ev in events:
        ev.getByLabel('genParticles', h); P = h.product()
        key = lambda p: (p.pdgId(), p.status(), round(p.energy(), 6), round(p.pz(), 6))
        idx = {key(p): i for i, p in enumerate(P)}
        for i in (548, 581, 640, 637):                         # the UE members of the cones (genPartAnalyzer_04_MPI.log)
            p = P[i]; chain = []
            while p.numberOfMothers() > 0 and len(chain) < 40:
                chain.append('[%d]%d/%d/%.2f' % (idx[key(p)], p.pdgId(), p.status(), p.pt()))
                if p.status() in (21, 23, 31, 33): break
                p = p.mother(0)
            print(' <- '.join(chain))
    EOF

    [548]-2/1/3.73 <- [158]-2/44/3.47 <- [37]-2/43/3.52 <- [34]-2/41/0.00 <- [155]-2/42/0.00 <- [545]-2/61/1.39
    [581]21/1/2.25 <- [462]21/44/2.28 <- [421]21/51/2.29 <- [250]21/51/3.10 <- [165]21/44/2.92 <- [92]21/44/2.91 <- [63]21/43/2.92 <- [60]21/41/0.00 <- ... <- [578]21/61/1.36
    [640]21/1/0.93 <- [387]21/51/1.02 <- [381]21/51/1.79 <- [274]21/51/2.08 <- [184]21/51/2.01 <- [172]-4/44/2.58 <- [147]-4/44/1.93 <- [143]-4/33/1.93
    [637]-4/1/0.77 <- [383]-4/52/0.89 <- [183]-4/51/1.03 <- [172]-4/44/2.58 <- [147]-4/44/1.93 <- [143]-4/33/1.93

[548] (ubar, 3.73 GeV) and [581] (gluon, 2.25 GeV) come from ISR emissions (status 43) whose incoming chains lead to two
MPI (the downward walk of step 2); [640] (gluon, 0.93 GeV) is radiated by the cbar [143], the outgoing cbar (pT 1.93
GeV, eta -3.25) of the interaction `MPI pT= 1.93 [-4, 21]` of step 1, which itself ends as [637] (0.77 GeV) in the bbar
cone (Delta R = 0.13): one soft interaction in both cones.

### The release files of the yellow and red blocks (`$CMSSW_RELEASE_BASE/src`, CMSSW_15_0_5)

Everything below was read in the release CMSSW_15_0_5 (`$CMSSW_RELEASE_BASE/src`, its Pythia8 8.311 external in
`$PYTHIA8DATA` = `/cvmfs/cms.cern.ch/el9_amd64_gcc12/external/pythia8/311-62f197bacb831a8defc23e576ff6b2ab/share/Pythia8/xmldoc`)
on 13 December 2026, not in the CMSSW development branch (Rule D6). Every `grep` is restricted to the package directories
named.

Step 1, yellow (a 13 TeV cross section in the MPI rate):

- `Configuration/Generator/python/MCTunes2017/PythiaCP5Settings_cfi.py`: `SigmaTotal:mode = 0`, `SigmaTotal:sigmaEl =
  21.89`, `SigmaTotal:sigmaTot = 100.309`; `Configuration/Generator/python/MCTunesRun3ECM13p6TeV/PythiaCP5Settings_cfi.py`:
  identical except `sigmaEl = 22.08`, `sigmaTot = 101.037` (the `diff` is in `chapter_01_ME.md`). Imported by our fragment
  (`JitJetSW/Configuration/GenProduction/python/BBbar_14TeV_TuneCP5_cfi.py`) and by
  `Configuration/Generator/python/MinBias_14TeV_pythia8_TuneCP5_cfi.py` line 3
  (`from Configuration.Generator.MCTunes2017.PythiaCP5Settings_cfi import *`).
- The Pythia8 documentation and the numbers of "Step 1: the regulator, the non-diffractive cross section" above.

Step 1, red (the 14 TeV extrapolation of the MPI):

- `MultipartonInteractions.xml` lines 221-224: `MultipartonInteractions:ecmPow` default 0.215 (the Monash value: `Tune:pp`
  default 14 = Monash 2013, `Tunes.xml`); CP5 `ecmPow=0.03344`; the pT0 numbers above.
- `TotalCrossSections.xml` line 90: `SigmaTotal:mode = 0` "Make your own choices (the "own model"), set as fixed values";
  lines 141-143: "The default values are in the right ballpark for LHC physics, but precise numbers depend on the
  energy used".
- `grep -rlnE "toModify|toReplaceWith" --include=*.py $CMSSW_RELEASE_BASE/src/Configuration/Generator/python
  $CMSSW_RELEASE_BASE/src/GeneratorInterface/*/python`: no file (2026-12-13).

Step 1, red (two underlying-event models in one Phase-2 event):

- `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`: `upgradeFragments = OrderedDict([` line 3255;
  line 3286 `('QCD_Pt_3000_3500_14TeV_TuneCUETP8M1_cfi', UpgradeFragment(Kby(9,50),'QCD_Pt_3000_3500_14TeV'))`, line 3287
  `('QCD_Pt_80_120_14TeV_TuneCUETP8M1_cfi', ...)`, line 3309 `('QCD_Pt_600_800_14TeV_TuneCUETP8M1_cfi', ...)`; line 3296
  `MinBias_14TeV_pythia8_TuneCP5_cfi`, line 3299 `QCDForPF_14TeV_TuneCP5_cfi`. The census of the 52 `14TeV` fragments
  (37 CP5, 12 CUETP8M1, 2 Pythia6 Z2*, 1 ExHuME) is in `chapter_01_ME.md`.
- `Configuration/Generator/python/QCD_Pt_80_120_14TeV_TuneCUETP8M1_cfi.py` line 3: `from
  Configuration.Generator.Pythia8CUEP8M1Settings_cfi import *`; `Configuration/Generator/python/Pythia8CUEP8M1Settings_cfi.py`
  lines 7-9: `MultipartonInteractions:pT0Ref=2.4024`, `ecmPow=0.25208`, `expPow=1.6` (no `PDF:pSet`: the Pythia8 default
  13, NNPDF2.3 QCD+QED LO, `chapter_01_ME.md`).
- `Configuration/PyReleaseValidation/python/relval_steps.py` line 4605 `key='MinBias_14TeV_pythia8_TuneCP5'+'_'+ds`,
  line 4617 `PUDataSets[ds]={'-n':10,'--pileup':'AVE_200_BX_25ns','--pileup_input':'das:/RelValMinBias_14TeV/%s/GEN-SIM'%(name,)}`
  (the `Run4` branch).

Step 1, red (the uncertainty of the MPI model is never run):

- `Configuration/Generator/python/MinBias_14TeV_pythia8_TuneCP5_cfi.py` line 16 `'SoftQCD:inelastic = on'`, line 3 the
  2017 CP5 block, line 11 `comEnergy = cms.double(14000.0)`.
- `Configuration/Generator/python/MCTunes2017/`: `PythiaCP5TuneUpSettings_cfi.py` lines 9-12 `pT0Ref=1.407`,
  `coreRadius=0.6671`, `coreFraction=0.4281`, `ColourReconnection:range=4.881` (line 7 `ecmPow=0.03344`);
  `PythiaCP5TuneDownSettings_cfi.py` lines 9-12 `pT0Ref=1.46`, `coreRadius=0.6879`, `coreFraction=0.7253`, `range=4.691`;
  `PythiaCP5CR1TuneSettings_cfi.py` lines 10-15 `pT0Ref=1.375`, `ecmPow=0.03283`, `coreFraction=0.4446`,
  `coreRadius=0.6046`, `ColourReconnection:mode=1`, `BeamRemnants:remnantMode=1`; `PythiaCP5CR2TuneSettings_cfi.py`
  lines 8-12 `pT0Ref=1.454`, `ecmPow=0.0555`, `coreFraction=0.4392`, `coreRadius=0.6532`, `ColourReconnection:mode=2`.
- `grep -rlE "PythiaCP5(CR1|CR2)Tune|PythiaCP5Tune(Up|Down)" --include=*.py $CMSSW_RELEASE_BASE/src/Configuration/Generator/python
  $CMSSW_RELEASE_BASE/src/Configuration/PyReleaseValidation/python $CMSSW_RELEASE_BASE/src/GeneratorInterface/*/python
  | grep -v "MCTunes2017/\|MCTunesRun3ECM13p6TeV/"`: no file (2026-12-13). (V1 of this chapter quoted the same result
  of a grep over the whole release; it was not repeated, the shared-filesystem rules of lxplus forbid such a crawl.)

### Changes from the V1 chapter

- The V1 section "Open problems for Phase-2" (five paragraphs) became the three red boxes of step 1: "CP5 is a 2017
  tune extrapolated to 14 TeV through one exponent" and "The only Run-3 update is the total cross section" merged into
  "the 14 TeV extrapolation of the MPI" (the Run-3 part of the second, quantified, is the yellow box of step 1;
  the census of the tune directories is in chapter 01's boxes); "Pileup is MPI without a hard process" and "The variations
  of the tune exist, but nothing in the release runs them" merged into "the uncertainty of the MPI model is never run";
  "The Phase-2 relvals use three underlying-event models" became "two underlying-event models in one Phase-2 event"
  (the census is chapter 01's). Dropped: the HGCal sectors of `L1Trigger/Phase2L1ParticleFlow/python/l1ctLayer1_cff.py`
  (lines 119-129, `etaBoundaries` +-1.5 .. +-3.0): a trigger-region boundary, not an MPI setting; the region
  2.5 < abs(eta) < 3.0 of the ledger keeps its 17 partons and 190.5 GeV.
- Dropped from the plain-words box "What a tune is": the reference of the CP5 fit and its energies, which no file of the
  release records (the CP5 blocks carry no comment).
- Moved: the shower comparison (V1 B2) into step 2; the cones of the two b quarks (V1 "What reaches the two b jets")
  into the ledger section, where their rows are.
