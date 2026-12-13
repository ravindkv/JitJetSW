# [E--] Chapter 22, PUMit: technical companion

Pileup mitigation on the particle-flow candidates of chapter 21: charged-hadron subtraction (CHS) removes the charged
hadrons of the other vertices, PUPPI gives every particle a weight. ONE sample, the mixed event (Rule H of the
Constitution). A reconstruction chapter that changes the energy (Rule L2): the five sections of Rule B, B3 in one
subsection per ingredient. Script: `test/22_PUMit/run_22_PUMit.sh`; everything it produces goes to `test/22_PUMit/out/`.
Every number of `doc/chapter/chapter_22_PUMit.tex` is listed in section 4. All commands are run from `test/` of an
initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`; the track dump of chapter 17, `test/17_Vertex/out/dump_17_Vertex.root`
(the truth of every track).

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The modules of this chapter, in the RECO job under the era `Run3_2025`:

| product | what | in the RECO file | ingredient |
|---|---|---|---|
| `goodOfflinePrimaryVertices` (`CommonTools/ParticleFlow/python/goodOfflinePrimaryVertices_cfi.py`) | the vertices of CHS: not fake, ndof >= 4, abs(z) <= 24, rho <= 2 | no | 22.3.2 |
| `particleFlowPtrs`, `pfPileUpJME`, `pfNoPileUpJME` (`CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`) | CHS: the pointers to the candidates, the charged hadrons of the other vertices, the rest | `particleFlowPtrs` only | 22.3.2 |
| `puppi` (`PuppiProducer`, `CommonTools/PileupAlgos/python/Puppi_cff.py`) | the PUPPI weights, `ValueMap<float>`, and the weighted candidates | the weights and candidates; not the diagnostics | 22.3.3 |
| `ak4PFJets`, `ak4PFJetsCHS`, `ak4PFJetsPuppi`, `ak8PFJetsPuppi` | the jets from all, CHS and PUPPI candidates (chapter 23) | yes | 22.3.4 |
| `fixedGridRhoFastjetAll` | the median pT density of all candidates | yes | 22.3.1 |
| `offlinePrimaryVertices`, `particleFlow`, `genParticles`, `ak4GenJets` | the inputs, and the truth of the signal | yes | all |

`primaryVertexAssociationJME` is not run: CHS and PUPPI have `useVertexAssociation = False` and copy its numbers.

## 2. The cmsRun on the python config

`test/22_PUMit/pumit_22_PUMit_cfg.py` (process `PU22`) runs the modules again on the RECO file, with their inputs read
by process name (`offlinePrimaryVertices::RECO`, `particleFlow::RECO`), `puppiDiagnostics = True`, and the two jet
collections clustered again:

```
cd $J/test/22_PUMit/out
cmsRun ../pumit_22_PUMit_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=pumit_22_PUMit.root eventsToProcess=1:1:1 > pumit_22_PUMit.log 2>&1    # 30 s
```

Products: `goodOfflinePrimaryVertices22` (48 vertices), `particleFlowPtrs22`, `pfPileUpJME22` (947), `pfNoPileUpJME22`
(1720), `puppi22` (the weights, the weighted candidates, `PuppiNAlgos`, `PuppiRawAlphas` = 2 algorithms x 2667,
`PuppiAlphas`, `PuppiAlphasMed`, `PuppiAlphasRms`), `ak4PFJetsCHS22`, `ak4PFJetsPuppi22`. The script checks that the
weights equal those of the RECO file (largest difference 0) and the jets those of the RECO jets.

## 3. The analyzer configs

```
cd $J/test/22_PUMit/out
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py goodOfflinePrimaryVertices \
  particleFlowPtrs pfPileUpJME pfNoPileUpJME puppi ak4PFJetsCHS ak4PFJetsPuppi > params_22_PUMit.txt
python3 ../puMit_22_PUMit.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root pumit_22_PUMit.root \
  ../../17_Vertex/out/dump_17_Vertex.root ledger_22_PUMit.txt > pumit_22_PUMit.txt
python3 ../puPages_22_PUMit.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root cands_22_PUMit.txt pu_22_PUMit.pdf \
  "<label>" > pu_22_PUMit.log
```

- `puMit_22_PUMit.py` (FWLite):
  - section 1: the charged candidates of the two cones (Delta R < 0.4 around the generator jets) by the truth of their
    track (tree `recoDump/trk` of the dump of chapter 17: `frac` = 0 means no particle; collision 0 of crossing 0 is the
    signal; `tpbx` != 0 is out of time); rho.
  - section 2: CHS redone as `PFPileUpAlgo` does it (`CommonTools/ParticleFlow/src/PFPileUpAlgo.cc`, lines 6-84: the
    vertex of largest `trackWeight` among `goodOfflinePrimaryVertices22`; kept if none, if vertex 0, or if vertex 1 or 2
    and `abs(cand.vertex().z() - z0) < 0.2`) and compared with `pfPileUpJME22`; the decisions against the truth; the
    tracks in no fit by reason (the track selection of the vertex finding of chapter 17, `TrackFilterForPVFinding`:
    abs(eta) < 2.4, impact parameter to the beam line below 4 sigma, here with the beam width added to `dxyError`, >= 2
    pixel and >= 5 silicon layers, chi2/ndof < 10; then a vertex not in goodOfflinePrimaryVertices; then no weight); the
    impact parameters and the generator particle of the hardest tracks of the b jet.
  - section 3: the class of every candidate as `PuppiProducer` gives it (`CommonTools/PileupAlgos/plugins/PuppiProducer.cc`,
    lines 196-300: the first vertex of `offlinePrimaryVertices` whose fit has the track; otherwise the vertex nearest in
    `dz`; the rules `PtMaxCharged`, `EtaMinUseDeltaZ`/`DeltaZCut`, `UseFromPV2Recovery`); N (lines 166-174); the median
    and RMS redone from `PuppiRawAlphas` as `PuppiAlgo::computeMedRMS` does (`CommonTools/PileupAlgos/src/PuppiAlgo.cc`,
    lines 87-180: the pileup alphas of abs(eta) < `EtaMaxExtrap` and pT >= `rmsPtMin`; the median skips the alphas 0;
    the RMS from the values at or below the median; the low-pileup adjustment; the factors per region); every weight
    redone from `PuppiAlphas`, the median and the RMS (`PuppiContainer.cc`, lines 270-335 and `PuppiAlgo::compute`,
    lines 186-216) and compared with the job; the outcomes by region; the weighted pT by kind and by truth; the
    candidates of the two cones above 1 GeV.
  - section 4: the jets of the RECO file and of process PU22; the cones PF -> CHS -> PUPPI; the constituents of the CHS
    b jet.
  - writes `ledger_22_PUMit.txt` and `cands_22_PUMit.txt` (every candidate: index, kind, pT, eta, phi, z, PUPPI class,
    weight, alpha, median, RMS, CHS decision, truth; and the z of the vertices of goodOfflinePrimaryVertices).
- `puPages_22_PUMit.py` (`test/common/recoDisplay.py`) draws `pu_22_PUMit.pdf` and the PNGs
  `pu_22_PUMit_<page>_run1_event1.png`, pages `zview`, `chs`, `alpha`, `weights`, `hf`, `etaphi`, from `cands_22_PUMit.txt`.

## 4. The tables

### 4.1 The ledger (`ledger_22_PUMit.txt`, in full)

```
== ledger_22_PUMit: the particle-flow candidates of chapter 21 -> CHS -> PUPPI, event 1:1:1

-- 1. Scalar sum of pT [GeV] (counts: candidates; CHS: kept; PUPPI: weight > 0)
                        PF        pT |    CHS        pT |  PUPPI  sum w pT
   charged            1635    1269.9 |    688     556.8 |     99     147.0
   photons             164     132.0 |    164     132.0 |      9      23.8
   neutral hadrons      69     190.5 |     69     190.5 |     10      30.1
   HF                  799    1301.0 |    799    1301.0 |      6     131.0
   all                2667    2893.4 |   1720    2180.3 |    124     331.9
   the pileup charged hadrons (truth): 1041.6 GeV; CHS removes 685.5; PUPPI keeps 22.5

-- 2. The two jets of the signal: the cone (Delta R < 0.4) and the jet, pT [GeV]
   b    jet: cone PF 87.61 -> CHS 73.79 -> PUPPI 69.91 | jets ak4PFJets 85.63, CHS 73.62, PUPPI 69.65 | generator 117.8 (visible 80.3); rho x area 19.89
   bbar jet: cone PF 147.62 -> CHS 147.62 -> PUPPI 125.03 | jets ak4PFJets 146.56, CHS 146.56, PUPPI 124.47 | generator 115.9 (visible 115.9); rho x area 19.89
## ledger npu=48 chs_removed=947 puppi_sumwpt=331.9 bjet_puppi=69.65 bbarjet_puppi=124.47
```

### 4.2 The numbers of the ingredients (`pumit_22_PUMit.txt`, in full, and `pu_22_PUMit.log`)

```
== puMit_22_PUMit: CHS and PUPPI on the particle-flow candidates of the event 1:1:1, the mixed event
bbar jet (generator): pt 115.9 eta -3.746 phi 1.008, visible pt 115.9
b    jet (generator): pt 117.8 eta -1.589 phi -2.084, visible pt 80.3
rho (fixedGridRhoFastjetAll) 39.565 GeV per unit area; a cone of R = 0.4 (area 0.5027): rho x area 19.89 GeV

-- 1. The pileup in our jets: the charged hadrons in the cones (Delta R < 0.4) by the collision of their track
   b    jet: signal 7 (pT 49.92), pileup in time 18 (pT 14.22), no particle 1 (pT 0.67), neutral 12 (pT 22.80)
   bbar jet: HF 17 (pT 147.62)
   all charged hadrons: signal 118 (pT 130.6), pileup in time 1385 (pT 1041.6), pileup out of time 0 (pT 0.0), no particle 126 (pT 74.2)

-- 2. CHS (pfPileUpJME, PFPileUpAlgo): a charged hadron is removed if its track has its largest fit weight in
   a vertex of goodOfflinePrimaryVertices other than the first, unless that vertex is the 2nd or 3rd and the
   candidate is within 0.2 cm of the first in z; electrons, muons and neutral particles are never touched
   offlinePrimaryVertices 50, goodOfflinePrimaryVertices 48 (not fake, ndof >= 4, |z| <= 24 cm, rho <= 2 cm)
   the job: pfPileUpJME22 947 candidates, pfNoPileUpJME22 1720; redone here: 947 removed; the same set: True
     kept: vertex 0                          65 charged hadrons, pT    62.3 GeV
     kept: vertex 1 or 2 within 0.2 cm        0 charged hadrons, pT     0.0 GeV
     kept: in no vertex fit                 617 charged hadrons, pT   471.1 GeV
     removed: another vertex                947 charged hadrons, pT   713.0 GeV
   by truth (charged hadrons; pT in GeV):
                                                      signal     pileup in time pileup out of time        no particle
     kept: vertex 0                           55       56.80      3        0.91      0        0.00      7        4.59
     kept: vertex 1 or 2 within 0.2 cm         0        0.00      0        0.00      0        0.00      0        0.00
     kept: in no vertex fit                   47       60.57    489      355.20      0        0.00     81       55.29
     removed: another vertex                  16       13.20    893      685.53      0        0.00     38       14.29
   the charged hadrons in no vertex fit, by reason (the track selection of the vertex finding redone; the significance with the beam width 0.0008 cm):
     track |eta| >= 2.4                                            236  pT  158.0 GeV (signal 10.4, pileup 139.7, no particle 7.9)
     impact parameter to the beam line >= 4 sigma                  158  pT  142.6 GeV (signal 29.5, pileup 88.7, no particle 24.4)
     fewer than 2 pixel or 5 silicon layers, or chi2/ndof >= 10    178  pT  110.6 GeV (signal 6.9, pileup 88.3, no particle 15.4)
     in the fit of a vertex not in goodOfflinePrimaryVertices        6  pT    4.7 GeV (signal 0.0, pileup 4.7, no particle 0.0)
     selected, but no fit gave it a weight                          39  pT   55.2 GeV (signal 13.8, pileup 33.9, no particle 7.6)
   pileup charged hadrons: 685.5 of 1041.6 GeV removed (65.8 %); signal: 13.20 of 130.58 GeV removed
     signal removed: pT 1.97 eta -2.190, vertex 4 (z 3.049 cm, the candidate at z 3.073 cm, vertex 0 at 3.114 cm) | pdg 321
     signal removed: pT 1.33 eta 1.527, vertex 43 (z 3.280 cm, the candidate at z 3.268 cm, vertex 0 at 3.114 cm) | pdg -2212
     signal removed: pT 1.22 eta -1.869, vertex 4 (z 3.049 cm, the candidate at z 3.076 cm, vertex 0 at 3.114 cm) | pdg -321
     signal removed: pT 1.21 eta -2.034, vertex 19 (z 3.206 cm, the candidate at z 3.232 cm, vertex 0 at 3.114 cm) | pdg 211
     signal removed: pT 1.09 eta -1.654, vertex 36 (z 1.298 cm, the candidate at z 1.256 cm, vertex 0 at 3.114 cm) | pdg -211
     signal removed: pT 0.93 eta -1.831, vertex 19 (z 3.206 cm, the candidate at z 3.179 cm, vertex 0 at 3.114 cm) | pdg 211
     signal removed: pT 0.71 eta -1.909, vertex 19 (z 3.206 cm, the candidate at z 3.231 cm, vertex 0 at 3.114 cm) | pdg 211
     signal removed: pT 0.69 eta 2.267, vertex 19 (z 3.206 cm, the candidate at z 3.264 cm, vertex 0 at 3.114 cm) | pdg -211
     signal removed: pT 0.67 eta 1.899, vertex 4 (z 3.049 cm, the candidate at z 3.010 cm, vertex 0 at 3.114 cm) | pdg 321
     signal removed: pT 0.65 eta -1.910, vertex 19 (z 3.206 cm, the candidate at z 3.171 cm, vertex 0 at 3.114 cm) | pdg 211
     signal removed: pT 0.65 eta 2.059, vertex 19 (z 3.206 cm, the candidate at z 3.220 cm, vertex 0 at 3.114 cm) | pdg -211
     signal removed: pT 0.63 eta 2.255, vertex 4 (z 3.049 cm, the candidate at z 3.038 cm, vertex 0 at 3.114 cm) | pdg -211
     signal removed: pT 0.60 eta -2.095, vertex 18 (z 6.051 cm, the candidate at z 6.568 cm, vertex 0 at 3.114 cm) | pdg 211
     signal removed: pT 0.42 eta 2.243, vertex 7 (z 2.867 cm, the candidate at z 2.831 cm, vertex 0 at 3.114 cm) | pdg 211
     signal removed: pT 0.23 eta -0.973, vertex 4 (z 3.049 cm, the candidate at z 3.064 cm, vertex 0 at 3.114 cm) | pdg -211
     signal removed: pT 0.20 eta 1.344, vertex 4 (z 3.049 cm, the candidate at z 3.048 cm, vertex 0 at 3.114 cm) | pdg -211
   b    jet cone: charged hadrons 25 (pT 52.31): kept: vertex 0 2 (pT 2.57, of it pileup 0.00), kept: in no vertex fit 6 (pT 35.93, of it pileup 0.40), removed: another vertex 17 (pT 13.82, of it pileup 13.82)
   bbar jet cone: charged hadrons 0 (pT 0.00): 
   the charged candidates of the b jet cone above 2 GeV: impact parameters to vertex 0 and the generator particle
     h   pT  13.21 eta  -1.544 | dxy -0.0013 +- 0.0019 cm ( 0.7 sigma), dz -0.0256 +- 0.0038 cm ( 6.7 sigma) | kept: in no vertex fit | generator pdg 211 pT 13.31 made at rho 0.320 cm, z 2.385 cm; mothers 213 421 10421 -521 5
     e   pT  12.50 eta  -1.565 | dxy -0.0015 +- 0.0035 cm ( 0.4 sigma), dz -0.0152 +- 0.0077 cm ( 2.0 sigma) | not a charged hadron | no generator particle within Delta R 0.02 and 30 % in pT
     h   pT  11.05 eta  -1.532 | dxy -0.0087 +- 0.0022 cm ( 4.0 sigma), dz -0.0313 +- 0.0046 cm ( 6.8 sigma) | kept: in no vertex fit | generator pdg -211 pT 11.00 made at rho 0.320 cm, z 2.385 cm; mothers -323 421 10421 -521 5
     h   pT   6.96 eta  -1.603 | dxy  0.0488 +- 0.0046 cm (10.7 sigma), dz -0.0014 +- 0.0078 cm ( 0.2 sigma) | kept: in no vertex fit | no generator particle within Delta R 0.02 and 30 % in pT
     h   pT   3.64 eta  -1.565 | dxy -0.0685 +- 0.0074 cm ( 9.2 sigma), dz -0.0115 +- 0.0150 cm ( 0.8 sigma) | kept: in no vertex fit | no generator particle within Delta R 0.02 and 30 % in pT
     h   pT   2.09 eta  -1.686 | dxy  0.0027 +- 0.0048 cm ( 0.6 sigma), dz  0.0079 +- 0.0134 cm ( 0.6 sigma) | kept: vertex 0 | generator pdg 211 pT 2.14 made at rho 0.032 cm, z 3.112 cm; mothers 2224 1 1 2212
   vertex 0 at x 0.0274, y -0.0168, z 3.1140 cm

-- 3. PUPPI (puppi, PuppiProducer)
   vertices counted for the neutral threshold (offlinePrimaryVertices, not fake, ndof >= 4, |z| <= 24 cm): 48
     |eta|<2.5  neutral threshold 0.200 + 0.015 x 48 = 0.92 GeV; alpha from the charged particles of vertex 0; median x 1.00, RMS x 1.00
     2.5-3.0    neutral threshold 1.700 + 0.080 x 48 = 5.54 GeV; alpha from all particles; median x 0.90, RMS x 1.20
     |eta|>3.0  neutral threshold 2.000 + 0.080 x 48 = 5.84 GeV; alpha from all particles; median x 0.75, RMS x 0.95
   the class of each particle (id of PuppiProducer: 1 weight 1, 2 weight 0, 0 a weight from alpha):
     charged: in the fit of vertex 0                         66  pT     74.8 GeV
     charged: vertex 1 or 2, within 0.2 cm of vertex 0        0  pT      0.0 GeV
     charged: in no fit, above 20 GeV                         0  pT      0.0 GeV
     charged: in no fit, |eta| >= 2.4 and |dz| < 0.3 cm      22  pT     16.9 GeV
     charged: in no fit, vertex 0 nearest, above 4 GeV        2  pT     20.2 GeV
     charged: in the fit of another vertex                  958  pT    728.7 GeV
     charged: in no fit, weighted                           587  pT    429.4 GeV
     neutral                                               1032  pT   1623.5 GeV
   the weights of the RECO job (ValueMap puppi) and of puppi22: 2667 candidates, largest difference 0
   diagnostics: PuppiAlphas 2667, PuppiAlphasMed 2667, PuppiAlphasRms 2667, PuppiRawAlphas 5334 (2 algorithms x 2667)
     |eta|<2.5  median of alpha 2.7785, RMS 1.6979
     2.5-3.0    median of alpha 5.8031, RMS 0.7967
     |eta|>3.0  median of alpha 4.8359, RMS 0.6307
   the reference of the median and RMS: the charged particles of pileup vertices with |eta| < 2.0: 801 (central alpha, pT > 0.1 GeV), 485 (forward alpha, pT > 0.5 GeV)
   central alpha: 801 pileup particles (|eta| < 2, pT >= 0.1 GeV), 332 of them with alpha 0 (no particle in the cone): median 2.8811, RMS of the 250 below it 1.8006; vertex-0 particles below the median 26 of 51 -> adjust 0.0610, both lowered by 0.1026: median 2.7785, RMS 1.6979
     |eta|<2.5  x 1.00, x 1.00: median 2.7785, RMS 1.6979
   forward alpha: 485 pileup particles (|eta| < 2, pT >= 0.5 GeV), 0 of them with alpha 0 (no particle in the cone): median 6.4937, RMS of the 243 below it 0.7097; vertex-0 particles below the median 11 of 35 -> adjust 0.0434, both lowered by 0.0458: median 6.4479, RMS 0.6639
     2.5-3.0    x 0.90, x 1.20: median 5.8031, RMS 0.7967
     |eta|>3.0  x 0.75, x 0.95: median 4.8359, RMS 0.6307
   the charged particles of vertex 0 with |eta| < 2.0 (the low-pileup correction compares them with the median): 51
   the weights recomputed here from alpha, median and RMS: largest difference to the job 2.7e-08 (0 differ by more than 1e-4)
   the particles of class 0 (neutral, and charged in no fit) by region and outcome: count, pT before -> after
     2.5-3.0    alpha below the median: weight 0                41  pT     67.5
     2.5-3.0    weight between 0 and 1                           2  pT     16.4
     2.5-3.0    weighted pT below the threshold: weight 0      152  pT    117.8
     |eta|<2.5  alpha below the median: weight 0               447  pT    363.8
     |eta|<2.5  weight 1 (alpha far above the median)            9  pT     34.7
     |eta|<2.5  weight between 0 and 1                          17  pT     55.6
     |eta|<2.5  weighted pT below the threshold: weight 0      172  pT    108.2
     |eta|>3.0  alpha below the median: weight 0                11  pT     19.2
     |eta|>3.0  weight 1 (alpha far above the median)            5  pT    125.0
     |eta|>3.0  weight between 0 and 1                           1  pT      6.0
     |eta|>3.0  weighted pT below the threshold: weight 0      762  pT   1138.7
   the weighted pT by kind and region [GeV]: sum pT -> sum w pT
     h           1629:   1246.4 ->    134.5 | |eta|<2.5 1123.1 -> 123.2; 2.5-3.0 123.3 -> 11.3; |eta|>3.0 0.0 -> 0.0;
     e              2:     18.8 ->     12.5 | |eta|<2.5 18.8 -> 12.5; 2.5-3.0 0.0 -> 0.0; |eta|>3.0 0.0 -> 0.0;
     mu             4:      4.7 ->      0.0 | |eta|<2.5 4.7 -> 0.0; 2.5-3.0 0.0 -> 0.0; |eta|>3.0 0.0 -> 0.0;
     gamma        164:    132.0 ->     23.8 | |eta|<2.5 132.0 -> 23.8; 2.5-3.0 0.0 -> 0.0; |eta|>3.0 0.0 -> 0.0;
     h0            69:    190.5 ->     30.1 | |eta|<2.5 112.8 -> 17.0; 2.5-3.0 77.7 -> 13.1; |eta|>3.0 0.0 -> 0.0;
     h_HF         693:   1215.7 ->    131.0 | |eta|<2.5 0.0 -> 0.0; 2.5-3.0 6.8 -> 0.0; |eta|>3.0 1208.9 -> 131.0;
     egamma_HF    106:     85.3 ->      0.0 | |eta|<2.5 0.0 -> 0.0; 2.5-3.0 5.3 -> 0.0; |eta|>3.0 80.0 -> 0.0;
   the charged hadrons by truth: sum pT -> sum w pT
     signal                 118:    130.6 ->     99.4
     pileup in time        1385:   1041.6 ->     22.5
     pileup out of time       0:      0.0 ->      0.0
     no particle            126:     74.2 ->     12.6
   signal charged hadrons of weight 0: 47, pT 31.20 GeV; of them removed by CHS 16 (pT 13.20), kept by CHS 31 (pT 18.00)
   the b jet cone: the candidates of pT > 1 GeV with their class and weight
     h          pT   13.21 eta  -1.544 | charged: in no fit, vertex 0 nearest, above 4 GeV  alpha  12.835 median  2.778 RMS 1.698 (5.9 RMS) -> weight 1.000 | CHS kept: in no vertex fit | signal | nearest vertex 0 (|dz| 0.0256 cm; to vertex 0 0.0256 cm)
     e          pT   12.50 eta  -1.565 | charged: in the fit of vertex 0                    alpha  12.985 median  2.778 RMS 1.698 (6.0 RMS) -> weight 1.000 | CHS - | signal
     h          pT   11.05 eta  -1.532 | charged: in no fit, weighted                       alpha  13.241 median  2.778 RMS 1.698 (6.2 RMS) -> weight 1.000 | CHS kept: in no vertex fit | signal | nearest vertex 4 (|dz| 0.0244 cm; to vertex 0 0.0313 cm)
     h          pT    6.96 eta  -1.603 | charged: in no fit, vertex 0 nearest, above 4 GeV  alpha  11.971 median  2.778 RMS 1.698 (5.4 RMS) -> weight 1.000 | CHS kept: in no vertex fit | signal | nearest vertex 0 (|dz| 0.0014 cm; to vertex 0 0.0014 cm)
     gamma      pT    5.76 eta  -1.645 | neutral                                            alpha  10.931 median  2.778 RMS 1.698 (4.8 RMS) -> weight 1.000 | CHS - | -
     gamma      pT    3.86 eta  -1.640 | neutral                                            alpha   9.754 median  2.778 RMS 1.698 (4.1 RMS) -> weight 1.000 | CHS - | -
     h          pT    3.64 eta  -1.565 | charged: in no fit, weighted                       alpha  13.389 median  2.778 RMS 1.698 (6.2 RMS) -> weight 1.000 | CHS kept: in no vertex fit | signal | nearest vertex 0 (|dz| 0.0115 cm; to vertex 0 0.0115 cm)
     gamma      pT    2.38 eta  -1.580 | neutral                                            alpha   9.209 median  2.778 RMS 1.698 (3.8 RMS) -> weight 1.000 | CHS - | -
     gamma      pT    2.34 eta  -1.433 | neutral                                            alpha   8.664 median  2.778 RMS 1.698 (3.5 RMS) -> weight 0.999 | CHS - | -
     gamma      pT    2.28 eta  -1.569 | neutral                                            alpha  10.622 median  2.778 RMS 1.698 (4.6 RMS) -> weight 1.000 | CHS - | -
     h          pT    2.09 eta  -1.686 | charged: in the fit of vertex 0                    alpha   8.484 median  2.778 RMS 1.698 (3.4 RMS) -> weight 1.000 | CHS kept: vertex 0 | signal
     gamma      pT    1.95 eta  -1.589 | neutral                                            alpha  13.298 median  2.778 RMS 1.698 (6.2 RMS) -> weight 1.000 | CHS - | -
     h          pT    1.48 eta  -1.914 | charged: in the fit of another vertex              alpha   8.486 median  2.778 RMS 1.698 (3.4 RMS) -> weight 0.000 | CHS removed: another vertex | pileup in time
     h          pT    1.45 eta  -1.650 | charged: in the fit of another vertex              alpha   8.693 median  2.778 RMS 1.698 (3.5 RMS) -> weight 0.000 | CHS removed: another vertex | pileup in time
     gamma      pT    1.43 eta  -1.600 | neutral                                            alpha   9.645 median  2.778 RMS 1.698 (4.0 RMS) -> weight 1.000 | CHS - | -
     h          pT    1.39 eta  -1.551 | charged: in the fit of another vertex              alpha   8.222 median  2.778 RMS 1.698 (3.2 RMS) -> weight 0.000 | CHS removed: another vertex | pileup in time
     h          pT    1.38 eta  -1.695 | charged: in the fit of another vertex              alpha   6.785 median  2.778 RMS 1.698 (2.4 RMS) -> weight 0.000 | CHS removed: another vertex | pileup in time
     h          pT    1.31 eta  -1.526 | charged: in the fit of another vertex              alpha   9.602 median  2.778 RMS 1.698 (4.0 RMS) -> weight 0.000 | CHS removed: another vertex | pileup in time
   the bbar jet cone: the candidates of pT > 1 GeV with their class and weight
     h_HF       pT   85.67 eta  -3.789 | neutral                                            alpha   9.345 median  4.836 RMS 0.631 (7.1 RMS) -> weight 1.000 | CHS - | -
     h_HF       pT   12.99 eta  -3.614 | neutral                                            alpha  12.411 median  4.836 RMS 0.631 (12.0 RMS) -> weight 1.000 | CHS - | -
     h_HF       pT   11.00 eta  -3.613 | neutral                                            alpha  11.777 median  4.836 RMS 0.631 (11.0 RMS) -> weight 1.000 | CHS - | -
     h_HF       pT    9.01 eta  -3.789 | neutral                                            alpha  12.426 median  4.836 RMS 0.631 (12.0 RMS) -> weight 1.000 | CHS - | -
     h_HF       pT    6.36 eta  -3.613 | neutral                                            alpha  10.924 median  4.836 RMS 0.631 (9.7 RMS) -> weight 1.000 | CHS - | -
     h_HF       pT    3.56 eta  -3.964 | neutral                                            alpha  12.407 median  4.836 RMS 0.631 (12.0 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    3.01 eta  -3.614 | neutral                                            alpha  11.758 median  4.836 RMS 0.631 (11.0 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    2.47 eta  -3.789 | neutral                                            alpha  12.413 median  4.836 RMS 0.631 (12.0 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    2.32 eta  -3.439 | neutral                                            alpha  10.866 median  4.836 RMS 0.631 (9.6 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    2.21 eta  -3.963 | neutral                                            alpha  10.847 median  4.836 RMS 0.631 (9.5 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    2.16 eta  -3.963 | neutral                                            alpha  11.747 median  4.836 RMS 0.631 (11.0 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    1.62 eta  -3.789 | neutral                                            alpha  11.126 median  4.836 RMS 0.631 (10.0 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    1.44 eta  -3.439 | neutral                                            alpha  11.140 median  4.836 RMS 0.631 (10.0 RMS) -> weight 0.000 | CHS - | -
     egamma_HF  pT    1.33 eta  -3.417 | neutral                                            alpha   8.909 median  4.836 RMS 0.631 (6.5 RMS) -> weight 0.000 | CHS - | -
     h_HF       pT    1.26 eta  -3.789 | neutral                                            alpha  11.039 median  4.836 RMS 0.631 (9.8 RMS) -> weight 0.000 | CHS - | -

-- 4. CHS and PUPPI side by side
   the jets clustered again (process PU22) equal those of the RECO file: CHS True, PUPPI True
   jets above 5 GeV (jetPtMin): ak4PFJets 152, ak4PFJetsCHS 127, ak4PFJetsPuppi 11; above 30 GeV: 10, 6, 2
   b    jet: generator pT 117.8 (visible 80.3)
     ak4PFJets        pT   85.63 eta  -1.586,  38 constituents, area 0.499 | charged had. 0.591, neutral had. 0.000, photons 0.266, HF had. 0.000, HF EM 0.000 (energy fractions)
     ak4PFJetsCHS     pT   73.62 eta  -1.575,  22 constituents, area 0.499 | charged had. 0.519, neutral had. 0.000, photons 0.313, HF had. 0.000, HF EM 0.000 (energy fractions)
     ak4PFJetsPuppi   pT   69.65 eta  -1.575,  14 constituents, area 0.509 | charged had. 0.530, neutral had. 0.000, photons 0.292, HF had. 0.000, HF EM 0.000 (energy fractions)
     ak8PFJetsPuppi   pT   87.81 eta  -1.642,  28 constituents, area 2.035 | charged had. 0.568, neutral had. 0.083, photons 0.217, HF had. 0.000, HF EM 0.000 (energy fractions)
   bbar jet: generator pT 115.9 (visible 115.9)
     ak4PFJets        pT  146.56 eta  -3.762,  17 constituents, area 0.499 | charged had. 0.000, neutral had. 0.994, photons 0.000, HF had. 0.994, HF EM 0.006 (energy fractions)
     ak4PFJetsCHS     pT  146.56 eta  -3.762,  17 constituents, area 0.499 | charged had. 0.000, neutral had. 0.994, photons 0.000, HF had. 0.994, HF EM 0.006 (energy fractions)
     ak4PFJetsPuppi   pT  124.47 eta  -3.753,   5 constituents, area 0.509 | charged had. 0.000, neutral had. 1.000, photons 0.000, HF had. 1.000, HF EM 0.000 (energy fractions)
     ak8PFJetsPuppi   pT  124.47 eta  -3.753,   5 constituents, area 2.005 | charged had. 0.000, neutral had. 1.000, photons 0.000, HF had. 1.000, HF EM 0.000 (energy fractions)
   the cones (Delta R < 0.4), scalar sum of pT [GeV]: PF -> CHS -> PUPPI
     b    jet charged            64.81 ->   50.99 ->   49.92
     b    jet photons            22.80 ->   22.80 ->   19.99
     b    jet neutral hadrons     0.00 ->    0.00 ->    0.00
     b    jet HF                  0.00 ->    0.00 ->    0.00
     b    jet all                87.61 ->   73.79 ->   69.91   (generator visible 80.3)
     bbar jet charged             0.00 ->    0.00 ->    0.00
     bbar jet photons             0.00 ->    0.00 ->    0.00
     bbar jet neutral hadrons     0.00 ->    0.00 ->    0.00
     bbar jet HF                147.62 ->  147.62 ->  125.03
     bbar jet all               147.62 ->  147.62 ->  125.03   (generator visible 115.9)
   b jet cone: kept by CHS, weight 0 in PUPPI: gamma, neutral 5 (pT 2.81), h, no particle 1 (pT 0.67), h, pileup in time 1 (pT 0.40)
   b jet cone: photons of weight 0: 5, pT 2.81 GeV, the hardest 0.60 GeV; photons of weight > 0: 7, pT 19.99
   b jet cone: charged hadrons kept by CHS whose track is in no vertex fit: 6, pT 35.93 GeV (truth: no particle, pileup in time, signal, signal, signal, signal)
   the CHS b jet (ak4PFJetsCHS, pT 73.62): 22 constituents; charged hadrons in no vertex fit 7, pT 36.06 GeV
```

```
etaphi page: PF (chapter 21) 2893.4, CHS 2180.3, PUPPI 331.9
  page pu_22_PUMit_zview_run1_event1.png
  page pu_22_PUMit_chs_run1_event1.png
  page pu_22_PUMit_alpha_run1_event1.png
  page pu_22_PUMit_weights_run1_event1.png
  page pu_22_PUMit_hf_run1_event1.png
  page pu_22_PUMit_etaphi_run1_event1.png
```

### 4.3 The parameters (`params_22_PUMit.txt`)

| module | parameter | value |
|---|---|---|
| `goodOfflinePrimaryVertices` | `cut` | `!isFake && ndof >= 4.0 && abs(z) <= 24.0 && abs(position.Rho) <= 2.0` |
| `pfPileUpJME` | `Vertices`, `PFCandidates` | `goodOfflinePrimaryVertices`, `particleFlowPtrs` |
| | `NumOfPUVtxsForCharged`, `DzCutForChargedFromPUVtxs` | 2, 0.2 cm |
| | `checkClosestZVertex`, `useVertexAssociation` | False, False |
| `puppi` | `candName`, `vertexName`, `applyCHS`, `useVertexAssociation` | `particleFlow`, `offlinePrimaryVertices`, True, False |
| | `PtMaxCharged`, `EtaMaxCharged`, `EtaMinUseDeltaZ`, `DeltaZCut`, `UseDeltaZCut`, `UseDeltaZCutForPileup` | 20 GeV, 99999, 2.4, 0.3 cm, True, False |
| | `NumOfPUVtxsForCharged`, `DeltaZCutForChargedFromPUVtxs` | 2, 0.2 cm |
| | `UseFromPV2Recovery`, `PtMinForFromPV2Recovery`, `UseFromPVLooseTight` | True, 4 GeV, False |
| | `PtMaxPhotons`, `EtaMaxPhotons`, `PtMaxNeutrals`, `PtMaxNeutralsStartSlope`, `MinPuppiWeight` | 20 GeV, 2.5, 200 GeV, 20 GeV, 0.01 |
| | `vtxNdofCut`, `vtxZCut` | 4, 24 cm (N, the vertex count of the neutral threshold) |
| | `puppiNoLep`, `invertPuppi`, `useExistingWeights`, `puppiDiagnostics` | False, False, False, False (True in the job of the chapter) |
| `puppi.algos[0]` (central) | `etaMin`, `etaMax`, `MinNeutralPt`, `MinNeutralPtSlope`, `MedEtaSF`, `RMSEtaSF`, `EtaMaxExtrap` | 0, 2.5, 0.2, 0.015, 1, 1, 2 |
| | `puppiAlgos`: `algoId`, `useCharged`, `cone`, `rmsPtMin`, `applyLowPUCorr` | 5, True, 0.4, 0.1 GeV, True |
| `puppi.algos[1]` (forward) | `etaMin`, `etaMax` | (2.5, 3.0), (3.0, 10.0) |
| | `MinNeutralPt`, `MinNeutralPtSlope`, `MedEtaSF`, `RMSEtaSF`, `EtaMaxExtrap` | (1.7, 2.0), (0.08, 0.08), (0.9, 0.75), (1.2, 0.95), 2.0 |
| | `puppiAlgos`: `algoId`, `useCharged`, `cone`, `rmsPtMin`, `applyLowPUCorr` | 5, False, 0.4, 0.5 GeV, True |
| `ak4PFJetsCHS`, `ak4PFJetsPuppi` | `src`, `srcWeights`, `applyWeight`, `rParam`, `jetPtMin`, `doAreaFastjet` | `pfNoPileUpJME` / `particleFlow`, - / `puppi`, False / True, 0.4, 5 GeV, True |

The full effective configuration of the seven modules, as the job ran them, is in `test/22_PUMit/out/params_22_PUMit.txt`.

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 22.2 | `pu_22_PUMit_zview_run1_event1.png` | 22.3.1: the charged hadrons within 0.6 cm of vertex 0, pT against z, by truth and CHS decision; the vertices |
| 22.3 | `pu_22_PUMit_chs_run1_event1.png` | 22.3.2: the b jet under CHS |
| 22.4 | `pu_22_PUMit_alpha_run1_event1.png` | 22.3.3: alpha of the particles of abs(eta) < 2 by class; the median and RMS |
| 22.5 | `pu_22_PUMit_weights_run1_event1.png` | 22.3.3: the PUPPI weight of every candidate in eta-phi |
| 22.6 | `pu_22_PUMit_hf_run1_event1.png` | 22.3.4: the bbar jet in the HF under PUPPI |
| 22.7 | `pu_22_PUMit_etaphi_run1_event1.png` | ledger: the scalar sum of pT against eta, all, CHS, PUPPI |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 22.5 come from `pumit_22_PUMit.txt` (section 3: N = 48 and the thresholds; section
4: the jets of the three collections, the bbar jet 146.6 -> 124.5 GeV, the b jet 85.6 -> 73.6 GeV, and the 7 charged
hadrons, 36.06 GeV, of the CHS b jet whose track is in no vertex fit; section 3: the two tracks of the b jet kept by
`UseFromPV2Recovery`).

`R` = `$CMSSW_RELEASE_BASE/src` = `/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/cmssw/CMSSW_15_0_5/src`;
`S` = the scratch area of the comparison (`p2/`, `b5/22_PUMit/`).

The configurations compared (no cmsRun job; `process.dumpPython()` of every module of each, 2916 dumps in Phase-2,
2892 in 2025, compared module by module; whether a module runs was checked against `process.schedule` and the tasks
associated with it):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:p2.root --python_filename p2_recopat_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:r3.root --python_filename r3_recopat_cfg.py --no_exec
python3 S/p2/dumpmods.py p2_recopat_cfg.py S/p2/p2mods      # global tag 150X_mcRun4_realistic_v1
python3 S/p2/dumpmods.py r3_recopat_cfg.py S/p2/r3mods      # global tag 150X_mcRun3_2025_realistic_v1
diff S/p2/r3mods/<label>.py S/p2/p2mods/<label>.py
python3 S/b5/22_PUMit/sched.py <cfg> <labels>               # in the schedule (paths, endpaths, associated tasks)?
python3 S/b5/22_PUMit/mods.py <cfg>                         # which era modifiers are active
python3 S/b5/22_PUMit/dumpsome.py test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py S/b5/22_PUMit/step7mods <labels>
```

No `conddb` command: CHS and PUPPI read no conditions. `PuppiProducer.cc`, `PFPileUp.cc` and `TopProjector.cc`
(`pfNoPileUpJME`) have no `esConsumes` / `getData` (`grep -n "esConsumes\|ESHandle\|getData"`: only `#include` lines
and the `produce(edm::Event&, const edm::EventSetup&)` signature); `goodOfflinePrimaryVertices` is a string-cut
`VertexSelector`. Every number of section 22.5 is in python or C++ of the release.

The active modifiers (`mods.py`, `Modifier._isChosen()`):

```
                      Phase-2 (p2_recopat_cfg.py)   2025 (r3_recopat_cfg.py)
phase2_common         True                          False
phase2_tracker        True                          False
phase2_timing         True                          False
phase2_timing_layer   True                          False
run3_common           True                          True     (the Phase-2 era inherits the Run-3 modifiers)
pp_on_AA              False                         False
```

The result of the comparison:

```
puppi                         DIFF  DeltaZCut 0.3 -> 0.1; EtaMinUseDeltaZ 2.4 -> 4.0; algos (below); rest identical
puppiNoLep                    DIFF  the same three differences; = puppi + puppiNoLep = True in both
primaryVertexAssociationJME   DIFF  EtaMinUseDz 2.4 -> 4.0; maxDzForPrimaryAssignment 0.3 -> 0.1 (useTiming False in both)
                                    defined, NOT in the schedule of p2, r3 nor of the book's step7 job
pfPileUpJME                   SAME  (PFPileUp: particleFlowPtrs, goodOfflinePrimaryVertices, checkClosestZVertex False,
                                    NumOfPUVtxsForCharged 2, DzCutForChargedFromPUVtxs 0.2, useVertexAssociation False)
pfNoPileUpJME                 SAME  (TPPFCandidatesOnPFCandidates, top pfPileUpJME, bottom particleFlowPtrs)
goodOfflinePrimaryVertices    SAME  ('!isFake && ndof >= 4.0 && abs(z) <= 24.0 && abs(position.Rho) <= 2.0')
particleFlowPtrs              SAME
pfPileUpJMENoHF, pfNoPileUpJMENoHF, goodOfflinePrimaryVerticesNoHF   SAME
primaryVertexAssociation      SAME  (useTiming False, vertices offlinePrimaryVertices)
offlinePrimaryVertices        SAME  (RecoChargedRefCandidatePrimaryVertexSorter, useTiming False)
unsortedOfflinePrimaryVertices DIFF TkFilterParameters.maxEta 2.4 -> 4.0; vertexTimeParameters algorithm 'fromTracksPID'
                                    in both vertexCollections (Phase-2 only)
offlinePrimaryVertices4D      DIFF  (track times tofPID4DnoPID:t0safe in Phase-2); scheduled in Phase-2 only
particleFlowBlock             DIFF  (among others) TrackTimingImporter with tofPID:t0 / sigmat0, mtdTrackQualityMVA,
                                    timeQualityThreshold 0.5, useTimeQuality True in Phase-2 only
packedPFCandidates            DIFF  storeTiming False -> True; covarianceVersion 1 -> 0
ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi, fixedGridRhoFastjetAll   SAME
  (ak4PFJetsCHS: src pfNoPileUpJME, applyWeight False; ak4PFJetsPuppi: src particleFlow, srcWeights puppi,
   applyWeight True; all jetPtMin 5.0)
```

The `puppi` difference, in full (`diff r3mods/puppi.py p2mods/puppi.py`):

```
3c3   DeltaZCut = 0.3                                   -> 0.1
7c7   EtaMinUseDeltaZ = 2.4                             -> 4.0
22,29c22,29  (algos[0])
      EtaMaxExtrap 2 ; MedEtaSF (1) ; MinNeutralPt (0.2) ; MinNeutralPtSlope (0.015) ; RMSEtaSF (1) ;
      etaMax (2.5) ; etaMin (0) ; ptMin (0)
  ->  EtaMaxExtrap 2.0 ; MedEtaSF (1.0, 1.0) ; MinNeutralPt (0.2, 0.2) ; MinNeutralPtSlope (0.015, 0.03) ;
      RMSEtaSF (1.0, 1.0) ; etaMax (2.5, 3.5) ; etaMin (0.0, 2.5) ; ptMin (0.0, 0.0)
42,48c42,48  (algos[1])
      MedEtaSF (0.9, 0.75) ; MinNeutralPt (1.7, 2.0) ; MinNeutralPtSlope (0.08, 0.08) ; RMSEtaSF (1.2, 0.95) ;
      etaMax (3.0, 10.0) ; etaMin (2.5, 3.0) ; ptMin (0.0, 0.0)
  ->  MedEtaSF (0.75) ; MinNeutralPt (2.0) ; MinNeutralPtSlope (0.08) ; RMSEtaSF (1.0) ;
      etaMax (10.0) ; etaMin (3.5) ; ptMin (0.0)
```

Identical in both (from the dumps): `algos[0].puppiAlgos` = algoId 5, useCharged True, applyLowPUCorr True, combOpt 0,
cone 0.4, rmsPtMin 0.1, rmsScaleFactor 1.0; `algos[1].puppiAlgos` = the same with useCharged False, rmsPtMin 0.5;
EtaMaxExtrap 2.0 in both PSets; DeltaZCutForChargedFromPUVtxs 0.2, NumOfPUVtxsForCharged 2, PtMaxCharged 20,
PtMaxNeutrals 200, PtMaxNeutralsStartSlope 20, PtMaxPhotons 20, EtaMaxPhotons 2.5, EtaMaxCharged 99999,
PtMinForFromPV2Recovery 4, UseDeltaZCut True, UseDeltaZCutForPileup False, UseFromPV2Recovery True,
UseFromPVLooseTight False, MinPuppiWeight 0.01, applyCHS True, useExp False, invertPuppi False, useVertexAssociation
False, vertexAssociationQuality 0, vertexName offlinePrimaryVertices, candName particleFlow, vtxNdofCut 4, vtxZCut 24.

The schedule (`sched.py`; IN = in a path/endpath or in a task associated with the schedule):

```
                              p2      r3      step7 (book)
puppi, puppiNoLep             IN      IN      IN
pfPileUpJME, pfNoPileUpJME    IN      IN      IN
goodOfflinePrimaryVertices    IN      IN      IN
primaryVertexAssociation      IN      IN      IN
primaryVertexAssociationJME   NOT     NOT     NOT     (defined in all three)
ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi   IN  IN  IN
offlinePrimaryVertices4D      IN      NOT     NOT
tofPID, trackTimeValueMapProducer   IN   (undefined)  (undefined)
```

The book's 2025 job (`test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py`, global tag 150X_mcRun3_2025_realistic_v1) against
the r3 dumps: `puppi`, `puppiNoLep`, `pfPileUpJME`, `pfNoPileUpJME`, `goodOfflinePrimaryVertices`,
`primaryVertexAssociation`, `offlinePrimaryVertices`, `unsortedOfflinePrimaryVertices`, `ak4PFJetsCHS`,
`ak4PFJetsPuppi`, `particleFlowPtrs`: all SAME.

The claims of section 22.5 and where they were checked:
- The default Phase-2 version and its conditions: as in chapter 15 (section 4.5); `150X_mcRun4_realistic_v1` in
  `S/p2/p2mods/_globaltag.txt`.
- No conditions in CHS / PUPPI: the grep above.
- PUPPI's Phase-2 tune: `R/CommonTools/PileupAlgos/python/Puppi_cff.py` lines 3-13 (`puppiCentral`, useCharged True,
  rmsPtMin 0.1), 15-25 (`puppiForward`, useCharged False, rmsPtMin 0.5), 28-47 (the clone, PtMaxNeutralsStartSlope 20
  line 37, PtMaxPhotons 20 line 38, UseFromPV2Recovery True / PtMinForFromPV2Recovery 4 lines 39-40, comment
  "#only one PSet is defined in reference" line 46), 48-59 (the Run-3 forward PSet: etaMin 2.5/3.0, etaMax 3.0/10.0,
  MinNeutralPt 1.7/2.0, MinNeutralPtSlope 0.08/0.08, RMSEtaSF 1.20/0.95, MedEtaSF 0.90/0.75, EtaMaxExtrap 2.0 line 56),
  74-102 (`phase2_common.toModify(puppi, EtaMinUseDeltaZ = 4.0, DeltaZCut = 0.1, algos = ...)`, the two PSets lines
  79-101, "#Normally 0" lines 83 and 93, EtaMaxExtrap 2.0 lines 88 and 98), 107-109 (`puppiNoLep = puppi.clone(puppiNoLep
  = True)`); the Run-3 central PSet = the defaults of `R/CommonTools/PileupAlgos/src/PuppiAlgo.cc` lines 250-257
  (etaMin 0, etaMax 2.5, ptMin 0, MinNeutralPt 0.2, MinNeutralPtSlope 0.015, RMSEtaSF 1.0, MedEtaSF 1.0, EtaMaxExtrap 2.0).
  No other `toModify(puppi` in `CommonTools/PileupAlgos`, `CommonTools/ParticleFlow`, `RecoJets/JetProducers`,
  `RecoParticleFlow/Configuration`, `PhysicsTools/PatAlgos` python (bounded grep), consistent with the dump diff.
- The vertex track acceptance: `R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py` line 19
  (maxEta 2.4) and lines 137-140 ("# higher eta cut for the phase 2 tracker", `phase2_tracker`, maxEta 4.0); the dumps
  of `unsortedOfflinePrimaryVertices`.
- The weights by vertex fit, whatever the region: `R/CommonTools/PileupAlgos/src/PuppiContainer.cc` lines 304-307
  (id 1 -> weight 1, id 2 -> weight 0 when applyCHS); the ids: `R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc`
  lines 217-296 (vertex loop with `trackWeight` 223-251, dz to the first vertex 225-226, tmpFromPV 252-263, the
  NumOfPUVtxsForCharged recovery 274-276, id 0 by default and the rescues 279-294: PtMaxCharged 281-282, EtaMaxCharged
  283-284, dz rescue for |eta| >= EtaMinUseDeltaZ 285-286, FromPV2 recovery 287-288).
- The PF block linking tracks to the HF in Phase-2: chapter 19, section 19.5 (`particleFlowBlock_cfi.py` lines 41-64).
- The 2025 numbers of the jets (given to this section by the main author, from the chapter-22 analysis of the RECO file
  of chapter 15): b jet generator 117.8 GeV (80.3 without neutrinos), eta -1.59, ak4PFJets 85.6, ak4PFJetsCHS 73.6,
  ak4PFJetsPuppi 69.7; bbar jet generator 115.9 GeV, eta -3.75, ak4PFJets 146.6, CHS 146.6, PUPPI 124.5; number of
  jets ak4PFJets 152, CHS 127, PUPPI 11; 64 pileup collisions in the crossing of the signal; 50 reconstructed vertices.
- The pileup reference: `PuppiAlgo.cc` lines 88-89 (rmsPtMin), 99-103 ("added by Nhan -- for all eta regions, compute
  mean/RMS from the central charged PU": |eta| < EtaMaxExtrap and id 2), 104-106 (the vertex-0 alphas, "for the low PU
  case"), 112-179 (`computeMedRMS`: median 133-134, RMS from the values below the median 143, the low-PU adjustment
  159-170, per-eta RMSEtaSF / MedEtaSF 175-178), 183-216 (`compute`: 1 if no pileup particle 190-191, lVal line 206,
  chisquared_cdf line 214); `PuppiContainer.cc` lines 290-296 (`useExp`); EtaMaxExtrap: `PuppiAlgo.cc` line 257,
  `Puppi_cff.py` lines 56, 88, 98.
- The neutral threshold: `R/CommonTools/PileupAlgos/interface/PuppiAlgo.h` line 33 (`neutralPt = cur_NeutralPtMin +
  iPUProxy * cur_NeutralPtSlope`); `PuppiContainer.cc` line 319 (applied to id 0 on the weighted pt), 322-324 (photon
  protection), 326-328 (neutral protection, clamp((pt - 20)/(200 - 20), w, 1)); `PuppiProducer.cc` lines 166-174 (the
  vertex count: !isFake, ndof >= vtxNdofCut, |z| <= vtxZCut, offlinePrimaryVertices); the values from the dumps.
  Arithmetic: 0.2 + 0.015 x 50 = 0.95; 1.7 + 0.08 x 50 = 5.7; 2.0 + 0.08 x 50 = 6.0 GeV (upper bounds, N <= 50);
  per 100 vertices: 0.015 x 100 = 1.5, 0.030 x 100 = 3, 0.08 x 100 = 8 GeV; 0.2 + 0.03 N < 2.0 + 0.08 N for all N >= 0.
  The densities "19 per cm at the centre, 7 in our crossing" and "about 7.5 collisions within 0.2 cm at 200": chapter 17,
  section 17.5 (sigma_z 4.26 cm of `BeamSpotObjects_HLLHC_z4p3cm_t193ns_14TeV_nominal_mc`, 3.6 cm in 2025).
- CHS: `R/CommonTools/ParticleFlow/src/PFPileUpAlgo.cc` lines 15-21 (only `reco::PFCandidate::h`), 25-36 (kept if
  vertex -1 or 0, or vertex <= NumOfPUVtxsForCharged and |cand.vertex().z() - vertices[0].z()| < DzCut), 40-62 (the
  vertex of largest `trackWeight`), 64-81 (closest-z fallback, off); `R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`
  lines 8-10 (comment quoted), 11-19 (the JME values), 20-25 (`phase2_common`: maxDzForPrimaryAssignment 0.1, EtaMinUseDz
  4.0), 27-32 (`pfPileUpJME`: checkClosestZVertex False line 29, the two copied numbers lines 30-31), 33-34;
  `R/CommonTools/ParticleFlow/python/goodOfflinePrimaryVertices_cfi.py` lines 4-5;
  `R/CommonTools/ParticleFlow/plugins/PFPileUp.cc` lines 172-182 (`useVertexAssociation` branch), 207 (default False).
- The time: `R/Configuration/Geometry/README.md` lines 136 ("I10: Fast Timing detector (LYSO barrel (bars along phi
  flat), silicon endcap)"), 143 (I17), 178 (D110 = T35+C18+M11+I17+O9+F8);
  `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 80-105 (`phase2_timing_layer`,
  TrackTimingImporter, tofPID:t0 / sigmat0, mtdTrackQualityMVA, threshold 0.5); `R/RecoParticleFlow/PFProducer/src/PFAlgo.cc`
  lines 3189-3191 (`setTime(elt.time(), elt.timeError())` if `elt.isTimeValid()`);
  `R/RecoVertex/Configuration/python/RecoVertex_cff.py` lines 87-90 (vertex time `fromTracksPID`, also chapter 17);
  `PuppiProducer.cc` lines 186-192, 264-265 (what is filled), 223-251 (vertex by fit weight or dz);
  `R/CommonTools/PileupAlgos/interface/RecoObj.h` lines 16, 32 (`time(0)`, "Usefule Info"; `grep -n -i time` over
  `CommonTools/PileupAlgos/{plugins,src,interface}`: only these two lines);
  `R/CommonTools/RecoAlgos/src/PrimaryVertexAssignment.cc` lines 45-50, 59-64, 87-101, 121, 128;
  `R/CommonTools/RecoAlgos/plugins/PrimaryVertexSorter.h` line 377 (`useTiming` default false); the dumps (useTiming
  False in primaryVertexAssociation and primaryVertexAssociationJME; the only modules with `useTiming = True` are
  offlinePrimaryVertices4D*, and simPFProducer in Phase-2); `R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py`
  lines 26 (False) and 47-48 (`phase2_timing.toModify(packedPFCandidates, storeTiming = True)`).
- The two numbers of the event, filled from this chapter: N = 48 (`pumit_22_PUMit.txt`, section 3: the vertices of
  offlinePrimaryVertices not fake, with ndof >= 4 and |z| <= 24 cm; thresholds 0.92, 5.54, 5.84 GeV), and the charged
  hadrons of the CHS b jet whose track is in no fit of goodOfflinePrimaryVertices: 7, 36.06 GeV (section 4, "the CHS b
  jet").
- Not verified, and not claimed: what the Phase-2 tune would do to our event (no Phase-2 job was run: the text says
  "would" and "could"); the origin and the date of the Phase-2 PUPPI numbers (the release has no history and the file
  no comment beyond "#Normally 0"); how many vertices the Phase-2 vertex finding would reconstruct at 200 collisions
  (only the per-vertex slopes are quoted); whether the Phase-2 PF candidates at eta -3.75 would actually be charged
  hadrons with a track (only that the PF block can link tracks to the HF and that the vertex tracks reach |eta| = 4.0);
  the MTD time resolution and the efficiency of `mtdTrackQualityMVA`; PUPPI in the Phase-2 HLT (not this chapter);
  `pfCHS` and `packedpuppi` of MiniAOD (chapter 24).

The per-module dumps (`p2mods/`, `r3mods/`: one file per module label) and the helper scripts named above were made in a scratch directory and are not kept: `python3 test/common/recoParams.py <cfg> <module>...` on the two configurations of the cmsDriver.py commands gives the same dumps.
