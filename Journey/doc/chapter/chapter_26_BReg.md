# [E+] Chapter 26, BReg: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The flavour-aware jet energy regression of UParT and ParticleNet: the visible correction and the neutrino correction. Kind of stage: adds energy (E+). One sample: the event with its pileup (Rule H). Script: `test/26_BReg/run_26_BReg.sh`; everything it produces goes to `test/26_BReg/out/`. The chapter text is `doc/chapter/chapter_26_BReg.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/24_JEC/out/step8_MINIAOD_24_JEC.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the PAT job, which writes the MiniAOD, is run in chapter 24; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `pfUnifiedParticleTransformerAK4JetTags`: ptcorr, ptnu, ptreslow, ptreshigh
- `pfParticleNetFromMiniAODAK4PuppiCentralJetTags`, `pfParticleNetFromMiniAODAK4PuppiForwardJetTags`: ptcorr, ptnu
- the NanoAOD variables `UParTAK4RegPtRawCorr`, `UParTAK4RegPtRawCorrNeutrino`, `PNetRegPtRawCorr`, `PNetRegPtRawCorrNeutrino` (`PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py`)

## 3. The analyzer configs

Planned: plugins/BRegAnalyzer.cc. Outputs in `test/26_BReg/out/`:

- `breg_26_BReg.log, breg_26_BReg.pdf + PNG`
- `ledger_26_BReg.txt`

## 4. The tables

To be filled: every number `chapter_26_BReg.tex` quotes, copied from `test/26_BReg/out/` with the file name (`ledger_26_BReg.txt` first), and what is quoted from earlier chapters.
