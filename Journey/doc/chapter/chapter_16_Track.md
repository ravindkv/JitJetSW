# [E0] Chapter 16, Track: technical companion

The technical companion of `doc/chapter/chapter_16_Track.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the file the chapter reads, and every number the chapter quotes with its source. All commands are
run from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`, `$J` is
`$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the
development branch), and a path below that starts with a package name (`RecoTracker/...`) is relative to it. `R` below
is `RecoTracker/IterativeTracking/python`.

What is new here and explained here: the offline iterative tracking of the RECO job (clusterizers, CPEs, seeding
layers and tracking regions, the cellular-automaton quadruplets of the offline job, mkFit, the Kalman fit, the
`TrackTfClassifier` network, the cluster masks, the jet-core, displaced and muon-seeded steps, the merging into
`generalTracks`), the association of clusters and tracks to the TrackingParticles (`tpClusterProducer`,
`quickTrackAssociatorByHits`), the trees `tkcl`, `trk`, `trkhit`, `tp` of `plugins/RecoDump.cc` (`doTracker`,
`doTracks`), and the scripts `16_Track/tracks_16_Track.py` and `16_Track/trackPages_16_Track.py`. Explained elsewhere
and only pointed to: the RECO job, `keepReco`, `recoDump_cfg.py`, `recoParams.py` and `recoCommon.py`: see
`chapter_15_CaloHit.md`; the pixel and strip digis: see `chapter_11_DIGI.md`; the HLT pixel tracks, the cellular
automaton and the regional tracking of the HLT: see `chapter_14_HLT.md` (Step 3). Chapters 17-29 point here for the
tracking.

History: the displaced iteration was added to the list of `keepReco` on 11 December 2026 for this chapter (chapter 15
re-run, its numbers unchanged, 866 RECO products instead of 856). The V1 version of this chapter (Constitution V1: a
ledger section and an "Open problems for Phase-2" section) is in the git history; what moved where is listed at the
end.

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>RAW2DIGI,L1Reco,RECO,RECOSIM (chapter 15)<br/>+ keepReco (python/recoKeep_cff.py)"] --> dump
  dump["cmsRun common/recoDump_cfg.py doTracker=1 doTracks=1<br/>RecoDump (plugins/RecoDump.cc)<br/>+ tpClusterProducer, quickTrackAssociatorByHits<br/>(SimTracker/TrackerHitAssociation, SimTracker/TrackAssociatorProducers)"] --> droot["out/dump_16_Track.root<br/>trees tkcl, trk, trkhit, tp"]
  cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> ptxt["out/params_16_Track.txt"]
  reco --> num["16_Track/tracks_16_Track.py (FWLite, common/recoCommon.py)"]
  droot --> num
  num --> ntxt["out/tracks_16_Track.txt<br/>out/ledger_16_Track.txt"]
  reco --> pages["16_Track/trackPages_16_Track.py (common/recoDisplay.py)"]
  droot --> pages
  pages --> pdf["out/track_16_Track.pdf (5 pages)<br/>track_16_Track_{clusters,followed,iterations,bjet,etaphi}_run1_event1.png"]
  reco --> next["chapters 17-29"]
```

No job of its own: the offline reconstruction is one `cmsRun` job, run in chapter 15 (its `cmsDriver.py` command and
configuration are in `chapter_15_CaloHit.md`). The tracking is the part `trackingGlobalReco` of `reconstruction_step`,
the iterations of `$R/iterativeTk_cff.py` in the order of `$R/iterativeTkConfig.py`. This chapter runs one `cmsRun`
analyzer job on the RECO file (`recoDump_cfg.py`: the dump and the two truth associations), one python script that
prints the module parameters as the job ran them (`recoParams.py`), and two FWLite scripts (the numbers, the pages).

### How to run

    ./16_Track/run_16_Track.sh

It takes `PU`, `BUNCHES`, `YEAR=2025`, `EVENT=1:1:1`, `PTHATMIN` and the conditions (`auto:phase1_2025_realistic`,
`Run3_2025`) from `common/jitjet_common.sh`; `RUN=0` or `ANALYZE=0` stop after the check of the input. Its input comes
through `jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root`.

### The scripts

| script | what | output |
|---|---|---|
| `common/recoDump_cfg.py` with `doTracker=1 doTracks=1` | runs `RecoDump` and, in the dump job, `tpClusterProducer` and `quickTrackAssociatorByHits` (defaults of the release) | `dump_16_Track.root`, `.log` |
| `common/recoParams.py <cfg> <module>...` | `dumpPython()` of each module after the era and the customisations | `params_16_Track.txt` |
| `16_Track/tracks_16_Track.py <reco> <dump> <ledger>` | the numbers of the four steps (sections 1-4) and the ledger file | `tracks_16_Track.txt`, `ledger_16_Track.txt` |
| `16_Track/trackPages_16_Track.py <reco> <dump> <pdf> <label>` | the five pages and their PNGs (`recoDisplay.Page`, `pdftoppm -cropbox`) | `track_16_Track.pdf`, `track_16_Track_<page>_run1_event1.png` |

The trees of the dump (`recoDump/`):

- `tkcl` (`doTracker`): one row per pixel and strip cluster: `detid`, `index`, `subdet` (1 PXB, 2 PXF, 3 TIB, 4 TID,
  5 TOB, 6 TEC), `layer`, `size`, `charge` (electrons for a pixel, ADC counts for a strip), the global position (pixel:
  the centre of charge; strip: the barycentre, at the middle of the strip), the TrackingParticle (`tp`, `tpbx`, `tpev`,
  `tppdg`; the first of the association), and `mask`: bit k set if the cluster mask of iteration k+1 of
  `lowPtQuadStep ... tobTecStep` hides it.
- `trk` (`doTracks`): one row per track of `generalTracks`: its TrackingParticle and the shared fraction.
- `trkhit`: the valid hits of these tracks: `detid`, `subdet`, `layer`, `dim`, `cluster`, the position, and `striplen`
  for a strip hit. The hits kept in the RECO file carry no position (it is transient, recomputed by the CPE when a track
  is refitted; FWLite has no geometry): the dump places each hit at the position of its cluster.
- `tp`: the charged TrackingParticles of crossing 0 with tracker hits: kinematics, production vertex, number of hits
  and layers, and the track associated to them (`trk`, `frac`).

`tracks_16_Track.py` gives a TrackingParticle its ancestry: the generator mothers up to the $b$ quark when it has a
`genParticle`, otherwise the Geant4 process of its parent vertex (14 conversion, 201 decay, 121 hadronic interaction)
and the parent TrackingParticle. "Trackable": the defaults of the TrackingParticle selector of the tracking validation
(`CommonTools/RecoAlgos/python/trackingParticleRefSelector_cfi.py`, lines 3-20: charged, `ptMin 0.9`, `tip 3.5`,
`lip 30`, rapidity within 2.4; the script cuts on `|eta| < 2.4`).

## Step 1: clusters and hits

```mermaid
flowchart LR
  raw["rawDataCollector"] --> pd["siPixelDigis<br/>SiPixelRawToDigi<br/>EventFilter/SiPixelRawToDigi"]
  raw --> sd["siStripDigis<br/>SiStripRawToDigiModule<br/>EventFilter/SiStripRawToDigi"]
  pd --> pcp["siPixelClustersPreSplitting<br/>SiPixelClusterProducer<br/>RecoLocalTracker/SiPixelClusterizer"]
  pcp --> pcs["siPixelClusters<br/>JetCoreClusterSplitter<br/>RecoLocalTracker/SubCollectionProducers"]
  jets["ak4CaloJetsForTrkPreSplitting (FastjetJetProducer)<br/>jetsForCoreTrackingPreSplitting (CandPtrSelector)"] --> pcs
  pcs --> prh["siPixelRecHits<br/>SiPixelRecHitConverter, PixelCPEGeneric<br/>RecoLocalTracker/SiPixelRecHits"]
  sd --> sc["siStripClusters<br/>SiStripClusterizer, ThreeThresholdAlgorithm<br/>RecoLocalTracker/SiStripClusterizer"]
  sc --> srh["siStripMatchedRecHits<br/>SiStripRecHitConverter, StripCPEfromTrackAngle<br/>RecoLocalTracker/SiStripRecHitConverter"]
  pcs --> tpc["tpClusterProducer (dump job)<br/>ClusterTPAssociationProducer<br/>SimTracker/TrackerHitAssociation"]
  sc --> tpc
```

### The commands

    F=$CMSSW_RELEASE_BASE/src/RecoLocalTracker/SiPixelClusterizer/python/SiPixelClusterizer_cfi.py
    sed -n 8,34p $F      # phase1Pixel: ChannelThreshold 10, SeedThreshold 1000, ClusterThreshold 4000, _L1 2000;
                         # run3_common: gains 1, ClusterThreshold_L1 4000; run3_SiPixel_2025: ClusterThreshold_L1 2000 (30-34)
    sed -n 36,49p $F     # phase2_tracker: "Need these until phase2 pixel templates are used", no gain calibration, # FIXME
    sed -n 41,46p $CMSSW_RELEASE_BASE/src/SimGeneral/MixingModule/python/SiPixelSimParameters_cfi.py   # 1600/2000 e (Run 3)
    sed -n 36,38p $CMSSW_RELEASE_BASE/src/SimGeneral/MixingModule/python/SiPixelSimParameters_cfi.py   # UseReweighting = True
    sed -n 7,16p $CMSSW_RELEASE_BASE/src/RecoLocalTracker/SiStripClusterizer/python/DefaultClusterizer_cff.py
    sed -n 8,11p  $CMSSW_RELEASE_BASE/src/RecoLocalTracker/SiStripClusterizer/src/SiStripApvShotCleaner.cc   # 128 strips, 64
    sed -n 38p $CMSSW_RELEASE_BASE/src/Geometry/TrackerCommonData/data/tibmodpar.xml   # StereoAngle 5.729578*deg = 0.1 rad
    cat -n $CMSSW_RELEASE_BASE/src/RecoLocalTracker/SubCollectionProducers/python/jetCoreClusterSplitter_cfi.py
    sed -n 174,195p $CMSSW_RELEASE_BASE/src/RecoLocalTracker/SubCollectionProducers/src/JetCoreClusterSplitter.cc
    sed -n 221,241p $CMSSW_RELEASE_BASE/src/$R/InitialStepPreSplitting_cff.py    # the Run-3 splitter and its jets
    sed -n 325,336p $CMSSW_RELEASE_BASE/src/$R/InitialStepPreSplitting_cff.py    # splitClustersInPhase2Pixel: 12000, -0.21

### Our analysis code

The cluster charge per pixel layer (the worked example and the yellow box of the step) and the calorimeter jets that
the splitting and the jet-core iteration look at (FWLite on the RECO file and the dump):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 16_Track/out/dump_16_Track.root <<'EOF'
    import sys, math
    sys.path.insert(0, 'common')
    import recoCommon as rc
    reco, dump = sys.argv[1:3]
    # the charge of the pixel clusters of in-time particles above 1 GeV made within 2 mm of the beam line, per layer,
    # scaled to a crossing at right angles (barrel: x sin(theta), disks: x |cos(theta)|, theta seen from the production point)
    tps = {p['idx']: p for p in rc.tree_rows(dump, 'tp')}
    q = {}
    for c in rc.tree_rows(dump, 'tkcl'):
        if c['subdet'] > 2 or c['tp'] < 0 or c['tpbx'] != 0: continue
        p = tps.get(c['tp'])
        if p is None or p['pt'] < 1.0 or math.hypot(p['vx'], p['vy']) > 0.2: continue
        r, dz = math.hypot(c['x'] - p['vx'], c['y'] - p['vy']), c['z'] - p['vz']
        q.setdefault(('PXB' if c['subdet'] == 1 else 'PXF') + str(c['layer']), []).append(
            c['charge'] * (r if c['subdet'] == 1 else abs(dz)) / math.hypot(r, dz))
    print('median pixel cluster charge at right angles [electrons]:')
    for k, v in sorted(q.items()): print('   %s %6d  (%d clusters)' % (k, sorted(v)[len(v) // 2], len(v)))
    e1 = math.sqrt(1.08) * 26000  # JetCoreClusterSplitter.cc, line 192, at right angles (z/rho = 0)
    print('the splitter: one particle %.0f, tries a split above 2 x that = %.0f' % (e1, 2 * e1))
    # the calorimeter jets of the cluster splitting (> 200 GeV) and of the jet-core iteration (> 100 GeV, |eta| < 2.5)
    ev = rc.Event(reco)  # keep it alive while its products are used
    for lab in ('ak4CaloJetsForTrkPreSplitting', 'ak4CaloJetsForTrk'):
        js = [j for j in ev.get('vector<reco::CaloJet>', lab) if abs(j.eta()) < 2.5]
        j = max(js, key=lambda j: j.pt())
        print('%s: %d jets with |eta| < 2.5, the hardest %.1f GeV at eta %.2f; above 100 GeV: %d' % (
            lab, len(js), j.pt(), j.eta(), sum(1 for x in js if x.pt() > 100)))
    EOF

prints

```
median pixel cluster charge at right angles [electrons]:
   PXB1  10734  (407 clusters)
   PXB2  16605  (235 clusters)
   PXB3  20491  (182 clusters)
   PXB4  21129  (134 clusters)
   PXF1  18977  (200 clusters)
   PXF2  18575  (233 clusters)
   PXF3  19093  (242 clusters)
the splitter: one particle 27020, tries a split above 2 x that = 54040
ak4CaloJetsForTrkPreSplitting: 20 jets with |eta| < 2.5, the hardest 64.3 GeV at eta -1.58; above 100 GeV: 0
ak4CaloJetsForTrk: 20 jets with |eta| < 2.5, the hardest 64.3 GeV at eta -1.58; above 100 GeV: 0
```

## Step 2: one iteration, from seed to track

```mermaid
flowchart LR
  bs["offlineBeamSpot"] --> reg["initialStepTrackingRegions<br/>GlobalTrackingRegionFromBeamSpotEDProducer<br/>RecoTracker/TkTrackingRegions"]
  lay["initialStepSeedLayers<br/>SeedingLayersEDProducer<br/>RecoTracker/TkSeedingLayers"] --> dbl
  reg --> dbl["initialStepHitDoublets<br/>HitPairEDProducer (asks trackerClusterCheck)<br/>RecoTracker/TkHitPairs"]
  dbl --> quad["initialStepHitQuadruplets<br/>CAHitQuadrupletEDProducer<br/>RecoTracker/PixelSeeding"]
  quad --> seeds["initialStepSeeds<br/>SeedCreatorFromRegionConsecutiveHitsTripletOnlyEDProducer<br/>RecoTracker/TkSeedGenerator"]
  seeds --> mk["initialStepTrackCandidatesMkFit<br/>MkFitProducer (+ MkFitSeedConverter, MkFitSiPixel/SiStripHitConverter)<br/>RecoTracker/MkFit"]
  mk --> conv["initialStepTrackCandidates<br/>MkFitOutputConverter<br/>RecoTracker/MkFit"]
  conv --> fit["initialStepTracks<br/>TrackProducer, FlexibleKFFittingSmoother<br/>RecoTracker/TrackProducer"]
  fit --> pv["firstStepPrimaryVertices<br/>RecoChargedRefCandidatePrimaryVertexSorter"]
  fit --> cls["initialStep<br/>TrackTfClassifier (trackSelectionTf)<br/>RecoTracker/FinalTrackSelectors"]
  pv --> cls
```

### The commands

    sed -n 20,95p $CMSSW_RELEASE_BASE/src/$R/InitialStep_cff.py      # layers, region (0.5 GeV, 0.02 cm, 4 sigma), CA cuts
    sed -n 251p   $CMSSW_RELEASE_BASE/src/$R/InitialStep_cff.py      # the mkFit configuration file
    python3 -c "import json,os; d=json.load(open(os.environ['CMSSW_RELEASE_BASE']+'/external/'+os.environ['SCRAM_ARCH']+'/data/RecoTracker/MkFit/data/mkfit-phase1-initialStep.json')); print(d['m_params']['maxCandsPerSeed'])"   # 5
    sed -n 350,362p $CMSSW_RELEASE_BASE/src/$R/InitialStep_cff.py    # trackdnn: TrackTfClassifier, qualityCutDictionary.InitialStep
    sed -n 1,16p  $CMSSW_RELEASE_BASE/src/$R/dnnQualityCuts.py      # InitialStep -0.35, 0.1, 0.28 (line 4)
    sed -n 48,97p $CMSSW_RELEASE_BASE/src/RecoTracker/FinalTrackSelectors/plugins/TrackTfClassifier.cc   # 29 inputs + the algorithm
    sed -n 1,16p  $CMSSW_RELEASE_BASE/src/RecoTracker/FinalTrackSelectors/python/trackSelectionTf_cfi.py
    cat -n $CMSSW_RELEASE_BASE/src/RecoTracker/TkSeedGenerator/python/trackerClusterCheck_cfi.py | sed -n 1,9p
    sed -n 30,40p $CMSSW_RELEASE_BASE/src/RecoTracker/TkSeedGenerator/src/ClusterChecker.cc    # the default cut string
    sed -n 87,97p $CMSSW_RELEASE_BASE/src/RecoTracker/TkHitPairs/plugins/HitPairEDProducer.cc  # putEmpty if the check fails
    sed -n 176,186p 16_Track/out/params_16_Track.txt                                           # clusterCheck of initialStepHitDoublets

### Our analysis code

None new for this step: the numbers are section 2 of `tracks_16_Track.txt` (the seeds by layer combination, the DNN
scores, the followed track with its hits), and figure 16.3 is page `followed` of `trackPages_16_Track.py`. The
worked example of the sagitta is arithmetic on those numbers (`numbers`, Step 2).

## Step 3: the iterations and the merged collection

```mermaid
flowchart LR
  it0["initialStep ... tobTecStep<br/>(10 iterations, iterativeTkConfig.py)"] --> rm["<it>Clusters<br/>TrackClusterRemover<br/>RecoLocalTracker/SubCollectionProducers"]
  rm --> it0
  cc["chargeCut2069Clusters<br/>ClusterChargeMasker<br/>RecoLocalTracker/SubCollectionProducers"] --> it0
  jc["jetsForCoreTrackingBarrel/Endcap (CandPtrSelector)<br/>jetCoreRegionalStepSeedsBarrel: DeepCoreSeedGenerator<br/>RecoTracker/TkSeedGenerator"] --> egt
  it0 --> egt["earlyGeneralTracks<br/>TrackCollectionMerger<br/>RecoTracker/FinalTrackSelectors"]
  egt --> v0["displacedRegionalStepSeedingV0Candidates (V0Producer)<br/>displacedRegionalStepSeedingVertices<br/>(DisplacedRegionSeedingVertexProducer)"]
  v0 --> disp["displacedRegionalStepSeeds (SeedCombiner)<br/>... displacedRegionalStepTracks"]
  mu["muonSeededSeedsInOut/OutIn (MuonReSeeder ...)<br/>muonSeededTracksInOut/OutIn<br/>RecoTracker/SpecialSeedGenerators"] --> pre
  egt --> pre["preDuplicateMergingGeneralTracks<br/>TrackCollectionMerger"]
  disp --> pre
  pre --> dup["duplicateTrackCandidates<br/>DuplicateTrackMerger (GBRForest MVADuplicate)"]
  dup --> mdt["mergedDuplicateTracks (TrackProducer)<br/>duplicateTrackClassifier (TrackCutClassifier)"]
  mdt --> gt["generalTracks<br/>DuplicateListMerger<br/>RecoTracker/FinalTrackSelectors"]
  pre --> gt
```

### The commands

    sed -n 38,72p   $CMSSW_RELEASE_BASE/src/$R/iterativeTkConfig.py   # the iteration lists (Phase-1 38-54, Phase-2 56-72)
    sed -n 122,128p $CMSSW_RELEASE_BASE/src/$R/iterativeTkConfig.py   # the cluster remover: maxChi2 9, highPurity
    sed -n 18,36p   $CMSSW_RELEASE_BASE/src/$R/MixedTripletStep_cff.py  # chargeCut2069Clusters, SiStripClusterChargeCutTight
    cat -n $CMSSW_RELEASE_BASE/src/RecoLocalTracker/SiStripClusterizer/python/SiStripClusterChargeCut_cfi.py | sed -n 15,17p
    sed -n 10,21p   $CMSSW_RELEASE_BASE/src/DataFormats/SiStripCluster/interface/SiStripClusterTools.h  # 1/0.029, 1/0.047 cm
    sed -n 10,20p   $CMSSW_RELEASE_BASE/src/$R/JetCoreRegionalStep_cff.py   # jetsForCoreTracking, Barrel 1.4, Endcap 2.5
    sed -n 125,136p $CMSSW_RELEASE_BASE/src/$R/JetCoreRegionalStep_cff.py   # DeepCore (barrel), doublets (endcap)
    sed -n 54,90p   $CMSSW_RELEASE_BASE/src/$R/DisplacedRegionalStep_cff.py # V0 candidates, minRadius 2.0, regions
    sed -n 514,653p 16_Track/out/params_16_Track.txt                       # the merging modules
    F=$CMSSW_RELEASE_BASE/src/RecoTracker/FinalTrackSelectors/plugins
    sed -n 56,67p $F/TrackCollectionMerger.cc       # shareFrac 0.19 (60), minQuality loose (66)
    sed -n 136,154p $F/DuplicateTrackMerger.cc      # minBDTG -0.1 (140), forestLabel MVADuplicate (152)
    sed -n 183,193p $F/DuplicateTrackMerger.cc      # the forest from the global tag (GBRWrapperRcd)
    sed -n 476,495p $F/DuplicateTrackMerger.cc      # the nine inputs and the cut

### Our analysis code

None new for this step: section 3 of `tracks_16_Track.txt` (iterations, masks, charge cut, merging, `originalAlgo`)
and page `iterations` of `trackPages_16_Track.py` (figure 16.4, from the PDF page 3).

## Step 4: the tracks of our jets and the truth

```mermaid
flowchart LR
  gt["generalTracks<br/>DuplicateListMerger"] --> qa["quickTrackAssociatorByHits (dump job)<br/>QuickTrackAssociatorByHitsProducer<br/>SimTracker/TrackAssociatorProducers"]
  tpc["tpClusterProducer<br/>ClusterTPAssociationProducer"] --> qa
  tp["mix:MergedTrackTruth<br/>TrackingParticles (chapter 11)"] --> qa
  qa --> dump["RecoDump: trees trk, trkhit, tp<br/>plugins/RecoDump.cc"]
  dump --> num["tracks_16_Track.py section 4<br/>ledger_16_Track.txt"]
  gen["ak4GenJets, genParticles"] --> num
```

### The commands

    cat -n $CMSSW_RELEASE_BASE/src/SimTracker/TrackAssociatorProducers/python/quickTrackAssociatorByHits_cfi.py
    sed -n 311,324p $CMSSW_RELEASE_BASE/src/SimTracker/TrackAssociatorProducers/plugins/QuickTrackAssociatorByHitsImpl.cc
    cat -n $CMSSW_RELEASE_BASE/src/CommonTools/RecoAlgos/python/trackingParticleRefSelector_cfi.py
    sed -n 360,430p $CMSSW_RELEASE_BASE/src/$R/InitialStep_cff.py   # Phase-2 MultiTrackSelector, |eta| < 4.1 (417-418)
    sed -n 25,39p $CMSSW_RELEASE_BASE/src/RecoTracker/TkSeedingLayers/python/PixelLayerQuadruplets_cfi.py
    sed -n 50,64p $CMSSW_RELEASE_BASE/src/Geometry/TrackerCommonData/data/PhaseII/Tracker_DD4hep_compatible_IT711_2023_05/pixelStructureTopology.xml
    grep -n '"T35"\|"D110"\|IT711' $CMSSW_RELEASE_BASE/src/Configuration/Geometry/python/dictRun4Geometry.py | head

### Our analysis code

The eight trackable signal particles of the $b$ jet and their tracks (table 16.3; `tracks_16_Track.txt`, section 4,
lists the seven displaced ones, this adds the prompt $\pi^+$ and the sums):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 16_Track/out/dump_16_Track.root <<'EOF'
    import sys, math, ROOT
    sys.path.insert(0, 'common')
    import recoCommon as rc
    reco, dump = sys.argv[1:3]
    ev = rc.Event(reco)  # keep it alive while its products are used
    jb = rc.signal_jets(ev)['b']
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    bs = ev.get('reco::BeamSpot', 'offlineBeamSpot').position()
    HP = ROOT.reco.TrackBase.qualityByName('highPurity')
    vx, vy = 0.0277, -0.0169  # the signal collision (tracks_16_Track.txt, line 2)
    rows = []
    for p in rc.tree_rows(dump, 'tp'):  # trackable: the defaults of trackingParticleRefSelector_cfi.py
        if p['ev'] != 0 or p['bx'] != 0 or rc.dr(p['eta'], p['phi'], jb.eta(), jb.phi()) >= 0.4: continue
        if not (p['pt'] > 0.9 and abs(p['eta']) < 2.4 and math.hypot(p['vx'], p['vy']) < 3.5 and abs(p['vz']) < 30.): continue
        rows.append((p['pt'], p['pdg'], math.hypot(p['vx'] - vx, p['vy'] - vy), gt[p['trk']] if p['trk'] >= 0 else None))
    print('the trackable signal particles of the b jet: pt, pdg, r from the collision -> track')
    for pt, pdg, r, t in sorted(rows, key=lambda x: -x[0]):
        s = 'no track' if t is None else 'track pt %.2f, dxy %+.4f +- %.4f cm (%+.1f sigma), %s%s' % (
            t.pt(), t.dxy(bs), t.dxyError(), t.dxy(bs) / t.dxyError(), ROOT.reco.TrackBase.algoName(t.originalAlgo()),
            ', HP' if t.quality(HP) else '')
        print('   pt %6.2f pdg %5d r %.3f cm -> %s' % (pt, pdg, r, s))
    print('   sum: %d particles %.1f GeV, %d tracks %.1f GeV' % (len(rows), sum(x[0] for x in rows),
          sum(1 for x in rows if x[3]), sum(x[3].pt() for x in rows if x[3])))
    EOF

prints

```
the trackable signal particles of the b jet: pt, pdg, r from the collision -> track
   pt  13.31 pdg   211 r 0.317 cm -> track pt 13.21, dxy -0.0022 +- 0.0019 cm (-1.2 sigma), initialStep, HP
   pt  11.87 pdg    11 r 2.983 cm -> track pt 11.34, dxy -0.0024 +- 0.0035 cm (-0.7 sigma), highPtTripletStep, HP
   pt  11.00 pdg  -211 r 0.317 cm -> track pt 11.05, dxy -0.0096 +- 0.0022 cm (-4.4 sigma), lowPtQuadStep, HP
   pt   6.85 pdg  -211 r 3.289 cm -> track pt 6.96, dxy +0.0479 +- 0.0046 cm (+10.5 sigma), highPtTripletStep, HP
   pt   5.86 pdg   -11 r 2.983 cm -> track pt 3.64, dxy -0.0694 +- 0.0074 cm (-9.3 sigma), lowPtTripletStep, HP
   pt   4.95 pdg    11 r 0.313 cm -> no track
   pt   2.14 pdg   211 r 0.000 cm -> track pt 2.09, dxy +0.0016 +- 0.0048 cm (+0.3 sigma), initialStep, HP
   pt   1.11 pdg   211 r 3.289 cm -> no track
   sum: 8 particles 57.1 GeV, 6 tracks 48.3 GeV
```

The tracks of `generalTracks` in the cone of the $b$ jet ($\Delta R<0.4$ in the track direction, as the ledger), by
quality, with the fakes (no TrackingParticle in `trk`) and their impact parameter (the yellow box of the step):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 16_Track/out/dump_16_Track.root <<'EOF'
    import sys, ROOT
    sys.path.insert(0, 'common')
    import recoCommon as rc
    reco, dump = sys.argv[1:3]
    ev = rc.Event(reco)  # keep it alive while its products are used
    jb = rc.signal_jets(ev)['b']
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    bs = ev.get('reco::BeamSpot', 'offlineBeamSpot').position()
    HP = ROOT.reco.TrackBase.qualityByName('highPurity')
    fake = {r['idx']: r['tp'] < 0 for r in rc.tree_rows(dump, 'trk')}
    cone = [i for i in range(gt.size()) if rc.dr(gt[i].eta(), gt[i].phi(), jb.eta(), jb.phi()) < 0.4]
    for hp in (True, False):
        sel = [i for i in cone if bool(gt[i].quality(HP)) == hp]
        f = [i for i in sel if fake[i]]
        print('%s tracks in the b-jet cone: %d, fakes %d; fakes with |dxy| > 3 sigma: %d %s' % (
            'highPurity' if hp else 'not highPurity', len(sel), len(f),
            sum(1 for i in f if abs(gt[i].dxy(bs)) > 3 * gt[i].dxyError()),
            ['pt %.2f dxy/sigma %+.1f' % (gt[i].pt(), gt[i].dxy(bs) / gt[i].dxyError()) for i in f]))
    EOF

prints

```
highPurity tracks in the b-jet cone: 29, fakes 1; fakes with |dxy| > 3 sigma: 1 ['pt 0.67 dxy/sigma -7.3']
not highPurity tracks in the b-jet cone: 4, fakes 1; fakes with |dxy| > 3 sigma: 1 ['pt 0.51 dxy/sigma -52.0']
```

## The output file

The chapter writes no event file; it reads `15_CaloHit/out/step7_RECO_15_CaloHit.root` (56.6 MB for one event).
The products it uses, with the compressed size for our event (for the small collections the size is mostly the
overhead of the branch):

| product (type, label) | step | what it is | kB |
|---|---|---|---|
| `SiPixelClusteredmNewDetSetVector siPixelClusters`, `SiStripClusteredmNewDetSetVector siStripClusters` | 1 | the 17 844 pixel and 100 455 strip clusters | 256.5; 1107.0 |
| `SiPixelRecHitedmNewDetSetVector siPixelRecHits`; `siStripMatchedRecHits`: `rphiRecHit`, `stereoRecHit`, `matchedRecHit`, `...Unmatched` | 1 | the hits | 42.8; 138.9, 54.2, 126.6, 97.6 + 12.7 |
| `vector<reco::CaloJet> ak4CaloJetsForTrkPreSplitting`, `ak4CaloJetsForTrk` | 1, 3 | the calorimeter jets of the splitting and of the jet core | 6.5, 6.5 |
| `vector<TrajectorySeed> initialStepSeeds`, `vector<TrackCandidate> initialStepTrackCandidates` | 2 | 1133 seeds, 529 candidates | 109.6; 138.7 |
| `vector<reco::Track> initialStepTracks` (+ extras, hits); `initialStep:MVAValues`, `:QualityMasks` | 2 | 524 tracks and their DNN score and qualities | 54.0 + 288.6 + 44.1; 2.0, 0.3 |
| `<it>Seeds`, `<it>TrackCandidates`, `<it>Tracks`, `<it>` of the other iterations | 3 | as above, per iteration | (not listed) |
| `...ContainerMask <it>Clusters` (pixel, strip) | 3 | the masks seen by each iteration | 2.4-3.3; 6.3-15.0 |
| `vector<TrajectorySeed> displacedRegionalStepSeeds`, `displacedRegionalStepTracks` (+ extras, hits) | 3 | 10 804 seeds, 129 tracks | 929.3; 14.2 + 53.9 + 6.1 |
| `vector<reco::Track> jetCoreRegionalStepTracks`, `muonSeededTracksInOut` | 3 | 0 and 2 tracks | 0.3; 0.6 |
| `vector<reco::Track> earlyGeneralTracks`, `preDuplicateMergingGeneralTracks` (+ extras, hits) | 3 | 1985 and 2000 tracks | 193.5 + 952.0 + 137.0; 195.3 + 958.0 + 137.8 |
| `vector<TrackCandidate> duplicateTrackCandidates:candidates`, `mergedDuplicateTracks` | 3 | 67 pairs, 66 merged tracks | 12.7; 7.6 + 38.6 + 6.2 |
| `vector<reco::Track> generalTracks` (+ extras, hits; `MVAValues`) | 3, 4 | the 1957 tracks of the event | 191.1 + 949.3 + 138.2; 6.7 |
| `vector<TrackingParticle> mix:MergedTrackTruth` (and `TrackingVertex`) | 4 | the truth of the 995 collisions | 18638.9; 4734.9 |
| `reco::BeamSpot offlineBeamSpot` | 2, 4 | the beam spot | 0.4 |

The sizes, and the rows of the trees of the dump:

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 16_Track/out/dump_16_Track.root <<'EOF'
    import sys, os, ROOT
    reco, dump = sys.argv[1:3]
    tf = ROOT.TFile.Open(reco); t = tf.Get('Events')  # keep the file open while the tree is read
    want = ('siPixelClusters_', 'siStripClusters_', 'siPixelRecHits_', 'siStripMatchedRecHits_', 'initialStep',
            'ContainerMask', 'jetCoreRegionalStepTracks_', 'displacedRegionalStep', 'muonSeededTracksInOut_',
            'earlyGeneralTracks_', 'preDuplicateMergingGeneralTracks_', 'duplicateTrackCandidates_', 'mergedDuplicateTracks_',
            'generalTracks_', 'ak4CaloJetsForTrk', 'offlineBeamSpot_', 'MergedTrackTruth')
    rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches()
            if any(w in b.GetName() for w in want)]
    print('%s: %d bytes on disk; %d products of the chapter, %.1f kB' % (os.path.basename(reco), os.path.getsize(reco),
          len(rows), sum(r[0] for r in rows)))
    for kb, n in sorted(rows, reverse=True): print('  %8.1f kB  %s' % (kb, n))
    fd = ROOT.TFile.Open(dump)
    print('%s: %d bytes;' % (os.path.basename(dump), os.path.getsize(dump)), ', '.join(
        '%s %d rows' % (n, fd.Get('recoDump/' + n).GetEntries()) for n in ('tkcl', 'trk', 'trkhit', 'tp')))
    EOF

prints (head)

```
step7_RECO_15_CaloHit.root: 56568151 bytes on disk; 78 products of the chapter, 30996.7 kB
   18638.9 kB  TrackingParticles_mix_MergedTrackTruth_DIGI.
    4734.9 kB  TrackingVertexs_mix_MergedTrackTruth_DIGI.
    1107.0 kB  SiStripClusteredmNewDetSetVector_siStripClusters__RECO.
     958.0 kB  recoTrackExtras_preDuplicateMergingGeneralTracks__RECO.
     952.0 kB  recoTrackExtras_earlyGeneralTracks__RECO.
     949.3 kB  recoTrackExtras_generalTracks__RECO.
     929.3 kB  TrajectorySeeds_displacedRegionalStepSeeds__RECO.
     288.6 kB  recoTrackExtras_initialStepTracks__RECO.
     256.5 kB  SiPixelClusteredmNewDetSetVector_siPixelClusters__RECO.
     195.3 kB  recoTracks_preDuplicateMergingGeneralTracks__RECO.
     193.5 kB  recoTracks_earlyGeneralTracks__RECO.
     191.1 kB  recoTracks_generalTracks__RECO.
   ...
dump_16_Track.root: 2880581 bytes; tkcl 118299 rows, trk 1957 rows, trkhit 22602 rows, tp 5060 rows
```

## The numbers

Every number of `chapter_16_Track.tex`, by section, with its source. `tracks` is `16_Track/out/tracks_16_Track.txt`
(its sections 1-4), `ledger` is `16_Track/out/ledger_16_Track.txt`, `params` is `16_Track/out/params_16_Track.txt`
(with its line numbers); "script A", "script B" are the blocks of Step 1 and Step 4 above, "the comparison" and
"the conditions" the blocks of "How the red boxes were checked" below.

### What this chapter is about, From the previous chapter

- Pixels of 100 x 150 µm²: `chapter_11_DIGI.tex`, line 211; 3.8 T: `sec:10_field`.
- $118\,299$ clusters: `tracks`, section 1 (`all`).
- 995 collisions, 16 crossings -12 to +3, 64 in the signal crossing: Rule H, chapters 8 and 11.
- $b$ jet $\eta=-1.589$, $\phi=-2.084$, $p_T=117.8$ GeV; $\bar b$ jet $\eta=-3.746$, 115.9 GeV: `tracks`, lines 3-4.
- Figure 16.1: 1957 tracks of `generalTracks`: `tracks`, section 3.
- 2251 pixel tracks, three collisions, 270 `hltMergedTracks`: `tracks`, section 3 (`hltPixelTracks`,
  `hltMergedTracks`, kept in the file) and `chapter_14_HLT.tex`, Step 3; 65 collisions = 64 + the signal.

### Step 1: clusters and hits

- 1600 electrons, 2000 in layer 1: `SimGeneral/MixingModule/python/SiPixelSimParameters_cfi.py`, lines 43-46, applied
  by `run3_common` (line 133); `sec:11_pixel`.
- The hardest calorimeter jet in the tracker, 64.3 GeV (20 jets with $|\eta|<2.5$, none above 100 GeV): script A.
- Stereo angle 0.1 rad: `Geometry/TrackerCommonData/data/tibmodpar.xml`, line 38 (`5.729578*deg`).
- Strips of 9 to 20 cm: the strip lengths of the followed track, `tracks`, section 2 (8.8 to 20.5 cm).
- `SeedThreshold` 1000, `ChannelThreshold` 10, `ClusterThreshold` 4000, `ClusterThreshold_L1` 2000, 135 e/ADC: `params`,
  lines 3-27; `SiPixelClusterizer_cfi.py`, lines 8-17 (phase1Pixel), 22-28 (run3_common: gains 1, `_L1` 4000), 30-34
  (`run3_SiPixel_2025`: 2000, with the quoted comment).
- Strips 2, 3, 5, `MaxSequentialBad` 1, `RemoveApvShots`: `params`, lines 60-81; `DefaultClusterizer_cff.py`, lines
  7-16. APV shot: `SiStripApvShotCleaner.cc`, lines 8-11 (`stripsPerApv(128)`, `stripsForMedian(64)`), 44-47 (more than
  64 digis in an APV), 86-97 (`subtractCM` for those APVs).
- Table 16.1, the shares 4 % (4663), 51 % (60 481), 22 % (25 858), 23 % (27 297) of 118 299; 25 612 out-of-time
  clusters in the strips (5464 + 2830 + 5051 + 12 267); 2680 clusters in the $b$ jet, 409 of the signal; median sizes;
  hits 17 844, 69 118, 31 337, 78 323: `tracks`, section 1. The HLT 17 842 and 99 265: `chapter_14_HLT.tex`, Step 3.
- Figure 16.2: $|\Delta\phi|<0.3$, $z=3.11$ cm: `trackPages_16_Track.py`, page `clusters`; the signal collision at
  $z=3.112$: `tracks`, line 2.
- The worked example: 10 734 (407 clusters), 16 605, 20 491, 21 129 and 18 575-19 093 electrons: script A; 24 000
  electrons in 285 $\mu$m: `chapter_11_DIGI.tex`, lines 229-230; `UseReweighting`: `SiPixelSimParameters_cfi.py`, line
  38; the template tag: the conditions (`SiPixel2DTemplateDBObjectRcd numerator`).
- Take-away: one in 25 (4663 / 118 299 = 3.9 %), half, a fifth, a fifth: as above; "some 10 700": script A.

### Step 1, yellow: the cluster splitter expects more charge than the 2025 pixels give (release CMSSW_15_0_5)

- `RecoLocalTracker/SubCollectionProducers/python/jetCoreClusterSplitter_cfi.py`: line 10 `chargeFractionMin = 2.0`,
  line 16 `centralMIPCharge = 26000`, lines 18-21 `expSizeXDeltaPerTanAlpha = 0.0`, `expSizeYAtNormalIncidence`,
  `tanLorentzAngle = 0.0 # doesn't really matter if expSizeXDeltaPerTanAlpha == 0`, `tanLorentzAngleBarrelLayer1`.
- `src/JetCoreClusterSplitter.cc`, line 174 (`pt() > ptMin_`, 200 GeV: `params`, lines 29-50), line 192
  (`expCharge = sqrt(1.08 + jetZOverRho^2) * centralMIPCharge_`), lines 193-194 (split only if `charge > expCharge *
  chargeFracMin_` and larger than expected). At right angles: 2 x sqrt(1.08) x 26 000 = 54 040 (script A).
- No Run-3 modifier: `grep -n centralMIPCharge` over `RecoTracker/IterativeTracking/python/*.py` and
  `RecoLocalTracker/SubCollectionProducers/python/*.py` finds only the cfi (line 16) and the Phase-2 block of
  `InitialStepPreSplitting_cff.py` (line 326); the Run-3 `siPixelClusters` is the clone of lines 236-241, which sets
  only the inputs.
- Phase-2: `InitialStepPreSplitting_cff.py`, lines 325-336 (`splitClustersInPhase2Pixel.toModify`, `centralMIPCharge =
  12000`, `tanLorentzAngle = -0.21`, `expSizeXDeltaPerTanAlpha = 5.2`).
- "About five particles in layer 1, about three elsewhere": 54 040 / 10 734 = 5.0; / 16 605 = 3.3, / 21 129 = 2.6, /
  18 575 = 2.9 (script A). The splitter did not act: no jet above 200 GeV (script A).

### Step 1, red: the Phase-2 hits come from a perfect tracker (release CMSSW_15_0_5, conddb)

- The tags of the two global tags (`autoCond.py`, line 107 `phase1_2025_realistic` = `150X_mcRun3_2025_realistic_v1`,
  line 111 `phase2_realistic` = `150X_mcRun4_realistic_v1`): the conditions, first part.
- 43 600 x 21 zeros, 20 292 modules, median $\sqrt{xx}$ 3.1 µm (PXB) to 15.5 µm (TID), 0.07 for 26 400
  entries, inserted 2020-08-25: the conditions, second part.
- No gain calibration: `SiPixelClusterizer_cfi.py`, lines 36-49 (`# Need these until phase2 pixel templates are used`,
  `payloadType = 'None', # do not run gain calibration`, `# FIXME` on line 39).

### Step 2: one iteration, from seed to track

- $p_T>0.5$ GeV, 0.02 cm, 4 sigma: `params`, lines 161-174; `InitialStep_cff.py`, lines 32-38. Seven layer
  combinations: `params` (`initialStepSeedLayers`), `tracks`, section 2. 1.2 mrad, 0.2, 200 at 0.7 GeV, 50 at 2 GeV:
  `params`, lines 192-225; `InitialStep_cff.py`, lines 68-79.
- Five candidates per seed: `mkfit-phase1-initialStep.json`, `m_params.maxCandsPerSeed` (Step 2 commands);
  `buildingRoutine cloneEngine`: `params`.
- 29 numbers and the algorithm: `TrackTfClassifier.cc`, lines 48-49 (the tensors `{bsize_, 29}` and `{bsize_, 1}`),
  60-97. Cuts -0.35, 0.1, 0.28: `params`, lines 319-332; `dnnQualityCuts.py`, line 4.
- 1133, 529, 524, 516, 493, 485; median score 0.988; seeds by layers 365, 225, 294: `tracks`, section 2.
- The followed track: $p_T=13.21\pm0.20$, $\eta=-1.544$, $\phi=-2.081$, +1; seed BPix1+BPix2+BPix3+FPix1_neg; 16 strip
  hits (3 TIB, 4 TID, 9 TEC); $\chi^2$ 28.88/32; 0 missing; $\pi^+$ 13.31 GeV; 100 % shared; produced at $r=0.320$ cm;
  $d_{xy}=-0.0022\pm0.0019$ cm (22 µm): `tracks`, section 2 and section 4 (the decay chain `213 <- 421 <- 10421 <- -521
  <- 5`).
- The worked example: $R = 13.21/(0.3\times3.8) = 11.59$ m; the first hit PXB1 $r=2.84$ cm, the last TEC7 at $z=-227.19$
  cm (`tracks`, section 2); the track crosses the beam line at $z = 0.404 + 2.686 = 3.09$ cm (beam spot $z$, `tracks`
  line 2, plus $d_z$ to the beam spot, section 2); $r = (227.19 + 3.09)/\sinh(1.544) = 230.28/2.2348 = 103.0$ cm;
  $L = 1.002$ m; $s = 1.002^2/(8\times11.59) = 1.08$ cm; $0.20/13.21 = 1.51$ %; $0.0151\times10.8$ mm = 0.16 mm.
- Take-away: as above.

### Step 2, yellow: the check against crowded events is off, and its cut would stop our event (release CMSSW_15_0_5)

- 21 `HitPairEDProducer` modules in our job, all with `clusterCheck` `trackerClusterCheck` or
  `trackerClusterCheckPreSplitting`, both with `doClusterCheck False` and the default cut: the comparison (2025 lines);
  the jet-core barrel seeds are a `DeepCoreSeedGenerator`, the muon-seeded ones a `MuonReSeeder` (no pairs).
  `initialStepHitDoublets`: `params`, line 179. The default `clusterCheck`: `HitPairEDProducer.cc`, line 517.
- `HitPairEDProducer.cc`, lines 93-97 (`if (!clusterCheckOk) { ... putEmpty ...; return; }`).
- `trackerClusterCheck_cfi.py`, lines 6-8 (quoted); `ClusterChecker.cc`, lines 38-39 (the cut).
- 5000 + 0.1 x 100 455 = 15 045.5 against 17 844 pixel clusters (`tracks`, section 1; the strip clusters are
  69 118 + 31 337 = 100 455).

### Step 2, red: no mkFit and no neural network (release CMSSW_15_0_5)

- `Configuration/Eras/python/Era_Phase2_cff.py`, line 23: `Run3_noMkFit.copyAndExclude([phase1Pixel, trackingPhase1,
  seedingDeepCore, displacedRegionalTracking, ctpps_2022, dd4hep])`; `Era_Run3_noMkFit_cff.py`, line 6:
  `Run3.copyAndExclude([trackingMkFitProd]), trackdnn_CKF`; `ModifierChain_trackingMkFitProd_cff.py`, lines 12-20;
  `Era_Run2_2017_cff.py`, line 33.
- Five iterations with mkFit (initial, highPtTriplet, detachedQuad, detachedTriplet, pixelLess; the sixth
  `MkFitProducer` is the pre-splitting copy of the initial step), 13 `TrackTfClassifier` with the four models
  `trackSelectionTf`, `_CKF`, `PLess`, `DisplacedRegional`; Phase-2: 0 and 0, 9 `MultiTrackSelector`,
  `CkfTrackCandidateMaker`: the comparison.
- `trackSelectionTf_cfi.py`, lines 4, 8, 12 (`MkFit_Run3_12_5_0_pre5.pb`, `MkFitPixelLessOnly_...`,
  `MkFitDisplacedRegionalOnly_...`); `trackSelectionTf_CKF_cfi.py`, line 5 (`CKF_Run3_12_5_0_pre5.pb`).
- `InitialStep_cff.py`, line 364 `# For LowPU and Phase2PU140`, lines 384-430 (`chi2n_par` 2.0, 1.4, 1.2 on lines
  391, 404, 419); the comparison prints them.
- `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py`, lines 474-493 (`_trackingMkFitPhase2`,
  `PU = []`, `trackingMkFitCommon,trackingMkFitInitialStep`).

### Step 3: the iterations and the merged collection

- $\chi^2<9$, high purity: `iterativeTkConfig.py`, lines 122-128 (`_trackClusterRemoverBase`).
- 0.15 GeV, 1.5 cm, 6 cm and the other columns of table 16.2: `params` (the tracking regions) and the comparison (2025
  lines); the displaced row: `DisplacedRegionalStep_cff.py`, lines 79-86 and 250-258 (0.6 GeV, 1.0 cm).
- 1945 ADC counts per cm: `SiStripClusterChargeCut_cfi.py`, line 16; `MixedTripletStep_cff.py`, lines 20-35;
  `ClusterChargeMasker.cc`, lines 93-95; the thickness 0.029 cm: `SiStripClusterTools.h`, line 21. 1945 x 0.029 =
  56.4; 110 counts: `chapter_11_DIGI.tex`, lines 351-352.
- 100 GeV, 2.5, 1.4: `JetCoreRegionalStep_cff.py`, lines 13-16; lines 129 and 134; `params` (`jetsForCoreTracking`).
- 2 cm: `DisplacedRegionalStep_cff.py`, line 72 (`minRadius = 2.0`); the V0 candidates lines 57-70.
- 19 %: `params`, lines 514-546 (`shareFrac 0.19`); `TrackCollectionMerger.cc`, line 60.
- Table 16.2, 4267 / 2167 / 1752, 18 048 and 122, the masks 12.6 %, 37.1 %, 21.3 %, the charge cut 8684 (16 %, 14 %,
  2 %, 1 %), 64.3 GeV at -1.58, 129 / 16 / 14, 15 kept, 2 / 0, the merging 2167 / 1985 / 2000 / 1957, 67, 66, 43, 1696
  and the `originalAlgo` counts: `tracks`, section 3. 20 jets with $|\eta|<2.5$: script A. 182 = 2167 - 1985.
- Take-away: "seven in ten": 498 + 444 + 257 = 1199 of 1696 high-purity tracks (`originalAlgo` of the first three
  iterations), 71 %.

### Step 3, yellow: duplicates are merged by a decision tree of 2013 (release CMSSW_15_0_5, conddb)

- `RecoTracker/FinalTrackSelectors/plugins/DuplicateTrackMerger.cc`: line 140 (`minBDTG` -0.1, also `params`, lines
  571-595), lines 152-153 (`forestLabel` "MVADuplicate", `GBRForestFileName` ""), lines 187-192 (`useForestFromDB_`,
  `esConsumes<GBRForest, GBRWrapperRcd>`), lines 480-489 (the nine inputs: `ddsz`, `ddxy`, `dphi`, `dlambda`,
  `dqoverp`, `d3dr`, `d3dz`, `outer_nMissingInner`, `inner_nMissingOuter`), line 493 (the cut). The configuration:
  `MergeTrackCollections_cff.py`, lines 14-19.
- `GBRForest_MVADuplicate_v0_offline` in both global tags, one IOV inserted 2013-05-13: the conditions. Phase-1 pixel
  detector from 2017: `Era_Run2_2017_cff.py` (the era of 2017 is the first with `phase1Pixel`).
- 67 pairs, 2000 -> 1957: `tracks`, section 3.

### Step 3, red: six iterations, every seed in the pixels (release CMSSW_15_0_5)

- `iterativeTkConfig.py`, lines 56-63 (`_iterations_trackingPhase2PU140_VS`), line 65 (`vectorHits` adds
  `PixelLessStep`), line 69; the comparison: the Phase-2 tracking regions are the six iterations (and the electron
  seeds), the largest `originRadius` 0.9 cm.
- `DetachedQuadStep_cff.py`, lines 37-41 (Phase-2: `ptMin 0.45`, `originRadius 0.9`, `nSigmaZ 5`); `TobTecStep_cff.py`,
  line 162 (`originRadius = 6.0`).
- The $K^0_S$ at $r=3.289$ cm and its $\pi^-$ found by `highPtTripletStep`: `tracks`, section 4; script B.

### Step 3, red: higher seed thresholds, and no file says why (release CMSSW_15_0_5)

- The lines quoted in the box, all in `$R`: `InitialStep_cff.py` 38, 44; `HighPtTripletStep_cff.py` 67, 71;
  `LowPtQuadStep_cff.py` 31, 36; `LowPtTripletStep_cff.py` 65-66; `DetachedQuadStep_cff.py` 31, 37-41; the comparison
  prints the values of both jobs (`PixelPairStep` 0.6 in both).
- `MuonSeededStep_cff.py`, line 37 (`MaxChi2 = 80.0, ## was 30 ## TO BE TUNED`), line 44 (Phase-2 400); the comparison
  (80.0, 400.0).

### Step 3, red: nothing for the dense core of a jet (release CMSSW_15_0_5)

- The 18 modules with "jet" in their name for the splitting and the jet core in our job (2 calorimeter-jet producers, 3
  selections, 13 of the jet-core step), and only `ak4CaloJetsForTrk` in Phase-2: the comparison.
- `Era_Phase2_cff.py`, line 23; `InitialStepPreSplitting_cff.py`, line 316; `iterativeTkConfig.py`, lines 71-72
  (`jetCoreInPhase2`); `upgradeWorkflowComponents.py`, lines 2145-2166 (`_JetCore`, `splitClustersInPhase2Pixel,
  jetCoreInPhase2`).
- `earlyGeneralTracks_cfi.py`, lines 84-100 (Phase-2 `TrackListMerger`, `jetCoreRegionalStepTracks` on line 90); the
  comparison: 7 inputs, `jetCoreRegionalStepTracks` not scheduled. `plugins/TrackListMerger.cc`, lines 372-377
  (`LogWarning ... "TrackCollection ... not found"`, an empty collection instead).
- 200 collisions per crossing: `Configuration/PyReleaseValidation/python/relval_steps.py`, line 4617
  (`AVE_200_BX_25ns`).

### Step 4: the tracks of our jets and the truth

- More than 75 %: `quickTrackAssociatorByHits_cfi.py`, lines 4-9 (`Cut_RecoToSim 0.75`, `SimToRecoDenominator 'reco'`,
  `Quality_SimToReco 0.5`, `Purity_SimToReco 0.75`); `QuickTrackAssociatorByHitsImpl.cc`, lines 241 (`quality >
  cutRecoToSim_`) and 311-324 (with the denominator `reco` the quality is the purity, and both cuts apply, so the
  stricter 0.75 decides). The dump job uses the defaults (`test/common/recoDump_cfg.py`, lines 83-86).
- Trackable: `trackingParticleRefSelector_cfi.py`, lines 3-20.
- 133 (124), 1537 (1440), 0, 287 (132); 26 duplicates; 37 / 31 / 30, by $p_T$ 7 of 7, 6 of 10, 18 of 20; the four
  missed; 323 / 290: `tracks`, section 4.
- 39 particles, 71.8 GeV; 8 trackable, 57.1 GeV; 6 found, 48.3 GeV: `tracks`, section 4, and `ledger`, section 1;
  table 16.3: script B and `tracks`, section 4 (the decay chains). Seven of the eight more than 100 µm from the
  collision: `tracks`, section 4 ("produced more than 100 um ... 7"). 0.31 cm; 1.2 and 4.4 sigma; 17.7 GeV photon at
  2.98 cm; $K^0_S$ of 8.0 GeV at 3.29 cm: `tracks`, section 4.
- Plain words: 4.95, 1.11, 3.64 and 5.86 GeV: table 16.3; 29 tracks, 66.1 GeV; 8 (50.0), 20 (15.4), 1 (0.7):
  `tracks`, section 4, and `ledger`; two in three = 20 of 29; three quarters = 50.0 / 66.1 = 76 %; 200 tracks with
  $|\eta|>2.5$, the most forward 2.93: `tracks`, last line.
- Take-away: 84 % = 31/37, 90 % = 290/323 (89.8 %).

### Step 4, yellow: generalTracks is not a high-purity collection (release CMSSW_15_0_5)

- `minQuality = 'loose'`: `params`, lines 514-546 (`earlyGeneralTracks`), and 548-569
  (`preDuplicateMergingGeneralTracks`); default: `TrackCollectionMerger.cc`, line 66. `generalTracks` keeps them:
  `DuplicateListMerger` (`params`, lines 639-653) has no quality cut.
- 1957 - 1696 = 261 not of high purity; 287 - 132 = 155 fakes among them; 287 / 1957 = 14.7 %; 132 / 1696 = 7.8 %:
  `tracks`, sections 3 and 4.
- In the cone of the $b$ jet: 29 high-purity tracks (1 fake, as the ledger) and 4 more that are not, one of them a fake
  of 0.51 GeV with $d_{xy}/\sigma = -52.0$: the script of Step 4 (second block).

### Step 4, red: tracks up to |eta| = 4, but the forward seeding is provisional (release CMSSW_15_0_5)

- 12 disks: `pixelStructureTopology.xml` of `Tracker_DD4hep_compatible_IT711_2023_05`, lines 52-63; that tracker is
  `T35` (`dictRun4Geometry.py`, lines 351-369) and `Run4D110` is `("O9","T35","C18","M14","F8","I17")` (line 1553);
  `defaultPhase2ConditionsEra_cff.py`, line 5 (`DEFAULT_VERSION = "Run4D110"`).
- $|\eta|<4.1$: `InitialStep_cff.py`, lines 417-418; the comparison (`initialStepSelector initialStep ... -4.1..4.1`).
- The quadruplets up to disk 8: `PixelLayerQuadruplets_cfi.py`, lines 25-33; the comment line 34; lines 35-38 commented
  out; the comparison (17 lists, the last `FPix5_neg+FPix6_neg+FPix7_neg+FPix8_neg`).
- $\eta=-3.75$ (`tracks`, line 4), $3.75 + 0.4 = 4.15$.

### How the red boxes were checked (release CMSSW_15_0_5, conddb)

The Phase-2 era is built on top of the Run-3 one (`Era_Phase2_cff.py`, line 23), so the lines that modify a parameter
do not tell what a job runs. The red boxes of this chapter therefore compare two complete configurations module by
module: the configuration of our 2025 RECO job (`15_CaloHit/step7_RECO_15_CaloHit_cfg.py`, written by `cmsDriver.py`
in chapter 15) and the default Phase-2 RECO configuration, built in python from the same standard sequences that
`cmsDriver.py -s RAW2DIGI,RECO,RECOSIM` loads, with the era `Phase2C17I13M9` and the geometry `ExtendedRun4D110` of the
default Phase-2 version `Run4D110` (`Configuration/Geometry/python/defaultPhase2ConditionsEra_cff.py`, line 5;
`upgradeWorkflowComponents.py`, lines 3171-3177). No `cmsDriver.py` and no `cmsRun`: the configurations are only built.
The scheduled modules are those of the paths and end paths with their tasks. (V1 wrote the two configurations with
`cmsDriver.py ... --no_exec` and `edmConfigDump`; both ways give the modules of the reconstruction, the python build
leaves out the output module and the conditions.) Then every line of the release quoted in a box was read in
`$CMSSW_RELEASE_BASE/src`, and the payloads of the global tags were listed and dumped with `conddb` (the Phase-2 tag
`150X_mcRun4_realistic_v1`, `autoCond.py` line 111). Chapter 17 (Vertex) uses the same method.

The comparison (both configurations, one python process each):

    for cfg in 15_CaloHit/step7_RECO_15_CaloHit_cfg.py phase2; do
    python3 - $cfg <<'EOF'
    # The tracking of a RECO configuration, for the red boxes of chapter 16: argument = a cfg file, or 'phase2' (the
    # default Phase-2 RECO, built from the standard sequences with the era Phase2C17I13M9 and the geometry Run4D110).
    # One configuration per python process: the eras of two processes cannot be mixed.
    import sys, importlib.util
    import FWCore.ParameterSet.Config as cms
    arg = sys.argv[1]
    if arg == 'phase2':
        from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
        P = cms.Process('RECO', Phase2C17I13M9)
        for f in ('Services_cff', 'MagneticField_cff', 'RawToDigi_cff', 'Reconstruction_cff', 'RecoSim_cff'):
            P.load('Configuration.StandardSequences.' + f)
        P.load('Configuration.Geometry.GeometryExtendedRun4D110Reco_cff')
        P.p1, P.p2, P.p3 = cms.Path(P.RawToDigi), cms.Path(P.reconstruction), cms.Path(P.recosim)
        tag = 'Phase-2'
    else:
        sys.argv = [arg]
        spec = importlib.util.spec_from_file_location('cfg', arg)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        P, tag = mod.process, '2025'
    S = set()  # the modules the job runs: those of its paths and end paths, with their tasks
    for p in list(P.paths_().values()) + list(P.endpaths_().values()):
        S |= set(p.moduleNames())
    S = sorted(n for n in S if hasattr(P, n) and hasattr(getattr(P, n), 'type_'))
    typ = lambda n: getattr(P, n).type_()
    of = lambda t: [n for n in S if typ(n) == t]
    print(tag, ': %d modules scheduled' % len(S))
    egt = P.earlyGeneralTracks
    inputs = [str(x) for x in (egt.trackProducers if hasattr(egt, 'trackProducers') else egt.TrackProducers)]
    print(tag, ': earlyGeneralTracks %s, %d inputs, not scheduled: %s' % (typ('earlyGeneralTracks'), len(inputs),
          [x for x in inputs if x not in S]))
    print(tag, ': siPixelClusters %s; initialStepTrackCandidates %s' % (typ('siPixelClusters'), typ('initialStepTrackCandidates')))
    print(tag, ': TrackTfClassifier %d %s' % (len(of('TrackTfClassifier')),
          sorted(set(getattr(P, n).mva.tfDnnLabel.value() for n in of('TrackTfClassifier')))))
    print(tag, ': MkFitProducer %d %s' % (len(of('MkFitProducer')), of('MkFitProducer')))
    print(tag, ': MultiTrackSelector %d; ClusterChargeMasker %s' % (len(of('MultiTrackSelector')), of('ClusterChargeMasker')))
    if 'initialStepSelector' in S:
        for ps in P.initialStepSelector.trackSelectors:
            print(tag, ':   initialStepSelector %-16s chi2n_par %.1f eta %s..%s' % (ps.name.value(), ps.chi2n_par.value(),
                  ps.min_eta.value() if hasattr(ps, 'min_eta') else '-', ps.max_eta.value() if hasattr(ps, 'max_eta') else '-'))
    print(tag, ': jet modules of the tracking:', [n for n in S if 'CaloJetsForTrk' in n or 'jetsForCore' in n or 'jetCore' in n])
    hp = of('HitPairEDProducer')
    print(tag, ': HitPairEDProducer %d, their clusterCheck: %s' % (len(hp), sorted(set(getattr(P, n).clusterCheck.value() for n in hp))))
    for c in ('trackerClusterCheck', 'trackerClusterCheckPreSplitting'):
        if hasattr(P, c): print(tag, ': %s doClusterCheck %s cut "%s"' % (c, getattr(P, c).doClusterCheck.value(), getattr(P, c).cut.value()))
    print(tag, ': duplicateTrackCandidates forestLabel', P.duplicateTrackCandidates.forestLabel.value())
    print(tag, ': muon-seeded in-out MaxChi2', P.muonSeededMeasurementEstimatorForInOut.MaxChi2.value())
    for n in S:  # the tracking regions of the iterations: minimum pt and distance allowed from the beam line
        r = getattr(getattr(P, n), 'RegionPSet', None)
        if r is not None and hasattr(r, 'ptMin') and 'TrackingRegions' in n:
            print(tag, ':   %-45s ptMin %-5s originRadius %s' % (n, r.ptMin.value(), r.originRadius.value() if hasattr(r, 'originRadius') else '-'))
    print(tag, ': initialStepSeedLayers %d lists, the last: %s' % (len(P.initialStepSeedLayers.layerList), P.initialStepSeedLayers.layerList[-1]))
    EOF
    done

prints

```
2025 : 793 modules scheduled
2025 : earlyGeneralTracks TrackCollectionMerger, 11 inputs, not scheduled: []
2025 : siPixelClusters JetCoreClusterSplitter; initialStepTrackCandidates MkFitOutputConverter
2025 : TrackTfClassifier 13 ['trackSelectionTf', 'trackSelectionTfDisplacedRegional', 'trackSelectionTfPLess', 'trackSelectionTf_CKF']
2025 : MkFitProducer 6 ['detachedQuadStepTrackCandidatesMkFit', 'detachedTripletStepTrackCandidatesMkFit', 'highPtTripletStepTrackCandidatesMkFit', 'initialStepTrackCandidatesMkFit', 'initialStepTrackCandidatesMkFitPreSplitting', 'pixelLessStepTrackCandidatesMkFit']
2025 : MultiTrackSelector 1; ClusterChargeMasker ['chargeCut2069Clusters']
2025 : jet modules of the tracking: ['ak4CaloJetsForTrk', 'ak4CaloJetsForTrkPreSplitting', 'jetCoreRegionalStep', 'jetCoreRegionalStepBarrel', 'jetCoreRegionalStepBarrelTrackCandidates', 'jetCoreRegionalStepBarrelTracks', 'jetCoreRegionalStepEndcap', 'jetCoreRegionalStepEndcapHitDoublets', 'jetCoreRegionalStepEndcapTrackCandidates', 'jetCoreRegionalStepEndcapTrackingRegions', 'jetCoreRegionalStepEndcapTracks', 'jetCoreRegionalStepSeedLayers', 'jetCoreRegionalStepSeedsBarrel', 'jetCoreRegionalStepSeedsEndcap', 'jetCoreRegionalStepTracks', 'jetsForCoreTrackingBarrel', 'jetsForCoreTrackingEndcap', 'jetsForCoreTrackingPreSplitting']
2025 : HitPairEDProducer 21, their clusterCheck: ['trackerClusterCheck', 'trackerClusterCheckPreSplitting']
2025 : trackerClusterCheck doClusterCheck False cut "strip < 400000 && pixel < 40000 && (strip < 50000 + 10*pixel) && (pixel < 5000 + 0.1*strip)"
2025 : trackerClusterCheckPreSplitting doClusterCheck False cut "strip < 400000 && pixel < 40000 && (strip < 50000 + 10*pixel) && (pixel < 5000 + 0.1*strip)"
2025 : duplicateTrackCandidates forestLabel MVADuplicate
2025 : muon-seeded in-out MaxChi2 80.0
2025 :   detachedQuadStepTrackingRegions               ptMin 0.3   originRadius 1.5
2025 :   detachedTripletStepTrackingRegions            ptMin 0.25  originRadius 1.5
2025 :   displacedRegionalStepFarTrackingRegions       ptMin 0.6   originRadius 1.0
2025 :   displacedRegionalStepNearTrackingRegions      ptMin 0.6   originRadius 1.0
2025 :   highPtTripletStepTrackingRegions              ptMin 0.55  originRadius 0.02
2025 :   initialStepTrackingRegions                    ptMin 0.5   originRadius 0.02
2025 :   initialStepTrackingRegionsPreSplitting        ptMin 0.5   originRadius 0.02
2025 :   jetCoreRegionalStepEndcapTrackingRegions      ptMin 10    originRadius 0.2
2025 :   lowPtQuadStepTrackingRegions                  ptMin 0.15  originRadius 0.02
2025 :   lowPtTripletStepTrackingRegions               ptMin 0.2   originRadius 0.02
2025 :   mixedTripletStepTrackingRegionsA              ptMin 0.4   originRadius 1.5
2025 :   mixedTripletStepTrackingRegionsB              ptMin 0.6   originRadius 1.5
2025 :   pixelLessStepTrackingRegions                  ptMin 0.4   originRadius 1.0
2025 :   pixelPairElectronTrackingRegions              ptMin 1.0   originRadius 0.015
2025 :   pixelPairStepTrackingRegions                  ptMin 0.6   originRadius 0.015
2025 :   pixelPairStepTrackingRegionsSeedLayersB       ptMin 0.6   originRadius 0.015
2025 :   stripPairElectronTrackingRegions              ptMin 1.0   originRadius 0.4
2025 :   tobTecStepTrackingRegionsPair                 ptMin 0.6   originRadius 6.0
2025 :   tobTecStepTrackingRegionsTripl                ptMin 0.55  originRadius 3.5
2025 :   tripletElectronTrackingRegions                ptMin 1.0   originRadius 0.02
2025 : initialStepSeedLayers 7 lists, the last: BPix1+FPix1_neg+FPix2_neg+FPix3_neg
Phase-2 : 687 modules scheduled
Phase-2 : earlyGeneralTracks TrackListMerger, 7 inputs, not scheduled: ['jetCoreRegionalStepTracks']
Phase-2 : siPixelClusters SiPixelClusterProducer; initialStepTrackCandidates CkfTrackCandidateMaker
Phase-2 : TrackTfClassifier 0 []
Phase-2 : MkFitProducer 0 []
Phase-2 : MultiTrackSelector 9; ClusterChargeMasker []
Phase-2 :   initialStepSelector initialStepLoose chi2n_par 2.0 eta -9999.0..9999.0
Phase-2 :   initialStepSelector initialStepTight chi2n_par 1.4 eta -9999.0..9999.0
Phase-2 :   initialStepSelector initialStep      chi2n_par 1.2 eta -4.1..4.1
Phase-2 : jet modules of the tracking: ['ak4CaloJetsForTrk']
Phase-2 : HitPairEDProducer 7, their clusterCheck: ['trackerClusterCheck']
Phase-2 : trackerClusterCheck doClusterCheck False cut "strip < 400000 && pixel < 40000 && (strip < 50000 + 10*pixel) && (pixel < 5000 + 0.1*strip)"
Phase-2 : trackerClusterCheckPreSplitting doClusterCheck False cut "strip < 400000 && pixel < 40000 && (strip < 50000 + 10*pixel) && (pixel < 5000 + 0.1*strip)"
Phase-2 : duplicateTrackCandidates forestLabel MVADuplicate
Phase-2 : muon-seeded in-out MaxChi2 400.0
Phase-2 :   detachedQuadStepTrackingRegions               ptMin 0.45  originRadius 0.9
Phase-2 :   highPtTripletStepTrackingRegions              ptMin 0.7   originRadius 0.02
Phase-2 :   initialStepTrackingRegions                    ptMin 0.6   originRadius 0.03
Phase-2 :   lowPtQuadStepTrackingRegions                  ptMin 0.35  originRadius 0.025
Phase-2 :   lowPtTripletStepTrackingRegions               ptMin 0.4   originRadius 0.02
Phase-2 :   pixelPairStepTrackingRegions                  ptMin 0.6   originRadius 0.015
Phase-2 :   tripletElectronTrackingRegions                ptMin 1.0   originRadius 0.02
Phase-2 : initialStepSeedLayers 17 lists, the last: FPix5_neg+FPix6_neg+FPix7_neg+FPix8_neg
```

The conditions (`conddb` reads the conditions database through Frontier; a few minutes, most of it in the three
dumps):

    D=$(mktemp -d)
    for gt in 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1; do
      echo "== $gt"; conddb list $gt 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '{print $1, $2, $3}' |
        grep -E '^(TrackerAlignmentRcd|TrackerAlignmentErrorExtendedRcd|TrackerSurfaceDeformationRcd|SiPhase2OuterTrackerLorentzAngleRcd|SiPixel2DTemplateDBObjectRcd|GBRWrapperRcd MVADuplicate)'
    done
    for tag in GBRForest_MVADuplicate_v0_offline TrackerAlignmentErrorsExtended_Upgrade2026_T33_design_v1 \
               SiPhase2OuterTrackerLorentzAngle_v0_mc TrackerAlignmentExtendedErrors_Run3MC_2023_rereco_v2; do
      echo "== $tag"; conddb list $tag 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk 'NF >= 5 && $1 ~ /^[0-9]+$/ {print "   since", $1, "inserted", $2, $3, "payload", $4, $5}'
    done
    conddb dump 7bf45d8d215665865998d5e4b7ccc3d210380c36 > $D/apeP2.xml 2>/dev/null   # Phase-2 alignment errors
    conddb dump 8f8ed0a2ed220b5789ea80b594e15bb3261e70a4 > $D/ape2025.xml 2>/dev/null # 2025 alignment errors
    conddb dump 4ce629607e5fc7a7c5e6eb93306a654a41228773 > $D/laP2.xml 2>/dev/null    # Phase-2 outer-tracker Lorentz angle
    python3 - $D <<'EOF'
    import sys, re, math, collections
    d = sys.argv[1]
    def errors(f):  # AlignmentErrorsExtended: per module 21 numbers (the 6x6 symmetric matrix, cm^2) and its DetId
        return [([float(x) for x in re.findall(r'<item>([-0-9.e+]+)</item>', body)], int(raw)) for body, raw in re.findall(
            r'<m-Parameters>\s*<count>21</count>(.*?)</m-Parameters>\s*<m-rawId>(\d+)</m-rawId>', open(f).read(), re.S)]
    p2 = errors(d + '/apeP2.xml')
    print('Phase-2 alignment errors: %d modules x 21, non-zero numbers: %d' % (len(p2), sum(1 for v, _ in p2 for x in v if x)))
    r3 = errors(d + '/ape2025.xml')
    sub = collections.defaultdict(list)
    for v, raw in r3: sub[(raw >> 25) & 7].append(v[0])
    med = lambda l: sorted(l)[len(l) // 2]
    print('2025 alignment errors: %d modules, median sqrt(xx) %.1f um; by part:' % (len(r3), 1e4 * math.sqrt(med([v[0] for v, _ in r3]))),
          ', '.join('%s %.1f' % ({1: 'PXB', 2: 'PXF', 3: 'TIB', 4: 'TID', 5: 'TOB', 6: 'TEC'}[s], 1e4 * math.sqrt(med(l))) for s, l in sorted(sub.items())))
    la = re.findall(r'<second>([-0-9.e+]+)</second>', open(d + '/laP2.xml').read())
    print('Phase-2 outer-tracker Lorentz angle: %d entries, values %s' % (len(la), dict(collections.Counter(la))))
    EOF
    rm -r $D

prints

```
== 150X_mcRun3_2025_realistic_v1
GBRWrapperRcd MVADuplicate GBRForest_MVADuplicate_v0_offline
SiPixel2DTemplateDBObjectRcd denominator SiPixel2DTemplateDBObject_phase1_EoR3_HV800_Tr2000_bugfix_den
SiPixel2DTemplateDBObjectRcd numerator SiPixel2DTemplateDBObject_phase1_EoR3_HV800_Tr2000_bugfix4_num
TrackerAlignmentErrorExtendedRcd - TrackerAlignmentExtendedErrors_Run3MC_2023_rereco_v2
TrackerAlignmentRcd - TrackerAlignment_Run3MC_2025_EOY_v1
TrackerSurfaceDeformationRcd - TrackerAlignmentSurfaceDeformations_2025_EOY_v1
== 150X_mcRun4_realistic_v1
GBRWrapperRcd MVADuplicate GBRForest_MVADuplicate_v0_offline
SiPhase2OuterTrackerLorentzAngleRcd - SiPhase2OuterTrackerLorentzAngle_v0_mc
TrackerAlignmentErrorExtendedRcd - TrackerAlignmentErrorsExtended_Upgrade2026_T33_design_v1
TrackerAlignmentRcd - TrackerAlignment_Upgrade2026_T33_design_v1
TrackerSurfaceDeformationRcd - TrackerSurfaceDeformations_Upgrade2026_Zero
== GBRForest_MVADuplicate_v0_offline
   since 1 inserted 2013-05-13 13:59:10 payload af46be0cfc930da267f3c32d1be75b0e8fdac86c GBRForest
== TrackerAlignmentErrorsExtended_Upgrade2026_T33_design_v1
   since 1 inserted 2024-09-12 15:34:11 payload 7bf45d8d215665865998d5e4b7ccc3d210380c36 AlignmentErrorsExtended
== SiPhase2OuterTrackerLorentzAngle_v0_mc
   since 1 inserted 2020-08-25 10:58:32 payload 4ce629607e5fc7a7c5e6eb93306a654a41228773 SiPhase2OuterTrackerLorentzAngle
== TrackerAlignmentExtendedErrors_Run3MC_2023_rereco_v2
   since 1 inserted 2024-06-06 21:01:10 payload 8f8ed0a2ed220b5789ea80b594e15bb3261e70a4 AlignmentErrorsExtended
Phase-2 alignment errors: 43600 modules x 21, non-zero numbers: 0
2025 alignment errors: 20292 modules, median sqrt(xx) 9.0 um; by part: PXB 3.1, PXF 4.0, TIB 5.9, TID 15.5, TOB 7.9, TEC 11.7
Phase-2 outer-tracker Lorentz angle: 26400 entries, values {'7.000000030e-02': 26400}
```

### Moved, condensed or dropped from the V1 chapter

- **Section "Ledger and display" (B4) removed** (the chapter is [E0]): the ledger table (`tab:16_ledger`, the charged
  $p_T$ of the two jets in the truth and in tracks) is now table 16.3 (`tab:16_bjet`, the eight trackable particles of
  the $b$ jet with the sums) and the plain-words box "Our $b$ jet in tracks" of Step 4, with the composition of the
  cone; the $\bar b$ row (all zero) is a sentence of that box. "What was found" was a repetition of the steps and is
  gone (its numbers are in the take-aways). The display (`fig:16_etaphi`) is in Step 4.
- **Section "Open problems for Phase-2" (B5, `sec:16_phase2`) removed**, each problem now a box in the step it
  concerns:
  - "Six iterations instead of eleven, and every seed is made in the pixels" -> Step 3, red "six iterations, every
    seed in the pixels"; its last part, the 12 disks and $|\eta|<4.1$, -> Step 4, red "tracks up to |eta| = 4, but the
    forward seeding is provisional".
  - "Higher thresholds, and no protection against a crowded event" -> split: the thresholds and the muon-seeded window
    -> Step 3, red "higher seed thresholds, and no file says why"; the cluster check -> Step 2, yellow (it is off in
    2025 as well, and the box now computes that its cut would stop our event). The V1 remark that the cut "still
    counts strip clusters, which the Phase-2 job does not make" is dropped (the counted collection is a parameter,
    `ClusterCollectionLabel`; not checked what the Phase-2 job would pass).
  - "No mkFit and no neural network in Phase-2" -> Step 2, red; the sentence on the LST workflows (lines 495-550) is
    dropped (tracking-only workflows of two iterations, not a configuration of the reconstruction).
  - "Nothing for the dense core of a jet" -> Step 3, red; the DeepCore model name (`DeepCoreSeedGenerator_TrainedModel_
    barrel_2023.pb`) only here.
  - "A perfectly aligned tracker, and payloads of 2013 and 2020" -> split: the alignment and the Lorentz angle -> Step 1,
    red "the Phase-2 hits come from a perfect tracker" (with the pixel clusterizer without gain calibration); the
    duplicate BDT of 2013, used in 2025 as well -> Step 3, yellow.
  - The method paragraph of `sec:16_phase2` is now the first sentences of the Step-2 red box and the subsection "How the
    red boxes were checked" above.
- **New**: the yellow box of Step 1 (the cluster splitter) with its script (script A); the worked example of the pixel
  charge per layer (Step 1); the worked example of the sagitta (Step 2); the plain-words box "What a Kalman filter
  does" (Step 2; the V1 plain words "Why seeds of four hits, from the inside" became two sentences of the step
  introduction); the yellow box of Step 4; table 16.3 with the prompt $\pi^+$ of 2.14 GeV (script B); the conditions
  block.
- **Condensed**: table `tab:16_glance` (the four steps at a glance) dropped; B1 keeps figure `fig:16_chain`. Figures 16.4
  and 16.5 come from the PDF pages 3 and 4 (Rule E); 16.2, 16.3 and 16.6 stay PNG.
- **Labels**: removed `sec:16_step1`, `sec:16_step2`, `sec:16_step3`, `sec:16_step4`, `sec:16_ledger`,
  `sec:16_phase2`, `tab:16_glance`, `tab:16_ledger`, `tab:16_displaced`; new `sec:16_clusters`, `sec:16_initial`,
  `sec:16_iterations`, `sec:16_truth`, `tab:16_bjet`. Kept: `ch:16_Track`, `fig:16_chain`, `tab:16_clusters`,
  `fig:16_clusters`, `fig:16_followed`, `tab:16_iterations`, `fig:16_iterations`, `fig:16_bjet`, `fig:16_etaphi`.
  Citations elsewhere to change: `chapter_23_RecoJet.tex`, line 368 (`sec:16_step3`, the 64.3 GeV jet ->
  `sec:16_iterations`) and line 311 (`sec:16_phase2`, the jet-core modules -> `sec:16_iterations`);
  `chapter_21_PFCand.tex`, line 544 (`sec:16_phase2`, $|\eta|=4.1$ -> `sec:16_truth`); `chapter_17_Vertex.tex`, line
  373 (`sec:16_phase2`, the method -> `sec:16_initial`, or this subsection of the companion).
- **Corrected against V1**:
  - The pixel readout threshold: V1 said "about 1000 electrons"; it is 1600 electrons, 2000 in the first barrel layer
    (`SiPixelSimParameters_cfi.py`, lines 43-46). 1000 is the `SeedThreshold` of the clusterizer, which never cuts.
  - The association: V1 said a particle is found "if a track has at least half of its hits"; with
    `SimToRecoDenominator = 'reco'` the quality is the purity of the track and `Purity_SimToReco = 0.75` applies too: a
    particle is found if more than 75 % of a track's hits are its own (`QuickTrackAssociatorByHitsImpl.cc`, lines
    311-324).
  - The APV shot: V1 said an APV "whose 128 strips all fire at once ... is removed"; the cleaner acts on an APV with
    more than 64 of its 128 strips and subtracts its median (`SiStripApvShotCleaner.cc`, lines 8-11, 44-47, 86-97).
  - The cone of the $b$ jet: V1 said "one track in three is pileup"; 20 of its 29 high-purity tracks are pileup, two in
    three (their $p_T$ is a quarter).
  - `sec:15_numbers` is no longer cited (chapter 15 is referred to at chapter level).
- **Not verifiable here**:
  - Why the first pixel layer gives half the charge of the others in the simulation: the numbers are measured
    (script A) and the reweighting to templates named for the end of Run 3 is configured, but no job of the book
    switches it off to show the cause.
  - The `TrackListMerger` warning of a Phase-2 job for the missing `jetCoreRegionalStepTracks` is read from the code
    and the configuration, not seen in a log (no Phase-2 job in the book).
  - How the forward tracks of Phase-2 behave at 200 collisions per crossing: no Phase-2 job.
