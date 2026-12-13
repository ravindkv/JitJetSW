# [E0] Chapter 23, RecoJet: technical companion

The particles clustered into jets: anti-kT jets of the PF candidates (PF, CHS, PUPPI), the jet areas and the energy
density rho, the other jets of the RECO job (calorimeter, track, AK8), and our two jets against their generator jets.
ONE sample, the mixed event (Rule H of the Constitution). A reconstruction step that keeps the energy (Rule L1): B1, B2,
one section per step, B4, B5. Script: `test/23_RecoJet/run_23_RecoJet.sh`; everything it produces goes to
`test/23_RecoJet/out/`. Every number of `doc/chapter/chapter_23_RecoJet.tex` is listed in section 4. All commands are
run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The products of this chapter, all in the RECO file:

| product | type, made by | step |
|---|---|---|
| `ak4PFJets`, `ak4PFJetsCHS`, `ak4PFJetsPuppi` | `vector<reco::PFJet>`, `FastjetJetProducer` (`RecoJets/JetProducers/python/ak4PFJets_cfi.py`) | 1, 2, 4 |
| `fixedGridRhoFastjetAll`, `...Central`, `...CentralChargedPileUp`, `...CentralNeutral`, `...AllCalo`, `...CentralCalo`, `...AllTmp`; `fixedGridRhoAll` | `double`, `FixedGridRhoProducerFastjet`; `FixedGridRhoProducer` | 2 |
| `towerMaker` | `CaloTowerCollection`, `CaloTowersCreator` | 3 |
| `ak4CaloJets`, `ak4TrackJets` | `vector<reco::CaloJet>`, `vector<reco::TrackJet>`, `FastjetJetProducer` | 3, 4 |
| `ak8PFJetsPuppi`, `ak8PFJetsPuppiSoftDrop`, `ak8PFJetsPuppiSoftDropMass` | `vector<reco::PFJet>`, `vector<reco::BasicJet>`, `ValueMap<float>` | 3 |
| `hltAK4PFJets` (process HLT, chapter 14) | `vector<reco::PFJet>` | 3, 4 |
| `ak4GenJets`, `ak4GenJetsNoNu` (chapter 07) | `vector<reco::GenJet>` | 4 |

## 2. The cmsRun on the python config

`test/23_RecoJet/jets_23_RecoJet_cfg.py` (process `JET23`) clusters the AK4 jets again on the RECO file with
`jetPtMin = 0` (inputs read by process name; CHS made again as in chapter 22):

```
cd $J/test/23_RecoJet/out
cmsRun ../jets_23_RecoJet_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=jets_23_RecoJet.root eventsToProcess=1:1:1 > jets_23_RecoJet.log 2>&1
```

Products: `ak4PFJets23` (217 jets), `ak4PFJetsCHS23` (205), `ak4PFJetsPuppi23` (51), `ak4CaloJets23` (210),
`pfNoPileUpJME23` (1720). Above the thresholds of the RECO job (5 GeV for the PF jets) they equal the jets of the RECO
file (checked in section 1 of the numbers).

## 3. The analyzer configs

```
cd $J/test/23_RecoJet/out
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py ak4PFJets ak4PFJetsCHS ak4PFJetsPuppi \
  ak4CaloJets ak4TrackJets ak8PFJetsPuppi ak8PFJetsPuppiSoftDrop fixedGridRhoFastjetAll fixedGridRhoFastjetCentral \
  fixedGridRhoFastjetCentralChargedPileUp fixedGridRhoFastjetCentralNeutral fixedGridRhoFastjetAllCalo fixedGridRhoAll \
  towerMaker > params_23_RecoJet.txt
python3 ../recoJets_23_RecoJet.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root jets_23_RecoJet.root \
  ledger_23_RecoJet.txt > recojets_23_RecoJet.txt
python3 ../jetPages_23_RecoJet.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root jets_23_RecoJet.txt \
  jet_23_RecoJet.pdf "<label>" > jet_23_RecoJet.log
```

- `recoJets_23_RecoJet.py` (FWLite):
  - section 1 (step 1): the inputs; the jets of process JET23: the number of constituents and of distinct constituents
    (`daughterPtr(k).key()`), the sum of the jet energies against the inputs; the comparison with the RECO jets; the
    leading PF jets and their nearest generator jet; the b PF jet: its constituents beyond Delta R 0.4, the candidates
    of its cone in other jets, the sum of its constituents (`ROOT.Math.PxPyPzEVector`) against the jet.
  - section 2 (step 2): the areas (`jetArea()`); rho of the file; rho redone as `fastjet::GridMedianBackgroundEstimator`
    does it (`grid_rho`: ny = int(2 ymax / 0.55 + 0.5) rows in rapidity, nphi = int(2 pi / 0.55 + 0.5) columns in phi,
    the scalar pT of the candidates per cell over the cell area, the median over all cells with the interpolation of
    `BackgroundEstimatorBase::_percentile`: position N / 2 - 0.5 between two sorted values), on the PF candidates
    (rapidity of each candidate) and on the towers; rho x area.
  - section 3 (step 3): the towers; the calo jets and the towers of the b and bbar calo jets (`getCaloConstituents()`)
    by |eta| (1.479, 3.0); the track jets near our jets with their vertex (`primaryVertex()`) and tracks; the AK8 PUPPI
    jets, the soft-drop jets and mass; the HLT PF jets of chapter 14.
  - section 4 (step 4): the jets matched within Delta R 0.4 to the generator jets of the b and bbar (`signal_jets` of
    `test/common/recoCommon.py`), the ratio to `ak4GenJetsNoNu`; the energy fractions and multiplicities of the PF jets;
    the jets above 20 and 30 GeV with no generator jet within 0.4.
  - writes `ledger_23_RecoJet.txt` and `jets_23_RecoJet.txt` (jets of each collection, the jets of process JET23, every
    candidate with its weight and its jet, the cells of rho, the towers with their calo jet, the generator jets, the
    fractions).
- `jetPages_23_RecoJet.py` (`test/common/recoDisplay.py`) draws `jet_23_RecoJet.pdf` and the PNGs
  `jet_23_RecoJet_<page>_run1_event1.png`, pages `bjet`, `ptmin`, `rho`, `calo`, `response`, `etaphi`.

## 4. The tables

### 4.1 The ledger (`ledger_23_RecoJet.txt`, in full)

```
== ledger_23_RecoJet: the particle-flow candidates -> AK4 jets, event 1:1:1

-- 1. Energy: the clustering keeps every particle (jetPtMin = 0, process JET23)
                   inputs    E [GeV] |   jets    E [GeV]   jets > 5
   ak4PFJets         2667    45764.4 |    217    45764.4        152
   ak4PFJetsCHS      1720    44092.9 |    205    44092.9        127
   ak4PFJetsPuppi     124     3655.0 |     51     3655.0         11

-- 2. Found: the two jets of the signal (raw pT [GeV]; ratio to ak4GenJetsNoNu)
   b    ak4GenJetsNoNu 79.82 | ak4PFJets 85.63 (1.073) | ak4PFJetsCHS 73.62 (0.922) | ak4PFJetsPuppi 69.65 (0.873) | ak4CaloJets 64.19 (0.804)
   bbar ak4GenJetsNoNu 115.94 | ak4PFJets 146.56 (1.264) | ak4PFJetsCHS 146.56 (1.264) | ak4PFJetsPuppi 124.47 (1.074) | ak4CaloJets 152.03 (1.311)
   jets above 30 GeV without a generator jet: ak4PFJets 5 of 10, ak4PFJetsCHS 2 of 6, ak4PFJetsPuppi 0 of 2, ak4CaloJets 4 of 7
## ledger rho=39.565 njets_pf=152 njets_chs=127 njets_puppi=11 b_pf=85.63 bbar_pf=146.56
```

### 4.2 The numbers of the steps (`recojets_23_RecoJet.txt`, in full, and `jet_23_RecoJet.log`)

```
== recoJets_23_RecoJet: the jets of the event 1:1:1, the mixed event
b    generator jet (ak4GenJets): pT 117.79 eta -1.589 phi -2.084, visible pT 80.34, 24 constituents
bbar generator jet (ak4GenJets): pT 115.94 eta -3.746 phi 1.008, visible pT 115.94, 18 constituents

-- 1. Step 1: anti-kT, R = 0.4 (FastjetJetProducer; jetPtMin = 0 in the job of the chapter)
   inputs: particleFlow 2667 candidates, E 45764.4 GeV, scalar sum pT 2893.4 GeV; with PUPPI weights > 0: 124, sum w E 3655.0 GeV
   ak4PFJets       jetPtMin 0:  217 jets, 2667 constituents (2667 distinct), sum of jet energies 45764.4 GeV; above 5 GeV 152, above 30 GeV 10
   ak4PFJetsCHS    jetPtMin 0:  205 jets, 1720 constituents (1720 distinct), sum of jet energies 44092.9 GeV; above 5 GeV 127, above 30 GeV  6
   ak4PFJetsPuppi  jetPtMin 0:   51 jets,  124 constituents (124 distinct), sum of jet energies 3655.0 GeV; above 5 GeV  11, above 30 GeV  2
   ak4PFJets23: the jets below 5 GeV: 65, sum pT 151.7 GeV; below 1 GeV: 13; jets of one constituent: 22
   the jets of the job above 5 GeV equal those of the RECO file: ak4PFJets True, ak4PFJetsCHS True, ak4PFJetsPuppi True
   ak4PFJets       152 jets above 5 GeV, 47 above 20 GeV, 10 above 30 GeV, 2 above 50 GeV
   ak4PFJetsCHS    127 jets above 5 GeV, 29 above 20 GeV,  6 above 30 GeV, 2 above 50 GeV
   ak4PFJetsPuppi   11 jets above 5 GeV,  3 above 20 GeV,  2 above 30 GeV, 2 above 50 GeV
   the ten leading ak4PFJets (pT, eta, phi, constituents, area; the nearest generator jet within Delta R 0.4):
     pT  146.56 eta -3.762 phi  1.000 n  17 area 0.499 | generator jet pT 115.94 (Delta R 0.018)
     pT   85.63 eta -1.586 phi -2.074 n  38 area 0.499 | generator jet pT 117.79 (Delta R 0.011)
     pT   48.80 eta  0.433 phi -2.822 n  42 area 0.509 | no generator jet
     pT   44.06 eta  1.260 phi  2.464 n  35 area 0.519 | generator jet pT 13.76 (Delta R 0.126)
     pT   40.95 eta -2.164 phi  1.095 n  39 area 0.568 | no generator jet
     pT   38.26 eta -3.569 phi -0.078 n  16 area 0.479 | generator jet pT 4.59 (Delta R 0.268)
     pT   37.46 eta  0.684 phi -0.364 n  34 area 0.559 | no generator jet
     pT   35.93 eta -2.307 phi -3.115 n  35 area 0.608 | generator jet pT 3.70 (Delta R 0.327)
     pT   32.21 eta -4.011 phi  2.452 n  15 area 0.499 | no generator jet
     pT   31.02 eta  1.106 phi -3.060 n  28 area 0.479 | no generator jet
   the b PF jet: 38 constituents, 1 of them beyond Delta R 0.4 from the axis (h pT 0.13 at 0.705); candidates within 0.4 of the axis 38, of them not in the jet 1 (h pT 1.48 at 0.397)
   the b PF jet as the sum of its constituents: pT 85.6254, E 218.3446, mass 14.9567; the jet: pT 85.6254, E 218.3446, mass 14.9567

-- 2. Step 2: jet areas and rho
   ak4PFJets       b    jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJets       bbar jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJetsCHS    b    jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJetsCHS    bbar jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJetsPuppi  b    jet: area 0.509 (pi R^2 = 0.503)
   ak4PFJetsPuppi  bbar jet: area 0.509 (pi R^2 = 0.503)
   ak4PFJets23: mean area 0.288 over 217 jets; jets above 20 GeV: mean 0.484, min 0.319, max 0.608; total area of all jets 62.5 (the ghosts cover 2 x 5 x 2 pi = 62.8)
   fixedGridRhoFastjetAll                      39.565 GeV per unit area
   fixedGridRhoFastjetCentral                  39.886 GeV per unit area
   fixedGridRhoFastjetCentralChargedPileUp     30.436 GeV per unit area
   fixedGridRhoFastjetCentralNeutral            6.404 GeV per unit area
   fixedGridRhoFastjetAllCalo                  26.545 GeV per unit area
   fixedGridRhoFastjetCentralCalo              17.101 GeV per unit area
   fixedGridRhoFastjetAllTmp                   39.565 GeV per unit area
   fixedGridRhoAll                             37.673 GeV per unit area
   fixedGridRhoFastjetAll redone: 18 x 11 cells of 0.5556 x 0.5712 (area 0.3173), 0 empty: median 39.565 (the file 39.565)
   fixedGridRhoFastjetCentral redone: 9 x 11 cells of 0.5556 x 0.5712 (area 0.3173), 0 empty: median 39.886 (the file 39.886)
   fixedGridRhoFastjetAllCalo redone on the 1958 towers: 1 empty cells, median 26.545 (the file 26.545)
   ak4PFJets       b    jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 85.63)
   ak4PFJets       bbar jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 146.56)
   ak4PFJetsCHS    b    jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 73.62)
   ak4PFJetsCHS    bbar jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 146.56)
   ak4PFJetsPuppi  b    jet: rho x area = 39.565 x 0.509 = 20.12 GeV (the pT 69.65)
   ak4PFJetsPuppi  bbar jet: rho x area = 39.565 x 0.509 = 20.12 GeV (the pT 124.47)

-- 3. Step 3: the other jets of the RECO job
   towerMaker: 1958 towers, sum ET 2194.9 GeV (EM 691.2, hadronic 1503.7, HO 0.0 in their ET); towers above 0.3 GeV (inputEtMin) 1665
   ak4CaloJets: 81 jets above 10 GeV (jetPtMin), 7 above 30 GeV; with jetPtMin 0: 210 jets of 1665 towers
   b    calo jet: pT 64.19 eta -1.581, 30 towers (sum ET 65.18), EM fraction 0.537, area 0.499; towers at |eta| < 1.479: 9, ET 7.75 GeV; at 1.479-3.0: 21, ET 57.42; beyond 3.0: 0, ET 0.00
   bbar calo jet: pT 152.03 eta -3.721, 16 towers (sum ET 153.56), EM fraction 0.293, area 0.519; towers at |eta| < 1.479: 0, ET 0.00 GeV; at 1.479-3.0: 0, ET 0.00; beyond 3.0: 16, ET 153.56
   ak4TrackJets: 50 jets above 3 GeV (jetPtMin; high-purity tracks of trackRefsForJets, clustered vertex by vertex, each track with the vertex nearest in dz within 1 cm in z and 0.2 cm transverse)
   b    jet: track jet of vertex 0, pT 37.62 eta -1.572, 6 tracks of pT 13.21, 11.34, 6.96, 3.64, 2.09, 0.47
   b    jet: track jet of vertex 4, pT 11.05 eta -1.532, 1 tracks of pT 11.05
   bbar jet: no track jet within 0.4 (beyond the tracker)
   ak8PFJetsPuppi: 2 jets above 50 GeV; ak8PFJetsPuppiSoftDrop: 0 jets (soft drop only above 100 GeV and |y| < 2.4)
     pT 124.47 eta -3.753 mass 15.10, 5 constituents, area 2.005; soft-drop mass -99999
     pT 87.81 eta -1.642 mass 22.87, 28 constituents, area 2.035; soft-drop mass -99999
   hltAK4PFJets (chapter 14) b    jet: pT 79.52 eta -1.569, 22 constituents
   hltAK4PFJets (chapter 14) bbar jet: pT 146.52 eta -3.762, 17 constituents

-- 4. Step 4: our two jets and their generator jets (raw jets: no correction yet)
   b    jet: ak4GenJets pT 117.79 (visible 80.34), ak4GenJetsNoNu pT 79.82
     ak4PFJets       pT   85.63 eta  -1.586, Delta R to the generator jet 0.011; pT / ak4GenJetsNoNu 1.073
     ak4PFJetsCHS    pT   73.62 eta  -1.575, Delta R to the generator jet 0.016; pT / ak4GenJetsNoNu 0.922
     ak4PFJetsPuppi  pT   69.65 eta  -1.575, Delta R to the generator jet 0.014; pT / ak4GenJetsNoNu 0.873
     ak4CaloJets     pT   64.19 eta  -1.581, Delta R to the generator jet 0.019; pT / ak4GenJetsNoNu 0.804
   bbar jet: ak4GenJets pT 115.94 (visible 115.94), ak4GenJetsNoNu pT 115.94
     ak4PFJets       pT  146.56 eta  -3.762, Delta R to the generator jet 0.018; pT / ak4GenJetsNoNu 1.264
     ak4PFJetsCHS    pT  146.56 eta  -3.762, Delta R to the generator jet 0.018; pT / ak4GenJetsNoNu 1.264
     ak4PFJetsPuppi  pT  124.47 eta  -3.753, Delta R to the generator jet 0.007; pT / ak4GenJetsNoNu 1.074
     ak4CaloJets     pT  152.03 eta  -3.721, Delta R to the generator jet 0.026; pT / ak4GenJetsNoNu 1.311
   the composition of the PF jets (energy fractions; PFJet::*EnergyFraction; multiplicities):
     ak4PFJets       b    charged had. 0.591, neutral had. 0.000 (HF had. 0.000), photons 0.266, electrons 0.143, muons 0.000, HF EM 0.000 | charged EM 0.143, neutral EM 0.266 | charged multiplicity 26, neutral 12
     ak4PFJets       bbar charged had. 0.000, neutral had. 0.994 (HF had. 0.994), photons 0.000, electrons 0.000, muons 0.000, HF EM 0.006 | charged EM 0.000, neutral EM 0.006 | charged multiplicity 0, neutral 17
     ak4PFJetsCHS    b    charged had. 0.519, neutral had. 0.000 (HF had. 0.000), photons 0.313, electrons 0.168, muons 0.000, HF EM 0.000 | charged EM 0.168, neutral EM 0.313 | charged multiplicity 10, neutral 12
     ak4PFJetsCHS    bbar charged had. 0.000, neutral had. 0.994 (HF had. 0.994), photons 0.000, electrons 0.000, muons 0.000, HF EM 0.006 | charged EM 0.000, neutral EM 0.006 | charged multiplicity 0, neutral 17
     ak4PFJetsPuppi  b    charged had. 0.530, neutral had. 0.000 (HF had. 0.000), photons 0.292, electrons 0.178, muons 0.000, HF EM 0.000 | charged EM 0.178, neutral EM 0.292 | charged multiplicity 7, neutral 7
     ak4PFJetsPuppi  bbar charged had. 0.000, neutral had. 1.000 (HF had. 1.000), photons 0.000, electrons 0.000, muons 0.000, HF EM 0.000 | charged EM 0.000, neutral EM 0.000 | charged multiplicity 0, neutral 5
   the jets with no generator jet within Delta R 0.4 (ak4GenJets, all of the signal):
     ak4PFJets       above 20 GeV:  47 jets,  36 without a generator jet
     ak4PFJets       above 30 GeV:  10 jets,   5 without a generator jet
     ak4PFJetsCHS    above 20 GeV:  29 jets,  21 without a generator jet
     ak4PFJetsCHS    above 30 GeV:   6 jets,   2 without a generator jet
     ak4PFJetsPuppi  above 20 GeV:   3 jets,   0 without a generator jet
     ak4PFJetsPuppi  above 30 GeV:   2 jets,   0 without a generator jet
     ak4CaloJets     above 20 GeV:  28 jets,  21 without a generator jet
     ak4CaloJets     above 30 GeV:   7 jets,   4 without a generator jet
   ak4GenJets: 27 jets, above 20 GeV 2, above 30 GeV 2
```

```
ptmin page: PF 217/152/115/10, CHS 205/127/78/6, PUPPI 51/11/4/2, calorimeter 210/117/81/7
response page: b ak4CaloJets 0.804, b ak4PFJets 1.073, b ak4PFJetsCHS 0.922, b ak4PFJetsPuppi 0.873, b hltAK4PFJets 0.996, bbar ak4CaloJets 1.311, bbar ak4PFJets 1.264, bbar ak4PFJetsCHS 1.264, bbar ak4PFJetsPuppi 1.074, bbar hltAK4PFJets 1.264
  page jet_23_RecoJet_bjet_run1_event1.png
  page jet_23_RecoJet_ptmin_run1_event1.png
  page jet_23_RecoJet_rho_run1_event1.png
  page jet_23_RecoJet_calo_run1_event1.png
  page jet_23_RecoJet_response_run1_event1.png
  page jet_23_RecoJet_etaphi_run1_event1.png
```

### 4.3 The parameters (`params_23_RecoJet.txt`)

| module | parameter | value |
|---|---|---|
| `ak4PFJets`, `ak4PFJetsCHS`, `ak4PFJetsPuppi` | `jetAlgorithm`, `rParam`, `jetPtMin`, `inputEtMin`, `inputEMin` | AntiKt, 0.4, 5 GeV, 0, 0 |
| | `src`; `applyWeight`, `srcWeights` | `particleFlow` / `pfNoPileUpJME` / `particleFlow`; False, False, True with `puppi` |
| | `doAreaFastjet`, `Ghost_EtaMax`, `GhostArea`, `Active_Area_Repeats`, `useDeterministicSeed` | True, 5.0, 0.01, 1, True |
| | `doRhoFastjet`, `Rho_EtaMax`, `doPVCorrection` | False, 4.4 (unused), False |
| `ak4CaloJets` | `src`, `inputEtMin`, `jetPtMin`, `doPVCorrection`, `srcPVs` | `towerMaker`, 0.3 GeV, 10 GeV, True, `offlinePrimaryVertices` |
| `ak4TrackJets` | `src`, `jetPtMin`, `doAreaFastjet`, `DzTrVtxMax`, `DxyTrVtxMax`, `UseOnlyVertexTracks`, `UseOnlyOnePV` | `trackRefsForJets`, 3 GeV, False, 1 cm, 0.2 cm, False, False |
| `trackWithVertexRefSelector` (input of `trackRefsForJets`) | `quality`, `ptMin`, `ptMax`, `ptErrorCut`, `zetaVtx`, `rhoVtx` | highPurity, 0.3, 500 GeV, 0.2, 1 cm, 0.2 cm |
| `ak8PFJetsPuppi` | `rParam`, `jetPtMin`, `applyWeight`, `srcWeights` | 0.8, 50 GeV, True, `puppi` |
| `ak8PFJetsPuppiSoftDrop` | `src`, `zcut`, `beta`, `R0`, `jetPtMin` | `ak8PFJetsPuppiConstituents:constituents` (jets above 100 GeV, abs(y) < 2.4), 0.1, 0, 0.8, 100 GeV |
| `fixedGridRhoFastjetAll`, `...Central` | `pfCandidatesTag`, `maxRapidity`, `gridSpacing` | `particleFlow`, 5 / 2.5, 0.55 |
| `fixedGridRhoFastjetCentralChargedPileUp`, `...CentralNeutral`, `...AllCalo` | `pfCandidatesTag` | `pfPileUpAllChargedParticles`, `pfAllNeutralHadronsAndPhotons`, `towerMaker` |
| `fixedGridRhoAll` | `pfCandidatesTag` (`FixedGridRhoProducer`) | `particleFlow` |

The full effective configuration of the modules, as the job ran them, is in `test/23_RecoJet/out/params_23_RecoJet.txt`.
The C++ behind the parameters (`R` = `$CMSSW_RELEASE_BASE/src`): `R/RecoJets/JetProducers/plugins/VirtualJetProducer.cc`
(the inputs, the weights: candidates of weight 0 dropped, the four-momentum scaled, lines 481-492);
`R/RecoJets/JetProducers/plugins/FastjetJetProducer.cc` (`inclusive_jets(jetPtMin_)`, line 367; the track jets vertex by
vertex, each track with the vertex nearest in dz, lines 213-285); `R/RecoJets/JetProducers/src/JetSpecific.cc` (the
energy fractions, lines 250-300); `R/RecoJets/JetProducers/plugins/FixedGridRhoProducerFastjet.cc` (lines 30, 50-51).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 23.2 | `jet_23_RecoJet_bjet_run1_event1.png` | step 1: the candidates around the b jet, coloured by their jet (jetPtMin 0) |
| 23.3 | `jet_23_RecoJet_ptmin_run1_event1.png` | step 1: the number of jets above a pT threshold |
| 23.4 | `jet_23_RecoJet_rho_run1_event1.png` | step 2: the 198 cells of fixedGridRhoFastjetAll |
| 23.5 | `jet_23_RecoJet_calo_run1_event1.png` | step 3: the towers of the b calorimeter jet and the four jets matched to the b jet |
| 23.6 | `jet_23_RecoJet_response_run1_event1.png` | step 4: the raw response of our two jets in five collections |
| 23.7 | `jet_23_RecoJet_etaphi_run1_event1.png` | ledger: the jets above 5 GeV of the three PF collections |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 23.8 come from `recojets_23_RecoJet.txt` (section 1: 152, 127, 11 jets; section 2:
the area 0.499 of the b PF jet and the rho values; section 3: the b calo jet, 64.2 GeV, its 9 towers of 7.75 GeV at
|eta| < 1.479, the bbar calo jet 152.0 GeV; section 4: the fractions of the bbar PF jet, the PF, CHS and PUPPI jets).

The configurations compared (no cmsRun job; `process.dumpPython()` of every module of each, compared module by module,
and the list of the modules reachable from the schedule of each: 1591 in Phase-2, 1689 in 2025, 1521 in both):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:p2.root --python_filename p2_recopat_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:r3.root --python_filename r3_recopat_cfg.py --no_exec
python3 dumpmods.py p2_recopat_cfg.py p2mods ; python3 dumpmods.py r3_recopat_cfg.py r3mods   # one file per label
python3 sched.py p2_recopat_cfg.py p2_sched.txt ; python3 sched.py r3_recopat_cfg.py r3_sched.txt  # labels in the schedule
python3 cmpbook.py test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py r3mods <labels>   # the book's 2025 RECO job vs r3mods
g++ grid.cc  -lfastjettools -lfastjet ; ./grid     # FastJet 3.4.1 of the release (scram tool info fastjet)
g++ ghost.cc -lfastjet ; ./ghost
conddb list 150X_mcRun4_realistic_v1 | grep HcalPFCuts ; conddb list 150X_mcRun3_2025_realistic_v1 | grep HcalPFCuts
```

Global tag of the Phase-2 configuration: `150X_mcRun4_realistic_v1` (`p2mods/_globaltag.txt`); es_prefer:
`es_prefer_fake_BadStrips`, `es_prefer_hcalHardcode`. The scripts `sched.py`, `cmpbook.py`, `grid.cc`, `ghost.cc` and
the lists `p2_sched.txt`, `r3_sched.txt` are in the scratch directory of this section (``).

The result of the comparison (all in the schedule of both configurations unless said otherwise):

```
jet producers (FastjetJetProducer):
  ak4PFJets SAME; ak4PFJetsCHS SAME; ak4PFJetsPuppi SAME; ak8PFJetsPuppi SAME; ak8PFJetsPuppiSoftDrop SAME;
  ak4CaloJets SAME; ak4CaloJetsForTrk SAME; ak4TrackJets SAME; ak4PFJetsCHSNoHF SAME (PAT);
  ca8PFJetsCHSprunedForBoostedTaus SAME (taus); ak8GenJetsNoNuSoftDrop SAME (PAT)
  ak4CaloJetsForTrkPreSplitting: scheduled in 2025 only (SAME dump, defined but not scheduled in Phase-2)
  defined, not scheduled in either: ak8PFJets, ak8PFJetsCHS, kt4PFJets, kt6PFJets
rho producers:
  fixedGridRhoFastjetAll SAME; fixedGridRhoFastjetCentral SAME; fixedGridRhoFastjetCentralChargedPileUp SAME;
  fixedGridRhoFastjetCentralNeutral SAME; fixedGridRhoFastjetAllCalo SAME; fixedGridRhoFastjetCentralCalo SAME;
  fixedGridRhoFastjetAllTmp SAME; fixedGridRhoAll SAME
towers: towerMaker SAME; towerMakerWithHO SAME; caloTowerForTrk SAME; caloTowerForTrkPreSplitting: 2025 only;
  calotowermaker: defined, not scheduled
  CaloTowerConstituentsMapBuilder (ES) DIFF: Phase-2 MapFile '' SkipHE True; 2025 MapFile
    'Geometry/CaloTopology/data/CaloTowerEEGeometric.map.gz' SkipHE False
  CaloGeometryBuilder (ES) DIFF: Phase-2 SelectedCalos HCAL ZDC EcalBarrel TOWER HGCalEESensitive
    HGCalHESiliconSensitive HGCalHEScintillatorSensitive; 2025 HCAL ZDC EcalBarrel EcalEndcap EcalPreshower TOWER
  CaloTowerHardcodeGeometryEP (Phase-2) / CaloTowerGeometryFromDBEP (2025)
around the jets: ak8PFJetsPuppiConstituents SAME; ak8PFJetsPuppiSoftDropMass SAME; particleFlowPtrs SAME;
  pfPileUpJME SAME; pfNoPileUpJME SAME; pfPileUpAllChargedParticles SAME; pfAllNeutralHadronsAndPhotons SAME;
  hfJetShowerShape SAME; ak4JetID SAME; offlinePrimaryVertices SAME (jets = ak4CaloJetsForTrk, minJetPt 25,
  maxJetDeltaR 0.5, maxDistanceToJetAxis 0.07); offlinePrimaryVertices4D / 4DWithBS: Phase-2 only, same jets
  puppi DIFF: DeltaZCut 0.1 (2025 0.3); EtaMinUseDeltaZ 4.0 (2.4); central algo (useCharged True) etaMin/etaMax
    [0, 2.5]/[2.5, 3.5] (2025 [0]/[2.5]); forward algo (useCharged False) |eta| > 3.5: MinNeutralPt 2.0,
    MinNeutralPtSlope 0.08, MedEtaSF 0.75, RMSEtaSF 1.0 (2025: 2.5-3.0 and >3.0 with 1.7/2.0, 0.08/0.08, 0.9/0.75,
    1.2/0.95)
  particleFlow DIFF (forceElectronsInHGCAL True/False); particleFlowTmp: Phase-2 PFCandidateListMerger of
    particleFlowTmpBarrel and pfTICL, 2025 PFProducer; pfTICL (PFTICLProducer, ticlCandidateSrc ticlTrackstersMerge),
    ticlTrackstersMerge (TrackstersMergeProducer): Phase-2 only
jet- or rho-named modules in the schedule of one configuration only:
  2025 only: ak4CaloJetsForTrkPreSplitting, caloTowerForTrkPreSplitting (not jet-named), initialStepTrackRefsForJetsPreSplitting,
    jetCoreRegionalStep* (13 modules), jetsForCoreTrackingBarrel/Endcap/PreSplitting
  Phase-2 only: trackRefsForJetsBeforeSorting4D (input of offlinePrimaryVertices4D)
  no jet of HGCAL or TICL objects in the Phase-2 schedule (no FastjetJetProducer reads anything but particleFlow,
    pfNoPileUpJME, towers, tracks, or PAT/gen inputs)
the book's 2025 RECO job (test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py) against r3mods: ak4PFJets, ak4PFJetsCHS,
  ak4PFJetsPuppi, ak8PFJetsPuppi, ak4CaloJets, ak4CaloJetsForTrk, caloTowerForTrk, towerMaker, the 8 rho producers,
  puppi, offlinePrimaryVertices, ak4TrackJets, CaloTowerConstituentsMapBuilder: all SAME
FastJet 3.4.1 (grid.cc, ghost.cc):
  GridMedianBackgroundEstimator(5.0, 0.55): n_tiles 198, drap 0.5556, dphi 0.5712, mean_tile_area 0.3173
  GridMedianBackgroundEstimator(2.5, 0.55): n_tiles 99, same tile size
  GhostedAreaSpec(5.0, 1, 0.01): n_ghosts 6300, actual_ghost_area 0.00997, placed up to y = 5
HcalPFCutsRcd: Phase-2 GT HcalPFCuts_2023_V1.0_mc (not read: es_prefer_hcalHardcode, chapter 19 section 4.5);
  2025 GT HcalPFCuts_2025_mc
```

The rows of the 18 x 11 grid (edges at -5 + k x 0.5556): |y| < 1.111 (4 rows) entirely below the ECAL barrel edge
1.4835; 1.667 < |y| < 2.778 (4 rows) entirely between 1.4835 and the HF edge 2.853; |y| > 3.333 (6 rows) entirely in the
HF; 1.111-1.667 and 2.778-3.333 (4 rows) straddle. With 44 cells always empty out of 198, the median (mean of the 99th
and 100th values) is the mean of the 55th and 56th of the 154 other cells: 55.5/154 = 36 %. Area of the two hard jets
2 x 0.5 = 1.0 = 3.2 cells of 0.317. pi x 0.4^2 = 0.503. 85 x 0.017453 = 1.4835.

The claims of section 23.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its conditions: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5).
- Same producers, none added: the comparison above; `R/RecoJets/JetProducers/python/ak4PFJets_cfi.py` lines 15-23
  (CHS, PUPPI clones), 38-41 (`pp_on_AA` only); `R/RecoJets/JetProducers/python/ak8PFJets_cfi.py` lines 10-13, 18-22,
  28-30, 55-58; `R/RecoJets/Configuration/python/RecoPFJets_cff.py` (no modifier); `R/RecoJets/Configuration/python/RecoJets_cff.py`
  (no modifier). HGCAL into the jets via pfTICL: `particleFlowTmp` = merger of `particleFlowTmpBarrel` and `pfTICL` (dump);
  chapter 19, section 19.5. The jet-core modules: chapter 16, section 16.5.
- jetPtMin: `R/RecoJets/JetProducers/python/PFJetParameters_cfi.py` line 7 (5.0); `ak8PFJets_cfi.py` line 12 (50.0);
  `R/RecoJets/JetProducers/plugins/FastjetJetProducer.cc` line 367 (`inclusive_jets(jetPtMin_)`); the PUPPI weight is
  applied before (`VirtualJetProducer.cc` lines 481-492).
- Ghosts and areas: `PFJetParameters_cfi.py` lines 17 (doAreaFastjet True), 20-22 (Active_Area_Repeats 1, GhostArea 0.01,
  Ghost_EtaMax 5.0); `R/RecoJets/JetProducers/plugins/VirtualJetProducer.cc` lines 238-249 (GhostedAreaSpec from the three
  parameters); FastJet numbers above. HF edge 5.191 and start 2.853: `R/Geometry/HcalTowerAlgo/src/HcalHardcodeGeometryData.h`
  lines 12-13 (the hardcoded HF eta table of the release).
- Rho_EtaMax inert: `PFJetParameters_cfi.py` lines 18 (doRhoFastjet False), 23 (Rho_EtaMax 4.4); `VirtualJetProducer.cc`
  line 249 (`fjSelector_` = SelectorAbsRapMax(rhoEtaMax_)), used only in the `if (doRhoFastjet_)` block, lines 617-676
  (`get_median_rho_and_sigma(*fjSelector_ ...)`, line 665); no other use of `fjSelector_`/`rhoEtaMax_` in
  `VirtualJetProducer.cc` or `FastjetJetProducer.cc` (grep).
- AK8 soft drop |y| < 2.4: `ak8PFJets_cfi.py` line 57 (`pt > 100.0 && abs(rapidity()) < 2.4`), dump SAME.
- Phase-2 tracker boundary of the JME association / PUPPI: `R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py` line 18
  (EtaMinUseDz 2.4), lines 20-25 (`phase2_common`: maxDzForPrimaryAssignment 0.1, EtaMinUseDz 4.0);
  `R/CommonTools/PileupAlgos/python/Puppi_cff.py` line 33 (EtaMinUseDeltaZ copied from the association) and lines 74-78
  (`phase2_common`: EtaMinUseDeltaZ 4.0, DeltaZCut 0.1); the effective values in the puppi dumps (2.4 / 4.0);
  `primaryVertexAssociationJME` itself is not run (`pfNoPileUpJME_cff.py` lines 8-10), and `pfPileUpJME` is SAME;
  chapter 17, section 17.5 ("the edge of the new tracker").
- rho grid: `R/RecoJets/JetProducers/plugins/FixedGridRhoProducerFastjet.cc` lines 11 (GridMedianBackgroundEstimator), 30
  (constructor from maxRapidity, gridSpacing), 40-45 (px, py, pz, E of every candidate; `bge_.rho()`), 50-51 (defaults 5.0,
  0.55); `R/RecoJets/JetProducers/python/fixedGridRhoProducerFastjet_cfi.py` lines 4-10; FastJet header
  `fastjet/tools/GridMedianBackgroundEstimator.hh` lines 47-52 ("median of (scalar pt sum/cell area) for all cells"),
  `fastjet/RectangularGrid.hh` lines 130-132 (every tile good without a selector); the grid numbers above.
- ECAL barrel edge: `R/DataFormats/EcalDetId/interface/EBDetId.h` line 136 (MAX_IETA 85); `R/DataFormats/EcalDetId/src/EBDetId.cc`
  line 8 (crystalUnitToEta 0.017453292519943295).
- The central siblings: `R/RecoJets/Configuration/python/RecoPFJets_cff.py` lines 16-28 (maxRapidity 2.5; inputs
  particleFlow, pfPileUpAllChargedParticles, pfAllNeutralHadronsAndPhotons); `R/RecoJets/Configuration/python/RecoJets_cff.py`
  lines 12-14. fixedGridRhoAll: `R/RecoJets/JetProducers/python/fixedGridRhoProducer_cfi.py` lines 13-16 (EtaRegion All);
  `R/RecoJets/JetAlgorithms/src/FixedGridEnergyDensity.cc` lines 13-16 (10 phi bins), 29-31 (18 eta bins centred at
  -5.1 + 0.6 i), 47-51 (half widths), 56-62 (median / (etadist x phidist)).
- Users of rho (scheduled, both jobs, from the dumps): patMuons `rho = fixedGridRhoFastjetCentralNeutral` (line 72 of the
  dump); patMETs `srcRho = fixedGridRhoAll`; deepTau2018v2p5ForMini (both) and deepTau2026v2p5ForMini (Phase-2)
  `rho = fixedGridRhoAll`; gedPhotons, gedGsfElectrons, ootPhotons, lowPtGsfElectronSeeds, and in Phase-2 photonsHGC
  read fixedGridRhoFastjetAllTmp (`rhoLabel`/`rhoTag`); ak4CaloL1FastjetCorrector `srcRho = fixedGridRhoFastjetAllCalo`.
- Event numbers of the 2025 job used (given by the main author): rho 39.6 (All), 39.9 (Central), 37.7 (fixedGridRhoAll),
  26.5 (AllCalo), 30.4 (CentralChargedPileUp), 6.4 (CentralNeutral); jets 152 / 127 / 11 / 2 / 81; b jet PF 85.6 (area
  0.499, 38), CHS 73.6 (22), PUPPI 69.7 (area 0.509, 14), calo 64.2, eta -1.59; bbar jet PF 146.6 (17), CHS 146.6,
  PUPPI 124.5 (5), calo 152.0, eta -3.75. From earlier chapters: ak4CaloJetsForTrk jet nearest the b jet 64.3 GeV
  (`doc/chapter/chapter_16_Track.tex` line 317); the pi+ of 13.21 GeV from the B- decay, eta -1.544, misses vertex 0 by
  six times its error, RECO rules: vertex 0 (BTrack) (`test/17_Vertex/out/vertices_17_Vertex.txt` line 124;
  `doc/chapter/chapter_17_Vertex.tex` lines 316-319; `doc/chapter/chapter_16_Track.tex` lines 235-243).
- Towers: dumps of towerMaker and caloTowerForTrk (ecalInputs EcalRecHitsEB, EcalRecHitsEE; hbheInput hbhereco; hfreco;
  horeco; no HGCAL input; AllowMissingInputs False; usePFThresholdsFromDB True);
  `R/RecoJets/Configuration/python/CaloTowersES_cfi.py` lines 5-7 (EE map) and 9-10 (`phase2_hgcal`: MapFile "", SkipHE
  True); `R/Geometry/CaloEventSetup/plugins/CaloTowerConstituentsMapBuilder.cc` lines 73-84 (HB, HF, HO, EB standard;
  HE only if !skipHE; EE only from a map file or MapAuto); `R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py`
  lines 22-31 (no EcalEndcap); `R/RecoJets/JetProducers/python/caloJetsForTrk_cff.py` lines 6-14, 30-31;
  `R/RecoJets/JetProducers/python/CaloJetParameters_cfi.py` lines 4-14 (towerMaker, jetPtMin 10, inputEtMin 0.3,
  doPVCorrection True).
- The BTrack rule: chapter 17, section 17.4 (`PrimaryVertexAssignment`, minJetPt 25, maxJetDeltaR 0.5); dumps of
  offlinePrimaryVertices (SAME) and offlinePrimaryVertices4D (Phase-2, jets ak4CaloJetsForTrk).
- Calo rho and other users of ak4CaloJets: dumps (ak4CaloL1FastjetCorrector srcRho; muons1stStep and earlyMuons
  `JetExtractorPSet.JetCollectionLabel = ak4CaloJets`, dump lines 79-84; corrCaloMetType1 src; ak4JetID src;
  JetPlusTrackZSPCorJetAntiKt4 src).
- HB tower thresholds from the conditions: `R/RecoLocalCalo/CaloTowersCreator/python/calotowermaker_cfi.py` lines 183-186
  (`hcalPfCutsFromDB`: usePFThresholdsFromDB True); `R/RecoLocalCalo/CaloTowersCreator/src/CaloTowersCreationAlgo.cc`
  lines 1286-1292 (HB threshold = `HcalPFCut::noiseThreshold()`); `R/RecoLocalCalo/CaloTowersCreator/src/CaloTowersCreator.cc`
  line 200 (HcalPFCutsRcd, label "withTopo", the same as `R/RecoParticleFlow/PFClusterProducer/interface/PFRecHitQTests.h`
  line 267); the Phase-2 values (hardcode, makePFCut) and the 2025 values: chapter 19, section 19.5 and its section 4.5.
- PUPPI jets: `ak4PFJets_cfi.py` lines 19-23; `ak8PFJets_cfi.py` lines 18-22; `VirtualJetProducer.cc` lines 154-161
  (srcWeights token), 299-301 (weights read), 481-492 (w > 0 scaled, w = 0 dropped), 719-724 (weighted specific),
  740 (`setIsWeighted`); `R/RecoJets/JetProducers/src/JetSpecific.cc` lines 250 (weight per constituent), 255-300 (sums
  by type), 321-333 (`std::round` of the weighted multiplicities).
- puppi in Phase-2: the dump comparison above; `Puppi_cff.py` lines 3-25 (puppiCentral useCharged True, puppiForward
  useCharged False), 48-59 (2025 forward settings), 74-102 (`phase2_common`); `R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc`
  lines 166-174 (PU proxy = vertices not fake, ndof >= 4, |z| <= 24), 279-286 (EtaMinUseDZ, DZCut for tracks with
  fromPV 1 or 2); `R/CommonTools/PileupAlgos/interface/PuppiAlgo.h` line 33 (neutralPt = MinNeutralPt + proxy x slope);
  `R/CommonTools/PileupAlgos/src/PuppiContainer.cc` lines 319-320 (weight 0 below it, neutrals only).
- Jet ID inputs: `JetSpecific.cc` lines 255-300 (211, 130, 22, 11, 13, 1 = h_HF into neutral hadrons, 2 = egamma_HF into
  neutral EM; other types ignored, lines 302-305); `R/RecoParticleFlow/PFProducer/src/PFAlgo.cc` lines 1257-1300
  (createCandidatesHF with tracks), 1548-1560 (charged hadrons from the tracks linked to an HFHAD cluster);
  `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 41-64 (phase2_tracker HF links, chapter 19);
  `R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` lines 371-374 (isHad: P(photon) + P(electron) < 0.5), 383 (211 or
  11 with a track), 395-396 (130 or 22 without), 407-409 (tracks without trackster: 211);
  `R/RecoHGCal/TICL/plugins/PFTICLProducer.cc` lines 115-135 (pdgId to PF type); pfTICL dump (ticlCandidateSrc
  ticlTrackstersMerge). `R/PhysicsTools/SelectorUtils/interface/PFJetIDSelectionFunctor.h` lines 30-46 (versions
  FIRSTDATA ... RUN3CHSruns2022FGruns2023CD, RUN3PUPPIruns2022FGruns2023CD, RUN2ULCHS, RUN2ULPUPPI; none for Phase-2),
  lines 598-650 (Run-3 CHS cuts: |eta| <= 2.6, 2.6-2.7, 2.7-3.0, > 3.0 with NHF_FW, NEF_FW, nNeutrals_FW); no module of
  either configuration is configured with a jet ID version (grep of p2mods/r3mods for the version names: none).
- Not verified, and not claimed: what Phase-2 would do to our event (no Phase-2 job was run: the text says "would" and
  "could"); whether a calorimeter jet above 25 GeV would remain near our b
  jet in Phase-2; the exact eta reach of the Phase-2 tracker and of the HGCAL from the geometry (the text uses only the
  EtaMinUseDz boundary of the release, the EB and HF edges, and "the endcaps"); the HF-to-tower mapping of ring 29; the
  performance of the rho median at 200 collisions (only the grid geometry and the cell counts are stated); the age of the
  values (no history of the release files was consulted: "of Run 2 and Run 3" refers only to the tracker boundary 2.4/2.5
  of the 2025 configuration).
- The two numbers of the event, filled from this chapter (`recojets_23_RecoJet.txt`): the b calo jet has 9 towers, 7.75
  GeV of ET, at |eta| < 1.479 (section 3); the bbar PF jet has the energy fractions charged hadrons 0.000, neutral
  hadrons 0.994 (HF hadronic 0.994), neutral EM 0.006 (HF EM 0.006) (section 4).

The per-module dumps (`p2mods/`, `r3mods/`: one file per module label) and the helper scripts named above were made in a scratch directory and are not kept: `python3 test/common/recoParams.py <cfg> <module>...` on the two configurations of the cmsDriver.py commands gives the same dumps.
