# [E0] Chapter 18, Lepton: technical companion

The technical companion of `doc/chapter/chapter_18_Lepton.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file the chapter reads, and every number the chapter quotes with its source. All
commands are run from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd
JitJetSW/Journey/test`, `$J` is `$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under
`$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch), written `R=$CMSSW_RELEASE_BASE/src` below.

What is new here and explained here: the offline muons (segments, standalone, global and tracker muons, the
identification flags, the muon time), the ECAL superclusters (mustache, dynamic phi window, regression), the electron
seeds (ECAL-driven and tracker-driven), the GSF tracks, the conversions (`allConversions`), the low-pt electrons, and
the truth of the muons (`muonSimClassifier`). Explained elsewhere and only pointed to: the reconstruction job and its
`cmsDriver.py` command: `chapter_15_CaloHit.md`; the tracks and their iterations: `chapter_16_Track.md`; the vertices:
`chapter_17_Vertex.md`; the muon digis: `chapter_11_DIGI.md`; the ECAL selective readout: `chapter_13_FED.md`; the
particle-flow ECAL clusters: `chapter_19_PFCluster.md`.

History of the outputs: the files of `test/18_Lepton/out/` were made on 11 December 2026 and are unchanged by the V2
rewrite (13 December 2026); the V1 version of this chapter (a ledger section and an "Open problems for Phase-2"
section) is in the git history, and what moved where is listed at the end. The 2025 against Phase-2 comparison of the
red boxes was redone without `cmsDriver.py`: both module lists were dumped with python (see "The Phase-2 comparison"
under Step 1).

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>(the RECO job of chapter 15)"] --> dump
  cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> part["params_18_Lepton.txt"]
  dump["common/recoDump_cfg.py doTracks=1 doMuons=1<br/>plugins/RecoDump.cc"] --> droot["dump_18_Lepton.root<br/>trees trk, tp, mu"]
  cells["15_CaloHit/out/dump_15_CaloHit.root<br/>(tree cells: HCAL PF thresholds)"] --> lep
  reco --> lep["18_Lepton/leptons_18_Lepton.py<br/>(FWLite, common/recoCommon.py)"]
  droot --> lep
  lep --> num["leptons_18_Lepton.txt<br/>ledger_18_Lepton.txt"]
  reco --> pages["18_Lepton/leptonPages_18_Lepton.py<br/>(common/recoDisplay.py)"]
  droot --> pages
  cells --> pages
  pages --> pdf["lepton_18_Lepton.pdf<br/>lepton_18_Lepton_{muon,brem,ecal}_run1_event1.png"]
  reco --> next["chapters 19-21 (particle flow)"]
```

No job of its own: the offline reconstruction is one `cmsRun` job, run in chapter 15; this chapter dumps the tracks and
the muon chambers of its output, prints the parameters of the modules it explains, and reads the products with FWLite.

### How to run

    ./18_Lepton/run_18_Lepton.sh

`run_18_Lepton.sh` takes `PU`, `BUNCHES`, `YEAR=2025`, `EVENT=1:1:1`, `CONDITIONS` and `ERA` from
`common/jitjet_common.sh`; the common switches `RUN=0` (only print the inputs) and `ANALYZE=0` (skip the analysis).
Its inputs come through `jitjet_prev`: `15_CaloHit/out/step7_RECO_15_CaloHit.root` and
`15_CaloHit/out/dump_15_CaloHit.root`. It runs, in `18_Lepton/out/`:

    cmsRun common/recoDump_cfg.py inputFiles=file:15_CaloHit/out/step7_RECO_15_CaloHit.root outputFile=dump_18_Lepton.root \
      globalTag=$CONDITIONS era=$ERA eventsToProcess=1:1:1 doTracks=1 doMuons=1
    python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py dt4DSegments cscSegments standAloneMuons \
      globalMuons muons1stStep muons particleFlowSuperClusterECAL ecalDrivenElectronSeeds trackerDrivenElectronSeeds \
      electronMergedSeeds electronCkfTrackCandidates electronGsfTracks allConversions muonSimClassifier > params_18_Lepton.txt
    python3 18_Lepton/leptons_18_Lepton.py <RECO file> dump_18_Lepton.root <cell dump> ledger_18_Lepton.txt > leptons_18_Lepton.txt
    python3 18_Lepton/leptonPages_18_Lepton.py <RECO file> dump_18_Lepton.root <cell dump> lepton_18_Lepton.pdf "<label>"

### The scripts

- `common/recoDump_cfg.py` (`plugins/RecoDump.cc`): `doTracks` gives the trees `trk` (each track of `generalTracks`
  with its TrackingParticle, `quickTrackAssociatorByHits`) and `tp` (the charged TrackingParticles of crossing 0);
  `doMuons` the tree `mu`: one entry per DT segment (`kind` 1), CSC segment (2), GEM hit (3), RPC hit (4), with
  `detid`, `station`, `dim` (the hits of a segment) and the global position.
- `common/recoParams.py`: the effective parameters (after the era modifiers) of the modules named, from the python
  configuration of the RECO job.
- `18_Lepton/leptons_18_Lepton.py` (FWLite, `common/recoCommon.py`): section 0 the truth (the electron of the B and its
  Geant4 history, `brem_chain`: the electron restarts as a new SimTrack at each saved bremsstrahlung, `processType` 3;
  a photon converts if it has daughters of `processType` 14; the muons of all crossings, `mix:MergedTrackTruth`, "reach
  the chambers" = `numberOfHits() > numberOfTrackerHits()`); section 1 the chambers; section 2 the muons (the truth of
  the tracker half from the tree `trk`, of the chamber half from `muonSimClassifier`; the identification bits read with
  `(muon.selectors() >> bit) & 1`, see the Step 2 yellow box); section 3 the superclusters (H/E recomputed as
  `ElectronHcalHelper` does: the `hbhereco` rec-hits above the `pfnoise` of their cell within Delta R < 0.15; the signal
  energy of the crystals from `g4SimHits:EcalHitsEB/EE`, weighted by `hitsAndFractions()`) and the seeds; section 4 the
  GSF tracks (truth: the charged TrackingParticle of crossing 0 of the same charge within Delta R < 0.05), the
  conversions and the electrons; the ECAL crystals of the electron of the B (read out: a rec-hit; the selective-readout
  flags from `simEcalDigis:ebSrFlags`).
- `18_Lepton/leptonPages_18_Lepton.py` (`common/recoDisplay.py`): the pages `muon`, `brem`, `ecal` of
  `lepton_18_Lepton.pdf` and their PNGs (`pdftoppm`). Tracks and the pieces of the electron are drawn as helices in a
  uniform 3.8 T field; the photons as straight lines to their conversion or to the ECAL front (r = 129 cm, |z| = 315.4 cm).

The short scripts behind the numbers that are not in these outputs are given in the steps below ("Our analysis
code"); each is a copy-pastable `python3 - <args> <<'EOF' ... EOF` block, run from `test/`, with its output.

## Step 1: segments and standalone muons

```mermaid
flowchart LR
  dig["muonDTDigis, muonCSCDigis,<br/>muonGEMDigis, muonRPCDigis<br/>(RAW2DIGI)"] --> dt1["dt1DRecHits<br/>DTRecHitProducer<br/>RecoLocalMuon/DTRecHit"]
  dt1 --> dt4["dt4DSegments<br/>DTRecSegment4DProducer<br/>RecoLocalMuon/DTSegment"]
  dig --> csc2["csc2DRecHits<br/>CSCRecHitDProducer<br/>RecoLocalMuon/CSCRecHitD"]
  csc2 --> cscs["cscSegments<br/>CSCSegmentProducer<br/>RecoLocalMuon/CSCSegment"]
  dig --> gemr["gemRecHits<br/>GEMRecHitProducer<br/>RecoLocalMuon/GEMRecHit"]
  gemr --> gems["gemSegments<br/>GEMSegmentProducer<br/>RecoLocalMuon/GEMSegment"]
  dig --> rpcr["rpcRecHits<br/>RPCRecHitProducer<br/>RecoLocalMuon/RPCRecHit"]
  dt4 --> seed["ancientMuonSeed<br/>MuonSeedGenerator<br/>RecoMuon/MuonSeedGenerator"]
  cscs --> seed
  seed --> sa["standAloneMuons<br/>StandAloneMuonProducer<br/>RecoMuon/StandAloneMuonProducer"]
  dt4 --> sa
  cscs --> sa
  gemr --> sa
  rpcr --> sa
  sa --> step2["Step 2"]
```

### The commands

    grep -n "NumberOfSigma\|MaxChi2 \|Enable\|InputObjects" 18_Lepton/out/params_18_Lepton.txt | head -20   # standAloneMuons
    sed -n 35,36p $R/RecoLocalMuon/GEMSegment/plugins/GEMSegmentBuilder.cc       # enableGE0 true, enableGE12 false
    sed -n 139,142p $R/RecoLocalMuon/GEMSegment/plugins/GEMSegmentBuilder.cc     # station 0: GE0 algorithm; else only if enableGE12
    sed -n 16,18p $R/RecoLocalMuon/RPCRecHit/python/rpcRecHits_cfi.py           # phase2_muon: rpcDigiLabel = simMuonRPCDigis
    sed -n 11p $R/Geometry/GEMGeometryBuilder/python/gemGeometry_cff.py          # phase2_GEM: applyAlignment = False
    conddb list 150X_mcRun4_realistic_v1 | grep -E "DTAlignment|CSCAlignment|GEMAlignment|DTTtrig|DTMtime"
    conddb list 150X_mcRun3_2025_realistic_v1 | grep -E "DTAlignment|CSCAlignment|GEMAlignment|DTTtrig|DTMtime"
    conddb list DTAlignment_2011MC_v1; conddb list CSCAlignment_2011MC_v1; conddb list DTAlignmentErrorsExt_2016_Asymptotic_mc
    conddb list DTAlignment_mc2024_v1; conddb list DTTtrig_V02_mc; conddb list DTVdrift_V02_mc

The parameters (`params_18_Lepton.txt`): `standAloneMuons`: `InputObjects = ancientMuonSeed`, `EnableDTMeasurement`,
`EnableCSCMeasurement`, `EnableRPCMeasurement`, `EnableGEMMeasurement = True`, `EnableME0Measurement = False`,
`NumberOfSigma = 3`, `MaxChi2 = 1000` in `FilterParameters` (outward) and `100` in `BWFilterParameters` (back); `dt4DSegments`: `DTMeantimerPatternReco4D` with `DTLinearDriftFromDBAlgo`
(`minTime = -3`, `maxTime = 420`); `cscSegments`: the algorithms `CSCSegAlgoSK`, `TC`, `DF`, `ST`, `RU` (one per chamber
type is chosen). `gemSegments`: `enableGE0 = True`, `enableGE12 = False` (the module dump of the 2025 job, below).

#### The Phase-2 comparison

The red boxes compare the 2025 RECO configuration of chapter 15 with a Phase-2 process built in python with the era of
the default Phase-2 workflow `Run4D110` (`Phase2C17I13M9`, geometry `ExtendedRun4D110`, global tag
`150X_mcRun4_realistic_v1`: `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`, lines
3171-3177; `autoCond.py`) and the loads of a `RAW2DIGI,RECO,RECOSIM` job. Each process is dumped in its own python run
(two eras cannot live in one process), then compared module by module:

    cat > /tmp/dumpmods.py <<'EOF'
    """Dump the modules (dumpPython after the era modifiers) of the 2025 RECO cfg (r3 <cfg>) or of a Phase-2 process (p2)."""
    import sys, json, importlib.util
    import FWCore.ParameterSet.Config as cms
    if sys.argv[1] == 'r3':
        spec = importlib.util.spec_from_file_location('r3', sys.argv[2]); m = importlib.util.module_from_spec(spec)
        sys.argv = [sys.argv[2]]; spec.loader.exec_module(m); p = m.process
    else:
        from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
        p = cms.Process('RECO', Phase2C17I13M9)
        for l in ('Configuration.StandardSequences.Services_cff', 'Configuration.Geometry.GeometryExtendedRun4D110Reco_cff',
                  'Configuration.StandardSequences.MagneticField_cff', 'Configuration.StandardSequences.RawToDigi_cff',
                  'Configuration.StandardSequences.Reconstruction_cff', 'Configuration.StandardSequences.RecoSim_cff',
                  'Configuration.StandardSequences.FrontierConditions_GlobalTag_cff'):
            p.load(l)
    out = {}
    for n in list(p.producers_()) + list(p.filters_()) + list(p.es_producers_()) + list(p.es_sources_()) + list(p.psets_()):
        o = getattr(p, n)
        try: out[n] = (o.type_() if hasattr(o, 'type_') else type(o).__name__, o.dumpPython())
        except Exception as e: out[n] = ('?', str(e))
    json.dump(out, sys.stdout)
    EOF
    python3 /tmp/dumpmods.py r3 15_CaloHit/step7_RECO_15_CaloHit_cfg.py > /tmp/r3mods.json
    python3 /tmp/dumpmods.py p2 > /tmp/p2mods.json
    python3 - /tmp/r3mods.json /tmp/p2mods.json dt4DSegments cscSegments gemSegments rpcRecHits gemRecHits ancientMuonSeed \
      standAloneMuons globalMuons muons1stStep muons particleFlowSuperClusterECAL particleFlowSuperClusterHGCal \
      ecalDrivenElectronSeeds trackerDrivenElectronSeeds electronMergedSeeds electronCkfTrackCandidates electronGsfTracks \
      gsfTrackTimeValueMapProducer allConversions lowPtGsfElectronSeeds <<'EOF'
    import json, sys, difflib
    a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
    for n in sys.argv[3:]:
        da = a.get(n); db = b.get(n)
        st = 'IDENTICAL' if da == db else ('MISSING r3' if da is None else ('MISSING p2' if db is None else 'DIFFER'))
        print('%-45s %s %s' % (n, st, (da or db or ['?'])[0]))
        if st == 'DIFFER':
            for line in difflib.unified_diff(da[1].splitlines(), db[1].splitlines(), 'run3', 'phase2', n=0, lineterm=''):
                if not line.startswith(('@@', '---', '+++')): print('      ' + line)
    EOF

prints (the long diffs shortened):

```
dt4DSegments                                  IDENTICAL DTRecSegment4DProducer
cscSegments                                   IDENTICAL CSCSegmentProducer
gemSegments                                   IDENTICAL GEMSegmentProducer
rpcRecHits                                    DIFFER RPCRecHitProducer
      -    rpcDigiLabel = cms.InputTag("muonRPCDigis")
      +    rpcDigiLabel = cms.InputTag("simMuonRPCDigis")
gemRecHits                                    DIFFER GEMRecHitProducer
      -    applyMasking = cms.bool(True),     +    applyMasking = cms.bool(False),
      -    ge21Off = cms.bool(True),          +    ge21Off = cms.bool(False),
ancientMuonSeed                               IDENTICAL MuonSeedGenerator
standAloneMuons                               IDENTICAL StandAloneMuonProducer
globalMuons                                   IDENTICAL GlobalMuonProducer
muons1stStep                                  IDENTICAL MuonIdProducer
muons                                         IDENTICAL MuonProducer
particleFlowSuperClusterECAL                  IDENTICAL PFECALSuperClusterProducer
particleFlowSuperClusterHGCal                 DIFFER PFECALSuperClusterProducer
      +    PFClusters = cms.InputTag("particleFlowClusterHGCal"),  dropUnseedable True, isPhaseII True,
      +    regressionKeyEE = 'superclus_hgcal_mean_offline', thresh_PFClusterEndcap = cms.double(0.15)
ecalDrivenElectronSeeds                       DIFFER ElectronSeedProducer
      +    allowHGCal = cms.bool(True),  endcapSuperClusters = cms.InputTag("particleFlowSuperClusterHGCal"),
      +    initialSeedsVector = cms.VInputTag("initialStepSeeds", "highPtTripletStepSeeds", "tripletElectronSeeds"),
trackerDrivenElectronSeeds                    IDENTICAL GoodSeedProducer
electronMergedSeeds                           IDENTICAL ElectronSeedMerger
electronCkfTrackCandidates                    IDENTICAL CkfTrackCandidateMaker
electronGsfTracks                             IDENTICAL GsfTrackProducer
gsfTrackTimeValueMapProducer                  IDENTICAL TrackTimeValueMapProducer
allConversions                                DIFFER ConversionProducer
      -    bypassPreselGsf = cms.bool(True),
      +    bypassPreselGsf = cms.bool(False),
lowPtGsfElectronSeeds                         IDENTICAL LowPtGsfElectronSeedProducer
```

The geometry modules: 2025 `DTGeometryESModule`, `CSCGeometryESModule`, `GEMGeometryESModule` all `applyAlignment =
True`; Phase-2 `DTGeometryESModule`, `CSCGeometryESModule` `True`, `gemGeometry` `False` (read from the same JSON
files: `[l for l in json.load(open(f))['gemGeometry'][1].splitlines() if 'applyAlignment' in l]`).

### Our analysis code

None new for this step: section 1 of `leptons_18_Lepton.py` (the segments and hits from the tree `mu`, the standalone
muons) and the page `muon` of `leptonPages_18_Lepton.py`.

## Step 2: global and tracker muons

```mermaid
flowchart LR
  sa["standAloneMuons<br/>(Step 1)"] --> glb["globalMuons<br/>GlobalMuonProducer<br/>RecoMuon/GlobalMuonProducer"]
  gt["generalTracks<br/>(chapter 16)"] --> glb
  gt --> m1["muons1stStep<br/>MuonIdProducer<br/>RecoMuon/MuonIdentification"]
  glb --> m1
  sa --> m1
  seg["dt4DSegments, cscSegments,<br/>gemRecHits, rpcRecHits"] --> m1
  m1 --> pf["particleFlow<br/>(chapter 21)"]
  m1 --> mu["muons<br/>MuonProducer<br/>RecoMuon/MuonIdentification"]
  pf --> mu
  vtx["offlinePrimaryVertices<br/>(chapter 17)"] --> mu
  mu --> cls["muonSimClassifier<br/>MuonSimClassifier<br/>SimMuon/MCTruth"]
  tp["mix:MergedTrackTruth"] --> cls
```

### The commands

    sed -n 5,22p $R/RecoMuon/GlobalTrackingTools/python/GlobalMuonTrackMatcher_cff.py   # MinP 2.5, MinPt 1, Chi2Cut 50/50/200, DeltaRCut 0.1/0.2/1.0
    grep -n "minPt\|minP \|minNumberOfMatches\|maxAbsDx\|maxAbsPullX\|maxAbsDy\|maxAbsPullY\|useGEM\|useME0" \
      $R/RecoMuon/MuonIdentification/python/muons1stStep_cfi.py                      # lines 30, 34, 52, 54, 55, 59, 62, 98, 100, 102
    sed -n 800,808p $R/RecoMuon/MuonIdentification/plugins/MuonIdProducer.cc           # isGoodTrackerMuon
    sed -n 998,1018p $R/RecoMuon/MuonIdentification/plugins/MuonIdProducer.cc          # the x/y match; GEM matches kept apart
    sed -n 841,843p $R/RecoMuon/MuonIdentification/plugins/MuonIdProducer.cc           # "// need to update min cuts on pt"
    sed -n 195,199p $R/RecoMuon/MuonIdentification/plugins/MuonProducer.cc             # vertex = primaryVertices->front()
    sed -n 876,910p $R/DataFormats/MuonReco/src/MuonSelectors.cc                         # tight, loose, medium
    sed -n 1013,1039p $R/DataFormats/MuonReco/src/MuonSelectors.cc                       # outOfTimeMuon; SWGuideMuonIdRun2; 0.5*puIso
    sed -n 1088,1089p $R/DataFormats/MuonReco/src/MuonSelectors.cc                       # InTimeMuon
    sed -n 202,242p $R/DataFormats/MuonReco/interface/Muon.h                             # enum Selector; passed(uint64_t), passed(Selector)
    sed -n 82,90p $R/DataFormats/MuonReco/src/Muon.cc; sed -n 170p $R/DataFormats/MuonReco/src/Muon.cc
    sed -n 53,66p $R/RecoLocalMuon/Configuration/python/RecoLocalMuon_cff.py             # ME0 in for phase2_muon, out for phase2_GE0
    sed -n 83p $R/Geometry/CMSCommonData/python/cmsExtendedGeometryRun4D110XML_cfi.py   # ge0/TDR_Dev/v4/ge0.xml

### Our analysis code

The selector bits, what `passed()` gives in PyROOT, and the time (Step 2 yellow boxes):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys
    sys.path.insert(0, 'common')
    import ROOT
    import recoCommon as rc
    ev = rc.Event(sys.argv[1])                    # keep the Event alive while its products are used
    M = ROOT.reco.Muon
    names = ['CutBasedIdLoose', 'CutBasedIdMedium', 'CutBasedIdTight', 'InTimeMuon']
    for i, m in enumerate(ev.get('vector<reco::Muon>', 'muons')):
        bit = ' '.join('%s %d' % (n[10:] or n, (m.selectors() >> int(getattr(M, n))) & 1) for n in names)
        pas = ' '.join('%d' % m.passed(getattr(M, n)) for n in names)   # PyROOT: the enum value is taken as a mask
        t, r = m.time(), m.rpcTime()
        print('muon %d: selectors 0x%06x | bit: %s | passed(enum): %s | time %+.1f ns (nDof %d), rpcTime nDof %d'
              % (i, m.selectors(), bit.replace('InTimeMuon', 'InTime'), pas, t.timeAtIpInOut, t.nDof, r.nDof))
    print('enum values: ' + ', '.join('%s = %d' % (n, int(getattr(M, n))) for n in names))
    EOF

prints

```
muon 0: selectors 0x801801 | bit: Loose 1 Medium 0 Tight 0 InTime 1 | passed(enum): 1 1 0 0 | time -25.8 ns (nDof 12), rpcTime nDof 0
muon 1: selectors 0xc02000 | bit: Loose 0 Medium 0 Tight 0 InTime 1 | passed(enum): 1 0 0 0 | time -25.8 ns (nDof 12), rpcTime nDof 0
muon 2: selectors 0x403803 | bit: Loose 1 Medium 1 Tight 0 InTime 0 | passed(enum): 1 1 1 0 | time +21.6 ns (nDof 12), rpcTime nDof 0
muon 3: selectors 0x001807 | bit: Loose 1 Medium 1 Tight 0 InTime 0 | passed(enum): 1 1 1 0 | time +20.9 ns (nDof 12), rpcTime nDof 0
muon 4: selectors 0xc02001 | bit: Loose 1 Medium 0 Tight 0 InTime 1 | passed(enum): 1 1 0 0 | time -26.7 ns (nDof 12), rpcTime nDof 0
muon 5: selectors 0x000000 | bit: Loose 0 Medium 0 Tight 0 InTime 0 | passed(enum): 1 0 0 0 | time +29.0 ns (nDof 10), rpcTime nDof 0
enum values: CutBasedIdLoose = 0, CutBasedIdMedium = 1, CutBasedIdTight = 3, InTimeMuon = 23
```

The segment matches of the tracker muons (Step 2 plain-words box):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys, math
    sys.path.insert(0, 'common')
    import recoCommon as rc
    ev = rc.Event(sys.argv[1])                    # keep the Event alive while its products are used
    det = {1: 'DT', 2: 'CSC', 3: 'RPC', 4: 'GEM', 5: 'ME0'}
    for i, m in enumerate(ev.get('vector<reco::Muon>', 'muons')):
        print('muon %d: p %.2f GeV, pt %.2f GeV' % (i, m.p(), m.pt()))
        for c in m.matches():
            for s in c.segmentMatches:
                dx, dy = abs(c.x - s.x), abs(c.y - s.y)
                pull = dx / math.hypot(c.xErr, s.xErr)
                print('   %s station %d: |dx| %.2f cm, track error %.2f cm, segment error %.2f cm, pull %.2f; |dy| %.2f cm (track error %.2f)'
                      % (det[c.detector()], c.station(), dx, c.xErr, s.xErr, pull, dy, c.yErr))
            if c.gemHitMatches.size():
                print('   %s station %d: %d GEM hit match(es)' % (det[c.detector()], c.station(), c.gemHitMatches.size()))
    EOF

prints

```
muon 0: p 4.20 GeV, pt 1.02 GeV
   CSC station 1: |dx| 8.86 cm, track error 10.66 cm, segment error 0.02 cm, pull 0.83; |dy| 44.19 cm (track error 10.62)
   GEM station 1: 1 GEM hit match(es)
   GEM station 1: 1 GEM hit match(es)
muon 1: p 4.03 GeV, pt 1.04 GeV
   CSC station 1: |dx| 2.06 cm, track error 13.65 cm, segment error 0.01 cm, pull 0.15; |dy| 17.59 cm (track error 13.37)
   GEM station 1: 1 GEM hit match(es)
   GEM station 1: 1 GEM hit match(es)
muon 2: p 4.90 GeV, pt 1.46 GeV
   CSC station 1: |dx| 9.05 cm, track error 9.22 cm, segment error 0.02 cm, pull 0.98; |dy| 7.80 cm (track error 9.27)
   GEM station 1: 1 GEM hit match(es)
   GEM station 1: 1 GEM hit match(es)
muon 3: p 3.33 GeV, pt 0.84 GeV
   CSC station 1: |dx| 19.98 cm, track error 16.13 cm, segment error 0.02 cm, pull 1.24; |dy| 56.96 cm (track error 16.43)
muon 4: p 5.27 GeV, pt 1.35 GeV
   CSC station 2: |dx| 25.80 cm, track error 21.21 cm, segment error 0.02 cm, pull 1.22; |dy| 29.53 cm (track error 21.26)
muon 5: p 2.87 GeV, pt 0.74 GeV
   CSC station 1: |dx| 4.18 cm, track error 19.04 cm, segment error 0.02 cm, pull 0.22; |dy| 66.86 cm (track error 19.61)
```

`MuonIdProducer.cc`, lines 998-1004, compares `|dx|` with `maxAbsDx` (3 cm) or `dx^2` with `maxAbsPullX^2 (xErr_seg^2 +
xErr_trk^2)`; the pull above is that ratio.

## Step 3: ECAL superclusters and electron seeds

```mermaid
flowchart LR
  pfc["particleFlowClusterECAL<br/>CorrectedECALPFClusterProducer<br/>(chapter 19)"] --> sc["particleFlowSuperClusterECAL<br/>PFECALSuperClusterProducer<br/>RecoEcal/EgammaClusterProducers"]
  gt0["GlobalTag: EcalMustacheSCParameters,<br/>EcalSCDynamicDPhiParameters,<br/>pfscecal_EB/EECorrection_offline_v2"] --> sc
  sc --> ecs["ecalDrivenElectronSeeds<br/>ElectronSeedProducer<br/>RecoEgamma/EgammaElectronProducers"]
  hb["hbhereco + HcalPFCutsRcd"] --> ecs
  ts["12 tracking seed collections<br/>(chapter 16)"] --> ecs
  gt["generalTracks"] --> tds["trackerDrivenElectronSeeds<br/>GoodSeedProducer<br/>RecoParticleFlow/PFTracking"]
  pfc --> tds
  ecs --> mrg["electronMergedSeeds<br/>ElectronSeedMerger<br/>RecoParticleFlow/PFTracking"]
  tds --> mrg
  mrg --> step4["Step 4"]
```

### The commands

    grep -n "thresh_PFClusterSeedBarrel\|seedThresholdIsET\|thresh_SCEt\|useDynamicDPhiWindow\|regressionKeyEB\|regressionM\|applyCrackCorrections\|isPhaseII" \
      18_Lepton/out/params_18_Lepton.txt                                              # particleFlowSuperClusterECAL
    grep -n "hOverEConeSize\|maxHOverEBarrel\|usePFThresholdsFromDB\|dynamicPhiRoad\|LowPtThreshold\|HighPtThreshold\|SizeWindowENeg\|DeltaPhi1\|DeltaPhi2B\|ePhiM" \
      18_Lepton/out/params_18_Lepton.txt                                              # ecalDrivenElectronSeeds
    sed -n 8,86p $R/RecoEcal/EgammaCoreTools/src/Mustache.cc                          # inMustache; inDynamicDPhiWindow
    sed -n 78,81p $R/RecoEcal/EgammaClusterAlgos/src/SCEnergyCorrectorSemiParm.cc     # regressionMin/Max 0.2, 2.0
    sed -n 185,217p $R/RecoEgamma/EgammaElectronProducers/plugins/ElectronSeedProducer.cc   # H/E of the seeds
    sed -n 143,145p $R/RecoEgamma/EgammaElectronAlgos/src/ElectronSeedGenerator.cc   # dPhi1Coef2, dPhi1Coef1
    sed -n 207,221p $R/RecoEgamma/EgammaElectronAlgos/src/ElectronSeedGenerator.cc   # the dynamic phi road
    sed -n 421p $R/RecoParticleFlow/PFTracking/plugins/GoodSeedProducer.cc           # nhitpi = found()
    sed -n 510,593p $R/RecoParticleFlow/PFTracking/plugins/GoodSeedProducer.cc       # ECAL match, KF filter, BDT, decision
    sed -n 689,711p $R/RecoParticleFlow/PFTracking/plugins/GoodSeedProducer.cc       # getBin: |eta| 0.8, 1.479; pt 6, 12
    conddb list 150X_mcRun3_2025_realistic_v1 | grep -E "Mustache|DynamicDPhi|pfscecal_E[BE]Correction_offline_v2|HcalPFCuts|EcalPFRecHitThresholds"
    conddb list EcalMustacheSCParameters_average_mc; conddb list EcalSCDynamicDPhiParameters_local_mc
    conddb list pfscecal_EBCorrection_offline_v2_Run3_120X_V3
    conddb dump <payload hash of EcalSCDynamicDPhiParameters_local_mc>              # the four bins of the phi window
    conddb dump <payload hash of EcalMustacheSCParameters_average_mc>               # one set of parabolas

The tracker-driven BDT (Step 3 yellow box):

    D=/cvmfs/cms.cern.ch/share/cms/data-RecoParticleFlow-PFTracking/V13-01-00/RecoParticleFlow/PFTracking/data
    readlink -f $CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/RecoParticleFlow/PFTracking/data   # -> $D
    head -12 $D/MVA_BDTTrackDrivenSeed_cat1.xml       # TMVA 4.1.4, ROOT 5.34/10, Date "Wed Apr 16 00:57:43 2014"
    grep -h 'name="Date"' $D/MVA_BDTTrackDrivenSeed_cat?.xml    # all nine: 16 April 2014, 00:37 to 01:11
    grep -c 'Variable VarIndex' $D/MVA_BDTTrackDrivenSeed_cat1.xml   # 10; VarIndex 0 is NHits
    cat $R/RecoParticleFlow/PFTracking/data/Threshold.dat          # 9 rows (bins) x 9 columns
    sed -n 32p $R/Configuration/Eras/python/Era_Run2_2017_cff.py   # phase1Pixel
    cat $R/RecoParticleFlow/PFTracking/python/trackerDrivenElectronSeeds_cfi.py   # modifiers: pp_on_XeXe_2017, pp_on_AA, fastSim, egamma_lowPt_exclusive

The Phase-2 boxes:

    sed -n 24p $R/Configuration/Eras/python/Era_Phase2_cff.py                           # hcalHardcodeConditions in the Phase-2 era
    sed -n 197p $R/CalibCalorimetry/HcalPlugins/python/Hcal_Conditions_forGlobalTag_cff.py   # es_prefer_hcalHardcode
    sed -n 218p $R/CalibCalorimetry/HcalPlugins/python/Hcal_Conditions_forGlobalTag_cff.py   # 'PFCuts' in _toGet
    sed -n 233,237p $R/CalibCalorimetry/HcalPlugins/python/Hcal_Conditions_forGlobalTag_cff.py
    sed -n 181,216p $R/CalibCalorimetry/HcalAlgos/src/HcalDbHardcode.cc                # makePFCut: HB 0.1 0.2 0.3 0.3 (line 190)
    sed -n 22,31p $R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py   # no EcalEndcap
    sed -n 30,39p $R/RecoHGCal/TICL/python/CLUE3DHighStep_cff.py                        # TracksterInferenceByCNNv4, energy_id_v0.onnx, doPID
    sed -n 53,55p $R/RecoParticleFlow/PFClusterProducer/python/particleFlowClusterHGC_cfi.py   # PID filter, 0.8, categories 0, 1
    sed -n 14,33p $R/RecoEcal/EgammaClusterProducers/python/particleFlowSuperClusteringSequence_cff.py
    sed -n 340,341p $R/RecoEcal/EgammaClusterAlgos/src/PFECALSuperClusterAlgo.cc
    sed -n 16p $R/RecoHGCal/TICL/python/superclustering_cff.py                          # supercls_v2p1.onnx (ticl_v5)
    sed -n 777,806p $R/Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py   # ticl_v5 workflow; condition line 786
    sed -n 16,21p $R/RecoEgamma/EgammaElectronProducers/python/ecalDrivenElectronSeeds_cff.py
    sed -n 259,270p $R/RecoEgamma/EgammaElectronProducers/plugins/ElectronSeedProducer.cc
    sed -n 274,277p $R/RecoTracker/IterativeTracking/python/ElectronSeeds_cff.py         # trackingPhase2PU140: 3 collections
    sed -n 20,25p $R/RecoEgamma/EgammaPhotonProducers/python/photonCore_cfi.py           # photonCoreHGC
    sed -n 312,316p $R/RecoEgamma/EgammaElectronProducers/plugins/GsfElectronProducer.cc  # the PF-ID DNN models
    conddb list 150X_mcRun4_realistic_v1 | grep -E "Mustache|DynamicDPhi|pfscecal_E[BE]Correction_offline_v2|superclus_hgcal_mean_offline|HcalPFCuts|EcalPFRecHitThresholds"
    conddb list superclus_hgcal_mean_offline_hlttdr_v0; conddb list EcalPFRecHitThresholds_phase2_mixed

### Our analysis code

The tracker-driven seeds and the decision of `GoodSeedProducer` (the `PreId` records; Step 3 yellow box):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys, os
    sys.path.insert(0, 'common')
    import recoCommon as rc
    ev = rc.Event(sys.argv[1])                    # keep the Event alive while its products are used
    for d in os.environ['CMSSW_SEARCH_PATH'].split(':'):     # the cuts of the nine bins, 9 numbers each
        p = os.path.join(d, 'RecoParticleFlow/PFTracking/data/Threshold.dat')
        if os.path.exists(p): thr = [float(x) for x in open(p).read().split()]; break
    def ibin(eta, pt):                            # GoodSeedProducer::getBin: |eta| 0.8, 1.479; pt 6, 12 GeV
        ie = 0 if abs(eta) < 0.8 else (1 if abs(eta) < 1.479 else 2)
        ip = 0 if pt < 6 else (1 if pt < 12 else 2)
        return ie * 3 + ip
    pre = ev.get('vector<reco::PreId>', ('trackerDrivenElectronSeeds', 'preid'))
    n = dict(saved=0, kfFiltered=0, bdtRun=0, bdtChosen=0, ecalMatched=0, preIded=0)
    for p in pre:
        n['saved'] += 1; n['kfFiltered'] += p.trackFiltered(); n['bdtRun'] += p.mva() > -999
        n['bdtChosen'] += p.mvaSelected(); n['ecalMatched'] += p.ecalMatching(); n['preIded'] += p.preIded()
        if p.preIded():
            b = ibin(p.eta(), p.pt())
            print('generalTracks[%4d] pt %5.2f eta %+.3f: kf hits %2d, E/p %.2f (cut %.2f), ECAL match %d, BDT %.3f > cut %.2f (bin %d)'
                  % (p.trackRef().key(), p.pt(), p.eta(), p.kfNHits(), p.eopMatch(), thr[9 * b + 2], p.ecalMatching(),
                     p.mva(), thr[9 * b + 5], b))
    print(n)
    EOF

prints

```
generalTracks[  37] pt  3.64 eta -1.565: kf hits 19, E/p 0.66 (cut 0.75), ECAL match 0, BDT -0.588 > cut -0.82 (bin 6)
generalTracks[ 295] pt  4.41 eta +0.395: kf hits 11, E/p 0.66 (cut 0.70), ECAL match 0, BDT -0.773 > cut -0.82 (bin 0)
generalTracks[ 490] pt  2.48 eta +2.211: kf hits  9, E/p 0.38 (cut 0.75), ECAL match 0, BDT -0.809 > cut -0.82 (bin 6)
generalTracks[ 580] pt  6.04 eta -2.297: kf hits  6, E/p 0.00 (cut 0.85), ECAL match 0, BDT -0.825 > cut -0.86 (bin 7)
generalTracks[ 612] pt 11.34 eta -1.565: kf hits  9, E/p 0.82 (cut 0.85), ECAL match 0, BDT -0.765 > cut -0.86 (bin 7)
generalTracks[1348] pt  2.05 eta +1.424: kf hits  3, E/p 0.00 (cut 0.65), ECAL match 0, BDT -0.747 > cut -0.79 (bin 3)
generalTracks[1452] pt  7.21 eta -2.223: kf hits  7, E/p 0.00 (cut 0.85), ECAL match 0, BDT -0.832 > cut -0.86 (bin 7)
{'saved': 330, 'kfFiltered': 166, 'bdtRun': 28, 'bdtChosen': 7, 'ecalMatched': 0, 'preIded': 7}
```

(`saved`: the `PreId`s written, tracks above `PtThresholdSavePreId` = 1 GeV; `bdtRun`: the BDT is evaluated for a track
above `MinPt` = 2 GeV that fails the ECAL match and passes the KF filter, `GoodSeedProducer.cc` lines 538-580.)

The HCAL particle-flow thresholds of 2025, from the cell dump of chapter 15 (Step 3 red box):

    python3 - 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
    import sys, collections
    sys.path.insert(0, 'common')
    import recoCommon as rc
    # the particle-flow noise thresholds of the HB (subdet 4) and HE (5) cells (HcalPFCuts_2025_mc)
    v = collections.defaultdict(set)
    for r in rc.tree_rows(sys.argv[1], 'cells'):
        if int(r['subdet']) in (4, 5):
            v[(int(r['subdet']), int(r['depth']))].add(round(r['pfnoise'], 3))
    for (sd, d), s in sorted(v.items()):
        print('%s depth %d: %s GeV' % ('HB' if sd == 4 else 'HE', d, sorted(s)))
    EOF

prints

```
HB depth 1: [0.6, 1.2] GeV
HB depth 2: [0.4] GeV
HB depth 3: [0.4] GeV
HB depth 4: [0.5] GeV
HE depth 1: [0.2] GeV
HE depth 2: [0.3, 0.5] GeV
HE depth 3: [0.3, 0.5] GeV
HE depth 4: [0.3, 0.5] GeV
HE depth 5: [0.3] GeV
HE depth 6: [0.3] GeV
HE depth 7: [0.3] GeV
```

The arithmetic of the chapter (the phi windows, the ratios, the radii; the payload values from the `conddb dump` above):

    python3 - <<'EOF'
    import math
    # 1. the dynamic phi window of the superclusters (EcalSCDynamicDPhiParameters_local_mc; Mustache.cc lines 64-86)
    bins = {0.0: (0.0280506, 0.946048, -0.101172, 0.432767, 0.14, 0.6), 1.479: (0.0497038, 0.975707, -0.18149, 0.431729, 0.14, 0.55),
            1.75: (0.05643, 1.60429, -0.642352, 0.458106, 0.12, 0.45), 2.0: (0.0928887, 1.22321, -0.260256, 0.345852, 0.12, 0.3)}
    y0, s, x0, w, sat, cut = bins[0.0]
    for et in (0.1, 1.0, 10.0):
        raw = y0 + s / (1 + math.exp((math.log10(et) - x0) / w))
        print('barrel seed, cluster Et %5.1f GeV: %.3f -> window %.2f rad' % (et, raw, max(min(raw, cut), sat)))
    # 2. the dynamic phi road of the ECAL-driven seeds (ElectronSeedGenerator.cc lines 143-145, 207-221)
    lo, hi, low, high, neg = 5.0, 35.0, 0.23, 0.08, 0.675
    c2 = (low - high) / (1 / lo - 1 / hi); c1 = low - c2 / lo
    for et in (7.706,):
        d1 = low if et < lo else high if et > hi else c1 + c2 / et
        print('seed window for Et %.2f GeV: deltaPhi1 %.4f, first hit from %+.3f to %+.3f' % (et, d1, -d1 * neg, d1 * (1 - neg)))
    print('below 5 GeV: %+.3f to %+.3f; above 35 GeV: %+.3f to %+.3f' % (-low * neg, low * (1 - neg), -high * neg, high * (1 - neg)))
    print('Et of the pileup barrel supercluster: 8.35 / cosh(0.406) = %.2f' % (8.35 / math.cosh(0.406)))
    # 3. the superclusters: corrected over raw energy (table of step 3)
    sc = [(8.35, 6.32), (11.31, 7.75), (46.24, 32.71), (23.75, 14.89), (15.61, 8.85), (13.62, 6.93), (13.45, 6.87)]
    print('E / raw: ' + ', '.join('%.2f' % (e / r) for e, r in sc))
    # 4. the muons: p = pt cosh(eta); the radius in 3.8 T (section 10_field: R = 0.88 m x pt)
    print('p for pt 1 GeV at eta 2: %.2f GeV; R for pt 1 GeV: %.2f m' % (math.cosh(2.0), 0.88))
    print('pileup collisions within |dz| < 0.5 cm: 5.2 per cm x 1 cm = 5.2 at 64; x 200/64 = %.1f' % (5.2 * 200 / 64))
    # 5. the electron of the B: radius before and after its seven photons
    pt0, e0, e1 = 4.95, 10.95, 1.52
    print('R before %.2f m; pt after %.3f GeV, R after %.2f m' % (0.88 * pt0, pt0 * e1 / e0, 0.88 * pt0 * e1 / e0))
    print('the 498 crystals not read out: %.1f MeV on average' % (5080 / 498))
    print('photon of the conversion: pt %.2f, E = pt cosh(1.566) = %.1f GeV' % (11.87 + 5.86, (11.87 + 5.86) * math.cosh(1.566)))
    EOF

prints

```
barrel seed, cluster Et   0.1 GeV: 0.869 -> window 0.60 rad
barrel seed, cluster Et   1.0 GeV: 0.446 -> window 0.45 rad
barrel seed, cluster Et  10.0 GeV: 0.097 -> window 0.14 rad
seed window for Et 7.71 GeV: deltaPhi1 0.1685, first hit from -0.114 to +0.055
below 5 GeV: -0.155 to +0.075; above 35 GeV: -0.054 to +0.026
Et of the pileup barrel supercluster: 8.35 / cosh(0.406) = 7.71
E / raw: 1.32, 1.46, 1.41, 1.60, 1.76, 1.97, 1.96
p for pt 1 GeV at eta 2: 3.76 GeV; R for pt 1 GeV: 0.88 m
pileup collisions within |dz| < 0.5 cm: 5.2 per cm x 1 cm = 5.2 at 64; x 200/64 = 16.2
R before 4.36 m; pt after 0.687 GeV, R after 0.60 m
the 498 crystals not read out: 10.2 MeV on average
photon of the conversion: pt 17.73, E = pt cosh(1.566) = 44.3 GeV
```

## Step 4: GSF tracks, conversions and the electron of the B

```mermaid
flowchart LR
  mrg["electronMergedSeeds<br/>(Step 3)"] --> ckf["electronCkfTrackCandidates<br/>CkfTrackCandidateMaker<br/>RecoTracker/CkfPattern"]
  ckf --> gsf["electronGsfTracks<br/>GsfTrackProducer<br/>RecoTracker/TrackProducer"]
  gsf --> mg["gsfGeneralInOutOutInConversionTrackMerger<br/>ConversionTrackMerger<br/>RecoEgamma/EgammaPhotonProducers"]
  gt["generalTracks, ECAL-seeded<br/>conversion tracks"] --> mg
  mg --> conv["allConversions<br/>ConversionProducer<br/>RecoEgamma/EgammaPhotonProducers"]
  gt2["generalTracks"] --> low["lowPtGsfElectronSeeds ... lowPtGsfElectrons<br/>LowPtGsfElectronSeedProducer ... LowPtGsfElectronFinalizer<br/>RecoEgamma/EgammaElectronProducers"]
  gsf --> ged["gedGsfElectrons<br/>GEDGsfElectronFinalizer<br/>(chapter 21)"]
  conv --> ged
```

### The commands

    grep -n "MaxChi2 = cms.double(2000\|Fitter\|Smoother\|TrajectoryInEvent" 18_Lepton/out/params_18_Lepton.txt | head   # electronCkfTrackCandidates, electronGsfTracks
    sed -n 5,8p $R/TrackingTools/GsfTracking/python/CkfElectronCandidateMaker_cff.py    # ElectronChi2: MaxChi2 2000
    sed -n 4p $R/TrackingTools/GsfTracking/python/GsfElectronMaterialEffects_cfi.py     # BetheHeitler_cdfmom_nC6_O5.par
    sed -n 5p $R/TrackingTools/GsfTracking/python/CloseComponentsTSOSMerger_cfi.py      # MaxComponents 12
    grep -n "DeltaCotTheta\|MinApproach\|bypassPresel\|MaxChi2\|MinHits\|minSCEt" 18_Lepton/out/params_18_Lepton.txt   # allConversions
    sed -n 12p $R/RecoEgamma/EgammaPhotonProducers/python/allConversions_cfi.py         # scEndcapProducer
    sed -n 58p $R/RecoEgamma/EgammaPhotonProducers/python/allConversions_cfi.py         # bypassPreselGsf = True  #bypass preselection for gsf + X pairs
    sed -n 65,66p $R/RecoEgamma/EgammaPhotonProducers/python/allConversions_cfi.py      # phase2_hgcal: bypassPreselGsf = False
    sed -n 515,531p $R/RecoEgamma/EgammaPhotonProducers/src/ConversionProducer.cc
    sed -n 24,28p $R/RecoEgamma/EgammaElectronProducers/python/lowPtGsfElectronSeeds_cfi.py   # RunII_Autumn18 models, "T"
    sed -n 35,57p $R/RecoEgamma/EgammaElectronProducers/python/lowPtGsfElectronSeeds_cfi.py   # the modifiers
    sed -n 332p $R/RecoEgamma/EgammaElectronProducers/plugins/LowPtGsfElectronSeedProducer.cc    # pt < MinPtThreshold (1): skipped
    sed -n 603p $R/RecoEgamma/EgammaElectronProducers/plugins/LowPtGsfElectronSeedProducer.cc    # pt > MaxPtThreshold (15): no BDT
    sed -n 278p $R/RecoEgamma/EgammaElectronProducers/plugins/LowPtGsfElectronIDProducer.cc      # LowPtElectrons_ID_2020Nov28.root
    sed -n 36,43p $R/TrackingTools/GsfTracking/python/GsfElectronTracking_cff.py         # gsfTrackTimeValueMapProducer, phase2_timing
    sed -n 10,11p $R/SimTracker/TrackAssociation/python/trackTimeValueMapProducer_cfi.py   # resolutionInNs 0.030
    sed -n 1p $R/SimTracker/TrackAssociation/plugins/TrackTimeValueMapProducer.cc; sed -n 211,213p $R/SimTracker/TrackAssociation/plugins/TrackTimeValueMapProducer.cc
    sed -n 229,238p $R/SimTracker/TrackAssociation/plugins/TrackTimeValueMapProducer.cc  # the time of the simulated vertex

### Our analysis code

The low-pt electrons (Step 4 text and yellow box):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys
    sys.path.insert(0, 'common')
    import recoCommon as rc
    ev = rc.Event(sys.argv[1])                    # keep the Event alive while its products are used
    gsf = ev.get('vector<reco::GsfTrack>', 'electronGsfTracks')
    low = ev.get('vector<reco::GsfElectron>', 'lowPtGsfElectrons')
    print('lowPtGsfEleGsfTracks %d, lowPtGsfElectrons %d' % (ev.get('vector<reco::GsfTrack>', 'lowPtGsfEleGsfTracks').size(), low.size()))
    for e in low:
        near = min(gsf, key=lambda t: rc.dr(e.eta(), e.phi(), t.eta(), t.phi()))
        print('  pt %5.2f eta %+.3f phi %+.3f; nearest electronGsfTrack pt %5.2f q %+d at Delta R %.3f; Delta R to the B electron %.2f'
              % (e.pt(), e.eta(), e.phi(), near.pt(), near.charge(), rc.dr(e.eta(), e.phi(), near.eta(), near.phi()),
                 rc.dr(e.eta(), e.phi(), -1.431, -2.210)))
    EOF

prints

```
lowPtGsfEleGsfTracks 7, lowPtGsfElectrons 7
  pt  4.84 eta +1.168 phi -3.114; nearest electronGsfTrack pt  3.36 q -1 at Delta R 0.810; Delta R to the B electron 2.75
  pt  2.84 eta +1.405 phi +1.359; nearest electronGsfTrack pt  2.34 q +1 at Delta R 0.864; Delta R to the B electron 3.93
  pt  1.49 eta +1.710 phi +3.039; nearest electronGsfTrack pt  2.04 q -1 at Delta R 0.978; Delta R to the B electron 3.31
  pt  4.48 eta +0.395 phi -2.866; nearest electronGsfTrack pt  4.57 q -1 at Delta R 0.000; Delta R to the B electron 1.94
  pt  1.93 eta -1.564 phi +2.301; nearest electronGsfTrack pt 29.92 q +1 at Delta R 1.094; Delta R to the B electron 1.78
  pt 13.10 eta -1.565 phi -2.086; nearest electronGsfTrack pt 12.34 q -1 at Delta R 0.001; Delta R to the B electron 0.18
  pt 12.88 eta -1.566 phi -2.079; nearest electronGsfTrack pt  6.62 q +1 at Delta R 0.001; Delta R to the B electron 0.19
```

(The low-pt electrons on the two legs, 13.10 and 12.88 GeV, carry the energy of the supercluster they share, not the
pt of their GSF track.) The rest of the step is sections 0 and 4 of `leptons_18_Lepton.py` and the pages `brem` and
`ecal` of `leptonPages_18_Lepton.py`.

## The output file

The chapter makes no EDM file; it reads `15_CaloHit/out/step7_RECO_15_CaloHit.root` (56.6 MB for one event,
`chapter_15_CaloHit.md`). The products it uses, of the process `RECO` (the compressed size of one event is mostly the
overhead of the branch for these small collections):

| product (type, label) | step | for our event | kB |
|---|---|---|---|
| `DTRecSegment4D dt4DSegments`, `CSCSegment cscSegments`, `GEMRecHit gemRecHits`, `RPCRecHit rpcRecHits`, `GEMSegment gemSegments` (RangeMaps) | 1 | 0 DT and 7 CSC segments, 15 GEM and 4 RPC hits, 0 GEM segments | 0.3, 4.7, 0.9, 0.5, 0.4 |
| `vector<reco::Track> standAloneMuons`, `standAloneMuons:UpdatedAtVtx` (+ extras, hits) | 1 | 1 standalone muon | 0.5, 0.5 (+ 0.7, 2.4) |
| `vector<reco::Track> globalMuons`, `vector<reco::MuonTrackLinks> globalMuons` (+ extras, hits) | 2 | 1 global muon | 0.5, 0.3 (+ 1.1, 1.4) |
| `vector<reco::Muon> muons1stStep`, `muons` | 2 | 6 muons each | 3.4, 3.9 |
| `edm::ValueMap<reco::MuonSimInfo> muonSimClassifier` | 2 | the truth of the 6 muons | 0.8 |
| `vector<reco::SuperCluster> particleFlowSuperClusterECAL:particleFlowSuperClusterECALBarrel`, `:...EndcapWithPreshower` | 3 | 2 and 5 superclusters | 0.6, 1.0 |
| `vector<reco::CaloCluster> particleFlowSuperClusterECAL:particleFlowBasicClusterECALBarrel`, `Endcap`, `Preshower` | 3 | their clusters | 0.8, 1.1, 0.8 |
| `vector<reco::ElectronSeed> ecalDrivenElectronSeeds`, `trackerDrivenElectronSeeds:SeedsForGsf`, `electronMergedSeeds` | 3 | 43, 7, 49 seeds | 3.0, 1.3, 3.7 |
| `vector<reco::PreId> trackerDrivenElectronSeeds:preid` | 3 | 330 records, 7 chosen | 11.5 |
| `vector<reco::GsfTrack> electronGsfTracks` (+ `GsfTrackExtra`) | 4 | 11 GSF tracks | 2.1 (+ 24.0) |
| `vector<reco::Conversion> allConversions`, `conversions` | 4 | 7, 0 | 3.0, 0.2 |
| `vector<reco::GsfElectron> gedGsfElectrons`, `lowPtGsfElectrons` | 4 | 3, 7 | 2.1, 3.5 |
| `vector<TrackingParticle> mix:MergedTrackTruth`; `g4SimHits` `SimTrack`, `SimVertex`, `PCaloHit EcalHitsEB/EE` (`SIMFULL`) | all | the truth of all crossings; the Geant4 record of the signal | (chapters 10, 11) |

The sizes:

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys, os, ROOT
    f = sys.argv[1]
    tf = ROOT.TFile.Open(f); t = tf.Get('Events')            # keep the file open while the tree is read
    want = ('_dt4DSegments__', '_cscSegments__', '_gemRecHits__', '_rpcRecHits__', '_gemSegments__', '_standAloneMuons_',
            '_globalMuons__', 'recoMuons_muons1stStep__', 'recoMuons_muons__', '_muonSimClassifier__',
            '_particleFlowSuperClusterECAL_', 'recoElectronSeeds_', 'recoPreIds_trackerDrivenElectronSeeds_',
            'recoGsfTracks_electronGsfTracks__', 'recoGsfTrackExtras_electronGsfTracks__', 'recoConversions_allConversions__',
            'recoConversions_conversions__', 'recoGsfElectrons_gedGsfElectrons__', 'recoGsfElectrons_lowPtGsfElectrons__')
    rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches()
            if b.GetName().endswith('_RECO.') and any(w in b.GetName() for w in want)]
    print('%s: %d bytes on disk; the %d lepton products of the process RECO: %.1f kB compressed' % (
        os.path.basename(f), os.path.getsize(f), len(rows), sum(r[0] for r in rows)))
    for kb, n in sorted(rows, key=lambda r: r[1]): print('  %7.1f kB  %s' % (kb, n))
    EOF

prints

```
step7_RECO_15_CaloHit.root: 56568151 bytes on disk; the 34 lepton products of the process RECO: 82.2 kB compressed
      4.7 kB  CSCDetIdCSCSegmentsOwnedRangeMap_cscSegments__RECO.
      0.3 kB  DTChamberIdDTRecSegment4DsOwnedRangeMap_dt4DSegments__RECO.
      0.9 kB  GEMDetIdGEMRecHitsOwnedRangeMap_gemRecHits__RECO.
      0.4 kB  GEMDetIdGEMSegmentsOwnedRangeMap_gemSegments__RECO.
      0.5 kB  RPCDetIdRPCRecHitsOwnedRangeMap_rpcRecHits__RECO.
      1.4 kB  TrackingRecHitsOwned_globalMuons__RECO.
      2.4 kB  TrackingRecHitsOwned_standAloneMuons__RECO.
      0.5 kB  recoCaloClusteredmPtredmValueMap_particleFlowSuperClusterECAL_PFClusterAssociationEBEE_RECO.
      0.4 kB  recoCaloClusteredmPtredmValueMap_particleFlowSuperClusterECAL_PFClusterAssociationES_RECO.
      0.8 kB  recoCaloClusters_particleFlowSuperClusterECAL_particleFlowBasicClusterECALBarrel_RECO.
      1.1 kB  recoCaloClusters_particleFlowSuperClusterECAL_particleFlowBasicClusterECALEndcap_RECO.
      0.8 kB  recoCaloClusters_particleFlowSuperClusterECAL_particleFlowBasicClusterECALPreshower_RECO.
      3.0 kB  recoConversions_allConversions__RECO.
      0.2 kB  recoConversions_conversions__RECO.
      3.0 kB  recoElectronSeeds_ecalDrivenElectronSeeds__RECO.
      3.7 kB  recoElectronSeeds_electronMergedSeeds__RECO.
      1.3 kB  recoElectronSeeds_trackerDrivenElectronSeeds_SeedsForGsf_RECO.
      2.1 kB  recoGsfElectrons_gedGsfElectrons__RECO.
      3.5 kB  recoGsfElectrons_lowPtGsfElectrons__RECO.
     24.0 kB  recoGsfTrackExtras_electronGsfTracks__RECO.
      2.1 kB  recoGsfTracks_electronGsfTracks__RECO.
      0.8 kB  recoMuonSimInfoedmValueMap_muonSimClassifier__RECO.
      0.3 kB  recoMuonTrackLinkss_globalMuons__RECO.
      3.4 kB  recoMuons_muons1stStep__RECO.
      3.9 kB  recoMuons_muons__RECO.
     11.5 kB  recoPreIds_trackerDrivenElectronSeeds_preid_RECO.
      0.6 kB  recoSuperClusters_particleFlowSuperClusterECAL_particleFlowSuperClusterECALBarrel_RECO.
      1.0 kB  recoSuperClusters_particleFlowSuperClusterECAL_particleFlowSuperClusterECALEndcapWithPreshower_RECO.
      1.1 kB  recoTrackExtras_globalMuons__RECO.
      0.7 kB  recoTrackExtras_standAloneMuons__RECO.
      0.3 kB  recoTracksToOnerecoTracksAssociation_standAloneMuons__RECO.
      0.5 kB  recoTracks_globalMuons__RECO.
      0.5 kB  recoTracks_standAloneMuons_UpdatedAtVtx_RECO.
      0.5 kB  recoTracks_standAloneMuons__RECO.
```

## The numbers

Every number of `chapter_18_Lepton.tex`, by section, with its source. `leptons` is `18_Lepton/out/leptons_18_Lepton.txt`
(its sections 0-4), `ledger` is `18_Lepton/out/ledger_18_Lepton.txt`, `params` is `18_Lepton/out/params_18_Lepton.txt`;
"script X" is a block of "Our analysis code" above.

### What this chapter is about, From the previous chapter

- 11.3 % for B- -> e- nu X in Pythia: `chapter_06_Decay.tex` (section 06_b, line 175). The decay
  `B- -> e- nubar_e D*0_0(2300)`: `chapter_06_Decay.tex`, line 179.
- The electron: pt 4.95, E 10.95, eta -1.431, Delta R 0.20: `leptons` section 0, `generator: pdg 11 pt 4.95 eta -1.431
  phi -2.210 E 10.95 ... Delta R to the b jet 0.20`. 0.05 short of 1.479: 1.479 - 1.431 = 0.048.
- 1957 tracks of `generalTracks`: `chapter_16_Track.tex` (section 16_iterations). Vertex 0 the signal at z = 3.114 cm:
  `chapter_17_Vertex.tex` (section 17_fit, the worked example: z = 3.1140 +- 0.0020 cm).
- CSC window -250..+500 ns, 7611 muon digis: `chapter_11_DIGI.tex` (section 11_muon); ten and twenty crossings:
  250/25, 500/25. 1601 written: `chapter_13_FED.tex` (section 13_muon). Five CSC stubs, none in our crossing, no muon:
  `chapter_12_L1T.tex` (section 12_muon). HLT PF: no muon, no electron: `chapter_14_HLT.tex`, table 14_pf, line 539;
  the 5.0 GeV HLT track of the electron: line 440.
- The B electron not found by the offline tracking; the photon converted in the first pixel layer (r = 2.98 cm):
  `chapter_16_Track.tex` (section 16_truth); `leptons` section 0.

### Step 1: segments and standalone muons

- `enableGE0 = True`, `enableGE12 = False`: `GEMSegmentBuilder.cc`, lines 35-36. `NumberOfSigma = 3`, `MaxChi2` 1000 outward
  (`FilterParameters`) and 100 back (`BWFilterParameters`), ME0 off: `params`, `standAloneMuons`.
- 88 cm for 1 GeV in 3.8 T: `chapter_10_SIM.tex` (section 10_field); p = 3.8 GeV for pt 1 at eta 2: the arithmetic
  script (3.76). 750 ns, thirty crossings: -250..+500 ns.
- 2831 muons: 2195 (211), 568 (321), 17 (130), 51 (0): `leptons` section 0, `their mother ... 211: 2195, 321: 568, 0:
  51, 130: 17`; 2780 = 2195 + 568 + 17. 28 reach the chambers, crossing 0: 1, signal: 0: `leptons` section 0. The muon
  of crossing 0: `crossing +0 collision 14: pdg -13 pt 1.81 ... made at r 78.6 cm z 151.7 cm`. Twenty at r = 33 to
  148 cm, all within |z| = 370 cm, nearly all at 1.4 < |eta| < 2.4, pt 0.7 to 2.9: the 28 lines of `leptons` section 0
  (20 at r 33.0 to 147.9 cm; the other 8 at r 0.0 (three, made in their collision), 4.9, 9.6, 27.7, 29.3, 29.4; |z| up
  to 369.9; |eta| 0.89 (one), 1.38 (one), the others 1.47 to 2.36; pt 0.69 to 2.93).
- DT 0, CSC 7 (station 1: 6, station 2: 1), GEM hits 15, RPC 4, gemSegments 0; |z| 588 to 617 cm (5.9 to 6.2 m) and
  -816 cm (-8.2 m): `leptons` section 1. The muon of crossing 0 at r = 79 cm, z = 152 cm: 78.6 and 151.7 rounded.
- `standAloneMuons`: pt 1.57 +- 0.30, eta -1.91, CSC 12, GEM 2, stations 2, chi2 7.2 / 7: `leptons` section 1. Its
  hits: the muon of muon 0 (`muonSimClassifier`: `pdg 13, pt 1.68, from -211, crossing -1, collision 2, made at r 45.2
  cm z -217.8 cm`), `leptons` section 2.

### Step 1, red: the Phase-2 chambers are placed with the alignment of 2013 (release CMSSW_15_0_5, conddb)

- Module for module: "The Phase-2 comparison" above (`dt4DSegments`, `cscSegments`, `standAloneMuons` IDENTICAL).
- `conddb list 150X_mcRun4_realistic_v1`: `DTAlignmentRcd DTAlignment_2011MC_v1`, `CSCAlignmentRcd
  CSCAlignment_2011MC_v1`, `DTTtrigRcd DTTtrig_V02_mc`, `DTMtimeRcd DTVdrift_V02_mc`, no GEM alignment record;
  `conddb list DTAlignment_2011MC_v1`: inserted 2013-11-27 00:05:25 (`CSCAlignment_2011MC_v1` 2013-11-27 00:06:32);
  `DTAlignmentErrorsExt_2016_Asymptotic_mc`: 2016-03-03. 2025 (`150X_mcRun3_2025_realistic_v1`): `DTAlignment_mc2024_v1`
  (2024-09-23 15:20:16), `CSCAlignment_mc2024_v1`, `GEMAlignment_mc2024_v1`, the same `DTTtrig_V02_mc` (2010-11-15
  18:31:02) and `DTVdrift_V02_mc` (2010-11-15 18:30:21).
- `gemGeometry_cff.py`, line 11: `phase2_GEM.toModify(gemGeometry, applyAlignment = False)`; the module dump: Phase-2
  `gemGeometry` `applyAlignment = False`, DT and CSC `True`.
- `rpcRecHits_cfi.py`, lines 16-18: `#disabling DIGI2RAW,RAW2DIGI chain for Phase2`, `phase2_muon.toModify(rpcRecHits,
  rpcDigiLabel = 'simMuonRPCDigis')`.

### Step 2: global and tracker muons

- `globalMuons`: region Delta R 0.2, chi2 50 / 200, Delta R 0.1, 0.2, 1.0, pt 1, p 2.5: `GlobalMuonTrackMatcher_cff.py`,
  lines 5-22; `params` (`globalMuons`).
- `muons1stStep`: pt 0.5, p 2.5, 3 cm, 3 sigma, 9999, 1 match: `muons1stStep_cfi.py`, lines 30, 34, 52, 54, 55, 59, 62;
  `params`. The identifications, 80 %, two stations, five layers, 2 mm and 5 mm: `MuonSelectors.cc`, lines 876-910.
- Plain words: mu4 pt 1.35, p 5.27, eta -2.04, CSC station 2, track error 21.21, |dx| 25.80, pull 1.22, |dy| 29.53;
  the ranges 9 to 21 cm, 2 to 26 cm, 8 to 67 cm, 0.15 to 1.24: script "segment matches"; eta of mu4: `leptons`
  section 2.
- 1.02 GeV, 21 + 8 hits, chi2 77.4 / 45: `leptons` section 2, `globalMuons: ...`. Six muons, 1.8 < |eta| < 2.1 (1.884
  to 2.092), PF 4, loose 4, medium 2, tight 0: `leptons` section 2; `ledger` section 2. Times -26, -26, +22, +21, -27,
  +29 ns (+- 1.7 to 3.2): `leptons` section 2. Table 18_muons: `leptons` section 2, muon 0 to 5 (the truth of each half).
- Delta R of at least 1.9 from both jets: `leptons` section 2 (`Delta R to the b jet 2.09 ... 4.67`, `to the bbar jet 1.90 ...`).

### Step 2, yellow: in Python, passed() takes a mask, not a selector (release CMSSW_15_0_5)

- `DataFormats/MuonReco/interface/Muon.h`, lines 202-239 (the enum: `CutBasedIdLoose = 0`, `CutBasedIdMedium = 1`,
  `CutBasedIdTight = 3`, `InTimeMuon = 23`), line 241 `bool passed(uint64_t selection) const { return (selectors_ &
  selection) == selection; }`, line 242 `bool passed(Selector selection) const { return passed(static_cast<uint64_t>(1UL
  << selection)); }`.
- Our muons: script "selector bits": `passed(enum)` Loose 1 for all six (loose bit 1 for muons 0, 2, 3, 4 only), Tight 1
  for muons 2 and 3 (tight bit 0 for all). The cure is what `leptons_18_Lepton.py` does (`sel()`, `(m.selectors() >>
  bit) & 1`).

### Step 2, yellow: the in-time flag keeps the muons of the crossing before (release CMSSW_15_0_5)

- `MuonSelectors.cc`, lines 1013-1027 (`outOfTimeMuon`: `combinedTimeIsOk = nDof > 7`; with `rpcTimeIsOk` `|t| > 10`;
  else `t > 20 || t < -45`), lines 1088-1089 (`if (!outOfTimeMuon(muon)) selectors |= (1UL << InTimeMuon)`).
- Our muons: script "selector bits": InTime 1 for muons 0, 1, 4 (-25.8, -25.8, -26.7 ns, nDof 12), 0 for 2, 3, 5 (+21.6,
  +20.9, +29.0; nDof 12, 12, 10); rpcTime nDof 0 for all. PF muons among 0, 1, 4: 0 and 4 (`leptons` section 2).
- Loose, medium, tight read no time: `MuonSelectors.cc`, lines 876-910.

### Step 2, red: the identification of Run 2 at 200 collisions (release CMSSW_15_0_5)

- IDENTICAL `globalMuons`, `muons1stStep`, `muons`: "The Phase-2 comparison".
- `MuonSelectors.cc`, line 1032: `// https://twiki.cern.ch/twiki/bin/viewauth/CMS/SWGuideMuonIdRun2`; lines 885-886:
  `dxy(vtx.position())) < 0.2`, `dz(vtx.position())) < 0.5`; line 1039: `chIso + std::max(nIso + phoIso - .5 * puIso,
  0.)`. `MuonProducer.cc`, line 199: `vertex = &(primaryVertices->front());`; `vertices = offlinePrimaryVertices`
  (`params`, `muons`).
- 5.2 pileup collisions per cm at our z: `chapter_17_Vertex.tex` (section 17_beamspot, `5.2 per cm at the signal`); about five and sixteen: the arithmetic
  script (5.2 x 1 cm; x 200/64 = 16.2).

### Step 2, red: GE0 makes tracker muons but never a station (release CMSSW_15_0_5)

- `RecoLocalMuon_cff.py`, lines 53-66 (`_phase2_muonlocalrecoTask` with `me0LocalRecoTask`, `phase2_muon.toReplaceWith`;
  `_phase2_ge0_muonlocalrecoTask` without it, `phase2_GE0.toReplaceWith`); `muons1stStep_cfi.py`, lines 100 and 102
  (`useME0 = True`, then `False`). The era `Phase2C17I13M9` contains both (`Era_Phase2C11I13M9_cff.py`, line 6:
  `phase2_GE0`). `MuonIdProducer.cc`, line 842.
- `cmsExtendedGeometryRun4D110XML_cfi.py`, line 83: `Geometry/MuonCommonData/data/ge0/TDR_Dev/v4/ge0.xml`.
  `GEMSegmentBuilder.cc`, lines 35-36, 139-142.
- `Muon.cc`, lines 82-90 (`gemHitMatches` and `gemMatches` counted), line 170 (`if (chamberMatch.segmentMatches.empty())
  continue;` in the station mask); `MuonIdProducer.cc`, lines 1012-1018 (GEM segment matches go to `gemMatches`, ME0 to
  `me0Matches`, the others to `segmentMatches`); `MuonSelectors.cc`, line 880 (`numberOfMatchedStations() > 1`);
  `ancientMuonSeed`: `EnableME0Measurement = False`, inputs `dt4DSegments`, `cscSegments` (module dump).
- Three times more pileup: 200 / 64 = 3.1.

### Step 3: ECAL superclusters and electron seeds

- `thresh_PFClusterSeedBarrel = 1`, `seedThresholdIsET = True`, `thresh_SCEt = 4`, `useRegression`,
  `regressionKeyEB = pfscecal_EBCorrection_offline_v2`: `params`, `particleFlowSuperClusterECAL`; the tag
  `pfscecal_EBCorrection_offline_v2_Run3_120X_V3` (EE: `..._EECorrection_...`): `conddb list
  150X_mcRun3_2025_realistic_v1`; inserted 2022-02-07 20:20:55 (EE 20:22:29): `conddb list`. 0.2 and 2:
  `regressionMinEB`, `regressionMaxEB` (`params`; `SCEnergyCorrectorSemiParm.cc`, lines 78-81).
- Plain words: one set of parabolas (`conddb dump` of `EcalMustacheSCParameters_average_mc`: one entry, `log10EMin -3`,
  `etaMin 0`); 0.0087: `Mustache.cc`, line 55; the phi window formula and clamping: lines 79-84; four bins 0, 1.479,
  1.75, 2.0 (`conddb dump` of `EcalSCDynamicDPhiParameters_local_mc`); 0.60, 0.45, 0.14: the arithmetic script; both
  inserted 2020-12-02 (14:25:53, 14:33:38): `conddb list`.
- H/E < 0.15, cone 0.15, `usePFThresholdsFromDB`: `params`, `ecalDrivenElectronSeeds`; `ElectronSeedProducer.cc`,
  lines 185-217. Twelve seed collections: `params` (`initialSeedsVector`, 12 entries). The phi road: 0.23, 0.08, 5, 35,
  0.675 (`params`), `ElectronSeedGenerator.cc`, lines 143-145 and 207-221; 67.5 % / 32.5 %: `-deltaPhi1 *
  sizeWindowENeg_`, `deltaPhi1 * (1. - sizeWindowENeg_)`; +-0.004: `DeltaPhi2B / 2` (line 220), `DeltaPhi2B = 0.008` (`params`).
- Tracker-driven: high purity, `MinPt 2`, `MaxPt 50`, BDT (`UseTMVA True`): `params`; more than 10 hits and E/p:
  `GoodSeedProducer.cc`, line 514; lines 510-593.
- Seven superclusters (2 + 5), table 18_sc: every column (E, raw, eta, phi, clusters, phi width, H, H/E, seeds, the
  signal energy, what made most of it) is `leptons` section 3, rounded as printed there. E / raw 1.32 to 1.97: the arithmetic script.
  44.3 GeV photon (pt 17.7): `leptons` section 0 (`a photon of 44.3 GeV converts at r 2.98 cm`) and the arithmetic
  script (11.87 + 5.86 = 17.73); the photon of 5.2 GeV, 4.45 and 2.22 GeV: `leptons` section 3.
- H 15 to 51 GeV: the H column (15.33, 50.54, 31.21, 28.37, 47.85); 2061 HB/HE rec-hits: `leptons` section 3. 15.3 /
  11.3, 1.35: the table. The pions of 32.6 and 26.6 GeV at Delta R 0.147 and 0.154: `leptons` section 3.
- 43 ECAL-driven seeds from 2 superclusters (40 + 3): `leptons` section 3 and the table. -0.114 to +0.055 for E_T 7.71:
  the arithmetic script. 7 tracker-driven seeds (2 signal legs 3.64 and 11.34, 3 pileup, 2 fakes), all by the BDT:
  `leptons` section 3; script "tracker-driven seeds". 49 merged: `leptons` section 3.

### Step 3, yellow: the tracker-driven seeds are chosen by a BDT of 2014 (release CMSSW_15_0_5, cms-data)

- `params`, `trackerDrivenElectronSeeds`: `Weights1` ... `Weights9 = RecoParticleFlow/PFTracking/data/MVA_BDTTrackDrivenSeed_cat1..9.xml`,
  `ThresholdFile = RecoParticleFlow/PFTracking/data/Threshold.dat`, `UseTMVA = True`.
- The files: `$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/RecoParticleFlow/PFTracking/data` ->
  `/cvmfs/cms.cern.ch/share/cms/data-RecoParticleFlow-PFTracking/V13-01-00/...`; headers: `TMVA Release 4.1.4`, `ROOT
  Release 5.34/10`, `Date Wed Apr 16 00:57:43 2014` (cat1; the nine from 00:37:08 to 01:11:45 that night); `NVar="10"`,
  `VarIndex="0" Expression="NHits"`. The bins: `GoodSeedProducer.cc`, lines 689-711.
- `Era_Run2_2017_cff.py`, line 32 (`phase1Pixel` in the 2017 era). `trackerDrivenElectronSeeds_cfi.py`: modifiers
  `pp_on_XeXe_2017`, `pp_on_AA` (MinPt 5), `fastSim`, `egamma_lowPt_exclusive` (MinPt 1); none for Run 3.
- Our event: script "tracker-driven seeds": `ecalMatched 0`, `bdtChosen 7`; e+ leg (track 37) E/p 0.66 < 0.75, e- leg
  (track 612) 9 hits, E/p 0.82 < 0.85; BDT -0.588 > -0.82 and -0.765 > -0.86 (-0.58798 and -0.76516, the -0.59 and -0.77 of the box); the five others
  -0.832 to -0.747.

### Step 3, red: the barrel superclusters and the H/E veto are those of Run 3 (release CMSSW_15_0_5, conddb)

- IDENTICAL `particleFlowSuperClusterECAL` (`isPhaseII = False`): "The Phase-2 comparison". The same tags in both global
  tags: `EcalMustacheSCParameters_average_mc`, `EcalSCDynamicDPhiParameters_local_mc`,
  `pfscecal_EB/EECorrection_offline_v2_Run3_120X_V3` (`conddb list` of both); `EcalPFRecHitThresholds_phase2_mixed`
  (Phase-2; inserted 2019-04-18 09:45:02) against `EcalPFRecHitThresholds_34sigma_TL235` (2025).
- `Era_Phase2_cff.py`, line 24 (`hcalHardcodeConditions`); `Hcal_Conditions_forGlobalTag_cff.py`, line 197
  (`es_prefer_hcalHardcode = cms.ESPrefer("HcalHardcodeCalibrations", "es_hardcode")`), line 218 (`'PFCuts'`), lines
  233-237; the Phase-2 module dump: `es_hardcode` `toGet` with `PFCuts`, `iLumi = -1`, `killHE = True`.
  `HcalDbHardcode.cc`, line 190: `const float cuts_Phase1[] = {0.1, 0.2, 0.3, 0.3};` (the aging rows, lines 198-208,
  apply only for `intLumi` 300, 1000, 3000 or 4500). The tag of the Phase-2 GT: `HcalPFCutsRcd HcalPFCuts_2023_V1.0_mc`.
- 2025: 0.4 to 1.2 GeV in HB: script "HCAL thresholds" (HB 0.4 to 1.2, HE 0.2 to 0.5).
- The Step 11 red box (`chapter_11_DIGI.tex`, section 11_hcal) explains the hard-coded HCAL conditions of Phase-2.

### Step 3, red: in the HGCAL, the superclusters start from a network and an ECAL mustache (release CMSSW_15_0_5, conddb)

- `GeometryExtendedRun4D110Reco_cff.py`, lines 22-31: `SelectedCalos` `HCAL`, `ZDC`, `EcalBarrel`, `TOWER`,
  `HGCalEESensitive`, `HGCalHESiliconSensitive`, `HGCalHEScintillatorSensitive`.
- `CLUE3DHighStep_cff.py`, lines 30-39 (`TracksterInferenceByCNNv4`, `ticlv4/onnx_models/energy_id_v0.onnx`, `doPID 1`);
  `particleFlowClusterHGC_cfi.py`, lines 53-55 (`filterByTracksterPID True`, `pid_threshold 0.8`, `filter_on_categories
  [0, 1]`).
- `particleFlowSuperClusteringSequence_cff.py`, lines 14-33 (`particleFlowSuperClusterECAL.clone()`, `PFClusters =
  particleFlowClusterHGCal`, `thresh_PFClusterEndcap = 1.5e-1`, `dropUnseedable`, `regressionKeyEE =
  superclus_hgcal_mean_offline`, `isPhaseII = True`); the tag `superclus_hgcal_mean_offline_hlttdr_v0` (Phase-2 GT),
  inserted 2021-02-11 13:48:23.
- `PFECALSuperClusterAlgo.cc`, lines 340-341. `superclustering_cff.py`, line 16 (`supercls_v2p1.onnx`, under
  `ticl_superclustering_dnn = ticl_v5 & ...`, `Configuration/ProcessModifiers/python/ticl_superclustering_dnn_cff.py`);
  `upgradeWorkflowComponents.py`, lines 777-806 (`UpgradeWorkflow_ticl_v5`, condition line 786: `TTbar_14TeV`,
  `CloseByP`, `Eta1p7_2p7`).
- `ecalDrivenElectronSeeds_cff.py`, lines 16-21; `ElectronSeedProducer.cc`, lines 259-270 (`z2MaxB 0.09`, `r2MaxF 0.15`,
  the dynamic phi windows); `ElectronSeeds_cff.py`, lines 274-277 (`trackingPhase2PU140`: 3 collections; the module
  dump: `initialSeedsVector` 12 -> 3).
- `photonCore_cfi.py`, lines 20-25 (`photonCoreHGC`, `scIslandEndcapProducer = 'particleFlowSuperClusterHGCal'`).
  `GsfElectronProducer.cc`, lines 312-316 (the models `Run3Summer21_120X/lowpT`, `highpTEB`, `highpTEE`,
  `Run3Winter22_122X/exteta1`, `exteta2`); the Phase-2 module dump of `ecalDrivenGsfElectronsHGC` lists them.
- Four of the five superclusters beyond 1.479: the table (eta -1.569, -1.644, -1.631, -1.587; the fifth -1.458). The
  conversion pair at eta -1.57: `leptons` section 4 (GSF eta -1.566, -1.565).

### Step 4: GSF tracks, conversions and the electron of the B

- `MaxChi2 = 2000`: `CkfElectronCandidateMaker_cff.py`, lines 5-8. Six Gaussians: `BetheHeitler_cdfmom_nC6_O5.par`
  (`GsfElectronMaterialEffects_cfi.py`, line 4); 12 components: `CloseComponentsTSOSMerger_cfi.py`, line 5.
- `allConversions`: `DeltaCotTheta 0.1`, `MinApproachLow -0.25`, `MinApproachHigh 1.0`, `bypassPreselGsf True`:
  `params`.
- Plain words: 0.88 m x 4.95 = 4.4 m, 0.69 GeV, 0.6 m: the arithmetic script; r = 26 to 78 cm, 1.52 of 10.95 GeV:
  `leptons` section 0 (the Geant4 history).
- The conversion: r 2.98, z -3.72, e- 11.87, e+ 5.86: `leptons` section 0; the general tracks 11.34 (9 hits) and 3.64:
  `leptons` section 3 and script "tracker-driven seeds"; GSF 12.34 (mode 11.44) and 6.62 (mode 6.12), 19 hits:
  `leptons` section 4; `allConversions` r 2.95, z -3.65, 18.96; r 3.83 (0.001); r 2.40 (generalTracks 511 and 1171, both of
  collision 14) and 41.28 (1886 and 1944, both of collision 26); three with fakes (r 7.47, 4.02, 6.71); 7 candidates;
  `conversions: 0`: `leptons` section 4. E_T > 20 GeV and H/E < 0.15 of `conversions`: the 2025 module
  dump (`conversions`, `ConvertedPhotonProducer`: `minSCEt = 20.0`, `maxHOverE = 0.15`). 11 GSF tracks, 2 of the
  signal, 6 of pileup (three of collision 18 at eta 0.39-0.40), 3 of none: `leptons` section 4, `ledger`.
- The electron of the B: made at r 0.32 cm, 10.95 GeV, seven photons of 0.67 to 2.02 GeV between r = 26.2 and 77.5 cm,
  8.86 GeV (81 %), five convert: `leptons` section 0 (`ledger`: `5 of them convert`). No track: `ledger` (`track
  (generalTracks): none`); the HLT track: `chapter_14_HLT.tex`, line 440.
- Seven low-pt electrons, two on the legs, none on the B electron: script "low-pt electrons"; above 1 GeV:
  `LowPtGsfElectronSeedProducer.cc`, line 332 (`MinPtThreshold = 1.0`).
- The ECAL: 7.39 GeV in 555 crystals (4.75, 2.64), 2.31 in 57, 2.22 in the supercluster, 5.08 in 498 (10 MeV each), 19
  above 50 MeV, largest 0.455, barrel flags `{1: 10}`: `leptons` section 3 (the lines after the table); 10.2 MeV: the
  arithmetic script. 9.5 counts, about 0.5 GeV (0.54 at the median 17.7 counts per GeV): `chapter_13_FED.tex`, lines
  177 and 275-277 (section 13_ecal).
- The electrons: 3, of 12.50 (supercluster 22.66), 6.30 (K- of pileup 18), 3.94 (no truth): `leptons` section 4.

### Step 4, yellow: the low-pt electrons of 2025 use models named for 2018 (release CMSSW_15_0_5)

- `lowPtGsfElectronSeeds_cfi.py`, lines 24-28: `RunII_Autumn18_LowPtElectrons_unbiased.root`,
  `RunII_Autumn18_LowPtElectrons_displaced_pt_eta_biased.root`, `ModelThresholds = thresholds("T")`; lines 35-57: the
  modifiers `fastSim`, `bParking`, `pp_on_AA`, `egamma_lowPt_exclusive`. `LowPtGsfElectronIDProducer.cc`, line 278:
  `LowPtElectrons_ID_2020Nov28.root`; `lowPtGsfElectronID_cfi.py`: modifiers `bParking`, `fastSim` only.
- The 2025 job: module dump (`lowPtGsfElectronSeeds` `ModelWeights` the two Autumn18 files, `ModelThresholds 3.05,
  2.42`; `lowPtGsfElectronID` `LowPtElectrons_ID_2020Nov28.root`).
- Our event: script "low-pt electrons".

### Step 4, red: the GSF tracks are given a time from the simulation (release CMSSW_15_0_5)

- IDENTICAL `electronGsfTracks`, `gsfTrackTimeValueMapProducer` (`TrackTimeValueMapProducer`): "The Phase-2
  comparison". `GsfElectronTracking_cff.py`, lines 36-43 (`trackTimeValueMapProducer.clone(trackSrc =
  'electronGsfTracks')`, `phase2_timing.toReplaceWith`).
- `trackTimeValueMapProducer_cfi.py`, lines 10-11 (`ConfigurableFlatResolutionModel`, `resolutionInNs = 0.030`);
  `TrackTimeValueMapProducer.cc`, line 1 (`// This producer assigns vertex times (with a specified resolution) to
  tracks.`), lines 211-213 (`std::normal_distribution<float>`), lines 229-238 (`tp.parentVertex()`, its `position()`, followed back through the earlier vertices of the same
  particle).
- No reader: the Phase-2 module dump has no module with an `InputTag` on `gsfTrackTimeValueMapProducer` (only the name
  in `logErrorHarvester`).

### Step 4, red: the conversions lose a bypass, and look for an ECAL endcap that is gone (release CMSSW_15_0_5)

- `allConversions_cfi.py`, line 58 (`bypassPreselGsf = cms.bool(True), #bypass preselection for gsf + X pairs`), lines
  65-66 (`phase2_hgcal.toModify( allConversions, bypassPreselGsf = False )`), line 12 (`scEndcapProducer`);
  `ConversionProducer.cc`, lines 515-531 (`preselected = preselectTrackPair(...) || (bypassPreselGsf_ && (left->algo()
  == gsf || right->algo() == gsf))`); the preselection: `preselectTrackPair` (Delta cot theta, the closest approach,
  its radius and z). The module dump: `allConversions` DIFFER only in `bypassPreselGsf`.
- Our pair: `leptons` section 4 (`vertex at r 2.95 cm ... GSF 6.62 GeV ...; GSF 12.34 GeV`).
- `photonCore_cfi.py`, lines 20-25 (`photonCoreHGC` takes the HGCAL superclusters).

### Moved, condensed or dropped from the V1 chapter

- Section removed: "Ledger and display" (`sec:18_ledger`, table `tab:18_ledger`). The energy statement is in B1
  ("No energy is added or removed"); the electron of the B and the conversion are in Step 4 (text, the plain-words box,
  the take-away); the muons in the Step 2 take-away; "The decision" (no lepton of ours found; BReg and BTag see no
  electron) is the last paragraph of Step 4; the displays stay in their steps (figures 18_muon, 18_brem, 18_ecal).
- Section removed: "Open problems for Phase-2" (`sec:18_phase2`), now red boxes: paragraph 1 (the muons identical, Run-2
  identification) -> Step 2 red 1; paragraph 2 (ME0, GE0) -> Step 2 red 2; paragraph 3 (alignment and calibration
  payloads) -> Step 1 red; paragraph 4 (barrel superclusters, H/E) -> Step 3 red 1; paragraph 5 (HGCAL superclusters)
  -> Step 3 red 2, in `sec:18_sc` (the label that `chapter_21_PFCand.tex`, line 528, must cite instead of
  `sec:18_phase2`); paragraph 6 (GSF time, conversions) -> Step 4 red 1 and 2.
- Condensed: B1 (the table `tab:18_glance` dropped; its content is in the take-aways); B2 (the dump described in the
  companion); the "What the step does" texts.
- Dropped as not re-verified here: "it crosses three pixel layers and the first strip layer without loss"; "four
  stations at radii from about 4 to 7.5 m", "8 or 12 layers of tubes", "0.9 < |eta| < 2.4" of the CSC; the "68
  entries of the two global tags"; "FEVTDEBUGHLT does not keep" the GSF time map; the `GsfElectronFittingSmoother` sentence of the Phase-2
  section (Phase-2 sets `MinNumberOfHitsHighEta = 5`, `HighEtaSwitch = 5.0`, `GsfElectronFittingSmoother_cfi.py`, lines 15-17: minor); the V1 open-problem
  date of `HcalPFCuts_2023_V1.0_mc` (5 April 2023).
- Labels removed: `sec:18_step1`, `sec:18_step2`, `sec:18_step3`, `sec:18_step4` (renamed `sec:18_chambers`,
  `sec:18_muons`, `sec:18_sc`, `sec:18_gsf`), `sec:18_ledger`, `sec:18_phase2`, `tab:18_glance`, `tab:18_ledger`. Kept:
  `ch:18_Lepton`, `fig:18_chain`, `fig:18_muon`, `fig:18_brem`, `fig:18_ecal`, `tab:18_muons`, `tab:18_sc`. No other
  chapter cited the removed labels except `sec:18_phase2` (chapter 21, line 528).
- New: the plain-words boxes (the chambers and other crossings; a tracker muon by numbers; the mustache and the phi
  window; seven circles instead of one), the yellow boxes (passed() in Python; the in-time flag; the BDT of 2014; the
  low-pt models of 2018), the segment matches, the tracker-driven seed decision, the HCAL thresholds of 2025.
- Pointers changed: `sec:15_phase2` (es_prefer_hcalHardcode) -> the red box of section 11_hcal; chapters 15, 16, 17 at
  chapter level only.
- Corrected against V1:
  - the zero suppression: "drops a crystal below about 0.33 GeV" -> "below 9.5 ADC counts, about 0.5 GeV in the
    barrel" (0.3325 GeV is the payload value; 9.5 counts at the median 17.7 counts per GeV are about 0.54 GeV, section
    13_ecal);
  - the first-hit phi window of the ECAL-driven seeds: V1 "-0.125 to +0.075 (energy dependent)" are `ePhiMin1`,
    `ePhiMax1`, overwritten when `dynamicPhiRoad = True`; the window is 0.23 wide below E_T = 5 GeV (-0.155 to +0.075),
    0.08 above 35 GeV (-0.054 to +0.026);
  - the TICL identification network of the default Phase-2 job: V1 cited `ticlv4/tf_models/energy_id_v0.pb`
    (`tracksterSelectionTf_cfi.py`, an ES module that is defined); the trackster producers run
    `ticlv4/onnx_models/energy_id_v0.onnx` with `TracksterInferenceByCNNv4` (`CLUE3DHighStep_cff.py`, lines 30-39);
  - the V1 companion called `conversions` "made with the photons, after particle flow"; it is the ECAL-seeded
    conversion finder (`ConvertedPhotonProducer`, superclusters above E_T = 20 GeV with H/E < 0.15), empty because no
    supercluster qualifies;
  - B1: "a b hadron decays to an electron or a muon and a neutrino about one time in five" -> the 11.3 % of B- -> e- nu X
    in Pythia (section 06_b);
  - the muons in the chambers: V1 "most were made far from the beam line, at r = 30 to 150 cm" -> twenty of the 28,
    at r = 33 to 148 cm (eight were made below r = 30 cm);
  - the conversions: V1 "two more pair an electron and a positron of one pileup collision (at r = 2.40 and 41.3 cm)"
    -> each pair comes from one pileup collision, collisions 14 and 26;
  - the HLT: "the HLT made no muon (hltIterL3Muons is empty)" -> its particle flow has no muon and no electron (table
    14_pf), and its tracking made a 5.0 GeV track of the electron of the B (chapter 14, line 440), which the offline
    tracking did not keep (chapter 16): stated, not explained.
- Not changed (outputs stay as they are): the legend of the page `brem`, `leptonPages_18_Lepton.py`, lines 227-228,
  "orange dashed: the photons, 7 of them" / "convert (open circles) before the ECAL", reads as if all seven convert;
  five do (the caption of figure 18_brem says so).
- Not verifiable here: whether our GSF+GSF conversion pair would pass the Phase-2 preselection (`preselectTrackPair`,
  not rerun); how the electron of the B would be reconstructed in Phase-2 (no Phase-2 job); why the offline tracking did
  not keep the 5.0 GeV track the HLT made (chapter 16 territory); the training samples of the 2014 BDT and of the
  Autumn18 low-pt models (only their dates and names are in the files).
