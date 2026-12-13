# [E-] Chapter 28, MiniAOD: technical companion

The PAT objects and the slimming: packed PF candidates, slimmed jets and MET, pruned generator particles. ONE sample,
the mixed event (Rule H of the Constitution). A stage that removes energy, a little (Rule L2): the five sections of
Rule B, B3 in one subsection per ingredient. Script: `test/28_MiniAOD/run_28_MiniAOD.sh`; everything it produces goes
to `test/28_MiniAOD/out/`. Every number of `doc/chapter/chapter_28_MiniAOD.tex` is listed in section 4. All commands
are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Inputs
(Rule E): `test/24_JEC/out/step8_MINIAOD_24_JEC.root`, `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None: the MiniAOD is written by the PAT job of chapter 24 (`chapter_24_JEC.md`, section 1: `cmsDriver.py step8 -s PAT
--datatier MINIAODSIM --eventcontent MINIAODSIM` with `--customise_commands
"process.MINIAODSIMoutput.outputCommands.extend(['keep *_patJets_*_PAT', 'keep *_patJetsPuppi_*_PAT'])"`).

## 2. The cmsRun on the python config

None.

## 3. The analyzer configs

```
cd $J/test/28_MiniAOD/out
edmEventSize -v ../../15_CaloHit/out/step7_RECO_15_CaloHit.root > size_reco_28_MiniAOD.txt
edmEventSize -v ../../24_JEC/out/step8_MINIAOD_24_JEC.root > size_mini_28_MiniAOD.txt
python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py packedPFCandidates lostTracks \
  selectedPatJets selectedPatJetsPuppi slimmedJets slimmedJetsPuppi slimmedGenJets prunedGenParticles \
  packedGenParticles offlineSlimmedPrimaryVertices slimmedElectrons slimmedPhotons slimmedMuons > params_28_MiniAOD.txt
python3 ../mini_28_MiniAOD.py ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  size_reco_28_MiniAOD.txt size_mini_28_MiniAOD.txt ledger_28_MiniAOD.txt vectors_28_MiniAOD.txt > mini_28_MiniAOD.txt
python3 ../miniPages_28_MiniAOD.py vectors_28_MiniAOD.txt $PWD/mini_28_MiniAOD.pdf "<label>" > minipages_28_MiniAOD.log
```

- `mini_28_MiniAOD.py` (FWLite; 45 s, most of it the one-to-one match of the candidates):
  - section 1: the products of each file from `edmEventSize -v`, each tested against the `outputCommands` of its data
    tier (`RECOSIMEventContent`, `MINIAODSIMEventContent` of `Configuration/EventContent/python/EventContent_cff.py`,
    loaded in a `cms.Process` with the era `Run3_2025`; the last matching `keep`/`drop` decides, each of the four
    fields of `type_module_instance_process` matched with `fnmatch`): standard content and additions of the book; the
    size by kind of object (from the type name; products of the process HLT, `hlt*` modules and scouting count as
    trigger; `Sim*`, `PSim*`, `PCalo*`, `g4Sim*`, `mix*` as simulation).
  - section 2: every packed candidate matched to a PF candidate (same pdgId, smallest dR + |dpT|/pT, below 0.05, each
    PF candidate used once): the relative change of pT, the change of eta and phi, the sums of energy and pT; track
    details, covariance schemas, isolation flags, PUPPI weights; `generalTracks`, `lostTracks`; the daughters of our
    b jet (`slimmedJetsPuppi`, hadron flavour 5, |eta| < 2.5) with their weights.
  - section 3: `patJets` / `patJetsPuppi` against `slimmedJets` / `slimmedJetsPuppi`; AK8; `ak4GenJetsNoNu` against
    `slimmedGenJets`; `genParticles` against `prunedGenParticles` and `packedGenParticles`, the pruned ones by kind,
    the B mesons and their daughters, the neutrinos; vertices and their tracks; electrons, muons, photons, taus.
  - writes `ledger_28_MiniAOD.txt` and `vectors_28_MiniAOD.txt` (S: size by kind; P: every matched candidate; J: the
    PAT jets and whether kept; D: the daughters of the b jet; Q: the packed candidates within dR 0.6 of it; B: the jet).
- `miniPages_28_MiniAOD.py` (`test/common/recoDisplay.py`) draws `mini_28_MiniAOD.pdf` and the PNGs
  `mini_28_MiniAOD_<page>_run1_event1.png`, pages `content`, `packed`, `slim`, `event`.

## 4. The tables

### 4.1 The ledger (`ledger_28_MiniAOD.txt`, in full)

```
== ledger_28_MiniAOD: RECO -> MiniAOD of the event 1:1:1, collection by collection

-- 1. Energy: the scalar sum of pT [GeV] and the count
                                RECO                            n     sum pT   MiniAOD                               n     sum pT      kept
   PF candidates                particleFlow                 2667    2893.36   packedPFCandidates                 2667    2893.40    100.0%
   tracks                       generalTracks                1957    1440.61   packed (charged) + lostTracks      1702    1336.21     92.8%
   AK4 CHS jets                 patJets                       127     773.29   slimmedJets                           9     346.99     44.9%
   AK4 PUPPI jets               patJetsPuppi                   11     324.60   slimmedJetsPuppi                      9     307.11     94.6%
   AK8 PUPPI jets               ak8PFJetsPuppi                  2     212.28   slimmedJetsAK8                        2     232.29    109.4%
   AK4 generator jets           ak4GenJetsNoNu                 27     345.32   slimmedGenJets                       27     345.32    100.0%
   generator particles (pruned) genParticles                 1846    4442.38   prunedGenParticles                  114    2362.52     53.2%
   stable generator particles   genParticles status 1         634     528.93   packedGenParticles                  605     518.79     98.1%
   primary vertices             offlinePrimaryVertices         50          -   offlineSlimmedPrimaryVertices        50          -         -
   electrons                    gedGsfElectrons                 3      22.73   slimmedElectrons                      3      22.73    100.0%
   muons                        muons                           6       6.44   slimmedMuons                          4       4.66     72.4%
   photons                      gedPhotons                      0          -   slimmedPhotons                        0          -         -
   taus                         hpsPFTauProducer               47     221.78   slimmedTaus                           2      79.19     35.7%

-- 2. Found: the size of the event, standard content [kB per event, compressed]
   RECOSIM 4023.9 -> MINIAODSIM 812.5 (20.2 %)
   the PF candidates: 114.2 kB (particleFlow) -> 78.0 kB (packedPFCandidates), 29.3 B per candidate
## ledger reco_kB=4023.9 mini_kB=812.5 pf=2667 packed=2667
```

Notes: the AK8 jets of RECO (`ak8PFJetsPuppi`, raw) and of MiniAOD (`slimmedJetsAK8`, corrected) are not comparable in
pT and are left out of the table of the chapter; for the CHS and PUPPI jets the "RECO" column is the PAT jets before
the selection (kept in the MiniAOD of the book).

### 4.2 The numbers of the subsections (`mini_28_MiniAOD.txt`, in full, and `minipages_28_MiniAOD.log`)

```
== mini_28_MiniAOD: what MiniAOD keeps of the event 1:1:1
   RECO step7_RECO_15_CaloHit.root (chapter 15); MiniAOD step8_MINIAOD_24_JEC.root (chapter 24)

-- 1. The event content (edmEventSize -v; bytes per event, compressed)
   RECO file: 4079 products, 23785.1 kB (59689.4 kB uncompressed); of them the RECOSIM content: 646 products, 4023.9 kB; kept in addition by the book: 3433 products, 19761.2 kB
     the additions by module: g4SimHits 756.6 kB, pixelLessStepTracks 437.4 kB, lowPtTripletStepTracks 415.9 kB, lowPtQuadStepTracks 406.1 kB, initialStepTracks 405.8 kB, simHcalUnsuppressedDigis 317.1 kB, detachedTripletStepTracks 297.6 kB, hltSiPixelClusters 264.9 kB
   MINI file: 146 products, 856.3 kB (1555.4 kB uncompressed); of them the MINIAODSIM content: 136 products, 812.5 kB; kept in addition by the book: 10 products, 43.8 kB
     the additions by module: patJets 29.0 kB, patJetsPuppi 14.8 kB
   standard content: RECOSIM 4023.9 kB -> MINIAODSIM 812.5 kB per event: 20.2 %
   by kind (standard content, kB):                      RECOSIM   MINIAOD
     PF candidates                      223.3      84.9
     jets                               232.7     240.8
     MET                                 24.5       7.9
     tracks and hits                    880.5      45.0
     e/gamma                            116.5      39.6
     calorimeter                       1118.2      75.5
     muons                              148.8      26.1
     taus                                65.8       9.6
     vertices                            52.3      42.7
     generator and simulation           368.3      57.4
     trigger                            200.4     125.9
     other                              592.5      57.1
   the largest products of the RECOSIM content:
     SiPixelClusteredmNewDetSetVector_siPixelClusters__RECO                         265.0 kB  (tracks and hits)
     recoTracks_generalTracks__RECO                                                 197.8 kB  (tracks and hits)
     HBHERecHitsSorted_hbhereco__RECO                                               177.1 kB  (calorimeter)
     EcalRecHitsSorted_ecalPreshowerRecHit_EcalRecHitsES_RECO                       170.6 kB  (calorimeter)
     SimTracks_g4SimHits__SIMFULL                                                   160.5 kB  (generator and simulation)
     recoPFClusters_particleFlowClusterHCAL__RECO                                   153.7 kB  (calorimeter)
     recoPFClusters_particleFlowClusterPS__RECO                                     150.9 kB  (calorimeter)
     recoPFCandidates_particleFlow__RECO                                            114.2 kB  (PF candidates)
     edmHepMCProduct_generatorSmeared__GEN                                          104.8 kB  (generator and simulation)
     CaloTowersSorted_towerMaker__RECO                                               75.1 kB  (calorimeter)
     HFPreRecHitsSorted_hfprereco__RECO                                              65.4 kB  (calorimeter)
     recoPFClusters_particleFlowClusterHF__RECO                                      61.3 kB  (calorimeter)
   the largest products of the MINIAODSIM content:
     patJets_slimmedJetsPuppi__PAT                                                   93.9 kB  (jets)
     patJets_slimmedJets__PAT                                                        89.4 kB  (jets)
     patPackedCandidates_packedPFCandidates__PAT                                     78.0 kB  (PF candidates)
     recoGenJets_slimmedGenJets__PAT                                                 31.3 kB  (jets)
     patTriggerObjectStandAlones_slimmedPatTrigger__PAT                              26.7 kB  (trigger)
     recoGenParticles_prunedGenParticles__PAT                                        21.3 kB  (generator and simulation)
     patPackedGenParticles_packedGenParticles__PAT                                   21.2 kB  (generator and simulation)
     recoVertexs_offlineSlimmedPrimaryVerticesWithBS__PAT                            15.6 kB  (vertices)
     recoVertexs_offlineSlimmedPrimaryVertices__PAT                                  15.3 kB  (vertices)
     EcalRecHitsSorted_reducedEgamma_reducedEBRecHits_PAT                            14.5 kB  (calorimeter)
     EcalRecHitsSorted_reducedEgamma_reducedEERecHits_PAT                            14.1 kB  (calorimeter)
     EcalRecHitsSorted_reducedEgamma_reducedESRecHits_PAT                            13.6 kB  (calorimeter)

-- 2. The packed PF candidates (packedPFCandidates) against the PF candidates (particleFlow)
   particleFlow 2667, packedPFCandidates 2667
   matched one to one (same pdgId, dR + |dpT|/pT < 0.05): 2667
   pT:   (packed - PF)/PF  |max| 4.832e-04, median |.| 1.680e-04, rms 2.066e-04  (pT kept as a 16-bit float, PackedCandidate.cc line 19)
   eta:  packed - PF       |max| 9.155e-05, median |.| 4.625e-05, rms 5.339e-05  (16-bit integer over +-6, step 1.83e-04, line 20)
   phi:  packed - PF       |max| 5.792e-05, median |.| 2.419e-05, rms 2.864e-05  (16-bit integer over +-3.2, step 9.77e-05, line 21)
   energy: sum over all PF 45764.357 GeV, over the packed 45765.294 GeV: +0.937 GeV; sum pT 2893.355 -> 2893.398 GeV
   charged 1635, neutral 1032; with track details 1635
   covariance schema of the track details: 8: 341, 264: 16, 520: 1238, 776: 40  (8 / 264: pT > 0.95 GeV or in a secondary vertex, with / without pixel hits; 520 / 776: the others)
   charged above 0.95 GeV: 352; isolated charged hadrons above 3 GeV flagged: 6
   puppiWeight: 2543 at 0, 98 at 1, 26 between; 20 distinct values, all multiples of 1/255: True
   generalTracks 1957: 1635 in PF candidates as charged; lostTracks 67 (tracks of no PF candidate, pT > 0.95 GeV or from a V0, with hits)
   our b jet (slimmedJetsPuppi, raw pT 69.65 GeV): 14 daughters (packed candidates)
     sum of puppiWeight x p4 of the daughters: pT 69.592 GeV (raw jet 69.652 GeV)

-- 3. The slimming of jets, generator particles, vertices and leptons
   CHS: patJets 127 (corrected pT 0.0 to 121.9 GeV) -> pt > 15 -> slimmedJets 9; dropped 118 with sum pT 426.3 GeV (corrected), 1541.9 GeV raw
   PUPPI: patJetsPuppi 11 (corrected pT 8.3 to 126.7 GeV) -> pt > 10 -> slimmedJetsPuppi 9; dropped 2 with sum pT 17.5 GeV (corrected), 13.4 GeV raw
   AK8: ak8PFJetsPuppi 2 -> slimmedJetsAK8 2 (pT 132.9, 99.4 GeV)
   ak4GenJetsNoNu 27 -> slimmedGenJets 27 (cut empty: all kept); pT 3.2 to 115.9 GeV
   genParticles 1846 (634 stable) -> prunedGenParticles 114 + packedGenParticles 605 (the stable ones with |y| < 6: 605)
     prunedGenParticles by kind: other hadrons 48, quarks and gluons 41, protons 10, D hadrons 7, B hadrons 3, photons 3, neutrinos 1, leptons 1
     B- pT 94.28 kept with 3 daughters: -12, 11, 10421
     B+ pT 112.62 kept with 5 daughters: -423, 211, 111, 311, -313
     neutrinos kept: -12 pT 37.46
   offlinePrimaryVertices 50 -> offlineSlimmedPrimaryVertices 50; tracks attached: 1115 -> 0
   electrons 3 -> 3, muons 6 -> 4 (selectedPatMuons cut), photons 0 -> 0, taus 47 -> 2

== ledger_28_MiniAOD: RECO -> MiniAOD of the event 1:1:1, collection by collection

-- 1. Energy: the scalar sum of pT [GeV] and the count
                                RECO                            n     sum pT   MiniAOD                               n     sum pT      kept
   PF candidates                particleFlow                 2667    2893.36   packedPFCandidates                 2667    2893.40    100.0%
   tracks                       generalTracks                1957    1440.61   packed (charged) + lostTracks      1702    1336.21     92.8%
   AK4 CHS jets                 patJets                       127     773.29   slimmedJets                           9     346.99     44.9%
   AK4 PUPPI jets               patJetsPuppi                   11     324.60   slimmedJetsPuppi                      9     307.11     94.6%
   AK8 PUPPI jets               ak8PFJetsPuppi                  2     212.28   slimmedJetsAK8                        2     232.29    109.4%
   AK4 generator jets           ak4GenJetsNoNu                 27     345.32   slimmedGenJets                       27     345.32    100.0%
   generator particles (pruned) genParticles                 1846    4442.38   prunedGenParticles                  114    2362.52     53.2%
   stable generator particles   genParticles status 1         634     528.93   packedGenParticles                  605     518.79     98.1%
   primary vertices             offlinePrimaryVertices         50          -   offlineSlimmedPrimaryVertices        50          -         -
   electrons                    gedGsfElectrons                 3      22.73   slimmedElectrons                      3      22.73    100.0%
   muons                        muons                           6       6.44   slimmedMuons                          4       4.66     72.4%
   photons                      gedPhotons                      0          -   slimmedPhotons                        0          -         -
   taus                         hpsPFTauProducer               47     221.78   slimmedTaus                           2      79.19     35.7%

-- 2. Found: the size of the event, standard content [kB per event, compressed]
   RECOSIM 4023.9 -> MINIAODSIM 812.5 (20.2 %)
   the PF candidates: 114.2 kB (particleFlow) -> 78.0 kB (packedPFCandidates), 29.3 B per candidate
## ledger reco_kB=4023.9 mini_kB=812.5 pf=2667 packed=2667
```

```
  pages: content, packed, slim, event
```

Other numbers of the text: the empty products (`size_mini_28_MiniAOD.txt`, `size_reco_28_MiniAOD.txt`):
`patPhotons_slimmedPhotons__PAT` 2273 B, `patPhotons_slimmedOOTPhotons__PAT` 2315 B, `recoPhotons_gedPhotons__RECO`
2249 B (no photon in the event); the files: step7_RECO_15_CaloHit.root 56.6 MB, step8_MINIAOD_24_JEC.root 2.58 MB on
disk. The 33 rules of `prunedGenParticles` are in `params_28_MiniAOD.txt`.

### 4.3 The parameters (`params_28_MiniAOD.txt`)

| module | parameter | value |
|---|---|---|
| `packedPFCandidates` | `inputCollection`, `minPtForTrackProperties`, `minPtForLowQualityTrackProperties`, `covariancePackingSchemas`, `covarianceVersion`, `minPtForChargedHadronProperties`, `PuppiSrc`, `PuppiNoLepSrc`, `storeTiming` | `particleFlow`, 0.95, 0.0, 8 264 520 776 0, 1, 3.0, `puppi`, `puppiNoLep`, False |
| packing (`DataFormats/PatCandidates/src/PackedCandidate.cc`) | pT, eta, phi, mass | 16-bit float (line 19), int16 over +-6 (20), int16 over +-3.2 (21), 16-bit float (22) |
| schemas (`PATPackedCandidateProducer.cc` lines 293-321) | [0] [1] [2] [3] [4] | 8: track properties, pixel hits; 264: no pixel hits; 520: low quality, pixel hits; 776: low quality, no pixel hits; 0: photons |
| `lostTracks` | `minPt`, `minHits`, `minPixelHits`, `passThroughCut`, `minPtToStoreProps` | 0.95, 8, 1, `pt>2`, 0.95 |
| `selectedPatJets` / `selectedPatJetsPuppi` | `cut` | `pt > 15` / `pt > 10` |
| `slimmedJets` / `slimmedJetsPuppi` | `cut`, `src` | empty; `updatedPatJetsTransientCorrectedSlimmedDeepFlavour` / `...SlimmedPuppiWithDeepTags` |
| `slimmedGenJets` | `src`, `cut` | `ak4GenJetsNoNu`, empty |
| `prunedGenParticles` | `src`, `select` | `prunedGenParticlesWithStatusOne`, 33 rules (`drop *` first; leptons, neutrinos, B and D hadrons with daughters, hard process) |
| `packedGenParticles` | `inputCollection`, `maxRapidity` | `prunedGenParticlesWithStatusOne`, 6 |
| `offlineSlimmedPrimaryVertices` | `src`, `score` | `offlinePrimaryVertices`, `primaryVertexAssociation:original` |
| the event content | `MINIAODSIMEventContent` | `PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py`; the job adds `keep *_patJets_*_PAT`, `keep *_patJetsPuppi_*_PAT` |

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 28.2 | `mini_28_MiniAOD_content_run1_event1.png` | the size by kind of object, RECOSIM against MINIAODSIM |
| 28.3 | `mini_28_MiniAOD_packed_run1_event1.png` | the rounding of pT of every packed candidate |
| 28.4 | `mini_28_MiniAOD_slim_run1_event1.png` | the PAT jets before the selection, kept and dropped |
| 28.5 | `mini_28_MiniAOD_event_run1_event1.png` | the packed candidates around our b jet |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 28.5 were read from the MiniAOD of chapter 24
(`test/24_JEC/out/step8_MINIAOD_24_JEC.root`, event 1:1:1) with FWLite under cmsenv, by the helper scripts named
below (`miniNumbers.py`: packed candidates, track details, schemas, time, vertex association, vertices, beam spot,
PUPPI weights, lost tracks; `covEvent.py` and `covClamp.py`: the stored covariances against the two reference tables;
`egNumbers.py`: `slimmedElectrons` / `slimmedPhotons`), and the size per branch with `edmEventSize -v -a` on the same
file. The main chapter quotes the same counts (2667 packed candidates, 1635 charged with track details, the PUPPI
weights) from its own script.

The configurations compared (no cmsRun job on the event; `process.dumpPython()` of every module, event-setup producer
and parameter set of each, 3691 objects in Phase-2 and 3667 in 2025, compared label by label: 3246 SAME, 405 DIFF, 40
only Phase-2, 16 only 2025; the modules in the schedule, its paths and tasks, listed with `schedMods.py`: 1758 in
Phase-2, 1856 in 2025; the `outputCommands` of `MINIAODSIMoutput` written one per line by `dumpOut.py` and compared
with `diff`):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename p2_recopatnano_cfg.py --no_exec                     # 150X_mcRun4_realistic_v1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename r3_recopatnano_cfg.py --no_exec                     # 150X_mcRun3_2025_realistic_v1
python3 dumpmods.py p2_recopatnano_cfg.py p2mods ; python3 dumpmods.py r3_recopatnano_cfg.py r3mods
python3 compare.py p2mods r3mods > compare.txt
python3 schedMods.py p2_recopatnano_cfg.py p2_sched.txt ; python3 schedMods.py r3_recopatnano_cfg.py r3_sched.txt
python3 dumpOut.py p2_recopatnano_cfg.py p2_miniaod_out.txt ; python3 dumpOut.py r3_recopatnano_cfg.py r3_miniaod_out.txt
python3 covFiles.py                                   # axes and schemas of CovarianceParameterization_version{0,1}.root
python3 miniNumbers.py step8_MINIAOD_24_JEC.root ; python3 covEvent.py step8_MINIAOD_24_JEC.root
python3 covClamp.py step8_MINIAOD_24_JEC.root ; python3 egNumbers.py step8_MINIAOD_24_JEC.root
edmEventSize -v -a step8_MINIAOD_24_JEC.root
conddb list 150X_mcRun4_realistic_v1 ; conddb list 150X_mcRun3_2025_realistic_v1      # grep BeamSpot
conddb dump 7a767b6cea1e1776dea10e02fcb4cc0c06735754 ; conddb dump bc4c19ecc872f5335f55e46020fc2c3d51964b2a
```

`schedMods.py` collects `path.moduleNames()` for every path of `process.schedule` and `task.moduleNames()` for the tasks
associated to it (`patTask` and those of `associatePatAlgosToolsTask`). `covFiles.py`, `covEvent.py` and `covClamp.py`
open the two tables with ROOT from the release's external area and look a value up as
`CovarianceParameterization::meanValue` does (`TH3D` `covariance_<i>_<j>_{pixel,noPixel}_parametrization`, bins of
`pt`, `|eta|` and the number of hits clamped to 2..32; the `pixel` table if the candidate has pixel hits), with the
`pt()`, `eta()`, `numberOfHits()`, `numberOfPixelHits()` of the packed candidate, and divide by it the element of
`pseudoTrack().covariance()` (unpacked with version 1, as the file says).

The comparison (`diff r3mods/X.py p2mods/X.py`, `<` = 2025, `>` = Phase-2):

```
packedPFCandidates DIFF (2 lines):  covarianceVersion 1 -> 0 ; storeTiming False -> True
  unchanged: minPtForTrackProperties 0.95, minPtForChargedHadronProperties 3.0, minPtForLowQualityTrackProperties 0.0,
             covariancePackingSchemas (8, 264, 520, 776, 0), inputVertices offlineSlimmedPrimaryVertices,
             vertexAssociator primaryVertexAssociation:original, PuppiSrc puppi, PuppiNoLepSrc puppiNoLep,
             timeMap "", timeMapErr ""
lostTracks DIFF: covarianceVersion 1 -> 0
primaryVertexAssociation SAME (assignment: maxDzForPrimaryAssignment 0.1, maxDzSigForPrimaryAssignment 5,
             maxDzErrorForPrimaryAssignment 0.05, maxDtSigForPrimaryAssignment 3, useTiming False, useVertexFit True,
             vertices offlinePrimaryVertices, particles particleFlow, qualityForPrimary 2)
offlineSlimmedPrimaryVertices SAME (src offlinePrimaryVertices); offlineSlimmedPrimaryVertices4D SAME
             (src offlinePrimaryVertices4D; scheduled only in Phase-2)
unsortedOfflinePrimaryVertices DIFF: maxEta 2.4 -> 4.0; + vertexTimeParameters algorithm 'fromTracksPID' (both collections)
particleFlowBlock DIFF: Phase-2 adds TrackTimingImporter (timeValueMap tofPID:t0, timeErrorMap tofPID:sigmat0,
             timeQualityMap mtdTrackQualityMVA:mtdQualMVA, timeQualityThreshold 0.5)
puppi, puppiNoLep, packedpuppi, packedpuppiNoLep DIFF (DeltaZCut 0.3 -> 0.1, EtaMinUseDeltaZ 2.4 -> 4.0, algos;
             chapter 22); no parameter with "tim" in the Phase-2 puppi dump
SAME: selectedPatJets (cut 'pt > 15'), selectedPatJetsPuppi ('pt > 10'), slimmedJets, slimmedJetsPuppi, slimmedMETs,
      slimmedMETsPuppi, prunedGenParticles, packedGenParticles, slimmedGenJets, packedPFCandidateToGenAssociation,
      selectedPatElectrons (cut ''), selectedPatPhotons (cut ''), slimmedElectrons, slimmedPhotons, slimmedMuons,
      slimmedTaus, isolatedTracks, offlineSlimmedPrimaryVerticesWithBS, slimmedSecondaryVertices, patTrigger
      (l1tAlgBlkInputTag gtStage2Digis, l1tExtBlkInputTag gtStage2Digis, stageL1Trigger 2), slimmedElectronsHGC,
      selectedPatElectronsHGC ('!isEB && pt >= 10.'), selectedPatPhotonsHGC ('!isEB && pt >= 15.')
selectedPatMuons DIFF: Phase-2 cut adds "|| muonID('ME0MuonArbitrated') || muonID('GEMMuonArbitrated')"
reducedEgamma DIFF: preshowerEcalHits reducedEcalRecHitsES -> "" (not used in the text)
patElectrons / patPhotons: electronSource reducedEgamma:reducedGedGsfElectrons, photonSource reducedEgamma:reducedGedPhotons
patElectronsHGC: cleanedEcalDrivenGsfElectronsHGC ; patPhotonsHGC: photonsHGC
gtStage2Digis: L1TRawToDigi, FedIds 1404 (SAME, scheduled in both)
scheduled only in Phase-2: slimmedElectronsHGC, slimmedPhotonsHGC, offlineSlimmedPrimaryVertices4D, tofPID,
      mtdTrackQualityMVA, trackExtenderWithMTD
```

The `MINIAODSIM` output commands (118 in 2025, 119 in Phase-2):

```
diff r3_miniaod_out.txt p2_miniaod_out.txt
108,109c108,110
< keep L1CaloRegions_caloLayer1Digis_*_*
< keep *_caloLayer1Digis_CICADAScore_*
---
> keep *_slimmedElectronsHGC_*_*
> keep *_slimmedPhotonsHGC_*_*
> keep *_offlineSlimmedPrimaryVertices4D_*_*
both keep: *_l1extraParticles_*_*, L1GlobalTriggerReadoutRecord_gtDigis_*_*, GlobalExtBlkBXVector_simGtExtUnprefireable_*_*,
  *_gtStage2Digis__*, *_gmtStage2Digis_Muon_*, *_caloStage2Digis_{Jet,Tau,EGamma,EtSum}_*,
  patPackedTriggerPrescales_patTrigger_{,l1max,l1min}_*
Phase-2 L1 commands of _appendPhase2Digis (L1Trigger_EventContent_cff.py): 75; in Phase-2 FEVTDEBUGHLT: 75; in Phase-2
  MINIAODSIM: 0 (among them keep *_l1tGTProducer_*_*, keep *_l1tGTAlgoBlockProducer_*_*,
  keep *_l1tTTTracksFromTrackletEmulation_*_*, keep *_l1tTTTracksFromExtendedTrackletEmulation_*_*)
```

The two reference tables (`covFiles.txt`; external `data-DataFormats-PatCandidates/V01-01-00`, the link
`$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/DataFormats/PatCandidates`; the only files in its `data/` are
`CovarianceParameterization_version0.root` and `CovarianceParameterization_version1.root`):

```
both versions: axis pt 40 bins 0.1..500 (log), |eta| 20 bins 0..2.5, nHits 22 bins 3..25
schemas used by packedPFCandidates (covariancePackingSchemas 8, 264, 520, 776, 0), same in both versions:
  schema 8   (0,0) logPack ratioToRef 16 levels [-2.5, 2.5]   (4,4) logPack ratioToRef 16384 levels [-4, 4]
  schema 264 (0,0) logPack ratioToRef 16 levels [-2, 2]       (4,4) 16384 levels [-5.996, 4.004]
  schema 520 (0,0) logPack ratioToRef  2 levels [-3, 3]       (4,4)   256 levels [-4, 4]
  schema 776 (0,0) logPack ratioToRef  2 levels [-2, 2]       (4,4)   256 levels [-6.996, 4.004]
  schema 0   (4,4) float16 realValue x 10000 (fallback when the table value is 0)
logPack: unpack = exp(lmin + |i|/levels * (lmax - lmin)) * table  (liblogintpack.h lines 62-72); 2 levels in [-3,3]
  -> ratio exp(-3) = 0.0498 or exp(0) = 1; 16384 levels in [-4,4] -> steps of 8/16384 = 4.9e-4 in ln (0.05 %)
```

The numbers of our event (`miniNumbers.txt`, `covEvent.txt`, `covClamp.txt`, `egNumbers.txt`):

```
packedPFCandidates 2667 (charged 1635, neutral 1032); with track details 1635, all covarianceVersion 1
covarianceSchema: 8: 341, 264: 16, 520: 1238, 776: 40 ; |eta| > 2.5: 173 (32 of schema 8, 141 of schema 520), max 2.932
stored qoverp^2 / table(v1):  schema 520: 1.0 x 1035, 0.0498 x 202, table 0 (schema 0 fallback) x 1
                              schema 776: 1.0 x 29, 0.1353 x 11
                              schema 8: 14 distinct values (0.7316 x 116, 1.0 x 94, ...); 8 at e^-2.5, 7 at the top
stored dsz^2 / table(v1):     schema 8: min 0.018 (= e^-4) median 0.635 max 54.57 (= e^(4 - 8/16384));
                              at the lower edge 1, at the upper edge 6 (7 of 341)
table v0 / table v1 at our candidates (10 % / median / 90 %):
                              qoverp^2 schema 520: 0.44 / 0.85 / 1.13 ; dsz^2 schema 8: 1.01 / 1.83 / 2.74
timeError() = -1 for 2667 of 2667; dtimeAssociatedPV() != 0: 0; vertices with tError > 0: 0; PV0 t = 0, tError = 0
pvAssociationQuality of the 1635 charged: 7 (UsedInFitTight) 976, 6 (UsedInFitLoose) 46, 5 (CompatibilityDz) 166,
                              4 (CompatibilityBTag) 5, 1 (OtherDeltaZ) 373, 0 (NotReconstructedPrimary) 69
offlineSlimmedPrimaryVertices 50; PV0 z = 3.1140 cm (ndof 122.2); nearest vertices to PV0: 0.0654, 0.0917, 0.1664 cm
                              -> 2 within 1 mm, 3 within 2 mm, 9 within 1 cm
offlineBeamSpot: z0 0.4037 cm, sigmaZ 3.5945 cm
puppiWeight: 0 x 2543, 1 x 98, between x 26; 20 distinct values; smallest non-zero 0.3216 (= 82/255)
lostTracks 67, covarianceVersion 1
slimmedElectrons 3: pt 12.50 eta -1.565 isEB 0 (passes '!isEB && pt >= 10'); pt 6.30 eta 0.395 isEB 1;
                    pt 3.94 eta 1.861 isEB 0 (fails); slimmedPhotons 0
edmEventSize: patPackedCandidates_packedPFCandidates__PAT 226758 B uncompressed, 78042 B compressed -> 29.3 B / candidate
```

The beam spots (`conddb list`, `conddb dump`; as in chapter 17) and the density at the centre of a Gaussian:

```
150X_mcRun4_realistic_v1      BeamSpotObjectsRcd BeamSpotObjects_HLLHC_z4p3cm_t193ns_14TeV_nominal_mc     sigmaZ 4.25743 cm
150X_mcRun3_2025_realistic_v1 BeamSpotObjectsRcd BeamSpotObjects_Realistic25ns_13p6TeVCollisions_Winter25_mc_v1  sigmaZ 3.59449 cm
200 / (sqrt(2 pi) * 4.25743) = 18.74 per cm -> x 0.2 cm = 3.75 collisions in +-1 mm
 64 / (sqrt(2 pi) * 3.59449) =  7.10 per cm -> x 0.2 cm = 1.42 collisions in +-1 mm
```

The claims of section 28.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its global tag: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5);
  the MiniAOD of our event written by the PAT job of chapter 24.
- 15 numbers, 8 stored: `R/DataFormats/PatCandidates/interface/PackedCandidate.h` lines 977-991 (`PackedCovariance`, 8
  `uint16_t`); `R/DataFormats/PatCandidates/src/PackedCandidate.cc` lines 85-93 (`packCovariance`, elements (0,0),
  (1,1), (2,2), (3,3), (4,4), (3,4), (1,4), (2,3)); ratio to the table of the same pT, |eta|, hits:
  `R/DataFormats/PatCandidates/src/CovarianceParameterization.cc` lines 151-178 (`meanValue`, hits clamped 2..32 at
  153-157, bins 158-160), 180-195 (`pack`, `ref == 0` -> schema 0 at 185-187), 14-49 (`CompressionElement::pack`,
  `ratioToRef`); `PackedCandidate.h` lines 1016-1023 (the lookup with `pt()`, `eta()`, `numberOfHits()`,
  `numberOfPixelHits()` of the candidate); logarithmic packing `R/DataFormats/Math/interface/liblogintpack.h` lines 27-43
  and 62-72; "2 to 16384 steps": the levels of the schemas above.
- The table chosen by `covarianceVersion`: `CovarianceParameterization.cc` lines 81-84 (file
  `DataFormats/PatCandidates/data/CovarianceParameterization_version%d.root`); `PackedCandidate.h` lines 1108-1122;
  `R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py` line 21 (`covarianceVersion = cms.int32(0), #so
  far: 0 is Phase0, 1 is Phase1`, quoted), lines 31-32 (`phase1Pixel.toModify(packedPFCandidates, covarianceVersion =1
  )`), no other modifier of it in the file; `R/Configuration/Eras/python/Era_Run2_2017_cff.py` lines 4 and 32
  (`phase1Pixel` in `Run2_2017`); `R/Configuration/Eras/python/Era_Phase2_cff.py` line 23
  (`Run3_noMkFit.copyAndExclude([phase1Pixel,trackingPhase1,...])`); effective: the dumps above (also `lostTracks`).
  `R/PhysicsTools/PatAlgos/plugins/PATPackedCandidateProducer.cc` lines 286 and 293-321 (version and schemas set per
  candidate: `covariancePackingSchemas_[0]` for pT > `minPtForTrackProperties` or whitelisted secondary-vertex tracks with
  pixel hits, `[1]` without, `[2]`/`[3]` below, `[4]` photons).
- External version and its content: the `PatCandidates` link in `$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/DataFormats`
  -> `data-DataFormats-PatCandidates/V01-01-00`; its `data/` directory lists the two files only. Axes: `covFiles.txt`.
- Phase-2 vertices take tracks up to |eta| = 4.0: `R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py`
  lines 137-140; `unsortedOfflinePrimaryVertices` DIFF above; chapter 17, section 17.5. 173 of 1635 beyond 2.5, max 2.932:
  `miniNumbers.txt`.
- dz^2 in 0.05 % steps between e^-4 and e^4 times the table (schema 8), 7 of 341 at an edge; q/p^2 of schema 520 equal to
  the table (1035) or e^-3 times it (202): the schema table above, `covEvent.txt`, `covClamp.txt`; `dzError()` =
  sqrt(m(4,4)): `PackedCandidate.h` lines 777-780; schema 8 also for secondary-vertex tracks below 0.95 GeV:
  `PATPackedCandidateProducer.cc` lines 293-295 (`whiteList`); in `miniNumbers.txt` 357 candidates have schema 8 or
  264 and 354 have pT or ptTrk above 0.95 GeV: 3 secondary-vertex tracks below it.
- "parameterized" quoted from `PackedCandidate.h` lines 787-788 (`/// Return reference to a pseudo track made with
  candidate kinematics, /// parameterized error for eta,phi,pt and full IP covariance`).
- Tables v0 / v1 at our candidates: `covEvent.txt` (10 %, median, 90 %); "80 %" = between the 10 % and 90 % quantiles.
- One table per process: `PackedCandidate.h` lines 1114-1121 (`std::call_once`, the exception quoted verbatim).
- `storeTiming`: `packedPFCandidates_cfi.py` lines 26-28 (defaults False, `timeMap`/`timeMapErr` empty), 47-48
  (`phase2_timing.toModify(packedPFCandidates, storeTiming = cms.bool(True))`); `phase2_timing` in the Phase-2 era:
  `Era_Phase2_cff.py` line 24; effective: dump above. The copy of the PF time: `PATPackedCandidateProducer.cc` lines
  140-146 (`timeFromValueMap_` only if both maps are given) and 405-417 (`cand.isTimeValid()` -> `setTime(cand.time(),
  cand.timeError())`). The PF time: `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 80-105 and the
  effective `particleFlowBlock` dump (`tofPID:t0`, threshold 0.5); `R/RecoParticleFlow/PFProducer/src/PFAlgo.cc` lines
  3189-3191 (charged hadrons); no time for candidates made of clusters: chapter 21, section 21.5.
- Time relative to the vertex: `PackedCandidate.h` line 1013 (`setTime` -> `setDTimeAssociatedPV(aTime -
  vertexRef()->t(), ...)`), 994-1009 (`time()`, `timeError()`), 1158-1163 (constants); `PackedCandidate.cc` lines
  459-471, 474-484 (comments quoted: `minimum value 0.002 = 2ps (packed as 1)`, `maximum value 0.5 ns (packed as
  255)`, `constant *relative* precision of about 2%`), 515-530 (`timeError * 2^EXPO_TIME_WITHERROR (~1.6% if
  EXPO_TIME_WITHERROR = -6)`, `about 260 sigmas`; beyond, the no-error log packing).
- The vertex of the packed candidates: `packedPFCandidates_cfi.py` line 5 (`inputVertices offlineSlimmedPrimaryVertices`);
  `offlineSlimmedPrimaryVertices` SAME (src `offlinePrimaryVertices`); `R/PhysicsTools/PatAlgos/plugins/PATVertexSlimmer.cc`
  line 59 (`reco::Vertex(v.position(), co, v.t(), v.chi2(), v.ndof(), 0)`, with `co = v.covariance4D()` line 51);
  `fromTracksPID`: `R/RecoVertex/Configuration/python/RecoVertex_cff.py` lines 87-90 (`phase2_timing_layer`, in the era,
  `Era_Phase2_cff.py` line 24); `offlineSlimmedPrimaryVertices4D`:
  `R/PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py` lines 224-226,
  `R/PhysicsTools/PatAlgos/python/slimming/slimming_cff.py` lines 115-118,
  `R/PhysicsTools/PatAlgos/python/slimming/offlineSlimmedPrimaryVertices4D_cfi.py` line 4; "no packed candidate points
  to them": `inputVertices` is the only vertex collection of `PATPackedCandidateProducer` used for the references
  (lines 218-221, 254-260, 284).
- The association: `R/CommonTools/RecoAlgos/python/primaryVertexAssociation_cfi.py` lines 4-9 (clone of
  `sortedPFPrimaryVertices`, no Phase-2 modifier); `R/CommonTools/RecoAlgos/plugins/PrimaryVertexSorter.h` lines 366-369
  (0.1 cm, 5, 0.05 cm, 3) and 377 (`useTiming` false), 340 (`sortedPFPrimaryVertices`); effective: SAME in the dumps;
  `R/CommonTools/RecoAlgos/src/PrimaryVertexAssignment.cc` lines 20-31 (highest track weight), 78-79 (`UsedInFit`),
  85-108 (nearest by significance), 114-122 (the window; `useTime` false since `useTiming_` false, lines 45-50),
  133-134 (`PrimaryDz`); the mapping to the packed qualities `PATPackedCandidateProducer.cc` line 37 (`qualityMap =
  {1, 0, 1, 1, 4, 4, 5, 6}`) and 285-290 (`UsedInFitTight` if weight > 0.5); `fromPV()`: `PackedCandidate.h` lines
  716-731, the qualities 736-743. CHS on MiniAOD reads `fromPV`: chapter 17, section 17.5 (the `pfCHS` cut, SAME).
  1022 = 976 + 46 (qualities 7 and 6), 166 (quality 5): `miniNumbers.txt`.
- The vertices of our event: `miniNumbers.txt`; the first is the signal: chapter 17 (`chapter_17_Vertex.tex` lines 63
  and 233). The beam spots and the densities: the block above and chapter 17, section 17.5 (same numbers); the Gaussian
  is stated in the text as an assumption.
- PUPPI weights: `PackedCandidate.cc` lines 428-442 (`uint8_t` x 255, `int8_t` difference x 127);
  `PATPackedCandidateProducer.cc` lines 397-403; counts `miniNumbers.txt`; the Phase-2 tune: chapter 22, section 22.5;
  "no time input": no time parameter in the `puppi` dump (chapter 17, section 17.5, says the same).
- The 2025 file has no time: `miniNumbers.txt`.
- The content: the `diff` above; `MicroEventContent_cff.py` lines 220-226 (`phase2_hgcal`, `phase2_timing` additions),
  `R/L1Trigger/Configuration/python/L1Trigger_EventContent_cff.py` lines 105-112 (CICADA, comment quoted, modifier
  `stage2L1Trigger_2024`); `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` lines 489-493 (comment quoted:
  `# EGamma objects from HGCal are not yet in GED` / `# so add companion collections for Phase-II MiniAOD production`),
  lines 107-108 (`phase2_muon`, the muon cut); `R/RecoEgamma/EgammaTools/python/slimmedEgammaHGC_cff.py` lines 46 and 97
  (cuts); sources of the PAT e/gamma: the dumps above. Our electrons: `egNumbers.txt`.
- "Everything else ... the same": the SAME list above (all scheduled in both).
- One packed candidate per PF candidate: `PATPackedCandidateProducer.cc` line 236 (loop over all `cands`), 283-284 and
  332-333 (one `push_back` in each branch); 29 bytes: `edmEventSize` (78042 / 2667 = 29.3).
- Phase-2 fills the time fields "empty in our file": `PackedCandidate.h` lines 1073-1074 (`packedTime_`,
  `packedTimeError_` members of every candidate) and `miniNumbers.txt` (all zero/-1 in 2025).
- The trigger: `MicroEventContent_cff.py` lines 63-65 (prescales), 66-76 (comments quoted: `# old L1 trigger`, `# stage
  2 L1 trigger`); `R/PhysicsTools/PatAlgos/python/triggerLayer1/triggerProducer_cfi.py` lines 9 (`l1tAlgBlkInputTag`)
  and 37 (`stage2L1Trigger.toModify(patTrigger, stageL1Trigger = 2)`); `patTrigger` SAME; `l1min`/`l1max` produced by
  `R/PhysicsTools/PatAlgos/plugins/PATTriggerProducer.cc` lines 383-384 and 784-808 (L1 prescale of each HLT path from
  the prescale provider); `gtStage2Digis` FED 1404: dump; the L1 of our event: chapter 12 (stage-2). The Phase-2 L1
  commands: `L1Trigger_EventContent_cff.py` lines 183-265 (`# adding phase2 trigger`, `_appendPhase2Digis`, applied
  to `L1TriggerFEVTDEBUG` by `phase2_muon` at line 265); counted by calling `_appendPhase2Digis` on an empty list and
  intersecting with the two output modules of the Phase-2 configuration (75 / 75 / 0).

Not verified, and not claimed: how and on which tracks the two covariance tables were derived, and whether a table for
the Phase-2 tracker is foreseen (only the comment `0 is Phase0, 1 is Phase1` and the file contents are read); how far
the errors of Phase-2 tracks lie from the version-0 table, and how many would be clipped (no Phase-2 job: the text
compares only the two tables at the positions of our 2025 candidates); that the number of hits of Phase-2 tracks stays
within the table (axis 3..25) and within the packed hit counters (`trackPixelHitsMask = 7`, `PackedCandidate.h` lines
624-646); the hit pattern of the pseudo-track rebuilt from a packed candidate, which lays the hits on the layers of the
Phase-1 tracker (``TIB (4 layers), then TOB (6 layers), then TEC (9) and then TID(3)'', `PackedCandidate.cc` lines
296-324), against the Phase-2 tracker geometry (not checked); the fraction of Phase-2 candidates with a valid time; how
the collisions of HL-LHC are distributed along z (the HLLHC vertex generator is a crab-crossing model, chapter 17; the
Gaussian of the offline beam spot width is an assumption, said so in the text) and the meaning of `t193ns` in the tag
name; what `gtStage2Digis` would contain in a Phase-2 event (whether the raw data of Phase-2 has the stage-2 FED 1404);
the per-event size of a Phase-2 MiniAOD (no Phase-2 file; the text gives only the bytes per candidate of our file);
whether Phase-2 `slimmedElectrons` contains any object outside the barrel (only the comment "not yet in GED" and the
sources are read; the text says "with that cut" for our two endcap electrons).

The per-module dumps (`p2mods/`, `r3mods/`), the schedule and output-command lists and the helper scripts named above
(`dumpOut.py`, `schedMods.py`, `covFiles.py`, `covTables.py`, `covEvent.py`, `covClamp.py`, `miniNumbers.py`,
`egNumbers.py`) were made in a scratch directory and are not kept.
