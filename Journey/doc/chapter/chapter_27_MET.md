# [E+-] Chapter 27, MET: technical companion

The technical companion of `doc/chapter/chapter_27_MET.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6). `conddb` needs the
same environment (its output carries colour codes: the scripts strip them).

What is new here and explained here: the small job `27_MET/laser_27_MET_cfg.py` (the filter of the one MET flag our
event fails, run again with its reasons printed), and the scripts `27_MET/met_27_MET.py` and `27_MET/metPages_27_MET.py`.
No new cmsDriver command: `pfMet`, `puppiNoLep` and `pfMetPuppi` are made by the RECO job of chapter 15 (step7,
`chapter_15_CaloHit.md`), `genMetTrue` and `genMetCalo` by the mixed DIGI job of chapter 11 (process `DIGI`,
`chapter_11_DIGI.md`), the Type-1 correction, the significance, `slimmedMETs`, `slimmedMETsPuppi`, DeepMET and the 27
MET flags by the PAT job of chapter 24 (step8, `chapter_24_JEC.md`). Explained elsewhere and only pointed to: the FWLite
helpers `common/recoCommon.py`, `common/recoParams.py`, `common/recoDisplay.py` (`chapter_15_CaloHit.md`); the cell dump
`15_CaloHit/out/dump_15_CaloHit.root` (position and PF threshold of each crystal, `chapter_15_CaloHit.md`); the PF
candidates (`chapter_21_PFCand.md`); CHS and PUPPI (`chapter_22_PUMit.md`); the jet corrections, the conddb dump of the
payloads and the comparison of effective configurations (`chapter_24_JEC.md`, Step 1).

One sample, the mixed event (Rule D4). The chapter's outputs were made on 12 December 2026 (the small job 12:44:42,
the pages 12:46:10).

## Overview

```mermaid
flowchart LR
  digi["11_DIGI mixed job (process DIGI)<br/>genParticlesForMETAllVisible -> genMetTrue"] --> reco
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>particleFlow (2667), pfMet, puppiNoLep, pfMetPuppi, caloMet,<br/>reducedEcalRecHitsEB/EE, particleFlowClusterECAL, genMetTrue"]
  reco --> pat["24_JEC/out/step8_MINIAOD_24_JEC.root (PAT job)<br/>patJets, patJetsPuppi, slimmedMETs, slimmedMETsPuppi,<br/>packedPFCandidates, TriggerResults::PAT (27 Flag_)"]
  reco --> las["27_MET/laser_27_MET_cfg.py (cmsRun)<br/>EcalLaserCorrFilter x 3, Debug"] --> lasl["laser_27_MET.log"]
  gt["global tag 150X_mcRun3_2025_realistic_v1<br/>EcalLaserAPDPNRatiosRcd"] --> las
  cfgs["cfgs of 11, 15, 24"] --> par["common/recoParams.py"] --> part["params_27_MET.txt"]
  pat --> ana["27_MET/met_27_MET.py (FWLite)"]
  reco --> ana
  lasl --> ana
  cells["15_CaloHit/out/dump_15_CaloHit.root"] --> ana
  ana --> txt["met_27_MET.txt, ledger_27_MET.txt,<br/>vectors_27_MET.txt"]
  txt --> pages["27_MET/metPages_27_MET.py"] --> pdf["met_27_MET.pdf + 5 PNG pages"]
```

The MET was made by jobs of earlier chapters; this chapter reads it with FWLite and makes every MET again from its
inputs. One small `cmsRun` job runs the filter of `Flag_ecalLaserCorrFilter` again on the RECO file with its debug
output, `recoParams.py` prints the effective parameters of the MET modules, and two scripts compute the numbers
(`met_27_MET.py`) and draw the pages (`metPages_27_MET.py`).

### How to run

    ./27_MET/run_27_MET.sh            # the small job, the parameters, the analysis, the pages

`run_27_MET.sh` takes `YEAR=2025` (and from it `CONDITIONS`), `EVENT=1:1:1`, `PU=60`, `BUNCHES=-12,3` and `PTHATMIN`
(the last three only in the labels of the pages) from `common/jitjet_common.sh`; `RUN=0` stops after the inputs are
found, `ANALYZE=0` after the small job. The inputs are found with `jitjet_prev`: the MiniAOD of 24, the RECO file and
the cell dump of 15. The chapter takes about two minutes.

### The cmsRun job: the small job

```bash
cd $J/test/27_MET/out          # J=$CMSSW_BASE/src/JitJetSW/Journey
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

### The analysis of the chapter: the numbers, the display and the ledger (B4)

```bash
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

`genMetTrue`, `genParticlesForMETAllVisible` and `genMetCalo` are asked from the configuration of the mixed DIGI job of
chapter 11: neither the RECO configuration of 15 nor the PAT configuration of 24 contains them (`grep -c genMetTrue` of
both: 0).

- `met_27_MET.py` (FWLite) writes `met_27_MET.txt` (quoted in full under "The numbers"):
  - section 0, the truth: the stable neutrinos and their mother; minus the sum of the visible stable particles
    (= `genMetTrue`); the same within |eta| < 5 (= `genMetCalo`, which also drops the muons: none here); the particles
    beyond |eta| = 5.
  - section 1, the raw MET: `pfMet` against minus the sum of the 2667 `particleFlow` candidates and of the 2667 packed
    candidates; the groups (charged with `fromPV() > 0`, charged with `fromPV() == 0`, photons, neutral hadrons, HF
    pdgId 1 and 2); the CHS MET (= `RawChs`) and the track MET (`pvAssociationQuality() >= 4 && vertexRef().key() == 0`,
    `PhysicsTools/PatUtils/python/tools/pfforTrkMET_cff.py` line 5; = `RawTrk`); the jets of the Type-1 and the
    unclustered rest.
  - section 2, the PUPPI MET: minus the sum weighted by `puppiWeightNoLep()` (= `pfMetPuppi` up to the rounding of the
    packed weights) and by `puppiWeight()`; the weights; the groups; the leptons and their two weights; DeepMET.
  - section 3, the Type-1 by hand: every `patJets` / `patJetsPuppi` jet with `correctedP4('L3Absolute').pt() > 15` and
    charged + neutral EM fraction <= 0.9 adds `-(L123 - L1) x raw` (CHS, L1 = `correctedP4('L1FastJet')`) or
    `-(L123 - 1) x raw` (PUPPI); against the stored Type-1; the variants, the shifts, the significance.
  - section 4, the flags: the `Flag_` paths of the `TriggerResults` of the process PAT; the messages of the small job
    (`std`, `all`, `every`); the flagged rec-hits in `reducedEcalRecHitsEE` (time, flags), their eta, phi and PF
    threshold from the cell dump of 15, whether they are PF rec-hits (`particleFlowRecHitECAL`) or in a PF cluster
    (`particleFlowClusterECAL`).
  - It also writes `ledger_27_MET.txt` and `vectors_27_MET.txt` (M: the MET vectors; N: the neutrino; G: the groups; J:
    the Type-1 jets; F: the flags; L: every ECAL rec-hit with its laser correction; C: the flagged crystals; K: the
    PUPPI jets above 10 GeV).
- `metPages_27_MET.py` (`common/recoDisplay.py`) draws `met_27_MET.pdf`, pages 1 `raw`, 2 `puppi`, 3 `type1`, 4
  `filters`, 5 `event`, and the same pages as `met_27_MET_<page>_run1_event1.png`; its log: `pages: raw, puppi, type1,
  filters, event`. The chapter includes the PDF pages 1-3; page 4 (801 markers and the list of 27 flags) and page 5 (the
  event display) as PNG (Rule E2).

| figure | label | file |
|---|---|---|
| 27.1 | `fig:27_chain` | TikZ in the .tex |
| 27.2 | `fig:27_raw` | `met_27_MET.pdf` page 1 |
| 27.3 | `fig:27_puppi` | `met_27_MET.pdf` page 2 |
| 27.4 | `fig:27_type1` | `met_27_MET.pdf` page 3 |
| 27.5 | `fig:27_filters` | `met_27_MET_filters_run1_event1.png` (page 4) |
| 27.6 | `fig:27_event` | `met_27_MET_event_run1_event1.png` (page 5) |

## Step 1: the raw MET, minus the sum of all particles

```mermaid
flowchart LR
  gp["genParticles (signal)"] --> gv["genParticlesForMETAllVisible<br/>CandPtrSelector... (GenMETParticles_cff)<br/>RecoMET/Configuration"] --> gm["genMetTrue<br/>GenMETProducer<br/>RecoMET/METProducers"]
  gp --> gc["genCandidatesForMET"] --> gmc["genMetCalo<br/>GenMETProducer"]
  pf["particleFlow (2667)<br/>PFProducer, RecoParticleFlow/PFProducer"] --> pm["pfMet<br/>PFMETProducer<br/>RecoMET/METProducers"]
  tw["towerMaker"] --> cm["caloMet<br/>CaloMETProducer"]
  pm --> ppm["patPFMet<br/>PATMETProducer<br/>PhysicsTools/PatAlgos"] --> sm["slimmedMETs (uncorPt)<br/>PATMETSlimmer"]
```

### The commands

None new: the RECO job of chapter 15 (`chapter_15_CaloHit.md`, The cmsDriver.py command) and the DIGI job of chapter 11
(`chapter_11_DIGI.md`). Release lines (relative to `$CMSSW_RELEASE_BASE/src`):
`RecoMET/Configuration/python/RecoPFMET_cff.py` (4-7 the imports, 10 `recoPFMETTask = cms.Task(pfMet,
particleFlowForChargedMET, pfChMet, puppiNoLep, pfMetPuppi)`); `RecoMET/Configuration/python/GenMETParticles_cff.py`
(17-35 `genCandidatesForMET`, which also ignores 13; 37-54 `genParticlesForMETAllVisible`: ignores 12, 14, 16 and the
ids of invisible particles beyond the Standard Model); `RecoMET/METAlgorithms/src/METAlgo.cc` (20-27 the vector sum,
23 the threshold, 39-48 `sumet += cand->et()` at 45); `RecoMET/METAlgorithms/src/GenSpecificAlgo.cc` (49
`onlyFiducial && |eta| >= 5.0`, 55-61 `usePt`: the sum of `pt()`).

### Our analysis code

`met_27_MET.py` sections 0 and 1 (Overview). The comparison of the MET modules of a 2025 and a Phase-2 RECO+PAT job
(the red box of Step 1, and of Steps 2 and 4): the effective configurations written by `cmsDriver.py --no_exec` (no job
runs), as in `chapter_24_JEC.md`, Step 1. Every producer, filter and analyzer whose label contains `met` (any case),
minus those whose label contains `metadata`, `parametr`, `geometr`, `symmetr`, `meter` or `calorimetr`, is compared by
the md5 of its `dumpPython()`; the script also lists the `Flag_` paths, what is scheduled and the settings the red
boxes quote:

```bash
S=/tmp/$USER/met27; mkdir -p $S
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/p2_cfg.py --no_exec > $S/p2_driver.log 2>&1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/r3_cfg.py --no_exec > $S/r3_driver.log 2>&1
for c in p2 r3; do echo "== $c"; python3 - $S/${c}_cfg.py $S/${c}_met.json <<'EOF'
import sys, re, json, hashlib, importlib.util
# the MET modules of one effective configuration (cmsDriver --no_exec; nothing runs): md5 of dumpPython(), the Flag_
# paths, what is scheduled, and the settings the red boxes quote
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
def mod(l):
    x = getattr(p, l, None)
    return getattr(x, 'cpu', x) if x is not None and type(x).__name__.startswith('SwitchProducer') else x
md5 = lambda x: hashlib.md5(x.dumpPython().encode()).hexdigest()[:8]
skip = re.compile('metadata|parametr|geometr|symmetr|meter|calorimetr', re.I)
mods = {**p.producers_(), **p.filters_(), **p.analyzers_(), **getattr(p, 'switchProducers_', lambda: {})()}
met = {l: md5(mod(l)) for l in mods if re.search('met', l, re.I) and not skip.search(l)}
json.dump(met, open(sys.argv[2], 'w'))
print('modules whose label names the MET: %d' % len(met))
for l in ['pfMet', 'pfMetPuppi', 'puppiNoLep', 'genMetTrue', 'caloMet', 'corrPfMetType1', 'corrPfMetType1Puppi', 'pfMetT1',
          'pfMetT1Puppi', 'patPFMetT1T2Corr', 'patPFMetT1T2CorrPuppi', 'basicJetsForMet', 'jetSelectorForMet', 'cleanedPatJets',
          'patMETs', 'patMETsPuppi', 'slimmedMETs', 'slimmedMETsPuppi', 'fixedGridRhoAll', 'deepMETsResponseTune',
          'deepMETsResolutionTune', 'ecalLaserCorrFilter', 'ecalBadCalibFilter', 'EcalDeadCellTriggerPrimitiveFilter']:
    x = mod(l); print('   %-36s %s' % (l, md5(x) if x is not None else 'absent'))
sched = set(p.schedule_().moduleNames())
flags = sorted(n for n in p.paths_() if n.startswith('Flag_'))
inSched = [n for n in flags if p.paths_()[n] in p.schedule_()]
print('Flag_ paths %d, in the schedule %d' % (len(flags), len(inSched)))
for n in inSched:
    print('   %-42s %s' % (n, ' '.join(p.paths_()[n].moduleNames()) or '(empty)'))
print('scheduled:', ' '.join('%s %s' % (l, 'yes' if l in sched else 'no') for l in
      ['hcalnoise', 'HBHENoiseFilterResultProducer', 'eeBadScFilter', 'manystripclus53X', 'caloMet', 'pfTICL', 'pfMet', 'puppiNoLep', 'reducedEcalRecHitsEE']))
for l in ('deepMETsResponseTune', 'deepMETsResolutionTune'):
    x = mod(l); print('%s: %s, max_n_pf %d' % (l, x.graph_path.value().split('/models/')[1], x.max_n_pf.value()))
print('EcalDeadCellTriggerPrimitiveFilter doEEfilter', mod('EcalDeadCellTriggerPrimitiveFilter').doEEfilter.value())
ids = mod('ecalBadCalibFilter').baddetEcal.value()
dec = [(i >> 28, (i >> 25) & 7, -1 if (i >> 14) & 1 == 0 else 1) for i in ids]
print('ecalBadCalibFilter: %d crystals, ecalMinEt %g; det 3 subdet 2 (EE): %d, z-: %d, z+: %d' % (len(ids),
      mod('ecalBadCalibFilter').ecalMinEt.value(), sum(1 for d in dec if d[:2] == (3, 2)), sum(1 for d in dec if d[2] < 0), sum(1 for d in dec if d[2] > 0)))
print('ecalLaserCorrFilter: EB %g-%g, EE %g-%g, E > %g / %g GeV' % tuple(getattr(mod('ecalLaserCorrFilter'), a).value() for a in
      ('EBLaserMIN', 'EBLaserMAX', 'EELaserMIN', 'EELaserMAX', 'EBEnegyMIN', 'EEEnegyMIN')))
cg = [e for e in p.es_producers_().values() if e.type_() == 'CaloGeometryBuilder']
print('CaloGeometryBuilder SelectedCalos:', ' '.join(cg[0].SelectedCalos.value()) if cg else 'none')
x = mod('particleFlowTmp'); print('particleFlowTmp: %s %s' % (x.type_(), x.src.dumpPython().strip() if hasattr(x, 'src') else ''))
pu = mod('puppiNoLep'); print('puppiNoLep: DeltaZCut %g EtaMinUseDeltaZ %g regions %s' % (pu.DeltaZCut.value(), pu.EtaMinUseDeltaZ.value(),
      ' | '.join(','.join('%g-%g' % ab for ab in zip(a.etaMin.value(), a.etaMax.value())) for a in pu.algos)))
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Modifier_run2_common_cff import run2_common
from Configuration.Eras.Modifier_phase2_common_cff import phase2_common
from Configuration.Eras.Modifier_phase2_hgcal_cff import phase2_hgcal
from Configuration.Eras.Modifier_phase2_hcal_cff import phase2_hcal
print('modifiers: run2_common %s phase2_common %s phase2_hgcal %s phase2_hcal %s' % tuple(x._isChosen() for x in (run2_common, phase2_common, phase2_hgcal, phase2_hcal)))
EOF
done
python3 - $S/r3_met.json $S/p2_met.json <<'EOF'
import sys, json
r3, p2 = (json.load(open(f)) for f in sys.argv[1:3])
both = sorted(set(r3) & set(p2))
print('== compare: %d in 2025, %d in Phase-2, %d in both: %d SAME, DIFF: %s; only 2025: %s; only Phase-2: %s' % (len(r3), len(p2), len(both),
      sum(r3[l] == p2[l] for l in both), ' '.join(l for l in both if r3[l] != p2[l]) or 'none',
      ' '.join(sorted(set(r3) - set(p2))) or 'none', ' '.join(sorted(set(p2) - set(r3))) or 'none'))
EOF
```

prints (the two module blocks side by side; the paths of 2025 where they differ)

```
module                               Phase-2   2025
modules whose label names the MET    338       338
pfMet                                332ae4dd  SAME
pfMetPuppi                           f7be1d60  SAME
puppiNoLep                           8199f754  c3f68b0b
genMetTrue                           absent    absent
caloMet                              6c0fe759  SAME
corrPfMetType1                       31c415d5  SAME
corrPfMetType1Puppi                  def5624c  SAME
pfMetT1                              0e3e50ee  SAME
pfMetT1Puppi                         cdd97cdd  SAME
patPFMetT1T2Corr                     1bf73fda  SAME
patPFMetT1T2CorrPuppi                bd90b51d  SAME
basicJetsForMet                      bf6590fa  SAME
jetSelectorForMet                    60a50e41  SAME
cleanedPatJets                       92fe12a5  SAME
patMETs                              60ccdc1b  SAME
patMETsPuppi                         2ad116e0  SAME
slimmedMETs                          78ce815b  SAME
slimmedMETsPuppi                     45ab84bf  SAME
fixedGridRhoAll                      8acfba5a  SAME
deepMETsResponseTune                 be4dd199  f44d3032
deepMETsResolutionTune               2046da15  eac51c6e
ecalLaserCorrFilter                  363dcff7  SAME
ecalBadCalibFilter                   ba27eaa4  SAME
EcalDeadCellTriggerPrimitiveFilter   3401d1cd  3febe7f1
Flag_ paths 28, in the schedule 27 (both)
   Flag_BadChargedCandidateFilter             BadChargedCandidateFilter
   Flag_BadChargedCandidateSummer16Filter     BadChargedCandidateSummer16Filter
   Flag_BadPFMuonDzFilter                     BadPFMuonDzFilter
   Flag_BadPFMuonFilter                       BadPFMuonFilter
   Flag_BadPFMuonSummer16Filter               BadPFMuonSummer16Filter
   Flag_CSCTightHalo2015Filter                CSCTightHalo2015Filter
   Flag_CSCTightHaloFilter                    CSCTightHaloFilter
   Flag_CSCTightHaloTrkMuUnvetoFilter         CSCTightHaloTrkMuUnvetoFilter
   Flag_EcalDeadCellBoundaryEnergyFilter      EcalDeadCellBoundaryEnergyFilter
   Flag_EcalDeadCellTriggerPrimitiveFilter    EcalDeadCellTriggerPrimitiveFilter
   Flag_HBHENoiseFilter                       (empty)      2025: HBHENoiseFilter HBHENoiseFilterResultProducer
   Flag_HBHENoiseIsoFilter                    (empty)      2025: HBHENoiseIsoFilter HBHENoiseFilterResultProducer
   Flag_HcalStripHaloFilter                   HcalStripHaloFilter
   Flag_chargedHadronTrackResolutionFilter    chargedHadronTrackResolutionFilter
   Flag_ecalBadCalibFilter                    ecalBadCalibFilter
   Flag_ecalLaserCorrFilter                   ecalLaserCorrFilter
   Flag_eeBadScFilter                         (empty)      2025: eeBadScFilter
   Flag_globalSuperTightHalo2016Filter        globalSuperTightHalo2016Filter
   Flag_globalTightHalo2016Filter             globalTightHalo2016Filter
   Flag_goodVertices                          primaryVertexFilter
   Flag_hcalLaserEventFilter                  hcalLaserEventFilter
   Flag_hfNoisyHitsFilter                     hfNoisyHitsFilter
   Flag_muonBadTrackFilter                    muonBadTrackFilter
   Flag_trkPOGFilters                         logErrorTooManyClusters   2025: logErrorTooManyClusters toomanystripclus53X manystripclus53X
   Flag_trkPOG_logErrorTooManyClusters        logErrorTooManyClusters
   Flag_trkPOG_manystripclus53X               (empty)      2025: manystripclus53X
   Flag_trkPOG_toomanystripclus53X            (empty)      2025: toomanystripclus53X
scheduled (Phase-2): hcalnoise no HBHENoiseFilterResultProducer no eeBadScFilter no manystripclus53X no caloMet yes pfTICL yes pfMet yes puppiNoLep yes reducedEcalRecHitsEE yes
scheduled (2025):    hcalnoise yes HBHENoiseFilterResultProducer yes eeBadScFilter yes manystripclus53X yes caloMet yes pfTICL no pfMet yes puppiNoLep yes reducedEcalRecHitsEE yes
Phase-2: deepMETsResponseTune: deepmet_phase2/deepmet_resp_v1_phase2/model.graphdef, max_n_pf 12500
         deepMETsResolutionTune: deepmet_phase2/deepmet_v1_phase2/model.graphdef, max_n_pf 12500
2025:    deepMETsResponseTune: deepmet/deepmet_resp_v1_2018/model.graphdef, max_n_pf 4500
         deepMETsResolutionTune: deepmet/deepmet_v1_2018/model.graphdef, max_n_pf 4500
EcalDeadCellTriggerPrimitiveFilter doEEfilter   Phase-2 False   2025 True
ecalBadCalibFilter: 35 crystals, ecalMinEt 50; det 3 subdet 2 (EE): 35, z-: 18, z+: 17   (both)
ecalLaserCorrFilter: EB 0.3-2, EE 0.3-20, E > 10 / 10 GeV   (both)
CaloGeometryBuilder SelectedCalos: Phase-2 HCAL ZDC EcalBarrel TOWER HGCalEESensitive HGCalHESiliconSensitive HGCalHEScintillatorSensitive
                                   2025    HCAL ZDC EcalBarrel EcalEndcap EcalPreshower TOWER
particleFlowTmp: Phase-2 PFCandidateListMerger cms.VInputTag("particleFlowTmpBarrel", "pfTICL")
                 2025    PFProducer
puppiNoLep: Phase-2 DeltaZCut 0.1 EtaMinUseDeltaZ 4 regions 0-2.5,2.5-3.5 | 3.5-10
            2025    DeltaZCut 0.3 EtaMinUseDeltaZ 2.4 regions 0-2.5 | 2.5-3,3-10
modifiers: Phase-2 run2_common True phase2_common True phase2_hgcal True phase2_hcal True
           2025    run2_common True phase2_common False phase2_hgcal False phase2_hcal False
== compare: 338 in 2025, 338 in Phase-2, 338 in both: 336 SAME, DIFF: deepMETsResolutionTune deepMETsResponseTune; only 2025: none; only Phase-2: none
```

(`puppiNoLep` and `EcalDeadCellTriggerPrimitiveFilter` do not contain `met` and are not among the 338.)

## Step 2: the PUPPI MET

```mermaid
flowchart LR
  pf["particleFlow (2667)"] --> pnl["puppiNoLep<br/>PuppiProducer (puppiNoLep = True)<br/>CommonTools/PileupAlgos"]
  pf --> pmp["pfMetPuppi<br/>PFMETProducer, srcWeights puppiNoLep<br/>RecoMET/METProducers"]
  pnl --> pmp
  pmp --> ppm["patPFMetPuppi<br/>PATMETProducer"] --> smp["slimmedMETsPuppi (uncorPt)<br/>PATMETSlimmer"]
  pk["packedPFCandidates (MiniAOD)"] --> dm["deepMETsResponseTune, deepMETsResolutionTune<br/>DeepMETProducer (TensorFlow)<br/>RecoMET/METPUSubtraction"] --> sm["slimmedMETs<br/>(addDeepMETs: RawDeepResponseTune,<br/>RawDeepResolutionTune)"]
```

### The commands

None new: the RECO job of chapter 15 (`puppiNoLep`, `pfMetPuppi`) and the PAT job of chapter 24 (DeepMET). Release
lines: `CommonTools/PileupAlgos/python/Puppi_cff.py` (74-102 `phase2_common`: 77 `EtaMinUseDeltaZ = 4.0`, 78
`DeltaZCut = 0.1`, the regions; 107-109 `puppiNoLep = puppi.clone(puppiNoLep = True)`);
`CommonTools/PileupAlgos/plugins/PuppiProducer.cc` (197 the lepton test; 270-271 the identity 3 for a lepton in the
branch of RECO candidates without vertex association, the one our job takes, `useVertexAssociation = False` in
`params_27_MET.txt`; the same at 209-210 in the branch with vertex association, which our job does not take);
`CommonTools/PileupAlgos/src/PuppiContainer.cc` (308-310: identity 3 gets the weight 1);
`RecoMET/METPUSubtraction/python/deepMETProducer_cff.py` (7 `deepMETsResolutionTune` = the default, 8-10
`deepMETsResponseTune` with `deepmet_resp_v1_2018`, 12-22 `phase2_common`: `max_n_pf = 12500` and the `deepmet_phase2`
models, 24-28 `run2_jme_2016`); `RecoMET/METPUSubtraction/plugins/DeepMETProducer.cc` (84-94 the inputs of each
candidate: dxy, dz, eta, mass, pt, puppiWeight, px, py, charge, pdgId, fromPV; 97-98 the loop stops at `max_n_pf`,
"`// output a warning?`"; 135-136 the defaults `max_n_pf = 4500`, `deepmet_v1_2018`).

### Our analysis code

`met_27_MET.py` section 2 (Overview). The charged packed candidates by `fromPV()` and their `puppiNoLep` weights (the
text: 574 of the 600 candidates with `fromPV() == 1` get 0):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, collections
sys.path.insert(0, 'common')
from recoCommon import Event
# the charged packed candidates by fromPV() and their puppiWeightNoLep (the weights of pfMetPuppi)
mini = Event(sys.argv[1])
cnt = collections.defaultdict(lambda: [0, 0., 0, 0, 0, 0.])
for c in mini.get('vector<pat::PackedCandidate>', 'packedPFCandidates'):
    if c.charge() == 0: continue
    w = c.puppiWeightNoLep(); r = cnt[c.fromPV()]
    r[0] += 1; r[1] += c.pt(); r[2] += w == 0; r[3] += w == 1; r[4] += 0 < w < 1; r[5] += w * c.pt()
for k in sorted(cnt):
    n, s, z, o, b, ws = cnt[k]
    print('charged fromPV() %d: %4d candidates, %7.2f GeV; puppiWeightNoLep 0: %d, 1: %d, between: %d; sum w pT %.2f' % (k, n, s, z, o, b, ws))
EOF
```

prints

```
charged fromPV() 0:  947 candidates,  713.03 GeV; puppiWeightNoLep 0: 947, 1: 0, between: 0; sum w pT 0.00
charged fromPV() 1:  600 candidates,  437.80 GeV; puppiWeightNoLep 0: 574, 1: 19, between: 7; sum w pT 43.95
charged fromPV() 2:   26 candidates,   62.90 GeV; puppiWeightNoLep 0: 10, 1: 16, between: 0; sum w pT 57.80
charged fromPV() 3:   62 candidates,   56.14 GeV; puppiWeightNoLep 0: 0, 1: 62, between: 0; sum w pT 56.14
```

The DeepMET models of the release (the data package the release links, and its models):

```bash
ls -l $CMSSW_RELEASE_BASE/external/$SCRAM_ARCH/data/RecoMET/METPUSubtraction | sed 's/.*-> //'
ls /cvmfs/cms.cern.ch/share/cms/data-RecoMET-METPUSubtraction/V01-03-00/RecoMET/METPUSubtraction/data/models/{deepmet,deepmet_phase2}
```

prints

```
../../../../../../../../el9_amd64_gcc12/cms/data-RecoMET-METPUSubtraction/V01-03-00/RecoMET/METPUSubtraction
/cvmfs/cms.cern.ch/share/cms/data-RecoMET-METPUSubtraction/V01-03-00/RecoMET/METPUSubtraction/data/models/deepmet:
1
2
3
config.pbtxt
deepmet_resp_v1_2016
deepmet_resp_v1_2018
deepmet_v1_2018

/cvmfs/cms.cern.ch/share/cms/data-RecoMET-METPUSubtraction/V01-03-00/RecoMET/METPUSubtraction/data/models/deepmet_phase2:
1
2
config.pbtxt
deepmet_resp_v1_phase2
deepmet_v1_phase2
```

(`1`, `2`, `3` and `config.pbtxt` are the same models for the inference server; `deepmet_resp_v1_2018/model.graphdef`
resolves to `deepmet/2/model.graphdef`.) The configuration comparison of Step 1 gives the models and `max_n_pf` of
both jobs.

## Step 3: Type-1, the jet corrections propagated, and the significance

```mermaid
flowchart LR
  chs["ak4PFJetsCHS (RECO)"] --> c1["corrPfMetType1<br/>PFJetMETcorrInputProducer<br/>JetMETCorrections/Type1MET<br/>ak4PFCHSL1FastL2L3Corrector, offset L1FastJet"]
  pm["pfMet"] --> t1["pfMetT1<br/>CorrectedPFMETProducer<br/>JetMETCorrections/Type1MET"]
  c1 --> t1
  t1 --> pmets["patMETs<br/>PATMETProducer<br/>PhysicsTools/PatAlgos<br/>+ METSignificance"] --> sm["slimmedMETs<br/>PATMETSlimmer"]
  pj["patJets"] --> bj["basicJetsForMet<br/>PATJetCleanerForType1MET"] --> js["jetSelectorForMet<br/>PATJetSelector"] --> cj["cleanedPatJets<br/>PATJetCleaner"]
  cj --> t12["patPFMetT1T2Corr<br/>PATPFJetMETcorrInputProducer"] --> var["patPFMetT1Txy, patPFMetT0pcT1, patPFMetT1Smear, shifts<br/>CorrectedPATMETProducer"] --> sm
  cj --> pmets
  jer["global tag: JetResolutionRcd AK4PFchs_pt/_phi,<br/>JetResolutionScaleFactorRcd"] --> pmets
  rho["fixedGridRhoAll"] --> pmets
  lep["pfeGammaToCandidate (electrons, photons),<br/>selectedPatMuons"] --> pmets
```

The PUPPI chain is the same with `ak4PFJetsPuppi`, `corrPfMetType1Puppi`, `pfMetT1Puppi`, `patMETsPuppi`,
`slimmedMETsPuppi` (`srcWeights puppiNoLep`, the labels `AK4PFPuppi_*`).

### The commands

None new: the PAT job of chapter 24 (`chapter_24_JEC.md`, The cmsDriver.py command). Release lines:
`PhysicsTools/PatAlgos/python/producersLayer1/metProducer_cfi.py` (3 the import of `METSignificanceParams`, 8
`metSource = cms.InputTag("pfMetT1")`); `JetMETCorrections/Type1MET/python/correctionTermsPfMetType1Type2_cff.py` (34-46
`corrPfMetType1`: `src = 'ak4PFJetsCHS'`, `offsetCorrLabel = 'ak4PFCHSL1FastjetCorrector'`, `jetCorrLabel =
'ak4PFCHSL1FastL2L3Corrector'`, `type1JetPtThreshold = 15.0`, `skipEM = True`, `skipEMfractionThreshold = 0.90`,
`skipMuons = True`, `skipMuonSelection = 'isGlobalMuon | isStandAloneMuon'`);
`JetMETCorrections/Type1MET/interface/PFJetMETcorrInputProducerT.h` (84-86 `jetCorrLabelRes` "for data", 160-161 the
switch on `isRealData`, 178-180 `skipEM`, 185-196 the muons, 207 the threshold on the corrected pT, 208-216 the offset,
230-232 the sum); `JetMETCorrections/Type1MET/interface/JetCleanerForType1METT.h` (154-156 EM, 161-172 muons, 183-186
threshold); `RecoMET/METAlgorithms/src/METSignificance.cc` (35-36 `dR2match`, 67-75 leptons above 10 GeV into the
footprint, 77-90 the jets of the covariance, 93-110 `sumPtUnclustered`, 112-163 the jets: 134-135 the resolutions,
136-137 the scale factor commented out, 139-149 the factor per eta, 152-157 the covariance; 165-172 the pseudo-jet;
183-196 `getSignificance`, `sig = met^T C^-1 met`; 198-207 `cleanJet`, dR < 0.4 to any lepton, no pT cut);
`RecoMET/METProducers/python/METSignificanceParams_cfi.py` (6 `jetThreshold = 15`, 9 `dRMatch = 0.4`, 12 `jeta`, 15-17
Run I commented out, 18 the comment "`#Run II MC, based on 80X`", 19-20 `jpar`, `pjpar`);
`PhysicsTools/PatAlgos/plugins/PATMETProducer.cc` (172-178 the significance and `setMETSumPtUnclustered`, 256-265 rho
and the resolutions from the EventSetup, 274-282 `getCovariance`); `CondFormats/JetMETObjects/src/JetResolutionObject.cc`
(386-414 `getRecord`: `nullptr` if no record has all bins valid; 236-291 the text parser);
`CondFormats/JetMETObjects/interface/JetResolutionObject.h` (132 `is_inside`: min <= value < max);
`JetMETCorrections/Modules/src/JetResolution.cc` (28-34 `if (!record) return 1;`).

### Our analysis code

`met_27_MET.py` section 3 (Overview). The Type-1 MET and the significance of both METs redone from the PAT jets of the
MiniAOD, first with the stored factors and the 2025 resolutions, then with the jet corrections and the jet resolutions
of the Phase-2 global tag (conddb dump, written to text in the formats of `JetCorrectorParameters` and
`JetResolutionObject`; the JEC part as in `chapter_24_JEC.md`, Step 1); the rho scan of the red box; the two jets a
lepton takes out of the covariance, put back (about 55 s):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, re, os, math, subprocess, tempfile, xml.etree.ElementTree as ET
import ROOT
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libCondFormatsJetMETObjects')
sys.path.insert(0, 'common')
from recoCommon import Event, dr
# The Type-1 MET and the MET significance of slimmedMETs (CHS) and slimmedMETsPuppi, redone from the PAT jets of our
# MiniAOD: with the stored factors, then with the jet corrections and the jet resolutions of the Phase-2 global tag
# (conddb dump, written to text in the formats of JetCorrectorParameters and JetResolutionObject)
mini, reco = Event(sys.argv[1]), Event(sys.argv[2])
GT = {'2025': '150X_mcRun3_2025_realistic_v1', 'Phase-2': '150X_mcRun4_realistic_v1'}
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
tmp = tempfile.mkdtemp()
rec = {g: [l.split() for l in sh('conddb', 'list', t).splitlines() if len(l.split()) >= 3] for g, t in GT.items()}
def payload(g, record, label):
    tag = [r[2] for r in rec[g] if r[0] == record and r[1] == label][0]
    iov = [l.split() for l in sh('conddb', 'list', tag).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)][-1]
    return tag, iov[1], ET.fromstring(sh('conddb', 'dump', iov[3])).find('cmsCondPayload')
def jec(g, lab, levels):       # FactorizedJetCorrector on the payload text (as in chapter_24_JEC.md)
    tag, day, root = payload(g, 'JetCorrectionsRecord', lab)
    key = {'1': 'L2Relative', '2': 'L3Absolute', '10': 'L1FastJet'}
    v = ROOT.vector('JetCorrectorParameters')()
    items = {key.get(it.find('first').text): it for it in root.find('corrections-').findall('item')}
    for lev in levels:
        d = items[lev].find('second/mDefinitions'); f = os.path.join(tmp, '%s_%s_%s.txt' % (g, lab, lev))
        with open(f, 'w') as o:
            o.write('{%d %s %d %s %s Correction %s}\n' % (len(d.findall('mBinVar/item')), ' '.join(x.text for x in d.findall('mBinVar/item')),
                    len(d.findall('mParVar/item')), ' '.join(x.text for x in d.findall('mParVar/item')), d.find('mFormula').text, d.find('mLevel').text))
            for r in items[lev].findall('second/mRecords/item'):
                par = [x.text for x in r.findall('mParameters/item')]
                o.write('%s %s %d %s\n' % (r.find('mMin/item').text, r.find('mMax/item').text, len(par), ' '.join(par)))
        v.push_back(ROOT.JetCorrectorParameters(f))
    return ROOT.FactorizedJetCorrector(v), tag, day
def jer(g, label):             # JME::JetResolution on the payload text
    tag, day, root = payload(g, 'JetResolutionRcd', label)
    d = root.find('m-definition'); f = os.path.join(tmp, '%s_%s.txt' % (g, label))
    bins, rhos, ptmax = set(), set(), []
    with open(f, 'w') as o:
        bn, vn = [x.text for x in d.findall('m-bins-name/item')], [x.text for x in d.findall('m-variables-name/item')]
        o.write('{%d %s %d %s %s Resolution}\n' % (len(bn), ' '.join(bn), len(vn), ' '.join(vn), d.find('m-formula-str').text))
        for r in root.findall('m-records/item'):
            b = [(float(x.find('min').text), float(x.find('max').text)) for x in r.findall('m-bins-range/item')]
            v = [(float(x.find('min').text), float(x.find('max').text)) for x in r.findall('m-variables-range/item')]
            p = [x.text for x in r.findall('m-parameters-values/item')]
            bins.add(b[0]); rhos.add(b[1]); ptmax.append(v[0][1])
            o.write('%s %d %s %s\n' % (' '.join('%.9g %.9g' % x for x in b), 2 * len(v) + len(p), ' '.join('%.9g %.9g' % x for x in v), ' '.join(p)))
    return ROOT.JME.JetResolution(f), tag, day, len(bins), sorted(rhos), (min(ptmax), max(ptmax))
rhoFJ = mini.get('double', 'fixedGridRhoFastjetAll')[0]; rhoAll = mini.get('double', 'fixedGridRhoAll')[0]
print('rho: fixedGridRhoFastjetAll %.3f (the L1FastJet of the Type-1), fixedGridRhoAll %.3f (the significance)' % (rhoFJ, rhoAll))
leps = [(l.eta(), l.phi(), l.pt(), k) for k, c in (('electron', 'slimmedElectrons'), ('muon', 'slimmedMuons'), ('photon', 'slimmedPhotons'))
        for l in mini.get('vector<pat::%s>' % k.capitalize(), c)]
P = METSIG = dict(jeta=[0.8, 1.3, 1.9, 2.5], jpar=[1.39, 1.26, 1.21, 1.23, 1.28], pjpar=[-0.2586, 0.6173])   # patMETs.parameters
def cov_jets(jets, res, rho):
    xx = xy = yy = 0.
    for j in jets:
        p = ROOT.JME.JetParameters(); p.setJetPt(j['pt']); p.setJetEta(j['eta']); p.setRho(rho)
        sp, sf = res[0].getResolution(p), res[1].getResolution(p)
        sc = P['jpar'][sum(1 for e in P['jeta'] if abs(j['eta']) >= e)]
        dpt, dph, c, s = sc * j['pt'] * sp, j['pt'] * sf, math.cos(j['phi']), math.sin(j['phi'])
        xx += dpt**2 * c * c + dph**2 * s * s; xy += (dpt**2 - dph**2) * c * s; yy += dph**2 * c * c + dpt**2 * s * s
    return xx, xy, yy
def sig(mx, my, xx, xy, yy):
    det = xx * yy - xy * xy
    return (mx * mx * yy - 2 * mx * my * xy + my * my * xx) / det
for name, jlab, mlab, lab, levels in (('CHS', 'patJets', 'slimmedMETs', 'AK4PFchs', ['L1FastJet', 'L2Relative', 'L3Absolute']),
                                     ('PUPPI', 'patJetsPuppi', 'slimmedMETsPuppi', 'AK4PFPuppi', ['L2Relative', 'L3Absolute'])):
    met = mini.get('vector<pat::MET>', mlab)[0]
    rx, ry = met.uncorPt() * math.cos(met.uncorPhi()), met.uncorPt() * math.sin(met.uncorPhi())
    jets = []
    for j in mini.get('vector<pat::Jet>', jlab):
        raw = j.correctedP4('Uncorrected'); u = j.jecFactor('Uncorrected')
        jets.append(dict(raw=raw.pt(), eta=raw.eta(), phi=raw.phi(), area=j.jetArea(), pt=j.pt(),
                         emf=j.chargedEmEnergyFraction() + j.neutralEmEnergyFraction(), muf=j.muonEnergyFraction(),
                         l1=(j.jecFactor('L1FastJet') / u if name == 'CHS' else 1.), l123=1. / u,
                         gen=(j.genJet().pt() if j.genJet() else -1)))
    print('== %s: %s (%d jets), %s; raw MET %.3f at %.4f' % (name, jlab, len(jets), mlab, met.uncorPt(), met.uncorPhi()))
    print('   jets with a muon energy fraction > 0: %d' % sum(1 for j in jets if j['muf'] > 0))
    for g in GT:
        if g == '2025':
            fac = [(j['l1'], j['l123']) for j in jets]; what = 'the stored factors (PAT)'
        else:
            corr, tag, day = jec(g, lab, levels); fac = []
            for j in jets:
                corr.setJetEta(j['eta']); corr.setJetPt(j['raw']); corr.setJetA(j['area']); corr.setRho(rhoFJ)
                f = list(corr.getSubCorrections()); fac.append((f[0] if name == 'CHS' else 1., f[-1]))
            what = '%s (%s)' % (tag, day)
        sel = [(j, f) for j, f in zip(jets, fac) if j['emf'] <= 0.9 and j['raw'] * f[1] > 15]
        dx = -sum((f[1] - f[0]) * j['raw'] * math.cos(j['phi']) for j, f in sel)
        dy = -sum((f[1] - f[0]) * j['raw'] * math.sin(j['phi']) for j, f in sel)
        tx, ty = rx + dx, ry + dy
        print('   Type-1, %s %s: %d jets, shift %.2f -> %.3f GeV at %.4f' % (g, what, len(sel), math.hypot(dx, dy), math.hypot(tx, ty), math.atan2(ty, tx)))
        if g == '2025': print('      stored %s: %.3f at %.4f' % (mlab, met.pt(), met.phi()))
        soft = [(j, f) for j, f in sel if j['raw'] < 10]
        if soft:
            sx = -sum((f[1] - f[0]) * j['raw'] * math.cos(j['phi']) for j, f in soft); sy = -sum((f[1] - f[0]) * j['raw'] * math.sin(j['phi']) for j, f in soft)
            print('      the %d jets of raw pT < 10 GeV: shift %.2f GeV; without them %.2f GeV at %.4f' % (len(soft), math.hypot(sx, sy), math.hypot(tx - sx, ty - sy), math.atan2(ty - sy, tx - sx)))
        for j, f in zip(jets, fac):
            if 3.5 < j['raw'] < 20 and 10 < j['raw'] * f[1] < 20 and j['emf'] <= 0.9:
                print('      raw %5.2f eta %6.3f: L123 %.4f -> %5.2f GeV%s' % (j['raw'], j['eta'], f[1], j['raw'] * f[1], ' (enters)' if j['raw'] * f[1] > 15 else ''))
    # the significance (METSignificance.cc): the Type-1 jets above 15 GeV not within 0.4 of an electron, muon or photon
    t1 = [j for j in jets if j['emf'] <= 0.9 and j['pt'] > 15]
    near = [(j, [l for l in leps if dr(l[0], l[1], j['eta'], j['phi']) < 0.4]) for j in t1]
    cj = [j for j, n in near if not n]
    for j, n in near:
        if n: print('   jet %.2f GeV at eta %.3f: out of the covariance, %s' % (j['pt'], j['eta'], ', '.join('%s %.2f GeV at dR %.3f' % (l[3], l[2], dr(l[0], l[1], j['eta'], j['phi'])) for l in n)))
    C = met.getSignificanceMatrix(); sxx, sxy, syy = C(0, 0), C(0, 1), C(1, 1); upt = met.metSumPtUnclustered()
    pseudo = P['pjpar'][0]**2 + P['pjpar'][1]**2 * upt
    mx, my = met.px(), met.py()
    print('   stored: cov xx %.3f xy %.3f yy %.3f, sumPtUnclustered %.2f GeV, S %.4f' % (sxx, sxy, syy, upt, met.metSignificance()))
    for g in GT:
        res = jer(g, lab + '_pt'), jer(g, lab + '_phi')
        if g == '2025' or name == 'CHS':
            print('   %s %s (%s), %s: %d eta bins, rho bins %s, JetPt %g-%g' % (g, res[0][1], res[0][2], res[1][1], res[0][3],
                  ' '.join('%.2f-%.2f' % r for r in res[0][4]), *res[0][5]))
        r = (res[0][0], res[1][0])
        xx, xy, yy = cov_jets(cj, r, rhoAll)
        print('   %s: %d jets in the covariance: jets xx %.3f xy %.3f yy %.3f; + pseudo-jet %.3f -> S %.4f; jets %.1f, pseudo-jet %.1f GeV^2 of the trace' % (
              g, len(cj), xx, xy, yy, pseudo, sig(mx, my, xx + pseudo, xy, yy + pseudo), xx + yy, 2 * pseudo))
        for rho in (44.30, 44.31, 70., 89.99, 90., rhoAll * 200 / 64):
            xx, xy, yy = cov_jets(cj, r, rho)
            print('      rho %6.2f: jets trace %8.1f, S %.4f' % (rho, xx + yy, sig(mx, my, xx + pseudo, xy, yy + pseudo)))
    print('   sqrt(S) %.3f; MET / its resolution along the MET: %.3f' % (math.sqrt(met.metSignificance()),
          met.pt() / math.sqrt((mx * mx * sxx + 2 * mx * my * sxy + my * my * syy) / met.pt()**2)))
    if name == 'CHS':   # the jets taken out by a lepton, put back as jets: their constituents leave the unclustered sum
        r = (jer('2025', lab + '_pt')[0], jer('2025', lab + '_phi')[0])
        out = [j for j, n in near if n]
        rj = reco.get('vector<reco::PFJet>', 'ak4PFJetsCHS')
        drop = 0.
        for j in out:
            rr = min(rj, key=lambda x: dr(x.eta(), x.phi(), j['eta'], j['phi']))
            d = [rr.daughter(i) for i in range(rr.numberOfDaughters())]
            el = [x for x in d if abs(x.pdgId()) == 11 and x.pt() > 10]
            s = sum(x.pt() for x in d) - sum(x.pt() for x in el)
            drop += s
            xx, xy, yy = cov_jets([j], r, rhoAll)
            print('   jet %.2f GeV: %d constituents, sum pT %.2f GeV without its electrons above 10 GeV; as unclustered %.1f GeV^2 per axis, as a jet xx %.1f yy %.1f GeV^2' % (
                  j['pt'], len(d), s, P['pjpar'][1]**2 * s, xx, yy))
        xx, xy, yy = cov_jets(cj + out, r, rhoAll); ps = P['pjpar'][0]**2 + P['pjpar'][1]**2 * (upt - drop)
        print('   with these jets in the covariance: S %.4f (stored %.4f)' % (sig(mx, my, xx + ps, xy, yy + ps), met.metSignificance()))
EOF
```

prints

```
rho: fixedGridRhoFastjetAll 39.565 (the L1FastJet of the Type-1), fixedGridRhoAll 37.673 (the significance)
== CHS: patJets (127 jets), slimmedMETs; raw MET 60.799 at -2.4775
   jets with a muon energy fraction > 0: 3
   Type-1, 2025 the stored factors (PAT): 9 jets, shift 21.72 -> 42.495 GeV at -2.7081
      stored slimmedMETs: 42.495 at -2.7082
      raw 19.70 eta  1.200: L123 0.8156 -> 16.07 GeV (enters)
      raw 16.08 eta -2.146: L123 0.9284 -> 14.93 GeV
      raw 13.88 eta -2.048: L123 0.9589 -> 13.31 GeV
      raw 14.95 eta -2.154: L123 0.8556 -> 12.79 GeV
      raw 14.44 eta  1.853: L123 0.8411 -> 12.14 GeV
      raw 11.38 eta  2.026: L123 0.9303 -> 10.58 GeV
      raw 15.32 eta  0.970: L123 0.6816 -> 10.45 GeV
   Type-1, Phase-2 JetCorrectorParametersCollection_Winter22Run3_V1_MC_AK4PFchs (2022-06-30): 10 jets, shift 17.45 -> 46.327 GeV at -2.6614
      raw 19.70 eta  1.200: L123 0.8678 -> 17.10 GeV (enters)
      raw 16.08 eta -2.146: L123 1.0384 -> 16.70 GeV (enters)
      raw 13.88 eta -2.048: L123 1.0465 -> 14.53 GeV
      raw 14.95 eta -2.154: L123 0.9792 -> 14.64 GeV
      raw 14.44 eta  1.853: L123 0.9300 -> 13.43 GeV
      raw 11.38 eta  2.026: L123 1.0003 -> 11.38 GeV
      raw 15.32 eta  0.970: L123 0.7162 -> 10.98 GeV
   jet 79.03 GeV at eta -1.575: out of the covariance, electron 12.50 GeV at dR 0.014
   jet 28.51 GeV at eta 0.417: out of the covariance, electron 6.30 GeV at dR 0.024
   stored: cov xx 1501.656 xy 38.568 yy 1591.232, sumPtUnclustered 2561.65 GeV, S 1.1692
   2025 JR_Summer19UL18_JRV2_MC_PtResolution_AK4PFchs (2020-11-05), JR_Summer19UL18_JRV2_MC_PhiResolution_AK4PFchs: 26 eta bins, rho bins 0.00-7.35 7.35-13.26 13.26-19.17 19.17-25.08 25.08-30.99 30.99-36.90 36.90-90.00, JetPt 3000-3000
   2025: 7 jets in the covariance: jets xx 525.448 xy 38.568 yy 615.024; + pseudo-jet 976.208 -> S 1.1692; jets 1140.5, pseudo-jet 1952.4 GeV^2 of the trace
      rho  44.30: jets trace   1140.5, S 1.1692
      rho  44.31: jets trace   1140.5, S 1.1692
      rho  70.00: jets trace   1140.5, S 1.1692
      rho  89.99: jets trace   1140.5, S 1.1692
      rho  90.00: jets trace  45592.3, S 0.0718
      rho 117.73: jets trace  45592.3, S 0.0718
   Phase-2 JR_Spring16_25nsV6_MC_PtResolution_AK4PFchs (2016-07-05), JR_Spring16_25nsV6_MC_PhiResolution_AK4PFchs: 26 eta bins, rho bins 0.00-6.73 6.73-12.51 12.51-18.29 18.29-24.08 24.08-44.31, JetPt 292.6-3132
   Phase-2: 7 jets in the covariance: jets xx 384.588 xy 43.589 yy 450.258; + pseudo-jet 976.208 -> S 1.2866; jets 834.8, pseudo-jet 1952.4 GeV^2 of the trace
      rho  44.30: jets trace    834.8, S 1.2866
      rho  44.31: jets trace  45592.3, S 0.0718
      rho  70.00: jets trace  45592.3, S 0.0718
      rho  89.99: jets trace  45592.3, S 0.0718
      rho  90.00: jets trace  45592.3, S 0.0718
      rho 117.73: jets trace  45592.3, S 0.0718
   sqrt(S) 1.081; MET / its resolution along the MET: 1.080
   jet 79.03 GeV: 22 constituents, sum pT 61.43 GeV without its electrons above 10 GeV; as unclustered 23.4 GeV^2 per axis, as a jet xx 60.5 yy 189.4 GeV^2
   jet 28.51 GeV: 19 constituents, sum pT 32.26 GeV without its electrons above 10 GeV; as unclustered 12.3 GeV^2 per axis, as a jet xx 69.0 yy 6.1 GeV^2
   with these jets in the covariance: S 1.0448 (stored 1.1692)
== PUPPI: patJetsPuppi (11 jets), slimmedMETsPuppi; raw MET 42.954 at -2.2335
   jets with a muon energy fraction > 0: 0
   Type-1, 2025 the stored factors (PAT): 5 jets, shift 19.46 -> 24.139 GeV at -2.0792
      stored slimmedMETsPuppi: 24.140 at -2.0791
      the 2 jets of raw pT < 10 GeV: shift 12.65 GeV; without them 36.30 GeV at -2.1963
      raw  7.45 eta -2.664: L123 2.3078 -> 17.19 GeV (enters)
      raw  7.23 eta -2.711: L123 2.3078 -> 16.68 GeV (enters)
      raw 11.01 eta -2.025: L123 1.2499 -> 13.76 GeV
      raw  9.50 eta  0.644: L123 1.0813 -> 10.28 GeV
      raw  8.73 eta  1.829: L123 1.1761 -> 10.27 GeV
      raw  5.95 eta  4.835: L123 1.6851 -> 10.03 GeV
   Type-1, Phase-2 JetCorrectorParametersCollection_Winter22Run3_V1_MC_AK4PFPuppi (2022-06-30): 3 jets, shift 7.21 -> 35.935 GeV at -2.1921
      raw  7.45 eta -2.664: L123 1.4905 -> 11.10 GeV
      raw  7.23 eta -2.711: L123 1.4905 -> 10.77 GeV
      raw 11.01 eta -2.025: L123 1.2335 -> 13.58 GeV
      raw  9.50 eta  0.644: L123 1.0902 -> 10.36 GeV
      raw  8.73 eta  1.829: L123 1.1659 -> 10.18 GeV
      raw  5.95 eta  4.835: L123 1.7784 -> 10.59 GeV
   jet 78.79 GeV at eta -1.575: out of the covariance, electron 12.50 GeV at dR 0.011
   stored: cov xx 408.062 xy 129.212 yy 581.662, sumPtUnclustered 169.54 GeV, S 0.8961
   2025 JR_Summer19UL18_JRV2_MC_PtResolution_AK4PFPuppi (2020-11-05), JR_Summer19UL18_JRV2_MC_PhiResolution_AK4PFPuppi: 26 eta bins, rho bins 0.00-7.35 7.35-13.26 13.26-19.17 19.17-25.08 25.08-30.99 30.99-36.90 36.90-90.00, JetPt 3000-3000
   2025: 4 jets in the covariance: jets xx 343.390 xy 129.212 yy 516.990; + pseudo-jet 64.672 -> S 0.8961; jets 860.4, pseudo-jet 129.3 GeV^2 of the trace
      rho  44.30: jets trace    860.4, S 0.8961
      rho  44.31: jets trace    860.4, S 0.8961
      rho  70.00: jets trace    860.4, S 0.8961
      rho  89.99: jets trace    860.4, S 0.8961
      rho  90.00: jets trace  45308.4, S 0.0211
      rho 117.73: jets trace  45308.4, S 0.0211
   Phase-2: 4 jets in the covariance: jets xx 280.994 xy 87.423 yy 406.819; + pseudo-jet 64.672 -> S 1.1297; jets 687.8, pseudo-jet 129.3 GeV^2 of the trace
      rho  44.30: jets trace    687.8, S 1.1297
      rho  44.31: jets trace  45308.4, S 0.0211
      rho  70.00: jets trace  45308.4, S 0.0211
      rho  89.99: jets trace  45308.4, S 0.0211
      rho  90.00: jets trace  45308.4, S 0.0211
      rho 117.73: jets trace  45308.4, S 0.0211
   sqrt(S) 0.947; MET / its resolution along the MET: 0.947
```

(The "jets with a muon energy fraction > 0" are not among the Type-1 jets: `muf` is 0.000 for all nine in
`met_27_MET.txt`. The lepton list is `slimmedElectrons`, `slimmedMuons`, `slimmedPhotons` of MiniAOD; `patMETs` reads
`pfeGammaToCandidate:electrons`, `selectedPatMuons`, `pfeGammaToCandidate:photons` in the PAT job (`pfeGammaToCandidate`,
a `PFEGammaToCandidate`, on `selectedPatElectrons` and `selectedPatPhotons`, both with `cut = ''`; `selectedPatMuons`
with `pt > 5 || isPFMuon || ...`; read from `24_JEC/step8_MINIAOD_24_JEC_cfg.py` loaded in python), of which the slimmed
collections are the copies: the stored covariance, reproduced to the last digit with this list, shows that the same two
jets were left out.)

The switch of `L2Relative` of `AK4PFPuppi` in the bin of the two soft PUPPI jets (the yellow box and the second red
box), in both global tags:

```bash
python3 - 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1 <<'EOF'
import sys, re, subprocess, xml.etree.ElementTree as ET
# L2Relative of AK4PFPuppi in the eta bin of our two soft PUPPI jets (eta -2.664 and -2.711): the switch of the formula
# (x < switch: the constant [9]) and the constant, in the 2025 and the Phase-2 global tags (conddb dump of the payload)
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
for gt in sys.argv[1:]:
    tag = [l.split()[2] for l in sh('conddb', 'list', gt).splitlines() if l.split()[:2] == ['JetCorrectionsRecord', 'AK4PFPuppi']][0]
    iov = [l.split() for l in sh('conddb', 'list', tag).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)][-1]
    root = ET.fromstring(sh('conddb', 'dump', iov[3])).find('cmsCondPayload')
    it = [i for i in root.find('corrections-').findall('item') if i.find('first').text == '1'][0]     # key 1: L2Relative
    f = it.find('second/mDefinitions/mFormula').text
    sw = re.match(r'max\(0\.0001,\(\(x<([^)]+)\)\*\(\[9\]\)\)', f).group(1)
    for r in it.findall('second/mRecords/item'):
        lo, hi = float(r.find('mMin/item').text), float(r.find('mMax/item').text)
        if lo <= -2.664 < hi:
            p = [float(x.text) for x in r.findall('mParameters/item')]     # pT min, pT max, [0], [1], ...
            s = p[2 + int(sw[1:-1])] if sw.startswith('[') else float(sw)
            print('%s: eta %.3f..%.3f, formula starts %s; switch %s = %g GeV, constant [9] = %.4f' % (tag, lo, hi, f[:30], sw, s, p[11]))
EOF
```

prints

```
JetCorrectorParametersCollection_Winter23_AK4PFPuppi_offline_v1: eta -2.853..-2.650, formula starts max(0.0001,((x<[10])*([9]))+((; switch [10] = 8 GeV, constant [9] = 2.3078
JetCorrectorParametersCollection_Winter22Run3_V1_MC_AK4PFPuppi: eta -2.853..-2.650, formula starts max(0.0001,((x<14)*([9]))+((x>; switch 14 = 14 GeV, constant [9] = 1.4905
```

The tags of the significance (jet resolutions) and of the ECAL laser correction in both global tags (last IOV: its
insertion date and payload hash):

```bash
python3 - 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1 <<'EOF'
import sys, re, subprocess
# the tags of the MET significance (jet resolutions of AK4PFchs, AK4PFPuppi) and of the ECAL laser correction in the
# 2025 and the Phase-2 global tags: tag, last IOV inserted, payload hash
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
for gt in sys.argv[1:]:
    print('== %s' % gt)
    for l in sh('conddb', 'list', gt).splitlines():
        w = l.split()
        if len(w) < 3: continue
        if (w[0] == 'JetResolutionRcd' and w[1] in ('AK4PFchs_pt', 'AK4PFchs_phi', 'AK4PFPuppi_pt', 'AK4PFPuppi_phi')) or \
           (w[0] == 'JetResolutionScaleFactorRcd' and w[1] in ('AK4PFchs', 'AK4PFPuppi')) or w[0].startswith('EcalLaser'):
            iov = [x.split() for x in sh('conddb', 'list', w[2]).splitlines() if re.search(r'\b[0-9a-f]{40}\b', x)][-1]
            print('   %-28s %-15s %-64s %s %s' % (w[0], w[1], w[2], iov[1], iov[3][:8]))
EOF
```

prints

```
== 150X_mcRun3_2025_realistic_v1
   EcalLaserAPDPNRatiosRcd      -               EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc 2024-11-19 387461fb
   EcalLaserAPDPNRatiosRefRcd   -               EcalLaserAPDPNRatiosRef_mc                                       2009-06-09 16b889da
   EcalLaserAlphasRcd           -               EcalLaserAlphas_UL_Run1_Run2_2018_lastIOV_movedTo1               2022-03-29 de8f27b0
   JetResolutionRcd             AK4PFPuppi_phi  JR_Summer19UL18_JRV2_MC_PhiResolution_AK4PFPuppi                 2020-11-05 2304d216
   JetResolutionRcd             AK4PFPuppi_pt   JR_Summer19UL18_JRV2_MC_PtResolution_AK4PFPuppi                  2020-11-05 4256c808
   JetResolutionRcd             AK4PFchs_phi    JR_Summer19UL18_JRV2_MC_PhiResolution_AK4PFchs                   2020-11-05 2304d216
   JetResolutionRcd             AK4PFchs_pt     JR_Summer19UL18_JRV2_MC_PtResolution_AK4PFchs                    2020-11-05 4256c808
   JetResolutionScaleFactorRcd  AK4PFPuppi      JR_Summer19UL18_JRV2_MC_SF_AK4PFPuppi                            2020-11-05 be052d2c
   JetResolutionScaleFactorRcd  AK4PFchs        JR_Summer19UL18_JRV2_MC_SF_AK4PFchs                              2020-11-05 be052d2c
== 150X_mcRun4_realistic_v1
   EcalLaserAPDPNRatiosRcd      -               EcalLaserAPDPNRatios_TL1000_upgrade_8deg_mc                      2017-05-04 0d5d576c
   EcalLaserAPDPNRatiosRefRcd   -               EcalLaserAPDPNRatiosRef_mc                                       2009-06-09 16b889da
   EcalLaserAlphasRcd           -               EcalLaserAlphas_EB_sic1_btcp1_EE_sic1_btcp1                      2013-05-13 16b889da
   JetResolutionRcd             AK4PFPuppi_phi  JR_Spring16_25nsV6_MC_PhiResolution_AK4PFPuppi                   2016-07-05 b4461111
   JetResolutionRcd             AK4PFPuppi_pt   JR_Spring16_25nsV6_MC_PtResolution_AK4PFPuppi                    2016-07-05 3c2cdd64
   JetResolutionRcd             AK4PFchs_phi    JR_Spring16_25nsV6_MC_PhiResolution_AK4PFchs                     2016-07-05 358ecbef
   JetResolutionRcd             AK4PFchs_pt     JR_Spring16_25nsV6_MC_PtResolution_AK4PFchs                      2016-07-05 169e8e0c
   JetResolutionScaleFactorRcd  AK4PFPuppi      JR_Spring16_25nsV6_MC_SF_AK4PFPuppi                              2016-07-05 60edd57f
   JetResolutionScaleFactorRcd  AK4PFchs        JR_Spring16_25nsV6_MC_SF_AK4PFchs                                2016-07-05 60edd57f
```

## Step 4: the MET filters

```mermaid
flowchart LR
  eb["reducedEcalRecHitsEB/EE (RECO)"] --> lf["ecalLaserCorrFilter<br/>EcalLaserCorrFilter<br/>RecoMET/METFilters"]
  gt["EcalLaserDbService: EcalLaserAPDPNRatios,<br/>Ref, Alphas (global tag)"] --> lf
  lf --> fl["Flag_ecalLaserCorrFilter"]
  ee["reducedEcalRecHitsEE"] --> bc["ecalBadCalibFilter<br/>EcalBadCalibFilter<br/>(run2_common: 35 EE crystals)"] --> fb["Flag_ecalBadCalibFilter"]
  oth["26 other filters: HBHENoiseFilter, halo, EcalDeadCell...,<br/>primaryVertexFilter, trkPOG, BadPFMuon..., hfNoisyHitsFilter"] --> fo["26 other Flag_ paths"]
  fl --> tr["TriggerResults (process PAT)<br/>in MiniAOD"]
  fb --> tr
  fo --> tr
  eb --> small["laser_27_MET_cfg.py: std, all, every<br/>(Debug, taggingMode)"] --> log["laser_27_MET.log"]
```

### The commands

The small job of the Overview (`laser_27_MET_cfg.py`); the flags themselves ran in the PAT job of chapter 24. Release
lines: `PhysicsTools/PatAlgos/python/slimming/metFilterPaths_cff.py` (10-11 the comments "#2016 post-ICHEPversion",
"#2016 ICHEP version", 15-44 the paths, 26 `Flag_ecalBadCalibFilter = cms.Path()`, 47-50 `allMetFilterPaths`, 61-64
`phase2_common`, 66-67 `run2_common` gives `Flag_ecalBadCalibFilter` its filter, 69-72 `phase2_hgcal`, 74-104 the task,
105-106 its Phase-2 copies); `RecoMET/METFilters/python/ecalLaserCorrFilter_cfi.py` (6-7 the sources, 8 `EBLaserMIN =
0.3`, 9 `EELaserMIN = 0.3`, 10 `EBLaserMAX = 2.0`, 11 `EELaserMAX = 20.0`, 12-13 `EBEnegyMIN`, `EEEnegyMIN` 10, 14
`taggingMode`, 15 `Debug`); `RecoMET/METFilters/plugins/EcalLaserCorrFilter.cc` (50-57 the parameters, 78-90 the EE
loop: `getLaserCorrection(EEDetId, iEvent.time())` at 88, the cut `energy > EEEnegyMIN_ && (lasercalib < EELaserMIN_ ||
lasercalib > EELaserMAX_)` at 90; 114-116 the same for EB; 128-132 the result and `taggingMode`);
`RecoMET/METFilters/python/ecalBadCalibFilter_cfi.py` (8 `reducedEcalRecHitsEE`, 18 `ecalMinEt = 50`, 20 the empty
list, 27-36 `run2_common` and the 35 DetIds); `RecoMET/METFilters/plugins/EcalBadCalibFilter.cc` (86-101 the loop over
the listed crystals, `continue` if the rec-hit is not found, 111-113 the transverse energy, 144-149 the decision);
`RecoMET/Configuration/python/RecoMET_cff.py` (6 the `hcalnoise` import, 23 `metrecoPlusHCALNoiseTask`, 26-27
`phase2_hcal` replaces it); `FWCore/Framework/src/Path.cc` (217-225: "If the Path succeeds, these are the values we
have at the end", `state_ = hlt::Pass`, reached at once by a path without workers);
`Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py` (22-31 `SelectedCalos`);
`RecoMET/METFilters/python/EcalDeadCellTriggerPrimitiveFilter_cfi.py` (22 `doEEfilter = True`, 28-31 `phase2_hgcal`:
`False`); `RecoMET/METFilters/plugins/EcalDeadCellTriggerPrimitiveFilter.cc` (627 the barrel loop, 660-661 "// Loop over
EE detid", `if (doEEfilter_)`).

### Our analysis code

`met_27_MET.py` section 4 (Overview). The PF clusters at the three endcap crystals above 10 GeV (the text: the
13.64 GeV crystal is in a cluster of the $b$ jet, the two flagged ones in none):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys
import ROOT
sys.path.insert(0, 'common')
from recoCommon import Event
ROOT.gSystem.Load('libDataFormatsEcalDetId')
# the PF clusters that hold the three endcap crystals above 10 GeV of the laser filter, and the clusters with a crystal
# within 3 of them
reco = Event(sys.argv[1])
cl = reco.get('vector<reco::PFCluster>', 'particleFlowClusterECAL')
print('particleFlowClusterECAL: %d clusters' % cl.size())
for ix, iy in ((28, 13), (41, 43), (47, 38)):
    raw = ROOT.EEDetId(ix, iy, -1).rawId()
    hit = [(i, c) for i, c in enumerate(cl) for h in c.hitsAndFractions() if h.first.rawId() == raw]
    near = [i for i, c in enumerate(cl) for h in c.hitsAndFractions() if h.first.subdetId() == 2 and ROOT.EEDetId(h.first).zside() == -1
            and abs(ROOT.EEDetId(h.first).ix() - ix) <= 3 and abs(ROOT.EEDetId(h.first).iy() - iy) <= 3]
    print('EE- ix %d iy %d: %s; clusters with a crystal within 3: %d' % (ix, iy, ', '.join('in cluster %d (%.2f GeV, eta %.3f, phi %.3f)' % (i, c.energy(), c.eta(), c.phi()) for i, c in hit) or 'in no PF cluster', len(set(near))))
EOF
```

prints

```
particleFlowClusterECAL: 201 clusters
EE- ix 28 iy 13: in cluster 0 (13.64 GeV, eta -1.636, phi -2.110); clusters with a crystal within 3: 3
EE- ix 41 iy 43: in no PF cluster; clusters with a crystal within 3: 0
EE- ix 47 iy 38: in no PF cluster; clusters with a crystal within 3: 0
```

The filters themselves (the red boxes of Step 4): the modules of the `Flag_` paths of the 2025 job, compared by the md5
of their `dumpPython()` with the same labels in the Phase-2 job (the configurations and `$S` of Step 1):

```bash
for c in r3 p2; do python3 - $S/${c}_cfg.py $S/${c}_flags.json <<'EOF'
import sys, json, hashlib, importlib.util
# the modules of the Flag_ paths of the 2025 job (and their md5 in this configuration), to compare the filters themselves
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
r3 = json.load(open(sys.argv[2].replace('p2_', 'r3_'))) if 'p2_' in sys.argv[2] else None
mods = sorted({l for n, x in p.paths_().items() if n.startswith('Flag_') for l in x.moduleNames()} | set(r3 or []))
out = {l: hashlib.md5(getattr(p, l).dumpPython().encode()).hexdigest()[:8] if hasattr(p, l) else 'absent' for l in mods}
json.dump(out, open(sys.argv[2], 'w'))
if r3: print('modules of the Flag_ paths of 2025: %d; the same in Phase-2: %d; differ: %s' % (len(r3), sum(r3[l] == out[l] for l in r3), ' '.join('%s (%s)' % (l, out[l]) for l in r3 if r3[l] != out[l])))
EOF
done
```

prints

```
modules of the Flag_ paths of 2025: 29; the same in Phase-2: 28; differ: EcalDeadCellTriggerPrimitiveFilter (3401d1cd)
```

## The output file

None: no job of this chapter writes an event file. The small job prints to `laser_27_MET.log` (2422 lines: the three
copies of the filter, each message the crystal, its laser correction, energy and time). The products this chapter
reads, all made by earlier jobs:

| product (type, label) | process | file | what it is |
|---|---|---|---|
| `reco::GenMET genMetTrue` | DIGI | RECO of 15 | minus the sum of the visible stable particles of the signal |
| `reco::GenMET genMetCalo` | DIGI | RECO of 15 | the same within \|eta\| < 5, without the muons |
| `reco::GenParticle genParticles` | GEN | RECO of 15 | the neutrino and the visible particles |
| `reco::PFCandidate particleFlow` | RECO | RECO of 15 | the 2667 candidates |
| `reco::PFMET pfMet` | RECO | RECO of 15 | the raw PF MET |
| `reco::CaloMET caloMet` | RECO | RECO of 15 | the MET of the calorimeter towers |
| `reco::PFJet ak4PFJetsCHS` | RECO | RECO of 15 | the constituents of the two jets left out of the covariance |
| `EcalRecHit reducedEcalRecHitsEB/EE` | RECO | RECO of 15 | the 296 + 505 rec-hits the filter reads |
| `reco::PFRecHit particleFlowRecHitECAL`, `reco::PFCluster particleFlowClusterECAL` | RECO | RECO of 15 | whether the flagged crystals reached PF |
| `pat::MET slimmedMETs`, `slimmedMETsPuppi` | PAT | MiniAOD of 24 | Type-1 MET, raw (`uncorPt`), variants, shifts, significance, covariance, DeepMET |
| `pat::Jet patJets`, `patJetsPuppi` | PAT | MiniAOD of 24 | the jets of the Type-1 with their factors |
| `pat::PackedCandidate packedPFCandidates` | PAT | MiniAOD of 24 | the groups, the PUPPI weights, `fromPV()` |
| `pat::Electron/Muon/Photon slimmed*` | PAT | MiniAOD of 24 | the leptons that take jets out of the covariance |
| `double fixedGridRhoAll`, `fixedGridRhoFastjetAll` | RECO | MiniAOD of 24 | rho of the significance and of the L1FastJet |
| `edm::TriggerResults TriggerResults` | PAT | MiniAOD of 24 | the 27 MET flags |

The MiniAOD content: chapter 28.

## The numbers

The files: `27_MET/out/met_27_MET.txt` (N, with its section number; quoted in full below), `27_MET/out/ledger_27_MET.txt`
(L; the last block of N), `27_MET/out/params_27_MET.txt` (P), `27_MET/out/laser_27_MET.log` (the small job); the blocks
of the steps above (the module comparison of Step 1; the `fromPV()` block and the models block of Step 2; the Type-1 and
significance block and the tags block of Step 3; the cluster block of Step 4); the earlier chapters where named.

`met_27_MET.txt`, in full:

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

The parameters (P; the values the jobs ran with):

| module | parameter | value |
|---|---|---|
| `pfMet` (PFMETProducer) | `src`, `applyWeight`, `globalThreshold`, `srcWeights` | `particleFlow`, False, 0, `""` |
| `puppiNoLep` (PuppiProducer) | `puppiNoLep`, `useVertexAssociation`, `DeltaZCut`, `EtaMinUseDeltaZ` | True, False, 0.3, 2.4 |
| `pfMetPuppi` (PFMETProducer) | `applyWeight`, `srcWeights` | True, `puppiNoLep` |
| `genMetTrue` (GenMETProducer) | `src`, `onlyFiducialParticles`, `usePt` | `genParticlesForMETAllVisible`, False, True |
| `genMetCalo` (GenMETProducer) | `src`, `onlyFiducialParticles` | `genCandidatesForMET`, True |
| `basicJetsForMet` (PATJetCleanerForType1MET) | `src`, `type1JetPtThreshold`, `skipEMfractionThreshold`, `skipMuonSelection`, `jetCorrLabel`, `offsetCorrLabel`, `jetCorrLabelRes` | `patJets`, 15, 0.9, `isGlobalMuon \| isStandAloneMuon`, `L3Absolute`, `L1FastJet`, `L2L3Residual` |
| `jetSelectorForMet` | `cut` | `pt>15 && abs(eta)<9.9` |
| `patPFMetT1T2Corr` / `...Puppi` | `src`, `offsetCorrLabel` | `cleanedPatJets` / `cleanedPatJetsPuppi`, `L1FastJet` / `""` |
| `patMETs` (PATMETProducer) | `metSource`, `computeMETSignificance`, `srcJetResPt`, `srcRho`, `srcJets`, `srcLeptons`, `srcPFCands` | `pfMetT1`, True, `AK4PFchs_pt`, `fixedGridRhoAll`, `cleanedPatJets`, `pfeGammaToCandidate:electrons`, `selectedPatMuons`, `pfeGammaToCandidate:photons`, `particleFlow` |
| `patMETs` `parameters` | `dRMatch`, `jetThreshold`, `jeta`, `jpar`, `pjpar` | 0.4, 15, 0.8 1.3 1.9 2.5, 1.39 1.26 1.21 1.23 1.28, -0.2586 0.6173 |
| `patMETsPuppi` | `metSource`, `srcJetResPt`, `srcWeights` | `pfMetT1Puppi`, `AK4PFPuppi_pt`, `puppiNoLep` |
| `slimmedMETs` | `addDeepMETs` | True |
| `deepMETsResponseTune` | `graph_path`, `max_n_pf` | `deepmet_resp_v1_2018`, 4500 |
| `ecalLaserCorrFilter` | sources, windows, energies, `taggingMode` | `reducedEcalRecHitsEB/EE`, 0.3-2.0 / 0.3-20.0, 10 / 10 GeV, False |

### What this chapter is about, From the previous chapter

- The antineutrino: pdgId -12, 37.46 GeV, phi -2.098, from -521 (N 0); "inside our $b$ jet": the CHS $b$ jet at eta
  -1.575, phi -2.077 (N 3) against the neutrino at -1.588, -2.098. 2667 candidates: N 1.
- 995 collisions of bx -12 to +3, 64 in bx 0: chapters 10 and 11 (as in `chapter_24_JEC.md`). 127 CHS and 11 PUPPI
  jets: N 3. `RecoPFMET_cff.py` lines 4-10: Step 1 commands. `genMetTrue` in neither the RECO nor the PAT configuration:
  the Overview (`grep -c`) and the module comparison of Step 1 (`genMetTrue absent` in both effective RECO+PAT
  configurations).
- Figure 27.1 (`fig:27_chain`): 2667, 60.80, 42.95, 42.50, 24.14, 37.46, 27 flags and 26 pass: N and L.

### Step 1: the raw MET, minus the sum of all particles

- The truth: N 0 (633 visible stable particles, 37.46 at -2.098; 95.51 GeV; eta -1.588; `genMetCalo` 35.36 at -1.925;
  83 particles beyond 5 with 30.86 GeV of pT, 6.63 GeV as a vector). `GenMETParticles_cff.py` 37-53, `GenSpecificAlgo.cc`
  49: Step 1 commands.
- `pfMet` 60.80 at -2.478, 2667 candidates, sumEt 2904, 491 for the signal: N 1, L 1. 1.62 and 29.48: L 2. "More than
  2400 GeV of scalar pileup": 2904 - 491 = 2413 (the 491 is a sum of pT, the 2904 of E_T: yellow box; the statement
  holds either way).
- Table 27.1 (`tab:27_groups`): N 1 and 2. The sum by groups: the px, py of N 1 (rounded sums; the packed candidates
  give -47.88, -37.49 and the RECO candidates -47.88, -37.47).
- 85 GeV at 1.28, the $\bar b$ jet at eta -3.76 (N 3, CHS jet 0), the HF 140 GeV at -2.36 and 1300 GeV scalar: N 1.
  "Our $b$ jet at phi -2.08": N 3. Nine jets 35.58 at -2.986, unclustered 34.39 at -1.950, `caloMet` 66.31 at -2.414:
  N 1. Figure 27.2 (`fig:27_raw`): `met_27_MET.pdf` page 1.
- The takeaway: 0.38 rad: L 2.

### Step 1, yellow: sumEt is not the scalar sum of pT, and the generator sums another thing (release CMSSW_15_0_5)

- `METAlgo.cc` 45 (`cand->et()`), `GenSpecificAlgo.cc` 55-59 (`usePt`); `usePt = True`: P. 2904.38 and 2893.36: N 1
  (the RECO candidates); 11 GeV = 2904.38 - 2893.36. The ledger sets both side by side: L 1 (and its header calls the PF
  `sumEt` "the sum of the transverse momenta seen": see "Moved", found wrong elsewhere).

### Step 1, red: the raw MET is kept as it is, and sums a new list (release CMSSW_15_0_5)

- The default Phase-2 version (`Run4D110`, `Phase2C17I13M9`, `auto:phase2_realistic_T33`): as in chapter 15. 336 of
  338, `pfMet` and `caloMet` SAME, `particleFlowTmp` a `PFCandidateListMerger` of `particleFlowTmpBarrel` and `pfTICL`,
  `pfTICL` scheduled in Phase-2 only: the module comparison. TICL: `sec:21_chg` (and chapter 19). "Three times more":
  200 against 64 collisions (an approximation of 200/64 = 3.1). 2400 GeV: Step 1 above.

### Step 2: the PUPPI MET

- `puppiNoLep` lines: Step 2 commands. 2538/103/26, 343 of 2904 (sumEt 343.17): N 2, L 1. 574 of 600 with `fromPV() ==
  1` at 0: the `fromPV()` block. 131 of 1301, 129 GeV: N 2. 42.95 at -2.234, 7.73: L 2. 43.03: N 2.
- The six leptons and their weights: N 2. The electron of 12.50 GeV is the electron of the photon conversion of
  chapter 18 (`sec:18_gsf`: "three, of 12.50, 6.30 and 3.94 GeV. The first is the electron of the conversion ... The
  second is a K- of pileup collision 18"). 45.06: N 2.
- DeepMET inputs: `DeepMETProducer.cc` 84-94. 32.37 at -2.844, 26.62 at 2.996, 25.88 and 37.01 from the truth: L 2.
  Figure 27.3 (`fig:27_puppi`): `met_27_MET.pdf` page 2.
- The takeaway: 7.73 GeV the smallest of the seven distances in L 2.

### Step 2, yellow: DeepMET of 2025 is the network of 2018 (release CMSSW_15_0_5)

- `DeepMETProducer.cc` 136 (`deepmet_v1_2018`), 135 (4500), 97-98 (the silent stop); `deepMETProducer_cff.py` 7-10;
  the models of the data package V01-03-00 (which the release links): the models block. The models and 4500 of the 2025
  job: the module comparison. "No modifier of Run 3 changes them": `deepMETProducer_cff.py` has only `phase2_common`
  (12-22) and `run2_jme_2016` (24-28). 0.75 and 1.19 rad: L 2 (-0.746, -1.190). 2667: N 1.
- Not verified, and not claimed: on which samples the models were trained (only the names are read).

### Step 2, red: DeepMET is the only part of the MET that Phase-2 changes (release CMSSW_15_0_5)

- The 2 DIFF of 338, the Phase-2 models and 12 500: the module comparison; `deepMETProducer_cff.py` 12-22.
  `puppiNoLep` DIFF (0.1, 4, the regions) and `Puppi_cff.py` 74-102: the module comparison, Step 2 commands, and
  `sec:22_puppi`. `pfMetPuppi` SAME: the module comparison.

### Step 3: Type-1, the jet corrections propagated, and the significance

- The selection (corrected pT > 15, EM fraction <= 0.9, the muons): `correctionTermsPfMetType1Type2_cff.py` 34-46,
  `PFJetMETcorrInputProducerT.h`: Step 3 commands; P. "87 % ... 13 %": an illustration, not a number of the event. The
  PUPPI offset "1": `sec:24_puppi`.
- `metProducer_cfi.py` line 8; the types and inputs of `pfMetT1`, `corrPfMetType1`, `patPFMetT1T2Corr`: the mermaid of
  Step 3 (from the effective configuration, `type_()` and `src`) and the module comparison (all scheduled). "Our nine
  jets have none": `muf` 0.000 for all nine, N 3.
- The $b$ jet: 73.62, 0.9506, 1.0734, 79.03, (4.38, 7.91): N 3; 69.99 = 0.9506 x 73.62; -9.04 = 69.99 - 79.03 (N 3
  shift: hypot(4.38, 7.91) = 9.04).
- Nine jets, 21.72 at 1.128, 42.50 at -2.708, stored 42.495 at -2.7082: N 3 and the Type-1 block. The four jets near
  -2.6 and -3.6 (jets 3, 4, 5, 8: raw 36.69, 38.26, 28.20, 23.41; L1/raw 0.487, 0.476, 0.485, 0.448; L123/L1 1.42,
  1.22, 1.44, 1.44; shifts 7.58, 4.01, 5.96, 4.57 GeV; gen jets 3.7, 4.6, none, 5.6): N 3. Three jets without a
  generator jet, 7.57 GeV: N 3.
- PUPPI: 11 jets, 5 enter, 19.46, 24.14 at -2.079: N 3. The variants and shifts: N 3.
- Table 27.2 (`tab:27_type1`): N 3. Figure 27.4 (`fig:27_type1`): `met_27_MET.pdf` page 3.
- The significance: `METSignificance.cc` and `METSignificanceParams_cfi.py` lines: Step 3 commands; the parameters, the
  labels, `fixedGridRhoAll`: P. 37.673, 7 jets, 2561.65, 1952.4 of 3092.9 (= 1501.656 + 1591.232), 63 %, S 1.1692; 4
  jets, 169.54, S 0.8961; "to the last stored digit": the Type-1 block. sqrt 1.081: the Type-1 block.
- The takeaway: N 3, the Type-1 block.

### Step 3, yellow: two soft PUPPI jets, multiplied by 2.3, make half of the Type-1 PUPPI correction (release CMSSW_15_0_5)

- `PFJetMETcorrInputProducerT.h` 207. 7.45 and 7.23, -2.664 and -2.711, 2.3078, 17.19 and 16.68, shifts 9.74 and 9.45
  (hypot(9.35, -1.40)), no gen jet and 3.7: N 3. The constant below 8 GeV in their bin: the switch block, `sec:24_puppi` (and
  `chapter_24_JEC.md`, Step 4, the constants block). 12.65 of 19.46, 36.30 at -2.196: the Type-1 block. "Half": 12.65 /
  19.46 = 0.65 as vectors (the two shifts are nearly perpendicular, so the sum is less than 9.74 + 9.45).

### Step 3, yellow: the resolutions of the significance: 2018, and those of CHS for PUPPI (release CMSSW_15_0_5, conddb)

- The tags, dates and hashes: the tags block. `METSignificanceParams_cfi.py` 18-20: Step 3 commands. "The legacy
  simulation of 2018": read from the name (`Summer19UL18`), not from a payload. Not verified: on which samples they were
  fitted.

### Step 3, yellow: an electron of 6 GeV takes a jet of 28 GeV out of the covariance (release CMSSW_15_0_5)

- `METSignificance.cc` 198-207, 68-75: Step 3 commands; "the electrons and photons of PAT have no cut":
  `pfeGammaToCandidate` reads `selectedPatElectrons` and `selectedPatPhotons`, whose cut is empty in the PAT job (the
  effective configuration). 79.03, 12.50 at 0.014; 28.51 at 0.417, 6.30 at 0.024; 61.43 and 32.26; 23.4 and 12.3;
  (60.5, 189.4), (69.0, 6.1); 1.0448 against 1.1692: the Type-1 block. The 6.30 GeV electron is a K- of pileup:
  `sec:18_gsf` (quoted under Step 2).

### Step 3, red: the significance of Phase-2 reads resolutions of 2016 that stop at rho = 44.3 GeV (release CMSSW_15_0_5, conddb)

- `patMETs`, `patMETsPuppi` SAME: the module comparison. The Phase-2 tags and dates: the tags block. 26 eta bins, the
  rho bins (2025 up to 90.00, Phase-2 up to 44.31): the Type-1 block. `JetResolutionObject.cc` 386-414,
  `JetResolution.cc` 28-34: Step 3 commands. "A resolution of 100 % in pT and of one radian in phi": the return value 1
  is used as sigma_pT/pT and as sigma_phi (`METSignificance.cc` 134-135, 152-153: `dpt = scale * jpt * sigmapt`,
  `dph = jpt * sigmaphi`). 1.287 and 1.130; 835 and 45 592;
  0.072 and 0.021: the Type-1 block (1.2866, 1.1297, 834.8, 45592.3, 0.0718, 0.0211). "Would look like one without":
  S 0.072 for a Type-1 MET of 42.5 GeV, an interpretation of the number.
- 75 collisions: 64 x 44.31 / 37.673 = 75.3; 200 collisions: 37.673 x 200 / 64 = 117.7 GeV (the rho scan of the
  block); the proportionality is an assumption, stated.

### Step 3, red: the corrections of Phase-2 move our jets by less than half a per cent, the Type-1 PUPPI MET by 12 GeV (release CMSSW_15_0_5, conddb)

- The Type-1 modules SAME: the module comparison. Winter22Run3: `sec:24_pat`. 39.565, 46.33, 16.70 and 14.93, 35.93,
  1.4905, 11.10 and 10.77: the Type-1 block. "Below 14 GeV", 1.491: the switch block (the formula of the Phase-2
  payload has the switch 14 written in, the 2025 one reads it from [10] = 8). "Less than half a per cent": `sec:24_pat` (its red box: 1.0773 for 1.0734, 0.8285 for 0.8320,
  1.1316 and 1.0154 for 1.1312 and 1.0182). 12 GeV in the title: 35.93 - 24.14 = 11.8.

### Step 4: the MET filters

- 27 flags, the 28th not scheduled, the groups (2 HCAL noise, 6 halo, 1 HCAL laser, 5 ECAL, 1 vertices, 4 tracking, 7
  bad PF candidates and muons, 1 HF): N 4 and the module comparison. `metFilterPaths_cff.py` 15-50: Step 4 commands.
- The laser filter: `ecalLaserCorrFilter_cfi.py`, `EcalLaserCorrFilter.cc`: Step 4 commands; the laser tag: the tags
  block. The laser correction itself: `sec:15_ecalcalib`.
- 801 rec-hits, 296 EB 1.147-2.507 (14 above 2, none above 10 GeV), 505 EE 1.208-103.259 (59 above 20), the three above
  10 GeV, the two crystals (E, laser, time, eta, phi, pT, PF threshold, not a PF rec-hit): N 4 (from the small job and
  the cell dump of 15). The 13.64 GeV crystal in a cluster of the $b$ jet, the two in none and no cluster within three:
  the cluster block (and N 4). The PF thresholds: `sec:19_pfrechit`. 2.01: N 4 (2.013), and `sec:15_ecalcalib`.
- Figure 27.5 (`fig:27_filters`): `met_27_MET_filters_run1_event1.png` (page 4).

### Step 4, yellow: the laser filter of 2025 condemns events for crystals that particle flow never uses (release CMSSW_15_0_5)

- `ecalLaserCorrFilter_cfi.py` 11, 13; `EcalLaserCorrFilter.cc` 90; `EcalBadCalibFilter.cc` 111-113: Step 4 commands.
  103 and 59 of 505: N 4. 1.2 GeV: 10 / cosh(2.8) = 1.21. 0.13 and 0.14 GeV before the laser correction: 13.863 /
  103.259 = 0.134 and 10.379 / 75.589 = 0.137 (the rec-hit energy is the calibrated energy, the laser correction a
  factor in it: `sec:15_ecalcalib`). 31 and 17 GeV: N 4.

### Step 4, yellow: the bad-calibration flag looks for 35 crystals of Run 2 (release CMSSW_15_0_5)

- `metFilterPaths_cff.py` 26, 66-67; `ecalBadCalibFilter_cfi.py` 27-36: Step 4 commands. `run2_common` chosen in
  `Run3_2025`; 35 crystals, all EE, 18 z-, 17 z+, 50 GeV: the module comparison. "Our event passes it": N 4.

### Step 4, red: five flags of Phase-2 check nothing and pass every event (release CMSSW_15_0_5)

- The same 27 flags; the five empty paths; `Flag_trkPOGFilters` reduced to `logErrorTooManyClusters`; `hcalnoise`,
  `HBHENoiseFilterResultProducer`, `eeBadScFilter`, `manystripclus53X` not scheduled in Phase-2: the module comparison.
  `metFilterPaths_cff.py` 61-64, 69-72, 105-106; `RecoMET_cff.py` 23, 26-27; `Path.cc` 217-225: Step 4 commands. The
  HCAL barrel stays: `sec:15_mahi` (chapter 15). "True in our 2025 event": N 4.

### Step 4, red: the ECAL flags watch an endcap that Phase-2 does not have, and none watches the HGCAL (release CMSSW_15_0_5)

- `SelectedCalos`; `doEEfilter` False; `ecalBadCalibFilter` and `ecalLaserCorrFilter` SAME, `run2_common` chosen in the
  Phase-2 era; `reducedEcalRecHitsEE` still scheduled: the module comparison. 29 modules of the flags, one differs: the
  filter block of Step 4. `GeometryExtendedRun4D110Reco_cff.py`
  22-31, `EcalDeadCellTriggerPrimitiveFilter_cfi.py` 28-31, `.cc` 660-661, `EcalBadCalibFilter.cc` 86-101 (`continue`
  when the listed crystal has no rec-hit): Step 4 commands. The Phase-2 laser tag: the tags block. "No module of
  RecoMET/METFilters reads the HGCAL": `grep -il "hgc" RecoMET/METFilters/python/*.py RecoMET/METFilters/plugins/*`
  finds only `EcalDeadCellTriggerPrimitiveFilter_cfi.py` (the `phase2_hgcal` modifier).
- Not verified, and not claimed: what `reducedEcalRecHitsEE` holds in a Phase-2 job (no Phase-2 job was run; the box says
  the endcap is not built and the filters "would check the barrel only"); the Phase-2 laser corrections at our crystals
  (they need `EcalLaserDbService` in a cmsRun job; see "Moved").

### Ledger and display

- Table 27.3 (`tab:27_ledger`): L. 37.56, 33.12, 2904 to 2942, 343 to 376, 491: L 1. 7.73, 0.02 rad, 0.644, 1.135,
  0.61 rad: L 2. 12.65: the Type-1 block.
- Figure 27.6 (`fig:27_event`): `met_27_MET_event_run1_event1.png` (page 5).

### Moved, condensed or dropped from the V1 chapter

- The V1 section "The numbers of our event" (27.3.1-27.3.4) became the four steps, with the same labels: `sec:27_raw`
  (Step 1), `sec:27_puppi` (Step 2), `sec:27_type1` (Step 3, now with the significance), `sec:27_filters` (Step 4). The
  V1 table "at a glance" (`tab:27_glance`) was dropped (the same numbers as the ledger and the steps); the chain figure
  `fig:27_chain` is kept, with the step numbers added. Figures 27.2-27.4 are now pages 1-3 of `met_27_MET.pdf` (Rule E);
  the rec-hit scatter (page 4, 801 markers) and the event display (page 5) stay PNG.
- Labels kept: `ch:27_MET`, `fig:27_chain`, `sec:27_raw`, `tab:27_groups`, `fig:27_raw`, `sec:27_puppi`,
  `fig:27_puppi`, `sec:27_type1`, `tab:27_type1`, `fig:27_type1`, `sec:27_filters`, `fig:27_filters`, `tab:27_ledger`,
  `fig:27_event`. Removed: `sec:27_numbers` (the V1 section; its content is in the steps), `sec:27_ledger` (B4 has no
  label), `sec:27_phase2` (the section is gone, its problems are the red boxes), `tab:27_glance`. New: none. No other
  chapter cites a `sec:27_*` label (only `ch:27_MET`).
- "Open problems for Phase-2" went into the red boxes: P1 split: the module comparison and `pfMet` with TICL into
  Step 1 red, DeepMET into Step 2 red, the empty flags into Step 4 red 1, the missing endcap and HGCAL into Step 4 red 2;
  P2 (the significance and its rho bins) into Step 3 red 1; P3 (Type-1 with the Phase-2 corrections) into Step 3 red 2.
  The V1 grep of `phase2` strings in `RecoMET/METProducers/python`, `RecoMET/METAlgorithms/python` and
  `runMETCorrectionsAndUncertainties.py` is condensed into "336 of 338 SAME".
- New boxes (not in V1): Step 1 grey (missing momentum is a balance), Step 1 yellow (`sumEt`); Step 2 yellow (DeepMET
  of 2018); Step 3 yellow 1 (the soft PUPPI jets, cited from `sec:24_puppi`), yellow 2 (the resolutions of 2018 and
  PUPPI = CHS), yellow 3 (an electron of 6 GeV takes a jet out of the covariance); Step 4 yellow 1 (the laser filter
  and particle flow), yellow 2 (`ecalBadCalibFilter` of Run 2).
- Dropped: the V1 Phase-2 laser corrections of our crystals (127.8 and 92.0 for the two endcap crystals, 1.32-1.70 in
  the barrel, from a scratch job `laserCheck_cfg.py` with the Phase-2 global tag). They need `EcalLaserDbService` (time
  interpolation, alphas) in a cmsRun job, which this migration may not run; the red box keeps the tag name and the
  structural statement (no endcap in the Phase-2 geometry). The V1 neighbourhood count (eight rec-hits above 0.3 GeV in
  the 11 x 11 crystals around the two) is replaced by the cluster block (no PF cluster with a crystal within three).
- Corrected against V1: the central Type-1 value of `slimmedMETs` is `pfMetT1` = `pfMet` + `corrPfMetType1` on the
  RECO `ak4PFJetsCHS` (`metProducer_cfi.py` line 8), not `patPFMetT1T2Corr` (which makes the variations on the PAT
  jets; both give the same 42.495 here); `PuppiProducer.cc` line 209 (V1) is the branch with vertex association, our
  job takes lines 270-271; the MET-module count is 338 producers, filters and analyzers (336 SAME), where V1 counted 354
  modules and 11 PSets with another selection; V1 called the significance "the MET in units of its expected
  resolution": it is the square of that (a chi-square, sqrt(S) = 1.08); the electron of 12.50 GeV is the conversion
  electron of chapter 18 and the 6.30 GeV one a K- of pileup (V1: "electron 12 GeV", "electron 6 GeV").
- Found wrong elsewhere (not edited here): `test/27_MET/metPages_27_MET.py` titles the pages with the V1 numbers
  ("27.3.1: the raw PF MET, group by group", line 265; "27.3.2: ...", 266; "27.3.3: from the raw MET to Type-1, jet by
  jet", 161; "27.3.4: the ECAL rec-hits and the laser filter", 202; docstring lines 8-11): in V2 the steps are sections
  27.3-27.6 (fixed on 14 December 2026: the titles say "Step N:", only the pages script was run again, its log unchanged). `test/27_MET/run_27_MET.sh` header lines 3-8 (the V1 layout "27.3.1 ...", "Rule L2"), 13 (names
  `patPFMetT1T2Corr` as the Type-1; the central value is `corrPfMetType1`), 16-17 and 19 ("Rule H", "Rule E", "Rule L"
  in their V1 meaning). `met_27_MET.py` writes in `ledger_27_MET.txt` (L 1 header) "the sum of the transverse momenta
  seen" for `sumEt`, which is a sum of E_T (Step 1 yellow).
