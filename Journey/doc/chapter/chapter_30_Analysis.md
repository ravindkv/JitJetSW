# [E+-] Chapter 30, Analysis: technical companion

SKELETON (2 December 2026): the plan of the companion; the four sections are filled when the chapter is run and written.

What an analysis does to the jet (jet ID, JER smearing, uncertainties) and the ledger of the whole journey. Kind of stage: adds and removes energy (E±). One sample: the event with its pileup (Rule H). Script: `test/30_Analysis/run_30_Analysis.sh`; everything it produces goes to `test/30_Analysis/out/`. The chapter text is `doc/chapter/chapter_30_Analysis.tex` (the five sections of Rule B, B3 in one subsection per ingredient). All commands are run from `test/` of an initialized CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`.

Input (Rule E): `test/29_NanoAOD/out/step9_NANO_29_NanoAOD.root`.

## 1. The cmsDriver.py commands

No cmsDriver command: the chapter reads the NanoAOD of 29 with python.

## 2. The cmsRun on the python config

The part of the configuration that makes the collections of this chapter (to be walked through):

- the `jetId` of NanoAOD
- `SmearedPATJetProducer` (`PhysicsTools/PatUtils/plugins/SmearedJetProducer.cc`) and the jet resolutions of the global tag (to be checked)
- the JEC uncertainty payloads of the global tag

## 3. The analyzer configs

Planned: test/30_Analysis/analysis_30_Analysis.py on the NanoAOD of 28. Outputs in `test/30_Analysis/out/`:

- `analysis_30_Analysis.log, analysis_30_Analysis.pdf + PNG`
- `ledger_30_Analysis.txt`

## 4. The tables

To be filled: every number `chapter_30_Analysis.tex` quotes, copied from `test/30_Analysis/out/` with the file name (`ledger_30_Analysis.txt` first), and what is quoted from earlier chapters.
