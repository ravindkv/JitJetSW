# Chapter 22, RecoJet: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

Anti-kT jets of the PF candidates (PF, CHS, PUPPI), the jet areas and the energy density rho. Kind of stage: a reconstruction step, the energy unchanged (R0). One sample: the event with its pileup (Rule H). Script: `test/22_RecoJet/run_22_RecoJet.sh`; everything it produces goes to `test/22_RecoJet/out/`. The chapter text is `doc/chapter/chapter_22_RecoJet.tex` (B1, B2, one section per step, B4, B5: the layout of a checkpoint chapter (Rule G) for a reconstruction step without a keep-or-drop decision (proposed Rule L, not yet in the Constitution)). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/14_CaloHit/out/step6_RECO_14_CaloHit.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the offline reconstruction is ONE cmsRun job, RAW2DIGI,L1Reco,RECO,RECOSIM, run in chapter 14; this chapter explains the part of it that makes its collections and analyses them on that file.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- `ak4PFJets`, `ak4PFJetsCHS`, `ak4PFJetsPuppi` (`RecoJets/JetProducers/python/ak4PFJets_cfi.py`; `PFJetParameters_cfi.py`: jetPtMin 5 GeV, doAreaFastjet, Rho_EtaMax 4.4)
- `fixedGridRhoFastjetAll` (`fixedGridRhoProducerFastjet_cfi.py`)
- `ak8PFJetsPuppi`; `ak4CaloJets` (`RecoJets/Configuration/python/RecoJets_cff.py`) for the comparison with 13

## 3. The analyzer configs

Planned: plugins/RecoJetAnalyzer.cc. Outputs in `test/22_RecoJet/out/`:

- `jet_22_RecoJet.log, jet_22_RecoJet.pdf + PNG`
- `ledger_22_RecoJet.txt`

## 4. The tables

To be filled: every number `chapter_22_RecoJet.tex` quotes, copied from `test/22_RecoJet/out/` with the file name (`ledger_22_RecoJet.txt` first), and what is quoted from earlier chapters.
