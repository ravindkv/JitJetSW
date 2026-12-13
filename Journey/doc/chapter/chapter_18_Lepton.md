# [E0] Chapter 18, Lepton: technical companion

The muons (segments, standalone, global and tracker muons) and the electron candidates (ECAL superclusters, electron
seeds, GSF tracks, conversions), compared with the truth: the tracking particles of all crossings and the Geant4 record
of the signal. ONE sample, the mixed event (Rule H of the Constitution). A reconstruction-step chapter (Rule L1: the
layout of a checkpoint chapter for a stage that neither changes the energy nor decides whether the event is kept).
Script: `test/18_Lepton/run_18_Lepton.sh`; everything it produces goes to `test/18_Lepton/out/`. Every number of
`doc/chapter/chapter_18_Lepton.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`; the cell dump of chapter 15, `test/15_CaloHit/out/dump_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The muons are the parts `muonrecoComplete` and `muonIdProducerSequence` of `reconstruction_step`, the
electron candidates `egammaGlobalReco` and `electronGsfTracking` (`RecoEgamma/Configuration/python/RecoEgamma_cff.py`,
`TrackingTools/GsfTracking/python/GsfElectronTracking_cff.py`). The products below are in `FEVTDEBUGHLT`; the Geant4
products of the signal (`g4SimHits` of the process `SIMFULL`: `SimTrack`, `SimVertex`, `PCaloHit` `EcalHitsEB`,
`EcalHitsEE`, the tracker `PSimHit`s) are carried from the SIM file of chapter 10 by the same event content.

| product | what | step |
|---|---|---|
| `dt4DSegments`, `cscSegments`, `gemRecHits`, `rpcRecHits`, `gemSegments` | the segments and hits of the muon chambers | 1 |
| `standAloneMuons`, `standAloneMuons:UpdatedAtVtx` | the standalone muons (`reco::Track`) | 1 |
| `globalMuons` (`reco::Track`, `reco::MuonTrackLinks`) | the global muons and their links | 2 |
| `muons1stStep`, `muons` (`reco::Muon`) | the muons (global, tracker, standalone); `muons` with the PF flag, the identification bits, the time | 2 |
| `muonSimClassifier` (`edm::ValueMap<reco::MuonSimInfo>`, RECOSIM) | the truth of each muon, from its hits | 2 |
| `particleFlowSuperClusterECAL:particleFlowSuperClusterECALBarrel`, `:particleFlowSuperClusterECALEndcapWithPreshower` | the superclusters | 3 |
| `ecalDrivenElectronSeeds`, `trackerDrivenElectronSeeds:SeedsForGsf`, `electronMergedSeeds` (`reco::ElectronSeed`) | the seeds | 3 |
| `electronGsfTracks` (`reco::GsfTrack`) | the GSF tracks | 4 |
| `allConversions`, `conversions` (`reco::Conversion`) | the conversions (`conversions` is made with the photons, after particle flow: empty here) | 4 |
| `gedGsfElectrons`, `lowPtGsfElectrons` (`reco::GsfElectron`) | the electrons of particle flow (chapter 21) and of the low-pt reconstruction | 4 (aside) |
| `mix:MergedTrackTruth` (`TrackingParticle`) | the truth of all crossings -12..+3 | all |

The PF ECAL clusters (`particleFlowClusterECAL`) that the superclusters and the tracker-driven seeds use are explained
in chapter 19; in the job they are made before the superclusters.

## 2. The cmsRun on the python config

Only the dump (section 3). No job re-runs a module of this chapter.

## 3. The analyzer configs

```
cd $J/test/18_Lepton/out
cmsRun ../../common/recoDump_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  outputFile=dump_18_Lepton.root globalTag=auto:phase1_2025_realistic era=Run3_2025 eventsToProcess=1:1:1 \
  doTracks=1 doMuons=1
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py dt4DSegments cscSegments \
  standAloneMuons globalMuons muons1stStep muons particleFlowSuperClusterECAL ecalDrivenElectronSeeds \
  trackerDrivenElectronSeeds electronMergedSeeds electronCkfTrackCandidates electronGsfTracks allConversions \
  muonSimClassifier > params_18_Lepton.txt
python3 ../leptons_18_Lepton.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_18_Lepton.root \
  ../../15_CaloHit/out/dump_15_CaloHit.root ledger_18_Lepton.txt > leptons_18_Lepton.txt
python3 ../leptonPages_18_Lepton.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_18_Lepton.root \
  ../../15_CaloHit/out/dump_15_CaloHit.root lepton_18_Lepton.pdf "<label>" > lepton_18_Lepton.log
```

- `recoDump_cfg.py` (`plugins/RecoDump.cc`): `doTracks` gives the trees `trk` (each track of `generalTracks` with its
  TrackingParticle, `quickTrackAssociatorByHits`) and `tp` (the charged TrackingParticles of crossing 0); `doMuons` the
  tree `mu`: one entry per DT segment (`kind` 1), CSC segment (2), GEM hit (3), RPC hit (4), with `detid`, `station`,
  `dim` (the number of hits of a segment) and the global position `x`, `y`, `z`.
- `leptons_18_Lepton.py` (FWLite, `test/common/recoCommon.py`):
  - the muons of the truth: the TrackingParticles with `|pdgId| = 13` of all crossings; "reach the chambers" means
    `numberOfHits() > numberOfTrackerHits()`; the mother is the `pdgId` of the source track of the parent vertex;
  - the muons: the truth of the tracker half is the TrackingParticle of `generalTracks[innerTrack().key()]` (tree `trk`),
    the truth of the chamber half is `muonSimClassifier` (`primaryClass`, `tpBX`, `tpEvent`, `motherPdgId`, `vertex`);
    the identification bits are read with `(muon.selectors() >> bit) & 1` (PyROOT takes `passed(Selector)` for
    `passed(uint64_t)` and would read the bit index as a mask); the time is `time().timeAtIpInOut`;
  - `H/E` of a supercluster is recomputed as `ElectronHcalHelper` with `hOverEConeSize = 0.15` does: the energy of the
    `hbhereco` rec-hits above the particle-flow noise threshold of their cell (`HcalPFCutsRcd`, the `pfnoise` of the
    cell dump of chapter 15; `usePFThresholdsFromDB = True`) within Delta R < 0.15 of the supercluster, divided by its
    energy (`RecoEgamma/EgammaElectronProducers/plugins/ElectronSeedProducer.cc`, lines 191-210);
  - the Geant4 truth of the ECAL (`SimFamily`): the `PCaloHit`s of `g4SimHits:EcalHitsEB`, `EcalHitsEE` (`SIMFULL`,
    the signal only) by `geantTrackId`, each SimTrack followed up its parents to its generator particle
    (`genpartIndex`, `genParticles[genpartIndex - 1]`) and to the electron of the B; the energy of a supercluster's
    crystals is weighted by the fractions of `hitsAndFractions()`;
  - the history of the electron of the B (`brem_chain`): CMS restarts the electron as a new SimTrack at each
    bremsstrahlung whose photon is saved (`processType` 3); the chain follows the most energetic electron daughter;
    a photon "converts" if it has daughters of `processType` 14;
  - the truth of a GSF track: the charged TrackingParticle of crossing 0 of the same charge within Delta R < 0.05; of a
    conversion leg that is a track of `generalTracks`: its TrackingParticle from the tree `trk`.
- `leptonPages_18_Lepton.py` (`test/common/recoDisplay.py`) draws `lepton_18_Lepton.pdf` and the PNGs
  `lepton_18_Lepton_<page>_run1_event1.png`, pages `muon`, `brem`, `ecal`. The tracks and the pieces of the electron are
  drawn as helices in a uniform field of 3.8 T (steps of 0.5 cm); the photons as straight lines to their conversion or
  to the ECAL front (r = 129 cm, |z| = 315.4 cm). The crystals without a rec-hit (no entry in the cell dump) are placed
  from their indices (barrel: 0.0174 per index, the edge of iphi 1 at -10 degrees; endcap: 2.862 cm per index at |z| = 315.4 cm).

## 4. The tables

### 4.1 The ledger (`ledger_18_Lepton.txt`, in full)

```
== ledger_18_Lepton: muons and electrons of the event 1:1:1, the mixed event

-- 1. Energy: nothing added, nothing removed (the leptons are made of the tracks, segments and ECAL clusters
      of chapters 15-17; the energy of the event is that of chapter 15)

-- 2. Found: the leptons of the truth against the reconstructed ones
the electron of the B: pt 4.95 GeV, E 10.95 GeV, eta -1.431 (Delta R 0.20 to the b jet)
   in the tracker: radiates 8.86 GeV (81 %) in 7 photons (5 of them convert); leaves with 1.52 GeV
   track (generalTracks): none; GSF track: none
   in the ECAL crystals (Geant4): 7.39 GeV in 555 crystals (barrel 4.75, endcap 2.64); read out (a rec-hit): 2.31 GeV in 57 crystals; in a supercluster: 2.22 GeV
   that supercluster: 11.31 GeV at eta -1.458, signal 6.66 GeV in its crystals (2.22 of the electron, 4.45 of a photon of 5.2 GeV); H/E 1.35: no ECAL-driven seed
the photon conversion of the b jet: photon 44.3 GeV at r 2.98 cm, e- pt 11.87, e+ pt 5.86
   GSF tracks: 6.62 e+, 12.34 e- (seeds: tracker, tracker)
   allConversions: r 2.95 cm, pair pt 18.96 GeV; r 3.83 cm, pair pt 15.98 GeV
   electrons (gedGsfElectrons, chapter 21): 12.50
all GSF tracks: 11 (of the signal 2, of pileup 6, of no particle 3); electrons: 3 (of the signal 1)
muons of the truth with hits in the muon chambers: 28 (crossing 0: 1, the signal: 0)
reconstructed muons: 6 (global 1, tracker-only 5); their tracker track is a hadron of crossing 0: 6; their muon hits are from a muon of another crossing: 6
   their time in the chambers: -26, -26, +22, +21, -27, +29 ns; their crossing (truth): -1, -1, +1, +1, -1, +1
   particle-flow muons 4, loose 4, medium 2, tight 0
## ledger muons=6 pfmuons=4 signal_muons=0 gsf=11 gsf_signal=2 electrons=3 b_electron_found=0 b_electron_ecal_gev=7.39
```

### 4.2 The numbers of the steps (`leptons_18_Lepton.txt`, in full, and `lepton_18_Lepton.log`)

```
== leptons_18_Lepton: muons and electrons of the event 1:1:1, the mixed event
b jet (generator): pt 117.8 eta -1.589 phi -2.084; bbar jet: pt 115.9 eta -3.746 phi 1.008

-- 0. The leptons of the truth
generator: pdg 11 pt 4.95 eta -1.431 phi -2.210 E 10.95, made at r 0.316 cm z 2.394 cm, from [-521, 5, -2, 2212]; Delta R to the b jet 0.20
simulation (Geant4, the signal, above 2 GeV): pdg 11 pt 11.87 eta -1.566, made at r 2.98 cm z -3.72 cm, signal
simulation (Geant4, the signal, above 2 GeV): pdg -11 pt 5.86 eta -1.566, made at r 2.98 cm z -3.72 cm, signal
simulation (Geant4, the signal, above 2 GeV): pdg 11 pt 2.83 eta -1.606, made at r 23.96 cm z -54.26 cm, signal
   a photon of 44.3 GeV converts at r 2.98 cm z -3.72 cm into an e- of pt 11.87 and an e+ of pt 5.86
the Geant4 history of the electron of 10.95 GeV (the electron after each photon it radiates with a SimTrack):
   made at r 0.32 cm z +2.39 cm with 10.95 GeV
   at r  26.2 cm z  -48.7 cm it radiates a photon of 1.81 GeV (it converts at r 32.7 cm) and goes on with 9.09 GeV
   at r  29.0 cm z  -54.2 cm it radiates a photon of 2.02 GeV (it converts at r 61.8 cm) and goes on with 7.07 GeV
   at r  40.1 cm z  -76.0 cm it radiates a photon of 1.84 GeV (it converts at r 83.1 cm) and goes on with 5.19 GeV
   at r  55.0 cm z -105.3 cm it radiates a photon of 0.97 GeV (it reaches the calorimeter) and goes on with 4.20 GeV
   at r  56.4 cm z -108.2 cm it radiates a photon of 0.82 GeV (it converts at r 56.7 cm) and goes on with 3.38 GeV
   at r  70.5 cm z -136.1 cm it radiates a photon of 0.74 GeV (it converts at r 91.8 cm) and goes on with 2.20 GeV
   at r  77.5 cm z -150.1 cm it radiates a photon of 0.67 GeV (it reaches the calorimeter) and goes on with 1.52 GeV
   radiated in photons: 8.86 GeV of 10.95 (81 %), in 7 photons; the electron leaves the last brem with 1.52 GeV
muons of the truth (TrackingParticles, crossings -12..3): 2831; with hits in the muon chambers: 28 (crossing 0: 1; the signal: 0)
   their mother (the tracking particle that decayed): 211: 2195, 321: 568, 0: 51, 130: 17 (0: none, a muon of the collision itself)
   by crossing: -12: 2, -11: 5, -9: 1, -8: 1, -7: 3, -6: 2, -5: 2, -4: 3, -3: 1, -1: 1, +0: 1, +1: 5, +3: 1
   crossing -12 collision 32: pdg -13 pt 0.81 eta -1.89 phi -2.17, made at r 85.2 cm z -369.9 cm, 6 hits in the muon chambers
   crossing -12 collision 46: pdg -13 pt 0.87 eta -2.18 phi -0.24, made at r 27.7 cm z -129.9 cm, 6 hits in the muon chambers
   crossing -11 collision 21: pdg +13 pt 2.78 eta -2.08 phi -3.04, made at r 58.5 cm z -214.4 cm, 29 hits in the muon chambers
   crossing -11 collision 24: pdg +13 pt 2.93 eta -0.89 phi -2.52, made at r 62.3 cm z -61.2 cm, 7 hits in the muon chambers
   crossing -11 collision 30: pdg +13 pt 0.77 eta -2.01 phi -0.09, made at r 58.7 cm z -218.0 cm, 8 hits in the muon chambers
   crossing -11 collision 31: pdg -13 pt 0.81 eta +2.07 phi +2.22, made at r 29.3 cm z 121.6 cm, 6 hits in the muon chambers
   crossing -11 collision 36: pdg +13 pt 1.24 eta +2.02 phi +0.44, made at r 0.0 cm z 0.4 cm, 6 hits in the muon chambers
   crossing  -9 collision 11: pdg -13 pt 0.91 eta -2.18 phi +1.99, made at r 81.2 cm z -314.7 cm, 8 hits in the muon chambers
   crossing  -8 collision 37: pdg -13 pt 0.93 eta -1.76 phi +3.07, made at r 46.4 cm z -198.2 cm, 6 hits in the muon chambers
   crossing  -7 collision 18: pdg -13 pt 1.49 eta -2.35 phi +1.83, made at r 0.0 cm z 4.2 cm, 6 hits in the muon chambers
   crossing  -7 collision 19: pdg -13 pt 1.69 eta -1.47 phi -0.76, made at r 147.9 cm z -299.4 cm, 8 hits in the muon chambers
   crossing  -7 collision 29: pdg +13 pt 1.41 eta -1.50 phi -2.04, made at r 33.3 cm z -73.9 cm, 14 hits in the muon chambers
   crossing  -6 collision  9: pdg +13 pt 1.11 eta +2.25 phi +0.66, made at r 49.8 cm z 245.3 cm, 6 hits in the muon chambers
   crossing  -6 collision 72: pdg +13 pt 1.30 eta +1.69 phi -2.00, made at r 91.1 cm z 245.5 cm, 8 hits in the muon chambers
   crossing  -5 collision 16: pdg +13 pt 1.09 eta +2.36 phi +2.16, made at r 29.4 cm z 156.7 cm, 12 hits in the muon chambers
   crossing  -5 collision 43: pdg +13 pt 1.82 eta +1.74 phi -0.20, made at r 107.5 cm z 307.6 cm, 13 hits in the muon chambers
   crossing  -4 collision 21: pdg +13 pt 1.63 eta +1.68 phi -2.33, made at r 48.2 cm z 126.8 cm, 13 hits in the muon chambers
   crossing  -4 collision 39: pdg -13 pt 0.69 eta -2.24 phi +0.01, made at r 4.9 cm z -16.1 cm, 3 hits in the muon chambers
   crossing  -4 collision 63: pdg +13 pt 1.05 eta +1.91 phi +1.24, made at r 67.1 cm z 232.8 cm, 2 hits in the muon chambers
   crossing  -3 collision 31: pdg +13 pt 0.85 eta +2.11 phi -1.45, made at r 55.8 cm z 253.8 cm, 2 hits in the muon chambers
   crossing  -1 collision  2: pdg +13 pt 1.68 eta -1.85 phi +0.81, made at r 45.2 cm z -217.8 cm, 14 hits in the muon chambers
   crossing  +0 collision 14: pdg -13 pt 1.81 eta +1.38 phi +1.06, made at r 78.6 cm z 151.7 cm, 6 hits in the muon chambers
   crossing  +1 collision 10: pdg +13 pt 0.82 eta +2.05 phi +2.97, made at r 9.6 cm z 40.1 cm, 6 hits in the muon chambers
   crossing  +1 collision 13: pdg +13 pt 0.94 eta +1.89 phi +1.91, made at r 42.1 cm z 140.5 cm, 3 hits in the muon chambers
   crossing  +1 collision 24: pdg -13 pt 1.25 eta +1.80 phi +0.40, made at r 92.6 cm z 282.9 cm, 8 hits in the muon chambers
   crossing  +1 collision 31: pdg +13 pt 1.17 eta +1.82 phi +0.69, made at r 102.0 cm z 315.0 cm, 8 hits in the muon chambers
   crossing  +1 collision 58: pdg +13 pt 1.61 eta -1.85 phi +0.17, made at r 0.0 cm z -1.2 cm, 14 hits in the muon chambers
   crossing  +3 collision 41: pdg -13 pt 0.83 eta -2.16 phi +2.69, made at r 33.0 cm z -150.4 cm, 6 hits in the muon chambers

-- 1. The muon chambers: segments, hits, standalone muons
DT segments    0   by station: -
CSC segments   7   by station: 1: 6, 2: 1
GEM hits      15   by station: 1: 15
RPC hits       4   by station: 1: 2, 3: 1, 4: 1
   CSC segment station 1, 4 hits, at r 110 cm, z +588 cm, eta +2.38, phi +0.46
   CSC segment station 1, 6 hits, at r 173 cm, z +617 cm, eta +1.98, phi +0.39
   CSC segment station 1, 6 hits, at r 254 cm, z +588 cm, eta +1.58, phi +0.51
   CSC segment station 1, 6 hits, at r 170 cm, z +617 cm, eta +2.00, phi +0.73
   CSC segment station 1, 6 hits, at r 171 cm, z -588 cm, eta -1.95, phi +0.83
   CSC segment station 1, 6 hits, at r 157 cm, z -617 cm, eta -2.08, phi +1.03
   CSC segment station 2, 6 hits, at r 204 cm, z -816 cm, eta -2.09, phi +1.21
   GEM hit     station 1, 1 hits, at r 196 cm, z -568 cm, eta -1.79, phi +1.71
   GEM hit     station 1, 1 hits, at r 188 cm, z +565 cm, eta +1.82, phi -2.96
   GEM hit     station 1, 1 hits, at r 169 cm, z +568 cm, eta +1.93, phi +0.65
   GEM hit     station 1, 1 hits, at r 173 cm, z -565 cm, eta -1.90, phi +0.82
   GEM hit     station 1, 1 hits, at r 160 cm, z +565 cm, eta +1.97, phi +0.45
   GEM hit     station 1, 1 hits, at r 146 cm, z -568 cm, eta -2.07, phi +0.98
   GEM hit     station 1, 1 hits, at r 135 cm, z +568 cm, eta +2.14, phi +2.49
   GEM hit     station 1, 1 hits, at r 242 cm, z -569 cm, eta -1.59, phi -3.02
   GEM hit     station 1, 1 hits, at r 229 cm, z +572 cm, eta +1.65, phi -2.87
   GEM hit     station 1, 1 hits, at r 204 cm, z +569 cm, eta +1.75, phi -1.87
   GEM hit     station 1, 1 hits, at r 169 cm, z +572 cm, eta +1.93, phi +0.66
   GEM hit     station 1, 1 hits, at r 173 cm, z -569 cm, eta -1.90, phi +0.82
   GEM hit     station 1, 1 hits, at r 160 cm, z +569 cm, eta +1.98, phi +0.44
   GEM hit     station 1, 1 hits, at r 146 cm, z -572 cm, eta -2.08, phi +0.99
   GEM hit     station 1, 1 hits, at r 135 cm, z +572 cm, eta +2.15, phi +2.50
   RPC hit     station 1, 1 hits, at r 434 cm, z -726 cm, eta -1.29, phi +2.45
   RPC hit     station 1, 1 hits, at r 449 cm, z +592 cm, eta +1.09, phi +0.54
   RPC hit     station 3, 1 hits, at r 534 cm, z -975 cm, eta -1.36, phi +1.37
   RPC hit     station 4, 1 hits, at r 356 cm, z -1062 cm, eta -1.81, phi -0.82
gemSegments: 0
standAloneMuons: 1
   pt 1.57 +- 0.30 GeV, eta -1.91, phi +0.43; hits: DT 0, CSC 12, RPC 0, GEM 2; stations 2; chi2 7.2 / 7
displacedStandAloneMuons: 1
   pt 1.42 +- 0.28 GeV, eta -1.83, phi +0.28; hits: DT 0, CSC 6, RPC 0, GEM 2; stations 1; chi2 8.9 / 3

-- 2. Global and tracker muons
globalMuons: tracker track 1.02 GeV (generalTracks[112]) + standalone 1.41 GeV -> global 1.02 GeV, chi2 77.4 / 45, hits: tracker 21, muon 8
muons1stStep 6, muons 6 (the same 6, with the particle-flow flag and the identification added)
muon 0: pt 1.02 eta -2.092 phi -0.054; global 1 tracker 0 standalone 1; PF 1; ID loose 1 medium 0 tight 0; matched stations 0 (with a segment: CSC1)
   Delta R to the b jet 2.09, to the bbar jet 1.97
   its time at the interaction point (the chamber hits, inside-out): -25.8 +- 3.2 ns (12 hits)
   its tracker track (generalTracks[112], dz -3.52 cm): particle -211 (pt 1.01), pileup collision 35 of crossing 0
   muonSimClassifier (muon and tracker hits): muon from light flavour; pdg 13, pt 1.68, from -211, crossing -1, collision 2, made at r 45.2 cm z -217.8 cm
muon 1: pt 1.04 eta -2.029 phi +1.918; global 0 tracker 1 standalone 0; PF 0; ID loose 0 medium 0 tight 0; matched stations 1 (with a segment: CSC1)
   Delta R to the b jet 2.32, to the bbar jet 1.94
   its time at the interaction point (the chamber hits, inside-out): -25.8 +- 3.2 ns (12 hits)
   its tracker track (generalTracks[123], dz 7.18 cm): particle 2212 (pt 1.02), pileup collision 13 of crossing 0
   muonSimClassifier (muon and tracker hits): ghost muon from light flavour; pdg 13, pt 1.68, from -211, crossing -1, collision 2, made at r 45.2 cm z -217.8 cm
muon 2: pt 1.46 eta -1.884 phi +0.091; global 0 tracker 1 standalone 0; PF 1; ID loose 1 medium 1 tight 0; matched stations 1 (with a segment: CSC1)
   Delta R to the b jet 2.19, to the bbar jet 2.08
   its time at the interaction point (the chamber hits, inside-out): +21.6 +- 1.7 ns (12 hits)
   its tracker track (generalTracks[142], dz -6.45 cm): particle -211 (pt 1.47), pileup collision 48 of crossing 0
   muonSimClassifier (muon and tracker hits): muon from light flavour; pdg 13, pt 1.61, from 0, crossing +1, collision 58, made at r 0.0 cm z -1.2 cm
muon 3: pt 0.84 eta +2.055 phi +1.287; global 0 tracker 1 standalone 0; PF 1; ID loose 1 medium 1 tight 0; matched stations 1 (with a segment: CSC1)
   Delta R to the b jet 4.67, to the bbar jet 5.81
   its time at the interaction point (the chamber hits, inside-out): +20.9 +- 2.0 ns (12 hits)
   its tracker track (generalTracks[758], dz 3.07 cm): particle 211 (pt 0.82), pileup collision 57 of crossing 0
   muonSimClassifier (muon and tracker hits): muon from light flavour; pdg -13, pt 1.25, from 211, crossing +1, collision 24, made at r 92.6 cm z 282.9 cm
muon 4: pt 1.35 eta -2.041 phi +1.842; global 0 tracker 1 standalone 0; PF 1; ID loose 1 medium 0 tight 0; matched stations 1 (with a segment: CSC2)
   Delta R to the b jet 2.40, to the bbar jet 1.90
   its time at the interaction point (the chamber hits, inside-out): -26.7 +- 3.0 ns (12 hits)
   its tracker track (generalTracks[1448], dz -3.71 cm): particle 211 (pt 1.34), pileup collision 35 of crossing 0
   muonSimClassifier (muon and tracker hits): ghost muon from light flavour; pdg 13, pt 1.68, from -211, crossing -1, collision 2, made at r 45.2 cm z -217.8 cm
muon 5: pt 0.74 eta +2.037 phi -0.384; global 0 tracker 1 standalone 0; PF 0; ID loose 0 medium 0 tight 0; matched stations 1 (with a segment: CSC1)
   Delta R to the b jet 4.00, to the bbar jet 5.95
   its time at the interaction point (the chamber hits, inside-out): +29.0 +- 2.6 ns (10 hits)
   its tracker track (generalTracks[1859], dz 2.91 cm): particle -211 (pt 0.72), signal
   muonSimClassifier (muon and tracker hits): muon from light flavour; pdg 13, pt 1.17, from -211, crossing +1, collision 31, made at r 102.0 cm z 315.0 cm
earlyMuons: 2 (3.31, 2.18)
displacedMuons: 3 (3.31, 2.16, 1.42)

-- 3. ECAL superclusters and electron seeds
HB/HE rec-hits above their particle-flow noise threshold (HcalPFCutsRcd, the threshold of the seeds' H/E, usePFThresholdsFromDB): 2061
particleFlowSuperClusterECAL: barrel 2, endcap 5
          E     raw     Et     eta     phi  cl   etaW   phiW      H    H/E seeds  dR(b) |    sim    B e  most from
 EB    8.35    6.32   7.71  +0.406  -2.772   3  0.009  0.079   0.00   0.00    40   2.11 |   0.00   0.00  no signal particle (pileup)
 EB   11.31    7.75   4.99  -1.458  -2.200   5  0.030  0.219  15.33   1.35     0   0.17 |   6.66   2.22  4.45 GeV of a generator photon of 5.2 GeV (from 111 <- 5 <- -2)
 EE   46.24   32.71  18.46  -1.569  -2.075   5  0.014  0.131  50.54   1.09     0   0.02 |  30.64   0.00  27.37 GeV of a generator photon of 44.3 GeV (from 111 <- 10421 <- -521)
 EE   23.75   14.89   8.84  -1.644  -2.087   2  0.018  0.085  31.21   1.31     0   0.06 |  12.89   0.00  12.70 GeV of a generator photon of 15.6 GeV (from 111 <- 5 <- -2)
 EE   15.61    8.85   5.89  -1.631  -1.955   1  0.009  0.012  28.37   1.82     0   0.14 |   7.96   0.00  7.82 GeV of a generator photon of 9.4 GeV (from 111 <- 5 <- -2)
 EE   13.62    6.93   5.35  -1.587  -2.018   2  0.014  0.078  47.85   3.51     0   0.07 |   6.50   0.00  2.58 GeV of a generator photon of 3.6 GeV (from 111 <- 5 <- -2)
 EE   13.45    6.87   4.19  +1.833  -2.026   2  0.008  0.113   0.85   0.06     3   3.42 |   0.00   0.00  no signal particle (pileup)
   H: the energy of the HB/HE rec-hits above their threshold within Delta R < 0.15 of the supercluster (recomputed here as ElectronHcalHelper does); the seeds need H/E < 0.15. sim: the energy of the signal particles (Geant4) in its crystals; B e: of it, from the electron of the B and its photons; most from: the generator particle that gave most of the sim energy
the electron of the B and its photons in the ECAL crystals (Geant4): 7.39 GeV in 555 crystals (barrel 4.75, endcap 2.64)
   in crystals that were read out (with a rec-hit): 2.31 GeV in 57 crystals; of it in the crystals of a supercluster: 2.22 GeV
   in crystals not read out: 5.08 GeV in 498 crystals, 19 of them with more than 50 MeV (largest 0.455 GeV); the selective-readout flags of the towers of those in the barrel: {1: 10} (1 = zero suppression, 3 = full readout)
charged hadrons of the signal above 5 GeV within Delta R 0.2 of the supercluster of 11.31 GeV (generator direction): pdg 211 E 32.6 GeV at Delta R 0.147, from 213 <- 421 <- 10421; pdg -211 E 26.6 GeV at Delta R 0.154, from -323 <- 421 <- 10421
ecalDrivenElectronSeeds 43 (from 2 superclusters), trackerDrivenElectronSeeds 7, electronMergedSeeds 49 (ECAL-driven 43, tracker-driven 8, both 2)
   tracker-driven seed from generalTracks[37]: pt 3.64 eta -1.565 phi -2.065; particle -11 (pt 5.86), signal
   tracker-driven seed from generalTracks[295]: pt 4.41 eta +0.395 phi -2.866; particle -321 (pt 4.25), pileup collision 18 of crossing 0
   tracker-driven seed from generalTracks[490]: pt 2.48 eta +2.211 phi -0.620; particle 211 (pt 2.45), pileup collision 64 of crossing 0
   tracker-driven seed from generalTracks[580]: pt 6.04 eta -2.297 phi +3.121; particle 211 (pt 5.15), pileup collision 14 of crossing 0
   tracker-driven seed from generalTracks[612]: pt 11.34 eta -1.565 phi -2.086; particle 11 (pt 11.87), signal
   tracker-driven seed from generalTracks[1348]: pt 2.05 eta +1.424 phi +0.501; fake
   tracker-driven seed from generalTracks[1452]: pt 7.21 eta -2.223 phi -0.206; fake

-- 4. GSF tracks and conversions
electronGsfTracks: 11
   pt   3.36 (mode   3.71) eta +0.393 phi -2.878 q -1 hits 16 chi2/ndf 0.9; seed ECAL; truth: pdg -211 pt 4.25 eta 0.393, made at r 0.53 cm z 2.79 cm, pileup collision 18 (Delta R 0.007)
   pt   4.57 (mode   4.47) eta +0.395 phi -2.866 q -1 hits 18 chi2/ndf 3.0; seed ECAL+tracker; truth: pdg -321 pt 4.25 eta 0.395, made at r 0.53 cm z 2.79 cm, pileup collision 18 (Delta R 0.000)
   pt   4.58 (mode   4.45) eta +0.404 phi -2.828 q +1 hits 18 chi2/ndf 1.5; seed ECAL; truth: pdg 211 pt 4.56 eta 0.403, made at r 0.92 cm z 2.95 cm, pileup collision 18 (Delta R 0.003)
   pt   1.91 (mode   1.80) eta +1.778 phi -2.106 q +1 hits 15 chi2/ndf 12.3; seed ECAL; truth: pdg 2212 pt 0.42 eta 1.774, made at r 56.56 cm z 117.11 cm, pileup collision 14 (Delta R 0.049)
   pt   2.04 (mode   1.89) eta +1.861 phi -2.278 q -1 hits 15 chi2/ndf 23.9; seed ECAL; truth: none within Delta R 0.05
   pt   6.62 (mode   6.12) eta -1.566 phi -2.080 q +1 hits 19 chi2/ndf 0.8; seed tracker; truth: pdg -11 pt 5.86 eta -1.566, made at r 2.98 cm z -3.72 cm, signal (Delta R 0.003)
   pt   2.41 (mode   2.12) eta +2.212 phi -0.618 q +1 hits 11 chi2/ndf 4.1; seed tracker; truth: pdg 211 pt 2.45 eta 2.212, made at r 0.03 cm z -3.24 cm, pileup collision 64 (Delta R 0.003)
   pt  29.92 (mode  28.65) eta -2.298 phi +3.111 q +1 hits 11 chi2/ndf 36.9; seed tracker; truth: pdg 211 pt 5.15 eta -2.297, made at r 0.03 cm z 2.25 cm, pileup collision 14 (Delta R 0.011)
   pt  12.34 (mode  11.44) eta -1.565 phi -2.085 q -1 hits 19 chi2/ndf 0.7; seed tracker; truth: pdg 11 pt 11.87 eta -1.566, made at r 2.98 cm z -3.72 cm, signal (Delta R 0.002)
   pt   2.34 (mode   2.24) eta +1.423 phi +0.495 q +1 hits 10 chi2/ndf 4.2; seed tracker; truth: none within Delta R 0.05
   pt   6.47 (mode   6.13) eta -2.222 phi -0.207 q -1 hits 12 chi2/ndf 20.3; seed tracker; truth: none within Delta R 0.05
allConversions: 7
   vertex at r 7.47 cm z -33.09 cm, pair pt 0.72 GeV, fit probability 0.779, algo 3, highPurity 1, arbitratedMerged 1, generalTracksOnly 1: generalTracks[1574] 0.51 GeV (fake); generalTracks[1575] 0.22 GeV (fake)
   vertex at r 2.95 cm z -3.65 cm, pair pt 18.96 GeV, fit probability 0.316, algo 3, highPurity 0, arbitratedMerged 1, generalTracksOnly 0: GSF 6.62 GeV (pdg -11, signal, made at r 2.98; matched in Delta R); GSF 12.34 GeV (pdg 11, signal, made at r 2.98; matched in Delta R)
   vertex at r 3.83 cm z -5.65 cm, pair pt 15.98 GeV, fit probability 0.001, algo 3, highPurity 0, arbitratedMerged 0, generalTracksOnly 0: generalTracks[37] 3.64 GeV (particle -11 (pt 5.86), signal); GSF 12.34 GeV (pdg 11, signal, made at r 2.98; matched in Delta R)
   vertex at r 41.28 cm z +12.74 cm, pair pt 2.23 GeV, fit probability 0.033, algo 3, highPurity 1, arbitratedMerged 1, generalTracksOnly 1: generalTracks[1886] 0.62 GeV (particle 11 (pt 0.63), pileup collision 26 of crossing 0); generalTracks[1944] 1.61 GeV (particle -11 (pt 1.75), pileup collision 26 of crossing 0)
   vertex at r 4.02 cm z +9.28 cm, pair pt 1.22 GeV, fit probability 0.000, algo 3, highPurity 0, arbitratedMerged 1, generalTracksOnly 1: generalTracks[1936] 0.49 GeV (particle -211 (pt 0.53), pileup collision 33 of crossing 0); generalTracks[438] 0.85 GeV (fake)
   vertex at r 6.71 cm z +19.41 cm, pair pt 0.63 GeV, fit probability 0.534, algo 3, highPurity 1, arbitratedMerged 1, generalTracksOnly 1: generalTracks[1669] 0.29 GeV (fake); generalTracks[1671] 0.34 GeV (particle 11 (pt 0.34), pileup collision 52 of crossing 0)
   vertex at r 2.40 cm z +17.31 cm, pair pt 0.41 GeV, fit probability 0.832, algo 3, highPurity 1, arbitratedMerged 1, generalTracksOnly 1: generalTracks[511] 0.27 GeV (particle -11 (pt 0.27), pileup collision 14 of crossing 0); generalTracks[1171] 0.15 GeV (particle 11 (pt 0.14), pileup collision 14 of crossing 0)
conversions: 0
gedGsfElectrons (made with particle flow, chapter 21): 3
   pt 6.30 eta +0.395 phi -2.866, supercluster 7.91 GeV, seed ECAL+tracker; truth: pdg -321 pt 4.25 eta 0.395, made at r 0.53 cm z 2.79 cm, pileup collision 18
   pt 3.94 eta +1.861 phi -2.279, supercluster 9.27 GeV, seed ECAL; truth: none
   pt 12.50 eta -1.565 phi -2.086, supercluster 22.66 GeV, seed tracker; truth: pdg 11 pt 11.87 eta -1.566, made at r 2.98 cm z -3.72 cm, signal
```

```
page test/18_Lepton/out/lepton_18_Lepton_muon_run1_event1.png
page test/18_Lepton/out/lepton_18_Lepton_brem_run1_event1.png
page test/18_Lepton/out/lepton_18_Lepton_ecal_run1_event1.png
```

Notes:
- The muon chambers read out long windows (chapter 11, `doc/chapter/chapter_11_DIGI.md`: a CSC strip integrates from
  -250 to +500 ns); the L1 numbers (5 CSC stubs, none in crossing 0, no muon candidate) are those of chapter 12, the
  empty `hltIterL3Muons` that of the RECO file (process `HLT`).
- The time of a muon of another crossing: crossing -1 is -25 ns, +1 is +25 ns.
- The electron of the B: the B- decays to `D_0^*(2300)^0` (pdg 10421) e- anti-nu; the pions near its supercluster come
  from the D0 of the `D_0^*(2300)^0` (the `<-` chains in section 3 of the numbers).
- The zero suppression of the ECAL (chapter 13, `doc/chapter/chapter_13_FED.md`): threshold 0.3325 GeV in the barrel
  on the amplitude of the filter of the DCC; selective-readout flag 1 = zero suppression, 3 = full readout
  (`ebSrFlags` of `simEcalDigis`, process `DIGI2RAW`).

### 4.3 The parameters (`params_18_Lepton.txt`)

| module | parameter | value |
|---|---|---|
| `standAloneMuons` (`StandAloneMuonProducer`) | `InputObjects`; the filter: `EnableDTMeasurement`, `EnableCSCMeasurement`, `EnableRPCMeasurement`, `EnableGEMMeasurement`, `NumberOfSigma` | `ancientMuonSeed`; True, True, True, True, 3 |
| `globalMuons` (`GlobalMuonProducer`), `GlobalMuonTrackMatcher` | `Chi2Cut_1`, `_2`, `_3`; `DeltaRCut_1`, `_2`, `_3`; `MinPt`, `MinP`; `MuonTrackingRegionBuilder.DeltaR` | 50, 50, 200; 0.1, 0.2, 1.0; 1 GeV, 2.5 GeV; 0.2 |
| `muons1stStep` (`MuonIdProducer`) | `minPt`, `minP`, `minNumberOfMatches`, `maxAbsDx`, `maxAbsPullX`, `inputCollectionTypes` | 0.5 GeV, 2.5 GeV, 1, 3 cm, 3, inner tracks + links + outer tracks + tev |
| `particleFlowSuperClusterECAL` (`PFECALSuperClusterProducer`) | `ClusteringType`, `PFClusters`, `seedThresholdIsET`, `thresh_PFClusterSeedBarrel`, `thresh_PFClusterSeedEndcap`, `thresh_SCEt`, `useDynamicDPhiWindow` | Mustache, `particleFlowClusterECAL`, True, 1 GeV, 1 GeV, 4 GeV, True |
| `ecalDrivenElectronSeeds` (`ElectronSeedProducer`) | `applyHOverECut`, `hOverEConeSize`, `maxHOverEBarrel`, `maxHOverEEndcaps`, `usePFThresholdsFromDB`, `SCEtCut` | True, 0.15, 0.15, 0.15, True, 0 |
| | `initialSeedsVector` (12 collections), `ePhiMin1`, `ePhiMax1`, `dynamicPhiRoad`, `DeltaPhi2B`, `DeltaPhi2F`, `z2MaxB`, `r2MaxF` | `initialStepSeeds` ... `pixelPairStepSeeds`; -0.125, 0.075, True, 0.008, 0.012, 0.09, 0.15 |
| `trackerDrivenElectronSeeds` (`GoodSeedProducer`) | `TkColList`, `TrackQuality`, `MinPt`, `MaxPt`, `MinEOverP`, `MaxEOverP`, `PFEcalClusterLabel`, `UseTMVA`, `Weights1`..`9` | `generalTracks`, highPurity, 2, 50 GeV, 0.3, 3, `particleFlowClusterECAL`, True, `MVA_BDTTrackDrivenSeed_cat*.xml` |
| `electronCkfTrackCandidates` (`CkfTrackCandidateMaker`) | `src`, `TrajectoryBuilderPSet` (`TrajectoryBuilderForElectrons`: `estimator` `ElectronChi2` with `MaxChi2 = 2000`, `propagatorAlong` `fwdGsfElectronPropagator`, `lostHitPenalty = 90`, `maxCand = 5`) | `electronMergedSeeds` |
| `electronGsfTracks` (`GsfTrackProducer`) | the material effects `ElectronMaterialEffects` (`BetheHeitler_cdfmom_nC6_O5.par`), the merger `CloseComponentsMerger5D` (`MaxComponents = 12`) | `TrackingTools/GsfTracking/python/GsfElectronMaterialEffects_cfi.py`, `CloseComponentsTSOSMerger_cfi.py` |
| `allConversions` (`ConversionProducer`) | `src`, `AlgorithmName`, `DeltaCotTheta`, `MinApproachLow`, `MinApproachHigh`, `MaxChi2Left`, `MaxChi2Right`, `MinHitsLeft`, `MinHitsRight`, `bypassPreselGsf`, `primaryVertexProducer` | `gsfGeneralInOutOutInConversionTrackMerger`, mixed, 0.1, -0.25 cm, 1 cm, 10, 10, 4, 2, True, `offlinePrimaryVerticesWithBS` |

The full parameter sets of these modules, after the era modifiers, are in `test/18_Lepton/out/params_18_Lepton.txt` (1424 lines).

The identification flags of `muons` (`DataFormats/MuonReco/src/MuonSelectors.cc`): `isLooseMuon` (line 891: PF and
(global or tracker)), `isMediumMuon` (line 895: loose, `validFraction >= 0.8`, segment compatibility > 0.303 for a good
global muon, else > 0.451), `isTightMuon` (line 876: PF, global, `GlobalMuonPromptTight`, more than one matched
station, more than 5 tracker layers, a pixel hit, `|dxy| < 0.2` and `|dz| < 0.5` cm to the first vertex of
`offlinePrimaryVertices`). The tracker muon (`MuonIdProducer.cc`, line 800): `pt > minPt`, `p > minP`, `NoArbitration`
matches >= `minNumberOfMatches`. The tracker-driven seed (`RecoParticleFlow/PFTracking/plugins/GoodSeedProducer.cc`,
lines 497-591): ECAL matching (Delta eta, Delta phi, E/p of the thresholds file, more than 10 hits) or, if the KF
filtering says "maybe brem" (few hits or a poor chi2), the BDT on 10 variables after a GSF pre-fit; every track above
`MaxPt` is kept. The supercluster seed and Et (`RecoEcal/EgammaClusterAlgos/src/PFECALSuperClusterAlgo.cc`, lines 48-62,
526-532; the Et with respect to the beam spot).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 18.2 | `lepton_18_Lepton_muon_run1_event1.png` | steps 1-2: the muon chambers in r-z, the production points of the muons of the truth, the reconstructed muons |
| 18.3 | `lepton_18_Lepton_brem_run1_event1.png` | step 4: the electron of the B in the transverse plane: its photons, their conversions, the tracks around it |
| 18.4 | `lepton_18_Lepton_ecal_run1_event1.png` | steps 3-4: the ECAL around the b jet: rec-hits, superclusters, the crystals of the electron of the B, the GSF tracks |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The two configurations compared (no cmsRun job; `process.dumpPython()` of each, then module by module):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root \
  --fileout file:p2.root --python_filename reco_phase2_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root \
  --fileout file:r3.root --python_filename reco_run3_cfg.py --no_exec
cmsDriver.py step3 ... (the Phase-2 arguments) ... --procModifiers ticl_v5 --python_filename reco_phase2_ticlv5_cfg.py --no_exec
conddb list 150X_mcRun4_realistic_v1 ; conddb list 150X_mcRun3_2025_realistic_v1
```

The result of the comparison, module by module:

```
dt1DRecHits IDENTICAL; dt4DSegments IDENTICAL; csc2DRecHits IDENTICAL; cscSegments IDENTICAL; rpcRecHits DIFFER;
gemRecHits DIFFER; gemSegments IDENTICAL; ancientMuonSeed IDENTICAL; standAloneMuons IDENTICAL; globalMuons IDENTICAL;
muons1stStep IDENTICAL; muons IDENTICAL; tevMuons IDENTICAL; muonRPCDigis IDENTICAL; muonGEMDigis DIFFER;
muonSeededSeedsOutIn IDENTICAL; earlyMuons IDENTICAL; muonShowerInformation IDENTICAL
particleFlowSuperClusterECAL IDENTICAL; particleFlowSuperClusterHGCal DIFFER; ecalDrivenElectronSeeds DIFFER;
trackerDrivenElectronSeeds IDENTICAL; electronMergedSeeds IDENTICAL; electronCkfTrackCandidates IDENTICAL;
electronGsfTracks IDENTICAL; ecalDrivenGsfElectrons IDENTICAL; allConversions DIFFER; conversions IDENTICAL;
conversionTrackCandidates IDENTICAL; ckfOutInTracksFromConversions IDENTICAL; ckfInOutTracksFromConversions IDENTICAL;
particleFlowClusterECAL DIFFER (inputECAL only); tripletElectronSeeds DIFFER; newCombinedSeeds DIFFER
ElectronMaterialEffects IDENTICAL; GsfTrajectoryFitter IDENTICAL; GsfTrajectorySmoother IDENTICAL;
GsfElectronFittingSmoother DIFFER; fwdGsfElectronPropagator IDENTICAL; bwdGsfElectronPropagator IDENTICAL;
TrajectoryBuilderForElectrons IDENTICAL; TrajectoryFilterForElectrons DIFFER; ElectronChi2 IDENTICAL
```

The claims of section 18.8 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version: `R/Configuration/Geometry/python/defaultPhase2ConditionsEra_cff.py` line 5
  (`DEFAULT_VERSION = "Run4D110"`); `upgradeWorkflowComponents.py` lines 3171-3177; `autoCond.py` line 111;
  `relval_steps.py` lines 4616-4617, 4770.
- The muons: the comparison above; `GlobalMuonTrackMatcher_cff.py` lines 5-22; `MuonSelectors.cc` lines 876-889 (tight),
  1032 (the comment `SWGuideMuonIdRun2`), 1039 (`0.5 * sumPUPt`); `MuonProducer.cc` line 199 (the first vertex);
  `rpcRecHits_cfi.py` lines 16-18; `gemRecHits_cfi.py` line 20.
- ME0 and GE0: `RecoLocalMuon_cff.py` lines 54-57, 63-66; `muons1stStep_cfi.py` lines 100, 102;
  `RecoLocalMuon_EventContent_cff.py` lines 25-28; `MuonIdProducer.cc` line 842; `cmsExtendedGeometryRun4D110XML_cfi.py`
  line 83; `GEMSegmentBuilder.cc` lines 35-36, 140-143; `Muon.cc` lines 88, 126, 170; `MuonSelectors.cc` line 880.
- The muon payloads: `conddb list` of the two global tags (the DT, CSC and GEM alignment tags and their insertion
  times; `DTTtrig_V02_mc`, `DTVdrift_V02_mc`).
- The superclusters: the comparison above; the 68 entries of the two global tags for the mustache, the phi windows, the
  regressions and the cluster corrections (`conddb list`, identical tags); `conddb dump` of
  `EcalMustacheSCParameters_average_mc` and `EcalSCDynamicDPhiParameters_local_mc`; `EcalPFRecHitThresholds_phase2_mixed`;
  `HcalPFCuts_2025_mc` (2025); in Phase-2 the `HcalPFCutsRcd` comes from `makePFCut` of
  `R/CalibCalorimetry/HcalAlgos/src/HcalDbHardcode.cc` (lines 181-215) through `es_prefer_hcalHardcode`, so the
  `HcalPFCuts_2023_V1.0_mc` of the Phase-2 global tag is not read (chapter 15, section 4.5; chapter 19, section 4.5).
- The HGCAL: `GeometryExtendedRun4D110Reco_cff.py` lines 22-31; `particleFlowClusterHGC_cfi.py` lines 54-55;
  `PFECALSuperClusterAlgo.cc` lines 340-341; `upgradeWorkflowComponents.py` lines 777-806, 786;
  `ecalDrivenElectronSeeds_cff.py` lines 16-21; `ElectronSeedProducer.cc` lines 259-270; `ElectronSeeds_cff.py` lines
  259-277; `gsfElectrons_cfi.py` lines 31-38.
- The GSF and the conversions: `GsfElectronMaterialEffects_cfi.py` line 4; `CloseComponentsTSOSMerger_cfi.py` line 5;
  `GsfElectronFittingSmoother_cfi.py` lines 12-17; `GsfElectronTracking_cff.py` lines 36-43; `allConversions_cfi.py`
  lines 12, 58, 66; `ConversionProducer.cc` lines 515-531; `photonCore_cfi.py` line 22.
- Not verified, and not claimed: iRPC (RE3/1, RE4/1); whether GE0 hits enter the standalone fit; how our electron would
  be reconstructed in a Phase-2 job (no job was run: the text says "would").
