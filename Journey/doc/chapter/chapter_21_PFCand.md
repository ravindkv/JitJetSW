# [E+-] Chapter 21, PFCand: technical companion

The particle-flow algorithm turns the blocks of chapter 20 into candidates: muons and electrons first, charged hadrons
(the track replaces the calorimeter), the hadron calibration, photons and neutral hadrons from the excess, and the HF
candidates. ONE sample, the mixed event (Rule H of the Constitution). A reconstruction chapter that changes the energy
(Rule L2): the five sections of Rule B, B3 in one subsection per ingredient. Script: `test/21_PFCand/run_21_PFCand.sh`;
everything it produces goes to `test/21_PFCand/out/`. Every number of `doc/chapter/chapter_21_PFCand.tex` is listed in
section 4. All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with
`J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E): `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`; the extrapolated
tracks of chapter 20, `test/20_PFBlock/out/pftrack_20_PFBlock.root` (the blocks are rebuilt in python with the code of
chapter 20); the track dump of chapter 17, `test/17_Vertex/out/dump_17_Vertex.root` (the truth of every track).

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The modules of this chapter, in `particleFlowRecoTask` (`RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py`):

| product | what | ingredient |
|---|---|---|
| `particleFlowTmp` (`PFProducer`, `RecoParticleFlow/PFProducer/python/particleFlow_cff.py`) | the candidates, made block by block by `PFAlgo`; not in the file | all |
| `particleFlow` (`PFLinker`, `vector<reco::PFCandidate>`) | the same candidates with references to the final electrons, photons and muons; `elementsInBlocks()` lists the elements of each | all |
| `particleFlowEGamma` (`PFEGammaProducer`) | the e/gamma candidates (3 electrons, no photon) | 21.3.1 |
| `gedGsfElectrons`, `gedPhotons` | the final electrons (3) and photons (0); the network scores `dnn_signal_Isolated`, `dnn_signal_nonIsolated`, `dnn_bkg_nonIsolated` | 21.3.1 |
| `muons1stStep` | the muons that `PFMuonAlgo` reads | 21.3.1 |
| `particleFlowBlock` | the blocks of chapter 20 | all |
| `genParticles`, `ak4GenJets` | the stable particles of the signal and the generator jets | 21.3.4 |

The hadron calibration is a payload of the global tag, not a product: `PFCalibrationRcd`, tag
`PFCalibration_Run3_2024_offline_v1` in `150X_mcRun3_2025_realistic_v1` (`auto:phase1_2025_realistic`). The run script
finds and dumps it:

```
conddb --nocolors list 150X_mcRun3_2025_realistic_v1 | awk '$1 == "PFCalibrationRcd" && $2 == "-"'
conddb --nocolors list PFCalibration_Run3_2024_offline_v1     # one IOV from run 1: payload 6515b419c286290aa372774a8ee2f63a330851b0
conddb --nocolors dump 6515b419c286290aa372774a8ee2f63a330851b0 > pfcalib_21_PFCand.xml
```

## 2. The cmsRun on the python config

None: the candidates are in the RECO file of chapter 15, and the extrapolated tracks needed to rebuild the blocks come
from the small job of chapter 20 (`doc/chapter/chapter_20_PFBlock.md`, section 2).

## 3. The analyzer configs

```
cd $J/test/21_PFCand/out
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py particleFlowTmp particleFlow \
  particleFlowEGamma gedGsfElectrons gedPhotons > params_21_PFCand.txt
python3 ../calibFunctions_21_PFCand.py pfcalib_21_PFCand.xml ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  > calibfunc_21_PFCand.txt
python3 ../pfCands_21_PFCand.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root ../../20_PFBlock/out/pftrack_20_PFBlock.root \
  ../../17_Vertex/out/dump_17_Vertex.root ledger_21_PFCand.txt > pfcands_21_PFCand.txt
python3 ../candPages_21_PFCand.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root pfcalib_21_PFCand.xml \
  balance_21_PFCand.txt calib_21_PFCand.txt cand_21_PFCand.pdf "<label>" > cand_21_PFCand.log
```

- `calibFunctions_21_PFCand.py`: reads the 20 formulas of the payload (`TFormula`, with the result codes of
  `CondFormats/PhysicsToolsObjects/interface/PerformanceResult.h`, 3001 `PFfa_BARREL` ... 3024 `PFfdEta_ENDCAPEH`) and
  redoes `PFEnergyCalibration::energyEmHad` (`RecoParticleFlow/PFClusterTools/src/PFEnergyCalibration.cc`, lines
  195-296) line by line: t = max(t_in, e + h), nothing below 1 GeV; the barrel (|eta| < 1.48) and endcap functions;
  the protection (a or b < -0.25: no calibration); the eta corrections (endcap: powers of |eta| - 1.5); the offsets
  threshE = 3.5 and threshH = 2.5 GeV (`PFEnergyCalibration.h`, lines 160-161). It prints the functions, the threshold
  of the protection, a hadron alone at five values of |eta|, the two blocks of the b jet, and the check against the job:
  every neutral hadron of `particleFlow` with no track among its elements is calibrated again (t = -1, the HO energy
  added to the HCAL energy since `useHO = True`) and compared with `ecalEnergy() + hcalEnergy() + hoEnergy()`.
- `pfCands_21_PFCand.py` (FWLite; it imports `load` and `CONE` of `test/20_PFBlock/pfBlocks_20_PFBlock.py`): the
  candidates by kind (`particleId()`: 1 h, 2 e, 3 mu, 4 gamma, 5 h0, 6 h_HF, 7 egamma_HF) and their elements
  (`elementsInBlocks()`: the key of the block, the index of the element); the elements in no / one / several
  candidates; the muons and the network scores of the electrons; the charged hadrons against their tracks, the dropped
  tracks by iteration and link, the block balance (the tables `balance_21_PFCand.txt` and `calib_21_PFCand.txt` for
  the pages); the calibration of the two blocks of the b jet (at the eta of their HCAL cluster) and the test of
  `PFAlgo` (`neutralHadronEnergyResolution` x `nSigmaHCAL`); the photons and neutral hadrons by origin (a neutral
  candidate made from an excess lists the tracks of its HCAL cluster among its elements; one made from a cluster
  without a track does not) and region; the b jet against the stable particles of the signal (`genParticles`, status
  1), with the tracking particle of each charged hadron (tree `recoDump/trk` of the dump of chapter 17: `frac` = 0
  means no particle; collision 0 of crossing 0 is the signal); the HF candidates.
- `candPages_21_PFCand.py` (`test/common/recoDisplay.py`) draws `cand_21_PFCand.pdf` and the PNGs
  `cand_21_PFCand_<page>_run1_event1.png`, pages `types`, `bjet`, `balance`, `calib`, `hf`, `etaphi`.

## 4. The tables

### 4.1 The ledger (`ledger_21_PFCand.txt`, in full)

```
== ledger_21_PFCand: the elements of chapter 20 -> the particle-flow candidates, event 1:1:1

-- 1. Energy [GeV]: what goes in (the elements) and what comes out (the candidates)
   in : tracks |p|   3865.22 | ECAL (corrected)   357.18  HCAL  2701.90  HO  2.13 | HF  40821.59 | all  47748.04
   out: charged (h, e, mu)   3742.80 | photons   254.26  neutral hadrons   945.71 | HF  40821.59 | all  45764.36
   tracks in no candidate: 60, p 179.79 GeV; ECAL + HCAL + HO in: 3061.22, as photons and neutral hadrons: 1199.97 (the rest is behind the tracks: the double counting removed)

-- 2. The candidates by kind
   kind        count      sum E     sum pT
   h            1629     3687.1     1246.4
   e               2       38.0       18.8
   mu              4       17.7        4.7
   gamma         164      254.3      132.0
   h0             69      945.7      190.5
   h_HF          693    39505.9     1215.7
   egamma_HF     106     1315.7       85.3

-- 3. The jets: pT of the PF candidates in the cone (Delta R < 0.4) against the generator [GeV]
   b    jet: charged  64.81  neutral  22.80  HF   0.00  all  87.61 | generator 117.8 (visible 80.3)
   bbar jet: charged   0.00  neutral   0.00  HF 147.62  all 147.62 | generator 115.9 (visible 115.9)
   b jet by truth: charged hadrons of the signal 37.42, of pileup 14.22, no particle 0.67; generator charged hadrons 27.18, photons 38.68 (PF 22.80), neutral hadrons 8.86 (PF 0.00)
## ledger candidates=2667 E=45764.4 charged=3742.8 photons=254.3 h0=945.7 hf=40821.6 dropped_tracks=60 bjet_pt=87.6 bbarjet_pt=147.6
```

### 4.2 The numbers of the ingredients (`pfcands_21_PFCand.txt`, in full, and `cand_21_PFCand.log`)

```
== pfCands_21_PFCand: the particle-flow candidates of the event 1:1:1, the mixed event
bbar jet (generator): pt 115.9 eta -3.746 phi 1.008 E 2457.4, visible pt 115.9
b    jet (generator): pt 117.8 eta -1.589 phi -2.084 E 301.0, visible pt 80.3

-- 1. The candidates (particleFlow): 2667, sum E 45764.4 GeV
   kind        count      sum E    sum pT |  b jet: n    pT | bbar jet: n    pT   (Delta R < 0.4)
   h            1629     3687.1    1246.4 |         25   52.3 |          0    0.0 |
   e               2       38.0      18.8 |          1   12.5 |          0    0.0 |
   mu              4       17.7       4.7 |          0    0.0 |          0    0.0 |
   gamma         164      254.3     132.0 |         12   22.8 |          0    0.0 |
   h0             69      945.7     190.5 |          0    0.0 |          0    0.0 |
   h_HF          693    39505.9    1215.7 |          0    0.0 |         16  146.3 |
   egamma_HF     106     1315.7      85.3 |          0    0.0 |          1    1.3 |
   in the cones: b jet pT 87.6, bbar jet pT 147.6 GeV (scalar sums)
   all candidates: scalar sum of pT 2893.4 GeV
   b jet h    : 25 in the cone, 20 of them at |eta| > 1.48 (pT 49.4 of 52.3 GeV)
   b jet gamma: 12 in the cone,  9 of them at |eta| > 1.48 (pT 19.4 of 22.8 GeV)
   b jet e    :  1 in the cone,  1 of them at |eta| > 1.48 (pT 12.5 of 12.5 GeV)
   particleFlowEGamma: 3 candidates; gedGsfElectrons 3; gedPhotons 0
   the elements of chapter 20 in the candidates (elementsInBlocks): by kind, in no candidate / in one / in more
     TRACK   1695: none    60 (E   179.79) | one  1315 | more  320
     GSF        7: none     5 (E   203.62) | one     2 | more    0
     BREM      81: none    52 (E     0.00) | one    29 | more    0
     SC         2: none     1 (E    13.45) | one     1 | more    0
     ECAL     201: none     2 (E     3.13) | one   185 | more   14
     HCAL     197: none     0 (E     0.00) | one    44 | more  153
     HO         6: none     5 (E     1.87) | one     1 | more    0
     HFEM     662: none     0 (E     0.00) | one   662 | more    0
     HFHAD    693: none     0 (E     0.00) | one   693 | more    0
     PS1     1821: none  1821 (E     0.90) | one     0 | more    0
     PS2     1893: none  1893 (E     0.95) | one     0 | more    0

-- 2. Muons and electrons first (PFMuonAlgo; particleFlowEGamma and PFEGammaFilters)
   track with a muon of muons1stStep: p 4.03 pT 1.04 eta -2.029 -> h | truth: pileup, pdg 2212
   track with a muon of muons1stStep: p 5.27 pT 1.35 eta -2.041 -> mu | truth: pileup, pdg 211
   track with a muon of muons1stStep: p 4.20 pT 1.02 eta -2.092 -> mu | truth: pileup, pdg -211
   track with a muon of muons1stStep: p 3.33 pT 0.84 eta 2.055 -> mu | truth: pileup, pdg 211
   track with a muon of muons1stStep: p 2.87 pT 0.74 eta 2.037 -> h | truth: signal, pdg -211
   track with a muon of muons1stStep: p 4.90 pT 1.46 eta -1.884 -> mu | truth: pileup, pdg -211
   PF muon: pT 1.35 E 5.27 eta -2.041 | global False tracker True, matched stations 1, hcal 6.00 GeV
   PF muon: pT 1.02 E 4.20 eta -2.092 | global True tracker False, matched stations 0, hcal 0.00 GeV
   PF muon: pT 0.84 E 3.33 eta 2.055 | global False tracker True, matched stations 1, hcal 0.00 GeV
   PF muon: pT 1.46 E 4.90 eta -1.884 | global False tracker True, matched stations 1, hcal 0.00 GeV
   particleFlowEGamma: e E 9.27 pT 2.92 eta 1.824 phi -2.026 -> rejected by PFEGammaFilters: its elements go back to the hadron algorithm
   particleFlowEGamma: e E 7.91 pT 7.36 eta 0.384 phi -2.773 -> PF electron E 6.79
   particleFlowEGamma: e E 22.66 pT 9.07 eta -1.566 phi -2.012 -> PF electron E 31.19
   the electron network of PFEGammaFilters (useElePFidDnn): signal = dnn_signal_Isolated + nonIsolated, background = dnn_bkg_nonIsolated;
   pT > electron_iso_pt = 10 GeV: barrel (|eta| <= 1.566, useEBModelInGap) signal > 0.068 and bkg < 0.8, endcap > 0.056 and < 0.75; below 10 GeV: > 0.075 and < 0.75
   gedGsfElectron: E 6.79 pT 6.30 eta 0.395 phi -2.866, ecalDriven True, E/p 1.63, H/E 0.000 | network signal 0.279 bkg 0.651, low pT cuts: passes
   gedGsfElectron: E 12.98 pT 3.94 eta 1.861 phi -2.279, ecalDriven False, E/p 2.25, H/E 0.061 | network signal 0.034 bkg 0.670, low pT cuts: fails
   gedGsfElectron: E 31.19 pT 12.50 eta -1.565 phi -2.086, ecalDriven False, E/p 1.33, H/E 1.280 | network signal 0.928 bkg 0.052, high pT, barrel cuts: passes
   PF electron: E 6.79 pT 6.30 eta 0.395 | track p 4.76, ECAL 7.87 GeV | truth pileup pdg -321, true pT 4.25
   PF electron: E 31.19 pT 12.50 eta -1.565 | track p 28.31, ECAL 37.81 GeV | truth signal pdg 11, true pT 11.87

-- 3. Charged hadrons: the track replaces the calorimeter
   track elements 1695: charged hadrons 1629, electrons 2, muons 4; in no candidate 60 (p 179.79 GeV, pT 50.15 GeV)
   the charged hadrons: E 3687.1 GeV for track p 3634.7 GeV (the pion mass: E = sqrt(p^2 + m^2))
   candidates whose momentum differs from the track by more than 1%: 25
     track p 4.77 -> candidate p 4.93 (initialStep, pileup)
     track p 11.80 -> candidate p 25.18 (duplicateMerge, pileup)
     track p 4.65 -> candidate p 4.93 (highPtTripletStep, no particle)
     track p 11.03 -> candidate p 13.02 (highPtTripletStep, pileup)
     track p 5.18 -> candidate p 5.41 (initialStep, pileup)
     track p 7.88 -> candidate p 22.31 (highPtTripletStep, pileup)
   the tracks in no candidate, by iteration and link (PFAlgo: rejectTracks_Step45, rejectTracks_Bad, recoTracksNotHCAL):
     step 4-5 (pixelLessStep), linked to HCAL            35  p   91.48 GeV
     step 4-5 (tobTecStep), linked to HCAL               16  p   24.22 GeV
     other iteration, linked to HCAL                      7  p   58.49 GeV
     other iteration, no calorimeter link                 1  p    0.94 GeV
     other iteration, linked to ECAL only                 1  p    4.66 GeV
   the five of highest momentum:
     p  34.14 pT  4.10 sigma(pT)  1.12 GeV, highPtTripletStep, layers 4 | block of 19: tracks p 77.7, HCAL 16.6 GeV | pileup
     p  16.16 pT  2.18 sigma(pT)  1.18 GeV, highPtTripletStep, layers 3 | block of 187: tracks p 459.0, HCAL 326.0 GeV | pileup
     p   7.05 pT  1.67 sigma(pT)  0.04 GeV, pixelLessStep, layers 11 | block of 95: tracks p 203.6, HCAL 186.2 GeV | pileup
     p   6.48 pT  1.44 sigma(pT)  0.05 GeV, pixelLessStep, layers 9 | block of 187: tracks p 459.0, HCAL 326.0 GeV | pileup
     p   4.91 pT  1.26 sigma(pT)  0.02 GeV, pixelLessStep, layers 15 | block of 23: tracks p 68.3, HCAL 32.7 GeV | pileup
   truth of the tracks in no candidate: pileup 47, no particle 8, signal 5
   the blocks with tracks and an HCAL cluster: the momenta of their charged hadrons against the calibrated
   calorimeter energy of the block (the ECAL and HCAL energy of its charged and neutral candidates):
     compatible                  69 blocks
     neutral excess              33 blocks
     tracks dropped              13 blocks
   the b jet: its blocks with charged hadrons
     (p: the momenta of the charged hadrons; HCAL: the raw energy of the HCAL clusters of the block; to the
      charged hadrons: the calibrated ECAL + HCAL energy given to them; photons, neutral hadrons: the excess)
     block  148 ( 8 el.):  5 charged hadrons p  52.56 | HCAL raw  36.77 | to the charged hadrons  53.59 | photons  0.00, neutral hadrons  0.00 GeV
     block 4242 (22 el.):  2 charged hadrons p  28.37 | HCAL raw  29.11 | to the charged hadrons  33.91 | photons  0.00, neutral hadrons  0.00 GeV
     block   44 (15 el.): 14 charged hadrons p  25.04 | HCAL raw  38.45 | to the charged hadrons  25.04 | photons  0.00, neutral hadrons 27.71 GeV
     block  259 (11 el.):  9 charged hadrons p  18.82 | HCAL raw  11.28 | to the charged hadrons  18.99 | photons  0.00, neutral hadrons  0.00 GeV
     block  367 ( 6 el.):  5 charged hadrons p  17.06 | HCAL raw   1.44 | to the charged hadrons   4.15 | photons  0.00, neutral hadrons  0.00 GeV
     block   11 (13 el.):  5 charged hadrons p  14.59 | HCAL raw   5.52 | to the charged hadrons  12.89 | photons  0.00, neutral hadrons  0.00 GeV
     block  281 ( 4 el.):  3 charged hadrons p  10.42 | HCAL raw  12.10 | to the charged hadrons  16.55 | photons  0.00, neutral hadrons  0.00 GeV
     block  434 ( 4 el.):  3 charged hadrons p   7.95 | HCAL raw   4.73 | to the charged hadrons   7.56 | photons  0.00, neutral hadrons  0.00 GeV
     block  512 ( 3 el.):  2 charged hadrons p   7.75 | HCAL raw  13.77 | to the charged hadrons   7.75 | photons  0.00, neutral hadrons 10.69 GeV
     block  171 ( 6 el.):  1 charged hadrons p   3.93 | HCAL raw   1.68 | to the charged hadrons   3.65 | photons  0.00, neutral hadrons  0.00 GeV
     block  435 ( 2 el.):  1 charged hadrons p   2.65 | HCAL raw   2.05 | to the charged hadrons   2.65 | photons  0.00, neutral hadrons  0.00 GeV

-- 4. The calibration of the hadron energy (PFEnergyCalibration, payload PFCalibrationRcd of the global tag)
   ECAL: 1 + cE a(t) E_raw (with HCAL) or 3.5 + cE a(t) E_raw; HCAL: 2.5 + cH b(t) E_raw (with ECAL) or 2.5 + cH c(t) E_raw (alone); t = max(track p, E_ECAL + E_HCAL)
   block 148 (eta of the HCAL cluster -1.5923): t = track p 52.56; raw ECAL 3.39 -> 7.42 (x 2.189); raw HCAL 36.77 -> 46.16 (x 1.255); calibrated 53.59 against p 52.56
     the test of PFAlgo: |p - E| = 1.02 against nsigma 1.591 x resolution 8.82 GeV = 14.04 GeV (the track errors add to it): compatible
     ECAL with HCAL: cE a = (7.42 - 1.0)/3.39 = 1.894; HCAL: cH b = (46.16 - 2.5)/36.77 = 1.187
     charged hadron p  32.35: ECAL 4.57 (raw 2.09), HCAL 28.41 (raw 22.63): its share p/sum p = 0.615
     charged hadron p   9.08: ECAL 1.28 (raw 0.59), HCAL 7.97 (raw 6.35): its share p/sum p = 0.173
     charged hadron p   5.84: ECAL 0.83 (raw 0.38), HCAL 5.13 (raw 4.09): its share p/sum p = 0.111
     charged hadron p   3.44: ECAL 0.49 (raw 0.22), HCAL 3.02 (raw 2.40): its share p/sum p = 0.065
     charged hadron p   1.85: ECAL 0.26 (raw 0.12), HCAL 1.63 (raw 1.30): its share p/sum p = 0.035
   block 4242 (eta of the HCAL cluster -1.5234): t = track p 28.37; raw ECAL 0.00 -> 0.00 (x 0.000); raw HCAL 29.11 -> 33.91 (x 1.165); calibrated 33.91 against p 28.37
     the test of PFAlgo: |p - E| = 5.53 against nsigma 1.753 x resolution 6.44 GeV = 11.29 GeV (the track errors add to it): compatible
     HCAL alone: cH c = (33.91 - 2.5)/29.11 = 1.079
     charged hadron p  26.78: ECAL 0.00 (raw 0.00), HCAL 31.99 (raw 27.46): its share p/sum p = 0.944
     charged hadron p   1.59: ECAL 0.00 (raw 0.00), HCAL 1.91 (raw 1.64): its share p/sum p = 0.056
   neutral hadrons from an HCAL cluster without a track: 28, raw HCAL 54.4 -> calibrated 58.6 GeV; by region:
     |eta|<1.48  19: raw    39.8 ->    44.0 GeV (x 1.106)
     1.48-2.5     9: raw    14.5 ->    14.5 GeV (x 1.000)
   the ten neutral hadrons of highest energy: E, raw HCAL of their block, eta, made from (tracks in the block)
     E   70.40 raw   77.52 eta -2.715 phi  2.981: excess over 12 tracks
     E   68.44 raw   67.47 eta  2.809 phi -0.298: excess over 10 tracks
     E   56.01 raw   55.03 eta  2.807 phi -2.893: excess over 13 tracks
     E   51.95 raw   58.97 eta -2.712 phi  1.103: excess over 10 tracks
     E   51.52 raw  137.48 eta -2.669 phi -1.615: excess over 21 tracks
     E   46.09 raw   46.62 eta  2.825 phi  1.261: excess over 14 tracks
     E   42.66 raw   46.44 eta  2.862 phi -1.162: excess over 7 tracks
     E   42.31 raw   56.98 eta -2.093 phi  0.960: excess over 12 tracks
     E   39.69 raw   60.53 eta -2.803 phi -1.105: excess over 14 tracks
     E   38.77 raw   62.27 eta  2.782 phi  2.698: excess over 21 tracks

-- 5. Photons and neutral hadrons: what the tracks do not explain
   photons 164 (E 254.3 GeV): from ECAL clusters without a track 150 (E 221.1), from an excess over tracks 14 (E 33.1)
     |eta|<1.48 124 photons, E 129.3 GeV
     1.48-2.5    40 photons, E 125.0 GeV
   neutral hadrons 69 (E 945.7 GeV): from HCAL clusters without a track 28 (E 58.9), from an excess over tracks 41 (E 886.8)
     |eta|<1.48  26 neutral hadrons, E 87.1 GeV, pT 55.0 GeV
     1.48-2.5    27 neutral hadrons, E 232.5 GeV, pT 57.8 GeV
     2.5-3.0     16 neutral hadrons, E 626.1 GeV, pT 77.7 GeV
   the b jet (Delta R < 0.4): PF candidates against the stable particles of the signal (genParticles, status 1)
     generator charged hadrons    6 pT  27.18
     generator electrons          1 pT   4.95
     generator muons              0 pT   0.00
     generator photons           13 pT  38.68
     generator neutral hadrons    2 pT   8.86
     generator neutrinos          1 pT  37.46
     PF        h signal           6 pT  37.42
     PF        h pileup          18 pT  14.22
     PF        h no particle      1 pT   0.67
     PF        e                  1 pT  12.50
     PF        mu                 0 pT   0.00
     PF        gamma             12 pT  22.80
     PF        h0                 0 pT   0.00
   the charged hadrons of the signal in the cone, with the particle of their track (chapter 17: tracking particle)
     h pT  13.21 eta  -1.544 | particle pdg    211 pT  13.31
     h pT  11.05 eta  -1.532 | particle pdg   -211 pT  11.00
     h pT   6.96 eta  -1.603 | particle pdg   -211 pT   6.85
     h pT   3.64 eta  -1.565 | particle pdg    -11 pT   5.86
     h pT   2.09 eta  -1.686 | particle pdg    211 pT   2.14
     h pT   0.47 eta  -1.405 | particle pdg    211 pT   0.48
   the stable charged particles of the signal in the cone (generator)
     pdg    211 pT  13.31 eta  -1.545
     pdg   -211 pT  11.00 eta  -1.533
     pdg     11 pT   4.95 eta  -1.431
     pdg    211 pT   2.14 eta  -1.685
     pdg    211 pT   0.48 eta  -1.407
     pdg   -211 pT   0.15 eta  -1.838
     pdg   -211 pT   0.10 eta  -1.631

-- 6. HF candidates (calibHF_use = False: the HF energy is not calibrated; postHFCleaning = False)
   h_HF from HFEM + HFHAD            556  E   34825.8 GeV
   h_HF from HFHAD                   137  E    4680.0 GeV
   egamma_HF from HFEM               106  E    1315.7 GeV
   HF clusters 40821.59 GeV -> HF candidates 40821.59 GeV
   the bbar jet: 17 HF candidates in the cone, pT 147.6 GeV (h_HF 16, egamma_HF 1); generator pT 115.9
     h_HF      E 1894.35 pT  85.67 eta -3.789 phi  0.961 | EM 637.43 HAD 1256.92
     h_HF      E  241.07 pT  12.99 eta -3.614 phi  0.960 | EM 10.95 HAD 230.12
     h_HF      E  204.23 pT  11.00 eta -3.613 phi  1.135 | EM 0.00 HAD 204.23
     h_HF      E  199.26 pT   9.01 eta -3.789 phi  1.135 | EM 60.95 HAD 138.31
     h_HF      E  118.08 pT   6.36 eta -3.613 phi  1.309 | EM 23.56 HAD 94.52
     h_HF      E   93.78 pT   3.56 eta -3.964 phi  0.961 | EM 23.26 HAD 70.52
```

```
etaphi page: HF 1301.0, neutral hadrons 190.5, photons 132.0, charged (h, e, #mu) 1269.9
  page cand_21_PFCand_types_run1_event1.png
  page cand_21_PFCand_bjet_run1_event1.png
  page cand_21_PFCand_balance_run1_event1.png
  page cand_21_PFCand_calib_run1_event1.png
  page cand_21_PFCand_hf_run1_event1.png
  page cand_21_PFCand_etaphi_run1_event1.png
```

### 4.3 The hadron calibration (`calibfunc_21_PFCand.txt`, in full; `pfcalib_21_PFCand.log`)

```
== calibFunctions_21_PFCand: PFEnergyCalibration::energyEmHad with the payload /afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/21_PFCand/out/pfcalib_21_PFCand.xml
-- the 20 formulas of the payload
   aB       14.9081+(((-92.531+(-586.723/sqrt(x)))*exp(-(pow(x,0.03687)/0.281367)))-(13.0608*exp(-(pow(x,-0.583429)/0.450973))))
   aE       37.7103+(((-318.409+(-1095.14/sqrt(x)))*exp(-(pow(x,-0.0049515)/0.298041)))-(23.6435*exp(-(pow(x,-0.631655)/0.326262))))
   aEtaBEH  -0.0337473+(((40.0744+(-1.07833/sqrt(x)))*exp(-(pow(x,-2.83026)/1.7682e-05)))-(39.9921*exp(-(pow(x,-2.82365)/1.81186e-05))))
   aEtaBH   -5.8631+(((42.9711+(0.647296/sqrt(x)))*exp(-(pow(x,-1.22073)/0.380114)))-(37.1128*exp(-(pow(x,-1.26553)/0.300629))))
   aEtaEEH  -74.1841+(((165.064+(-35.0902/sqrt(x)))*exp(-(pow(x,0.00469653)/42.2696)))-(86.8144*exp(-(pow(x,-0.523986)/2.28983))))
   aEtaEH   -21.2045+(((1.61199+(-0.924482/sqrt(x)))*exp(-(pow(x,-0.144766)/-0.356028)))-(-18.8272*exp(-(pow(x,-0.318)/0.957782))))
   bB       2.414+(((-2.99257+(-3.10022/sqrt(x)))*exp(-(pow(x,0.401639)/2.4884)))-(1.49647*exp(-(pow(x,-0.848485)/0.0591164))))
   bE       -2.24814+(0.0726289*(x-24.8456)*exp(-(x*0.0968119)))+((3.15142+(3.76944/sqrt(x)))*exp(-(pow(x,-0.609985)/1.06815)))
   bEtaBEH  0.114298+(((0.260535+(-0.76894/sqrt(x)))*exp(-(pow(x,-19.212)/0.690161)))-(0.454889*exp(-(pow(x,-0.44035)/0.149286))))
   bEtaBH   -26.3294+(((26.5531+(19.5048/sqrt(x)))*exp(-(pow(x,-0.435307)/1.6943)))-(0.116759*exp(-(pow(x,-0.7014)/0.0158723))))
   bEtaEEH  -244.815+(((244.887+(13.679/sqrt(x)))*exp(-(pow(x,-0.573462)/13.778)))-(0.143508*exp(-(pow(x,-1.62602)/0.00139485))))
   bEtaEH   0.00907483+(((62.9639+(-12.057/sqrt(x)))*exp(-(pow(x,-0.678145)/0.0878058)))-(62.8559*exp(-(pow(x,-0.675762)/0.0854849))))
   cB       10.7719+(((6.36096+(-23.8131/sqrt(x)))*exp(-(pow(x,0.0447024)/1.77669)))-(12.6614*exp(-(pow(x,-0.636043)/0.722518))))
   cE       1.63161+(((6.36717+(-33.0955/sqrt(x)))*exp(-(pow(x,0.0809049)/0.501949)))-(0.856495*exp(-(pow(x,-1.41804)/0.0255776))))
   cEtaBEH  1*(pow((x-0),2))+0
   cEtaBH   1*(pow((x-0),2))+0
   cEtaEEH  0*(pow((x-0),0))+0
   cEtaEH   0*(pow((x-0),0))+0.05
   dEtaEEH  1*(pow((x-1.5),2))+0.6
   dEtaEH   1*(pow((x-1.5),4))+-1.1

-- the energy functions against t [GeV] (a: ECAL, b: HCAL with ECAL, c: HCAL alone)
       t    aBarrel  bBarrel  cBarrel |  aEndcap  bEndcap  cEndcap
     1.0    -5.946   -1.663   -2.341 |  -12.727   -1.106   -2.014
     1.5    -2.860   -1.028   -0.949 |   -7.101   -0.716   -1.004
     2.0    -1.305   -0.635   -0.287 |   -4.140   -0.465   -0.440
     2.5    -0.392   -0.358    0.086 |   -2.357   -0.281   -0.073
     3.0     0.195   -0.148    0.319 |   -1.192   -0.135    0.187
     4.0     0.881    0.153    0.587 |    0.191    0.093    0.532
     5.0     1.250    0.360    0.729 |    0.943    0.270    0.744
     7.0     1.600    0.625    0.869 |    1.671    0.533    0.963
    10.0     1.780    0.836    0.951 |    2.054    0.794    1.067
    15.0     1.830    0.989    0.996 |    2.184    1.032    1.080
    20.0     1.805    1.052    1.011 |    2.159    1.137    1.060
    30.0     1.727    1.095    1.018 |    2.042    1.186    1.030
    50.0     1.599    1.106    1.017 |    1.845    1.147    1.006
   100.0     1.437    1.092    1.006 |    1.598    1.087    0.992
   200.0     1.318    1.065    0.991 |    1.416    1.046    0.982
   500.0     1.236    1.018    0.962 |    1.260    1.002    0.961
   cBarrel < -0.25 (the protection: no calibration) up to t = 2.04 GeV
   cEndcap < -0.25 (the protection: no calibration) up to t = 2.23 GeV
   aBarrel < -0.25 (the protection: no calibration) up to t = 2.60 GeV
   aEndcap < -0.25 (the protection: no calibration) up to t = 3.61 GeV

-- a hadron seen by the HCAL alone (a neutral hadron: t = its raw energy)
     raw E   |eta| 0.5   |eta| 1.2   |eta| 1.6   |eta| 2.0   |eta| 2.7
       1.0        1.00        1.00        1.00        1.00        1.00
       1.5        1.50        1.50        1.50        1.50        1.50
       2.0        2.00        2.00        2.00        2.00        2.00
       2.5        2.61        2.58        2.44        2.44        2.44
       3.0        3.30        3.22        2.88        2.88        2.89
       5.0        6.23        6.26        6.28        6.28        6.51
      10.0       12.07       12.27       13.98       13.98       15.18
      20.0       22.63       22.78       24.94       24.94       27.64
      50.0       53.54       53.04       54.24       54.24       59.31
     100.0      104.20      102.51      103.21      103.21      109.70

-- a hadron with ECAL and HCAL energy, equal raw shares (t = e + h)
   raw e + h   |eta| 0.5 (e, h)        |eta| 2.0 (e, h)
         2.0     2.00 ( 1.00,  1.00)      2.00 ( 1.00,  1.00)
         5.0     7.49 ( 4.09,  3.40)      6.03 ( 3.01,  3.03)
        10.0    16.63 ( 9.95,  6.68)     18.10 (11.56,  6.53)
        20.0    32.01 (18.98, 13.02)     37.88 (23.48, 14.40)
        50.0    71.47 (41.31, 30.16)     80.84 (48.56, 32.28)

-- the two blocks of the b jet of chapter 21 (inputs: pfcands_21_PFCand.txt and chapter 20)
   block 148: 5 tracks, 2 ECAL clusters, 1 HCAL cluster: t 52.56, raw ECAL 3.39, raw HCAL 36.77, eta -1.5923 -> ECAL 7.42, HCAL 46.16, sum 53.58
     endcap a 1.826 b 1.141 at t 52.56; eta corrections E 1.037 H 1.040
   block 4242: 2 tracks, 1 HCAL cluster: t 28.37, raw ECAL 0.00, raw HCAL 29.11, eta -1.5234 -> ECAL 0.00, HCAL 33.91, sum 33.91
     endcap a 1.000 c 1.032 at t 29.11; eta corrections E 1.000 H 1.046

-- the neutral hadrons of the event from an HCAL cluster without a track: the job against this code
   eta   1.234 raw ECAL  0.00 HCAL  2.568 HO 0.000 -> job   2.640, this code   2.640 | barrel a 1.000 c 0.124 at t 2.57; eta corrections E 0.388 H 0.443
   eta  -1.134 raw ECAL  0.00 HCAL  1.887 HO 0.265 -> job   2.554, this code   2.556 | barrel a 1.000 c -0.153 at t 2.15; eta corrections E -0.253 H -0.170
   eta  -1.270 raw ECAL  0.00 HCAL  2.336 HO 0.000 -> job   2.495, this code   2.495 | barrel a 1.000 c -0.017 at t 2.34; eta corrections E 0.048 H 0.128
   eta   1.575 raw ECAL  0.00 HCAL  2.099 HO 0.000 -> job   2.099, this code   2.099 | endcap a 1.000 c -0.355 at t 2.10 (< -0.25: the protection, unchanged)
   eta  -0.666 raw ECAL  0.00 HCAL  4.355 HO 0.000 -> job   5.348, this code   5.348 | barrel a 1.000 c 0.646 at t 4.35; eta corrections E 1.011 H 1.012
   eta  -1.583 raw ECAL  0.00 HCAL  2.426 HO 0.000 -> job   2.421, this code   2.421 | endcap a 1.000 c -0.119 at t 2.43; eta corrections E 1.000 H 0.274
   eta  -1.333 raw ECAL  0.00 HCAL  5.384 HO 0.000 -> job   6.796, this code   6.797 | barrel a 1.000 c 0.766 at t 5.38; eta corrections E 1.047 H 1.041
   eta  -1.757 raw ECAL  0.00 HCAL  2.190 HO 0.000 -> job   2.190, this code   2.190 | endcap a 1.000 c -0.283 at t 2.19 (< -0.25: the protection, unchanged)
   eta  -1.578 raw ECAL  0.00 HCAL  1.124 HO 0.000 -> job   1.124, this code   1.124 | endcap a 1.000 c -1.694 at t 1.12 (< -0.25: the protection, unchanged)
   eta  -1.011 raw ECAL  0.00 HCAL  0.715 HO 0.000 -> job   0.715, this code   0.715 | t < 1 GeV: unchanged
   eta  -1.184 raw ECAL  0.00 HCAL  1.670 HO 0.000 -> job   1.670, this code   1.670 | barrel a 1.000 c -0.675 at t 1.67 (< -0.25: the protection, unchanged)
   eta  -1.097 raw ECAL  0.00 HCAL  1.337 HO 0.000 -> job   1.337, this code   1.337 | barrel a 1.000 c -1.283 at t 1.34 (< -0.25: the protection, unchanged)
   eta  -1.088 raw ECAL  0.00 HCAL  4.341 HO 0.000 -> job   5.318, this code   5.318 | barrel a 1.000 c 0.644 at t 4.34; eta corrections E 1.006 H 1.007
   eta  -1.097 raw ECAL  0.00 HCAL  1.124 HO 0.000 -> job   1.124, this code   1.124 | barrel a 1.000 c -1.874 at t 1.12 (< -0.25: the protection, unchanged)
   eta   0.814 raw ECAL  0.00 HCAL  1.042 HO 0.000 -> job   1.042, this code   1.042 | barrel a 1.000 c -2.172 at t 1.04 (< -0.25: the protection, unchanged)
   eta  -1.357 raw ECAL  0.00 HCAL  1.771 HO 0.000 -> job   1.771, this code   1.771 | barrel a 1.000 c -0.539 at t 1.77 (< -0.25: the protection, unchanged)
   eta   0.289 raw ECAL  0.00 HCAL  1.714 HO 0.000 -> job   1.714, this code   1.714 | barrel a 1.000 c -0.614 at t 1.71 (< -0.25: the protection, unchanged)
   eta  -1.662 raw ECAL  0.00 HCAL  2.155 HO 0.000 -> job   2.155, this code   2.155 | endcap a 1.000 c -0.311 at t 2.15 (< -0.25: the protection, unchanged)
   eta   1.603 raw ECAL  0.00 HCAL  1.522 HO 0.000 -> job   1.522, this code   1.522 | endcap a 1.000 c -0.973 at t 1.52 (< -0.25: the protection, unchanged)
   eta   1.689 raw ECAL  0.00 HCAL  0.552 HO 0.000 -> job   0.552, this code   0.552 | t < 1 GeV: unchanged
   eta  -1.159 raw ECAL  0.00 HCAL  1.511 HO 0.000 -> job   1.511, this code   1.511 | barrel a 1.000 c -0.928 at t 1.51 (< -0.25: the protection, unchanged)
   eta   0.641 raw ECAL  0.00 HCAL  0.920 HO 0.000 -> job   0.920, this code   0.920 | t < 1 GeV: unchanged
   eta   1.602 raw ECAL  0.00 HCAL  0.897 HO 0.000 -> job   0.897, this code   0.897 | t < 1 GeV: unchanged
   eta   0.141 raw ECAL  0.00 HCAL  2.866 HO 0.000 -> job   3.107, this code   3.107 | barrel a 1.000 c 0.266 at t 2.87; eta corrections E 0.796 H 0.796
   eta   0.638 raw ECAL  0.00 HCAL  1.526 HO 0.000 -> job   1.526, this code   1.526 | barrel a 1.000 c -0.902 at t 1.53 (< -0.25: the protection, unchanged)
   eta  -0.752 raw ECAL  0.00 HCAL  1.395 HO 0.000 -> job   1.395, this code   1.395 | barrel a 1.000 c -1.153 at t 1.40 (< -0.25: the protection, unchanged)
   eta   0.375 raw ECAL  0.00 HCAL  1.357 HO 0.000 -> job   1.357, this code   1.357 | barrel a 1.000 c -1.236 at t 1.36 (< -0.25: the protection, unchanged)
   eta  -1.994 raw ECAL  0.00 HCAL  1.581 HO 0.000 -> job   1.581, this code   1.581 | endcap a 1.000 c -0.893 at t 1.58 (< -0.25: the protection, unchanged)
   28 neutral hadrons, 0 differ by more than 0.01 GeV (largest difference 0.0016 GeV)
```

```
global tag 150X_mcRun3_2025_realistic_v1, tag PFCalibration_Run3_2024_offline_v1, payload 6515b419c286290aa372774a8ee2f63a330851b0
[2026-12-12 09:48:49,654] INFO: Connecting to pro [frontier://PromptProd/cms_conditions]
[2026-12-12 09:48:49,745] INFO: Found payload of type PerformancePayloadFromTFormula
[2026-12-12 09:48:49,975] INFO: XML converter for payload class PerformancePayloadFromTFormula found in the built-in library.
```

### 4.4 The parameters (`params_21_PFCand.txt`)

| module | parameter | value |
|---|---|---|
| `particleFlowTmp` (`PFProducer`) | `nsigma_TRACK`, `pt_Error`, `factors_45`, `dptRel_DispVtx` | 1, 1 GeV, (10, 100), 10 % |
| | `rejectTracks_Bad`, `rejectTracks_Step45` | True, True |
| | `pf_nsigma_ECAL`, `pf_nsigma_HCAL`, `pf_nsigma_HFEM`, `pf_nsigma_HFHAD` | 0, 1, 1, 1 |
| | `useCalibrationsFromDB`, `calibrationsLabel` | True, '' (the payload of `PFCalibrationRcd`) |
| | `calibHF_use`, `calibHF_eta_step`, `calibHF_a_EMonly` ... | False; the coefficients all 1 |
| | `resolHF_square` | 7.834401, 0.012996, 0 (2.799^2, 0.114^2, 0) |
| | `postHFCleaning`, `postMuonCleaning` | False, True |
| | `useHO`, `useEGammaFilters`, `useProtectionsForJetMET`, `useVerticesForNeutral` | True, True, True, True |
| | `muon_HCAL`, `muon_ECAL`, `muon_HO` | (3, 3), (0.5, 0.5), (0.9, 0.9) GeV: the expected energy of a muon and its width |
| | `muons`, `PFEGammaCandidates`, `vertexCollection` | `muons1stStep`, `particleFlowEGamma`, `offlinePrimaryVertices` |
| `PFEGammaFiltersParameters` | `electron_iso_pt`, `useEBModelInGap`, `useElePFidDnn`, `usePhotonPFidDnn` | 10 GeV, True, True, True |
| | electron signal thresholds: high pT barrel, endcap; low pT; |eta| 2.5-2.65, beyond | 0.068, 0.056; 0.075; 0.113604, 0.118044 |
| | electron background thresholds (the same order) | 0.8, 0.75; 0.75; 0.7, 0.85 |
| | `photon_MinEt`, photon thresholds barrel, endcap | 10 GeV, 0.22, 0.35 |
| `particleFlow` (`PFLinker`) | `PFCandidate`, `GsfElectrons`, `Photons`, `Muons` | `particleFlowTmp`, `gedGsfElectrons`, `gedPhotons`, `muons` |

The full effective configuration of the five modules, as the job ran them, is in
`test/21_PFCand/out/params_21_PFCand.txt`.

The C++ behind the parameters (`R` = `$CMSSW_RELEASE_BASE/src`, `P` = `R/RecoParticleFlow`):
`P/PFProducer/src/PFAlgo.cc`: `createCandidatesHCAL` from line 1700 (the muons at line 1848: a muon takes at most
`muon_HCAL[0] + muon_HCAL[1]` of the HCAL energy; the calibration of the linked clusters, line 2137; the bad tracks,
`rejectTracks_Bad`, line 2297, removed while `pT error > pt_Error` and the momenta stay above the calorimeter; the
step-4/5 tracks, `rejectTracks_Step45`, line 2361; compatible, line 2466, weighted average if max dp/p > 0.1, line 2483;
the neutral excess, line 2538, its split into photon and neutral hadron, line 2616, a neutral hadron only above 1 GeV,
line 2659); `createCandidatesHCALUnlinked`, line 2827 (the calibration with t = -1, line 3001; HF skipped, lines
2997-3002); `createCandidatesECAL`, line 3026 (a photon with the corrected energy, line 3057);
`neutralHadronEnergyResolution`, line 3375 (barrel sqrt(1.02^2/E + 0.065^2), endcap sqrt(1.20^2/E + 0.028^2));
`nSigmaHCAL`, line 3385 (`pf_nsigma_HCAL` x (1 + exp(-E/100)), `nSigmaEConstHCAL` = 100 in `P/PFProducer/interface/PFAlgo.h`,
line 342); `postCleaning`, line 3507 (the HF cleaning, off). `P/PFTracking/src/PFTrackAlgoTools.cc`: `errorScale`
lines 86-111 (`factors_45`: pixelLessStep x 10, tobTecStep x 100), `step5` line 232 (tobTecStep, pixelLessStep).
`P/PFClusterTools/src/PFEnergyCalibration.cc` lines 195-296 (`energyEmHad`). `P/PFProducer/src/PFEGammaFilters.cc`
lines 15-16 (the barrel limit 1.566 with the gap, 1.485 without) and 160-200 (the electron selection).

### 4.5 The pages

| figure | file | what |
|---|---|---|
| 21.2 | `cand_21_PFCand_types_run1_event1.png` | 21.3.1: the candidates of the event in eta-phi, by kind |
| 21.3 | `cand_21_PFCand_balance_run1_event1.png` | 21.3.2: the blocks with tracks and an HCAL cluster: momenta against calibrated energy |
| 21.4 | `cand_21_PFCand_calib_run1_event1.png` | 21.3.3: calibrated / raw energy of the payload, the neutral hadrons without a track, the blocks 148 and 4242 |
| 21.5 | `cand_21_PFCand_bjet_run1_event1.png` | 21.3.4: the b jet: PF candidates and the stable particles of the signal |
| 21.6 | `cand_21_PFCand_hf_run1_event1.png` | 21.3.5: the bbar jet in the HF |
| 21.7 | `cand_21_PFCand_etaphi_run1_event1.png` | ledger: the pT of the candidates against eta, stacked by kind |

### 4.6 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 21.5 come from `pfcands_21_PFCand.txt` (section 1: the b jet at |eta| > 1.48,
20 of 25 charged hadrons, 9 of 12 photons, the electron, 81.3 of 87.6 GeV; the scalar sum of pT, 2893.4 GeV; section
5: the 26 neutral hadrons of the barrel, 87.1 GeV; section 2: the signal score 0.928 of the electron of the b jet).
The Phase-2 payload is evaluated with the same code as ours:

```
conddb --nocolors dump 148f185229cd6fd81e9261fb57776478bbe7cb14 > pfcalib_phase2.xml   # PFCalibration_Run3_mc_offline
python3 $J/test/21_PFCand/calibFunctions_21_PFCand.py pfcalib_phase2.xml   # HCAL alone, |eta| 0.5: 10, 50, 100 GeV -> 11.41, 50.14, 96.78
```

The configurations compared (no cmsRun job; `process.dumpPython()` of every module of each configuration, after all
the era modifiers, written by `dumpmods.py`; a module is counted only if it is reachable from the schedule,
checked with `insched.py`):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:p2.root --python_filename p2_recopat_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --fileout file:r3.root --python_filename r3_recopat_cfg.py --no_exec
conddb list 150X_mcRun4_realistic_v1 | grep -i PFCalib
conddb list 150X_mcRun3_2025_realistic_v1 | grep -i PFCalib
conddb list PFCalibration_Run3_mc_offline ; conddb list PFCalibration_Run3_2024_offline_v1
conddb dump 148f185229cd6fd81e9261fb57776478bbe7cb14   # PFCalibration_Run3_mc_offline (Phase-2)
conddb dump 6515b419c286290aa372774a8ee2f63a330851b0   # PFCalibration_Run3_2024_offline_v1 (2025)
python3 $J/test/21_PFCand/calibFunctions_21_PFCand.py dump_p2.xml   # and dump_r3.xml: energyEmHad with each payload
```

The 2025 job of the book (`test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py`) has the same `dumpPython()` as the 2025
cmsDriver configuration for `particleFlowTmp`, `particleFlow`, `particleFlowEGamma`, `gedGsfElectronsTmp`,
`gedGsfElectrons`, `gedPhotonsTmp`, `gedPhotons` and `particleFlowBlock` (global tag `150X_mcRun3_2025_realistic_v1`).

The result of the comparison (Phase-2 against 2025):

```
particleFlowTmp      DIFF  Phase-2: PFCandidateListMerger, src = particleFlowTmpBarrel, pfTICL; 2025: PFProducer
particleFlowTmpBarrel      Phase-2 only (scheduled); its dumpPython() = 2025 particleFlowTmp except
                           vetoEndcap = True (2025 False): 1 line of 181
pfTICL                     Phase-2 only (scheduled): PFTICLProducer, ticlCandidateSrc = ticlTrackstersMerge,
                           energyFromRegression = True, isTICLv5 = False, useMTDTiming = True,
                           timingQualityThreshold = 0.5, useTimingAverage = False, trackTime* = tofPID / mtdTrackQualityMVA,
                           pfMuonAlgoParameters identical to PFMuonAlgoParameters of the 2025 particleFlowTmp
particleFlow         DIFF  forceElectronsInHGCAL = True (Phase-2) / False (2025); the rest identical
particleFlowEGamma SAME; gedGsfElectronCores SAME; gedGsfElectronsTmp SAME; gedGsfElectronValueMapsTmp SAME;
gedGsfElectrons SAME; gedPhotonCore SAME; gedPhotonsTmp SAME; gedPhotons SAME; particleFlowTmpPtrs SAME;
particleFlowPtrs SAME; muons1stStep SAME; mvaElectrons SAME
particleFlowBlock    DIFF  (chapter 20) track importers with vetoEndcap = True, vetoMode = 2, vetoSrc = pfTICL;
                           + TrackTimingImporter (tofPID:t0, sigmat0, mtdTrackQualityMVA > 0.5); + TRACK:HFEM,
                           TRACK:HFHAD links; the SuperClusterImporter identical (source_eb ECAL barrel,
                           source_ee ECAL endcap with preshower)
ecalDrivenGsfElectronCoresHGC (hgcalOnly = True), ecalDrivenGsfElectronsHGC (EleDNNPFid enabled = False),
photonCoreHGC (scIslandEndcapProducer = particleFlowSuperClusterHGCal), photonsHGC: Phase-2 only, scheduled
PFCalibrationRcd: Phase-2 PFCalibration_Run3_mc_offline (inserted 2021-11-29 15:57:57, payload 148f1852...),
                  label HLT: PFCalibration_Run3Summer21_MC_hlt (2022-07-26)
                  2025 PFCalibration_Run3_2024_offline_v1 (inserted 2024-03-07 16:10:47, payload 6515b419...),
                  label HLT: PFCalibration_Run3_2024_online_v1 (2024-03-07)
  both PerformancePayloadFromTFormula, XML converter built in; 20 formulas each, variable 2 (JetEt), limits 0-1000;
  result codes 3001..3024 (PerformanceResult.h lines 41-65); the 20 formulas differ between the two payloads;
  the four eta shapes PFfcEta_BARRELH (3019) and PFfcEta_BARRELEH (3020) are x^2 in both.
  tag descriptions (conddb search): "New Tag" for both.
energyEmHad, HCAL-only neutral hadron, |eta| = 0.5, raw -> calibrated (calibFunctions_21_PFCand.py; the line
  "defaults" evaluates the hard-coded functions of PFEnergyCalibration.cc lines 16-152 with the same code):
  Phase-2 payload  10 -> 11.41, 20 -> 21.51, 50 -> 50.14, 100 -> 96.78 GeV
  2025 payload     10 -> 12.07, 20 -> 22.63, 50 -> 53.54, 100 -> 104.20 GeV   (Phase-2/2025 = 0.945, 0.951, 0.936, 0.929)
  defaults (C++)   10 -> 12.29, 20 -> 22.52, 50 -> 51.43, 100 -> 98.37 GeV
  at |eta| = 1.2:  Phase-2 10 -> 11.54, 50 -> 49.51; 2025 10 -> 12.27, 50 -> 53.04
energyEmHad, ECAL+HCAL neutral hadron, e = h, |eta| = 0.5, raw e+h -> calibrated e+h:
  Phase-2 5 -> 6.99, 10 -> 17.00, 20 -> 32.59, 50 -> 71.15; 2025 5 -> 7.49, 10 -> 16.63, 20 -> 32.01, 50 -> 71.47
  (Phase-2/2025 = 0.933, 1.022, 1.018, 0.996)
HF track-HF excess threshold for 50 GeV of tracks: sigma = sqrt(7.834401/50 + 0.012996) * 50 = 20.6 GeV,
  nsigma = 1 * (1 + exp(-50/100)) = 1.61, nsigma*sigma = 33.1 GeV (plus the track errors in quadrature).
e/gamma DNN files (resolved in CMSSW_SEARCH_PATH): .../external/el9_amd64_gcc12/data/RecoEgamma/... ->
  data-RecoEgamma-ElectronIdentification/V01-14-00 and data-RecoEgamma-PhotonIdentification/V01-08-00;
  scaler files list the inputs (Run3Summer21_120X/lowpT/lowpT_scaler.txt: 26 inputs incl. dr03TkSumPt,
  ecalPFClusterIso, hcalPFClusterIso; Photon Run3Summer21_120X/EB/barrel_scaler.txt: 9 inputs incl.
  trkSumPtHollowConeDR03, EcalPFClusterIso, HcalPFClusterIso)
```

The claims of section 21.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its global tag: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5);
  `_globaltag.txt` of the two dumps (`150X_mcRun4_realistic_v1`, `150X_mcRun3_2025_realistic_v1`).
- The merger, the barrel producer, pfTICL: the comparison above; `R/RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py`
  lines 47-56 (merger), 57-62 (`vetoEndcap = True` and its comment), 80-83 (task); `R/RecoParticleFlow/PFProducer/plugins/PFProducer.cc`
  lines 128-130, 239-246 (vetoes from `pfTICL` given to PFMuonAlgo), 331-333 (`vetoes` default `pfTICL`);
  `R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc` lines 734-742 (vetoed tracks in `addMissingMuons`);
  `R/RecoHGCal/TICL/plugins/PFTICLProducer.cc` lines 101, 137 (four-momentum copied), 116-135 (type from the PDG code);
  `R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` lines 620-621 (`track_min_eta` 1.48, `track_max_eta` 3);
  `R/RecoHGCal/TICL/plugins/LinkingAlgoByDirectionGeometric.cc` line 572 (`cutTk`, not quoted in the text);
  the thresholds of the 2025 `particleFlowTmp` dump (`nsigma_TRACK = 1`, `pf_nsigma_ECAL = 0`, `pf_nsigma_HCAL = 1`);
  the electron of the b jet at eta = -1.431: chapter 18, section 18.5.
- PFLinker: `R/RecoParticleFlow/PFProducer/python/pfLinker_cff.py` lines 11-12; `R/RecoParticleFlow/PFProducer/plugins/PFLinker.cc`
  lines 75 (comment "Put Electrons within HGCAL coming from SimPFProducer"), 193-202 (forced in without GsfElectron).
- The hadron calibration: `PFProducer.cc` lines 183-187, 219-227, 422-423; `R/RecoParticleFlow/PFClusterTools/src/PFEnergyCalibration.cc`
  lines 16-152 (defaults, comment line 17), 195-295 (`energyEmHad`), 208 (`absEta < 1.48`), 239-283 (endcap branch,
  `dEta = |absEta - 1.5|`, switch at 2.5 on lines 260 and 269), 298-307 (DB function or default); 
  `R/RecoParticleFlow/PFClusterTools/interface/PFEnergyCalibration.h` lines 65, 160-161 (`threshE = 3.5`, `threshH = 2.5`);
  `R/RecoParticleFlow/PFProducer/src/PFAlgo.cc` lines 2997-3002 (HF clusters not calibrated);
  the payloads, dates and evaluated values above; the Phase-2 HCAL barrel thresholds: chapter 19, section 19.5.
- The e/gamma networks: `R/RecoParticleFlow/PFProducer/python/particleFlow_cff.py` lines 13-34 (thresholds), 44-49
  (`run3_common`, "Activate Egamma PFID with DNN for Run3"); `R/RecoEgamma/EgammaElectronProducers/python/gedGsfElectrons_cfi.py`
  lines 23-41 (model files), 57-61 (`run3_common`); `R/RecoEgamma/EgammaPhotonProducers/python/gedPhotonSequence_cff.py`
  lines 17-24, 58-62; `R/Configuration/Eras/python/Era_Phase2_cff.py` line 23 (`Run3_noMkFit.copyAndExclude(...)`, so
  `run3_common` stays; the effective dumps have `enabled = True`, `useElePFidDnn = True`, `usePhotonPFidDnn = True` in both);
  `R/RecoEgamma/ElectronIdentification/src/ElectronDNNEstimator.cc` lines 64-70, 115-121;
  `R/RecoEgamma/PhotonIdentification/src/PhotonDNNEstimator.cc` lines 35-41, 52-58;
  `R/RecoParticleFlow/PFProducer/src/PFEGammaFilters.cc` lines 121-131 (photon DNN), 182-203 (electron DNN, the TODO
  on lines 202-203); `PFAlgo.cc` `egammaFilters` (elements locked only for accepted candidates);
  the 12.5 GeV electron of the b jet is a PF electron of `particleFlow` (event facts of the chapter), so it passed
  `passElectronSelection` (pT > 10 GeV: the high-pT barrel model, thresholds 0.068 / 0.8).
- Barrel-only e/gamma and the HGCAL collections: the `SuperClusterImporter` of the two `particleFlowBlock` dumps;
  `R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py` lines 22-31 (no `EcalEndcap`, no `EcalPreshower`);
  `R/RecoEgamma/EgammaElectronProducers/python/gsfElectrons_cfi.py` lines 31-38;
  `R/RecoEgamma/EgammaElectronProducers/python/ecalDrivenGsfElectronCoresHGC_cff.py` lines 3-7;
  `R/RecoEgamma/EgammaPhotonProducers/python/photons_cfi.py` lines 141-143; `photonCore_cfi.py` lines 20-25;
  `PFLinker` reads `gedGsfElectrons` and `gedPhotons` only (dump).
- The HF: `PFProducer.cc` lines 426-446 (`postHFCleaning = False` and its parameters, identical), 454-458 (`calibHF_use`,
  coefficients 1), 461-463 (`resolHF_square`, comment "EPJC 53(2008)139"); `PFAlgo.cc` lines 1282-1606 (blocks with
  tracks), 1548 (charged hadrons), 1483-1494 (excess), 1609 ("traditional PF HF candidate creation"), 3392-3402
  (`hfEnergyResolution`), 3409-3412 (`nSigmaHFHAD`); `R/RecoParticleFlow/PFProducer/interface/PFAlgo.h` line 344
  (`nSigmaEConstHFHAD = 100`); the track-HF links: `particleFlowBlock_cfi.py` lines 41-65 and chapter 19, section 19.5;
  tracks up to |eta| = 4.1: chapter 16, section 16.5; the HF numbers of the event: the event facts of the chapter
  (106 HF EM 1316 GeV + 693 HF HAD 39506 GeV = 40822 GeV = 89.2 % of 45764 GeV).
- The time: `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 80-105 (`phase2_timing_layer`
  importer), 88-90 (no time for GSF tracks); `R/RecoParticleFlow/PFProducer/plugins/importers/TrackTimingImporter.cc`
  lines 58-90; `PFAlgo.cc` lines 3189-3191, 3337; `R/RecoParticleFlow/PFProducer/src/PFEGammaAlgo.cc` lines 1554-1565;
  `PFTICLProducer.cc` lines 169-201 (line 195: "Ignore HGCal timing until it will be TOF corrected"); the time of the
  Phase-2 ECAL clusters: chapter 19, section 19.5; no `TrackTimingImporter` in the 2025 `particleFlowBlock` dump.
- The muon cleaning: `PFMuonAlgo.cc` lines 620-631 (`sumetPU_ = 0.0` on line 622; no other assignment of `sumetPU_`
  in the file), 633-722 (`postClean`), 845-897 (`cleanMismeasured`: significance > 4, MET^2 / 4, fraction 0.8),
  899-922 (`tracksWithBetterMET`: significance > 3, MET^2 / 4, fraction 0.5), 966-968 (`max(2, 2000/...)`),
  1043-1064 (defaults, `minPtForPostCleaning = 20`); `PFAlgo.cc` lines 209-215 (post-cleaning on the producer's own list);
  `PFTICLProducer.cc` lines 52-53 (`postMuonCleaning = false`).
- Not verified, and not claimed: what Phase-2 would do to our event (no Phase-2 job was run: the text says "would" and
  "could"); the samples the PF calibration payloads were fitted on (only their names and insertion dates are known; the
  tag descriptions are empty); the training samples and pileup of the e/gamma networks beyond the names of their
  directories; the pseudorapidity reach of the Phase-2 timing layer; whether the barrel PF of Phase-2 meets clusters
  beyond |eta| = 1.48 in practice. Placeholders for the main author: the number of b-jet candidates with |eta| > 1.48,
  the neutral hadrons with |eta| < 1.48, the scalar sum of pT of the 2667 candidates.

The per-module dumps (`p2mods/`, `r3mods/`: one file per module label) and the helper scripts named above were made in a scratch directory and are not kept: `python3 test/common/recoParams.py <cfg> <module>...` on the two configurations of the cmsDriver.py commands gives the same dumps.
