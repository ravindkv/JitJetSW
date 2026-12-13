# [E0] Chapter 17, Vertex: technical companion

The beam spot, the primary vertices (the track filter, the deterministic annealing in z, the adaptive fit), the choice
of the leading vertex and the association of the tracks to the vertices, compared with the true collisions. ONE sample,
the mixed event (Rule H of the Constitution). A reconstruction-step chapter (Rule L1: the layout of a checkpoint chapter
for a stage that neither changes the energy nor decides whether the event is kept). Script:
`test/17_Vertex/run_17_Vertex.sh`; everything it produces goes to `test/17_Vertex/out/`. Every number of
`doc/chapter/chapter_17_Vertex.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The vertices are the part `vertexreco` of `reconstruction_step` (`RecoVertex/Configuration/python/RecoVertex_cff.py`).
All vertex collections are in `FEVTDEBUGHLT`; `keepReco` (`python/recoKeep_cff.py`) adds nothing for this chapter.

| product | what | step |
|---|---|---|
| `offlineBeamSpot` (`reco::BeamSpot`) | the beam spot of the global tag | 1 |
| `unsortedOfflinePrimaryVertices`, `unsortedOfflinePrimaryVertices:WithBS` | the vertices after the annealing and the fit, without and with the beam-spot constraint (sorted by the sum of the pt^2 of their tracks, `VertexHigherPtSquared`) | 2, 3 |
| `offlinePrimaryVertices`, `offlinePrimaryVerticesWithBS` | the same, sorted by the score | 4 |
| `firstStepPrimaryVertices` | the vertices of the tracks of the first iteration, for the tracking (chapter 16) | 3 (aside) |
| `mix:MergedTrackTruth` (`TrackingVertex`) | the truth: the first tracking vertex of each collision of crossing 0 is its point | all |

The score and the association of the tracks are computed inside `offlinePrimaryVertices` and not written: the job of
section 2 makes them again.

## 2. The cmsRun on the python config

`test/17_Vertex/vertexAssoc_17_Vertex_cfg.py` (process `VTX17`, era `Run3_2025`, global tag
`auto:phase1_2025_realistic`), run in `out/`:

```
cmsRun ../vertexAssoc_17_Vertex_cfg.py inputFiles=file:<J>/test/15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=assoc_17_Vertex.root eventsToProcess=1:1:1
```

- It loads `RecoVertex/Configuration/python/RecoVertex_cff.py` and `CommonTools/ParticleFlow/python/goodOfflinePrimaryVertices_cfi.py`
  and pins every input to the RECO file by its process name (`generalTracks::RECO`,
  `unsortedOfflinePrimaryVertices::RECO`, `offlinePrimaryVertices::RECO`, `ak4CaloJetsForTrk::RECO`,
  `ak4PFJets::RECO`), because the modules it loads define the same labels in `VTX17`.
- Path: `trackWithVertexRefSelectorBeforeSorting` (`TrackWithVertexRefSelector`: highPurity, pt > 0.3 GeV, within
  `zetaVtx = 1` cm and `rhoVtx = 0.2` cm of a vertex) + `trackRefsForJetsBeforeSorting` (`ChargedRefCandidateProducer`,
  `particleType = 'pi+'`) + `pvRECO` (a clone of `offlinePrimaryVertices` on the RECO vertices) +
  `goodOfflinePrimaryVertices` + `pvJME` (a clone with the `assignment` PSet and `qualityForPrimary` of
  `primaryVertexAssociationJME`, `CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`, jets `ak4PFJets`, vertices
  `goodOfflinePrimaryVertices`, `produceAssociationToOriginalVertices = True`, `produceSortedVertices = False`).
- Output `assoc_17_Vertex.root`, `keep *_*_*_VTX17`: `pvRECO` (`vector<reco::Vertex>`, `ValueMap<float>` = the score,
  `Association<vector<reco::Vertex>>` and `ValueMap<int>` = the vertex and quality of each candidate),
  `pvJME:original` (the association and quality to `goodOfflinePrimaryVertices`), `goodOfflinePrimaryVertices`,
  `trackRefsForJetsBeforeSorting`. Log: `assoc_17_Vertex.log`.
- Check: `vertices_17_Vertex.py` compares `pvRECO` with `offlinePrimaryVertices` of the file (same z and number of
  tracks, vertex by vertex): `True`.

## 3. The analyzer configs

```
cd $J/test/17_Vertex/out
cmsRun ../../common/recoDump_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=dump_17_Vertex.root globalTag=auto:phase1_2025_realistic era=Run3_2025 eventsToProcess=1:1:1 doTracks=1
python3 ../vertices_17_Vertex.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_17_Vertex.root \
  assoc_17_Vertex.root ledger_17_Vertex.txt > vertices_17_Vertex.txt
python3 ../vertexPages_17_Vertex.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_17_Vertex.root \
  assoc_17_Vertex.root vertex_17_Vertex.pdf "<label>" > vertex_17_Vertex.log
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py offlineBeamSpot \
  unsortedOfflinePrimaryVertices offlinePrimaryVertices offlinePrimaryVerticesWithBS \
  trackWithVertexRefSelectorBeforeSorting trackRefsForJetsBeforeSorting > params_17_Vertex.txt
python3 ../../common/recoParams.py ../vertexAssoc_17_Vertex_cfg.py goodOfflinePrimaryVertices pvJME >> params_17_Vertex.txt
```

- `recoDump_cfg.py` (`plugins/RecoDump.cc`, `doTracks`, with `quickTrackAssociatorByHits` run in the dump job; see the
  companion of chapter 16, section 3): the trees `trk` (each track of `generalTracks` with its TrackingParticle: `tp`,
  `tpbx`, `tpev` = the collision, 0 the signal) and `tp` (the charged TrackingParticles of crossing 0 with their
  production point `vx`, `vy`, `vz`).
- `vertices_17_Vertex.py` (FWLite, `test/common/recoCommon.py`): the collision of a track is that of its
  TrackingParticle (a track without one is a fake, one of another crossing is out-of-time); the collision of a vertex is
  the one with the largest sum of the weights of its tracks of weight > 0.5. A vertex is "matched" if it is the first
  vertex of its collision, "merged" if in addition a second collision has more than 30 % of the weight of the first,
  "split" if its collision already has a vertex, "fake" if no collision is behind it. The track filter of step 2 is
  recomputed from the cuts of `TrackFilterForPVFinding` (`RecoVertex/PrimaryVertexProducer/src/TrackFilterForPVFinding.cc`,
  lines 25-40) with the significance of `d_xy` to the beam spot, the beam width added in quadrature (the transient
  track's `stateAtBeamLine`, not available in FWLite); it gives 0 tracks in a vertex that it does not select.
- `vertexPages_17_Vertex.py` (`test/common/recoDisplay.py`) draws `vertex_17_Vertex.pdf` and the PNGs
  `vertex_17_Vertex_<page>_run1_event1.png`, pages `beamspot`, `zview`, `resolution`, `zoom`, `match`; it prints the
  numbers of the `resolution` page to `vertex_17_Vertex.log`.

## 4. The tables

### 4.1 The ledger (`ledger_17_Vertex.txt`, in full)

```
== ledger_17_Vertex: the primary vertices of the event 1:1:1, the mixed event

-- 1. Energy: nothing added, nothing removed. The charged pt of the b jet (Delta R < 0.4, the tracks the
      sorter sees) by the vertex the JME association gives it, and by truth [number, GeV]
                         signal           pileup             fake
PV0                4       27.1     0        0.0     0        0.0
other vertex       4       22.9    19       15.1     1        0.7
no vertex          0        0.0     0        0.0     0        0.0

-- 2. The decision: which collision is the leading vertex
true collisions of crossing 0: 63; with at least 2 highPurity tracks: 57; with a vertex of their own: 45
vertices (offlinePrimaryVertices, not fake): 50: matched 33, merged 12, split 4, fake 1
the signal vertex: rank 0; z 3.1140 cm, true 3.1119 cm (+21 um); 69 tracks; score of vertex 0 1499.4, of vertex 1 757.7 (ratio 2.0)
## ledger vertices=50 leading_is_signal=1 dz_um=21 bjet_PV0_signal=27.1 bjet_PV0_pileup=0.0
```

### 4.2 The numbers of the steps (`vertices_17_Vertex.txt`, in full, and `vertex_17_Vertex.log`)

```
== vertices_17_Vertex: the primary vertices of the event 1:1:1, the mixed event

-- 1. The beam spot
offlineBeamSpot (BeamSpotObjectsRcd of the global tag): x0 0.0285 y0 -0.0166 z0 0.404 cm; sigma_z 3.594 cm; width x 8.3 y 8.0 um; dx/dz -1.10e-06 dy/dz -9.56e-07
true collisions of crossing 0 with a TrackingVertex (a particle with tracker hits): 63 (the signal and 62 of pileup); without one: the collisions [11, 28] of 0-64
   mean x 0.0284 y -0.0167 z 0.595 cm; spread x 10.4 um, y 7.9 um, z 3.329 cm
   the signal: x 0.0277 y -0.0169 z 3.112 cm
   the pileup collisions nearest in z to the signal: 0.064 cm, 0.094 cm, 0.221 cm, 0.244 cm
   pileup collisions within 0.2 cm of the signal: 2; within 1 cm: 10
   expected from the beam spot for 62 pileup collisions: 6.9 per cm at the centre, 5.2 per cm at the z of the signal (0.75 sigma_z from the centre): 2.1 within 0.2 cm, 10.4 within 1 cm

-- 2. The tracks given to the vertex finding
the track filter of the vertex finding (TkFilterParameters), cut after cut (the d0 significance with the beam width added in quadrature, as at the beam line): all 1957, d0 significance < 4 1676, d0 error < 1 cm 1671, dz error < 1 cm 1647, |eta| < 2.4 1389, chi2/ndof < 10 1378, pixel layers >= 2 1336, silicon layers >= 5 1156
   the 281 tracks that fail the d0 significance, by their particle: made more than 1 mm from the beam line 119, fake 89, made within 1 mm of the beam line 73
   selected: 1156; signal 78, pileup 984, out-of-time 0, fake 94
   selected but in no vertex (weight > 0): 48; in a vertex but not selected here: 0
generalTracks: 1957, highPurity 1696; tracks in a vertex fit (weight > 0) of unsortedOfflinePrimaryVertices: 1108
   of which: signal 74, pileup 949, fake 85

-- 3. The vertices after the fit
unsortedOfflinePrimaryVertices 50, offlinePrimaryVertices 50 (fake: 0), WithBS 50, firstStepPrimaryVertices 41, goodOfflinePrimaryVertices 48
the sorter run again (vertexAssoc_17_Vertex_cfg.py) gives the same sorted collection: True
vertex 0 without the beam-spot constraint: x 0.0274 +- 0.0011, y -0.0168 +- 0.0011, z 3.1140 +- 0.0020 cm, ndof 122.2
the same vertex with it (offlinePrimaryVerticesWithBS): x 0.0282 +- 0.0007, y -0.0166 +- 0.0007, z 3.1142 +- 0.0019 cm, ndof 125.3
   the true signal vertex: x 0.0277 y -0.0169 z 3.1119
rank    z [cm]  dz[um]   ndof tracks  sum pt2      score  collision     true z  purity    class
   0    3.1140      20  122.2     69    241.2     1499.4     signal     3.1119    0.80  matched
   1    2.5618      13   80.5     47    143.8      757.7      PU 18     2.5609    0.92  matched
   2    2.2465      11  176.9    100    188.8      397.8      PU 14     2.2470    0.91  matched
   3   -1.8323      14  147.0     83     88.4      143.3      PU 26    -1.8314    0.72  matched
   4    3.0486      38   27.0     17     13.7       88.2      PU 34     3.0479    0.49   merged
   5   -3.5385      18   87.1     50     50.1       73.9      PU 52    -3.5391    0.78  matched
   6    7.3074      22   76.3     44     52.9       54.1      PU 13     7.3065    0.98  matched
   7    2.8672      27   71.4     41     33.7       43.4      PU 57     2.8679    0.80  matched
   8   -3.6180      29   64.0     37     33.7       40.5      PU 35    -3.6224    0.83  matched
   9   -3.3650     140   13.3     10      8.6       35.4      PU 52    -3.5391    0.42    split
  10   -1.5155      25   38.8     23     20.3       25.0      PU 49    -1.5152    0.62   merged
  11    2.7309      42   40.1     23     25.8       23.0      PU 24     2.7355    0.92  matched
  12   -1.2767      22   72.4     42     18.6       22.4      PU 20    -1.2778    0.83  matched
  13   -3.2393      26   59.9     35     24.5       19.9      PU 64    -3.2382    0.75  matched
  14   -2.3665      35   48.5     28     11.7       16.1      PU 51    -2.3677    0.70  matched
  15    5.8023      26   29.1     18     19.6       15.5       PU 8     5.8050    1.00  matched
  16   -2.2992      44   39.3     23      9.9       13.5      PU 23    -2.3009    1.00  matched
  17    2.3385      77   10.0      7      2.0       11.8      PU 14     2.2470    0.57    split
  18    6.0511      67   15.5     10      7.9       10.5      PU 19     6.0417    0.82  matched
  19    3.2057      39   38.9     23      9.5        9.6       PU 4     3.2061    0.60   merged
  20   -1.2131      37   36.6     21     10.9        9.0      PU 44    -1.2158    0.53   merged
  21   -3.6616      50   18.1     12     11.3        8.2      PU 43    -3.6661    0.53   merged
  22   -2.6549      32   37.3     23      9.1        8.0      PU 56    -2.6544    0.67  matched
  23   -0.1641      55   15.3     10      6.4        7.4      PU 25    -0.1560    0.73   merged
  24   -2.9729      61   18.5     12      4.8        7.1      PU 53    -2.9707    1.00  matched
  25    4.1781      45   41.4     25      7.2        6.1      PU 32     4.1826    0.82  matched
  26   -6.5306      53   33.9     20      7.8        5.8      PU 48    -6.5235    0.96  matched
  27    1.5506      38   27.9     17      6.2        5.4      PU 30     1.5525    0.94  matched
  28    1.9623      71   19.8     13      4.0        4.5      PU 16     1.9616    0.55  matched
  29    4.9555      79    9.9      7      5.2        4.4       PU 7     4.9705    0.89  matched
  30    0.8539      44   28.5     17      5.3        3.9      PU 45     0.8586    0.88  matched
  31    1.6214      78   15.4     10      3.2        3.7      PU 47     1.6280    0.62  matched
  32    4.8302      56   20.4     13      5.4        3.3       PU 9     4.8372    0.78  matched
  33    7.2231      45   12.9      9      3.8        3.1      PU 31     7.2288    0.66   merged
  34   -1.4326      71   18.3     12      5.3        3.0      PU 61    -1.4367    0.58   merged
  35    0.6426      73   19.1     12      3.1        2.4      PU 46     0.6606    0.75  matched
  36    7.2693      80    2.6      3      2.4        2.3      PU 13     7.3065    0.67    split
  37    1.2982      99    7.4      6      2.5        2.2      PU 59     1.3126    0.83  matched
  38   -2.5382      97   14.4      9      3.0        2.1       PU 6    -2.5395    0.34   merged
  39    7.6039      68   24.6     15      3.2        2.1       PU 3     7.6079    0.88  matched
  40    2.7887      78    8.0      6      2.0        1.8      PU 24     2.7355    0.51    split
  41   -4.8409      71   13.3      9      1.9        1.4      PU 58    -4.8540    0.76  matched
  42   -5.6089      88    5.7      5      1.4        1.4      PU 40    -5.6035    1.00  matched
  43    0.2015     109    6.1      5      1.8        1.3       PU 2     0.2097    1.00  matched
  44    3.2804     154    5.6      5      2.1        1.1       fake        nan    0.39     fake
  45   -2.1085     190    8.4      6      0.7        1.1      PU 15    -2.0945    0.51   merged
  46   -0.8642      81   13.2     10      1.9        1.1      PU 29    -0.8639    0.61   merged
  47   -2.7308     121    2.7      3      1.6        1.0      PU 27    -2.7063    0.67   merged
  48    1.0388      97    4.4      4      1.2        0.7      PU 17     1.0363    0.76  matched
  49    4.5988     178    6.4      5      0.8        0.5      PU 41     4.5894    0.80  matched
the composition of the vertices near the signal (|z - z_signal| < 0.2 cm) [sum of track weights > 0.5, by collision]:
   rank  0 z 3.1140: signal 49.1, fake 9.7, PU 50 0.9, PU 18 0.9, PU 24 0.7
   rank  4 z 3.0486: PU 34 7.3, signal 5.0, fake 1.6, PU 57 0.9
      its signal track: pt 0.20, weight 0.95; sigma_dz 0.077 cm, dz to this vertex +0.003, to vertex 0 -0.066; the particle: pdg -211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.23, weight 0.95; sigma_dz 0.044 cm, dz to this vertex +0.010, to vertex 0 -0.052; the particle: pdg -211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 1.22, weight 0.92; sigma_dz 0.026 cm, dz to this vertex +0.025, to vertex 0 -0.036; the particle: pdg -321, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 1.97, weight 0.74; sigma_dz 0.028 cm, dz to this vertex +0.002, to vertex 0 -0.044; the particle: pdg 321, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.63, weight 0.85; sigma_dz 0.081 cm, dz to this vertex -0.025, to vertex 0 -0.076; the particle: pdg -211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.67, weight 0.64; sigma_dz 0.052 cm, dz to this vertex -0.044, to vertex 0 -0.103; the particle: pdg 321, made at r 0.03 cm, z 3.11 cm
   rank 19 z 3.2057: PU 4 12.6, signal 5.6, fake 1.8, PU 57 0.9
      its signal track: pt 0.65, weight 0.94; sigma_dz 0.057 cm, dz to this vertex +0.004, to vertex 0 +0.109; the particle: pdg -211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 1.21, weight 0.93; sigma_dz 0.034 cm, dz to this vertex +0.020, to vertex 0 +0.116; the particle: pdg 211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.93, weight 0.93; sigma_dz 0.028 cm, dz to this vertex -0.020, to vertex 0 +0.065; the particle: pdg 211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.71, weight 0.94; sigma_dz 0.099 cm, dz to this vertex +0.028, to vertex 0 +0.113; the particle: pdg 211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.65, weight 0.93; sigma_dz 0.053 cm, dz to this vertex -0.031, to vertex 0 +0.054; the particle: pdg 211, made at r 0.03 cm, z 3.11 cm
      its signal track: pt 0.69, weight 0.92; sigma_dz 0.073 cm, dz to this vertex +0.069, to vertex 0 +0.145; the particle: pdg -211, made at r 0.03 cm, z 3.11 cm
   rank 44 z 3.2804: fake 1.7, PU 4 0.9, signal 0.9, PU 26 0.8
      its signal track: pt 1.33, weight 0.87; sigma_dz 0.018 cm, dz to this vertex +0.008, to vertex 0 +0.153; the particle: pdg -2212, made at r 1.91 cm, z 7.48 cm
classes: matched 33, merged 12, split 4, fake 1
true collisions: 63; with at least 2 highPurity tracks: 57; with a vertex of their own: 45
   collision 12 (z 2.016 cm, 9 highPurity tracks) has no vertex of its own; the nearest vertex (rank 28) is 0.053 cm away and belongs to collision 16
   collision 21 (z 2.347 cm, 7 highPurity tracks) has no vertex of its own; the nearest vertex (rank 17) is 0.008 cm away and belongs to collision 14
   collision 33 (z -1.837 cm, 25 highPurity tracks) has no vertex of its own; the nearest vertex (rank 3) is 0.005 cm away and belongs to collision 26
   collision 37 (z -1.854 cm, 2 highPurity tracks) has no vertex of its own; the nearest vertex (rank 3) is 0.022 cm away and belongs to collision 26
   collision 38 (z -2.683 cm, 3 highPurity tracks) has no vertex of its own; the nearest vertex (rank 22) is 0.029 cm away and belongs to collision 56
   collision 39 (z -2.641 cm, 2 highPurity tracks) has no vertex of its own; the nearest vertex (rank 22) is 0.014 cm away and belongs to collision 56
   collision 42 (z -0.177 cm, 9 highPurity tracks) has no vertex of its own; the nearest vertex (rank 23) is 0.013 cm away and belongs to collision 25
   collision 50 (z 2.891 cm, 4 highPurity tracks) has no vertex of its own; the nearest vertex (rank 7) is 0.024 cm away and belongs to collision 57
   collision 54 (z -1.189 cm, 13 highPurity tracks) has no vertex of its own; the nearest vertex (rank 20) is 0.024 cm away and belongs to collision 44
   collision 55 (z 2.014 cm, 3 highPurity tracks) has no vertex of its own; the nearest vertex (rank 28) is 0.051 cm away and belongs to collision 16
   collision 60 (z 2.802 cm, 5 highPurity tracks) has no vertex of its own; the nearest vertex (rank 40) is 0.013 cm away and belongs to collision 24
   collision 63 (z 4.134 cm, 3 highPurity tracks) has no vertex of its own; the nearest vertex (rank 25) is 0.044 cm away and belongs to collision 32
z of the vertex minus the true z, over the matched vertices [um]: median -5, 68 % within 54

-- 4. The leading vertex and the tracks it owns
the signal vertex: rank 0, z 3.1140 +- 0.0020 cm, x 0.0274 y -0.0168; true z 3.1119: +21 um; 69 tracks (weight > 0.5), purity 0.80
scores (PrimaryVertexSorting::score: the tracks of the vertex, pt scaled by (pt - sigma_pt)/pt, clustered into anti-kT 0.4 jets; sum of (0.8 pt_jet)^2, plus (MET - 2 sqrt(sum ET))^2 if positive): rank 0 1499.4, rank 1 757.7, rank 2 397.8, rank 3 143.3, rank 4 88.2
the score of vertex 0 over vertex 1: 2.0
pvRECO: the 1445 tracks given to the sorter (highPurity, pt > 0.3 GeV, near a vertex) by quality and vertex: UsedInFit/other 839, UsedInFit/PV0 60, PrimaryDz/other 136, PrimaryDz/PV0 9, BTrack/PV0 1, BTrack/other 3, OtherDz/other 343, OtherDz/PV0 1, NotReconstructedPrimary/other 51, NotReconstructedPrimary/PV0 2
pvJME (JME rules): the 1445 tracks given to the sorter (highPurity, pt > 0.3 GeV, near a vertex) by quality and vertex: UsedInFit/other 833, UsedInFit/PV0 60, PrimaryDz/PV0 17, BTrack/other 90, BTrack/PV0 1, OtherDz/other 373, OtherDz/PV0 6, NotReconstructedPrimary/other 64, NotReconstructedPrimary/PV0 1
RECO rules -> JME rules, the tracks whose quality or vertex 0 changes: PrimaryDz/other -> OtherDz/other 68, PrimaryDz/other -> BTrack/other 38, OtherDz/other -> BTrack/other 33, PrimaryDz/other -> NotReconstructedPrimary/other 29, NotReconstructedPrimary/other -> BTrack/other 13, OtherDz/other -> PrimaryDz/PV0 7, NotReconstructedPrimary/other -> PrimaryDz/PV0 6, PrimaryDz/PV0 -> OtherDz/PV0 6, UsedInFit/other -> NotReconstructedPrimary/other 3, PrimaryDz/PV0 -> BTrack/other 2, NotReconstructedPrimary/PV0 -> PrimaryDz/PV0 2, UsedInFit/other -> OtherDz/other 2, OtherDz/PV0 -> PrimaryDz/PV0 1, UsedInFit/other -> BTrack/other 1, PrimaryDz/other -> PrimaryDz/PV0 1, PrimaryDz/PV0 -> NotReconstructedPrimary/PV0 1
b jet (Delta R < 0.4): the tracks given to the sorter, by the JME association and by truth [number, sum pt GeV]:
   PV0           signal 4 (27.1), pileup 0 (0.0), fake 0 (0.0)
   other vertex  signal 4 (22.9), pileup 19 (15.1), fake 1 (0.7)
   no vertex     signal 0 (0.0), pileup 0 (0.0), fake 0 (0.0)
   the tracks, by pt: pt, truth, JME: vertex (quality), its rank in goodOfflinePrimaryVertices and z, dz to it and to vertex 0 [cm]; RECO rules: vertex (quality); the signal particle: pdg id, production r and z [cm]
   (sigma_dz: the error of the track on dz; in a fit: the largest weight the track has in a vertex of unsortedOfflinePrimaryVertices)
      pt  13.21  signal  -> PV0           (BTrack   ) vertex  0 (z   3.114)  dz -0.026  dz(PV0) -0.026  sigma_dz 0.004  in a fit 0.00 | RECO:  0 (BTrack   ) | 211 r=0.32 z=2.39
      pt  11.34  signal  -> PV0           (UsedInFit) vertex  0 (z   3.114)  dz -0.015  dz(PV0) -0.015  sigma_dz 0.008  in a fit 0.71 | RECO:  0 (UsedInFit) | 11 r=2.98 z=-3.72
      pt  11.05  signal  -> other vertex  (BTrack   ) vertex  4 (z   3.049)  dz +0.024  dz(PV0) -0.031  sigma_dz 0.005  in a fit 0.00 | RECO:  4 (PrimaryDz) | -211 r=0.32 z=2.39
      pt   6.96  signal  -> other vertex  (BTrack   ) vertex 19 (z   3.206)  dz -0.084  dz(PV0) -0.001  sigma_dz 0.008  in a fit 0.00 | RECO:  0 (PrimaryDz) | -211 r=3.29 z=-4.72
      pt   3.64  signal  -> other vertex  (BTrack   ) vertex  4 (z   3.049)  dz +0.044  dz(PV0) -0.011  sigma_dz 0.015  in a fit 0.00 | RECO:  0 (PrimaryDz) | -11 r=2.98 z=-3.72
      pt   2.09  signal  -> PV0           (UsedInFit) vertex  0 (z   3.114)  dz +0.008  dz(PV0) +0.008  sigma_dz 0.013  in a fit 0.93 | RECO:  0 (UsedInFit) | 211 r=0.03 z=3.11
      pt   1.48  pileup  -> other vertex  (UsedInFit) vertex  2 (z   2.246)  dz +0.001  dz(PV0) -0.864  sigma_dz 0.034  in a fit 0.95 | RECO:  2 (UsedInFit) | 
      pt   1.45  pileup  -> other vertex  (UsedInFit) vertex  9 (z  -3.365)  dz +0.012  dz(PV0) -6.490  sigma_dz 0.032  in a fit 0.59 | RECO:  9 (UsedInFit) | 
      pt   1.39  pileup  -> other vertex  (UsedInFit) vertex  3 (z  -1.832)  dz -0.056  dz(PV0) -5.008  sigma_dz 0.036  in a fit 0.24 | RECO:  3 (UsedInFit) | 
      pt   1.38  pileup  -> other vertex  (UsedInFit) vertex 20 (z  -1.213)  dz -0.003  dz(PV0) -4.321  sigma_dz 0.019  in a fit 0.95 | RECO: 20 (UsedInFit) | 
      pt   1.31  pileup  -> other vertex  (UsedInFit) vertex 11 (z   2.731)  dz +0.005  dz(PV0) -0.378  sigma_dz 0.016  in a fit 0.95 | RECO: 11 (UsedInFit) | 
      pt   1.28  signal  -> other vertex  (OtherDz  ) vertex 28 (z   1.962)  dz +0.023  dz(PV0) -1.158  sigma_dz 0.594  in a fit 0.00 | RECO: 28 (OtherDz  ) | 11 r=26.86 z=-82.70
      pt   0.92  pileup  -> other vertex  (UsedInFit) vertex  8 (z  -3.618)  dz -0.006  dz(PV0) -6.741  sigma_dz 0.014  in a fit 0.93 | RECO:  8 (UsedInFit) | 
      pt   0.78  pileup  -> other vertex  (UsedInFit) vertex 29 (z   4.956)  dz +0.063  dz(PV0) +1.901  sigma_dz 0.041  in a fit 0.85 | RECO: 29 (UsedInFit) | 
      pt   0.76  pileup  -> other vertex  (UsedInFit) vertex  7 (z   2.867)  dz +0.034  dz(PV0) -0.218  sigma_dz 0.024  in a fit 0.84 | RECO:  7 (UsedInFit) | 
      pt   0.73  pileup  -> other vertex  (UsedInFit) vertex 37 (z  -2.538)  dz +0.000  dz(PV0) -5.679  sigma_dz 0.034  in a fit 0.95 | RECO: 38 (UsedInFit) | 
      pt   0.67  fake    -> other vertex  (BTrack   ) vertex 33 (z   7.223)  dz -0.054  dz(PV0) +4.045  sigma_dz 0.025  in a fit 0.00 | RECO: 33 (PrimaryDz) | 
      pt   0.58  pileup  -> other vertex  (OtherDz  ) vertex 38 (z   7.604)  dz +2.036  dz(PV0) +6.529  sigma_dz 0.286  in a fit 0.00 | RECO: 39 (OtherDz  ) | 
      pt   0.57  pileup  -> other vertex  (OtherDz  ) vertex 26 (z  -6.531)  dz -15.470  dz(PV0) -25.106  sigma_dz 0.058  in a fit 0.00 | RECO: 26 (OtherDz  ) | 
      pt   0.54  pileup  -> other vertex  (UsedInFit) vertex  7 (z   2.867)  dz +0.013  dz(PV0) -0.238  sigma_dz 0.035  in a fit 0.93 | RECO:  7 (UsedInFit) | 
      pt   0.53  pileup  -> other vertex  (UsedInFit) vertex 45 (z  -0.864)  dz +0.077  dz(PV0) -3.910  sigma_dz 0.035  in a fit 0.56 | RECO: 46 (UsedInFit) | 
      pt   0.52  pileup  -> other vertex  (UsedInFit) vertex 41 (z  -5.609)  dz -0.041  dz(PV0) -8.770  sigma_dz 0.035  in a fit 0.86 | RECO: 42 (UsedInFit) | 
      pt   0.51  pileup  -> other vertex  (UsedInFit) vertex 25 (z   4.178)  dz +0.033  dz(PV0) +1.112  sigma_dz 0.036  in a fit 0.93 | RECO: 25 (UsedInFit) | 
      pt   0.47  signal  -> PV0           (UsedInFit) vertex  0 (z   3.114)  dz -0.011  dz(PV0) -0.011  sigma_dz 0.031  in a fit 0.93 | RECO:  0 (UsedInFit) | 211 r=0.03 z=3.11
      pt   0.44  pileup  -> other vertex  (UsedInFit) vertex  9 (z  -3.365)  dz -0.049  dz(PV0) -6.546  sigma_dz 0.074  in a fit 0.94 | RECO:  9 (UsedInFit) | 
      pt   0.41  pileup  -> other vertex  (UsedInFit) vertex 30 (z   0.854)  dz -0.018  dz(PV0) -2.261  sigma_dz 0.063  in a fit 0.94 | RECO: 30 (UsedInFit) | 
      pt   0.40  pileup  -> other vertex  (BTrack   ) vertex  3 (z  -1.832)  dz -0.051  dz(PV0) -5.006  sigma_dz 0.062  in a fit 0.00 | RECO:  3 (OtherDz  ) | 
      pt   0.39  pileup  -> other vertex  (UsedInFit) vertex 14 (z  -2.366)  dz +0.004  dz(PV0) -5.486  sigma_dz 0.053  in a fit 0.91 | RECO: 14 (UsedInFit) |
```

```
resolution: 45 vertices, the miss over the error of the fit: rms 0.98, 64 % within 1
  page vertex_17_Vertex_beamspot_run1_event1.png
  page vertex_17_Vertex_zview_run1_event1.png
  page vertex_17_Vertex_resolution_run1_event1.png
  page vertex_17_Vertex_zoom_run1_event1.png
  page vertex_17_Vertex_match_run1_event1.png
```

Notes:
- Section 1: two pileup collisions (11 and 28) have no tracking vertex: no particle of theirs reached the tracker; the
  truth counts 63 collisions in crossing 0. The expected densities use the beam spot of the reconstruction
  (`sigma_z = 3.594` cm); the simulation drew the collisions from `SimBeamSpot_Realistic25ns13p6TeVEarly2024CollisionVtxSmearingParameters_v1_mc`
  (`BetafuncEvtVtxGenerator`, `IOMC/EventVertexGenerators/src/BetafuncEvtVtxGenerator.cc`, lines 84-104: `sigma_z = 3.6` cm,
  `z0 = 0.416` cm, transverse width `sqrt(emittance * beta*) / sqrt(2) = sqrt(5.725e-8 * 30) / 1.414 = 9.3` um at the
  centre; `conddb dump` of the payload).
- Section 4, the b jet: "RECO" is the vertex and quality the RECO rules give (`pvRECO`); the particle is the
  TrackingParticle's `pdgId` and production point. The pions of the B- decay are made at r = 0.32 cm, z = 2.39 cm;
  the conversion pair at r = 2.98 cm; the pion of the K0S at r = 3.29 cm (chapter 16, table 16.4).
- The beam-spot payload of the 2025 global tag: `conddb list 150X_mcRun3_2025_realistic_v1 | grep -i beamspot`:
  `BeamSpotObjectsRcd` = `BeamSpotObjects_Realistic25ns_13p6TeVCollisions_Winter25_mc_v1`.
- The HLT numbers of section 17.2 (27 pixel vertices, 3 kept, PF vertex 0 at z = 3.1145 cm) are those of chapter 14
  (`doc/chapter/chapter_14_HLT.md`).

### 4.3 The parameters (`params_17_Vertex.txt`)

| module | parameter | value |
|---|---|---|
| `offlineBeamSpot` (`BeamSpotProducer`) | none | the payload of `BeamSpotObjectsRcd` |
| `unsortedOfflinePrimaryVertices` (`PrimaryVertexProducer`), `TkFilterParameters` (`filter`) | `maxD0Significance`, `maxD0Error`, `maxDzError` | 4, 1 cm, 1 cm |
| | `maxEta`, `maxNormalizedChi2`, `minPixelLayersWithHits`, `minSiliconLayersWithHits`, `minPt`, `trackQuality` | 2.4, 10, 2, 5, 0, any |
| `TkClusParameters` (`DA_vect`) | `Tmin`, `Tpurge`, `Tstop`, `coolingFactor` | 2, 2, 0.5, 0.6 |
| | `vertexSize`, `zmerge`, `d0CutOff`, `dzCutOff`, `uniquetrkweight`, `zrange` | 0.006 cm, 0.01 cm, 3, 3, 0.8, 4 |
| `vertexCollections` | `''`: `AdaptiveVertexFitter`, `chi2cutoff`, `minNdof`, `useBeamConstraint`, `maxDistanceToBeam` | 2.5, 0, False, 1 cm |
| | `WithBS`: the same with `minNdof`, `useBeamConstraint` | 2, True |
| `offlinePrimaryVertices` (`RecoChargedRefCandidatePrimaryVertexSorter`) | `particles`, `jets`, `usePVMET`, `qualityForPrimary` | `trackRefsForJetsBeforeSorting`, `ak4CaloJetsForTrk`, True, 3 |
| `assignment` (RECO) | `maxDzForPrimaryAssignment`, `maxDzSigForPrimaryAssignment`, `maxDzErrorForPrimaryAssignment` | 0.1 cm, 5, 0.05 cm |
| | `minJetPt`, `maxJetDeltaR`, `maxDistanceToJetAxis`, `maxDzForJetAxisAssigment`, `maxDxyForJetAxisAssigment` | 25 GeV, 0.5, 0.07 cm, 0.1 cm, 0.1 cm |
| | `maxDxyForNotReconstructedPrimary`, `maxDxySigForNotReconstructedPrimary` | 0.01 cm, 2 |
| | `NumOfPUVtxsForCharged`, `PtMaxCharged`, `EtaMinUseDz`, `OnlyUseFirstDz`, `useTiming`, `preferHighRanked` | 0, -1, -1, False, False, False |
| `pvJME` (`primaryVertexAssociationJME`) | `maxDzForPrimaryAssignment`, `maxDzSigForPrimaryAssignment`, `maxDzErrorForPrimaryAssignment` | 0.3 cm, 1e10, 1e10 |
| | `NumOfPUVtxsForCharged`, `DzCutForChargedFromPUVtxs`, `PtMaxCharged`, `EtaMinUseDz`, `OnlyUseFirstDz` | 2, 0.2 cm, 20 GeV, 2.4, True |
| | `qualityForPrimary`, `jets`, `vertices` | 2, `ak4PFJets`, `goodOfflinePrimaryVertices` |
| `goodOfflinePrimaryVertices` (`VertexSelector`) | `cut` | `!isFake && ndof >= 4.0 && abs(z) <= 24.0 && abs(position.Rho) <= 2.0` |
| `trackWithVertexRefSelectorBeforeSorting` | `ptMin`, `quality`, `zetaVtx`, `rhoVtx` | 0.3 GeV, highPurity, 1 cm, 0.2 cm |

The full `dumpPython()` of each module is in `out/params_17_Vertex.txt` (about 230 lines).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 17.2 | `vertex_17_Vertex_beamspot_run1_event1.png` | step 1: the z of the true collisions and the beam spot |
| 17.3 | `vertex_17_Vertex_zview_run1_event1.png` | steps 2-3: the tracks along the beam line, the vertices, the collisions |
| 17.4 | `vertex_17_Vertex_resolution_run1_event1.png` | step 3: the z of each vertex minus the true z against ndof |
| 17.5 | `vertex_17_Vertex_zoom_run1_event1.png` | step 4: the centimetre around the signal and the vertex of each b-jet track (JME rules) |
| 17.6 | `vertex_17_Vertex_match_run1_event1.png` | ledger: the collisions against the vertices |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The two configurations compared (no cmsRun job; `edmConfigDump` of each), with the PAT step where CHS and PUPPI are made:

```
cmsDriver.py step3 --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 -n 1 \
  -s RAW2DIGI,RECO,RECOSIM,PAT --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM \
  --filein file:dummy.root --fileout file:p2.root --python_filename pat_phase2_cfg.py --no_exec
cmsDriver.py step3 --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n 1 \
  -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM \
  --filein file:dummy.root --fileout file:r3.root --python_filename pat_run3_cfg.py --no_exec
edmConfigDump pat_phase2_cfg.py > dumppat_phase2.py ; edmConfigDump pat_run3_cfg.py > dumppat_run3.py
```

The claims of section 17.8 and where they were checked:
- Two collections: `RecoVertex/Configuration/python/RecoVertex_cff.py` lines 80-94, `RecoVertex_phase2_timing_cff.py`
  lines 4-19, 33, 39-42; which modules run after `Process.prune()` (the 4D producers, `tofPID4DnoPID`,
  `trackExtenderWithMTD`, `mtdTrackQualityMVA`, `offlineSlimmedPrimaryVertices4D`: kept in Phase-2, pruned in Run 3);
  the consumers of `offlinePrimaryVertices` and of `offlinePrimaryVertices4D`, read in `dumppat_phase2.py`.
- The annealing: `RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py` lines 26-42, 81-88, 137-140;
  `upgradeWorkflowComponents.py` lines 693-710 (`vertexInBlocks`).
- The 4D annealing: `DAClusterizerInZT_vect.cc` lines 241, 504, 510-514, 1564-1570; `PrimaryVertexProducer.cc` lines
  242-249; `TOFPIDProducer.cc` line 216.
- The beam spot: `conddb list` and `conddb dump` of `BeamSpotObjects_HLLHC_z4p3cm_t193ns_14TeV_nominal_mc` and of
  `BeamSpotObjects_Realistic25ns_13p6TeVCollisions_Winter25_mc_v1`; `CondFormats/BeamSpotObjects/interface/BeamSpotObjects.h`
  lines 113-125; `IOMC/EventVertexGenerators/src/HLLHCEvtVtxGenerator.cc` lines 120-157.
- The sorter: identical in both dumps; `PrimaryVertexSorting.cc` lines 18-73; `caloTowerForTrk` inputs;
  `Configuration/Geometry/README.md` line 116.
- The JME association: `pfNoPileUpJME_cff.py` lines 8-25; `CommonTools/PileupAlgos/python/Puppi_cff.py` lines 74-78;
  the `pfCHS` cut, identical in both dumps.
- Not verified: no cmsRun job of the Phase-2 configuration was run; the densities (19 and 7 collisions per cm) are
  arithmetic on Gaussian beam spots, not a measurement; the names of the payloads are not interpreted.
