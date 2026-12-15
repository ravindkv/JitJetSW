# [E+] Chapter 26, BReg: technical companion

The technical companion of `doc/chapter/chapter_26_BReg.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the products the chapter reads, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (written `R/` below; CMSSW_15_0_5, never the development branch, Rule D6);
the data package of the networks is
`D=/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00/RecoBTag/Combined/data`.

What is new here and explained here: the outputs of the regression stored in the PAT jets (`<module>:ptcorr`, `:ptnu`,
`:ptreslow`, `:ptreshigh`), the scripts `26_BReg/breg_26_BReg.py` and `26_BReg/bregPages_26_BReg.py`, the files of the
networks in the data package, and a comparison of the effective 2025 and Phase-2 configurations written by
`cmsDriver.py --no_exec` (no job runs). Explained elsewhere and only pointed to: the PAT job (step8) that ran the
networks, in `chapter_24_JEC.md`; the $b$-tagging outputs of the same networks, in `chapter_25_BTag.md`; the generator
jets with and without neutrinos, in `chapter_07_GenJet.md`; the FWLite helpers `common/recoCommon.py`,
`common/recoParams.py`, `common/recoDisplay.py`, in `chapter_15_CaloHit.md`; `--era`, `--conditions`, `--geometry`,
`--no_exec`, `--python_filename` in `chapter_08_PU.md` and `chapter_24_JEC.md`; the NanoAOD tables, in
`chapter_29_NanoAOD.md`.

One sample, the mixed event (event 1:1:1). The chapter runs no job: its input is the MiniAOD file of chapter 24
(`24_JEC/out/step8_MINIAOD_24_JEC.root`), the truth comes from the RECO file of chapter 15
(`15_CaloHit/out/step7_RECO_15_CaloHit.root`).

## Overview

```mermaid
flowchart LR
  mini["24_JEC/out/step8_MINIAOD_24_JEC.root<br/>slimmedJetsPuppi (9): 125 discriminators,<br/>16 of them the regression; slimmedJets (9)"] --> ana
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>genParticles, ak4GenJets, ak4GenJetsNoNu, genMetTrue"] --> ana
  ana["26_BReg/breg_26_BReg.py (FWLite)"] --> txt["breg_26_BReg.txt, ledger_26_BReg.txt,<br/>jets_26_BReg.txt"]
  cfg["24_JEC/step8_MINIAOD_24_JEC_cfg.py"] --> par["common/recoParams.py<br/>(5 JetTags modules)"] --> part["params_26_BReg.txt"]
  txt --> pages["26_BReg/bregPages_26_BReg.py"] --> pdf["breg_26_BReg.pdf (4 pages)<br/>+ 4 PNG pages"]
  pkg["data package RecoBTag-Combined V01-29-00<br/>(the ONNX files, README, labels)"] -.-> boxes["the yellow and red boxes:<br/>blocks of Steps 2 and 3"]
  drv["cmsDriver.py --no_exec: 2025 and Phase-2<br/>RAW2DIGI,RECO,RECOSIM,PAT,NANO"] -.-> boxes
```

`recoParams.py` prints the effective parameters of the five networks as the PAT job of chapter 24 ran them, and
`breg_26_BReg.py` reads the factors stored in the jets and the truth, and writes the numbers, the ledger and the table
of the pages, which `bregPages_26_BReg.py` draws. The boxes are checked with blocks run on the files of the data package
and on two configurations written, not run, by `cmsDriver.py`.

### How to run

    ./26_BReg/run_26_BReg.sh          # the chapter: the parameters, the numbers, the pages (seconds)

`run_26_BReg.sh` takes `EVENT`, `PU=60`, `BUNCHES=-12,3` and `PTHATMIN` (the last three only in the label of the
pages) from `common/jitjet_common.sh`, and the common `ANALYZE=0` (stop after checking the inputs); it has no variable of
its own. It needs the outputs of chapters 15 and 24 (`jitjet_prev`). It runs no `cmsDriver.py` and no `cmsRun`.

### The commands

```bash
cd $CMSSW_BASE/src/JitJetSW/Journey/test/26_BReg/out
python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py \
  pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags \
  pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour > params_26_BReg.txt
python3 ../breg_26_BReg.py ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  ledger_26_BReg.txt jets_26_BReg.txt > breg_26_BReg.txt
python3 ../bregPages_26_BReg.py jets_26_BReg.txt $PWD/breg_26_BReg.pdf \
  "chapter 26: b-jet regression|bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3" > bregpages_26_BReg.log
```

`bregpages_26_BReg.log`:

```
num page: bbar raw 124.47; bbar JEC 126.74; bbar PNet visible 141.29; bbar PNet with #nu 141.51; b raw 69.65; b JEC 78.79; b UParT visible 80.30; b UParT with #nu 97.06; b PNet visible 78.44; b PNet with #nu 80.09
  page breg_26_BReg_miss_run1_event1.png
  page breg_26_BReg_reg_run1_event1.png
  page breg_26_BReg_num_run1_event1.png
  page breg_26_BReg_event_run1_event1.png
```

### The analysis of the chapter: the numbers, the display and the ledger (B4)

- `breg_26_BReg.py` (FWLite) writes `breg_26_BReg.txt`:
  - section 0, the truth: the $b$ quarks (status 23), the generator jets with (`ak4GenJets`) and without
    (`ak4GenJetsNoNu`) neutrinos, the stable neutrinos of `genParticles` and their mother, `genMetTrue`, the stable
    products of the $B^-$ with their distance to the $b$ generator jet, the difference of the two generator jets;
  - section 1, what the jet is missing: raw, JEC and the two generator jets for our two PUPPI jets; the CHS jets with
    the CHS ParticleNet;
  - section 2, the four outputs of every network for every jet, with $(q_{84}-q_{16})/2$ and its ratio to `ptcorr`;
  - section 3, our two jets after each correction and their response; the 16-84 % band; the energy, with the
    four-vector of the JEC jet scaled by the ratio of pT;
  - section 4, all jets: the response after JEC and after the visible regression to the matched `ak4GenJetsNoNu`
    ($\Delta R<0.2$); "PNet" is the central model below $|\eta|=2.5$ and the forward one above, as NanoAOD takes it.
  It also writes `ledger_26_BReg.txt` (B4) and `jets_26_BReg.txt` (J: every jet with raw and JEC pT, eta, phi, hadron
  flavour, UParT BvsAll, the generator jets without and with neutrinos, the four outputs of UParT, UParT V1 and
  ParticleNet; G: the generator jets of the $b$ and the $\bar b$; N: the neutrino; P: the particles of the $b$
  generator jet).
- `bregPages_26_BReg.py` (`common/recoDisplay.py`) draws `breg_26_BReg.pdf`, pages 1 `miss`, 2 `reg`, 3 `num`, 4
  `event`, and the same pages as `breg_26_BReg_<page>_run1_event1.png`. The chapter includes PDF pages 2 and 3 and the
  PNGs of `miss` and `event` (dense $\eta$-$\phi$ displays, Rule E2).
- The ledger (B4): the energy of a regressed jet is that of the JEC jet scaled by the ratio of the regressed to the JEC
  pT ($\eta$, $\phi$ and mass/pT kept): the regression is a factor on pT; NanoAOD stores the factors only.

What the MiniAOD jets carry (B2: 125 discriminators, 16 of them the regression):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys
sys.path.insert(0, 'common')
from recoCommon import Event
# the discriminators stored in the jets of the MiniAOD of chapter 24, and those of the regression
ev = Event(sys.argv[1])
for lab in ('slimmedJetsPuppi', 'slimmedJets'):
    jets = ev.get('vector<pat::Jet>', lab)
    names = [str(p.first) for p in jets[0].getPairDiscri()]
    reg = [n for n in names if n.split(':')[-1] in ('ptcorr', 'ptnu', 'ptreslow', 'ptreshigh')]
    mods = sorted(set(n.split(':')[0] for n in reg))
    print('%s: %d jets, %d discriminators each, %d of them regression outputs, from:' % (lab, jets.size(), len(names), len(reg)))
    for m in mods: print('   %s: %s' % (m, ' '.join(n.split(':')[1] for n in reg if n.split(':')[0] == m)))
EOF
```

prints

```
slimmedJetsPuppi: 9 jets, 125 discriminators each, 16 of them regression outputs, from:
   pfParticleNetFromMiniAODAK4PuppiCentralJetTags: ptcorr ptnu ptreshigh ptreslow
   pfParticleNetFromMiniAODAK4PuppiForwardJetTags: ptcorr ptnu ptreshigh ptreslow
   pfUnifiedParticleTransformerAK4JetTags: ptcorr ptnu ptreshigh ptreslow
   pfUnifiedParticleTransformerAK4V1JetTags: ptcorr ptnu ptreshigh ptreslow
slimmedJets: 9 jets, 34 discriminators each, 4 of them regression outputs, from:
   pfParticleNetFromMiniAODAK4CHSCentralJetTags: ptcorr ptnu ptreshigh ptreslow
```

## Step 1: what the jet is missing

```mermaid
flowchart LR
  gp["genParticles (DIGI)<br/>GenParticleProducer<br/>PhysicsTools/HepMCCandAlgos"] --> gpj["genParticlesForJets<br/>InputGenJetsParticleSelector<br/>RecoJets/JetProducers"]
  gp --> gpn["genParticlesForJetsNoNu<br/>the same, ignoreParticleIDs += 12, 14, 16"]
  gpj --> gj["ak4GenJets<br/>FastjetJetProducer<br/>RecoJets/JetProducers"]
  gpn --> gjn["ak4GenJetsNoNu<br/>FastjetJetProducer"]
  gp --> met["genMetTrue<br/>GenMETProducer<br/>RecoMET/METProducers"]
  pup["slimmedJetsPuppi (24_JEC)<br/>PATJetSelector: pt(), correctedJet('Uncorrected')"] --> ana["breg_26_BReg.py<br/>sections 0, 1"]
  gj --> ana
  gjn --> ana
  met --> ana
  ana --> fig["breg_26_BReg.pdf page 1 (miss):<br/>the PNG in the chapter"]
```

### The commands

`breg_26_BReg.py <MiniAOD> <RECO> <ledger> <jet table>` (the Overview); its sections 0 and 1 are this step. The
generator jets were made in the DIGI job of chapter 10 and copied through the RECO file (`chapter_07_GenJet.md`);
`ak4GenJetsNoNu` = `ak4GenJets` on `genParticlesForJetsNoNu` (`R/RecoJets/Configuration/python/RecoGenJets_cff.py`,
line 9), `genParticlesForJetsNoNu` = `genParticlesForJets` with `ignoreParticleIDs += [12,14,16]`
(`R/RecoJets/Configuration/python/GenJetParticles_cff.py`, lines 24-25); `genMetTrue` is a `GenMETProducer`
(`R/RecoMET/METProducers/python/genMetTrue_cfi.py`, lines 4-6). The JEC target: `chapter_24_JEC.md`, Step 3.

### Our analysis code

`breg_26_BReg.txt`, sections 0 and 1, in full:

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
```

The composition of the $b$ generator jet and the particle that, besides the neutrino, makes the energy difference of
the two generator jets come from the readings block of Step 3 (its last three lines). The B decay
($B^-\to e^-\bar\nu_e D^{*0}_0(2300)$) is that of `chapter_06_Decay.md`; the electron of the $B$ has no track:
`chapter_18_Lepton.md`.

## Step 2: the regression of UParT and ParticleNet

```mermaid
flowchart LR
  pc["packedPFCandidates, lostTracks,<br/>slimmedSecondaryVertices, offlineSlimmedPrimaryVertices,<br/>packedpuppi (PUPPI weights)"] --> uti
  pc --> pti
  ele["slimmedElectrons, slimmedPhotons"] --> pti
  jets["slimmedJetsPuppiNoDeepTags"] --> uti["pfUnifiedParticleTransformerAK4TagInfos...<br/>UnifiedParticleTransformerAK4TagInfoProducer<br/>RecoBTag/FeatureTools (|eta| &lt;= 2.5)"]
  jets --> pti["pfParticleNetFromMiniAODAK4Puppi{Central,Forward}TagInfos...<br/>ParticleNetFeatureEvaluator<br/>RecoBTag/FeatureTools (0-2.5, 2.5-5.0)"]
  uti --> ujt["pfUnifiedParticleTransformerAK4JetTags... (V01)<br/>and ...V1JetTags (V00)<br/>UnifiedParticleTransformerAK4ONNXJetTagsProducer<br/>RecoBTag/ONNXRuntime: 30 outputs"]
  pti --> pjt["pfParticleNetFromMiniAODAK4Puppi{Central,Forward}JetTags...<br/>BoostedJetONNXJetTagsProducer<br/>RecoBTag/ONNXRuntime: 20 and 6 outputs"]
  ujt --> upd["updatedPatJetsTransientCorrectedSlimmedPuppiWithDeepTags<br/>PATJetUpdater (PhysicsTools/PatAlgos)"]
  pjt --> upd
  upd --> slim["slimmedJetsPuppi<br/>PATJetSelector: &lt;module&gt;:ptcorr, :ptnu, :ptreslow, :ptreshigh"]
  slim --> nano["jetPuppiTable (NanoAOD, ch. 29)<br/>SimplePATJetFlatTableProducer:<br/>UParTAK4RegPtRaw*, PNetRegPtRaw*"]
```

### The commands

`recoParams.py <cfg> <module>...` of the Overview, with the five `JetTags` modules (NEW: the module labels; the tool is
explained in `chapter_15_CaloHit.md`). The networks ran in the PAT job of chapter 24 (`chapter_24_JEC.md`, Overview);
`applyDeepBtagging_cff.py` adds them to `slimmedJetsPuppi` (`R/PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py`:
49-61 the discriminators of the PUPPI jets, 63-75 `updateJetCollection` with `AK4PFPuppi` `L2Relative`, `L3Absolute` at
line 71, 77 `slimmedJetsPuppi`).

The release lines of the step (`R/`):
- `RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py`: tag infos CHS Central 10-16 (`min_jet_pt` 15,
  `max_jet_eta` 2.5), CHS Forward 18-24 (2.5-4.7), PUPPI Central 26-32 (0-2.5, `min_jet_pt` 0), PUPPI Forward 34-40
  (2.5-5.0); `JetTags` CHS Central 43-48, CHS Forward 67-72, PUPPI Central 91-96 (`flav_names` line 95), PUPPI Forward
  115-120 (`flav_names` line 119: `probq probg ptcorr ptreshigh ptreslow ptnu`).
- `RecoBTag/ONNXRuntime/python/pfUnifiedParticleTransformerAK4V1_cff.py`, line 12: `model_path` of `V1` =
  `UParTAK4/PUPPI/V00/UParTAK4.onnx`.
- `RecoBTag/ONNXRuntime/plugins/UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc`: 57-67 (25 features per charged,
  18 per lost track, 8 per neutral candidate, 14 per secondary vertex, 4 pairwise each), 80 (dynamic axes if the path
  holds "V01"), 95-96 (default model V01), 137 (outputs initialised to -1), 173-176 (at most 29 charged, 5 lost
  tracks, 25 neutral, 5 vertices).
- `RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc`: 175 (`max_jet_eta` 2.5), 231-232
  (`is_filled = false` above it).
- `RecoBTag/ONNXRuntime/plugins/BoostedJetONNXJetTagsProducer.cc`: 96-97 (the output names are `flav_names`), 177
  (`std::vector<float> outputs(flav_names_.size(), 0);  // init as all zeros`), 189 (output `i` stored under
  `flav_names[i]`).
- `RecoBTag/FeatureTools/plugins/ParticleNetFeatureEvaluator.cc`: 390-392 (jets with `|eta| >= max_jet_eta` or
  `< min_jet_eta` are skipped), 463-464 (candidates sorted by unweighted pT), 519 (`jet_pfcand_puppiw` computed),
  542-543 (`hcalfraction`, `calofraction`), 634-645 (the electron of a candidate: a `slimmedElectrons` entry with the
  same four-momentum), 661-668 (no electron: the six electron features 0).
- `PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py`: 54 (`name = "Jet"`), 78-80 (`PNetRegPtRaw*`, central below
  `abs(eta())<2.5`, forward above), 94-99 (`UParTAK4RegPtRaw*`, `UParTAK4V1RegPtRaw*`: `>0 ? value : -1`; `Res` =
  `0.5*(ptreshigh-ptreslow)`).
- The 2018 training, the labels, the Phase-2 modules, the HGCAL fractions and the electron: the blocks below and the
  subsections of "The numbers".

### Our analysis code

`breg_26_BReg.txt`, sections 2 and 4, in full (the PNet rows of section 2 are the stored discriminators; section 4
takes the central model below $|\eta|=2.5$ and the forward one above):

```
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

The parameters (`params_26_BReg.txt`):

| module | parameter | value |
|---|---|---|
| `pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags` | `model_path`; `flav_names` 21-24 of 30 | `UParTAK4/PUPPI/V01/modelfile/model.onnx`; `ptcorr ptreshigh ptreslow ptnu` |
| `pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags` | `model_path` | `UParTAK4/PUPPI/V00/UParTAK4.onnx` |
| `pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags` | `model_path`, `preprocess_json` | `ParticleNetFromMiniAODAK4/PUPPI/Central/...` |
| `pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags` | `model_path`, `preprocess_json` | `ParticleNetFromMiniAODAK4/PUPPI/Forward/...` |
| `pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour` | `model_path`, `preprocess_json` | `ParticleNetFromMiniAODAK4/CHS/Central/...` (the CHS jets) |

The tag-info parameters (`max_jet_eta`, `min_jet_pt`, `electrons`, `puppi_value_map`) are not in `params_26_BReg.txt`:
they are printed by the comparison block below, for the 2025 configuration and the Phase-2 one.

The data package (the yellow boxes of this step, the red box on Phase-2):

```bash
T=$CMSSW_RELEASE_BASE/config/toolbox/$SCRAM_ARCH/tools/selected/cmsswdata.xml
sed -n '69p;173p' $T
D=/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00/RecoBTag/Combined/data
ls $D/UParTAK4 $D/UParTAK4/PUPPI $D/UParTAK4/PUPPI/V00 $D/UParTAK4/PUPPI/V01/modelfile $D/ParticleNetFromMiniAODAK4
sed -n '5,9p' $D/ParticleNetFromMiniAODAK4/README.md
ls $D | grep -i phase
M=$D/models
sed -n '17,20p' $M/particleNetFromMiniAODAK4PuppiCentral/particlenet_labels.txt | paste -sd' '
sed -n '3,6p' $M/particleNetFromMiniAODAK4PuppiForward/particlenet_labels.txt | paste -sd' '
grep -n -A1 -E 'label_filename|dims' $M/particleNetFromMiniAODAK4PuppiCentral/config.pbtxt | grep -v -- '--' | tail -3
sed -n '21,24p' $M/unifiedparticletransformer_AK4_V01/unifiedparticletransformer_labels.txt | paste -sd' '
for x in PUPPI/Central PUPPI/Forward CHS/Central; do
  python3 -c "
import json, sys; j = json.load(open(sys.argv[1]))
v = {k: len(j[k]['var_names']) for k in j['input_names'] if 'features' in k}
print(sys.argv[2], 'var_names', v, 'output_names ...', ' '.join(j['output_names'][-4:]))" $D/ParticleNetFromMiniAODAK4/$x/preprocess.json $x
  echo "   puppiw: $(grep -c puppiw $D/ParticleNetFromMiniAODAK4/$x/preprocess.json), time: $(grep -ci time $D/ParticleNetFromMiniAODAK4/$x/preprocess.json)"
done
python3 -c "
import json, sys; c, f = [json.load(open(a))['pf_features']['var_names'] for a in sys.argv[1:]]
print('central pf features not in the forward model:', [x for x in c if x not in f], '; forward not in central:', [x for x in f if x not in c])" \
  $D/ParticleNetFromMiniAODAK4/PUPPI/Central/preprocess.json $D/ParticleNetFromMiniAODAK4/PUPPI/Forward/preprocess.json
```

prints (the path of the data package written `$D`)

```
    <flags CMSSW_DATA_PACKAGE="RecoBTag/Combined=V01-29-00"/>
    <runtime name="CMSSW_SEARCH_PATH" default="/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00" type="path"/>
$D/ParticleNetFromMiniAODAK4:
CHS
PUPPI
README.md

$D/UParTAK4:
HIN
PUPPI

$D/UParTAK4/PUPPI:
V00
V01

$D/UParTAK4/PUPPI/V00:
UParTAK4.onnx

$D/UParTAK4/PUPPI/V01/modelfile:
model.onnx
and jet resolution quantile estimation. The training sample consists of about 80M jets sampled uniformly in pT and eta and taken from a large mix of physics processes
including ggH, DY, QCD, and tt from the Run2UL2018 samples.

Four separate trainings are provided, split by jet eta (forward vs. central) and jet source (PUPPI or CHS). The scope of the forward network is reduced
with respect to the central training, performing q vs. g tagging and jet pT regression. The output classes of the DNN can be found in the `preprocess.json` file.
DeepCSV_PhaseI.json
DeepCSV_PhaseII.json
DeepFlavourV01_PhaseII
DeepFlavourV02_PhaseII
pt pt_q16 pt_q84 pt_nu
pt pt_q16 pt_q84 pt_nu
44:  dims: [20]
45:  label_filename: "particlenet_labels.txt"
46-}]
ptcorr ptreshigh ptreslow ptnu
PUPPI/Central var_names {'pf_features': 41, 'sv_features': 10, 'lt_features': 19} output_names ... target_pt target_pt_q16 target_pt_q84 target_pt_nu
   puppiw: 0, time: 0
PUPPI/Forward var_names {'pf_features': 40, 'sv_features': 10, 'lt_features': 19} output_names ... target_pt target_pt_q16 target_pt_q84 target_pt_nu
   puppiw: 0, time: 0
CHS/Central var_names {'pf_features': 41, 'sv_features': 10, 'lt_features': 19} output_names ... target_pt target_pt_q16 target_pt_q84 target_pt_nu
   puppiw: 0, time: 0
central pf features not in the forward model: ['jet_pfcand_tau_signal'] ; forward not in central: []
```

The metadata of the model files (what the files say of their training):

```bash
python3 - /cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00/RecoBTag/Combined/data <<'EOF'
import sys, os, onnxruntime
# the metadata of the four model files of the regression (data package RecoBTag-Combined V01-29-00)
D = sys.argv[1]
for f in ('UParTAK4/PUPPI/V01/modelfile/model.onnx', 'UParTAK4/PUPPI/V00/UParTAK4.onnx',
          'ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx', 'ParticleNetFromMiniAODAK4/PUPPI/Forward/modelfile/model.onnx'):
    s = onnxruntime.InferenceSession(os.path.join(D, f), providers=['CPUExecutionProvider']); m = s.get_modelmeta()
    print('%s: producer %s, graph %s, description %r, custom metadata %s' % (f, m.producer_name, m.graph_name, m.description, m.custom_metadata_map or 'none'))
    print('   inputs:  %s' % ', '.join('%s %s' % (i.name, i.shape) for i in s.get_inputs()))
    print('   outputs: %s' % ', '.join('%s %s' % (o.name, o.shape) for o in s.get_outputs()))
print('onnxruntime %s' % onnxruntime.__version__)
EOF
```

prints

```
UParTAK4/PUPPI/V01/modelfile/model.onnx: producer pytorch, graph torch_jit, description '', custom metadata none
   inputs:  input_1 ['N', 'n_input_1', 25], input_2 ['N', 'n_input_2', 18], input_3 ['N', 'n_input_3', 8], input_4 ['N', 'n_input_4', 14], input_5 ['N', 'n_input_5', 4], input_6 ['N', 'n_input_6', 4], input_7 ['N', 'n_input_7', 4], input_8 ['N', 'n_input_8', 4]
   outputs: softmax ['N', 30]
UParTAK4/PUPPI/V00/UParTAK4.onnx: producer pytorch, graph torch_jit, description '', custom metadata none
   inputs:  input_1 [1, 'n_input_1', 25], input_2 [1, 'n_input_2', 18], input_3 [1, 'n_input_3', 8], input_4 [1, 'n_input_4', 14], input_5 [1, 'n_input_5', 4], input_6 [1, 'n_input_6', 4], input_7 [1, 'n_input_7', 4], input_8 [1, 'n_input_8', 4]
   outputs: softmax ['Concatsoftmax_dim_0', 30]
ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx: producer pytorch, graph torch_jit, description '', custom metadata none
   inputs:  pf_points ['N', 2, 'n_pf'], pf_features ['N', 41, 'n_pf'], pf_mask ['N', 1, 'n_pf'], sv_points ['N', 2, 'n_sv'], sv_features ['N', 10, 'n_sv'], sv_mask ['N', 1, 'n_sv'], lt_points ['N', 2, 'n_lt'], lt_features ['N', 19, 'n_lt'], lt_mask ['N', 1, 'n_lt']
   outputs: output ['N', 20]
ParticleNetFromMiniAODAK4/PUPPI/Forward/modelfile/model.onnx: producer pytorch, graph torch_jit, description '', custom metadata none
   inputs:  pf_points ['N', 2, 'n_pf'], pf_features ['N', 40, 'n_pf'], pf_mask ['N', 1, 'n_pf'], sv_points ['N', 2, 'n_sv'], sv_features ['N', 10, 'n_sv'], sv_mask ['N', 1, 'n_sv'], lt_points ['N', 2, 'n_lt'], lt_features ['N', 19, 'n_lt'], lt_mask ['N', 1, 'n_lt']
   outputs: output ['N', 6]
onnxruntime 1.20.1
```

The candidates the networks were given (the electron and the HGCAL boxes of this step, the pileup box of Step 3):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys
sys.path.insert(0, 'common')
from recoCommon import Event, dr
# the constituents of our two PUPPI jets and of the CHS b jet (MiniAOD of chapter 24): what the networks are given
ev = Event(sys.argv[1])
pv = ev.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices')
rho = ev.get('double', 'fixedGridRhoFastjetAll')[0]
pc = ev.get('vector<pat::PackedCandidate>', 'packedPFCandidates')
lt = ev.get('vector<pat::PackedCandidate>', 'lostTracks')
sv = ev.get('vector<reco::VertexCompositePtrCandidate>', 'slimmedSecondaryVertices')
print('offlineSlimmedPrimaryVertices %d, rho %.3f, packedPFCandidates %d, lostTracks %d, slimmedSecondaryVertices %d' % (pv.size(), rho, pc.size(), lt.size(), sv.size()))
pup = ev.get('vector<pat::Jet>', 'slimmedJetsPuppi'); chs = ev.get('vector<pat::Jet>', 'slimmedJets')
def find(jets, eta): return [j for j in jets if abs(j.eta() - eta) < 0.05][0]
def daus(j): return [j.daughter(i) for i in range(j.numberOfDaughters())]
for name, eta in (('b', -1.575), ('bbar', -3.75)):
    j = find(pup, eta); raw = j.correctedJet('Uncorrected').pt(); d = daus(j)
    w = [x.puppiWeight() for x in d]
    fwd = [x for x in d if abs(x.eta()) > 1.479]
    print('PUPPI %-4s jet raw %.2f eta %.3f: %d daughters (%d charged), puppiWeight %.3f-%.3f, sum pt*w %.2f; |eta|>1.479: %d, pt*w %.2f GeV' % (
        name, raw, j.eta(), len(d), sum(1 for x in d if x.charge()), min(w), max(w), sum(x.pt() * x.puppiWeight() for x in d), len(fwd), sum(x.pt() * x.puppiWeight() for x in fwd)))
    for x in sorted(d, key=lambda x: -x.pt()):
        print('   pdgId %5d pt %6.2f eta %6.3f w %.3f hcalFraction %.2f caloFraction %.2f fromPV %d' % (x.pdgId(), x.pt(), x.eta(), x.puppiWeight(), x.hcalFraction(), x.caloFraction(), x.fromPV()))
j = find(chs, -1.575); d = daus(j); dp = daus(find(pup, -1.575))
key = lambda x: (round(x.pt(), 4), round(x.eta(), 4))
extra = [x for x in d if key(x) not in set(key(y) for y in dp)]
print('CHS b jet raw %.2f: %d daughters (%d charged); not in the PUPPI jet: %d, %.2f GeV:' % (j.correctedJet('Uncorrected').pt(), len(d), sum(1 for x in d if x.charge()), len(extra), sum(x.pt() for x in extra)))
print('   ' + ', '.join('%d %.2f (w %.2f)' % (x.pdgId(), x.pt(), x.puppiWeight()) for x in extra))
for e in ev.get('vector<pat::Electron>', 'slimmedElectrons'):
    if dr(e.eta(), e.phi(), -1.575, -2.083) < 0.4:
        print('slimmedElectrons in the b jet: pt %.2f eta %.3f scEta %.3f isEE %d isPF %d detaIn %.5f dphiIn %.5f full5x5 sigIetaIeta %.5f sigIphiIphi %.5f r9 %.4f convVtxFitProb %.0f' % (
            e.pt(), e.eta(), e.superCluster().eta(), e.isEE(), e.isPF(), e.deltaEtaSuperClusterTrackAtVtx(), e.deltaPhiSuperClusterTrackAtVtx(),
            e.full5x5_sigmaIetaIeta(), e.full5x5_sigmaIphiIphi(), e.full5x5_r9(), e.convVtxFitProb()))
print('slimmedElectrons: %d, slimmedPhotons: %d' % (ev.get('vector<pat::Electron>', 'slimmedElectrons').size(), ev.get('vector<pat::Photon>', 'slimmedPhotons').size()))
EOF
```

prints

```
offlineSlimmedPrimaryVertices 50, rho 39.565, packedPFCandidates 2667, lostTracks 67, slimmedSecondaryVertices 3
PUPPI b    jet raw 69.65 eta -1.575: 14 daughters (7 charged), puppiWeight 0.996-1.000, sum pt*w 69.85; |eta|>1.479: 12, pt*w 67.05 GeV
   pdgId   211 pt  13.21 eta -1.544 w 1.000 hcalFraction 0.86 caloFraction 1.01 fromPV 2
   pdgId    11 pt  12.50 eta -1.565 w 1.000 hcalFraction 0.00 caloFraction 1.21 fromPV 2
   pdgId  -211 pt  11.05 eta -1.532 w 1.000 hcalFraction 1.00 caloFraction 1.19 fromPV 1
   pdgId  -211 pt   6.96 eta -1.603 w 1.000 hcalFraction 0.00 caloFraction 0.00 fromPV 2
   pdgId    22 pt   5.76 eta -1.645 w 0.996 hcalFraction 0.00 caloFraction 1.00 fromPV 3
   pdgId    22 pt   3.86 eta -1.640 w 0.996 hcalFraction 0.00 caloFraction 1.00 fromPV 3
   pdgId   211 pt   3.64 eta -1.565 w 1.000 hcalFraction 0.86 caloFraction 1.01 fromPV 2
   pdgId    22 pt   2.38 eta -1.580 w 0.996 hcalFraction 0.00 caloFraction 0.99 fromPV 3
   pdgId    22 pt   2.34 eta -1.433 w 0.996 hcalFraction 0.00 caloFraction 1.00 fromPV 3
   pdgId    22 pt   2.28 eta -1.569 w 0.996 hcalFraction 0.00 caloFraction 1.00 fromPV 3
   pdgId   211 pt   2.09 eta -1.686 w 1.000 hcalFraction 0.86 caloFraction 1.01 fromPV 3
   pdgId    22 pt   1.95 eta -1.589 w 1.000 hcalFraction 0.00 caloFraction 1.00 fromPV 3
   pdgId    22 pt   1.43 eta -1.600 w 0.996 hcalFraction 0.00 caloFraction 1.00 fromPV 3
   pdgId   211 pt   0.47 eta -1.405 w 1.000 hcalFraction 0.00 caloFraction 0.00 fromPV 3
PUPPI bbar jet raw 124.47 eta -3.753: 5 daughters (0 charged), puppiWeight 1.000-1.000, sum pt*w 125.05; |eta|>1.479: 5, pt*w 125.05 GeV
   pdgId     1 pt  85.69 eta -3.789 w 1.000 hcalFraction 0.66 caloFraction 0.00 fromPV 3
   pdgId     1 pt  12.98 eta -3.614 w 1.000 hcalFraction 0.95 caloFraction 0.00 fromPV 3
   pdgId     1 pt  11.00 eta -3.614 w 1.000 hcalFraction 1.00 caloFraction 0.00 fromPV 3
   pdgId     1 pt   9.02 eta -3.789 w 1.000 hcalFraction 0.69 caloFraction 0.00 fromPV 3
   pdgId     1 pt   6.36 eta -3.613 w 1.000 hcalFraction 0.80 caloFraction 0.00 fromPV 3
CHS b jet raw 73.62: 22 daughters (10 charged); not in the PUPPI jet: 8, 4.01 GeV:
   -211 0.40 (w 0.00), 211 0.13 (w 0.00), -211 0.67 (w 0.00), 22 0.58 (w 0.00), 22 0.47 (w 0.00), 22 0.57 (w 0.00), 22 0.59 (w 0.00), 22 0.60 (w 0.00)
slimmedElectrons in the b jet: pt 12.50 eta -1.565 scEta -1.557 isEE 1 isPF 1 detaIn -0.00044 dphiIn 0.00232 full5x5 sigIetaIeta 0.01933 sigIphiIphi 0.03552 r9 0.8574 convVtxFitProb -1
slimmedElectrons: 3, slimmedPhotons: 0
```

The effective 2025 and Phase-2 configurations of the regression (no job runs; the Phase-2 version, era and global tag
as in `chapter_24_JEC.md`, Step 1 red). NEW arguments: `-s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO` (2025) and
`-s RAW2DIGI,RECO,RECOSIM,PAT,NANO` (Phase-2) write one configuration with the reconstruction, PAT and NanoAOD, as
step 3 of the RelVals; `--datatier`/`--eventcontent` with three tiers declare the three output files; `--filein
file:dummy.root` is never opened (`--no_exec`):

```bash
S=/tmp/$USER/breg26; mkdir -p $S
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename $S/p2_cfg.py --no_exec > $S/p2_driver.log 2>&1                      # 150X_mcRun4_realistic_v1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename $S/r3_cfg.py --no_exec > $S/r3_driver.log 2>&1                      # 150X_mcRun3_2025_realistic_v1
for c in p2 r3; do echo "== $c"; python3 - $S/${c}_cfg.py <<'EOF' | grep -v -- '--- egm'
import sys, hashlib, importlib.util
# the modules of the regression in one effective configuration (cmsDriver --no_exec; nothing runs): md5 of dumpPython()
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
def mod(l):
    x = getattr(p, l, None)
    return getattr(x, 'cpu', x) if x is not None and type(x).__name__.startswith('SwitchProducer') else x
S = 'SlimmedPuppiWithDeepTags'
labs = ['pfUnifiedParticleTransformerAK4TagInfos' + S, 'pfUnifiedParticleTransformerAK4JetTags' + S,
        'pfUnifiedParticleTransformerAK4V1TagInfos' + S, 'pfUnifiedParticleTransformerAK4V1JetTags' + S,
        'pfParticleNetFromMiniAODAK4PuppiCentralTagInfos' + S, 'pfParticleNetFromMiniAODAK4PuppiCentralJetTags' + S,
        'pfParticleNetFromMiniAODAK4PuppiForwardTagInfos' + S, 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags' + S,
        'pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour', 'slimmedJetsPuppi', 'jetPuppiTable',
        'packedpuppi', 'puppi', 'packedPFCandidates', 'patElectrons', 'slimmedElectrons', 'slimmedElectronsHGC',
        'mergedSlimmedElectronsForTauId', 'pfTICL', 'unsortedOfflinePrimaryVertices', 'particleFlowBlock']
for l in labs:
    x = mod(l); print('%-62s %s' % (l, hashlib.md5(x.dumpPython().encode()).hexdigest()[:8] if x is not None else 'absent'))
for l in labs[:8] + labs[8:9]:
    x = mod(l)
    if hasattr(x, 'model_path'): print('  %s model_path %s' % (l, x.model_path.value()))
    for k in ('min_jet_eta', 'max_jet_eta', 'min_jet_pt', 'electrons', 'puppi_value_map'):
        if hasattr(x, k): print('  %s %s %s' % (l, k, getattr(x, k).value() if hasattr(getattr(x, k), 'value') else getattr(x, k)))
pu = mod('puppi'); pp = mod('packedpuppi')
print('puppi DeltaZCut %s EtaMinUseDeltaZ %s; packedpuppi useExistingWeights %s' % (pu.DeltaZCut.value(), pu.EtaMinUseDeltaZ.value(), pp.useExistingWeights.value()))
print('packedPFCandidates storeTiming %s' % mod('packedPFCandidates').storeTiming.value())
print('patElectrons electronSource %s' % mod('patElectrons').electronSource.value())
users = sorted(l for l, x in p.producers_().items() if 'mergedSlimmedElectronsForTauId' in x.dumpPython() and l != 'mergedSlimmedElectronsForTauId')
print('modules that read mergedSlimmedElectronsForTauId: %s' % (' '.join(users) or 'none'))
print('vertices maxEta %s' % mod('unsortedOfflinePrimaryVertices').TkFilterParameters.maxEta.value())
EOF
done
```

prints (the 34 lines `--- egm...IDs:... added to pat...` that loading each configuration prints are filtered out;
the parameter lines are identical in both and shown once)

```
== p2
pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags a12a3d62
pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags 2197b3ae
pfUnifiedParticleTransformerAK4V1TagInfosSlimmedPuppiWithDeepTags a12a3d62
pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags d0557a16
pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags 48416c97
pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags 6a4c4cdd
pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags fadc6c66
pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags ea9f8857
pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour 56fa6bee
slimmedJetsPuppi                                               d1a127a4
jetPuppiTable                                                  5c48a7ab
packedpuppi                                                    d0c4c49d
puppi                                                          66a7736c
packedPFCandidates                                             feab14be
patElectrons                                                   ec98f963
slimmedElectrons                                               6b7a11f0
slimmedElectronsHGC                                            719555a7
mergedSlimmedElectronsForTauId                                 b1ba0774
pfTICL                                                         54d2640c
unsortedOfflinePrimaryVertices                                 99a9fd8f
particleFlowBlock                                              047e5aca
  pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags max_jet_eta 2.5
  pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags min_jet_pt 0
  pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags puppi_value_map packedpuppi
  pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags model_path RecoBTag/Combined/data/UParTAK4/PUPPI/V01/modelfile/model.onnx
  pfUnifiedParticleTransformerAK4V1TagInfosSlimmedPuppiWithDeepTags max_jet_eta 2.5
  pfUnifiedParticleTransformerAK4V1TagInfosSlimmedPuppiWithDeepTags min_jet_pt 0
  pfUnifiedParticleTransformerAK4V1TagInfosSlimmedPuppiWithDeepTags puppi_value_map packedpuppi
  pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags model_path RecoBTag/Combined/data/UParTAK4/PUPPI/V00/UParTAK4.onnx
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags min_jet_eta 0
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags max_jet_eta 2.5
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags min_jet_pt 0.0
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags electrons slimmedElectrons
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags puppi_value_map packedpuppi
  pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags model_path RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags min_jet_eta 2.5
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags max_jet_eta 5.0
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags min_jet_pt 0.0
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags electrons slimmedElectrons
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags puppi_value_map packedpuppi
  pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags model_path RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/Forward/modelfile/model.onnx
  pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour model_path RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/CHS/Central/modelfile/model.onnx
puppi DeltaZCut 0.1 EtaMinUseDeltaZ 4.0; packedpuppi useExistingWeights True
packedPFCandidates storeTiming True
patElectrons electronSource reducedEgamma:reducedGedGsfElectrons
modules that read mergedSlimmedElectronsForTauId: deepTau2026v2p5ForMini
vertices maxEta 4.0
== r3
pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags a12a3d62
pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags 2197b3ae
pfUnifiedParticleTransformerAK4V1TagInfosSlimmedPuppiWithDeepTags a12a3d62
pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags d0557a16
pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags 48416c97
pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags 6a4c4cdd
pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags fadc6c66
pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags ea9f8857
pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour 56fa6bee
slimmedJetsPuppi                                               d1a127a4
jetPuppiTable                                                  5c48a7ab
packedpuppi                                                    838e6277
puppi                                                          0ba0f619
packedPFCandidates                                             23d2f8a7
patElectrons                                                   ec98f963
slimmedElectrons                                               6b7a11f0
slimmedElectronsHGC                                            719555a7
mergedSlimmedElectronsForTauId                                 absent
pfTICL                                                         54d2640c
unsortedOfflinePrimaryVertices                                 188a2ea0
particleFlowBlock                                              f362e7ea
  (the 22 parameter lines: identical to p2)
puppi DeltaZCut 0.3 EtaMinUseDeltaZ 2.4; packedpuppi useExistingWeights True
packedPFCandidates storeTiming False
patElectrons electronSource reducedEgamma:reducedGedGsfElectrons
modules that read mergedSlimmedElectronsForTauId: none
vertices maxEta 2.4
```

## Step 3: the numbers of our two jets

```mermaid
flowchart LR
  slim["slimmedJetsPuppi (24_JEC)<br/>PATJetSelector"] --> raw["correctedJet('Uncorrected').pt()<br/>the raw pT"]
  slim --> d["bDiscriminator('&lt;module&gt;:ptcorr'), (':ptnu'),<br/>(':ptreslow'), (':ptreshigh')"]
  raw --> prod["breg_26_BReg.py section 3:<br/>raw x ptcorr (x ptnu), band raw x ptreslow..ptreshigh"]
  d --> prod
  gen["ak4GenJets, ak4GenJetsNoNu (15_CaloHit)"] --> prod
  prod --> led["ledger_26_BReg.txt (B4)"]
  prod --> tab["jets_26_BReg.txt"] --> pg["bregPages_26_BReg.py<br/>pages 3 (num) and 4 (event)"]
  slim --> nano["NanoAOD Jet (jetPuppiTable, ch. 29):<br/>Jet_pt (JEC), rawFactor,<br/>UParTAK4RegPtRawCorr(Neutrino), PNetRegPtRawCorr(Neutrino)"]
```

### The commands

`bregPages_26_BReg.py <jet table> <pdf> "<label>"` of the Overview (NEW: the three arguments; the label is split at
`|` into the lines of the corner text). The NanoAOD lines of the step (`R/PhysicsTools/NanoAOD/python/`):
`jetsAK4_Puppi_cff.py` 48 (`finalJetsPuppi` `pt > 15`), 55 (doc "slimmedJetsPuppi, i.e. ak4 PFJets Puppi with JECs
applied, after basic selection"), 78-80, 94-99, 108 (`rawFactor`, "1 - Factor to get back to raw pT"); 12-19
(`jetPuppiCorrFactorsNano`: `L1FastJet L2Relative L3Absolute L2L3Residual`, `AK4PFPuppi`); the doc strings of the
neutrino factor: the yellow subsection below.

### Our analysis code

`breg_26_BReg.txt`, section 3, in full:

```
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
```

The readings of the factors (the yellow boxes of Steps 2 and 3, and the neutrino of Step 1), on the jet table of the
pages:

```bash
python3 - 26_BReg/out/jets_26_BReg.txt 26_BReg/out/breg_26_BReg.txt <<'EOF'
import sys, math
# the readings of the regression factors, from the jet table of the pages (26_BReg/out/jets_26_BReg.txt) and breg_26_BReg.txt:
# J i raw pt eta phi hadronFlavour bvsall genNoNu genWith tag | ptcorr ptnu reslow reshigh of UParT, UParT V1, PNet (as NanoAOD)
# G: the generator jets with and without neutrinos (pt eta phi each); N: the neutrino (pt eta phi E); P: the particles of the b generator jet
J, G, P = {}, {}, []
for l in open(sys.argv[1]):
    w = l.split()
    if not w or w[0] == '#': continue
    if w[0] == 'J': J[int(w[1])] = [w[10]] + [float(x) for x in w[2:10] + w[11:]]
    if w[0] == 'G': G[w[1]] = [float(x) for x in w[2:]]
    if w[0] == 'N': N = [float(x) for x in w[1:]]
    if w[0] == 'P': P.append([float(x) for x in w[1:]])
# per jet: tag, raw, pt, eta, phi, hf, bvsall, gnonu, gwith, then 4 x (UParT, V1, PNet) from index 9
U, V, Q = 9, 13, 17
b = [j for j in J.values() if j[0] == 'b'][0]; bb = [j for j in J.values() if j[0] == 'bbar'][0]
raw, jec, gn, gw = b[1], b[2], b[7], b[8]
print('b jet raw %.2f, JEC %.2f, generator without nu %.2f, with nu %.2f' % (raw, jec, gn, gw))
print('   UParT ptcorr %.4f ptnu %.4f: raw*ptcorr*ptnu %.2f (%.3f of with nu); raw*ptnu %.2f (%.3f)' % (
    b[U], b[U + 1], raw * b[U] * b[U + 1], raw * b[U] * b[U + 1] / gw, raw * b[U + 1], raw * b[U + 1] / gw))
print('   on the JEC pt: JEC*ptcorr %.2f (%.3f of without nu), JEC*ptcorr*ptnu %.2f (%.3f of with nu)' % (
    jec * b[U], jec * b[U] / gn, jec * b[U] * b[U + 1], jec * b[U] * b[U + 1] / gw))
print('   band: UParT (ptreshigh-ptreslow)/2 %.4f = %.1f %% of ptcorr; PNet ptreslow %.4f < ptcorr %.4f < ptreshigh %.4f; read reversed (q84-q16)/2 = %.4f' % (
    (b[U + 3] - b[U + 2]) / 2, 100 * (b[U + 3] - b[U + 2]) / 2 / b[U], b[Q + 2], b[Q], b[Q + 3], (b[Q + 2] - b[Q + 3]) / 2))
print('   all jets ptreslow < ptcorr < ptreshigh (UParT where run, PNet): %s' % all(
    (j[k + 2] < j[k] < j[k + 3]) for j in J.values() for k in (U, Q) if j[k] > 0))
print('bbar raw %.2f: UParT ptcorr %.0f ptnu %.0f: raw*ptcorr %.2f, raw*ptcorr*ptnu %+.2f' % (
    bb[1], bb[U], bb[U + 1], bb[1] * bb[U], bb[1] * bb[U] * bb[U + 1]))
print('ptnu against the generator jets (jets with a generator jet, UParT where run):')
print('   jet    raw  UParT ptnu  ptnu/ptcorr  gen with/without  gen with/raw  V1 ptnu')
for i, j in sorted(J.items()):
    if j[7] > 0 and j[U] > 0:
        print('   %d  %6.2f   %.4f      %.3f        %.3f            %.3f       %.4f' % (i, j[1], j[U + 1], j[U + 1] / j[U], j[8] / j[7], j[8] / j[1], j[V + 1]))
j6 = J[6]
print('jet 6 (raw %.2f, eta %.3f, no generator jet): PNet ptcorr %.4f ptnu %.4f: %.2f -> %.2f -> %.2f GeV' % (
    j6[1], j6[3], j6[Q], j6[Q + 1], j6[1], j6[1] * j6[Q], j6[1] * j6[Q] * j6[Q + 1]))
dr = lambda e1, p1, e2, p2: math.hypot(e1 - e2, (p1 - p2 + math.pi) % (2 * math.pi) - math.pi)
gwj, gnj = G['b'][:3], G['b'][3:]
print('the neutrino: pt %.2f eta %.3f phi %.3f E %.2f, dR to the b generator jet %.3f' % (N[0], N[1], N[2], N[3], dr(N[1], N[2], gwj[1], gwj[2])))
import collections
print('the b generator jet: %d particles: %s' % (len(P), ', '.join('pdgId %d: %d' % kv for kv in sorted(collections.Counter(int(p[0]) for p in P).items()))))
# the energy difference of the two generator jets (breg_26_BReg.txt, section 0) minus the neutrino: which particle is it?
dE = float([l for l in open(sys.argv[2]) if l.strip().startswith('b: ak4GenJets - ak4GenJetsNoNu')][0].split()[-1])
best = min((p for p in P if abs(p[0]) not in (12, 14, 16)), key=lambda p: abs(p[1] * math.cosh(p[2]) - (dE - N[3])))
print('E(with) - E(without) %.2f = neutrino %.2f + %.2f: pdgId %d pt %.3f eta %.4f phi %.4f, E = pt cosh(eta) %.3f, dR to the axis without the neutrino %.3f' % (
    dE, N[3], dE - N[3], best[0], best[1], best[2], best[3], best[1] * math.cosh(best[2]), dr(best[2], best[3], gnj[1], gnj[2])))
EOF
```

prints

```
b jet raw 69.65, JEC 78.79, generator without nu 79.82, with nu 117.79
   UParT ptcorr 1.1529 ptnu 1.2087: raw*ptcorr*ptnu 97.06 (0.824 of with nu); raw*ptnu 84.19 (0.715)
   on the JEC pt: JEC*ptcorr 90.84 (1.138 of without nu), JEC*ptcorr*ptnu 109.79 (0.932 of with nu)
   band: UParT (ptreshigh-ptreslow)/2 0.1328 = 11.5 % of ptcorr; PNet ptreslow 1.0326 < ptcorr 1.1262 < ptreshigh 1.2161; read reversed (q84-q16)/2 = -0.0917
   all jets ptreslow < ptcorr < ptreshigh (UParT where run, PNet): True
bbar raw 124.47: UParT ptcorr -1 ptnu -1: raw*ptcorr -124.47, raw*ptcorr*ptnu +124.47
ptnu against the generator jets (jets with a generator jet, UParT where run):
   jet    raw  UParT ptnu  ptnu/ptcorr  gen with/without  gen with/raw  V1 ptnu
   1   69.65   1.2087      1.048        1.476            1.691       1.2488
   2   20.88   0.9334      1.300        1.000            0.659       0.9395
   5   11.01   1.0919      1.008        0.959            1.080       1.0593
   7    8.73   1.0100      0.928        1.000            1.527       0.9962
jet 6 (raw 9.50, eta 0.644, no generator jet): PNet ptcorr 1.2254 ptnu 0.1745: 9.50 -> 11.65 -> 2.03 GeV
the neutrino: pt 37.46 eta -1.588 phi -2.098 E 95.51, dR to the b generator jet 0.014
the b generator jet: 24 particles: pdgId -211: 3, pdgId -12: 1, pdgId 11: 1, pdgId 22: 12, pdgId 211: 4, pdgId 310: 3
E(with) - E(without) 97.48 = neutrino 95.51 + 1.97: pdgId -211 pt 0.521 eta -2.0070 phi -2.1284, E = pt cosh(eta) 1.973, dR to the axis without the neutrino 0.424
```

(The UParT half-band is 0.1327 in `breg_26_BReg.txt`, from the unrounded outputs, 0.1328 here from the four decimals of
the jet table; the chapter writes 0.133.)

## The output file

The chapter writes no ROOT file. The products it reads, with their compressed size per event:

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, subprocess
# the products this chapter reads, and their compressed size per event (edmEventSize -v: <type_label_instance_process.>
# <uncompressed> <compressed>, bytes); with one event the sizes include the fixed overhead of each branch
want = {'slimmedJetsPuppi', 'slimmedJets', 'packedPFCandidates', 'lostTracks', 'slimmedSecondaryVertices', 'offlineSlimmedPrimaryVertices',
        'slimmedElectrons', 'slimmedPhotons', 'fixedGridRhoFastjetAll', 'genParticles', 'ak4GenJets', 'ak4GenJetsNoNu', 'genMetTrue'}
for f in sys.argv[1:]:
    out = subprocess.run(['edmEventSize', '-v', f], capture_output=True, text=True)
    rows = [l.split() for l in (out.stdout + out.stderr).splitlines() if len(l.split()) == 3 and l.split()[0].endswith('.')]
    print(f)
    for r in rows:
        t, lab, inst, proc = r[0].rstrip('.').split('_')
        if lab in want and not inst: print('   %-30s %-34s %-5s %6.1f kB' % (lab, t, proc, float(r[2]) / 1024))
EOF
```

prints

```
24_JEC/out/step8_MINIAOD_24_JEC.root
   slimmedJetsPuppi               patJets                            PAT     91.7 kB
   slimmedJets                    patJets                            PAT     87.3 kB
   packedPFCandidates             patPackedCandidates                PAT     76.2 kB
   offlineSlimmedPrimaryVertices  recoVertexs                        PAT     14.9 kB
   slimmedElectrons               patElectrons                       PAT      5.7 kB
   lostTracks                     patPackedCandidates                PAT      4.1 kB
   slimmedSecondaryVertices       recoVertexCompositePtrCandidates   PAT      3.1 kB
   offlineSlimmedPrimaryVertices  floatedmValueMap                   PAT      2.7 kB
   genMetTrue                     recoGenMETs                        DIGI     2.4 kB
   slimmedPhotons                 patPhotons                         PAT      2.2 kB
   fixedGridRhoFastjetAll         double                             RECO     2.2 kB
15_CaloHit/out/step7_RECO_15_CaloHit.root
   genParticles                   recoGenParticles                   DIGI    40.9 kB
   genParticles                   ints                               DIGI     5.8 kB
   ak4GenJetsNoNu                 recoGenJets                        DIGI     4.0 kB
   ak4GenJets                     recoGenJets                        DIGI     4.0 kB
   genMetTrue                     recoGenMETs                        DIGI     2.3 kB
   fixedGridRhoFastjetAll         double                             RECO     2.2 kB
```

| product (type, label) | what this chapter reads in it |
|---|---|
| `patJets slimmedJetsPuppi` | the 9 PUPPI jets: corrected and raw pT, the 16 regression discriminators, the daughters (the candidates block) |
| `patJets slimmedJets` | the 9 CHS jets: the 4 outputs of the CHS ParticleNet (section 1), the daughters of the CHS $b$ jet |
| `patPackedCandidates packedPFCandidates`, `lostTracks`; `recoVertexCompositePtrCandidates slimmedSecondaryVertices`; `recoVertexs offlineSlimmedPrimaryVertices` | the inputs of the networks (counted in the candidates block) |
| `patElectrons slimmedElectrons`, `patPhotons slimmedPhotons` | the electron features of ParticleNet (Step 2, red 3); no photon |
| `double fixedGridRhoFastjetAll` | $\rho$, which no network reads (Step 3, red 1) |
| `recoGenParticles genParticles` (RECO file) | the neutrino, its mother, the products of the $B^-$ |
| `recoGenJets ak4GenJets`, `ak4GenJetsNoNu` (RECO file) | the truth with and without neutrinos |
| `recoGenMETs genMetTrue` (RECO file) | the missing transverse momentum of the generator |

The full lists: `edmDumpEventContent 24_JEC/out/step8_MINIAOD_24_JEC.root` (chapter 28 describes MiniAOD).

## The numbers

The files: `26_BReg/out/breg_26_BReg.txt` (N, with its section number), `26_BReg/out/ledger_26_BReg.txt` (L),
`26_BReg/out/jets_26_BReg.txt` (the jet table), `26_BReg/out/params_26_BReg.txt` (P); the blocks above (the
discriminator block of the Overview; the data-package, ONNX, candidates and comparison blocks of Step 2; the readings
block of Step 3; the size block of the output file); the earlier chapters where named.

### What this chapter is about, From the previous chapter

- 78.79, 0.987, 117.79, 0.669; 37.46 and 95.51: N sections 0 and 1.
- Table 26.1 (`tab:26_glance`): N sections 0-3 and L (79.82, 117.79, 78.79, 0.987, 0.669; 115.94, 126.74, 1.093;
  1.1529, 1.2087, 1.1262, 1.0210; 1.1351, 1.0016; 80.30, 1.006, 97.06, 0.824; 141.29, 1.219).
- 995 pileup collisions in the bunch crossings -12 to +3, 64 in our own: chapters 10 and 11 (`chapter_24_JEC.md`
  lists them the same way). 9 jets, 125 discriminators, 16 regression numbers; 9 CHS jets with 4 more: the discriminator
  block. The scores of chapter 25 (UParT $b$ against all 0.495, $c$ against $b$ 0.504, ParticleNet $c$ against $b$
  0.741): `25_BTag/out/btag_25_BTag.txt`, section 4, the row of jet 1 (`0.4951 0.5043`, `0.7410`).

### Step 1: what the jet is missing

- Neutrino $pT=37.46$, $\eta=-1.588$, $\phi=-2.098$, $E=95.51$, from the $B^-$ (-521), 0.014 from the axis;
  `genMetTrue` 37.46 at -2.098: N section 0. The only neutrino of the event: "stable neutrinos in genParticles: 1".
  The decay $B^-\to e^-\bar\nu_e D^{*0}_0(2300)$: chapter 6 (`sec:06_b`), chapter 18.
- 24 particles: 12 photons, 7 charged pions (3 + 4), 3 $K^0_S$, the electron and the antineutrino: the readings block
  (`the b generator jet: 24 particles`). All 9 stable products of the $B^-$ inside; the electron 4.95 at 0.202: N
  section 0. The electron has no track: chapter 18.
- 117.79 and 301.02; 79.82 and 203.54: N sections 0 and 3. 37.97, 37.98, 97.48: N section 0. 95.51 + 1.97, the
  $\pi^-$ of 0.52 at $\eta=-2.01$, $0.52\cosh 2.01$: the readings block (pT 0.521, eta -2.0070, E 1.973); that this pion
  joins another jet without the neutrino: chapter 7 (`sec:07_bjets`, the grey box; the jet at $\eta=-2.025$ has
  12.397 without and 11.891 with neutrinos in the jet table).
- 69.65, 0.873, 10.17; 78.79, 0.987; 0.591, 0.669: N section 1. 39.0 = 117.79 - 78.79. $\bar b$: 115.94, 126.74,
  1.093: N section 1; its $B^+$ decayed to hadrons: no neutrino in the event besides ours (N section 0).
- The takeaway: "a third of the energy of the jet" = 95.51 / 301.02 = 0.317.

### Step 2: the regression of UParT and ParticleNet

- The four outputs and the doc strings: `jetsAK4_Puppi_cff.py` 78-79 and 94-95 (the yellow subsection of Step 3
  quotes them). Quantiles 16 and 84 %: the labels `pt_q16`, `pt_q84` of the data package (the data-package block).
- The files and outputs 21 to 24 of 30: P and the ONNX block (`softmax [N, 30]`); the V00 file: P and
  `pfUnifiedParticleTransformerAK4V1_cff.py` line 12; 20 and 6 outputs: the ONNX block; lines 95 and 119; CHS above 15
  GeV: `pfParticleNetFromMiniAODAK4_cff.py` lines 10-16; `V01-29-00`: the data-package block; the release lines: Step
  2, the commands.
- Table 26.2 (`tab:26_reg`): N sections 2 and 4 and the jet table (the JEC column is the JEC pT over the raw pT
  of the jet table: 126.740/124.472 = 1.018, 78.790/69.652 = 1.131, 23.379/20.876 = 1.120, 13.760/11.009 = 1.250,
  10.277/9.504 = 1.081, 10.266/8.729 = 1.176, 17.186/7.447 = 2.308, 16.678/7.227 = 2.308, 10.032/5.953 = 1.685; the
  truth is `genNoNu` over raw: 0.931, 1.146, 0.659, 1.126, 1.527).
- 5 jets within 2.5 and 4 beyond; 5 with a generator jet within 0.2: N section 4. 1.146, 1.1529, 1.1262, 1.131; 20.88
  at 1.17 with 13.76, 0.659, 1.120, 0.718, 0.814; 1.1351 against 0.931: the table. $\pm0.133$ and 11.5 %: N section 2
  (0.1327, 0.1151 of `ptcorr`); 0.18 to 0.41 below 25 GeV: N section 2, UParT rows of jets 2, 5, 6, 7 (0.1821, 0.2810,
  0.4149, 0.2294).
- `ptnu` 1.2087 and 1.0210; the light jets UParT 0.93 to 1.41 (0.9334, 1.0919, 1.4135, 1.0100), ParticleNet 1.004 to
  1.010 (1.0042, 1.0103, 1.0094 and the forward 1.0053, 1.0041, 1.0054) except 0.1745: N section 2. 9.50, 11.65, 2.03:
  the readings block.
- Figure 26.3 (`fig:26_reg`): `breg_26_BReg.pdf` page 2.

### Step 2, yellow: the ParticleNet that corrects 2025 jets learned on 2018 samples (release CMSSW_15_0_5)

- The quote: `$D/ParticleNetFromMiniAODAK4/README.md` lines 5-6 (the data-package block); "Four separate trainings",
  lines 8-9. The pinned version and its path: `cmsswdata.xml` of the toolbox lines 69 and 173. The 2025 job reads
  these files: P (`model_path`, `preprocess_json`). UL explained: chapter 2. UParT: no README in `$D/UParTAK4` (the
  listing), the ONNX metadata empty (`description ''`, no custom metadata).
- Not verified, and not claimed: the samples, pileup and detector conditions of the UParT trainings (V00, V01; the
  release holds no description); the pileup of the Run2UL2018 samples (only the README is read: the box says "by the
  name of its samples"); whether either network closes on 2025 jets (it would need many simulated 2025 jets).

### Step 2, yellow: the output stored as ptreshigh is called the 16 % quantile by its model (release CMSSW_15_0_5)

- `BoostedJetONNXJetTagsProducer.cc` 96-97 and 189; `flav_names` lines 95 and 119 (also 47 and 71 for CHS); the label
  files, `config.pbtxt` line 45 and the `output_names` of `preprocess.json`: the data-package block (for the forward
  model the labels are lines 3-6 after `probq probg`). By value: the readings block (`all jets ptreslow < ptcorr <
  ptreshigh: True`; 1.0326, 1.1262, 1.2161; reversed -0.0917, written -0.092). UParT: the label file lines 21-24 of
  `models/unifiedparticletransformer_AK4_V01` (the data-package block); its single output tensor is `softmax [N, 30]`.
- Not verified, and not claimed: which convention the training used (the model has one output tensor; the order inside
  it is only in the label files and the json); the box says the release does not say.

### Step 2, red: Phase-2 would put the neutrino back with the same networks (release CMSSW_15_0_5)

- The Phase-2 version, era, global tag: `chapter_24_JEC.md`, Step 1 red. The same `dumpPython()`: the comparison block
  (the nine regression modules, `slimmedJetsPuppi`, `jetPuppiTable`: equal md5; the model paths identical).
- "No Python file names Phase-2": `grep -rlni "phase2\|phaseII\|phase-2\|run4"` over `R/RecoBTag/ONNXRuntime/python`,
  `R/RecoBTag/FeatureTools/python`, `R/RecoBTag/Combined/python`, `R/PhysicsTools/NanoAOD/python`,
  `R/PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py` and `R/PhysicsTools/PatAlgos/python/tools/jetTools.py`
  finds only `R/RecoBTag/Combined/python/pfDeepCSVJetTags_cfi.py` (lines 21-23, `phase2_common.toModify(...
  NNConfig = 'RecoBTag/Combined/data/DeepCSV_PhaseII.json'`). The Phase-2 names in the data package: the
  data-package block (`ls $D | grep -i phase`). `DeepFlavourV01_PhaseII`, `V02_PhaseII` read by no module of the offline
  job: the V1 comparison (below) and chapter 25 (`hltPfDeepFlavourJetTags_cfi.py` line 20: only the Phase-2 HLT menu).
- 200 collisions: chapter 8 (`relval_steps.py` lines 4616-4617, `AVE_200_BX_25ns`); HGCAL: chapters 19 and 21; the
  tracker to 4: the comparison block (`vertices maxEta 4.0`). `Winter22Run3`: `chapter_24_JEC.md`, Step 1 red.
- The V1 comparison (V1 companion, section 4.5; its scripts `dumpmods.py`, `compare.py`, `closure.py` were not kept,
  the block above reproduces the part the box uses): `process.dumpPython()` of every module, ES producer and PSet, 3691
  objects in Phase-2 and 3667 in 2025: 3246 SAME, 405 DIFF, 40 only in Phase-2, 16 only in 2025; 48 labels matching
  `UnifiedParticleTransformer|ParticleNetFromMiniAODAK4|slimmedJets|jetPuppi|finalJetsPuppi|updatedJetsPuppi|jetTable|
  finalJets$|updatedJets|jetCorrFactorsNano`: 48 SAME; the dependency closure of `slimmedJetsPuppi` + `jetPuppiTable`
  (693 modules in Phase-2, 774 in 2025) holds the same 26 regression and jet modules in both; the b/c-tag DIFF are the
  four DeepCSV modules (`DeepCSV_PhaseII.json` against `DeepCSV_PhaseI.json`), `charmTagsComputerCvsB/CvsL`
  (`c_vs_b_sklearn.weight.xml` against `c_vs_b_PhaseI.xml`) and `candidateBoostedDoubleSecondaryVertexAK8Computer`
  (`BoostedDoubleSV_AK8_BDT_v4` against `..._BDT_PhaseI_v1`); `pfDeepFlavourJetTags` SAME
  (`DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx`); no module of the Phase-2 dump reads `DeepFlavourV01_PhaseII`
  or `DeepFlavourV02_PhaseII`. NanoAOD: `R/PhysicsTools/NanoAOD/python/nano_eras_cff.py` lists only Run-2 and Run-3
  modifiers.
- Not verified, and not claimed: how the networks respond to Phase-2 jets (no Phase-2 job; the box says "would").

### Step 2, red: in the HGCAL the calorimeter fractions change their meaning (release CMSSW_15_0_5)

- 12 of 14 at $|\eta|>1.479$, 67.05 of 69.85 GeV (written 67.1 of 69.9): the candidates block. pfTICL and the reach of
  TICL: chapter 21 (`sec:21_chg`). The six charged hadrons 0.86, 1.00, 0, 0.86, 0.86, 0 and 0 for the photons and the
  electron: the candidates block.
- UParT `HadFrac`, `CaloFrac`, `hadFrac`: `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` 236-237, 284;
  filled in `R/RecoBTag/FeatureTools/src/ChargedCandidateConverter.cc` lines 23-24 and `NeutralCandidateConverter.cc`
  line 14 (`hcalFraction()`). ParticleNet: `ParticleNetFeatureEvaluator.cc` 542-543. The fractions:
  `R/PhysicsTools/PatAlgos/plugins/PATPackedCandidateProducer.cc` 353-361 (`setHcalFraction(cand.hcalEnergy() /
  (cand.ecalEnergy() + cand.hcalEnergy()))`, `setCaloFraction(...)`).
- TICL: `R/RecoHGCal/TICL/plugins/PFTICLProducer.cc` 102-114 (`ecal_energy_fraction = total_em_raw_energy /
  total_raw_energy`), 140-141 (`setEcalEnergy`, `setHcalEnergy`); `R/RecoHGCal/TICL/plugins/TrackstersPCA.cc` 59-60
  (`addToRawEmEnergy` if `|z| <= z_limit_em`); `R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` 364 (`z_limit_em` =
  `rhtools_.getPositionLayer(rhtools_.lastLayerEE()).z()`). `pfTICL` in both configurations: md5 `54d2640c` (the
  comparison block); in the V1 dump `ticlCandidateSrc ticlTrackstersMerge`, `isTICLv5 False`, `energyFromRegression True`.
- Not verified, and not claimed: the fractions our candidates would have in Phase-2 (no job).

### Step 2, red: an electron in the HGCAL does not reach ParticleNet (release CMSSW_15_0_5)

- The electron (12.50, $\eta=-1.565$, endcap, PF, $\Delta\eta_{\rm in}=-0.00044$, $\sigma_{i\eta i\eta}=0.01933$,
  $R_9=0.8574$): the candidates block. A leg of a converted photon of the decay: chapter 25 (its table of the $b$-jet
  tracks, "$B^-$: $e^-$ of the converted photon") and chapter 18 (the photon of a $\pi^0$ of the $D^{*0}_0(2300)$
  decay that converted in the first pixel layer). The matching `ParticleNetFeatureEvaluator.cc` 634-645; zeros
  661-668.
- `patElectrons` from `reducedEgamma:reducedGedGsfElectrons` in both configurations (the comparison block); the PF
  electrons: chapters 18 and 21. `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` 489-493 (the quoted comment,
  `phase2_hgcal`); `R/RecoEgamma/EgammaTools/python/slimmedEgammaHGC_cff.py` 12-29 (`patElectronsHGC` from
  `cleanedEcalDrivenGsfElectronsHGC`, `embedPFCandidate = False`). The tau merger:
  `R/RecoTauTag/RecoTau/python/mergedPhase2SlimmedElectronsForTauId_cff.py` line 5 (`src =
  cms.VInputTag('slimmedElectrons', 'slimmedElectronsHGC')`),
  `R/RecoTauTag/RecoTau/python/PATTauDiscriminationAgainstElectronMVA6Phase2_cff.py` line 13; read only by
  `deepTau2026v2p5ForMini`, absent in 2025: the comparison block. ParticleNet reads `slimmedElectrons` in both: the
  comparison block (`electrons slimmedElectrons`). UParT: no electron parameter in its tag infos (the comparison block
  prints none); the candidate type `ChargedCandidateConverter.cc` 47-66.
- Not verified, and not claimed: whether our electron would be a TICL electron in `slimmedElectronsHGC` (only the
  collections and the matching code are read); the photon features (`slimmedPhotons` is empty in our event: 0 in
  2025 already) and `slimmedPhotonsHGC`.

### Step 3: the numbers of our two jets

- 80.30 = 69.65 x 1.1529, 1.006; 70.89 = 69.65 x 1.0178, 89.39 = 69.65 x 1.2833: N sections 2 and 3. 78.44, 78.79,
  2.4 % = (80.30 - 78.44) / 78.44 (the largest spread of the three). 16.76 = 97.06 - 80.30; 97.06, 0.824; 37.98: N
  section 0; 44 % = (97.06 - 80.30) / 37.98 = 0.441. 1.65 = 80.09 - 78.44. 83.47 and 104.23 (V1); 73.62, 83.39, 84.83
  (CHS): N sections 1 and 3. 141.29, 1.219, 1.093, 126.41-156.16, 115.94: N section 3.
- Table 26.3 (`tab:26_num`): N sections 1 and 3 (the raw responses 0.873, 0.591, 1.074; ParticleNet with $\nu$
  80.09, 0.680; 141.51, 1.221).
- The kinematic fit and the energy scaled with the pT: the ledger note of the Overview. Figure 26.4 (`fig:26_num`):
  `breg_26_BReg.pdf` page 3.

### Step 3, yellow: outside its range a network writes 0 or -1, and (-1) x (-1) = 1 (release CMSSW_15_0_5)

- `BoostedJetONNXJetTagsProducer.cc` 177 (quoted); `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` 137;
  `jetsAK4_Puppi_cff.py` 78 (the switch at `abs(eta())<2.5`), 94-95 (`>0 ? value : -1`). Our $\bar b$ jet: N section 2
  (UParT -1, PNet 0) and the readings block (-124.47, +124.47). "The documentation asks for": line 79 and the CHS
  doc (the next subsection).

### Step 3, yellow: relative to the visible or to the raw pT? The documentation of UParT's neutrino factor says both (release CMSSW_15_0_5)

```bash
R=$CMSSW_RELEASE_BASE/src/PhysicsTools/NanoAOD/python
for f in jetsAK4_Puppi_cff.py:78 jetsAK4_Puppi_cff.py:79 jetsAK4_Puppi_cff.py:94 jetsAK4_Puppi_cff.py:95 \
         jetsAK4_CHS_cff.py:118 custom_jme_cff.py:209 jetsAK8_cff.py:257; do
  sed -n "${f#*:}p" $R/${f%:*} | grep -o 'doc="[^"]*"' | sed "s|^|$f |"; done
grep -n "Plot1D('\(PNet\|UParTAK4\)RegPtRawCorrNeutrino'" $R/nanoDQM_cfi.py | sed "s/ *Plot1D(//"
```

prints

```
jetsAK4_Puppi_cff.py:78 doc="ParticleNet universal flavor-aware visible pT regression (no neutrinos), correction relative to raw jet pT"
jetsAK4_Puppi_cff.py:79 doc="ParticleNet universal flavor-aware pT regression neutrino correction, relative to visible. To apply full regression, multiply raw jet pT by both PNetRegPtRawCorr and PNetRegPtRawCorrNeutrino."
jetsAK4_Puppi_cff.py:94 doc="UnifiedParT universal flavor-aware visible pT regression (no neutrinos), correction relative to raw jet pT"
jetsAK4_Puppi_cff.py:95 doc="UnifiedParT universal flavor-aware pT regression neutrino correction, relative to visible. Correction relative to raw jet pT"
jetsAK4_CHS_cff.py:118 doc="UnifiedParT universal flavor-aware pT regression neutrino correction, relative to visible. To apply full regression, multiply raw jet pT by both UParTAK4RegPtRawCorr and UParTAK4RegPtRawCorrNeutrino."
custom_jme_cff.py:209 doc="UnifiedParTAK4 universal flavor-aware pT regression neutrino correction, relative to visible. To apply full regression, multiply raw jet pT by both UParTAK4RegPtRawCorr and UParTAK4RegPtRawCorrNeutrino."
jetsAK8_cff.py:257 doc="UnifiedParT universal flavor-aware pT regression neutrino correction, relative to visible. Correction relative to raw jet pT"
493:'PNetRegPtRawCorrNeutrino', 'PNetRegPtRawCorrNeutrino', 20, 0, 2, 'ParticleNet neutrino pT correction, relative to regressed visible pT'),
881:'UParTAK4RegPtRawCorrNeutrino', 'UParTAK4RegPtRawCorrNeutrino', 20, 0, 2, 'UnifiedParT universal flavor-aware pT regression neutrino correction, relative to visible. Correction relative to raw jet pT'),
```

The table `Jet` is `jetPuppiTable` (`jetsAK4_Puppi_cff.py` line 54; chapter 29).

- 97.06 (0.824) and 84.19 (0.715): the readings block. The light jets: the readings block, jets 2, 5, 7: `ptnu` 0.9334,
  1.0919, 1.0100 (written 0.93, 1.09, 1.01) against gen with/without 1.000, 0.959, 1.000 (written 1.00, 0.96, 1.00) and
  gen with/raw 0.659, 1.080, 1.527 (written 0.66, 1.08, 1.53).
- Not verified, and not claimed: the definition of the training target of UParT (the release has none); the book
  takes the reading the numbers support.

### Step 3, yellow: the factors multiply the raw pT, and Jet_pt is not raw (release CMSSW_15_0_5)

- `jetsAK4_Puppi_cff.py` 55 (quoted in Step 3, the commands), 108, 78 and 94. 90.84 (1.138) and 109.79: the readings
  block.

### Step 3, red: no input tells the networks how much pileup the event has (release CMSSW_15_0_5)

- `L1FastJet` from $\rho$: chapter 24 (`sec:24_l1`); a PUPPI jet has no such level (`sec:24_puppi`: `AK4PFPuppi` with
  `L2Relative`, `L3Absolute`, `applyDeepBtagging_cff.py` line 71). 41/40, 10, 19 features: the data-package block and the ONNX
  block; UParT 25, 8, 18, 14: `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` 57-67 (and the ONNX block). No
  event-level input: the input names of the ONNX block (only per-candidate, per-vertex and per-track arrays). UParT
  `puppiw` 230, 264, 286; `vtx_ass` 229 (= `pvAssociationQuality()`, `ChargedCandidateConverter.cc` line 18).
  ParticleNet `frompv`, `dz`, `dxy` among the 41 (`var_names` of `preprocess.json`); `fromPV` levels
  `R/DataFormats/PatCandidates/interface/PackedCandidate.h` line 718 (`NoPV = 0, PVLoose = 1, PVTight = 2,
  PVUsedInFit = 3`); `jet_pfcand_puppiw` computed at `ParticleNetFeatureEvaluator.cc` 519, 0 hits in the json files
  (the data-package block).
- CHS 22, PUPPI 14, 8 at weight 0 (three charged hadrons, five photons of 0.13 to 0.67), 4.01 GeV: the candidates
  block. 1.1326 and 1.1262, 73.62 → 83.39, 69.65 → 78.44, 79.82: N sections 1-3. "The 4.0 GeV come back as 5.0":
  83.39 - 78.44 = 4.95.
- Phase-2 PUPPI: `R/CommonTools/PileupAlgos/python/Puppi_cff.py` 74-100 (`phase2_common`: `EtaMinUseDeltaZ` 4.0,
  `DeltaZCut` 0.1, regions 0-2.5, 2.5-3.5, 3.5-10); effective 0.1/4.0 against 0.3/2.4: the comparison block; chapter 22
  (`sec:22_class`, `sec:22_puppi`). `packedpuppi`: `R/PhysicsTools/PatAlgos/python/tools/jetTools.py` 241
  (`useExistingWeights=True`), 257, 410-412 (`puppi_value_map = setupPuppiForPackedPF(process)[0]`);
  `R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc` 352-366 ("Use the existing weights", `lPack->puppiWeight()`);
  effective `useExistingWeights True` in both: the comparison block.
- Time: `R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py` 47-48 (`phase2_timing.toModify(
  packedPFCandidates, storeTiming = cms.bool(True))`); effective True/False: the comparison block; no time in the json
  files (the data-package block, `time: 0`) nor in the feature code (`grep -i time` of `ParticleNetFeatureEvaluator.cc`,
  `UnifiedParticleTransformerAK4TagInfoProducer.cc`, `ChargedCandidateConverter.cc/.h`, `NeutralCandidateConverter.cc/.h`,
  `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc`: only "ONNXRuntime"). MTD: chapters 11, 13, 17, 21.
- Not verified, and not claimed: that the 5.0 GeV of CHS against PUPPI is pileup scaled up (one jet, two trainings:
  the box gives the numbers); what 200 collisions would put into a jet and the input limits (UParT at most 29 charged,
  25 neutral, 5 lost tracks, 5 vertices, lines 173-176; ParticleNet 50, forward 35, candidates of highest unweighted
  pT, `ParticleNetFeatureEvaluator.cc` 463-464, `R/RecoBTag/FeatureTools/src/deep_helpers.cc` line 227): our jets have
  14, 5 and 22 constituents, far below.

### Step 3, red: at |eta| = 2.5 the regression stops knowing b quarks, not the Phase-2 tracker (release CMSSW_15_0_5)

- `UnifiedParticleTransformerAK4TagInfoProducer.cc` 175, 231-232; `pfParticleNetFromMiniAODAK4_cff.py` 26-40 (30-31,
  38-39 the limits); `ParticleNetFeatureEvaluator.cc` 390-392; NanoAOD at 2.5: line 78. README lines 8-9 (quoted:
  the data-package block). The forward outputs `probq probg ptcorr ptreshigh ptreslow ptnu`: line 119. None of the limits
  differs in Phase-2: the comparison block.
- Our $\bar b$ jet: five candidates `pdgId 1` (HF hadrons), none charged: the candidates block; UParT -1, the forward
  ParticleNet 1.1351, 1.0016: N section 2. The only neutrino: N section 0.
- Phase-2 tracks: vertices to 4.0 (`R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py` lines
  137-140, effective in `unsortedOfflinePrimaryVertices`: the comparison block); chapter 17 (`sec:17_clustering`); the
  PF links `TRACK:HFEM`, `TRACK:HFHAD` in Phase-2 only: chapter 20 (`sec:20_links`) and `particleFlowBlock` DIFF in the
  comparison block. 40 = 41 without `jet_pfcand_tau_signal`: the data-package block.

### Ledger and display

- Table 26.4 (`tab:26_ledger`): L sections 1 and 2 (198.64, 202.46, 244.70, +46.06, 203.54, 301.02; 2705.42, 3015.92,
  3020.69, +315.27, 2457.41). +3.82 = 202.46 - 198.64; +42.24 = 244.70 - 202.46. 0.669 → 0.824, 1.093 → 1.221: L
  section 2.
- Figure 26.5 (`fig:26_event`): `breg_26_BReg_event_run1_event1.png` (`breg_26_BReg.pdf` page 4).

`ledger_26_BReg.txt`, in full:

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

### Moved, condensed or dropped from the V1 chapter

- The V1 section "The numbers of the event" (26.3.1-26.3.3) became the three steps, with the same labels:
  `sec:26_miss` (Step 1), `sec:26_reg` (Step 2), `sec:26_num` (Step 3). The V1 "Ledger and display" is B4, without a
  label. The V1 section "Open problems for Phase-2" (26.5) is gone; its problems are red boxes.
- Labels kept: `ch:26_BReg`, `fig:26_chain`, `tab:26_glance`, `sec:26_miss`, `fig:26_miss`, `sec:26_reg`,
  `tab:26_reg`, `fig:26_reg`, `sec:26_num`, `tab:26_num`, `fig:26_num`, `tab:26_ledger`, `fig:26_event`. Removed:
  `sec:26_numbers` (the V1 section; its content is in the steps), `sec:26_ledger` (B4 has no label), `sec:26_phase2`
  (the section is gone). New: none. No other chapter cited a `sec:26_*` label.
- The figures `fig:26_reg` and `fig:26_num` are now pages 2 and 3 of `breg_26_BReg.pdf` (Rule E); `fig:26_miss` and
  `fig:26_event` stay PNG (dense $\eta$-$\phi$ displays). The chain figure `fig:26_chain` carries the three steps.
- The V1 open problems: P1 (the same networks, no Phase-2 training; DeepCSV the only Phase-2 file the job reads) →
  Step 2, red 1; P2 (no pileup input; CHS against PUPPI; Phase-2 PUPPI weights; the MTD time) → Step 3, red 1; P3
  (HGCAL) split → Step 2, red 2 (the calorimeter fractions) and Step 2, red 3 (the electron); P4 (the 2.5 limit, the
  tracker to 4) → Step 3, red 2. The V1 P1 paragraph on the 2018 training became the yellow box of Step 2 (a 2025
  pitfall too). After the migration of 25 (same day) the box points to `sec:25_nets` for the training sample and the
  README quotation (given in full there), and the `\ref{sec:25_phase2}` of Step 2 red 1 became `sec:25_nets`; Step 3
  red 2 now cites `sec:25_decision` for the acceptance of the networks (the file and line evidence stays below) and
  Step 3 yellow 1 cites `sec:25_decision` for the values a network writes where it does not run.
- New boxes (not in V1): Step 1 grey (why the corrections cannot find the neutrino); Step 2 yellow 1 (2018 training),
  yellow 2 (`ptreshigh` is `pt_q16` by position; the V1 companion noted the json order, "not used in the text");
  Step 3 yellow 1 (0 and -1, $(-1)\times(-1)=1$), yellow 2 (the two doc strings of the neutrino factor), yellow 3
  (`Jet_pt` is not raw). The V1 text on the NanoAOD -1 and on "multiply the raw pT" is in the yellow boxes.
- Condensed: the V1 B2 list of the files is the footnote; the V1 explanation of the quantiles and of the kinematic fit
  is one sentence each.
- Corrected against V1: none of the V1 numbers was wrong (all re-derived from `out/` and the blocks above). The V1
  companion named the event scripts `jetcands.py`, `bjetcands.py`, `electron.py`, `photons.py`, which were not kept:
  the candidates block replaces them.
- Found wrong elsewhere (not edited here): `test/26_BReg/bregPages_26_BReg.py` writes the V1 section numbers into the
  page titles ("26.3.1: what the b jet is missing", "26.3.2: the factors on the raw p_{T} of every jet", "26.3.3: our
  two jets, correction by correction"): in V2 these are sections 26.3, 26.4, 26.5 (Steps 1-3); the titles are visible in
  figures 26.2-26.4 (fixed on 14 December 2026: the titles say "Step N:", only the pages script was run again, its log unchanged). The docstring of `breg_26_BReg.py` ("subsection 26.3.1") and the header of `run_26_BReg.sh`
  (lines 3-7: "Rule L2", "26.3.1 ...", line 14: "Rule H", "Rule E") are V1 too.
