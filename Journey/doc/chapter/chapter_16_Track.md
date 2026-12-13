# [E0] Chapter 16, Track: technical companion

The offline tracking: the pixel and strip clusters, the iterative track finding, the track selection and the merged
collection `generalTracks`, compared with the truth. ONE sample, the mixed event (Rule H of the Constitution). A
reconstruction-step chapter (Rule L1: the layout of a checkpoint chapter for a stage that neither changes the
energy nor decides whether the event is kept). Script: `test/16_Track/run_16_Track.sh`; everything it produces goes to
`test/16_Track/out/`. Every number of `doc/chapter/chapter_16_Track.tex` is listed in section 4. All commands are run
from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1: `cmsDriver.py step7 -s RAW2DIGI,L1Reco,RECO,RECOSIM ... --customise_commands "... keepReco ..."`). The
tracking is the part `trackingGlobalReco` of `reconstruction_step` (`RecoTracker/Configuration/python/RecoTracker_cff.py`,
the iterations from `RecoTracker/IterativeTracking/python/iterativeTk_cff.py`). What `keepReco`
(`python/recoKeep_cff.py`) adds to `FEVTDEBUGHLT` for this chapter:

| labels | what |
|---|---|
| `siPixelClusters`, `siPixelRecHits`, `siStripClusters`, `siStripMatchedRecHits` | step 1 |
| `<it>Seeds`, `<it>TrackCandidates`, `<it>Tracks`, `<it>` (the classifier: `MVAValues`, `QualityMasks`) for the ten iterations of `_iterations_trackingPhase1` | steps 2, 3 |
| `<it>Clusters` (the cluster masks; none for `initialStep`) | step 3 |
| the jet-core products (`jetCoreRegionalStepSeedsBarrel/Endcap`, `...TrackCandidates`, `...Tracks`, the classifiers) | step 3 |
| `displacedRegionalStepSeeds`, `...TrackCandidates`, `...Tracks`, `displacedRegionalStep`, `displacedRegionalStepClusters` | step 3 (added on 2026-12-11; chapter 15 re-run: its ledger and numbers file are unchanged, 866 RECO products instead of 856) |
| `muonSeededSeedsInOut/OutIn`, `muonSeededTracksInOut/OutIn`, their classifiers, `earlyGeneralTracks`, `preDuplicateMergingGeneralTracks`, `duplicateTrackCandidates`, `duplicateTrackClassifier`, `mergedDuplicateTracks` | step 3 |

`generalTracks`, the TrackingParticles (`mix:MergedTrackTruth`) and the HLT tracks (`hltPixelTracks`,
`hltMergedTracks`) are in `FEVTDEBUGHLT` anyway.

## 2. The cmsRun on the python config

No job of its own: `test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py` (walk-through in the companion of chapter 15). The
modules of this chapter, with their C++ type (`out/params_16_Track.txt`, made by
`python3 ../common/recoParams.py ../15_CaloHit/step7_RECO_15_CaloHit_cfg.py <module>...`, which prints `dumpPython()`
of each module after the era and the customisations):

- `siPixelClustersPreSplitting`: `SiPixelClusterProducer`
- `siPixelClusters`: `JetCoreClusterSplitter`
- `siPixelRecHits`: `SiPixelRecHitConverter`
- `siStripClusters`: `SiStripClusterizer`
- `siStripMatchedRecHits`: `SiStripRecHitConverter`
- `trackerClusterCheck`: `ClusterCheckerEDProducer`
- `initialStepSeedLayers`: `SeedingLayersEDProducer`
- `initialStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `initialStepHitDoublets`: `HitPairEDProducer`
- `initialStepHitQuadruplets`: `CAHitQuadrupletEDProducer`
- `initialStepSeeds`: `SeedCreatorFromRegionConsecutiveHitsTripletOnlyEDProducer`
- `initialStepTrackCandidatesMkFit`: `MkFitProducer`
- `initialStepTrackCandidates`: `MkFitOutputConverter`
- `initialStepTracks`: `TrackProducer`
- `initialStep`: `TrackTfClassifier`
- `lowPtQuadStepClusters`: `TrackClusterRemover`
- `lowPtQuadStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `highPtTripletStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `lowPtTripletStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `detachedQuadStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `detachedTripletStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `pixelPairStepTrackingRegions`: `GlobalTrackingRegionWithVerticesEDProducer`
- `mixedTripletStepTrackingRegionsA`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `pixelLessStepTrackingRegions`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `tobTecStepTrackingRegionsPair`: `GlobalTrackingRegionFromBeamSpotEDProducer`
- `jetsForCoreTracking`: `CandPtrSelector`
- `displacedRegionalStepSeeds`: `SeedCombiner`
- `earlyGeneralTracks`: `TrackCollectionMerger`
- `preDuplicateMergingGeneralTracks`: `TrackCollectionMerger`
- `duplicateTrackCandidates`: `DuplicateTrackMerger`
- `duplicateTrackClassifier`: `TrackCutClassifier`
- `generalTracks`: `DuplicateListMerger`

## 3. The analyzer configs

```
cd $J/test/16_Track/out
cmsRun ../../common/recoDump_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=dump_16_Track.root globalTag=auto:phase1_2025_realistic era=Run3_2025 eventsToProcess=1:1:1 \
  doTracker=1 doTracks=1
python3 ../tracks_16_Track.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_16_Track.root ledger_16_Track.txt \
  > tracks_16_Track.txt
python3 ../trackPages_16_Track.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_16_Track.root \
  track_16_Track.pdf "<label>"
```

- `recoDump_cfg.py` runs `plugins/RecoDump.cc`. With `doTracker` or `doTracks` it also runs, in the dump job, the
  cluster association `tpClusterProducer` (`SimTracker/TrackerHitAssociation`: each cluster to the TrackingParticles
  whose simulated hits made it, through the digi-simulation links of chapter 11) and `quickTrackAssociatorByHits`
  (`SimTracker/TrackAssociatorProducers`: `Cut_RecoToSim = 0.75`, `Quality_SimToReco = 0.5`,
  `Purity_SimToReco = 0.75`). Trees:
  - `tkcl` (`doTracker`): one row per pixel and strip cluster: `detid`, `index`, `subdet` (1 PXB, 2 PXF, 3 TIB, 4 TID,
    5 TOB, 6 TEC), `layer`, `size`, `charge`, the global position (pixel: the centre of charge through the topology;
    strip: the barycentre, at the middle of the strip), the TrackingParticle (`tp`, `tpbx`, `tpev`, `tppdg`; the first
    of the association), and `mask`: bit k set if the cluster mask of iteration k+1 of
    `lowPtQuadStep ... tobTecStep` hides it.
  - `trk` (`doTracks`): one row per track of `generalTracks`: its TrackingParticle and the shared fraction.
  - `trkhit`: the valid hits of these tracks: `detid`, `subdet`, `layer`, `dim`, `cluster`, the position. The hits kept
    in the RECO file carry no position (it is transient, recomputed by the CPE when a track is refitted; FWLite returns
    0); the dump places each hit at the position of its cluster, and gives `striplen`, the length of the strip, for a
    strip hit (fixed on 2026-12-11; before, the hits sat at the centres of their modules).
  - `tp`: the charged TrackingParticles of crossing 0 with tracker hits: kinematics, production vertex, number of hits
    and layers, and the track associated to them (`trk`, `frac`).
- `tracks_16_Track.py` (FWLite, `test/common/recoCommon.py`) prints the numbers of the steps (section 4.2) and writes the
  ledger (section 4.1). The ancestry of a TrackingParticle: the generator mothers up to the b quark when it has a
  `genParticle`, otherwise the Geant4 process of its parent vertex (14 conversion, 201 decay, 121 hadronic
  interaction) and the parent TrackingParticle. "Trackable": the defaults of the TrackingParticle selector of the
  tracking validation, `CommonTools/RecoAlgos/python/trackingParticleRefSelector_cfi.py` (`ptMin 0.9`,
  `|rapidity| < 2.4`, `tip 3.5`, `lip 30`).
- `trackPages_16_Track.py` (`test/common/recoDisplay.py`) draws `track_16_Track.pdf` and the PNGs
  `track_16_Track_<page>_run1_event1.png`, pages `clusters`, `followed`, `iterations`, `bjet`, `etaphi`.

## 4. The tables

### 4.1 The ledger (`ledger_16_Track.txt`, in full)

```
== ledger_16_Track: the tracks of the event 1:1:1, the mixed event

-- 1. Energy: nothing added, nothing removed (the tracker measures momenta). The charged pt of the two jets,
      true (signal TrackingParticles, Delta R < 0.4) and tracked [GeV]
jet       charged         pt    trackable           pt      found       track pt
b              39       71.8            8         57.1          6           48.3
bbar            0        0.0            0          0.0          0            0.0
b      highPurity tracks in the cone: signal 8 (50.0 GeV), in-time 20 (15.4 GeV), out-of-time 0 (0.0 GeV), fake 1 (0.7 GeV)
bbar   highPurity tracks in the cone: signal 0 (0.0 GeV), in-time 0 (0.0 GeV), out-of-time 0 (0.0 GeV), fake 0 (0.0 GeV)

-- 2. What was found
clusters: 118299 (signal 4663, in-time pileup 60481, out-of-time pileup 25858, no particle 27297)
iterations: seeds / candidates / tracks / highPurity
   initialStep               1133     529    524    485
   lowPtQuadStep             1805     625    613    440
   highPtTripletStep         1730     363    328    267
   lowPtTripletStep          2078     865    847    239
   detachedQuadStep           214      92     80     30
   detachedTripletStep       3326     657    596     65
   pixelPairStep             3433     212    211     19
   mixedTripletStep           256     171    171     16
   pixelLessStep            18048     757    749    122
   tobTecStep                9948     190    148     69
   jetCoreRegionalStep          0       0      0      0
   displacedRegionalStep    10804     152    129     14
   muonSeededStepInOut          2       -      2      2
   muonSeededStepOutIn          0       -      0      0
generalTracks: 1957, highPurity 1696
   by origin: signal 133 (HP 124), in-time 1537 (HP 1440), out-of-time 0 (HP 0), fake 287 (HP 132); duplicates 26
signal efficiency: 37 trackable, 31 found (83.8 %), 30 highPurity (81.1 %)
b jet, displaced signal particles (> 100 um): 7, tracked 5
## ledger tracks=1957 hp=1696 eff=0.838 bjet_true=57.1 bjet_found=48.3
```

### 4.2 The numbers of the steps (`tracks_16_Track.txt`, in full)

```
== tracks_16_Track: the tracks of the event 1:1:1, the mixed event
signal collision at (0.0277, -0.0169, 3.112) cm; beam spot (0.0285, -0.0166, 0.404) cm, sigma_z 3.59 cm, width x 8.3 um y 8.0 um
signal jet b    ak4GenJet pt 117.8 eta -1.589 phi -2.084
signal jet bbar ak4GenJet pt 115.9 eta -3.746 phi 1.008

-- 1. Clusters and hits
       clusters       signal      in-time  out-of-time         none
PXB       10098          559         7921          199         1419
PXF        7746          571         5524           47         1604
TIB       18757          500         9692         5464         3101
TID       10727          447         5455         2830         1995
TOB       18830          364         7891         5051         5524
TEC       52141         2222        23998        12267        13654
all      118299         4663        60481        25858        27297
in the bbar jet (Delta R < 0.4 seen from the signal collision): 0 clusters; signal 0, in-time 0, out-of-time 0, none 0
in the b jet (Delta R < 0.4 seen from the signal collision): 2680 clusters; signal 409, in-time 1081, out-of-time 596, none 594
cluster size (pixels or strips), median: PXB 3 PXF 2 TIB 3 TID 2 TOB 3 TEC 2
rec-hits: pixel 17844; strip r-phi 69118, stereo 31337, matched (r-phi + stereo pairs) 78323

-- 2. One iteration: initialStep
seeds (CA quadruplets of pixel hits) 1133 -> track candidates (mkFit) 529 -> tracks (Kalman fit) 524 -> classifier (DNN): loose 516, tight 493, highPurity 485
   DNN output: min -0.934 median 0.988 max 1.000; cuts loose -0.35, tight 0.1, highPurity 0.28
   seeds by layers: BPix1+FPix1_neg+FPix2_neg+FPix3_neg 365, BPix1+BPix2+BPix3+BPix4 294, BPix1+FPix1_pos+FPix2_pos+FPix3_pos 225, BPix1+BPix2+FPix1_pos+FPix2_pos 93, BPix1+BPix2+FPix1_neg+FPix2_neg 84, BPix1+BPix2+BPix3+FPix1_pos 39, BPix1+BPix2+BPix3+FPix1_neg 33
the track followed: generalTracks[173], pt 13.21 +- 0.20 GeV, eta -1.544, phi -2.081, charge +1, iteration initialStep, highPurity
   hits: 20 valid (pixel 4, strip 16), 15 layers with a measurement (pixel 4), 0 missing inner, 0 lost; chi2/ndof 28.88/32; dxy -0.0022 cm, dz 2.686 cm (to the beam spot)
   its seed: 4 hits on BPix1+BPix2+BPix3+FPix1_neg
   its TrackingParticle (100 % of the hits shared): pdg 211, pt 13.31 GeV, eta -1.545, produced at r = 0.320 cm, z = 2.385 cm, 24 tracker hits on 15 layers
   hits (subdetector+layer: r, z in cm, the middle of the strip for a strip hit, and the strip length):
      PXB1  r   2.84  z    -3.27  pixel
      PXB2  r   6.94  z   -12.42  pixel
      PXB3  r  10.71  z   -20.85  pixel
      PXF1  r  15.52  z   -31.62  pixel
      TIB1  r  26.71  z   -60.80  strip 11.7 cm
      TIB1  r  26.91  z   -60.55  strip 11.7 cm
      TIB1  r  27.81  z   -60.55  strip 11.7 cm
      TID1  r  36.71  z   -81.16  strip 8.8 cm
      TID1  r  36.71  z   -81.41  strip 8.8 cm
      TID2  r  44.81  z   -89.76  strip 11.1 cm
      TID3  r  44.82  z  -102.71  strip 11.1 cm
      TEC1  r  67.54  z  -133.54  strip 14.7 cm
      TEC2  r  67.61  z  -147.52  strip 14.7 cm
      TEC3  r  67.68  z  -161.51  strip 14.7 cm
      TEC2  r  67.69  z  -147.84  strip 14.7 cm
      TEC1  r  67.70  z  -133.85  strip 14.7 cm
      TEC4  r  81.95  z  -179.17  strip 18.4 cm
      TEC5  r  81.96  z  -193.14  strip 18.4 cm
      TEC6  r  99.06  z  -208.23  strip 20.5 cm
      TEC7  r  99.07  z  -227.19  strip 20.5 cm

-- 3. The iterations and the merged collection
iteration                 seeds candidates   tracks    loose       HP
initialStep                1133        529      524      516      485
lowPtQuadStep              1805        625      613      519      440
highPtTripletStep          1730        363      328      272      267
lowPtTripletStep           2078        865      847      336      239
detachedQuadStep            214         92       80       57       30
detachedTripletStep        3326        657      596      175       65
pixelPairStep              3433        212      211       21       19
mixedTripletStep            256        171      171       27       16
pixelLessStep             18048        757      749      170      122
tobTecStep                 9948        190      148       74       69
jetCoreRegionalStep           0          0        0        0        0
displacedRegionalStep     10804        152      129       16       14
muonSeededStepInOut           2          -        2        2        2
muonSeededStepOutIn           0          -        0        0        0
sum over the ten iterations of iterativeTkConfig.py: tracks 4267, loose 2167, highPurity 1752
jets for the jet-core iteration (ak4CaloJetsForTrk, pt > 100 GeV, |eta| < 2.5): 0; the calo jet nearest the b jet: pt 64.3 GeV, eta -1.58
clusters masked (used by the iterations before, removed from the hits an iteration sees): pixel of 17844, strip of 100455
   when lowPtQuadStep        runs: pixel   2248 (12.6 %), strip   4527 ( 4.5 %)
   when highPtTripletStep    runs: pixel   4097 (23.0 %), strip   7681 ( 7.6 %)
   when lowPtTripletStep     runs: pixel   5144 (28.8 %), strip   9812 ( 9.8 %)
   when detachedQuadStep     runs: pixel   5969 (33.5 %), strip  10785 (10.7 %)
   when detachedTripletStep  runs: pixel   6105 (34.2 %), strip  10865 (10.8 %)
   when pixelPairStep        runs: pixel   6368 (35.7 %), strip  11125 (11.1 %)
   when mixedTripletStep     runs: pixel   6431 (36.0 %), strip  19809 (19.7 %)
   when pixelLessStep        runs: pixel   6492 (36.4 %), strip  19952 (19.9 %)
   when tobTecStep           runs: pixel   6629 (37.1 %), strip  21424 (21.3 %)
strip clusters masked first when mixedTripletStep runs (the charge cut): 8684: signal 38 (1 % of the strip clusters of that origin), in-time 1113 (2 % of the strip clusters of that origin), out-of-time 4143 (16 % of the strip clusters of that origin), none 3390 (14 % of the strip clusters of that origin)
the HLT of chapter 14, kept in the file: hltPixelTracks     2251
the HLT of chapter 14, kept in the file: hltMergedTracks    270
earlyGeneralTracks                 1985
preDuplicateMergingGeneralTracks   2000
duplicateTrackCandidates           67
mergedDuplicateTracks              66
generalTracks                      1957
generalTracks by the iteration that found them (originalAlgo): all / highPurity
   initialStep                516   498
   lowPtQuadStep              495   444
   lowPtTripletStep           282   219
   highPtTripletStep          260   257
   pixelLessStep              150   109
   detachedTripletStep        124    55
   tobTecStep                  55    52
   detachedQuadStep            32    25
   pixelPairStep               18    18
   displacedRegionalStep       15    13
   mixedTripletStep            10     6
   all                       1957  1696

-- 4. The tracks and the truth (quickTrackAssociatorByHits)
generalTracks by origin: signal 133 (HP 124), in-time 1537 (HP 1440), out-of-time 0 (HP 0), fake 287 (HP 132)
duplicates (tracks beyond the first matched to the same TrackingParticle): 26
signal: 439 charged TrackingParticles of crossing 0 with tracker hits; trackable (pt > 0.9 GeV, |eta| < 2.4, produced within 3.5 cm of the beam line, |z| < 30 cm) 37; found 31 (83.8 %), as highPurity 30 (81.1 %)
   pt  0.9-2     :  20 trackable,  18 found
   pt  2.0-5     :  10 trackable,   6 found
   pt  5.0-20    :   7 trackable,   7 found
   pt 20.0-inf   :   0 trackable,   0 found
   the missed ones with pt > 2 GeV:
      pdg     11 pt 5.0 eta -1.43 phi -2.21, produced at r 0.32 cm, 18 hits on 14 layers; generator: -521 <- 5
      pdg   -211 pt 4.8 eta 1.52 phi 1.90, produced at r 0.03 cm, 3 hits on 3 layers; generator: 113 <- 21
      pdg  -3112 pt 3.5 eta 2.19 phi 2.91, produced at r 0.03 cm, 1 hits on 1 layers; generator: 21
      pdg    211 pt 2.4 eta -1.15 phi -2.12, produced at r 0.03 cm, 16 hits on 11 layers; generator: 5
in-time pileup: 4621 charged TrackingParticles of crossing 0 with tracker hits; trackable (pt > 0.9 GeV, |eta| < 2.4, produced within 3.5 cm of the beam line, |z| < 30 cm) 323; found 290 (89.8 %), as highPurity 286 (88.5 %)
b jet: signal charged TrackingParticles within Delta R < 0.4: 39, sum pt 71.8 GeV; trackable 8, sum pt 57.1; found 6, sum of their track pt 48.3 GeV
   highPurity tracks within Delta R < 0.4: 29, sum pt 66.1 GeV: signal 8 (50.0 GeV), in-time 20 (15.4 GeV), out-of-time 0 (0.0 GeV), fake 1 (0.7 GeV)
bbar jet: signal charged TrackingParticles within Delta R < 0.4: 0, sum pt 0.0 GeV; trackable 0, sum pt 0.0; found 0, sum of their track pt 0.0 GeV
   highPurity tracks within Delta R < 0.4: 0, sum pt 0.0 GeV: signal 0 (0.0 GeV), in-time 0 (0.0 GeV), out-of-time 0 (0.0 GeV), fake 0 (0.0 GeV)
b jet: trackable signal particles produced more than 100 um (transverse) from the collision: 7
   pdg    11 pt  4.95 eta -1.431 produced at r 0.313 cm, z 2.394 cm (generator: -521 <- 5) -> no track
   pdg  -211 pt 11.00 eta -1.533 produced at r 0.317 cm, z 2.385 cm (generator: -323 <- 421 <- 10421 <- -521 <- 5) -> track pt 11.05, dxy -0.0096 +- 0.0022 cm (-4.4 sigma), lowPtQuadStep, HP
   pdg   211 pt 13.31 eta -1.545 produced at r 0.317 cm, z 2.385 cm (generator: 213 <- 421 <- 10421 <- -521 <- 5) -> track pt 13.21, dxy -0.0022 +- 0.0019 cm (-1.2 sigma), initialStep, HP
   pdg    11 pt 11.87 eta -1.566 produced at r 2.983 cm, z -3.716 cm (Geant4: conversion of 22 (pt 17.7)) -> track pt 11.34, dxy -0.0024 +- 0.0035 cm (-0.7 sigma), highPtTripletStep, HP
   pdg   -11 pt  5.86 eta -1.566 produced at r 2.983 cm, z -3.716 cm (Geant4: conversion of 22 (pt 17.7)) -> track pt 3.64, dxy -0.0694 +- 0.0074 cm (-9.3 sigma), lowPtTripletStep, HP
   pdg  -211 pt  6.85 eta -1.603 produced at r 3.289 cm, z -4.720 cm (Geant4: decay of 310 (pt 8.0)) -> track pt 6.96, dxy 0.0479 +- 0.0046 cm (10.5 sigma), highPtTripletStep, HP
   pdg   211 pt  1.11 eta -1.619 produced at r 3.289 cm, z -4.720 cm (Geant4: decay of 310 (pt 8.0)) -> no track
tracks with |eta| > 2.5: 200 (highPurity 178), the largest |eta| 2.93 (the pixel disks reach beyond the strips); the bbar jet at eta -3.75 is beyond every layer of the tracker
```

Notes on the numbers:
- The zeros of the jet-core iteration: no calorimeter jet passes `jetsForCoreTracking`; the out-in muon-seeded step had
  no seed. `-` for candidates: the muon-seeded steps keep no candidates in the file.
- The masks are cumulative: the clusters hidden when an iteration runs include those of all the iterations before.
- The 8684 extra strip clusters masked before `mixedTripletStep` come from `chargeCut2069Clusters` (a
  `ClusterChargeMasker` with `SiStripClusterChargeCutTight`), which the mask of `mixedTripletStep` takes as its
  `oldClusterRemovalInfo`.
- 2167 loose tracks of the ten iterations -> 1985 `earlyGeneralTracks` (`TrackCollectionMerger`, `minQuality loose`,
  `shareFrac 0.19`) -> 2000 `preDuplicateMergingGeneralTracks` (+ the muon-seeded and displaced tracks) -> 1957
  `generalTracks` (`DuplicateListMerger`; 67 candidate pairs, 66 merged tracks).

### 4.3 The parameters (`params_16_Track.txt`)

| module | parameter | value |
|---|---|---|
| `siPixelClustersPreSplitting` | `SeedThreshold`, `ChannelThreshold`, `ClusterThreshold`, `ClusterThreshold_L1` | 1000, 10, 4000, 2000 electrons |
| | `ElectronPerADCGain` | 135 |
| `siPixelClusters` (`JetCoreClusterSplitter`) | `ptMin`, `cores` | 200 GeV, `jetsForCoreTrackingPreSplitting` (`pt > 100 && abs(eta) < 2.5` of `ak4CaloJetsForTrkPreSplitting`) |
| `siPixelRecHits` | `CPE` | `PixelCPEGeneric` |
| `siStripClusters` (`ThreeThresholdAlgorithm`) | `ChannelThreshold`, `SeedThreshold`, `ClusterThreshold` | 2, 3, 5 (signal over noise) |
| | `MaxSequentialBad`, `RemoveApvShots` | 1, True |
| `siStripMatchedRecHits` | `StripCPE`, `Matcher` | `StripCPEfromTrackAngle`, `StandardMatcher` |
| `initialStepTrackingRegions` | `ptMin`, `originRadius`, `nSigmaZ` | 0.5 GeV, 0.02 cm, 4 |
| `initialStepHitQuadruplets` (`CAHitQuadrupletEDProducer`) | `CAThetaCut`, `CAPhiCut` | 0.0012, 0.2 |
| | `maxChi2`: `pt1`, `value1`, `pt2`, `value2` | 0.7, 200, 2, 50 |
| `initialStepTrackCandidatesMkFit` | `buildingRoutine` | `cloneEngine` |
| `initialStepTracks` | `Fitter` | `FlexibleKFFittingSmoother` |
| `initialStep` (`TrackTfClassifier`) | `tfDnnLabel`, `qualityCuts` | `trackSelectionTf`, -0.35, 0.1, 0.28 |
| tracking regions | `ptMin` / `originRadius` | lowPtQuad 0.15/0.02, highPtTriplet 0.55/0.02, lowPtTriplet 0.2/0.02, detachedQuad 0.3/1.5, detachedTriplet 0.25/1.5, pixelPair 0.6/0.015 (around up to 5 vertices), mixedTriplet (A) 0.4/1.5, pixelLess 0.4/1.0, tobTec (pairs) 0.6/6.0 |
| `jetsForCoreTracking` | `cut` | `pt > 100 && abs(eta) < 2.5` of `ak4CaloJetsForTrk` |
| `jetCoreRegionalStepSeedsBarrel` (`DeepCoreSeedGenerator`) | `ptMin`, `weightFile` | 100, `DeepCoreSeedGenerator_TrainedModel_barrel_2023.pb` |
| `displacedRegionalStepSeeds` (`SeedCombiner`) | `seedCollections` | triplets, pairs, pixel-less triplets around the vertices of `displacedRegionalStepSeedingVertices` (`DisplacedRegionSeedingVertexProducer`, from `V0Producer` candidates) |
| `earlyGeneralTracks`, `preDuplicateMergingGeneralTracks` (`TrackCollectionMerger`) | `minQuality`, `shareFrac`, `minShareHits` | loose, 0.19, 2 |
| `generalTracks` (`DuplicateListMerger`) | `diffHitsCut` | 5 |

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 16.2 | `track_16_Track_clusters_run1_event1.png` | step 1: the clusters in the wedge of the b jet, r vs z, by origin |
| 16.3 | `track_16_Track_followed_run1_event1.png` | step 2: `generalTracks[173]`, its seed and strip hits |
| 16.4 | `track_16_Track_iterations_run1_event1.png` | step 3: generalTracks by iteration and origin |
| 16.5 | `track_16_Track_bjet_run1_event1.png` | step 4: the b jet in eta-phi, tracks and missed particles |
| 16.6 | `track_16_Track_etaphi_run1_event1.png` | ledger: the high-purity tracks of the event |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The two configurations compared (no cmsRun job; `edmConfigDump` of each):

```
cmsDriver.py step3 --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 -n 1 \
  -s RAW2DIGI,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT --filein file:dummy.root \
  --fileout file:p2.root --python_filename reco_phase2_cfg.py --no_exec
cmsDriver.py step3 --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n 1 \
  -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT --filein file:dummy.root \
  --fileout file:r3.root --python_filename reco_run3_cfg.py --no_exec
edmConfigDump reco_phase2_cfg.py > dump_phase2.py ; edmConfigDump reco_run3_cfg.py > dump_run3.py
```

The claims of section 16.8 and where they were checked:
- Six iterations (`iterativeTkConfig.py` lines 56-63, `_iterations_trackingPhase2PU140_VS`, used as
  `_iterations_trackingPhase2PU140` at line 69); `PixelLessStep` only with `vectorHits` (line 65).
- `Era_Phase2_cff.py` line 23: `Run3_noMkFit.copyAndExclude([phase1Pixel, trackingPhase1, seedingDeepCore,
  displacedRegionalTracking, ctpps_2022, dd4hep])`.
- The Phase-2 `earlyGeneralTracks` reads `initialStepSelector:initialStep`, ... (`MultiTrackSelector` modules) and, for
  `detachedQuadStep`, a `TrackListMerger` of two `MultiTrackSelector` outputs (`dump_phase2.py`).
- `trackerClusterCheck_cfi.py` lines 6-8 (both `# FIXME`); `MuonSeededStep_cff.py` line 37 (`MaxChi2 = 80.0, ## was 30 ##
  TO BE TUNED`).
- `Era_Run3_noMkFit_cff.py` line 6: `Run3.copyAndExclude([trackingMkFitProd]), trackdnn_CKF`.
- The conditions: `conddb list 150X_mcRun4_realistic_v1`, `conddb list` of the 2025 tag, `conddb dump` of the alignment
  errors.
- Not verified by a job: the warning of `TrackListMerger.cc` for the missing `jetCoreRegionalStepTracks` in Phase-2 is
  read from the code and the pruned configuration, not seen in a log.
