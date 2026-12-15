# [E0] Chapter 20, PFBlock: technical companion

The technical companion of `doc/chapter/chapter_20_PFBlock.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the files the chapter reads and writes, and every number the chapter quotes with its source. All
commands are run from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd
JitJetSW/Journey/test`, `$J` is `$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under
`$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch), written `R=$CMSSW_RELEASE_BASE/src` below,
with `P=$R/RecoParticleFlow`.

What is new here and explained here: the elements of particle flow and their importers, the tracks extrapolated to
the calorimeters (`pfTrack`, the trajectory points), the resolution test of the tracks, the link algorithms (the
KD-trees, the test of a track against the cells of a cluster, the enlargements, the HF EM-HAD pairs, the distances
that chapter 21 reads) and the blocks (union-find, `linkData`). Explained elsewhere and only pointed to: the
reconstruction job and its `cmsDriver.py` command: `chapter_15_CaloHit.md`; the tracks and their iterations:
`chapter_16_Track.md`; the vertices and the truth dump of the tracks: `chapter_17_Vertex.md`; the GSF tracks,
superclusters, conversions and muons: `chapter_18_Lepton.md`; the PF rec-hits and clusters, seeds and topological
clusters: `chapter_19_PFCluster.md`.

History of the outputs: the files of `test/20_PFBlock/out/` were made on 12 December 2026 and are unchanged by the V2
rewrite (13 December 2026); the V1 version of this chapter (a ledger section and an "Open problems for Phase-2"
section) is in the git history, and what moved where is listed at the end. The 2025 against Phase-2 comparison of the
red boxes was redone without `cmsDriver.py`: both configurations were built in python (see "The Phase-2 comparison"
under Step 1).

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>(the RECO job of chapter 15)"] --> job
  job["20_PFBlock/pfTracks_20_PFBlock_cfg.py<br/>pfTrack20 = pfTrack.clone(...::RECO)<br/>PFTrackProducer, RecoParticleFlow/PFTracking"] --> pft["pftrack_20_PFBlock.root<br/>vector&lt;reco::PFRecTrack&gt; pfTrack20"]
  cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> part["params_20_PFBlock.txt"]
  reco --> num["20_PFBlock/pfBlocks_20_PFBlock.py<br/>(FWLite, common/recoCommon.py)"]
  pft --> num
  truth["17_Vertex/out/dump_17_Vertex.root<br/>(tree trk: the truth of each track)"] --> num
  num --> txt["pfblocks_20_PFBlock.txt<br/>ledger_20_PFBlock.txt"]
  reco --> pages["20_PFBlock/blockPages_20_PFBlock.py<br/>(common/recoDisplay.py)"]
  pft --> pages
  cells["15_CaloHit/out/dump_15_CaloHit.root<br/>(tree cells: crystal and cell positions)"] --> pages
  pages --> pdf["block_20_PFBlock.pdf<br/>block_20_PFBlock_{elements,links,blocks,hf,sizes,etaphi}_run1_event1.png"]
  reco --> next["chapter 21 (PFCand): particleFlowBlock"]
```

No job of its own for the blocks: the offline reconstruction is one `cmsRun` job, run in chapter 15, and
`particleFlowBlock` is in its output. One small job (Step 1) makes again the tracks extrapolated to the calorimeters,
which the RECO file does not keep; the rest reads the products with FWLite.

### How to run

    ./20_PFBlock/run_20_PFBlock.sh

`run_20_PFBlock.sh` takes `PU`, `BUNCHES`, `PTHATMIN`, `EVENT=1:1:1` from `common/jitjet_common.sh`; the common
switches `RUN=0` (only print the inputs) and `ANALYZE=0` (skip the analysis). Its inputs come through `jitjet_prev`:
`15_CaloHit/out/step7_RECO_15_CaloHit.root`, `15_CaloHit/out/dump_15_CaloHit.root` (the cells) and
`17_Vertex/out/dump_17_Vertex.root` (the truth of the tracks). It runs, in `20_PFBlock/out/`:

    cmsRun 20_PFBlock/pfTracks_20_PFBlock_cfg.py inputFiles=file:<RECO file> outputFile=pftrack_20_PFBlock.root \
      eventsToProcess=1:1:1 > pftrack_20_PFBlock.log 2>&1
    python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py particleFlowBlock pfTrack pfTrackElec \
      pfConversions pfDisplacedTrackerVertex > params_20_PFBlock.txt
    python3 20_PFBlock/pfBlocks_20_PFBlock.py <RECO file> pftrack_20_PFBlock.root ledger_20_PFBlock.txt \
      <dump_17_Vertex.root> > pfblocks_20_PFBlock.txt
    python3 20_PFBlock/blockPages_20_PFBlock.py <RECO file> pftrack_20_PFBlock.root <dump_15_CaloHit.root> \
      block_20_PFBlock.pdf "<label>" > block_20_PFBlock.log

### The scripts

- `20_PFBlock/pfTracks_20_PFBlock_cfg.py`: the small job (Step 1).
- `common/recoParams.py`: the effective parameters (after the era modifiers) of the modules named, from the python
  configuration of the RECO job.
- `20_PFBlock/pfBlocks_20_PFBlock.py` (FWLite, `common/recoCommon.py`); its function `load(reco, pftrack)` is shared
  with the pages and with the scripts below. It returns `B` with `B.blocks` (`particleFlowBlock`), `B.elems` (every
  element: `kind`, `block`, `index`, `e` = the corrected energy for the ECAL clusters, |p| for the tracks, nothing for
  the brems; `eta`, `phi` = the trajectory point at `ECALShowerMax` of the `pfTrack20` track with the same key for the
  tracks, else the ECAL entrance the element carries, `eta()`, `phi()` for the clusters; `veta`, `vphi` = the direction
  at the vertex; `flags`; `pf` = the `pfTrack20` track), `B.byblock[ib][i]`, `B.pairs` (`(ib, i, j, dist)` for every
  linked pair, `PFBlock::dist(i, j, linkData())`), `B.linked[(ib, i)][kind]` (the linked elements of a kind, with their
  distances). Its output: section 1 the elements, section 2 the links and the worked example, section 3 the blocks and
  the blocks of the two jets, section 4 the truth of the tracks; and the ledger file.
- `20_PFBlock/blockPages_20_PFBlock.py` (`common/recoDisplay.py`): the pages (Step 3, "Our analysis code"); the crystals
  and cells of the clusters (`hitsAndFractions()`) at the positions of the cell dump of chapter 15
  (`PFRecHit::position()` needs the geometry, which FWLite does not have).

## Step 1: the elements

```mermaid
flowchart LR
  gt["generalTracks (ch. 16)"] --> pft["pfTrack<br/>PFTrackProducer<br/>RecoParticleFlow/PFTracking"]
  gsf["electronGsfTracks (ch. 18)"] --> pfe["pfTrackElec<br/>PFElecTkProducer<br/>RecoParticleFlow/PFTracking"]
  conv["generalTracks, conversions"] --> pfc["pfConversions<br/>PFConversionProducer"]
  disp["particleFlowDisplacedVertex"] --> pfd["pfDisplacedTrackerVertex<br/>PFDisplacedTrackerVertexProducer"]
  pfe --> i1["GSFTrackImporter, ConvBremTrackImporter"]
  sc["particleFlowSuperClusterECAL (ch. 18)"] --> i2["SuperClusterImporter"]
  pfc --> i3["ConversionTrackImporter"]
  pfd --> i4["NuclearInteractionTrackImporter"]
  pft --> i5["GeneralTracksImporter<br/>PFTrackAlgoTools::goodPtResolution"]
  mu["muons1stStep (ch. 18)"] --> i5
  ecal["particleFlowClusterECAL (ch. 19)"] --> i6["ECALClusterImporter"]
  clu["particleFlowClusterHCAL, HO, HF, PS,<br/>particleFlowBadHcalPseudoCluster (ch. 19)"] --> i7["GenericClusterImporter x 5"]
  i1 & i2 & i3 & i4 & i5 & i6 & i7 --> blk["particleFlowBlock: the elements<br/>PFBlockProducer<br/>RecoParticleFlow/PFProducer/plugins/importers"]
  blk --> step2["Step 2"]
  gt -.-> job["pfTrack20 (pfTracks_20_PFBlock_cfg.py):<br/>pfTrack again, for the analysis"]
```

### The commands

#### The small job: why and how

The block elements of the RECO file keep the track and its point at the ECAL entrance, not the other trajectory points
(`ECALShowerMax`, `HCALEntrance`, `HCALExit`) where the links are tested; `pfTrack` (`vector<reco::PFRecTrack>`) is
not in the event content (`edmDumpEventContent 15_CaloHit/out/step7_RECO_15_CaloHit.root | grep -i pf` lists
`particleFlowBlock` and `particleFlowDisplacedVertex`, no `PFRecTrack`). `pfTracks_20_PFBlock_cfg.py` (process `PF20`,
era `Run3_2025`, global tag `auto:phase1_2025_realistic`, `Reconstruction_cff` for the module and its propagators) runs
`pfTrack20 = pfTrack.clone(TkColList=['generalTracks::RECO'], GsfTrackModuleLabel='electronGsfTracks::RECO',
MuColl='muons1stStep::RECO', PrimaryVertexLabel='offlinePrimaryVertices::RECO')` and keeps `*_*_*_PF20`.
`PFTrackProducer` draws no random number, so its output is that of the RECO job:

    cd 20_PFBlock/out
    cmsRun ../pfTracks_20_PFBlock_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
      outputFile=pftrack_20_PFBlock.root eventsToProcess=1:1:1 > pftrack_20_PFBlock.log 2>&1
    cd ../..

It gives 1696 `PFRecTrack`s (the tracks of high purity, `UseQuality = True`, `TrackQuality = highPurity`,
`params_20_PFBlock.txt` lines 188-200); `pfBlocks_20_PFBlock.py` matches them to the TRACK elements by the key of the
track and checks that the ECAL entrance agrees (largest difference 1.48e-05 cm). The two conversion legs of the block
that are not of high purity are not among them (they come from `pfConversions`). The log has no warning.

#### The parameters and the release

    grep -n "importerName\|DPtOverPtCuts\|NHitCuts\|trackQuality\|muonMaxDPtOPt\|minSuperClusterPt\|maximumHoverE\|minPTforBypass" \
      20_PFBlock/out/params_20_PFBlock.txt
    sed -n 6,43p   $P/PFTracking/src/PFTrackAlgoTools.cc     # dPtCut: the index of each iteration; default -> cuts.at(5)
    sed -n 46,84p  $P/PFTracking/src/PFTrackAlgoTools.cc     # nHitCut: the same map
    sed -n 86,115p $P/PFTracking/src/PFTrackAlgoTools.cc     # errorScale: default 1E9 (line 113)
    sed -n 236,273p $P/PFTracking/src/PFTrackAlgoTools.cc    # goodPtResolution: sigmaHad line 251, the cut line 262
    grep -c displacedRegionalStep $P/PFTracking/src/PFTrackAlgoTools.cc     # 0
    sed -n 101p $R/DataFormats/TrackReco/interface/TrackBase.h; sed -n 117p $R/DataFormats/TrackReco/interface/TrackBase.h
    sed -n 1959,1976p $P/PFProducer/src/PFAlgo.cc            # blowError = errorScale(...), "to reject those tracks first"
    sed -n 160,182p $P/PFProducer/plugins/importers/GeneralTracksImporter.cc   # potential muons bypass the test
    sed -n 112,230p $P/PFTracking/src/PFTrackTransformer.cc  # the trajectory points; HO only for PT > 3 (line 200)
    sed -n 155,158p $R/DataFormats/ParticleFlowReco/interface/PFCluster.h    # 0.89 x (7.3 + ln E); 4.0 behind the PS
    sed -n 450,543p $R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc   # ECAL, HCAL entrance, exit
    sed -n 19,23p $P/PFProducer/plugins/importers/SuperClusterImporter.cc; sed -n 129,141p $P/PFProducer/plugins/importers/SuperClusterImporter.cc

| module | parameter | value |
|---|---|---|
| `particleFlowBlock` (`PFBlockProducer`) | `elementImporters` | `GSFTrackImporter` (`pfTrackElec`), `ConvBremTrackImporter` (`pfTrackElec`), `SuperClusterImporter` (`particleFlowSuperClusterECAL` barrel and endcap with preshower), `ConversionTrackImporter` (`pfConversions`), `NuclearInteractionTrackImporter` (`pfDisplacedTrackerVertex`), `GeneralTracksImporter` (`pfTrack`), `ECALClusterImporter` (`particleFlowClusterECAL`), `GenericClusterImporter` x 5 (`particleFlowClusterHCAL`, `particleFlowBadHcalPseudoCluster`, `particleFlowClusterHO`, `particleFlowClusterHF`, `particleFlowClusterPS`) |
| `GeneralTracksImporter` | `trackQuality`; `DPtOverPtCuts_byTrackAlgo`; `NHitCuts_byTrackAlgo`; `useIterativeTracking`; `muonSrc`; `muonMaxDPtOPt`; `cleanBadConvertedBrems`; `vetoEndcap` | highPurity; 10, 10, 10, 10, 10, 5; 3 x 6; True; `muons1stStep`; 1; True; False |
| `SuperClusterImporter` | `minSuperClusterPt`; `maximumHoverE`; `minPTforBypass`; `usePFThresholdsFromDB` | 10 GeV; 0.5; 100 GeV; True |
| `pfTrack` (`PFTrackProducer`) | `TkColList`, `GsfTrackModuleLabel`, `MuColl`, `PrimaryVertexLabel`, `TrackQuality`, `UseQuality` | `generalTracks`, `electronGsfTracks`, `muons1stStep`, `offlinePrimaryVertices`, highPurity, True |

#### The Phase-2 comparison

The red boxes compare the 2025 RECO configuration of chapter 15 with a Phase-2 process built in python with the era of
the default Phase-2 workflow `Run4D110` (`Phase2C17I13M9`, geometry `ExtendedRun4D110`) and the standard sequences
`RawToDigi`, `reconstruction`, `recosim` (as `chapter_16_Track.md` does): for each module, its type, its
`dumpPython()` after the era modifiers and whether a path or end path runs it. One configuration per python process
(eras cannot be mixed):

    D=$(mktemp -d)
    for cfg in 15_CaloHit/step7_RECO_15_CaloHit_cfg.py phase2; do
    python3 - $cfg $D <<'EOF'
    # the particle-flow block of a RECO configuration (dumpPython after the era), for the red boxes of chapter 20:
    # argument 1 = a cfg file, or 'phase2' (the default Phase-2 RECO, built from the standard sequences with the era
    # Phase2C17I13M9 and the geometry Run4D110); one configuration per python process (eras cannot be mixed)
    import sys, json, importlib.util
    import FWCore.ParameterSet.Config as cms
    arg, out = sys.argv[1], sys.argv[2]
    if arg == 'phase2':
        from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
        P = cms.Process('RECO', Phase2C17I13M9)
        for f in ('Services_cff', 'MagneticField_cff', 'RawToDigi_cff', 'Reconstruction_cff', 'RecoSim_cff'):
            P.load('Configuration.StandardSequences.' + f)
        P.load('Configuration.Geometry.GeometryExtendedRun4D110Reco_cff')
        P.p1, P.p2, P.p3 = cms.Path(P.RawToDigi), cms.Path(P.reconstruction), cms.Path(P.recosim)
        tag = 'p2'
    else:
        sys.argv = [arg]
        spec = importlib.util.spec_from_file_location('cfg', arg)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        P, tag = mod.process, 'r3'
    S = set()  # the modules the job runs: those of its paths and end paths, with their tasks
    for p in list(P.paths_().values()) + list(P.endpaths_().values()):
        S |= set(p.moduleNames())
    mods = ['particleFlowBlock', 'pfTrack', 'pfTrackElec', 'pfConversions', 'pfDisplacedTrackerVertex', 'pfV0',
            'particleFlowSuperClusterECAL', 'particleFlowClusterECAL', 'particleFlowClusterHCAL', 'particleFlowClusterHF',
            'particleFlowClusterHO', 'particleFlowClusterPS', 'particleFlowBadHcalPseudoCluster', 'pfTICL', 'tofPID',
            'mtdTrackQualityMVA', 'ticlTrackstersMerge', 'particleFlowTmpBarrel', 'particleFlowSuperClusterHGCal']
    d = {n: (getattr(P, n).type_(), getattr(P, n).dumpPython(), n in S) if hasattr(P, n) else None for n in mods}
    json.dump(d, open('%s/%s.json' % (out, tag), 'w'))
    print(tag, ': %d modules scheduled' % len(S))
    EOF
    done
    python3 - $D <<'EOF'
    import sys, json, difflib
    d = sys.argv[1]
    a, b = json.load(open(d + '/r3.json')), json.load(open(d + '/p2.json'))
    for n in a:
        da, db = a[n], b[n]
        st = 'IDENTICAL' if da == db else ('MISSING 2025' if da is None else ('MISSING Phase-2' if db is None else 'DIFFER'))
        sched = '2025 %s, Phase-2 %s' % ('-' if da is None else ('scheduled' if da[2] else 'not scheduled'),
                                          '-' if db is None else ('scheduled' if db[2] else 'not scheduled'))
        print('%-34s %-15s %-34s %s' % (n, st, (da or db)[0], sched))
        if st == 'DIFFER' and n in ('particleFlowBlock', 'particleFlowClusterECAL'):
            diff = [l for l in difflib.unified_diff(da[1].splitlines(), db[1].splitlines(), n=0, lineterm='')
                    if l[:1] in '+-' and l[:3] not in ('---', '+++')]
            print('      %d changed lines' % len(diff))
            for l in diff: print('      ' + l)
    EOF
    rm -r $D

prints (the 43 changed lines of `particleFlowBlock` shortened to their content)

```
r3 : 793 modules scheduled
p2 : 687 modules scheduled
particleFlowBlock                  DIFFER          PFBlockProducer                    2025 scheduled, Phase-2 scheduled
      43 changed lines
      GeneralTracksImporter, ConvBremTrackImporter, ConversionTrackImporter, NuclearInteractionTrackImporter (4 x):
      -            vetoEndcap = cms.bool(False)
      +            vetoEndcap = cms.bool(True),
      +            vetoMode = cms.uint32(2),
      +            vetoSrc = cms.InputTag("pfTICL")
      +            importerName = cms.string('TrackTimingImporter'),
      +            timeErrorMap = cms.InputTag("tofPID","sigmat0"),
      +            timeErrorMapGsf = cms.InputTag("tofPID","sigmat0"),
      +            timeQualityMap = cms.InputTag("mtdTrackQualityMVA","mtdQualMVA"),
      +            timeQualityMapGsf = cms.InputTag("mtdTrackQualityMVA","mtdQualMVA"),
      +            timeQualityThreshold = cms.double(0.5),
      +            timeValueMap = cms.InputTag("tofPID","t0"),
      +            timeValueMapGsf = cms.InputTag("tofPID","t0"),
      +            useTimeQuality = cms.bool(True)
      +            linkType = cms.string('TRACK:HFEM'),  linkerName = cms.string('TrackAndHCALLinker'),
      +            nMaxHcalLinksPerTrack = cms.int32(-1), trajectoryLayerEntrance = cms.string('VFcalEntrance'),
      +            trajectoryLayerExit = cms.string(''), useKDTree = cms.bool(True)
      +            linkType = cms.string('TRACK:HFHAD'), (the same)
pfTrack                            IDENTICAL       PFTrackProducer                    2025 scheduled, Phase-2 scheduled
pfTrackElec                        IDENTICAL       PFElecTkProducer                   2025 scheduled, Phase-2 scheduled
pfConversions                      IDENTICAL       PFConversionProducer               2025 scheduled, Phase-2 scheduled
pfDisplacedTrackerVertex           IDENTICAL       PFDisplacedTrackerVertexProducer   2025 scheduled, Phase-2 scheduled
pfV0                               IDENTICAL       PFV0Producer                       2025 scheduled, Phase-2 scheduled
particleFlowSuperClusterECAL       IDENTICAL       PFECALSuperClusterProducer         2025 scheduled, Phase-2 scheduled
particleFlowClusterECAL            DIFFER          CorrectedECALPFClusterProducer     2025 scheduled, Phase-2 scheduled
      2 changed lines
      -    inputECAL = cms.InputTag("particleFlowClusterECALUncorrected"),
      +    inputECAL = cms.InputTag("particleFlowTimeAssignerECAL"),
particleFlowClusterHCAL            IDENTICAL       PFMultiDepthClusterProducer        2025 scheduled, Phase-2 scheduled
particleFlowClusterHF              IDENTICAL       PFClusterProducer                  2025 scheduled, Phase-2 scheduled
particleFlowClusterHO              IDENTICAL       PFClusterProducer                  2025 scheduled, Phase-2 scheduled
particleFlowClusterPS              IDENTICAL       PFClusterProducer                  2025 scheduled, Phase-2 scheduled
particleFlowBadHcalPseudoCluster   IDENTICAL       PFBadHcalPseudoClusterProducer     2025 scheduled, Phase-2 scheduled
pfTICL                             DIFFER          PFTICLProducer                     2025 not scheduled, Phase-2 scheduled
tofPID                             DIFFER          TOFPIDProducer                     2025 not scheduled, Phase-2 scheduled
mtdTrackQualityMVA                 DIFFER          MTDTrackQualityMVAProducer         2025 not scheduled, Phase-2 scheduled
ticlTrackstersMerge                DIFFER          TrackstersMergeProducer            2025 not scheduled, Phase-2 scheduled
particleFlowTmpBarrel              DIFFER          PFProducer                         2025 not scheduled, Phase-2 scheduled
particleFlowSuperClusterHGCal      DIFFER          PFECALSuperClusterProducer         2025 not scheduled, Phase-2 scheduled
```

The 43 lines all come from three modifiers of `$P/PFProducer/python/particleFlowBlock_cfi.py`: `phase2_hgcal` (lines
15-38, the veto), `phase2_tracker` (lines 40-65, the track-HF linkers) and `phase2_timing_layer` (lines 80-105, the
timing importer with `tofPID`; the era has both `phase2_timing` and `phase2_timing_layer`, and the `phase2_timing`
version of lines 69-78 is overwritten, both being copies of the importer list made before either is applied). The rest of the block, and all of its C++, is what our 2025 event
went through. The track iterations and the tracks that TICL takes:

    for cfg in 15_CaloHit/step7_RECO_15_CaloHit_cfg.py phase2; do
    python3 - $cfg <<'EOF'
    # the track collections merged into the general tracks, and (Phase-2) the tracks TICL takes
    import sys, importlib.util
    import FWCore.ParameterSet.Config as cms
    phase2 = sys.argv[1] == 'phase2'
    if phase2:
        from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
        P = cms.Process('RECO', Phase2C17I13M9)
        for f in ('Services_cff', 'MagneticField_cff', 'RawToDigi_cff', 'Reconstruction_cff', 'RecoSim_cff'):
            P.load('Configuration.StandardSequences.' + f)
        P.load('Configuration.Geometry.GeometryExtendedRun4D110Reco_cff')
    else:
        cfg = sys.argv[1]; sys.argv = [cfg]                     # the cfg parses sys.argv (VarParsing)
        spec = importlib.util.spec_from_file_location('cfg', cfg)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); P = mod.process
    print('==', 'Phase-2 (Phase2C17I13M9, Run4D110)' if phase2 else '2025 (the RECO job of chapter 15)')
    for n in ('earlyGeneralTracks', 'preDuplicateMergingGeneralTracks'):
        m = getattr(P, n)
        src = m.trackProducers if hasattr(m, 'trackProducers') else m.TrackProducers
        print('%-34s %-22s %s' % (n, m.type_(), ', '.join(str(x) for x in src)))
    if phase2:
        print('ticlTrackstersMerge cutTk:', P.ticlTrackstersMerge.linkingPSet.cutTk.value())
        print('particleFlowTmp:', P.particleFlowTmp.type_(), ', '.join(str(x) for x in P.particleFlowTmp.src))
    EOF
    done

prints

```
== 2025 (the RECO job of chapter 15)
earlyGeneralTracks                 TrackCollectionMerger  initialStepTracks, highPtTripletStepTracks, jetCoreRegionalStepTracks, lowPtQuadStepTracks, lowPtTripletStepTracks, detachedQuadStepTracks, detachedTripletStepTracks, pixelPairStepTracks, mixedTripletStepTracks, pixelLessStepTracks, tobTecStepTracks
preDuplicateMergingGeneralTracks   TrackCollectionMerger  earlyGeneralTracks, muonSeededTracksInOut, muonSeededTracksOutIn, displacedRegionalStepTracks
== Phase-2 (Phase2C17I13M9, Run4D110)
earlyGeneralTracks                 TrackListMerger        initialStepTracks, highPtTripletStepTracks, jetCoreRegionalStepTracks, lowPtQuadStepTracks, lowPtTripletStepTracks, detachedQuadStepTracks, pixelPairStepTracks
preDuplicateMergingGeneralTracks   TrackListMerger        earlyGeneralTracks, muonSeededTracksInOut, muonSeededTracksOutIn
ticlTrackstersMerge cutTk: 1.48 < abs(eta) < 3.0 && pt > 1. && quality("highPurity") && hitPattern().numberOfLostHits("MISSING_OUTER_HITS") < 5
particleFlowTmp: PFCandidateListMerger particleFlowTmpBarrel, pfTICL
```

The release lines of the Step 1 red boxes:

    sed -n 15,38p $P/PFProducer/python/particleFlowBlock_cfi.py                # phase2_hgcal: vetoMode 2 (line 32)
    sed -n 29p $P/PFProducer/interface/BlockElementImporterBase.h               # VetoMode: pfCandidateCollection = 2
    sed -n 87,94p $P/PFProducer/plugins/importers/GeneralTracksImporter.cc      # veto list from the PF candidates
    sed -n 187,197p $P/PFProducer/plugins/importers/GeneralTracksImporter.cc    # veto applied (muon exception: mode 0)
    sed -n 94,125p $P/PFProducer/plugins/importers/TrackFromParentImporter.h    # the same for the other three importers
    sed -n 295,296p $R/RecoHGCal/TICL/plugins/LinkingAlgoByDirectionGeometric.cc   # if (!cutTk_((tk)) or muId != -1) continue;
    sed -n 571,573p $R/RecoHGCal/TICL/plugins/LinkingAlgoByDirectionGeometric.cc   # the default cutTk
    sed -n 407p $R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc            # "Tracks with no linked tracksters are promoted ..."
    sed -n 22,31p $R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py   # SelectedCalos
    sed -n 16,21p $R/RecoEgamma/EgammaElectronProducers/python/ecalDrivenElectronSeeds_cff.py  # endcap seeds on HGCAL SCs
    sed -n 37,50p $P/PFProducer/plugins/importers/GSFTrackImporter.cc          # "explicitly veto HGCal super clusters": continue
    sed -n 85,100p $P/PFProducer/plugins/importers/GSFTrackImporter.cc         # the GSF element (91) and its brems (93-100)
    sed -n 78,80p $P/PFProducer/plugins/PFBlockProducer.cc; sed -n 115,116p $P/PFProducer/plugins/PFBlockProducer.cc
    sed -n 107,110p $P/PFProducer/python/particleFlowBlock_cfi.py               # hcalPfCutsFromDB -> usePFThresholdsFromDB

### Our analysis code

`pfBlocks_20_PFBlock.py`, section 1: the elements by kind (count, energy, E_T, in the cones of the two jets), the
sources (every cluster of chapter 19 imported once), the tracks (`generalTracks` -> high purity -> imported, the
import test redone for the three that fail: sigma_had = sqrt(1.20^2/p + 0.06^2)/(1 + lost hits), the cut of the
iteration, `trackerLayersWithMeasurement()` against 3), the flags, the extrapolation (which tracks have a point at
`ECALShowerMax` and at `HCALEntrance`), the GSF tracks and superclusters.

The displaced iteration against the track test (Step 1, yellow):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys, math, collections, ROOT
    sys.path[:0] = ['common']
    from recoCommon import Event
    ev = Event(sys.argv[1])  # keep ev alive while the products are used
    tracks = ev.get('vector<reco::Track>', 'generalTracks')
    HP = ROOT.reco.TrackBase.qualityByName('highPurity')
    algo = collections.Counter(); rows = []
    for t in tracks:
        if not t.quality(HP): continue
        name = ROOT.reco.TrackBase.algoName(t.algo())
        algo[name] += 1
        if name != 'displacedRegionalStep': continue
        # the test of PFTrackAlgoTools::goodPtResolution: dpT/pT < c * sigmaHad, at least 3 layers with a measurement
        sig = math.sqrt(1.20 ** 2 / t.p() + 0.06 ** 2) / (1. + t.numberOfLostHits())
        rows.append((t.ptError() / t.pt() / sig, t.pt(), t.eta(), t.hitPattern().trackerLayersWithMeasurement()))
    print('high-purity tracks by iteration:', ', '.join('%s %d' % kv for kv in algo.most_common()))
    print('displacedRegionalStep: %d tracks, pT %.2f..%.2f GeV' % (len(rows), min(r[1] for r in rows), max(r[1] for r in rows)))
    print('  (dpT/pT)/sigmaHad: largest %.2f, median %.2f; above 5 (the cut they get): %d; above 10 (the cut of the other iterations): %d; fewer than 3 layers: %d'
          % (max(r[0] for r in rows), sorted(r[0] for r in rows)[len(rows) // 2], sum(r[0] > 5 for r in rows),
             sum(r[0] > 10 for r in rows), sum(r[3] < 3 for r in rows)))
    EOF

prints

```
high-purity tracks by iteration: initialStep 471, lowPtQuadStep 422, highPtTripletStep 254, lowPtTripletStep 215, pixelLessStep 112, detachedTripletStep 54, tobTecStep 53, duplicateMerge 42, detachedQuadStep 26, pixelPairStep 18, displacedRegionalStep 14, mixedTripletStep 13, muonSeededStepInOut 2
displacedRegionalStep: 14 tracks, pT 0.49..1.61 GeV
  (dpT/pT)/sigmaHad: largest 0.05, median 0.02; above 5 (the cut they get): 0; above 10 (the cut of the other iterations): 0; fewer than 3 layers: 0
```

(`highPtTripletStep` 254 of high purity, 251 imported: the three that fail the test.)

## Step 2: the links

```mermaid
flowchart LR
  el["the elements (Step 1)"] --> kd["KD-trees: KDTreeLinkerPSEcal, KDTreeLinkerTrackEcal,<br/>KDTreeLinkerTrackHcal<br/>RecoParticleFlow/PFProducer/plugins/kdtrees<br/>(CommonTools/RecoAlgos KDTreeLinkerAlgo)"]
  el --> lk["linkers per pair of kinds (linkDefinitions):<br/>TrackAndECALLinker, TrackAndHCALLinker, HFEMAndHFHADLinker,<br/>ECALAndHCALLinker, GSFAndHCALLinker, ...<br/>RecoParticleFlow/PFProducer/plugins/linkers"]
  kd -->|"multilinks on the track elements"| lk
  lk --> lbr["LinkByRecHit<br/>RecoParticleFlow/PFClusterTools"]
  lbr --> d["a distance, or -1"]
  d --> step3["Step 3 (PFBlockAlgo asks the linkers)"]
```

### The commands

    grep -n "linkType\|linkerName\|useKDTree\|nMaxHcalLinksPerTrack\|minAbsEtaEcal\|trajectoryLayer" 20_PFBlock/out/params_20_PFBlock.txt
    sed -n 28,29p   $P/PFClusterTools/src/LinkByRecHit.cc     # the cluster eta, phi from positionREP()
    sed -n 99,107p  $P/PFClusterTools/src/LinkByRecHit.cc     # "between 0 and ~1 interaction length in HCAL"
    sed -n 183,196p $P/PFClusterTools/src/LinkByRecHit.cc     # "PJ - 10-May-09": barrel / endcap at |z| = 300 cm
    sed -n 238,254p $P/PFClusterTools/src/LinkByRecHit.cc     # "blown up by 50% (HCAL) to 100% (ECAL)": the multipliers
    sed -n 304,308p $P/PFClusterTools/src/LinkByRecHit.cc     # the endcap polygon: corner + (corner - centre) x mult
    sed -n 366,369p $P/PFClusterTools/src/LinkByRecHit.cc     # preshower strips 0.19 x 6.1 cm
    sed -n 505,516p $P/PFClusterTools/src/LinkByRecHit.cc     # HF: dist2 < 0.1, "less than one mm"
    sed -n 77p $P/PFProducer/interface/KDTreeLinkerBase.h; sed -n 87p $P/PFProducer/interface/KDTreeLinkerBase.h   # 0.04; cutOffFrac 1E-4
    sed -n 162p     $P/PFProducer/plugins/kdtrees/KDTreeLinkerTrackEcal.cc   # ECAL search envelope
    sed -n 194,239p $P/PFProducer/plugins/kdtrees/KDTreeLinkerTrackHcal.cc   # the HCAL point, envelope, precise test
    sed -n 246,262p $P/PFProducer/plugins/kdtrees/KDTreeLinkerTrackHcal.cc   # all links kept if displaced (line 257)
    sed -n 51,62p   $R/DataFormats/ParticleFlowReco/interface/PFBlockElementTrack.h   # kSecondaryMask has T_FROM_GAMMACONV
    sed -n 86,124p  $P/PFProducer/plugins/linkers/TrackAndHCALLinker.cc      # the looper "special case" compares position().R()
    sed -n 22,39p   $P/PFProducer/plugins/linkers/GSFAndHCALLinker.cc        # GSF:HCAL: no KD-tree, no limit
    sed -n 39,43p   $P/PFProducer/plugins/linkers/ECALAndHCALLinker.cc       # |eta_ECAL| > 2.5; dist < 0.2
    sed -n 13p      $R/DataFormats/ParticleFlowReco/src/classes_def_2.xml    # posrep_ transient
    sed -n 264,301p $R/CommonTools/RecoAlgos/interface/KDTreeLinkerAlgo.h    # recBuild: median, eta and phi alternately

### Our analysis code

`pfBlocks_20_PFBlock.py`, section 2: the links by kind with their distances, what each track reaches, the linked
fraction by pT, the HCAL links per track, the calorimeter energy behind tracks, the HF pairs, the tracks of the b jet,
and the worked example: the trajectory points of the hardest track of the b jet from `pfTrack20`, the endcap test of
`LinkByRecHit.cc` with the corners moved out by 1 + 0.5/(n min(1, pT/2)) times their distance from the centre, and the
HCAL point a tenth of the way from the entrance to the exit.

The tracks and GSF tracks with many HCAL links, and the blocks without their extra links (Step 2, yellow 1):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 20_PFBlock/out/pftrack_20_PFBlock.root <<'EOF'
    import sys, collections
    sys.path[:0] = ['common', '20_PFBlock']
    from pfBlocks_20_PFBlock import load, HCALIN, HCALOUT
    from recoCommon import dphi
    B = load(sys.argv[1], sys.argv[2])  # keep B (its Events) alive while the products are used
    # 1. the tracks and GSF tracks with more than one HCAL link; for the tracks, where pfTrack20 puts them in the HCAL
    multi = sorted(k for k, d in B.linked.items() if B.byblock[k[0]][k[1]].kind in ('TRACK', 'GSF') and len(d['HCAL']) > 1)
    for ib, i in multi:
        t = B.byblock[ib][i]
        cl = [x for _, x in B.linked[(ib, i)]['HCAL']]
        print('block %3d (%3d elements): %-5s p %6.2f pT %5.2f eta %+.3f %-28s %2d HCAL links (clusters at eta %+.2f..%+.2f)'
              % (ib, len(B.byblock[ib]), t.kind, t.e, t.pt, t.veta, ' '.join(t.flags), len(cl),
                 min(c.eta for c in cl), max(c.eta for c in cl)))
        if t.kind == 'TRACK' and t.pf is not None:  # a conversion leg of low purity has no pfTrack20 track
            hin, hout = t.pf.extrapolatedPoint(HCALIN), t.pf.extrapolatedPoint(HCALOUT)
            deta = hout.positionREP().eta() - hin.positionREP().eta()
            dph = dphi(hout.positionREP().phi(), hin.positionREP().phi())
            print('      HCAL entrance R %5.1f z %+6.1f eta %+.3f, exit R %5.1f z %+6.1f eta %+.3f: the window grows by %.3f in eta, %.3f in phi'
                  % (hin.position().Rho(), hin.position().z(), hin.positionREP().eta(), hout.position().Rho(),
                     hout.position().z(), hout.positionREP().eta(), 0.2 * abs(deta), 0.2 * abs(dph)))
            # the looper test of TrackAndHCALLinker.cc compares position().R(): the distance from the centre, in 3D
            print('      position().R(): entrance %.1f cm, exit %.1f cm: special case of the linker %s'
                  % (hin.position().R(), hout.position().R(), 'yes' if hout.position().R() < hin.position().R() else 'no'))
    # 2. the blocks again, these elements keeping only their nearest HCAL link (as nMaxHcalLinksPerTrack = 1 does)
    idx = {(e.block, e.index): k for k, e in enumerate(B.elems)}
    def blocks(keep_nearest):
        par = list(range(len(B.elems)))
        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        near = {m: min(B.linked[m]['HCAL'], key=lambda x: x[0])[1] for m in multi if B.byblock[m[0]][m[1]].kind in keep_nearest}
        for ib, i, j, d in B.pairs:
            a, c = B.byblock[ib][i], B.byblock[ib][j]
            if ((ib, i) in near and c.kind == 'HCAL' and c is not near[(ib, i)]) or \
               ((ib, j) in near and a.kind == 'HCAL' and a is not near[(ib, j)]):
                continue
            par[find(idx[(ib, i)])] = find(idx[(ib, j)])
        size = collections.Counter(find(k) for k in range(len(B.elems)))
        return len(size), sorted(size.values(), reverse=True)[:6]
    print('as made:                                      %d blocks, the largest %s' % (len(B.byblock), sorted((len(r) for r in B.byblock), reverse=True)[:6]))
    print('the tracks with the nearest HCAL link only:   %d blocks, the largest %s' % blocks(('TRACK',)))
    print('and the GSF tracks too:                       %d blocks, the largest %s' % blocks(('TRACK', 'GSF')))
    EOF

prints

```
block  19 (130 elements): TRACK p   1.20 pT  0.34 eta +1.950 displaced T_FROM_GAMMACONV    9 HCAL links (clusters at eta +2.24..+2.84)
      HCAL entrance R  45.3 z +400.5 eta +2.875, exit R   8.2 z +554.1 eta +4.901: the window grows by 0.405 in eta, 0.145 in phi
      position().R(): entrance 403.0 cm, exit 554.2 cm: special case of the linker no
block 121 (126 elements): GSF   p  30.19 pT  6.47 eta -2.222                               8 HCAL links (clusters at eta -2.81..-2.01)
block 192 (255 elements): GSF   p  11.15 pT  2.41 eta +2.212                              10 HCAL links (clusters at eta +1.96..+2.89)
block 192 (255 elements): TRACK p   0.66 pT  0.62 eta +0.346 displaced T_FROM_GAMMACONV   10 HCAL links (clusters at eta +1.51..+2.42)
      HCAL entrance R 112.9 z +400.5 eta +1.978, exit R  99.9 z +554.1 eta +2.415: the window grows by 0.087 in eta, 0.165 in phi
      position().R(): entrance 416.1 cm, exit 563.0 cm: special case of the linker no
block 192 (255 elements): TRACK p   1.70 pT  0.27 eta +2.543 displaced T_FROM_GAMMACONV    9 HCAL links (clusters at eta +2.25..+2.89)
      HCAL entrance R  45.4 z +400.5 eta +2.873, exit R  43.8 z +554.1 eta +3.232: the window grows by 0.072 in eta, 0.106 in phi
      position().R(): entrance 403.0 cm, exit 555.8 cm: special case of the linker no
block 280 (187 elements): GSF   p 150.41 pT 29.92 eta -2.298                               9 HCAL links (clusters at eta -2.87..-1.99)
block 280 (187 elements): TRACK p   2.21 pT  0.51 eta -2.151 displaced T_FROM_GAMMACONV   13 HCAL links (clusters at eta -2.87..-1.95)
as made:                                      5150 blocks, the largest [255, 187, 130, 126, 95, 35]
the tracks with the nearest HCAL link only:   5169 blocks, the largest [160, 126, 123, 95, 39, 35]
and the GSF tracks too:                       5192 blocks, the largest [95, 52, 39, 35, 35, 33]
```

(The leg of block 280 is not of high purity, so it has no `pfTrack20` track; "eta" is the direction at the vertex,
"R" the radius in the transverse plane. None of the HCAL clusters linked to one leg share a cell (fraction >= 1e-4)
with all the others: the many links come from the wide window, not from one cell shared by many clusters.)

`positionREP()` of the clusters read back (Step 2, yellow 2):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys
    sys.path[:0] = ['common']
    from recoCommon import Event
    ev = Event(sys.argv[1])  # keep ev alive while the products are used
    cl = ev.get('vector<reco::PFCluster>', 'particleFlowClusterECAL')
    zero = [c for c in cl if c.positionREP().rho() == 0 and c.positionREP().eta() == 0 and c.positionREP().phi() == 0]
    print('particleFlowClusterECAL: %d clusters, %d with positionREP() = (0, 0, 0) when read from the file' % (cl.size(), len(zero)))
    c = max(cl, key=lambda c: c.correctedEnergy())
    print('the hardest: correctedEnergy %.2f GeV; eta() %.4f phi() %.4f; positionREP() eta %.4f phi %.4f'
          % (c.correctedEnergy(), c.eta(), c.phi(), c.positionREP().eta(), c.positionREP().phi()))
    blocks = ev.get('vector<reco::PFBlock>', 'particleFlowBlock')
    n = sum(1 for b in blocks for e in b.elements() if e.type() == e.ECAL and e.clusterRef().positionREP().rho() == 0)
    print('the ECAL elements of the blocks: %d whose cluster has positionREP() = 0' % n)
    EOF

prints

```
particleFlowClusterECAL: 201 clusters, 201 with positionREP() = (0, 0, 0) when read from the file
the hardest: correctedEnergy 23.35 GeV; eta() -1.5573 phi() -2.0116; positionREP() eta 0.0000 phi 0.0000
the ECAL elements of the blocks: 201 whose cluster has positionREP() = 0
```

The release lines of the Step 2 red boxes:

    sed -n 40,65p $P/PFProducer/python/particleFlowBlock_cfi.py               # phase2_tracker: TRACK:HFEM, TRACK:HFHAD (59)
    sed -n 385p $R/RecoTracker/IterativeTracking/python/InitialStep_cff.py; sed -n 417,418p $R/RecoTracker/IterativeTracking/python/InitialStep_cff.py
    sed -n 219,230p $P/PFTracking/src/PFTrackTransformer.cc                   # "assume B=0 works ok for extrapolation to HF"
    sed -n 505,526p $R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc   # HF face 1114.95 cm, eta 3.0-5.2
    sed -n 78,79p $P/PFProducer/plugins/kdtrees/KDTreeLinkerTrackHcal.cc      # cell size 0.2, phi offset 0.32
    sed -n 162p   $P/PFProducer/plugins/kdtrees/KDTreeLinkerTrackHcal.cc      # KDTreeBox region(-3, 3, ...)
    sed -n 151,166p $R/CommonTools/RecoAlgos/interface/KDTreeLinkerAlgo.h     # build() never uses region
    sed -n 412,448p $R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc   # preshower layers
    sed -n 450,474p $R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc   # ECAL; eta 1.479 comment line 461
    sed -n 476,503p $R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc   # HCAL entrance
    sed -n 528,543p $R/CommonTools/BaseParticlePropagator/src/BaseParticlePropagator.cc   # HCAL exit
    sed -n 199,203p $P/PFProducer/plugins/kdtrees/KDTreeLinkerTrackEcal.cc

## Step 3: the blocks

```mermaid
flowchart LR
  links["the elements and their linkers (Step 2)"] --> fb["PFBlockAlgo::findBlocks<br/>KD-tree process, then every pair i &lt; j:<br/>QuickUnion (union-find)<br/>RecoParticleFlow/PFProducer/src/PFBlockAlgo.cc"]
  fb --> pack["PFBlockAlgo::packLinks<br/>linkData: the distance of every pair"]
  pack --> out["vector&lt;reco::PFBlock&gt; particleFlowBlock<br/>(in the RECO file)"]
  out --> ch21["chapter 21: PFAlgo, block by block"]
  out --> num["pfBlocks_20_PFBlock.py sections 3, 4;<br/>ledger_20_PFBlock.txt"]
  out --> pages["blockPages_20_PFBlock.py:<br/>pages blocks, hf, sizes, etaphi"]
```

### The commands

    sed -n 138,215p $P/PFProducer/src/PFBlockAlgo.cc     # findBlocks: the pair loop with QuickUnion (148-170)
    sed -n 217,259p $P/PFProducer/src/PFBlockAlgo.cc     # packLinks
    sed -n 67,105p  $P/PFProducer/python/particleFlowBlock_cfi.py   # phase2_timing, phase2_timing_layer (88-90 the GSF comment)
    sed -n 59,86p   $P/PFProducer/plugins/importers/TrackTimingImporter.cc
    sed -n 51p $R/DataFormats/ParticleFlowReco/interface/PFBlockElement.h; sed -n 128p $R/DataFormats/ParticleFlowReco/interface/PFBlockElement.h
    sed -n 3189,3191p $P/PFProducer/src/PFAlgo.cc; sed -n 3337p $P/PFProducer/src/PFAlgo.cc
    grep -n -i "time" $P/PFProducer/src/PFBlockAlgo.cc $P/PFProducer/plugins/linkers/*.cc $P/PFProducer/plugins/kdtrees/*.cc \
      $P/PFClusterTools/src/LinkByRecHit.cc          # nothing: no linker reads a time

### Our analysis code

`pfBlocks_20_PFBlock.py`, section 3: the blocks by size and by content (the sum of track |p| and cluster energy
without PS, BREM, SC), the largest blocks and their HCAL clusters, the blocks of the two jets (an element within
Delta R < 0.4 of the generator jet: tracks by their direction at the vertex, clusters by their position); section 4:
the truth of the tracks from the dump of chapter 17 (tree `recoDump/trk`: `idx`, `frac`, `tpev`, `tpbx`, `tppdg`,
`tppt`; `frac` = 0 means no particle), the signal being collision 0 of crossing 0. The ledger file: the energy of the
inputs and the elements, and the blocks of the two jets against the cone of the generator jet.

`blockPages_20_PFBlock.py` writes `block_20_PFBlock.pdf` and one PNG per page (`block_20_PFBlock.log`: links page
TRACK:HCAL 34, BREM:ECAL 22, GSF:BREM 15, TRACK:ECAL 4, GSF:HCAL 1, GSF:ECAL 1, TRACK:GSF 1; blocks page 28 blocks;
etaphi page: alone 718, 2 to 5 1348, 6 to 40 488, more than 40 643 elements):

| figure | page | file | what |
|---|---|---|---|
| 20.2 | 1 | `block_20_PFBlock_elements_run1_event1.png` | Step 1: the elements of the event in eta-phi, by kind |
| 20.3 | 2 | `block_20_PFBlock_links_run1_event1.png` | Step 2: the b jet: tracks at ECALShowerMax and the HCAL entrance, the crystals and cells of the clusters, the links |
| 20.4 | 3 | `block_20_PFBlock_blocks_run1_event1.png` | Step 3: the blocks of the b jet, one colour each |
| 20.5 | 4 | `block_20_PFBlock_hf_run1_event1.png` | Step 3: the bbar jet in the HF: the EM-HAD pairs |
| (not in the text) | 5 | `block_20_PFBlock_sizes_run1_event1.png` | the blocks by number of elements and by content |
| 20.6 | 6 | `block_20_PFBlock_etaphi_run1_event1.png` | Step 3: every element coloured by the size of its block |

All are eta-phi displays with many markers, kept as PNG (Rule E2).

## The output file

The chapter writes one EDM file, `20_PFBlock/out/pftrack_20_PFBlock.root` (2.6 MB): `vector<reco::PFRecTrack>
"pfTrack20" "" "PF20"` (680 kB compressed, 1696 tracks with their trajectory points) and the trigger results of the
small job. It reads `15_CaloHit/out/step7_RECO_15_CaloHit.root` (56.6 MB for one event, `chapter_15_CaloHit.md`):

| product (type, label) | step | for our event | kB |
|---|---|---|---|
| `vector<reco::PFBlock> particleFlowBlock` | 1, 2, 3 | 5150 blocks, 7258 elements, 2177 links | 52.8 |
| `vector<reco::Track> generalTracks` | 1 | 1957 tracks, 1696 of high purity | 191.1 |
| `vector<reco::GsfTrack> electronGsfTracks` | 1 | the GSF tracks of chapter 18 | 2.1 |
| `vector<reco::Muon> muons1stStep` | 1 | 6 muons | 3.4 |
| `vector<reco::Vertex> offlinePrimaryVertices` | 1 (small job) | the vertices of chapter 17 | 6.4 |
| `vector<reco::PFCluster> particleFlowClusterECAL`, `HCAL`, `HF`, `HO`, `PS` | 1 | 201, 197, 1355, 6, 3714 clusters | 9.0, 147.9, 57.7, 0.7, 145.2 |
| `vector<reco::GenJet> ak4GenJets` (process `DIGI`) | all | the generator jets of chapter 7 | 2.0 |

The sizes:

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 20_PFBlock/out/pftrack_20_PFBlock.root <<'EOF'
    import sys, os, ROOT
    reco, pft = sys.argv[1:3]
    def branches(f, keep):
        tf = ROOT.TFile.Open(f); t = tf.Get('Events')            # keep the file open while the tree is read
        rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches() if keep(b.GetName())]
        tf.Close()
        return rows
    want = ('recoPFBlocks_particleFlowBlock__', 'recoPFClusters_particleFlowClusterECAL__', 'recoPFClusters_particleFlowClusterHCAL__',
            'recoPFClusters_particleFlowClusterHF__', 'recoPFClusters_particleFlowClusterHO__', 'recoPFClusters_particleFlowClusterPS__',
            'recoTracks_generalTracks__', 'recoGsfTracks_electronGsfTracks__', 'recoMuons_muons1stStep__',
            'recoVertexs_offlinePrimaryVertices__', 'recoGenJets_ak4GenJets__')
    rows = branches(reco, lambda n: any(n.startswith(w) for w in want))
    print('%s: %d bytes on disk; the %d products read by the chapter: %.1f kB compressed' % (
        os.path.basename(reco), os.path.getsize(reco), len(rows), sum(r[0] for r in rows)))
    for kb, n in sorted(rows, key=lambda r: r[1]): print('  %7.1f kB  %s' % (kb, n))
    rows = branches(pft, lambda n: n.endswith('_PF20.'))
    print('%s: %d bytes on disk; its products of the process PF20: %.1f kB compressed' % (
        os.path.basename(pft), os.path.getsize(pft), sum(r[0] for r in rows)))
    for kb, n in sorted(rows, key=lambda r: r[1]): print('  %7.1f kB  %s' % (kb, n))
    EOF

prints

```
step7_RECO_15_CaloHit.root: 56568151 bytes on disk; the 11 products read by the chapter: 618.3 kB compressed
      2.0 kB  recoGenJets_ak4GenJets__DIGI.
      2.1 kB  recoGsfTracks_electronGsfTracks__RECO.
      3.4 kB  recoMuons_muons1stStep__RECO.
     52.8 kB  recoPFBlocks_particleFlowBlock__RECO.
      9.0 kB  recoPFClusters_particleFlowClusterECAL__RECO.
    147.9 kB  recoPFClusters_particleFlowClusterHCAL__RECO.
     57.7 kB  recoPFClusters_particleFlowClusterHF__RECO.
      0.7 kB  recoPFClusters_particleFlowClusterHO__RECO.
    145.2 kB  recoPFClusters_particleFlowClusterPS__RECO.
    191.1 kB  recoTracks_generalTracks__RECO.
      6.4 kB  recoVertexs_offlinePrimaryVertices__RECO.
pftrack_20_PFBlock.root: 2578485 bytes on disk; its products of the process PF20: 680.2 kB compressed
      0.3 kB  edmTriggerResults_TriggerResults__PF20.
    679.9 kB  recoPFRecTracks_pfTrack20__PF20.
```

`edmDumpEventContent 20_PFBlock/out/pftrack_20_PFBlock.root` lists `edm::TriggerResults "TriggerResults" "" "PF20"`
and `vector<reco::PFRecTrack> "pfTrack20" "" "PF20"`. The rest of the 2.6 MB is the file overhead (provenance,
metadata) of a one-event file. The other inputs: `15_CaloHit/out/dump_15_CaloHit.root` (tree `recoDump/cells`, 28487
cells with their positions, for the pages) and `17_Vertex/out/dump_17_Vertex.root` (tree `recoDump/trk`).

## The numbers

Every number of `chapter_20_PFBlock.tex`, by section, with its source. `pfblocks` is
`20_PFBlock/out/pfblocks_20_PFBlock.txt` (its sections 1-4), `ledger` is `20_PFBlock/out/ledger_20_PFBlock.txt`,
`params` is `20_PFBlock/out/params_20_PFBlock.txt`; "script X" is a block of "Our analysis code" above.

### What this chapter is about, From the previous chapter

- Three tracks not trusted, every cluster one element: `ledger` section 1 (`tracks |p| 3934.11 3865.22 -68.88 (... 3
  not imported)`, `every element in exactly one block: True`).
- 1957 tracks, 1696 of high purity, 3934.11 GeV: `pfblocks` section 1 (`generalTracks 1957 (sum |p| 4305.48 GeV), of
  high purity 1696 (sum |p| 3934.11 GeV), imported 1695 (sum |p| 3865.22 GeV)`).
- ECAL 201 clusters, 357.18 GeV, raw 289.25; HCAL 197, 2701.90; HF 1355, 40821.59; HO 6; PS 3714: `pfblocks` section 1,
  "the sources".
- The small job: 1696 PFRecTracks, the ECAL entrance within 1.5e-5 cm: `pfblocks` section 1 (`pfTrack20 (the small
  job): 1696 PFRecTrack`; `largest difference 1.48e-05 cm`).

### Step 1: the elements

- The importers and their order: `params` lines 9-84. The trajectory points: `PFTrackTransformer.cc` lines 112-123
  (PS1), 125-136 (PS2, `isBelowPS`), 139-144 (ECAL entrance), 145-154 (shower max, `getDepthCorrection(E, isBelowPS,
  false)`), 169-196 (HCAL entrance, exit), 200 (HO only for `PT > 3.0`), 219-230 (VFcal with B = 0). The depth:
  `PFCluster.h` lines 155-158 (0.89, 7.3, 0.89, 4.0), `PFCluster.cc` lines 39-47 (A x (B + log E)).
- The surfaces: `BaseParticlePropagator.cc` lines 457 (ECAL 129.0, 320.9), 464 (152.6, 320.9 in the "barrel cut
  corner"), 484 (HCAL 177.5, 335.0), 491 (300.0, 400.458), 536 (exit 263.9, 554.1).
- The test: `params` lines 42-59 (`DPtOverPtCuts_byTrackAlgo` 10, 10, 10, 10, 10, 5; `NHitCuts_byTrackAlgo` 3 x 6;
  `trackQuality` highPurity; `muonMaxDPtOPt` 1; `muonSrc` muons1stStep); `PFTrackAlgoTools.cc` lines 6-43 (the index),
  248 (layers), 251 (sigma_had), 262 (the cut); `GeneralTracksImporter.cc` lines 165-174 (potential muons bypass).
  Superclusters: `params` lines 24-26.
- 7258 elements; 1693 of 1696 pass; the three of `highPtTripletStep` (p 68.01, pT 8.40, dpT/pT 29.805 against 1.574;
  p 2.99 and 1.03, layers): `pfblocks` section 1 (tracks 538, 540, 780). Two conversion legs, 3.15 GeV: `imported, not
  of high purity: 2 (sum |p| 3.15 GeV ...)`. By iteration 471, 422, 251, ..., 2: `imported tracks by iteration`.
  Eight conversion flags, six muon references (pT 0.74-1.46, |eta| 1.88-2.09): `tracks flagged` and the six `muon
  track` lines.
- The energy: `ledger` section 1 (calorimeters 43882.81; ECAL 357.18, HCAL 2701.90, HF 40821.59, HO 2.13, PS 1.85;
  tracks 3934.11 -> 3865.22). 72.03 not imported: `pfblocks` section 1.
- 1430 at ECALShowerMax, 1305 at the HCAL entrance, 265 do not reach (pT max 0.746, median 0.291), barrel minimum 0.202:
  `pfblocks` section 1. "About one track in six": 265/1695 = 0.156.
- Seven GSF tracks, 81 brems, two superclusters (E_T 4.19 and 7.71, both of pileup), the SC importer takes none (the
  46.24 GeV one above 10 GeV): `pfblocks` section 1; the table `tab:20_elements` (BREM 81, SC 2). H/E 1.09 and the
  photon of 44.3 GeV: `chapter_18_Lepton.tex`, table 18_sc (line 334) and line 316. The electron GSF p 30.80, pT
  12.34, 15 brems: `pfblocks` section 1 (`GSF track: p 30.80 pT 12.34 ... 15 brems in its block`).
- Table `tab:20_elements`: `pfblocks` section 1 (the table of kinds). Figure `fig:20_elements`: page 1.
- Take-away: 5473 clusters = 201 + 197 + 6 + 1355 + 3714 (ECAL, HCAL, HO, HF, PS1 + PS2); 7258 = 1695 + 7 + 81 + 2 + 5473.

### Step 1, yellow: the displaced iteration of 2025 is not in the tables of the track test (release CMSSW_15_0_5)

- `PFTrackAlgoTools.cc` lines 6-43 (`dPtCut`) and 46-84 (`nHitCut`): no case `displacedRegionalStep` (`grep -c`: 0),
  `default: return cuts.at(5)` (line 42); line 113 (`errorScale` default `1E9`). `TrackBase.h` line 117
  (`displacedRegionalStep = 26`). The 2025 job merges `displacedRegionalStepTracks` into the general tracks: "The
  Phase-2 comparison", the iteration listing (`preDuplicateMergingGeneralTracks`); chapter 16 for the iteration.
- 14 tracks, pT 0.49-1.61, largest (dpT/pT)/sigma_had 0.05: the displaced-iteration script.
- `PFAlgo.cc` lines 1965-1966 (the comments "blow up errors of 5th and 4th iteration, to reject those" / "tracks first
  (in case it's needed)"), 1968 (`blowError = PFTrackAlgoTools::errorScale(trackRef->algo(), factors45_)`), 1970-1973
  (`isFromSecInt(..., "all")` -> 1: the nuclear interactions, `T_TO_DISP`, `T_FROM_DISP`, lines 3478-3496), 1976
  (`associatedTracks.emplace(-dpt * blowError, ...)`).

### Step 1, red: the endcap goes to TICL, and what TICL leaves finds nothing to link to (release CMSSW_15_0_5)

- The comparison and the three modifiers: "The Phase-2 comparison" (Step 1). The veto: `particleFlowBlock_cfi.py` lines
  15-38, 32; `BlockElementImporterBase.h` line 29; `GeneralTracksImporter.cc` lines 87-94, 187-197;
  `TrackFromParentImporter.h` lines 94-125 (the other three importers).
- TICL: `LinkingAlgoByDirectionGeometric.cc` lines 295 (`if (!cutTk_((tk)) or muId != -1) continue;`), 571-573 (the
  default); the effective cut in the iteration listing; `TrackstersMergeProducer.cc` line 407.
- No HGCAL importer: the diff of `particleFlowBlock` (only the veto, the timing importer and the two HF linkers are
  added). D110 calorimeters: `GeometryExtendedRun4D110Reco_cff.py` lines 22-31. GSF: `GSFTrackImporter.cc` lines 37
  (the loop), 47-50 (the veto and `continue`), 91 (the GSF element), 93-100 (the brems).
- Our b jet: `pfblocks` section 4, last line (`1.48 < |eta| < 3.0 ...: 23 of 29; pT > 1 GeV: 12 (pT 56.58 GeV), below:
  11 (pT 6.05 GeV)`). Half the elements preshower: (1821 + 1893)/7258 = 0.51.
- Not verified: how many endcap tracks of a Phase-2 event `pfTICL` takes or leaves (no Phase-2 job).

### Step 1, red: the track test and the supercluster veto of Run 2 at 200 collisions (release CMSSW_15_0_5)

- `PFBlockProducer.cc` lines 115-116 (the two vectors), 78-80 (0.5, 10.0, 100.0); identical in Phase-2 (the diff of
  `particleFlowBlock` does not touch them). `PFTrackAlgoTools.cc` line 251 (sigma_had).
- The iterations: the iteration listing (Phase-2: initial, highPtTriplet, jetCoreRegional, lowPtQuad, lowPtTriplet,
  detachedQuad, pixelPair, muonSeeded InOut and OutIn; 2025 adds detachedTriplet, mixedTriplet, pixelLess, tobTec,
  displacedRegional). `PFTrackAlgoTools.cc` lines 6-43: index 2 mixedTriplet, 3 pixelLess, 4 tobTec.
- `SuperClusterImporter.cc` lines 20-23 (`ptFast` from the origin), 61 (`_zero`), 112-134 (`EgammaHcalIsolation`,
  `isBehindClusterSeed`, `getHcalESumBc(..., hcalCuts)`), 133-136 (the cut); `particleFlowBlock_cfi.py` lines 107-110.
- The Phase-2 HCAL thresholds, hardcoded and lower in the barrel: chapter 19 (`chapter_19_PFCluster.tex`, its HCAL
  thresholds and its Phase-2 box), not verified here. In our event the importer took none: `pfblocks` section 1.

### Step 2: the links

- The linkers: `params` lines 86-183. KD-trees: `useKDTree = True` for PS1:ECAL, PS2:ECAL, TRACK:ECAL, TRACK:HCAL.
  The tree: `KDTreeLinkerAlgo.h` lines 264-301 (`recBuild`: one element per leaf; the median of eta at even depth, of
  phi at odd depth).
- TRACK:ECAL: `LinkByRecHit.cc` lines 67-68 (ECALShowerMax), 238-254 (barrel `2.00 + 1.0/(n min(1, 0.5 pT))`), 304-308
  (endcap: each corner moved by `mult` = `1.00 + 0.50/(n min(1, 0.5 pT))` times its distance from the centre).
  TRACK:HCAL: lines 99-107, 245-248 (`1.50 + 0.5/n` + 0.2 |dHEta|); `KDTreeLinkerTrackHcal.cc` lines 194-195 (a tenth of
  the way), 235-239, 257 (displaced: all links kept); `params` lines 102-109 (`nMaxHcalLinksPerTrack` 1).
  HF: lines 505-516 (`dist2 < 0.1`, i.e. 3.16 mm; "less than one mm"), via `HFEMAndHFHADLinker.cc` line 35. ECAL:HCAL:
  `ECALAndHCALLinker.cc` lines 39-43, `params` lines 115-120. GSF:HCAL: `GSFAndHCALLinker.cc` lines 34-39, `params`
  lines 168-170 (no KD-tree, no limit).
- 2177 links; TRACK:HCAL 1250, TRACK:ECAL 70; HCAL only 1159, ECAL+HCAL 54, ECAL only 16, none 466; 72/75/80/100 %;
  four tracks with 9-13 HCAL links; ECAL 49 of 201 (131.26 of 357.18), HCAL 170 of 197 (2650.11 of 2701.90); HF 556
  pairs (662 - 556 = 106 EM, 693 - 556 = 137 HAD alone); no ECAL beyond 2.5: `pfblocks` section 2. "Two thirds of the
  ECAL energy" not behind tracks: (357.18 - 131.26)/357.18 = 0.63.
- Table `tab:20_links`: `pfblocks` section 2 (the table of links, and `TRACK:HO 1 ... 0.0864`).
- The worked example: `pfblocks` section 2, "worked example" (ClosestApproach z 3.090, eta -1.5444, phi -2.0813;
  ECALEntrance R 144.9, z -320.9, eta -1.5358, phi -2.1433; ECALShowerMax phi -2.1450, 9.59 cm deeper; HCALEntrance z
  -400.5, phi -2.1587; HCALExit z -554.1, phi -2.1883; ECAL 3.54 GeV, 2 crystals, eta -1.5222, phi -2.1452, 1.250,
  distance 0.0138; HCAL point eta -1.5381, phi -2.1616; HCAL 36.77 GeV, 21 cells, eta -1.5923, phi -2.1627, distance
  0.0542). The electron 28.31 GeV to ECAL 23.35 at 0.0005; the pi- of 17.97 GeV: ECAL 10.31 at 0.036, HCAL 29.11 at
  0.079: `pfblocks` section 2 (the tracks of the b jet; "the nearest clusters"). The pi- from the K0S: chapter 16
  (section 16_truth); the photon of 44.3 GeV: chapter 18.
- Figure `fig:20_links`: page 2.

### Step 2, yellow: a soft conversion leg keeps every HCAL cluster it crosses (release CMSSW_15_0_5)

- `KDTreeLinkerTrackHcal.cc` line 257 (`if (nMaxHcalLinksPerTrack_ < 0. || trackElt->isLinkedToDisplacedVertex())`);
  `PFBlockElementTrack.h` lines 51-55 (`kSecondaryMask = T_FROM_DISP | T_FROM_GAMMACONV | T_FROM_V0`), 62
  (`isLinkedToDisplacedVertex`). `GSFAndHCALLinker.cc` lines 34-39, `params` lines 168-170 (GSF:HCAL, no limit).
- The four legs (pT 0.27-0.62, 9-13 links, clusters up to eta 2.89), the HCAL points (the leg at eta 0.35: endcap face
  z +400.5, eta 1.978; the leg at eta 1.95: exit R 8.2, eta 4.901, window + 0.405), the three GSF tracks (8, 10, 9
  links), 5192 blocks, the largest 95 (four of the five large blocks gone: 255, 187, 130, 126): script "The tracks and
  GSF tracks with many HCAL links". "Too soft to reach the barrel calorimeters": a helix of pT 0.62 GeV in 3.8 T has
  a radius of 0.62/(0.3 x 3.8) m = 0.54 m; the HCAL entrance it gets is on the endcap face (`BaseParticlePropagator.cc`
  lines 484-495: the HB cylinder missed, success 2, then the HE surface).
- The looper special case: `TrackAndHCALLinker.cc` lines 89 (`dRHCALEx = tkAtHCALEx.position().R()`), 112-122 (the
  comment "A looper can exit the barrel inwards and hit the endcap", `if (dRHCALEx < tkAtHCALEnt.position().R())`, the
  `LogWarning`). `position()` is a `math::XYZPoint`, whose `R()` is the distance from the origin in 3D (`Rho()` is the
  radius). The script: 554.2 against 403.0 cm, 563.0 against 416.1, 555.8 against 403.0: "no" for all three. The RECO
  log `15_CaloHit/out/step7_RECO_15_CaloHit.log` has no "Special case" line (`grep -c`: 0), as expected.

### Step 2, yellow: in FWLite, positionREP() of a PF cluster is zero (release CMSSW_15_0_5)

- `LinkByRecHit.cc` lines 28-29 (`cluster.positionREP().Eta()`, `.Phi()`); `classes_def_2.xml` line 13 (`<field
  name="posrep_" transient="true"/>` for `reco::PFCluster`; no ioread rule restores it, the only one in the file is
  for `PFRecHit`). 201 of 201, the hardest 23.35 GeV at eta() -1.5573: script "positionREP()". The scripts of the
  chapter use `eta()`, `phi()` (`pfBlocks_20_PFBlock.py`, class `Elem`).
- The TODO "Check if cluster positionREP() is valid ?" in `KDTreeLinkerTrackEcal.cc` line 239,
  `KDTreeLinkerTrackHcal.cc` line 247, `KDTreeLinkerPSEcal.cc` line 232 (not quoted in the text).

### Step 2, red: the tracks linked to the HF keep every cluster they touch (release CMSSW_15_0_5)

- `particleFlowBlock_cfi.py` lines 40-65, 59; the diff of `particleFlowBlock` (the two linkers). `InitialStep_cff.py`
  lines 385, 417-418. `PFTrackTransformer.cc` line 220. `BaseParticlePropagator.cc` lines 505-526 (400.0, 1114.95;
  cos^2 theta 0.99014 to 0.9998755). `TrackAndHCALLinker.cc` lines 22-29 (VFcalEntrance without exit allowed).
  `KDTreeLinkerTrackHcal.cc` lines 78 (0.2), 205-206 (envelope 0.2 x (1.5 + 0.5) = 0.4 without exit), 235-239 (half of
  `rhsize x (1.5 + 0.5/n)`: 1 cell for n = 1, 0.75 for large n), 162 (region -3..3); `KDTreeLinkerAlgo.h` lines
  151-166. HFEM 662, HFHAD 693, no track link, 18 blocks of the bbar jet: `pfblocks` sections 1-3.
- This box is the home of the statement of chapter 22 (PUMit) that the Phase-2 PF block can link tracks to the HF
  (its V1 text cites `sec:19_phase2`): in V2 it is this red box, in section `sec:20_links`.

### Step 2, red: the surfaces and tolerances of the links are constants of the first releases (release CMSSW_15_0_5)

- `BaseParticlePropagator.cc` lines 420-421, 440 (preshower 303.353, 307.838; "New position of the preshower as of
  CMSSW_1_7_X"), 454-457 ("Geometry taken from CMS ECAL TDR"; 129.0, 320.9), 480-491 (HCAL; "Geometry taken from
  CMSSW_3_1_X xml (Sunanda)"), 536 (263.9, 554.1), 468-471 and 497-500 (no success beyond eta 3), 461 (eta 1.479).
- `LinkByRecHit.cc` lines 238-254 ("blown up by 50% (HCAL) to 100% (ECAL) to include cracks & gaps"), 183-196 ("PJ -
  10-May-09", |z| 300), 366-369 (0.19, 6.1); `KDTreeLinkerTrackEcal.cc` lines 162, 199-203; `ECALAndHCALLinker.cc`
  lines 39 (`minAbsEtaEcal`), 43 (`dist < 0.2`). No python parameter for any of them: the linker parameters of
  `params` lines 86-183 are only `useKDTree`, the trajectory layers, `nMaxHcalLinksPerTrack`, `minAbsEtaEcal`,
  `useConvertedBrems`, `SuperClusterMatchByRef`. D110 has only the barrel ECAL: `GeometryExtendedRun4D110Reco_cff.py`
  lines 22-31.

### Step 3: the blocks

- `PFBlockAlgo.cc` lines 148-170 (the pair loop: `qu.connected`, the skip of kinds without a linker, `linkPrefilter`,
  `testLink`, `qu.unite`), 217-259 (`packLinks`). Every element in exactly one block: `ledger` section 1.
- 5150 blocks, 4454 of one element, 589 of two, up to 35, then 95, 126, 130, 187, 255; by content 3583, 799 (40821.59),
  462 (497.89), 148 (212.37), 30 (53.72), 92 (3326.10), 24 (3004.88), 12 (70.84): `pfblocks` section 3. The largest:
  177 tracks, 21 HCAL clusters of 388.5 GeV, |eta| 0.34-2.89 (of its ECAL and HCAL clusters): `pfblocks` section 3,
  `block 192`. HCAL endcap clusters of up to 280 cells (rec-hit fractions), 10 to 26 tracks linked: the six `HCAL
  cluster of block` lines. The rings: chapter 19.
- The b jet: 28 blocks; block 4242 (22 elements; tracks 87.49, ECAL 28.33, HCAL 29.11; the K- of 1.59 GeV, collision
  20, at 0.2095); block 148 (8 elements; 52.56, 4.24, 36.77; the positron 9.08, pdg -11, and three pions 3.44, 5.84,
  1.85); the ECAL-only blocks 15.48, 10.31, 6.02, 5.70, 5.19; the pi- of 17.97 alone; blocks 121 (7 in the cone), 280
  (2), 96 (1): `pfblocks` sections 3 and 4.
- The bbar jet: 18 blocks, 16 pairs, the largest 1894.35, total 3230.26, 149.99 GeV of E_T in the cone: `pfblocks`
  section 3, `ledger` section 3.
- What the blocks hand on: `ledger` section 3 (245.31, 90.41, 156.89; 66.08, 62.01; 117.8 (80.3); bbar 149.99 for
  115.9); `pfblocks` section 4 (29 tracks: 8 signal 50.04, 20 pileup 15.37, 1 none 0.67; 7 of 28 blocks mixed; 44 of
  76).
- Figures `fig:20_blocks`, `fig:20_hf`, `fig:20_etaphi`: pages 3, 4, 6 (`block_20_PFBlock.log`).

### Step 3, red: Phase-2 brings a time into the block, and no link uses it (release CMSSW_15_0_5)

- `particleFlowBlock_cfi.py` lines 80-105 (`phase2_timing_layer`), 88-90 (the GSF comments); the diff of
  `particleFlowBlock` (the importer with `tofPID`, `mtdQualMVA`, threshold 0.5). `TrackTimingImporter.cc` lines 59-69
  (track: time if `mtdQualMVA > 0.5`, else `setTime(0., -1.)`), 75-84 (GSF: only if the map holds the GSF product).
- `particleFlowClusterECAL` with `inputECAL = particleFlowTimeAssignerECAL` in Phase-2: "The Phase-2 comparison". No
  other importer calls `setTime` (`grep -n setTime $P/PFProducer/plugins/importers/*.cc`: only
  `TrackTimingImporter.cc`). `PFBlockElement.h` lines 51 (`time_(0.f), timeError_(-1.f)`), 128 (`isTimeValid`:
  `timeError_ >= 0`). No time in the linkers, KD-trees, `LinkByRecHit.cc`, `PFBlockAlgo.cc` (the `grep` of Step 3, "The
  commands"). `PFAlgo.cc` lines 3189-3191, 3337.
- 44 of 76 blocks, block 4242 and its K- of collision 20: `pfblocks` section 4.

### Step 3, red: busier cells make larger blocks, and the pairs grow as their square (release CMSSW_15_0_5)

- 255, 187, 130, 126, 95: `pfblocks` section 3. The lower Phase-2 barrel thresholds: chapter 19 (not verified here).
- `PFBlockAlgo.cc` lines 148-170. 1695 x 1694 / 2 = 1 435 665 TRACK:TRACK pairs at most (fewer are asked: the pairs
  already in one group are skipped). Three times the elements: 3^2 = 9 times the pairs (arithmetic; 200/64 = 3.1).

### Moved, condensed or dropped from the V1 chapter

- Section removed: "Ledger and display" (`sec:20_ledger`, table `tab:20_ledger`). Its part 1 (the energy of the
  inputs and the elements) is the paragraph "The energy" of Step 1 and the Step 1 take-away; its parts 2 and 3 (the
  blocks of the jets, track pT against calorimeter E_T, the truth) are the paragraph "What the blocks hand on" of Step 3
  and its take-away. The display `fig:20_etaphi` moved into Step 3 (it shows the large blocks), label kept.
- Section removed: "Open problems for Phase-2" (`sec:20_phase2`), now red boxes: the opening (the comparison, the three
  modifiers) -> the first sentences of the Step 1 red box 1 and "The Phase-2 comparison" here; paragraph 1 (the endcap
  to TICL) -> Step 1 red 1; paragraph 2 (the track-HF links) -> Step 2 red 1, in `sec:20_links`; paragraph 3 (surfaces
  and tolerances) -> Step 2 red 2, its last part (large blocks, the pair loop) -> Step 3 red 2; paragraph 4 (the time)
  -> Step 3 red 1; paragraph 5 (the Run-2 numbers) -> Step 1 red 2 (the track test, the superclusters), and its
  `ECAL:HCAL` part -> Step 2 red 2 (`nMaxHcalLinksPerTrack` stays in Step 2 red 1, by contrast).
- Condensed: B1 (the table `tab:20_glance` dropped; its content is in the take-aways); B2 (the small job explained in
  Step 1 and in this companion); the Phase-2 paragraphs (a few clauses shortened to keep each box under half a page).
- Labels removed: `sec:20_step1`, `sec:20_step2`, `sec:20_step3` (renamed `sec:20_elements`, `sec:20_links`,
  `sec:20_blocks`), `sec:20_ledger`, `sec:20_phase2`, `tab:20_glance`, `tab:20_ledger`. Kept: `ch:20_PFBlock`,
  `fig:20_chain`, `tab:20_elements`, `fig:20_elements`, `tab:20_links`, `fig:20_links`, `fig:20_blocks`, `fig:20_hf`,
  `fig:20_etaphi`. No other chapter cited a `sec:`, `tab:` or `fig:` label of chapter 20.
- New: the plain-words box "A KD-tree in plain words" (the one of Step 1 got a title); the yellow boxes (the displaced
  iteration; the soft conversion legs, with the blocks recomputed without their extra links and the looper special
  case; `positionREP()` in FWLite); the surfaces of the extrapolation in Step 1; `GSF:HCAL` in the list of linkers.
- Pointers changed: `sec:19_topo` and `sec:19_phase2` -> `chapter~\ref{ch:19_PFCluster}` (the HCAL endcap clusters that
  run round in phi; the lower Phase-2 barrel thresholds, twice; the hardcoded Phase-2 HCAL thresholds of the
  supercluster H/E). The V1 citation of `sec:19_phase2` for the input of `particleFlowClusterECAL` and for the time of
  the Phase-2 ECAL clusters is replaced by the comparison of this chapter (`inputECAL = particleFlowTimeAssignerECAL`),
  and the one for `pfTICL` by the TICL sources quoted in the box. `chapter~21` written as `chapter~\ref{ch:21_PFCand}`.
- Corrected against V1:
  - the endcap ECAL test: V1 "the corners of the crystal are pushed out by 1 + 0.5/(n min(1, pT/2)) times their distance
    from its centre" read as if the corner ends at that distance; each corner is moved outward by that many times its
    distance, so it ends at 2 + 0.5/(n min(1, pT/2)) times it (`LinkByRecHit.cc` lines 304-308);
  - the large blocks: V1 "every track that points at one [HCAL endcap cluster] joins its block ... joined by the
    conversion legs of step 2 that link several clusters" -> the endcap clusters make blocks of tens of tracks, and the
    four conversion legs and three GSF tracks with many HCAL links tie four of the five large blocks together (script);
  - "The five large blocks are all at |eta| from 2 to 2.9" -> they sit around the HCAL endcap; the largest has
    clusters down to |eta| = 0.34;
  - "Four tracks have 9 to 13 HCAL links each: legs of conversions, for which the rule of the nearest cluster does not
    hold" kept, with the reason (`isLinkedToDisplacedVertex` includes `T_FROM_GAMMACONV`) and the GSF tracks added;
  - the comparison: V1 "differ by three modifiers ... (`phase2_timing_layer`, lines 80-105)" kept; V1 companion
    "`phase2_timing` / `phase2_timing_layer` lines 67-105": only the timing-layer version is effective (above).
- Dropped as not re-verified here or not needed: the V1 per-module dump files (`p2mods/`, `r3mods/`) and their line
  numbers (replaced by the python comparison); the `cmsDriver.py --no_exec` commands of V1 (the global tags they
  named are not needed by any box: the block reads no payload of its own apart from `HcalPFCutsRcd` in the supercluster
  importer, chapter 19); "the GSF tracks ... `TrackTimingImporter.cc`, line 77" (now lines 75-84).
- Not changed (outputs stay as they are): `run_20_PFBlock.sh` (header) and `pfBlocks_20_PFBlock.py` (docstring) still
  name the V1 rules ("Rule L1", "Rule H", "Rule E"), and `blockPages_20_PFBlock.py` calls the page `etaphi` "the
  ledger"; the page `sizes` is not used in the text.
- Not verifiable here: what the Phase-2 settings would do to our event (no Phase-2 job: the boxes say "would" and
  "could"); the CPU time of `PFBlockAlgo` at 200 collisions (only the pair loop is described); the HF cell sizes (the
  tolerance is given in units of a cell); whether the RECO job would print a `LogWarning` of the linker at all (its
  log has none, and none was expected).
