# [E+-] Chapter 27, MET: technical companion

The missing transverse momentum of PF and PUPPI, the Type-1 correction and the MET filters. ONE sample, the mixed event
(Rule H of the Constitution). A stage that adds and removes energy (Rule L2): the five sections of Rule B, B3 in one
subsection per ingredient. Script: `test/27_MET/run_27_MET.sh`; everything it produces goes to `test/27_MET/out/`.
Every number of `doc/chapter/chapter_27_MET.tex` is listed in section 4. All commands are run from `test/` of an
initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Inputs (Rule E):
`test/24_JEC/out/step8_MINIAOD_24_JEC.root`, `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`, and the cell dump
`test/15_CaloHit/out/dump_15_CaloHit.root` (position and PF threshold of the crystals).

## 1. The cmsDriver.py commands

None: `pfMet`, `puppiNoLep` and `pfMetPuppi` are made by the RECO job of chapter 15 (`RecoMET/Configuration/python/RecoPFMET_cff.py`),
`genMetTrue` and `genMetCalo` by the DIGI job of chapter 11 (process DIGI), the Type-1 correction, `slimmedMETs`,
`slimmedMETsPuppi`, DeepMET and the 27 MET flags by the PAT job of chapter 24 (`chapter_24_JEC.md`, section 1).

## 2. The cmsRun on the python config: the small job

```
cd $J/test/27_MET/out
cmsRun ../laser_27_MET_cfg.py gt=auto:phase1_2025_realistic input=file:$J/test/15_CaloHit/out/step7_RECO_15_CaloHit.root \
  > laser_27_MET.log 2>&1        # 19 s
```

`laser_27_MET_cfg.py`:

```python
# laser_27_MET_cfg.py: the MET flag our event fails, Flag_ecalLaserCorrFilter, run again with its reasons printed.
#   cmsRun laser_27_MET_cfg.py gt=<global tag> input=file:step7_RECO_15_CaloHit.root
# The PAT job of chapter 24 stores only the decision of each MET flag (TriggerResults of the process PAT). This job runs
# the module of the flag, EcalLaserCorrFilter (RecoMET/METFilters/python/ecalLaserCorrFilter_cfi.py, the same parameters
# as in the PAT job) on the reduced ECAL rec-hits of the RECO file of chapter 15, with the laser corrections of the
# global tag of the book, in tagging mode (it never stops the event) and with Debug = True (it prints, for every
# rec-hit outside its window, the laser correction, the energy and the crystal). Three copies:
#   std    the filter as in the PAT job: the rec-hits above 10 GeV with a laser correction outside [0.3, 2] (EB),
#          [0.3, 20] (EE); one is enough to fail the event
#   all    the window closed (EBLaserMAX = EELaserMAX = 1e9 is never reached, EBLaserMIN = EELaserMIN = 1e9 is always
#          missed): every rec-hit above 10 GeV
#   every  the energy threshold removed too: every rec-hit of reducedEcalRecHitsEB/EE, with its laser correction
# The messages go to the log; met_27_MET.py reads them.
import sys
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

args = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
gt = args.get('gt', 'auto:phase1_2025_realistic')

process = cms.Process('LASER27', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, gt, '')
process.load('CalibCalorimetry.EcalLaserCorrection.ecalLaserCorrectionService_cfi')
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(args.get('input', 'file:step7_RECO_15_CaloHit.root')))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(1))

from RecoMET.METFilters.ecalLaserCorrFilter_cfi import ecalLaserCorrFilter
process.std = ecalLaserCorrFilter.clone(Debug=True, taggingMode=True)
process.all = ecalLaserCorrFilter.clone(Debug=True, taggingMode=True, EBLaserMIN=1e9, EELaserMIN=1e9)
process.every = ecalLaserCorrFilter.clone(Debug=True, taggingMode=True, EBLaserMIN=1e9, EELaserMIN=1e9,
                                          EBEnegyMIN=-1e9, EEEnegyMIN=-1e9)
process.p1 = cms.Path(process.std)
process.p2 = cms.Path(process.all)
process.p3 = cms.Path(process.every)

process.MessageLogger.cerr.threshold = 'INFO'
process.MessageLogger.cerr.INFO = cms.untracked.PSet(limit=cms.untracked.int32(0))
process.MessageLogger.cerr.EcalLaserCorrFilter = cms.untracked.PSet(limit=cms.untracked.int32(100000))
process.MessageLogger.cerr.FwkReport.reportEvery = 1
```

## 3. The analyzer configs

```
cd $J/test/27_MET/out
{ python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py pfMet puppiNoLep pfMetPuppi
  python3 ../../common/recoParams.py ../../11_DIGI/step3_DIGI_mixed_11_DIGI_cfg.py genMetTrue genParticlesForMETAllVisible genMetCalo
  python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py basicJetsForMet jetSelectorForMet \
    patPFMetT1T2Corr basicJetsForMetPuppi patPFMetT1T2CorrPuppi patMETs patMETsPuppi slimmedMETs slimmedMETsPuppi \
    deepMETsResponseTune ecalLaserCorrFilter; } > params_27_MET.txt
python3 ../met_27_MET.py ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  laser_27_MET.log ledger_27_MET.txt vectors_27_MET.txt ../../15_CaloHit/out/dump_15_CaloHit.root > met_27_MET.txt
python3 ../metPages_27_MET.py vectors_27_MET.txt $PWD/met_27_MET.pdf "<label>" > metpages_27_MET.log
```

- `met_27_MET.py` (FWLite):
  - section 0: the truth: the stable neutrinos and their mother; minus the sum of the visible stable particles
    (= `genMetTrue`); the same within |eta| < 5 (= `genMetCalo`, which also drops the muons: none here); the particles
    beyond |eta| = 5.
  - section 1: `pfMet` against minus the sum of the 2667 `particleFlow` candidates and of the 2667 packed candidates;
    the groups (charged with `fromPV() > 0`, charged with `fromPV() == 0`, photons, neutral hadrons, HF pdgId 1/2);
    the CHS MET (= `RawChs`) and the track MET (`pvAssociationQuality() >= 4 && vertexRef().key() == 0`,
    `PhysicsTools/PatUtils/python/tools/pfforTrkMET_cff.py` line 5; = `RawTrk`); the jets of the Type-1 and the
    unclustered rest.
  - section 2: minus the sum weighted by `puppiWeightNoLep()` (= `pfMetPuppi` up to the rounding of the packed
    weights) and by `puppiWeight()`; the weights; the groups; the leptons and their two weights; DeepMET.
  - section 3: the Type-1 by hand: every `patJets` / `patJetsPuppi` jet with `correctedP4('L3Absolute').pt() > 15` and
    charged + neutral EM fraction <= 0.9 adds `-(L123 - L1) x raw` (CHS, L1 = `correctedP4('L1FastJet')`) or
    `-(L123 - 1) x raw` (PUPPI); against the stored Type-1; the variants, the shifts, the significance.
  - section 4: the Flag_ paths of the `TriggerResults` of the process PAT; the messages of the small job (`std`,
    `all`, `every`); the flagged rec-hits in `reducedEcalRecHitsEE` (time, flags), their eta, phi and PF threshold
    from the cell dump of 15, whether they are PF rec-hits (`particleFlowRecHitECAL`) or in a PF cluster
    (`particleFlowClusterECAL`).
  - writes `ledger_27_MET.txt` and `vectors_27_MET.txt` (M: the MET vectors; N: the neutrino; G: the groups; J: the
    Type-1 jets; F: the flags; L: every ECAL rec-hit with its laser correction; C: the flagged crystals; K: the PUPPI
    jets above 10 GeV).
- `metPages_27_MET.py` (`test/common/recoDisplay.py`) draws `met_27_MET.pdf` and the PNGs
  `met_27_MET_<page>_run1_event1.png`, pages `raw`, `puppi`, `type1`, `filters`, `event`.

## 4. The tables

### 4.1 The ledger (`ledger_27_MET.txt`, in full)

```
== ledger_27_MET: the missing transverse momentum of the event 1:1:1 (MiniAOD of chapter 24)

-- 1. Energy: the sum of the transverse momenta seen, and what Type-1 adds to it [GeV]
   PF    sumEt raw 2904.37 -> Type-1 2941.94 (+37.56)
   PUPPI sumEt raw 343.17 -> Type-1 376.29 (+33.12)
   the generator: sumEt of the visible particles 491.47

-- 2. Found: each MET against the true one (genMetTrue 37.46 GeV at phi -2.098)
   MET                                     pT      phi   pT/true      dphi |MET-true|
   genMetTrue (the antineutrino)        37.46   -2.098     1.000     0.000       0.00
   raw PF (pfMet)                       60.80   -2.478     1.623    -0.380      29.48
   Type-1 PF (slimmedMETs)              42.50   -2.708     1.135    -0.610      24.50
   raw PUPPI                            42.95   -2.234     1.147    -0.136       7.73
   Type-1 PUPPI (slimmedMETsPuppi)      24.14   -2.079     0.644     0.019      13.33
   DeepMET response tune                32.37   -2.844     0.864    -0.746      25.88
   DeepMET resolution tune              26.62    2.996     0.711    -1.190      37.01

   flags: 26 of 27 pass; failed: Flag_ecalLaserCorrFilter
## ledger gen=37.46 pfraw=60.80 pft1=42.50 puppiraw=42.95 puppit1=24.14 flags=26/27
```

### 4.2 The numbers of the subsections (`met_27_MET.txt`, in full, and `metpages_27_MET.log`)

```
== met_27_MET: the missing transverse momentum of the event 1:1:1
   MiniAOD step8_MINIAOD_24_JEC.root; RECO step7_RECO_15_CaloHit.root

-- 0. The truth: what the generator says is missing (genParticles of the signal; the pileup has none)
   neutrino pdgId -12: pT 37.46 eta -1.588 phi -2.098 E 95.51, from -521
   sum of the 1 neutrinos:   37.46 GeV at phi -2.098 (px  -18.84, py  -32.37)
   minus the sum of the 633 visible stable particles:   37.46 GeV at phi -2.098 (px  -18.84, py  -32.37)
   genMetTrue: pT 37.46 phi -2.098 sumEt 491.47 (genParticlesForMETAllVisible: ignores 12, 14, 16 and BSM ids)
   genMetCalo: pT 35.36 phi -1.925 sumEt 460.62 (genCandidatesForMET: also ignores the muons; 0 stable muons)
   minus the sum of the 550 visible particles within |eta| < 5 (onlyFiducialParticles, GenSpecificAlgo.cc line 49):   35.36 GeV at phi -1.925 (px  -12.26, py  -33.17)
   the 83 visible particles beyond |eta| = 5: sum pT 30.86, their vector sum    6.63 GeV at phi -0.120 (px    6.59, py   -0.79)

-- 1. The raw PF MET: minus the vector sum of all PF candidates
   pfMet (RECO): pT 60.798 phi -2.4776 sumEt 2904.38
   by hand from particleFlow (2667 candidates):   60.80 GeV at phi -2.478 (px  -47.88, py  -37.47), sum pT 2893.36
   by hand from packedPFCandidates (2667, MiniAOD precision):   60.81 GeV at phi -2.477 (px  -47.88, py  -37.49)
   slimmedMETs raw: pT 60.799 phi -2.4775 sumEt 2904.37
   caloMet (RECO, the towers): pT 66.31 phi -2.414 sumEt 2137.15
   the groups (fromPV() of the packed candidate: 0 = another vertex; HF: pdgId 1, 2):
     group                  n    sum pT   minus their vector sum
     charged, from PV     688    556.84     84.95 GeV at phi  1.283 (px   24.14, py   81.45)
     charged, pileup      947    713.03     15.70 GeV at phi -0.156 (px   15.50, py   -2.44)
     photons              164    132.01     32.13 GeV at phi  0.630 (px   25.96, py   18.93)
     neutral hadrons       69    190.51     39.67 GeV at phi -1.924 (px  -13.72, py  -37.22)
     HF                   799   1301.01    139.98 GeV at phi -2.364 (px  -99.76, py  -98.20)
   raw PF MET minus genMetTrue:   29.48 GeV at phi -2.968 (px  -29.04, py   -5.10)
   without the charged pileup (the CHS candidates):   72.43 GeV at phi -2.637 (px  -63.38, py  -35.04); stored RawChs 72.42 at -2.636
   the charged with fromPV() > 0:   84.95 GeV at phi  1.283 (px   24.14, py   81.45)
   the charged of the track MET (pvAssociationQuality() >= 4 and vertexRef().key() == 0, pfforTrkMET_cff.py line 5): 79,   43.39 GeV at phi  1.140 (px   18.10, py   39.43); stored RawTrk 43.39 at 1.141

   the 9 CHS jets of the Type-1 (raw pT 19.7 to 146.6 GeV): minus their raw vector sum   35.58 GeV at phi -2.986 (px  -35.14, py   -5.53)
   the unclustered rest (raw MET minus that):   34.39 GeV at phi -1.950 (px  -12.73, py  -31.95)

-- 2. The PUPPI MET: minus the vector sum of the PF candidates weighted by puppiNoLep
   slimmedMETsPuppi raw: pT 42.954 phi -2.2335 sumEt 343.17
   by hand, puppiWeightNoLep x packed candidates:   43.03 GeV at phi -2.233 (px  -26.46, py  -33.93), sum w pT 342.67
   with the weights of the jets (puppiWeight) instead:   45.06 GeV at phi -2.305 (px  -30.18, py  -33.46)
   weights: 2538 at 0, 103 at 1, 26 between
     group                  n    sum pT  sum w pT   minus their weighted vector sum
     charged, from PV     688    556.84    157.89     57.59 GeV at phi  1.133 (px   24.39, py   52.17)
     charged, pileup      947    713.03      0.00      0.00 GeV at phi  0.000 (px    0.00, py    0.00)
     photons              164    132.01     23.74     19.32 GeV at phi  0.939 (px   11.41, py   15.59)
     neutral hadrons       69    190.51     30.03     11.39 GeV at phi  0.505 (px    9.96, py    5.51)
     HF                   799   1301.01    131.00    129.26 GeV at phi -2.164 (px  -72.22, py -107.20)
   the leptons (weight 1 in puppiNoLep, PuppiContainer.cc line 309):
     pdgId -13 pT   0.84 eta  2.055 phi  1.287 fromPV 2  puppiWeight 0.000  puppiWeightNoLep 1.000
     pdgId  11 pT  12.50 eta -1.565 phi -2.086 fromPV 2  puppiWeight 1.000  puppiWeightNoLep 1.000
     pdgId  11 pT   6.30 eta  0.395 phi -2.866 fromPV 2  puppiWeight 0.000  puppiWeightNoLep 1.000
     pdgId -13 pT   1.35 eta -2.042 phi  1.842 fromPV 2  puppiWeight 0.000  puppiWeightNoLep 1.000
     pdgId  13 pT   1.02 eta -2.092 phi -0.054 fromPV 2  puppiWeight 0.000  puppiWeightNoLep 1.000
     pdgId  13 pT   1.46 eta -1.884 phi  0.091 fromPV 2  puppiWeight 0.000  puppiWeightNoLep 1.000
   raw PUPPI MET minus genMetTrue:    7.73 GeV at phi -2.948 (px   -7.59, py   -1.49)
   DeepMET (stored in slimmedMETs): response tune 32.37 at -2.844, resolution tune 26.62 at 2.996

-- 3. The Type-1 correction: the JEC of the jets propagated to the MET
   CHS (patJets, 127 jets; offset L1FastJet): 9 jets enter
       i     raw    corr     eta     phi    EMf    muf  L1/raw L123/raw shift x shift y
       0  146.56  121.94  -3.762   1.000  0.006  0.000  0.8485  0.8320    1.31    2.04  gen jet 115.9
       1   73.62   79.03  -1.575  -2.077  0.481  0.000  0.9506  1.0734    4.38    7.91  gen jet 79.8
       2   32.08   28.51   0.417  -2.875  0.467  0.000  0.7929  0.8886    2.96    0.81  gen jet none
       3   36.69   25.45  -2.633   3.136  0.010  0.000  0.4869  0.6936    7.58   -0.04  gen jet 3.7
       4   38.26   22.23  -3.569  -0.078  0.060  0.000  0.4763  0.5811   -4.00    0.31  gen jet 4.6
       5   28.20   19.64  -2.620  -1.531  0.000  0.000  0.4849  0.6964   -0.24    5.96  gen jet none
       6   23.06   19.09   0.698  -0.313  0.138  0.000  0.7159  0.8277   -2.45    0.79  gen jet none
       7   19.70   16.07   1.200   2.473  0.042  0.000  0.6609  0.8156    2.39   -1.89  gen jet 13.8
       8   23.41   15.05  -2.609  -0.956  0.114  0.000  0.4475  0.6427   -2.64    3.73  gen jet 5.6
     just below or out: 14.93 at eta -2.15 (EMf 0.15); 13.46 at eta -3.95 (EMf 0.00); 13.31 at eta -2.05 (EMf 0.04); 12.79 at eta -2.15 (EMf 0.00)
     shift   21.72 GeV at phi  1.128 (px    9.31, py   19.62); of it the 3 jets without a generator jet:    7.57 GeV at phi  1.534 (px    0.28, py    7.56)
     raw   60.80 GeV at phi -2.478 (px  -47.88, py  -37.47) -> Type-1 by hand   42.50 GeV at phi -2.708 (px  -38.56, py  -17.85)
     stored Type-1: pT 42.495 phi -2.7082 sumEt 2941.94 (raw sumEt 2904.37)
     stored Type1XY    pT 38.96 phi -2.715
     stored Type01     pT 56.45 phi -2.577
     stored Type1Smear pT 56.58 phi -2.761
     the shifts of the Type-1 (uncertainties): JetEnUp 43.24, JetEnDown 41.78, JetResUp 55.61, JetResDown 40.95, UnclusteredEnUp 46.57, UnclusteredEnDown 39.40
     MET significance 1.169; covariance xx 1501.7 xy 38.6 yy 1591.2 GeV^2
   PUPPI (patJetsPuppi, 11 jets; offset none): 5 jets enter
       i     raw    corr     eta     phi    EMf    muf  L1/raw L123/raw shift x shift y
       0  124.47  126.74  -3.753   1.006  0.000  0.000  1.0000  1.0182   -1.21   -1.92  gen jet 115.9
       1   69.65   78.79  -1.575  -2.083  0.470  0.000  1.0000  1.1312    4.48    7.97  gen jet 79.8
       2   20.88   23.38   1.165   2.439  0.110  0.000  1.0000  1.1199    1.91   -1.62  gen jet 13.8
       3    7.45   17.19  -2.664  -1.587  0.000  0.000  1.0000  2.3078    0.16    9.74  gen jet none
       4    7.23   16.68  -2.711   2.993  0.000  0.000  1.0000  2.3078    9.35   -1.40  gen jet 3.7
     just below or out: 13.76 at eta -2.02 (EMf 0.00); 10.28 at eta 0.64 (EMf 0.00); 10.27 at eta 1.83 (EMf 0.00); 10.03 at eta 4.84 (EMf 0.00)
     shift   19.46 GeV at phi  0.716 (px   14.68, py   12.77); of it the 1 jets without a generator jet:    9.74 GeV at phi  1.554 (px    0.16, py    9.74)
     raw   42.95 GeV at phi -2.234 (px  -26.43, py  -33.86) -> Type-1 by hand   24.14 GeV at phi -2.079 (px  -11.75, py  -21.09)
     stored Type-1: pT 24.140 phi -2.0791 sumEt 376.29 (raw sumEt 343.17)
     stored Type1XY    pT 24.08 phi -2.071
     stored Type01     pT 39.44 phi -2.128
     stored Type1Smear pT 36.98 phi -2.161
     the shifts of the Type-1 (uncertainties): JetEnUp 24.59, JetEnDown 23.73, JetResUp 39.26, JetResDown 42.18, UnclusteredEnUp 23.56, UnclusteredEnDown 24.72
     MET significance 0.896; covariance xx 408.1 xy 129.2 yy 581.7 GeV^2
   rho: fixedGridRhoFastjetAll 39.565 (the L1 of the jets), fixedGridRhoAll 37.673 (the significance)

-- 4. The MET flags: the Flag_ paths of the PAT job (TriggerResults of the process PAT)
   Flag_HBHENoiseFilter                          pass
   Flag_HBHENoiseIsoFilter                       pass
   Flag_CSCTightHaloFilter                       pass
   Flag_CSCTightHaloTrkMuUnvetoFilter            pass
   Flag_CSCTightHalo2015Filter                   pass
   Flag_globalTightHalo2016Filter                pass
   Flag_globalSuperTightHalo2016Filter           pass
   Flag_HcalStripHaloFilter                      pass
   Flag_hcalLaserEventFilter                     pass
   Flag_EcalDeadCellTriggerPrimitiveFilter       pass
   Flag_EcalDeadCellBoundaryEnergyFilter         pass
   Flag_ecalBadCalibFilter                       pass
   Flag_goodVertices                             pass
   Flag_eeBadScFilter                            pass
   Flag_ecalLaserCorrFilter                      FAIL
   Flag_trkPOGFilters                            pass
   Flag_chargedHadronTrackResolutionFilter       pass
   Flag_muonBadTrackFilter                       pass
   Flag_BadChargedCandidateFilter                pass
   Flag_BadPFMuonFilter                          pass
   Flag_BadPFMuonDzFilter                        pass
   Flag_hfNoisyHitsFilter                        pass
   Flag_BadChargedCandidateSummer16Filter        pass
   Flag_BadPFMuonSummer16Filter                  pass
   Flag_trkPOG_manystripclus53X                  pass
   Flag_trkPOG_toomanystripclus53X               pass
   Flag_trkPOG_logErrorTooManyClusters           pass
   27 flags, 26 pass, failed: Flag_ecalLaserCorrFilter

   Flag_ecalLaserCorrFilter again (laser_27_MET_cfg.py, the laser corrections of the global tag):
   flagged (E > 10 GeV, laser correction outside [0.3, 2] in EB, [0.3, 20] in EE): 2
     EE laser correction  103.259  E  13.863 GeV  ix iy 41 43 z -1
     EE laser correction   75.589  E  10.379 GeV  ix iy 47 38 z -1
   all rec-hits above 10 GeV: 3
     EE laser correction    2.013  E  13.636 GeV  ix iy 28 13 z -1
     EE laser correction  103.259  E  13.863 GeV  ix iy 41 43 z -1
     EE laser correction   75.589  E  10.379 GeV  ix iy 47 38 z -1
   every EB rec-hit (reducedEcalRecHitsEB): 296, laser correction 1.147 to 2.507, median 1.376; outside [0.3, 2.0]: 14, of them above 10 GeV: 0
   every EE rec-hit (reducedEcalRecHitsEE): 505, laser correction 1.208 to 103.259, median 2.052; outside [0.3, 20.0]: 59, of them above 10 GeV: 2
   rec-hit ix 41 iy 43 z -1: E 13.863 GeV, time -17.89 ns, kOutOfTime 0, kWeird 0, kDiWeird 0
     eta -2.883 phi -2.473 (cell dump of 15); pT 1.55 GeV; PF threshold of the crystal 31.19 GeV (EcalPFRecHitThresholds); a PF rec-hit: False
   rec-hit ix 47 iy 38 z -1: E 10.379 GeV, time -9.47 ns, kOutOfTime 0, kWeird 0, kDiWeird 0
     eta -2.813 phi -1.845 (cell dump of 15); pT 1.24 GeV; PF threshold of the crystal 17.39 GeV (EcalPFRecHitThresholds); a PF rec-hit: False
   crystal ix 41 iy 43 z -1: in no PF cluster
     no PF cluster within 3 crystals
   crystal ix 47 iy 38 z -1: in no PF cluster
     no PF cluster within 3 crystals

== ledger_27_MET: the missing transverse momentum of the event 1:1:1 (MiniAOD of chapter 24)

-- 1. Energy: the sum of the transverse momenta seen, and what Type-1 adds to it [GeV]
   PF    sumEt raw 2904.37 -> Type-1 2941.94 (+37.56)
   PUPPI sumEt raw 343.17 -> Type-1 376.29 (+33.12)
   the generator: sumEt of the visible particles 491.47

-- 2. Found: each MET against the true one (genMetTrue 37.46 GeV at phi -2.098)
   MET                                     pT      phi   pT/true      dphi |MET-true|
   genMetTrue (the antineutrino)        37.46   -2.098     1.000     0.000       0.00
   raw PF (pfMet)                       60.80   -2.478     1.623    -0.380      29.48
   Type-1 PF (slimmedMETs)              42.50   -2.708     1.135    -0.610      24.50
   raw PUPPI                            42.95   -2.234     1.147    -0.136       7.73
   Type-1 PUPPI (slimmedMETsPuppi)      24.14   -2.079     0.644     0.019      13.33
   DeepMET response tune                32.37   -2.844     0.864    -0.746      25.88
   DeepMET resolution tune              26.62    2.996     0.711    -1.190      37.01

   flags: 26 of 27 pass; failed: Flag_ecalLaserCorrFilter
## ledger gen=37.46 pfraw=60.80 pft1=42.50 puppiraw=42.95 puppit1=24.14 flags=26/27
```

```
  pages: raw, puppi, type1, filters, event
```

Extra checks (scratch scripts, not part of the chapter run):

- the charged candidates by `fromPV()` with their `puppiWeightNoLep`: 0: 947, 713.03 GeV, all at weight 0;
  1: 600, 437.80 GeV, 574 at 0, 19 at 1, 7 between (sum w pT 43.95); 2: 26, 62.90 GeV, 10 at 0, 16 at 1;
  3: 62, 56.14 GeV, all at 1.
- the 13.64 GeV rec-hit (ix 28, iy 13, EE-) is in PF cluster 0 (13.64 GeV, eta -1.636, phi -2.110), inside the b jet.
- `particleFlowClusterECAL` of the RECO file: 201 clusters, 246 hits (86 in EE); none in the 11 x 11 crystals around
  ix 44, iy 40 of EE- (both flagged crystals), where `reducedEcalRecHitsEE` holds, besides the two, eight rec-hits
  above 0.3 GeV (0.48 to 6.67 GeV) with times from -25 to +25 ns, none in a PF cluster.

### 4.3 The parameters (`params_27_MET.txt`)

| module | parameter | value |
|---|---|---|
| `pfMet` (PFMETProducer) | `src`, `applyWeight`, `globalThreshold` | `particleFlow`, False, 0 |
| `pfMetPuppi` | `src`, `applyWeight`, `srcWeights` | `particleFlow`, True, `puppiNoLep` |
| `puppiNoLep` | `puppiNoLep` | True (`CommonTools/PileupAlgos/python/Puppi_cff.py` lines 107-109); leptons id 3 (`PuppiProducer.cc` lines 197, 209), weight 1 (`PuppiContainer.cc` lines 308-310) |
| `genMetTrue` | `src`, `onlyFiducialParticles` | `genParticlesForMETAllVisible` (ignores 12, 14, 16 and BSM invisibles, `GenMETParticles_cff.py` lines 37-53), False |
| `genMetCalo` | `src`, `onlyFiducialParticles` | `genCandidatesForMET` (also 13), True: abs(eta) < 5 (`GenSpecificAlgo.cc` line 49) |
| `basicJetsForMet` (PATJetCleanerForType1MET) | `src`, `type1JetPtThreshold`, `skipEM`, `skipEMfractionThreshold`, `skipMuons`, `skipMuonSelection` | `patJets`, 15, True, 0.9, True, `isGlobalMuon \| isStandAloneMuon` |
| `jetSelectorForMet` | `cut` | `pt>15 && abs(eta)<9.9` |
| `patPFMetT1T2Corr` | `src`, `jetCorrLabel`, `offsetCorrLabel`, `jetCorrLabelRes` | `cleanedPatJets`, `L3Absolute`, `L1FastJet`, `L2L3Residual` (data only) |
| `patPFMetT1T2CorrPuppi` | `src`, `offsetCorrLabel` | `cleanedPatJetsPuppi`, `""` (no offset level) |
| `cleanedPatJets` | `checkOverlaps` | electrons, muons, byDeltaR 0.5, `requireNoOverlaps = False` |
| `patMETs` | `metSource`, `computeMETSignificance`, `srcJetResPt`, `srcRho`, `parameters` | `pfMetT1`, True, `AK4PFchs_pt`, `fixedGridRhoAll`, jeta 0.8 1.3 1.9 2.5, jpar 1.39 1.26 1.21 1.23 1.28, pjpar -0.2586 0.6173 |
| `slimmedMETs` / `slimmedMETsPuppi` | `src`, `addDeepMETs` | `patMETs` / `patMETsPuppi`, True |
| `ecalLaserCorrFilter` | `EB/EERecHitSource`, `EBLaserMIN/MAX`, `EELaserMIN/MAX`, `EB/EEEnegyMIN`, `taggingMode` | `reducedEcalRecHitsEB/EE`, 0.3/2.0, 0.3/20.0, 10/10 GeV, False (`ecalLaserCorrFilter_cfi.py` lines 6-15) |
| global tag | `EcalLaserAPDPNRatiosRcd` | `EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc` (`conddb list 150X_mcRun3_2025_realistic_v1`) |
| `allMetFilterPaths` | | the 27 flags (`PhysicsTools/PatAlgos/python/slimming/metFilterPaths_cff.py` lines 47-50) |

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 27.2 | `met_27_MET_raw_run1_event1.png` | the raw PF MET as a chain of groups of candidates, against `genMetTrue` |
| 27.3 | `met_27_MET_puppi_run1_event1.png` | the same with the weights of `puppiNoLep`; the raw PF MET and DeepMET |
| 27.4 | `met_27_MET_type1_run1_event1.png` | from the raw MET to the Type-1 MET, jet by jet, PF and PUPPI |
| 27.5 | `met_27_MET_filters_run1_event1.png` | the ECAL rec-hits: laser correction against energy; the 27 flags |
| 27.6 | `met_27_MET_event_run1_event1.png` | the ledger display: the PUPPI jets as vectors and every MET |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 27.5 were read from the files of the event with FWLite (PyROOT under cmsenv):
`slimmedMETs`, `slimmedMETsPuppi`, `patJets`, `patJetsPuppi`, `fixedGridRhoAll`, `fixedGridRhoFastjetAll` and the
`TriggerResults` of process PAT from `test/24_JEC/out/step8_MINIAOD_24_JEC.root` (event 1:1:1); `pfMet`, `particleFlow`,
`gedPhotons`, `gedGsfElectrons`, `muons` (RECO) and `genMetTrue` (DIGI) from `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.
The scripts (`eventMET.py`, `metSig.py`, `type1.py`, `lowjets.py`) are described below.

The configurations compared (no cmsRun job on the event; `process.dumpPython()` of every module, ES producer and PSet of
each, compared label by label: 3246 SAME, 405 DIFF, 40 only Phase-2, 16 only 2025; the scheduled part checked with
`process.schedule_().moduleNames()`, which includes the tasks of the paths and of the schedule):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root --no_exec      # p2_recopatnano_cfg.py
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root --no_exec      # r3_recopatnano_cfg.py
python3 dumpmods.py p2_recopatnano_cfg.py p2mods ; python3 dumpmods.py r3_recopatnano_cfg.py r3mods ; compare.py
python3 scheduled.py <cfg> hcalnoise HBHENoiseFilter ... pfTICL          # scheduled or not, and the Flag_ paths
conddb list 150X_mcRun4_realistic_v1 ; conddb list 150X_mcRun3_2025_realistic_v1   # grep JetResolution, EcalLaser
conddb list JR_<tag>                                                                 # IOVs, insertion, hashes below
cmsRun jerDump_cfg.py gt=auto:phase2_realistic_T33 tag=p2   # JetResolutionDBReader / JetResolutionScaleFactorDBReader,
cmsRun jerDump_cfg.py gt=auto:phase1_2025_realistic tag=r3  #   saveFile=True: AK4PFchs_pt/_phi, AK4PFPuppi_pt/_phi, SF
cmsRun jecDump_cfg.py gt=auto:phase2_realistic_T33 tag=p2   # JetCorrectorDBReader, createTextFile=True: AK4PFchs,
cmsRun jecDump_cfg.py gt=auto:phase1_2025_realistic tag=r3  #   AK4PFPuppi, one file per level
cmsRun laserCheck_cfg.py gt=auto:phase1_2025_realistic ; cmsRun laserCheck_cfg.py gt=auto:phase2_realistic_T33
python3 eventMET.py ; python3 metSig.py ; python3 type1.py ; python3 lowjets.py ; python3 parseLaser.py laser_*.log
```

`jerDump_cfg.py` and `jecDump_cfg.py` are an `EmptySource` (run 1, one event) with the `GlobalTag` of the key and the
release's readers (`R/CondTools/JetMET/plugins/JetResolutionDBReader.cc`, lines 61-85 and 91-113: `era`, `label`,
`saveFile` writes `<era>_<label>.txt`; `JetCorrectorDBReader.cc` as in chapter 24). `laserCheck_cfg.py` reads the RECO
file of chapter 15 and runs the release's `EcalLaserCorrFilter` (the `ecalLaserCorrFilter_cfi` of both dumps, plus
`Debug=True`, `taggingMode=True`) with `EcalLaserCorrectionService` (`ecalLaserCorrectionService_cfi`, the same
`maxExtrapolationTimeInSec = 0` as both dumps) and the laser payloads of the given global tag; two clones with
`EBLaserMIN = EELaserMIN = 1e9` print the laser correction of every rec-hit above 10 GeV and of every rec-hit. This
evaluates the payloads at the crystals of our event; it is not a Phase-2 job. `metSig.py` redoes
`metsig::METSignificance::getCovariance` (`R/RecoMET/METAlgorithms/src/METSignificance.cc`, lines 46-181) with
`JME::JetResolution` built from the text files (`libJetMETCorrectionsModules`). `type1.py` redoes the Type-1 sum of
`PFJetMETcorrInputProducerT.h` with the stored correction factors and with `FactorizedJetCorrector` on the text files.

The result of the comparison:

```
labels naming the MET (/met/i, minus metadata|parametr|geometr|symmetr|meter|calorimetr): 365 = 354 modules + 11 PSets
  363 SAME, 2 DIFF: deepMETsResolutionTune, deepMETsResponseTune
    graph_path deepmet/deepmet_v1_2018 (resp: deepmet_resp_v1_2018) -> deepmet_phase2/deepmet_v1_phase2 (deepmet_resp_v1_phase2)
    max_n_pf 4500 -> 12500;   pf_src packedPFCandidates (inputCollection particleFlow) in both
  SAME among them: pfMet (src particleFlow, srcWeights ""), pfMetPuppi (applyWeight True, srcWeights puppiNoLep),
    corrPfMetType1, corrPfMetType1Puppi, pfMetT1, pfMetT1Puppi, patPFMet, patPFMetPuppi, patMETs (metSource pfMetT1),
    patMETsPuppi (metSource pfMetT1Puppi), basicJetsForMet(Puppi), jetSelectorForMet(Puppi) (pt>15 && abs(eta)<9.9),
    cleanedPatJets(Puppi), patPFMetT1T2Corr(Puppi), patPFMetT1(Puppi), patPFMetTxyCorr, patPFMetT1Smear..., slimmedMETs,
    slimmedMETsPuppi, METSignificanceParams, fixedGridRhoAll, fixedGridRhoFastjetAll
  patMETs / patMETsPuppi: computeMETSignificance True, srcRho fixedGridRhoAll, srcJetResPt AK4PFchs_pt / AK4PFPuppi_pt,
    srcJetResPhi ..._phi, srcJetSF AK4PFchs / AK4PFPuppi, srcJets cleanedPatJets(Puppi),
    srcLeptons pfeGammaToCandidate:electrons, selectedPatMuons, pfeGammaToCandidate:photons (selectedPatElectrons /
    selectedPatPhotons: cut ''), parameters jetThreshold 15, dRMatch 0.4, jeta 0.8 1.3 1.9 2.5,
    jpar 1.39 1.26 1.21 1.23 1.28, pjpar -0.2586 0.6173
  corrPfMetType1: src ak4PFJetsCHS, offset ak4PFCHSL1FastjetCorrector, jetCorr ak4PFCHSL1FastL2L3Corrector,
    type1JetPtThreshold 15, skipEM True 0.9, skipMuons True 'isGlobalMuon | isStandAloneMuon'
  corrPfMetType1Puppi: src ak4PFJetsPuppi, offset ak4PFPuppiL1FastjetCorrector, the same cuts
  patPFMetT1T2Corr: src cleanedPatJets, offset L1FastJet, jet L3Absolute; patPFMetT1T2CorrPuppi: offset '' (none)
  no parameter of any Type-1 module selects pileup jets
DIFF that matter here: puppi, puppiNoLep, packedpuppi, packedpuppiNoLep (DeltaZCut 0.1 vs 0.3, EtaMinUseDeltaZ 4.0 vs
  2.4, regions as in section 22.5); particleFlowTmp (Phase-2: PFCandidateListMerger of particleFlowTmpBarrel and pfTICL;
  pfTICL scheduled only in Phase-2); EcalDeadCellTriggerPrimitiveFilter (doEEfilter False vs True);
  CaloGeometryBuilder (SelectedCalos Phase-2: HCAL ZDC EcalBarrel TOWER HGCalEESensitive HGCalHESiliconSensitive
  HGCalHEScintillatorSensitive; 2025: ... EcalEndcap EcalPreshower TOWER)
GlobalTag toGet: no JetResolutionRcd / JetResolutionScaleFactorRcd / Ecal laser override in either config
```

The MET flags (the 29 modules of `metFilterPathsTask`: 28 SAME, 1 DIFF; the 27 `Flag_` paths of the schedule, same
names in both; `Flag_trackingFailureFilter` is defined but not in the schedule of either):

```
path                               2025 (r3_recopatnano_cfg.py)                         Phase-2
Flag_HBHENoiseFilter               HBHENoiseFilterResultProducer+HBHENoiseFilter         cms.Path()   (empty)
Flag_HBHENoiseIsoFilter            HBHENoiseFilterResultProducer+HBHENoiseIsoFilter      cms.Path()   (empty)
Flag_eeBadScFilter                 eeBadScFilter                                         cms.Path()   (empty)
Flag_trkPOG_manystripclus53X       ~manystripclus53X                                     cms.Path()   (empty)
Flag_trkPOG_toomanystripclus53X    ~toomanystripclus53X                                  cms.Path()   (empty)
Flag_trkPOGFilters                 trkPOGFilters                                         ~logErrorTooManyClusters
the other 21 paths                 identical
scheduled in 2025, defined but not scheduled in Phase-2: hcalnoise, HBHENoiseFilterResultProducer, HBHENoiseFilter,
  HBHENoiseIsoFilter, eeBadScFilter, manystripclus53X, toomanystripclus53X
EcalHaloData, HcalHaloData, CSCHaloData, GlobalHaloData, BeamHaloSummary, ecalBadCalibFilter, ecalLaserCorrFilter,
  EcalDeadCellTriggerPrimitiveFilter, EcalDeadCellBoundaryEnergyFilter, hfNoisyHitsFilter: scheduled in both
EcalDeadCellTriggerPrimitiveFilter: tpDigiCollection ecalTPSkimNA (no such module in either config) -> rec-hit method
ecalBadCalibFilter (SAME): EcalRecHitSource reducedEcalRecHitsEE, ecalMinEt 50, 35 baddetEcal DetIds; decoded
  (det = id>>28, subdet = (id>>25)&7, zside bit 14): all det 3 (ECAL) subdet 2 (EE), 18 with z = -1, 17 with z = +1
modifiers chosen (Modifier._isChosen() after cms.Process(..., era)):
  Run3_2025      run2_common True  phase2_common False phase2_hgcal False phase2_hcal False
  Phase2C17I13M9 run2_common True  phase2_common True  phase2_hgcal True  phase2_hcal True
```

The decisions of our event (`TriggerResults` of process PAT in the MiniAOD of chapter 24, `eventMET.txt`): 27 paths,
26 accept; `Flag_ecalLaserCorrFilter` fails (state 2). `laser_r3.log` / `laser_p2.log` (`parseLaser.py`):

```
the failing rec-hits (EcalLaserCorrFilter, 2025 global tag, Debug):
  EE ix 41 iy 43 z -1   E 13.863 GeV   laser correction 103.259 (> EELaserMAX 20)
  EE ix 47 iy 38 z -1   E 10.379 GeV   laser correction  75.589
  (the only other rec-hit above 10 GeV: EE ix 28 iy 13 z -1, 13.636 GeV, 2.013; no EB rec-hit above 10 GeV)
the same crystals with the Phase-2 global tag: 127.837 and 92.042 (and 1.636)
every rec-hit of reducedEcalRecHitsEB (296):  2025 payload 1.147 - 2.507, median 1.376, 14 above 2.0
                                              Phase-2 payload 1.323 - 1.705, median 1.363, 0 above 2.0
                                              (1.33 at |ieta| < 10 rising to 1.70 at |ieta| 80-85)
laser tags: 2025 EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc,
               EcalLaserAlphas_UL_Run1_Run2_2018_lastIOV_movedTo1
            Phase-2 EcalLaserAPDPNRatios_TL1000_upgrade_8deg_mc, EcalLaserAlphas_EB_sic1_btcp1_EE_sic1_btcp1
            EcalLaserAPDPNRatiosRef_mc in both
```

The jet resolution tags (`JetResolutionRcd`, `JetResolutionScaleFactorRcd`; one IOV from run 1 in every tag,
`tags_iov.txt`):

```
label            150X_mcRun4_realistic_v1 (Phase-2)                                150X_mcRun3_2025_realistic_v1 (2025)
AK4PFchs_pt      JR_Spring16_25nsV6_MC_PtResolution_AK4PFchs   2016-07-05 14:30:15 169e8e0c..   JR_Summer19UL18_JRV2_MC_PtResolution_AK4PFchs   2020-11-05 10:15:42 4256c808..
AK4PFchs_phi     JR_Spring16_25nsV6_MC_PhiResolution_AK4PFchs  2016-07-05 14:30:18 358ecbef..   JR_Summer19UL18_JRV2_MC_PhiResolution_AK4PFchs  2020-11-05 10:15:51 2304d216..
AK4PFPuppi_pt    JR_Spring16_25nsV6_MC_PtResolution_AK4PFPuppi 2016-07-05 15:01:45 3c2cdd64..   JR_Summer19UL18_JRV2_MC_PtResolution_AK4PFPuppi 2020-11-05 10:16:17 4256c808..
AK4PFPuppi_phi   JR_Spring16_25nsV6_MC_PhiResolution_AK4PFPuppi 2016-07-05 15:01:48 b4461111..  JR_Summer19UL18_JRV2_MC_PhiResolution_AK4PFPuppi 2020-11-05 10:16:27 2304d216..
SF AK4PFchs      JR_Spring16_25nsV6_MC_SF_AK4PFchs             2016-07-05 14:30:11 60edd57f..   JR_Summer19UL18_JRV2_MC_SF_AK4PFchs             2020-11-05 10:15:33 be052d2c..
SF AK4PFPuppi    JR_Spring16_25nsV6_MC_SF_AK4PFPuppi           2016-07-05 15:01:41 60edd57f..   JR_Summer19UL18_JRV2_MC_SF_AK4PFPuppi           2020-11-05 10:16:07 be052d2c..
(2025: PUPPI and CHS share the payload hashes; Phase-2: distinct pt/phi payloads, shared SF)
payload texts (jer/*.txt, header {2 JetEta Rho 1 JetPt <formula> Resolution}):
  both: 26 eta bins -4.7 -3.2 -3 -2.8 -2.5 -2.3 -2.1 -1.9 -1.7 -1.3 -1.1 -0.8 -0.5 0 ... 4.7
  Phase-2 rho bins: 0-6.73 6.73-12.51 12.51-18.29 18.29-24.08 24.08-44.31            (pt: sqrt([0]*abs([0])/(x*x)+[1]*[1]*pow(x,[3])+[2]*[2]),
  2025 rho bins:    0-7.35 7.35-13.26 13.26-19.17 19.17-25.08 25.08-30.99 30.99-36.9 36.9-90     the same formula in both)
  JetPt range: Phase-2 15 - (292 ... 3132) per bin; 2025 15-3000 everywhere
  phi formula: Phase-2 [0]+[1]*exp(-x/[2]); 2025 [0]+[1]*exp(-x/[2])+[3]*exp(-x/[4])
```

The significance of our event (`metSig.txt`; `fixedGridRhoAll` = 37.673 GeV, `fixedGridRhoFastjetAll` = 39.565 GeV):

```
slimmedMETs (CHS): stored cov xx 1501.656 xy 38.568 yy 1591.232, S 1.1692, Type-1 MET 42.495 phi -2.7082
  jets with EM fraction <= 0.9 and pT > 15: 9; within dR < 0.4 of a lepton/photon: 2 (79.03 GeV b jet, electron 12 GeV
  at dR 0.014; 28.51 GeV jet at eta 0.417, electron 6 GeV at dR 0.024) -> 7 jets in the covariance
  2025 payloads: jets xx 525.448 xy 38.568 yy 615.024 -> xy and xx-yy (-89.576) equal the stored ones
  pseudo-jet term 976.208 (from xx and from yy) -> sumPtUnclustered = (976.208 - 0.2586^2)/0.6173^2 = 2561.7 GeV
  share of the diagonal: jets 1140.5, pseudo-jet 1952.4 (63.1 %)
  S recomputed 1.1692 (stored 1.1692); Phase-2 payloads (same jets, MET, pseudo-jet): jets xx 384.588 xy 43.589
  yy 450.258 (trace 834.8), S 1.2866
  rho 44.30: 2025 1.1692, Phase-2 1.2866;  rho 44.31 and 70: 2025 1.1692, Phase-2 0.0718 (jets trace 45592)
  rho 90 and 123.75: both 0.0718
slimmedMETsPuppi: stored cov xx 408.062 xy 129.212 yy 581.662, S 0.8961, Type-1 MET 24.140
  5 jets, 4 in the covariance (b jet excluded); sumPtUnclustered 169.5 GeV; S recomputed 0.8961; Phase-2 1.1297;
  rho >= 44.31 (Phase-2) or >= 90 (2025): 0.0211 (jets trace 45308)
per-jet sigma_pt/pt (2025 / Phase-2) at rho 37.67, e.g. bbar jet 121.94 GeV eta -3.762: 0.1270 / 0.1150, sigma_phi
  0.0049 / 0.0261; b jet 79.03 GeV eta -1.575: 0.1642 / 0.1414
75 collisions: 64 * 44.31 / 37.673 = 75.3; 200 collisions: 37.673 * 200 / 64 = 117.7 GeV
```

The Type-1 MET of our event (`type1.txt`, `lowjets.txt`; rho 39.565 GeV):

```
slimmedMETs: raw 60.799 (px -47.879 py -37.472)
  stored factors: 9 jets, type1 (dpx 9.315, dpy 19.620) -> 42.495 phi -2.7081 (stored 42.495 -2.7082)
  2025 payload text: identical; Phase-2 payload text: 10 jets, (6.790, 16.072) -> 46.327 phi -2.6614
  the tenth jet: raw 16.08 GeV eta -2.146 area 0.489 EM fraction 0.153, no gen jet: L1L2L3 0.9284 (2025) -> 14.93 GeV,
     1.0384 (Phase-2) -> 16.70 GeV
  Type-1 jets without matched gen jet (patJet::genJet() null): 3 of 9 (28.51 GeV eta 0.417, 19.64 eta -2.620,
     19.09 eta 0.698); their shift (0.28, 7.56) -> 7.57 GeV
slimmedMETsPuppi: raw 42.954 (px -26.429 py -33.861)
  stored factors: 5 jets, (14.679, 12.775) -> 24.139 phi -2.0792 (stored 24.140 -2.0791)
  Phase-2 payload text: 3 jets, (5.510, 4.643) -> 35.934 phi -2.1921
  the two soft jets: raw 7.45 GeV eta -2.664 phi -1.587 area 0.489, no gen jet: 2.3078 (2025) -> 17.19 GeV, shift
     (0.16, 9.74) = 9.74 GeV; 1.4905 (Phase-2) -> 11.10 GeV
                     raw 7.23 GeV eta -2.711 phi 2.993 area 0.519, gen jet 3.7 GeV: 2.3078 -> 16.68 GeV, shift
     (9.35, -1.40) = 9.45 GeV; 1.4905 -> 10.77 GeV
  L2Relative AK4PFPuppi, bin -2.853..-2.65 (jec/*_L2Relative_AK4PFPuppi.txt):
     2025:    JetPt 2.06534-516.494, formula max(0.0001,((x<[10])*([9]))+...), [9] = 2.30783, [10] = 8
     Phase-2: JetPt 8.19141-603.499, formula max(0.0001,((x<14)*([9]))+...),  [9] = 1.49051
genMetTrue 37.457 phi -2.0979; pfMet 60.798 phi -2.4776 = -(sum of the 2667 particleFlow candidates) 60.798 -2.4776
DeepMET in slimmedMETs: RawDeepResponseTune 32.373, RawDeepResolutionTune 26.623
```

The claims of section 27.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its global tag: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5).
  The readers: `R/CondTools/JetMET/plugins/JetResolutionDBReader.cc` lines 61-113, `JetCorrectorDBReader.cc`.
  "Digit for digit": `metSig.txt` (S 1.1692 / 0.8961, covariance xy and xx-yy to three decimals), `type1.txt`
  (42.495 / 24.139-24.140).
- 354 MET modules, 352 SAME; the DeepMET change: `metlabels.txt` (from `compare.txt`);
  `R/RecoMET/METPUSubtraction/python/deepMETProducer_cff.py` lines 7-10 (2018 models), 12-22 (`phase2_common`:
  `max_n_pf=12500`, `deepmet_phase2/...`); `R/RecoMET/METPUSubtraction/plugins/DeepMETProducer.cc` lines 97-98 (the
  candidate loop stops at `max_n_pf`). The values 32.4 / 26.6 GeV: `eventMET.txt`. No other `phase2` string in
  `R/RecoMET/METProducers/python`, `R/RecoMET/METAlgorithms/python`,
  `R/PhysicsTools/PatUtils/python/tools/runMETCorrectionsAndUncertainties.py`; in `R/RecoMET/Configuration/python` only
  `RecoMET_cff.py` (grep of these bounded paths).
- pfMet the same, minus the vector sum of particleFlow: `pfMet` SAME (src `particleFlow`); 60.80 GeV from 2667
  candidates: `eventMET.txt`. TICL in particleFlow: `particleFlowTmp` of the Phase-2 dump (`PFCandidateListMerger`,
  `src = particleFlowTmpBarrel, pfTICL`); section 19.5.
- The flags: `R/PhysicsTools/PatAlgos/python/slimming/metFilterPaths_cff.py` lines 15-44 (the paths), 26 (empty
  `Flag_ecalBadCalibFilter` by default), 61-64 (`phase2_common`), 66-67 (`run2_common` -> `ecalBadCalibFilter`), 69-72
  (`phase2_hgcal`), 74-106 (the task and its Phase-2 copies); effective: the table above. The tracker-cluster counters:
  `R/RecoMET/METFilters/python/trackingPOGFilters_cfi.py` lines 44-75 (`ByClusterSummaryMultiplicityPairEventFilter`).
  `hcalnoise`: `R/RecoMET/Configuration/python/RecoMET_cff.py` lines 6, 23, 26-27; effective: not scheduled in Phase-2.
  The HCAL barrel stays: chapter 15, section 15.5 (`killHE`).
- An empty path passes: `R/FWCore/Framework/src/Path.cc` lines 217-225 (quoted). Our flags true in 2025: `eventMET.txt`.
- No EcalEndcap/EcalPreshower in Phase-2: `R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py` lines
  22-31; effective: `CaloGeometryBuilder` DIFF, `EcalEndcapGeometryFromDBEP` / `EcalPreshowerGeometryFromDBEP` only in
  2025.
- `EcalDeadCellTriggerPrimitiveFilter`: `R/RecoMET/METFilters/python/EcalDeadCellTriggerPrimitiveFilter_cfi.py` lines 22,
  28-31; `R/RecoMET/METFilters/plugins/EcalDeadCellTriggerPrimitiveFilter.cc` lines 627-658 (barrel loop), 660-661
  (`// Loop over EE detid`, `if (doEEfilter_)`), 589 (TP method), 188-208 (rec-hit method when the TP collection
  `ecalTPSkimNA` is absent); the only DIFF among the 29 modules: the comparison.
- `ecalBadCalibFilter`: `R/RecoMET/METFilters/python/ecalBadCalibFilter_cfi.py` lines 8 (`reducedEcalRecHitsEE`), 18
  (50 GeV), 20 (empty list), 27-36 (`run2_common`, 35 DetIds); decoding above; the Phase-2 dump holds the 35 DetIds;
  `run2_common` chosen in the Phase-2 era: `modifiers.txt`; the chain: `R/Configuration/Eras/python/Era_Phase2_cff.py`
  line 23 (chapter 15), `Era_Run3_noMkFit_cff.py` line 6, `Era_Run3_cff.py` line 22 (`Run2_2018.copyAndExclude`).
  "Can never fire": `R/RecoMET/METFilters/plugins/EcalBadCalibFilter.cc` lines 86-101 (no rec-hit with the DetId ->
  `continue`), 144-149.
- `ecalLaserCorrFilter`: `R/RecoMET/METFilters/python/ecalLaserCorrFilter_cfi.py` lines 6-13 (EB/EE sources, 0.3, 0.3,
  2.0, 20.0, 10, 10); `R/RecoMET/METFilters/plugins/EcalLaserCorrFilter.cc` lines 78-101 (EE), 104-126 (EB); the
  crystals, energies, corrections and the barrel ranges: `laser_r3.log`, `laser_p2.log`, `laser_summary.txt`; the laser
  tag names: `conddb list` of both global tags.
- No HGCAL in the filters: grep `-i "hgc\|hgcal\|mtd\|timing"` of `R/RecoMET/METFilters/python` and
  `R/RecoMET/METFilters/plugins`: only the `phase2_hgcal` import and `toModify` of
  `EcalDeadCellTriggerPrimitiveFilter_cfi.py` (lines 28-29).
- The significance: `patMETs`/`patMETsPuppi` SAME with the parameters above;
  `R/PhysicsTools/PatAlgos/plugins/PATMETProducer.cc` lines 119 (`srcRho`), 126-128 (labels), 256-265 (rho, resolution
  objects from the EventSetup), 274-277, 176 (`getSignificance`); `R/RecoMET/METAlgorithms/src/METSignificance.cc` lines
  67-75 (leptons above 10 GeV in the footprint), 77-90 and 198-207 (`cleanJet`, dR < 0.4 to any lepton), 112-163 (jets,
  `setJetPt/Eta/Rho`, `jetParams_` per eta, the SF commented out at lines 136-137), 165-172 (pseudo-jet), 183-195
  (S); `R/RecoMET/METProducers/python/METSignificanceParams_cfi.py` lines 3-20 (comment "Run II MC, based on 80X" line
  18). The tags and dates: the table above. The bins: the payload texts.
  `R/CondFormats/JetMETObjects/src/JetResolutionObject.cc` lines 386-414 (`getRecord`, `nullptr` if no record has all
  bins valid); `R/CondFormats/JetMETObjects/interface/JetResolutionObject.h` line 132 (`is_inside`: min <= value < max);
  `R/JetMETCorrections/Modules/src/JetResolution.cc` lines 28-34 (`if (!record) return 1;`). Numbers: `metSig.txt`.
  The b jet's electron: `metSig.txt` (gedGsfElectrons of the RECO file, pT 12, dR 0.014). "Would look like one
  without": S 0.072 for a Type-1 MET of 42.5 GeV (interpretation of the number, stated as such).
- Type-1: `R/JetMETCorrections/Type1MET/python/correctionTermsPfMetType1Type2_cff.py` lines 34-46;
  `R/JetMETCorrections/Type1MET/interface/PFJetMETcorrInputProducerT.h` lines 179 (`skipEM`), 183-196 (muons), 207
  (threshold), 208-216 (offset), 230-232 (the sum); `R/JetMETCorrections/Type1MET/interface/JetCleanerForType1METT.h`
  lines 154-184 (`basicJetsForMet`); the PUPPI "L1" = formula 1: chapter 24, section 24.5 (and
  `patPFMetT1T2CorrPuppi.offsetCorrLabel = ''`). The Phase-2 payloads Winter22Run3: section 24.5. Numbers: `type1.txt`,
  `lowjets.txt`, the payload lines quoted above. "Less than half a per cent": section 24.5.
- PUPPI of the MET: `pfMetPuppi`/`patPFMetPuppi` `srcWeights puppiNoLep`;
  `R/CommonTools/PileupAlgos/python/Puppi_cff.py` lines 74-102 (`phase2_common`), 107-109 (`puppiNoLep =
  puppi.clone(puppiNoLep = True)`); effective: `puppiNoLep` DIFF exactly as `puppi`.

Not verified, and not claimed: how and on which samples or pileup the Spring16, Summer19UL18, Winter22Run3 and the
DeepMET models were derived (only names and insertion dates are read; the text says "of 2016" from the name and the
insertion date); that `fixedGridRhoAll` grows in proportion to the number of collisions (an assumption, stated); what a
Phase-2 job would make of our event: the Phase-2 PUPPI weights, jets and MET, the Phase-2 rec-hits and laser
corrections at 200 collisions, the TICL candidates (no Phase-2 job was run; the text says "would"/"could"); whether the
soft jets without a generator jet are pileup jets (only "no matched generator jet" is stated); the smeared Type-1
variants (`patPFMetT1Smear...`, which read the same resolution and scale-factor payloads through `patSmearedJets`)
and the XY-shift correction `patPFMetTxyCorr` (SAME in both, not examined); the halo filters in Phase-2 (`EcalHaloData`
reads `EcalRecHitsEE` and `EcalRecHitsES`, SAME and scheduled in both, not examined further); the Phase-2 NANO tables.

The per-module dumps (`p2mods/`, `r3mods/`), the payload texts (`jer/`, `jec/`) and the helper scripts and logs named
above (`eventMET.py`, `metSig.py`, `type1.py`, `lowjets.py`, `scheduled.py`, `jerDump_cfg.py`, `jecDump_cfg.py`,
`laserCheck_cfg.py`, `parseLaser.py`, `tags_iov.txt`, `gt_*.txt`, `modifiers.txt`, `metlabels.txt`) were made in a
scratch directory and are not kept.
