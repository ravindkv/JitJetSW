# Chapter 21, PUMit: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

Pileup mitigation: CHS removes the charged particles of the other vertices, PUPPI weights every particle. Kind of stage: removes energy (E-). One sample: the event with its pileup (Rule H). Script: `test/21_PUMit/run_21_PUMit.sh`; everything it produces goes to `test/21_PUMit/out/`. The chapter text is `doc/chapter/chapter_21_PUMit.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `pfNoPileUpJME` (`CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`) with `primaryVertexAssociationJME` (16)
- `puppi` (`CommonTools/PileupAlgos/python/Puppi_cff.py`)

## 3. The analyzer configs

Planned: plugins/PUMitAnalyzer.cc. Outputs in `test/21_PUMit/out/`:

- `pu_21_PUMit.log, pu_21_PUMit.pdf + PNG`
- `ledger_21_PUMit.txt`

## 4. The tables

To be filled: every number `chapter_21_PUMit.tex` quotes, copied from `test/21_PUMit/out/` with the file name (`ledger_21_PUMit.txt` first), and what is quoted from earlier chapters.
