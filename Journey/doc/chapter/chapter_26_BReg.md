# [E+] Chapter 26, BReg: technical companion

The flavour-aware jet energy regression of UParT and ParticleNet: the visible correction (ptcorr), the neutrino
correction (ptnu) and the resolution (ptreslow, ptreshigh). ONE sample, the mixed event (Rule H of the Constitution). A
stage that adds energy (Rule L2): the five sections of Rule B, B3 in one subsection per ingredient. Script:
`test/26_BReg/run_26_BReg.sh`; everything it produces goes to `test/26_BReg/out/`. Every number of
`doc/chapter/chapter_26_BReg.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/24_JEC/out/step8_MINIAOD_24_JEC.root`; the truth from `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

None: the regression is made by the networks of the b tagging in the PAT job of chapter 24 (`chapter_24_JEC.md`,
section 1; `PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py`); its outputs are stored as discriminators
of `slimmedJetsPuppi` (`<module>:ptcorr`, `:ptnu`, `:ptreslow`, `:ptreshigh` for
`pfUnifiedParticleTransformerAK4JetTags`, `pfUnifiedParticleTransformerAK4V1JetTags`,
`pfParticleNetFromMiniAODAK4PuppiCentralJetTags`, `pfParticleNetFromMiniAODAK4PuppiForwardJetTags`) and of
`slimmedJets` (`pfParticleNetFromMiniAODAK4CHSCentralJetTags`). NanoAOD (chapter 29) turns them into the variables
`UParTAK4RegPtRawCorr`, `...Neutrino`, `...Res`, `UParTAK4V1RegPtRaw*`, `PNetRegPtRaw*`.

## 2. The cmsRun on the python config

None.

## 3. The analyzer configs

```
cd $J/test/26_BReg/out
python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py \
  pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour > params_26_BReg.txt
python3 ../breg_26_BReg.py ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  ledger_26_BReg.txt jets_26_BReg.txt > breg_26_BReg.txt
python3 ../bregPages_26_BReg.py jets_26_BReg.txt $PWD/breg_26_BReg.pdf "<label>" > bregpages_26_BReg.log
```

- `breg_26_BReg.py` (FWLite):
  - section 0: the truth: the b quarks (status 23), the generator jets with (`ak4GenJets`) and without
    (`ak4GenJetsNoNu`) neutrinos, the stable neutrinos of `genParticles` and their mother, `genMetTrue`, the stable
    products of the B- with their distance to the b generator jet, the difference of the two generator jets.
  - section 1: what the jet is missing: raw, JEC and the two generator jets for our two PUPPI jets; the CHS jets with
    the CHS ParticleNet.
  - section 2: the four outputs of every network for every jet, with (q84 - q16)/2 and its ratio to ptcorr.
  - section 3: our two jets after each correction and their response; the 16-84 % band; the energy with the
    four-vector of the JEC jet scaled by the ratio of pT.
  - section 4: all jets: the response after JEC and after the visible regression to the matched `ak4GenJetsNoNu`
    (dR < 0.2); "PNet" is the central model below |eta| 2.5 and the forward one above, as NanoAOD takes it.
  - writes `ledger_26_BReg.txt` and `jets_26_BReg.txt` (J: every jet with raw and JEC pT, eta, phi, hadron flavour,
    UParT BvsAll, the generator jets without and with neutrinos, and the four outputs of UParT, UParT V1 and ParticleNet;
    G: the generator jets of the b and the bbar; N: the neutrino; P: the particles of the b generator jet).
- `bregPages_26_BReg.py` (`test/common/recoDisplay.py`) draws `breg_26_BReg.pdf` and the PNGs
  `breg_26_BReg_<page>_run1_event1.png`, pages `miss`, `reg`, `num`, `event`.

## 4. The tables

### 4.1 The ledger (`ledger_26_BReg.txt`, in full)

```
== ledger_26_BReg: the jet energy regression of the event 1:1:1 (slimmedJetsPuppi of the MiniAOD of chapter 24)

-- 1. Energy: what the regression adds to our two jets [GeV], against the JEC of chapter 24 and the truth
   jet   network     E JEC   E visible  E with nu |  pT JEC  pT visible  pT with nu | gen NoNu E/pT   gen with nu E/pT
   b     UParT       198.64    202.46    244.70  |   78.79     80.30     97.06  |  203.54  79.82    301.02 117.79
   bbar  PNet nano  2705.42   3015.92   3020.69  |  126.74    141.29    141.51  | 2457.41 115.94   2457.41 115.94
   added to the b jet: +46.06 GeV of energy (+18.27 of pT) over the JEC; the true neutrino: E 95.51, pT 37.46

-- 2. Found: the response of our two jets to their generator jets
   b    JEC 0.987 of NoNu, 0.669 of with nu | UParT visible 1.006 of NoNu, with nu 0.824 of with nu
   bbar JEC 1.093 of NoNu, 1.093 of with nu | PNet nano visible 1.219 of NoNu, with nu 1.221 of with nu
## ledger b_jec=78.79 b_vis=80.30 b_full=97.06 b_gen_nonu=79.82 b_gen=117.79 nu_pt=37.46
```

The energy of the regressed jet is that of the JEC jet scaled by the ratio of the regressed to the JEC pT (eta, phi and
mass/pT kept): the regression is a factor on pT; NanoAOD stores the factors only.

### 4.2 The numbers of the subsections (`breg_26_BReg.txt`, in full, and `bregpages_26_BReg.log`)

```
== breg_26_BReg: the jet energy regression of the event 1:1:1 (slimmedJetsPuppi of the MiniAOD of chapter 24)

-- 0. The truth
   b    quark (status 23): pT 113.22 eta -1.439 phi -2.151 | ak4GenJets pT 117.79 eta -1.589 phi -2.084 E 301.02, 24 particles, 1 neutrinos | ak4GenJetsNoNu pT 79.82 E 203.54
   bbar quark (status 23): pT 113.22 eta -3.753 phi 0.991 | ak4GenJets pT 115.94 eta -3.746 phi 1.008 E 2457.41, 18 particles, 0 neutrinos | ak4GenJetsNoNu pT 115.94 E 2457.41
   stable neutrinos in genParticles (the signal): 1
      pdgId -12 pT 37.46 eta -1.588 phi -2.098 E 95.51, from -521; dR to the b generator jet 0.014
   genMetTrue: pT 37.46 phi -2.098
   B- pT 94.28 E 235.85: 9 stable products, 9 within dR 0.4 of the b generator jet; visible pT sum inside 56.87
      pdgId   -12 pT  37.46 eta -1.588 phi -2.098 dR 0.014
      pdgId    22 pT  17.73 eta -1.566 phi -2.083 dR 0.023
      pdgId   211 pT  13.31 eta -1.545 phi -2.081 dR 0.044
      pdgId  -211 pT  11.00 eta -1.533 phi -2.065 dR 0.059
      pdgId   310 pT   7.96 eta -1.606 phi -2.060 dR 0.029
      pdgId    11 pT   4.95 eta -1.431 phi -2.210 dR 0.202
      pdgId    22 pT   1.46 eta -1.682 phi -2.106 dR 0.096
      pdgId    22 pT   0.30 eta -1.598 phi -2.292 dR 0.208
      pdgId    22 pT   0.16 eta -1.521 phi -2.018 dR 0.095
   b: ak4GenJets - ak4GenJetsNoNu: pT 117.79 - 79.82 = 37.97 (the vector difference 37.98), E 97.48
   bbar: ak4GenJets - ak4GenJetsNoNu: pT 115.94 - 115.94 = 0.00 (the vector difference 0.00), E 0.00

-- 1. What the jet is missing (raw, JEC of chapter 24, the generator jets with and without neutrinos)
   b    raw PUPPI 69.65 (0.873 of NoNu, 0.591 of with nu); JEC 78.79 (0.987, 0.669); NoNu 79.82, with nu 117.79; raw -> NoNu 10.17 GeV, NoNu -> with nu 37.97 GeV
   bbar raw PUPPI 124.47 (1.074 of NoNu, 1.074 of with nu); JEC 126.74 (1.093, 1.093); NoNu 115.94, with nu 115.94; raw -> NoNu -8.53 GeV, NoNu -> with nu 0.00 GeV
   bbar CHS (slimmedJets): raw 146.56, JEC 121.94; ParticleNet CHS ptcorr 0.0000 ptnu 0.0000 -> 0.00, 0.00
   b    CHS (slimmedJets): raw 73.62, JEC 79.03; ParticleNet CHS ptcorr 1.1326 ptnu 1.0173 -> 83.39, 84.83

-- 2. The regression: the four outputs of each network (factors on the raw pT), every jet of slimmedJetsPuppi
   jet   raw pT    eta  hadFl | network   ptcorr    ptnu  ptreslow ptreshigh | (q84-q16)/2  /ptcorr
   0   124.47 -3.753   5  | UParT     -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 bbar
   0   124.47 -3.753   5  | UParT V1  -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 bbar
   0   124.47 -3.753   5  | PNet       0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 bbar
   0   124.47 -3.753   5  | PNet fwd   1.1351   1.0016   1.0156   1.2546 |   0.1195   0.1053 bbar
   1    69.65 -1.575   5  | UParT      1.1529   1.2087   1.0178   1.2833 |   0.1327   0.1151 b
   1    69.65 -1.575   5  | UParT V1   1.1984   1.2488   1.0645   1.3229 |   0.1292   0.1078 b
   1    69.65 -1.575   5  | PNet       1.1262   1.0210   1.0326   1.2161 |   0.0917   0.0815 b
   1    69.65 -1.575   5  | PNet fwd   0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 b
   2    20.88  1.165   0  | UParT      0.7180   0.9334   0.5407   0.9049 |   0.1821   0.2536 
   2    20.88  1.165   0  | UParT V1   0.7230   0.9395   0.5093   0.9387 |   0.2147   0.2970 
   2    20.88  1.165   0  | PNet       0.8140   1.0042   0.5987   1.0334 |   0.2173   0.2670 
   2    20.88  1.165   0  | PNet fwd   0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   3     7.45 -2.664   0  | UParT     -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 
   3     7.45 -2.664   0  | UParT V1  -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 
   3     7.45 -2.664   0  | PNet       0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   3     7.45 -2.664   0  | PNet fwd   1.5270   1.0053   0.8359   2.2599 |   0.7120   0.4663 
   4     7.23 -2.711   0  | UParT     -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 
   4     7.23 -2.711   0  | UParT V1  -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 
   4     7.23 -2.711   0  | PNet       0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   4     7.23 -2.711   0  | PNet fwd   1.8071   1.0041   1.2019   2.4609 |   0.6295   0.3483 
   5    11.01 -2.025   0  | UParT      1.0832   1.0919   0.8156   1.3776 |   0.2810   0.2594 
   5    11.01 -2.025   0  | UParT V1   0.9737   1.0593   0.7009   1.2579 |   0.2785   0.2860 
   5    11.01 -2.025   0  | PNet       1.2199   1.0103   0.9160   1.5445 |   0.3142   0.2576 
   5    11.01 -2.025   0  | PNet fwd   0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   6     9.50  0.644   0  | UParT      1.4049   1.4135   1.0705   1.9004 |   0.4149   0.2953 
   6     9.50  0.644   0  | UParT V1   1.0452   1.0601   0.9243   1.1607 |   0.1182   0.1131 
   6     9.50  0.644   0  | PNet       1.2254   0.1745   1.0701   1.3739 |   0.1519   0.1240 
   6     9.50  0.644   0  | PNet fwd   0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   7     8.73  1.829   0  | UParT      1.0884   1.0100   0.8710   1.3299 |   0.2294   0.2108 
   7     8.73  1.829   0  | UParT V1   0.8044   0.9962   0.4474   1.1761 |   0.3644   0.4530 
   7     8.73  1.829   0  | PNet       1.0434   1.0094   0.7091   1.4024 |   0.3466   0.3322 
   7     8.73  1.829   0  | PNet fwd   0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   8     5.95  4.835   0  | UParT     -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 
   8     5.95  4.835   0  | UParT V1  -1.0000  -1.0000  -1.0000  -1.0000 |   0.0000  -1.0000 
   8     5.95  4.835   0  | PNet       0.0000   0.0000   0.0000   0.0000 |   0.0000  -1.0000 
   8     5.95  4.835   0  | PNet fwd   2.1155   1.0054   1.6954   2.5501 |   0.4273   0.2020 

-- 3. The numbers of our two jets: pT [GeV] after each correction and the response to the generator jets
   b jet (eta -1.575): generator NoNu 79.82, with nu 117.79; raw 69.65
      JEC (L2L3, chapter 24)        78.79   0.987 of NoNu  0.669 of with nu
      UParT     visible   80.30   1.006 of NoNu (16-84%: 70.89-89.39) | with nu   97.06   0.824 of with nu
      UParT V1  visible   83.47   1.046 of NoNu (16-84%: 74.14-92.14) | with nu  104.23   0.885 of with nu
      PNet      visible   78.44   0.983 of NoNu (16-84%: 71.92-84.70) | with nu   80.09   0.680 of with nu
      PNet fwd  no regression (ptcorr 0.0)
   bbar jet (eta -3.753): generator NoNu 115.94, with nu 115.94; raw 124.47
      JEC (L2L3, chapter 24)       126.74   1.093 of NoNu  1.093 of with nu
      UParT     no regression (ptcorr -1.0)
      UParT V1  no regression (ptcorr -1.0)
      PNet      no regression (ptcorr 0.0)
      PNet fwd  visible  141.29   1.219 of NoNu (16-84%: 126.41-156.16) | with nu  141.51   1.221 of with nu

   the energy, scaling the four-vector of the JEC jet by the ratio of pT (eta, phi and mass/pT kept):
   b    E: JEC 198.64, visible (UParT) 202.46, with nu 244.70; generator NoNu 203.54, with nu 301.02
   bbar E: JEC 2705.42, visible (PNet nano) 3015.92, with nu 3020.69; generator NoNu 2457.41, with nu 2457.41

-- 4. All jets: response to the matched ak4GenJetsNoNu (dR < 0.2) after JEC and after the visible regression
   jet  raw pT    eta  hadFl  genNoNu   JEC/gen  UParT/gen  PNet/gen (central or forward)
   0  124.47 -3.753   5   115.94    1.093     -1.000     1.219 bbar
   1   69.65 -1.575   5    79.82    0.987      1.006     0.983 b
   2   20.88  1.165   0    13.76    1.699      1.089     1.235 
   3    7.45 -2.664   0   no generator jet within dR 0.2
   4    7.23 -2.711   0   no generator jet within dR 0.2
   5   11.01 -2.025   0    12.40    1.110      0.962     1.083 
   6    9.50  0.644   0   no generator jet within dR 0.2
   7    8.73  1.829   0    13.33    0.770      0.713     0.683 
   8    5.95  4.835   0   no generator jet within dR 0.2
```

```
num page: bbar raw 124.47; bbar JEC 126.74; bbar PNet visible 141.29; bbar PNet with #nu 141.51; b raw 69.65; b JEC 78.79; b UParT visible 80.30; b UParT with #nu 97.06; b PNet visible 78.44; b PNet with #nu 80.09
  page breg_26_BReg_miss_run1_event1.png
  page breg_26_BReg_reg_run1_event1.png
  page breg_26_BReg_num_run1_event1.png
  page breg_26_BReg_event_run1_event1.png
```

### 4.3 The parameters (`params_26_BReg.txt`)

| module | parameter | value |
|---|---|---|
| `pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags` | `model_path`; the last four `flav_names` | `UParTAK4/PUPPI/V01/modelfile/model.onnx`; ptcorr ptreshigh ptreslow ptnu (30 outputs in all) |
| `pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags` | `model_path` | `UParTAK4/PUPPI/V00/UParTAK4.onnx` |
| `pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags` | `model_path`, `preprocess_json`; jets | `ParticleNetFromMiniAODAK4/PUPPI/Central/...`; abs(eta) < 2.5 (tag info `max_jet_eta`) |
| `pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags` | `model_path`; `flav_names` | `.../PUPPI/Forward/...`; probq probg ptcorr ptreshigh ptreslow ptnu; 2.5 <= abs(eta) < 5 |
| `pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour` | `model_path` | `.../CHS/Central/...` (the CHS jets, abs(eta) < 2.5) |
| `jetPuppiTable` (NanoAOD, `jetsAK4_Puppi_cff.py` lines 78-80, 94-99) | `PNetRegPtRawCorr`, `...Neutrino`, `...Res`; `UParTAK4RegPtRawCorr`, `...Neutrino`, `...Res` | central below abs(eta) 2.5, forward above; UParT -1 where ptcorr <= 0; Res = (ptreshigh - ptreslow)/2, in units of the raw pT |
| `ak4GenJetsNoNu` (`RecoJets/Configuration/python/RecoGenJets_cff.py` line 9) | `src` | `genParticlesForJetsNoNu` = `genParticlesForJets` with `ignoreParticleIDs += [12, 14, 16]` (`GenJetParticles_cff.py` lines 24-25) |

The order of the outputs. The producer of ParticleNet stores output i under `flav_names[i]`
(`R/RecoBTag/ONNXRuntime/plugins/BoostedJetONNXJetTagsProducer.cc`, line 189); `flav_names` ends with ptcorr,
ptreshigh, ptreslow, ptnu (`R/RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py`, lines 47, 71, 95, 119),
while the `output_names` of the `preprocess.json` of the data package end with target_pt, target_pt_q16, target_pt_q84,
target_pt_nu. Read by position, ptreshigh would be the 16 % quantile. The stored values have ptreshigh > ptreslow for
every jet of the event (section 2 above), so the names fit the values; whether the json lists the outputs in the order
of the model was not checked (the model has one output tensor). Not used in the text.

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 26.2 | `breg_26_BReg_miss_run1_event1.png` | the generator jet of the b in eta-phi: its 24 particles, the antineutrino, the axes, the PUPPI jet |
| 26.3 | `breg_26_BReg_reg_run1_event1.png` | the factors on the raw pT of every jet: JEC, UParT with its band, ParticleNet, the truth |
| 26.4 | `breg_26_BReg_num_run1_event1.png` | our two jets correction by correction against the generator jets |
| 26.5 | `breg_26_BReg_event_run1_event1.png` | the ledger display: every jet with its JEC and regressed pT, the generator jets, the antineutrino |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 26.5 come from the MiniAOD of chapter 24
(`test/24_JEC/out/step8_MINIAOD_24_JEC.root`, event 1:1:1), read with FWLite (`jetcands.py`, `bjetcands.py`,
`electron.py`, `photons.py`; outputs `jetcands.txt`, `bjetcands.txt`, `electron.txt`, `photons.txt`); the regression
outputs of our jets are those of section 26.3.

The configurations compared (no cmsRun job on the event; `process.dumpPython()` of every module, ES producer and PSet
of each, after the era modifiers and the customisations, 3691 objects in Phase-2 and 3667 in 2025, compared label by
label: 3246 SAME, 405 DIFF, 40 only in Phase-2, 16 only in 2025; the part that runs checked with the dependency closure
of `slimmedJetsPuppi` and `jetPuppiTable`, InputTags followed recursively):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename p2_recopatnano_cfg.py --no_exec                       # 150X_mcRun4_realistic_v1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename r3_recopatnano_cfg.py --no_exec                       # 150X_mcRun3_2025_realistic_v1
python3 dumpmods.py p2_recopatnano_cfg.py p2mods ; python3 dumpmods.py r3_recopatnano_cfg.py r3mods
python3 compare.py p2mods r3mods > compare.txt
python3 closure.py p2_recopatnano_cfg.py slimmedJetsPuppi,jetPuppiTable   # 693 modules (Phase-2), 774 (2025)
```

The result of the comparison:

```
48 labels matching UnifiedParticleTransformer|ParticleNetFromMiniAODAK4|slimmedJets|jetPuppi|finalJetsPuppi|
   updatedJetsPuppi|jetTable|finalJets$|updatedJets|jetCorrFactorsNano: 48 SAME, 0 DIFF
in the closure of slimmedJetsPuppi + jetPuppiTable, identical lists in both configurations (26 such modules):
  pfUnifiedParticleTransformerAK4{TagInfos,JetTags,DiscriminatorsJetTags}SlimmedPuppiWithDeepTags   (model V01)
  pfUnifiedParticleTransformerAK4V1{TagInfos,JetTags,DiscriminatorsJetTags}SlimmedPuppiWithDeepTags (model V00)
  pfParticleNetFromMiniAODAK4Puppi{Central,Forward}{TagInfos,JetTags,DiscriminatorsJetTags}SlimmedPuppiWithDeepTags
  pfParticleNetFromMiniAODAK4CHSCentral{TagInfos,JetTags,DiscriminatorsJetTags}SlimmedDeepFlavour
  pfUnifiedParticleTransformerAK4{TagInfos,JetTags} (on ak4PFJetsCHS; read by slimmedTaus, reached via linkedObjects)
  slimmedJets slimmedJetsNoDeepFlavour slimmedJetsPuppi slimmedJetsPuppiNoDeepTags
  jetPuppiCorrFactorsNano updatedJetsPuppi updatedJetsPuppiWithUserData finalJetsPuppi jetPuppiTable
UParT tag infos (both): max_jet_eta 2.5, min_jet_pt 0, is_weighted_jet True, puppi_value_map packedpuppi,
  candidates packedPFCandidates, secondary_vertices slimmedSecondaryVertices, vertices offlineSlimmedPrimaryVertices
ParticleNet tag infos (both): PUPPI Central min_jet_eta 0 max_jet_eta 2.5 min_jet_pt 0; PUPPI Forward 2.5 / 5.0 / 0;
  CHS Central 0 / 2.5 / 15; electrons slimmedElectrons, photons slimmedPhotons, puppi_value_map packedpuppi
DIFF that matter here:
  puppi, puppiNoLep, packedpuppi, packedpuppiNoLep (DeltaZCut 0.1 vs 0.3; EtaMinUseDeltaZ 4.0 vs 2.4; regions
       Phase-2 {0-2.5, 2.5-3.5 central; 3.5-10 forward} vs 2025 {0-2.5 central; 2.5-3.0, 3.0-10 forward})
  packedpuppi: useExistingWeights True in both (reads the weights of puppi stored in packedPFCandidates)
  packedPFCandidates (storeTiming True vs False; covarianceVersion 0 vs 1); lostTracks (covarianceVersion 0 vs 1)
  pfDeepCSVJetTags, pfDeepCSVJetTagsPuppi, pfNegativeDeepCSVJetTags, pfPositiveDeepCSVJetTags
       (NNConfig DeepCSV_PhaseII.json vs DeepCSV_PhaseI.json) -- the only b-tag modules with a Phase-2 file
  pfDeepFlavourJetTags SAME: DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx in both
  other b/c-tag DIFF, none to a file named Phase-2: charmTagsComputerCvsB/CvsL (+Negative/Positive)
       c_vs_b_sklearn.weight.xml / c_vs_udsg_sklearn.weight.xml vs c_vs_b_PhaseI.xml / c_vs_udsg_PhaseI.xml;
       candidateBoostedDoubleSecondaryVertexAK8Computer BoostedDoubleSV_AK8_BDT_v4 vs ..._BDT_PhaseI_v1
  no module of the Phase-2 dump reads DeepFlavourV01_PhaseII or DeepFlavourV02_PhaseII
ONLY-P2: mergedSlimmedElectronsForTauId (PATElectronCollectionMerger of slimmedElectrons + slimmedElectronsHGC),
  read only by deepTau2026v2p5ForMini (also ONLY-P2); slimmedElectronsHGC, patElectronsHGC SAME (exist in both dumps)
  patElectrons SAME: electronSource reducedEgamma:reducedGedGsfElectrons; slimmedElectrons <- selectedPatElectrons
  (cut '') <- patElectrons
unsortedOfflinePrimaryVertices DIFF (TkFilterParameters.maxEta 4.0 vs 2.4); particleFlowBlock DIFF (TRACK:HFEM,
  TRACK:HFHAD only in Phase-2, lines 200 and 208 of the dump)
```

The data package and its models (toolbox
`$CMSSW_RELEASE_BASE/config/toolbox/el9_amd64_gcc12/tools/selected/cmsswdata.xml`, line 69
`CMSSW_DATA_PACKAGE="RecoBTag/Combined=V01-29-00"`, line 173 the search path
`/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00`; `D` = that path + `/RecoBTag/Combined/data`):

```
D/UParTAK4: HIN/V00, PUPPI/V00/UParTAK4.onnx, PUPPI/V01/modelfile/model.onnx   (no README, no json)
D/ParticleNetFromMiniAODAK4: README.md, CHS/{Central,Forward}, PUPPI/{Central,Forward}: modelfile/model.onnx + preprocess.json
D (top): DeepCSV_PhaseII.json, DeepCSV_PhaseI.json, DeepFlavourV01_PhaseII/model.onnx,
         DeepFlavourV02_PhaseII/DeepJet_retraining_phase2_new_inputs.onnx, DeepFlavourV04_12X_training, HLT, models, ...
README.md of ParticleNetFromMiniAODAK4, lines 5-6: "The training sample consists of about 80M jets sampled uniformly
  in pT and eta and taken from a large mix of physics processes including ggH, DY, QCD, and tt from the Run2UL2018
  samples."; lines 8-9: "The scope of the forward network is reduced with respect to the central training, performing
  q vs. g tagging and jet pT regression."
ONNX metadata (onnxruntime get_modelmeta): producer pytorch, graph torch_jit, description '', no custom metadata (all four)
  UParT V01 inputs input_1..8 [N,n,25] [N,n,18] [N,n,8] [N,n,14] [N,n,4] x4; output softmax [N,30]
  PNet PUPPI Central inputs pf_features [N,41,n_pf], sv_features [N,10,n_sv], lt_features [N,19,n_lt] (+points,
  masks); output [N,20]; Forward pf_features [N,40,n_pf], sv 10, lt 19; output [N,6]
preprocess.json PUPPI Central: input_names pf_points pf_features pf_mask sv_points sv_features sv_mask lt_points
  lt_features lt_mask; pf max_length 50 (Forward 35), sv 5, lt 5; output_names ... label_b label_c label_uds label_g
  target_pt target_pt_q16 target_pt_q84 target_pt_nu (Forward: label_q label_g + the four targets)
  pf_features: pt_log energy_log eta deta dphi charge frompv nlostinnerhits track_chi2 track_qual dz dzsig dxy dxysig
  etarel pperp_ratio ppara_ratio trackjet_d3d trackjet_d3dsig trackjet_dist trackjet_decayL npixhits nstriphits id
  tau_signal hcalfraction calofraction muon_{isglobal,chi2,segcomp,nvalidhit,nstation}
  electron_{detaIn,dphiIn,sigIetaIeta,sigIphiIphi,r9,convProb} photon_{sigIetaIeta,r9,eVeto}  (Forward: no tau_signal)
  grep -c puppiw: 0 (PUPPI Central, PUPPI Forward, CHS Central); grep -ci time: 0
```

What the event gives (`jetcands.txt`, `bjetcands.txt`, `electron.txt`, `photons.txt`):

```
offlineSlimmedPrimaryVertices 50, rho 39.565, packedPFCandidates 2667, lostTracks 67, slimmedSecondaryVertices 3
PUPPI b jet (raw 69.65, eta -1.575): 14 daughters: 6 charged hadrons, 1 electron (pdgId 11), 7 photons; puppiWeight
  0.996-1.000 for all; sum pt*w 69.85; |eta|>1.48: 12 of 14, pt*w 67.05 GeV; eta range -1.686..-1.405
  hcalFraction of the charged hadrons 0.86 1.00 0 0.86 0.86 0 (pt 13.21 11.05 6.96 3.64 2.09 0.47), photons and electron 0
CHS b jet (raw 73.62): 22 daughters (10 charged, 12 neutral); the 8 not in the PUPPI jet have puppiWeight 0:
  pi 0.67, 0.40, 0.13 and photons 0.60, 0.59, 0.58, 0.57, 0.47 GeV = 4.01 GeV (raw difference 3.97 GeV)
ParticleNet visible pT: CHS 73.62*1.1326 = 83.38, PUPPI 69.65*1.1262 = 78.44 GeV (difference 4.94); ak4GenJetsNoNu 79.82
full regression of the PUPPI b jet: UParT 69.65*1.1529*1.2087 = 97.06; ParticleNet 69.65*1.1262*1.021 = 80.09 GeV
b-jet electron (a leg of a converted photon of the B decay, chapters 18 and 25; the electron of the B itself has no
  track): pt 12.50, eta -1.565, scEta -1.557, isEE; slimmedElectrons index 0, isPF, matched as in
  ParticleNetFeatureEvaluator (same p4): detaIn -0.00044 dphiIn 0.00232 full5x5 sigIetaIeta 0.01933
  sigIphiIphi 0.03552 r9 0.8574 convVtxFitProb -1
slimmedPhotons: 0 (the photon features are 0 in 2025 already)
PUPPI bbar jet (raw 124.47, eta -3.753): 5 daughters, all pdgId 1 (HF hadrons), none charged, weights 1;
  UParT -1 (all four), PNet Central 0, PNet Forward ptcorr 1.1351 ptnu 1.0016 ptreslow 1.0156 ptreshigh 1.2546
```

The claims of section 26.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`, `D` as above):
- The Phase-2 version, era and global tag: as in chapter 24 (`doc/chapter/chapter_24_JEC.md`, section 4.5). The data
  package and its version: `cmsswdata.xml` of the toolbox, lines 69 and 173.
- The same modules, files and outputs: the comparison and the closure above;
  `R/RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py` lines 43-48 (CHS Central), 91-95 (PUPPI Central),
  115-119 (PUPPI Forward); `R/PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py` lines 49-61 (the
  PUPPI discriminators: DeepFlavour, ParticleNet Central and Forward, UParT, UParT V1), 63-75 (`updateJetCollection`),
  77 (`slimmedJetsPuppi`); the UParT file paths: the dumps (`model_path`). "No python file names Phase-2":
  `grep -rlni "phase2\|phaseII\|phase-2\|run4"` over `R/RecoBTag/ONNXRuntime/python`, `R/RecoBTag/FeatureTools/python`,
  `R/RecoBTag/Combined/python`, `R/PhysicsTools/NanoAOD/python`, `applyDeepBtagging_cff.py` and
  `R/PhysicsTools/PatAlgos/python/tools/jetTools.py`: only `R/RecoBTag/Combined/python/pfDeepCSVJetTags_cfi.py`
  (lines 21-23, `phase2_common.toModify(... NNConfig = 'RecoBTag/Combined/data/DeepCSV_PhaseII.json'`). "The only
  b-tagging file named for Phase-2 that the Phase-2 job reads": `grep -l PhaseII` of `p2mods/` (among the b/c-tag
  modules only the four DeepCSV ones) and the DIFF list above. DeepJet model and the unused Phase-2 DeepJet files:
  the dumps and the listing of `D`.
- ParticleNet training: `D/ParticleNetFromMiniAODAK4/README.md` lines 5-6 (quoted). UParT: no README in `D/UParTAK4`,
  empty ONNX description (onnxruntime metadata above).
- NanoAOD: no Phase-2 modifier (the grep above; `R/PhysicsTools/NanoAOD/python/nano_eras_cff.py` lists only Run-2 and
  Run-3 modifiers); `jetPuppiTable` SAME; `R/PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` lines 12-19
  (`jetPuppiCorrFactorsNano`: L1FastJet L2Relative L3Absolute L2L3Residual, AK4PFPuppi), 55 (doc "slimmedJetsPuppi,
  i.e. ak4 PFJets Puppi with JECs applied, after basic selection"), 78-80 (PNet, switch at `abs(eta())<2.5`), 94-96
  (UParT, `>0 ? value : -1`). Winter22Run3 payloads in Phase-2: chapter 24, section 24.5.
- "Relative to raw jet pT", "To apply full regression...": `jetsAK4_Puppi_cff.py` lines 78-79 and 94-95 (doc strings).
- The inputs: ParticleNet: the `var_names` of `D/ParticleNetFromMiniAODAK4/PUPPI/{Central,Forward}/preprocess.json`
  (41/40 PF, 10 SV, 19 lost-track features; no event-level input); UParT:
  `R/RecoBTag/ONNXRuntime/plugins/UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` lines 57-67 (25, 18, 8, 14
  features, 4-vectors), 205-368 (`make_inputs`), 229 (`vtx_ass`), 230, 264, 286 (`puppiw` of charged, lost-track,
  neutral), 236-237 (`HadFrac`, `CaloFrac`), 284 (`hadFrac`); `R/DataFormats/BTauReco/interface/
  UnifiedParticleTransformerAK4Features.h` lines 15-20 (only sv, n_pf, c_pf, lt features); `vtx_ass` =
  `pvAssociationQuality()`, `R/RecoBTag/FeatureTools/src/ChargedCandidateConverter.cc` line 18. `fromPV` levels:
  `R/DataFormats/PatCandidates/interface/PackedCandidate.h` line 718 (`NoPV = 0, PVLoose = 1, PVTight = 2,
  PVUsedInFit = 3`).
- `jet_pfcand_puppiw` computed but not read: `R/RecoBTag/FeatureTools/plugins/ParticleNetFeatureEvaluator.cc` line 519;
  `grep -c puppiw` of the two PUPPI preprocess files = 0.
- Phase-2 PUPPI: `R/CommonTools/PileupAlgos/python/Puppi_cff.py` lines 74-100; `puppi`, `packedpuppi` DIFF; chapter 22,
  section 22.5. `packedpuppi` reads the stored weights: `R/PhysicsTools/PatAlgos/python/tools/jetTools.py` lines 241
  (`useExistingWeights=True`), 257, 410-412 (`puppi_value_map = setupPuppiForPackedPF(process)[0]` for
  `packedPFCandidates`); `R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc` lines 352-366 ("Use the existing
  weights", `lPack->puppiWeight()`); effective: `useExistingWeights = True` in both dumps of `packedpuppi`.
- Time: `R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py` lines 47-48 (`phase2_timing.toModify(
  packedPFCandidates, storeTiming = cms.bool(True))`); effective: `storeTiming` True/False in the dumps; no "time" in
  the preprocess files nor in the feature code (`grep -i time` of `ParticleNetFeatureEvaluator.cc`,
  `UnifiedParticleTransformerAK4TagInfoProducer.cc`, `ChargedCandidateConverter.cc/.h`,
  `NeutralCandidateConverter.cc/.h`, `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc`: only "ONNXRuntime").
- The CHS/PUPPI numbers of the event: `bjetcands.txt`; the factors: section 26.3 and `jetcands.txt`.
- HGCAL: 12 of 14 at |eta| > 1.48 (`bjetcands.txt`); pfTICL and the reach of TICL: chapter 21, section 21.5. The
  fractions: `ParticleNetFeatureEvaluator.cc` lines 542-543; `R/PhysicsTools/PatAlgos/plugins/
  PATPackedCandidateProducer.cc` lines 353-361 (`setHcalFraction(cand.hcalEnergy() / (cand.ecalEnergy() +
  cand.hcalEnergy()))`, `setCaloFraction(...)`); `R/RecoBTag/FeatureTools/src/NeutralCandidateConverter.cc` line 14,
  `ChargedCandidateConverter.cc` lines 23-24; `R/RecoHGCal/TICL/plugins/PFTICLProducer.cc` lines 102-114
  (`ecal_energy_fraction = total_em_raw_energy / total_raw_energy`), 140-141 (`setEcalEnergy`, `setHcalEnergy`);
  `R/RecoHGCal/TICL/plugins/TrackstersPCA.cc` lines 59-60 (`addToRawEmEnergy` if `|z| <= z_limit_em`);
  `R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` line 364 (`z_limit_em` =
  `rhtools_.getPositionLayer(rhtools_.lastLayerEE()).z()`); `pfTICL` in the Phase-2 dump: `ticlCandidateSrc
  ticlTrackstersMerge`, `isTICLv5 False`, `energyFromRegression True`.
- The electron: `electron.txt`; matching `ParticleNetFeatureEvaluator.cc` lines 634-645, zeros 661-668;
  `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` lines 489-493 (quoted comment, `phase2_hgcal`);
  `R/RecoEgamma/EgammaTools/python/slimmedEgammaHGC_cff.py` lines 12-29 (`patElectronsHGC` from
  `cleanedEcalDrivenGsfElectronsHGC`, `embedPFCandidate = False`); `patElectrons` from
  `reducedEgamma:reducedGedGsfElectrons` in the Phase-2 dump; the tau merger:
  `R/RecoTauTag/RecoTau/python/mergedPhase2SlimmedElectronsForTauId_cff.py`,
  `R/RecoTauTag/RecoTau/python/PATTauDiscriminationAgainstElectronMVA6Phase2_cff.py` line 13; in the dump read only
  by `deepTau2026v2p5ForMini` (line 38). UParT reads no electron collection (its tag-info parameters in the dumps);
  the candidate type: `ChargedCandidateConverter.cc` lines 47-66.
- The 2.5 limits: `R/RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc` lines 175
  (default `max_jet_eta` 2.5), 231-232 (`is_filled = false` above it); `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc`
  line 137 (outputs initialised to -1); `pfParticleNetFromMiniAODAK4_cff.py` lines 30-31, 38-39;
  `ParticleNetFeatureEvaluator.cc` lines 390-392 (`>= max_jet_eta`, `< min_jet_eta`); `jetsAK4_Puppi_cff.py` lines
  78-80. Forward outputs: `pfParticleNetFromMiniAODAK4_cff.py` line 119 (`probq probg ptcorr ptreshigh ptreslow ptnu`),
  README lines 8-9. Same features but `tau_signal`: the preprocess files. The bbar jet: `jetcands.txt`.
- Phase-2 tracks at eta -3.75: vertices `R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py`
  lines 137-140 (maxEta 4.0), effective in `unsortedOfflinePrimaryVertices`; PF block links and the PUPPI weights of
  fitted tracks: chapter 24, section 24.5, and chapter 22, section 22.5.

Not verified, and not claimed: on which samples, with which pileup and with which detector UParT (V00, V01) was
trained (the release holds no description); the pileup of the Run2UL2018 samples of ParticleNet (only the README is
read; the text says "a name that says Run 2 and 2018"); how the networks would respond to Phase-2 inputs (PUPPI
weights, HGCAL fractions, an electron without features, tracks beyond 2.5): no Phase-2 job was run, the text says
"would"/"could"; whether our electron would be reconstructed by TICL as a PF electron and found in
`slimmedElectronsHGC` (only the collections and the matching code are read); that the 5.0 GeV of CHS against PUPPI is
the pileup scaled up (one jet, two different trainings: the text says "on this one jet"); the limits on the number of
inputs (UParT at most 29 charged, 25 neutral, 5 lost tracks, 5 secondary vertices,
`UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` lines 173-176; ParticleNet the 50, forward 35, candidates of
highest unweighted pT, `ParticleNetFeatureEvaluator.cc` lines 463-464, `R/RecoBTag/FeatureTools/src/deep_helpers.cc`
line 227): our jets have 14, 5 and 22 constituents, far below, and what 200 collisions would put into them is not
known without a job, so the text leaves them out; the photon features of ParticleNet (`slimmedPhotons` is empty in our
event, so they are 0 in 2025 already); the HGCAL photons (`slimmedPhotonsHGC`); the Phase-2 DeepJet and DeepCSV
trainings themselves, left to chapter 25.

The per-module dumps (`p2mods/`, `r3mods/`, `compare.txt`) and the helper scripts named above (`dumpmods.py`,
`compare.py`, `closure.py`, `jetcands.py`, `bjetcands.py`, `electron.py`, `photons.py`) were made in a scratch directory and are not kept: `python3 test/common/recoParams.py <cfg> <module>...` on the two configurations of the cmsDriver.py commands gives the same dumps.
