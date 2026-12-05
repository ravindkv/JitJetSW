# Chapter 16, Vertex: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The beam spot, the primary vertices, the choice of the leading vertex and the association of tracks to vertices. Kind of stage: a reconstruction step with a decision, the energy unchanged (R0). One sample: the event with its pileup (Rule H). Script: `test/16_Vertex/run_16_Vertex.sh`; everything it produces goes to `test/16_Vertex/out/`. The chapter text is `doc/chapter/chapter_16_Vertex.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `offlineBeamSpot` (global tag, BeamSpotObjectsRcd)
- `offlinePrimaryVertices` (`RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py`: track selection, deterministic annealing in z, adaptive vertex fitter), `offlinePrimaryVerticesWithBS`
- `primaryVertexAssociationJME` (`CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py`), used by CHS and PUPPI in 21

## 3. The analyzer configs

Planned: plugins/RecoVertexAnalyzer.cc, with the true collision vertices. Outputs in `test/16_Vertex/out/`:

- `reco_16_Vertex.log, reco_16_Vertex.pdf + PNG`
- `ledger_16_Vertex.txt`

## 4. The tables

To be filled: every number `chapter_16_Vertex.tex` quotes, copied from `test/16_Vertex/out/` with the file name (`ledger_16_Vertex.txt` first), and what is quoted from earlier chapters.
