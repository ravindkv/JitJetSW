# [E0] Chapter 25, BTag: technical companion

b tagging: the impact parameters (step 1), the secondary vertices (step 2), the neural networks DeepJet, ParticleNet
and UParT (step 3) and the discriminators with the truth flavour (step 4). ONE sample, the mixed event (Rule H of the
Constitution). A reconstruction step that leaves the energy unchanged (Rule L1): B1, B2, one section per step, B4, B5.
Script: `test/25_BTag/run_25_BTag.sh`; everything it produces goes to `test/25_BTag/out/`. Every number of
`doc/chapter/chapter_25_BTag.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/24_JEC/out/step8_MINIAOD_24_JEC.root` (the b tagging was made by the PAT job of chapter 24); the truth from
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root` and the hit association of chapter 16,
`test/16_Track/out/dump_16_Track.root`.

## 1. The cmsDriver.py commands

None: the b tagging of the book is that of the PAT job of chapter 24 (`cmsDriver.py step8 -s PAT --datatier MINIAODSIM
--eventcontent MINIAODSIM`, see `chapter_24_JEC.md`, section 1), which runs
`PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py` on `slimmedJetsPuppi` (DeepJet, ParticleNet central
and forward, UParT V01 and V00, DeepCSV, the IP taggers) and on `slimmedJets` (ParticleNet CHS); the secondary vertices
come from the RECO job of chapter 15 (`inclusiveVertexing_cff.py`).

## 2. The cmsRun on the python config

MiniAOD keeps only the scores of the taggers (`pat::Jet::bDiscriminator`), not the tag infos. The small job (Rule L)
`test/25_BTag/btagInfos_25_BTag_cfg.py` makes the b tagging of the PAT job again on the MiniAOD with the release's
`updateJetCollection` (`PhysicsTools/PatAlgos/python/tools/jetTools.py`) and keeps the tag infos:

```
cd $J/test/25_BTag/out
cmsRun ../btagInfos_25_BTag_cfg.py gt=auto:phase1_2025_realistic \
  input=file:../../24_JEC/out/step8_MINIAOD_24_JEC.root output=btagInfos_25_BTag.root > btagInfos_25_BTag.log 2>&1
```

- `jetSource = slimmedJetsPuppi`, `pvSource = offlineSlimmedPrimaryVertices`, `svSource = slimmedSecondaryVertices`,
  `jetCorrections = AK4PFPuppi, L2Relative L3Absolute`, the DeepJet and UParT discriminators, `btagInfos =
  pfImpactParameterTagInfos, pfInclusiveSecondaryVertexFinderTagInfos, pfDeepFlavourTagInfos`, `postfix = BTag25`.
- The output keeps everything (`keep *`): the refs of the tag infos point to the vertices and candidates of MiniAOD,
  which must be in the same file. The UParT tag info is dropped: `UnifiedParticleTransformerAK4Features` has no ROOT
  dictionary in the release, and writing it stops the job (FatalRootError).
- The modules are unscheduled; the EndPath carries `getPatAlgosToolsTask(process)`, without it nothing runs.
- About 30 seconds. The scores made again agree with the stored ones: for our b jet DeepJet probb 0.5024 (stored
  0.5014), UParT probb 0.3185 (0.3184), probc 0.5034 (0.5036); over all classes and the 9 jets the largest difference
  is 0.0367 (UParT ptcorr, the jet of 10.27 GeV). The cause of the differences was not tracked down.

## 3. The analyzer configs

```
cd $J/test/25_BTag/out
python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py \
  pfImpactParameterTagInfosSlimmedPuppiWithDeepTags pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags \
  pfDeepFlavourTagInfosSlimmedPuppiWithDeepTags pfDeepFlavourJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags \
  pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags \
  pfUnifiedParticleTransformerAK4DiscriminatorsJetTagsSlimmedPuppiWithDeepTags \
  pfImpactParameterTagInfosPuppi pfTrackCountingHighEffBJetTagsPuppi patJetFlavourAssociationPuppi \
  slimmedSecondaryVertices > params_25_BTag.txt
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py inclusiveCandidateVertexFinder \
  candidateVertexMerger candidateVertexArbitrator inclusiveCandidateSecondaryVertices >> params_25_BTag.txt
python3 ../btag_25_BTag.py btagInfos_25_BTag.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root ledger_25_BTag.txt \
  tracks_25_BTag.txt ../../16_Track/out/dump_16_Track.root > btag_25_BTag.txt
python3 ../btagPages_25_BTag.py tracks_25_BTag.txt $PWD/btag_25_BTag.pdf "<label>" > btagpages_25_BTag.log
```

- `btag_25_BTag.py` (FWLite):
  - section 0: the primary vertex against the generator; the B- (pT, flight, its D0 decay), the B+, the stable charged
    products of the B-; the jets of `slimmedJetsPuppi` with hadron and parton flavour and the number of ghost hadrons
    (the ghosts themselves are refs to a product of the PAT job that is not stored).
  - section 1: the tracks of `pfImpactParameterTagInfos` per jet; for our b jet each track with IP2D, IP3D, their
    significances, the distance to the jet axis, the decay length, the vertex it was fitted to, its dz and its origin;
    track counting by hand (|distance to axis| < 0.07 cm, decay length < 5 cm, the second 3D significance); the stored
    track counting, jet probability, jet B probability; the charged constituents and why the IP step drops them.
  - section 2: the secondary vertices of RECO and MiniAOD; those near the b jet; the vertex of the tag info against the
    truth (distance to the B- and D0 decays), its tracks with origin; the K0S vertices.
  - section 3: the DeepJet inputs of the b jet (charged, neutral, vertices); the class probabilities of all taggers for
    our two jets; the scores made again against the stored ones.
  - section 4: the discriminators of every jet; UParT BvsAll, CvsB, CvsL by hand; the CHS jets.
  - writes `ledger_25_BTag.txt` and `tracks_25_BTag.txt` (PV, GPV, BDEC, DDEC: the primary vertex, the true one, the
    B- and D0 decays; SV: the vertex of the b jet; T: the selected tracks of the b jet with their origin; J: the jets with
    flavour and scores; S: the slimmed secondary vertices; C: the constituents of the b jet; SC, SCN: the class
    probabilities; GJ: the generator jets of the b and the bbar; units cm and GeV).
- The truth of a track: `TrackOrigin` in `test/common/recoTruth.py`: a packed candidate is matched to `generalTracks` by
  direction (dR < 0.01, same charge), the track to the `TrackingParticle` with most of its hits (the tree `trk` of
  `dump_16_Track.root`, chapter 16), the `TrackingParticle` to its generator particle (or up its parent vertices for a
  particle made by Geant4). MiniAOD's own `packedPFCandidateToGenAssociation` links only 2 of the 2667 candidates of our
  event.
- `btagPages_25_BTag.py` (`test/common/recoDisplay.py`) draws `btag_25_BTag.pdf` and the PNGs
  `btag_25_BTag_<page>_run1_event1.png`, pages `xy`, `rz`, `scores`, `discr`, `etaphi`; the tracks are straight lines
  through their point of closest approach, clipped to the frame.

## 4. The tables

### 4.1 The ledger (`ledger_25_BTag.txt`, in full)

```
== ledger_25_BTag: the b tagging of the event 1:1:1 (slimmedJetsPuppi of the MiniAOD of chapter 24)

-- 1. Energy: b tagging adds and removes nothing; the jets keep the energy of chapter 24 [GeV]
   jet    E (24)    E (25)    pT (24)   pT (25)
   b       198.64   198.64    78.79    78.79
   bbar   2705.42  2705.42   126.74   126.74
   what the stage made of the b jet (raw PUPPI pT 69.65): charged constituents 49.92 GeV of pT (72%); selected tracks 9, 51.35 GeV;
      displaced (3D significance > 3, near the axis) 2 tracks, 24.27 GeV; secondary vertex: 3 tracks, 36.76 GeV (53% of the raw pT), mass 0.670 GeV

-- 2. Decision: the scores of our two jets and their truth flavour
   b    pT 78.79 eta -1.575 hadronFlavour 5 partonFlavour 5 | DeepJet b 0.6219 | PNet BvsAll 0.2583 | UParT BvsAll 0.4951 CvsB 0.5043 | UParT V1 BvsAll 0.6899 | PNet forward q 0.0000 g 0.0000
   bbar pT 126.74 eta -3.753 hadronFlavour 5 partonFlavour -5 | DeepJet b 0.0178 | PNet BvsAll -10.0000 | UParT BvsAll -10.0000 CvsB -10.0000 | UParT V1 BvsAll -10.0000 | PNet forward q 0.6754 g 0.3246
## ledger b_uparT_bvsall=0.4951 b_deepjet=0.6219 sv_mass=0.670 sv_flight_mm=5.877
```

### 4.2 The numbers of the steps (`btag_25_BTag.txt`, in full, and `btagpages_25_BTag.log`)

```
== btag_25_BTag: the b tagging of the event 1:1:1, the mixed event (MiniAOD of chapter 24, tag infos made again)
primary vertex (offlineSlimmedPrimaryVertices[0]): x 0.2740 y -0.1683 z 31.1403 mm, 0 tracks (ndof 122.2); 50 vertices in the event
generator primary vertex of the signal: x 0.2766 y -0.1690 z 31.1193 mm; reconstructed - generated: -2.6 0.7 20.9 um
B- (the b jet): pT 94.28 eta -1.567, p 235.8 GeV, decays at x -1.2825 y -2.8831 z 23.9442 mm: flight 7.828 mm (transverse 3.130 mm), gamma beta 44.7
   its D0: pT 34.02, decays at x -1.3019 y -2.9184 z 23.8524 mm, 100.2 um after the B decay (7.928 mm from the primary vertex)
B+ (the bbar jet): pT 112.62 eta -3.747, decays 117.3 mm from the primary vertex (transverse 5.5 mm)
the stable charged products of the B-:
      11 pT   4.95 eta -1.431 phi -2.210
    -211 pT  11.00 eta -1.533 phi -2.065
     211 pT  13.31 eta -1.545 phi -2.081
   and the K0S (neutral, decays in the tracker, made by Geant4)

-- 0. The jets (slimmedJetsPuppi, 9 jets) and their flavour
   jet      pT    eta     phi  hadronFlavour partonFlavour  B hadrons C hadrons (ghosts)  signal
   0   126.74 -3.753   1.006     5  -5   1 1   bbar
   1    78.79 -1.575  -2.083     5   5   1 1   b
   2    23.38  1.165   2.439     0   3   0 0   
   3    17.19 -2.664  -1.587     0  21   0 0   
   4    16.68 -2.711   2.993     0  21   0 0   
   5    13.76 -2.025  -1.998     0  21   0 0   
   6    10.28  0.644  -0.323     0   1   0 0   
   7    10.27  1.829   1.730     0  21   0 0   
   8    10.03  4.835   0.350     0  21   0 0   
   (the ghost hadrons are references to a product of the PAT job that is not stored: only their number is read)
   generator jets of the signal (ak4GenJets): b 117.79 eta -1.589, bbar 115.94 eta -3.746

-- 1. Step 1: the tracks that miss the vertex (pfImpactParameterTagInfos)
   selection: pT > 1 GeV, >= 1 pixel hit, |IP_xy| < 0.2 cm, |dz| < 17 cm, chi2/ndof < 5, dR(jet) < 0.4 (params_25_BTag.txt)
   jet 0 pT 126.74 eta -3.753: 0 tracks selected
   jet 1 pT 78.79 eta -1.575: 9 tracks selected
   jet 2 pT 23.38 eta 1.165: 8 tracks selected
   jet 3 pT 17.19 eta -2.664: 4 tracks selected
   jet 4 pT 16.68 eta -2.711: 4 tracks selected
   jet 5 pT 13.76 eta -2.025: 6 tracks selected
   jet 6 pT 10.28 eta 0.644: 5 tracks selected
   jet 7 pT 10.27 eta 1.829: 5 tracks selected
   jet 8 pT 10.03 eta 4.835: 0 tracks selected
   our b jet: 9 tracks selected (the jet as the tag info sees it: pT 69.65, the raw PUPPI jet)
   pT [GeV]  pdgId   IP2D [um] sig2D   IP3D [um]  sig3D   dist to axis [um]  decay length [mm]  vertex  dz [mm]  origin
     1.39    211     -391.5  -2.71    20319.2  109.65   -19906.2   36.683     3   -50.02   pileup (bx 0, collision 26), TP 211
     1.31    211       23.7   0.34     1571.7   21.81    -1452.7    9.281    11    -3.78   pileup (bx 0, collision 24), TP 211
    11.05   -211       86.8   3.53      155.7    6.77      -33.6    8.217     4    -0.41   B-: -211 of the D0
    13.21    211       13.1   0.60      105.2    5.40       -7.9    8.467     0    -0.26   B-: 211 of the D0
    12.50     11      -29.6  -0.35       86.2    1.98      -46.2   17.981     0    -0.20   B-: 22 of the D*0_0 (Geant4 11 from it)
     2.09    211      -26.8  -0.55      -39.0   -0.80      -34.6    0.173     0     0.08   signal: 211
     6.96   -211     -488.3 -10.35     -488.3  -10.33     -486.1    3.951     0    -0.01   B-: 310 of the D0 (Geant4 -211 from it)
     1.45   -211     -195.6  -1.59   -24040.9 -153.52   -23534.7   47.793     9   -64.67   pileup (bx 0, collision 52), TP -211
     1.38   -211      -19.7  -0.24   -15346.7 -156.55   -15219.5   21.316    20   -43.30   pileup (bx 0, collision 44), TP -211
   tracks with |distance to the jet axis| < 0.07 cm and decay length < 5 cm (the cuts of the track counting): 5
   their 3D significances in decreasing order: 6.77 5.40 1.98 -0.80 -10.33
   track counting (the second largest): 5.3982 by hand on the packed candidates; stored 5.3999 (pfTrackCountingHighEffBJetTagsPuppi of the PAT job, on the PF candidates of RECO, before the packing); slimmedJets (CHS) 6.7725
   jet probability (pfJetProbabilityBJetTags) 0.4602, jet B probability 2.3886 (stored; they need the track-probability calibration of the global tag)
   charged constituents of the b jet: 7; other cut 1, pT < 1 GeV 1, selected 5
      pT  13.21 pdgId   211 PUPPI weight 1.00  selected     B-: 211 of the D0
      pT  12.50 pdgId    11 PUPPI weight 1.00  selected     B-: 22 of the D*0_0 (Geant4 11 from it)
      pT  11.05 pdgId  -211 PUPPI weight 1.00  selected     B-: -211 of the D0
      pT   6.96 pdgId  -211 PUPPI weight 1.00  selected     B-: 310 of the D0 (Geant4 -211 from it)
      pT   3.64 pdgId   211 PUPPI weight 1.00  other cut    B-: 22 of the D*0_0 (Geant4 -11 from it)
      pT   2.09 pdgId   211 PUPPI weight 1.00  selected     signal: 211
      pT   0.47 pdgId   211 PUPPI weight 1.00  pT < 1 GeV   signal: 211
   our bbar jet (eta -3.753): 0 tracks selected (beyond the tracker, |eta| > 2.5)

-- 2. Step 2: the secondary vertices
   inclusiveCandidateSecondaryVertices (RECO): 3; slimmedSecondaryVertices (MiniAOD): 3; slimmedKshortVertices 6
   slimmed secondary vertices within dR 0.4 of the b jet: 2
      SV x -1.316 y 1.333 z 24.131 mm: 2 tracks, mass 0.661 GeV, pT 2.50, eta -1.817 phi 2.323, 7.343 mm from the PV, dR to the b jet 1.89
      SV x 0.176 y -0.590 z 30.084 mm: 2 tracks, mass 0.501 GeV, pT 3.18, eta -1.786 phi -1.806, 1.142 mm from the PV, dR to the b jet 0.35
      SV x -0.876 y -2.162 z 25.733 mm: 3 tracks, mass 0.670 GeV, pT 36.76, eta -1.548 phi -2.078, 5.877 mm from the PV, dR to the b jet 0.03
   the vertices of the b jet in pfInclusiveSecondaryVertexFinderTagInfos: 1
   SV 0: x -0.876 y -2.162 z 25.733 mm; 3 tracks, mass 0.670 GeV, pT 36.76 GeV (47% of the jet pT 78.79), chi2 2.46 ndof 2.81
        flight distance 3D 5.877 mm (significance 2.57), 2D 2.302 mm (significance 2.46); cos(flight, momentum) 0.9998
        against the truth: B- decay vertex 1.971 mm away (3D flight of the B- 7.828 mm), D0 decay vertex 2.071 mm away
        track pT  11.05 pdgId  -211  dxy -88.0 um dz -410.5 um  B-: -211 of the D0
        track pT  13.21 pdgId   211  dxy -13.1 um dz -255.7 um  B-: 211 of the D0
        track pT  12.50 pdgId    11  dxy -29.6 um dz -202.0 um  B-: 22 of the D*0_0 (Geant4 11 from it)
   K0S vertex in the b jet (slimmedKshortVertices): x -16.30 y -17.81 z -28.99 mm, 64.8 mm from the PV, mass 0.5054 GeV, pT 0.92

-- 3. Step 3: the networks
   DeepJet (pfDeepFlavourTagInfos) of the b jet: jet pT 69.65 eta -1.575; 6 charged candidates (of at most 25), 7 neutral (25), 2 secondary vertices (4), npv 50
   charged: pT ratio, dR, 2D IP [um] and significance, 3D IP [um] and significance, distance to the jet axis [um], vertex association, PUPPI weight
      0.008 0.020    685.2    9.11    686.7    9.13   -297.5 5 1.00
      0.019 0.046     86.8    3.53    155.7    6.77    -33.6 5 1.00
      0.012 0.031     13.1    0.60    105.2    5.40     -7.9 4 1.00
      0.004 0.011    -29.6   -0.35     86.2    1.98    -46.2 5 1.00
      0.106 0.283    -26.8   -0.55    -39.0   -0.80    -34.6 7 1.00
      0.011 0.028   -488.3   -1.00   -488.3   -1.00   -486.1 5 1.00
   neutral: pT ratio, dR, is a photon, HCAL fraction, PUPPI weight
      -0.972 -0.586 1 0.00 1.00
      -0.967 -0.505 1 0.00 1.00
      -0.917 -0.524 1 0.00 1.00
      -0.945 -0.457 1 0.00 1.00
      -0.979 -0.445 1 0.00 1.00
      -0.966 -0.407 1 0.00 1.00
      -0.966 -0.336 1 0.00 1.00
   secondary vertices: pT, mass, tracks, 3D flight [mm] and significance, 2D flight [mm] and significance
      36.76 0.670 3 5.877 2.57 2.302 2.46
      3.18 0.501 2 1.142 0.92 0.433 1.01
   the b jet (pT 78.79 eta -1.575):
      DeepJet  probb 0.5014, probbb 0.0023, problepb 0.1182, probc 0.3671, probuds 0.0040, probg 0.0070
      PNet     probb 0.2580, probc 0.7382, probuds 0.0014, probg 0.0012
      UParT    probb 0.3184, probbb 0.0023, problepb 0.1742, probc 0.5036, probu 0.0004, probd 0.0004, probs 0.0002, probg 0.0002
      PNetFwd  probq 0.0000, probg 0.0000
      UParTV1  probb 0.4416, probbb 0.0145, problepb 0.2331, probc 0.3092
      DeepCSV  probb 0.4289, probbb 0.0036, probc 0.5286, probudsg 0.0389
      UParT lepton classes: probele 0.0000, probmu 0.0000
   the bbar jet (pT 126.74 eta -3.753):
      DeepJet  probb 0.0136, probbb 0.0001, problepb 0.0041, probc 0.0550, probuds 0.6720, probg 0.2552
      PNet     probb 0.0000, probc 0.0000, probuds 0.0000, probg 0.0000
      UParT    probb -1.0000, probbb -1.0000, problepb -1.0000, probc -1.0000, probu -1.0000, probd -1.0000, probs -1.0000, probg -1.0000
      PNetFwd  probq 0.6754, probg 0.3246
      UParTV1  probb -1.0000, probbb -1.0000, problepb -1.0000, probc -1.0000
      DeepCSV  probb -1.0000, probbb -1.0000, probc -1.0000, probudsg -1.0000
      UParT lepton classes: probele -1.0000, probmu -1.0000
   the scores made again by btagInfos_25_BTag_cfg.py against those of the PAT job, 9 jets: largest difference 0.0367 (pfUnifiedParticleTransformerAK4JetTags:ptcorr, jet 10.27 GeV)
   b jet: DeepJet probb 0.5024 (stored 0.5014), UParT probb 0.3185 (stored 0.3184), UParT probc 0.5034 (stored 0.5036)

-- 4. Step 4: the decision: the discriminators of every jet of slimmedJetsPuppi
   jet     pT    eta  hadFl | DeepJet b+bb+lepb | PNet BvsAll CvsB CvsL | UParT BvsAll CvsB CvsL | UParT V1 BvsAll
   0  126.74 -3.753   5 | 0.0178 | -10.0000 -10.0000 -10.0000 | -10.0000 -10.0000 -10.0000 | -10.0000  bbar
   1   78.79 -1.575   5 | 0.6219 |  0.2583  0.7410  0.9965 |  0.4951  0.5043  0.9976 |  0.6899  b
   2   23.38  1.165   0 | 0.0177 |  0.0118  0.8872  0.0941 |  0.0087  0.9531  0.1778 |  0.0062  
   3   17.19 -2.664   0 | 0.0939 | -10.0000 -10.0000 -10.0000 | -10.0000 -10.0000 -10.0000 | -10.0000  
   4   16.68 -2.711   0 | 0.0957 | -10.0000 -10.0000 -10.0000 | -10.0000 -10.0000 -10.0000 | -10.0000  
   5   13.76 -2.025   0 | 0.0259 |  0.0414  0.7568  0.1345 |  0.0173  0.9396  0.2730 |  0.0297  
   6   10.28  0.644   0 | 0.1643 |  0.0315  0.4770  0.0297 |  0.2148  0.7228  0.7133 |  0.1572  
   7   10.27  1.829   0 | 0.0287 |  0.0246  0.8169  0.1126 |  0.0113  0.9695  0.3625 |  0.0154  
   8   10.03  4.835   0 | 0.0506 | -10.0000 -10.0000 -10.0000 | -10.0000 -10.0000 -10.0000 | -10.0000  
   UParT BvsAll by hand for the b jet: (b + bb + lepb) / (b + bb + lepb + c + u + d + s + g) = 0.4950 / 0.9998 = 0.4951 (stored 0.4951)
   UParT CvsB by hand: c / (c + b + bb + lepb) = 0.5043 (stored 0.5043); CvsL: c / (c + u + d + s + g) = 0.9976 (stored 0.9976)
   CHS jets (slimmedJets, 9): ParticleNet CHS BvsAll, DeepCSV b+bb, track counting
      0  121.94 -3.762 hadFl 5 | PNet CHS BvsAll -10.0000 | DeepCSV -2.0000 | TCHE -100.000
      1   79.03 -1.575 hadFl 5 | PNet CHS BvsAll  0.1187 | DeepCSV  0.4725 | TCHE    6.772
      2   28.51  0.417 hadFl 0 | PNet CHS BvsAll  0.8576 | DeepCSV -2.0000 | TCHE -100.000
      3   25.45 -2.633 hadFl 0 | PNet CHS BvsAll -10.0000 | DeepCSV -2.0000 | TCHE   21.085
      4   22.23 -3.569 hadFl 0 | PNet CHS BvsAll -10.0000 | DeepCSV -2.0000 | TCHE -100.000
      5   19.64 -2.620 hadFl 0 | PNet CHS BvsAll -10.0000 | DeepCSV  0.1905 | TCHE -100.000
      6   19.09  0.698 hadFl 0 | PNet CHS BvsAll  0.1116 | DeepCSV -2.0000 | TCHE -100.000
      7   16.07  1.200 hadFl 0 | PNet CHS BvsAll  0.0102 | DeepCSV  0.0258 | TCHE   -0.429
      8   15.05 -2.609 hadFl 0 | PNet CHS BvsAll -10.0000 | DeepCSV  0.1198 | TCHE -100.000
```

```
scores page: DeepJet b 0.622, c 0.367, g 0.007, light 0.004; PNet b 0.258, c 0.738, g 0.001, light 0.001; UParT b 0.495, c 0.504, g 0.000, light 0.001
  page btag_25_BTag_xy_run1_event1.png
  page btag_25_BTag_rz_run1_event1.png
  page btag_25_BTag_scores_run1_event1.png
  page btag_25_BTag_discr_run1_event1.png
  page btag_25_BTag_etaphi_run1_event1.png
```

Checks made for the text, outside the script (FWLite on `btagInfos_25_BTag.root` with `TrackOrigin`):
- the 3.64 GeV positron of the conversion (pdgId 211 in PF): 3 pixel hits, 19 hits, normalised chi2 9 in the packed
  pseudo-track: it fails `maximumChiSquared = 5`; dxy -0.0685 cm.
- the three slimmed secondary vertices with the origin of their tracks: (1) 36.76 GeV, 3 tracks: the pi- and the pi+
  of the D0 and the conversion electron; (2) 3.18 GeV, 0.501 GeV, 1.142 mm: two pions of the signal collision, not from
  the B (2.09 and 1.09 GeV); (3) 2.50 GeV, 0.661 GeV, 7.343 mm: a pion of pileup collision 57 and a pion of the signal.

### 4.3 The parameters (`params_25_BTag.txt`)

| module | parameter | value |
|---|---|---|
| `pfImpactParameterTagInfosSlimmedPuppiWithDeepTags` (`CandIPProducer`) | `candidates`, `primaryVertex`, `jets` | `packedPFCandidates`, `offlineSlimmedPrimaryVertices`, `updatedPatJetsSlimmedPuppiWithDeepTags` |
| | `maxDeltaR`, `minimumTransverseMomentum`, `minimumNumberOfPixelHits`, `minimumNumberOfHits`, `maximumChiSquared` | 0.4, 1.0, 1, 0, 5.0 |
| | `maximumTransverseImpactParameter`, `maximumLongitudinalImpactParameter`, `computeProbabilities`, `computeGhostTrack` | 0.2, 17.0 (cm), True, True |
| track counting (`candidateTrackCounting3D2ndComputer_cfi.py`) | `impactParameterType`, `maximumDistanceToJetAxis`, `maximumDecayLength`, `nthTrack` | 0 (3D), 0.07, 5.0 (cm), 2 |
| `inclusiveCandidateVertexFinder` | `tracks`, `minPt`, `maximumLongitudinalImpactParameter`, `maxNTracks` | `particleFlow`, 0.8, 0.3 cm, 30 |
| | `seedMin3DIPValue`, `seedMin3DIPSignificance`, `clusterMaxDistance`, `clusterMaxSignificance` | 0.005 cm, 1.2, 0.05 cm, 4.5 |
| | `vertexMinDLen2DSig`, `vertexMinAngleCosine`, `vertexReco` | 2.5, 0.95, `avr` (primcut 1, seccut 3) |
| `candidateVertexMerger`, `inclusiveCandidateSecondaryVertices` | `maxFraction`, `minSignificance` | 0.7, 2; 0.2, 10 (a vertex is removed if it shares more than the fraction of its tracks with another and lies within the significance of it, `VertexMerger.cc` line 67) |
| `candidateVertexArbitrator` | `dRCut`, `distCut`, `sigCut`, `trackMinPt`, `trackMinPixels`, `trackMinLayers` | 0.4, 0.04, 5, 0.4, 1, 4 |
| `pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags` (`CandSecondaryVertexProducer`) | `useExternalSV`, `extSVCollection`, `extSVDeltaRToJet` | True, `slimmedSecondaryVertices`, 0.3 |
| | `vertexCuts`: `distVal2dMin`, `distVal2dMax`, `distSig2dMin`, `massMax`, `fracPV`, `multiplicityMin`, `maxDeltaRToJetAxis`, `v0Filter.k0sMassWindow` | 0.01, 2.5 (cm), 2.0, 6.5, 0.79, 2, 0.4, 0.05 |
| `pfDeepFlavourTagInfosSlimmedPuppiWithDeepTags` | `min_candidate_pt`, `max_jet_eta`, `min_jet_pt`, `run_deepVertex` | 0.95, 2.5, 15 (the last two only for the deepVertex seeds, `DeepFlavourTagInfoProducer.cc` line 501), False |
| `pfDeepFlavourJetTagsSlimmedPuppiWithDeepTags` | `model_path`, `flav_names` | `DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx`; probb probbb problepb probc probuds probg |
| `pfParticleNetFromMiniAODAK4PuppiCentral*` | `max_jet_eta`, `min_jet_pt`, `model_path` | 2.5, 0, `ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx` (inputs: 50 candidates x 41, 5 SVs x 10, 5 lost tracks x 19; 20 outputs) |
| `pfParticleNetFromMiniAODAK4PuppiForward*` | `max_jet_eta`, `model_path` | 5.0, `.../PUPPI/Forward/...` (35 candidates x 40; outputs q, g and the regression) |
| `pfUnifiedParticleTransformerAK4*` | `max_jet_eta`, `min_jet_pt`, `min_candidate_pt`, `model_path` | 2.5, 0, 0.1, `UParTAK4/PUPPI/V01/modelfile/model.onnx` (29 charged x 25, 25 neutral x 8, 5 SVs x 14, 5 lost tracks x 18; 30 outputs) |
| `pfUnifiedParticleTransformerAK4DiscriminatorsJetTags...` (`BTagProbabilityToDiscriminator`) | BvsAll, CvsL, CvsB | (b+bb+lepb)/(b+bb+lepb+c+s+u+d+g), c/(c+s+u+d+g), c/(c+b+bb+lepb); -10 if the numerator is negative (line 157) |
| `patJetFlavourAssociationPuppi` (`JetFlavourClustering`) | `jets`, `jetAlgorithm`, `rParam`, `ghostRescaling`, `weights`, `hadronFlavourHasPriority` | `ak4PFJetsPuppi`, AntiKt, 0.4, 1e-18, `puppi`, False |

The weights are in the data package `RecoBTag-Combined V01-29-00`
(`$CMSSW_RELEASE_BASE/config/toolbox/el9_amd64_gcc12/tools/selected/cmsswdata.xml`, line 173 for the search path). The
DeepJet inputs: 25 charged x 16, 25 neutral x 6, 4 SVs x 12, 15 global (`DeepFlavourONNXJetTagsProducer.cc`, lines
44-51); every IP significance is bounded from below at -1 (`ChargedCandidateConverter.h`, lines 56 and 58); the
vertices are those of `slimmedSecondaryVertices` within dR 0.4 of the jet (`DeepFlavourTagInfoProducer.cc`, line 317).
The 2.5 sigma cut of the vertex finder is on its own fit (`InclusiveVertexFinder.h`, line 289).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 25.2 | `btag_25_BTag_xy_run1_event1.png` | step 1: the 9 tracks of the b jet in the transverse plane, with the vertices |
| 25.3 | `btag_25_BTag_rz_run1_event1.png` | step 2: the tracks and vertices in z against the transverse distance along the jet |
| 25.4 | `btag_25_BTag_scores_run1_event1.png` | step 3: the class probabilities of DeepJet, ParticleNet and UParT for the b jet |
| 25.5 | `btag_25_BTag_discr_run1_event1.png` | step 4: UParT BvsAll and DeepJet b+bb+lepb of every jet against pT |
| 25.6 | `btag_25_BTag_etaphi_run1_event1.png` | the ledger display: jets, tracks of the b jet, secondary vertices in eta-phi |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 25.5 come from the MiniAOD of chapter 24
(`test/24_JEC/out/step8_MINIAOD_24_JEC.root`: scores of our two jets, the IP track selection around the b jet, the
constituents of the bbar jet) and from the RECO file of chapter 15 (`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`:
the tracks entering the vertex finder, the times of the PF candidates and of the vertex, the packing of the track
covariances), read with FWLite by the helper scripts named below.

The configurations compared (no cmsRun job on the event; `process.dumpPython()` of every module of each, 3691 objects in
Phase-2, 3667 in 2025, compared label by label; the modules that run checked with the dependency closure of
`slimmedJets`, `slimmedJetsPuppi` and `slimmedSecondaryVertices`, the PAT modules being run unscheduled from `patTask`):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename p2_recopatnano_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename r3_recopatnano_cfg.py --no_exec
python3 dumpmods.py p2_recopatnano_cfg.py p2mods ; python3 dumpmods.py r3_recopatnano_cfg.py r3mods   # compare.txt
python3 closure.py p2_recopatnano_cfg.py slimmedJets,slimmedJetsPuppi,slimmedSecondaryVertices   # 602 modules
python3 closure.py r3_recopatnano_cfg.py slimmedJets,slimmedJetsPuppi,slimmedSecondaryVertices   # 683 modules
diff r3mods/<label>.py p2mods/<label>.py
python3 evtNumbers.py   # scores, IP selection around the b jet, SVs, vertices (MiniAOD of 24)
python3 axisDist.py     # straight-line distance of the 9 IP tracks to the b-jet axis
python3 bbarConst.py    # constituents of the bbar PUPPI jet
python3 ivfInput.py     # tracks entering inclusiveCandidateVertexFinder (RECO of 15)
python3 timeCheck.py    # PF candidates with a time, time covariance of PV0 (RECO of 15)
python3 covPack2.py ; python3 covPack3.py   # CovarianceParameterization version 0 / 1 on the generalTracks (RECO of 15)
python3 covCheckMini.py # the same tracks as stored in our MiniAOD (version 1): validates covPack
```

`closure.py` loads the configuration, starts from the given labels and follows every `InputTag` / `VInputTag` of
every module (and of the cases of a `SwitchProducer`) to the modules that produce them.

The result of the comparison (b tagging and truth flavour in the Phase-2 closure: labels matching
`TagInfos|JetTags|candidateVertex|inclusiveCandidate|SecondaryVertices|FlavourAssociation|patJetPartons|pixelClusterTagInfos`):

```
51 modules: 49 SAME, 2 DIFF
DIFF  pfDeepCSVJetTags, pfDeepCSVJetTagsPuppi:
        NNConfig 'RecoBTag/Combined/data/DeepCSV_PhaseI.json' (2025) -> 'RecoBTag/Combined/data/DeepCSV_PhaseII.json'
SAME  pfDeepFlavourTagInfosSlimmedPuppiWithDeepTags   (max_jet_eta 2.5, min_jet_pt 15, run_deepVertex False,
                                                       min_candidate_pt 0.95, vertices offlineSlimmedPrimaryVertices)
      pfDeepFlavourJetTagsSlimmedPuppiWithDeepTags    (DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx)
      pfParticleNetFromMiniAODAK4PuppiCentral{TagInfos,JetTags,DiscriminatorsJetTags}SlimmedPuppiWithDeepTags
                                                      (eta 0-2.5, ParticleNetFromMiniAODAK4/PUPPI/Central)
      pfParticleNetFromMiniAODAK4PuppiForward{...}    (eta 2.5-5.0, PUPPI/Forward, classes probq probg only)
      pfParticleNetFromMiniAODAK4CHSCentral{...}SlimmedDeepFlavour (eta 0-2.5, min_jet_pt 15, CHS/Central)
      pfUnifiedParticleTransformerAK4{TagInfos,JetTags,DiscriminatorsJetTags}SlimmedPuppiWithDeepTags (UParTAK4/PUPPI/V01)
      pfUnifiedParticleTransformerAK4V1{...}          (UParTAK4/PUPPI/V00/UParTAK4.onnx); both max_jet_eta 2.5
      pfImpactParameterTagInfos, ...Puppi, ...SlimmedPuppiWithDeepTags (pT > 1, pixel hits >= 1, hits >= 0, chi2 < 5,
                                                       |dxy| < 0.2, |dz| < 17, maxDeltaR 0.4, no explicitJTA)
      pfInclusiveSecondaryVertexFinderTagInfos(...)   (useExternalSV, extSVDeltaRToJet 0.3)
      pfDeepCSVTagInfos, ...Puppi, ...SlimmedPuppiWithDeepTags (trackSelection maxDistToAxis 0.07, maxDecayLen 5)
      inclusiveCandidateVertexFinder (maximumLongitudinalImpactParameter 0.3, maximumTimeSignificance 3, minPt 0.8,
                                      maxNTracks 30, clusterizer maxTimeSignificance 3.5, primaryVertices offlinePrimaryVertices,
                                      tracks particleFlow), candidateVertexMerger, candidateVertexArbitrator
                                      (maxTimeSignificance 3.5), inclusiveCandidateSecondaryVertices, slimmedSecondaryVertices
      patJetFlavourAssociation, patJetFlavourAssociationPuppi (JetFlavourClustering, ghostRescaling 1e-18), patJetPartons
      pfJetProbabilityBJetTags(Puppi), pfJetBProbabilityBJetTags(Puppi), pfTrackCountingHighEffBJetTags(Puppi)
      pixelClusterTagInfos (isPhase1 True, maxJetEtaCut 2.5, minJetPtCut 100)
also DIFF, in the closure, used here:
  packedPFCandidates: covarianceVersion 1 (2025) -> 0 (Phase-2); storeTiming False -> True
  puppi, packedpuppi: DeltaZCut 0.3 -> 0.1, EtaMinUseDeltaZ 2.4 -> 4.0 (chapter 22)
  unsortedOfflinePrimaryVertices: maxEta 2.4 -> 4.0, vertex time fromTracksPID (chapter 17)
only in the Phase-2 closure: offlineSlimmedPrimaryVertices4D, deepTau2026v2p5ForMini (vertices =
  offlineSlimmedPrimaryVertices4D), mergedSlimmedElectronsForTauId, MTD and HGCAL modules
readers of offlineSlimmedPrimaryVertices4D among all Phase-2 modules: deepTau2026v2p5ForMini only
MINIAODSIMEventContent: keep *_offlineSlimmedPrimaryVertices4D_*_* in Phase-2 only
```

The models (data package `RecoBTag/Combined` `V01-29-00`, `cmsswdata.xml` line 69; ONNX graphs read with `onnx`, the
DeepCSV JSON with `json`):

```
DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx   inputs [N,15] [N,25,16] [N,25,6] [N,4,12] [N,1]; outputs softmax [N,6], jet_pt
DeepFlavourV02_PhaseII/DeepJet_retraining_phase2_new_inputs.onnx  inputs [N,15] [N,25,16] [N,25,6] [N,4,12]; output [N,6]
DeepFlavourV01_PhaseII/model.onnx                     inputs as V02_PhaseII (keras2onnx); referenced by no config file
DeepCSV_PhaseI.json / DeepCSV_PhaseII.json            66 inputs each (jetAbsEta / jetEta), 6 dense layers,
                                                      outputs probb probbb probc probudsg
ParticleNetFromMiniAODAK4/README.md                   "about 80M jets ... from the Run2UL2018 samples" (lines 5-6)
```

The numbers of our event:

```
scores (MiniAOD of 24)              b jet (PUPPI 78.79 GeV, eta -1.575)        bbar jet (PUPPI 126.74 GeV, eta -3.753)
DeepJet b / bb / lepb / c / uds / g  0.5014 0.0023 0.1182 0.3671 0.0040 0.0070  0.0136 0.0001 0.0041 0.0550 0.6720 0.2552
UParT b / bb / lepb / c              0.3184 0.0023 0.1742 0.5036                -1 -1 -1 -1
ParticleNet central b / c / g        0.2580 0.7382 0.0012                       0 0 0
ParticleNet forward q / g            0 0                                        0.6754 0.3246
DeepCSV (PUPPI) b / bb / c / udsg    0.4289 0.0036 0.5286 0.0389                -1 -1 -1 -1
hadronFlavour                        5                                          5
bbar PUPPI jet constituents: 5, all neutral, pdgId 1 (HF hadrons)

IP selection around the b PUPPI jet (25 charged packed candidates within dR 0.4; cuts of pfImpactParameterTagInfos):
  9 pass; 5 jet constituents (fromPV 2,2,2,3,1); 4 not in the jet: fromPV 0 (vertices 3, 9, 11, 20), PUPPI weight 0,
  dz -5.008, -6.490, -0.378, -4.321 cm; distance to the jet axis 1.99, 2.35, 0.145, 1.52 cm (> 0.07; the values of the tag info, `btag_25_BTag.txt` section 1, agree with the straight-line estimate)
  0.07 cm from the axis = 0.07 cosh(1.575) = 0.176 cm in z for a track parallel to the jet
tracks entering inclusiveCandidateVertexFinder (RECO, pT >= 0.8, |dz(PV0)| <= 0.3 cm): 63 of 1635 PF candidates with a
  track; weight > 0.5 in PV0 22, in another vertex 20, in none 21; vertices within 0.3 cm of PV0: 5 (PV0 included)
collisions in a z window at the centre (densities of chapter 17: 19/cm at 200, 7/cm in our crossing):
  +-0.3 cm: 11.4 vs 4.2; +-0.176 cm: 6.7 vs 2.5
times (RECO): PF candidates with a track and isTimeValid(): 0 of 1635; PV0 t = 0, cov(3,3) = 0
covariance packing (generalTracks, pT > 0.95, >= 1 pixel hit: 357, of which |eta| > 2.5: 36; schema 8):
  table |eta| axis: 20 bins 0-2.5 in both versions; pT 40 bins 0.1-500; hits 3-25; logPack range [-4, 4]
  version 0: sigma(dxy) packed/original - 1: median 5.6e-5, 99 % 1.2e-4; tracks off by > 1 % (dxy or dsz): 2
             (pt 1.49 eta -2.836: 0.774 / 0.690; pt 8.40 eta -2.781: dxy 0.447)
  version 1: median 6.1e-5; off by > 1 %: 8 (5 beyond |eta| 2.5; e.g. pt 8.40 eta -2.781 dxy 0.137; pt 1.02 eta
             -1.588 dxy 4.897), the values stored in our MiniAOD (covCheckMini.py: dxyError 0.0761, 0.0517, 0.1629)
```

The claims of section 25.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its global tag: as in chapter 24 (`doc/chapter/chapter_24_JEC.md`, section 4.5).
  The data package version: `$CMSSW_RELEASE_BASE/config/toolbox/el9_amd64_gcc12/tools/selected/cmsswdata.xml` line 69
  (`RecoBTag/Combined=V01-29-00`), line 173 (search path).
- 602 modules, 51 of b tagging and truth flavour, 49 SAME, 2 DIFF: the closure and comparison above.
- The taggers of the jets: `R/PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py` lines 21-38 (CHS:
  `pfParticleNetFromMiniAODAK4CHSCentralJetTagsAll`), 49-75 (PUPPI: DeepJet, ParticleNet central and forward, UParT,
  UParT V1). The model files: `R/RecoBTag/ONNXRuntime/plugins/DeepFlavourONNXJetTagsProducer.cc` lines 83-84;
  `R/RecoBTag/ONNXRuntime/plugins/UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` lines 95-96;
  `R/RecoBTag/ONNXRuntime/python/pfUnifiedParticleTransformerAK4V1_cff.py` line 12;
  `R/RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py` lines 91-96; effective: the dumps.
  "The name says Run 3 and release 12_2": the file name `DeepJet_Run3_122X.onnx` in `DeepFlavourV04_12X_training`.
  ParticleNet trained on Run2UL2018: `ParticleNetFromMiniAODAK4/README.md` lines 5-6 of the data package.
- DeepCSV: `R/RecoBTag/Combined/python/pfDeepCSVJetTags_cfi.py` lines 13-19 (`phase1Pixel` -> PhaseI.json), 21-27
  (`phase2_common` -> PhaseII.json); six dense layers and 66 inputs: the JSON files. "The only Phase-2 modifier in the
  Python files of RecoBTag": `grep -rli "phase2\|PhaseII" R/RecoBTag --include=*.py` returns only that file.
- The Phase-2 DeepJet read only by the HLT: `grep -rl "DeepFlavourV0[12]_PhaseII\|DeepJet_retraining_phase2"` over
  `R/RecoBTag`, `R/PhysicsTools/PatAlgos/python`, `R/PhysicsTools/NanoAOD/python`, `R/HLTrigger/Configuration/python`
  returns `HLT_75e33/modules/hltPfDeepFlavourJetTags_cfi.py` (line 20) and `hltPfDeepFlavourJetTagsModEta2p4_cfi.py`
  (line 20); no module of either dump reads it.
- deepTau2026v2p5: `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` lines 353-355 (`phase2_common`,
  `_tauIds_phase2 = ['deepTau2026v2p5']`); `deepTau2026v2p5ForMini` ONLY-P2 in the dumps.
- Our scores: `evtNumbers.txt` (table above); b+bb+lepb = 0.6219 (DeepJet), 0.4949 (UParT); DeepCSV b+bb = 0.4325.
- Acceptance: `R/RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc` lines 175
  (`max_jet_eta` 2.5), 231-233 (`is_filled = false`); `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` lines
  137-138 (outputs -1 unless filled); `pfParticleNetFromMiniAODAK4_cff.py` lines 26-32 (PUPPI central 0-2.5), 34-40
  (PUPPI forward 2.5-5.0), 115-120 (forward classes); `R/RecoBTag/FeatureTools/plugins/ParticleNetFeatureEvaluator.cc`
  lines 388-392 (`fill_vars = false` if `|eta| >= max_jet_eta` or `< min_jet_eta`);
  `R/RecoBTag/ONNXRuntime/plugins/BoostedJetONNXJetTagsProducer.cc` lines 177-184 (zeros unless features filled);
  README lines 8-9 (forward scope, quoted). DeepJet: `R/RecoBTag/FeatureTools/plugins/DeepFlavourTagInfoProducer.cc`
  lines 192 (`max_jet_eta` 2.5), 500-501 (its only use, inside `if (run_deepVertex_)`), 265 and 298 (every jet,
  `jetToFeatures`); `DeepFlavourONNXJetTagsProducer.cc` lines 118-135 (every TagInfo evaluated); `run_deepVertex =
  False` in the dump. The bbar jet: `evtNumbers.txt`, `bbarConst.txt`; truth flavour: `patJetFlavourAssociation(Puppi)`
  SAME; the B+ flight: chapter 6. Tracks to |eta| 4 and the HF links: chapter 17 section 17.5 and chapter 24 section
  24.5 (`OfflinePrimaryVertices_cfi.py` lines 19 and 137-140; `particleFlowBlock_cfi.py` lines 41-64).
- Covariance packing: `R/RecoBTag/FeatureTools/src/TrackInfoBuilder.cc` lines 44 (`bestTrack()` of the candidate),
  85-93 (transient track, IP and significances); `R/DataFormats/PatCandidates/src/CovarianceParameterization.cc`
  lines 81-83 (one file per version), 151-178 (`meanValue`: the table, bins in pT, |eta|, hits), 180-194 (`pack`
  relative to the table); `R/DataFormats/PatCandidates/interface/CovarianceParameterization.h` line 11 (methods,
  `logPack` = 2), 12 (targets, `ratioToRef` = 1); `R/DataFormats/PatCandidates/interface/PackedCandidate.h` lines
  1020-1023 (packing per element), `uint16_t` words; the files
  `$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/DataFormats/PatCandidates/data/CovarianceParameterization_version{0,1}.root`
  (axes, schema 8 elements 33/44: method 2, target 1, param [-4, 4]); `R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py`
  lines 21 (`covarianceVersion = cms.int32(0), #so far: 0 is Phase0, 1 is Phase1`, quoted), 31-32 (`phase1Pixel` -> 1);
  effective: `packedPFCandidates` DIFF (1 vs 0). "Made for the pixel detector that came before the Phase-1 pixels":
  the comment of line 21. The 357 tracks, 2 and 8: `covPack2.txt`, `covPack3.txt`; validated against the MiniAOD:
  `covCheckMini.py`.
- IP selection: `R/RecoBTag/ImpactParameter/plugins/IPProducer.h` lines 86-88 (`maxDeltaR`, `explicitJTA` false unless
  set), 104-117 (all charged candidates with a track within dR), 290-294 (the cuts); `R/RecoBTag/ImpactParameter/python/pfImpactParameterTagInfos_cfi.py`
  lines 8-13 (values), 18-20; no `explicitJTA` in any dump. Our 9 tracks and the 4 of other vertices: `evtNumbers.txt`;
  `fromPV(0) == 0` means attached with at least `UsedInFitLoose` to another vertex with ndof >= 4
  (`R/DataFormats/PatCandidates/interface/PackedCandidate.h` lines 716-731). DeepJet's summary variables from DeepCSV:
  `DeepFlavourTagInfoProducer.cc` lines 175 (`shallow_tag_infos`), 306-307 (`bTagToFeatures`);
  `R/RecoBTag/FeatureTools/src/ShallowTagInfoConverter.cc` lines 14-23. The second selection:
  `R/RecoBTag/SecondaryVertex/python/trackSelection_cff.py` lines 12-13; `R/RecoBTag/SecondaryVertex/src/TrackSelector.cc`
  lines 86-87; `R/RecoBTag/SecondaryVertex/src/CombinedSVComputer.cc` lines 16-17, 61, 104; effective: `trackSelection`
  of `pfDeepCSVTagInfosSlimmedPuppiWithDeepTags`. The distances: those of `pfImpactParameterTagInfos` (`btag_25_BTag.txt`, section 1), quoted in the text; `axisDist.txt` (straight lines) agrees.
- Vertex finder: `R/RecoVertex/AdaptiveVertexFinder/plugins/InclusiveVertexFinder.h` lines 57 (`minHits` 0 for
  candidates), 62-65 (`maximumLongitudinalImpactParameter` 0.3, `maximumTimeSignificance` 3.0, `minPt` 0.8,
  `maxNTracks` 30), 76 (clusterizer `maxTimeSignificance` 3.5), 159-163 (track filter), 207 (|dz| cut), 209-214 (time
  cut, comment `// only apply if time available`, quoted), 241 (clusters with more than `maxNTracks` skipped);
  `R/RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py` lines 62-68 (only `pp_on_XeXe_2017` and `pp_on_AA`
  modify it); no phase2 in `R/RecoVertex/AdaptiveVertexFinder/python` (grep). Our 63 tracks: `ivfInput.txt`. The
  densities 19 and 7 per cm: chapter 17, section 17.5. "About 11 instead of 4, about 7 instead of 2.5": 0.6 x 19,
  0.6 x 7, 0.353 x 19, 0.353 x 7.
- PUPPI window: `R/CommonTools/PileupAlgos/python/Puppi_cff.py` lines 74-78 (`DeltaZCut = 0.1` under `phase2_common`);
  chapter 22, section 22.5.
- Time: `InclusiveVertexFinder.h` lines 63, 209-214; `R/RecoVertex/AdaptiveVertexFinder/src/TracksClusteringFromDisplacedSeed.cc`
  lines 15, 44-49, 75; `R/RecoVertex/AdaptiveVertexFinder/interface/TrackVertexArbitration.h` lines 100, 160-161,
  198-207; `R/RecoVertex/AdaptiveVertexFinder/plugins/VertexArbitrators.cc` line 78 (3.5);
  `R/TrackingTools/TransientTrack/src/TransientTrackBuilder.cc` lines 32-41 (time of a PF / packed candidate);
  `R/TrackingTools/TransientTrack/interface/CandidatePtrTransientTrack.h` lines 85-86 (NaN without time);
  `R/RecoVertex/PrimaryVertexProducer/interface/VertexTimeAlgorithmBase.h` lines 37-49 (`err(3, 3) = vtxTimeError *
  vtxTimeError`); `R/RecoVertex/AdaptiveVertexFinder/interface/SVTimeHelpers.h` lines 11-30 (weighted mean of the
  track times); the 2025 event: `timeCheck.txt`. The PF candidate times and the vertex time in Phase-2: chapter 22,
  section 22.5 (`particleFlowBlock_cfi.py` lines 80-105, `PFAlgo.cc` lines 3189-3191) and chapter 17, section 17.5
  (`vertexTimeParameters = fromTracksPID` in the dump of `unsortedOfflinePrimaryVertices`). "No file of
  RecoBTag/FeatureTools reads a time": `grep -rni time R/RecoBTag/FeatureTools/{src,plugins,interface}` finds only the
  word "sometimes" (`TrackInfoBuilder.cc` line 44); likewise nothing in `R/RecoBTag/ONNXRuntime/plugins`,
  `R/RecoBTag/SecondaryVertex/{src,plugins,interface}`, `R/RecoBTag/ImpactParameter/plugins`. The vertices of the taggers:
  the dumps (`vertices`, `primaryVertex`, `primaryVertices` = `offlineSlimmedPrimaryVertices` or
  `offlinePrimaryVertices`; `offlineSlimmedPrimaryVertices` has `src = offlinePrimaryVertices`). The 4D vertices:
  `R/PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py` lines 224-226; `R/RecoTauTag/RecoTau/python/tools/runTauIdMVA.py`
  line 991; readers in the dumps as above. `storeTiming`: `packedPFCandidates_cfi.py` lines 47-48 (chapter 22).

Found, not in the text (length): `pixelClusterTagInfos`, whose cluster counts PAT attaches to `slimmedJets`, is the same
in Phase-2 with `isPhase1 = True`: it counts clusters in layers and disks 1 to 4 only (`m_nLayers(m_isPhase1 ? 4 : 3)`,
`R/RecoBTag/PixelCluster/plugins/PixelClusterTagInfoProducer.cc` lines 100-106 and 165-166), for CHS jets above 100 GeV
and below |eta| 2.5; how many disks the Phase-2 inner tracker has was not looked up. DeepCSV gives -1 for a jet with
neither selected tracks nor a secondary vertex (`R/RecoBTag/Combined/plugins/DeepFlavourJetTagsProducer.cc` lines
229-231 and 272), hence -1 for our bbar jet in 2025.

Not verified, and not claimed: the training samples and eta range of DeepJet and UParT (only the file names are read;
the text says "the name says"); how the networks or DeepCSV_PhaseII would score a jet at eta -3.75 with Phase-2 tracks;
whether the Phase-2 track uncertainties lie within the factor 55 of the Phase-0 table, in particular between |eta| 2.5
and 4 (the text says it was not checked); the time resolution of the MTD and whether the time cuts of the vertex finder
would keep the tracks of a b decay; how often a cluster of the vertex finder would exceed 30 tracks at 200 collisions;
the densities of collisions in z (taken from chapter 17, at the centre of the luminous region; our vertex is at
z = 3.1 cm); the working points of the taggers (not in the release); the Phase-2 HLT b tagging (chapter 14).

The per-module dumps (`p2mods/`, `r3mods/`) and the helper scripts and outputs named above (`closure.py`,
`p2_closure.txt`, `r3_closure.txt`, `evtNumbers.py`, `axisDist.py`, `bbarConst.py`, `ivfInput.py`, `timeCheck.py`,
`covPack2.py`, `covPack3.py`, `covCheckMini.py` and their `.txt`) were made in a scratch directory and are not kept.
