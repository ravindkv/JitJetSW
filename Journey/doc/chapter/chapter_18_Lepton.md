# [E0] Chapter 18, Lepton: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

Muons (standalone, global, tracker), ECAL superclusters, GSF electron tracks and conversions. Kind of stage: a reconstruction step, the energy unchanged (E0). One sample: the event with its pileup (Rule H). Script: `test/18_Lepton/run_18_Lepton.sh`; everything it produces goes to `test/18_Lepton/out/`. The chapter text is `doc/chapter/chapter_18_Lepton.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/15_CaloHit/out/step7_RECO_15_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 15; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `dt4DSegments`, `cscSegments`, `rpcRecHits`, `gemRecHits`, `standAloneMuons`, `globalMuons`
- `muons1stStep` (`RecoMuon/MuonIdentification/python/muons1stStep_cfi.py`)
- `particleFlowSuperClusterECAL` (`RecoEcal/EgammaClusterProducers/python/particleFlowSuperClusterECAL_cfi.py`, the mustache)
- `electronGsfTracks`, `conversions`; the final `gedGsfElectrons` (`gedGsfElectrons_cfi.py`) come with particle flow (21)

## 3. The analyzer configs

Planned: plugins/RecoLeptonAnalyzer.cc. Outputs in `test/18_Lepton/out/`:

- `reco_18_Lepton.log, reco_18_Lepton.pdf + PNG`
- `ledger_18_Lepton.txt`

## 4. The tables

To be filled: every number `chapter_18_Lepton.tex` quotes, copied from `test/18_Lepton/out/` with the file name (`ledger_18_Lepton.txt` first), and what is quoted from earlier chapters.
