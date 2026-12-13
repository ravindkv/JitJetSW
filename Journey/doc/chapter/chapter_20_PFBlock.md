# [E0] Chapter 20, PFBlock: technical companion

The elements of particle flow (tracks, GSF tracks and their bremsstrahlung, superclusters, the clusters of chapter 19),
the links between them and the blocks they make. ONE sample, the mixed event (Rule H of the Constitution). A
reconstruction-step chapter (Rule L1): the layout of a checkpoint chapter (B1, B2, one section per step, B4, B5).
Script: `test/20_PFBlock/run_20_PFBlock.sh`; everything it produces goes to `test/20_PFBlock/out/`. Every number of
`doc/chapter/chapter_20_PFBlock.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`; the cell dump of chapter 15, `test/15_CaloHit/out/dump_15_CaloHit.root`
(positions of the crystals and HCAL cells, for the pages); the track dump of chapter 17,
`test/17_Vertex/out/dump_17_Vertex.root` (the collision of each track: its truth).

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The module of this chapter is `particleFlowBlock` (`PFBlockProducer`,
`RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py`) of `particleFlowRecoTask`, with the PF tracks it reads
(`pfTrack`, `pfTrackElec`, `pfConversions`, `pfDisplacedTrackerVertex`, `RecoParticleFlow/PFTracking`).

| product | what | step |
|---|---|---|
| `particleFlowBlock` (`vector<reco::PFBlock>`) | the blocks: their elements (`reco::PFBlockElement`) and the distance of every link (`linkData`, read with `PFBlock::dist`) | 1, 2, 3 |
| `generalTracks` | the tracks of chapter 16: the source of the TRACK elements (through `pfTrack`) | 1 |
| `electronGsfTracks`, `particleFlowSuperClusterECAL` | the GSF tracks and superclusters of chapter 18 | 1 |
| `particleFlowClusterECAL`, `HCAL`, `HF`, `HO`, `PS` | the clusters of chapter 19 | 1 |
| `muons1stStep`, `offlinePrimaryVertices` | the muons (kept by `keepReco`) and the vertices: inputs of `pfTrack` | 1 |
| `ak4GenJets` | the generator jets of chapter 07 | all |

`pfTrack` (`reco::PFRecTrack`: the tracks with their trajectory points) is not kept: it exists only inside the job.
The small job of section 2 makes it again.

## 2. The cmsRun on the python config

`test/20_PFBlock/pfTracks_20_PFBlock_cfg.py` (process `PF20`): `pfTrack20 = pfTrack.clone(...)` with its four inputs
pinned to the process `RECO` (`generalTracks::RECO`, `electronGsfTracks::RECO`, `muons1stStep::RECO`,
`offlinePrimaryVertices::RECO`), the geometry and field of the global tag `auto:phase1_2025_realistic`; output
`*_*_*_PF20`.

```
cd $J/test/20_PFBlock/out
cmsRun ../pfTracks_20_PFBlock_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=pftrack_20_PFBlock.root eventsToProcess=1:1:1 > pftrack_20_PFBlock.log 2>&1
```

It gives 1696 `PFRecTrack`s; the ECAL entrance of each agrees with the one the block elements carry to 1.48e-05 cm
(section 4.2). The two conversion legs of the block that are not of high purity are not among them: they come from
`pfConversions` (`ConversionTrackImporter`).

## 3. The analyzer configs

```
cd $J/test/20_PFBlock/out
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py particleFlowBlock pfTrack \
  pfTrackElec pfConversions pfDisplacedTrackerVertex > params_20_PFBlock.txt
python3 ../pfBlocks_20_PFBlock.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root pftrack_20_PFBlock.root \
  ledger_20_PFBlock.txt ../../17_Vertex/out/dump_17_Vertex.root > pfblocks_20_PFBlock.txt
python3 ../blockPages_20_PFBlock.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root pftrack_20_PFBlock.root \
  ../../15_CaloHit/out/dump_15_CaloHit.root block_20_PFBlock.pdf "<label>" > block_20_PFBlock.log
```

- `pfBlocks_20_PFBlock.py` (FWLite, `test/common/recoCommon.py`); `load(reco, pftrack)` is shared with the pages:
  - every element of every block with its kind, block, index, energy (the corrected energy for the ECAL clusters, |p|
    for the tracks; the brems carry no energy), position (tracks: the trajectory point at `ECALShowerMax` of the
    `pfTrack20` track with the same key, else the ECAL entrance the element carries; clusters: `eta()`, `phi()`;
    `positionREP()` of a `PFCluster` is transient and reads 0 in FWLite), the direction at the vertex, the track flags
    (`T_FROM_GAMMACONV`, `T_FROM_DISP`, `T_TO_DISP`, `T_FROM_V0`, muon reference, displaced);
  - the links: for every pair of elements of a block `PFBlock::dist(i, j, linkData())`, >= 0 if linked;
  - the import test of `PFTrackAlgoTools::goodPtResolution` redone for the high-purity tracks not imported:
    sigma_had = sqrt(1.20^2/p + 0.06^2)/(1 + lost hits), the cut of the iteration (10, 5 for the muon-seeded steps and
    every iteration not named), `trackerLayersWithMeasurement()` against 3;
  - the worked example: the trajectory points of the hardest track of the b jet and the two link tests
    (`LinkByRecHit.cc`: the endcap test with the corners pushed out by 1 + 0.5/(n min(1, pT/2)), the HCAL point a
    tenth of the way from the entrance to the exit);
  - the blocks: sizes, content classes, the blocks of the two jets (an element within Delta R < 0.4 of the generator
    jet: tracks by their direction at the vertex, clusters by their position);
  - the truth (section 4 of the output): the tracking particle of each track from the dump of chapter 17 (tree
    `recoDump/trk`: `idx`, `frac`, `tpev`, `tpbx`, `tppdg`, `tppt`; `frac` = 0 means no particle), the signal being
    collision 0 of crossing 0.
- `blockPages_20_PFBlock.py` (`test/common/recoDisplay.py`) draws `block_20_PFBlock.pdf` and the PNGs
  `block_20_PFBlock_<page>_run1_event1.png`, pages `elements`, `links`, `blocks`, `hf`, `sizes`, `etaphi`; the crystals
  and cells of the clusters (`hitsAndFractions()`) at the positions of the cell dump of chapter 15 (`PFRecHit::position()`
  needs the geometry, which FWLite does not have: it crashes).

## 4. The tables

### 4.1 The ledger (`ledger_20_PFBlock.txt`, in full)

```
== ledger_20_PFBlock: the elements of particle flow and their blocks, event 1:1:1, the mixed event

-- 1. Energy [GeV]: the inputs (chapters 16, 19) -> the elements of the blocks; nothing is added or removed
                    inputs        elements      change
tracks |p|            3934.11        3865.22     -68.88   (high-purity generalTracks; 3 not imported)
ECAL                   357.18         357.18       0.00   (particleFlowClusterECAL, corrected energy; raw 289.25)
HCAL                  2701.90        2701.90       0.00   (particleFlowClusterHCAL)
HF                   40821.59       40821.59       0.00   (particleFlowClusterHF)
HO                       2.13           2.13       0.00   (particleFlowClusterHO)
PS                       1.85           1.85       0.00   (particleFlowClusterPS)
calorimeters         43882.81       43882.81       0.00
every element in exactly one block: True; GSF tracks 7 (p 239.35 GeV) and superclusters 2 (E 21.80 GeV) are second views of tracks and ECAL clusters already counted

-- 2. The blocks: 5150, 4454 with one element; links 2177
   preshower only          3583        0.00 GeV
   HF only                  799    40821.59 GeV
   tracks only              462      497.89 GeV
   ECAL only                148      212.37 GeV
   tracks + HCAL             92     3326.10 GeV
   HCAL only                 30       53.72 GeV
   tracks + ECAL + HCAL      24     3004.88 GeV
   tracks + ECAL             12       70.84 GeV

-- 3. The blocks of the two jets: the momenta of their tracks against their calorimeter energy [GeV]
          blocks  tracks |p|    ECAL     HCAL      HF   | in the cone: tracks pT   calo E_T   | generator pT (visible)
b    jet     28     245.31    90.41   156.89     0.00   |                 66.08      62.01   | 117.8 (80.3)
bbar jet     18       0.00     0.00     0.00  3230.26   |                  0.00     149.99   | 115.9 (115.9)
(blocks: those with an element in the cone, without the large blocks of more than 40 elements; tracks by their direction at the vertex, clusters by their position)
## ledger tracks=3865.22 ecal=357.18 hcal=2701.90 hf=40821.59 ho=2.132 blocks=5150 links=2177
```

### 4.2 The numbers of the steps (`pfblocks_20_PFBlock.txt`, in full, and `block_20_PFBlock.log`)

```
== pfBlocks_20_PFBlock: the particle-flow block of the event 1:1:1, the mixed event
bbar jet (generator): pt 115.9 eta -3.746 phi 1.008 E 2457.4, visible pt 115.9
b    jet (generator): pt 117.8 eta -1.589 phi -2.084 E 301.0, visible pt 80.3

-- 1. The elements (step 1): what the importers of particleFlowBlock bring in
   7258 elements in 5150 blocks
   kind     count    sum E or |p| [GeV]   sum E_T or pT [GeV]   in the b jet  in the bbar jet (Delta R < 0.4)
   TRACK     1695             3865.22               1314.16            29               0
   GSF          7              239.35                 60.10             1               0
   BREM        81                0.00                  0.00            15               0
   SC           2               21.80                 11.90             0               0
   ECAL       201              357.18                178.00            15               0
   PS1       1821                0.90                  0.21            39               0
   PS2       1893                0.95                  0.22            47               0
   HCAL       197             2701.90                579.06             3               0
   HO           6                2.13                  1.63             0               0
   HFEM       662            15052.19                505.80             0              15
   HFHAD      693            25769.40                804.60             0              16
   the sources (chapter 19 and 16): every cluster is imported once
     particleFlowClusterECAL      201 clusters     357.18 GeV | elements   201     357.18 GeV (corrected; raw 289.25)
     particleFlowClusterHCAL      197 clusters    2701.90 GeV | elements   197    2701.90 GeV
     particleFlowClusterHO          6 clusters       2.13 GeV | elements     6       2.13 GeV
     particleFlowClusterPS       3714 clusters       1.85 GeV | elements  3714       1.85 GeV
     particleFlowClusterHF       1355 clusters   40821.59 GeV | elements HFEM 662 + HFHAD 693 = 1355,   40821.59 GeV
   generalTracks 1957 (sum |p| 4305.48 GeV), of high purity 1696 (sum |p| 3934.11 GeV), imported 1695 (sum |p| 3865.22 GeV)
   not imported, high purity: 3 (sum |p| 72.03 GeV); imported, not of high purity: 2 (sum |p| 3.15 GeV: legs of conversions, ConversionTrackImporter)
     track 538: algo highPtTripletStep, p 68.01 GeV, pT 8.40, dpT/pT 29.805 > 10 x sigma_had 0.157 = 1.574; layers with hits 2 (cut 3); lost hits 0; fails: resolution and layers
     track 540: algo highPtTripletStep, p 2.99 GeV, pT 0.42, dpT/pT 1.681 < 10 x sigma_had 0.697 = 6.970; layers with hits 2 (cut 3); lost hits 0; fails: layers
     track 780: algo highPtTripletStep, p 1.03 GeV, pT 0.12, dpT/pT 0.625 < 10 x sigma_had 1.185 = 11.852; layers with hits 2 (cut 3); lost hits 0; fails: layers
   imported tracks by iteration: initialStep 471, lowPtQuadStep 422, highPtTripletStep 251, lowPtTripletStep 215, pixelLessStep 112, detachedTripletStep 54, tobTecStep 53, duplicateMerge 42, detachedQuadStep 26, pixelPairStep 18, displacedRegionalStep 14, mixedTripletStep 13, muonSeededStepInOut 2
   tracks flagged: T_FROM_GAMMACONV 8, displaced 8, muon 6
     muon track: p 4.03 pT 1.04 eta -2.029 phi 1.918
     muon track: p 5.27 pT 1.35 eta -2.041 phi 1.842
     muon track: p 4.20 pT 1.02 eta -2.092 phi -0.054
     muon track: p 3.33 pT 0.84 eta 2.055 phi 1.287
     muon track: p 2.87 pT 0.74 eta 2.037 phi -0.384
     muon track: p 4.90 pT 1.46 eta -1.884 phi 0.091
   pfTrack20 (the small job): 1696 PFRecTrack; imported tracks not among them: 2 (track 1575 of product 1750 (generalTracks: 1750) detachedTripletStep, pT 0.22, conversion True, flags displaced T_FROM_GAMMACONV; track 1574 of product 1750 (generalTracks: 1750) detachedTripletStep, pT 0.51, conversion True, flags displaced T_FROM_GAMMACONV)
   check: the ECAL entrance of pfTrack20 against the one the block elements carry: largest difference 1.48e-05 cm
   tracks with a point at ECALShowerMax: 1430 of 1695; at the HCAL entrance: 1305
   tracks that do not reach ECALShowerMax: 265, pT max 0.746 GeV, median 0.291 GeV
   in the barrel (|eta| < 1): the smallest pT that reaches ECALShowerMax 0.202 GeV
   GSF track: p 30.19 pT 6.47 eta -2.222 phi -0.207, 10 brems in its block
   GSF track: p 6.73 pT 2.04 eta 1.861 phi -2.278, 22 brems in its block
   GSF track: p 11.15 pT 2.41 eta 2.212 phi -0.618, 22 brems in its block
   GSF track: p 150.41 pT 29.92 eta -2.298 phi 3.111, 10 brems in its block
   GSF track: p 5.14 pT 2.34 eta 1.423 phi 0.495, 10 brems in its block
   GSF track: p 4.93 pT 4.57 eta 0.395 phi -2.866, 14 brems in its block
   GSF track: p 30.80 pT 12.34 eta -1.565 phi -2.085, 15 brems in its block
   supercluster: E 13.45 eta 1.833 phi -2.026 (E_T 4.19)
   supercluster: E 8.35 eta 0.406 phi -2.772 (E_T 7.71)
   particleFlowSuperClusterECAL: 7 superclusters, E_T 7.71, 4.99, 18.46, 8.84, 5.89, 5.35, 4.19 GeV; above E_T 10 GeV (the cut of the SuperClusterImporter, with H/E < 0.5): E 46.24 eta -1.569
   (the superclusters among the elements are those of the ECAL-driven GSF tracks, brought by the GSFTrackImporter)

-- 2. The links (step 2): every pair of elements of a block with a link, and its distance
   2177 links
   link          count   distance (Delta R in eta-phi; HFEM:HFHAD in cm; TRACK:TRACK 1)
   TRACK:HCAL     1250   min 0.0081 median 0.1578 max 1.0887
   HFEM:HFHAD      556   min 0.0000 median 0.0000 max 0.0003
   GSF:BREM         81   min 0.0010 median 0.0010 max 0.0010
   ECAL:PS2         71   min 0.0003 median 0.0040 max 0.0072
   TRACK:ECAL       70   min 0.0005 median 0.0285 max 0.1496
   ECAL:PS1         60   min 0.0003 median 0.0054 max 0.0113
   BREM:ECAL        35   min 0.0005 median 0.0226 max 0.0670
   GSF:HCAL         30   min 0.0163 median 0.4014 max 0.7635
   TRACK:GSF         6   min 0.0010 median 0.0010 max 0.0010
   SC:ECAL           5   min 0.0010 median 0.0010 max 0.0010
   TRACK:TRACK       4   min 1.0000 median 1.0000 max 1.0000
   ECAL:ECAL         4   min 0.0456 median 0.1909 max 0.2272
   GSF:ECAL          2   min 0.0022 median 0.0089 max 0.0089
   HCAL:HO           2   min 0.0510 median 0.1232 max 0.1232
   TRACK:HO          1   min 0.0864 median 0.0864 max 0.0864
   the tracks: HCAL only 1159, no calorimeter 466, ECAL+HCAL 54, ECAL only 16
     pT    0-1    1366 tracks,  979 linked to a calorimeter (72%)
     pT    1-3     295 tracks,  222 linked to a calorimeter (75%)
     pT    3-10     30 tracks,   24 linked to a calorimeter (80%)
     pT   10-inf     4 tracks,    4 linked to a calorimeter (100%)
   ECAL links per track: 0: 1625, 1: 70
   HCAL links per track: 0: 482, 1: 1209, 9: 2, 10: 1, 13: 1 (nMaxHcalLinksPerTrack = 1: the nearest only, unless the track comes from a displaced vertex)
     track p 1.20 pT 0.34 eta 1.950, 9 HCAL links, flags: displaced T_FROM_GAMMACONV; block of 130 elements
     track p 0.66 pT 0.62 eta 0.346, 10 HCAL links, flags: displaced T_FROM_GAMMACONV; block of 255 elements
     track p 1.70 pT 0.27 eta 2.543, 9 HCAL links, flags: displaced T_FROM_GAMMACONV; block of 255 elements
     track p 2.21 pT 0.51 eta -2.151, 13 HCAL links, flags: displaced T_FROM_GAMMACONV; block of 187 elements
   ECAL  clusters linked to a track:   49 of  201,    131.26 of    357.18 GeV
   HCAL  clusters linked to a track:  170 of  197,   2650.11 of   2701.90 GeV
   HFEM  clusters linked to a track:    0 of  662,      0.00 of  15052.19 GeV
   HFHAD clusters linked to a track:    0 of  693,      0.00 of  25769.40 GeV
   HO    clusters linked to a track:    1 of    6,      0.21 of      2.13 GeV
   HF: HFEM clusters with an HFHAD partner 556 of 662; HFHAD with an HFEM partner 556 of 693
   ECAL clusters beyond |eta| = 2.5 (the only ones the ECAL:HCAL linker may link): 0; ECAL:HCAL links: 0
   the tracks of the b jet (direction within Delta R < 0.4), by momentum:
     p  32.35 pT  13.21 eta -1.544 phi -2.081 | ECAL 3.54 GeV at 0.0138 | HCAL 36.77 GeV at 0.0542 
     p  28.31 pT  11.34 eta -1.565 phi -2.086 | ECAL 23.35 GeV at 0.0005 | HCAL 29.11 GeV at 0.0844 
     p  26.78 pT  11.05 eta -1.532 phi -2.066 | ECAL - | HCAL 29.11 GeV at 0.0517 
     p  17.97 pT   6.96 eta -1.603 phi -2.080 | ECAL - | HCAL - 
     p   9.08 pT   3.64 eta -1.565 phi -2.065 | ECAL - | HCAL 36.77 GeV at 0.1670 
     p   5.84 pT   2.09 eta -1.686 phi -1.822 | ECAL - | HCAL 36.77 GeV at 0.1561 
     p   5.12 pT   1.48 eta -1.914 phi -1.851 | ECAL - | HCAL 13.77 GeV at 0.1223 
     p   4.30 pT   1.28 eta -1.883 phi -2.159 | ECAL 1.58 GeV at 0.0090 | HCAL 5.52 GeV at 0.0720 
     p   3.93 pT   1.45 eta -1.650 phi -2.318 | ECAL 1.59 GeV at 0.0130 | HCAL 1.68 GeV at 0.1433 
     p   3.87 pT   1.38 eta -1.695 phi -1.704 | ECAL - | HCAL 1.44 GeV at 0.1607 
     p   3.43 pT   1.39 eta -1.551 phi -1.755 | ECAL - | HCAL 12.10 GeV at 0.2075 
     p   3.16 pT   1.31 eta -1.526 phi -1.926 | ECAL - | HCAL 12.10 GeV at 0.1048 
   worked example: the track of p 32.35 GeV (pT 13.21), charge 1
     ClosestApproach z 3.090 cm, momentum 32.35 GeV (eta -1.5444, phi -2.0813)
     ECALEntrance    eta -1.5358 phi -2.1433  R  144.9 cm  z  -320.9 cm
     ECALShowerMax   eta -1.5361 phi -2.1450  R  148.8 cm  z  -329.7 cm
     HCALEntrance    eta -1.5378 phi -2.1587  R  180.4 cm  z  -400.5 cm
     HCALExit        eta -1.5406 phi -2.1883  R  248.9 cm  z  -554.1 cm
     ECALShowerMax - ECALEntrance: 9.59 cm (0.89 cm x (7.3 + ln 32.35) = 9.59 cm, not behind the preshower)
     linked ECAL cluster: E 3.54 GeV, eta -1.5222 phi -2.1452, 2 crystals, layer -2; distance 0.0138 (= Delta R from the point at ECALShowerMax: 0.0138)
       endcap test: the point inside a crystal whose corners are pushed out by (1 + 0.5/2/1.00) = 1.250 times their distance from its centre
     linked HCAL cluster: E 36.77 GeV, eta -1.5923 phi -2.1627, 21 cells; distance 0.0542, from the point a tenth of the way from the entrance to the exit (eta -1.5381, phi -2.1616)
       HCAL test: |deta| < (cell x (1.5 + 0.5/21) + 0.2 x 0.0027)/2, |dphi| < (cell x (1.5 + 0.5/21) + 0.2 x 0.0297)/2

-- 3. The blocks (step 3): the elements joined by their links
   5150 blocks; by size: 1: 4454, 2: 589, 3: 22, 4: 17, 5: 12, 6: 9, 7: 4, 8: 5, 9: 4, 10: 2, 11: 3, 12: 2, 13: 3, 14: 3, 15: 5, 16: 1, 17: 1, 18: 1, 19: 1, 22: 3, 23: 1, 27: 2, 35: 1, 95: 1, 126: 1, 130: 1, 187: 1, 255: 1
   by content (count, sum of track |p| and cluster E without PS/BREM/SC):
     preshower only          3583        0.00 GeV
     HF only                  799    40821.59 GeV
     tracks only              462      497.89 GeV
     ECAL only                148      212.37 GeV
     tracks + HCAL             92     3326.10 GeV
     HCAL only                 30       53.72 GeV
     tracks + ECAL + HCAL      24     3004.88 GeV
     tracks + ECAL             12       70.84 GeV
   the largest blocks:
     block  192: 255 elements (TRACK 177, GSF 2, BREM 22, SC 1, ECAL 10, PS1 9, PS2 13, HCAL 21); HCAL clusters 21, 388.5 GeV, |eta| 0.34-2.89; tracks 177, sum p 410.5 GeV
     block  280: 187 elements (TRACK 153, GSF 1, BREM 10, ECAL 2, PS1 3, PS2 4, HCAL 14); HCAL clusters 14, 326.0 GeV, |eta| 1.95-2.87; tracks 153, sum p 459.0 GeV
     block   19: 130 elements (TRACK 121, HCAL 9); HCAL clusters 9, 292.6 GeV, |eta| 2.24-2.84; tracks 121, sum p 262.3 GeV
     block  121: 126 elements (TRACK 107, GSF 1, BREM 10, HCAL 8); HCAL clusters 8, 172.4 GeV, |eta| 2.01-2.81; tracks 107, sum p 334.0 GeV
     block   96:  95 elements (TRACK 69, ECAL 3, PS1 9, PS2 9, HCAL 5); HCAL clusters 5, 186.2 GeV, |eta| 2.09-2.76; tracks 69, sum p 203.6 GeV
     block  104:  35 elements (TRACK 25, ECAL 1, PS1 2, PS2 5, HCAL 2); HCAL clusters 2, 72.8 GeV, |eta| 2.28-2.70; tracks 25, sum p 83.1 GeV
       HCAL cluster of block 192: E 67.5 GeV, eta 2.815, 256 cells, 10 tracks linked
       HCAL cluster of block 192: E 50.1 GeV, eta 2.779, 195 cells, 26 tracks linked
       HCAL cluster of block 280: E 77.5 GeV, eta -2.709, 171 cells, 12 tracks linked
       HCAL cluster of block 280: E 63.6 GeV, eta -2.783, 248 cells, 23 tracks linked
       HCAL cluster of block 19: E 66.2 GeV, eta 2.764, 199 cells, 20 tracks linked
       HCAL cluster of block 19: E 62.3 GeV, eta 2.789, 280 cells, 22 tracks linked
   the blocks of the b jet (an element within Delta R < 0.4: tracks by direction, clusters by position): 28
     block 4242: 22 elements (TRACK 3, GSF 1, BREM 15, ECAL 2, HCAL 1), 6 in the cone; tracks p 87.49, ECAL 28.33, HCAL 29.11, HF 0.00 GeV
     block  148:  8 elements (TRACK 5, ECAL 2, HCAL 1), 5 in the cone; tracks p 52.56, ECAL 4.24, HCAL 36.77, HF 0.00 GeV
     block  534:  1 elements (TRACK 1), 1 in the cone; tracks p 17.97, ECAL 0.00, HCAL 0.00, HF 0.00 GeV
     block 2889:  2 elements (ECAL 1, PS2 1), 1 in the cone; tracks p 0.00, ECAL 15.48, HCAL 0.00, HF 0.00 GeV
     block 4241:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 10.31, HCAL 0.00, HF 0.00 GeV
     block  121: 126 elements, 7 in the cone: one of the large blocks above (tracks sum p 364.2, ECAL 0.0, HCAL 172.4 GeV)
     block  367:  6 elements (TRACK 5, HCAL 1), 3 in the cone; tracks p 17.06, ECAL 0.00, HCAL 1.44, HF 0.00 GeV
     block  281:  4 elements (TRACK 3, HCAL 1), 2 in the cone; tracks p 10.42, ECAL 0.00, HCAL 12.10, HF 0.00 GeV
     block 4234:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 6.02, HCAL 0.00, HF 0.00 GeV
     block 4235:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 5.70, HCAL 0.00, HF 0.00 GeV
     block  171:  6 elements (TRACK 1, ECAL 1, PS1 1, PS2 2, HCAL 1), 2 in the cone; tracks p 3.93, ECAL 1.59, HCAL 1.68, HF 0.00 GeV
     block 4239:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 5.19, HCAL 0.00, HF 0.00 GeV
     block  512:  3 elements (TRACK 2, HCAL 1), 1 in the cone; tracks p 7.75, ECAL 0.00, HCAL 13.77, HF 0.00 GeV
     block   11: 13 elements (TRACK 8, ECAL 1, PS2 3, HCAL 1), 1 in the cone; tracks p 22.42, ECAL 1.58, HCAL 5.52, HF 0.00 GeV
     block 4240:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 3.69, HCAL 0.00, HF 0.00 GeV
     block  280: 187 elements, 2 in the cone: one of the large blocks above (tracks sum p 609.4, ECAL 6.1, HCAL 326.0 GeV)
     block  435:  2 elements (TRACK 1, HCAL 1), 1 in the cone; tracks p 2.65, ECAL 0.00, HCAL 2.05, HF 0.00 GeV
     block  434:  4 elements (TRACK 3, HCAL 1), 1 in the cone; tracks p 7.95, ECAL 0.00, HCAL 4.73, HF 0.00 GeV
     block 4248:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 1.55, HCAL 0.00, HF 0.00 GeV
     block 4246:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 1.52, HCAL 0.00, HF 0.00 GeV
     block  259: 11 elements (TRACK 9, ECAL 1, HCAL 1), 1 in the cone; tracks p 18.82, ECAL 1.54, HCAL 11.28, HF 0.00 GeV
     block 4206:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 1.32, HCAL 0.00, HF 0.00 GeV
     block   96:  95 elements, 1 in the cone: one of the large blocks above (tracks sum p 203.6, ECAL 17.5, HCAL 186.2 GeV)
     block 4200:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 1.28, HCAL 0.00, HF 0.00 GeV
     block   44: 15 elements (TRACK 14, HCAL 1), 1 in the cone; tracks p 25.04, ECAL 0.00, HCAL 38.45, HF 0.00 GeV
     block 4187:  1 elements (ECAL 1), 1 in the cone; tracks p 0.00, ECAL 1.08, HCAL 0.00, HF 0.00 GeV
     block  167:  1 elements (TRACK 1), 1 in the cone; tracks p 1.02, ECAL 0.00, HCAL 0.00, HF 0.00 GeV
     block  532:  1 elements (TRACK 1), 1 in the cone; tracks p 1.02, ECAL 0.00, HCAL 0.00, HF 0.00 GeV
     sum over these blocks: tracks 1453.26, ECAL 114.00, HCAL 841.41, HF 0.00 GeV
   the blocks of the bbar jet (an element within Delta R < 0.4: tracks by direction, clusters by position): 18
     block 4596:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 1894.35 GeV
     block 4389:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 241.07 GeV
     block 5134:  1 elements (HFHAD 1), 1 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 204.23 GeV
     block 4537:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 199.26 GeV
     block 4409:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 118.08 GeV
     block 4486:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 93.78 GeV
     block 4441:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 58.23 GeV
     block 4557:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 56.81 GeV
     block 4381:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 55.86 GeV
     block 4397:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 54.73 GeV
     block 4484:  2 elements (HFEM 1, HFHAD 1), 1 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 74.73 GeV
     block 4538:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 35.77 GeV
     block 4485:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 30.04 GeV
     block 4405:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 27.93 GeV
     block 4408:  2 elements (HFEM 1, HFHAD 1), 1 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 36.20 GeV
     block 4413:  2 elements (HFEM 1, HFHAD 1), 2 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 22.46 GeV
     block 4412:  1 elements (HFEM 1), 1 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 20.23 GeV
     block 5090:  1 elements (HFHAD 1), 1 in the cone; tracks p 0.00, ECAL 0.00, HCAL 0.00, HF 6.50 GeV
     sum over these blocks: tracks 0.00, ECAL 0.00, HCAL 0.00, HF 3230.26 GeV

-- 4. The truth of the tracks (the dump of chapter 17: the collision of the tracking particle of each track)
   the tracks of the b jet (direction within Delta R < 0.4): 29, no particle 1 (pT 0.67 GeV), pileup 20 (pT 15.37 GeV), signal 8 (pT 50.04 GeV)
     p  32.35 pT 13.21: signal      collision   0, pdg   211, true pT 13.31; its block   8 elements
     p  28.31 pT 11.34: signal      collision   0, pdg    11, true pT 11.87; its block  22 elements
     p  26.78 pT 11.05: signal      collision   0, pdg  -211, true pT 11.00; its block  22 elements
     p  17.97 pT  6.96: signal      collision   0, pdg  -211, true pT  6.85; its block   1 elements
     p   9.08 pT  3.64: signal      collision   0, pdg   -11, true pT  5.86; its block   8 elements
     p   5.84 pT  2.09: signal      collision   0, pdg   211, true pT  2.14; its block   8 elements
     p   5.12 pT  1.48: pileup      collision  14, pdg   211, true pT  1.55; its block   3 elements
     p   4.30 pT  1.28: signal      collision   0, pdg    11, true pT  1.49; its block  13 elements
     p   3.93 pT  1.45: pileup      collision  52, pdg  -211, true pT  1.49; its block   6 elements
     p   3.87 pT  1.38: pileup      collision  44, pdg  -211, true pT  1.35; its block   6 elements
     p   3.43 pT  1.39: pileup      collision  26, pdg   211, true pT  1.40; its block   4 elements
     p   3.16 pT  1.31: pileup      collision  24, pdg   211, true pT  1.31; its block   4 elements
   blocks with a track of the signal: 76; with tracks of the signal and of a pileup collision: 44
   the blocks of the b jet with tracks of the signal and of pileup: 7 of 28 (block 259: 11 elements, block 11: 13 elements, block 44: 15 elements, block 4242: 22 elements, block 96: 95 elements, block 121: 126 elements, block 280: 187 elements)
   the blocks of the b jet with tracks of the signal (at most 40 elements): each track, its truth, its links
     block 4242 (22 elements; ECAL 23.35, 4.97; HCAL 29.11 GeV)
       track p  28.31 pT 11.34: signal      collision   0 pdg    11 | links: ECAL 23.35 at 0.0005, GSF 30.80 at 0.0010, HCAL 29.11 at 0.0844
       track p   1.59 pT  0.97: pileup      collision  20 pdg  -321 | links: HCAL 29.11 at 0.2095
       track p  26.78 pT 11.05: signal      collision   0 pdg  -211 | links: HCAL 29.11 at 0.0517
     block 44 (15 elements; ECAL -; HCAL 38.45 GeV)
       track p   6.05 pT  0.84: pileup      collision  47 pdg   211 | links: HCAL 38.45 at 0.2684
       track p   5.83 pT  0.77: pileup      collision  20 pdg   211 | links: HCAL 38.45 at 0.0855
       track p   3.19 pT  0.46: pileup      collision  16 pdg   321 | links: HCAL 38.45 at 0.0927
       track p   0.94 pT  0.88: signal      collision   0 pdg  -211 | links: HCAL 38.45 at 0.1386
       track p   0.59 pT  0.48: pileup      collision   3 pdg   211 | links: HCAL 38.45 at 0.2436
       track p   1.51 pT  0.26: pileup      collision  50 pdg -2212 | links: HCAL 38.45 at 0.1229
       track p   0.52 pT  0.51: pileup      collision  29 pdg   321 | links: HCAL 38.45 at 0.2306
       track p   1.14 pT  0.33: pileup      collision  47 pdg  -211 | links: HCAL 38.45 at 0.4031
       track p   1.30 pT  0.36: pileup      collision  33 pdg  -211 | links: HCAL 38.45 at 0.3616
       track p   0.30 pT  0.29: pileup      collision  31 pdg  -211 | links: HCAL 38.45 at 0.1271
       track p   1.14 pT  0.41: pileup      collision  45 pdg   211 | links: HCAL 38.45 at 0.2710
       track p   0.36 pT  0.36: signal      collision   0 pdg  -211 | links: HCAL 38.45 at 0.1740
       track p   1.63 pT  0.29: no particle collision   - pdg     - | links: HCAL 38.45 at 0.1998
       track p   0.53 pT  0.40: pileup      collision  47 pdg -2212 | links: HCAL 38.45 at 0.2570
     block 11 (13 elements; ECAL 1.58; HCAL 5.52 GeV)
       track p   3.86 pT  1.00: pileup      collision  20 pdg   211 | links: HCAL 5.52 at 0.1953
       track p   3.81 pT  0.93: signal      collision   0 pdg  -211 | links: HCAL 5.52 at 0.2019
       track p   3.77 pT  0.88: pileup      collision  55 pdg   321 | links: HCAL 5.52 at 0.2115
       track p   1.82 pT  0.68: pileup      collision  42 pdg  -211 | links: HCAL 5.52 at 0.0539
       track p   4.30 pT  1.28: signal      collision   0 pdg    11 | links: ECAL 1.58 at 0.0090, HCAL 5.52 at 0.0720
       track p   1.71 pT  0.54: pileup      collision  64 pdg  -211 | links: HCAL 5.52 at 0.2729
       track p   2.13 pT  0.82: pileup      collision  20 pdg   211 | links: HCAL 5.52 at 0.1281
       track p   1.03 pT  0.93: pileup      collision  43 pdg  -211 | links: HCAL 5.52 at 0.1858
     block 259 (11 elements; ECAL 1.54; HCAL 11.28 GeV)
       track p   2.26 pT  0.65: signal      collision   0 pdg   211 | links: HCAL 11.28 at 0.2032
       track p   3.25 pT  0.69: pileup      collision  26 pdg  -211 | links: HCAL 11.28 at 0.1905
       track p   1.40 pT  0.54: pileup      collision  57 pdg   211 | links: ECAL 1.54 at 0.0443, HCAL 11.28 at 0.1655
       track p   1.37 pT  0.57: no particle collision   - pdg     - | links: HCAL 11.28 at 0.1619
       track p   0.74 pT  0.60: pileup      collision  53 pdg   211 | links: HCAL 11.28 at 0.1893
       track p   0.58 pT  0.57: pileup      collision  57 pdg   211 | links: HCAL 11.28 at 0.1443
       track p   2.44 pT  0.71: signal      collision   0 pdg   211 | links: HCAL 11.28 at 0.1495
       track p   3.14 pT  0.70: pileup      collision   7 pdg  -211 | links: HCAL 11.28 at 0.1499
       track p   3.64 pT  0.85: pileup      collision  52 pdg   211 | links: HCAL 11.28 at 0.1586
     block 148 (8 elements; ECAL 0.70, 3.54; HCAL 36.77 GeV)
       track p   3.44 pT  1.57: signal      collision   0 pdg  -211 | links: HCAL 36.77 at 0.1102
       track p   5.84 pT  2.09: signal      collision   0 pdg   211 | links: HCAL 36.77 at 0.1561
       track p   9.08 pT  3.64: signal      collision   0 pdg   -11 | links: HCAL 36.77 at 0.1670
       track p  32.35 pT 13.21: signal      collision   0 pdg   211 | links: ECAL 3.54 at 0.0138, HCAL 36.77 at 0.0542
       track p   1.85 pT  0.97: signal      collision   0 pdg   211 | links: ECAL 0.70 at 0.0370, HCAL 36.77 at 0.0798
     block 532 (1 elements; ECAL -; HCAL - GeV)
       track p   1.02 pT  0.47: signal      collision   0 pdg   211 | links: none
     block 534 (1 elements; ECAL -; HCAL - GeV)
       track p  17.97 pT  6.96: signal      collision   0 pdg  -211 | links: none
   the tracks of the b jet above pT 3 GeV without a calorimeter link: the nearest clusters
     track p 17.97 pT 6.96 (signal): ECAL 10.31 GeV at Delta R 0.036 from its point; HCAL 29.11 GeV at Delta R 0.079 from its point
   the tracks of the b jet with 1.48 < |eta| < 3.0 (the window of the HGCAL linking of Phase-2): 23 of 29; pT > 1 GeV: 12 (pT 56.58 GeV), below: 11 (pT 6.05 GeV)
```

```
links page: TRACK:HCAL 34, BREM:ECAL 22, GSF:BREM 15, TRACK:ECAL 4, GSF:HCAL 1, GSF:ECAL 1, TRACK:GSF 1
blocks page: 28 blocks with an element in the cone of the b jet
etaphi page: alone (1) 718, 2 to 5 1348, 6 to 40 488, more than 40 643
  page block_20_PFBlock_elements_run1_event1.png
  page block_20_PFBlock_links_run1_event1.png
  page block_20_PFBlock_blocks_run1_event1.png
  page block_20_PFBlock_hf_run1_event1.png
  page block_20_PFBlock_sizes_run1_event1.png
  page block_20_PFBlock_etaphi_run1_event1.png
```

### 4.3 The parameters (`params_20_PFBlock.txt`)

| module | parameter | value |
|---|---|---|
| `particleFlowBlock` (`PFBlockProducer`) | `elementImporters` | `GSFTrackImporter` (`pfTrackElec`), `ConvBremTrackImporter` (`pfTrackElec`), `SuperClusterImporter` (`particleFlowSuperClusterECAL` barrel and endcap with preshower), `ConversionTrackImporter` (`pfConversions`), `NuclearInteractionTrackImporter` (`pfDisplacedTrackerVertex`), `GeneralTracksImporter` (`pfTrack`), `ECALClusterImporter` (`particleFlowClusterECAL`), `GenericClusterImporter` x 5 (`particleFlowClusterHCAL`, `particleFlowBadHcalPseudoCluster`, `particleFlowClusterHO`, `particleFlowClusterHF`, `particleFlowClusterPS`) |
| `GeneralTracksImporter` | `trackQuality`; `DPtOverPtCuts_byTrackAlgo`; `NHitCuts_byTrackAlgo`; `useIterativeTracking`; `muonSrc`; `muonMaxDPtOPt`; `cleanBadConvertedBrems`; `vetoEndcap` | highPurity; 10, 10, 10, 10, 10, 5; 3 x 6; True; `muons1stStep`; 1; True; False |
| `SuperClusterImporter` | `minSuperClusterPt`; `maximumHoverE`; `minPTforBypass`; `usePFThresholdsFromDB` | 10 GeV; 0.5; 100 GeV; True |
| `linkDefinitions` | the linkers, `useKDTree` | `PS1:ECAL`, `PS2:ECAL`, `TRACK:ECAL`, `TRACK:HCAL` (KD-tree); `TRACK:HO`, `ECAL:HCAL`, `HCAL:HO`, `HFEM:HFHAD`, `TRACK:TRACK`, `ECAL:ECAL`, `GSF:ECAL`, `TRACK:GSF`, `GSF:BREM`, `GSF:GSF`, `ECAL:BREM`, `GSF:HCAL`, `HCAL:BREM`, `SC:ECAL` (no KD-tree) |
| `TRACK:HCAL` | `trajectoryLayerEntrance`, `trajectoryLayerExit`, `nMaxHcalLinksPerTrack` | `HCALEntrance`, `HCALExit`, 1 |
| `ECAL:HCAL` | `minAbsEtaEcal` | 2.5 |
| `pfTrack` (`PFTrackProducer`) | `TkColList`, `GsfTrackModuleLabel`, `MuColl`, `PrimaryVertexLabel`, `TrajInEvents`, `GsfTracksInEvents` | `generalTracks`, `electronGsfTracks`, `muons1stStep`, `offlinePrimaryVertices`, False, True |

The full effective configuration of the five modules, as the job ran them, is in
`test/20_PFBlock/out/params_20_PFBlock.txt`.

The C++ behind the parameters (`R` = `$CMSSW_RELEASE_BASE/src`, `P` = `R/RecoParticleFlow`):
`P/PFTracking/src/PFTrackAlgoTools.cc` lines 6-43 (the index of the iteration), 248-262 (`goodPtResolution`);
`P/PFProducer/plugins/importers/GeneralTracksImporter.cc` lines 166-175 (a potential muon bypasses the test);
`P/PFTracking/src/PFTrackTransformer.cc` line 145 (the shower maximum: `PFCluster::getDepthCorrection(E, isBelowPS,
false)`), `R/DataFormats/ParticleFlowReco/interface/PFCluster.h` lines 155-158 (0.89 cm x (7.3 + ln E), 4.0 behind
the preshower); `P/PFClusterTools/src/LinkByRecHit.cc` (the test of a track against the cells of a cluster, ECAL and
HCAL enlargements, the HF EM-HAD distance, lines 505-516); `P/PFProducer/plugins/linkers/TrackAndHCALLinker.cc` line 121
(the point a tenth of the way from the entrance to the exit); `ECALAndECALLinker.cc` (two clusters of one
supercluster); `TrackAndTrackLinker.cc` (a common displaced vertex, conversion or V0: distance 1);
`P/PFProducer/src/PFBlockAlgo.cc` (the pairs, the union-find, `packLinks`).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 20.2 | `block_20_PFBlock_elements_run1_event1.png` | step 1: the elements of the event in eta-phi, by kind |
| 20.3 | `block_20_PFBlock_links_run1_event1.png` | step 2: the b jet: tracks at ECALShowerMax and the HCAL entrance, the crystals and cells of the clusters, the links |
| 20.4 | `block_20_PFBlock_blocks_run1_event1.png` | step 3: the blocks of the b jet, one colour each |
| 20.5 | `block_20_PFBlock_hf_run1_event1.png` | step 3: the bbar jet in the HF: the EM-HAD pairs |
| (not in the text) | `block_20_PFBlock_sizes_run1_event1.png` | step 3: the blocks by number of elements, by content, the five largest |
| 20.6 | `block_20_PFBlock_etaphi_run1_event1.png` | ledger: every element coloured by the size of its block |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The configurations compared (no cmsRun job; `process.dumpPython()` of every module of each configuration, one file per
label, `p2mods/` and `r3mods/`, made by `dumpmods.py`; schedule membership checked with
`insched.py`, which lists the modules of every path and end path with their tasks):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:p2.root --python_filename p2_recopat_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:r3.root --python_filename r3_recopat_cfg.py --no_exec
python3 dumpmods.py p2_recopat_cfg.py p2mods ; python3 dumpmods.py r3_recopat_cfg.py r3mods
# the 2025 job the book ran, the same modules dumped and compared with r3mods:
python3 dumpbook.py test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py book \
  particleFlowBlock pfTrack particleFlowSuperClusterECAL particleFlowClusterECAL particleFlowTmp
conddb list 150X_mcRun3_2025_realistic_v1 | grep HcalPFCuts   # HcalPFCuts_2025_mc
conddb list 150X_mcRun4_realistic_v1      | grep HcalPFCuts   # HcalPFCuts_2023_V1.0_mc (not read: es_prefer_hcalHardcode)
```

The global tags: `150X_mcRun4_realistic_v1` (`p2mods/_globaltag.txt`), `150X_mcRun3_2025_realistic_v1`
(`r3mods/_globaltag.txt`). The block reads one payload of its own, `HcalPFCutsRcd` (label `withTopo`) in the
SuperClusterImporter; in 2025 `HcalPFCuts_2025_mc`, in Phase-2 the hardcoded values (`p2mods/es_hardcode.py` line 249:
`'PFCuts'` in `toGet`; `r3mods/es_hardcode.py` line 230: `toGet = 'GainWidths'` only; `es_prefer_hcalHardcode` in
both `_es_prefer.txt`), as in chapter 19, section 4.5.

The result of the comparison (module by module; all listed modules are in the schedule of both configurations unless
said otherwise):

```
pfTrack SAME; pfTrackElec SAME; pfConversions SAME; pfDisplacedTrackerVertex SAME; particleFlowDisplacedVertex SAME;
particleFlowDisplacedVertexCandidate SAME; pfV0 SAME; muons1stStep SAME; particleFlowSuperClusterECAL SAME;
particleFlowClusterHCAL SAME; particleFlowClusterHBHE SAME; particleFlowClusterHF SAME; particleFlowClusterHO SAME;
particleFlowClusterPS SAME; particleFlowBadHcalPseudoCluster SAME;
particleFlowClusterECAL DIFF (inputECAL: particleFlowTimeAssignerECAL in Phase-2, particleFlowClusterECALUncorrected in 2025)
particleFlowBlock DIFF (43 changed lines):
  GeneralTracksImporter, ConvBremTrackImporter, ConversionTrackImporter, NuclearInteractionTrackImporter:
    Phase-2 vetoEndcap=True, vetoMode=2, vetoSrc=pfTICL; 2025 vetoEndcap=False   (p2mods lines 14-16, 34-36, 41-43, 61-63)
  Phase-2 only: TrackTimingImporter (tofPID:t0, tofPID:sigmat0, mtdTrackQualityMVA:mtdQualMVA, threshold 0.5,
    useTimeQuality True; the GSF maps the same tofPID maps)                        (p2mods lines 90-100)
  Phase-2 only: TRACK:HFEM and TRACK:HFHAD, TrackAndHCALLinker, VFcalEntrance, no exit, nMaxHcalLinksPerTrack -1,
    useKDTree True                                                                 (p2mods lines 199-214)
  identical: DPtOverPtCuts_byTrackAlgo 10,10,10,10,10,5; NHitCuts_byTrackAlgo 3 x 6; trackQuality highPurity;
    SuperClusterImporter maximumHoverE 0.5, minPTforBypass 100, minSuperClusterPt 10, usePFThresholdsFromDB True,
    source_ee particleFlowSuperClusterECAL:particleFlowSuperClusterECALEndcapWithPreshower;
    TRACK:HCAL nMaxHcalLinksPerTrack 1; ECAL:HCAL minAbsEtaEcal 2.5; PS1:ECAL, PS2:ECAL; GSFTrackImporter (no veto)
    (p2mods lines 23-25, 46-53, 121, 134; r3mods lines 21-23, 40-47, 102, 115)
particleFlowTmp DIFF (Phase-2: PFCandidateListMerger of particleFlowTmpBarrel and pfTICL; chapter 21)
book 2025 job == r3 dump for particleFlowBlock, pfTrack, particleFlowSuperClusterECAL, particleFlowClusterECAL, particleFlowTmp
In the Phase-2 schedule only: pfTICL, ticlTrackstersMerge, tofPID, mtdTrackQualityMVA, trackExtenderWithMTD,
  particleFlowTimeAssignerECAL, particleFlowSuperClusterHGCal, particleFlowTmpBarrel, simPFProducer
In both schedules: ecalPreshowerDigis, ecalPreshowerRecHit, particleFlowRecHitPS, particleFlowClusterPS,
  ecalDrivenElectronSeeds, electronGsfTracks, pfTrackElec
ecalDrivenElectronSeeds DIFF: Phase-2 allowHGCal True, endcapSuperClusters particleFlowSuperClusterHGCal
  (2025: particleFlowSuperClusterECAL:particleFlowSuperClusterECALEndcapWithPreshower)   (p2mods lines 19, 27)
No module of the Phase-2 configuration names SCAndHGCalLinker, GSFAndHGCalLinker or HGCalandBREMLinker
  (grep -l 'HGCalLinker\|HGCalandBREMLinker' p2mods/*.py: no file)
Track iterations merged into generalTracks:
  Phase-2 earlyGeneralTracks (p2mods lines 10-13): initialStep, highPtTripletStep, jetCoreRegionalStep, lowPtQuadStep,
    lowPtTripletStep, detachedQuadStep, pixelPairStep; preDuplicateMergingGeneralTracks (line 10): + muonSeededTracksInOut/OutIn
  2025 earlyGeneralTracks (r3mods lines 27-31): the same + detachedTripletStep, mixedTripletStep, pixelLessStep, tobTecStep
    (11); preDuplicateMergingGeneralTracks (r3mods line 20): + muonSeededTracksInOut/OutIn + displacedRegionalStepTracks
Phase-2 high-purity eta limits (effective selectors): initialStep, highPtTripletStep, jetCoreRegionalStep 4.1;
  lowPtQuadStep, lowPtTripletStep, detachedQuadStep 4.0; pixelPairStep and muonSeeded no limit (9999)
pfTICL (p2mods): isTICLv5 False, useMTDTiming True, timingQualityThreshold 0.5
ticlTrackstersMerge (p2mods line 18): cutTk '1.48 < abs(eta) < 3.0 && pt > 1. && quality("highPurity") &&
  hitPattern().numberOfLostHits("MISSING_OUTER_HITS") < 5'
```

The claims of section 20.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`; `PFP` =
`R/RecoParticleFlow/PFProducer`):

- Opening: the default Phase-2 version and its conditions as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
  section 4.5); the module comparison above; the three modifiers in `PFP/python/particleFlowBlock_cfi.py`: `phase2_hgcal`
  lines 15-38, `phase2_tracker` lines 40-65, `phase2_timing` / `phase2_timing_layer` lines 67-105 (the timing-layer
  importer lines 80-95, applied lines 102-105; the effective dump has only the timing-layer version, with `tofPID`).
- P1, the endcap to TICL: veto mode 2 = `pfCandidateCollection` (`PFP/interface/BlockElementImporterBase.h` line 29);
  `particleFlowBlock_cfi.py` line 32 (`vetoMode = cms.uint32(2), # pfTICL candidate list`);
  `PFP/plugins/importers/GeneralTracksImporter.cc` lines 87-94 (veto list from the PF candidates' track refs), 187-197
  (veto applied; the muon exception of line 193 is for mode 0 only); the same for the three other importers in
  `PFP/plugins/importers/TrackFromParentImporter.h` lines 94-125; TICL track selection
  `R/RecoHGCal/TICL/plugins/LinkingAlgoByDirectionGeometric.cc` lines 295-299 (`if (!cutTk_((tk)) or muId != -1)
  continue;`), default cut lines 571-573, effective cut in `p2mods/ticlTrackstersMerge.py` line 18;
  `R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` lines 407-415 ("Tracks with no linked tracksters are promoted
  to charged hadron candidates"); every TICL candidate becomes a pfTICL candidate with its track ref
  (`R/RecoHGCal/TICL/plugins/PFTICLProducer.cc` lines 98-146, no `continue`); the HGCAL linkers exist in
  `PFP/plugins/linkers/` (`SCAndHGCalLinker.cc`, `GSFAndHGCalLinker.cc`, `HGCalandBREMLinker.cc`) and are named by
  no Phase-2 module (above); no HGCAL importer in `p2mods/particleFlowBlock.py` lines 4-101;
  `R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py` lines 22-31 (`SelectedCalos`: HCAL, ZDC,
  EcalBarrel, TOWER, HGCalEESensitive, HGCalHESiliconSensitive, HGCalHEScintillatorSensitive);
  `R/RecoEgamma/EgammaElectronProducers/python/ecalDrivenElectronSeeds_cff.py` lines 16-21; the Phase-2
  `particleFlowSuperClusterHGCal` is built from `particleFlowClusterHGCal` (`p2mods/particleFlowSuperClusterHGCal.py`
  line 10); `PFP/plugins/importers/GSFTrackImporter.cc` line 37 (loop on GSF tracks), lines 44-50 (ECAL-driven seed,
  "explicitly veto HGCal super clusters", seed DetId HGCalEE / HGCalHSi / HGCalHSc / Forward -> `continue`: neither
  the GSF element (line 91) nor its brems (lines 93-100) are created); event facts (section 4.2): b jet at eta
  -1.59, 7258 elements, PS1 1821, PS2 1893.
- P2, the track-HF links: Phase-2 high-purity limit `R/RecoTracker/IterativeTracking/python/InitialStep_cff.py` lines
  385 (`trackingPhase2PU140.toModify(initialStepSelector, ...`) and 417-418 (`min_eta = -4.1, max_eta = 4.1`);
  `R/RecoParticleFlow/PFTracking/src/PFTrackTransformer.cc` lines 219-230 (B = 0 at line 220, "assume B=0 works ok for
  extrapolation to HF"); `R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc` lines 505-526
  (`setPropagationConditions(400.0, 1114.95, ...)`, acceptance cos^2 theta 0.99014 to 0.9998755, eta 3.0 to 5.2);
  `PFP/plugins/linkers/TrackAndHCALLinker.cc` lines 22-29 (VFcalEntrance without exit is allowed), 105-109;
  `PFP/plugins/kdtrees/KDTreeLinkerTrackHcal.cc` lines 78-79 (`cristalPhiEtaMaxSize_ = 0.2`, `phiOffset_ = 0.32`),
  162 (region -3..3), 194-206 (envelope `0.2*(1.5+0.5) + 0.2*|dHeta|` = 0.4 without exit), 235-239 (link if within
  `rhsize*(1.5+0.5/n)/2`: 1 cell for n = 1, 0.75 cell for large n), 257-266 (`nMaxHcalLinksPerTrack < 0`: all
  links kept), 270-326 (otherwise the N closest by `computeDist`); `particleFlowBlock_cfi.py` lines 50 and 59
  (comments); `R/CommonTools/RecoAlgos/interface/KDTreeLinkerAlgo.h` lines 151-166 (`build` never uses `region`);
  `R/RecoParticleFlow/PFClusterTools/src/LinkByRecHit.cc` lines 495-517 (`dist2 < 0.1` in cm^2, i.e. 3.16 mm, comment
  "less than one mm"), used by `PFP/plugins/linkers/HFEMAndHFHADLinker.cc` line 35; event facts (section 4.2): HFEM
  662, HFHAD 693, no TRACK:HF link in 2025, bbar jet at eta -3.75.
- P3, geometry and tolerances: `BaseParticlePropagator.cc` lines 412-448 (preshower layers 1 and 2: `129.0, 303.353`
  and `129.0, 307.838`, comment "New position of the preshower as of CMSSW_1_7_X" lines 420 and 439), 450-474 (ECAL
  entrance `129.0, 320.9`, endcap corner `152.6, 320.9` above eta 1.479, no success above eta 3; "Geometry taken from
  CMS ECAL TDR" line 454), 476-503 (HCAL entrance `177.5, 335.0`, then `300.0, 400.458`; "Geometry taken from CMSSW_3_1_X
  xml (Sunanda)" line 480; eta 3 cut lines 497-500), 528-543 (HCAL exit `263.9, 554.1`), 545-564 (HO `387.6, 1000.0`,
  |z| < 700.25); `PFTrackTransformer.cc` lines 112-217 (the order PS1, PS2, ECAL entrance, shower max with
  `isBelowPS`, HCAL entrance, exit, HO for pT > 3); `LinkByRecHit.cc` lines 99-107 ("The link is computed between 0 and
  ~1 interaction length in HCAL"; entrance + 0.1 x (exit - entrance)), 130 (`horesolscale = 1.15`), 144 (700.25),
  183-196 (comment "PJ - 10-May-09"; |z| 300 cm), 238-254 ("blown up by 50% (HCAL) to 100% (ECAL) to include cracks &
  gaps"; HCAL `1.50 + 0.5/n`, + 0.2 |dHEta|; ECAL `2.00 + 1.0/(n * min(1, 0.5 pT))`), 304-308 (endcap polygon
  `1.00 + 0.50/(n min(1, 0.5 pT))`), 366-369 (PS pitch 0.19, length 6.1); `PFP/plugins/kdtrees/KDTreeLinkerTrackEcal.cc`
  lines 162 (envelope `cristalPhiEtaMaxSize_ * (2.0 + 1.0/min(1, pT/2))`), 196 and 209 (|z| 300), 199-203, 214-227;
  `PFP/interface/KDTreeLinkerBase.h` line 77 (`cristalPhiEtaMaxSize_ = 0.04`); `PFP/plugins/linkers/ECALAndHCALLinker.cc`
  lines 39-43 (`dist < 0.2`); no python parameter for any of them (`PFP/plugins/PFBlockProducer.cc` lines 340-349,
  the `linkDefinitions` description of `fillDescriptions` (from line 41): only `useKDTree`, the trajectory layers, `nMaxHcalLinksPerTrack`, `minAbsEtaEcal`,
  `useConvertedBrems`, `SuperClusterMatchByRef` are linker parameters); event facts (section 4.2): the five largest
  blocks 255, 187, 130, 126, 95 (HCAL endcap depth-1 rings); `PFP/src/PFBlockAlgo.cc` lines 148-170 (pair loop with the
  union-find short cut and the skip of type ranges without a linker), 217-259 (`packLinks`: every pair of a block).
- P4, the time: `particleFlowBlock_cfi.py` lines 80-95 (the timing-layer importer), 88-90 (the GSF comment), 102-105;
  `PFP/plugins/importers/TrackTimingImporter.cc` lines 59-69 (track: time set if `mtdQualMVA > 0.5`, else `setTime(0.,
  -1.)`), 75-84 (GSF: only if the map contains the GSF product id; the maps are keyed on `generalTracks`, `tofPID`
  `tracksSrc = generalTracks` in `p2mods/tofPID.py`); `p2mods/tofPID.py` (`t0Src`, `sigmat0Src` from
  `trackExtenderWithMTD`, `vtxsSrc = unsortedOfflinePrimaryVertices4D`); no importer other than TrackTimingImporter
  calls `setTime` (`grep -n "setTime\|time" PFP/plugins/importers/*.cc`); `R/DataFormats/ParticleFlowReco/interface/
  PFBlockElement.h` lines 51 (default `time_(0.f), timeError_(-1.f)`), 127-128 (`isTimeValid`: `timeError_ >= 0`);
  `grep -n -i time PFP/src/PFBlockAlgo.cc PFP/plugins/linkers/*.cc PFP/plugins/kdtrees/*.cc
  R/RecoParticleFlow/PFClusterTools/src/LinkByRecHit.cc` -> 0 lines; `PFP/src/PFAlgo.cc` lines 3189-3191 (track time to
  the charged hadron), 3337 ("*TODO* cluster time is not reliable at the moment, so only use track timing"); the ECAL
  cluster time of Phase-2: chapter 19, section 4.5.
- P5, the Run-2/Run-3 numbers: `PFP/plugins/PFBlockProducer.cc` lines 78-80 (0.5, 10.0, 100.0), 115-116 (the two
  vectors), 234-235 (`nMaxHcalLinksPerTrack` 1, "the max hcal links per track (negative values: no restriction)"), 249
  (`minAbsEtaEcal` 2.5); `GeneralTracksImporter.cc` lines 165-174 (potential muons bypass `goodPtResolution`);
  `R/RecoParticleFlow/PFTracking/src/PFTrackAlgoTools.cc` lines 6-43 (`dPtCut`: index map; `default` ->
  `cuts.at(5)`), 46-84 (`nHitCut`, the same map), 236-273 (`goodPtResolution`: quality, `trackerLayersWithMeasurement`
  line 248, `sigmaHad` line 251, the cut line 262); `displacedRegionalStep` (= 26,
  `R/DataFormats/TrackReco/interface/TrackBase.h` line 117) is not in `PFTrackAlgoTools.cc` (0 occurrences) and is
  merged into the 2025 general tracks (`r3mods/preDuplicateMergingGeneralTracks.py` line 20); the Phase-2 and 2025
  iterations above; event facts (section 4.2): TRACK 1695 of 1957 generalTracks, 1696 high purity; `ECALAndHCALLinker.cc`
  line 39; eta 1.479 comment `BaseParticlePropagator.cc` line 461 and the D110 calorimeters above (EcalBarrel only);
  `PFP/plugins/importers/SuperClusterImporter.cc` lines 20-23 and 61 (`ptFast` with the origin `_zero`), 112-134
  (`EgammaHcalIsolation`, `isBehindClusterSeed`, cone 0, `getHcalESumBc(..., hcalCuts)`), 133-136 (the cut);
  `particleFlowBlock_cfi.py` lines 107-110 (`hcalPfCutsFromDB` -> `usePFThresholdsFromDB = True`); the Phase-2 and
  2025 HCAL barrel PF thresholds: chapter 19, section 4.5; event facts (section 4.2): 2 SC elements, none from the SuperClusterImporter.

Not verified, and not claimed: what the Phase-2 settings would do to our event (no Phase-2 job was run; the text says
"would" and "could"; the two event numbers it uses come from `pfblocks_20_PFBlock.txt`, section 4: the 23 of 29
tracks of the b jet in 1.48 < |eta| < 3.0, 12 above pT 1 GeV, and the 44 of 76 blocks with tracks of the signal and of
pileup); how many endcap tracks
of a Phase-2 event pfTICL takes or leaves; whether the HCAL endcap is absent from the Phase-2 `HCAL` geometry (taken from
chapter 19, not checked here: the text only says the D110 calorimeter list has no ECAL endcap and no preshower); the
HF cell sizes (the text gives the tolerance in units of a cell only); the CPU time of `PFBlockAlgo` at 200 collisions
(only the pair loop is described); the meaning of the TICL acronym (not spelt out in the release; the text describes
what `RecoHGCal/TICL` does instead).

The per-module dumps (`p2mods/`, `r3mods/`: one file per module label) and the helper scripts named above were made in a scratch directory and are not kept: `python3 test/common/recoParams.py <cfg> <module>...` on the two configurations of the cmsDriver.py commands gives the same dumps.
