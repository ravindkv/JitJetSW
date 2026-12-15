# [E+-] Chapter 24, JEC: technical companion

The technical companion of `doc/chapter/chapter_24_JEC.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6). `conddb` needs the
same environment (its output carries colour codes: the scripts strip them).

What is new here and explained here: the PAT job of the book (step8: `-s PAT`, `--datatier MINIAODSIM`,
`--eventcontent MINIAODSIM`, and a customisation that keeps the PAT jets before the MiniAOD cuts), the small job
`24_JEC/jecPayloads_24_JEC_cfg.py` (`JetCorrectorDBReader`: the payloads of the global tag to text), and the scripts
`24_JEC/jec_24_JEC.py` and `24_JEC/jecPages_24_JEC.py`. Explained elsewhere and only pointed to: `--era`, `--conditions`,
`--geometry` in `chapter_08_PU.md`; `--filein`, `--fileout`, `-n -1`, `--python_filename`, `--no_exec`,
`--customise_commands` in the earlier companions (`chapter_08_PU.md`, `chapter_13_FED.md`, `chapter_15_CaloHit.md`); the
RECO job (step7) that made the input, and the FWLite helpers `common/recoCommon.py`, `common/recoParams.py`,
`common/recoDisplay.py`, in `chapter_15_CaloHit.md`; the jets, their areas and $\rho$ in `chapter_23_RecoJet.md`; CHS
and PUPPI in `chapter_22_PUMit.md`.

One sample, the mixed event. The MiniAOD file was made on 12 December 2026 (log `out/step8_MINIAOD_24_JEC.log`,
10:43:35 to 10:44:12). It is the input of chapters 25 to 29: do not rerun the job (`REUSE=0`) without rerunning them.

## Overview

```mermaid
flowchart LR
  in["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>ak4PFJetsCHS (127), ak4PFJetsPuppi (11),<br/>fixedGridRho*, offlinePrimaryVertices, ak4GenJetsNoNu"] --> drv
  drv["cmsDriver.py step8 -s PAT<br/>MINIAODSIM + keep patJets, patJetsPuppi"] --> cfg["24_JEC/step8_MINIAOD_24_JEC_cfg.py"]
  cfg --> run["cmsRun: patJetCorrFactors(Puppi), patJets(Puppi),<br/>selectedPatJets(Puppi), slimmedJets(Puppi), ..."]
  gt["global tag 150X_mcRun3_2025_realistic_v1<br/>JetCorrectionsRecord AK4PFchs, AK4PFPuppi"] --> run
  run --> out["out/step8_MINIAOD_24_JEC.root<br/>(the MiniAOD file of the book)"]
  gt --> pay["jecPayloads_24_JEC_cfg.py<br/>JetCorrectorDBReader"] --> payt["jec_24_JEC_&lt;level&gt;_&lt;label&gt;.txt"]
  gt --> cdb["conddb list"] --> gtt["gt_24_JEC.txt"]
  cfg --> par["common/recoParams.py"] --> part["params_24_JEC.txt"]
  out --> ana["24_JEC/jec_24_JEC.py (FWLite)"]
  in --> ana
  payt --> ana --> anat["jec_24_JEC.txt, ledger_24_JEC.txt,<br/>jets_24_JEC.txt"]
  anat --> pages["24_JEC/jecPages_24_JEC.py"] --> pdf["jec_24_JEC.pdf + 5 PNG pages"]
  out --> next["chapters 25-29"]
```

One `cmsDriver.py` command writes the configuration of the PAT job and one `cmsRun` job runs it on the RECO file of
chapter 15. A second, small `cmsRun` job writes the payloads of the global tag to text, `conddb` lists the tags behind
them, `recoParams.py` prints the effective parameters of the PAT modules, and two scripts compute the numbers
(`jec_24_JEC.py`: the PAT factors against the payloads evaluated by hand) and draw the pages (`jecPages_24_JEC.py`).

### How to run

    ./24_JEC/run_24_JEC.sh            # the chapter: the PAT job (kept if it exists), the payloads, the analysis

`run_24_JEC.sh` takes `YEAR=2025` (and from it `CONDITIONS`, `ERA`), `GEOMETRY`, `EVENT=1:1:1`, `PU=60`,
`BUNCHES=-12,3` and `PTHATMIN` (the last three only in the labels of the pages) from `common/jitjet_common.sh`; its own
variable is `REUSE=1` (keep an existing MiniAOD file; `REUSE=0` runs the PAT job again, under a minute); the common ones
are `RUN=0` (only write the configuration) and `ANALYZE=0` (skip the analysis). `conddb` needs the conditions database:
if it is not reachable, `gt_24_JEC.txt` holds a note instead of the tags.

### The cmsDriver.py command

Copied from the header of the generated configuration (`$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
cd $J/test/24_JEC/out
cmsDriver.py step8 --filein file:$J/test/15_CaloHit/out/step7_RECO_15_CaloHit.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s PAT \
  --datatier MINIAODSIM --eventcontent MINIAODSIM --fileout file:step8_MINIAOD_24_JEC.root \
  --customise_commands "process.MINIAODSIMoutput.outputCommands.extend(['keep *_patJets_*_PAT', 'keep *_patJetsPuppi_*_PAT'])" \
  --python_filename $J/test/24_JEC/step8_MINIAOD_24_JEC_cfg.py --no_exec
```

| argument | what it does |
|---|---|
| `-s PAT` | NEW: the step `PAT` of `Configuration/StandardSequences/python/PAT_cff.py`: the PAT objects and the MiniAOD collections (the process is called `PAT`). It is the PAT part of step 3 of the 2025 RelVals (`upgradeStepDict['RecoNano']` in `Configuration/PyReleaseValidation/python/relval_steps.py`), which runs `RECO` and `PAT` in one job; the book splits it, the RECO part ran in chapter 15. |
| `--datatier MINIAODSIM` | NEW: the data tier written in the output file. |
| `--eventcontent MINIAODSIM` | NEW: the output module `MINIAODSIMoutput` with the keep list of MiniAOD (`PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py`): `slimmedJets`, `slimmedJetsPuppi`, `packedPFCandidates`, ... and none of the RECO collections (no `offlinePrimaryVertices`). |
| `--customise_commands "...extend([...patJets..., ...patJetsPuppi...])"` | NEW in its content: the PAT jets before the cuts of MiniAOD (`patJets`: all 127 CHS jets, `patJetsPuppi`: all 11 PUPPI jets, with their factors) are kept too, for the ledger. |
| every other argument | as in `chapter_15_CaloHit.md` (step7) and `chapter_08_PU.md`. |

### The cmsRun jobs

```bash
cd $J/test/24_JEC/out
cmsRun ../step8_MINIAOD_24_JEC_cfg.py > step8_MINIAOD_24_JEC.log 2>&1
cmsRun ../jecPayloads_24_JEC_cfg.py gt=auto:phase1_2025_realistic prefix=jec_24_JEC labels=AK4PFchs,AK4PFPuppi \
  > jecPayloads_24_JEC.log 2>&1
```

`jecPayloads_24_JEC_cfg.py` is an `EmptySource` job (run 1, one event) with the `GlobalTag` of `gt` and one
`JetCorrectorDBReader` per label (`payloadName`, `globalTag` = the file prefix, `printScreen=False`,
`createTextFile=True`). It writes `jec_24_JEC_<level>_<label>.txt` for the levels `L1FastJet`, `L1RC` (AK4PFchs only),
`L2Relative`, `L3Absolute`, `L2L3Residual` and `Uncertainty`; its log prints other file names (Step 1, yellow 3).

### The analysis of the chapter: the numbers, the display and the ledger (B4)

```bash
cd $J/test/24_JEC/out
python3 ../../common/recoParams.py ../step8_MINIAOD_24_JEC_cfg.py patJetCorrFactors patJetCorrFactorsPuppi patJets \
  patJetsPuppi selectedPatJets selectedPatJetsPuppi slimmedJets slimmedJetsPuppi \
  patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour > params_24_JEC.txt
python3 ../jec_24_JEC.py step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root $PWD/jec_24_JEC \
  ledger_24_JEC.txt > jec_24_JEC.txt
python3 ../jecPages_24_JEC.py jets_24_JEC.txt $PWD/jec_24_JEC jec_24_JEC.pdf "<label>" > jecpages_24_JEC.log
```

(Until 13 December 2026 `run_24_JEC.sh` asked `recoParams.py` for `updatedPatJetCorrFactorsTransientCorrectedSlimmedDeepFlavour`,
a label that is not in the configuration; the script now asks for `patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour`,
the module that corrects the slimmed CHS jets, and `params_24_JEC.txt` was remade with this command alone: only its last
block changed.)

- `jec_24_JEC.py` (FWLite) reads the PAT jets of the MiniAOD file and, from the RECO file, the RECO jets, the vertices
  (MiniAOD has no `offlinePrimaryVertices`), the generator jets and the HLT jets of chapter 14. It writes, in
  `jec_24_JEC.txt`: section 1, the PAT jets, their levels and the payload files, and the closure (the cumulative factors
  of PAT against `FactorizedJetCorrector` on the text payloads, for every jet); section 2, `L1FastJet` by hand for our
  two CHS jets and over all CHS jets; section 3, `L2Relative` of our two CHS jets; section 4, the PUPPI jets; section 5,
  the leading corrected jets with their generator jets, the `Uncertainty` level, the HLT jets. The cumulative factor of a
  level is `jecFactor(level)/jecFactor('Uncorrected')` (Step 1, yellow 2). It also writes `ledger_24_JEC.txt` and
  `jets_24_JEC.txt` (rho; every PAT jet with raw pT, eta, phi, area, the cumulative factors, the corrected pT and its
  generator jet; the generator jets; the HLT jets of our two jets).
- `jecPages_24_JEC.py` (`common/recoDisplay.py`; the curves with `FactorizedJetCorrector` on the text payloads) draws
  `jec_24_JEC.pdf`, pages 1 `l1`, 2 `l2pt`, 3 `l2eta`, 4 `steps`, 5 `jets`, and the same pages as
  `jec_24_JEC_<page>_run1_event1.png`. The chapter includes the PDF pages.

## Step 1: the PAT job and the payloads

```mermaid
flowchart LR
  chs["ak4PFJetsCHS (127)"] --> cf["patJetCorrFactors<br/>JetCorrFactorsProducer<br/>AK4PFchs: L1FastJet L2Relative L3Absolute"]
  rho["fixedGridRhoFastjetAll"] --> cf
  pv["offlinePrimaryVertices (NPV)"] --> cf
  pup["ak4PFJetsPuppi (11)"] --> cfp["patJetCorrFactorsPuppi<br/>AK4PFPuppi: L2Relative L3Absolute"]
  gt["global tag: JetCorrectionsRecord<br/>Winter23_AK4PFchs/AK4PFPuppi_offline_v1"] --> cf
  gt --> cfp
  cf --> pj["patJets (127)"] --> sel["selectedPatJets<br/>pt &gt; 15"] --> slim["... patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour<br/>(offlineSlimmedPrimaryVertices) ... slimmedJets (9)"]
  cfp --> pjp["patJetsPuppi (11)"] --> selp["selectedPatJetsPuppi<br/>pt &gt; 10"] --> slimp["... slimmedJetsPuppi (9)"]
  gt --> rd["JetCorrectorDBReader"] --> txt["jec_24_JEC_&lt;level&gt;_&lt;label&gt;.txt"]
```

### The commands

The cmsDriver command and the two cmsRun jobs of the Overview. Release lines (relative to `$CMSSW_RELEASE_BASE/src`):
`PhysicsTools/PatAlgos/python/recoLayer0/jetCorrFactors_cfi.py` (9 `src`, 11 `payload`, 13-17 `levels`, 31-33 the
comment "This parameter will ONLY be read out if the correction level L1Offset or L1FastJet is found in levels", 34-35
`useNPV = True`, `primaryVertices = 'offlinePrimaryVertices'`, 36-40 the comment "typically taken from kt6PFJets", 41
`useRho`, 42 `rho = 'fixedGridRhoFastjetAll'`); `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` (104
`selectedPatJets.cut = "pt > 15"`, 411 `AK4PFPuppi` with `['L2Relative', 'L3Absolute']`, 424
`selectedPatJetsPuppi.cut = "pt > 10"`); `PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py` (34
`AK4PFchs` L1FastJet L2Relative L3Absolute, 71 `AK4PFPuppi` L2Relative L3Absolute, 102 `AK8PFPuppi`);
`PhysicsTools/PatAlgos/plugins/JetCorrFactorsProducer.cc` (261-266 `correctedP4(0)` for PAT jets: the correction is
redone from the raw jet; 354-359 `setRho`, `setJetA`); `CondFormats/JetMETObjects/src/FactorizedJetCorrectorCalculator.cc`
(279-305 `getSubCorrections`: `factor *= scale`, cumulative; each level is evaluated on the jet as the levels before it
left it); `DataFormats/PatCandidates/src/Jet.cc` (290-302 `jecFactor(string)`, 306-316 `return
jec_.at(set).correction(level, flavor) / jec_.at(currentJECSet_).correction(currentJECLevel_, currentJECFlavor_);`);
`CondTools/JetMET/plugins/JetCorrectorDBReader.cc` (78-79 print "Creating txt file: " `<gt>_<payload>_<level>.txt`, 80
writes `<gt>_<level>_<payload>.txt`); `CondFormats/JetMETObjects/src/JetCorrectorParameters.cc` (67 `mLevel =
tokens[npar + nvar + 4]`, the level read from the header; 316-331 `printFile`, 331 writes `definitions().level()` at the
end of the header); `CondFormats/JetMETObjects/interface/JetCorrectorParameters.h` (the keys of the collection,
`enum Level_t`: `L2Relative = 1`, `L3Absolute = 2`, `L2L3Residual = 8`, `Uncertainty = 9`, `L1FastJet = 10`,
`L1RC = 34`).

### Our analysis code

What `pat::Jet::jecFactor` returns (yellow 2), on the MiniAOD file:

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys
sys.path.insert(0, 'common')
from recoCommon import Event
# what pat::Jet::jecFactor(level) returns for our b jet, and the cumulative factor from the raw jet
ev = Event(sys.argv[1])
for lab in ('patJets', 'slimmedJets', 'patJetsPuppi'):
    j = [j for j in ev.get('vector<pat::Jet>', lab) if abs(j.eta() + 1.575) < 0.01][0]
    levs = [str(l) for l in j.availableJECLevels()]
    print('%-12s b jet pt %.2f, stored at %s (set %s)' % (lab, j.pt(), j.currentJECLevel(), j.currentJECSet()))
    print('   jecFactor(level):                      %s' % '  '.join('%s %.4f' % (l, j.jecFactor(l)) for l in levs))
    print('   jecFactor(level)/jecFactor("Uncorrected"): %s' % '  '.join('%s %.4f' % (l, j.jecFactor(l) / j.jecFactor('Uncorrected')) for l in levs))
EOF
```

prints

```
patJets      b jet pt 79.03, stored at L3Absolute (set patJetCorrFactors)
   jecFactor(level):                      Uncorrected 0.9316  L1FastJet 0.8856  L2Relative 1.0000  L3Absolute 1.0000
   jecFactor(level)/jecFactor("Uncorrected"): Uncorrected 1.0000  L1FastJet 0.9506  L2Relative 1.0734  L3Absolute 1.0734
slimmedJets  b jet pt 79.03, stored at L3Absolute (set patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour)
   jecFactor(level):                      Uncorrected 0.9316  L1FastJet 0.8856  L2Relative 1.0000  L3Absolute 1.0000
   jecFactor(level)/jecFactor("Uncorrected"): Uncorrected 1.0000  L1FastJet 0.9506  L2Relative 1.0734  L3Absolute 1.0734
patJetsPuppi b jet pt 78.79, stored at L3Absolute (set patJetCorrFactorsPuppi)
   jecFactor(level):                      Uncorrected 0.8840  L2Relative 1.0000  L3Absolute 1.0000
   jecFactor(level)/jecFactor("Uncorrected"): Uncorrected 1.0000  L2Relative 1.1312  L3Absolute 1.1312
```

The level each payload stores against its key, and the reader's log against the files on disk (yellow 3):

```bash
python3 - 150X_mcRun3_2025_realistic_v1 <<'EOF'
import sys, re, subprocess, xml.etree.ElementTree as ET
# the level name stored in each payload of the collection (it ends the header of the text file) against its key
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
KEY = {'1': 'L2Relative', '2': 'L3Absolute', '8': 'L2L3Residual', '9': 'Uncertainty', '10': 'L1FastJet', '34': 'L1RC'}
tags = dict(l.split()[1:3] for l in sh('conddb', 'list', sys.argv[1]).splitlines() if l.startswith('JetCorrectionsRecord'))
for lab in ('AK4PFchs', 'AK4PFPuppi'):
    h = re.findall(r'\b[0-9a-f]{40}\b', sh('conddb', 'list', tags[lab]))[-1]
    items = ET.fromstring(sh('conddb', 'dump', h)).find('cmsCondPayload/corrections-').findall('item')
    print('%s (%s %s):' % (lab, tags[lab], h[:8]))
    for it in items:
        k = it.find('first').text; lev = it.find('second/mDefinitions/mLevel').text
        print('   key %-2s %-12s stores the level %-12s %s' % (k, KEY[k], lev, '' if lev == KEY[k] else '<- not its key'))
EOF
grep -m2 'Creating txt file' 24_JEC/out/jecPayloads_24_JEC.log
ls 24_JEC/out/ | grep -c 'jec_24_JEC_AK4PF'
ls 24_JEC/out/ | grep 'jec_24_JEC_L2Relative_AK4PF'
```

prints

```
AK4PFchs (JetCorrectorParametersCollection_Winter23_AK4PFchs_offline_v1 41d60720):
   key 1  L2Relative   stores the level L2Relative
   key 2  L3Absolute   stores the level L3Absolute
   key 8  L2L3Residual stores the level L2Relative   <- not its key
   key 9  Uncertainty  stores the level Uncertainty
   key 10 L1FastJet    stores the level L1FastJet
   key 34 L1RC         stores the level L1FastJet    <- not its key
AK4PFPuppi (JetCorrectorParametersCollection_Winter23_AK4PFPuppi_offline_v1 699efe7f):
   key 1  L2Relative   stores the level L2Relative
   key 2  L3Absolute   stores the level L3Absolute
   key 8  L2L3Residual stores the level L2Relative   <- not its key
   key 9  Uncertainty  stores the level Uncertainty
   key 10 L1FastJet    stores the level L1FastJet
Creating txt file: jec_24_JEC_AK4PFchs_L2Relative.txt
Creating txt file: jec_24_JEC_AK4PFchs_L3Absolute.txt
0
jec_24_JEC_L2Relative_AK4PFPuppi.txt
jec_24_JEC_L2Relative_AK4PFchs.txt
```

The jet corrections of the 2025 global tag and the calibrations that made our jets (yellow 1):

```bash
python3 - 150X_mcRun3_2025_realistic_v1 <<'EOF'
import sys, re, subprocess
# the jet corrections of the 2025 global tag and the calorimeter and PF calibrations that made our jets: tag, last IOV inserted
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
gt = [l.split() for l in sh('conddb', 'list', sys.argv[1]).splitlines() if len(l.split()) >= 3]
want = [('JetCorrectionsRecord', 'AK4PFchs'), ('JetCorrectionsRecord', 'AK4PFPuppi'), ('JetCorrectionsRecord', 'AK8PFPuppi'),
        ('JetCorrectionsRecord', 'AK4PFHLT'), ('PFCalibrationRcd', None), ('HcalRespCorrsRcd', None), ('HcalPFCutsRcd', None),
        ('EcalLaserAPDPNRatiosRcd', None), ('EcalIntercalibConstantsRcd', None)]
for rec, lab in want:
    for r in gt:
        if r[0] == rec and (lab is None or r[1] == lab):
            iov = [l.split() for l in sh('conddb', 'list', r[2]).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)][-1]
            print('%-28s %-11s %-72s inserted %s' % (rec, r[1], r[2], iov[1]))
EOF
```

prints

```
JetCorrectionsRecord         AK4PFchs    JetCorrectorParametersCollection_Winter23_AK4PFchs_offline_v1            inserted 2023-07-07
JetCorrectionsRecord         AK4PFPuppi  JetCorrectorParametersCollection_Winter23_AK4PFPuppi_offline_v1          inserted 2023-07-07
JetCorrectionsRecord         AK8PFPuppi  JetCorrectorParametersCollection_Winter23_AK8PFPuppi_offline_v1          inserted 2023-07-07
JetCorrectionsRecord         AK4PFHLT    JetCorrectorParametersCollection_Run3Winter24Digi_AK4PFHLT               inserted 2024-04-10
PFCalibrationRcd             -           PFCalibration_Run3_2024_offline_v1                                       inserted 2024-03-07
PFCalibrationRcd             HLT         PFCalibration_Run3_2024_online_v1                                        inserted 2024-03-07
HcalRespCorrsRcd             -           HcalRespCorrs_2025_MOY_v3_mc                                             inserted 2025-01-31
HcalPFCutsRcd                -           HcalPFCuts_2025_mc                                                       inserted 2024-11-13
EcalLaserAPDPNRatiosRcd      -           EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc         inserted 2024-11-19
EcalIntercalibConstantsRcd   -           EcalIntercalibConstants_MC_Reco_2018                                     inserted 2019-02-01
```

The two global tags compared (the red box), in two parts. The modules: the effective configurations of the default
2025 and Phase-2 RECO+PAT jobs, written by `cmsDriver.py --no_exec` into a scratch directory (nothing runs), and the
md5 of `dumpPython()` of each jet-correction module and its inputs (one Python process per configuration: a second
`cms.Process` with other modifiers cannot be made in the same process):

```bash
S=/tmp/$USER/jec24; mkdir -p $S
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/p2_cfg.py --no_exec > $S/p2_driver.log 2>&1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/r3_cfg.py --no_exec > $S/r3_driver.log 2>&1
for c in p2 r3; do echo "== $c"; python3 - $S/${c}_cfg.py <<'EOF'
import sys, hashlib, importlib.util
# the jet-correction modules of one effective configuration (cmsDriver --no_exec; nothing runs): md5 of dumpPython()
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
def mod(l):
    x = getattr(p, l, None)
    return getattr(x, 'cpu', x) if x is not None and type(x).__name__.startswith('SwitchProducer') else x
for l in ['patJetCorrFactors', 'patJetCorrFactorsPuppi', 'patJets', 'patJetsPuppi', 'selectedPatJets', 'selectedPatJetsPuppi',
          'patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour', 'patJetCorrFactorsTransientCorrectedSlimmedPuppiWithDeepTags',
          'slimmedJets', 'slimmedJetsPuppi', 'fixedGridRhoFastjetAll', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'pfPileUpJME', 'puppi',
          'unsortedOfflinePrimaryVertices', 'particleFlowBlock']:
    x = mod(l); print('%-58s %s' % (l, hashlib.md5(x.dumpPython().encode()).hexdigest()[:8] if x is not None else 'absent'))
print('JetCorrFactorsProducer payloads/levels:', '; '.join(sorted(set('%s %s' % (x.payload.value(), '/'.join(x.levels.value())) for x in p.producers_().values() if x.type_() == 'JetCorrFactorsProducer'))))
print('puppi DeltaZCut %s EtaMinUseDeltaZ %s; vertices maxEta %s' % (mod('puppi').DeltaZCut.value(), mod('puppi').EtaMinUseDeltaZ.value(), mod('unsortedOfflinePrimaryVertices').TkFilterParameters.maxEta.value()))
print('PF block HF links:', ' '.join(x.linkType.value() for x in mod('particleFlowBlock').linkDefinitions if 'HF' in x.linkType.value()) or 'none')
EOF
done
```

prints (the two outputs side by side; SAME: the same md5 in both)

```
module                                                     Phase-2   2025
patJetCorrFactors                                          31ddfcb0  SAME
patJetCorrFactorsPuppi                                     03854f88  SAME
patJets                                                    93cc0cda  SAME
patJetsPuppi                                               23c3f58a  SAME
selectedPatJets                                            7a8309ff  SAME
selectedPatJetsPuppi                                       c573d046  SAME
patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour      a5485cfa  SAME
patJetCorrFactorsTransientCorrectedSlimmedPuppiWithDeepTags e83ebc20  SAME
slimmedJets                                                4505c16b  SAME
slimmedJetsPuppi                                           d1a127a4  SAME
fixedGridRhoFastjetAll                                     6bc31704  SAME
ak4PFJetsCHS                                               49802235  SAME
ak4PFJetsPuppi                                             71b3d368  SAME
pfPileUpJME                                                9e484b30  SAME
puppi                                                      66a7736c  0ba0f619
unsortedOfflinePrimaryVertices                             99a9fd8f  188a2ea0
particleFlowBlock                                          047e5aca  f362e7ea
JetCorrFactorsProducer payloads/levels: AK4PFPuppi L2Relative/L3Absolute; AK4PFchs ; AK4PFchs L1FastJet/L2Relative/L3Absolute; AK8PFPuppi L2Relative/L3Absolute   (both)
Phase-2: puppi DeltaZCut 0.1 EtaMinUseDeltaZ 4.0; vertices maxEta 4.0
2025:    puppi DeltaZCut 0.3 EtaMinUseDeltaZ 2.4; vertices maxEta 2.4
Phase-2: PF block HF links: HFEM:HFHAD TRACK:HFEM TRACK:HFHAD
2025:    PF block HF links: HFEM:HFHAD
```

(`AK4PFchs` with no levels: the modules that undo the correction before the slimmed jets are corrected again.) The
payloads: the conddb dump of the offline jet corrections of both global tags, written to text in the format of
`JetCorrectorDBReader` and evaluated with `FactorizedJetCorrector` on the raw jets of our event (`jets_24_JEC.txt`); the
same script gives the numbers of the red boxes of Steps 2, 3 and 4:

```bash
python3 - 24_JEC/out/jets_24_JEC.txt <<'EOF'
import sys, re, os, subprocess, tempfile, xml.etree.ElementTree as ET
import ROOT
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libCondFormatsJetMETObjects')
# the offline jet corrections of the 2025 and the Phase-2 global tags (conddb dump of the payloads, written to text as
# JetCorrectorDBReader writes them), evaluated with FactorizedJetCorrector on the raw jets of our event (jets_24_JEC.txt)
GT = {'2025': '150X_mcRun3_2025_realistic_v1', 'Phase-2': '150X_mcRun4_realistic_v1'}
LEVELS = {'AK4PFchs': ['L1FastJet', 'L2Relative', 'L3Absolute'], 'AK4PFPuppi': ['L2Relative', 'L3Absolute']}
KEY = {'1': 'L2Relative', '2': 'L3Absolute', '10': 'L1FastJet'}   # JetCorrectorParameters.h, enum Level_t
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
rho, jets = None, {}
for l in open(sys.argv[1]):
    w = l.split()
    if w and w[0] == 'R': rho = float(w[1])
    if w and w[0] == 'J' and w[-1] in ('b', 'bbar'):
        jets[(w[1], w[-1])] = dict(pt=float(w[3]), eta=float(w[4]), area=float(w[6]), fpat=float(w[9]))
tmp = tempfile.mkdtemp()
edges = {}
def text(lab, level, it):   # one JetCorrectorParameters of the collection, in the text format of printFile
    d = it.find('second/mDefinitions'); f = os.path.join(tmp, '%s_%s.txt' % (lab, level))
    bv = [x.text for x in d.findall('mBinVar/item')]; pv = [x.text for x in d.findall('mParVar/item')]
    with open(f, 'w') as o:
        o.write('{%d %s %d %s %s Correction %s}\n' % (len(bv), ' '.join(bv), len(pv), ' '.join(pv), d.find('mFormula').text, d.find('mLevel').text))
        rows = []
        for r in it.findall('second/mRecords/item'):
            lo, hi = [float(x.text) for x in r.findall('mMin/item')], [float(x.text) for x in r.findall('mMax/item')]
            par = [float(x.text) for x in r.findall('mParameters/item')]
            rows.append((lo[0], hi[0], par)); o.write('%g %g %d %s\n' % (lo[0], hi[0], len(par), ' '.join('%.9g' % p for p in par)))
    return f, rows
for name, gt in GT.items():
    tags = dict(l.split()[1:3] for l in sh('conddb', 'list', gt).splitlines() if l.startswith('JetCorrectionsRecord'))
    print('== %s %s' % (name, gt))
    cor = {}
    for lab in LEVELS:
        iov = [l.split() for l in sh('conddb', 'list', tags[lab]).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)][-1]
        print('   %-10s %s inserted %s %s' % (lab, tags[lab], iov[1], iov[3][:8]))
        root = ET.fromstring(sh('conddb', 'dump', iov[3]))
        files, rows = {}, {}
        for it in root.find('cmsCondPayload/corrections-').findall('item'):
            k = it.find('first').text
            if k in KEY: files[KEY[k]], rows[KEY[k]] = text(lab, KEY[k], it)
        if lab == 'AK4PFchs':
            rr = [(p[0], p[1]) for lo, hi, p in rows['L1FastJet']]
            print('      L1FastJet: %d bins, Rho range %g-%g to %g-%g over the bins' % (len(rr), min(a for a, b in rr), max(a for a, b in rr), min(b for a, b in rr), max(b for a, b in rr)))
            for s in ('b', 'bbar'):
                j = jets[(lab, s)]; lo, hi, p = [r for r in rows['L1FastJet'] if r[0] <= j['eta'] < r[1]][0]
                print('      %-4s bin %.3f..%.3f: p0 %.4f p1 %.4f p2 %.4f' % (s, lo, hi, p[6], p[7], p[8]))
        edges.setdefault(lab, {})[name] = [(r[0], r[1]) for r in rows['L2Relative']]
        v = ROOT.vector('JetCorrectorParameters')()
        for lev in LEVELS[lab]: v.push_back(ROOT.JetCorrectorParameters(files[lev]))
        cor[lab] = ROOT.FactorizedJetCorrector(v)
    def factors(lab, j, r):
        c = cor[lab]; c.setJetEta(j['eta']); c.setJetPt(j['pt']); c.setJetA(j['area']); c.setRho(r)
        return list(c.getSubCorrections())
    for lab in LEVELS:
        for s in ('b', 'bbar'):
            j = jets[(lab, s)]; f = factors(lab, j, rho)
            print('   %-10s %-4s raw %.2f: cumulative %s -> %.2f GeV (PAT, 2025: %.4f)' % (lab, s, j['pt'], ' '.join('%.4f' % x for x in f), j['pt'] * f[-1], j['fpat']))
    for s in ('b', 'bbar'):
        j = jets[('AK4PFchs', s)]
        f = factors('AK4PFchs', j, rho)
        print('   CHS %-4s L2Relative alone %.4f; offset pT(1 - L1) at rho %s' % (s, f[1] / f[0], ' '.join('%.3f: %.2f' % (r, j['pt'] * (1 - factors('AK4PFchs', j, r)[0])) for r in (rho, 70., 120., 200. / 64 * rho))))
    print('   rho A of the CHS jets: %.2f GeV' % (rho * jets[('AK4PFchs', 'b')]['area']))
for lab in LEVELS:
    print('L2Relative %s: %d bins in 2025, %d in Phase-2, edges identical: %s' % (lab, len(edges[lab]['2025']), len(edges[lab]['Phase-2']), all(abs(a[0] - b[0]) < 1e-4 and abs(a[1] - b[1]) < 1e-4 for a, b in zip(edges[lab]['2025'], edges[lab]['Phase-2']))))
EOF
```

prints

```
== 2025 150X_mcRun3_2025_realistic_v1
   AK4PFchs   JetCorrectorParametersCollection_Winter23_AK4PFchs_offline_v1 inserted 2023-07-07 41d60720
      L1FastJet: 82 bins, Rho range 0-0 to 120-120 over the bins
      b    bin -1.653..-1.566: p0 4.0456 p1 0.3935 p2 -0.3006
      bbar bin -3.839..-3.664: p0 1.3964 p1 1.1022 p2 0.0256
   AK4PFPuppi JetCorrectorParametersCollection_Winter23_AK4PFPuppi_offline_v1 inserted 2023-07-07 699efe7f
   AK4PFchs   b    raw 73.62: cumulative 0.9506 1.0734 1.0734 -> 79.03 GeV (PAT, 2025: 1.0734)
   AK4PFchs   bbar raw 146.56: cumulative 0.8485 0.8320 0.8320 -> 121.93 GeV (PAT, 2025: 0.8320)
   AK4PFPuppi b    raw 69.65: cumulative 1.1312 1.1312 -> 78.79 GeV (PAT, 2025: 1.1312)
   AK4PFPuppi bbar raw 124.47: cumulative 1.0182 1.0182 -> 126.74 GeV (PAT, 2025: 1.0182)
   CHS b    L2Relative alone 1.1292; offset pT(1 - L1) at rho 39.565: 3.64 70.000: 6.75 120.000: 11.87 123.640: 11.87
   CHS bbar L2Relative alone 0.9805; offset pT(1 - L1) at rho 39.565: 22.20 70.000: 39.91 120.000: 68.99 123.640: 68.99
   rho A of the CHS jets: 19.73 GeV
== Phase-2 150X_mcRun4_realistic_v1
   AK4PFchs   JetCorrectorParametersCollection_Winter22Run3_V1_MC_AK4PFchs inserted 2022-06-30 a8c084ec
      L1FastJet: 82 bins, Rho range 0-0 to 70-70 over the bins
      b    bin -1.653..-1.566: p0 3.2415 p1 0.3200 p2 -0.3957
      bbar bin -3.839..-3.664: p0 1.5460 p1 1.0834 p2 0.0382
   AK4PFPuppi JetCorrectorParametersCollection_Winter22Run3_V1_MC_AK4PFPuppi inserted 2022-06-30 e03e9aba
   AK4PFchs   b    raw 73.62: cumulative 0.9708 1.0773 1.0773 -> 79.32 GeV (PAT, 2025: 1.0734)
   AK4PFchs   bbar raw 146.56: cumulative 0.8476 0.8285 0.8285 -> 121.42 GeV (PAT, 2025: 0.8320)
   AK4PFPuppi b    raw 69.65: cumulative 1.1316 1.1316 -> 78.82 GeV (PAT, 2025: 1.1312)
   AK4PFPuppi bbar raw 124.47: cumulative 1.0154 1.0154 -> 126.39 GeV (PAT, 2025: 1.0182)
   CHS b    L2Relative alone 1.1097; offset pT(1 - L1) at rho 39.565: 2.15 70.000: 3.95 120.000: 3.95 123.640: 3.95
   CHS bbar L2Relative alone 0.9774; offset pT(1 - L1) at rho 39.565: 22.33 70.000: 40.21 120.000: 40.21 123.640: 40.21
   rho A of the CHS jets: 19.73 GeV
L2Relative AK4PFchs: 82 bins in 2025, 82 in Phase-2, edges identical: True
L2Relative AK4PFPuppi: 82 bins in 2025, 82 in Phase-2, edges identical: True
```

The other labels of the Phase-2 record (`conddb list 150X_mcRun4_realistic_v1`, 48 `JetCorrectionsRecord` labels, as
in 2025): `AK8PFPuppi` `..._Winter22Run3_V1_MC_AK8PFPuppi` (2022-06-30); `AK4PF`, `AK8PF`, `AK8PFchs`
`..._PhaseIIFall17_V5_MC_...` (2017-11-23); `AK4PFPuppiHLT` `..._Phase2Spring23ticlv4_MC_AK4PFPuppiHLT_v1`
(2023-09-21); these are the only names with `Phase2`/`PhaseII` in the record.

## Step 2: L1FastJet, the pileup offset

```mermaid
flowchart LR
  rho["fixedGridRhoFastjetAll<br/>39.565 GeV<br/>(FixedGridRhoProducerFastjet)"] --> l1["L1FastJet of AK4PFchs<br/>1 - A p1 (rho - p0)(1 + p2 ln(pT/15)) / pT<br/>at least 1e-4"]
  jet["raw CHS jet: pT, eta, area"] --> l1
  npv["offlinePrimaryVertices<br/>NPV = 48 (ndof &gt;= 4)"] -. "set, not used" .-> l1
  l1 --> f["factor 0.9506 (b), 0.8485 (bbar)<br/>pT after L1: 69.99, 124.36"]
  f --> s3["Step 3"]
```

### The commands

The PAT job of Step 1. Release lines: `RecoJets/JetProducers/python/fixedGridRhoProducerFastjet_cfi.py` (4-6
`pfCandidatesTag = "particleFlow"`, `maxRapidity = 5.0`, `gridSpacing = 0.55`);
`RecoJets/JetProducers/plugins/FixedGridRhoProducerFastjet.cc` (22 `fastjet::GridMedianBackgroundEstimator`, 48-54);
`PhysicsTools/PatAlgos/plugins/JetCorrFactorsProducer.cc` (134-140 `numberOf`: the vertices with `ndof >= 4`, 136
dereferences `*primaryVertices`; 183-186 `if (useNPV_)` reads the vertices whatever the levels; 190-200 rho read only if
`L1FastJet` is a level; 285-287 `getByToken` of the vertices; 335-338 and 349-352 `setNPV`; 354-359 `setRho`, `setJetA`);
`CondFormats/JetMETObjects/src/SimpleJetCorrector.cc` (92: each variable set to the edge of its range when outside it).
The red boxes: `CommonTools/ParticleFlow/src/PFPileUpAlgo.cc` (23-36: a track in no vertex, or in vertex 0, is kept;
from 40 `chargedHadronVertex`, the vertex with the highest track weight); `CommonTools/ParticleFlow/python/
pfNoPileUpJME_cff.py` (8-10 comment, 20-25 the `phase2_common` change of `primaryVertexAssociationJME`, 29
`checkClosestZVertex = False`); `RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py` (19
`maxEta = cms.double(2.4)`, 137-140 `# higher eta cut for the phase 2 tracker`, `phase2_tracker`, `maxEta = 4.0`);
`RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` (41-64: `TRACK:HFEM`, `TRACK:HFHAD` under
`phase2_tracker`).

### Our analysis code

Section 2 of `jec_24_JEC.txt` (the offset by hand, all CHS jets). The vertices and the eight values of rho (yellow 1 and
2), with the CHS $\bar b$ jet corrected at each rho from the text payloads:

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, ROOT
sys.path.insert(0, 'common')
from recoCommon import Event
ROOT.gSystem.Load('libCondFormatsJetMETObjects')
mini, reco = Event(sys.argv[1]), Event(sys.argv[2])
# the vertices patJetCorrFactors counts (useNPV: ndof >= 4, JetCorrFactorsProducer.cc numberOf) and where they are
v = reco.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
print('offlinePrimaryVertices in the RECO file: %d vertices, %d with ndof >= 4' % (v.size(), sum(1 for x in v if x.ndof() >= 4)))
for lab in ('offlinePrimaryVertices', 'offlineSlimmedPrimaryVertices'):
    m = mini.get('vector<reco::Vertex>', lab)
    print('%s in the MiniAOD file: %s' % (lab, 'absent' if m is None else '%d vertices, %d with ndof >= 4' % (m.size(), sum(1 for x in m if x.ndof() >= 4))))
# the eight rho of the MiniAOD file, and our CHS bbar jet corrected with each (the text payloads, FactorizedJetCorrector)
pars = ROOT.vector('JetCorrectorParameters')()
for lev in ('L1FastJet', 'L2Relative', 'L3Absolute'):
    pars.push_back(ROOT.JetCorrectorParameters('24_JEC/out/jec_24_JEC_%s_AK4PFchs.txt' % lev))
corr = ROOT.FactorizedJetCorrector(pars)
j = [j for j in mini.get('vector<pat::Jet>', 'patJets') if abs(j.eta() + 3.762) < 0.01][0]
raw = j.correctedP4('Uncorrected')
for r in ('fixedGridRhoFastjetAll', 'fixedGridRhoFastjetAllTmp', 'fixedGridRhoFastjetCentral', 'fixedGridRhoAll',
          'fixedGridRhoFastjetCentralChargedPileUp', 'fixedGridRhoFastjetAllCalo', 'fixedGridRhoFastjetCentralCalo',
          'fixedGridRhoFastjetCentralNeutral'):
    rho = mini.get('double', r)[0]
    corr.setJetEta(raw.eta()); corr.setJetPt(raw.pt()); corr.setJetA(j.jetArea()); corr.setRho(rho)
    f = list(corr.getSubCorrections())
    print('rho %-40s %6.3f GeV: CHS bbar jet (raw %.2f) offset %5.2f, corrected %6.2f GeV' % (r, rho, raw.pt(), raw.pt() * (1 - f[0]), raw.pt() * f[-1]))
EOF
```

prints

```
offlinePrimaryVertices in the RECO file: 50 vertices, 48 with ndof >= 4
offlinePrimaryVertices in the MiniAOD file: absent
offlineSlimmedPrimaryVertices in the MiniAOD file: 50 vertices, 48 with ndof >= 4
rho fixedGridRhoFastjetAll                   39.565 GeV: CHS bbar jet (raw 146.56) offset 22.20, corrected 121.94 GeV
rho fixedGridRhoFastjetAllTmp                39.565 GeV: CHS bbar jet (raw 146.56) offset 22.20, corrected 121.94 GeV
rho fixedGridRhoFastjetCentral               39.886 GeV: CHS bbar jet (raw 146.56) offset 22.39, corrected 121.76 GeV
rho fixedGridRhoAll                          37.673 GeV: CHS bbar jet (raw 146.56) offset 21.10, corrected 122.94 GeV
rho fixedGridRhoFastjetCentralChargedPileUp  30.436 GeV: CHS bbar jet (raw 146.56) offset 16.89, corrected 126.79 GeV
rho fixedGridRhoFastjetAllCalo               26.545 GeV: CHS bbar jet (raw 146.56) offset 14.63, corrected 128.86 GeV
rho fixedGridRhoFastjetCentralCalo           17.101 GeV: CHS bbar jet (raw 146.56) offset  9.13, corrected 133.87 GeV
rho fixedGridRhoFastjetCentralNeutral         6.404 GeV: CHS bbar jet (raw 146.56) offset  2.91, corrected 139.54 GeV
```

The variables of the payloads (the header of each text file): `L1FastJet` `Rho JetPt JetA`; `L2Relative`,
`L3Absolute` `JetPt`: no level takes the number of vertices.

## Step 3: L2Relative and L3Absolute, the response

```mermaid
flowchart LR
  in["CHS jet after L1FastJet<br/>69.99 GeV (b), 124.36 GeV (bbar)"] --> l2["L2Relative of AK4PFchs<br/>constant [9] below pT [10];<br/>above: [0] + [1]/(log10^2 pT + [2]) + 2 Gaussians"]
  l2 --> l3["L3Absolute = 1"]
  l3 --> out["79.03 GeV (0.990), 121.94 GeV (1.052)"]
  unc["Uncertainty of AK4PFchs<br/>JetCorrectionUncertainty"] --> u["+-2.70 %, +-2.88 %"]
  res["L2L3Residual = 1<br/>(not asked in simulation)"]
```

### The commands

The PAT job of Step 1. Release lines: `CondFormats/JetMETObjects/src/SimpleJetCorrector.cc` (84-99 `nParams`; a level
without parameters returns 1.0; 92 the clamp); the formula is in the header of
`24_JEC/out/jec_24_JEC_L2Relative_AK4PFchs.txt`.

### Our analysis code

Sections 3 and 5 of `jec_24_JEC.txt` (L2Relative by hand, the jets after the corrections, the uncertainty). The red box
uses the two-tag script of Step 1.

## Step 4: PUPPI jets

```mermaid
flowchart LR
  pup["ak4PFJetsPuppi (11)<br/>weights of puppi (chapter 22)"] --> cf["patJetCorrFactorsPuppi<br/>AK4PFPuppi: L2Relative, L3Absolute"]
  cf --> pj["patJetsPuppi (11)"] --> sel["selectedPatJetsPuppi<br/>corrected pt &gt; 10"] --> slim["slimmedJetsPuppi (9)"]
  l1["L1FastJet of AK4PFPuppi = '1'<br/>(not asked)"]
  unc["Uncertainty of AK4PFPuppi<br/>= that of AK4PFchs"]
```

### The commands

The PAT job of Step 1. Release lines: `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` (411, 424);
`PhysicsTools/PatAlgos/python/slimming/applySubstructure_cff.py` (54 `AK8PFPuppiSoftDrop`, 65 its subjets with
`AK4PFPuppi`, 105 `AK8PFPuppi`, all L2Relative L3Absolute); `CommonTools/PileupAlgos/python/Puppi_cff.py` (27-39
`DeltaZCut` and `EtaMinUseDeltaZ` taken from `primaryVertexAssociationJME`; 48-59 the 2025 forward regions 2.5-3.0 and
3.0-10, `MinNeutralPt` 1.7 and 2.0; 74-100 `phase2_common`: `EtaMinUseDeltaZ` 4.0, `DeltaZCut` 0.1, regions 0-2.5 and
2.5-3.5 central, 3.5-10 forward).

### Our analysis code

Section 4 of `jec_24_JEC.txt`. The constants of `L2Relative` below its switch, and the soft PUPPI jets of MiniAOD
(yellow 1); the `Uncertainty` files of the two labels (yellow 2):

```bash
python3 - 24_JEC/out <<'EOF'
import sys
# L2Relative below its switch: the constant [9] below the pT [10] of each bin, for both labels; the PUPPI jets of MiniAOD
for lab in ('AK4PFchs', 'AK4PFPuppi'):
    rows = [l.split() for l in open('%s/jec_24_JEC_L2Relative_%s.txt' % (sys.argv[1], lab)).readlines()[1:] if l.split()]
    sw = {}
    for r in rows: sw.setdefault(r[15], []).append(float(r[0]))
    print('%s: switch pT %s; constants above 2: %s; largest %.3f' % (lab, ', '.join('%s GeV in %d bins' % (k, len(v)) for k, v in sorted(sw.items())),
          ' '.join('%s..%s %.3f' % (r[0], r[1], float(r[14])) for r in rows if float(r[14]) > 2) or 'none', max(float(r[14]) for r in rows)))
    print('   bins with the larger switch: |eta| > %.3f' % min(abs(float(r[0])) if float(r[0]) > 0 else abs(float(r[1])) for r in rows if r[15] != '8'))
jets = [l.split() for l in open('%s/jets_24_JEC.txt' % sys.argv[1]) if l.startswith('J AK4PFPuppi')]
slim = [j for j in jets if float(j[10]) > 10]
low = [j for j in slim if float(j[3]) < 10]
print('slimmedJetsPuppi (corrected pT > 10): %d jets; %d with raw pT < 10 GeV, %d of them without a generator jet' % (len(slim), len(low), sum(1 for j in low if float(j[11]) < 0)))
for j in low: print('   raw %5.2f eta %6.3f  L2Relative %.3f -> %5.2f GeV  generator %s' % (float(j[3]), float(j[4]), float(j[8]), float(j[10]), j[11] if float(j[11]) > 0 else 'none'))
EOF
cmp 24_JEC/out/jec_24_JEC_Uncertainty_AK4PFchs.txt 24_JEC/out/jec_24_JEC_Uncertainty_AK4PFPuppi.txt && echo "Uncertainty: AK4PFchs and AK4PFPuppi identical"
md5sum 24_JEC/out/jec_24_JEC_Uncertainty_AK4PF*.txt 24_JEC/out/jec_24_JEC_L2Relative_AK4PF*.txt
```

prints

```
AK4PFchs: switch pT 12 GeV in 24 bins, 8 GeV in 58 bins; constants above 2: none; largest 1.896
   bins with the larger switch: |eta| > 2.964
AK4PFPuppi: switch pT 14 GeV in 24 bins, 8 GeV in 58 bins; constants above 2: -2.964..-2.853 3.849 -2.853..-2.65 2.308 2.65..2.853 2.203 2.853..2.964 2.114; largest 3.849
   bins with the larger switch: |eta| > 2.964
slimmedJetsPuppi (corrected pT > 10): 9 jets; 5 with raw pT < 10 GeV, 3 of them without a generator jet
   raw  7.45 eta -2.664  L2Relative 2.308 -> 17.19 GeV  generator none
   raw  7.23 eta -2.711  L2Relative 2.308 -> 16.68 GeV  generator 3.6965
   raw  9.50 eta  0.644  L2Relative 1.081 -> 10.28 GeV  generator none
   raw  8.73 eta  1.829  L2Relative 1.176 -> 10.27 GeV  generator 13.3261
   raw  5.95 eta  4.835  L2Relative 1.685 -> 10.03 GeV  generator none
Uncertainty: AK4PFchs and AK4PFPuppi identical
dc07b563aa64912731c996abf9310f13  24_JEC/out/jec_24_JEC_Uncertainty_AK4PFPuppi.txt
dc07b563aa64912731c996abf9310f13  24_JEC/out/jec_24_JEC_Uncertainty_AK4PFchs.txt
154035e0f62e890110456e3edcbff3b7  24_JEC/out/jec_24_JEC_L2Relative_AK4PFPuppi.txt
accb37e1ce5cb9861f503cb714e97acd  24_JEC/out/jec_24_JEC_L2Relative_AK4PFchs.txt
```

(In the text files of `L2Relative` the columns are: eta low, eta high, the number of values, pT low, pT high, then the
parameters [0] ... [10]: column 14 is [9], the constant, column 15 is [10], the switch. A generator jet of -1 in
`jets_24_JEC.txt` means none within 0.4.) The red box uses the two-tag script and the module comparison of Step 1.

## The output file

`step8_MINIAOD_24_JEC.root`, 2 575 293 bytes for one event. Its products per process and the compressed size of the
jet products (with one event the sizes include the fixed overhead of each branch):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, os, subprocess, collections
# the products of the PAT file per process, and their compressed size (edmEventSize -v: <type_label_instance_process.>
# <uncompressed> <compressed>, bytes per event); with one event the sizes include the fixed overhead of each branch
out = subprocess.run(['edmEventSize', '-v', sys.argv[1]], capture_output=True, text=True)
rows = [l.split() for l in (out.stdout + out.stderr).splitlines() if len(l.split()) == 3 and l.split()[0].endswith('.')]
name = lambda r: r[0].rstrip('.').split('_')          # type, label, instance, process
proc = collections.Counter(name(r)[3] for r in rows)
kb = collections.defaultdict(float)
for r in rows: kb[name(r)[3]] += float(r[2]) / 1024
print('file %d bytes; %d products: %s' % (os.path.getsize(sys.argv[1]), len(rows), ', '.join('%s %d' % kv for kv in proc.most_common())))
print('compressed per event: %.1f kB in all, PAT %.1f kB' % (sum(kb.values()), kb['PAT']))
for want in ('slimmedJetsPuppi', 'slimmedJets', 'patJets', 'patJetsPuppi', 'slimmedJetsAK8', 'slimmedGenJets', 'packedPFCandidates'):
    for r in rows:
        if name(r)[1] == want and name(r)[2] == '': print('   %-20s %-24s %6.1f kB' % (want, name(r)[0], float(r[2]) / 1024))
EOF
```

prints

```
file 2575293 bytes; 146 products: PAT 90, RECO 29, HLT 15, DIGI 5, GEN 2, DIGI2RAW 1, SIMFULL 1, GENJET 1, MIX 1, L1 1
compressed per event: 836.2 kB in all, PAT 679.4 kB
   slimmedJetsPuppi     patJets                    91.7 kB
   slimmedJets          patJets                    87.3 kB
   patJets              patJets                    17.2 kB
   patJetsPuppi         patJets                     4.1 kB
   slimmedJetsAK8       patJets                     4.2 kB
   slimmedGenJets       recoGenJets                30.6 kB
   packedPFCandidates   patPackedCandidates        76.2 kB
```

The products of this chapter:

| product (type, label) | what it is |
|---|---|
| `patJets patJets` | the 127 CHS jets with their factors (`patJetCorrFactors`), set to `L3Absolute`; kept by the customisation |
| `patJets patJetsPuppi` | the 11 PUPPI jets with their factors (`patJetCorrFactorsPuppi`); kept by the customisation |
| `patJets slimmedJets` | the 9 CHS jets above 15 GeV corrected, with $b$ tagging (chapter 25), corrected a second time with the same result |
| `patJets slimmedJetsPuppi` | the 9 PUPPI jets above 10 GeV corrected |
| `double fixedGridRho*` (8, process RECO) | rho, copied from the RECO file (Step 2, yellow 2) |
| `reco::Vertex offlineSlimmedPrimaryVertices` | the 50 vertices (no `offlinePrimaryVertices` in MiniAOD) |

The full list: `edmDumpEventContent 24_JEC/out/step8_MINIAOD_24_JEC.root`. Chapter 28 describes the MiniAOD content.

## The numbers

The files: `24_JEC/out/jec_24_JEC.txt` (N, with its section number), `24_JEC/out/ledger_24_JEC.txt` (L),
`24_JEC/out/jets_24_JEC.txt` (the jet table), `24_JEC/out/gt_24_JEC.txt` (G), `24_JEC/out/params_24_JEC.txt` (P), the
payload text files `24_JEC/out/jec_24_JEC_<level>_<label>.txt`; the blocks of the steps above (the jecFactor block, the
level block, the dates block, the module comparison and the two-tag block of Step 1; the vertex and rho block of Step 2;
the constants block of Step 4); the earlier chapters where named.

### What this chapter is about, From the previous chapter

- Raw responses 0.922 and 0.873 ($b$, CHS and PUPPI), 1.264 and 1.074 ($\bar b$); corrected 0.990, 0.987, 1.052, 1.093:
  L section 2. $-29\,603$, $+2452$, $+515$ GeV: L section 1.
- 127 CHS and 11 PUPPI jets above 5 GeV raw: N section 1 (the RECO jets of chapter 23). Areas 0.4987 and 0.5086, rho
  39.565: N sections 2 and 4, header. 995 collisions, 64 in bx 0: chapters 10 and 11. Generator jets 79.82 and 115.94:
  N header (80.3 for the `ak4GenJets` jet minus its neutrino: `chapter_15_CaloHit.md`). The HLT jets: N section 5
  (`AK4PFHLT`, factors 1.0533 and 0.8254).

### Step 1: the PAT job and the payloads

- Under a minute: the log, 10:43:35 to 10:44:12. 90 `PAT` products: the output-file block. 127 and 11 PAT jets, the
  RECO jets one for one; 9 and 9 slimmed jets; the second correction of the slimmed jets with the same result: N section
  1 and the jecFactor block (`slimmedJets` set `patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour`, the same factors).
- The cfi lines: Step 1 commands. 48 labels: `conddb list 150X_mcRun3_2025_realistic_v1 | grep -c JetCorrectionsRecord`
  (ANSI-stripped). Winter23 tags and 7 July 2023: G and the dates block.
- Table 24.1 (`tab:24_payloads`): N section 1 (bins, formulas, ranges); the AK4PFchs L2Relative ranges 3.21-4.77 to
  47.07-3670.53, AK4PFPuppi 1.74-12.12 to 45.10-5532.27; the switches 8 and 12 (CHS), 8 and 14 (PUPPI) GeV, the larger
  beyond $|\eta| = 2.964$: the constants block. The closure 5.2e-6 (CHS) and 6.6e-6 (PUPPI): N section 1.
- The grey box: 0.9506, 1.1292, 1.0734, 73.62, 69.99, 79.03: N sections 2-3 and the jecFactor block.

### Step 1, yellow: 2025 jets, a 2024 particle flow, corrections of 2023 (release CMSSW_15_0_5, conddb)

- The tags and their insertion dates: the dates block (`EcalIntercalibConstants_MC_Reco_2018`, 2019, is listed to
  show that not every condition is newer: the box says "several"). `PFCalibration` is used by particle flow:
  chapter 21; the HCAL response corrections and the ECAL laser corrections by the rec-hits: chapter 15.
- Not verified, and not claimed: on which samples and with which conditions the Winter23 corrections were derived
  (only the name and the insertion date are read: a payload inserted in July 2023 cannot have been fitted on jets made
  with conditions inserted in 2024 and 2025); whether they close on 2025 jets (it would need many simulated 2025 jets).

### Step 1, yellow: jecFactor() is not the factor of a level (release CMSSW_15_0_5)

- `Jet.cc` 306-316; the numbers: the jecFactor block. 5 % and 13 %: 1 - 0.9506 and 1.1292 - 1.

### Step 1, yellow: the payload files, one name in the log, another on disk, and a wrong level inside (release CMSSW_15_0_5, conddb)

- `JetCorrectorDBReader.cc` 78-80; `JetCorrectorParameters.cc` 67, 331; `FactorizedJetCorrectorCalculator.cc` 35-55
  (the names it knows: `L1Offset`, `L1JPTOffset`, `L2Relative`, `L3Absolute`, `L2L3Residual`, `L4EMF`, `L5Flavor`,
  `L6SLB`, `L7Parton`, `L1FastJet`; any other is an error, so a header `L1RC` would not load); the keys:
  `JetCorrectorParameters.h`, `enum Level_t`. The stored levels, the log lines and the files on disk: the level block
  (0 files named `jec_24_JEC_AK4PF...`). "The numbers do not change": in `getSubCorrections` (279-305) the level matters
  only for JPT jets (`kL1`, `kL1fj` with a JPT raw momentum) and `kL6` (leptons in the jet).

### Step 1, red: the Phase-2 global tag corrects its offline jets with Run-3 functions of 2022 (release CMSSW_15_0_5, conddb)

- The default Phase-2 version (`Run4D110`, `Phase2C17I13M9`, `auto:phase2_realistic_T33` = `150X_mcRun4_realistic_v1`):
  as in `chapter_15_CaloHit.md`. The modules SAME: the module comparison block. The tags, `Winter22Run3_V1_MC`,
  30 June 2022, `PhaseIIFall17_V5_MC`, 23 November 2017, `Phase2Spring23ticlv4`: the two-tag block and the list below it.
- 1.0773, 0.8285, 1.1316, 1.0154 against 1.0734, 0.8320, 1.1312, 1.0182: the two-tag block; the largest difference,
  0.8285 / 0.8320 - 1 = -0.42 %: "less than half a per cent".

### Step 2: L1FastJet, the pileup offset

- The formula, $p_0$, $p_1$, $p_2$ of the two bins, the ranges 0-120 and 8-6800: N section 2 and the two-tag block.
- 3.64 and 22.20 GeV, 0.9506 and 0.8485, 69.99 and 124.36 GeV: N section 2 (by hand and PAT). $\ln(73.62/15) = 1.5909$.
- 1327.6 of 1963.5 GeV of pT; 22 jets, 312.3 GeV at the floor; above 20 GeV 29 -> 3, above 30 GeV 6 -> 2: N section 2.
- Figure 24.2 (`fig:24_l1`): `jec_24_JEC.pdf` page 1 (`jecpages_24_JEC.log`: offsets at 39.565 and >= 120 GeV).
- The grey box: rho A 19.73 GeV, $p_1$ 0.39 and 1.10: N section 2. "Less than a fifth": 3.64 / 19.73 = 0.18.

### Step 2, yellow: the vertices are counted, and nothing uses them (release CMSSW_15_0_5)

- `jetCorrFactors_cfi.py` 31-35; `JetCorrFactorsProducer.cc` 134-140, 183-186, 349-352 (and 335-338); P (the
  effective `useNPV = True`, `primaryVertices = offlinePrimaryVertices` of both modules). 48 of 50, absent in MiniAOD,
  `offlineSlimmedPrimaryVertices` 50: the vertex and rho block. The variables of the payloads: Step 2 analysis code.
- "Stops for a product it does not need": line 136 dereferences the handle, which throws when the product is missing
  (the usual behaviour of an `edm::Handle`; not run here).

### Step 2, yellow: eight values of rho in the file, and the payload names none (release CMSSW_15_0_5)

- `jetCorrFactors_cfi.py` 36-42; the eight values and the corrected $\bar b$ jet: the vertex and rho block (the
  products listed by `edmDumpEventContent` of the MiniAOD file, process RECO). `kt6PFJets` does not run: it is not in
  `step8_MINIAOD_24_JEC_cfg.py` nor in the RECO configuration of chapter 15 (`grep -c kt6PFJets` of both: 0).

### Step 2, red: the pileup offset of Phase-2 stops growing at rho = 70 GeV (release CMSSW_15_0_5, conddb)

- The ranges 0-70 and 0-120: the two-tag block. `SimpleJetCorrector.cc` 92. `fixedGridRhoFastjetAll` SAME: the module
  comparison. 124 GeV = 39.565 x 200 / 64 (an assumption, said so in the text). The offsets 22.3 (22.33), 40.2, 69.0
  (68.99), 2.2 (2.15), 4.0 (3.95), 3.6, 6.8 (6.75), 11.9 GeV: the two-tag block.

### Step 2, red: beyond |eta| = 2.4 the offset subtracts charged pileup that a Phase-2 CHS would already remove (release CMSSW_15_0_5, conddb)

- `PFPileUpAlgo.cc` 23-36; `pfNoPileUpJME_cff.py` 29; `OfflinePrimaryVertices_cfi.py` 19, 137-140; vertices maxEta 4.0
  and 2.4: the module comparison (`unsortedOfflinePrimaryVertices`); chapter 17 (`sec:17_clustering`). The Phase-2 bin
  parameters 1.55, 1.083, 0.038 and 0.320, the offsets 22.3 and 2.2 GeV: the two-tag block; "about a ninth": 2.15 /
  19.73 = 0.109. `particleFlowBlock_cfi.py` 41-64 and the HF links: the module comparison.
- Not verified, and not claimed: how much charged pileup a Phase-2 CHS would remove at $\eta = -3.75$ (no Phase-2 job:
  the text says "would").

### Step 3: L2Relative and L3Absolute, the response

- The bin ranges 4.54-1624.44 and 4.11-235.06, the constants 1.2665 below 8 GeV and 1.1985 below 12 GeV, the factors
  1.1292 and 0.9805, totals 1.0734 and 0.8320, 79.03 and 121.94 GeV, responses 0.877, 0.990, 1.073, 1.052: N section 3.
  $235 \times \cosh 3.75 = 5.0$ TeV.
- 0.980 to 1.835 over the 29 jets; the jet of 21.90 GeV raw at $\eta = 2.686$, 2.73 GeV after L1: N section 3; the
  constant of its bin, 1.8346 (bin 2.65-2.853 of `jec_24_JEC_L2Relative_AK4PFchs.txt`).
- The uncertainty, $\pm$2.70 % (2.13 GeV) and $\pm$2.88 % (3.51 GeV): N section 5. 0 jets above 30 GeV without a
  generator jet; 5 of 29 above 20 GeV: N sections 2 and 5.
- Figures 24.3 and 24.4 (`fig:24_l2pt`, `fig:24_l2eta`): `jec_24_JEC.pdf` pages 2 and 3.

### Step 3, red: a relative correction for a calorimeter that Phase-2 no longer has (release CMSSW_15_0_5, conddb)

- 82 bins with the same edges: the two-tag block. 1.1097 against 1.1292: the two-tag block. The $b$ jet at the border
  of the barrel ($|\eta| < 1.479$): chapter 15; HGCAL and TICL: chapter 19 (`chapter~\ref{ch:19_PFCluster}`; V1 cited
  `sec:19_phase2`).

### Step 4: PUPPI jets

- `miniAOD_tools.py` 411; L1FastJet of `AK4PFPuppi` = "1": N section 2 and the payload file; the bin ranges 3.66-2039.70
  and 11.02-223.13; 1.1312 -> 78.79 (0.987), 1.0182 -> 126.74 (1.093); 278.2 -> 324.6 GeV: N section 4. "Within 0.3 %":
  79.03 / 78.79 = 1.003. Raw values 73.62 and 69.65: "4 GeV apart".
- Figure 24.5 (`fig:24_steps`): `jec_24_JEC.pdf` page 4.

### Step 4, yellow: soft PUPPI jets, multiplied by 2.3, enter MiniAOD (release CMSSW_15_0_5)

- The constants, the switches, the two jets and the 9 / 5 / 3 count: the constants block; `miniAOD_tools.py` 424.

### Step 4, yellow: the uncertainty of a PUPPI jet is that of a CHS jet (release CMSSW_15_0_5, conddb)

- `cmp` and md5 of the two `Uncertainty` files: the constants block; 40 bins from -5.4 to 5.4: N section 1 and the
  file. $\pm$2.70 %, $\pm$2.86 %, $\pm$2.88 %: N section 5. The `L2Relative` files differ (md5 above), and so do the
  `L1FastJet` files (CHS: 82 bins, PUPPI: "1").

### Step 4, red: PUPPI jets, no pileup level, and a factor that does not know the pileup (release CMSSW_15_0_5, conddb)

- `miniAOD_tools.py` 411; `applyDeepBtagging_cff.py` 71, 102; `applySubstructure_cff.py` 54, 65, 105; the
  `JetCorrFactorsProducer` levels of both configurations: the module comparison. L1FastJet "1" for `AK4PFPuppi` and
  `AK8PFPuppi` in both tags: the payload text of both tags (V1 companion, `cmp` of the files). 1.1316: the two-tag block
  (the PUPPI factor has no rho: the same at any pileup). `Puppi_cff.py` 74-100 and the `puppi` DIFF: the module
  comparison.

### Ledger and display

- Table 24.2 (`tab:24_ledger`): L sections 1 and 2. 27 380.0 GeV in the 64 jets beyond $|\eta| = 3$: N section 2.
- Figure 24.6 (`fig:24_jets`): `jec_24_JEC.pdf` page 5.

### Moved, condensed or dropped from the V1 chapter

- The V1 section "The corrections, level by level" (24.3.1-24.3.4) became the four steps, with the same labels:
  `sec:24_pat` (Step 1), `sec:24_l1` (Step 2), `sec:24_l2l3` (Step 3), `sec:24_puppi` (Step 4). The V1 table "at a glance"
  (`tab:24_glance`) was dropped (the same numbers as the ledger and the steps); the chain figure `fig:24_chain` is
  replaced by the four-step figure under the same label. The figures are now pages of `jec_24_JEC.pdf` (Rule E), not
  the PNGs.
- Labels kept: `ch:24_JEC`, `fig:24_chain`, `sec:24_pat`, `tab:24_payloads`, `sec:24_l1`, `fig:24_l1`, `sec:24_l2l3`,
  `fig:24_l2pt`, `fig:24_l2eta`, `sec:24_puppi`, `fig:24_steps`, `tab:24_ledger`, `fig:24_jets`. Removed:
  `sec:24_numbers` (the V1 section; its content is in the steps), `sec:24_ledger` (B4 has no label), `sec:24_phase2` (the
  section is gone, its problems are the red boxes), `tab:24_glance`. New: none.
- "Open problems for Phase-2" went into the red boxes: P1 split, the Winter22Run3 payloads and the modules SAME into
  Step 1 red, the relative correction of a Run-3 endcap (HGCAL) into Step 3 red; P2 (rho range 70 GeV) into Step 2 red;
  P3 (CHS beyond 2.4, tracks in the HF) into Step 2, second red box; P4 (PUPPI) into Step 4 red. The opening sentence of
  V1 24.5 ("this section describes CMSSW_15_0_5 ...") is Rule D6 and the first paragraph of this companion. V1 cited
  `section~\ref{sec:19_phase2}` for HGCAL and TICL: now `chapter~\ref{ch:19_PFCluster}`.
- New boxes (not in V1): Step 1 grey (factorised, cumulative), Step 1 yellow 1 (Winter23 against the 2024-2025
  conditions), yellow 2 (`jecFactor`), yellow 3 (the payload files); Step 2 grey (why the offset is not rho A), yellow
  1 (the vertices), yellow 2 (eight rho); Step 4 yellow 1 (soft PUPPI jets), yellow 2 (the PUPPI uncertainty).
- Corrected against V1: the Phase-2 $\bar b$ offset at our rho is 22.33 GeV (V1: 22.4, from rounded jet values); the
  V1 companion named the recoParams label `updatedPatJetCorrFactorsTransientCorrectedSlimmedDeepFlavour`, which is not
  in the configuration (Overview).
- Found wrong elsewhere (not edited here): `test/24_JEC/run_24_JEC.sh` header lines 3-8 (the V1 layout "24.3.1 ...",
  "Rule L2"), 12 and 33 ("Rule H", "Rule E" in their V1 meaning), 24 (pages "l1, l2pt, l2eta, steps, etaphi": the last
  page is `jets`); lines 66-67 asked recoParams for `updatedPatJetCorrFactorsTransientCorrectedSlimmedDeepFlavour`, not in the
  configuration (fixed on 13 December 2026: the label is `patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour`,
  `params_24_JEC.txt` remade).
