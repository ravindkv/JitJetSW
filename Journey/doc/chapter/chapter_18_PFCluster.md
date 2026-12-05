# Chapter 18, PFCluster: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

The particle-flow rec-hits (thresholds), the topological clusters, the sharing of energy between showers and the ECAL cluster corrections. Kind of stage: adds and removes energy (E±). One sample: the event with its pileup (Rule H). Script: `test/18_PFCluster/run_18_PFCluster.sh`; everything it produces goes to `test/18_PFCluster/out/`. The chapter text is `doc/chapter/chapter_18_PFCluster.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `particleFlowRecHitECAL` (`RecoParticleFlow/PFClusterProducer/python/particleFlowRecHitECAL_cfi.py`), `particleFlowRecHitHBHE`, `particleFlowRecHitHF`, `particleFlowRecHitPS`
- `particleFlowClusterECALUncorrected`, `particleFlowClusterECAL` (`particleFlowClusterECAL_cff.py`)
- `particleFlowClusterHBHE` (`particleFlowClusterHBHE_cfi.py`), `particleFlowClusterHCAL`, `particleFlowClusterHF`, `particleFlowClusterPS`

## 3. The analyzer configs

Planned: plugins/PFClusterAnalyzer.cc. Outputs in `test/18_PFCluster/out/`:

- `pf_18_PFCluster.log, pf_18_PFCluster.pdf + PNG`
- `ledger_18_PFCluster.txt`

## 4. The tables

To be filled: every number `chapter_18_PFCluster.tex` quotes, copied from `test/18_PFCluster/out/` with the file name (`ledger_18_PFCluster.txt` first), and what is quoted from earlier chapters.
