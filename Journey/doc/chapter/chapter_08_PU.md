# [E++] Chapter 08, PU: technical companion

The technical companion of `doc/chapter/chapter_08_PU.tex` (Rule C of `ConstitutionV2.txt`). It gives the overview
of the chapter and how to run it, then one section per step of the .tex with the plugins, the commands and our
analysis code, then the content of the output files. The last section lists every number the chapter quotes, copied
from `test/08_PU/out/` or read from its ROOT files with the FWLite blocks below, and the release files behind each
yellow and red box. All commands are run from `test/` of an initialized CMSSW_15_0_5
(`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

This is the first chapter of the book with the 2025 settings, the first with a second sample (the minimum-bias
library) and the first with the `MixingModule`. Only what is new is explained here: the `cmsDriver.py` arguments are
in `chapter_01_ME.md`, the `GenPartAnalyzer` options in `chapter_02_PS.md` and `chapter_04_MPI.md`, `run_cmsrun`,
the `GenJetAnalyzer` and `genLedger.py --jets` in `chapter_07_GenJet.md`.

## Overview

1. One `cmsDriver.py` command writes the GEN configuration of the library; `cmsRun` makes 1000 minimum-bias
   collisions (step 3) with the physics of steps 1 and 2.
2. `minBiasGenStats.py` writes the catalogue of the 1000 collisions (step 2); `GenPartAnalyzer` draws library event
   747 (step 2).
3. `pileupDraw_cfg.py` runs the `MixingModule` on the signal event of chapter 07 with the library and records which
   library event goes into which of the 16 bunch crossings (step 4); `pileupDraw.py` prints the table.
4. `genJetPileup_cfg.py` overlays the 64 in-time collisions on the signal, re-clusters and draws the result (step 5);
   `genLedger.py --pu` writes the ledger of B4, with the out-of-time collisions read from the library.
5. The FWLite blocks of this companion read the numbers that none of them prints.

```mermaid
flowchart LR
  frag[("MinBias_14TeV_pythia8_TuneCP5_cfi<br/>Configuration/Generator")] --> drv["cmsDriver.py -s GEN -n 1000<br/>2025 GT and era, seeds 20241/20242"]
  drv --> cfg["08_PU/step1_GEN_MinBias_08_PU_cfg.py"] --> gen["cmsRun, process GEN<br/>steps 1-3"]
  gen --> lib[("08_PU/out/step1_GEN_MinBias_08_PU.root<br/>the library, 1000 collisions")]
  lib --> stats["common/minBiasGenStats.py<br/>step 2"] --> cat["genstats_08_PU.txt"]
  lib --> gpa["GenPartAnalyzer, event 747<br/>step 2"] --> pdf1["genPartAnalyzer_MinBias_08_PU.pdf<br/>figure 8.3"]
  sig[("07_GenJet/out/step2_GENJET_07_GenJet.root<br/>the signal")] --> draw
  lib --> draw["common/pileupDraw_cfg.py<br/>MixingModule, bx -12..3, step 4"] --> dtxt["draw_08_PU.root, .txt<br/>table 8.4"]
  sig --> ovl
  lib --> ovl["common/genJetPileup_cfg.py<br/>MixingModule on HepMC, bx 0, step 5"] --> edm[("step2_GENJETPU_08_PU.root")]
  ovl --> pdf2["genJetAnalyzer_08_PU.pdf<br/>figure 8.5"]
  edm --> led["common/genLedger.py --pu, --events"] --> ltxt["ledger_08_PU.txt<br/>table 8.6"]
```

### How to run

    ./08_PU/run_08_PU.sh                  # everything: library, catalogue, drawn collision, draw, overlay, ledger
    RUN=0 ./08_PU/run_08_PU.sh            # only write 08_PU/step1_GEN_MinBias_08_PU_cfg.py
    ANALYZE=0 ./08_PU/run_08_PU.sh        # the library and gencheck_08_PU.log only
    REGEN=0 ./08_PU/run_08_PU.sh          # keep the library (chapter 09 reads it), redo only the analysis
    PUSEED=777 ./08_PU/run_08_PU.sh       # another 1000 collisions (seeds 777 / 778)
    PUTYPE=poisson ./08_PU/run_08_PU.sh   # overlay Poisson(NPU) collisions (seed 20243) instead of exactly NPU
    JETS=ak4GenJetsPU,ak8GenJetsPU ./08_PU/run_08_PU.sh   # one overlay page per collection

Variables of the script (defaults): `PUEVENTS=1000 PUSEED=20241 MIXSEED=12345 PUTYPE=fixed JETS=ak4GenJetsPU
JETPTMIN=3 LABELPTMIN=30` (`run_08_PU.sh`, lines 40-47), and from `common/jitjet_common.sh` the pileup convention of
chapters 08-14, `PU=60 BUNCHES=-12,3 SKIP=746 NPU=64` (lines 110-113), and the year: `YEAR=2025` for every chapter
from 08 on (lines 79-80), hence `CONDITIONS=auto:phase1_2025_realistic` and `ERA=Run3_2025` (lines 82-83).

What the script does, and where each helper is explained:

- `jitjet_init`, `jitjet_build`, `run_driver` (`chapter_01_ME.md`), `jitjet_prev 07_GenJet step2_GENJET_07_GenJet.root`
  (`chapter_03_MnM.md`), `REGEN` (`chapter_05_Had.md`), `run_cmsrun` (`chapter_07_GenJet.md`).
- `gencheck_08_PU.log` collects the year lines of the configuration, the seeds, the number of events and the Pythia
  statistics (lines 63-75).
- After the draw it compares the last line of `draw_08_PU.txt` (`skip 746 intime 64 total 995`) with `SKIP` and `NPU`
  and writes `WARNING_intime_08_PU.txt` if they differ (lines 86-91): `SKIP` and `NPU` must be the draw, because
  chapters 09-14 use them.
- `pdf_pages_png` converts nothing (`PNG=0` for chapters 01-08: the .tex includes the PDF pages).

### The cmsDriver.py command

As the script runs it (the header of `08_PU/step1_GEN_MinBias_08_PU_cfg.py`, "with command line options", shows it
with absolute paths; `08_PU/out/step1_GEN_MinBias_08_PU_cfg.driver.log` is its output). Copy-pastable from `test/`:

    cmsDriver.py MinBias_14TeV_pythia8_TuneCP5_cfi --conditions auto:phase1_2025_realistic --era Run3_2025 \
      --geometry DB:Extended --beamspot DBrealistic -n 1000 -s GEN --datatier GEN --eventcontent FEVTDEBUG \
      --fileout file:step1_GEN_MinBias_08_PU.root \
      --customise_commands "process.generator.comEnergy = cms.double(13600.0)\nprocess.RandomNumberGeneratorService.generator.initialSeed = 20241\nprocess.RandomNumberGeneratorService.VtxSmeared.initialSeed = 20242" \
      --python_filename 08_PU/step1_GEN_MinBias_08_PU_cfg.py --no_exec

The arguments that differ from chapter 01 (all others: `chapter_01_ME.md`):

| argument | meaning |
|---|---|
| `MinBias_14TeV_pythia8_TuneCP5_cfi` | the minimum-bias fragment of the release: `Pythia8ConcurrentGeneratorFilter` with `SoftQCD:inelastic = on` (line 16), CP5 (line 3), `comEnergy = 14000.0` (line 11), `crossSection = 71.39e+09` (line 6, step 1). It is the only 14 TeV CP5 minimum-bias fragment of the release |
| `--conditions auto:phase1_2025_realistic` | the 2025 global tag, `150X_mcRun3_2025_realistic_v1` (`Configuration/AlCa/python/autoCond.py`, line 107). A GEN job reads one record of it, `SimBeamSpotObjectsRcd`, the same tag as in the 2024 global tag of chapters 01-07 (step 3) |
| `--era Run3_2025` | `Configuration/Eras/python/Era_Run3_2025_cff.py`: `Run3_2024` plus `run3_GEM_2025`, `run3_SiPixel_2025`, `stage2L1Trigger_2025`, `run3_CSC_2025`, `ecal_cctiming`, which act in the reconstruction and the Level-1 trigger only |
| `-n 1000` | `PUEVENTS`: the draw of 16 crossings at a mean of 60 needs about 960; it uses 995 |
| `--customise_commands "...\n...\n..."` | three lines appended to the configuration: the energy of the signal (`COMENERGY`), and the generator and vertex seeds `PUSEED`, `PUSEED + 1`. Without them the library would repeat the default seeds of the signal (step 3) |

### The cmsRun jobs

    cd 08_PU/out && cmsRun ../step1_GEN_MinBias_08_PU_cfg.py > step1_GEN_MinBias_08_PU.log 2>&1 && cd ../..   # about 3 min

The configuration is that of chapter 01 with the minimum-bias generator block (`processParameters =
['SoftQCD:inelastic = on']`, the CP5 and common blocks) and the three customisation lines at the end (lines
166-168). The four other jobs of the chapter run analyzer configurations of `test/common/`: they are in steps 2, 4
and 5.

## Step 1: the inelastic collision and its cross section

```mermaid
flowchart LR
  frag["MinBias_14TeV_pythia8_TuneCP5_cfi<br/>SoftQCD:inelastic = on, CP5<br/>Configuration/Generator"] --> gen["generator<br/>Pythia8ConcurrentGeneratorFilter<br/>GeneratorInterface/Pythia8Interface"]
  gen --> info["GenEventInfoProduct generator<br/>signalProcessID 101, 103-106"]
  gen --> run["GenRunInfoProduct generator (run product)<br/>internalXSec, externalXSecLO<br/>SimDataFormats/GeneratorProducts"]
  gen --> log["step1_GEN_MinBias_08_PU.log<br/>PYTHIA Process Initialization,<br/>Event and Cross Section Statistics"]
  log --> xsa["GenXSecAnalyzer<br/>GeneratorInterface/Core"]
```

### The commands

Nothing is run for this step alone: the cross sections are printed by the library job. To read them:

    grep -E "CM energy|sigma(NonDiffractive|Interaction)| \| (non-diffractive|A B -> |sum )" 08_PU/out/step1_GEN_MinBias_08_PU.log
    grep -E "total cross section|Filter efficiency \(event" 08_PU/out/step1_GEN_MinBias_08_PU.log

### Our analysis code

The run product `GenRunInfoProduct` keeps two cross sections: what Pythia generated and what the fragment declares
(the yellow box of step 1). From `test/` (block A):

    python3 - 08_PU/out/step1_GEN_MinBias_08_PU.root <<'EOF'
    import sys
    from DataFormats.FWLite import Runs, Handle
    h = Handle('GenRunInfoProduct')
    for r in Runs(sys.argv[1]):
        r.getByLabel('generator', h); g = h.product()
        print('internalXSec %.6g +- %.4g pb (what Pythia generated)' % (g.internalXSec().value(), g.internalXSec().error()))
        print('externalXSecLO %.6g pb, externalXSecNLO %g, filterEfficiency %g' % (g.externalXSecLO().value(), g.externalXSecNLO().value(), g.filterEfficiency()))
        print('crossSection() %.6g pb = %.2f mb; ratio to internalXSec %.3f' % (g.crossSection(), g.crossSection() * 1e-9, g.crossSection() / g.internalXSec().value()))
    EOF

Its output:

    internalXSec 7.8419e+10 +- 37.81 pb (what Pythia generated)
    externalXSecLO 7.139e+10 pb, externalXSecNLO -1, filterEfficiency 1
    crossSection() 7.139e+10 pb = 71.39 mb; ratio to internalXSec 0.910

## Step 2: what a minimum-bias collision is made of

```mermaid
flowchart LR
  gen["generator<br/>Pythia8ConcurrentGeneratorFilter"] --> sm["generatorSmeared (HepMCProduct)"] --> gp["genParticles<br/>GenParticleProducer<br/>PhysicsTools/HepMCCandAlgos"]
  sm --> stats["common/minBiasGenStats.py (FWLite)"] --> cat["genstats_08_PU.txt<br/>table 8.2, figure 8.2"]
  gp --> gpa["genPartAnalyzer, event 747<br/>GenPartAnalyzer, JitJetSW/Journey"] --> pdf["genPartAnalyzer_MinBias_08_PU.pdf<br/>figure 8.3"]
```

### The commands

The catalogue (new in this chapter; FWLite, no `cmsRun`):

    python3 common/minBiasGenStats.py 08_PU/out/step1_GEN_MinBias_08_PU.root > 08_PU/out/genstats_08_PU.txt 2> 08_PU/out/genstats_08_PU.log
    python3 common/minBiasGenStats.py 08_PU/out/step1_GEN_MinBias_08_PU.root 1 --event 747     # + the stable particles of event 747

One line per collision: the process (`signal_process_id()` of the HepMC record: 101 ND, 103/104 SD, 105 DD, 106 CD),
the parton-parton interactions (1 + one per pair of status-31 partons), the stable, charged, central (|eta| < 2.5,
pT > 0.5 GeV) and |eta| > 5.5 particles, the hardest particle, the scalar sum of pT, the ak4 jets above 10 GeV, the
protons at the PPS, the vertex z and t; then the summary of the sample (shares, species, |eta| and pT distributions,
multiplicity against interactions, the SD masses).

The drawn collision: `genPartAnalyzer_cfg.py` with the options of chapters 02-06, on library event `SKIP + 1`:

    cd 08_PU/out && cmsRun ../../common/genPartAnalyzer_cfg.py inputFiles=file:step1_GEN_MinBias_08_PU.root \
      outputFile=genPartAnalyzer_MinBias_08_PU.root maxEvents=1 eventsToProcess=1:1:747 maxStage=5 \
      pdfFile=genPartAnalyzer_MinBias_08_PU.pdf \
      sampleLabel="chapter 08_PU (8b): one minimum-bias collision|library event 747 of 1000|SoftQCD inelastic, CP5, 13.6 TeV|no hard process" \
      > genPartAnalyzer_MinBias_08_PU.log 2>&1; cd ../..

The seed dependence of the MPI cross section (the 500.71 mb of the .tex): the library configuration with the
generator seed of the signal, one event, run in a scratch directory (nothing is written into `test/`):

    S=/tmp/$USER/jitjet_seed; mkdir -p $S
    printf "exec(open('$PWD/08_PU/step1_GEN_MinBias_08_PU_cfg.py').read())\nprocess.RandomNumberGeneratorService.generator.initialSeed = 123456789\nprocess.maxEvents.input = 1\nprocess.FEVTDEBUGoutput.fileName = 'file:$S/seed.root'\n" > $S/seed_cfg.py
    (cd $S && cmsRun seed_cfg.py > seed.log 2>&1); grep -m1 "gives sigmaInteraction" $S/seed.log 08_PU/out/step1_GEN_MinBias_08_PU.log 04_MPI/out/step1_GEN_04_MPI.log

### Our analysis code

The sums over the catalogue lines (the in-time, early and late collisions of the draw of step 4, and the extremes) (block B1):

    python3 - 08_PU/out/genstats_08_PU.txt <<'EOF'
    import sys, statistics as st, collections
    rows = {}
    for line in open(sys.argv[1]):                      # the per-collision lines of the catalogue (13 columns)
        f = line.split()
        if len(f) == 13 and f[0].isdigit():
            rows[int(f[0])] = dict(proc=f[1], nint=int(f[2]), stable=int(f[3]), charged=int(f[4]), central=int(f[5]),
                                   lead=float(f[7]), sumpt=float(f[8]), jet10=int(f[9]))
    print(len(rows), 'collisions; with a jet above 10 GeV:', sum(r['jet10'] > 0 for r in rows.values()))
    def block(lo, hi, label):
        R = [rows[i] for i in range(lo, hi + 1)]; s = [r['stable'] for r in R]
        print('%s, library events %d-%d (%d): %s, %d interactions, %d stable (mean %.1f, median %s, min %d = event %d, max %d = event %d), %d charged, %d central' % (
            label, lo, hi, len(R), dict(collections.Counter(r['proc'] for r in R)), sum(r['nint'] for r in R), sum(s), st.mean(s), st.median(s),
            min(s), lo + s.index(min(s)), max(s), lo + s.index(max(s)), sum(r['charged'] for r in R), sum(r['central'] for r in R)))
    block(747, 810, 'in time (bx 0)')
    block(1, 746, 'early (bx -12..-1)')
    block(811, 995, 'late (bx 1..3)')
    big = max(rows, key=lambda i: rows[i]['stable']); most = max(rows, key=lambda i: rows[i]['nint']); hard = max(rows, key=lambda i: rows[i]['lead'])
    print('largest: event %d (%s, %d interactions, %d stable); most interactions: event %d (%s, %d, %d stable); hardest particle: event %d (%.2f GeV)' % (
        big, rows[big]['proc'], rows[big]['nint'], rows[big]['stable'], most, rows[most]['proc'], rows[most]['nint'], rows[most]['stable'], hard, rows[hard]['lead']))
    EOF

Its output:

    1000 collisions; with a jet above 10 GeV: 85
    in time (bx 0), library events 747-810 (64): {'SD': 12, 'ND': 41, 'DD': 11}, 350 interactions, 10893 stable (mean 170.2, median 116.0, min 4 = event 774, max 826 = event 760), 5160 charged, 1272 central
    early (bx -12..-1), library events 1-746 (746): {'ND': 541, 'DD': 76, 'SD': 120, 'CD': 9}, 5083 interactions, 142212 stable (mean 190.6, median 123.5, min 3 = event 132, max 857 = event 379), 65380 charged, 15373 central
    late (bx 1..3), library events 811-995 (185): {'ND': 136, 'SD': 28, 'DD': 18, 'CD': 3}, 1144 interactions, 34054 stable (mean 184.1, median 114, min 3 = event 900, max 750 = event 978), 15790 charged, 3673 central
    largest: event 379 (ND, 27 interactions, 857 stable); most interactions: event 484 (ND, 45, 805 stable); hardest particle: event 985 (18.99 GeV)

The record of library event 747 (figure 8.3) (block B2):

    python3 - 08_PU/out/step1_GEN_MinBias_08_PU.root 747 <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    hp, hi = Handle('std::vector<reco::GenParticle>'), Handle('GenEventInfoProduct')
    for ev in Events(sys.argv[1]):
        if ev.eventAuxiliary().event() != int(sys.argv[2]): continue
        ev.getByLabel('generator', hi); print('event', sys.argv[2], 'signalProcessID', hi.product().signalProcessID())
        ev.getByLabel('genParticles', hp); P = hp.product()
        for i in range(2, 10):
            p = P[i]; print('  [%d] pdg %d status %d pt %.3f eta %s E %.1f m %.2f' % (i, p.pdgId(), p.status(), p.pt(), '%.2f' % p.eta() if p.pt() > 1e-6 else 'inf', p.energy(), p.mass()))
        st1 = [p for p in P if p.status() == 1]; eta = sorted(p.eta() for p in st1)
        print('  %d entries, %d stable, %d charged; without the proton eta %.2f .. %.2f; %d with |eta|>5.5, %d with |eta|>6; hardest %.2f GeV (pdg %d); sum pT %.1f GeV' % (
            len(P), len(st1), sum(p.charge() != 0 for p in st1), eta[1], eta[-1], sum(abs(e) > 5.5 for e in eta), sum(abs(e) > 6 for e in eta),
            max(p.pt() for p in st1), max(st1, key=lambda p: p.pt()).pdgId(), sum(p.pt() for p in st1)))
        pr = min(st1, key=lambda p: p.eta()); print('  surviving proton: pt %.3f eta %.2f E %.1f GeV, xi = 1 - E/6800 = %.1e' % (pr.pt(), pr.eta(), pr.energy(), 1 - pr.energy() / 6800.))
        break
    EOF

Its output:

    event 747 signalProcessID 103
      [2] pdg 9902210 status 15 pt 0.086 eta 11.97 E 6800.2 m 76.89
      [3] pdg 2212 status 1 pt 0.086 eta -11.97 E 6799.8 m 0.94
      [4] pdg 2212 status 13 pt 0.000 eta inf E 6800.0 m 0.94
      [5] pdg 990 status 13 pt 0.086 eta -1.62 E 0.2 m 0.00
      [6] pdg 21 status 21 pt 0.000 eta inf E 39.4 m -0.00
      [7] pdg 21 status 21 pt 0.074 eta -1.62 E 0.2 m -0.00
      [8] pdg 21 status 23 pt 0.329 eta -0.12 E 0.3 m -0.00
      [9] pdg 21 status 23 pt 0.398 eta 5.28 E 39.3 m -0.00
      74 entries, 37 stable, 20 charged; without the proton eta 0.09 .. 9.27; 16 with |eta|>5.5, 13 with |eta|>6; hardest 1.08 GeV (pdg -321); sum pT 13.9 GeV
      surviving proton: pt 0.086 eta -11.97 E 6799.8 GeV, xi = 1 - E/6800 = 3.2e-05

## Step 3: the library, 1000 collisions in the luminous region of 2025

```mermaid
flowchart LR
  gt[("GlobalTag 150X_mcRun3_2025_realistic_v1<br/>SimBeamSpotObjectsRcd")] --> vtx
  gen["generator (unsmeared HepMC)"] --> vtx["VtxSmeared<br/>BetafuncEvtVtxGenerator, readDB = True<br/>IOMC/EventVertexGenerators"]
  rng["RandomNumberGeneratorService<br/>generator 20241, VtxSmeared 20242<br/>IOMC/RandomEngine"] --> gen
  rng --> vtx
  vtx --> sm["generatorSmeared<br/>HepMCProduct, IOMC/EventVertexGenerators"] --> gp["genParticles, xyz0, t0<br/>GenParticleProducer"]
  sm --> out[("step1_GEN_MinBias_08_PU.root<br/>read by the MixingModule of steps 4, 5 and chapters 09-14")]
```

### The commands

The library job is in the overview. The global tags and the beam-spot payload:

    grep -n "phase1_202[45]_realistic'" $CMSSW_RELEASE_BASE/src/Configuration/AlCa/python/autoCond.py
    conddb diff 150X_mcRun3_2024_realistic_v2 150X_mcRun3_2025_realistic_v1
    conddb list 150X_mcRun3_2025_realistic_v1 | grep SimBeamSpot
    conddb list SimBeamSpot_Realistic25ns13p6TeVEarly2024CollisionVtxSmearingParameters_v1_mc
    conddb dump 2223f0e4e230c6c0e0e887bb366612aa500d5822

The 14 TeV comparison of the .tex ("13.6 or 14 TeV"): the library configuration without the energy line, same
seeds, in a scratch directory (about 3 minutes), then the catalogue:

    S=/tmp/$USER/jitjet_mb14; mkdir -p $S
    printf "exec(open('$PWD/08_PU/step1_GEN_MinBias_08_PU_cfg.py').read())\nprocess.generator.comEnergy = 14000.0\nprocess.FEVTDEBUGoutput.fileName = 'file:$S/mb14.root'\n" > $S/mb14_cfg.py
    (cd $S && cmsRun mb14_cfg.py > mb14.log 2>&1); grep -m1 "gives sigmaInteraction" $S/mb14.log
    python3 common/minBiasGenStats.py $S/mb14.root > $S/genstats_mb14.txt

### Our analysis code

The vertices of the 1000 collisions, at full precision (table 8.2 and the worked examples of step 3) (block C1):

    python3 - 08_PU/out/step1_GEN_MinBias_08_PU.root <<'EOF'
    import sys, math, statistics as st
    from DataFormats.FWLite import Events, Handle
    hx = Handle('ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>'); ht = Handle('float')
    z, t = [], []
    for ev in Events(sys.argv[1]):
        ev.getByLabel('genParticles', 'xyz0', hx); ev.getByLabel('genParticles', 't0', ht)
        z.append(hx.product().z()); t.append(ht.product()[0])
    for name, v, u in (('z', z, 'cm'), ('t', t, 'ns')):
        print('%d vertices: %s mean %.4f median %.4f rms %.4f min %.3f max %.3f %s' % (len(v), name, st.mean(v), st.median(v), st.pstdev(v), min(v), max(v), u))
    print('mean z - payload z0 (0.416038 cm) = %.3f cm = %.2f standard deviations of the mean' % (st.mean(z) - 0.416038, (st.mean(z) - 0.416038) / (st.pstdev(z) / math.sqrt(len(z)))))
    print('sigma_z / c = 3.6 cm / 29.979 cm/ns = %.4f ns' % (3.6 / 29.9792458))
    EOF

Its output:

    1000 vertices: z mean 0.3780 median 0.3687 rms 3.5662 min -12.420 max 12.858 cm
    1000 vertices: t mean 0.0006 median -0.0059 rms 0.1202 min -0.392 max 0.380 ns
    mean z - payload z0 (0.416038 cm) = -0.038 cm = -0.34 standard deviations of the mean
    sigma_z / c = 3.6 cm / 29.979 cm/ns = 0.1201 ns

The multiplicity at 13.6 and at 14 TeV, with the statistical uncertainty of the mean (after the recipe above) (block C2):

    python3 - 08_PU/out/genstats_08_PU.txt ${S:-/tmp/$USER/jitjet_mb14}/genstats_mb14.txt <<'EOF'
    import sys, math, statistics as st
    for f in sys.argv[1:]:
        s, c = [], []
        for line in open(f):
            x = line.split()
            if len(x) == 13 and x[0].isdigit(): s.append(int(x[3])); c.append(int(x[5]))
        print('%s: %d collisions, stable %.1f +- %.1f, central %.1f +- %.1f per collision' % (
            f.split('/')[-1], len(s), st.mean(s), st.pstdev(s) / math.sqrt(len(s)), st.mean(c), st.pstdev(c) / math.sqrt(len(c))))
    EOF

Its output:

    genstats_08_PU.txt: 1000 collisions, stable 187.7 +- 5.2, central 20.4 +- 0.8 per collision
    genstats_mb14.txt: 1000 collisions, stable 187.4 +- 5.4, central 20.5 +- 0.8 per collision

## Step 4: the draw, how many collisions in which bunch crossing

```mermaid
flowchart LR
  sig[("07_GenJet/out/step2_GENJET_07_GenJet.root<br/>PoolSource, event 1:1:1")] --> mix
  lib[("step1_GEN_MinBias_08_PU.root")] --> src["input: EmbeddedRootSource<br/>type poisson, averageNumber 60, sequential<br/>Mixing/Base"]
  src --> mix["mix<br/>MixingModule, bx -12..3, mix seed 12345<br/>SimGeneral/MixingModule"]
  mix --> pb["CrossingFramePlaybackInfoNew mix<br/>SimDataFormats/CrossingFrame"] --> root[("draw_08_PU.root")]
  root --> py["common/pileupDraw.py (FWLite)"] --> txt["draw_08_PU.txt<br/>table 8.4"]
```

### The commands

    cd 08_PU/out && cmsRun ../../common/pileupDraw_cfg.py inputFiles=file:../../07_GenJet/out/step2_GENJET_07_GenJet.root \
      pileupFiles=file:step1_GEN_MinBias_08_PU.root eventsToProcess=1:1:1 nPileup=60 minBunch=-12 maxBunch=3 mixSeed=12345 \
      outputFile=draw_08_PU.root > draw_08_PU.log 2>&1
    python3 ../../common/pileupDraw.py draw_08_PU.root --bunches=-12,3 --library 1000 > draw_08_PU.txt; cd ../..

| option of `pileupDraw_cfg.py` | meaning |
|---|---|
| `pileupFiles` | the library (line 21): the `fileNames` of the `EmbeddedRootSource` |
| `nPileup=60` | `PU`: the mean of the Poisson draw in each crossing (`input.type = 'poisson'`, `averageNumber`; line 24) |
| `minBunch=-12 maxBunch=3` | `BUNCHES`: the window of the Run-3 scenarios (lines 25-26) |
| `mixSeed=12345` | `MIXSEED`: the seed of the `mix` engine, `MixMaxRng`, as in every `cmsDriver.py` configuration (`IOMC/RandomEngine/python/IOMC_cff.py`, line 33; line 27) |

The job loads `python/genJetPileup_cff.py` (step 5) and changes its `mix`: `type = 'poisson'`, the window and
`skipEvents = 0`; it keeps only `CrossingFramePlaybackInfoNew`. `MixingModule::produce` calls
`PileUp::CalculatePileup` (`SimGeneral/MixingModule/plugins/MixingModule.cc`, line 445), which draws the numbers of
all crossings in order from `minBunch` to `maxBunch` (`Mixing/Base/src/PileUp.cc`, line 479 for `type = poisson`)
before any event is read (`readPileUp`, `MixingModule.cc` line 541). The numbers therefore depend only on the seed,
the mean and the window, and come in order: the same job with `minBunch=-1 maxBunch=1`, run in a scratch directory
(`cmsRun $PWD/common/pileupDraw_cfg.py ... minBunch=-1 maxBunch=1 outputFile=$S/draw3.root`, then `pileupDraw.py
$S/draw3.root --bunches=-1,1 --library 1000`), gives `-1: 71 (1-71)`, `0: 68 (72-139)`, `1: 54 (140-193)`, the first
three numbers of the 16-crossing draw.

`pileupDraw.py` reads `getNumberOfEvents(bx, 0)` and `getEventId(offset)` of the record and prints table 8.4; its
last line, `skip 746 intime 64 total 995`, is what the script checks.

### Our analysis code

The scenarios of the release, their profiles and the curves of figure 8.4 (no file needed; the profiles are
imported from the release) (block D):

    python3 - <<'EOF'
    import importlib, math
    def pois(k, mu): return math.exp(k * math.log(mu) - mu - math.lgamma(k + 1))
    def load(name):                      # the profile of a scenario: probFunctionVariable (n) and probValue (weight)
        m = importlib.import_module('SimGeneral.MixingModule.' + name).mix
        x, p = list(m.input.nbPileupEvents.probFunctionVariable), list(m.input.nbPileupEvents.probValue)
        return m, x, [v / sum(p) for v in p]
    def ndist(x, p, steps=20):          # mu uniform in [n, n+1) with weight p(n) (PileUp.cc GetRandom), then Poisson(mu)
        out = [0.0] * 160
        for n, w in zip(x, p):
            for s in range(steps if w else 0):
                mu = n + (s + 0.5) / steps
                for k in range(160): out[k] += w / steps * pois(k, mu)
        return out
    def stats(d):
        m = sum(k * v for k, v in enumerate(d)); return m, math.sqrt(sum((k - m) ** 2 * v for k, v in enumerate(d)))
    for name in ('Run3_2025_LHC_Simulation_fill12p5h_levelling9h_nb2340_xSec80mb_il2p23_cfi', 'mix_Run3_Flat55To75_PoissonOOTPU_cfi'):
        m, x, p = load(name)
        mean = sum(a * b for a, b in zip(x, p)); rms = math.sqrt(sum((a - mean) ** 2 * b for a, b in zip(x, p)))
        d = ndist(x, p); dm, ds = stats(d)
        print('%s: bx %d..%d, %s, sequential %s; profile mean %.2f rms %.2f, mode %d; P(55 <= n <= 75) %.3f, P(n >= 76) %.3f, P(n <= 54) %.3f' % (
            name, m.minBunch.value(), m.maxBunch.value(), m.input.type.value(), m.input.sequential.value(), mean, rms, x[p.index(max(p))],
            sum(b for a, b in zip(x, p) if 55 <= a <= 75), sum(b for a, b in zip(x, p) if a >= 76), sum(b for a, b in zip(x, p) if a <= 54)))
        print('  collisions in a crossing: mean %.2f rms %.2f, P(>= 76) %.3f' % (dm, ds, sum(d[76:])))
        print('  figure 8.4 [%]:', ''.join('(%d,%.2f)' % (k, 100 * d[k]) for k in range(30, 111, 2)))
    book = [pois(k, 60.) for k in range(160)]; bm, bs = stats(book)
    print('the book, Poisson(60): mean %.2f rms %.2f; P(n >= 64) %.3f' % (bm, bs, sum(book[64:])))
    print('  figure 8.4 [%]:', ''.join('(%d,%.2f)' % (k, 100 * book[k]) for k in range(30, 93, 2)))
    f_rev = 1 / (3564 * 24.95e-9)       # DataFormats/Luminosity/interface/LumiConstants.h, lines 8-9
    print('f_rev = %.0f Hz; mu = 2.23e34 cm-2 s-1 x 80 mb / (2340 x f_rev) = %.1f' % (f_rev, 2.23e34 * 80e-27 / (2340 * f_rev)))
    print('16 crossings at 60: %d +- %.0f; our draw 995: %+.2f standard deviations' % (960, math.sqrt(960), (995 - 960) / math.sqrt(960)))
    EOF

Its output:

    Run3_2025_LHC_Simulation_fill12p5h_levelling9h_nb2340_xSec80mb_il2p23_cfi: bx -12..3, probFunction, sequential False; profile mean 64.34 rms 11.70, mode 66; P(55 <= n <= 75) 0.657, P(n >= 76) 0.159, P(n <= 54) 0.184
      collisions in a crossing: mean 64.84 rms 14.21, P(>= 76) 0.222
      figure 8.4 [%]: (30,0.16)(32,0.21)(34,0.28)(36,0.36)(38,0.45)(40,0.57)(42,0.72)(44,0.89)(46,1.09)(48,1.31)(50,1.55)(52,1.80)(54,2.06)(56,2.30)(58,2.52)(60,2.70)(62,2.82)(64,2.89)(66,2.89)(68,2.83)(70,2.70)(72,2.53)(74,2.32)(76,2.08)(78,1.82)(80,1.57)(82,1.32)(84,1.10)(86,0.89)(88,0.71)(90,0.56)(92,0.43)(94,0.33)(96,0.24)(98,0.18)(100,0.13)(102,0.09)(104,0.06)(106,0.04)(108,0.03)(110,0.02)
    mix_Run3_Flat55To75_PoissonOOTPU_cfi: bx -12..3, probFunction, sequential False; profile mean 65.00 rms 6.06, mode 55; P(55 <= n <= 75) 1.000, P(n >= 76) 0.000, P(n <= 54) 0.000
      collisions in a crossing: mean 65.50 rms 10.11, P(>= 76) 0.165
      figure 8.4 [%]: (30,0.00)(32,0.00)(34,0.01)(36,0.02)(38,0.05)(40,0.10)(42,0.20)(44,0.36)(46,0.59)(48,0.91)(50,1.31)(52,1.78)(54,2.27)(56,2.75)(58,3.18)(60,3.52)(62,3.75)(64,3.84)(66,3.81)(68,3.65)(70,3.38)(72,3.04)(74,2.64)(76,2.22)(78,1.81)(80,1.42)(82,1.07)(84,0.78)(86,0.55)(88,0.37)(90,0.24)(92,0.15)(94,0.09)(96,0.05)(98,0.03)(100,0.02)(102,0.01)(104,0.00)(106,0.00)(108,0.00)(110,0.00)
    the book, Poisson(60): mean 60.00 rms 7.75; P(n >= 64) 0.320
      figure 8.4 [%]: (30,0.00)(32,0.00)(34,0.01)(36,0.02)(38,0.06)(40,0.14)(42,0.30)(44,0.57)(46,0.99)(48,1.58)(50,2.33)(52,3.16)(54,3.97)(56,4.64)(58,5.06)(60,5.14)(62,4.90)(64,4.37)(66,3.67)(68,2.90)(70,2.16)(72,1.52)(74,1.01)(76,0.64)(78,0.38)(80,0.22)(82,0.12)(84,0.06)(86,0.03)(88,0.01)(90,0.01)(92,0.00)
    f_rev = 11246 Hz; mu = 2.23e34 cm-2 s-1 x 80 mb / (2340 x f_rev) = 67.8
    16 crossings at 60: 960 +- 31; our draw 995: +1.13 standard deviations

## Step 5: the overlay of the 64 in-time collisions, and the jets

```mermaid
flowchart LR
  sig[("07_GenJet/out/step2_GENJET_07_GenJet.root<br/>signal, generatorSmeared")] --> mix
  lib[("library, events 747-810<br/>EmbeddedRootSource: fixed 64, skipEvents 746, sequential")] --> mix
  mix["mix<br/>MixingModule, bx 0, mixHepMC only, no digitizers<br/>SimGeneral/MixingModule"] --> cf["CrossingFrame of HepMCProduct"]
  cf --> gpu["genParticlesPU<br/>GenParticleProducer, useCrossingFrame<br/>PhysicsTools/HepMCCandAlgos"]
  gpu --> sel["genParticlesForJetsPU, ...NoNuPU<br/>InputGenJetsParticleSelector<br/>RecoJets/JetProducers"]
  sel --> jets["ak4GenJetsPU, ak8GenJetsPU, ...NoNuPU<br/>FastjetJetProducer<br/>RecoJets/JetProducers"]
  jets --> ana["genJetAnalyzer<br/>GenJetAnalyzer, JitJetSW/Journey"] --> pdf["genJetAnalyzer_08_PU.pdf<br/>figure 8.5"]
  jets --> edm[("step2_GENJETPU_08_PU.root")] --> led["common/genLedger.py --pu"] --> txt["ledger_08_PU.txt<br/>table 8.6"]
```

### The commands

    cd 08_PU/out && cmsRun ../../common/genJetPileup_cfg.py inputFiles=file:../../07_GenJet/out/step2_GENJET_07_GenJet.root \
      pileupFiles=file:step1_GEN_MinBias_08_PU.root eventsToProcess=1:1:1 nPileup=64 skipPileup=746 pileupType=fixed \
      pileupSeed=20243 jetPtMin=3 labelPtMin=30 jets=ak4GenJetsPU outputFile=genJetPileup_08_PU.root \
      edmOutput=step2_GENJETPU_08_PU.root pdfFile=genJetAnalyzer_08_PU.pdf maxEvents=-1 \
      sampleLabel="chapter 08_PU (8a+8b): signal + pileup|+ 64 minimum-bias collisions in time|library events 747-810 (bx 0)|bbbar pTHat > 100 GeV, 13.6 TeV|jet pT > 3 GeV, drawn > 30 GeV" \
      > genJetPileup_08_PU.log 2>&1; cd ../..
    python3 common/genLedger.py 08_PU/out/step2_GENJETPU_08_PU.root --event 1:1:1 --pu --jets ak4GenJetsPU > 08_PU/out/ledger_08_PU.txt
    echo >> 08_PU/out/ledger_08_PU.txt
    python3 common/genLedger.py 08_PU/out/step1_GEN_MinBias_08_PU.root --events 1:1:1-1:1:746,1:1:811-1:1:995 \
      --label "out-of-time pileup (931 collisions, bx -12..-1 and 1..3)" >> 08_PU/out/ledger_08_PU.txt

The options new in this chapter (the others, `jetPtMin`, `labelPtMin`, `jets`, `pdfFile`, `sampleLabel`:
`chapter_07_GenJet.md`):

| option | meaning |
|---|---|
| `pileupFiles` | the library (`genJetPileup_cfg.py` line 24) |
| `nPileup=64 skipPileup=746` | `NPU`, `SKIP`: the in-time collisions of the draw, library events 747-810 (lines 28-30) |
| `pileupType=fixed` | exactly `nPileup` collisions (`poisson`: Poisson(`nPileup`)), line 32 |
| `pileupSeed=20243` | the `mix` engine, used only with `poisson` (line 33) |
| `edmOutput` | the EDM file with `genParticlesPU` and the jets (line 39) |
| `genLedger.py --pu` | splits every table by `collisionId` (0 signal, > 0 pileup) |
| `genLedger.py --events A-B,C-D` | sums the final state of the listed library events (the out-of-time collisions of the draw) |

`python/genJetPileup_cff.py`, the module chain: `mix` (`MixingModule`, `digitizers = cms.PSet()` line 28,
`maxBunch = minBunch = 0` lines 30-31, `bunchspace = 25` line 32, `input = EmbeddedRootSource` lines 37-41,
`mixObjects = mixHepMC` line 44), `genParticlesPU` (`genParticles.clone(useCrossingFrame = True, mix = 'mix')`, lines
48-50), the selectors and the four jet producers of chapter 07 on `genParticlesPU`.

### Our analysis code

The jets before and after the overlay, the constituents by collision (`collisionId`) and the `PileupMixingContent`
(table 8.5) (block E):

    python3 - 08_PU/out/step2_GENJETPU_08_PU.root 07_GenJet/out/step2_GENJET_07_GenJet.root <<'EOF'
    import sys, math
    from DataFormats.FWLite import Events, Handle
    hj, hm = Handle('std::vector<reco::GenJet>'), Handle('PileupMixingContent')
    def key(c): return (round(c.pt(), 4), round(c.eta(), 4))
    for ev in Events(sys.argv[2]):                                   # the signal alone, chapter 07
        ev.getByLabel('ak4GenJets', hj); S = [j for j in hj.product()]
        print('signal ak4GenJets: %d jets, above 10/20/30/50 GeV: %s; m(jet0 + jet1) = %.1f GeV' % (
            len(S), '/'.join(str(sum(j.pt() > c for j in S)) for c in (10, 20, 30, 50)), (S[0].p4() + S[1].p4()).M()))
        axes = [(j.eta(), j.phi()) for j in S[:2]]
        bjet = set(key(S[0].daughter(k)) for k in range(S[0].numberOfDaughters()))
        break
    for ev in Events(sys.argv[1]):                                   # the signal + the 64 in-time collisions
        ev.getByLabel('mix', hm); p = hm.product()
        print('PileupMixingContent: bunch crossings %s, collisions %s, true mean %s' % (list(p.getMix_bunchCrossing()), list(p.getMix_Ninteractions()), list(p.getMix_TrueInteractions())))
        ev.getByLabel('ak4GenJetsPU', hj); J = [j for j in hj.product()]
        print('overlay ak4GenJetsPU: %d jets, above 10/20/30/50 GeV: %s; m(jet0 + jet1) = %.1f GeV' % (
            len(J), '/'.join(str(sum(j.pt() > c for j in J)) for c in (10, 20, 30, 50)), (J[0].p4() + J[1].p4()).M()))
        for k, (eta, phi) in enumerate(axes):
            dphi = abs(J[k].phi() - phi); dphi = min(dphi, 2 * math.pi - dphi)
            print('  jet [%d]: axis moved by Delta R = %.3f' % (k, math.hypot(J[k].eta() - eta, dphi)))
        nosig = sigin = n30 = n30sig = 0
        for i, j in enumerate(J):
            d = [j.daughter(k) for k in range(j.numberOfDaughters())]
            ns = sum(c.collisionId() == 0 for c in d); cols = len(set(c.collisionId() for c in d if c.collisionId() > 0))
            sigin += ns; nosig += ns == 0
            if j.pt() > 30: n30 += 1; n30sig += ns > 0
            if i < 7: print('  [%d] pt %.1f: %d signal + %d pileup constituents from %d collisions' % (i, j.pt(), ns, len(d) - ns, cols))
        print('  jets without a signal constituent %d of %d; above 30 GeV with one %d of %d; signal particles in a jet %d' % (nosig, len(J), n30sig, n30, sigin))
        now0 = set(key(c) for c in (J[0].daughter(k) for k in range(J[0].numberOfDaughters())) if c.collisionId() == 0)
        for i, j in enumerate(J):
            for c in (j.daughter(k) for k in range(j.numberOfDaughters())):
                if c.collisionId() == 0 and key(c) in bjet - now0:
                    print('  b-jet constituent of chapter 07 now elsewhere: pdg %d pt %.3f eta %.3f in jet [%d] (pt %.1f, eta %.2f, phi %.2f, %d constituents)' % (
                        c.pdgId(), c.pt(), c.eta(), i, j.pt(), j.eta(), j.phi(), j.numberOfDaughters()))
        break
    EOF

Its output:

    signal ak4GenJets: 27 jets, above 10/20/30/50 GeV: 6/2/2/2; m(jet0 + jet1) = 386.8 GeV
    PileupMixingContent: bunch crossings [0], collisions [64], true mean [64.0]
    overlay ak4GenJetsPU: 261 jets, above 10/20/30/50 GeV: 163/99/45/7; m(jet0 + jet1) = 505.2 GeV
      jet [0]: axis moved by Delta R = 0.050
      jet [1]: axis moved by Delta R = 0.027
      [0] pt 150.8: 23 signal + 78 pileup constituents from 33 collisions
      [1] pt 144.7: 18 signal + 68 pileup constituents from 30 collisions
      [2] pt 72.2: 7 signal + 102 pileup constituents from 35 collisions
      [3] pt 68.6: 1 signal + 93 pileup constituents from 33 collisions
      [4] pt 60.7: 9 signal + 92 pileup constituents from 34 collisions
      [5] pt 58.1: 6 signal + 85 pileup constituents from 35 collisions
      [6] pt 55.5: 3 signal + 85 pileup constituents from 36 collisions
      jets without a signal constituent 79 of 261; above 30 GeV with one 44 of 45; signal particles in a jet 626
      b-jet constituent of chapter 07 now elsewhere: pdg 211 pt 0.478 eta -1.407 in jet [251] (pt 3.4, eta -1.48, phi -2.46, 4 constituents)

## The output file

Three files are new, all in `08_PU/out/` (`edmDumpEventContent`, sizes from `edmEventSize -v`, compressed bytes
per event).

The library, `step1_GEN_MinBias_08_PU.root`: 1000 events, 40 MB, 40.0 kB per event; 31 products, all of process
`GEN`, the same list as the GEN file of chapter 06 (`chapter_06_Decay.md`), with these sizes:

| product | type | kB/event | what |
|---|---|---|---|
| `generatorSmeared` | `edm::HepMCProduct` | 26.9 | the full record at the smeared vertex: the only product the mixing reads |
| `genParticles` | `vector<reco::GenParticle>` (+ `vector<int>`, `xyz0`, `t0`) | 10.7 (+ 0.24) | the record as GenParticles, with the vertex |
| `randomEngineStateProducer` | `edm::RandomEngineStates` | 0.49 | the engine states, for a replay |
| `ak4GenJets`, `ak8GenJets`, ...`NoNu` | `vector<reco::GenJet>` (+ `rho`, `sigma`, `rhos`, `sigmas`) | 0.22-0.47 each | the jets of each collision (85 of 1000 have one above 10 GeV) |
| `generator` | `GenEventInfoProduct` | 0.06 | the process id (101, 103-106), weight |
| `LHCTransport`, `genMetTrue`, `genMetCalo`, `TriggerResults` | | small | the PPS protons, the generator MET, the filter decision |

The draw, `draw_08_PU.root`: one event, one product (19.5 kB):

    Type                             Module    Label     Process
    ---------------------------------------------------------------
    CrossingFramePlaybackInfoNew     "mix"     ""        "DRAW"

The overlay, `step2_GENJETPU_08_PU.root`: one event; from the signal file (process `GEN`) `generator`,
`genParticles` with `vector<int>`, `xyz0` and `t0` (41.9 kB); new, process `GENJETPU`:

| product | type | kB/event | what |
|---|---|---|---|
| `genParticlesPU` | `vector<reco::GenParticle>` | 605.3 | 30 295 particles: the signal (`collisionId` 0) and the 64 in-time collisions (1-64) |
| `genParticlesPU` | `vector<int>`, `xyz0`, `t0` | 76.6, 11.4, 2.2 | barcodes and the vertex |
| `ak4GenJetsPU`, `ak4GenJetsNoNuPU`, `ak8GenJetsPU`, `ak8GenJetsNoNuPU` | `vector<reco::GenJet>` | 64.4, 65.0, 57.2, 57.9 | the jets of the overlay (261 ak4 above 3 GeV) |
| (each jet producer) `rho`, `sigma`, `rhos`, `sigmas` | `double`, `vector<double>` | 2.2-2.4 each | the event density, unused here |
| `genParticlesForJetsPU`, `genParticlesForJetsNoNuPU` | `edm::PtrVector<reco::Candidate>` | 21.9, 22.1 | the status-1 inputs of the clustering |
| `mix` | `CrossingFramePlaybackInfoNew` | 18.9 | which library events were mixed |
| `mix` | `PileupMixingContent` | 16.0 | bunch crossings [0], collisions [64], true mean [64.0] |

The full listing:

    Type                                  Module                      Label      Process
    ------------------------------------------------------------------------------------------
    GenEventInfoProduct                   "generator"                 ""         "GEN"
    ROOT::Math::PositionVector3D<...>     "genParticles"              "xyz0"     "GEN"
    float                                 "genParticles"              "t0"       "GEN"
    vector<int>                           "genParticles"              ""         "GEN"
    vector<reco::GenParticle>             "genParticles"              ""         "GEN"
    CrossingFramePlaybackInfoNew          "mix"                       ""         "GENJETPU"
    PileupMixingContent                   "mix"                       ""         "GENJETPU"
    ROOT::Math::PositionVector3D<...>     "genParticlesPU"            "xyz0"     "GENJETPU"
    double                                "ak4GenJetsNoNuPU"          "rho"      "GENJETPU"   (and ak4GenJetsPU, ak8GenJetsNoNuPU, ak8GenJetsPU)
    double                                "ak4GenJetsNoNuPU"          "sigma"    "GENJETPU"   (the same four)
    edm::PtrVector<reco::Candidate>       "genParticlesForJetsNoNuPU" ""         "GENJETPU"
    edm::PtrVector<reco::Candidate>       "genParticlesForJetsPU"     ""         "GENJETPU"
    float                                 "genParticlesPU"            "t0"       "GENJETPU"
    vector<double>                        "ak4GenJetsNoNuPU"          "rhos"     "GENJETPU"   (the same four)
    vector<double>                        "ak4GenJetsNoNuPU"          "sigmas"   "GENJETPU"   (the same four)
    vector<int>                           "genParticlesPU"            ""         "GENJETPU"
    vector<reco::GenJet>                  "ak4GenJetsNoNuPU"          ""         "GENJETPU"   (and ak4GenJetsPU, ak8GenJetsNoNuPU, ak8GenJetsPU)
    vector<reco::GenParticle>             "genParticlesPU"            ""         "GENJETPU"

## The numbers

Every number of the .tex, with its source. The output files are those of `test/08_PU/out/` (library and catalogue of
16 November 2026, draw, overlay and ledger of 21 November 2026); the FWLite blocks are those above.

### B1 and B2

- 64 in-time collisions, 870 TeV and 10 893 stable particles: `ledger_08_PU.txt` (pileup block, `sumE=870400.0`,
  `n=10893`); 13.6 TeV and 634 particles of the signal: its signal block.
- Chapter 07: 1846 particles, 634 stable, 528.9 GeV, 27 jets, b jet 117.8 GeV at eta -1.59, bbar jet 115.9 GeV at
  -3.75: `07_GenJet/out/genJetAnalyzer_07_GenJet.log` and `ledger_07_GenJet.txt` (`chapter_07_GenJet.md`).
- 150.8 GeV and 261 jets: step 5.

### Step 1: the cross sections (`step1_GEN_MinBias_08_PU.log`, `gencheck_08_PU.log`)

    | We collide p+ with p+ at a CM energy of 1.360e+04 GeV            |
    | Subprocess                                    Code |            Number of events       |      sigma +- delta    |
    | non-diffractive                                101 |         722        722        722 |   5.542e+01  0.000e+00 |
    | A B -> X B single diffractive                  103 |          74         74         74 |   6.432e+00  2.400e-08 |
    | A B -> A X single diffractive                  104 |          87         87         87 |   6.432e+00  2.858e-08 |
    | A B -> X X double diffractive                  105 |         105        105        105 |   8.848e+00  0.000e+00 |
    | A B -> A X B central diffractive               106 |          12         12         12 |   1.285e+00  6.083e-09 |
    | sum                                                |        1000       1000       1000 |   7.842e+01  3.781e-08 |
    Before Filter: total cross section = 7.842e+10 +- 3.781e+01 pb

Derived: sigma_inel = 100.309 - 21.89 = 78.419 mb (`Configuration/Generator/python/MCTunes2017/PythiaCP5Settings_cfi.py`,
lines 22-24: `SigmaTotal:mode = 0`, `sigmaEl = 21.89`, `sigmaTot = 100.309`); shares ND 55.42 / 78.42 = 70.7 %, SD
12.864 / 78.42 = 16.4 %, DD 8.848 / 78.42 = 11.3 %, CD 1.285 / 78.42 = 1.6 %; expected of 1000: 706.7, 164.0, 112.8,
16.4; pulls (n - expected) / sqrt(expected): ND +0.57, SD -0.24, DD -0.74, CD -1.08 (all within 1.1). Diffractive
share of the cross section: 16.4 + 11.3 + 1.6 = 29.3 %. `SigmaDiffractive:mode` default 1, "The SaS
parametrizations": `TotalCrossSections.xml` of the Pythia8 external (`$PYTHIA8DATA`, pythia8 311 of
`config/toolbox/el9_amd64_gcc12/tools/selected/pythia8.xml`), lines 108-113. The run product: block of step 1.

### Step 2: the content of a collision (`genstats_08_PU.txt`, `genPartAnalyzer_MinBias_08_PU.log`)

The summary of the catalogue (its last lines):

    == 1000 events, beam energy 6800 GeV
    process shares: ND 722 (72.2%), SD 161 (16.1%), DD 105 (10.5%), CD 12 (1.2%)
    interactions mean    6.59  median    3.00  min    1.00  max   45.00
    stable       mean  187.68  median  119.00  min    3.00  max  857.00
    charged      mean   86.59  median   56.00  min    2.00  max  378.00
    central      mean   20.36  median    9.00  min    0.00  max  167.00
    |eta|>5.5    mean   38.25  median   35.00  min    2.00  max   93.00
    lead pT      mean    2.21  median    1.72  min    0.16  max   18.99
    sum pT       mean   76.45  median   41.25  min    0.33  max  498.28
    jets>10      mean    0.15  median    0.00  min    0.00  max    6.00
    PPS protons  mean    0.36  median    0.00  min    0.00  max    2.00
    per process (events, mean interactions, stable, charged, central, lead pT, sum pT):
      ND  722    8.5  236.1  108.8  26.3  2.58   97.7
      SD  161    2.1   69.6   32.7   6.6  1.40   25.4
      DD  105    1.3   54.6   24.9   2.8  1.12   16.8
      CD   12    1.2   24.3   12.7   2.2  0.71    6.9
    stable particles by species: gamma 45.7%, pi+- 37.3%, K+- 4.8%, p 2.8%, n 2.5%, K0L 2.4%, K0S 2.3%, Lambda 0.9%, e 0.6%, Sigma+ 0.3%, Sigma- 0.3%, Xi- 0.1%
    |eta| of the stable particles, per unit (last bin >= 10): 26935 28804 29894 28086 24909 20449 13866 7961 4364 1752 664
    pT of the stable particles (<0.2, 0.2-0.5, 0.5-1, 1-2, 2-5, >5 GeV): 70499 67692 35172 11781 2463 77
    ND: mean stable particles against the number of interactions: 1: 87 (180 ev), 2: 113 (83 ev), 3: 143 (45 ev), 4: 161 (45 ev), 5: 183 (39 ev), 6: 205 (25 ev), 7: 251 (27 ev), 8: 245 (14 ev), 9: 245 (23 ev), 10: 282 (19 ev), 11: 294 (23 ev), 12: 346 (13 ev), 13: 310 (10 ev), 14: 384 (20 ev), 15: 363 (21 ev), 16: 385 (8 ev), 17: 439 (7 ev), 18: 402 (14 ev), 19: 456 (9 ev), 20: 441 (7 ev), 21: 516 (7 ev), 22: 459 (8 ev), 23: 495 (5 ev), 24: 521 (10 ev), 25: 511 (11 ev), 26: 533 (6 ev), 27: 588 (10 ev), 28: 566 (3 ev), 29: 563 (3 ev), 30: 588 (3 ev), 31: 562 (5 ev), 32: 588 (7 ev), 33: 536 (2 ev), 34: 712 (2 ev), 36: 555 (2 ev), 37: 634 (1 ev), 39: 692 (3 ev), 42: 826 (1 ev), 45: 805 (1 ev)
    SD: diffractive mass M_X median 242.9 GeV (min 1.2, max 7686), xi = 1 - E_p/E_beam median 3.2e-04 (min 3.4e-09, max 0.32)

- Figure 8.2: the points of the "ND: mean stable particles" line with at least 5 events, and the SD / DD / CD rows
  (mean interactions, stable) of the per-process lines.
- Table 8.2: the summary above, rounded; the vertex rows from block C1 (step 3).
- 187 684 stable particles = 1000 x 187.684; 138 191 = 70 499 + 67 692 below 0.5 GeV; 77 above 5 GeV; 20 % beyond
  |eta| = 5.5 (38.25 / 187.68); the |eta| bins 0-4 hold 26 935 to 29 894 each ("flat out to |eta| = 4").
- 85 collisions with a jet above 10 GeV, event 379 (857 stable, 27 interactions), event 484 (45 interactions), event
  985 (18.99 GeV), the in-time sums (41 ND, 12 SD, 11 DD, 350 interactions, 10 893 stable, min 4 = event 774, max
  826 = event 760, median 116): block B1. The ND interactions of events 760: catalogue line 760 (`ND 42 826`).
- pT0 = 1.41 x (13.6 / 7)^0.03344 = 1.44 GeV (`PythiaCP5Settings_cfi.py`, lines 9 and 7; the log: `pT0 =  1.44 gives
  sigmaInteraction =   492.18 mb: accepted`); 492.18 / 55.42 = 8.9. `MultipartonInteractions:nSample` default 1000:
  `MultipartonInteractions.xml` of the Pythia8 external, lines 553-560 ("evaluated in nSample random phase space
  points"); the seed recipe of step 2 prints `500.71 mb` for seed 123456789 and the chapter 04 log `500.67 mb`
  (chapters 05 and 06 the same). `ParticleDecays:tau0Max = 10`: `Configuration/Generator/python/Pythia8CommonSettings_cfi.py`,
  line 11.
- Event 747: block B2 and `genPartAnalyzer_MinBias_08_PU.log`:

        == GenPartAnalyzer run:lumi:event 1:1:747 nGenParticles=74 nStatus1=37 hard b idx=hard bbar idx=
          stage 1 (hardProcess): nParticles=2 | b: none | #bar{b}: none
          stage 2 (partonShower): nParticles=2
          stage 3 (mpiBeamRemnants): nParticles=7
          stage 4 (hadronisation): nParticles=24
          stage 5 (hadronDecays): nParticles=37

  Catalogue line 747: SD, 1 interaction, 37 stable, 20 charged, 0 central, 16 beyond |eta| = 5.5, hardest 1.08 GeV,
  sum pT 13.9 GeV, z = 2.16 cm, t = -0.075 ns.

### Step 3: the library (`gencheck_08_PU.log`, `conddb`, blocks C1 and C2)

    process = cms.Process('GEN',Run3_2025)
    process.load('IOMC.EventVertexGenerators.VtxSmearedRealistic_cfi')
    process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase1_2025_realistic', '')
    process.generator.comEnergy = cms.double(13600.0)
    process.RandomNumberGeneratorService.generator.initialSeed = 20241
    process.RandomNumberGeneratorService.VtxSmeared.initialSeed = 20242
    == events in the file
    1000 events

- The default seeds: `IOMC/RandomEngine/python/IOMC_cff.py`, line 12 (`generator`, 123456789), line 17 (`VtxSmeared`,
  98765432), line 33 (`mix`, 12345). The customisation: `test/08_PU/run_08_PU.sh`, line 58.
- `IOMC/EventVertexGenerators/python/VtxSmearedRealistic_cfi.py` lines 4-7 (`BetafuncEvtVtxGenerator.clone(...,
  readDB = True)`); `IOMC/EventVertexGenerators/src/BetafuncEvtVtxGenerator.cc` line 84 (`tmp_sigz =
  RandGaussQ::shoot(engine, 0., fSigmaZ)`) and line 97 (`tmp_sigt = RandGaussQ::shoot(engine, 0., fSigmaZ)`).
- `autoCond.py` lines 95 and 107: `'phase1_2024_realistic' : '150X_mcRun3_2024_realistic_v2'`,
  `'phase1_2025_realistic' : '150X_mcRun3_2025_realistic_v1'`. `conddb diff` of the two: 36 rows, 35 records
  (`SiPixel2DTemplateDBObjectRcd` with two labels): `BeamSpotObjectsRcd BeamSpotOnlineHLTObjectsRcd
  BeamSpotOnlineLegacyObjectsRcd DeDxCalibrationRcd EcalChannelStatusRcd EcalLaserAPDPNRatiosRcd EcalPedestalsRcd
  EcalSRSettingsRcd EcalTPGCrystalStatusRcd EcalTPGFineGrainStripEERcd EcalTPGLinearizationConstRcd EcalTPGLutIdMapRcd
  EcalTPGPedestalsRcd EcalTPGPhysicsConstRcd EcalTPGSpikeRcd EcalTPGStripStatusRcd EcalTPGTowerStatusRcd HcalPFCutsRcd
  HcalPedestalWidthsRcd HcalPedestalsRcd HcalRespCorrsRcd HcalSiPMParametersRcd HcalTPChannelParametersRcd
  HcalZSThresholdsRcd JetCorrectionsRecord L1TUtmTriggerMenuRcd SiPixel2DTemplateDBObjectRcd (x2)
  SiPixelGenErrorDBObjectRcd SiPixelLorentzAngleRcd SiPixelLorentzAngleSimRcd SiPixelTemplateDBObjectRcd
  SiStripBadChannelRcd TrackerAlignmentRcd TrackerSurfaceDeformationRcd`. `SimBeamSpotObjectsRcd` is not among them;
  `conddb list` gives `SimBeamSpot_Realistic25ns13p6TeVEarly2024CollisionVtxSmearingParameters_v1_mc` in both tags.
- The payload (`conddb dump 2223f0e4e230c6c0e0e887bb366612aa500d5822`): `fX0 = 0.0284683 fY0 = -0.016576 fZ0 =
  0.416038` (cm), `fSigmaZ = 3.6` cm, `fbetastar = 30` cm, `femittance = 5.725e-08` cm, `fTimeOffset = 0`.
- The era: `Configuration/Eras/python/Era_Run3_2025_cff.py` (the modifier chain of the table of the overview).
- The library rerun with the 2024 settings (the three year lines of the configuration changed, same 1000 events):
  `genstats_08_PU.txt`, `draw_08_PU.txt` and the Pythia statistics identical (`diff`), checked on 16 November 2026.
- Vertices: block C1 (`z` mean 0.3780, rms 3.5662 cm; `t` rms 0.1202 ns; -0.34 standard deviations; 0.1201 ns).
- 40 kB per collision, 27 kB the HepMC record, 40 MB: "The output file".
- `RelValMinBias_14TeV` for 2025: `Configuration/PyReleaseValidation/python/relval_steps.py`, line 4613; its GEN-SIM
  step (workflow 16840.0, `runTheMatrix.py -w upgrade -l 16840.0 --dryRun`): `cmsDriver.py
  MinBias_14TeV_pythia8_TuneCP5_cfi -s GEN,SIM -n 10 --conditions auto:phase1_2025_realistic --beamspot DBrealistic
  ... --era Run3_2025 --relval 90000,100`, with no energy override. The 14 TeV rerun: `pT0 =  1.44 gives
  sigmaInteraction =   498.84 mb`, `beam energy 7000 GeV`, block C2 (187.4 +- 5.4 and 20.5 +- 0.8 against 187.7 +- 5.2
  and 20.4 +- 0.8).

### Step 4: the draw (`draw_08_PU.txt`, block D)

    == the draw for signal event 1:1:1: bunch crossings -12 .. 3
      bx  t [ns] collisions  library events
     -12    -300         71  1-71
     -11    -275         68  72-139
     -10    -250         54  140-193
      -9    -225         59  194-252
      -8    -200         52  253-304
      -7    -175         61  305-365
      -6    -150         76  366-441
      -5    -125         59  442-500
      -4    -100         65  501-565
      -3     -75         59  566-624
      -2     -50         68  625-692
      -1     -25         54  693-746
       0       0         64  747-810
       1      25         63  811-873
       2      50         62  874-935
       3      75         60  936-995
    early (bx -12 .. -1): 746   in time (bx 0): 64, library events 747-810   late (bx 1 .. 3): 185   all: 995
    library: 1000 events, every collision used at most once
    skip 746 intime 64 total 995

- `DataFormats/Luminosity/interface/LumiConstants.h`, lines 8-10: `numBX = 3564`, `bxSpacingExact = 24.95e-9`,
  `bxSpacingInt = 25`.
- The header of `SimGeneral/MixingModule/python/Run3_2025_LHC_Simulation_fill12p5h_levelling9h_nb2340_xSec80mb_il2p23_cfi.py`,
  lines 1-6: "A distribution for Run3 studies (2023) derived from LHC simulations", "Colliding bunches: 2340",
  "Hadronic x-sec : 80mb", "Fill length : 750min", "Levelling time : 540min", "Initial lumi : 2.23e38Hz/m2"
  (= 2.23e34 cm-2 s-1); mu = 67.8 and f_rev = 11 246 Hz: block D. Its scenario name: `Mixing.py`, line 139.
- `SimGeneral/MixingModule/python/mix_probFunction_25ns_PoissonOOTPU_cfi.py`: `maxBunch = cms.int32(3)` line 11,
  `minBunch = cms.int32(-12)` line 12, `bunchspace = cms.int32(25)` line 14, `type = cms.string('probFunction')` line
  22, `sequential = cms.untracked.bool(False)` line 42, `manage_OOT = cms.untracked.bool(True)` line 43, `OOT_type =
  cms.untracked.string('Poisson')` line 47.
- `Mixing/Base/src/PileUp.cc`: `GetRandom` lines 52-66 (a value uniform inside the chosen bin), line 449 (`d =
  GetRandom(histo_...)`: one mu per event), line 466 (`poissonDistr_OOT(streamID)->fire(Fnzero_crossing)`: Poisson(mu) in
  every crossing, bx 0 included, `TrueNumInteractions = mu` line 468), line 479 (`type = poisson` without
  `manage_OOT`: `poissonDistribution(streamID)->fire()` in every crossing), line 480 (`TrueNumInteractions =
  averageNumber_`).
- `Configuration/StandardSequences/python/Mixing.py`, line 162: `addMixingScenario("AVE_60_BX_25ns",{'file':
  'SimGeneral.MixingModule.mix_POISSON_average_cfi','BX':25, 'B': (-12,3), 'N': 60})`; chapters 10 and 11 pass it as
  `--pileup "AVE_60_BX_25ns,{'N': 60, 'B': (-12, 3)}"` (`run_10_SIM.sh` line 157, `run_11_DIGI.sh` line 72).
- The ECAL and HCAL fit windows: `RecoLocalCalo/EcalRecProducers/plugins/EcalUncalibRecHitWorkerMultiFit.cc`, line
  736 (`activeBXs` default `{-5, ..., 4}`); `RecoLocalCalo/HcalRecProducers/python/HBHEMahiParameters_cfi.py`, line
  12 (`activeBXs = cms.vint32(-3, -2, -1, 0, 1, 2, 3, 4)`).
- Table 8.3, the book's column: `test/common/jitjet_common.sh` lines 110-111, `python/genJetPileup_cff.py` lines 32
  and 40, `IOMC_cff.py` line 33; `common/pileupDraw_cfg.py` sets `type = 'poisson'`.
- 960 +- 31, +1.13, P(n >= 64) = 0.320, the r.m.s. 7.75, 14.21, 10.11 and the curves of figure 8.4: block D.

### Step 5: the overlay (`genJetPileup_08_PU.log`, block E)

    == GenJetAnalyzer run:lumi:event 1:1:1 nGenParticles=30295 nStatus1=11527 (signal 634 + pileup 10893 from 64 collisions) | hard b: [5] pt=113.221 -> last copy [824] status=71 pt=91.7437 eta=-1.56979 phi=-2.08372 | hard bbar: [4] pt=113.221 -> last copy [964] status=71 pt=116.356 eta=-3.74787 phi=1.01139
      ak4GenJetsPU (process GENJETPU, AntiKt R=0.4, jetPtMin=3 GeV, src=genParticlesForJetsPU): nJets=261 nClustered=10988/11527 status 1 particles (signal 626/634, pileup 10362/10893)
        b quark -> jet [0] pt=150.752 eta=-1.63804 phi=-2.07282 nConst=101 dR=0.0691127 pt(jet)/pt(quark)=1.64319 pileupPt=34.2175 (22.6978%)
        bbar quark -> jet [1] pt=144.688 eta=-3.77367 phi=1.00923 nConst=86 dR=0.0258912 pt(jet)/pt(quark)=1.24349 pileupPt=29.5083 (20.3945%)
        net b jet + bbar jet: |sum pT|=10.6807 (px=4.50565 py=-9.68382) scalar sum pT=295.44 dphi=3.08205
        [2] pt=72.2467 eta=-2.20474 phi=1.24018 mass=39.3864 nConst=109 pileupPt=70.254 (97.2418%)
        [3] pt=68.613 eta=0.436581 phi=-2.83504 mass=26.6221 nConst=94 pileupPt=68.6471 (100.05%)
        [4] pt=60.6734 eta=1.39986 phi=2.45011 mass=37.7583 nConst=101 pileupPt=48.0892 (79.2592%)
        [5] pt=58.1092 eta=-2.57512 phi=-3.09456 mass=29.6635 nConst=91 pileupPt=56.0586 (96.4712%)
        [6] pt=55.494 eta=0.772405 phi=-0.34326 mass=33.166 nConst=88 pileupPt=54.7552 (98.6688%)

The signal alone (`07_GenJet/out/genJetAnalyzer_07_GenJet.log`, `ak4GenJets`): `nJets=27 nClustered=239/634`, b jet
`pt=117.788 nConst=24 dR=0.0192893 pt(jet)/pt(quark)=1.28389`, bbar jet `pt=115.944 nConst=18 dR=0.00357334
pt(jet)/pt(quark)=0.996452`, `|sum pT|=6.06053`.

- Table 8.5: the two logs and block E (jets above 10 / 20 / 30 / 50 GeV, the dijet masses, the constituents by
  collision, the lost pion); +33.0 = 150.752 - 117.788, +28.7 = 144.688 - 115.944, +118.4 = 505.2 - 386.8; the axis
  shifts 0.050 and 0.027.
- The pedestal: 1922.1 / (5 x 2 pi) = 61.2 GeV per unit area (`ledger_08_PU.txt`, pileup block, `|eta|<2.5 4252
  4793.6 1922.1`); 1922.1 / 4252 = 0.45 GeV; pi x 0.4^2 = 0.503, 61.2 x 0.503 = 30.8 GeV. At 200 collisions: 61.2 x
  200 / 64 = 191 GeV per unit area, 96 GeV per cone, 96 / 117.8 = 82 %.
- `python/genJetPileup_cff.py` lines 28, 30-31, 32, 38-41, 44, 49; `PhysicsTools/HepMCCandAlgos/plugins/GenParticleProducer.cc`
  line 153 (`useCF_(cfg.getUntrackedParameter<bool>("useCrossingFrame", false))`), line 275 (`setCollisionId`).

### B4: the ledger (`ledger_08_PU.txt`)

The pileup and out-of-time blocks (the signal block is `07_GenJet/out/ledger_07_GenJet.txt`):

    final state (status 1) of the pileup: n=10893 sumE=870400.0 GeV sumPt=4507.4 GeV
      by kind                 n    E[GeV]  pT[GeV]
      charged hadron       5081  516149.1   2697.2
      neutral hadron        880  207301.9    587.4
      photon               4852  145397.3   1210.6
      electron               78    1171.7     11.4
      muon                    1      89.3      0.2
      neutrino                1     290.6      0.5
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5            4252    4793.6   1922.1      0.0
      2.5-3.0               911    3216.1    404.4      0.0
      3.0-5.2              3230   44254.3   1320.1      0.0
      5.2-5.5               347   13646.3    129.7      0.0
      >5.5                 2153  804489.7    731.0    290.6
      visible (|eta|<5.2, no neutrinos): n=8393 E=52264.0 GeV pT=3646.6 GeV; neutrinos: n=1 E=290.6 GeV pT=0.5 GeV
    final state (status 1) of the all: n=11527 sumE=884000.0 GeV sumPt=5036.3 GeV
      by kind                 n    E[GeV]  pT[GeV]
      charged hadron       5384  523316.9   2956.4
      neutral hadron        936  210751.8    672.1
      photon               5125  148273.2   1353.2
      electron               79    1182.7     16.4
      muon                    1      89.3      0.2
      neutrino                2     386.1     37.9
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5            4568    5527.4   2200.9     95.5
      2.5-3.0               966    3409.2    429.1      0.0
      3.0-5.2              3419   49273.9   1517.5      0.0
      5.2-5.5               363   14482.6    137.5      0.0
      >5.5                 2211  811306.8    751.3    290.6
      visible (|eta|<5.2, no neutrinos): n=8952 E=58115.0 GeV pT=4110.0 GeV; neutrinos: n=2 E=386.1 GeV pT=37.9 GeV
    == genLedger step1_GEN_MinBias_08_PU.root events 1:1:1-1:1:746,1:1:811-1:1:995: 931 events summed (genParticles)
    final state (status 1) of the out-of-time pileup (931 collisions, bx -12..-1 and 1..3): n=176266 sumE=12661600.1 GeV sumPt=71747.8 GeV
      by kind                 n    E[GeV]  pT[GeV]
      charged hadron      80092 7800297.9  41710.2
      neutral hadron      14309 2373526.0   9908.2
      photon              80717 2467116.5  19893.3
      electron             1036   16157.7    147.3
      muon                   42    2992.7     35.1
      neutrino               70    1509.3     53.7
      by region               n    E[GeV]  pT[GeV]     E_nu
      |eta|<2.5           66309   73558.3  29013.2     54.3
      2.5-3.0             13954   48338.8   6056.2     27.6
      3.0-5.2             54120  781316.4  22581.6    475.8
      5.2-5.5              5949  242976.3   2310.8    370.2
      >5.5                35934 11515410.2  11785.9    581.4
      visible (|eta|<5.2, no neutrinos): n=134323 E=902655.8 GeV pT=57603.4 GeV; neutrinos: n=70 E=1509.3 GeV pT=53.7 GeV

- "electrons, muons": electron + muon (pileup 78 + 1 = 79, pT 11.4 + 0.2 = 11.6; out of time 1036 + 42 = 1078, 147.3 +
  35.1 = 182.4; all 80, 16.6).
- 92 %: 804 489.7 / 870 400; the factors: particles 4252 / 316 = 13.5 to 2153 / 58 = 37.1, pT 1922.1 / 278.7 = 6.9 and
  731.0 / 20.3 = 36.0; 176 266 / 931 = 189.3 and 71 747.8 / 931 = 77.1 per collision; 931 / 64 = 14.5.

### The release files of the yellow and red boxes (`$CMSSW_RELEASE_BASE/src`, CMSSW_15_0_5)

#### Step 1, yellow: the run record says 71.39 mb

- `Configuration/Generator/python/MinBias_14TeV_pythia8_TuneCP5_cfi.py`, line 6: `crossSection =
  cms.untracked.double(71.39e+09)`.
- `GeneratorInterface/Core/src/BaseHadronizer.cc`, line 36: the hadronizer sets `externalXSecLO` from the
  `crossSection` parameter.
- `SimDataFormats/GeneratorProducts/interface/GenRunInfoProduct.h`, line 53: `double crossSection() const { return
  externalXSecLO_ ? externalXSecLO_.value() : internalXSec_.value(); }`.
- Block A on our library: `internalXSec 7.8419e+10`, `crossSection() 7.139e+10 pb = 71.39 mb`, ratio 0.910. The log's
  `GenXsecAnalyzer`: `total cross section = 7.842e+10`. The 80 mb: the header of the 2025 profile (step 4).

#### Step 4, yellow: the 2025 validation mixes a flat 55-75

- `Configuration/PyReleaseValidation/python/relval_steps.py`, lines 4611-4613: `elif '2022' in ds or '2023' in ds or
  '2024' in ds or '2025' in ds:` ... `'--pileup':'Run3_Flat55To75_PoissonOOTPU','--pileup_input':'das:/RelValMinBias_14TeV/%s/GEN-SIM'`.
- `SimGeneral/MixingModule/python/mix_Run3_Flat55To75_PoissonOOTPU_cfi.py`: "A simple distribution for Run3 studies
  consisting of a flat distribution from 55 to 75", weight 0.047619 for 55..75 (block D: profile mean 65.00).
- `Configuration/StandardSequences/python/Mixing.py`, line 139: the 2025 LHC profile. `grep -n 2025_LHC_Simulation` in
  `relval_steps.py`, `relval_upgrade.py` and `upgradeWorkflowComponents.py` of `Configuration/PyReleaseValidation/python`:
  nothing.
- Block D: profile mean 64.34, r.m.s. 11.70, P(55 <= n <= 75) = 0.657 (34 % outside); in a crossing P(n >= 76) = 0.222
  (profile) and 0.165 (flat), r.m.s. 14.21 and 10.11.
- The effective mixing of a 2025 DIGI step with that scenario (`cmsDriver.py step2 --conditions
  auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -s DIGI:pdigi_valid --pileup
  Run3_Flat55To75_PoissonOOTPU --pileup_input file:minbias.root ... --no_exec`, then the `process.mix` of the
  configuration): `minBunch -12 maxBunch 3 bunchspace 25 type probFunction sequential False manage_OOT True OOT_type
  Poisson`.

#### Step 4, red: the window of a Phase-2 crossing is not settled

- `relval_steps.py`, lines 4616-4617: `elif 'Run4' in ds: PUDataSets[ds]={'-n':10,'--pileup':'AVE_200_BX_25ns',...}`.
- `Mixing.py`: line 184 `AVE_200_BX_25ns` `'B': (-3,3)`; line 188 `AVE_140_BX_25ns` `(-3,3)`; line 174
  `AVE_120_BX_25ns` `(-12,3)`; line 182 `AVE_180_BX_25ns` `(-12,3)`; line 185 `AVE_200_BX_25ns_m12p3` and line 191
  `AVE_140_BX_25ns_m12p3` `(-12,3)`. The `AVE_N_BX_25ns` scenarios defined: N = 10, 20, 25, 30, 35, 40, 45, 50, 60, 70,
  75, 80, 90, 100, 120, 125, 150, 175, 180 (lines 143-182), 200, 140, 250, 300 (184-190); none for 55, 65, 160.
- `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`: `class UpgradeWorkflow_ProdLikeRunningPU`
  line 1537, `stepDict[stepName][k] = merge([{'--pileup': 'AVE_' + str(self.__fixedPU) + '_BX_25ns'}, ...])` for the
  Digi steps (lines 1561-1564), the condition `fragment=="TTbar_14TeV" and ('Run4' in key or ('2022' in key and
  fixedPU<=100))` (lines 1565-1567), `ProdLikePU10` to `ProdLikePU180` with `fixedPU` 10, 20, 30, 40, 50, 55, 60,
  65, 70, 80, 90, 100, 120, 140, 160, 180 (lines 1573-1668).
- What the window leaves out, in our event: the nine crossings -12 to -4 carry 1 216 638 tracker SimHits and 575 of
  the 838 muon SimHits of the mixed event of chapter 10 (`chapter_10_SIM.md`, the library block, line `bx -12..-4`).
- `runTheMatrix.py -w upgrade -l 29834.211601,29834.21651 --dryRun` (in a scratch directory), then `grep -o --
  '--pileup [^ ]*' */cmdLog`: `AVE_160_BX_25ns` (the Digi step of PU160) and `AVE_65_BX_25ns` (PU65), `AVE_200_BX_25ns`
  in their other steps.
- `Configuration/Applications/python/ConfigBuilder.py`, lines 764-765: `if not pileupSpec in Mixing and ...: message =
  pileupSpec+' is not a know mixing scenario...'; raise Exception(message)`. Checked: `cmsDriver.py step2 --conditions
  auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 -s DIGI:pdigi_valid --pileup
  AVE_160_BX_25ns --pileup_input file:minbias.root ... --no_exec` exits with `Exception: AVE_160_BX_25ns is not a know
  mixing scenario`.
- The same command with `AVE_200_BX_25ns`: `process.mix` has `minBunch -3 maxBunch 3 bunchspace 25 type poisson
  sequential False averageNumber 200.0`. 7 x 200 = 1400, 16 x 200 = 3200.
- `grep -n "m12p3\|m6p6"` in `relval_steps.py`, `relval_upgrade.py`, `upgradeWorkflowComponents.py`: nothing.
- Not used in the box, for the record: the RECO configuration of the same Phase-2 era (`-s RAW2DIGI,RECO --no_exec`)
  keeps the HB fit window `activeBXs [-3, ..., 4]` of Run 3 (`hbhereco`, `HBHEPhase1Reconstructor`, `useMahi True`).

#### Step 4, red: no luminosity profile for the HL-LHC

- `ls $CMSSW_RELEASE_BASE/src/SimGeneral/MixingModule/python | grep LHC_Simulation`: `Run3_2022_LHC_Simulation_10h_2h_cfi.py`,
  `Run3_2023_LHC_Simulation_11h_8h_hybrid2p40_cfi.py`, `Run3_2023_LHC_Simulation_12p5h_9h_hybrid2p23_cfi.py`,
  `Run3_2023_LHC_Simulation_14h_10h_hybrid2p05_cfi.py`, `Run3_2025_LHC_Simulation_fill12p5h_levelling9h_nb2340_xSec80mb_il2p23_cfi.py`;
  `Mixing.py` lines 135-139 (no Run-4 or Phase-2 profile in `Mixing.py`).
- `SimGeneral/MixingModule/python/mix_POISSON_average_cfi.py`, line 25: `type = cms.string('poisson')` (the file of
  `AVE_200_BX_25ns`, `Mixing.py` line 184).
- `Mixing/Base/src/PileUp.cc`, lines 479-480: `PileupSelection.push_back(poissonDistribution(streamID)->fire());
  TrueNumInteractions.push_back(averageNumber_);`.
- The pileup scan: the red box above (`upgradeWorkflowComponents.py`, lines 1573-1668).

#### Moved out of this chapter, or dropped

- The vertex smearing of Phase-2 (V1 "Open problems"): the time of the vertex and the HL-LHC luminous region are the
  red boxes of chapter 01 ("the time of the vertex is drawn here", "the beam energy of the luminous region is chosen by
  a file name"); the 2024 luminous region in 2025 is its yellow box.
- The minimum-bias fragment at 14 TeV, the missing 14 TeV tune and the 13.6 TeV copy of CP5 (V1 "Open problems"):
  chapter 01 (yellow "a 13 TeV tune at 13.6 TeV", "the beam energy comes from the fragment alone"; red "no tune for
  14 TeV"). The release's own 2025 pileup library at 14 TeV is a paragraph of step 3, not a box: the measured effect
  on the multiplicity is below the 3 % precision of 1000 collisions.
- The Phase-2 pileup library at 14 TeV with `AVE_200_BX_25ns` as a hadronisation / MPI question: chapters 04 and 05.

### Changes from the V1 chapter

- Structure: B1, B2, five steps, B4; "The numbers of the event" and "Open problems for Phase-2" are gone, their content
  is in the steps and the boxes. 9 pages in V1, 11 in V2.
- Corrected: V1 called the fragment's `crossSection = 71.39e+09` "old metadata that nothing uses"; it is what
  `GenRunInfoProduct::crossSection()` returns (yellow box of step 1).
- New: the seed dependence of the MPI cross section (492.18 against 500.67 mb), the 14 TeV comparison, the luminosity
  worked example (mu = 67.8), the draw of the release scenarios (one mu per event, `PileUp.cc`) against the book's
  fixed mean, figures 8.2 and 8.4, table 8.3, the yellow box on the flat 55-75 of the 2025 validation and the two red
  boxes on the Phase-2 window and profile.
- Moved: the plain-words box "Minimum bias" from B1 to step 1; the jets table from the ledger table to step 5 (table
  8.5); the ECAL and HCAL fit windows to step 4; CHS and PUPPI dropped from this chapter (they belong to the
  reconstruction chapters).
- The history of the pileup window (bx -1..1 until 21 November 2026, the 250-event library) is no longer in the
  chapter or in this companion; the outputs of that window are kept in `test/tmp/out_bx-1to1`. The first 250
  collisions of the 1000 are those of the old 250-event library, collision by collision (same seeds).
