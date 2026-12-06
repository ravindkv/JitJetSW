# [E-] Chapter 29, NanoAOD: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The NANO step: flat tables, the jets above 15 GeV, the precision of the stored numbers. Kind of stage: removes energy (E-). One sample: the event with its pileup (Rule H). Script: `test/29_NanoAOD/run_29_NanoAOD.sh`; everything it produces goes to `test/29_NanoAOD/out/`. The chapter text is `doc/chapter/chapter_29_NanoAOD.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/24_JEC/out/step8_MINIAOD_24_JEC.root`.

## 1. The cmsDriver.py commands

Planned: one `cmsDriver.py` command through `run_driver` of `test/common/jitjet_common.sh` (the 2025 settings of Rule I come from `jitjet_init`):

```bash
cmsDriver.py step9 --filein file:$J/test/24_JEC/out/step8_MINIAOD_24_JEC.root --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended -n -1 -s NANO --datatier NANOAODSIM --eventcontent NANOAODSIM \
  --fileout file:step9_NANO_29_NanoAOD.root --python_filename step9_NANO_29_NanoAOD_cfg.py --no_exec \
  --customise_commands "process.source.eventsToProcess = cms.untracked.VEventRange('1:1:1')"
```

Why this job here: the NANO part of step 3 of the 2025 RelVals (upgradeStepDict['RecoNano'] in relval_steps.py), run on the MiniAOD of 24; the RelVal writes NANOEDMAODSIM (the EDM version), the book the flat NANOAODSIM an analysis reads (30).

To do: every argument explained.

## 2. The cmsRun on the python config

Planned: how to run `test/29_NanoAOD/step9_NANO_29_NanoAOD_cfg.py`, the walk-through of its parts, the content of `out/step9_NANO_29_NanoAOD.root`. The modules that make the collections of this chapter:

- the tables of `PhysicsTools/NanoAOD/python/`: `jetsAK4_Puppi_cff.py` (`Jet`: AK4 PUPPI, pt > 15), `jetsAK4_CHS_cff.py`, MET, generator particles and jets, the trigger bits

## 3. The analyzer configs

Planned: test/29_NanoAOD/nanoReader_29_NanoAOD.py: the flat file read with uproot or ROOT. Outputs in `test/29_NanoAOD/out/`:

- `step9_NANO_29_NanoAOD.root, .log, _cfg.driver.log`
- `nano_29_NanoAOD.log, nano_29_NanoAOD.pdf + PNG`
- `ledger_29_NanoAOD.txt`

## 4. The tables

To be filled: every number `chapter_29_NanoAOD.tex` quotes, copied from `test/29_NanoAOD/out/` with the file name (`ledger_29_NanoAOD.txt` first), and what is quoted from earlier chapters.
