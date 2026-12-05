# Chapter 14, CaloHit: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The offline local reconstruction of the calorimeters: the raw data unpacked, the ECAL and HCAL pulses fitted (out-of-time pileup subtracted), calibrated to GeV and zero-suppressed. Kind of stage: removes energy (E-). One sample: the event with its pileup (Rule H). Script: `test/14_CaloHit/run_14_CaloHit.sh`; everything it produces goes to `test/14_CaloHit/out/`. The chapter text is `doc/chapter/chapter_14_CaloHit.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/13_HLT/out/step5_HLT_13_HLT.root`.

## 1. The cmsDriver.py commands

Planned: one `cmsDriver.py` command through `run_driver` of `test/common/jitjet_common.sh` (the 2025 settings of Rule I come from `jitjet_init`):

```bash
cmsDriver.py step6 --filein file:$J/test/13_HLT/out/step5_HLT_13_HLT.root --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended -n -1 -s RAW2DIGI,L1Reco,RECO,RECOSIM --datatier GEN-SIM-RECO --eventcontent FEVTDEBUGHLT \
  --fileout file:step6_RECO_14_CaloHit.root --python_filename step6_RECO_14_CaloHit_cfg.py --no_exec \
  --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')"
```

Why this job here: the first part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in Configuration/PyReleaseValidation/python/relval_steps.py runs RECO, PAT and NANO in one job, event contents RECOSIM, MINIAODSIM, NANOEDMAODSIM); the book splits it at the same boundaries: RECO here, PAT in 23_JEC, NANO in 28_NanoAOD. FEVTDEBUGHLT keeps the raw data, the HLT products and the truth of the mixing (TrackingParticles, genJets) next to the RECO collections, for 15-22.

To do: every argument explained.

## 2. The cmsRun on the python config

Planned: how to run `test/14_CaloHit/step6_RECO_14_CaloHit_cfg.py`, the walk-through of its parts, the content of `out/step6_RECO_14_CaloHit.root`. The modules that make the collections of this chapter:

- `ecalDigis`, `hcalDigis` (RAW2DIGI)
- `ecalMultiFitUncalibRecHit` (`RecoLocalCalo/EcalRecProducers/python/ecalMultiFitUncalibRecHit_cfi.py`)
- `ecalRecHit` (`ecalRecHit_cfi.py`), `ecalPreshowerRecHit`
- `hbheprereco` (MAHI, `RecoLocalCalo/HcalRecProducers/python/HBHEMahiParameters_cfi.py`)
- `hfreco` (`HFPhase1Reconstructor_cfi.py`), `horeco` (`RecoLocalCalo/Configuration/python/hcalLocalReco_cff.py`)

## 3. The analyzer configs

Planned: plugins/RecoCaloAnalyzer.cc: the rec-hits per subdetector, eta-phi pages; layout of plugins/HLTDisplay.h. Outputs in `test/14_CaloHit/out/`:

- `step6_RECO_14_CaloHit.root, .log, _cfg.driver.log`
- `reco_14_CaloHit.log, reco_14_CaloHit.pdf + PNG`
- `ledger_14_CaloHit.txt`

## 4. The tables

To be filled: every number `chapter_14_CaloHit.tex` quotes, copied from `test/14_CaloHit/out/` with the file name (`ledger_14_CaloHit.txt` first), and what is quoted from earlier chapters.
