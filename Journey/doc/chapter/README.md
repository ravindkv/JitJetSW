# Writing a chapter of the JitJet book

The rules are `Journey/ConstitutionV2.txt` (since 13 December 2026; the earlier rules are `ConstitutionV1.txt`, git tag
`ConstitutionV1`); this file is the practical companion for whoever writes or extends a chapter (a student, or a tool).
One chapter = one stage of the journey of the ONE bbbar event (run 1, lumi 1, event 1).

## The migration to ConstitutionV2

The chapters move to V2 one by one in reading order, so that every word, argument and number is explained once, in the
first chapter that needs it: 01_ME .. 29_NanoAOD are done (01_ME is the model of the layout below); 30_TTbar
(Rule G1) still follows V1, described in the sections after this one. A chapter with `\begin{takeaway}` boxes is checked against V2 by
`doc/chapter/checkChapter.sh <XX_YYY>`, the others against V1.

### The .tex chapter under V2 (Rule B)

```latex
\chapter{\Eplus{} XX -- Name: one line that says what happens to the event here}   % B0: the energy tag
\label{ch:XX_YYY}
\section{What this chapter is about}      % B1: the physics in 1-2 paragraphs; optionally a TikZ chain of the steps
\section{From the previous chapter}        % B2: the file, the products and the numbers it starts from (Rule D2)
\section{Step 1: ...}                      % B3: one section per step, label sec:XX_<step>, in this order:
                                           %   B3-1 the maths/physics in plain words (a grey plainwords box per key idea)
                                           %   B3-2 the objects, the parameters (value and where set), the numbers of the
                                           %        event, a worked example
                                           %   B3-3 a few plots: a page of out/, or TikZ drawn from numbers of out/
\begin{takeaway} ... \end{takeaway}        %   B3-4 blue: exactly one per step
\begin{pitfall}[short title] ... \end{pitfall}     % B3-5 yellow, Run-3 (2025): none or more, one per problem
\begin{phasetwo}[short title] ... \end{phasetwo}   % B3-6 red, Phase-2: none or more, one per problem
\section{Step 2: ...}
\section{Ledger and display}               % B4: only if the tag is not [E0]: the ledger table + the eta-phi display
```

- Every box is ONE paragraph (no blank line inside; `checkChapter.sh` warns), under half a page: a framed minipage
  cannot break across pages. The boxes go at the end of their step, blue, then yellow, then red.
- There is no "Open problems for Phase-2" section any more: each open problem is a red box in the step it concerns,
  and one that belongs to another stage moves there (01_ME: `ParticleDecays:limitTau0` went to 06_Decay). Yellow and red
  boxes are written only when there is something to say, after checking every step in CMSSW_15_0_5 (Rule D6): the
  box names the file and line or the payload, and the companion lists the evidence under "The numbers".
- Page targets (Rule F): 01-07 =< 10, 08-11 and 13 =< 15, 12 and 14-23 =< 20, 24-30 =< 15; targets, not limits.
- Figures (Rule E): simple plots as PDF (`\includegraphics[page=N]{...pdf}`), dense ones (TH2, event displays) as
  the PNG that `pdftoppm` makes from the PDF; `checkChapter.sh` lists the PNGs.

### The .md companion under V2 (Rule C)

```markdown
# [E+] Chapter XX, Name: technical companion
## Overview             % C1: a mermaid flowchart of the chapter; how to run; the cmsDriver/cmsRun commands; the analysis of B4
## Step 1: ...          % C2: the same titles as the .tex, each with a mermaid flowchart of its plugins (C2-1),
### The commands        %     the NEW arguments only, an earlier one as a pointer ("--era: see chapter_01_ME.md") (C2-2),
### Our analysis code   %     the NEW analyzers and scripts (C2-3)
## The output file      % C3: the NEW products of the job, or the products a chapter without a job reads
## The numbers          % C4: every number of the .tex with its file, and the release evidence of every yellow/red box
```

Every command is copy-pastable from `test/` of an initialized CMSSW_15_0_5; the mermaid blocks render on GitHub.

## Files (Rule A)

| file | content |
|---|---|
| `test/<XX_YYY>/run_<XX_YYY>.sh` | the script of the chapter; `cmsDriver.py` configurations are written next to it as `*_cfg.py` |
| `test/<XX_YYY>/out/` | everything the script produces: `*.root`, `*.log`, `*.driver.log`, `*.pdf`, `*_page-N.png` or `*_<page>_run1_event1.png` (chapters 09-29), `ledger_<XX_YYY>.txt` |
| `doc/chapter/chapter_<XX_YYY>.tex` | the book chapter (physics), `\input` by `doc/JitJetSW.tex`; no preamble, starts with `\chapter{...}` |
| `doc/chapter/chapter_<XX_YYY>.md` | the technical companion, not compiled into the book |

The chapters are `01_ME 02_PS 03_MnM 04_MPI 05_Had 06_Decay 07_GenJet 08_PU 09_G4 10_SIM 11_DIGI 12_L1T 13_FED 14_HLT
15_CaloHit 16_Track 17_Vertex 18_Lepton 19_PFCluster 20_PFBlock 21_PFCand 22_PUMit 23_RecoJet 24_JEC 25_BTag 26_BReg
27_MET 28_MiniAOD 29_NanoAOD 30_TTbar` (30 follows a second event, an all-hadronic ttbar, through the 29 stops of
`test/TTbar/`, in one chapter around one figure; the Constitution does not fully apply to it); the output of chapter N is the input of chapter N+1 (Rule E; 16-24
all read the RECO file of 15, 25-29 the MiniAOD file of 24 as well, 30 will read the NanoAOD file of 29), and `test/runAll.sh` runs them in order. Common configurations and helpers live in
`test/common/` (Rule F): `jitjet_common.sh` (sourced by every script), the analyzer configurations
(`genPartAnalyzer_cfg.py`, `genJetAnalyzer_cfg.py`, `genJetPileup_cfg.py`, `simAnalyzer_cfg.py`, `simHitAnalyzer_cfg.py`,
`digiAnalyzer_cfg.py`, `trigPrimAnalyzer_cfg.py`, `l1tAnalyzer_cfg.py`, `hltAnalyzer_cfg.py`) and the ledger scripts (`genLedger.py`, `g4Ledger.py`,
`simLedger.py`, `digiLedger.py`, `digiThresholds.py`, `trigPrimLedger.py`, `minBiasGenStats.py`, `l1tLedger.py`, `l1tSettings.py`,
`l1tTruth.py`, `hltMenu.py`, `hltLedger.py`); for the reconstruction chapters `recoDump_cfg.py`, `recoCommon.py`,
`recoDisplay.py`, `recoTruth.py`, `recoParams.py` (below, Rule L).

Signal and pileup (Rule H): up to `11_DIGI` a chapter may follow three samples (the signal alone, one pileup collision
alone, the signal with its pileup). `11_DIGI` is the last stage at which they exist apart; from `12_L1T` on there is one
sample, the mixed event, and no `<case>` in the file names. Whatever a later chapter needs to know about the signal
alone is computed in chapter 11 and quoted from there.

## The settings of a chapter (Rule I): 2025 for the CMS chapters

CMSSW_15_0_5 is a release of 2025: the CMS chapters run with `--conditions auto:phase1_2025_realistic --era Run3_2025
--geometry DB:Extended --beamspot DBrealistic`, the generator chapters 01-07 with the 2024 global tag and era (the same
at generator level). The year is chosen per chapter by `YEAR` in `jitjet_init` of `test/common/jitjet_common.sh`
(`0[1-7]_*` -> 2024, every other chapter 2025; 08-10 were moved first, 11-14 second). To move a new chapter:
add it to that `case`, set the `globalTag` / `era` defaults of its analyzer configurations in `test/common/` to 2025,
replace "2024" in its plot labels, rerun it, compare `out/` with the previous run (ledgers, logs), and say in the .tex
(B2 or B3) what the 2025 conditions changed, with the evidence (`conddb diff 150X_mcRun3_2024_realistic_v2
150X_mcRun3_2025_realistic_v1`, the compared files) in C4 of the .md. Keep the 2024 run in the repository, not in a
scratch area (`/tmp` is local to one lxplus node and is cleaned): a `test/<XX_YYY>/run_<XX_YYY>_2024.sh` that remakes it
in `test/<XX_YYY>/out2024/` and writes the comparison, as `test/12_L1T/run_12_L1T_2024.sh` and
`yearCompare_12_L1T.py` do (`out2024/compare_12_L1T.txt`; `test/11_DIGI/run_11_DIGI_2024.sh` digitises the signal and the library collision, its
mixed file is made by the 12 script; `test/13_FED/run_13_FED_2024.sh` makes the readout and the raw event of the 2024 L1
file, `yearCompare_13_FED.py` -> `out2024/compare_13_FED.txt`; `test/14_HLT/run_14_HLT_2024.sh` runs the HLT on that
raw file). The pileup
(PU = 60, bx -12..3, SKIP = 746, NPU = 64, the window of the Run-3 scenarios of the release: 08_PU and 09_G4 since
16 November 2026, 10_SIM .. 14_HLT since 21 November 2026; before, bx -1..1, SKIP = 71, NPU = 68), the number of events
and the seeds do not change with the year.

## The .tex chapter (Rule B): exactly five sections, 8 +- 2 pages (detector chapters: Rule J below)

The page counts in this file are targets, not limits (Constitution, "Length of each chapter"): the physics of our event
comes first and may take more pages, never by repeating a number that is explained elsewhere.

```latex
\chapter{\Ezero{} XX -- Name: one line that says what happens to the event here}
\label{ch:XX_YYY}
\section{What this chapter is about}          % B1: 1-2 paragraphs
\section{From the previous chapter}            % B2: 1-2 paragraphs, what comes in, what is kept, what changes
\section{The numbers of the event}             % B3: the numbers that explain the physics (tables, a TikZ histogram if useful)
\section{Ledger and display}                   % B4: the ledger table (energy / particles added or removed) + the eta-phi display
\section{Open problems for Phase-2}            % B5: after digging in CMSSW_15_0_5: cuts / thresholds / calibrations not updated since Run 2/3
```

- The title starts with the energy tag of the stage (Rule B0): `\Eplus` [E+] adds energy, `\Eminus` [E-] removes,
  `\Epm` [E+-] adds and removes, `\Epp` [E++] / `\Emm` [E--] adds / removes much, `\Ezero` [E0] neither (a
  reconstruction or a decision); the macros are in the preamble of `doc/JitJetSW.tex`, the tags of 01-14 in the List of
  chapters of the Constitution. The companion repeats it as plain text: `# [E0] Chapter 12, L1T: technical companion`.
- Written for a student who has read the previous chapters: explain every CMSSW or Pythia word the first time; one
  `plainwords` box per key idea (`\begin{plainwords}[Title] ... \end{plainwords}`, keep it under half a page, it cannot break).
- Every number comes from `test/<XX_YYY>/out/` (logs, `ledger_*.txt`, `genstats_*.txt`, `showerStats_*.txt`, `thresholds_*.txt`, the 1000-event `xsec_GEN_*.log`), never from
  memory; the companion lists them in full. Use the macros of `doc/JitJetSW.tex`: `\pt`, `\GeV`, `\TeV`, `\code{}`, `\bbbar`,
  `\ptHat`, `\abseta`; long file names go in `\path{...}` or `\code{...}` with escaped underscores.
- Figures (`\graphicspath` is `../test/`): chapters 01-08 include the analyzer PDFs themselves,
  `\includegraphics[width=\textwidth]{<XX_YYY>/out/<prefix>.pdf}`, with `page=N` for a page of a multi-page PDF (no PNG is
  made for them since 14 November 2026). pdfTeX takes the CropBox around the canvas, not the A4 MediaBox, and honours the
  /Rotate of the ROOT page, so the natural size is the landscape canvas (822 x 513 bp) and `trim=l b r t, clip` works on it
  as on the PNG. Chapters 09-14 still use the PNG pages, `{<XX_YYY>/out/<prefix>_page-N.png}`; the SimHitAnalyzer pages are
  `<XX_YYY>/out/<case>/<station>/<prefix>_<station>_<view>_run1_event1.png` (`<view>` = `rz`, `xy`, `etaphi`, and for `ALL`
  also `rzUpDown`, the r-z view of both halves). One or two figures per chapter, the eta-phi
  display in B4.
- The ledger table of B4 has one row per quantity the stage changed (particles, energy, pT, by region / kind), with the
  value before and after the stage and the difference, in `booktabs` style.
- B5 is the result of a real look into the release of the book, CMSSW_15_0_5 (`$CMSSW_RELEASE_BASE/src/<package>/python/*.py`,
  the `_cfi.py` of the module in question, the externals of the release, the global-tag payloads named in the logs or in
  the `autoCond` of the release): quote the parameter, its value, where it is set, since when, and why it matters for the
  HL-LHC (PU 200, 14 TeV, the new detectors). No speculation without a file name. Never the CMSSW master branch, a later
  release, a pull request or memory: they change at any time, the release does not; a section opens by saying it
  describes CMSSW_15_0_5.
- No `siunitx`, `tcolorbox`, `pgfplots` (TeX Live 2020 on lxplus): plain TikZ with `\histbar{bin}{height}` for histograms.
- Check the page count and the overfull lines after `pdflatex JitJetSW.tex` (twice), or for one chapter alone with
  `doc/chapter/checkChapter.sh <XX_YYY>` (pages in `doc/build/`), and render the pages with
  `pdftoppm -r 60 -png JitJet.pdf check` to look at tables and figures.

## The hand-over section (Rule B6): at most one, 2-3 pages more

When a stage makes something that only a later stage uses, it is explained where it is made, in one extra section
between B3 and B4:

```latex
\section{Made here for the next stage: ...}    % B6: what it is, how it is made, why it is made HERE, the numbers of the event
\label{sec:XX_...}                             % the later chapter refers back to it
```

No chapter has one at present. A module that a production step runs only for a later stage, and that draws no random
number, is moved to the stage that uses it with the same configuration (its products do not change):
`python/digiReadout_cff.py` cuts the DIGI step where the front-ends stop (`frontEnd`, chapter 11) and runs the
calorimeter trigger primitives in the L1 job (`triggerPrimitives`, chapter 12) and the readout after the Level-1 accept
in the DIGI2RAW job (`readout`, chapter 13). Until 4 December 2026 chapter 11 had a hand-over section on the
primitives; until 5 December 2026 the readout was step 7 of chapter 12. The section title must start with
"Made here for the next stage"; `checkChapter.sh` then accepts six sections and 2-3 more pages. The later chapter
recalls the result in a few lines and refers back.

## A detector chapter (Rule J): 09_G4, 10_SIM, 11_DIGI, 13_FED, 15_CaloHit, 8-17 pages

The stages where the event meets the detector (the hand-over to Geant4, the physics in the material, the electronics,
the readout, and on the way back the calorimeter rec-hits) are written for learning, like a checkpoint chapter, but keep the sections of Rule B;
B3 is split into numbered subsections (`secnumdepth` is 2 in `doc/JitJetSW.tex`):

```latex
\section{What this chapter is about}          % B1: the stage in words, a TikZ chain (module under each box, the number of
                                               %     the subsection that explains it), a table "at a glance", the plan
\section{From the previous chapter}            % B2
\section{The numbers of the event}             % B3
\label{sec:XX_numbers}
\subsection{The magnetic field}                % one per ingredient, 1-2 pages each, label sec:XX_<ingredient>
\label{sec:XX_field}
...
\section{Ledger and display}                   % B4
\section{Open problems for Phase-2}            % B5
```

- Every subsection has the four parts of a step: **What it does.** (the physics or the electronics in plain words,
  every Geant4/CMSSW word explained the first time), **The parameters.** (the value and the `_cfi.py`, geometry XML or
  global-tag payload that sets it), **The numbers of the event.**, and a figure: an analyzer page, or a TikZ drawing
  made from numbers of `out/` or of the release (a schematic is labelled as such).
- One `plainwords` box per key idea (radiation length, hadronic shower, Lorentz angle, APV deconvolution, selective
  readout, ...), and a worked example where a number of the event can be computed step by step.
- The numbers the analyzers do not print are read with FWLite by the chapter's own script, run at the end of
  `run_<XX_YYY>.sh`: `test/09_G4/g4Extras_09_G4.py` (`out/extras_09_G4.txt`), `test/10_SIM/simExtras_10_SIM.py`
  (`out/extras_10_SIM.txt`), `test/11_DIGI/digiExamples_11_DIGI.py` (`out/examples_11_DIGI.txt`),
  `test/13_FED/readout_13_FED.py` and `rawData_13_FED.py` (`out/readout_13_FED.txt`, `out/raw_13_FED.txt`); no cmsRun
  job is rerun for them. The companion (C4) lists them with the script, the `conddb` payload or the release file.
- Pages: 09_G4 8-10 (the hand-over only: detector, cuts, generator decays), 10_SIM 14-17, 11_DIGI 14-17 (up to the
  front-ends), 13_FED 10-13 (after the accept: the readout and the raw event), 15_CaloHit 10-13 (the RECO job and the
  calorimeter rec-hits); `checkChapter.sh` reports the
  subsections and the target, and how far over it the chapter is.

## A reconstruction chapter (Rule L): 16_Track onwards

The offline reconstruction is ONE cmsRun job, run in 15_CaloHit (`step7`, `-s RAW2DIGI,L1Reco,RECO,RECOSIM`, 2025
settings). A reconstruction chapter explains the part of that job that makes its collections and analyses them on
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`. It runs a small job of its own only where the RECO file does not keep
a product the chapter shows, or a check needs one: the same modules of the release, cloned with a suffix and the inputs
read by process name (`vertexAssoc_17_Vertex_cfg.py`, the track-vertex association; `pfTracks_20_PFBlock_cfg.py`, the
trajectory points of the tracks; `pumit_22_PUMit_cfg.py`, CHS and PUPPI with `puppiDiagnostics`;
`jets_23_RecoJet_cfg.py`, the AK4 jets with `jetPtMin = 0`; `btagInfos_25_BTag_cfg.py`, the tag infos of the b
taggers; `laser_27_MET_cfg.py`, the ECAL laser filter in debug mode), checked against the products of the RECO file.
24_JEC runs the second job of the book, PAT (`step8`, `-s PAT`, MINIAODSIM), the input of 25-29; 29_NanoAOD the
third, NANO (`step9`, `-s NANO`, NANOAODSIM), the input of 30, with a twin at full precision
(`fullPrecision_29_NanoAOD_cfg.py`). What the event content `FEVTDEBUGHLT` drops and a
chapter shows is kept by `keepReco` of `python/recoKeep_cff.py`: add the module labels of the new chapter to its list
(only modules the 2025 job runs anyway; `keep *_*_*_RECO` would make the job run modules that need payloads the 2025
global tag does not have) and rerun chapter 15.

- A stage that neither adds nor removes energy ([E0]: 16_Track, 17_Vertex, 18_Lepton, 20_PFBlock, 23_RecoJet, 25_BTag) is
  written as a checkpoint chapter (Rule L1, next section): B1 with the chain and the table at a glance, B2, one section
  "Step N: ..." per step (2-3 pages; \textbf{What the step does.}, \textbf{The parameters.}, \textbf{The numbers of the
  event.} and a figure), B4, B5. A stage that changes the energy ([E+-] 19_PFCluster, 21_PFCand, 24_JEC, 27_MET; [E--]
  22_PUMit; [E+] 26_BReg; [E-] 28_MiniAOD, 29_NanoAOD) keeps the five sections with B3 in subsections (Rule L2: \textbf{What it does.}, \textbf{The parameters.},
  \textbf{The numbers of the event.} and a figure), as a detector chapter. `checkChapter.sh` tells them apart by the
  "Step N:" sections.
- The scripts of a chapter, run by `run_<XX_YYY>.sh`: `python3 test/common/recoParams.py <cfg of 15> <modules>`
  (`out/params_<XX_YYY>.txt`: the effective parameters, era and customisations applied); if the event setup is needed,
  `cmsRun test/common/recoDump_cfg.py ... doCalo/doTracker/doTracks/doMuons=1` (`out/dump_<XX_YYY>.root`, from
  `plugins/RecoDump.cc`; the cell dump of 15 has every calorimeter channel with its constants and PF thresholds); a
  numbers script `<what>_<XX_YYY>.py` (FWLite, `out/<what>_<XX_YYY>.txt` and `out/ledger_<XX_YYY>.txt`) and a pages
  script `<what>Pages_<XX_YYY>.py` (`out/<what>_<XX_YYY>.pdf` and the PNGs, drawn with `test/common/recoDisplay.py`).
- The truth: the TrackingParticles of all crossings (`mix:MergedTrackTruth`), the Geant4 hits and tracks of the signal
  (`g4SimHits` of `SIMFULL`; `recoTruth.SimFamily` groups them by generator particle, a photon with its conversion),
  the generator jets of the signal (`recoCommon`), the yardstick of every chapter.
- A product that the job makes and does not store (the topological clusters of 19_PFCluster, the neighbours of a PF
  rec-hit, the CHS decision and the PUPPI median and RMS of 22_PUMit, rho of 23_RecoJet, the factor of each level of
  24_JEC) is rebuilt by the script with the rules of the release and checked against what the job stored.
- A payload of the global tag that a chapter explains is written to a file in `out/` and read from there: the hadron
  calibration of 21_PFCand (`conddb dump` of `PFCalibrationRcd`), the jet energy corrections of 24_JEC
  (`JetCorrectorDBReader`, one text file per level).
- FWLite habits: keep the `Event` of `recoCommon` alive while its products are used (a product read from a temporary
  `Event` dangles); `recoCommon.tree_rows` returns dicts (`e['frac']`, not `e.frac`); source the environment
  (`cmsenv`) before a run script, which stops otherwise.
- Pages: 2-3 per step plus B1, B2, B4, B5 (four steps: 12-18); 19_PFCluster, 21_PFCand, 22_PUMit, 27_MET 10-13;
  24_JEC, 26_BReg, 28_MiniAOD, 29_NanoAOD 8-10 (24 is short: the corrections are a few functions).
- A file of one event says little about the size of a format: every branch or product pays a fixed cost that a file of
  many events shares (28_MiniAOD: an empty product takes 2.3 kB; 29_NanoAOD: 101 bytes per branch, and the tree
  `ParameterSets` is 2.2 MB of the 2.5 MB). Quote the bytes of the numbers of the event, or the size per object of the
  large products.
- NanoAOD from PyROOT: read the `UChar_t` singletons (`PV_npvs`) with `GetLeaf(b).GetValue(0)`; take the precision of
  a variable from the producers that the schedule runs (`process.schedule_()` and its tasks), not from
  `process.tasks_()`, which also holds `jetTable` (CHS, the name `Jet`, not run).

## A checkpoint chapter (Rule G): 12_L1T, 14_HLT, 20-25 pages

A stage that decides whether the event is kept, instead of changing its energy, is written step by step:

```latex
\chapter{\Ezero{} XX -- Name: ...}
\section{What this chapter is about}          % B1, with a diagram of the chain and a table of the steps at a glance
\section{From the previous chapter}            % B2
\section{Step 1: ...}                          % one section per major step, 2-3 pages each (titles start with "Step N:")
\section{Step 2: ...}
...
\section{Ledger and display}                   % B4: the energy the trigger sees step by step + the decision (what fired, by which margin)
\section{Open problems for Phase-2}            % B5
```

- Every step section has the same four parts: **What the step does** (the hardware or software in plain words, the
  module that emulates it), **The parameters** (where they are: python, global-tag payload), **The numbers of the event**
  (one sample, the mixed event: Rule H), and a display of the event *after* the step. Who made an object (the signal, the
  pileup, noise) is read from the truth in the file: the generator jets, the `TrackingParticle`s behind a muon.
  Chapter 12 is the model: `plugins/L1TCaloAnalyzer.cc`, `L1TMuonAnalyzer.cc`, `L1TGlobalAnalyzer.cc` (one analyzer per
  group of steps, one PDF each, the pages as PNG; shared layout in `plugins/L1TDisplay.h`). Chapter 14 does the same for
  the HLT with `plugins/HLTPathAnalyzer.cc` (steps 1 and 5), `HLTCaloAnalyzer.cc`, `HLTTrackAnalyzer.cc`, `HLTPFAnalyzer.cc`
  (`plugins/HLTDisplay.h`), and draws one path of the menu module by module (TikZ, from `menu_14_HLT.txt`).
- The pages have a text panel on the right: include them at full width (`width=0.93\textwidth`) when the panel matters,
  or crop the panel away for a side-by-side pair: `\includegraphics[width=0.49\textwidth,trim=0 0 475 0,clip]{...}`
  (the PNG is 1396 pixels wide, the panel is the right 34 %).
- `\FloatBarrier` before the sections where a figure must not drift into the next step.
- The ledger of B4 has two parts that never mix: energy seen (nothing is added to or removed from the recorded event)
  and the decision; what the readout after the decision drops is the ledger of chapter 13. Say which of the fired algorithms the signal objects satisfy on their own and which need an object
  the hard collision did not make: that is what the pileup changes in the decision.

## The .md companion (Rule C): exactly four sections

```markdown
# [E0] Chapter XX, Name: technical companion
## 1. The cmsDriver.py commands          % C1: the exact command(s) of run_<XX_YYY>.sh, every argument explained
## 2. The cmsRun on the python config    % C2: how to run, walk-through of the config parts, the content of the output ROOT file
## 3. The analyzer configs               % C3: the analyzer cmsRun commands, what each produces (pdf, log, root, png)
## 4. The tables                         % C4: every number the .tex quotes, in full (copied from out/, with the file name)
```

Every command must be copy-pastable from the `test/` directory of an initialized CMSSW_15_0_5 (`cmsenv`).
