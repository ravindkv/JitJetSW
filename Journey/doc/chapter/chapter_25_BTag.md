# [E0] Chapter 25, BTag: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

B tagging: the impact parameters, the secondary vertices and the neural networks (DeepJet, ParticleNet, UParT). Kind of stage: a reconstruction step with a decision, the energy unchanged (E0). One sample: the event with its pileup (Rule H). Script: `test/25_BTag/run_25_BTag.sh`; everything it produces goes to `test/25_BTag/out/`. The chapter text is `doc/chapter/chapter_25_BTag.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/24_JEC/out/step8_MINIAOD_24_JEC.root`, `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the PAT job, which writes the MiniAOD, is run in chapter 24; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `inclusiveCandidateVertexFinder`, `inclusiveCandidateSecondaryVertices` (`RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py`)
- `pfDeepFlavourJetTags` (`RecoBTag/ONNXRuntime/python/pfDeepFlavour_cff.py`)
- `pfParticleNetFromMiniAODAK4PuppiCentralJetTags` (`pfParticleNetFromMiniAODAK4_cff.py`)
- `pfUnifiedParticleTransformerAK4JetTags` (`pfUnifiedParticleTransformerAK4_cff.py`)
- `patJetFlavourAssociation` (`PhysicsTools/PatAlgos/python/mcMatchLayer0/jetFlavourId_cff.py`): the hadron flavour from ghost B hadrons

## 3. The analyzer configs

Planned: plugins/BTagAnalyzer.cc. Outputs in `test/25_BTag/out/`:

- `btag_25_BTag.log, btag_25_BTag.pdf + PNG`
- `ledger_25_BTag.txt`

## 4. The tables

To be filled: every number `chapter_25_BTag.tex` quotes, copied from `test/25_BTag/out/` with the file name (`ledger_25_BTag.txt` first), and what is quoted from earlier chapters.
