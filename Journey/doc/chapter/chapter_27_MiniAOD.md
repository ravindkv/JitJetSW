# Chapter 27, MiniAOD: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The PAT objects and the slimming: packed PF candidates, slimmed jets and MET, pruned generator particles. Kind of stage: removes energy (E-). One sample: the event with its pileup (Rule H). Script: `test/27_MiniAOD/run_27_MiniAOD.sh`; everything it produces goes to `test/27_MiniAOD/out/`. The chapter text is `doc/chapter/chapter_27_MiniAOD.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/23_JEC/out/step7_MINIAOD_23_JEC.root`, `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `packedPFCandidates` (`PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py`)
- `slimmedJets`, `slimmedJetsPuppi` (the cuts of `selectedPatJets`, `selectedPatJetsPuppi` in `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py`)
- `slimmedMETs`, `prunedGenParticles`, `packedGenParticles`, `slimmedGenJets`

## 3. The analyzer configs

Planned: plugins/MiniAODAnalyzer.cc: RECO and MiniAOD side by side. Outputs in `test/27_MiniAOD/out/`:

- `mini_27_MiniAOD.log, mini_27_MiniAOD.pdf + PNG`
- `ledger_27_MiniAOD.txt`

## 4. The tables

To be filled: every number `chapter_27_MiniAOD.tex` quotes, copied from `test/27_MiniAOD/out/` with the file name (`ledger_27_MiniAOD.txt` first), and what is quoted from earlier chapters.
