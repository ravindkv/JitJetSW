# Chapter 20, PFCand: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The particle-flow algorithm: muons, electrons, charged hadrons, photons and neutral hadrons, the hadron calibration. Kind of stage: adds and removes energy (E±). One sample: the event with its pileup (Rule H). Script: `test/20_PFCand/run_20_PFCand.sh`; everything it produces goes to `test/20_PFCand/out/`. The chapter text is `doc/chapter/chapter_20_PFCand.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `particleFlowTmp` (PFProducer, `RecoParticleFlow/PFProducer/python/particleFlow_cff.py`), `particleFlow`
- `gedGsfElectrons`, `gedPhotons`
- the hadron calibration (PFEnergyCalibration: the payload or the python, to be checked)

## 3. The analyzer configs

Planned: plugins/PFCandAnalyzer.cc. Outputs in `test/20_PFCand/out/`:

- `pf_20_PFCand.log, pf_20_PFCand.pdf + PNG`
- `ledger_20_PFCand.txt`

## 4. The tables

To be filled: every number `chapter_20_PFCand.tex` quotes, copied from `test/20_PFCand/out/` with the file name (`ledger_20_PFCand.txt` first), and what is quoted from earlier chapters.
