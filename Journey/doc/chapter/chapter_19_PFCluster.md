# [E+-] Chapter 19, PFCluster: technical companion

The calorimeter rec-hits of chapter 15 turned into particle-flow clusters: the PF rec-hits (a threshold per cell), the
seeds and the topological clusters, the sharing of the energy between showers, the ECAL cluster corrections, the HCAL
depths merged, the HF, HO and preshower clusters. ONE sample, the mixed event (Rule H of the Constitution). A
reconstruction chapter that changes the energy (Rule L2): the five sections of Rule B, section 3 in one subsection per
step, as the detector chapters of Rule J. Script:
`test/19_PFCluster/run_19_PFCluster.sh`; everything it produces goes to `test/19_PFCluster/out/`. Every number of
`doc/chapter/chapter_19_PFCluster.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`; the cell dump of chapter 15, `test/15_CaloHit/out/dump_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None of its own. The offline reconstruction is one cmsRun job, run in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`,
section 1). The modules of this chapter are the task `particleFlowClusterTask` of `reconstruction_step`
(`RecoParticleFlow/PFClusterProducer/python/particleFlowCluster_cff.py`), after the local reconstruction of the
calorimeters. The event content `FEVTDEBUGHLT` does not keep the PF rec-hits; `keepReco` of `python/recoKeep_cff.py`
(called in `test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py`) adds them and every cluster collection by name.

| product | what | subsection |
|---|---|---|
| `particleFlowRecHitECAL`, `HBHE`, `HF`, `HO`, `PS` (`reco::PFRecHit`) | the PF rec-hits; the `:Cleaned` instances hold those removed by the cleaning (all empty here) | 19.3.1 |
| `particleFlowClusterECALUncorrected`, `particleFlowClusterHBHE`, `HF`, `HO`, `PS` (`reco::PFCluster`) | one PF cluster per seed, the cells shared with `recHitFractions()` | 19.3.2, 19.3.3 |
| `particleFlowClusterECAL` (`reco::PFCluster`, and the `reco::PFCluster` - preshower association) | the corrected ECAL clusters | 19.3.4 |
| `particleFlowClusterHCAL` (`reco::PFCluster`) | the HBHE clusters merged over the depths | 19.3.5 |
| `ecalRecHit:EcalRecHitsEB`, `EE`, `ecalPreshowerRecHit:EcalRecHitsES`, `hbhereco`, `hfreco`, `horeco` | the rec-hits of chapter 15 | 19.3.1 |
| `ecalDigis` (`EBSrFlagCollection`, `EESrFlagCollection`) | the selective-readout flag of each tower: the category of the regression | 19.3.4 |
| `g4SimHits:EcalHitsEB`, `EcalHitsEE`, `SimTrack` (`SIMFULL`) | the Geant4 truth of the signal in the crystals | 19.3.1, 19.3.3, 19.3.4 |

The topological clusters and the neighbours of each PF rec-hit are transient: they exist only inside
`PFClusterProducer`. `pfClusters_19_PFCluster.py` rebuilds them (section 3).

## 2. The cmsRun on the python config

None. No job re-runs a module of this chapter; the cell dump of chapter 15 gives the thresholds of each cell.

## 3. The analyzer configs

```
cd $J/test/19_PFCluster/out
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py particleFlowRecHitECAL \
  particleFlowRecHitHBHE particleFlowRecHitHF particleFlowRecHitHO particleFlowRecHitPS \
  particleFlowClusterECALUncorrected particleFlowClusterECAL particleFlowClusterHBHE particleFlowClusterHCAL \
  particleFlowClusterHF particleFlowClusterHO particleFlowClusterPS > params_19_PFCluster.txt
python3 ../pfClusters_19_PFCluster.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  ../../15_CaloHit/out/dump_15_CaloHit.root ledger_19_PFCluster.txt > pfclusters_19_PFCluster.txt
python3 ../pfPages_19_PFCluster.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  ../../15_CaloHit/out/dump_15_CaloHit.root pf_19_PFCluster.pdf "<label>" > pf_19_PFCluster.log
```

- The cell dump of chapter 15 (`plugins/RecoDump.cc`, tree `cell`): for every cell with a rec-hit its position and, for
  the ECAL, the PF threshold of `EcalPFRecHitThresholdsRcd` (`pfthr`), for the HCAL the `noiseThreshold()` and
  `seedThreshold()` of `HcalPFCutsRcd` (`pfnoise`, `pfseed`).
- `pfClusters_19_PFCluster.py` (FWLite, `test/common/recoCommon.py`, `test/common/recoTruth.py`):
  - the PF rec-hits: each rec-hit of chapter 15 checked against the rule of its calorimeter (the ECAL: `E > pfthr`; the
    HB, HE: `E > pfnoise`; the HO: `E > 0.05`); the HF combination emulated from `hfreco` (`PFHFRecHitCreator.h`,
    lines 107-167: HF_EM = L - S, HF_HAD = 2 S or S + L if L - S < 0.4 GeV, times 1.07 for |ieta| <= 32; the fibre
    cleaning L > 120 GeV and S/L < 0.01, or S > 60 GeV and L/S < 0.1) and compared with `particleFlowRecHitHF`; the
    preshower rec-hits counted by the first flag of `PFRecHitQTestES` that rejects them;
  - the topological clusters, rebuilt: the neighbours of the ECAL are the 8 crystals around (barrel and endcap apart;
    `EBDetId`, `EEDetId` indices); of the HCAL the 8 cells around in the same depth (iphi step 2 for |ieta| >= 21; the
    HB and the HE are never neighbours); a seed is a PF rec-hit above the seeding threshold (ECAL: 0.23 GeV in EB, 0.6
    GeV and pT 0.15 GeV in EE; HCAL: `pfseed`) larger than its neighbours (8 in the ECAL, the 4 nearest in the HCAL),
    taken in order of decreasing energy, the neighbours of a seed masked (`LocalMaximumSeedFinder.cc`, lines 95-210);
    the growth from the seeds through every neighbour above the gathering threshold (ECAL 0.08/0.3 GeV, HCAL
    `pfnoise`); the result compared with the seeds and the cells of `particleFlowClusterECALUncorrected` and
    `particleFlowClusterHBHE` (identical);
  - the sharing: the fractions of `recHitFractions()`; the Geant4 truth per crystal (`SimFamily`: the `PCaloHit`s of the
    signal by `geantTrackId`, followed up to their generator particle; a photon with its conversion products);
  - the ECAL corrections: the category from the selective-readout flag of the tower of the seed (`ecalDigis`; ZS if
    bit 0 set and bit 1 not, else FR by the pT of the cluster: < 2.5, 2.5-6, >= 6 GeV;
    `PFClusterEMEnergyCorrector.cc`, lines 336-380); the response = corrected / (raw + preshower);
  - the jets: the generator jets of chapter 07 (`ak4GenJets` of the RECO file), Delta R < 0.4; the E_T of rec-hits and
    PF rec-hits by cell, of clusters by their position.
- `pfPages_19_PFCluster.py` (`test/common/recoDisplay.py`) draws `pf_19_PFCluster.pdf` and the PNGs
  `pf_19_PFCluster_<page>_run1_event1.png`, pages `threshold`, `ecal`, `hcal`, `ecalcorr`, `hf`, `etaphi`.

## 4. The tables

### 4.1 The ledger (`ledger_19_PFCluster.txt`, in full)

```
== ledger_19_PFCluster: the calorimeter energy in particle-flow clusters, event 1:1:1, the mixed event

-- 1. Energy [GeV]: the rec-hits of chapter 15 -> PF rec-hits (thresholds) -> in clusters (no seed in reach: dropped) -> after the ECAL correction
       rec-hits   PF rec-hits   in clusters   corrected    change
EB        172.3         124.3         124.3       156.1     -16.1   (-9.4%)
EE        439.5         165.7         164.9       201.1    -238.4   (-54.3%)
HB        660.6         269.0         198.0       198.0    -462.6   (-70.0%)
HE       2690.3        2513.9        2503.9      2503.9    -186.4   (-6.9%)
HF      40617.7       40826.3       40821.6     40821.6    +203.9   (+0.5%)
HO          2.2           2.2           2.1         2.1      -0.1   (-3.3%)
all     44582.5       43901.5       43814.9     43882.8    -699.7   (-1.6%)
(HB, HE: the clusters of particleFlowClusterHBHE, by the layer of their seed; EE corrected includes the preshower energy of its clusters; PS PF rec-hits 1.9580 GeV)

-- 2. The two jets of the signal: E_T within Delta R < 0.4 of the generator jet [GeV] (rec-hits and PF rec-hits by cell; clusters by their position)
b    jet: rec-hits 74.1 -> PF rec-hits 62.2 -> in clusters, by cell 61.4; clusters by position 59.1 -> corrected 64.2
bbar jet: rec-hits 152.9 -> PF rec-hits 152.1 -> in clusters, by cell 152.1; clusters by position 150.0 -> corrected 150.0

-- 3. Counts
       rec-hits   PF rec-hits   topological   seeds = clusters
ECAL       1382           240           199           201
HBHE       6966          2061           209           632   (merged over the depths: 197)
HF         1728          1373             -          1355
HO           11             8             -             6
## ledger EB=156.1 EE=201.1 HB=198.0 HE=2503.9 HF=40821.6 HO=2.13 all_rechits=44582.5 all_corrected=43882.8 bjet_ET=64.2 bbarjet_ET=150.0
```

### 4.2 The numbers of the subsections (`pfclusters_19_PFCluster.txt`, in full, and `pf_19_PFCluster.log`)

```
== pfClusters_19_PFCluster: the particle-flow rec-hits and clusters of the event 1:1:1, the mixed event
bbar jet (generator): pt 115.9 eta -3.746 phi 1.008 E 2457.4
b    jet (generator): pt 117.8 eta -1.589 phi -2.084 E 301.0

-- 1. The particle-flow rec-hits (particleFlowRecHitECAL, HBHE, HF, HO, PS): which rec-hits of chapter 15 become PF rec-hits
   rule: ECAL kept if E > the threshold of the crystal (EcalPFRecHitThresholds of the global tag); HB/HE kept if E > the noise threshold of the cell (HcalPFCuts, usePFThresholdsFromDB = True); HO if E > 0.05 GeV; rec-hits that break the rule: 0
   PF rec-hits removed by the cleaning (the "Cleaned" collections): ECAL 0, HBHE 0, HF 0, HO 0, PS 0
        rechit         E      E_T |     PF         E      E_T |   drop         E      E_T    % E
   EB      759    172.27   125.98 |    160    124.35    90.42 |    599     47.92    35.56  27.8%
   EE      623    439.49   109.47 |     80    165.74    53.48 |    543    273.75    55.99  62.3%
   HB     2518    660.58   478.59 |    259    268.98   178.67 |   2259    391.60   299.93  59.3%
   HE     4448   2690.31   512.05 |   1802   2513.91   461.34 |   2646    176.40    50.71   6.6%
   HO       11      2.21     1.70 |      8      2.21     1.71 |      3     -0.00    -0.00  -0.1%
   ECAL: the signal (Geant4 energy of the signal particles in the crystals, no pileup) in the kept and the dropped crystals, and the rec-hit energy kept and dropped [GeV]:
     EB                     signal kept   17.77 dropped   2.84
     EB |eta| <1.479        signal kept   17.77 dropped   2.84 | rec-hits kept  124.35 dropped   47.92
     EE                     signal kept   67.48 dropped  35.26
     EE |eta| 1.479-2.0     signal kept   65.30 dropped  26.46 | rec-hits kept  115.96 dropped   58.63
     EE |eta| 2.0-2.5       signal kept    2.17 dropped   6.63 | rec-hits kept   49.78 dropped  101.05
     EE |eta| >2.5          signal kept    0.00 dropped   2.17 | rec-hits kept    0.00 dropped  114.06
     b jet EB               signal kept    6.66 dropped   0.64 | rec-hits kept    7.16 dropped    1.75
     b jet EE               signal kept   62.30 dropped  22.49 | rec-hits kept   66.85 dropped   22.84
   the thresholds of the cells with a rec-hit (cell dump of chapter 15):
     EB |eta| 0.000-1.5: 759 crystals, threshold min 0.331, median 0.357, max 0.485 GeV
     EE |eta| 1.479-2.0: 422 crystals, threshold min 0.248, median 0.693, max 1.967 GeV
     EE |eta| 2.000-2.5: 135 crystals, threshold min 1.254, median 2.989, max 13.095 GeV
     EE |eta| 2.500-3.0: 66 crystals, threshold min 2.361, median 11.457, max 54.226 GeV
     HB depth 1: rec-hit threshold 0.60 GeV, seed 1.000 GeV, |ieta| 1-15
     HB depth 1: rec-hit threshold 1.20 GeV, seed 1.500 GeV, |ieta| 16
     HB depth 2: rec-hit threshold 0.40 GeV, seed 0.600 GeV, |ieta| 1-16
     HB depth 3: rec-hit threshold 0.40 GeV, seed 0.600 GeV, |ieta| 1-16
     HB depth 4: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 1-15
     HE depth 1: rec-hit threshold 0.20 GeV, seed 0.300 GeV, |ieta| 18-29
     HE depth 2: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-29
     HE depth 2: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 17
     HE depth 3: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-29
     HE depth 3: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 17
     HE depth 4: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-28
     HE depth 4: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 16
     HE depth 5: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-28
     HE depth 6: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 19-28
     HE depth 7: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 26-28
   HF (PFHFRecHitCreator): rec-hits 1728 (long 864, short 864), 40617.7 GeV; above the threshold (1.2 GeV long, 1.8 GeV short): 1477, 40559.8 GeV; below: 251, 57.89 GeV
     the long (L) and the short (S) fibre of a tower combined: HF_EM = L - S, HF_HAD = 2 S (S + L if L - S < 0.4 GeV), times 1.07 for |ieta| <= 32
     emulated: HF_EM 680 hits 15056.93 GeV, HF_HAD 693 hits 25769.40 GeV; in the file: HF_EM 680 hits 15056.93 GeV, HF_HAD 693 hits 25769.40 GeV
     the energy, step by step: rec-hits 40617.7 GeV; above the thresholds 40559.8 GeV (57.9 dropped); combined (L + S is kept: L - S plus 2 S), without the factor 1.07: 40559.8 GeV; hits removed by the fibre cleaning (L > 120 GeV and S/L < 0.01, or S > 60 GeV and L/S < 0.1): 0; with the factor 1.07 (|ieta| 29-32): 40826.3 GeV (+266.6)
   PS: rec-hits 18287, of them 18287 with E > 0 (4.9674 GeV); PF rec-hits: PS1 2598 (0.9503 GeV), PS2 2697 (1.0077 GeV)
     PFRecHitQTestES (topologicalCleaning): the rec-hits by the first flag of the pulse shape that rejects them: kESBadRatioFor23Upper 6398 (1.3763 GeV), kept 5295 (1.9580 GeV), kESBadRatioFor12 3838 (0.9356 GeV), kESBadRatioFor23Lower 1369 (0.1743 GeV), kESTS3Largest 1329 (0.4563 GeV), kESTS13Sigmas 54 (0.0664 GeV), kESDead 4 (0.0004 GeV)
   the jets: E_T of the rec-hits and of the PF rec-hits within Delta R < 0.4 of the generator jet [GeV]
     b    EB 4.01 -> 3.22  EE 34.89 -> 26.27  HB 3.91 -> 3.25  HE 31.30 -> 29.49
     bbar HF 152.92 -> 152.14

-- 2. Seeds and topological clusters (rebuilt from the PF rec-hits; checked against the PF clusters)
   ECAL: PF rec-hits 240; seeds rebuilt 201, PF clusters 201, same seeds: True; topological clusters 199; hits in them 238, in PF clusters 238, same hits: True
     seeds per topological cluster: 1: 197, 2: 2
     PF rec-hits in no cluster (no seed in reach): 2, 0.84 GeV: EE 0.338 GeV, EE 0.501 GeV
     hits above the seeding threshold 235, seeds 201 (the others have a neighbour with more energy)
     EE: 80 PF rec-hits, 0 above 0.6 GeV but below pT 0.15 GeV
     a large one: 2 seeds, 9 hits, 25.4 GeV, eta -1.59..-1.54, phi -2.09..-1.99, depths [1]
     a large one: 2 seeds, 7 hits, 11.8 GeV, eta -1.64..-1.57, phi -1.98..-1.92, depths [1]
     b jet: 13 topological clusters reach into it, with 15 seeds, 32 hits, 74.0 GeV
   HBHE: PF rec-hits 2061; seeds rebuilt 632, PF clusters 632, same seeds: True; topological clusters 209; hits in them 1916, in PF clusters 1916, same hits: True
     seeds per topological cluster: 1: 171, 2: 20, 3: 2, 4: 1, 6: 1, 7: 1, 9: 1, 10: 2, 11: 1, 16: 2, 20: 1, 24: 1, 37: 1, 54: 1, 61: 1, 63: 1, 67: 1
     PF rec-hits in no cluster (no seed in reach): 145, 80.98 GeV (HB 120 hits 71.00 GeV, HE 25 hits 9.98 GeV)
       by depth: HB 1: 40, HB 2: 32, HB 3: 28, HB 4: 20, HE 1: 4, HE 2: 7, HE 3: 6, HE 4: 5, HE 5: 1, HE 6: 1, HE 7: 1
     hits above the seeding threshold 1598, seeds 632 (the others have a neighbour with more energy)
     a large one: 67 seeds, 267 hits, 383.1 GeV, eta 1.61..2.93, phi -3.05..3.05, depths [1]
     a large one: 63 seeds, 305 hits, 443.2 GeV, eta -2.93..-1.61, phi -3.05..3.05, depths [1]
     a large one: 61 seeds, 221 hits, 274.2 GeV, eta 1.61..2.93, phi -3.05..3.05, depths [2]
     b jet: 14 topological clusters reach into it, with 188 seeds, 749 hits, 1168.7 GeV
   HF: PF rec-hits 1373, PF clusters (= seeds) 1355, hits in no cluster 6 (4.74 GeV)
   HO: PF rec-hits 8, PF clusters (= seeds) 6, hits in no cluster 1 (0.07 GeV)
   PS: PF rec-hits 5295, PF clusters (= seeds) 3714, hits in no cluster 718 (0.11 GeV)
     HF: every PF rec-hit above 1.4 GeV is a seed (nNeighbours = 0: no local-maximum condition); the topological growth takes the four nearest cells above 0.8 GeV

-- 3. Sharing the energy between the seeds of a topological cluster (Basic2DGenericPFlowClusterizer)
   f_ij = E_i exp(-d_ij^2 / 2 sigma^2) / sum_k E_k exp(-d_kj^2 / 2 sigma^2), iterated with the positions of the clusters until they move by less than the tolerance; sigma = 1.5 cm (ECAL), 10.0 cm (HCAL), 10.0 cm (HF), 0.3 cm (PS); a seed keeps all of its own energy (excludeOtherSeeds)
   ECAL: hits in clusters 238, shared by two or more clusters 8 (10.0 of 289.2 GeV); sum of the fractions of a hit: 1.000000 to 1.000000; energy of the clusters 289.25 GeV = sum of fraction x energy 289.25 GeV
   HBHE: hits in clusters 1916, shared by two or more clusters 1198 (1244.2 of 2701.9 GeV); sum of the fractions of a hit: 1.000000 to 1.000000; energy of the clusters 2701.90 GeV = sum of fraction x energy 2701.90 GeV
   HF: hits in clusters 1367, shared by two or more clusters 12 (13.0 of 40821.6 GeV); sum of the fractions of a hit: 0.999999 to 1.000000; energy of the clusters 40821.59 GeV = sum of fraction x energy 40821.59 GeV
   ECAL topological cluster with 2 seeds, 9 crystals, 25.40 GeV: crystals (ix, iy), E [GeV], the fractions given to S1 (28,11), S2 (31,7); the signal in the crystal (Geant4) by particle
     the main particle of each seed crystal (Geant4): S1: pdg 22 E 3.6 GeV from 111 <- 5 <- -2, S2: pdg 22 E 44.3 GeV from 111 <- 10421 <- -521
     (31,7) seed  8.385 GeV: S1 0.000  S2 1.000 | signal 7.882: of S1 0.000, of S2 7.799, other 0.083 (pdg 310 E 20.6: 0.081, pdg 22 E 9.4: 0.002)
     (30,8)       4.080 GeV: S1 0.000  S2 1.000 | signal 4.129: of S1 0.000, of S2 2.724, other 1.404 (pdg 310 E 20.6: 1.403, pdg 22 E 9.4: 0.001)
     (30,7)       3.404 GeV: S1 0.000  S2 1.000 | signal 3.485: of S1 0.000, of S2 2.790, other 0.696 (pdg 310 E 20.6: 0.689, pdg 310 E 338.5: 0.007)
     (29,8)       2.865 GeV: S1 0.000  S2 1.000 | signal 2.934: of S1 0.002, of S2 2.892, other 0.040 (pdg 310 E 20.6: 0.039, pdg 22 E 9.4: 0.001)
     (28,11) seed  2.861 GeV: S1 1.000  S2 0.000 | signal 2.602: of S1 2.535, of S2 0.009, other 0.058 (pdg 22 E 15.6: 0.046, pdg 310 E 20.6: 0.011)
     (31,8)       2.144 GeV: S1 0.000  S2 1.000 | signal 2.029: of S1 0.000, of S2 1.963, other 0.066 (pdg 310 E 20.6: 0.065, pdg 22 E 9.4: 0.001)
     (27,10)       0.577 GeV: S1 1.000  S2 0.000 | signal 0.680: of S1 0.034, of S2 0.624, other 0.023 (pdg 310 E 20.6: 0.021, pdg 211 E 32.6: 0.001)
     (28,8)       0.562 GeV: S1 0.025  S2 0.975 | signal 0.370: of S1 0.002, of S2 0.335, other 0.032 (pdg 310 E 20.6: 0.032)
     (28,9)       0.525 GeV: S1 1.000  S2 0.000 | signal 0.435: of S1 0.006, of S2 0.408, other 0.020 (pdg 310 E 20.6: 0.018, pdg 211 E 32.6: 0.001)
     cluster S1: E 3.976 GeV (seed 2.861), eta -1.580, phi -2.084, 5 crystals
     cluster S2: E 21.426 GeV (seed 8.385), eta -1.557, phi -2.012, 7 crystals
   ECAL topological cluster with 2 seeds, 7 crystals, 11.80 GeV: crystals (ix, iy), E [GeV], the fractions given to S1 (34,7), S2 (34,10); the signal in the crystal (Geant4) by particle
     the main particle of each seed crystal (Geant4): S1: pdg 22 E 44.3 GeV from 111 <- 10421 <- -521, S2: pdg 22 E 9.4 GeV from 111 <- 5 <- -2
     (34,10) seed  4.550 GeV: S1 0.000  S2 1.000 | signal 4.517: of S1 0.002, of S2 4.495, other 0.019 (pdg 310 E 20.6: 0.012, pdg 22 E 7.9: 0.006)
     (33,10)       1.706 GeV: S1 0.000  S2 1.000 | signal 1.971: of S1 0.041, of S2 1.907, other 0.022 (pdg 310 E 20.6: 0.021, pdg 11 E 10.9: 0.001)
     (34,9)       1.531 GeV: S1 0.023  S2 0.977 | signal 1.273: of S1 0.007, of S2 1.233, other 0.033 (pdg 22 E 7.9: 0.033, pdg 310 E 20.6: 0.000)
     (34,7) seed  1.169 GeV: S1 1.000  S2 0.000 | signal 1.297: of S1 1.217, of S2 0.006, other 0.074 (pdg 22 E 7.9: 0.074, pdg 11 E 10.9: 0.001)
     (35,8)       1.128 GeV: S1 0.997  S2 0.003 | signal 0.876: of S1 0.055, of S2 0.023, other 0.798 (pdg 22 E 7.9: 0.798)
     (35,10)       1.086 GeV: S1 0.000  S2 1.000 | signal 0.219: of S1 0.004, of S2 0.214, other 0.001 (pdg 22 E 7.9: 0.001, pdg 11 E 10.9: 0.000)
     (34,8)       0.633 GeV: S1 0.987  S2 0.013 | signal 0.584: of S1 0.050, of S2 0.031, other 0.502 (pdg 22 E 7.9: 0.502)
     cluster S1: E 2.953 GeV (seed 1.169), eta -1.591, phi -1.930, 6 crystals
     cluster S2: E 8.849 GeV (seed 4.550), eta -1.631, phi -1.955, 6 crystals
   the b jet, a topological cluster of the HCAL: 2 seeds, 11 cells, 23.70 GeV, depth [2]
   the b jet, a topological cluster of the HCAL: 2 seeds, 4 cells, 3.61 GeV, depth [2]
   the b jet, a topological cluster of the HCAL: 2 seeds, 4 cells, 2.95 GeV, depth [4]
   worked example (the first above): cells (ieta, iphi, depth), E [GeV], the fractions given to the seeds S1 (-18,48,2), S2 (-18,50,2)
     (-18,48,2) seed 9.521 GeV: S1 1.000  S2 0.000
     (-19,48,2)      4.098 GeV: S1 1.000  S2 0.000
     (-18,47,2)      2.939 GeV: S1 1.000  S2 0.000
     (-20,48,2)      1.841 GeV: S1 1.000  S2 0.000
     (-17,47,2)      1.599 GeV: S1 1.000  S2 0.000
     (-20,49,2)      0.848 GeV: S1 0.985  S2 0.015
     (-18,50,2) seed 0.741 GeV: S1 0.000  S2 1.000
     (-17,51,2)      0.664 GeV: S1 0.000  S2 1.000
     (-18,51,2)      0.554 GeV: S1 0.000  S2 1.000
     (-18,49,2)      0.541 GeV: S1 0.952  S2 0.048
     (-18,46,2)      0.351 GeV: S1 1.000  S2 0.000
     cluster S1: E 21.700 GeV (seed 9.521), eta -1.548, phi -2.155, 10 cells
     cluster S2: E 1.998 GeV (seed 0.741), eta -1.523, phi -1.928, 7 cells

-- 4. The ECAL cluster corrections (particleFlowClusterECAL, CorrectedECALPFClusterProducer, PFClusterEMEnergyCorrector)
   EB: 141 clusters, raw 124.35 GeV, preshower 0.000 GeV, corrected 156.13 GeV (+31.78 GeV, +25.6%)
     categories (selective-readout flag of the seed tower, then pT): FR pT 2.5-6 1, FR pT<2.5 19, ZS 121
     raw E    0-  1 GeV: 108 clusters, response exp(mean) 1.257 (1.249 to 1.330)
     raw E    1-  2 GeV:  26 clusters, response exp(mean) 1.262 (1.241 to 1.330)
     raw E    2-  5 GeV:   7 clusters, response exp(mean) 1.237 (1.228 to 1.258)
   EE: 60 clusters, raw 164.90 GeV, preshower 0.084 GeV, corrected 201.05 GeV (+36.15 GeV, +21.9%)
     categories (selective-readout flag of the seed tower, then pT): FR pT 2.5-6 2, FR pT<2.5 8, FR pT>6 1, ZS 49
     raw E    0-  1 GeV:  12 clusters, response exp(mean) 1.258 (1.251 to 1.267)
     raw E    1-  2 GeV:  24 clusters, response exp(mean) 1.257 (1.250 to 1.268)
     raw E    2-  5 GeV:  19 clusters, response exp(mean) 1.254 (1.228 to 1.268)
     raw E    5- 10 GeV:   3 clusters, response exp(mean) 1.225 (1.165 to 1.258)
     raw E   10-100 GeV:   2 clusters, response exp(mean) 1.113 (1.090 to 1.135)
   the b jet: the ECAL clusters within Delta R < 0.4 (raw, preshower, flag, response, corrected; the signal of Geant4 in its crystals, weighted by the fractions; its main particle: pdg, generator energy, its ECAL energy in Geant4)
     EE E  21.43 ps 0.000 flag 3 FR pT>6     resp 1.090 ->  23.35 | eta -1.557 phi -2.012 hits  7 | signal  20.82; main pdg 22 E_gen 44.3 (18.50 here of 39.45 in the ECAL), from 111 <- 10421 <- -521
     EE E  13.64 ps 0.000 flag 3 FR pT 2.5-6 resp 1.135 ->  15.48 | eta -1.636 phi -2.110 hits  1 | signal  12.78; main pdg 22 E_gen 15.6 (12.70 here of 15.33 in the ECAL), from 111 <- 5 <- -2
     EE E   8.85 ps 0.000 flag 3 FR pT 2.5-6 resp 1.165 ->  10.31 | eta -1.631 phi -1.955 hits  6 | signal   7.96; main pdg 22 E_gen 9.4 (7.82 here of 9.03 in the ECAL), from 111 <- 5 <- -2
     EE E   4.90 ps 0.000 flag 3 FR pT<2.5   resp 1.228 ->   6.02 | eta -1.571 phi -2.276 hits  3 | signal   4.77; main pdg 22 E_gen 44.3 (4.73 here of 39.45 in the ECAL), from 111 <- 10421 <- -521
     EE E   4.56 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   5.70 | eta -1.560 phi -2.177 hits  2 | signal   4.18; main pdg 22 E_gen 44.3 (4.15 here of 39.45 in the ECAL), from 111 <- 10421 <- -521
     EB E   4.22 ps 0.000 flag 3 FR pT<2.5   resp 1.230 ->   5.19 | eta -1.423 phi -2.305 hits  2 | signal   4.45; main pdg 22 E_gen 5.2 (4.45 here of 5.15 in the ECAL), from 111 <- 5 <- -2
     EE E   3.98 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   4.97 | eta -1.580 phi -2.084 hits  5 | signal   3.73; main pdg 22 E_gen 3.6 (2.58 here of 3.46 in the ECAL), from 111 <- 5 <- -2
     EE E   2.95 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   3.69 | eta -1.591 phi -1.930 hits  6 | signal   2.78; main pdg 22 E_gen 7.9 (1.37 here of 5.85 in the ECAL), from 111 <- 5 <- -2
     EE E   2.83 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   3.54 | eta -1.522 phi -2.145 hits  2 | signal   2.68; main pdg 211 E_gen 32.6 (2.67 here of 3.45 in the ECAL), from 213 <- 421 <- 10421
     EE E   1.26 ps 0.001 flag 1 ZS          resp 1.260 ->   1.59 | eta -1.697 phi -1.805 hits  1 | signal   0.11; main pdg 310 E_gen 20.6 (0.08 here of 10.15 in the ECAL), from -311 <- -323 <- 421
     EE E   1.24 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   1.55 | eta -1.602 phi -2.039 hits  1 | signal   1.64; main pdg 310 E_gen 20.6 (1.58 here of 10.15 in the ECAL), from -311 <- -323 <- 421
     EE E   1.22 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   1.52 | eta -1.589 phi -1.802 hits  1 | signal   0.87; main pdg 22 E_gen 7.9 (0.86 here of 5.85 in the ECAL), from 111 <- 5 <- -2
     EB E   1.06 ps 0.000 flag 1 ZS          resp 1.252 ->   1.32 | eta -1.475 phi -1.877 hits  1 | signal   1.04; main pdg 11 E_gen 10.9 (1.04 here of 7.39 in the ECAL), from -521 <- 5 <- -2
     EB E   1.03 ps 0.000 flag 1 ZS          resp 1.249 ->   1.28 | eta -1.423 phi -2.070 hits  1 | signal   1.18; main pdg 11 E_gen 10.9 (1.17 here of 7.39 in the ECAL), from -521 <- 5 <- -2
     EB E   0.86 ps 0.000 flag 1 ZS          resp 1.255 ->   1.08 | eta -1.458 phi -1.911 hits  1 | signal   0.00; main pdg 0 E_gen 0.0 (0.00 here of 1.33 in the ECAL), from 
   b jet sum: raw 74.01 GeV (E_T 29.42), corrected 86.60 GeV (E_T 34.46); the signal in their crystals 68.97 GeV

-- 5. HCAL depths merged (particleFlowClusterHCAL, PFMultiDepthClusterizer), HF, HO, PS clusters
   HBHE depth clusters 632 (2701.90 GeV) -> HCAL clusters 197 (2701.90 GeV); HCAL clusters by the number of depths they hold: 1: 69, 2: 53, 3: 30, 4: 17, 5: 8, 6: 6, 7: 14
   b jet: depth clusters 15 (72.69 GeV, E_T 29.70) -> HCAL clusters 3 (67.93 GeV, E_T 27.56)
     HCAL cluster 36.77 GeV at eta -1.592 phi -2.163, 21 cells, depths {1: 5, 2: 13, 3: 1, 4: 2}
     HCAL cluster 29.11 GeV at eta -1.523 phi -1.917, 15 cells, depths {1: 5, 2: 7, 3: 1, 4: 1, 5: 1}
     HCAL cluster 2.05 GeV at eta -1.262 phi -2.069, 3 cells, depths {2: 3}
   HF_EM clusters 662 (15052.2 GeV); in the bbar jet 15 (983.0 GeV, E_T 45.48), the largest 637.4, 61.0, 50.4, 42.7 GeV
   HF_HAD clusters 693 (25769.4 GeV); in the bbar jet 16 (2213.8 GeV, E_T 104.51), the largest 1256.9, 230.1, 204.2, 138.3 GeV
   HO clusters 6 (2.13 GeV); PS clusters PS1 1821, PS2 1893 (1.8517 GeV)
   preshower clusters associated to endcap ECAL clusters: 129 pairs, 32 ECAL clusters, 0.0842 GeV

-- 6. Ledger (ledger_19_PFCluster.txt)
   == ledger_19_PFCluster: the calorimeter energy in particle-flow clusters, event 1:1:1, the mixed event
   
   -- 1. Energy [GeV]: the rec-hits of chapter 15 -> PF rec-hits (thresholds) -> in clusters (no seed in reach: dropped) -> after the ECAL correction
          rec-hits   PF rec-hits   in clusters   corrected    change
   EB        172.3         124.3         124.3       156.1     -16.1   (-9.4%)
   EE        439.5         165.7         164.9       201.1    -238.4   (-54.3%)
   HB        660.6         269.0         198.0       198.0    -462.6   (-70.0%)
   HE       2690.3        2513.9        2503.9      2503.9    -186.4   (-6.9%)
   HF      40617.7       40826.3       40821.6     40821.6    +203.9   (+0.5%)
   HO          2.2           2.2           2.1         2.1      -0.1   (-3.3%)
   all     44582.5       43901.5       43814.9     43882.8    -699.7   (-1.6%)
   (HB, HE: the clusters of particleFlowClusterHBHE, by the layer of their seed; EE corrected includes the preshower energy of its clusters; PS PF rec-hits 1.9580 GeV)
   
   -- 2. The two jets of the signal: E_T within Delta R < 0.4 of the generator jet [GeV] (rec-hits and PF rec-hits by cell; clusters by their position)
   b    jet: rec-hits 74.1 -> PF rec-hits 62.2 -> in clusters, by cell 61.4; clusters by position 59.1 -> corrected 64.2
   bbar jet: rec-hits 152.9 -> PF rec-hits 152.1 -> in clusters, by cell 152.1; clusters by position 150.0 -> corrected 150.0
   
   -- 3. Counts
          rec-hits   PF rec-hits   topological   seeds = clusters
   ECAL       1382           240           199           201
   HBHE       6966          2061           209           632   (merged over the depths: 197)
   HF         1728          1373             -          1355
   HO           11             8             -             6
   ## ledger EB=156.1 EE=201.1 HB=198.0 HE=2503.9 HF=40821.6 HO=2.13 all_rechits=44582.5 all_corrected=43882.8 bjet_ET=64.2 bbarjet_ET=150.0
```

```
etaphi page: E_T of the PF clusters ECAL 178.0 GeV, HCAL 579.1 GeV, HF 1310.4 GeV, HO 1.6 GeV
  page pf_19_PFCluster_threshold_run1_event1.png
  page pf_19_PFCluster_ecal_run1_event1.png
  page pf_19_PFCluster_hcal_run1_event1.png
  page pf_19_PFCluster_ecalcorr_run1_event1.png
  page pf_19_PFCluster_hf_run1_event1.png
  page pf_19_PFCluster_etaphi_run1_event1.png
```

Notes:
- The numbers of the text that are derived from these: the thresholds remove 947.6 GeV (EB 47.92 + EE 273.75 + HB
  391.60 + HE 176.40 + HF 57.89); the PF rec-hits that no seed reaches 86.6 GeV (43901.5 - 43814.9); the ECAL
  correction adds 67.9 GeV (43882.8 - 43814.9); without the HF the loss is 903.6 of 3964.8 GeV. The mean energy of a
  rec-hit: HE 2690.31 / 4448 = 0.60 GeV, HB 660.58 / 2518 = 0.26 GeV.
- The Gaussian of the sharing at one and two crystals of the endcap (2.9 cm): exp(-0.5 (2.9/1.5)^2) = 0.15,
  exp(-0.5 (5.8/1.5)^2) = 0.0006.
- The K0S of 20.6 GeV in the cluster S2 of the first example: 0.081 + 1.403 + 0.689 + 0.039 + 0.065 + 0.975 x 0.032 =
  2.31 GeV; the converted photon in the cluster S1 of the second example: 1.217 + 0.997 x 0.055 + 0.987 x 0.050 + ... =
  1.3 GeV.
- The photons of the b jet (`<-` chains of the numbers): the photon of 44.3 GeV from a pi0 of the decay of the
  `D_0^*(2300)^0` (pdg 10421) of the B- (chapter 18); the photons of 15.6, 9.4, 7.9, 5.2 and 3.6 GeV from pi0 of the b
  fragmentation (`111 <- 5`).

### 4.3 The parameters (`params_19_PFCluster.txt`)

| module | parameter | value |
|---|---|---|
| `particleFlowRecHitECAL` (`PFEBRecHitCreator`, `PFEERecHitCreator`) | `qualityTests`: `PFRecHitQTestDBThreshold` (`applySelectionsToAllCrystals`), `PFRecHitQTestECAL` (`cleaningThreshold`, `skipTTRecoveredHits`, `timingCleaning`, `topologicalCleaning`) | True; 2.0 GeV, True, True, True |
| `particleFlowRecHitHBHE` | `PFRecHitQTestHCALThresholdVsDepth` with `usePFThresholdsFromDB` (python cuts not read) | True (HB python 0.1, 0.2, 0.3, 0.3) |
| `particleFlowRecHitHF` (`PFHFRecHitCreator`) | thresholds of depth 1, 2; `thresh_HF`; `HFCalib29`; `LongFibre_Cut`, `LongFibre_Fraction`, `ShortFibre_Cut`, `ShortFibre_Fraction` | 1.2, 1.8 GeV; 0.4 GeV; 1.07; 120 GeV, 0.1, 60 GeV, 0.01 |
| `particleFlowRecHitHO`, `PS` | `PFRecHitQTestThreshold`; `PFRecHitQTestES` (`topologicalCleaning`) | 0.05 GeV, 0 GeV; True |
| `particleFlowClusterECALUncorrected` | seeds (`LocalMaximumSeedFinder`, `nNeighbours`): EB, EE; gathering EB, EE; `showerSigma`; `excludeOtherSeeds`; `maxIterations`; `stoppingTolerance`; `posCalcNCrystals`; `usePFThresholdsFromDB` | 8: 0.23 GeV, 0.6 GeV and pT 0.15 GeV; 0.08, 0.3 GeV; 1.5 cm; True; 50; 1e-08; 9; False |
| `particleFlowClusterHBHE` | `nNeighbours`; seeds and gathering; `showerSigma`; `posCalcNCrystals`; `usePFThresholdsFromDB` | 4; from `HcalPFCuts` (python 0.125, 0.25, 0.35, 0.35 / 0.1, 0.2, 0.3, 0.3 not read); 10 cm; 5; True |
| `particleFlowClusterHCAL` (`PFMultiDepthClusterizer`) | `nSigmaEta`, `nSigmaPhi`, `minFractionToKeep` | 2.0, 2.0, 1e-07 |
| `particleFlowClusterHF` | `nNeighbours`; seeds; gathering; `showerSigma` | 0; 1.4 GeV; 0.8 GeV; 10 cm |
| `particleFlowClusterHO`, `PS` | seeds; gathering; `showerSigma` | HO 0.08, 0.05 GeV, 10 cm; PS 0.00012, 0.00006 GeV, 0.3 cm |
| `particleFlowClusterECAL` (`CorrectedECALPFClusterProducer`) | `applyMVACorrections`, `srfAwareCorrection`, `maxPtForMVAEvaluation`, `autoDetectBunchSpacing`, `inputPS`, `minimumPSEnergy`, `skipPS` | True, True, 300 GeV, True, `particleFlowClusterPS`, 0, False |

The full effective configuration of the twelve modules, as the job ran them, is in `test/19_PFCluster/out/params_19_PFCluster.txt` (789 lines).

The C++ behind the parameters (`R` = `$CMSSW_RELEASE_BASE/src`, `P` = `R/RecoParticleFlow/PFClusterProducer`):
`P/interface/PFRecHitQTests.h` lines 82-84 (`hit.energy() > threshold`), 462-491 (the ECAL cleaning);
`P/plugins/LocalMaximumSeedFinder.cc` lines 95-210 (energy order, masking); `P/plugins/Basic2DGenericPFlowClusterizer.cc`
lines 206 (the stopping rule), 259 (`d2 = |delta|^2 / sigma^2`), 268-273 (`excludeOtherSeeds`; the weight
`E_cluster / recHitEnergyNorm * exp(-0.5 d2)`, normalised over the clusters), 325 (`minFractionToKeep`);
`P/src/PFClusterEMEnergyCorrector.cc` lines 25-33 (the bounds -0.336, 0.916 of the mean), 296-314 (`reducedHits`:
the crystals with energy in the 5x5 of the seed, at most 3; above `maxPtForMVAEvaluation` the energy given to the trees
is scaled to pT 300 GeV), 336-380 (the categories); `P/plugins/PFMultiDepthClusterizer.cc` lines 145-167 (the widths,
at least 0.1), 170-201 (a link to a deeper layer if Delta eta^2 / (w1^2 + w2^2) < 4 and the same in phi), 203-240 (one
link kept per cluster: the nearest layer, then the smallest distance, then the largest energy);
`P/interface/PFHFRecHitCreator.h` lines 107-167 (the HF combination); `R/RecoLocalCalo/EcalRecAlgos/src/ESRecHitSimAlgo.cc`
lines 255-280 (the preshower flags from the ratios of the three samples).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 19.2 | `pf_19_PFCluster_threshold_run1_event1.png` | 19.3.1: the ECAL and HB/HE rec-hits against eta, kept or dropped, with the threshold of their cell |
| 19.3 | `pf_19_PFCluster_ecal_run1_event1.png` | 19.3.2-4: the b jet in the ECAL: PF rec-hits, seeds, PF clusters with their truth and correction |
| 19.4 | `pf_19_PFCluster_ecalcorr_run1_event1.png` | 19.3.4: the response of the regression against the raw energy, by category |
| 19.5 | `pf_19_PFCluster_hcal_run1_event1.png` | 19.3.5: the b jet in the HCAL: towers, depth clusters, merged clusters |
| 19.6 | `pf_19_PFCluster_hf_run1_event1.png` | 19.3.5: the HF_EM and HF_HAD PF rec-hits and clusters of the bbar jet |
| 19.7 | `pf_19_PFCluster_etaphi_run1_event1.png` | 19.4: the PF clusters of the event in eta-phi |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The configurations compared (no cmsRun job; `process.dumpPython()` of every scheduled module of each, 689 in Phase-2,
793 in 2025, compared module by module):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root \
  --fileout file:p2.root --python_filename p2_reco_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root \
  --fileout file:r3.root --python_filename r3_reco_cfg.py --no_exec
cmsDriver.py step2 -s DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:@relvalRun4 \
  --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 ... --no_exec
conddb list 150X_mcRun4_realistic_v1 ; conddb list 150X_mcRun3_2025_realistic_v1
conddb dump 11b901848cf54cddeaca9b58305831a1cde5d9d5   # EcalPFRecHitThresholds_phase2_mixed
conddb dump 6bf33ca11214dec349a05af31b1f4af8526ffb30   # EcalPFRecHitThresholds_34sigma_TL235
```

The result of the comparison:

```
particleFlowRecHitECAL SAME; particleFlowRecHitHBHE SAME; particleFlowRecHitHF SAME; particleFlowRecHitHO SAME;
particleFlowRecHitPS SAME; particleFlowClusterECALUncorrected SAME; particleFlowClusterHBHE SAME;
particleFlowClusterHCAL SAME; particleFlowClusterHF SAME; particleFlowClusterHO SAME; particleFlowClusterPS SAME;
particleFlowClusterECAL DIFF (inputECAL: particleFlowTimeAssignerECAL in Phase-2, particleFlowClusterECALUncorrected in 2025)
EcalPFRecHitThresholdsRcd: 2025 EcalPFRecHitThresholds_34sigma_TL235 (2020-05-15), Phase-2 EcalPFRecHitThresholds_phase2_mixed (2019-04-18)
  barrel, 61200 crystals: Phase-2 median 0.5004, min 0.3237, max 1.2005 GeV; 2025 median 0.3814, min 0.1842, max 0.9114 GeV
  (2 crystals below 0.23 GeV in 2025, none in Phase-2)
HcalPFCutsRcd: 2025 HcalPFCuts_2025_mc (2024-11-13), Phase-2 HcalPFCuts_2023_V1.0_mc, not read (es_prefer_hcalHardcode)
```

The claims of section 19.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its conditions: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5).
- The PF clustering kept, the HGCAL added: the comparison above; `particleFlowCluster_cff.py` lines 72-76, 78-90;
  `particleFlowRecHitHGC_cfi.py` lines 25-29; `particleFlowClusterHGC_cfi.py` lines 47-55;
  `R/DataFormats/HGCalReco/interface/Trackster.h` lines 27-28; `R/RecoHGCal/TICL/python/iterativeTICL_cff.py` line 108;
  `R/RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py` lines 47-56; `particleFlowBlock_cfi.py` lines 15-37.
- The ECAL thresholds: `PFRecHitQTests.h` lines 82-84; the payload statistics above; `particleFlowClusterECALUncorrected_cfi.py`
  lines 43-46, 58-59, 70, 115, 133, 135; `R/SLHCUpgradeSimulations/Configuration/python/aging.py` lines 202-229.
- The HCAL thresholds: `particleFlowRecHitHBHE_cfi.py` lines 5, 54-58, 65-69; `particleFlowClusterHBHE_cfi.py` lines 10,
  138-142, 168-171; `R/CalibCalorimetry/HcalAlgos/src/HcalDbHardcode.cc` lines 181-215 (`makePFCut`: for the HB of
  Phase-2 0.1, 0.2, 0.3, 0.3 and seeds 0.125, 0.25, 0.35, 0.35 at lumi 0; the aged table for 300, 1000, 3000, 4500 /fb
  only if `iLumi` matches to 1e-6); `aging.py` lines 88-119; the 2025 values of `HcalPFCuts_2025_mc` from the cell
  dump of chapter 15 (section 4.2: 0.6 / 1.2 at |ieta| 16, 0.4, 0.4, 0.5 GeV in the HB, seeds 1.0 / 1.5, 0.6, 0.6, 0.8
  GeV; the payload itself has no XML converter for `conddb dump`); the `es_prefer_hcalHardcode` of the Phase-2 RECO and
  DIGI+HLT configurations (chapter 15, section 4.5).
- The HF: `particleFlowRecHitHF_cfi.py` lines 20, 30, 34; `particleFlowClusterHF_cfi.py` lines 39, 43, 56, 60;
  `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 41-64.
- The ECAL corrections: `particleFlowClusterECAL_cff.py` lines 8-12; `PFClusterEMEnergyCorrector.cc` lines 109-126,
  338-369; the labels mapped to `ecalPFClusterCorRun3_V0_*` (inserted 2021-11-29) in both global tags (`conddb list`);
  `R/SimCalorimetry/EcalSelectiveReadoutProducers/python/ecalDigis_cfi.py` line 26; `EcalSRSettings_TL1000_upgrade_8deg_mc`,
  `EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc`; `particleFlowClusterTimeAssigner_cfi.py` lines 5-8;
  `R/RecoParticleFlow/PFSimProducer/plugins/EcalBarrelClusterFastTimer.cc` lines 161-189;
  `R/SimCalorimetry/EcalSimProducers/python/ecalTimeDigiParameters_cff.py` line 4;
  `R/SimTracker/TrackAssociation/plugins/PerfectResolutionModel.cc` line 8.
- Not verified, and not claimed: what the Phase-2 thresholds would do to our event (no Phase-2 job was run: the text
  says "would" and "could"); the values of `HcalPFCuts_2023_V1.0_mc` (not read by either Phase-2 job).
