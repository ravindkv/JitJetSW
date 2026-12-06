# [E+-] Chapter 24, JEC: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The factorised jet energy corrections of the global tag applied to the jets by PAT: L1FastJet, L2Relative, L3Absolute. Kind of stage: adds and removes energy (E±). One sample: the event with its pileup (Rule H). Script: `test/24_JEC/run_24_JEC.sh`; everything it produces goes to `test/24_JEC/out/`. The chapter text is `doc/chapter/chapter_24_JEC.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

Planned: one `cmsDriver.py` command through `run_driver` of `test/common/jitjet_common.sh` (the 2025 settings of Rule I come from `jitjet_init`):

```bash
cmsDriver.py step8 --filein file:$J/test/15_CaloHit/out/step7_RECO_15_CaloHit.root --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended -n -1 -s PAT --datatier MINIAODSIM --eventcontent MINIAODSIM \
  --fileout file:step8_MINIAOD_24_JEC.root --python_filename step8_MINIAOD_24_JEC_cfg.py --no_exec \
  --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')"
```

Why this job here: the PAT part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in relval_steps.py), run here on the RECO file of 15: the jet corrections are applied by PAT, so the MiniAOD job belongs to the first chapter whose products it makes; 25-29 read its file.

To do: every argument explained.

## 2. The cmsRun on the python config

Planned: how to run `test/24_JEC/step8_MINIAOD_24_JEC_cfg.py`, the walk-through of its parts, the content of `out/step8_MINIAOD_24_JEC.root`. The modules that make the collections of this chapter:

- `patJetCorrFactors`, `patJetCorrFactorsPuppi` (`PhysicsTools/PatAlgos/python/recoLayer0/jetCorrFactors_cfi.py`)
- `slimmedJets`, `slimmedJetsPuppi`
- the payloads `JetCorrectorParametersCollection` AK4PFchs and AK4PFPuppi of the global tag 150X_mcRun3_2025_realistic_v1

## 3. The analyzer configs

Planned: plugins/JECAnalyzer.cc: the factors level by level (FactorizedJetCorrector, as in 14). Outputs in `test/24_JEC/out/`:

- `step8_MINIAOD_24_JEC.root, .log, _cfg.driver.log`
- `jec_24_JEC.log, jec_24_JEC.pdf + PNG`
- `ledger_24_JEC.txt`

## 4. The tables

To be filled: every number `chapter_24_JEC.tex` quotes, copied from `test/24_JEC/out/` with the file name (`ledger_24_JEC.txt` first), and what is quoted from earlier chapters.
