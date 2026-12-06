# [E0] Chapter 16, Track: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The offline tracking: the pixel and strip hits, the iterative track finding and the track selection (generalTracks). Kind of stage: a reconstruction step, the energy unchanged (E0). One sample: the event with its pileup (Rule H). Script: `test/16_Track/run_16_Track.sh`; everything it produces goes to `test/16_Track/out/`. The chapter text is `doc/chapter/chapter_16_Track.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `siPixelClusters` (`RecoLocalTracker/SiPixelClusterizer/python/SiPixelClusterizer_cfi.py`), `siPixelRecHits`
- `siStripClusters` (`RecoLocalTracker/SiStripClusterizer/python/DefaultClusterizer_cff.py`), `siStripMatchedRecHits`
- the iterations of `RecoTracker/IterativeTracking/python/iterativeTkConfig.py` (`_iterations_trackingPhase1`: InitialStep, LowPtQuadStep, HighPtTripletStep, LowPtTripletStep, DetachedQuadStep, DetachedTripletStep, PixelPairStep, MixedTripletStep, PixelLessStep, TobTecStep, JetCoreRegionalStep) and the muon-seeded steps
- `generalTracks`

## 3. The analyzer configs

Planned: plugins/RecoTrackAnalyzer.cc, with the TrackingParticle association. Outputs in `test/16_Track/out/`:

- `reco_16_Track.log, reco_16_Track.pdf + PNG`
- `ledger_16_Track.txt`

## 4. The tables

To be filled: every number `chapter_16_Track.tex` quotes, copied from `test/16_Track/out/` with the file name (`ledger_16_Track.txt` first), and what is quoted from earlier chapters.
