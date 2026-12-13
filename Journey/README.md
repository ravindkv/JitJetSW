# JitJetSW/Journey: JitJet, Journey is the Jet

ONE bbbar event (Pythia8 `q qbar -> b bbar`, 13.6 TeV, tune CP5, pTHat > 100 GeV; run 1, lumi 1, event 1) and the
SAME event followed through every stage of the CMS simulation and reconstruction, one chapter per stage. The rules of
the book are `ConstitutionV1.txt`; the book is `doc/JitJetSW.tex` (`pdflatex JitJetSW.tex` twice in `doc/`), which inputs
the thirty chapters, `doc/chapter/chapter_<XX_YYY>.tex` (30, TTbar, follows a second event, an all-hadronic ttbar, through the same 29 stops in `test/TTbar/`); every chapter has a technical companion `doc/chapter/chapter_<XX_YYY>.md`
and a script `test/<XX_YYY>/run_<XX_YYY>.sh` that produces, in `test/<XX_YYY>/out/`, exactly the files the chapter
quotes. `doc/chapter/README.md` says how a chapter is written. The tag in front of every chapter title (Rule B0 of the
Constitution) says what the stage does to the energy of the event: [E+] adds, [E-] removes, [E+-] adds and removes,
[E++] / [E--] adds / removes much, [E0] neither (a reconstruction or a decision).

| chapter | energy | stage | script produces (in `test/<chapter>/out/`) |
|---|---|---|---|
| `01_ME` | [E+] | the matrix element (Pythia8 with showers, MPI, hadronisation, decays off) | `step1_GEN_01_ME.root`, GenPartAnalyzer page, ledger, `xsec_GEN_01_ME.log` (cross section from 1000 events) |
| `02_PS` | [E0] | + parton showers (ISR, FSR) | `step1_GEN_02_PS.root`, 2 pages (with the Delta R < 0.4 cones), ledger, `xsec_GEN_02_PS.root` (1000 events), `showerStats_02_PS.txt` |
| `03_MnM` | [E0] | matching and merging: empty for this LO 2 -> 2 event (a check and a link to the 02 output) | `mnm_03_MnM.log` |
| `04_MPI` | [E++] | + multiparton interactions and beam remnants | `step1_GEN_04_MPI.root`, 3 pages (with the Delta R < 0.4 cones and their underlying-event part, partons coloured by scattering), ledger |
| `05_Had` | [E0] | + hadronisation (Lund strings) | `step1_GEN_05_Had.root`, 4 pages (with the Delta R < 0.4 cones and a zoom on the B- cone), ledger |
| `06_Decay` | [E-] | + hadron decays: the full generator event | `step1_GEN_06_Decay.root`, 5 pages (with the Delta R < 0.4 cones, neutrinos not counted, and a zoom on each cone), ledger |
| `07_GenJet` | [E0] | anti-kT generator jets as a separate step (process GENJET) | `step2_GENJET_07_GenJet.root`, `genJetAnalyzer_07_GenJet_AK4/AK4NoNu/AK8.pdf` (one page each), ledger |
| `08_PU` | [E++] | pileup at generator level: 1000 minimum-bias collisions (GEN), one drawn; the draw of the 16 bunch crossings -12..3; the signal + its 64 in-time collisions re-clustered | `step1_GEN_MinBias_08_PU.root`, `genstats_08_PU.txt`, `draw_08_PU.txt`, `genJetAnalyzer_08_PU.pdf`, ledger |
| `09_G4` | [E--] | detector chapter (Rule J, 9 pages): the hand-over to Geant4 alone (the detector edges, the hand-over cuts, the decays Pythia made), for the signal and all 1000 library collisions (ledger: the 64 in-time ones of bx -12..3); the transport-only SIM file is the input of 10_SIM | `step2_G4_signal_09_G4.root`, `step2_G4_pileup_09_G4.root`, SimAnalyzer pages, `ledger_09_G4.txt` (g4Ledger.py), `extras_09_G4.txt` (g4Extras_09_G4.py, FWLite) |
| `10_SIM` | [E--] | detector chapter (Rule J, 18 pages): full Geant4 physics switched on stage by stage (B, decays, EM, hadronic); the signal, the library and the mixing at SimHit level, station by station | `step2_SIM_{B,B_Decay,B_Decay_EM,signal,pileup}_10_SIM.root`, SimAnalyzer and SimHitAnalyzer pages (`signal/`, `pileup/`, `mixed/`), `step3_MIX_10_SIM.root` (the playback record of the mixing), ledger, `extras_10_SIM.txt` (simExtras_10_SIM.py, FWLite) |
| `11_DIGI` | [E+-] | detector chapter (Rule J, 17 pages): digitisation up to the front-ends (`frontEnd` of `python/digiReadout_cff.py`): the signal alone, one collision alone, the signal with PU = 60 in bx -12..3 (the last chapter with signal and pileup apart); every calorimeter channel unsuppressed, the pixels and strips suppressed before the accept | `step3_DIGI_{signal,pileup,mixed}_11_DIGI.root`, DigiAnalyzer pages, `thresholds_11_DIGI.txt`, ledger, `counts_11_DIGI.txt`, `examples_11_DIGI.txt` (digiExamples_11_DIGI.py, FWLite) |
| `12_L1T` | [E0] | checkpoint (Rule G, 22 pages): the Level-1 trigger of 2025 in six steps (calorimeter trigger primitives, made here by `triggerPrimitives` of `python/digiReadout_cff.py`; Layer-1, Layer-2, muon track finders, uGMT, uGT), for the mixed event only (the signal with its pileup) | `step4_L1_12_L1T.root`, L1TCaloAnalyzer / L1TMuonAnalyzer / L1TGlobalAnalyzer / TrigPrimAnalyzer pages, `trigprim_12_L1T.txt`, `thresholds_12_L1T.txt`, `settings_12_L1T.txt`, `truth_12_L1T.txt`, ledger |
| `13_FED` | [E-] | detector chapter (Rule J, 11 pages): the readout after the Level-1 accept (`readout` of `python/digiReadout_cff.py`: ECAL selective readout, preshower and HCAL zero suppression), DIGI2RAW (the raw event, 678 FEDs) and the round trip through the unpackers, for the mixed event only | `step5_RAW_13_FED.root`, `unpack_13_FED.root`, DigiAnalyzer pages (`calo=readout`), `readout_13_FED.txt`, `raw_13_FED.txt`, `thresholds_13_FED.txt`, ledger |
| `14_HLT` | [E0] | checkpoint (Rule G): the High Level Trigger on the raw event of chapter 13 (the 2025 menu of the release, `HLT:@relval2025` = `2025v10`, its seeds checked against the L1 menu of chapter 12 by `python/hltL1Menu_cff.py`) in five steps (raw event and L1 seed, calorimeter jets, tracking and vertices, particle flow and PF jets, the decision of the paths), for the mixed event only | `step6_HLT_14_HLT.root`, HLTPathAnalyzer / HLTCaloAnalyzer / HLTTrackAnalyzer / HLTPFAnalyzer pages, `menu_14_HLT.txt`, ledger |
| `15_CaloHit` | [E-] | detector chapter (Rule J, 12 pages): runs the offline reconstruction of the book, ONE job (`step7`, `-s RAW2DIGI,L1Reco,RECO,RECOSIM`, what the event content drops kept by `keepReco` of `python/recoKeep_cff.py`), and explains its first part: the calorimeters unpacked, the ECAL multifit (the out-of-time pileup subtracted), the ECAL to GeV, MAHI, HF and HO, offline against HLT | `step7_RECO_15_CaloHit.root` (read by 16-24), `dump_15_CaloHit.root` (RecoDump: the cells and their constants), `hits_15_CaloHit.txt`, `params_15_CaloHit.txt`, `calo_15_CaloHit.pdf` (pages `ecalfit`, `mahi`, `bjet`, `bbarjet`, `etaphi`), ledger |
| `16_Track` | [E0] | reconstruction chapter (Rule L1, 12 pages): the offline tracking in four steps (clusters and hits, one iteration from seed to track, the iterations and `generalTracks`, the tracks of our jets and their TrackingParticles); no job of its own | `dump_16_Track.root` (RecoDump: clusters, tracks and their truth), `tracks_16_Track.txt`, `params_16_Track.txt`, `track_16_Track.pdf` (pages `clusters`, `iterations`, `followed`, `bjet`, `etaphi`), ledger |
| `17_Vertex` | [E0] | reconstruction chapter (Rule L1, 11 pages): the beam spot, the tracks clustered in z, the vertex fit, the leading vertex and the tracks it owns (a small job, `vertexAssoc_17_Vertex_cfg.py`, for the track-vertex association) | `dump_17_Vertex.root`, `assoc_17_Vertex.root`, `vertices_17_Vertex.txt`, `params_17_Vertex.txt`, `vertex_17_Vertex.pdf` (pages `beamspot`, `zview`, `zoom`, `match`, `resolution`), ledger |
| `18_Lepton` | [E0] | reconstruction chapter (Rule L1, 11 pages): the muons (segments, standalone, global and tracker muons) and the electron candidates (superclusters, seeds, GSF tracks, conversions), compared with the TrackingParticles and the Geant4 record of the signal | `dump_18_Lepton.root`, `leptons_18_Lepton.txt`, `params_18_Lepton.txt`, `lepton_18_Lepton.pdf` (pages `muon`, `brem`, `ecal`), ledger |
| `19_PFCluster` | [E+-] | reconstruction chapter in subsections (Rule L2, 13 pages): the PF rec-hits (a threshold per cell), seeds and topological clusters (rebuilt and checked), the sharing between showers, the ECAL cluster corrections, the HCAL depths, HF, HO and preshower | `pfclusters_19_PFCluster.txt`, `params_19_PFCluster.txt`, `pf_19_PFCluster.pdf` (pages `threshold`, `ecal`, `hcal`, `ecalcorr`, `hf`, `etaphi`), ledger |
| `20_PFBlock` | [E0] | reconstruction chapter (Rule L1, 12 pages): the elements of particle flow (tracks extrapolated to the calorimeters, clusters, the HF), the links between them, and the blocks (union-find), with the block of each of our jets (a small job, `pfTracks_20_PFBlock_cfg.py`, for the trajectory points the RECO file does not keep) | `pftrack_20_PFBlock.root`, `pfblocks_20_PFBlock.txt`, `params_20_PFBlock.txt`, `block_20_PFBlock.pdf` (pages `elements`, `links`, `blocks`, `hf`, `sizes`, `etaphi`), ledger |
| `21_PFCand` | [E+-] | reconstruction chapter in subsections (Rule L2, 13 pages): the particle-flow algorithm on the blocks: muons and electrons first, charged hadrons (the track replaces the calorimeter), the calibration of the hadron energy (the payload of `PFCalibrationRcd`, `conddb` dump), photons and neutral hadrons from the excess, the HF candidates | `pfcalib_21_PFCand.xml`, `calibfunc_21_PFCand.txt`, `pfcands_21_PFCand.txt`, `balance_21_PFCand.txt`, `params_21_PFCand.txt`, `cand_21_PFCand.pdf` (pages `types`, `bjet`, `balance`, `calib`, `hf`, `etaphi`), ledger |
| `22_PUMit` | [E--] | reconstruction chapter in subsections (Rule L2, 12 pages): the pileup in our jets by truth, charged-hadron subtraction (CHS, redone and checked), PUPPI (classes, the alpha, the median and RMS redone, the weights recomputed), CHS and PUPPI side by side (a small job, `pumit_22_PUMit_cfg.py`, for CHS and PUPPI with the PUPPI diagnostics) | `pumit_22_PUMit.root`, `pumit_22_PUMit.txt`, `cands_22_PUMit.txt`, `params_22_PUMit.txt`, `pu_22_PUMit.pdf` (pages `zview`, `chs`, `alpha`, `weights`, `hf`, `etaphi`), ledger |
| `23_RecoJet` | [E0] | reconstruction chapter (Rule L1, 11 pages): anti-kT R = 0.4 on the PF, CHS and PUPPI candidates, the jet areas and rho (redone), the calorimeter, track and AK8 jets, our two jets against their generator jets (a small job, `jets_23_RecoJet_cfg.py`, for the AK4 jets with `jetPtMin = 0`) | `jets_23_RecoJet.root`, `recojets_23_RecoJet.txt`, `jets_23_RecoJet.txt`, `params_23_RecoJet.txt`, `jet_23_RecoJet.pdf` (pages `bjet`, `ptmin`, `rho`, `calo`, `response`, `etaphi`), ledger |
| `24_JEC` | [E+-] | reconstruction chapter in subsections (Rule L2, 9 pages): runs the PAT (MiniAOD) job of the book (`step8`, `-s PAT`, the input of 25-29) and explains the jet energy corrections of the global tag: the payloads (`JetCorrectorDBReader`, a small job), L1FastJet (the pileup offset of the CHS jets), L2Relative and L3Absolute, the PUPPI jets | `step8_MINIAOD_24_JEC.root`, `jec_24_JEC_<level>_<label>.txt`, `gt_24_JEC.txt`, `jec_24_JEC.txt`, `jets_24_JEC.txt`, `params_24_JEC.txt`, `jec_24_JEC.pdf` (pages `l1`, `l2pt`, `l2eta`, `steps`, `jets`), ledger |
| `25_BTag` | [E0] | reconstruction chapter (Rule L1, 13 pages): the tracks that miss the vertex (impact parameters and their significance), the secondary vertices, the networks DeepJet, ParticleNet and UParT, and the decision on our two jets against their hadron flavour (a small job, `btagInfos_25_BTag_cfg.py`, for the tag infos the MiniAOD does not keep) | `btagInfos_25_BTag.root`, `btag_25_BTag.txt`, `tracks_25_BTag.txt`, `params_25_BTag.txt`, `btag_25_BTag.pdf` (pages `xy`, `rz`, `scores`, `discr`, `etaphi`), ledger |
| `26_BReg` | [E+] | reconstruction chapter in subsections (Rule L2, 10 pages): what our b jet is missing (the neutrino of the B, its electron), the regressions of UParT and ParticleNet (visible and with the neutrino), the numbers of our two jets | `jets_26_BReg.txt`, `breg_26_BReg.txt`, `params_26_BReg.txt`, `breg_26_BReg.pdf` (pages `miss`, `reg`, `num`, `event`), ledger |
| `27_MET` | [E+-] | reconstruction chapter in subsections (Rule L2, 10 pages): the true MET (the neutrino of the B), raw PF MET and its groups, PUPPI MET, Type-1 (by hand from the PAT jets), the MET filters with the two ECAL crystals that fail the laser filter (a small job, `laser_27_MET_cfg.py`, the filter in debug mode) | `laser_27_MET.log`, `met_27_MET.txt`, `vectors_27_MET.txt`, `params_27_MET.txt`, `met_27_MET.pdf` (pages `raw`, `puppi`, `type1`, `filters`, `event`), ledger |
| `28_MiniAOD` | [E-] | reconstruction chapter in subsections (Rule L2, 8 pages): what the PAT job of 24 keeps: the event content (RECOSIM against MINIAODSIM, by kind of object, `edmEventSize`), the packed PF candidates (one for one, the rounding, the track details, the PUPPI weights), the slimmed jets, MET and the pruned and packed generator particles | `size_reco_28_MiniAOD.txt`, `size_mini_28_MiniAOD.txt`, `mini_28_MiniAOD.txt`, `vectors_28_MiniAOD.txt`, `params_28_MiniAOD.txt`, `mini_28_MiniAOD.pdf` (pages `content`, `packed`, `slim`, `event`), ledger |
| `29_NanoAOD` | [E-] | reconstruction chapter in subsections (Rule L2, 8 pages): runs the NANO job of the book (`step9`, `-s NANO`, NANOAODSIM, the format an analysis reads) on the MiniAOD of 24: the flat tables, the precision of every float (against a twin at full precision, `fullPrecision_29_NanoAOD_cfg.py`), our event in NanoAOD | `step9_NANO_29_NanoAOD.root`, `step9_NANOfull_29_NanoAOD.root`, `size_29_NanoAOD.md`, `doc_29_NanoAOD.md`, `nano_29_NanoAOD.txt`, `vectors_29_NanoAOD.txt`, `params_29_NanoAOD.txt`, `nano_29_NanoAOD.pdf` (pages `tables`, `precision`, `event`), ledger |

    cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test
    ./runAll.sh                       # the whole journey in order (chapter 10 is the longest, about 40 minutes, most of it the pileup library)
    ./01_ME/run_01_ME.sh              # one chapter (its input chapter must have been run)
    FROM=09_G4 ./runAll.sh            # from a chapter on
    RUN=0 ./10_SIM/run_10_SIM.sh      # only write the cmsDriver configurations

The output of every chapter is the input of the next (Rule E): 01-06 regenerate the same event with one more Pythia8
step on (same fragment, same seeds, so the hard process is identical; MPI, hadronisation and decays leave the earlier
steps untouched), 07 clusters the jets of the 06 file, 08 generates the library and overlays its in-time collisions on
the 07 file (the 64 collisions that the MixingModule draws into bunch crossing 0 when it mixes the 16 crossings -12..3
of the Run-3 scenarios of the release: `SKIP=746`, `NPU=64` for 08-14 in `jitjet_common.sh`, made and checked by the draw
job of 08, `common/pileupDraw_cfg.py`, and again by the mixing of 10; 10-14 since 21 November 2026, before bx -1..1),
09 runs the transport-only Geant4 (process `SIM`) on the 07 file and on the library, 10 runs the full
Geant4 as process `SIMFULL` on the 09 files (the transport-only products are dropped) and the MixingModule without
digitisers on the 16 bunch crossings -12..3 (`python/mixOnly_cff.py`, which also writes the playback record of the
draw), 11 runs the DIGI step three
times on the 10 files, the mixed one replaying the draw of 10 (`process.mix.playback = True`), 12 the Level-1 trigger on
the mixed file of 11, 13 the readout after its accept and DIGI2RAW on the file of 12, 14 the HLT on the raw event of 13,
15 the offline reconstruction, one job, on the file of 14; 16-23 each explain a part of that job and analyse its output
with FWLite (Rule L of the Constitution), with a small job of their own only where the RECO file does not keep a product
or a check needs one (17 the track-vertex association, 20 the extrapolated tracks, 22 CHS and PUPPI with the PUPPI
diagnostics, 23 the AK4 jets without threshold); 24 runs the PAT (MiniAOD) job on the file of 15, the input of 25-29. The common machinery is in
`test/common/`: `jitjet_common.sh` (sourced by every script: environment check, plugin build, `run_driver`,
`run_cmsrun`, `pdf_pages_png`, `gen_stage`), the analyzer configurations and the ledger scripts
(`genLedger.py`, `g4Ledger.py`, `simLedger.py`, `digiLedger.py`, `digiThresholds.py`, `minBiasGenStats.py`), and for
the reconstruction chapters `recoDump_cfg.py` (the job of `RecoDump`), `recoCommon.py` (the event, the generator jets of
the signal, the cells), `recoDisplay.py` (the pages), `recoTruth.py` (the Geant4 families of the signal), `recoParams.py`
(the effective parameters of the modules of the RECO job).
Earlier layouts (the stage directories `GEN/`, `SIM/`, `PU_2024/`, the Phase-2 runs, the old run scripts and the
first pileup chapters) are parked, untouched, in `test/tmp/` and `doc/tmp/`.

## The analyzers (plugins/)

All analyzers draw with ROOT into a multi-page PDF (one PDF per job; ROOT keeps one PDF open) and print their numbers
to stdout; the book includes the PDFs of chapters 01-08 directly, chapters 09-24 render the pages to PNG for the book
(`PNG=1`), always from the PDF with `pdftoppm -cropbox`: the scripts with `pdf_pages_png`, the analyzers with
`savePNG` (`plugins/PdfPng.h`, the PNG named after the page, 72 dpi like ROOT's), never with ROOT's own PNG, which
paints every marker again (Constitution, Rule K); all keep the logs.

- **GenPartAnalyzer** (`test/common/genPartAnalyzer_cfg.py`): the genParticles of a GEN file as markers in the (eta, phi)
  plane, one page per generation stage that exists in the record (1 hard process, 2 parton shower, 3 MPI and beam
  remnants, 4 hadronisation, 5 hadron decays; `maxStage`), the hard-process b and bbar followed through the stages
  (red / blue), with pT, eta, phi of the b and bbar systems, their net and scalar pT sums. Options: `maxStage`,
  `pdfFile`, `sampleLabel`, `eventsToProcess`, `etaMax`, `labelPtMin`, `printParticles`.
- **GenJetAnalyzer** (`test/common/genJetAnalyzer_cfg.py`): per jet collection a page with every jet as a circle of
  radius R, its constituents in the jet colour, the unclustered status 1 particles in grey, the b / bbar jets matched
  to the quarks, the response, the net and the dijet mass; R, algorithm and threshold are read from the provenance.
  With `signalCollisionId` (chapter 08, `test/common/genJetPileup_cfg.py` + `python/genJetPileup_cff.py`: the
  MixingModule on the HepMC record only, `GenParticleProducer` with `useCrossingFrame`) the pileup particles are
  triangles and every jet gets its pileup pT share.
- **SimAnalyzer** (`test/common/simAnalyzer_cfg.py`): five pages per event after the generator pages: the primaries
  handed to Geant4 (and the status 1 particles without SimTrack: |eta| > 5.5, p < 40 MeV, neutrinos), the primaries at
  the tracker / calorimeter boundary, the secondaries by creator process, the tracker and muon PSimHits, the
  calorimeter PCaloHits per cell; b and bbar systems followed. Options: `simStage`, `genStages`, `maxPage`,
  `eventsToProcess`, `globalTag`, `era`, `geometry`.
- **SimHitAnalyzer** (`test/common/simHitAnalyzer_cfg.py`, `python/simHitAnalyzer_cff.py`): one event station by
  station (TRK, ECAL, HCAL, MUON, ALL; HGCAL for Phase-2) in three views (r-z, x-y, eta-phi; ALL also `rzUpDown`, r-z
  with r signed by the half of the detector, |r| < 300 cm) with the detector elements in grey and the hits coloured by
  the kind of the primary they descend from, the leading primary of every kind labelled. The page header is one line,
  the hits grouped by detector with the subdetectors in brackets (K / M rounded); the exact counts, the energies per
  subdetector and the followed primaries are in the log. In CrossingFrame mode (`addSimHitAnalyzer`,
  `mixOnly_cff.mixOnly`) it runs inside the mixing job and draws the pileup hits underneath, coloured by bunch crossing
  (early, in-time, late); a station with more than `binPileupAbove` (100 000) pileup hits and cells draws them binned
  (Constitution, Rule K1: nested boxes per bin, area ~ log N, split by class); the log lists every mixed collision.
  Options: `outputDir`, `prefix`, `stations`, `eventsToProcess`, `highlight`, `highlightPtMin`, `printHits`, `savePNG`.
- **DigiAnalyzer** (`test/common/digiAnalyzer_cfg.py`): the digis of one event of a GEN-SIM-DIGI file on an eta-phi
  and an r-z page: pixel and strip digis at the position of the pixel / strip, attributed through the DigiSimLinks to
  the signal, in-time pileup, early or late pileup or to nothing (noise); EB / EE / ES, HB / HE (QIE11), HF (QIE10) and
  HO data frames sized by their amplitude above pedestal (ADC counts), those of every channel (`calo=unsuppressed`,
  chapter 11) or those the readout keeps (`calo=readout`, chapter 13); DT, CSC, RPC and GEM digis with their own
  links; the signal ak4GenJets as circles. The log has the counts per subdetector and origin, the calorimeter frames at
  or above the cut and their summed amplitudes. Options: `calo`, `eventsToProcess`, `pdfFile`, `pngPrefix`, `sampleLabel`, `jetPtMin`, `ecalMinAmp`, `hcalMinAmp`,
  `hcalSignalTS` (-1: the sample of interest of the frame), `hcalNSumTS`, `maxDrawn` (thinning for the drawing only).
- **TrigPrimAnalyzer** (`test/common/trigPrimAnalyzer_cfg.py`): the calorimeter trigger primitives of one event of a
  file with them (`simEcalTriggerPrimitiveDigis`, `simHcalTriggerPrimitiveDigis`, step 1 of chapter 12, made in the
  L1 job) on the trigger-tower grid, the towers around the generator jets one by one, the transverse energy deposited
  per ECAL tower (PCaloHits of the signal) against the primitive, the sum per bunch crossing of the primitive digi, and
  the ECAL trigger-tower flags (against the selective-readout flags they drive, on a file in which the readout of
  chapter 13 has run). `test/common/trigPrimLedger.py` makes
  the table (`trigprim_12_L1T.txt`).
- **HLTPathAnalyzer, HLTCaloAnalyzer, HLTTrackAnalyzer, HLTPFAnalyzer** (`test/common/hltAnalyzer_cfg.py`, shared page in
  `plugins/HLTDisplay.h` on top of `L1TDisplay.h`): the High Level Trigger of one event of a RAW + HLT file (chapter 14).
  HLTPathAnalyzer reads the menu from the file (`HLTConfigProvider`) and prints, for every path, whether it accepted the
  event, its L1 seed and the module that stopped it, the datasets and streams, the objects of every filter
  (`hltTriggerSummaryAOD`) and the raw-data size per subsystem; pages: the unpacked L1 objects and the seed objects, the
  ladders of the jet paths, the objects of the accepted paths. HLTCaloAnalyzer: rec-hits, calorimeter towers on the
  trigger-tower grid, AK4 calo jets with their corrections recomputed level by level from the global tag
  (`FactorizedJetCorrector`, payload `AK4CaloHLT`), the towers around the two signal jets. HLTTrackAnalyzer: clusters,
  pixel and full tracks, pixel, kept and PF vertices compared with the simulated collisions (`addPileupInfo`,
  `genParticles:xyz0`). HLTPFAnalyzer: the PF candidates by kind, the AK4 PF jets with their composition and their
  corrections (payload `AK4PFHLT`, binned in eta and phi), the two signal jets constituent by constituent.
  `test/common/hltMenu.py` dumps the menu as configured, `hltLedger.py` writes the ledger.
- **RecoDump** (`test/common/recoDump_cfg.py`): what the reconstruction chapters 15-19 need from the event setup,
  written as flat trees for their FWLite scripts: the position and the constants of every calorimeter channel with a
  rec-hit (for the ECAL the ADC-to-GeV, intercalibration, laser, pedestal, pulse shape and the PF threshold; for the
  HCAL the response, gain, pedestal and the PF noise and seed thresholds of `HcalPFCuts`), the tracker clusters and the
  hits of the tracks with their TrackingParticles (`doTracker`, `doTracks`), the muon segments and hits (`doMuons`).
- **JourneyTransportPhysics**: a Geant4 physics list with all particles and no process, so that only the
  transportation acts (chapters 09 and 10). A physics list built outside the release cannot be mixed with the
  simulation "biglib" (its own static Geant4), so those cmsRun jobs run with the biglib directories removed from
  `LD_LIBRARY_PATH` (`sim_ld_library_path` in `jitjet_common.sh`).
- **GenJourney, SimJourney, DigiJourney, L1Journey, TriggerJourney, LocalRecoJourney, RecoJourney, PatJourney,
  FlatTableJourney** (`python/jitJet_cff.py`, `customiseJitJet(process, level, maxElements, maxSub, g4Threshold)`):
  per-event text dumps of every object of every step GEN -> SIM -> DIGI -> L1 -> HLT -> RECO -> PAT -> NANO with the
  keys that link them (genParticles index and HepMC barcode, SimTrack trackId and gen link, DigiSimLink channel ->
  simTrackId, TrackingParticles, L1 / HLT objects with their gen match, RECO tracks / PF candidates / jets, PAT and
  NANO tables). Add it to any `step*_cfg.py` with `--customise_commands "from JitJetSW.Journey.jitJet_cff import
  customiseJitJet; process = customiseJitJet(process, level=1)"`; `scripts/dumpNanoTree.py` prints a NanoAOD tree.
  The step is detected from the process name. `EventContentAnalyzer` with `verbose=True` crashes in CMSSW_15_0_5 and
  is not used.

## Phase-2 (HL-LHC)

The CMS chapters 08-15 run with the 2025 settings of the release (`auto:phase1_2025_realistic`, `Run3_2025`, and in
14_HLT the 2025 menu `HLT:@relval2025`; Rule I of the Constitution), 16-23 analyse the 2025 RECO job of 15 and 24 runs the 2025 PAT job; the generator chapters 01-07 keep 2024 (at
generator level the two are the same). The year of a chapter is `YEAR` in `test/common/jitjet_common.sh`. In this
release the 2025 global tag has the geometry, the field map and the simulated beam spot of 2024, so 08-10 are identical
with either year; the two years part at the digitisation (11-14 say in a "What the year changed" paragraph how).
Every chapter ends with the open problems of its stage for Phase-2, dug out of the release CMSSW_15_0_5 itself
(`$CMSSW_RELEASE_BASE/src`, its externals and the global tags it names), not out of the development branch, which changes
every week. The earlier Phase-2 runs (D110 geometry, `Phase2C17I13M9`, 14 TeV, PU 10 in bx -1..1, with the
HGCAL station of SimHitAnalyzer) and their scripts are kept in `test/tmp/` (`runCMSDrivers_mcPhase2_BBbar_SIM.sh`,
`runPileup_mcPhase2_BBbar.sh`, `runSimHitAnalyzer_mcPhase2_BBbar.sh`, `GEN_Phase2/`, `SIM_Phase2/`, `PU_Phase2/`)
and `doc/tmp/` (`Gen4Phase2.md`, `pu/Phase2/`, `sim/At*.md`); the chapter scripts take the scenario from
`YEAR` (or `CONDITIONS`, `ERA`), `GEOMETRY`, `BEAMSPOT`, `COMENERGY` (change all together).
