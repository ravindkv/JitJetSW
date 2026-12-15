# [E--] Chapter 09, G4: technical companion

The technical companion of `doc/chapter/chapter_09_G4.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the parts of `g4SimHits`, the NEW settings and our
NEW analysis code, the NEW content of the output file, and every number the chapter quotes, copied from
`test/09_G4/out/`, from FWLite reads of its two SIM files, or from the release. All commands are run from `test/` of an
initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`).

Only what is new since chapters 01-08 is explained here. The `cmsDriver.py` arguments `--fileout` and `--datatier` are
in `chapter_01_ME.md`, `--filein` in `chapter_07_GenJet.md`; `--conditions`, `--era`, `--geometry`, `--beamspot`, `--eventcontent FEVTDEBUG`,
`--customise_commands` and `--python_filename ... --no_exec`, with the 2025 settings of `YEAR=2025` (Rule D5), in
`chapter_08_PU.md`; the `GenPartAnalyzer` pages in `chapter_01_ME.md`; the draw of the pileup library (`NPU=64`,
`SKIP=746`, table `tab:draw`) in `chapter_08_PU.md`. What is new: the `SIM` step and its module `g4SimHits`, the
transport-only physics list of this package, `SimAnalyzer`, `g4Ledger.py` and `g4Extras_09_G4.py`, and the four
simulation data formats.

## Overview

Two `SIM` jobs with the same configuration: one on the signal event of chapter 07, one on the 1000 minimum-bias
collisions of chapter 08. Geant4 runs with the physics reduced to the transportation, so the jobs show the hand-over
alone; the analyzers count and draw it.

```mermaid
flowchart LR
  sig[("07_GenJet/out/<br/>step2_GENJET_07_GenJet.root<br/>signal, 634 stable")] --> drv
  lib[("08_PU/out/<br/>step1_GEN_MinBias_08_PU.root<br/>1000 collisions")] --> drv
  drv["cmsDriver.py step2 -s SIM<br/>+ 5 transport-only lines"] --> cfg["09_G4/step2_G4_signal/pileup_09_G4_cfg.py"]
  subgraph job["cmsRun, process SIM (LD_LIBRARY_PATH without biglib)"]
    geo["GeometryFileRcd Extended<br/>DDDetectorESProducerFromDB<br/>DetectorDescription/DDCMS"] --> g4
    phys["JourneyTransportPhysics<br/>JitJetSW/Journey/plugins"] --> g4
    g4["g4SimHits<br/>OscarMTProducer<br/>SimG4Core/Application"]
    gen["Generator (HepMC2G4)<br/>SimG4Core/Generators"] --> g4
    lhc["LHCTransport (input)<br/>SimTransport/PPSProtonTransport"] --> g4
  end
  cfg --> job
  job --> root[("step2_G4_signal_09_G4.root<br/>step2_G4_pileup_09_G4.root")]
  root --> ana["SimAnalyzer + GenPartAnalyzer<br/>common/simAnalyzer_cfg.py"] --> pdf["simAnalyzer_*_09_G4.pdf, page 6<br/>the display of B4"]
  root --> led["common/g4Ledger.py"] --> txt["ledger_09_G4.txt<br/>the ledger of B4"]
  root --> ext["09_G4/g4Extras_09_G4.py"] --> etx["extras_09_G4.txt"]
  root --> next["chapter 10 (the physics on), 11"]
```

### How to run

    ./09_G4/run_09_G4.sh                     # needs 07_GenJet/out/ and 08_PU/out/ (Rule D2); about 5 min
    RUN=0 ./09_G4/run_09_G4.sh               # only write the two configurations
    ANALYZE=0 ./09_G4/run_09_G4.sh           # the two SIM jobs, no analyzers
    PUSEED=20241 ./09_G4/run_09_G4.sh        # the seed base of chapter 08 (default); the Geant4 seed of the library is PUSEED+2

The script sets `CHAPTER=09_G4`, sources `common/jitjet_common.sh`, calls `jitjet_init` (the 2025 settings,
`NPU=64`, `SKIP=746`), `jitjet_build` (it compiles the physics list) and `jitjet_prev` for the two inputs and for
`08_PU/out/draw_08_PU.txt` (the number of library events the draw uses, 995). Then `run_g4 signal` (one event) and
`run_g4 pileup` (all 1000 events), `draw signal` and `draw pileup` (event `1:1:747`), the three `g4Ledger.py` calls and
`g4Extras_09_G4.py`. Run times from the logs of `out/` (16 November 2026): the signal job 42 s from the opening of the
input to its closing (`step2_G4_signal_09_G4.log`, 13:32:46 to 13:33:28), the library job 2 min 56 s (13:33:41 to
13:36:37), of which 2 min 13 s for the 1000 events.

### The cmsDriver.py commands

From the headers of `09_G4/step2_G4_signal_09_G4_cfg.py` and `step2_G4_pileup_09_G4_cfg.py`:

    cmsDriver.py step2 --filein file:$PWD/07_GenJet/out/step2_GENJET_07_GenJet.root \
      --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended --beamspot DBrealistic \
      -n 1 -s SIM --datatier GEN-SIM --eventcontent FEVTDEBUG --fileout file:step2_G4_signal_09_G4.root \
      --customise_commands "process.g4SimHits.UseMagneticField = cms.bool(False)\nprocess.g4SimHits.Physics.type = cms.string('SimG4Core/Physics/JourneyTransportPhysics')\nprocess.g4SimHits.Physics.G4TransportWithMSC = cms.int32(0)\nprocess.g4SimHits.Physics.G4GammaGeneralProcess = cms.bool(False)\nprocess.g4SimHits.TrackerSD.ZeroEnergyLoss = cms.bool(True)" \
      --python_filename 09_G4/step2_G4_signal_09_G4_cfg.py --no_exec
    cmsDriver.py step2 --filein file:$PWD/08_PU/out/step1_GEN_MinBias_08_PU.root   ...the same...   -n -1 \
      --fileout file:step2_G4_pileup_09_G4.root \
      --customise_commands "...the same five lines...\nprocess.RandomNumberGeneratorService.g4SimHits.initialSeed = 20243"

| argument | meaning |
|---|---|
| `step2` | NEW: the name of the configuration (free; the GEN jobs were `step1`) |
| `-s SIM` | NEW: the step, the sequence `psim` of `Configuration/StandardSequences/python/SimIdeal_cff.py` = `g4SimHits` + `randomEngineStateProducer` |
| `--datatier GEN-SIM` | the new tier name written in the output (the generator products are copied, the SIM ones added) |
| `-n -1` | NEW: all events of the input (the 1000 library collisions) |
| `UseMagneticField = False` | NEW: no field, the primaries fly in straight lines |
| `Physics.type = 'SimG4Core/Physics/JourneyTransportPhysics'` | NEW: the physics list of `plugins/JourneyTransportPhysics.cc` (step 2 below): every Geant4 particle is constructed, no process registered, only the transportation that `G4VModularPhysicsList` adds itself. The standard lists all register `G4DecayPhysics`, and `/process/inactivate Decay` cannot help: the commands of `G4Commands` are applied before the processes exist (the comment at the top of the plugin) |
| `Physics.G4TransportWithMSC = 0`, `Physics.G4GammaGeneralProcess = False` | NEW: no coupling of the transportation to multiple scattering, no "general" photon process (there are no processes) |
| `TrackerSD.ZeroEnergyLoss = True` | NEW: the tracker sensitive detector records a crossing without energy deposit (`SimG4CMS/Tracker/src/TkAccumulatingSensitiveDetector.cc`, line 108), so every sensor crossing is a `PSimHit` with `energyLoss() = 0` |
| `RandomNumberGeneratorService.g4SimHits.initialSeed = 20243` | NEW (library only): `PUSEED + 2`; only the HF shower library draws random numbers in this run |
| every other argument | as in chapters 01, 07 and 08 (see above) |

### The cmsRun job

A physics list built in this package links the shared Geant4 libraries, while the release's simulation "biglib"
(`biglib/pluginSimulation.so`) carries its own statically linked Geant4; with both loaded the job crashes in the
`PhysicsList` constructor. The script runs `cmsRun` with the biglib directories removed from `LD_LIBRARY_PATH`
(`sim_ld_library_path` of `common/jitjet_common.sh`, line 199, through `CMSRUN_PREFIX`):

    cd 09_G4/out
    env LD_LIBRARY_PATH=$(echo "$LD_LIBRARY_PATH" | tr ':' '\n' | grep -v '/biglib/' | paste -sd:) \
        cmsRun ../step2_G4_signal_09_G4_cfg.py > step2_G4_signal_09_G4.log 2>&1

The configuration loads `GeometrySimDB_cff` (the `dd4hep` modifier of the `Run3` era selects
`Configuration/Geometry/python/GeometryDD4hepSimDB_cff.py`: `DDDetectorESProducerFromDB` with label `Extended`, then
`DDCompactViewESProducer`), `MagneticField_cff` (loaded, switched off for `g4SimHits` by the customise line) and
`SimIdeal_cff`, i.e. `g4SimHits` with all defaults of `SimG4Core/Application/python/g4SimHits_cfi.py`. The log shows the
Geant4 version of the release, `geant4-11-02-patch-02 [MT] (21-June-2024)`.

### The analysis of the chapter: the display and the ledger (B4)

    cd 09_G4/out
    cmsRun ../../common/simAnalyzer_cfg.py inputFiles=file:$PWD/step2_G4_signal_09_G4.root outputFile=simAnalyzer_signal_09_G4.root \
      maxEvents=1 eventsToProcess=1:1:1 simStage=1 genStages=5 globalTag=auto:phase1_2025_realistic era=Run3_2025 \
      geometry=DB:Extended pdfFile=simAnalyzer_signal_09_G4.pdf sampleLabel="..."      # and eventsToProcess=1:1:747 on the library
    pdftoppm -cropbox -r 110 -png simAnalyzer_signal_09_G4.pdf simAnalyzer_signal_09_G4_page
    python3 ../../common/g4Ledger.py step2_G4_signal_09_G4.root --events 1:1:1 --label "(9a) signal"
    python3 ../../common/g4Ledger.py step2_G4_pileup_09_G4.root --events 1:1:747-1:1:810 --label "(9b) the 64 in-time pileup collisions"
    python3 ../../common/g4Ledger.py step2_G4_pileup_09_G4.root --events 1:1:1-1:1:746,1:1:811-1:1:995 --totals --label "(9b') ..."
    python3 ../g4Extras_09_G4.py step2_G4_signal_09_G4.root step2_G4_pileup_09_G4.root 1:1:747 > extras_09_G4.txt

`SimAnalyzer` (`plugins/SimAnalyzer.cc`, NEW) adds five SIM pages after the five generator pages of `GenPartAnalyzer`:
page 6 the primaries in eta-phi (status 1 `genParticles` with a `SimTrack` by kind, the others as grey crosses, the
`|eta| = 6` edge of the plot), page 7 the crossings of the tracker/calorimeter boundary, page 8 the secondaries by
creator process (none here), pages 9 and 10 the `PSimHit`s and `PCaloHit`s. `simStage=1` marks "1 transport" in the
right panel; `genStages=5` draws the generator pages first. The chapter uses page 6 of both PDFs.

`common/g4Ledger.py` (NEW) reads `generatorSmeared`, the `SimTrack`s and the `SimVertex`s: a status 1 particle whose
barcode is the `genpartIndex()` of a `SimTrack` starting at the collision is a primary; a `SimTrack` whose vertex is at
`|z| > 100 m` is a proton that the PPS transport hands to Geant4 at the Roman pots, matched to a stable proton of the
same side by energy; the other stable particles are classified `|eta| > 5.5`, `p < 40 MeV`, neutrino or "other", in
this order, with the eta of the momentum. `09_G4/g4Extras_09_G4.py` (NEW, not copied here) writes `extras_09_G4.txt`:
the crossings into a calorimeter volume by surface, the eta cut as a line for the signal particles near `|eta| = 5.5`,
the HF shower library and the tracker crossings (the last two are used by chapter 10).

## Step 1: the detector that Geant4 is given

```mermaid
flowchart LR
  gt["global tag 150X_mcRun3_2025_realistic_v1<br/>GeometryFileRcd, label Extended<br/>payload 141DD4hepV2_Extended2024"] --> det["DDDetectorESProducerFromDB<br/>DetectorDescription/DDCMS"]
  det --> cv["DDCompactViewESProducer<br/>cms::DDCompactView"]
  cv --> wm["g4SimHits: RunManagerMT::initG4, line 115<br/>DDDWorld, g4GeometryDD4hepSource = True<br/>SimG4Core/Application, SimG4Core/Geometry"]
  wm --> world["Geant4 world:<br/>World, OCMS, CMSE<br/>BEAM, Tracker, CALO, MUON, VCAL<br/>CMStoZDC (InterimRegion), ZDC, RP"]
  xml["release XML of the same detector<br/>Geometry/CMSCommonData/data/dd4hep/<br/>cmsExtendedGeometry2024.xml"] -.-> gt
```

### The commands

No new `cmsDriver.py` argument: `--geometry DB:Extended` and `--conditions auto:phase1_2025_realistic` are in
`chapter_08_PU.md`. What the step reads is shown by `conddb` and by the XML of the release:

    conddb list 150X_mcRun3_2025_realistic_v1 | grep -E 'GeometryFileRcd|MFGeometryFileRcd|MagFieldConfigRcd'
    conddb list 150X_mcRun3_2024_realistic_v2 | grep -E 'GeometryFileRcd|MFGeometryFileRcd|MagFieldConfigRcd'
    grep -c '\.xml' $CMSSW_RELEASE_BASE/src/Geometry/CMSCommonData/data/dd4hep/cmsExtendedGeometry2024.xml     # 374 files
    diff $CMSSW_RELEASE_BASE/src/Geometry/CMSCommonData/data/dd4hep/cmsExtendedGeometry202{4,5}.xml

### Our analysis code

The dimensions of figure 9.2 are read from `cms.xml` and the beam pipe (`grep -n` of the named files):

    D=$CMSSW_RELEASE_BASE/src/Geometry/CMSCommonData/data
    grep -nE '"(TrackCalorR|CalorMuonR|TrackBeamZ2|TrackBeamR3|PIXNoseLength|CalorBeamZ2|CalorBeamR2|ForwdBeamR1|ForwdVcalZ1|ForwdVcalZ2|ForwdVcalR1)"' $D/cms/2021/v3/cms.xml
    grep -n 'BeampipeRout1"' $D/beampipe/2021/v1/beampipe.xml
    grep -n 'CMStoZDC' $D/extend/v3/cmsextent.xml
    grep -n 'zposition' $CMSSW_RELEASE_BASE/src/Geometry/ForwardCommonData/data/cmszdc.xml

and the edges seen from the nominal point and from our vertex:

    python3 -c "
    import math
    print('HF front face / back face seen from the centre: eta %.2f / %.2f' % (math.asinh(1114.95/12.495), math.asinh(1280.05/12.495)))
    print('corner of the Tracker volume seen from z = +3.11 cm: eta %.3f' % -math.asinh((293.2 + 3.11) / 123.3))
    print('Z_lmax = 2.9 sinh 5.5 = %.1f cm, Z_hector = 2.9 sinh 8.2 = %.1f cm' % (2.9 * math.sinh(5.5), 2.9 * math.sinh(8.2)))"

## Step 2: the hand-over cuts

```mermaid
flowchart LR
  hep[("generatorSmeared<br/>edm::HepMCProduct<br/>HepMC vertices, barcodes")] --> gen
  subgraph g4["g4SimHits (OscarMTProducer), per event"]
    gen["Generator::HepMC2G4<br/>SimG4Core/Generators/src/Generator.cc"] --> c1{"status 1: line at |z| = 52.8 m<br/>inside r = 2.9 cm?"}
    c1 -- "yes: n, nbar, gamma only" --> prim["G4PrimaryParticle<br/>setGenId(barcode)"]
    c1 -- no --> c2{"0.04 < p < 99999 GeV?<br/>line leaves r = 2.9 cm<br/>before |z| = 354.8 cm?"}
    c2 -- yes --> prim
    lhc["LHCTransport HepMC (PPS)<br/>nonCentralEvent2G4<br/>RunManagerMTWorker.cc 666-670"] --> prim
    prim --> st["StackingAction<br/>TrackNeutrino = False: neutrinos killed<br/>SimG4Core/Application"]
    st --> step["SteppingAction<br/>dead regions QuadRegion, InterimRegion<br/>CMStoZDCtransport = False"]
    step --> trk["SimTrackManager<br/>SimTrack: genpartIndex = barcode"]
  end
  trk --> out[("vector&lt;SimTrack&gt; g4SimHits")]
```

### The commands

No new `cmsDriver.py` argument. The cut parameters are the defaults of `g4SimHits_cfi.py` (`Generator` PSet lines
273-283, `StackingAction.TrackNeutrino` line 308, `SteppingAction.CMStoZDCtransport` line 351; `HectorEtaCut` =
`EtaCutForHector = 8.2` from `SimG4Core/Application/python/hectorParameter_cfi.py`, line 4, imported at line 3). The effective values, era by era (one
python per era: a second `cms.Process` with other modifiers raises "tried to redefine which Modifiers to use"):

    for era in Run3_2025 Run3_2024 Run3_pp_on_PbPb_2025 Run3_2025_UPC Phase2C17I13M9; do python3 - $era <<'EOF'
    import sys, hashlib, importlib, FWCore.ParameterSet.Config as cms
    era = sys.argv[1]; p = cms.Process('X', getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % era), era))
    p.load('SimG4Core.Application.g4SimHits_cfi'); g = p.g4SimHits
    h = lambda x: hashlib.md5(getattr(g, x).dumpPython().encode()).hexdigest()[:8]
    print('%-21s Generator %s StackingAction %s SteppingAction %s | RDecLenCut %s CMStoZDCtransport %s LHCTransport %s ZDC SD+hits %s' % (era,
          h('Generator'), h('StackingAction'), h('SteppingAction'), g.Generator.RDecLenCut.value(), g.SteppingAction.CMStoZDCtransport.value(),
          g.LHCTransport.value(), 'ZdcSensitiveDetector' in g.OnlySDs and 'ZDCHITS' in g.CaloHits))
    EOF
    done

prints (the three PSets have the same hash in all five eras):

    Run3_2025             Generator baaa6a80 StackingAction c2e44869 SteppingAction ce6fadc7 | RDecLenCut 2.9 CMStoZDCtransport False LHCTransport True ZDC SD+hits True
    Run3_2024             Generator baaa6a80 StackingAction c2e44869 SteppingAction ce6fadc7 | RDecLenCut 2.9 CMStoZDCtransport False LHCTransport True ZDC SD+hits True
    Run3_pp_on_PbPb_2025  Generator baaa6a80 StackingAction c2e44869 SteppingAction ce6fadc7 | RDecLenCut 2.9 CMStoZDCtransport False LHCTransport False ZDC SD+hits True
    Run3_2025_UPC         Generator baaa6a80 StackingAction c2e44869 SteppingAction ce6fadc7 | RDecLenCut 2.9 CMStoZDCtransport False LHCTransport False ZDC SD+hits True
    Phase2C17I13M9        Generator baaa6a80 StackingAction c2e44869 SteppingAction ce6fadc7 | RDecLenCut 2.9 CMStoZDCtransport False LHCTransport False ZDC SD+hits True

The same comparison was made on the complete processes written by `cmsDriver.py step2 -s SIM --no_exec` for
`--era Run3_2025 --conditions auto:phase1_2025_realistic --geometry DB:Extended` and for `--era Phase2C17I13M9
--conditions auto:phase2_realistic_T33 --geometry ExtendedRun4D110` (`process.g4SimHits.dumpPython()`, written in a
scratch directory): `Generator`, `StackingAction` and `SteppingAction` identical; the differences are `CaloHits`,
`OnlySDs`, `TrackHits`, `SaveCaloBoundaryInformation`, `ECalSD` (`StoreLayerTimeSim`, `TimeSliceUnit`),
`LHCTransport` (True to False), `MuonSD.HaveDemoChambers` and `g4GeometryDD4hepSource` (True to False).

### Our analysis code

The drops of table 9.1 by kind, the very-forward rule tested on the line from the vertex as in `Generator.cc` (lines
290-307), the border particles and the particles at `5.2 < |eta| < 5.5` (FWLite, about 7 s):

    python3 - 09_G4/out/step2_G4_signal_09_G4.root 09_G4/out/step2_G4_pileup_09_G4.root <<'EOF'
    import sys, math, collections, ROOT
    from DataFormats.FWLite import Events, Handle
    db = ROOT.TDatabasePDG.Instance()
    R, ZH = 2.9, 2.9 * math.sinh(8.2)                       # RDecLenCut and Z_hector [cm]
    def kind(pdg):
        a = abs(pdg)
        if a in (12, 14, 16): return 'neutrino'
        if a in (22, 11, 13, 2112): return {22: 'photon', 11: 'electron', 13: 'muon', 2112: 'n' if pdg > 0 else 'nbar'}[a]
        q = db.GetParticle(pdg); return 'charged hadron' if q and q.Charge() != 0 else 'neutral hadron'
    def run(fname, first, last):                            # one function per file: fresh handles, the Events kept alive
        hHep, hT, hV = Handle('edm::HepMCProduct'), Handle('std::vector<SimTrack>'), Handle('std::vector<SimVertex>')
        out = collections.defaultdict(lambda: [0, 0., 0.]); lists = collections.defaultdict(list)
        events = Events('file:' + fname)
        for ev in events:
            e_ = ev.eventAuxiliary().event()
            if not first <= e_ <= last: continue
            ev.getByLabel('generatorSmeared', hHep); ev.getByLabel('g4SimHits', hT); ev.getByLabel('g4SimHits', hV)
            V, T = hV.product(), hT.product()
            far = lambda t: abs(V[t.vertIndex()].position().z()) > 10000.          # Roman pots (as test/common/g4Ledger.py)
            prim = {t.genpartIndex(): t for t in T if t.genpartIndex() > 0 and not far(t)}
            g = hHep.product().GetEvent(); gen = []; it = g.particles_begin()
            while it != g.particles_end():
                p = it.__deref__(); it.__preinc__()
                if p.status() == 1: gen.append(p)
            pps = set()
            for m in [t.momentum() for t in T if t.genpartIndex() > 0 and far(t)]:
                c = [p for p in gen if p.pdg_id() == 2212 and p.momentum().pz() * m.pz() > 0 and p.barcode() not in prim and p.barcode() not in pps]
                if c: pps.add(min(c, key=lambda p: abs(p.momentum().e() - m.e())).barcode())
            for p in gen:
                m = p.momentum(); pt = math.hypot(m.px(), m.py()); mom = math.sqrt(pt * pt + m.pz()**2)
                et = math.asinh(m.pz() / pt) if pt > 0 else math.copysign(99., m.pz())
                v = p.production_vertex().position(); x, y, z = v.x() / 10., v.y() / 10., v.z() / 10.   # HepMC mm -> cm
                zi = math.copysign(ZH, m.pz()); d = (zi - z) / m.pz()
                forward = math.hypot(x + d * m.px(), y + d * m.py()) <= R                # the very-forward line test, Generator.cc 290-307
                if p.barcode() in pps: r = 'PPS'
                elif p.barcode() in prim:
                    r = 'primary'
                    if abs(et) > 5.5:
                        r2 = 'kept >5.5, very-forward rule' if forward else 'kept >5.5, border'
                        s = out[(r2, kind(p.pdg_id()))]; s[0] += 1; s[1] += m.e()
                        s = out[(r2, 'all')]; s[0] += 1; s[1] += m.e(); s[2] = min(s[2] or 99., abs(et))
                        if not forward: lists['border'].append((e_, p.pdg_id(), round(m.e(), 1), round(et, 2), round(z, 2)))
                    if 5.2 < abs(et) < 5.5:
                        s = out[('kept 5.2-5.5', 'all')]; s[0] += 1; s[1] += m.e()
                        if not prim[p.barcode()].crossedBoundary(): out[('kept 5.2-5.5, no calorimeter', 'all')][0] += 1
                elif abs(et) > 5.5: r = 'eta>5.5'
                elif mom < 0.04: r = 'p<40MeV'; lists[r].append(round(1000 * mom, 1))
                elif abs(p.pdg_id()) in (12, 14, 16): r = 'neutrino'
                else: r = 'other'; lists[r].append((e_, p.pdg_id(), round(m.e(), 1), round(et, 2), round(z, 2)))
                for k in (kind(p.pdg_id()), 'all') + (('of which p, pbar',) if abs(p.pdg_id()) == 2212 else ()):
                    s = out[(r, k)]; s[0] += 1; s[1] += m.e(); s[2] += pt
                if r == 'eta>5.5':
                    lists['eta'].append(abs(et))
                    for k, cut in (('beyond 8.2', 8.2), ('beyond 6 (display edge)', 6.0)):
                        if abs(et) > cut: s = out[(r, k)]; s[0] += 1; s[1] += m.e()
                if r == 'PPS': lists['PPS'].append(abs(et))
        print('== %s, events %d-%d' % (fname, first, last))
        for k in sorted(out):
            if k[0] == 'primary': continue
            extra = ' |eta| from %.2f' % out[k][2] if 'kept >' in k[0] and k[1] == 'all' else '' if 'kept' in k[0] or 'beyond' in k[1] else ' pT=%.1f' % out[k][2]
            print('  %-30s %-24s n=%-5d E=%.1f%s' % (k[0], k[1], out[k][0], out[k][1], extra))
        for k in ('eta', 'PPS'):
            if lists[k]: print('  %s: |eta| %.2f-%.2f' % (k, min(lists[k]), max(lists[k])))
        for k in ('p<40MeV', 'other', 'border'):
            if lists[k]: print('  list', k, lists[k] if k != 'p<40MeV' or len(lists[k]) < 10 else '%d entries' % len(lists[k]))
    run(sys.argv[1], 1, 1)
    run(sys.argv[2], 747, 810)
    EOF

Library event 747 and its Roman-pot proton (the display of B4):

    python3 - 09_G4/out/step2_G4_pileup_09_G4.root <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    hT, hV, hG = Handle('std::vector<SimTrack>'), Handle('std::vector<SimVertex>'), Handle('std::vector<reco::GenParticle>')
    events = Events('file:' + sys.argv[1])
    for ev in events:
        if ev.eventAuxiliary().event() != 747: continue
        ev.getByLabel('g4SimHits', hT); ev.getByLabel('g4SimHits', hV); ev.getByLabel('genParticles', hG)
        T, V, G = hT.product(), hV.product(), hG.product()
        near = [t for t in T if t.genpartIndex() > 0 and abs(V[t.vertIndex()].position().z()) < 10000.]
        far = [t for t in T if t.genpartIndex() > 0 and abs(V[t.vertIndex()].position().z()) >= 10000.]
        eta = sorted(G[t.genpartIndex() - 1].eta() for t in near)
        print('library event 747: %d stable, %d primaries at the vertex, eta %.2f to %.2f; %d SimTrack at the Roman pots' % (
            sum(p.status() == 1 for p in G), len(near), eta[0], eta[-1], len(far)))
        for t in far:
            print('  Roman-pot SimTrack: pdg %d E %.1f GeV, starts at z = %.1f m' % (t.type(), t.momentum().E(), V[t.vertIndex()].position().z() / 100.))
        for p in G:
            if p.status() == 1 and p.pdgId() == 2212: print('  stable proton E %.1f GeV eta %.2f' % (p.energy(), p.eta()))
        break
    EOF

## Step 3: the decays that Pythia already made

```mermaid
flowchart LR
  gp["generatorSmeared<br/>status 2 particle with end vertex"] --> c{"Generator.cc line 369:<br/>decay radius r2 >= RDecLenCut = 2.9 cm<br/>and |z2| < 52.8 m?"}
  c -- "no (all 302 of the signal)" --> d["daughters are primaries<br/>at the decay point (lines 186-193)"]
  c -- yes --> pd["parent is a primary<br/>with a predefined decay<br/>particleAssignDaughters, line 397"]
  d --> v["SimTrackManager::getOrCreateVertex<br/>new SimVertex if more than 1 um<br/>from the saved ones (lines 35, 208)<br/>SimG4Core/Notification"]
  pd --> v
  v --> out[("vector&lt;SimVertex&gt; g4SimHits<br/>29 for the signal")]
```

### The commands

No new argument and no new setting: `RDecLenCut` and `LDecLenCut` are the defaults of `g4SimHits_cfi.py` (lines
282-283), `ParticleDecays:tau0Max = 10` the setting of `Configuration/Generator/python/Pythia8CommonSettings_cfi.py`
(line 11) explained in `chapter_06_Decay.md`.

### Our analysis code

The generator decays, the `SimVertex`s and the weak decays of table 9.2 (the indices of chapter 06):

    python3 - 09_G4/out/step2_G4_signal_09_G4.root <<'EOF'
    import sys, math, collections
    from DataFormats.FWLite import Events, Handle
    hV, hG = Handle('std::vector<SimVertex>'), Handle('std::vector<reco::GenParticle>')
    events = Events('file:' + sys.argv[1])
    for ev in events:
        ev.getByLabel('g4SimHits', hV); ev.getByLabel('genParticles', hG); V, G = hV.product(), hG.product()
        pv = V[0].position()
        dist = lambda v, d: math.sqrt((v.x() - d.vx())**2 + (v.y() - d.vy())**2 + (v.z() - d.vz())**2)
        dec = [p for p in G if p.status() == 2 and p.numberOfDaughters() > 0]
        rd = [math.hypot(p.daughter(0).vx(), p.daughter(0).vy()) for p in dec]
        print('%d generator decays, decay radius up to %.2f cm, %d at r >= RDecLenCut = 2.9 cm' % (len(dec), max(rd), sum(r >= 2.9 for r in rd)))
        print('%d SimVertex, %d with a parent track' % (V.size(), sum(not v.noParent() for v in V)))
        who = collections.Counter(min(dec, key=lambda p: dist(v.position(), p.daughter(0))).pdgId() for v in list(V)[1:])
        print('the other SimVertexs are the decays of (pdg: n):', dict(who))
        for i in (829, 1503, 1725, 1817):     # B-, B+, D0 (of the D_0*(2300)0 of the B-), D0bar (of the B+)
            p = G[i]; d = p.daughter(0)
            fl = math.sqrt((d.vx() - p.vx())**2 + (d.vy() - p.vy())**2 + (d.vz() - p.vz())**2)
            print('[%d] pdg %d E %.1f pT %.1f eta %.2f betagamma %.1f flight %.3f cm, decay at (r, z) = (%.2f, %.2f) cm, %.2f cm from the collision; mother %d; daughters %s' % (
                i, p.pdgId(), p.energy(), p.pt(), p.eta(), p.p() / p.mass(), fl, math.hypot(d.vx(), d.vy()), d.vz(), dist(pv, d), p.mother(0).pdgId(),
                [p.daughter(k).pdgId() for k in range(p.numberOfDaughters())]))
    EOF

Where the straight lines enter the first barrel pixel layer (figure 9.3). A transport-only `PSimHit` stores the time of
flight at the sensor entry (the pre-step global time, `TkAccumulatingSensitiveDetector.cc`, line 228); the primary flies
in a straight line from its vertex, so the entry point is the vertex plus the flight `c * beta * (tof - t0)` along the
momentum (layer = bits 20-23 of the PXB `DetId`):

    python3 - 09_G4/out/step2_G4_signal_09_G4.root <<'EOF'
    import sys, math, collections
    from DataFormats.FWLite import Events, Handle
    hT, hV, hH = Handle('std::vector<SimTrack>'), Handle('std::vector<SimVertex>'), Handle('std::vector<PSimHit>')
    c = 29.9792458                                          # cm/ns
    events = Events('file:' + sys.argv[1])
    for ev in events:
        ev.getByLabel('g4SimHits', hT); ev.getByLabel('g4SimHits', hV)
        trk = {t.trackId(): t for t in hT.product()}; V = hV.product()
        ev.getByLabel(('g4SimHits', 'TrackerHitsPixelBarrelLowTof'), hH)
        byl = collections.defaultdict(list)
        for h in hH.product():
            t = trk[h.trackId()]; p = t.momentum(); v = V[t.vertIndex()].position()
            L = (h.timeOfFlight() - v.t() * 1e9) * c * p.P() / p.E()   # straight flight to the sensor entry [cm]
            byl[(h.detUnitId() >> 20) & 0xF].append((math.hypot(v.x() + L * p.Px() / p.P(), v.y() + L * p.Py() / p.P()), h.trackId(), h.detUnitId()))
        for layer in sorted(byl):
            rs = sorted(x[0] for x in byl[layer])
            print('PXB layer %d: %d hits from %d tracks in %d modules, entry radius %.2f-%.2f cm, %d below 2.9 cm' % (
                layer, len(rs), len(set(x[1] for x in byl[layer])), len(set(x[2] for x in byl[layer])), rs[0], rs[-1], sum(r < 2.9 for r in rs)))
        l1 = byl[1]
        print('layer 1: modules with an entry below 2.9 cm: %d of %d; inner ring up to %.3f cm, outer ring from %.3f cm' % (
            len(set(x[2] for x in l1 if x[0] < 2.9)), len(set(x[2] for x in l1)), max(x[0] for x in l1 if x[0] < 2.9), min(x[0] for x in l1 if x[0] >= 2.9)))
        print('layer 1 in bins of 0.05 cm:', sorted(collections.Counter(round(math.floor(x[0] / 0.05) * 0.05, 2) for x in l1).items()))
    EOF

The probability of the yellow block of step 3, for a $B^-$ like ours made at the beam line (mean transverse decay
length `pT/m * c tau0`, the Pythia8 values of `$PYTHIA8DATA/ParticleData.xml`, line 2336: `m0="5.27925" tau0="4.91100e-01"`):

    python3 -c "
    import math
    lt = 94.2789 / 5.27925 * 0.04911                     # cm
    print('mean transverse decay length %.3f cm; P(2.72 < r < 2.9 cm) = %.4f' % (lt, math.exp(-2.72 / lt) - math.exp(-2.9 / lt)))"

## The output file

`edmDumpEventContent file:09_G4/out/step2_G4_signal_09_G4.root` lists 68 products: the 32 of the input (11 of process
`GEN` of chapter 06 and 21 of `GENJET` of chapter 07, unchanged) and 36 NEW ones of process `SIM`. With the entries of our event
(FWLite, block below) and the size per event from `edmEventSize -v` (uncompressed / compressed bytes; signal file
552 479 bytes, library file 95 886 759 bytes for 1000 events):

| product (module `g4SimHits` unless noted) | type | signal: entries | signal: bytes | library: bytes per event |
|---|---|---|---|---|
| `""` | `vector<SimTrack>` | 571 | 145 498 / 59 466 | 37 843 / 15 297 |
| `""` | `vector<SimVertex>` | 29 | 4341 / 3179 | 677 / 268 |
| `TrackerHitsPixelBarrelLowTof` | `vector<PSimHit>` | 908 | 96 983 / 29 224 | 22 702 / 6568 |
| `TrackerHitsPixelEndcapLowTof` | `vector<PSimHit>` | 829 | 88 767 / 24 011 | 17 918 / 4603 |
| `TrackerHitsTIBLowTof` | `vector<PSimHit>` | 960 | 102 279 / 28 997 | 25 958 / 7073 |
| `TrackerHitsTIDLowTof` | `vector<PSimHit>` | 679 | 73 055 / 18 156 | 13 161 / 3107 |
| `TrackerHitsTOBLowTof` | `vector<PSimHit>` | 860 | 91 879 / 26 047 | 25 929 / 7038 |
| `TrackerHitsTECLowTof` | `vector<PSimHit>` | 2498 | 262 231 / 57 416 | 47 927 / 10 539 |
| the six `TrackerHits...HighTof` | `vector<PSimHit>` | 0 | 2453-2565 each | |
| `HcalHits` | `vector<PCaloHit>` | 746 (HF shower library) | 26 161 / 7297 | 5366 / 1248 |
| `EcalHitsEB`, `EcalHitsEE`, `EcalHitsES`, `CaloHitsTk`, `ZDCHITS`, `TotemHitsT2Scint` | `vector<PCaloHit>` | 0 | 2275-2401 each | `ZDCHITS` 19 / 5 |
| `MuonDTHits`, `MuonCSCHits`, `MuonRPCHits`, `MuonGEMHits`, `PLTHits`, `BCM1FHits`, `BHMHits`, `CTPPSPixelHits`, `CTPPSTimingHits`, `TotemHitsRP` | `vector<PSimHit>` | 0 | 2257-2369 each | |
| `MuonME0Hits`, `BSCHits`, `TotemHitsT1` | `vector<PSimHit>` | declared, not produced | 2257-2313 each | |
| `randomEngineStateProducer`, `TriggerResults` | `edm::RandomEngineStates`, `edm::TriggerResults` | | 2811, 2426 | |

The tracker `PSimHit`s are the crossings of the straight lines (no energy loss); the only calorimeter hits are those of
the HF shower library, which needs no physics process (chapter 10). The four simulation formats, as the next chapters
meet them:

| object | package | content |
|---|---|---|
| `SimTrack` | `SimDataFormats/Track` | a Geant4 track kept for the record: `type()` (pdg), `momentum()` at production, `trackId()`, `vertIndex()` (its `SimVertex`), `genpartIndex()` (the HepMC barcode of a primary, -1 otherwise), `trackerSurfacePosition()` / `crossedBoundary()` (the tracker/calorimeter boundary) |
| `SimVertex` | `SimDataFormats/Vertex` | a production point: `position()` (x, y, z in cm, t in s), `parentIndex()` / `noParent()`, `processType()` (0 for the generator) |
| `PSimHit` | `SimDataFormats/TrackingHit` | a crossing of a tracker or muon sensor: `entryPoint()` / `exitPoint()` in the local frame, `energyLoss()`, `timeOfFlight()` (ns), `pabs()`, `particleType()`, `detUnitId()`, `trackId()` |
| `PCaloHit` | `SimDataFormats/CaloHit` | a deposit summed per cell and track: `energy()`, `time()`, `id()` (the cell, in the simulation numbering), `geantTrackId()` |

The entries per collection:

    python3 - 09_G4/out/step2_G4_signal_09_G4.root <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    cols = [('std::vector<SimTrack>', ''), ('std::vector<SimVertex>', '')] + [('std::vector<PSimHit>', 'TrackerHits%s%sTof' % (d, t)) for d in ('PixelBarrel', 'PixelEndcap', 'TIB', 'TID', 'TOB', 'TEC') for t in ('Low', 'High')] + \
           [('std::vector<PCaloHit>', l) for l in ('EcalHitsEB', 'EcalHitsEE', 'EcalHitsES', 'HcalHits', 'CaloHitsTk', 'ZDCHITS', 'TotemHitsT2Scint')] + \
           [('std::vector<PSimHit>', l) for l in ('MuonDTHits', 'MuonCSCHits', 'MuonRPCHits', 'MuonGEMHits', 'MuonME0Hits', 'PLTHits', 'BCM1FHits', 'BHMHits', 'BSCHits', 'CTPPSPixelHits', 'CTPPSTimingHits', 'TotemHitsRP', 'TotemHitsT1')]
    events = Events('file:' + sys.argv[1])
    for ev in events:
        out = []
        for t, l in cols:
            h = Handle(t); ev.getByLabel(('g4SimHits', l) if l else 'g4SimHits', h)
            out.append('%s %s' % (l or t.split('<')[1][:-1], h.product().size() if h.isValid() else 'not produced'))
        print('; '.join(out))
    EOF

## The numbers

Every number of the .tex, with its source. `L` = `09_G4/out/ledger_09_G4.txt`, `X` = `09_G4/out/extras_09_G4.txt`,
`A` = `09_G4/out/simAnalyzer_signal_09_G4.log`, `C` = the cut block of step 2, `D` = the decay block of step 3, `P` =
the pixel block of step 3; release files below `$CMSSW_RELEASE_BASE/src`.

### What this chapter is about, From the previous chapter

| number | source |
|---|---|
| 634 stable, 571 primaries; $6923\GeV$ of $13\,600$; 64 collisions: $246\TeV$ (245 846.4 GeV) of $870\TeV$ | `L`, lines 3 and 84 |
| signal job under a minute, library about three minutes | the logs of `out/` (Overview, "How to run") |
| library events 1-746, 747-810, 811-995; 64 in-time, 931 out-of-time; 995 mixed | `08_PU/out/draw_08_PU.txt` (chapter 08, `tab:draw`); `L`, the labels of the three parts |
| 64 collisions: 10 893 stable, $870.4\TeV$, $4507\GeV$ of pT | `L`, line 84 (`total(64)`) |
| signal vertex $(0.028, -0.017, 3.11)\cm$; event 747 at $(0.028, -0.018, 2.16)\cm$ | `A` page 1 `PV=(0.0276598,-0.0169037,3.11193)`; `simAnalyzer_pileup_09_G4.log` page 1 `PV=(0.0276303,-0.0177769,2.1553)` |
| same geometry and field in the 2024 and 2025 tags; identical files | "The 2024 and the 2025 settings" below |
| $B^-$: 9 stable, pT 94.3, eta -1.57; $95.5\GeV$ antineutrino; $B^{*+}$: 16, pT 114.2, eta -3.75 | `A` line 15 (stage 5: `pt=94.2789 eta=-1.56724`, `pt=114.174 eta=-3.74697`); `L` line 3 (neutrino 95.5) |

### Step 1: the detector

| number | source |
|---|---|
| Tracker $r=123.3\cm$, $|z|=293.2\cm$, nose to $355.1\cm$ ($2.932\,$m + $619.5\,$mm) | `Geometry/CMSCommonData/data/cms/2021/v3/cms.xml`: `TrackCalorR` line 21, `TrackBeamZ2` line 25, `PIXNoseLength` line 47 |
| CALO to $r=295\cm$; HF $11.1495$-$12.8005\,$m, $r=12.495$-$159.5\cm$ | `cms.xml`: `CalorMuonR` line 22, `ForwdVcalZ1/Z2` lines 100-101, `ForwdBeamR1` line 87, `ForwdVcalR1` line 102; the VCAL tube `Geometry/HcalCommonData/data/hcalforwardalgo.xml` line 18 |
| figure 9.2, the inner contour: $7.76\cm$ at $355\cm$, $8.93\cm$ at $554\cm$ | `cms.xml`: `TrackBeamR3` line 32, `CalorBeamR2` line 52, `CalorBeamZ2` line 49 |
| volume names `World`, `OCMS`, `CMSE`, `BEAM`, `Tracker`, `CALO`, `MUON`, `VCAL` | `cms.xml` lines 147, 151, 159; `beampipe/2021/v1/beampipe.xml` line 349; `Geometry/TrackerCommonData/data/Run2/tracker.xml` line 21; `caloBase/2017/v1/caloBase.xml` line 22; `muonBase/2018/v1/muonBase.xml` line 32; `hcalforwardalgo.xml` line 23 |
| 374 included files | `grep -c '\.xml' Geometry/CMSCommonData/data/dd4hep/cmsExtendedGeometry2024.xml` |
| beam pipe $2.25\cm$ | `beampipe/2021/v1/beampipe.xml` line 30 (`BeampipeRout1`) |
| HF hole $\abseta = 5.18$ / $5.32$ | the `python3 -c` of step 1 |
| `CMStoZDC` $|z| = 27.5$ to $139\,$m, $r<1\,$m, `InterimRegion` | `extend/v3/cmsextent.xml` lines 20, 44, 49 (dz $56\,$m $- 25\cm$ at $83\,$m $+ 25\cm$), 75-78; `Rmin = 0`, `CMSR2 = 1 m` lines 4, 10 |
| ZDC at $140\,$m | `Geometry/ForwardCommonData/data/cmszdc.xml` line 4 |
| Roman pots at $203\,$m | `SimTransport/PPSProtonTransport/python/CommonParameters_cfi.py` lines 10-11 (`PPSRegionStart_45/56 = 203`); our proton of event 747 starts at $z=-203.0\,$m (block of step 2) |
| corner $\eta = -1.611$; the b system at $-1.55$, the bbar system at $-3.75$ | `X` line 4; `A` page 1 (`b system: n=8/9 ... eta=-1.55313`, `bbar system: n=16/16 ... eta=-3.74697`) |
| 58 stable with $6817\GeV$ beyond 5.5 (signal); 2153 with $804\TeV$ (64 collisions); $92\%$ | `L`: `above 5.5   58 / 6817.1 / 20.3`, `2153 / 804489.7 / 731.0`; 804 489.7 / 870 400 = 0.924 |
| half the energy: $6817$ of $13\,600\GeV$ | `L` |

### Step 2: the hand-over cuts

| number | source |
|---|---|
| very-forward rule lines 307-309; momentum cut line 318; eta cut lines 330-356; `setGenId` line 394 | `SimG4Core/Generators/src/Generator.cc` |
| $52.8\,$m, $354.8\cm$ | `X` line 2 |
| `MinPCut = 0.04`, `MaxPCut = 99999.0`, `Min/MaxEtaCut = -5.5/5.5`, `RDecLenCut = 2.9`, `LDecLenCut = 30.0` | `g4SimHits_cfi.py` lines 277-283 |
| `TrackNeutrino = False`; neutrinos killed | `g4SimHits_cfi.py` line 308; `SimG4Core/Application/src/StackingAction.cc` line 189 |
| `LHCTransport = True` in Run 3; protons added | `g4SimHits_cfi.py` line 694; `RunManagerMTWorker.cc` lines 666-670 |
| table 9.1, signal: 56 / 6581.3 (27 charged hadrons 3869.2, of which 4 protons 1276.6; 8 neutral hadrons 1580.1 = 151.4 + 1226.2 + 202.5; 21 photons 1132.0); $5.52<\abseta<8.04$ | `C`, first part; `L` line 3 |
| table 9.1, 64 collisions: 1981 / 519 401.7 (1047 charged hadrons 371 757.7, 111 protons and antiprotons 85 246.0; 203 neutral hadrons 83 719.4 = 12 686.2 + 8331.3 + 62 701.9; 710 photons 62 618.0; 19 electrons; 1 muon; 1 neutrino); 192 beyond 8.2 | `C`, second part; `L` line 84 |
| $p<40\MeV$: 6 photons 27.1-38.3 MeV, 0.2 GeV; 102 (93 photons, 3 charged hadrons, 6 electrons), 3.0 GeV | `C`; `L` |
| neutrino: $95.5\GeV$, pT 37.5; the one $\nu_\mu$ of the 64 collisions in the eta row | `C` (`neutrino all n=1 E=95.5 pT=37.5`; `eta>5.5 neutrino n=1 E=290.6`) |
| its eta 7.11 | the neutrino block below (`event 760: pdg 14 E 290.6 GeV pT 0.48 GeV eta 7.11`) |
| other: 6 (292.0): 4 photons, 2 charged hadrons, $\abseta = 5.48$-$5.50$, vertices $1.8$ to $7.3\cm$ | `C`, `list other` |
| PPS: 18 protons, 104 857.0 GeV, $9.52<\abseta<11.97$ | `C`; `L` line 85 |
| kept beyond 5.5: signal 2 (neutron 151.2 at 9.72, $\pi^+$ 84.6 at -5.50); 64 collisions 154 (180 231.1): 147 (41 $n$, 3 $\bar n$, 103 $\gamma$; 179 666.7) and 7 border (564.4) at 5.50-5.52 | `C`; `L` (`above 5.5 ... 154 / 180231.1`) |
| the eta line: $\pi^+$ at $-5.5002$: 2.899 / 2.940 cm; photon $12.9\GeV$ at $-5.5240$: 2.887; $K^0_S$ at $+5.4824$: 2.903 / 2.951; flight $357.9\cm$ | `X` lines 21, 22, 37; 354.8 + 3.11 = 357.9 |
| 16 at $5.2<\abseta<5.5$ with $836\GeV$, 12 without a calorimeter; 341 and 194 in the 64 collisions | `C` (`kept 5.2-5.5`); `L` (`5.2 to 5.5   16 / 836.4`) |
| b system 8 of 9, pT 56.8 of 94.3; bbar 16 of 16, 114.2; net 20.3 and 57.5 | `A` lines 15 and 20 (`net b+bbar: |sum pT|=20.302`, `n=8/9 pt=56.8234`, `net |sum pT|=57.4538`) |
| $89\%$ of the pT, $51\%$ of the energy, 571 of 634 | `L`: `handed to Geant4: 90.1 % ..., 50.9 % ..., 89.2 %` |
| Phase-2: `LHCTransport = False`, 18 protons / $104.9\TeV$ dropped | `g4SimHits_cfi.py` line 759 (`phase2_common`); the era block of step 2; `Generator.cc` line 309 |

The neutrino of the 64 collisions:

    python3 - 09_G4/out/step2_G4_pileup_09_G4.root <<'EOF'
    import sys
    from DataFormats.FWLite import Events, Handle
    hG = Handle('std::vector<reco::GenParticle>')
    events = Events('file:' + sys.argv[1])
    for ev in events:
        e_ = ev.eventAuxiliary().event()
        if not 747 <= e_ <= 810: continue
        ev.getByLabel('genParticles', hG)
        for p in hG.product():
            if p.status() == 1 and abs(p.pdgId()) in (12, 14, 16):
                print('event %d: pdg %d E %.1f GeV pT %.2f GeV eta %.2f' % (e_, p.pdgId(), p.energy(), p.pt(), p.eta()))
    EOF

prints `event 760: pdg 14 E 290.6 GeV pT 0.48 GeV eta 7.11`.

### Step 3: the decays

| number | source |
|---|---|
| `tau0Max = 10` mm | `Configuration/Generator/python/Pythia8CommonSettings_cfi.py` line 11 |
| $c\tau_0$: $B^\pm$ 0.4911 mm, $D^0$ 0.1229 mm, $K^0_S$ 26.842 mm, $\Lambda$ 78.9 mm | `$PYTHIA8DATA/ParticleData.xml` (Pythia 8.311 of the release), lines 2336 and 1141 and the entries of 310 and 3122 |
| `RDecLenCut` used at lines 193 and 369, comment lines 186-187; `LDecLenCut` read line 56, printed line 90 | `Generator.cc` |
| 302 decays, the farthest at $r=1.21\cm$, 0 beyond 2.9 | `D`: `302 generator decays, decay radius up to 1.21 cm, 0 at r >= RDecLenCut = 2.9 cm` |
| 29 `SimVertex`s, none with a parent; 21 $\pi^0$, 1 $B^-$, 1 $B^+$, 2 $D^0$ + 2 $\bar D^0$, 1 $\bar K^0$ | `D`: `29 SimVertex, 0 with a parent track`, `{111: 21, -521: 1, -421: 2, 521: 1, 421: 2, -311: 1}` |
| the $\pi^0$ vertices 1 to 50 um from the $\pi^0$ production; the $\bar K^0 \to K^0_S$ point | a variant of `D` printing, for every status-2 `pi0` and `K0bar`, the distance between its production and decay: 1.05 to 48.25 um for the $\pi^0$s, 1.22 um for the $\bar K^0$ (daughter 310) |
| a new vertex beyond $1\um$ | `SimG4Core/Notification/src/SimTrackManager.cc` line 35 (`r_limit2 = 1.e-6`, in mm$^2$: the comment "10 micron in CMS units" is wrong, the positions of `TrackWithHistory` are in mm) and line 208; check: grouping the generator production points of the 571 primaries within 1 um gives 29 points, within 10 um 12 |
| table 9.2 | `D`: `[829] pdg -521 E 235.9 pT 94.3 eta -1.57 betagamma 44.7 flight 0.783 cm, decay at (0.32, 2.39)`; `[1503] pdg 521 E 2388.2 pT 112.6 eta -3.75 betagamma 452.4 flight 11.729 cm, (0.55, -8.60)`; `[1817] pdg -421 E 911.9 pT 42.4 eta -3.76 betagamma 489.0 flight 14.069 cm, (1.21, -22.66), 25.80 cm from the collision`; the daughters |
| mean $\beta\gamma c\tau_0$: 2.2, 22.2, 6.0 cm; fractions 0.36, 0.53, 2.34; $e^{-0.36}=0.70$, $e^{-2.34}=0.10$ | 44.7 x 0.04911 = 2.195; 452.4 x 0.04911 = 22.22; 489.0 x 0.01229 = 6.01; 0.783/2.195, 11.729/22.22, 14.069/6.01 |
| the $D^0$ of $84.7\GeV$, 0.1 mm, via the $D_0^*(2300)^0$ | `D`: `[1725] pdg 421 E 84.7 ... flight 0.010 cm ... mother 10421` |
| $\sinh 3.76 = 21$ | arithmetic (21.5) |
| layer 1: 362 hits, 350 tracks, 87 modules, $2.72$-$3.36\cm$, 200 below 2.9 in 45 modules; inner ring to $2.87$, outer from $3.04$; layer 2 from $6.56\cm$ | `P` |
| figure 9.3, the bins | `P`: `[(2.7, 87), (2.75, 71), (2.8, 41), (2.85, 1), (3.0, 38), (3.05, 41), (3.1, 27), (3.25, 36), (3.3, 16), (3.35, 4)]` |
| $8.8\mm$, $0.8\%$ | the probability block of step 3: `0.877 cm`, `0.0083` |

### Ledger and display

| number | source |
|---|---|
| table 9.3, every row | `L` (signal lines 6-15, 64 collisions lines 87-97, 931 collisions lines 105-115; "electrons, muons" = electrons + muons of `L`) |
| fractions 90.1 / 50.9 / 89.2, 80.7 / 28.2 / 84.6, 79.9 / 25.4 / 84.1 | `L`, the `handed to Geant4` lines |
| out-of-time drops 33 274 (7 623 374), 1742 (47), 63 (928), 97 (4398); 341 protons (1 820 634) | `L` line 102 (`total(931)`) |
| signal + in-time: 11 527, 884 000, 5036.3; 9357, 252 769, 4286.7; 81.2 / 28.6 / 85.1 %; 2037 (525 983), 108 (3.2), 1 (95.5), 6 (292.0) | sums of `L` lines 3 and 84 |
| 6677 GeV removed from the signal | 13 600 - 6923.0 |
| per collision: 137 primaries, $3.8\TeV$, $60\GeV$; tracker region 65 and $30\GeV$ | 8786/64, 245 846.4/64, 3815.0/64; 4152/64, 1920.0/64 |
| $1920/(5\times2\pi) = 61\GeV$; about $190\GeV$ for 200 collisions | arithmetic (61.1, x 200/64 = 191) |
| signal $6\%$ of the particles, $11\%$ of the pT | 571/9357, 471.7/4286.7 |
| $b$ at $(-1.55, -2.09)$, $\bar b$ at $(-3.75, 1.01)$; 63 crosses; 37 beyond $|\eta|=6$ | `A` page 1; the header of `simAnalyzer_signal_09_G4_page-06.png` ("63 without SimTrack: 56 |eta|>5.5, 6 p<40 MeV, 1 nu, 0 other; 38 beyond |eta|=6 (x)": 37 crosses and the forward neutron); `C` (`beyond 6 (display edge) n=37`) |
| event 747: 37 stable, 21 primaries at eta 0.09 to 5.48, 15 dropped with 6449.0 GeV, proton 6799.8 GeV at eta -11.97 at the Roman pots; the header's 22 | `L` line 20 (`1:1:747 37 ... 21 ... 15 (6449.0) ... 1 (6799.8)`); the event-747 block of step 2; `simAnalyzer_pileup_09_G4.log` page 1 (`nPrimaries=22 nStatus1=37 noSimTrack=16`) |
| from 0 (event 774: 4 stable, 2 dropped and 2 at the Roman pots) to 754 (event 760) | `L` lines 47 and 33 |

### The 2024 and the 2025 settings

The chapter runs with `YEAR=2025` (`common/jitjet_common.sh`): `auto:phase1_2025_realistic` =
`150X_mcRun3_2025_realistic_v1` (`Configuration/AlCa/python/autoCond.py`, line 107; 2024: line 95,
`150X_mcRun3_2024_realistic_v2`), era `Run3_2025`. The records a SIM job reads are the same tags in both global tags
(`conddb list`, step 1):

    GeometryFileRcd     Extended   141DD4hepV2_Extended2024
    MFGeometryFileRcd   160812     MFGeometry_160812        (and 90322: MFGeometry_90322)
    MagFieldConfigRcd   3.8T       MFConfig_160812_Run2_3_8T (and the other field values, identical)

`Era_Run3_2025_cff.py` = `Run3_2024` + `run3_GEM_2025`, `run3_SiPixel_2025`, `stage2L1Trigger_2025`, `run3_CSC_2025`,
`ecal_cctiming`; none occurs in `g4SimHits_cfi.py` (`grep -c` gives 0), and the effective `g4SimHits` of the two eras
is identical (`g4SimHits.dumpPython()` after `cms.Process('X', Run3_2024)` and `cms.Process('X', Run3_2025)`:
`diff` empty). Recorded in the V1 companion (not rerun for this version): the rerun of the chapter with the 2025
settings against the 2024 run (12 November 2026) gave identical ledgers and analyzer logs, and the two ROOT files were
identical product by product (signal 31 collections, 571 `SimTrack`s, 7480 hits; 0 differences); the 1000-collision
library of 16 November 2026 was rerun with the three year lines changed (`Era_Run3_2024_cff`,
`cms.Process('SIM',Run3_2024)`, `auto:phase1_2024_realistic`) and found identical event by event. The drawing of the
hits moves with the year: `SimAnalyzer` places the tracker hits with the reconstruction geometry and its alignment
(`TrackerAlignment_Run3MC_2023_rereco_v1` in the 2024 tag, `TrackerAlignment_Run3MC_2025_EOY_v1` in the 2025 tag; median
shift 10 um), which no plot resolves.

### Step 1, yellow: a 2025 job simulates the 2024 detector (release CMSSW_15_0_5)

- `conddb list 150X_mcRun3_2025_realistic_v1`: `GeometryFileRcd Extended 141DD4hepV2_Extended2024` (the FlatMinus,
  FlatPlus and ZeroMaterial variants are also `...Extended2024`); the 2024 tag `150X_mcRun3_2024_realistic_v2` has the same.
- `Configuration/AlCa/python/autoCond.py` line 107: `'phase1_2025_realistic' : '150X_mcRun3_2025_realistic_v1'`.
- `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py` lines 2974-2979: the `2025` workflows run with
  `'Geom' : 'DB:Extended'`, `'GT' : 'auto:phase1_2025_realistic'`, `'Era' : 'Run3_2025'`.
- `Configuration/StandardSequences/python/GeometryConf.py` line 15 `'DBExtended2025' : 'DB:Extended'`, line 75
  `'Extended2025' : 'Extended2025,Extended2025Reco'`; `Configuration/Geometry/python/GeometryExtended2025_cff.py` imports
  `cmsExtendedGeometry2025XML_cfi`.
- `diff Geometry/CMSCommonData/data/dd4hep/cmsExtendedGeometry2024.xml cmsExtendedGeometry2025.xml`: four lines, line 7
  `materials/2021/v3` to `v4` (adds `MB4ShieldsBoronPolyethylUH050`), line 243 `mb4Shield/2021/v1` to `v2` (DT MB4 neutron
  shields), line 246 `rpcf/2024/v3` to `rpcf/2025/v1` (one more `DDMuonAngular` block), line 249 `gem21/2024/v2` to
  `gem21/2025/v2` (more `GEMBox21F` chambers in `GEMDisk21LN`, lines 2390-2415 of `gem21/2025/v2/gem21.xml`). The same four
  differences are in `cmsExtendedGeometry2024XML_cfi.py` / `2025XML_cfi.py`.
- `diff Geometry/MuonCommonData/data/gem21/2024/v2/gem21.xml gem21/2025/v2/gem21.xml`: lines 2390-2415 add two
  `muon:DDGEMAngular` blocks in `GEMDisk21LN` with child `GEMBox21F`, `n = 2` and `n = 1`: three more chambers;
  `GEMDisk21LN` is placed in `mf:ME2RingN` (lines 963-967), the negative endcap. The muon reconstruction of 2025
  switches GE2/1 off (`RecoLocalMuon/GEMRecHit/python/gemRecHits_cfi.py` line 19:
  `run3_GEM_2025.toModify(gemRecHits, ge21Off=True, applyMasking=True)`), which is for the muon chapters.

### Step 2, yellow: the very-forward particles never reach the ZDC (release CMSSW_15_0_5)

- `SimG4Core/Generators/src/Generator.cc` lines 307-309: status 1, `|zimpact| >= Z_hector` and `rimpact2 <= theDecRCut2`:
  `toBeAdded = (2112 == std::abs(pdg) || 22 == pdg)`; line 87 `Z_hector` from `EtaCutForHector = 8.2`.
- `SimG4Core/Application/python/g4SimHits_cfi.py` line 28 `DeadRegions = cms.vstring('QuadRegion','InterimRegion')`;
  line 351 `CMStoZDCtransport = cms.bool(False)`; lines 694-698 `run3_common`: `LHCTransport = True`,
  `ZdcSensitiveDetector` in `OnlySDs`, `ZDCHITS` in `CaloHits`; lines 701-707: `## Disable PPS from Run 3 PbPb runs and
  enable ZDC`, `(pp_on_PbPb_run3 | run3_upc).toModify(g4SimHits, LHCTransport = False)`, the line
  `SteppingAction = dict(CMStoZDCtransport = True)` commented out.
- `SimG4Core/Application/src/SteppingAction.cc` line 24 reads the flag; lines 143-145 "kill in dead regions except
  CMStoZDC volume": `if (isInsideDeadRegion(theRegion) && !isForZDC(lv, pdg)) tstat = sDeadRegion`;
  `SimG4Core/Application/interface/SteppingAction.h` lines 95-96: `isForZDC` = `m_CMStoZDCtransport && lv == m_CMStoZDC
  && (pdg == 22 || pdg == 2112)`.
- `Geometry/CMSCommonData/data/extend/v3/cmsextent.xml` lines 20, 44, 49, 75-78: `CMStoZDC`, $r$ 0 to 1 m, $|z|$ 27.5 to
  139 m, `CMSCutsRegion = InterimRegion`. The 2024 geometry includes it (`cmsExtendedGeometry2024.xml` line 10) with
  `zdc/2021/v3/zdc.xml` (264), `cmszdc.xml` (266, `zposition = 140.0*m`), `zdcsens/2021/v1/zdcsens.xml` (372).
  `QuadRegion` is `Geometry/ForwardSimData/data/ForwardShieldProdCuts.xml` lines 4-11 (`QuadInner`, `QuadCoil`,
  `QuadOuter`, `FixedShield10-12`); whether the beam vacuum in front of 27.5 m belongs to it was not checked, hence "at the
  latest at 27.5 m" in the box.
- The era block of step 2: `CMStoZDCtransport False` in `Run3_2025`, `Run3_pp_on_PbPb_2025` and `Run3_2025_UPC`, with
  the ZDC sensitive detector and its hits booked in all three.
- Our event: the block `C`, `kept >5.5, very-forward rule all n=147 E=179666.7`.

### Step 2, red: the Phase-2 stepping has no way to the ZDC (release CMSSW_15_0_5)

- `SimG4Core/Application/src/Phase2SteppingAction.cc`: the constructor (lines 15-40) reads `CMS2ZDCName` (line 40) but
  never `CMStoZDCtransport`; lines 147-149 `if (isInsideDeadRegion(theRegion)) tstat = sDeadRegion;`, no exception.
- `SimG4Core/Application/src/RunManagerMT.cc` lines 348-356 (`runForPhase2`): Phase-2 if the region `HGCalRegion`,
  `FastTimerRegionETL` or `FastTimerRegionBTL` exists; `RunManagerMTWorker.cc` lines 454-455: then
  `Phase2SteppingAction`.
- `Geometry/CMSCommonData/python/cmsExtendedGeometryRun4D110XML_cfi.py`: line 10 `extend/v2/cmsextent.xml` (the same `CMStoZDC` and `InterimRegion` as v3; v2 and v3 differ only in the
  `ZDCtoFP420` volumes), line 90 `zdc/2030/v1/zdc.xml`, line 92 `cmszdc.xml`, line 115 `zdcsens.xml`, line 121
  `zdcProdCuts`. D110 is the default Phase-2 geometry (`Configuration/Geometry/python/defaultPhase2ConditionsEra_cff.py` line 5,
  `DEFAULT_VERSION = "Run4D110"`, era `Phase2C17I13M9`).
- The era block of step 2: `Phase2C17I13M9` has the `Generator` and `SteppingAction` of `Run3_2025` (same hash),
  `CMStoZDCtransport False`, the ZDC booked.

### Step 3, yellow: the decay cylinder reaches into the first pixel layer (release CMSSW_15_0_5)

- `Generator.cc` lines 186-187: "have the end_vertex with a radius greater than the radius of beampipe cylinder"; line
  193 `r_dd > theDecRCut2`; line 369 `2 == status && x2 * x2 + y2 * y2 >= theDecRCut2 && (... std::abs(z2) < Z_hector)`.
- `g4SimHits_cfi.py` line 282 `RDecLenCut = cms.double(2.9), ## (cm) the cut on vertex radius`.
- `Geometry/CMSCommonData/data/beampipe/2021/v1/beampipe.xml` line 30 `BeampipeRout1 = 2.2500*cm` (included by
  `cmsExtendedGeometry2024.xml`).
- The pixel barrel of the 2024 geometry: `Geometry/TrackerCommonData/data/PhaseI/v2/pixbarlayer0.xml` (12 ladders); our
  hits: `P` (`PXB layer 1: 362 hits from 350 tracks in 87 modules, entry radius 2.72-3.36 cm, 200 below 2.9 cm`).
- The probability: the block of step 3 (`0.877 cm`, `0.0083`), with $c\tau_0 = 0.4911\mm$ and $m = 5.279\GeV$ of
  Pythia8 and pT = 94.28 GeV of `A`; it assumes the $B$ made at the beam line (our $B^-$ is made at $r=0.03\cm$).

### Step 3, red: the decay cylinder does not follow the Phase-2 tracker (release CMSSW_15_0_5)

- The era block of step 2: `RDecLenCut 2.9` in `Phase2C17I13M9`; no modifier touches `Generator` (same hash).
- `Geometry/CMSCommonData/python/cmsExtendedGeometryRun4D110XML_cfi.py` line 21 `beampipe/2030/v3/beampipe.xml`
  (`diff -q` with `beampipe/2021/v1/beampipe.xml`: identical), line 34
  `Geometry/TrackerCommonData/data/PhaseII/Tracker_DD4hep_compatible_IT711_2023_05/pixel.xml`.
- That `pixel.xml`: line 6596 `<Tubs name="ITLayer1" rMin="26.905*mm" rMax="39.2279*mm" .../>`; line 12381 `Radius =
  27.5*mm` (`DDTrackerAngular`, child `ITLayer1RodFlipped`), line 12392 `Radius = 32.5*mm` (child
  `ITLayer1RodUnflipped`).

### Moved, condensed or dropped from the V1 chapter

- Moved: the V1 sections "The numbers of the event" (three subsections) became steps 1-3; "Open problems for Phase-2"
  went into the boxes of steps 2 and 3. The plainwords "The hand-over" of B1 (two paragraphs) was split: the record
  half is the box "Two shapes of one record" of step 2, the cut half is the text of step 2. "What the pileup brings into
  Geant4" (B4) became running text, since V2 allows no box in B4.
- Condensed: the at-a-glance table `tab:09_glance` of B1 became the TikZ chain; the cfg walk-through and the `g4SimHits`
  defaults of the V1 companion were reduced to what the steps use; the 2024/2025 section keeps its result.
- Dropped from the open problems (not Phase-2 problems of the hand-over, or not verifiable as a problem): "the eta cut is
  not era-dependent" with the customise functions that change it (`SimWithCastor_cff.py`, `NeutronBGforMuons_cff.py`),
  kept only as the sentence on the 16 particles at $5.2<\abseta<5.5$; the remark that `MinPCut` remains the only lower
  limit with `HGCSD.EminHit = 0` (a hit threshold, not a hand-over cut); the Phase-2 Level-1 regions of
  `l1ctLayer1_cff.py` up to $\abseta=5.5$ (a Level-1 item, chapter 12). The 18 protons dropped in Phase-2 are a sentence
  in step 2 that points to the red box "no forward-proton transport" of chapter 01.
- New in V2: the very-forward / border split computed with the line test of `Generator.cc` (V1 had the same 147 / 7);
  the evidence that the ZDC flag is off in the PbPb and UPC eras; the Phase-2 stepping; the `SimVertex` merging at 1 um;
  the first pixel layer inside the cylinder (figure 9.3).
- Clarified: V1 called the 29 `SimVertex`s "the primary vertex and 28 generator decay vertices"; of the 302 decays only
  those more than 1 um from an earlier vertex make one (12 vertices if the comment's 10 um were true).
- Corrected: the run time of the library job, "about three and a half minutes" in the V1 text, is 2 min 56 s in the log
  ("about three minutes").
