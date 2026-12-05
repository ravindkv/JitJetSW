# Chapter 17, Lepton: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

Muons (standalone, global, tracker), ECAL superclusters, GSF electron tracks and conversions. Kind of stage: a reconstruction step, the energy unchanged (R0). One sample: the event with its pileup (Rule H). Script: `test/17_Lepton/run_17_Lepton.sh`; everything it produces goes to `test/17_Lepton/out/`. The chapter text is `doc/chapter/chapter_17_Lepton.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `dt4DSegments`, `cscSegments`, `rpcRecHits`, `gemRecHits`, `standAloneMuons`, `globalMuons`
- `muons1stStep` (`RecoMuon/MuonIdentification/python/muons1stStep_cfi.py`)
- `particleFlowSuperClusterECAL` (`RecoEcal/EgammaClusterProducers/python/particleFlowSuperClusterECAL_cfi.py`, the mustache)
- `electronGsfTracks`, `conversions`; the final `gedGsfElectrons` (`gedGsfElectrons_cfi.py`) come with particle flow (20)

## 3. The analyzer configs

Planned: plugins/RecoLeptonAnalyzer.cc. Outputs in `test/17_Lepton/out/`:

- `reco_17_Lepton.log, reco_17_Lepton.pdf + PNG`
- `ledger_17_Lepton.txt`

## 4. The tables

To be filled: every number `chapter_17_Lepton.tex` quotes, copied from `test/17_Lepton/out/` with the file name (`ledger_17_Lepton.txt` first), and what is quoted from earlier chapters.
