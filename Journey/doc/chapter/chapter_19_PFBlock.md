# Chapter 19, PFBlock: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The elements of particle flow and the links between them: the blocks. Kind of stage: a reconstruction step, the energy unchanged (R0). One sample: the event with its pileup (Rule H). Script: `test/19_PFBlock/run_19_PFBlock.sh`; everything it produces goes to `test/19_PFBlock/out/`. The chapter text is `doc/chapter/chapter_19_PFBlock.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `particleFlowBlock` (`RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py`: `elementImporters`, `linkDefinitions`)
- `pfTrack`, `particleFlowDisplacedVertex`, the conversions and the superclusters of 17

## 3. The analyzer configs

Planned: plugins/PFBlockAnalyzer.cc. Outputs in `test/19_PFBlock/out/`:

- `pf_19_PFBlock.log, pf_19_PFBlock.pdf + PNG`
- `ledger_19_PFBlock.txt`

## 4. The tables

To be filled: every number `chapter_19_PFBlock.tex` quotes, copied from `test/19_PFBlock/out/` with the file name (`ledger_19_PFBlock.txt` first), and what is quoted from earlier chapters.
