# Chapter 24, BTag: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

B tagging: the impact parameters, the secondary vertices and the neural networks (DeepJet, ParticleNet, UParT). Kind of stage: a reconstruction step with a decision, the energy unchanged (R0). One sample: the event with its pileup (Rule H). Script: `test/24_BTag/run_24_BTag.sh`; everything it produces goes to `test/24_BTag/out/`. The chapter text is `doc/chapter/chapter_24_BTag.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/23_JEC/out/step7_MINIAOD_23_JEC.root`, `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the PAT job, which writes the MiniAOD, is run in chapter 23; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `inclusiveCandidateVertexFinder`, `inclusiveCandidateSecondaryVertices` (`RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py`)
- `pfDeepFlavourJetTags` (`RecoBTag/ONNXRuntime/python/pfDeepFlavour_cff.py`)
- `pfParticleNetFromMiniAODAK4PuppiCentralJetTags` (`pfParticleNetFromMiniAODAK4_cff.py`)
- `pfUnifiedParticleTransformerAK4JetTags` (`pfUnifiedParticleTransformerAK4_cff.py`)
- `patJetFlavourAssociation` (`PhysicsTools/PatAlgos/python/mcMatchLayer0/jetFlavourId_cff.py`): the hadron flavour from ghost B hadrons

## 3. The analyzer configs

Planned: plugins/BTagAnalyzer.cc. Outputs in `test/24_BTag/out/`:

- `btag_24_BTag.log, btag_24_BTag.pdf + PNG`
- `ledger_24_BTag.txt`

## 4. The tables

To be filled: every number `chapter_24_BTag.tex` quotes, copied from `test/24_BTag/out/` with the file name (`ledger_24_BTag.txt` first), and what is quoted from earlier chapters.
