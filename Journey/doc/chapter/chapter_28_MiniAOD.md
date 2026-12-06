# [E-] Chapter 28, MiniAOD: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The PAT objects and the slimming: packed PF candidates, slimmed jets and MET, pruned generator particles. Kind of stage: removes energy (E-). One sample: the event with its pileup (Rule H). Script: `test/28_MiniAOD/run_28_MiniAOD.sh`; everything it produces goes to `test/28_MiniAOD/out/`. The chapter text is `doc/chapter/chapter_28_MiniAOD.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/24_JEC/out/step8_MINIAOD_24_JEC.root`, `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the PAT job, which writes the MiniAOD, is run in chapter 24; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `packedPFCandidates` (`PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py`)
- `slimmedJets`, `slimmedJetsPuppi` (the cuts of `selectedPatJets`, `selectedPatJetsPuppi` in `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py`)
- `slimmedMETs`, `prunedGenParticles`, `packedGenParticles`, `slimmedGenJets`

## 3. The analyzer configs

Planned: plugins/MiniAODAnalyzer.cc: RECO and MiniAOD side by side. Outputs in `test/28_MiniAOD/out/`:

- `mini_28_MiniAOD.log, mini_28_MiniAOD.pdf + PNG`
- `ledger_28_MiniAOD.txt`

## 4. The tables

To be filled: every number `chapter_28_MiniAOD.tex` quotes, copied from `test/28_MiniAOD/out/` with the file name (`ledger_28_MiniAOD.txt` first), and what is quoted from earlier chapters.
