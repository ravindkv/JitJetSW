# [E-] Chapter 29, NanoAOD: technical companion

The technical companion of `doc/chapter/chapter_29_NanoAOD.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6). The Phase-2
configurations of the red boxes are written by `cmsDriver.py --no_exec` into a scratch directory `S=/tmp/$USER/nano29`
(`mkdir -p $S`) and loaded in Python: nothing of Phase-2 runs. `conddb` needs the same environment (its output carries
colour codes: the scripts strip them).

What is new here and explained here: the NANO job of the book (step9: `-s NANO`, `--datatier NANOAODSIM`,
`--eventcontent NANOAODSIM`), the small job `29_NanoAOD/fullPrecision_29_NanoAOD_cfg.py` (every precision at -1), the
release script `PhysicsTools/NanoAOD/test/inspectNanoFile.py`, and the scripts `29_NanoAOD/nano_29_NanoAOD.py` and
`29_NanoAOD/nanoPages_29_NanoAOD.py`. Explained elsewhere and only pointed to: `--era`, `--conditions`, `--geometry`
in `chapter_08_PU.md`; `--filein`, `--fileout`, `-n -1`, `--python_filename`, `--no_exec` in the earlier companions
(`chapter_08_PU.md`, `chapter_13_FED.md`, `chapter_15_CaloHit.md`); the FWLite helper `common/recoParams.py` and
`common/recoDisplay.py` in `chapter_15_CaloHit.md`; the PAT job (step8) that made the input in `chapter_24_JEC.md`; the
MiniAOD content and its packing in `chapter_28_MiniAOD.md`; the HLT job and its `TriggerResults` in `chapter_14_HLT.md`.

One sample, the mixed event. The NANO file was made on 12 December 2026 (log `out/step9_NANO_29_NanoAOD.log`, the
input opened at 13:03:57 and closed at 13:04:20). Chapter 30 runs the same job on its second event (`test/TTbar/29_NanoAOD/out/`).

## Overview

```mermaid
flowchart LR
  in["24_JEC/out/step8_MINIAOD_24_JEC.root<br/>slimmedJetsPuppi (9), slimmedJets (9), slimmedGenJets (27),<br/>prunedGenParticles (114), packedPFCandidates (2667),<br/>slimmedMETsPuppi, slimmedMETs, TriggerResults, gtStage2Digis"] --> drv
  drv["cmsDriver.py step9 -s NANO<br/>NANOAODSIM"] --> cfg["29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py"]
  cfg --> run["cmsRun: 76 table producers<br/>+ NanoAODOutputModule"]
  run --> out["out/step9_NANO_29_NanoAOD.root<br/>tree Events: 68 tables, 2055 branches"]
  cfg --> full["fullPrecision_29_NanoAOD_cfg.py<br/>every precision -1"] --> outf["out/step9_NANOfull_29_NanoAOD.root"]
  out --> insp["inspectNanoFile.py (release)"] --> inspt["size_29_NanoAOD.md, doc_29_NanoAOD.md"]
  cfg --> par["common/recoParams.py"] --> part["params_29_NanoAOD.txt"]
  out --> ana["29_NanoAOD/nano_29_NanoAOD.py<br/>(PyROOT + FWLite)"]
  outf --> ana
  in --> ana
  cfg --> ana
  ana --> anat["nano_29_NanoAOD.txt, ledger_29_NanoAOD.txt,<br/>vectors_29_NanoAOD.txt"]
  anat --> pages["29_NanoAOD/nanoPages_29_NanoAOD.py"] --> pdf["nano_29_NanoAOD.pdf (tables, precision, event)<br/>+ 3 PNG pages"]
  drv --> next["chapter 30: the same job<br/>on its ttbar event (test/TTbar)"]
```

One `cmsDriver.py` command writes the configuration of the NANO job and one `cmsRun` job runs it on the MiniAOD file of
chapter 24. A second, small `cmsRun` job runs the same configuration with every precision at -1 (the reference of the
rounding). The release script `inspectNanoFile.py` lists the size and the documentation of every branch,
`recoParams.py` prints the effective parameters of the table producers, and two scripts compute the numbers
(`nano_29_NanoAOD.py`) and draw the pages (`nanoPages_29_NanoAOD.py`).

### How to run

    ./29_NanoAOD/run_29_NanoAOD.sh            # the chapter: the NANO job (kept if it exists), the full-precision job, the analysis

`run_29_NanoAOD.sh` takes `YEAR=2025` (and from it `CONDITIONS`, `ERA`), `GEOMETRY`, `PU=60`, `BUNCHES=-12,3` and
`PTHATMIN` (the last three only in the label of the pages) from `common/jitjet_common.sh`; its own variable is
`REUSE=1` (keep an existing NANO file; `REUSE=0` runs the NANO job again, under a minute); the common ones are `RUN=0`
(only write the configuration) and `ANALYZE=0` (skip the full-precision job and the analysis). Its header comments
still describe the V1 layout (`29.3.1` ...; see the end of this file).

### The cmsDriver.py command

Copied from the header of the generated configuration (`$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
cd $J/test/29_NanoAOD/out
cmsDriver.py step9 --filein file:$J/test/24_JEC/out/step8_MINIAOD_24_JEC.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 \
  -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM --fileout file:step9_NANO_29_NanoAOD.root \
  --python_filename $J/test/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py --no_exec
```

| argument | what it does |
|---|---|
| `-s NANO` | NEW: the step `NANO` of `PhysicsTools/NanoAOD/python/nano_cff.py` (`nanoTableTaskCommon`, lines 60-73, and the MC tables): the table producers and their inputs (the process is called `NANO`). It is the NANO part of step 3 of the 2025 RelVals (`upgradeStepDict['RecoNano']` in `Configuration/PyReleaseValidation/python/relval_steps.py`, lines 4881-4887, `-s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO,...`); the book runs it alone on the MiniAOD of chapter 24, as `upgradeStepDict['Nano']` (lines 4872-4879) does on `step3_inMINIAODSIM.root`. |
| `--datatier NANOAODSIM` | NEW: the data tier written in the output file. |
| `--eventcontent NANOAODSIM` | NEW: the output module `NANOAODSIMoutput` of type `NanoAODOutputModule`, which writes the flat tree `Events` (the RelVals write `NANOEDMAODSIM`, the same tables as EDM products, `PoolOutputModule`); its keep list: `drop *`, `keep nanoaodFlatTable_*Table_*_*`, `keep edmTriggerResults_*_*_*`, `keep String_*_genModel_*`, `keep nanoaodMergeableCounterTable_*Table_*_*`, `keep nanoaodUniqueString_nanoMetadata_*_*` (Step 1, red 1 block). |
| every other argument | as in `chapter_24_JEC.md` (step8) and `chapter_08_PU.md`. |

### The cmsRun jobs

```bash
cd $J/test/29_NanoAOD/out
cmsRun ../step9_NANO_29_NanoAOD_cfg.py > step9_NANO_29_NanoAOD.log 2>&1
cmsRun ../fullPrecision_29_NanoAOD_cfg.py cfg=$J/test/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py \
  output=step9_NANOfull_29_NanoAOD.root > fullPrecision_29_NanoAOD.log 2>&1
```

`fullPrecision_29_NanoAOD_cfg.py` executes the cmsDriver configuration, sets the `precision` of every variable of the
PSets `variables` and `externalVariables` of every producer to -1 (also of the producers that do not run), and writes
the flat file under another name. Its first line of output (`fullPrecision_29_NanoAOD.log`):

```
fullPrecision: variables set to precision -1, by their default precision: 6: 34, 7: 1, 8: 54, 10: 324, 12: 69, 13: 4, 14: 23, 16: 8, ?((abs(pdgId)==6 || abs(pdgId)>1000000) && statusFlags().isLastCopy())?20:8: 1
```

The configuration in full:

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

### The analysis of the chapter: the numbers, the display and the ledger (B4)

```bash
cd $J/test/29_NanoAOD/out
python3 $CMSSW_RELEASE_BASE/src/PhysicsTools/NanoAOD/test/inspectNanoFile.py step9_NANO_29_NanoAOD.root \
  --sizemd size_29_NanoAOD.md --docmd doc_29_NanoAOD.md > inspect_29_NanoAOD.log
python3 ../../common/recoParams.py ../step9_NANO_29_NanoAOD_cfg.py jetPuppiTable jetMCTable genJetTable \
  genJetFlavourTable genParticleTable finalGenParticles puppiMetTable rawPuppiMetTable pfmetTable metMCTable \
  corrT1METJetPuppiTable vertexTable rhoTable puTable triggerObjectTable l1bits > params_29_NanoAOD.txt
python3 ../nano_29_NanoAOD.py step9_NANO_29_NanoAOD.root step9_NANOfull_29_NanoAOD.root \
  ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../step9_NANO_29_NanoAOD_cfg.py ledger_29_NanoAOD.txt \
  vectors_29_NanoAOD.txt > nano_29_NanoAOD.txt
python3 ../nanoPages_29_NanoAOD.py vectors_29_NanoAOD.txt $PWD/nano_29_NanoAOD.pdf "<label>" > nanopages_29_NanoAOD.log
```

- `nano_29_NanoAOD.py` (PyROOT on the two flat files, FWLite on the MiniAOD):
  - section 1, the tables: the branches of `Events` grouped by table (the prefix before `_`; `nX` is the counter of
    table X; the event header `run`, `luminosityBlock`, `event`, `bunchCrossing`, `orbitNumber`, `genWeight` apart);
    the kind (collection: has a counter; trigger bits: `HLT`, `L1`, `Flag`, `DST`, `Dataset`; else one row); the bytes
    of the numbers of our event (`GetLeaf(b).GetLen()` times the size of the type) and the compressed bytes
    (`GetZipBytes`); the producers of each table, those that run: the modules of the paths of `process.schedule_()`
    and of its tasks (`process.tasks_()` would also give `jetTable`, Step 1 yellow 1). "Table producers" are counted
    as the producers with `Table` or `table` in their label. It also prints whether a table `JetCHS` is in the file: no
    such table exists in this release (the CHS table is named `Jet`; see the end of this file).
  - section 2, the precision: for every `Float_t` branch the precision of its variable in the configuration
    (`variables` and `externalVariables` of the producers that run; "code" when none), the bits of the mantissa the
    stored values use (23 minus the trailing zeros), and the largest relative change against the full-precision file.
  - section 3, the event: the jets matched to `slimmedJetsPuppi`, the dropped ones, `CorrT1METJet`, `GenJet`, `GenPart`
    in full, the MET tables against `slimmedMETsPuppi` and `slimmedMETs`, the bits that are true, `TrigObj` with the
    nearest jet, pileup, vertices, rho, leptons. The singletons of type `UChar_t` (`PV_npvs`) are read with
    `GetLeaf(b).GetValue(0)` (Step 3, yellow 3).
  - it writes `ledger_29_NanoAOD.txt` and `vectors_29_NanoAOD.txt` (S: tables; P: float branches; J: jets; D: dropped
    jets; G: generator jets; M: MET; T: trigger objects; E: electrons).
- `nanoPages_29_NanoAOD.py` (with `common/recoDisplay.py`) draws `nano_29_NanoAOD.pdf`, pages 1 `tables`, 2
  `precision`, 3 `event`, and the PNGs `nano_29_NanoAOD_<page>_run1_event1.png`; the .tex uses the PDF pages 1 and 2
  and the PNG of the event. The titles of pages 1 and 2 are "Step 1: ..." and "Step 2: ..." (the V1 numbers "29.3.1"
  and "29.3.2" until 14 December 2026).

## Step 1: the NANO job and its tables

```mermaid
flowchart LR
  sj["slimmedJetsPuppi (9)"] --> cf["jetPuppiCorrFactorsNano<br/>JetCorrFactorsProducer (PhysicsTools/PatAlgos)<br/>AK4PFPuppi L1FastJet L2Relative L3Absolute L2L3Residual"]
  sj --> up["updatedJetsPuppi<br/>PATJetUpdater"]
  cf --> up --> ud["updatedJetsPuppiWithUserData<br/>PATJetUserDataEmbedder"] --> fj["finalJetsPuppi<br/>PATJetRefSelector, pt &gt; 15"]
  fj --> lo["linkedObjects<br/>PATObjectCrossLinker (PhysicsTools/NanoAOD)"]
  lo --> jt["jetPuppiTable (Jet)<br/>SimplePATJetFlatTableProducer"]
  lo --> mc["jetMCTable (Jet, extension)"]
  ud --> ct["corrT1METJetPuppiTable (CorrT1METJet)<br/>pt &lt; 15"]
  tr["TriggerResults (HLT, PAT, ...)"] --> om
  gt["gtStage2Digis"] --> l1["l1bits<br/>L1TriggerResultsConverter"] --> om
  jt --> om["NANOAODSIMoutput<br/>NanoAODOutputModule (PhysicsTools/NanoAOD)<br/>+ TriggerOutputBranches"]
  mc --> om
  ct --> om
  om --> ev["tree Events: 68 tables, 2055 branches"]
```

### The commands

The cmsDriver command and the NANO cmsRun job of the Overview. Release lines (relative to `$CMSSW_RELEASE_BASE/src`):
`PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` (10 the comment "Safe to always add 'L2L3Residual' as MC contains
dummy L2L3Residual corrections (always set to 1)", 12-19 `jetPuppiCorrFactorsNano` with `levels` at 13-16 and
`payload = 'AK4PFPuppi'` at 17, 46-49 `finalJetsPuppi` with `cut = "pt > 15"` at 48, 52-55 `jetPuppiTable`, `name =
"Jet"`, doc "slimmedJetsPuppi, i.e. ak4 PFJets Puppi with JECs applied, after basic selection", 72-99 the $b$-tag
variables with their guards `?x>0?x:-1`, 81 `btagUParTAK4B` with `precision=12`, 87 `btagUParTAK4UDG` = probu + probd +
probg without a guard, 100 `puIdDisc`, 108 `rawFactor` (precision 6), 134 `jetPuppiTable.variables.pt.precision=10`,
206-219 `corrT1METJetPuppiTable` with the cut `pt<15 && abs(eta)<9.9`, 212 `rawPt` (precision 10));
`PhysicsTools/NanoAOD/python/jetsAK4_CHS_cff.py` (72-75 `jetTable`, `name = "Jet"`, doc "slimmedJets, i.e. ak4 PFJets
CHS with JECs applied, after basic selection", 77 `bRegCorr`, 106 `btagUParTAK4B` with `precision=10`, 112 `UDG`, 143
`pt.precision=10`); `PhysicsTools/NanoAOD/python/nano_cff.py` (4-5 the imports of both files, 60-73
`nanoTableTaskCommon` with `jetPuppiTablesTask`, 75-82 the Run-2 copy, 79 `.replace(jetPuppiTablesTask,
jetTablesTask)` under `run2_nanoAOD_ANY`); `PhysicsTools/NanoAOD/plugins/TriggerOutputBranches.cc` (35-39 the version
`_v` stripped for `HLT`, `L1` and `Scouting` names, 41-42 the test `name.compare(0, 3, "HLT") == 0 ||
name.compare(0, 4, "Flag") == 0 || name.compare(0, 2, "L1") == 0 || name.find("Scouting") != std::string::npos`);
`PhysicsTools/NanoAOD/python/triggerObjects_cff.py` (441-445 `l1bits`, `L1TriggerResultsConverter` on
`gtStage2Digis`, `storeUnprefireableBits = True`); `RecoBTag/ONNXRuntime/plugins/UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc`
(137 `std::vector<float> outputs(flav_names_.size(), -1.0);`); `PhysicsTools/NanoAOD/python/globals_cff.py` (34
`puTable`, 37 `zbins`).

For the red boxes: `Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py` (2974-2981 the '2025' key,
`ScenToRun` `['GenSim','Digi','RecoNano','HARVESTNano','ALCA']`; 3171-3177 the 'Run4D110' key, `ScenToRun`
`['GenSimHLBeamSpot','DigiTrigger','RecoGlobal', 'HARVESTGlobal', 'ALCAPhase2']`);
`Configuration/PyReleaseValidation/python/relval_steps.py` (4728 `DigiTrigger` `-s
DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:%s`; 4770-4776 `RecoGlobal` `-s
RAW2DIGI,RECO,RECOSIM,PAT,VALIDATION:...,DQM:...`, no NANO; 4872-4879 `Nano`; 4881-4887 `RecoNano`, eventcontent
`RECOSIM,MINIAODSIM,NANOEDMAODSIM,DQM`); `Configuration/Eras/python/Era_Phase2_cff.py` (23 `Phase2 =
cms.ModifierChain(Run3_noMkFit.copyAndExclude([...]), ...`); `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py`
(489-493 "# EGamma objects from HGCal are not yet in GED / # so add companion collections for Phase-II MiniAOD
production", `phase2_hgcal.toModify(task, func=lambda t: t.add(process.slimmedEgammaHGCTask))`);
`PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py` (220-222 `keep *_slimmedElectronsHGC_*_*`, `keep
*_slimmedPhotonsHGC_*_*` under `phase2_hgcal`; 224-226 `keep *_offlineSlimmedPrimaryVertices4D_*_*` under
`phase2_timing`); `L1Trigger/Configuration/python/SimL1Emulator_cff.py` (62 `_phase2_siml1emulator =
SimL1EmulatorTask.copy()`, 279 `phase2_trigger.toReplaceWith( SimL1EmulatorTask , _phase2_siml1emulator)`);
`L1Trigger/Configuration/python/Phase2GTMenus/SeedDefinitions/step1_2024/l1tGTMenu_hadr_metSeeds_cff.py` (27
`pSinglePuppiJet230 = cms.Path(SinglePuppiJet230)`); `Configuration/HLT/python/autoHLT.py` (16 `'relval2025' :
'2025v10'`, 17 `'relvalRun4' : '75e33'`).

### Our analysis code

The tables, their bytes and producers: `nano_29_NanoAOD.py` section 1 (Overview). The trees of the file and the row of
`Jet` (worked example of the .tex):

```bash
python3 - 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, os, ROOT
# the trees of the NANO file, and the bytes of a row of the table Jet (the type of each Jet_ branch)
f = ROOT.TFile.Open(sys.argv[1]); print('file %d B' % os.path.getsize(sys.argv[1]))
for k in f.GetListOfKeys():
    o = f.Get(k.GetName())
    if isinstance(o, ROOT.TTree):
        print('tree %-16s entries %6d  compressed %8d B  uncompressed %9d B' % (k.GetName(), o.GetEntries(), o.GetZipBytes(), o.GetTotBytes()))
t = f.Get('Events'); t.GetEntry(0)
size = {'Float_t': 4, 'Int_t': 4, 'Short_t': 2, 'UChar_t': 1, 'Bool_t': 1}
types = {}
for b in t.GetListOfBranches():
    if b.GetName().startswith('Jet_'):
        ty = b.GetLeaf(b.GetName()).GetTypeName(); types[ty] = types.get(ty, 0) + 1
row = sum(size[k] * v for k, v in types.items())
print('Jet: %d variables %s, a row %d B; nJet = %d (%s): %d x %d + 4 = %d B'
      % (sum(types.values()), types, row, t.nJet, t.GetLeaf('nJet').GetTypeName(), t.nJet, row, t.nJet * row + 4))
print('Jet_jetId in the file:', bool(t.GetBranch('Jet_jetId')))
EOF
```

prints

```
file 2493937 B
tree Events           entries      1  compressed   207059 B  uncompressed    207066 B
tree LuminosityBlocks entries      1  compressed      622 B  uncompressed       622 B
tree Runs             entries      1  compressed      854 B  uncompressed       854 B
tree MetaData         entries      1  compressed      566 B  uncompressed      1245 B
tree ParameterSets    entries  10815  compressed  2211973 B  uncompressed  10166590 B
Jet: 68 variables {'UChar_t': 7, 'Short_t': 8, 'Int_t': 2, 'Float_t': 51}, a row 235 B; nJet = 5 (Int_t): 5 x 235 + 4 = 1179 B
Jet_jetId in the file: False
```

The two tables called `Jet` (yellow 1): the configuration of the book loaded in Python, the producers whose table is
named `Jet`, in `process.tasks_()` and in the schedule:

```bash
python3 - 29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py <<'EOF' 2>/dev/null
import sys, importlib.util
# the producers of a table named Jet in the configuration of the book: in the schedule (its paths and their tasks) or not
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
run = set()
for path in p.schedule_(): run |= set(path.moduleNames())
for t in p.schedule_()._tasks: run |= set(t.moduleNames())
intasks = set()
for t in p.tasks_().values(): intasks |= set(t.moduleNames())
tab = [l for l, x in p.producers_().items() if 'Table' in l or 'table' in l]
print('producers with Table/table in the label: %d, run: %d' % (len(tab), len([l for l in tab if l in run])))
for l, x in sorted(p.producers_().items()):
    if hasattr(x, 'name') and hasattr(x.name, 'value') and x.name.value() == 'Jet':
        u = getattr(x.variables, 'btagUParTAK4B', None)
        print('%-14s src %-28s extension %-5s in tasks_() %-5s run %-5s UParTB precision %-4s bRegCorr %s'
              % (l, x.src.value(), x.extension.value(), l in intasks, l in run, u.precision.value() if u else '-',
                 hasattr(x, 'externalVariables') and hasattr(x.externalVariables, 'bRegCorr')))
EOF
```

prints (the loading messages of the configuration removed)

```
producers with Table/table in the label: 107, run: 76
jetMCTable     src linkedObjects:jets           extension True  in tasks_() True  run True  UParTB precision -    bRegCorr False
jetPuppiTable  src linkedObjects:jets           extension False in tasks_() True  run True  UParTB precision 12   bRegCorr False
jetTable       src linkedObjects:jets           extension False in tasks_() True  run False UParTB precision 10   bRegCorr True
```

The UParT classes of the five jets (yellow 2):

```bash
python3 - 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, ROOT
# the UParT classes of the five jets: the guarded B score, the raw class probb and the unguarded sum UDG; DeepJet B
f = ROOT.TFile.Open(sys.argv[1]); t = f.Get('Events'); t.GetEntry(0)
for i in range(t.nJet):
    print('jet %d eta %7.3f  UParTB %8.4f  probb %8.4f  UDG %8.4f  1-UDG %7.4f  DeepFlavB %.4f'
          % (i, t.Jet_eta[i], t.Jet_btagUParTAK4B[i], t.Jet_btagUParTAK4probb[i], t.Jet_btagUParTAK4UDG[i],
             1 - t.Jet_btagUParTAK4UDG[i], t.Jet_btagDeepFlavB[i]))
EOF
```

prints

```
jet 0 eta  -3.753  UParTB  -1.0000  probb  -1.0000  UDG  -3.0000  1-UDG  4.0000  DeepFlavB 0.0178
jet 1 eta  -1.575  UParTB   0.4951  probb   0.3184  UDG   0.0010  1-UDG  0.9990  DeepFlavB 0.6221
jet 2 eta   1.165  UParTB   0.0087  probb   0.0075  UDG   0.6635  1-UDG  0.3365  DeepFlavB 0.0177
jet 3 eta  -2.664  UParTB  -1.0000  probb  -1.0000  UDG  -3.0000  1-UDG  4.0000  DeepFlavB 0.0939
jet 4 eta  -2.710  UParTB  -1.0000  probb  -1.0000  UDG  -3.0000  1-UDG  4.0000  DeepFlavB 0.0958
```

The trigger paths of the event and the trigger bits of NanoAOD (yellow 3):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, re, collections, ROOT
from DataFormats.FWLite import Events, Handle
# the paths of the HLT TriggerResults of the MiniAOD by prefix (all / accepted) and the trigger branches of NanoAOD
ev = Events(sys.argv[1]); h = Handle('edm::TriggerResults')
for e in ev:
    e.getByLabel(('TriggerResults', '', 'HLT'), h); tr = h.product(); names = e.object().triggerNames(tr)
    allp = [(names.triggerName(i), tr.accept(i)) for i in range(tr.size())]
    break
pre = lambda n: re.match(r'[A-Za-z0-9]+?(?=_|$)', n).group(0)
c = collections.Counter(pre(n) for n, a in allp); ca = collections.Counter(pre(n) for n, a in allp if a)
print('MiniAOD TriggerResults HLT: %d paths, %d accepted' % (len(allp), sum(ca.values())))
print('   by prefix (all/accepted):', ', '.join('%s %d/%d' % (k, c[k], ca[k]) for k, _ in c.most_common()))
f = ROOT.TFile.Open(sys.argv[2]); t = f.Get('Events'); t.GetEntry(0)
nb = {}
for b in t.GetListOfBranches():
    n = b.GetName(); k = pre(n)
    if k in ('HLT', 'DST', 'Dataset', 'L1', 'Flag') and b.GetLeaf(n).GetTypeName() == 'Bool_t':
        nb.setdefault(k, []).append((n, bool(b.GetLeaf(n).GetValue(0))))
print('NanoAOD bits (all/true):', ', '.join('%s %d/%d' % (k, len(v), sum(a for _, a in v)) for k, v in nb.items()))
strip = lambda n: re.sub(r'_v\d+$', '', n)
nano = set(n for v in nb.values() for n, _ in v)
for k in ('DST', 'Dataset'):
    acc = [strip(n) for n, a in allp if a and pre(n) == k]
    print('%s accepted in MiniAOD: %d, written in NanoAOD: %s; accepted and not written: %d %s'
          % (k, len(acc), [n for n in acc if n in nano], len([n for n in acc if n not in nano]), [n for n in acc if n not in nano][:4]))
print('accepted Dataset_ paths with JetMET:', [strip(n) for n, a in allp if a and n.startswith('Dataset_JetMET')])
print('Dataset_ in NanoAOD:', [n for n, _ in nb['Dataset']], '; DST_ in MiniAOD not in NanoAOD:',
      [strip(n) for n, a in allp if pre(n) == 'DST' and strip(n) not in nano])
EOF
```

prints

```
MiniAOD TriggerResults HLT: 898 paths, 103 accepted
   by prefix (all/accepted): HLT 733/29, Dataset 99/43, MC 26/18, DST 21/4, AlCa 11/7, DQM 3/0, Status 2/1, HLTriggerFirstPath 1/0, HLTriggerFinalPath 1/0, ScoutingPFOutput 1/1
NanoAOD bits (all/true): L1 469/54, Flag 27/26, DST 19/2, HLT 733/29, Dataset 2/1
DST accepted in MiniAOD: 4, written in NanoAOD: ['DST_PFScouting_CICADAVLoose', 'DST_PFScouting_ZeroBias']; accepted and not written: 2 ['DST_ZeroBias', 'DST_Physics']
Dataset accepted in MiniAOD: 43, written in NanoAOD: ['Dataset_ScoutingPFRun3']; accepted and not written: 42 ['Dataset_AlCaLowPtJet', 'Dataset_AlCaLumiPixelsCountsExpress', 'Dataset_AlCaLumiPixelsCountsPrompt', 'Dataset_AlCaP0']
accepted Dataset_ paths with JetMET: ['Dataset_JetMET0', 'Dataset_JetMET1']
Dataset_ in NanoAOD: ['Dataset_ScoutingPFMonitor', 'Dataset_ScoutingPFRun3'] ; DST_ in MiniAOD not in NanoAOD: ['DST_ZeroBias', 'DST_Physics']
```

The release workflows (red 1); `runTheMatrix.py -n` lists the workflows and runs nothing:

```bash
runTheMatrix.py -w upgrade -n > $S/rtm_upgrade.txt 2>&1
python3 - $S/rtm_upgrade.txt <<'EOF'
import sys, re
# the upgrade workflows of the release (runTheMatrix -n lists them, runs nothing): Phase-2 (_Run4D) and 2025, with a NANO step
wf = [l.split()[:2] for l in open(sys.argv[1]) if re.match(r'^\d+\.\d+ \S', l)]
for tag in ('_Run4D', '_2025'):
    w = [(n, s) for n, s in wf if tag in s]
    nano = [(n, s) for n, s in w if 'Nano' in s]
    print('%-7s %6d workflows, %5d with a Nano step' % (tag, len(w), len(nano)))
for n, s in wf:
    if n in ('16834.0', '29634.0'): print(n, s)
EOF
```

prints

```
_Run4D   79160 workflows,     0 with a Nano step
_2025     2913 workflows,  2767 with a Nano step
16834.0 TTbar_14TeV_TuneCP5_2025_GenSim+Digi_2025+RecoNano_2025+HARVESTNano_2025+ALCA_2025
29634.0 TTbar_14TeV_TuneCP5_Run4D110_GenSimHLBeamSpot14+DigiTrigger_Run4D110+RecoGlobal_Run4D110+HARVESTGlobal_Run4D110+ALCAPhase2_Run4D110
```

The NANO step in the Phase-2 era (red 1): the effective configurations of the Phase-2 and the 2025 RECO+PAT+NANO
chains, of the Phase-2 NANO step alone, and the step9 configuration of the book, written by `cmsDriver.py --no_exec`;
for every module of `nanoAOD_step` (its tasks included) the md5 of `dumpPython()`, the NANO and MINIAOD output
commands, and the md5 of a few modules that make the inputs of the tables (one Python process per configuration: a
second `cms.Process` with other modifiers cannot be made in the same process):

```bash
S=/tmp/$USER/nano29; mkdir -p $S
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT,NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename $S/p2_recopatnano_cfg.py --no_exec > $S/p2_driver.log 2>&1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT,NANO --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM,NANOAODSIM \
  --eventcontent FEVTDEBUGHLT,MINIAODSIM,NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename $S/r3_recopatnano_cfg.py --no_exec > $S/r3_driver.log 2>&1
cmsDriver.py step9 -s NANO --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 \
  --datatier NANOAODSIM --eventcontent NANOAODSIM -n 1 --filein file:dummy.root \
  --python_filename $S/p2_nano_cfg.py --no_exec > $S/p2nano_driver.log 2>&1
cp 29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py $S/book_cfg.py
for c in p2_recopatnano r3_recopatnano p2_nano book; do python3 - $S/${c}_cfg.py $S/$c.txt <<'EOF' > /dev/null 2>&1
# one configuration: every module of nanoAOD_step (tasks included) with the md5 of its dumpPython(), the NANO and the
# MINIAOD output commands, the md5 of a few modules that make the inputs of the tables
import sys, hashlib, importlib.util
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.process
names = sorted(p.nanoAOD_step.moduleNames())
with open(sys.argv[2], 'w') as out:
    for n in names:
        o = getattr(p, n)
        out.write('%s %s %s\n' % (n, o.type_(), hashlib.md5(o.dumpPython().encode()).hexdigest()))
    oc = [o for o in p.outputModules_().values() if 'NANOAOD' in o.label_()][0]
    out.write('OUTPUT %s\n' % ' '.join(oc.outputCommands))
    for n in ('unsortedOfflinePrimaryVertices', 'pileupJetIdPuppi', 'fixedGridRhoFastjetCentralChargedPileUp',
              'pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags',
              'pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags',
              'pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags',
              'pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags'):
        if hasattr(p, n):
            out.write('EXTRA %s %s\n' % (n, hashlib.md5(getattr(p, n).dumpPython().encode()).hexdigest()))
    mo = [o for o in p.outputModules_().values() if 'MINIAOD' in o.label_()]
    if mo: out.write('MINI %s\n' % ' '.join(mo[0].outputCommands))
print(len(names))
EOF
done
python3 - $S <<'EOF'
import sys, os
# compare the files written above: the modules of nanoAOD_step (label, type, md5), the NANO and MINIAOD output commands
d = sys.argv[1]
def rd(n):
    mods, extra, out = {}, {}, {}
    for l in open(os.path.join(d, n + '.txt')):
        w = l.split()
        if w[0] == 'EXTRA': extra[w[1]] = w[2]
        elif w[0] in ('OUTPUT', 'MINI'): out[w[0]] = w[1:]
        else: mods[w[0]] = w[2]
    return mods, extra, out
p2, r3, p2n, book = rd('p2_recopatnano'), rd('r3_recopatnano'), rd('p2_nano'), rd('book')
same = lambda a, b: [k for k in a if k in b and a[k] == b[k]]
print('nanoAOD_step modules: Phase-2 %d, 2025 %d, identical %d; NANO output commands identical: %s'
      % (len(p2[0]), len(r3[0]), len(same(p2[0], r3[0])), p2[2]['OUTPUT'] == r3[2]['OUTPUT']))
print('NANO output commands:', ' '.join(r3[2]['OUTPUT']))
print('the NANO-only job of Phase-2 against the step9 job of the book: %d and %d modules, identical %d'
      % (len(p2n[0]), len(book[0]), len(same(p2n[0], book[0]))))
print('the book against the 2025 RECO+PAT+NANO chain, differing:', sorted(k for k in book[0] if book[0][k] != r3[0].get(k)))
for k in p2[1]: print('input module %-68s %s' % (k, 'SAME' if p2[1][k] == r3[1][k] else 'DIFF'))
print('MINIAOD only in Phase-2:', sorted(set(p2[2]['MINI']) - set(r3[2]['MINI'])))
print('MINIAOD only in 2025:   ', sorted(set(r3[2]['MINI']) - set(p2[2]['MINI'])))
EOF
```

prints

```
nanoAOD_step modules: Phase-2 170, 2025 170, identical 170; NANO output commands identical: True
NANO output commands: drop * keep nanoaodFlatTable_*Table_*_* keep edmTriggerResults_*_*_* keep String_*_genModel_* keep nanoaodMergeableCounterTable_*Table_*_* keep nanoaodUniqueString_nanoMetadata_*_*
the NANO-only job of Phase-2 against the step9 job of the book: 170 and 170 modules, identical 170
the book against the 2025 RECO+PAT+NANO chain, differing: ['egmGsfElectronIDs', 'egmPhotonIDs', 'electronMVAValueMapProducer', 'photonMVAValueMapProducer']
input module unsortedOfflinePrimaryVertices                                       DIFF
input module pileupJetIdPuppi                                                     SAME
input module fixedGridRhoFastjetCentralChargedPileUp                              SAME
input module pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags      SAME
input module pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags SAME
input module pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags SAME
input module pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags       SAME
MINIAOD only in Phase-2: ['*_offlineSlimmedPrimaryVertices4D_*_*', '*_slimmedElectronsHGC_*_*', '*_slimmedPhotonsHGC_*_*']
MINIAOD only in 2025:    ['*_caloLayer1Digis_CICADAScore_*', 'L1CaloRegions_caloLayer1Digis_*_*']
```

(The four modules that differ between the book and the 2025 chain are the electron and photon identifications, which
the PAT step of the chain defines before NANO; in the book they come from the MiniAOD.)

The Phase-2 trigger job and the L1 menus (red 2): the `DigiTrigger` step of `Run4D110` written by `cmsDriver.py
--no_exec`, its schedule, the names that pass the test of `TriggerOutputBranches.cc`, the uGT, the source of the L1
menu, and `conddb`:

```bash
cmsDriver.py step2 -s DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:@relvalRun4 \
  --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 --geometry ExtendedRun4D110 \
  --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT -n 1 --filein file:dummy.root \
  --python_filename $S/p2_digitrigger_cfg.py --no_exec > $S/p2dt_driver.log 2>&1
```

```bash
python3 - $S/p2_digitrigger_cfg.py <<'EOF' 2>/dev/null | tail -7
import sys, re, collections, importlib.util
# the Phase-2 trigger job (DigiTrigger of Run4D110, cmsDriver --no_exec; nothing runs): its paths, the uGT, the L1 menu
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
sched = [x.label_() for x in p.schedule_()]
pre = lambda n: 'p (P2GT)' if re.match(r'^p[A-Z0-9]', n) else n.split('_')[0]
print('process %s, %d schedule entries: %s' % (p.name_(), len(sched), dict(collections.Counter(pre(n) for n in sched))))
print('L1T_ paths: %s ...' % ', '.join([n for n in sched if n.startswith('L1T_')][:3]))
nano = [n for n in sched if n.startswith(('HLT', 'Flag', 'L1')) or 'Scouting' in n]     # TriggerOutputBranches.cc, line 41
print('names that pass the NANO test: %d, prefixes %s; P2GT paths among them: %d'
      % (len(nano), sorted(set(n.split('_')[0] for n in nano)), len([n for n in nano if pre(n) == 'p (P2GT)'])))
step = lambda s: set(getattr(p, s).moduleNames()) if hasattr(p, s) else set()
print('simGtStage2Digis in L1simulation_step: %s; gtStage2Raw in digi2raw_step: %s'
      % ('simGtStage2Digis' in step('L1simulation_step'), 'gtStage2Raw' in step('digi2raw_step')))
menu = [n for n, x in list(p.es_sources_().items()) + list(p.es_producers_().items()) if 'Menu' in x.type_() or 'menu' in n.lower()]
print('ES sources/producers of an L1 menu: %s; GlobalTag %s, toGet: %s'
      % (menu or 'none', p.GlobalTag.globaltag.value(), sorted(set(x.record.value() for x in p.GlobalTag.toGet))))
EOF
for gt in 150X_mcRun4_realistic_v1 150X_mcRun3_2025_realistic_v1; do
  echo "$gt: $(conddb list $gt 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep L1TUtmTriggerMenuRcd | awk '{print $NF}')"
done
conddb list L1Menu_Collisions2023_v1_2_0_xml 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep 'L1TUtmTriggerMenu *$'
conddb list L1Menu_Collisions2025_v1_0_0_xml 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep 'L1TUtmTriggerMenu *$'
```

prints

```
process HLT, 103 schedule entries: {'digitisation': 1, 'L1TrackTrigger': 1, 'L1simulation': 1, 'Phase2L1GTProducer': 1, 'Phase2L1GTAlgoBlockProducer': 1, 'p (P2GT)': 41, 'digi2raw': 1, 'L1T': 16, 'HLT': 32, 'MC': 4, 'HLTriggerFinalPath': 1, 'HLTAnalyzerEndpath': 1, 'endjob': 1, 'FEVTDEBUGHLToutput': 1}
L1T_ paths: L1T_SinglePFPuppiJet230off, L1T_PFPuppiHT450off, L1T_PFPuppiMET220off ...
names that pass the NANO test: 52, prefixes ['HLT', 'HLTAnalyzerEndpath', 'HLTriggerFinalPath', 'L1T', 'L1TrackTrigger', 'L1simulation']; P2GT paths among them: 0
simGtStage2Digis in L1simulation_step: True; gtStage2Raw in digi2raw_step: True
ES sources/producers of an L1 menu: none; GlobalTag 150X_mcRun4_realistic_v1, toGet: ['SiPixelGenErrorDBObjectRcd', 'SiPixelLorentzAngleRcd', 'SiPixelLorentzAngleSimRcd', 'SiPixelTemplateDBObjectRcd', 'TrackerAlignmentErrorExtendedRcd', 'TrackerAlignmentRcd', 'TrackerSurfaceDeformationRcd']
150X_mcRun4_realistic_v1: L1Menu_Collisions2023_v1_2_0_xml
150X_mcRun3_2025_realistic_v1: L1Menu_Collisions2025_v1_0_0_xml
1            2023-06-13 14:12:00  f8bd8e767c60fea6f505142959b3782fdb0935fd  L1TUtmTriggerMenu   
1            2025-03-31 16:12:24  827616be10f2d1738bb0c01a0c741122471e836a  L1TUtmTriggerMenu   
```

## Step 2: the precision of a number

```mermaid
flowchart LR
  var["a variable of a table producer<br/>Var(expr, type, precision=p)<br/>(PhysicsTools/NanoAOD/python/common_cff.py)"] --> ft["nanoaod::FlatTable::addColumn<br/>(DataFormats/NanoAOD/interface/FlatTable.h)"]
  ft --> rnd["MiniFloatConverter::reduceMantissaToNbitsRounding(f, p)<br/>(DataFormats/Math/interface/libminifloat.h)"]
  rnd --> om["NANOAODSIMoutput<br/>NanoAODOutputModule"] --> f1["step9_NANO_29_NanoAOD.root"]
  cpp["precision set in the C++<br/>VertexTableProducer, TriggerObjectTableProducer, ..."] --> ft
  full["fullPrecision_29_NanoAOD_cfg.py<br/>precision = -1 everywhere"] --> om2["NanoAODOutputModule"] --> f2["step9_NANOfull_29_NanoAOD.root"]
  f1 --> cmp["nano_29_NanoAOD.py section 2"]
  f2 --> cmp
```

### The commands

The full-precision cmsRun job of the Overview. Release lines: `DataFormats/Math/interface/libminifloat.h` (62-74 the
rounding of the mantissa, 83 and 88 `reduceMantissaToNbitsRounding`); `DataFormats/NanoAOD/interface/FlatTable.h` (28
`return (bits_ > 0 ? MiniFloatConverter::reduceMantissaToNbitsRounding(val, bits_) : val);`, so -1 keeps the float);
`PhysicsTools/NanoAOD/python/common_cff.py` (40-43 `PTVars`: `pt` precision -1, `phi` 12; 45 `eta` 12; 48 `mass` 10);
`PhysicsTools/NanoAOD/python/met_cff.py` (54 `puppiMetTable` with `PTVars`); `PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py`
(108 `rawFactor = Var("1.-jecFactor('Uncorrected')",float,doc="1 - Factor to get back to raw pT",precision=6)`, 134
`pt.precision=10`, 212 `rawPt = Var("pt()*jecFactor('Uncorrected')",float,precision=10)`);
`PhysicsTools/NanoAOD/plugins/VertexTableProducer.cc` (117 `z` with 16 bits, 166 `OtherPV_z` with 8).

### Our analysis code

The precision of every float branch: `nano_29_NanoAOD.py` section 2 (Overview). The rounding by hand, for the worked
example (the grey box) and the numbers of the step, with the function of the release:

```bash
python3 - 29_NanoAOD/out/step9_NANO_29_NanoAOD.root 29_NanoAOD/out/step9_NANOfull_29_NanoAOD.root <<'EOF'
import sys, math, ROOT
# the rounding of NanoAOD by hand: the function of the release on the full-precision values of our b jet and the GenMET
ROOT.gSystem.Load('libDataFormatsMath'); ROOT.gInterpreter.Declare('#include "DataFormats/Math/interface/libminifloat.h"')
rnd = ROOT.MiniFloatConverter.reduceMantissaToNbitsRounding
fn, ff = [ROOT.TFile.Open(a) for a in sys.argv[1:3]]          # keep the files open: their trees die with them
tn, tf = fn.Get('Events'), ff.Get('Events')
for t in (tn, tf): t.GetEntry(0)
for br, i, p in (('Jet_pt', 1, 10), ('Jet_eta', 1, 12), ('Jet_rawFactor', 1, 6), ('GenMET_pt', None, 10)):
    full = getattr(tf, br)[i] if i is not None else getattr(tf, br)
    nano = getattr(tn, br)[i] if i is not None else getattr(tn, br)
    e = math.floor(math.log2(abs(full))); step = 2.0 ** (e - p)
    print('%-14s p=%2d  full %.6f  2^%d step %.6g  full/step %.2f -> %d x step = %.6f  release %.6f  NanoAOD %.6f  change %.1e (half step %.1e)'
          % (br, p, full, e, step, full / step, round(full / step), round(full / step) * step, rnd(full, p), nano, nano / full - 1, 2.0 ** -(p + 1)))
EOF
```

prints

```
Jet_pt         p=10  full 78.790489  2^6 step 0.0625  full/step 1260.65 -> 1261 x step = 78.812500  release 78.812500  NanoAOD 78.812500  change 2.8e-04 (half step 4.9e-04)
Jet_eta        p=12  full -1.575038  2^0 step 0.000244141  full/step -6451.36 -> -6451 x step = -1.574951  release -1.574951  NanoAOD -1.574951  change -5.5e-05 (half step 1.2e-04)
Jet_rawFactor  p= 6  full 0.115988  2^-4 step 0.000976562  full/step 118.77 -> 119 x step = 0.116211  release 0.116211  NanoAOD 0.116211  change 1.9e-03 (half step 7.8e-03)
GenMET_pt      p=10  full 37.456512  2^5 step 0.03125  full/step 1198.61 -> 1199 x step = 37.468750  release 37.468750  NanoAOD 37.468750  change 3.3e-04 (half step 4.9e-04)
```

The raw pT from `rawFactor` (yellow):

```bash
python3 - 29_NanoAOD/out/step9_NANO_29_NanoAOD.root 29_NanoAOD/out/step9_NANOfull_29_NanoAOD.root <<'EOF'
import sys, ROOT
# the raw pT an analysis gets from NanoAOD, pt*(1-rawFactor), against the file of full precision; CorrT1METJet_rawPt
fn, ff = [ROOT.TFile.Open(a) for a in sys.argv[1:3]]          # keep the files open: their trees die with them
tn, tf = fn.Get('Events'), ff.Get('Events')
for t in (tn, tf): t.GetEntry(0)
for i in range(tn.nJet):
    rn, rf = tn.Jet_pt[i] * (1 - tn.Jet_rawFactor[i]), tf.Jet_pt[i] * (1 - tf.Jet_rawFactor[i])
    print('Jet %d  rawFactor %.6f (full %.6f, x %.3f)  raw pT %8.4f (full %8.4f)  change %+.2f%%  pT change %+.3f%%'
          % (i, tn.Jet_rawFactor[i], tf.Jet_rawFactor[i], 1 / (1 - tf.Jet_rawFactor[i]), rn, rf, 100 * (rn / rf - 1), 100 * (tn.Jet_pt[i] / tf.Jet_pt[i] - 1)))
for i in range(tn.nCorrT1METJet):
    print('CorrT1METJet %d  rawPt %.4f (full %.4f)  change %+.3f%%' % (i, tn.CorrT1METJet_rawPt[i], tf.CorrT1METJet_rawPt[i], 100 * (tn.CorrT1METJet_rawPt[i] / tf.CorrT1METJet_rawPt[i] - 1)))
EOF
```

prints

```
Jet 0  rawFactor 0.017822 (full 0.017899, x 1.018)  raw pT 124.4910 (full 124.4718)  change +0.02%  pT change +0.008%
Jet 1  rawFactor 0.116211 (full 0.115988, x 1.131)  raw pT  69.6536 (full  69.6518)  change +0.00%  pT change +0.028%
Jet 2  rawFactor 0.107422 (full 0.107083, x 1.120)  raw pT  20.8640 (full  20.8757)  change -0.06%  pT change -0.018%
Jet 3  rawFactor 0.570312 (full 0.566692, x 2.308)  raw pT   7.3853 (full   7.4468)  change -0.83%  pT change +0.009%
Jet 4  rawFactor 0.570312 (full 0.566692, x 2.308)  raw pT   7.1637 (full   7.2265)  change -0.87%  pT change -0.034%
CorrT1METJet 0  rawPt 11.0078 (full 11.0093)  change -0.014%
CorrT1METJet 1  rawPt 9.5078 (full 9.5041)  change +0.039%
CorrT1METJet 2  rawPt 8.7266 (full 8.7294)  change -0.033%
CorrT1METJet 3  rawPt 5.9531 (full 5.9533)  change -0.003%
```

## Step 3: our event in NanoAOD

```mermaid
flowchart LR
  ud["updatedJetsPuppiWithUserData<br/>(userFloat pileupJetIdPuppi:fullDiscriminant, from PAT)"] --> jt["jetPuppiTable (Jet)<br/>rawFactor, fractions, multiplicities,<br/>b-tag scores, regressions, puIdDisc"]
  pu["slimmedAddPileupInfo"] --> put["puTable (Pileup)<br/>NPUTablesProducer (PhysicsTools/NanoAOD)"]
  pv["offlineSlimmedPrimaryVertices (50)"] --> put
  pv --> vt["vertexTable (PV, OtherPV, PVBS)<br/>VertexTableProducer"]
  rho["fixedGridRho* (6)"] --> rt["rhoTable (Rho)<br/>GlobalVariablesTableProducer"]
  trg["slimmedPatTrigger"] --> un["unpackedPatTrigger"] --> to["triggerObjectTable (TrigObj)<br/>TriggerObjectTableProducer"]
  met["slimmedMETsPuppi, slimmedMETs, genMET"] --> mt["puppiMetTable, pfmetTable, metMCTable, ...<br/>(10 MET tables)"]
  gen["prunedGenParticles (114)"] --> fg["finalGenParticles<br/>GenParticlePruner (13 rules)"] --> gp["genParticleTable (GenPart, 20)"]
  jt --> om["NanoAODOutputModule"]
  put --> om
  vt --> om
  rt --> om
  to --> om
  mt --> om
  gp --> om
```

### The commands

No new command: the tables of this step are made by the NANO job. Release lines: `PhysicsTools/NanoAOD/python/triggerObjects_cff.py`
(189-243 the `Jet` selection with 46 quality bits, 194 `skipObjectsNotPassingQualityBits = cms.bool(True)`, 238-240
bits 42-44 `min(path('HLT_PFJet*_v*'),filter('hltSinglePFJet*'))`, `min(path('HLT_PFJetFwd*_v*'),filter('hltSinglePFFwdJet*'))`,
`min(path('HLT_DiPFJetAve*_v*'),filter('hltDiPFJetAve*'))`); `PhysicsTools/NanoAOD/plugins/TriggerObjectTableProducer.cc`
(155 the skip); `PhysicsTools/NanoAOD/plugins/NPUTablesProducer.cc` (31 `refpvz` = z of the first vertex, 47 its
bin, 63-64 `if (std::abs(zpositions.back() - refpvz) < 0.1) pudensity++;  //N_PU/mm`, 69 `gpudensity /= (20.0 *
(*(zbin) - *(zbin - 1)));`, 97 doc "PU vertices / mm", 98 doc "Generator-level PU vertices / mm");
`PhysicsTools/NanoAOD/plugins/VertexTableProducer.cc` (113-156 the table `PV`: `ndof`, `x`, `y`, `z` (117, 16 bits),
`chi2`, `npvs` (123, `uint8_t`), `npvsGood` (124-125), `score` (126-127), `sumpt2`, `sumpx`, `sumpy`, no time; 158-159
`OtherPV` with `(*pvsIn).size() > 4 ? 3 : (*pvsIn).size() - 1` rows; 166-167 `z` and `score` with 8 bits);
`PhysicsTools/NanoAOD/plugins/JetIDValueMap.cc` (4 `typedef edm::FilterValueMapWrapper<PFJetIDSelectionFunctor,
std::vector<pat::Jet> > PatJetIDValueMapProducer;`; no NanoAOD python file and none of the four configurations of
Step 1 uses it); `PhysicsTools/SelectorUtils/interface/PFJetIDSelectionFunctor.h` (30-46 `enum Version_t`, the newest
`RUN3CHSruns2022FGruns2023CD`, `RUN3PUPPIruns2022FGruns2023CD`; 91-93 `else version_ = RUN3PUPPIruns2022FGruns2023CD;
//set RUN3PUPPIruns2022FGruns2023CD as default //this is extremely unsafe`; 101-102 `else quality_ = TIGHT;  //this is
extremely unsafe`; 382-399 `etaB = 2.6` (387) and the cuts `CHF`, `NCH` for $|\eta| \le$ `etaB`; 654-702 the PUPPI
regions, $|\eta| \le 2.6$ `nConstituents`, `NEF`, `NHF`; 2.6-2.7 `NHF_TR`, `NEF_TR`; 2.7-3.0 `NHF_EC`; > 3.0 `NHF_FW`,
`NEF_FW`, `nNeutrals_FW_L` (`nneutrals > cut`), `nNeutrals_FW_U`; 892-907 TIGHT: `CHF` 0.01 (Run 3), `NHF` 0.99
(2022FG/2023CD), `NEF` 0.9, `NCH` 0, `nConstituents` 1; 1007-1012 `RUN3PUPPIruns2022FGruns2023CD`: `NHF_TR` 0.9,
`NEF_TR` 0.99, `NHF_EC` 0.99, `NEF_FW` 0.4, `nNeutrals_FW_L` 1); `RecoJets/JetProducers/python/PileupJetIDParams_cfi.py`
(108-124 `trainingVariables_102X_Eta0To3` with `nvtx`, `beta`, `jetRchg`, `nCharged`; 125-128 `Eta3To5` without
`beta`, `jetRchg`, `nCharged`; 170-181 `full_133x_Winter24_puppi_v18_wp`, four trainings 0-2.5, 2.5-2.75, 2.75-3.0,
3.0-5.0); `RecoJets/JetProducers/python/PileupJetID_cfi.py` (59 `_puppiV18algos_133X_Winter24`, 61-66
`pileupJetIdPuppi`); `PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` (76 `btagPNetQvG` by `abs(eta())<2.5`, 78-80
the PNet regressions central or forward, 100 `puIdDisc` doc "Pileup ID BDT discriminant with 133X Winter24 PuppiV18
training"); `RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc` (175
`desc.add<double>("max_jet_eta", 2.5);`, 231-232 `if (std::abs(jet.eta()) > max_jet_eta_) features.is_filled =
false;`); `RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py` (26-40 central 0-2.5, forward 2.5-5.0);
`RecoJets/Configuration/python/RecoPFJets_cff.py` (20-23 `fixedGridRhoFastjetCentralChargedPileUp`,
`pfCandidatesTag = "pfPileUpAllChargedParticles"`, `maxRapidity = 2.5`).

### Our analysis code

The event: `nano_29_NanoAOD.py` section 3 (Overview). The trigger objects and what MiniAOD has around the third one:

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, math, ROOT
from DataFormats.FWLite import Events, Handle
# the trigger objects of NanoAOD (TrigObj) and what MiniAOD has around the third one: CHS and PUPPI jets, electrons, generator jets
f = ROOT.TFile.Open(sys.argv[2]); t = f.Get('Events'); t.GetEntry(0)
dr = lambda e1, p1, e2, p2: math.hypot(e1 - e2, math.remainder(p1 - p2, 2 * math.pi))
objs = [(t.TrigObj_pt[i], t.TrigObj_eta[i], t.TrigObj_phi[i], t.TrigObj_filterBits[i]) for i in range(t.nTrigObj)]
for pt, eta, phi, fb in objs:
    near = min(range(t.nJet), key=lambda j: dr(eta, phi, t.Jet_eta[j], t.Jet_phi[j]))
    print('TrigObj pt %6.2f eta %6.3f phi %6.3f bits %s; nearest Jet %d at dR %.3f'
          % (pt, eta, phi, [b for b in range(64) if fb >> b & 1], near, dr(eta, phi, t.Jet_eta[near], t.Jet_phi[near])))
pt0, eta0, phi0, _ = objs[2]
ev = Events(sys.argv[1]); h = Handle('std::vector<pat::Jet>'); he = Handle('std::vector<pat::Electron>'); hg = Handle('std::vector<reco::GenJet>')
for e in ev:
    for lab, hh in (('slimmedJets', h), ('slimmedJetsPuppi', h), ('patJetsPuppi', h), ('slimmedElectrons', he), ('slimmedGenJets', hg)):
        e.getByLabel(lab, hh)
        for i, o in enumerate(hh.product()):
            d = dr(eta0, phi0, o.eta(), o.phi())
            if d < 0.4:
                raw = ' raw %.2f' % (o.pt() * o.jecFactor('Uncorrected')) if lab.endswith(('Jets', 'Puppi')) else ''
                print('   %-17s [%d] pt %6.2f%s eta %.3f phi %.3f dR %.3f' % (lab, i, o.pt(), raw, o.eta(), o.phi(), d))
    break
EOF
```

prints

```
TrigObj pt 120.94 eta -3.762 phi  1.000 bits [42, 43, 44]; nearest Jet 0 at dR 0.010
TrigObj pt  83.75 eta -1.569 phi -2.078 bits [42, 44]; nearest Jet 1 at dR 0.008
TrigObj pt  42.34 eta  0.443 phi -2.835 bits [42]; nearest Jet 2 at dR 1.241
   slimmedJets       [2] pt  28.51 raw 32.08 eta 0.417 phi -2.875 dR 0.048
   slimmedElectrons  [1] pt   6.30 eta 0.395 phi -2.866 dR 0.057
```

The jet ID of the release applied by hand, and the pileup jet ID (yellow 1, red 2):

```bash
python3 - 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, ROOT
# the tight jet ID of the release for PUPPI jets (PFJetIDSelectionFunctor.h, RUN3PUPPIruns2022FGruns2023CD, TIGHT:
# lines 382-399, 654-702, 892-907, 1007-1012) applied by hand to the jets of NanoAOD, and the pileup jet ID
f = ROOT.TFile.Open(sys.argv[1]); t = f.Get('Events'); t.GetEntry(0)
for i in range(t.nJet):
    a = abs(t.Jet_eta[i]); chf, nhf, nef = t.Jet_chHEF[i], t.Jet_neHEF[i], t.Jet_neEmEF[i]
    nch, nne, nco = t.Jet_chMultiplicity[i], t.Jet_neMultiplicity[i], t.Jet_nConstituents[i]
    if a <= 2.6:   cuts = {'CHF>0.01': chf > 0.01, 'NCH>0': nch > 0, 'nConst>1': nco > 1, 'NEF<0.9': nef < 0.9, 'NHF<0.99': nhf < 0.99}
    elif a <= 2.7: cuts = {'NHF<0.9': nhf < 0.9, 'NEF<0.99': nef < 0.99}
    elif a <= 3.0: cuts = {'NHF<0.99': nhf < 0.99}
    else:          cuts = {'NEF<0.4': nef < 0.4, 'nNeutral>1': nne > 1}
    print('jet %d eta %6.3f chHEF %.3f neHEF %.3f neEmEF %.3f chMult %d neMult %d nConst %d -> %s %s; puIdDisc %.3f'
          % (i, t.Jet_eta[i], chf, nhf, nef, nch, nne, nco, 'pass' if all(cuts.values()) else 'FAIL', cuts, t.Jet_puIdDisc[i]))
EOF
```

prints

```
jet 0 eta -3.753 chHEF 0.000 neHEF 1.000 neEmEF 0.000 chMult 0 neMult 5 nConst 5 -> pass {'NEF<0.4': True, 'nNeutral>1': True}; puIdDisc 0.644
jet 1 eta -1.575 chHEF 0.530 neHEF 0.000 neEmEF 0.292 chMult 7 neMult 7 nConst 14 -> pass {'CHF>0.01': True, 'NCH>0': True, 'nConst>1': True, 'NEF<0.9': True, 'NHF<0.99': True}; puIdDisc 0.679
jet 2 eta  1.165 chHEF 0.758 neHEF 0.132 neEmEF 0.110 chMult 7 neMult 2 nConst 9 -> pass {'CHF>0.01': True, 'NCH>0': True, 'nConst>1': True, 'NEF<0.9': True, 'NHF<0.99': True}; puIdDisc -0.335
jet 3 eta -2.664 chHEF 0.156 neHEF 0.845 neEmEF 0.000 chMult 2 neMult 1 nConst 3 -> pass {'NHF<0.9': True, 'NEF<0.99': True}; puIdDisc -0.187
jet 4 eta -2.710 chHEF 0.054 neHEF 0.946 neEmEF 0.000 chMult 1 neMult 1 nConst 2 -> pass {'NHF<0.99': True}; puIdDisc -0.526
```

The two pileup densities (yellow 2):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, bisect, ROOT
from DataFormats.FWLite import Events, Handle
# Pileup_pudensity and Pileup_gpudensity by hand (NPUTablesProducer.cc, lines 47-69) from the MiniAOD, and the NanoAOD values
ev = Events(sys.argv[1]); hp, hv = Handle('std::vector<PileupSummaryInfo>'), Handle('std::vector<reco::Vertex>')
for e in ev:
    e.getByLabel('slimmedAddPileupInfo', hp); e.getByLabel('offlineSlimmedPrimaryVertices', hv)
    pv = hv.product()[0].position().z()
    bx0 = [x for x in hp.product() if x.getBunchCrossing() == 0][0]
    z = list(bx0.getPU_zpositions())
    break
print('bx 0: %d collisions; first vertex z = %.4f cm' % (len(z), pv))
for w in (0.05, 0.1, 0.2): print('   generated collisions with |z - zPV| < %.2f cm: %d' % (w, sum(abs(x - pv) < w for x in z)))
print('   the nearest:', ', '.join('%.4f' % x for x in sorted(z, key=lambda x: abs(x - pv))[:4]))
vz = [0, 1.7, 2.6, 3.0, 3.5, 4.2, 5.2, 6.0, 7.5, 9.0, 12.0]                        # globals_cff.py, line 37
zb = bisect.bisect_left(vz[:-1], abs(pv)); lo, hi = vz[zb - 1], vz[zb]
n = sum(bisect.bisect_left(vz[:-1], abs(x)) == zb for x in z)
print('   |z| in (%.1f, %.1f] cm: %d collisions / (20 x %.1f) = %.2f per mm' % (lo, hi, n, hi - lo, n / (20.0 * (hi - lo))))
f = ROOT.TFile.Open(sys.argv[2]); t = f.Get('Events'); t.GetEntry(0)
print('NanoAOD: Pileup_pudensity %g, Pileup_gpudensity %g, Pileup_nPU %d' % (t.Pileup_pudensity, t.Pileup_gpudensity, t.Pileup_nPU))
EOF
```

prints

```
bx 0: 64 collisions; first vertex z = 3.1140 cm
   generated collisions with |z - zPV| < 0.05 cm: 0
   generated collisions with |z - zPV| < 0.10 cm: 2
   generated collisions with |z - zPV| < 0.20 cm: 2
   the nearest: 3.0479, 3.2061, 2.8911, 2.8679
   |z| in (3.0, 3.5] cm: 3 collisions / (20 x 0.5) = 0.30 per mm
NanoAOD: Pileup_pudensity 2, Pileup_gpudensity 0.3, Pileup_nPU 64
```

A one-byte singleton in PyROOT (yellow 3):

```bash
python3 - 29_NanoAOD/out/step9_NANO_29_NanoAOD.root <<'EOF'
import sys, ROOT
# a one-byte singleton read by PyROOT: as an attribute of the tree, and through its leaf; a one-byte array
f = ROOT.TFile.Open(sys.argv[1]); t = f.Get('Events'); t.GetEntry(0)
print('ROOT %s; PV_npvs is %s' % (ROOT.gROOT.GetVersion(), t.GetLeaf('PV_npvs').GetTypeName()))
for b in ('PV_npvs', 'PV_npvsGood'):
    v = getattr(t, b)
    print('t.%-12s = %r (%s), int() %d, ord() %d, GetLeaf().GetValue(0) %g' % (b, v, type(v).__name__, int(v), ord(v), t.GetLeaf(b).GetValue(0)))
try:
    print(t.PV_npvs > 10)
except TypeError as e:
    print('t.PV_npvs > 10: TypeError:', e)
print('Jet_nConstituents (%s): %s' % (t.GetLeaf('Jet_nConstituents').GetTypeName(), list(t.Jet_nConstituents)))
EOF
```

prints

```
ROOT 6.32.11; PV_npvs is UChar_t
t.PV_npvs      = '2' (str), int() 2, ord() 50, GetLeaf().GetValue(0) 50
t.PV_npvsGood  = '0' (str), int() 0, ord() 48, GetLeaf().GetValue(0) 48
t.PV_npvs > 10: TypeError: '>' not supported between instances of 'str' and 'int'
Jet_nConstituents (UChar_t): [5, 14, 9, 3, 2]
```

The HLT of Phase-2 and the quality bits of `TrigObj` (red 1), on the trigger job written in Step 1 (red 2 block); the
patterns of each bit (`filter('...')`, `path('...')`, `coll('...')`) matched with `fnmatch` against every module, path
and endpath name of the job:

```bash
python3 - $S/p2_digitrigger_cfg.py <<'EOF' 2>/dev/null | tail -14
import sys, re, fnmatch, importlib.util
# the HLT jet paths of the Phase-2 menu (75e33) and the TrigObj quality bits of NanoAOD matched against its names
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
hlt = [x.label_() for x in p.schedule_() if x.label_().startswith('HLT_')]
print('%d HLT_ paths; with jets, HT, MET or b tags: %s' % (len(hlt), [n for n in hlt if re.search('Jet|HT|MET|BTag|bTag', n)]))
for l in ('hltSingleAK4PFPuppiJet520', 'hltPFPuppiJetForBtagSelectorEta2p4'):
    x = getattr(p, l); print('%s: %s MinPt %s MinEta %s MaxEta %s' % (l, x.type_(), x.MinPt.value(), x.MinEta.value() if hasattr(x, 'MinEta') else '-', x.MaxEta.value()))
names = list(p.producers_()) + list(p.filters_()) + list(p.paths_()) + list(p.endpaths_())
print('%d module, path and endpath names in the job' % len(names))
from PhysicsTools.NanoAOD.triggerObjects_cff import triggerObjectTable as T
for sel in T.selections.parameterNames_():
    ps = getattr(T.selections, sel); hits = []
    for i, b in enumerate(ps.qualityBits):
        pats = re.findall(r"(?:filter|path|coll)\('([^']*)'\)", b.selection.value())
        h = sorted({n for pat in pats for n in names if fnmatch.fnmatch(n, pat)})
        if h: hits.append('%d: %s' % (i, h[0]))
    print('   %-10s %2d bits, %d match a Phase-2 name %s' % (sel, len(ps.qualityBits), len(hits), hits[:2]))
EOF
```

prints

```
32 HLT_ paths; with jets, HT, MET or b tags: ['HLT_AK4PFPuppiJet520', 'HLT_PFPuppiHT1070', 'HLT_PFPuppiMETTypeOne140_PFPuppiMHT140', 'HLT_PFHT330PT30_QuadPFPuppiJet_75_60_45_40_TriplePFPuppiBTagDeepCSV_2p4', 'HLT_PFHT200PT30_QuadPFPuppiJet_70_40_30_30_TriplePFPuppiBTagDeepCSV_2p4', 'HLT_DoublePFPuppiJets128_DoublePFPuppiBTagDeepCSV_2p4', 'HLT_PFHT330PT30_QuadPFPuppiJet_75_60_45_40_TriplePFPuppiBTagDeepFlavour_2p4', 'HLT_PFHT200PT30_QuadPFPuppiJet_70_40_30_30_TriplePFPuppiBTagDeepFlavour_2p4', 'HLT_DoublePFPuppiJets128_DoublePFPuppiBTagDeepFlavour_2p4']
hltSingleAK4PFPuppiJet520: HLT1PFJet MinPt 520.0 MinEta -1.0 MaxEta 5.0
hltPFPuppiJetForBtagSelectorEta2p4: HLT1PFJet MinPt 30.0 MinEta -2.4 MaxEta 2.4
1147 module, path and endpath names in the job
   Electron   20 bits, 0 match a Phase-2 name []
   Photon     21 bits, 0 match a Phase-2 name []
   Muon       14 bits, 1 match a Phase-2 name ['4: hltDiMuon178RelTrkIsoFiltered0p4']
   Tau        31 bits, 7 match a Phase-2 name ['0: HLT_Ele30_WPTight_L1Seeded_LooseDeepTauPFTauHPS30_eta2p1_CrossL1', '1: HLT_DoubleMediumChargedIsoPFTauHPS40_eta2p1']
   BoostedTau  3 bits, 0 match a Phase-2 name []
   Jet        46 bits, 0 match a Phase-2 name []
   FatJet      7 bits, 1 match a Phase-2 name ['0: hltAK8PFJetsCorrected']
   MET         0 bits, 0 match a Phase-2 name []
   HT          6 bits, 0 match a Phase-2 name []
   MHT         2 bits, 0 match a Phase-2 name []
```

The vertices and the charged-pileup rho of the two RECO+PAT+NANO configurations of Step 1 (red 4):

```bash
for c in p2_recopatnano r3_recopatnano; do python3 - $S/${c}_cfg.py <<'EOF' 2>/dev/null | tail -2
import sys, importlib.util
# the vertex finder and the charged-pileup rho of one configuration (cmsDriver --no_exec; nothing runs)
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
v = p.unsortedOfflinePrimaryVertices; r = p.fixedGridRhoFastjetCentralChargedPileUp
print('%-15s vertices: maxEta %.1f, collections %s; rho charged: maxRapidity %.1f, pfCandidatesTag %s'
      % (sys.argv[1].split('/')[-1][:2], v.TkFilterParameters.maxEta.value(),
         ', '.join("'%s' time %s" % (x.label.value(), x.vertexTimeParameters.algorithm.value() if hasattr(x, 'vertexTimeParameters') else 'none') for x in v.vertexCollections),
         r.maxRapidity.value(), r.pfCandidatesTag.value()))
EOF
done
```

prints

```
p2              vertices: maxEta 4.0, collections '' time fromTracksPID, 'WithBS' time fromTracksPID; rho charged: maxRapidity 2.5, pfCandidatesTag pfPileUpAllChargedParticles
r3              vertices: maxEta 2.4, collections '' time none, 'WithBS' time none; rho charged: maxRapidity 2.5, pfCandidatesTag pfPileUpAllChargedParticles
```

## The output file

`step9_NANO_29_NanoAOD.root`, 2 493 937 bytes for one event, is not an EDM file: it holds the trees `Events` (one
entry per event, one branch per column of a table), `LuminosityBlocks`, `Runs`, `MetaData` and `ParameterSets` (the
configurations of all the jobs that made the event, from the generator on); the Step 1 file block gives their sizes.
`step9_NANOfull_29_NanoAOD.root` has the same branches at full precision. The tables with the most bytes in our event
(`nano_29_NanoAOD.txt` section 1; the full list in `size_29_NanoAOD.md`, the documentation of every branch in
`doc_29_NanoAOD.md`):

| table | kind | variables | rows | bytes | producers |
|---|---|---|---|---|---|
| `Jet` | collection | 68 | 5 | 1179 | `jetPuppiTable`, `jetMCTable` |
| `HLT` | trigger bits | 733 | - | 733 | `TriggerResults` of process HLT |
| `GenPart` | collection | 9 | 20 | 644 | `genParticleTable` |
| `Electron` | collection | 74 | 2 | 472 | `electronTable`, `electronTimeLifeInfoTable` |
| `L1` | trigger bits | 469 | - | 469 | `l1bits` |
| `Tau` | collection | 72 | 1 | 241 | `tauTable`, `tauTimeLifeInfoTable` |
| `CorrT1METJet` | collection | 9 | 4 | 148 | `corrT1METJetPuppiTable` |
| `GenJet` | collection | 8 | 6 | 130 | `genJetTable`, `genJetFlavourTable` |
| `TrigObj` | collection | 10 | 3 | 124 | `triggerObjectTable` |
| `PuppiMET`, `PFMET` | one row | 12 | - | 48 each | `puppiMetTable`, `pfmetTable` |
| `PV` | one row | 11 | - | 38 | `vertexTable` |
| `Pileup` | one row | 7 | - | 28 | `puTable` |
| `Rho` | one row | 6 | - | 24 | `rhoTable` |

To read it: `ROOT.TFile.Open(f).Get('Events')`, `uproot`, or `RDataFrame('Events', f)`; no CMSSW is needed. Chapter 30
reads its own NANO file (`test/TTbar/29_NanoAOD/out/`) the same way.

## The numbers

The files: `29_NanoAOD/out/nano_29_NanoAOD.txt` (N, with its section number), `29_NanoAOD/out/ledger_29_NanoAOD.txt`
(L), `29_NanoAOD/out/params_29_NanoAOD.txt` (P), `29_NanoAOD/out/fullPrecision_29_NanoAOD.log` (F),
`29_NanoAOD/out/step9_NANO_29_NanoAOD.log` (the log); the blocks of the steps above (Step 1: file, tables, UDG,
trigger, workflows, modules, trigger job; Step 2: rounding, raw pT; Step 3: trigger objects, jet ID, pileup, npvs,
Phase-2 HLT, vertices); the release lines of the "The commands" sections; the earlier chapters where named.

### What this chapter is about, From the previous chapter

- 15 GeV: P (`finalJetsPuppi`, `cut = "pt > 15"`), `jetsAK4_Puppi_cff.py` line 48. Figure 29.1 (`fig:29_chain`): 9
  PUPPI jets, 114 pruned particles, 27 generator jets: L section 1; `Jet` 5 rows and 68 variables, `GenPart` 20,
  `GenJet` 6: N sections 1 and 3; `pt > 10` of `genJetTable`: P; 76 table producers, 68 tables, 2055 branches: N
  section 1.
- 995 collisions in the bunch crossings -12 to +3, 64 in bx 0: chapters 08 and 11 (`chapter_28_MiniAOD.tex` line 64);
  64: N section 3 (`Pileup nPU`). 9 PUPPI jets, our $b$ jet 78.79 GeV at $\eta = -1.575$, the $\bar b$ jet 126.74 GeV at
  $\eta = -3.753$: N section 3 (the full values of `slimmedJetsPuppi`). 9 CHS jets, 27 generator jets, 114 particles,
  2667 PF candidates, 50 vertices, MET 24.14 and 42.50 GeV: L section 1. 733 `HLT_` paths: the Step 1 trigger block.
- 23 seconds: the log (input opened 13:03:57, closed 13:04:20). `NANOEDMAODSIM` of the RelVals: `relval_steps.py`
  lines 4881-4887.

### Step 1: the NANO job and its tables

- `TriggerOutputBranches.cc` lines 35-42, `triggerObjects_cff.py` 441-445: Step 1 commands. `jetsAK4_Puppi_cff.py`
  46-55, 12-19: Step 1 commands; the extra levels change nothing: N section 3 (`full 126.7404; slimmedJetsPuppi[0]
  126.7404`, the same for all five jets). `pt<15 && abs(eta)<9.9`, `pt > 10`: P. 13 rules of `finalGenParticles`: P
  (listed in full there).
- 107 producers with `Table`/`table` in the label, 76 run: N section 1 and the Step 1 tables block.
- 2055 branches, 68 tables; 30 collections with 670 branches, 33 one-row tables with 135, 5 trigger groups with 1250
  (733 + 469 + 27 + 19 + 2); 5413 bytes; `Jet` 1179, HLT 733, `GenPart` 644 (20 rows), `Electron` 472 (2 rows, 74
  variables), L1 469; 12 tables without a row (`boostedTau`, `FatJet`, `FatJetPFCand`, `FsrPhoton`, `GenVisTau`,
  `IsoTrack`, `Muon`, `PFCand`, `Photon`, `GenDressedLepton`, `GenIsolatedPhoton`, `SubJet`), 4 bytes each: N section 1.
- 68 variables, 51 `Float_t`, 2 `Int_t`, 8 `Short_t`, 7 `UChar_t`, 235 bytes, $5 \times 235 + 4 = 1179$: the Step 1
  file block. 2.49 MB (2 493 937 B), `Events` 207 kB compressed (207 059 B), `ParameterSets` 2.21 MB (2 211 973 B):
  the file block; 101 B per branch: N section 1 ($207\,059 / 2055 = 100.8$).
- Figure 29.2 (`fig:29_tables`): `nano_29_NanoAOD.pdf` page 1, the 20 tables with the most bytes.
- "a fifth of them": $1179 / 5413 = 0.22$.

### Step 1, yellow: two tables called Jet (release CMSSW_15_0_5)

- `jetsAK4_Puppi_cff.py` 52-55 and 81 (precision 12), `jetsAK4_CHS_cff.py` 72-75, 77 (`bRegCorr`), 106 (precision
  10), `nano_cff.py` 4-5, 60-73, 75-82: Step 1 commands. Both in `process.tasks_()`, only `jetPuppiTable` (and the
  extension `jetMCTable`) run, precisions 12 and 10, `bRegCorr` only in `jetTable`: the Step 1 tables block. In
  `PhysicsTools/NanoAOD/python` the file `jetsAK4_CHS_cff.py` sorts before `jetsAK4_Puppi_cff.py`.
- `nano_29_NanoAOD.py` takes the precisions from the producers that run: its lines 81-97 (`in_path` from
  `process.schedule_()` and `._tasks`).

### Step 1, yellow: a probability of -3 (release CMSSW_15_0_5)

- -1 per class: `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` line 137; -10 for the discriminators in MiniAOD:
  `chapter_25_BTag.tex` (`BTagProbabilityToDiscriminator.cc` line 157). The guards, line 87
  without one: Step 1 commands.
- UDG -3 and 1-UDG 4 for jets 0, 3, 4 ($\eta$ -3.753, -2.664, -2.710), `btagUParTAK4B` and `probb` -1, DeepJet B
  0.0178 for the $\bar b$ jet: the Step 1 UDG block.

### Step 1, yellow: the trigger paths are chosen by their name (release CMSSW_15_0_5)

- Line 41 of `TriggerOutputBranches.cc`: Step 1 commands.
- 898 paths, 99 `Dataset_`, 21 `DST_`; 43 `Dataset_` and 4 `DST_` accepted; NanoAOD writes 2 `Dataset_`
  (`ScoutingPFMonitor`, `ScoutingPFRun3`, one true) and 19 `DST_` (all but `DST_Physics`, `DST_ZeroBias`), 42 accepted
  `Dataset_` paths not written, `Dataset_JetMET0` and `JetMET1` among the accepted: the Step 1 trigger block. (Chapter
  14 counts "datasets=45" in `14_HLT/out/ledger_14_HLT.txt` line 247, the datasets whose paths fired; the box counts the
  `Dataset_` paths of `TriggerResults`, 43 accepted. Not the same quantity; see the end of this file.)

### Step 1, red: the release has no Phase-2 NanoAOD, and the NANO of the Phase-2 era is that of Run 3 (release CMSSW_15_0_5)

- The workflow keys, the steps and the era: Step 1 commands (`upgradeWorkflowComponents.py` 2974-2981 and 3171-3177,
  `relval_steps.py` 4770-4776 and 4881-4887, `Era_Phase2_cff.py` 23). 79 160 Phase-2 workflows without a Nano step,
  2913 of 2025 with 2767: the workflows block (also `relval_upgrade.py` lines 62 and 66: the ProdLike `Nano` step is
  added only after a `RecoNano` step).
- No file of `PhysicsTools/NanoAOD/python` names Phase-2: `grep -l -i phase2 $CMSSW_RELEASE_BASE/src/PhysicsTools/NanoAOD/python/*.py`
  prints nothing.
- 170 modules with the same `dumpPython()`, the same NANO output commands; the MINIAOD content that only Phase-2 keeps
  (`slimmedElectronsHGC`, `slimmedPhotonsHGC`, `offlineSlimmedPrimaryVertices4D`): the modules block.
  `miniAOD_tools.py` 489-493, `MicroEventContent_cff.py` 220-226: Step 1 commands. The statement cites
  `sec:28_content` (Step 1 of chapter 28, its first red box; was `sec:28_phase2`).

### Step 1, red: the Level-1 bits of a Phase-2 NanoAOD would be those of a Run-3 menu of 2023 (release CMSSW_15_0_5, conddb)

- `relval_steps.py` 4728, `SimL1Emulator_cff.py` 62 and 279, `l1tGTMenu_hadr_metSeeds_cff.py` 27, `triggerObjects_cff.py`
  441-445: Step 1 commands.
- `simGtStage2Digis` in `L1simulation_step`, `gtStage2Raw` in `digi2raw_step`, no menu source in the job (the global
  tag gives it), 41 P2GT paths of which none passes the name test, 16 `L1T_` paths (`L1T_SinglePFPuppiJet230off` among
  them) that do: the trigger-job block (it prints the first `L1T_` names). The menus
  `L1Menu_Collisions2023_v1_2_0_xml` (inserted 2023-06-13 14:12:00) and `L1Menu_Collisions2025_v1_0_0_xml`
  (2025-03-31 16:12:24): the conddb lines of the same block.
- Section `sec:12_ugt` of chapter 12 for the uGT and the P2GT.

### Step 2: the precision of a number

- $2^{-24} \approx 6 \times 10^{-8}$: a float has a 23-bit mantissa (and an implicit leading bit), half a step is
  $2^{-24}$. `libminifloat.h` 88, `FlatTable.h` 28, `VertexTableProducer.cc` 117 and 166: Step 2 commands.
- The grey box: 78.790489, $2^6$, step 0.0625, 1260.65, 1261, 78.8125, change $2.8 \times 10^{-4}$, half step $4.9
  \times 10^{-4}$: the rounding block. 40 GeV: in $[32, 64)$, step $2^{5-10} = 0.03125$ (the same as the GenMET line
  of the block, 37.46 GeV).
- 518 variables, 34 / 1 / 54 / 324 / 69 / 4 / 23 / 8 / 1 by precision 6 / 7 / 8 / 10 / 12 / 13 / 14 / 16 / expression:
  F (sum 518). The precisions of `Jet`: Step 2 commands and P; `GenPart_mass` 20 or 8: F (the expression).
- Table 29.1 (`tab:29_precision`): N section 2 (the values rounded to two digits). 548 float branches, 432 rounded
  ($24 + 1 + 43 + 272 + 63 + 21 + 7 + 1$), 58 full, 58 in the C++: N section 2 and L section 2. The precision 13 of F
  has no row: its four variables belong to `multiRPTable` (the protons, `protons_cff.py` lines 22-26), which does not
  run (a check like the Step 1 tables block).
- 78.7905 to 78.8125, 0.11599 to 0.11621, -1.57504 to -1.57495, `PuppiMET_pt` 24.1399, `GenMET_pt` 37.4688 for
  37.4565: N sections 2 and 3, the rounding block.
- Figure 29.3 (`fig:29_precision`): `nano_29_NanoAOD.pdf` page 2.
- Takeaway: 6 to 16 bits: F; our $b$ jet moves by 0.022 GeV ($78.8125 - 78.7905$).

### Step 2, yellow: the raw pT of a jet is known to 1 % (release CMSSW_15_0_5)

- Lines 108 and 212 and their docs: Step 2 commands. $2^{-7} = 0.78\,\%$ relative on `rawFactor`; the relative error of
  $1 - r$ is $\delta r / (1 - r) = (\delta r / r) \times r / (1 - r)$.
- $b$ jet: `rawFactor` 0.116, raw 69.6536 and 69.6518 GeV; jets 3 and 4: 0.566692 stored as 0.570312, factor 2.308, raw
  7.3853 and 7.1637 for 7.4468 and 7.2265 GeV, -0.83 and -0.87 %; 17 and 18 half steps ($0.83 / 0.0488 = 17.0$, $0.87 /
  0.0488 = 17.8$); `CorrT1METJet_rawPt` within 0.039 %: the raw pT block. 2.308 is also in `chapter_24_JEC.tex`, section
  `sec:24_puppi` (line 387).

### Step 3: our event in NanoAOD

- Lines and bits: Step 3 commands; 46 jet bits: the Phase-2 HLT block (`Jet 46 bits`). `puIdDisc` doc line 100.
  `pileupJetIdPuppi` does not run in the NANO job (the userFloat is copied from `slimmedJetsPuppi`,
  `miniAOD_tools.py` lines 421-422); the MiniAOD jets carry it.
- Five of nine above 15 GeV, `max_jet_eta` lines 175 and 231-232: Step 3 commands; UParT -1 and the PNet regression
  1.1348 of jet 0, UParT 0.4951 and 1.1533 of jet 1: N section 3; raw 124.49 and 69.65 GeV: the raw pT block of Step 2;
  $1.13477 \times 124.491 = 141.27$, $1.15332 \times 69.6536 = 80.33$; generator jets 115.94 and 79.82: N section 3
  (`GenJet`).
- 13.76 to 10.03 GeV dropped, `CorrT1METJet` 11.01, 9.51, 8.73, 5.95; `GenJet` 6 of 27 above 10 GeV (from 11.36);
  `GenPart` 20 of 114 with the particles listed (the $u\bar u$ 0-1, the $b\bar b$ 2-3, status 71: 4, 5, 9; $B^-$ 6 with
  $\bar\nu_e$ 11 at 37.50 GeV, $e^-$ 12 at 4.953 GeV, $D^0$ 15 and $\pi^0$ 16 whose mother is 6, photon 18 from 16; the
  chain 10, 14, 17, 19; the $D$ mesons 7, 8, 13): N section 3. The $D^*_0(2300)^0$ is not kept: its PDG code 10421 is
  outside `400 < abs(pdgId) < 600`, the only rule that keeps mesons (P, `finalGenParticles`); it is named in
  `chapter_28_MiniAOD.tex` line 202 and `chapter_26_BReg.tex` line 104.
- MET 24.14, 42.50, 37.47; 29 of 733 HLT, 54 of 469 L1 (`SingleJet120`, `SingleJet120_FWD3p0`), 26 of 27 flags,
  `ecalLaserCorrFilter` false: N section 3; the two crystals: `chapter_27_MET.tex` line 422.
- `TrigObj` 120.94 ($\Delta R$ 0.010), 83.75 (0.008), 42.34 at $\eta$ 0.443; CHS jet 28.51 GeV (raw 32.08, $\Delta R$
  0.048), electron 6.30 GeV (0.057), no PUPPI jet, no generator jet within 0.4: the trigger-object block. HLT jets
  corrected by the offset: `chapter_14_HLT.tex` section `sec:14_pf`.
- `Pileup_nPU` 64, `PV_npvs` 50, 48 good, `Rho_fixedGridRhoFastjetAll` 39.565: N section 3. `puIdDisc` 0.679, 0.644,
  -0.187, -0.526: the jet ID block.
- Table 29.2 (`tab:29_jets`): N sections 2 and 3 (`Jet_pt` both files, `rawFactor`, UParT, PNet regression, `genJetIdx`,
  `hadronFlavour`).
- Takeaway: ten MET tables (`PFMET`, `PuppiMET`, `RawPFMET`, `RawPuppiMET`, `GenMET`, `CaloMET`, `TrkMET`,
  `DeepMETResponseTune`, `DeepMETResolutionTune`, `FiducialMET`), 1250 trigger bits: N sections 1 and 3.

### Step 3, yellow: the jet ID of the release is that of 2022 and 2023 (release CMSSW_15_0_5)

- No `Jet_jetId`: the Step 1 file block (`Jet_jetId in the file: False`); `JetIDValueMap.cc` line 4 and no user:
  Step 3 commands (a `grep -l PatJetIDValueMapProducer $CMSSW_RELEASE_BASE/src/PhysicsTools/NanoAOD/python/*.py`
  prints nothing; the type is in none of the four configurations of the Step 1 modules block).
- `PFJetIDSelectionFunctor.h` 30-46, 91-93, 101-102, 892-907, 1007-1012: Step 3 commands.
- $b$ jet: `chHEF` 0.530, `chMultiplicity` 7, `nConstituents` 14, `neEmEF` 0.292, pass; $\bar b$ jet: `neEmEF` 0,
  `neMultiplicity` 5, pass: the jet ID block.

### Step 3, yellow: Pileup_pudensity counts in 2 mm, not 1 (release CMSSW_15_0_5)

- `NPUTablesProducer.cc` 63-64, 69, 97, 98: Step 3 commands.
- 2 collisions within 0.1 cm (3.0479, 3.2061 around 3.1140), none within 0.05 cm, 3 in $3.0 < |z| \le 3.5$ cm, 0.30 per
  mm, the NanoAOD values 2 and 0.3: the pileup block. $2 / 0.3 = 6.7$.

### Step 3, yellow: PV_npvs is the character '2' (release CMSSW_15_0_5)

- `VertexTableProducer.cc` 123-125: Step 3 commands. ROOT 6.32.11, `'2'` (code 50), `'0'` (48), the `TypeError`,
  `Jet_nConstituents` as numbers, `GetValue(0)` 50: the npvs block. `nano_29_NanoAOD.py` reads singletons with
  `GetLeaf(b).GetValue(0)` (its function `one`, line 234-236).

### Step 3, red: the trigger objects are chosen by the names of Run 3 (release CMSSW_15_0_5)

- `triggerObjects_cff.py` 194, 238-240, `TriggerObjectTableProducer.cc` 155, `autoHLT.py` 17: Step 1 and Step 3
  commands. Bits 42-44 of our three objects (`[42, 43, 44]`, `[42, 44]`, `[42]`): the trigger-object block.
- 32 `HLT_` paths, `HLT_AK4PFPuppiJet520` (`hltSingleAK4PFPuppiJet520`, `MinPt 520`), `HLT_PFPuppiHT1070`, six $b$-tag
  paths (`..._2p4`); 0 of 46 jet bits, 1 of 7 AK8, 1 of 14 muon, 7 of 31 tau bits match: the Phase-2 HLT block. Section
  `sec:14_decision` (chapter 14) for the HLT bits and its red box on `75e33`.

### Step 3, red: the jet IDs are cut in the regions of eta of Run 3 (release CMSSW_15_0_5)

- `PFJetIDSelectionFunctor.h` 30-46, 382-399, 654-702; `PileupJetIDParams_cfi.py` 108-128, 170-181: Step 3 commands.
  `pileupJetIdPuppi` SAME in both configurations: the modules block of Step 1 (`input module pileupJetIdPuppi SAME`).
- HGCAL: `sec:24_l2l3`; tracks to $|\eta| = 4$ in particle flow: `sec:20_links` (the Phase-2 PF block links `TRACK:HFEM`,
  `TRACK:HFHAD`, `chapter_24_JEC.md`, Step 1 module comparison). Our $\bar b$ jet: `chHEF` 0, `neHEF` 1: the jet ID block.

### Step 3, red: beyond |eta| = 2.5 no b-tag score and no UParT regression (release CMSSW_15_0_5)

- `UnifiedParticleTransformerAK4TagInfoProducer.cc` 175, 231-232; `pfParticleNetFromMiniAODAK4_cff.py` 26-40;
  `jetsAK4_Puppi_cff.py` 76, 78-80: Step 3 commands. The UParT and PNet tag-info and UParT tag modules SAME in both
  configurations: the modules block of Step 1. The model file `RecoBTag/Combined/data/UParTAK4/PUPPI/V01/modelfile/model.onnx`:
  `p2_recopatnano_cfg.py`, `pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags.model_path` (the module
  is SAME, so the 2025 one has the same file). The box now cites `sec:25_decision` for the acceptance of the networks
  (UParT tag infos lines 175 and 231-232, `pfParticleNetFromMiniAODAK4_cff.py` 26-40: chapter_25_BTag.md) and
  `sec:25_nets` for the Phase-2 modules and model files (was `sec:25_phase2`).
- -1 for jets 0, 3, 4 and the PNet regression of jet 0: N section 3. Vertices to $|\eta| = 4$: the vertex block
  (`maxEta 4.0`) and `sec:17_clustering`; PF links to HF: `sec:20_links`. `hltPFPuppiJetForBtagSelectorEta2p4` `MaxEta
  2.4`, six paths: the Phase-2 HLT block.

### Step 3, red: the pileup variables keep their Run-3 form (release CMSSW_15_0_5)

- `VertexTableProducer.cc` 113-156, 123, 158-167; `RecoPFJets_cff.py` 20-23: Step 3 commands. Time of the Phase-2
  vertices `fromTracksPID`, `maxEta` 4.0 against 2.4, charged rho `maxRapidity 2.5` in both: the vertex block.
  `offlineSlimmedPrimaryVertices4D` only in the Phase-2 MiniAOD: the modules block. `sec:17_fit` for the vertex time.
- 50 vertices for 64 collisions: N section 3; $50 / 64 \times 200 = 156$ (an assumption, as the box says).
  `Rho_fixedGridRhoFastjetCentralChargedPileUp` 30.436: N section 3.

### Ledger and display

- Table 29.3 (`tab:29_ledger`): L sections 1 and 2. 86 %, 71 %, 41 %: L section 1 (85.6, 71.4, 41.4).
- Figure 29.4 (`fig:29_event`): `nano_29_NanoAOD_event_run1_event1.png`.

### Moved, condensed or dropped from the V1 chapter

- The V1 section "NanoAOD, ingredient by ingredient" (29.3.1-29.3.3) became the three steps, with the same labels:
  `sec:29_tables` (Step 1), `sec:29_precision` (Step 2), `sec:29_event` (Step 3). The V1 table "at a glance"
  (`tab:29_glance`) was dropped (the same numbers as the ledger and the steps). The figures of Steps 1 and 2 are now
  pages 1 and 2 of `nano_29_NanoAOD.pdf` (Rule E), not the PNGs; the event display stays a PNG.
- Labels kept: `ch:29_NanoAOD`, `fig:29_chain`, `sec:29_tables`, `fig:29_tables`, `sec:29_precision`,
  `tab:29_precision`, `fig:29_precision`, `sec:29_event`, `tab:29_jets`, `tab:29_ledger`, `fig:29_event`. Removed:
  `sec:29_numbers` (the V1 section; its content is in the steps), `sec:29_ledger` (B4 has no label), `sec:29_phase2`
  (the section is gone, its problems are the red boxes), `tab:29_glance`. New: none. The jet ID that
  `chapter_23_RecoJet.tex` refers to with `chapter~\ref{ch:29_NanoAOD}` is now in `sec:29_event` (Step 3, the text and
  yellow 1).
- "Open problems for Phase-2" went into the red boxes: P1 (no Phase-2 NANO, the Run-3 NANO in the Phase-2 era) split:
  the workflows, the era and the 170 modules into Step 1 red 1, the vertices, `npvs`, `OtherPV` and the charged rho into
  Step 3 red 4; P2 (the trigger part) split: the L1 bits and the P2GT paths into Step 1 red 2, `TrigObj` into Step 3
  red 1; P3 (no jet ID, the regions, the pileup ID bins) into Step 3 red 2, with the default version of the functor as a
  new yellow (Step 3, yellow 1); P4 (no $b$ tag beyond 2.5) into Step 3 red 3. The two references into chapters being
  migrated, `\ref{sec:28_phase2}` (Step 1 red 1) and `\ref{sec:25_phase2}` (Step 3 red 3), were repointed after the
  migration of 25 and 28 (Step 3 red 3 condensed to what NANO adds, with pointers to `sec:25_decision` and
  `sec:25_nets`; Step 1 yellow 2 cites `sec:25_decision` for the -10 of the MiniAOD discriminators).
- New boxes (not in V1): Step 1 yellow 1 (two tables `Jet`), yellow 2 (UDG -3), yellow 3 (paths chosen by name); Step 2
  grey (the step of 0.0625 GeV), yellow (raw pT through a 6-bit `rawFactor`); Step 3 yellow 1 (jet ID of 2022-2023),
  yellow 2 (`pudensity`), yellow 3 (`PV_npvs` as a character).
- Corrected against V1: the Phase-2 HLT menu directory `HLTrigger/Configuration/python/HLT_75e33/modules` has 721
  `_cfi` files (V1 companion: 722, which counted `__pycache__`); the Phase-2 trigger job runs 16 `L1T_` paths (the
  schedule of `HLT_75e33_cff.py` lists 18); the run time is 23 s from the opening to the closing of the input (V1
  companion: 30 s, 13:03:51 to 13:04:22, not in the log); `jetPuppiCorrFactorsNano` spans lines 12-19 (V1 companion:
  12-23); the precision table now has the rows 7 bits (`LowPtElectron_convVtxRadius`) and the `GenPart_mass` expression
  of N section 2, which V1 left out.
- Found wrong elsewhere (not edited here): `test/29_NanoAOD/run_29_NanoAOD.sh` header lines 3-7 (the V1 layout
  "29.3.1 ...", "Rule L2"), 11 ("Rule H", "Rule E" in their V1 meaning) and line 9 ("JetCHS, not in the default
  sequence": the CHS table is named `Jet`); `test/29_NanoAOD/nanoPages_29_NanoAOD.py` (the page titles "29.3.1: the
  tables of the file ..." and "29.3.2: the rounding ...", and its docstring; fixed on 14 December 2026: the titles say "Step N:", only the pages script was run again, its log unchanged); `test/29_NanoAOD/nano_29_NanoAOD.py` line
  154 looks for a table `JetCHS`, which does not exist (the CHS producer `jetTable` writes `Jet`). Not resolved:
  chapter 14 counts 45 datasets for our event (`14_HLT/out/ledger_14_HLT.txt` line 247, `test/common/hltLedger.py`
  lines 173-182, datasets whose paths fired), while its `TriggerResults` hold 43 accepted `Dataset_` paths (Step 1 trigger
  block: `EventDisplay` and `ScoutingPFMonitor` are in its list but their `Dataset_` paths did not accept). The Phase-2 trigger job has 41 `p*` paths
  (Step 1 trigger-job block) where its `l1tGTAlgoBlockProducer` lists 40 algorithms, the number of chapter 12: the box
  says only that none of them is written.
