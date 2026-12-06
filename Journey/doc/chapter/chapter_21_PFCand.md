# [E+-] Chapter 21, PFCand: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The particle-flow algorithm: muons, electrons, charged hadrons, photons and neutral hadrons, the hadron calibration. Kind of stage: adds and removes energy (E±). One sample: the event with its pileup (Rule H). Script: `test/21_PFCand/run_21_PFCand.sh`; everything it produces goes to `test/21_PFCand/out/`. The chapter text is `doc/chapter/chapter_21_PFCand.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `particleFlowTmp` (PFProducer, `RecoParticleFlow/PFProducer/python/particleFlow_cff.py`), `particleFlow`
- `gedGsfElectrons`, `gedPhotons`
- the hadron calibration (PFEnergyCalibration: the payload or the python, to be checked)

## 3. The analyzer configs

Planned: plugins/PFCandAnalyzer.cc. Outputs in `test/21_PFCand/out/`:

- `pf_21_PFCand.log, pf_21_PFCand.pdf + PNG`
- `ledger_21_PFCand.txt`

## 4. The tables

To be filled: every number `chapter_21_PFCand.tex` quotes, copied from `test/21_PFCand/out/` with the file name (`ledger_21_PFCand.txt` first), and what is quoted from earlier chapters.
