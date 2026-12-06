# [E--] Chapter 22, PUMit: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

Pileup mitigation: CHS removes the charged particles of the other vertices, PUPPI weights every particle. Kind of stage: removes much energy (E--). One sample: the event with its pileup (Rule H). Script: `test/22_PUMit/run_22_PUMit.sh`; everything it produces goes to `test/22_PUMit/out/`. The chapter text is `doc/chapter/chapter_22_PUMit.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `pfNoPileUpJME` (`CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`) with `primaryVertexAssociationJME` (17)
- `puppi` (`CommonTools/PileupAlgos/python/Puppi_cff.py`)

## 3. The analyzer configs

Planned: plugins/PUMitAnalyzer.cc. Outputs in `test/22_PUMit/out/`:

- `pu_22_PUMit.log, pu_22_PUMit.pdf + PNG`
- `ledger_22_PUMit.txt`

## 4. The tables

To be filled: every number `chapter_22_PUMit.tex` quotes, copied from `test/22_PUMit/out/` with the file name (`ledger_22_PUMit.txt` first), and what is quoted from earlier chapters.
