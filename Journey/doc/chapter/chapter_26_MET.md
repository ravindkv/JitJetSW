# Chapter 26, MET: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The missing transverse momentum of PF and PUPPI, the Type-1 correction and the MET filters. Kind of stage: adds and removes energy (E±). One sample: the event with its pileup (Rule H). Script: `test/26_MET/run_26_MET.sh`; everything it produces goes to `test/26_MET/out/`. The chapter text is `doc/chapter/chapter_26_MET.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/23_JEC/out/step7_MINIAOD_23_JEC.root`, `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `pfMet` (`RecoMET/Configuration/python/RecoPFMET_cff.py`), `genMetTrue` (`RecoMET/METProducers/python/genMetTrue_cfi.py`)
- `slimmedMETs`, `slimmedMETsPuppi`; the Type-1 correction (`PhysicsTools/PatUtils/python/patPFMETCorrections_cff.py`)
- the MET filters (`RecoMET/METFilters/python/metFilters_cff.py`)

## 3. The analyzer configs

Planned: plugins/METAnalyzer.cc. Outputs in `test/26_MET/out/`:

- `met_26_MET.log, met_26_MET.pdf + PNG`
- `ledger_26_MET.txt`

## 4. The tables

To be filled: every number `chapter_26_MET.tex` quotes, copied from `test/26_MET/out/` with the file name (`ledger_26_MET.txt` first), and what is quoted from earlier chapters.
