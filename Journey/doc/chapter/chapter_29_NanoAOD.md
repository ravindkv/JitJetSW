# [E-] Chapter 29, NanoAOD: technical companion

The NANO step: flat tables, the jets above 15 GeV, the precision of the stored numbers. ONE sample, the mixed event
(Rule H of the Constitution). A stage that removes energy, a little (Rule L2): the five sections of Rule B, B3 in one
subsection per ingredient. Script: `test/29_NanoAOD/run_29_NanoAOD.sh`; everything it produces goes to
`test/29_NanoAOD/out/`. Every number of `doc/chapter/chapter_29_NanoAOD.tex` is listed in section 4. All commands are
run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/24_JEC/out/step8_MINIAOD_24_JEC.root`. The NANO file is the last stop of the journey (chapter 30 takes a second event, an all-hadronic ttbar, to it).

## 1. The cmsDriver.py commands

```
cd $J/test/29_NanoAOD/out
cmsDriver.py step9 --filein file:$J/test/24_JEC/out/step8_MINIAOD_24_JEC.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 \
  -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM --fileout file:step9_NANO_29_NanoAOD.root \
  --python_filename $J/test/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py --no_exec
cmsRun $J/test/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py > step9_NANO_29_NanoAOD.log 2>&1
```

About 30 s for the event (13:03:51 to 13:04:22 in the log of the run). The conditions, era and geometry are those of
`test/common/jitjet_common.sh` (YEAR=2025). The output: `step9_NANO_29_NanoAOD.root`, 2.49 MB, of which the tree
`Events` is 207 kB compressed and the tree `ParameterSets` 2.21 MB (10815 entries: the configurations of the jobs
that made the event).

## 2. The cmsRun on the python config

The small job of the chapter: the same NANO with every precision at -1.

```
cmsRun $J/test/29_NanoAOD/fullPrecision_29_NanoAOD_cfg.py cfg=$J/test/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py \
  output=step9_NANOfull_29_NanoAOD.root > fullPrecision_29_NanoAOD.log 2>&1
```

`fullPrecision_29_NanoAOD.log`:

```
fullPrecision: variables set to precision -1, by their default precision: 6: 34, 7: 1, 8: 54, 10: 324, 12: 69, 13: 4, 14: 23, 16: 8, ?((abs(pdgId)==6 || abs(pdgId)>1000000) && statusFlags().isLastCopy())?20:8: 1
```

(518 variables of the 107 table producers, also of those not in the schedule; 30 s.) The configuration in full:

```python
"""fullPrecision_29_NanoAOD_cfg.py: the NANO job of chapter 29 with every stored float at full precision.

    cmsRun fullPrecision_29_NanoAOD_cfg.py cfg=<step9_NANO_29_NanoAOD_cfg.py> output=<file.root>

Loads the NANO configuration that cmsDriver.py wrote, sets the 'precision' of every variable of every table producer
(the PSets 'variables' and 'externalVariables', and those of the extension tables) to -1, the full 23-bit mantissa of
a float, and writes the flat file under another name. The difference between the two files is the rounding of NanoAOD;
the variables whose precision is fixed in the C++ of a producer (for example VertexTableProducer.cc) keep it.
Prints the number of variables changed, by their precision in the default job.
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing

options = VarParsing()
options.register('cfg', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'the NANO cfg of cmsDriver')
options.register('output', 'step9_NANOfull_29_NanoAOD.root', VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, 'the output file')
options.parseArguments()
_scope = {}
exec(open(options.cfg).read(), _scope)
process = _scope['process']

changed = {}
for name, mod in sorted(process.producers_().items()):
    for psname in ('variables', 'externalVariables'):
        ps = getattr(mod, psname, None)
        if not isinstance(ps, cms.PSet):
            continue
        for v in ps.parameterNames_():
            p = getattr(ps, v)
            if not isinstance(p, cms.PSet) or not hasattr(p, 'precision'):
                continue
            old = p.precision.value()
            if old == -1:
                continue
            p.precision = cms.int32(-1)
            changed[str(old)] = changed.get(str(old), 0) + 1
print('fullPrecision: variables set to precision -1, by their default precision: %s' %
      ', '.join('%s: %d' % (k, changed[k]) for k in sorted(changed, key=lambda k: (len(k), k))))
process.NANOAODSIMoutput.fileName = cms.untracked.string('file:' + options.output)
process.MessageLogger.cerr.FwkReport.reportEvery = 1
```

## 3. The analyzer configs

```
cd $J/test/29_NanoAOD/out
python3 $CMSSW_RELEASE_BASE/src/PhysicsTools/NanoAOD/test/inspectNanoFile.py step9_NANO_29_NanoAOD.root \
  --sizemd size_29_NanoAOD.md --docmd doc_29_NanoAOD.md
python3 ../../common/recoParams.py ../step9_NANO_29_NanoAOD_cfg.py jetPuppiTable jetMCTable genJetTable \
  genJetFlavourTable genParticleTable finalGenParticles puppiMetTable rawPuppiMetTable pfmetTable metMCTable \
  corrT1METJetPuppiTable vertexTable rhoTable puTable triggerObjectTable l1bits > params_29_NanoAOD.txt
python3 ../nano_29_NanoAOD.py step9_NANO_29_NanoAOD.root step9_NANOfull_29_NanoAOD.root \
  ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../step9_NANO_29_NanoAOD_cfg.py ledger_29_NanoAOD.txt \
  vectors_29_NanoAOD.txt > nano_29_NanoAOD.txt
python3 ../nanoPages_29_NanoAOD.py vectors_29_NanoAOD.txt $PWD/nano_29_NanoAOD.pdf "<label>" > nanopages_29_NanoAOD.log
```

- `nano_29_NanoAOD.py` (PyROOT on the flat files, FWLite on the MiniAOD; 15 s):
  - section 1: the branches of `Events` grouped by table (the prefix before `_`; `nX` is the counter of table X; the
    event header `run`, `luminosityBlock`, `event`, `bunchCrossing`, `orbitNumber`, `genWeight` grouped apart); the
    kind (collection: has a counter; trigger bits: `HLT`, `L1`, `Flag`, `DST`, `Dataset`; else one row); the bytes of
    the numbers of our event (`GetLeaf(b).GetLen()` x the size of the type) and the compressed bytes
    (`GetZipBytes`); the producers of each table (the `name` of the table producers that the schedule runs: the
    modules of `process.schedule_()` and of its tasks; `process.tasks_()` would also give `jetTable`, the CHS jets,
    which has the name `Jet` but does not run).
  - section 2: for every `Float_t` branch the precision of its variable in the configuration (`variables` and
    `externalVariables` of the producers that run; "code" when none), the bits of the mantissa the stored values use
    (23 minus the trailing zeros), and the largest relative change against the full-precision file.
  - section 3: the jets matched to `slimmedJetsPuppi` by dR, the dropped ones, `CorrT1METJet`, `GenJet`, `GenPart` in
    full, the MET tables against `slimmedMETsPuppi` / `slimmedMETs`, the bits that are true, `TrigObj` with the
    nearest jet, pileup, vertices, rho, leptons. The singletons of type `UChar_t` (`PV_npvs`) are read with
    `GetLeaf(b).GetValue(0)`: as attributes PyROOT returns them as characters.
  - writes `ledger_29_NanoAOD.txt` and `vectors_29_NanoAOD.txt` (S: tables; P: float branches; J: jets; D: dropped
    jets; G: generator jets; M: MET; T: trigger objects; E: electrons).
- `nanoPages_29_NanoAOD.py` (`test/common/recoDisplay.py`) draws `nano_29_NanoAOD.pdf` and the PNGs
  `nano_29_NanoAOD_<page>_run1_event1.png`, pages `tables`, `precision`, `event`.

The CHS jets near the third trigger object (42.34 GeV at eta 0.443, phi -2.835) were looked up once with FWLite on the
MiniAOD (not part of the script): `slimmedJets` [2] pt 28.51, raw 32.08, eta 0.417, phi -2.875, dR 0.048;
`slimmedElectrons` [1] pt 6.30, eta 0.395, phi -2.866, dR 0.057; no `patJetsPuppi` and no `slimmedGenJets` within
dR 0.4.

## 4. The tables

### 4.1 The ledger (`ledger_29_NanoAOD.txt`, in full)

```
== ledger_29_NanoAOD: MiniAOD -> NanoAOD of the event 1:1:1, collection by collection

-- 1. Energy: the count and the scalar sum of pT [GeV]
                            MiniAOD                          n    sum pT   NanoAOD              n    sum pT     kept
   AK4 PUPPI jets           slimmedJetsPuppi                 9    307.11   Jet                  5    262.80    85.6%
   AK4 CHS jets             slimmedJets                      9    346.99   -                    0      0.00     0.0%
   AK8 PUPPI jets           slimmedJetsAK8                   2    232.29   FatJet               0      0.00     0.0%
   generator jets           slimmedGenJets                  27    345.32   GenJet               6    246.60    71.4%
   generator particles      prunedGenParticles             114   2362.52   GenPart             20    979.17    41.4%
   stable generator         packedGenParticles             605    518.79   -                    0      0.00     0.0%
   PF candidates            packedPFCandidates            2667   2893.40   PFCand               0      0.00     0.0%
   electrons                slimmedElectrons                 3     22.73   Electron             2     18.80    82.7%
   muons                    slimmedMuons                     4      4.66   Muon                 0      0.00     0.0%
   taus                     slimmedTaus                      2     79.19   Tau                  1     23.06    29.1%
   photons                  slimmedPhotons                   0      0.00   Photon               0      0.00     0.0%
   primary vertices         offlineSlimmedPrimaryVertices    50         -   PV, OtherPV          4         -        -
   secondary vertices       slimmedSecondaryVertices         3     42.44   SV                   1      2.50         
   MET (Type-1)             slimmedMETsPuppi                 1   24.1399   PuppiMET             1   24.1399
   MET (Type-1)             slimmedMETs                      1   42.4955   PFMET                1   42.4955

-- 2. Found: the numbers of the event
   2055 branches in 68 tables; 5413 bytes of numbers before compression; float branches 548, of them 432 rounded by the configuration
## ledger branches=2055 tables=68 payload=5413 jets=5
```

Notes: the secondary vertices (3 -> 1) and the vertex counts are not in the table of the chapter; `SV` keeps the IVF
vertices that pass its selection. The 50 vertices of MiniAOD are in `PV_npvs` (50) and `PV_npvsGood` (48); the table
`PV` holds the first, `OtherPV` the z of three more.

### 4.2 The numbers of the subsections (`nano_29_NanoAOD.txt`, in full, and `nanopages_29_NanoAOD.log`)

```
== nano_29_NanoAOD: the NANO file of the event 1:1:1 (/afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/29_NanoAOD/out/step9_NANO_29_NanoAOD.root)

-- 1. The tables of the file
   tree Events: 2055 branches in 68 tables; the file 2.494 MB (/afs/cern.ch/work/r/rverma/public/JME/JitJet/CMSSW_15_0_5/src/JitJetSW/Journey/test/29_NanoAOD/out/step9_NANO_29_NanoAOD.root)
   the numbers of our event: 5413 bytes before compression; the branches of Events take 207.1 kB compressed (101 B per branch: the fixed cost of a branch, which a file of many events shares)
   tables by kind: one row 33, collection 30, trigger bits 5
     trigger bits  1250 branches,   1250 bytes of our event
     collection     670 branches,   3611 bytes of our event
     one row        135 branches,    552 bytes of our event
   table                  kind           vars  rows    bytes   zip [B]   producers
   Jet                    collection       68     5     1179      7899   jetMCTable, jetPuppiTable
   HLT                    trigger bits    733     -      733     76835   
   GenPart                collection        9    20      644      1568   genParticleTable
   Electron               collection       74     2      472      7918   electronTable, electronTimeLifeInfoTable
   L1                     trigger bits    469     -      469     44617   
   Tau                    collection       72     1      241      7211   tauTable, tauTimeLifeInfoTable
   CorrT1METJet           collection        9     4      148      1151   corrT1METJetPuppiTable
   GenJet                 collection        8     6      130       966   genJetFlavourTable, genJetTable
   TrigObj                collection       10     3      124      1138   triggerObjectTable
   GenProton              collection        5     6      106       652   genProtonTable
   LowPtElectron          collection       30     1      106      3256   lowPtElectronTable
   TauSpinner             one row          10     -       80      1044   tauSpinnerTable
   SoftActivityJet        collection        3     6       76       460   saJetTable
   HTXS                   one row          19     -       70      1764   HTXSCategoryTable
   SubGenJetAK8           collection        4     4       68       538   genSubJetAK8Table
   SV                     collection       16     1       63      1541   svCandidateTable
   PFMET                  one row          12     -       48      1067   pfmetTable
   PuppiMET               one row          12     -       48      1103   puppiMetTable
   GenJetAK8              collection        8     2       46       909   genJetAK8FlavourTable, genJetAK8Table
   PVBS                   collection       10     1       44      1015   pvbsTable
   TauProd                collection        5     2       40       581   tauSignalCandsTable
   TrackGenJetAK4         collection        3     3       40       420   trackGenJetAK4Table
   PV                     one row          11     -       38       874   
   Generator              one row           9     -       36       787   genTable
   event header           one row           6     -       28       498   
   Pileup                 one row           7     -       28       612   
   OtherPV                collection        2     3       28       289   
   Flag                   trigger bits     27     -       27      2623   
   Rho                    one row           6     -       24       627   rhoTable
   DST                    trigger bits     19     -       19      1834   
   BeamSpot               one row           5     -       18       436   beamSpotTable
   GenVtx                 one row           4     -       16       325   genVertexT0Table, genVertexTable
   CaloMET                one row           3     -       12       253   caloMetTable
   RawPFMET               one row           3     -       12       256   rawMetTable
   RawPuppiMET            one row           3     -       12       265   rawPuppiMetTable
   TrkMET                 one row           3     -       12       250   trkMetTable
   DeepMETResolutionTune  one row           2     -        8       195   deepMetResolutionTuneTable
   DeepMETResponseTune    one row           2     -        8       191   deepMetResponseTuneTable
   PSWeight               collection        1     1        8       175   
   GenMET                 one row           2     -        8       165   metMCTable
   FiducialMET            one row           2     -        8       175   rivetMetTable
   boostedTau             collection       29     0        4      3125   boostedTauTable
   FatJet                 collection       78     0        4      8146   fatJetMCTable, fatJetTable
   FatJetPFCand           collection        2     0        4       289   finalJetsAK8ConstituentsTable
   FsrPhoton              collection        7     0        4       763   fsrTable
   GenVisTau              collection        7     0        4       760   genVisTauTable
   IsoTrack               collection       15     0        4      1562   isoTrackTable
   Muon                   collection       77     0        4      7397   muonTable, muonTimeLifeInfoTable
   PFCand                 collection        5     0        4       537   pfCandidatesTable
   Photon                 collection       49     0        4      4911   photonTable
   GenDressedLepton       collection        6     0        4       704   rivetLeptonTable
   GenIsolatedPhoton      collection        4     0        4       499   rivetPhotonTable
   SoftActivityJetNjets10 one row           1     -        4        95   
   SoftActivityJetNjets2  one row           1     -        4        94   
   SoftActivityJetNjets5  one row           1     -        4        94   
   SoftActivityJetHT      one row           1     -        4        90   
   SoftActivityJetHT10    one row           1     -        4        92   
   SoftActivityJetHT2     one row           1     -        4        91   
   SoftActivityJetHT5     one row           1     -        4        91   
   SubJet                 collection       24     0        4      2453   subJetTable, subjetMCTable
   genTtbarId             one row           1     -        4        83   
   Dataset                trigger bits      2     -        2       187   
   L1Reco                 one row           1     -        1        81   
   HLTriggerFirstPath     one row           1     -        1        88   
   MC                     one row           1     -        1        83   
   HLTriggerFinalPath     one row           1     -        1        88   
   ScoutingPFOutput       one row           1     -        1        86   
   L1simulation           one row           1     -        1        87   
   table producers in the configuration: 107 (in the schedule: 76)
   JetCHS (jetsAK4_CHS_cff.py): not in the file

-- 2. The precision of the floats
   548 float branches; by the precision of the configuration ("code": not in a variables PSet, set in the C++ of the producer or full):
   precision  branches  values  bits used    max |rel|     2^-(p+1)   worst branch
   -1               58      54         23     0.00e+00            -   
   6                24      23          6     6.98e-03     7.81e-03   Electron_dxyErr
   7                 1       1          7     4.37e-04     3.91e-03   LowPtElectron_convVtxRadius
   8                43     131          8     1.81e-03     1.95e-03   GenPart_phi
   10              272     328         10     4.50e-04     4.88e-04   PuppiMET_phiUnclusteredUp
   12               63     133         12     1.16e-04     1.22e-04   CorrT1METJet_eta
   14               21      15         14     2.08e-05     3.05e-05   Tau_dz
   16                7       2         15     4.13e-06     7.63e-06   PVBS_z
   ?((abs(pdg        1      20          8     1.23e-03            -   GenPart_mass
   code             58      94         23     0.00e+00            -   
   "code" branches whose values use fewer than 23 bits in both files: 51 (GenProton_px 8, GenProton_py 8, GenProton_pz 8, GenProton_vz 8, genWeight 0, PSWeight 0, Pileup_nTrueInt 0, Pileup_pudensity 0, Pileup_gpudensity 22, Pileup_pthatmax 9, SoftActivityJetHT10 21, TrigObj_pt 12)
   the jets (Jet), default -> full precision:
     Jet_pt                     prec 10   126.75 -> 126.74  78.8125 -> 78.7905  23.375 -> 23.3792  17.1875 -> 17.1859  16.6719 -> 16.6775
     Jet_eta                    prec 12   -3.75342 -> -3.75345  -1.57495 -> -1.57504  1.16455 -> 1.16465  -2.66406 -> -2.66391  -2.71045 -> -2.71052
     Jet_phi                    prec 12   1.00586 -> 1.00593  -2.08252 -> -2.08275  2.43848 -> 2.43853  -1.58716 -> -1.58713  2.99365 -> 2.99344
     Jet_mass                   prec 10   15.375 -> 15.3749  8.23438 -> 8.23129  5.39062 -> 5.39049  2.21094 -> 2.21128  1.65918 -> 1.6595
     Jet_rawFactor              prec 6    0.0178223 -> 0.0178992  0.116211 -> 0.115988  0.107422 -> 0.107083  0.570312 -> 0.566692  0.570312 -> 0.566692
     Jet_btagUParTAK4B          prec 12   -1 -> -1  0.495056 -> 0.495074  0.00866508 -> 0.00866481  -1 -> -1  -1 -> -1
     Jet_UParTAK4RegPtRawCorr   prec 10   -1 -> -1  1.15332 -> 1.15293  0.718262 -> 0.718046  -1 -> -1  -1 -> -1
     Jet_PNetRegPtRawCorr       prec 10   1.13477 -> 1.13509  1.12598 -> 1.12616  0.813965 -> 0.814006  1.52734 -> 1.52695  1.80664 -> 1.80713
     Jet_chHEF                  prec 10   0 -> 0  0.529785 -> 0.529921  0.757812 -> 0.75796  0.155518 -> 0.155497  0.0540466 -> 0.0540506
     Jet_neEmEF                 prec 10   0 -> 0  0.29248 -> 0.292478  0.109985 -> 0.109982  0 -> 0  0 -> 0
     Jet_area                   prec 10   0.508789 -> 0.508639  0.508789 -> 0.508639  0.538574 -> 0.538559  0.48877 -> 0.488692  0.518555 -> 0.518612

-- 3. Our event in NanoAOD
   Jet: 5 jets (slimmedJetsPuppi: 9; the selection pt > 15 of jetPuppiTable)
   0 pt 126.7500 (full 126.7404; slimmedJetsPuppi[0] 126.7404) eta -3.7534 phi  1.0059 mass 15.375 rawFactor 0.0178 (1 - raw/pt = 0.0179) hadronFlavour 5 UParTB -1.0000 PNetB -1.0000 UParTReg -1.0000 PNetReg 1.1348 genJetIdx 0 nConst 5
   1 pt  78.8125 (full  78.7905; slimmedJetsPuppi[1]  78.7905) eta -1.5750 phi -2.0825 mass  8.234 rawFactor 0.1162 (1 - raw/pt = 0.1160) hadronFlavour 5 UParTB 0.4951 PNetB 0.2583 UParTReg 1.1533 PNetReg 1.1260 genJetIdx 1 nConst 14
   2 pt  23.3750 (full  23.3792; slimmedJetsPuppi[2]  23.3792) eta  1.1646 phi  2.4385 mass  5.391 rawFactor 0.1074 (1 - raw/pt = 0.1071) hadronFlavour 0 UParTB 0.0087 PNetB 0.0118 UParTReg 0.7183 PNetReg 0.8140 genJetIdx 2 nConst 9
   3 pt  17.1875 (full  17.1859; slimmedJetsPuppi[3]  17.1859) eta -2.6641 phi -1.5872 mass  2.211 rawFactor 0.5703 (1 - raw/pt = 0.5667) hadronFlavour 0 UParTB -1.0000 PNetB -1.0000 UParTReg -1.0000 PNetReg 1.5273 genJetIdx -1 nConst 3
   4 pt  16.6719 (full  16.6775; slimmedJetsPuppi[4]  16.6775) eta -2.7104 phi  2.9937 mass  1.659 rawFactor 0.5703 (1 - raw/pt = 0.5667) hadronFlavour 0 UParTB -1.0000 PNetB -1.0000 UParTReg -1.0000 PNetReg 1.8066 genJetIdx -1 nConst 2
   dropped: slimmedJetsPuppi[5] pt 13.760 eta -2.025 phi -1.998 hadronFlavour 0
   dropped: slimmedJetsPuppi[6] pt 10.277 eta 0.644 phi -0.323 hadronFlavour 0
   dropped: slimmedJetsPuppi[7] pt 10.266 eta 1.829 phi 1.730 hadronFlavour 0
   dropped: slimmedJetsPuppi[8] pt 10.032 eta 4.835 phi 0.350 hadronFlavour 0
   CorrT1METJet: 4 (the PUPPI jets below 15 GeV kept as raw pT for the Type-1 MET): 11.01 at eta -2.02, 9.51 at eta 0.64, 8.73 at eta 1.83, 5.95 at eta 4.84
   GenJet: 6 of the 27 slimmedGenJets (pt from 11.36): 115.94 (5), 79.82 (5), 13.76 (0), 13.33 (0), 12.40 (0), 11.36 (0)
   GenPart: 20 of the 114 prunedGenParticles:
      0 pdgId      -2 status  21 pt     0.000 eta 22784.000 phi  0.000 mother  -1 flags 10625
      1 pdgId       2 status  21 pt     0.000 eta -25408.000 phi  0.000 mother  -1 flags 10625
      2 pdgId      -5 status  23 pt   113.250 eta   -3.750 phi  0.990 mother   0 flags 4481
      3 pdgId       5 status  23 pt   113.250 eta   -1.438 phi -2.148 mother   0 flags 4481
      4 pdgId       5 status  71 pt    91.750 eta   -1.570 phi -2.086 mother   3 flags 8449
      5 pdgId      21 status  71 pt    15.375 eta   -1.578 phi -2.148 mother  -1 flags 8193
      6 pdgId    -521 status   2 pt    94.250 eta   -1.566 phi -2.094 mother   4 flags 12291
      7 pdgId    -421 status   2 pt     2.047 eta   -2.781 phi  1.305 mother  -1 flags 12291
      8 pdgId     413 status   2 pt     1.887 eta   -3.023 phi  1.812 mother  -1 flags 12291
      9 pdgId      -5 status  71 pt   116.250 eta   -3.750 phi  1.012 mother   2 flags 8449
     10 pdgId     523 status   2 pt   114.250 eta   -3.750 phi  1.012 mother   9 flags 28675
     11 pdgId     -12 status   1 pt    37.500 eta   -1.590 phi -2.102 mother   6 flags 12352
     12 pdgId      11 status   1 pt     4.953 eta   -1.430 phi -2.211 mother   6 flags 12352
     13 pdgId     421 status   2 pt     1.785 eta   -3.023 phi  1.812 mother   8 flags 12354
     14 pdgId     521 status   2 pt   112.500 eta   -3.750 phi  1.012 mother  10 flags 12354
     15 pdgId     421 status   2 pt    34.000 eta   -1.562 phi -2.070 mother   6 flags 12354
     16 pdgId     111 status   2 pt    17.875 eta   -1.566 phi -2.086 mother   6 flags 28738
     17 pdgId    -423 status   2 pt    48.125 eta   -3.758 phi  1.004 mother  14 flags 28738
     18 pdgId      22 status   1 pt    17.750 eta   -1.566 phi -2.086 mother  16 flags 12352
     19 pdgId    -421 status   2 pt    42.375 eta   -3.766 phi  1.004 mother  17 flags 12354
   PuppiMET               pt  24.1399 (full  24.1399) phi -2.0791
   RawPuppiMET            pt  42.9542 (full  42.9542) phi -2.2334
   PFMET                  pt  42.4955 (full  42.4955) phi -2.7080
   RawPFMET               pt  60.7989 (full  60.7989) phi -2.4775
   GenMET                 pt  37.4688 (full  37.4565) phi -2.0977
   CaloMET                pt  66.3125 (full  66.3088) phi -2.4141
   TrkMET                 pt  43.3750 (full  43.3858) phi  1.1406
   DeepMETResponseTune    pt  32.3729 (full  32.3729) phi -2.8438
   DeepMETResolutionTune  pt  26.6228 (full  26.6228) phi  2.9956
   FiducialMET            pt  35.3580 (full  35.3580) phi -1.9250
   MiniAOD slimmedMETsPuppi   pt 24.1399 phi -2.0791, uncorrected 42.9542; genMET 37.4565
   MiniAOD slimmedMETs        pt 42.4955 phi -2.7082, uncorrected 60.7989; genMET 37.4565
   PuppiMET: significance 0.896, sumEt 376.25, unclustered up/down 23.56 / 24.72
   HLT: 733 bits, 29 true
     EphemeralPhysics EphemeralZeroBias EcalCalibration HcalCalibration HcalNZS Random Physics ZeroBias ZeroBias_Alignment ZeroBias_Beamspot DiPFJetAve40 DiPFJetAve60 DiPFJetAve80 AK8PFJet40 AK8PFJet60 AK8PFJet80 PFJet40 PFJet60 PFJet80 PFJet110 PFJetFwd40 PFJetFwd60 PFJetFwd80 AK8PFJetFwd40 AK8PFJetFwd60 AK8PFJetFwd80 L1ETMHadSeeds PPSRandom L1AlwaysTrue
   L1: 469 bits, 54 true
     AlwaysTrue BptxMinus BptxOR BptxPlus CICADA_VLoose DoubleEG2 DoubleEG2_BptxAND DoubleEG2er2p13 DoubleEG2er2p13_BptxAND DoubleEG3_BptxAND DoubleEG3er2p13_BptxAND DoubleEG4_BptxAND DoubleJet_70_35_DoubleJet35_Mass_Min500_ETMHF65 DoubleJet_70_35_DoubleJet35_Mass_Min550_ETMHF65 DoubleJet_70_35_DoubleJet35_Mass_Min600_ETMHF65 ETMHF70 ETMHF70_HTT60er HTT120er MinimumBiasHF0 MinimumBiasHF0_AND_BptxAND SingleEG5 SingleEG5_BptxAND SingleEG5er1p52 SingleJet10erHE SingleJet120 SingleJet120_FWD2p5 SingleJet120_FWD3p0 SingleJet12_BptxAND SingleJet12er1p3_BptxAND SingleJet12erHE SingleJet16_BptxAND SingleJet16er1p3_BptxAND SingleJet20_BptxAND SingleJet20er1p3_BptxAND SingleJet24_BptxAND SingleJet24er1p3_BptxAND SingleJet35 SingleJet35_FWD2p5 SingleJet35_FWD3p0 SingleJet35er1p3 SingleJet35er2p5 SingleJet60 SingleJet60_FWD2p5 SingleJet60er1p3to2p5 SingleJet8 SingleJet8_BptxAND SingleJet8er1p3 SingleJet8er1p3_BptxAND SingleJet8er2p13 SingleJet8erHE SingleJet90 SingleJet90_FWD2p5 ZeroBias ZeroBias_copy
   Flag: 27 bits, 26 true
     false: ecalLaserCorrFilter
   TrigObj id 1 pt 120.94 eta -3.762 phi 1.000 filterBits 30786325577728 l1pt 122.5 l2pt 120.9; nearest Jet 0 at dR 0.010
   TrigObj id 1 pt 83.75 eta -1.569 phi -2.078 filterBits 21990232555520 l1pt 93.5 l2pt 83.8; nearest Jet 1 at dR 0.008
   TrigObj id 1 pt 42.34 eta 0.443 phi -2.835 filterBits 4398046511104 l1pt 28.0 l2pt 42.3; nearest Jet 2 at dR 1.241
   Pileup nPU 64 nTrueInt 64.0 sumEOOT 746 sumLOOT 185; PV npvs 50 npvsGood 48 z 3.1140; OtherPV z 2.562 2.250 -1.832
   Rho: fixedGridRhoAll 37.673, fixedGridRhoFastjetAll 39.565, fixedGridRhoFastjetCentral 39.886, fixedGridRhoFastjetCentralCalo 17.101, fixedGridRhoFastjetCentralChargedPileUp 30.436, fixedGridRhoFastjetCentralNeutral 6.404
   Electron: 12.50 at eta -1.565 (cutBased 0), 6.30 at eta 0.395 (cutBased 0); Tau: 23.06 at eta 0.698 (mode 1); Muon 0, Photon 0, FatJet 0, PFCand 0, SV 1, LowPtElectron 1, SoftActivityJet 6

== ledger_29_NanoAOD: MiniAOD -> NanoAOD of the event 1:1:1, collection by collection

-- 1. Energy: the count and the scalar sum of pT [GeV]
                            MiniAOD                          n    sum pT   NanoAOD              n    sum pT     kept
   AK4 PUPPI jets           slimmedJetsPuppi                 9    307.11   Jet                  5    262.80    85.6%
   AK4 CHS jets             slimmedJets                      9    346.99   -                    0      0.00     0.0%
   AK8 PUPPI jets           slimmedJetsAK8                   2    232.29   FatJet               0      0.00     0.0%
   generator jets           slimmedGenJets                  27    345.32   GenJet               6    246.60    71.4%
   generator particles      prunedGenParticles             114   2362.52   GenPart             20    979.17    41.4%
   stable generator         packedGenParticles             605    518.79   -                    0      0.00     0.0%
   PF candidates            packedPFCandidates            2667   2893.40   PFCand               0      0.00     0.0%
   electrons                slimmedElectrons                 3     22.73   Electron             2     18.80    82.7%
   muons                    slimmedMuons                     4      4.66   Muon                 0      0.00     0.0%
   taus                     slimmedTaus                      2     79.19   Tau                  1     23.06    29.1%
   photons                  slimmedPhotons                   0      0.00   Photon               0      0.00     0.0%
   primary vertices         offlineSlimmedPrimaryVertices    50         -   PV, OtherPV          4         -        -
   secondary vertices       slimmedSecondaryVertices         3     42.44   SV                   1      2.50         
   MET (Type-1)             slimmedMETsPuppi                 1   24.1399   PuppiMET             1   24.1399
   MET (Type-1)             slimmedMETs                      1   42.4955   PFMET                1   42.4955

-- 2. Found: the numbers of the event
   2055 branches in 68 tables; 5413 bytes of numbers before compression; float branches 548, of them 432 rounded by the configuration
## ledger branches=2055 tables=68 payload=5413 jets=5
```

```
  pages: tables, precision, event
```

### 4.3 The parameters (`params_29_NanoAOD.txt`, the cfg and the release)

| module or file | parameter | value |
|---|---|---|
| `finalJetsPuppi` | `src`, `cut` | `updatedJetsPuppiWithUserData`, `pt > 15` |
| `jetPuppiTable` | `name`, `src`, `cut`, variables | `Jet`, `linkedObjects:jets`, empty, 65 (+3 of `jetMCTable`) |
| `jetPuppiCorrFactorsNano` (`jetsAK4_Puppi_cff.py` lines 12-23) | `levels`, `payload` | L1FastJet L2Relative L3Absolute L2L3Residual, AK4PFPuppi |
| `jetTable` (`jetsAK4_CHS_cff.py` line 72) | in the schedule | no |
| `corrT1METJetPuppiTable` | `src`, `cut` | `updatedJetsPuppiWithUserData`, `pt<15 && abs(eta)<9.9` |
| `genJetTable` | `src`, `cut` | `slimmedGenJets`, `pt > 10` |
| `finalGenParticles` | `select` | 13 rules, `drop *` first (in `params_29_NanoAOD.txt`) |
| `puppiMetTable` | `src`, `singleton` | `slimmedMETsPuppi`, True |
| `l1bits` | `src` | `gtStage2Digis` |
| the precision | Jet `pt`, `mass` / `eta`, `phi` / `rawFactor` / UParT scores / regressions | 10 / 12 / 6 / 12 / 10 bits |
| the precision | MET `pt` | -1 (full) |
| `MiniFloatConverter::reduceMantissaToNbitsRounding` | `DataFormats/Math/interface/libminifloat.h` line 88; called in `DataFormats/NanoAOD/interface/FlatTable.h` line 28 | rounding to the nearest |
| `UnifiedParticleTransformerAK4TagInfoProducer.cc` | `max_jet_eta` | 2.5 (lines 175, 231) |
| the job | table producers defined / run | 107 / 76 |

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 29.2 | `nano_29_NanoAOD_tables_run1_event1.png` | the 20 tables with most bytes in our event |
| 29.3 | `nano_29_NanoAOD_precision_run1_event1.png` | the largest relative change of every float branch, by precision |
| 29.4 | `nano_29_NanoAOD_event_run1_event1.png` | the jets of NanoAOD, the dropped PUPPI jets, generator jets, trigger objects, electrons, MET |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 29.5 come from the NANO job of this chapter: the cmsDriver.py command of section 1,
rerun for this section on `test/24_JEC/out/step8_MINIAOD_24_JEC.root` in a scratch directory, and the file
`step9_NANO_29_NanoAOD.root` read with PyROOT (`readnano.py`; the `uint8` branches such as `PV_npvs` must be read with
`GetLeaf(...).GetValue()`: through `getattr` PyROOT returns them as characters, `'2'` for 50). The rest comes from the
configurations and listings below.

The configurations compared (no cmsRun job of Phase-2; `process.dumpPython()` of every module, ES producer and PSet,
3691 objects in Phase-2 and 3667 in 2025, compared label by label: 3246 SAME, 405 DIFF, 40 only in Phase-2, 16 only in
2025; the NANO part is `process.nanoAOD_step.moduleNames()`, tasks included):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename p2_recopatnano_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename r3_recopatnano_cfg.py --no_exec
python3 dumpmods.py p2_recopatnano_cfg.py p2mods ; python3 dumpmods.py r3_recopatnano_cfg.py r3mods ; python3 compare.py
python3 nanomods2.py p2_recopatnano_cfg.py p2_nano_step.txt      # nanoAOD_step.moduleNames(), NANOAODSIMoutput commands
python3 nanomods2.py r3_recopatnano_cfg.py r3_nano_step.txt
python3 eramods.py 0 ; python3 eramods.py 1                       # Modifier._isChosen() in Phase2C17I13M9 / Run3_2025
cmsDriver.py step2 -s DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:@relvalRun4 \
  --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 \
  --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root \
  --python_filename p2_digitrigger_cfg.py --no_exec                # the DigiTrigger step of Run4D110 (relval_steps.py 4728)
python3 digitrig_check.py p2_digitrigger_cfg.py                   # process name, schedule, uGT, menu ES sources
ls R/HLTrigger/Configuration/python/HLT_75e33/{modules,paths}     # 722 module and 56 path names of the Phase-2 menu
python3 trigobjmatch.py                                           # fnmatch of the TrigObj patterns against those names
runTheMatrix.py -w upgrade -n > rtm_upgrade.txt                    # the upgrade workflows of the release
conddb list 150X_mcRun4_realistic_v1 ; conddb list 150X_mcRun3_2025_realistic_v1      # grep L1TUtmTriggerMenuRcd
conddb list L1Menu_Collisions2023_v1_2_0_xml ; conddb list L1Menu_Collisions2025_v1_0_0_xml
cmsDriver.py step9 --filein file:.../step8_MINIAOD_24_JEC.root --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM \
  --fileout file:step9_NANO_29_NanoAOD.root ; python3 readnano.py
```

`nanomods2.py` loads a configuration and writes `process.nanoAOD_step.moduleNames()`; `eramods.py` builds a
`cms.Process` with the era and prints `_isChosen()` of the modifiers named in the NANO files; `digitrig_check.py` loads
the trigger configuration and prints the process name, the scheduled paths by prefix, the ES sources and producers
whose label or type names a menu, the `GlobalTag.toGet` records, and whether `simGtStage2Digis` and `gtStage2Raw` are
scheduled; `trigobjmatch.py` imports `triggerObjectTable` from `triggerObjects_cff.py` and matches (`fnmatch`) every
`filter('...')`, `coll('...')` and `path('...')` pattern of each selection and of each quality bit against the module and
path names of `HLT_75e33`.

The workflows of the release:

```
R/Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py
  3171-3177 'Run4D110': Geom ExtendedRun4D110, HLTmenu @relvalRun4, GT auto:phase2_realistic_T33, Era Phase2C17I13M9,
            ScenToRun ['GenSimHLBeamSpot','DigiTrigger','RecoGlobal','HARVESTGlobal','ALCAPhase2']
  3237-3240 the Run4 PU keys: ['GenSimHLBeamSpot','DigiTriggerPU','RecoGlobalPU','HARVESTGlobalPU']
  2974-2981 '2025': GT auto:phase1_2025_realistic, HLTmenu @relval2025, Era Run3_2025,
            ScenToRun ['GenSim','Digi','RecoNano','HARVESTNano','ALCA']
R/Configuration/PyReleaseValidation/python/relval_steps.py
  4728      DigiTrigger: -s DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:%s
  4770-4776 RecoGlobal: -s RAW2DIGI,RECO,RECOSIM,PAT,VALIDATION:@phase2Validation+@miniAODValidation,DQM:@phase2+@miniAODDQM
            --datatier GEN-SIM-RECO,MINIAODSIM,DQMIO
  4872-4879 Nano: -s NANO,DQM:@nanoAODDQM (input step3_inMINIAODSIM.root)
  4881-4887 RecoNano: -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO,VALIDATION:...,DQM:...+@nanoAODDQM
R/Configuration/PyReleaseValidation/python/relval_upgrade.py
  62-67     ProdLike: a MiniAOD step behind every Reco step, a Nano step only "if 'RecoNano' in stepWoFakeHLT"
runTheMatrix.py -w upgrade -n: 79160 workflows with "_Run4D", none with "Nano"; 2913 with "_2025", 2767 with "Nano"
  29634.0  TTbar_14TeV_TuneCP5_Run4D110_GenSimHLBeamSpot14+DigiTrigger_Run4D110+RecoGlobal_Run4D110
           +HARVESTGlobal_Run4D110+ALCAPhase2_Run4D110
  29634.21 ..._GenSimHLBeamSpot14_ProdLike+DigiTrigger_ProdLike_Run4D110+RecoGlobal_ProdLike_Run4D110+MiniAOD_ProdLike_Run4D110
  29834.0  TTbar_14TeV_TuneCP5_Run4D110PU_...+RecoGlobalPU_Run4D110PU+HARVESTGlobalPU_Run4D110PU
  16834.0  TTbar_14TeV_TuneCP5_2025_GenSim+Digi_2025+RecoNano_2025+HARVESTNano_2025+ALCA_2025
  16834.21 ...+Digi_ProdLike_2025+RecoNano_ProdLike_2025+MiniAOD_ProdLike_2025+Nano_ProdLike_2025
```

The eras and the NANO modules:

```
R/Configuration/Eras/python/Era_Phase2_cff.py 23-24: Phase2 = cms.ModifierChain(Run3_noMkFit.copyAndExclude([phase1Pixel,
  trackingPhase1,seedingDeepCore,displacedRegionalTracking,ctpps_2022,dd4hep]), phase2_common, phase2_tracker, ...)
_isChosen()  Phase2C17I13M9: run3_common True, run3_muon True, run3_nanoAOD_pre142X False, run2_nanoAOD_106Xv2 False,
                             run3_jme_Winter22runsBCDEprompt False, phase2_common True, stage2L1Trigger True, phase2_trigger True
             Run3_2025:      run3_common True, run3_muon True, run3_nanoAOD_pre142X False, run2_nanoAOD_106Xv2 False,
                             run3_jme_Winter22runsBCDEprompt False, phase2_common False
grep -rni phase R/PhysicsTools/NanoAOD/python: no match; run3_common is used in nano_cff.py and nano_eras_cff.py
nanoAOD_step.moduleNames(): 170 labels in each configuration, the same list; all 170 SAME in the dump comparison
  (among them finalJetsPuppi "pt > 15", jetPuppiCorrFactorsNano, updatedJetsPuppi, jetPuppiTable with 65 variables,
   jetMCTable with 3, puppiMetTable, pfmetTable, rawPuppiMetTable, genJetTable, vertexTable, puTable, rhoTable,
   unpackedPatTrigger, triggerObjectTable, l1bits)
NANOAODSIMEventContent SAME: drop *, keep nanoaodFlatTable_*Table_*_*, keep edmTriggerResults_*_*_*,
  keep String_*_genModel_*, keep nanoaodMergeableCounterTable_*Table_*_*, keep nanoaodUniqueString_nanoMetadata_*_*
MINIAODSIMEventContent DIFF: Phase-2 adds keep *_slimmedElectronsHGC_*_*, *_slimmedPhotonsHGC_*_*,
  *_offlineSlimmedPrimaryVertices4D_*_*; 2025 only: L1CaloRegions_caloLayer1Digis_*_*, *_caloLayer1Digis_CICADAScore_*;
  both keep *_gtStage2Digis__* and *_caloStage2Digis_Jet_* (no product of the Phase-2 global trigger)
the 170 Phase-2 NANO dumps: no "HGC", no "PrimaryVertices4D" (the only "4D" is in "AK4DiscriminatorsJetTags")
unsortedOfflinePrimaryVertices DIFF: TkFilterParameters.maxEta 4.0 vs 2.4; both vertexCollections of Phase-2 have
  vertexTimeParameters = cms.PSet(algorithm = cms.string('fromTracksPID'))
vertexTable SAME (pvSrc offlineSlimmedPrimaryVertices); fixedGridRhoFastjetCentralChargedPileUp SAME (maxRapidity 2.5,
  pfCandidatesTag pfPileUpAllChargedParticles); pileupJetIdPuppi SAME (4 eta bins 0-2.5, 2.5-2.75, 2.75-3.0, 3.0-5.0,
  pileupJetId_133X_Winter24_*_puppiV18_BDT.weights.xml.gz)
b taggers SAME: pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags max_jet_eta 2.5;
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags min_jet_eta 0, max_jet_eta 2.5;
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags min_jet_eta 2.5, max_jet_eta 5.0;
  model_path RecoBTag/Combined/data/UParTAK4/PUPPI/V01/modelfile/model.onnx,
  RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/{Central,Forward}/modelfile/model.onnx
no module of type PatJetIDValueMapProducer in either dump (grep of p2mods/ and r3mods/)
```

The trigger:

```
p2_digitrigger_cfg.py: process name HLT; 103 scheduled entries: 41 paths p* (Phase-2 GT algorithms, default menu
  step1_2024, R/Configuration/Applications/python/ConfigBuilder.py 1591-1601), 32 HLT_, 16 L1T_, 4 MC_, plus
  digitisation_step, L1TrackTrigger_step, L1simulation_step, Phase2L1GTProducer, Phase2L1GTAlgoBlockProducer, ...
  simGtStage2Digis (L1TGlobalProducer) in L1simulation_step; gtStage2Raw in digi2raw_step
  no ES source or producer of an L1 menu; GlobalTag.toGet: tracker records only -> the uGT menu is the
  L1TUtmTriggerMenuRcd payload of the global tag
  p* names beginning with HLT, Flag or L1 or containing Scouting: none
L1TUtmTriggerMenuRcd  150X_mcRun4_realistic_v1      L1Menu_Collisions2023_v1_2_0_xml  IOV 1, inserted 2023-06-13 14:12:00, f8bd8e76...
                      150X_mcRun3_2025_realistic_v1 L1Menu_Collisions2025_v1_0_0_xml  IOV 1, inserted 2025-03-31 16:12:24, 827616be...
R/HLTrigger/Configuration/python/HLT_75e33_cff.py 353-421 (schedule): jets, HT, MET:
  HLT_AK4PFPuppiJet520 (modules/hltSingleAK4PFPuppiJet520_cfi.py: HLT1PFJet, MaxEta 5.0 line 4, MinPt 520.0 line 10)
  HLT_PFPuppiHT1070 (modules/hltPFPuppiHT1070_cfi.py: HLTHtMhtFilter, minHt 1070.0)
  HLT_PFPuppiMETTypeOne140_PFPuppiMHT140
  6 b-tag paths HLT_..._2p4 (modules/hltPFPuppiJetForBtagSelectorEta2p4_cfi.py: HLT1PFJet, MinEta -2.4, MaxEta 2.4, MinPt 30)
  L1T_SinglePFPuppiJet230off = HLTBeginSequence + l1tSinglePFPuppiJet230off (L1TJetFilter on
  l1tPhase1JetCalibrator9x9trimmed, MinPt 230) + HLTEndSequence; HLT_AK4PFPuppiJet520 is seeded by
  hltL1SeedsForPuppiJetFilter (PathStatusFilter 'pSinglePuppiJet230')
trigobjmatch.txt (all selections have skipObjectsNotPassingQualityBits = True):
  Jet      46 bits, 0 with a Phase-2 name     FatJet  7 bits, 1 (coll('hltAK8PFJetsCorrected'))
  MET      0 bits, sel coll('hltPFMETProducer'): no Phase-2 name     HT 6 bits, 0     MHT 2 bits, 0
  Electron 20 bits, 0    Photon 21 bits, 0    Muon 14 bits, 1    Tau 31 bits, 7    BoostedTau 3 bits, 0
R/PhysicsTools/NanoAOD/plugins/TriggerObjectTableProducer.cc 155: an object is kept only if
  "sel.skipObjectsNotPassingQualityBits ? (selected_bits[sel.id][&obj] != 0) : true"
```

Our event in the NANO file (`readnano.py`, event 1:1:1):

```
2055 branches; 68 Jet_ (no jetId); 733 HLT_ (29 fired), 469 L1_ (54 fired), 27 Flag_
fired: HLT_PFJet40/60/80/110, HLT_PFJetFwd40/60/80, HLT_DiPFJetAve40/60/80, HLT_AK8PFJet40/60/80, HLT_AK8PFJetFwd40/60/80, ...
jet  pt      eta     rawFactor raw    UParTB  UParTReg       PNetReg        gen     nC ch ne  puIdDisc
0    126.750 -3.7534 0.017822  124.49 -1      -1             1.13477 141.27 115.94   5  0  5  0.644  (neEmEF 0, hfHEF 1.0)
1     78.813 -1.5750 0.116211   69.65  0.49506 1.15332 80.33 1.12598  78.43  79.82  14  7  7  0.679  (chHEF 0.530, neHEF 0,
                                                                                                  neEmEF 0.292)
2     23.375  1.1646 0.107422   20.86  0.00867 0.71826 14.99 0.81396  16.98  13.76   9  7  2 -0.335
3     17.188 -2.6641 0.570312    7.39 -1      -1             1.52734  11.28  none    3  2  1 -0.187
4     16.672 -2.7104 0.570312    7.16 -1      -1             1.80664  12.94  none    2  1  1 -0.526
TrigObj (id 1 = jet): 120.94 GeV eta -3.762 bits 42,43,44; 83.75 GeV eta -1.569 bits 42,44; 42.34 GeV eta 0.443 bit 42
PV_npvs 50, PV_npvsGood 48, nOtherPV 3, Pileup_nPU 64, Pileup_nTrueInt 64.0
Rho_fixedGridRhoFastjetAll 39.565, Rho_fixedGridRhoFastjetCentralChargedPileUp 30.436
PV_ branches: chi2 ndof npvs npvsGood score sumpt2 sumpx sumpy x y z (no time); OtherPV_: score z
```

The claims of section 29.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its global tag: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5);
  `autoCond['phase2_realistic_T33'][0]` = `150X_mcRun4_realistic_v1`, `autoCond['phase1_2025_realistic']` =
  `150X_mcRun3_2025_realistic_v1`.
- No Phase-2 NANO in the workflows: `R/Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py` lines
  3171-3177 (`Run4D110`), 2974-2981 (`2025`); `R/Configuration/PyReleaseValidation/python/relval_steps.py` lines
  4770-4776 (`RecoGlobal`), 4881-4887 (`RecoNano`); `R/Configuration/PyReleaseValidation/python/relval_upgrade.py` lines
  62-67; the counts and the workflows 29634.21 / 16834.21: `runTheMatrix.py -w upgrade -n` (table above).
- The Phase-2 era built on Run 3: `R/Configuration/Eras/python/Era_Phase2_cff.py` line 23 (quoted in the text);
  `run3_common` on in both: `eramods.py`; used by `R/PhysicsTools/NanoAOD/python/nano_cff.py` and `nano_eras_cff.py`;
  no "phase" in `R/PhysicsTools/NanoAOD/python` (`grep -rni`, the only Phase-2 search of a package subtree).
- 170 modules identical, event content identical, the same Jet table (68 = 65 + 3 variables), the same mantissa bits:
  the comparison above; `R/PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` lines 46-49 (`finalJetsPuppi`, `pt > 15`),
  52-117 (`jetPuppiTable`), 108 (`rawFactor`, precision 6), 134 (`pt.precision=10`);
  `R/PhysicsTools/NanoAOD/python/common_cff.py` lines 40-49 (`eta` precision 12); the meaning of `precision` (mantissa
  bits, rounded): `R/DataFormats/NanoAOD/interface/FlatTable.h` line 28 (`reduceMantissaToNbitsRounding`).
- What Phase-2 adds to MiniAOD and that NANO does not read it: `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py`
  lines 489-490 (comment quoted verbatim), 491-493 (`phase2_hgcal`, `slimmedEgammaHGCTask`);
  `R/PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py` lines 220-222 (`phase2_hgcal`, HGC e/gamma), 224-226
  (`phase2_timing`, `offlineSlimmedPrimaryVertices4D`); effective: the `MINIAODSIMEventContent` DIFF and the grep of the 170
  Phase-2 NANO dumps; NANO electrons and photons from `slimmedElectrons` / `slimmedPhotons`
  (`slimmedElectronsWithUserData`, `slimmedPhotonsWithUserData` in the dumps).
- The PV table: `R/PhysicsTools/NanoAOD/plugins/VertexTableProducer.cc` lines 114-118 (ndof, x, y, z, chi2), 123
  (`addColumnValue<uint8_t>("npvs", pvsIn->size(), ...)`), 124-125 (`npvsGood`), 126-127 (`score`), 153-156 (`sumpt2`,
  `sumpx`, `sumpy`), 158-159 (`OtherPV`: `size() > 4 ? 3 : size() - 1`), 166-167 (`OtherPV` z, score); no time column
  (also the `PV_` branches of our file). The vertex time of Phase-2: the `unsortedOfflinePrimaryVertices` DIFF above.
  "About 156": 50 / 64 x 200 = 156.25, stated as an assumption.
- The charged-pileup rho: `R/RecoJets/Configuration/python/RecoPFJets_cff.py` lines 20-23 (`maxRapidity = 2.5`); SAME in
  the dumps; `Rho_` doc strings `R/PhysicsTools/NanoAOD/python/globals_cff.py` lines 22-32. The Phase-2 vertices to
  |eta| 4: `R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py` lines 137-140 (chapter 24, 4.5).
- The trigger bits written by NANO: `R/PhysicsTools/NanoAOD/plugins/TriggerOutputBranches.cc` line 41 (the prefixes;
  lines 23-27 and 35-39 strip `_v<n>`); `l1bits`: `R/PhysicsTools/NanoAOD/python/triggerObjects_cff.py` lines 441-447
  (`L1TriggerResultsConverter`, `src = gtStage2Digis`); `TrigObj`: same file, Jet selection lines 189-243 (46 bits, lines 197-242; line 194
  `skipObjectsNotPassingQualityBits = cms.bool(True)`, bits 42-44 at lines 238-240), MET selection lines 262-268;
  `R/PhysicsTools/NanoAOD/plugins/TriggerObjectTableProducer.cc` line 155 (the skip). The bits and objects of our
  event: the table above (bits decoded from `TrigObj_filterBits`).
- The Phase-2 HLT menu: `R/Configuration/HLT/python/autoHLT.py` line 17 (`'relvalRun4' : '75e33'`);
  `R/HLTrigger/Configuration/python/HLT_75e33_cff.py` lines 353-421 (32 HLT_, 16 L1T_, 4 MC_ paths in the schedule, the
  same counts in the generated trigger job); the jet, HT and b-tag modules as listed above. No match of the 46 jet bits:
  `trigobjmatch.txt`. The Phase-2 HLT menu in general: chapter 14, section 14.5.
- The uGT in the Phase-2 trigger job: `R/L1Trigger/Configuration/python/SimL1Emulator_cff.py` lines 40-49
  (`SimL1EmulatorCoreTask` with `SimL1TGlobalTask`), 62 (`_phase2_siml1emulator = SimL1EmulatorTask.copy()`), 279
  (`phase2_trigger.toReplaceWith( SimL1EmulatorTask , _phase2_siml1emulator)`);
  `R/L1Trigger/L1TGlobal/python/simDigis_cff.py` line 36 (`stage2L1Trigger` -> `simGtStage2Digis`); `stage2L1Trigger`
  on in `Phase2C17I13M9`; effective: `simGtStage2Digis` in `L1simulation_step`, `gtStage2Raw` in `digi2raw_step`
  (`digitrig_check.txt`). The menus and dates: `conddb list` (table above); "Run-3 menu of 2023": the payload name.
- The P2GT paths: `R/L1Trigger/Configuration/python/Phase2GTMenus/SeedDefinitions/step1_2024/l1tGTMenu_hadr_metSeeds_cff.py`
  line 27 (`pSinglePuppiJet230 = cms.Path(SinglePuppiJet230)`); default menu `step1_2024`:
  `R/Configuration/Applications/python/ConfigBuilder.py` line 1597; 41 scheduled `p*` paths and none written by NANO:
  `digitrig_check.txt` and `TriggerOutputBranches.cc` line 41; the `L1T_` paths are HLT filters on Phase-2 L1 objects:
  `R/HLTrigger/Configuration/python/HLT_75e33/paths/L1T_SinglePFPuppiJet230off_cfi.py` and
  `modules/l1tSinglePFPuppiJet230off_cfi.py` (`L1TJetFilter`).
- No jet ID in NANO: `jetsAK4_Puppi_cff.py` lines 52-117, 134, 224-226 (no `jetId`; fractions lines 109-115 with
  precision 10, multiplicities lines 105-107 as `uint8`); the 68 `Jet_` branches of our file; the producer
  `R/PhysicsTools/NanoAOD/plugins/JetIDValueMap.cc` lines 2-7 (`PatJetIDValueMapProducer`), used by no module of either
  dump and by no file of `R/PhysicsTools/NanoAOD/python` (grep).
- The jet-ID functor: `R/PhysicsTools/SelectorUtils/interface/PFJetIDSelectionFunctor.h` lines 30-47 (`Version_t`),
  91-93 (default, comment quoted), 265-283 (multiplicities from `chargedMultiplicity()`, `neutralMultiplicity()`),
  382-387 (`etaB = 2.6` for the Run-3 versions), 396-399 (CHF, NCH up to etaB), 654-700 (the PUPPI regions <=2.6,
  2.6-2.7, 2.7-3.0, >3.0), 849-855 (cuts pushed for the Run-3 PUPPI versions), 892-906 (tight: CHF 0.01, NHF 0.99 for
  `RUN3...runs2022FGruns2023CD`, NEF 0.9, NCH 0, nConstituents 1), 1007-1012 (NHF_TR 0.9, NEF_TR 0.99, NHF_EC 0.99,
  NEF_FW 0.4, nNeutrals_FW_L 1). Our jets passing: the values of the table above against these cuts. HGCAL replacing
  the endcap calorimeters, tracks in HF: chapter 24, section 24.5.
- The pileup jet ID: `jetsAK4_Puppi_cff.py` line 100 (doc quoted); `R/RecoJets/JetProducers/python/PileupJetIDParams_cfi.py`
  lines 108-124 (inputs with `nvtx`), 125-128 (Eta3To5 without `beta`, `jetRchg`, `nCharged`), 170-181 (the four
  133X Winter24 puppiV18 trainings); `R/RecoJets/JetProducers/python/PileupJetID_cfi.py` lines 59-66
  (`pileupJetIdPuppi`); `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` lines 421-422 (stored as userFloat
  of `patJetsPuppi`); `pileupJetIdPuppi` SAME (eta bins from the dump).
- The b-tag and regression variables: `jetsAK4_Puppi_cff.py` lines 72-99 (the `>0?...:-1` guards; raw scores without it
  at lines 87, 90-93), 76 and 78-80 (`abs(eta())<2.5`); `R/RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc`
  lines 175 (`desc.add<double>("max_jet_eta", 2.5)`), 231-233 (`features.is_filled = false`);
  `R/RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py` lines 26-40 (PUPPI central 0-2.5, forward 2.5-5.0);
  SAME in the dumps with the model files above. Regressed pT: raw x factor from the table above. Tracks to |eta| 4 and
  the track-HF links: chapter 24, section 24.5. The Phase-2 HLT b-tag jet selection: `HLT_75e33/modules/hltPFPuppiJetForBtagSelectorEta2p4_cfi.py`.

Not verified, and not claimed: how UParT, ParticleNet and the PUPPI pileup jet ID were trained, and on which pileup
(only the file names and doc strings are read: `UParTAK4/PUPPI/V01`, "133X Winter24 PuppiV18"); what any of them, or the
jet-ID cuts, would give on a Phase-2 jet (no Phase-2 job: the text says "would"/"could"); what the Run-3 uGT emulation
would decide on Phase-2 trigger primitives, and whether `gtStage2Digis` would be filled in a Phase-2 MiniAOD (only the
configuration is read: emulator scheduled, packer scheduled, unpacker in `RawToDigi`, `keep *_gtStage2Digis__*` in both
MiniAOD contents); which Phase-2 HLT or P2GT paths our event would fire (only thresholds are compared with our jets in
the reasoning, not in the text); that the number of vertices grows in proportion to the collisions (stated as an
assumption for "about 156"); the jet-ID recipes that analyses apply outside the release (not in
`$CMSSW_RELEASE_BASE/src`); the detector reasons for the borders 2.6, 2.7, 2.75 and 3.0 (the text says only that they are
cut in regions made for Run 3: the names of the versions and trainings); `Pileup_pudensity` (2 for our event), which
counts generated pileup collisions within 0.1 cm of the vertex (`R/PhysicsTools/NanoAOD/plugins/NPUTablesProducer.cc`
line 63) under the doc "PU vertices / mm" (line 97), noticed but not used.

The per-module dumps (`p2mods/`, `r3mods/`, `compare.txt`), the configurations and the helper scripts named above
(`nanomods2.py`, `eramods.py`, `digitrig_check.py`, `trigobjmatch.py`, `readnano.py`, and their outputs
`p2_nano_step.txt`, `r3_nano_step.txt`, `eramods.txt`, `digitrig_check.txt`, `trigobjmatch.txt`, `rtm_upgrade.txt`,
`gt_p2.txt`, `gt_r3.txt`, `l1menu_tags.txt`, `event_numbers.txt`) were made in a scratch directory and are not kept.
