# [E+-] Chapter 21, PFCand: technical companion

The technical companion of `doc/chapter/chapter_21_PFCand.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file the chapter reads, and every number the chapter quotes with its source. All
commands are run from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd
JitJetSW/Journey/test`, `$J` is `$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under
`$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch), written `R=$CMSSW_RELEASE_BASE/src` below.

What is new here and explained here: the particle-flow algorithm `PFAlgo` (module `particleFlowTmp`, `PFProducer`) and
its five ingredients, the muons of `PFMuonAlgo`, the e/gamma selection `PFEGammaFilters` (the PF electron and photon
networks), the charged hadrons and the rejection of tracks, the hadron calibration `PFEnergyCalibration` with the
payload `PFCalibrationRcd`, the neutral excess (photons, neutral hadrons), the HF candidates, the post-cleaning
(muons, HF), and `particleFlow` (`PFLinker`). Explained elsewhere and only pointed to: the reconstruction job and its
`cmsDriver.py` command: `chapter_15_CaloHit.md`; the tracks and their iterations: `chapter_16_Track.md`; the vertices
and the truth of the tracks (the dump `dump_17_Vertex.root`): `chapter_17_Vertex.md`; the muons, the GSF tracks and the
superclusters: `chapter_18_Lepton.md`; the PF clusters, seeds and thresholds: `chapter_19_PFCluster.md`; the elements,
links and blocks, and the extrapolated tracks `pftrack_20_PFBlock.root`: `chapter_20_PFBlock.md`.

History of the outputs: the files of `test/21_PFCand/out/` were made on 12 December 2026 (the `conddb` log of
`pfcalib_21_PFCand.log` is dated 2026-12-12 09:48) and are unchanged by the V2 rewrite (13 December 2026). The V1
version of this chapter (one section "From blocks to particles" with five subsections, a ledger section and an "Open
problems for Phase-2" section) is in the git history; what moved where is listed at the end. The 2025 against Phase-2
comparison of the red boxes was redone without `cmsDriver.py`: both module lists were built and dumped with python (see
"The Phase-2 comparison" under Step 1). Several numbers are new in V2 and come from the short scripts of "Our analysis
code" (Steps 2, 3 and 5): the tracks by iteration and the `displacedRegionalStep` tracks one by one, the calibration
near its protection threshold, the post-cleaning lists, the evaluation of the Phase-2 payload (redone).

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>(the RECO job of chapter 15)"] --> cands
  cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> part["params_21_PFCand.txt"]
  gt["global tag 150X_mcRun3_2025_realistic_v1<br/>PFCalibrationRcd"] --> cdb["conddb list / dump"] --> xml["pfcalib_21_PFCand.xml"]
  xml --> calib["21_PFCand/calibFunctions_21_PFCand.py<br/>(energyEmHad in python)"]
  reco --> calib
  calib --> cf["calibfunc_21_PFCand.txt"]
  pft["20_PFBlock/out/pftrack_20_PFBlock.root<br/>(extrapolated tracks)"] --> cands["21_PFCand/pfCands_21_PFCand.py<br/>(FWLite; blocks with the code of chapter 20)"]
  truth["17_Vertex/out/dump_17_Vertex.root<br/>(tree trk: the truth of the tracks)"] --> cands
  cands --> num["pfcands_21_PFCand.txt, ledger_21_PFCand.txt<br/>balance_21_PFCand.txt, calib_21_PFCand.txt"]
  num --> pages["21_PFCand/candPages_21_PFCand.py<br/>(common/recoDisplay.py)"]
  xml --> pages
  reco --> pages
  pages --> pdf["cand_21_PFCand.pdf (6 pages)<br/>cand_21_PFCand_{types,bjet,balance,calib,hf,etaphi}_run1_event1.png"]
  reco --> next["chapters 22-29 (PUMit, jets, MET, MiniAOD, NanoAOD)"]
```

No job of its own: the candidates are made in the offline reconstruction, one `cmsRun` job run in chapter 15; this
chapter prints the parameters of the modules it explains, dumps the payload of the hadron calibration and reads the
products with FWLite.

### How to run

    ./21_PFCand/run_21_PFCand.sh

`run_21_PFCand.sh` takes `PU`, `BUNCHES`, `YEAR=2025`, `EVENT=1:1:1`, `CONDITIONS` and `ERA` from
`common/jitjet_common.sh`; the common switches `RUN=0` (only print the inputs) and `ANALYZE=0` (skip the analysis).
Its inputs come through `jitjet_prev`: `15_CaloHit/out/step7_RECO_15_CaloHit.root`, `20_PFBlock/out/pftrack_20_PFBlock.root`
and `17_Vertex/out/dump_17_Vertex.root`. It runs, in `21_PFCand/out/`:

    python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py particleFlowTmp particleFlow \
      particleFlowEGamma gedGsfElectrons gedPhotons > params_21_PFCand.txt
    conddb --nocolors list 150X_mcRun3_2025_realistic_v1 | awk '$1 == "PFCalibrationRcd" && $2 == "-"'   # PFCalibration_Run3_2024_offline_v1
    conddb --nocolors list PFCalibration_Run3_2024_offline_v1      # one IOV from run 1: payload 6515b419c286290aa372774a8ee2f63a330851b0
    conddb --nocolors dump 6515b419c286290aa372774a8ee2f63a330851b0 > pfcalib_21_PFCand.xml
    python3 21_PFCand/calibFunctions_21_PFCand.py pfcalib_21_PFCand.xml <RECO file> > calibfunc_21_PFCand.txt
    python3 21_PFCand/pfCands_21_PFCand.py <RECO file> <pftrack_20_PFBlock.root> <dump_17_Vertex.root> \
      ledger_21_PFCand.txt > pfcands_21_PFCand.txt
    python3 21_PFCand/candPages_21_PFCand.py <RECO file> pfcalib_21_PFCand.xml balance_21_PFCand.txt \
      calib_21_PFCand.txt cand_21_PFCand.pdf "<label>" > cand_21_PFCand.log

### The scripts

- `common/recoParams.py`: the effective parameters (after the era modifiers) of the modules named, from the python
  configuration of the RECO job.
- `21_PFCand/calibFunctions_21_PFCand.py`: reads the 20 formulas of the payload (`TFormula`, with the result codes of
  `CondFormats/PhysicsToolsObjects/interface/PerformanceResult.h`, 3001 `PFfa_BARREL` ... 3024 `PFfdEta_ENDCAPEH`) and
  redoes `PFEnergyCalibration::energyEmHad` (`R/RecoParticleFlow/PFClusterTools/src/PFEnergyCalibration.cc`, lines
  195-295) line by line: t = max(t_in, e + h), nothing below 1 GeV; the barrel (|eta| < 1.48) and endcap functions; the
  protection (a or b < -0.25: no calibration); the new t; the eta corrections (endcap: powers of |eta| - 1.5); the
  offsets threshE = 3.5 and threshH = 2.5 GeV (`PFEnergyCalibration.h`, lines 160-161). Its functions `load(xml)` and
  `energy_em_had(F, t_in, e, h, eta)` (returns the calibrated e, h and a note) are used by the short scripts of Step 3.
  It prints the functions, the threshold of the protection, a hadron alone at five values of |eta|, the two blocks of
  the b jet, and the check against the job: every neutral hadron of `particleFlow` with no track among its elements is
  calibrated again (t = -1, the HO energy added to the HCAL energy since `useHO = True`) and compared with
  `ecalEnergy() + hcalEnergy() + hoEnergy()`.
- `21_PFCand/pfCands_21_PFCand.py` (FWLite; it imports `load` and `CONE` of `20_PFBlock/pfBlocks_20_PFBlock.py`): the
  candidates by kind (`particleId()`: 1 h, 2 e, 3 mu, 4 gamma, 5 h0, 6 h_HF, 7 egamma_HF) and their elements
  (`elementsInBlocks()`: the key of the block, the index of the element); section 1 the candidates and the elements in
  no / one / several candidates; section 2 the muons and the network scores of the electrons; section 3 the charged
  hadrons against their tracks, the dropped tracks by iteration and link, the block balance (the tables
  `balance_21_PFCand.txt` and `calib_21_PFCand.txt` for the pages) and the blocks of the b jet; section 4 the calibration
  of the two blocks of the b jet (at the eta of their HCAL cluster) and the test of `PFAlgo`
  (`neutralHadronEnergyResolution` x `nSigmaHCAL`); section 5 the photons and neutral hadrons by origin (a neutral
  candidate made from an excess lists the tracks of its HCAL cluster among its elements; one made from a cluster without
  a track does not) and region, and the b jet against the stable particles of the signal (`genParticles`, status 1),
  with the tracking particle of each charged hadron (tree `recoDump/trk` of the dump of chapter 17: `frac` = 0 means no
  particle; collision 0 of crossing 0 is the signal); section 6 the HF candidates. `ledger_21_PFCand.txt`: the energy
  in and out, the candidates by kind, the two jets.
- `21_PFCand/candPages_21_PFCand.py` (`common/recoDisplay.py`) draws `cand_21_PFCand.pdf`, pages 1 `types`, 2 `bjet`,
  3 `balance`, 4 `calib`, 5 `hf`, 6 `etaphi`, and their PNGs `cand_21_PFCand_<page>_run1_event1.png`. The .tex includes
  the simple plots as PDF pages (3, 4, 6) and the dense eta-phi displays as PNG (`types`, `bjet`, `hf`).

The short scripts behind the numbers that are not in these outputs are given in the steps below ("Our analysis
code"); each is a copy-pastable `python3 - <args> <<'EOF' ... EOF` block, run from `test/`, with its output.

## Step 1: muons and electrons first

```mermaid
flowchart LR
  blk["particleFlowBlock<br/>(chapter 20)"] --> pft
  mu["muons1stStep<br/>MuonIdProducer (chapter 18)"] --> pfmu["PFMuonAlgo<br/>RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc"]
  pfmu --> pft["particleFlowTmp<br/>PFProducer / PFAlgo<br/>RecoParticleFlow/PFProducer"]
  blk --> egm["particleFlowEGamma<br/>PFEGammaProducer"]
  egm --> ele["gedGsfElectronsTmp, gedPhotonsTmp<br/>(EleDNNPFid, PhotonDNNPFid)"]
  ele --> fin["gedGsfElectrons, gedPhotons"]
  fin --> filt["PFEGammaFilters<br/>passElectronSelection / passPhotonSelection"]
  egm --> filt
  filt --> pft
  pft --> link["particleFlow<br/>PFLinker"]
  fin --> link
```

### The commands

    grep -n "electron_\|photon_\|useElePFidDnn\|usePhotonPFidDnn\|useEBModelInGap\|muon_HCAL\|muon_ECAL\|muon_HO" 21_PFCand/out/params_21_PFCand.txt
    sed -n 13,34p $R/RecoParticleFlow/PFProducer/python/particleFlow_cff.py     # the DNN thresholds (electrons, photons)
    sed -n 44,49p $R/RecoParticleFlow/PFProducer/python/particleFlow_cff.py     # run3_common: "Activate Egamma PFID with DNN for Run3"
    sed -n 15,17p $R/RecoParticleFlow/PFProducer/src/PFEGammaFilters.cc         # ecalBarrelMaxEtaWithGap 1.566, NoGap 1.485
    sed -n 160,233p $R/RecoParticleFlow/PFProducer/src/PFEGammaFilters.cc       # passElectronSelection: DNN 182-203, TODO 202-203, legacy 204-231
    sed -n 455,467p $R/RecoParticleFlow/PFProducer/src/PFEGammaFilters.cc       # passGsfElePreSelWithOnlyConeHadem
    sed -n 23,41p $R/RecoEgamma/EgammaElectronProducers/python/gedGsfElectrons_cfi.py   # EleDNNPFid model files
    sed -n 57,61p $R/RecoEgamma/EgammaElectronProducers/python/gedGsfElectrons_cfi.py   # run3_common: enabled = True
    sed -n 17,24p $R/RecoEgamma/EgammaPhotonProducers/python/gedPhotonSequence_cff.py   # PhotonDNNPFid model files
    sed -n 58,62p $R/RecoEgamma/EgammaPhotonProducers/python/gedPhotonSequence_cff.py   # run3_common: enabled = True
    sed -n 60,72p $R/RecoEgamma/ElectronIdentification/src/ElectronDNNEstimator.cc      # input names (64 dr03TkSumPt, 69-70 PF cluster iso)
    sed -n 112,122p $R/RecoEgamma/ElectronIdentification/src/ElectronDNNEstimator.cc    # their values (115, 120-121)
    sed -n 33,42p $R/RecoEgamma/PhotonIdentification/src/PhotonDNNEstimator.cc          # trkSumPtHollowConeDR03, Ecal/HcalPFClusterIso
    sed -n 23p $R/Configuration/Eras/python/Era_Phase2_cff.py                           # Phase2 = Run3_noMkFit.copyAndExclude([...])
    sed -n 20,32p $R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py   # SelectedCalos: no EcalEndcap, no EcalPreshower
    sed -n 31,38p $R/RecoEgamma/EgammaElectronProducers/python/gsfElectrons_cfi.py      # ecalDrivenGsfElectronsHGC
    sed -n 141,143p $R/RecoEgamma/EgammaPhotonProducers/python/photons_cfi.py           # photonsHGC
    sed -n 11,12p $R/RecoParticleFlow/PFProducer/python/pfLinker_cff.py                 # phase2_hgcal: forceElectronsInHGCAL = True
    sed -n 73,77p $R/RecoParticleFlow/PFProducer/plugins/PFLinker.cc; sed -n 193,202p $R/RecoParticleFlow/PFProducer/plugins/PFLinker.cc

The parameters (`params_21_PFCand.txt`, `particleFlowTmp`): `muon_HCAL = (3, 3)`, `muon_ECAL = (0.5, 0.5)`, `muon_HO =
(0.9, 0.9)` (the expected energy of a muon and its width, GeV); `PFEGammaFiltersParameters`: `electron_iso_pt = 10`,
`useEBModelInGap = True`, `useElePFidDnn = True`, `usePhotonPFidDnn = True`, electron signal thresholds high pT barrel
0.068, endcap 0.056, low pT 0.075, |eta| 2.5-2.65 0.113604, beyond 0.118044; background thresholds 0.8, 0.75, 0.75,
0.7, 0.85; `electron_ecalDrivenHademPreselCut = 0.15`, `electron_maxElePtForOnlyMVAPresel = 50`, `endcapBoundary =
2.5`, `extEtaBoundary = 2.65`; `photon_MinEt = 10`, photon thresholds 0.22 (barrel), 0.35 (endcap).

#### The Phase-2 comparison

The red boxes compare the 2025 RECO configuration of chapter 15 with a Phase-2 process built in python with the era of
the default Phase-2 workflow `Run4D110` (`Phase2C17I13M9`, geometry `ExtendedRun4D110`, global tag
`150X_mcRun4_realistic_v1`, as in `chapter_18_Lepton.md`) and the loads of a RECO job; nothing runs. Each era is built
in its own python run (two eras cannot live in one process), the modules of this chapter are dumped
(`dumpPython()`, after all the era modifiers) and compared:

    d=/tmp/cmp21; mkdir -p $d
    for era in Phase2C17I13M9 Run3_2025; do python3 - $era $d <<'EOF'
    # the particle-flow and e/gamma modules of the RECO job for one era, built in python as cmsDriver.py would build them
    import sys, importlib, FWCore.ParameterSet.Config as cms
    era, d = sys.argv[1:3]
    geom = 'Configuration.Geometry.GeometryExtendedRun4D110Reco_cff' if era.startswith('Phase2') else 'Configuration.StandardSequences.GeometryRecoDB_cff'
    p = cms.Process('RECO', getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % era), era))
    for m in ('Configuration.StandardSequences.Services_cff', geom, 'Configuration.StandardSequences.MagneticField_cff',
              'Configuration.StandardSequences.RawToDigi_cff', 'Configuration.StandardSequences.Reconstruction_cff',
              'Configuration.StandardSequences.FrontierConditions_GlobalTag_cff'):
        p.load(m)
    p.reconstruction_step = cms.Path(p.reconstruction)
    run = set()
    class V:
        def enter(self, x):
            try: run.add(x.label_())
            except Exception: pass
        def leave(self, x): pass
    p.reconstruction_step.visit(V())
    for l in ('particleFlowTmp', 'particleFlowTmpBarrel', 'pfTICL', 'particleFlow', 'particleFlowBlock', 'particleFlowEGamma',
              'gedGsfElectronsTmp', 'gedGsfElectrons', 'gedPhotonsTmp', 'gedPhotons', 'muons1stStep', 'ecalDrivenGsfElectronsHGC', 'photonsHGC'):
        m = getattr(p, l, None)
        print('%-15s %-26s %-26s in the path: %s' % (era, l, m.type_() if m is not None else '-', l in run))
        if m is not None:
            open('%s/%s_%s.py' % (d, era, l), 'w').write(m.dumpPython())
    EOF
    done
    echo "== particleFlowTmp (2025) against particleFlowTmpBarrel (Phase-2)"; diff $d/Run3_2025_particleFlowTmp.py $d/Phase2C17I13M9_particleFlowTmpBarrel.py
    for l in particleFlow particleFlowEGamma gedGsfElectronsTmp gedGsfElectrons gedPhotonsTmp gedPhotons muons1stStep; do
      cmp -s $d/Run3_2025_$l.py $d/Phase2C17I13M9_$l.py && echo "== $l: the same" || { echo "== $l differs:"; diff $d/Run3_2025_$l.py $d/Phase2C17I13M9_$l.py; }
    done
    echo "== pfTICL (Phase-2)"; grep -E 'ticlCandidateSrc|energyFromRegression|isTICLv5|useMTDTiming|timingQualityThreshold|useTimingAverage|trackTime' $d/Phase2C17I13M9_pfTICL.py
    echo "== PFMuonAlgoParameters (2025) vs pfMuonAlgoParameters of pfTICL"
    diff <(sed -n '/PFMuonAlgoParameters = cms.PSet/,/^    ),/p' $d/Run3_2025_particleFlowTmp.py | tail -n +2) \
         <(sed -n '/pfMuonAlgoParameters = cms.PSet/,/^    ),/p' $d/Phase2C17I13M9_pfTICL.py | tail -n +2) && echo identical

prints

```
Phase2C17I13M9  particleFlowTmp            PFCandidateListMerger      in the path: True
Phase2C17I13M9  particleFlowTmpBarrel      PFProducer                 in the path: True
Phase2C17I13M9  pfTICL                     PFTICLProducer             in the path: True
Phase2C17I13M9  particleFlow               PFLinker                   in the path: True
Phase2C17I13M9  particleFlowBlock          PFBlockProducer            in the path: True
Phase2C17I13M9  particleFlowEGamma         PFEGammaProducer           in the path: True
Phase2C17I13M9  gedGsfElectronsTmp         GsfElectronProducer        in the path: True
Phase2C17I13M9  gedGsfElectrons            GEDGsfElectronFinalizer    in the path: True
Phase2C17I13M9  gedPhotonsTmp              GEDPhotonProducer          in the path: True
Phase2C17I13M9  gedPhotons                 GEDPhotonProducer          in the path: True
Phase2C17I13M9  muons1stStep               MuonIdProducer             in the path: True
Phase2C17I13M9  ecalDrivenGsfElectronsHGC  GsfElectronProducer        in the path: True
Phase2C17I13M9  photonsHGC                 GEDPhotonProducer          in the path: True
Run3_2025       particleFlowTmp            PFProducer                 in the path: True
Run3_2025       particleFlowTmpBarrel      PFProducer                 in the path: False
Run3_2025       pfTICL                     PFTICLProducer             in the path: False
Run3_2025       particleFlow               PFLinker                   in the path: True
Run3_2025       particleFlowBlock          PFBlockProducer            in the path: True
Run3_2025       particleFlowEGamma         PFEGammaProducer           in the path: True
Run3_2025       gedGsfElectronsTmp         GsfElectronProducer        in the path: True
Run3_2025       gedGsfElectrons            GEDGsfElectronFinalizer    in the path: True
Run3_2025       gedPhotonsTmp              GEDPhotonProducer          in the path: True
Run3_2025       gedPhotons                 GEDPhotonProducer          in the path: True
Run3_2025       muons1stStep               MuonIdProducer             in the path: True
Run3_2025       ecalDrivenGsfElectronsHGC  GsfElectronProducer        in the path: False
Run3_2025       photonsHGC                 GEDPhotonProducer          in the path: False
== particleFlowTmp (2025) against particleFlowTmpBarrel (Phase-2)
180c180
<     vetoEndcap = cms.bool(False)
---
>     vetoEndcap = cms.bool(True)
== particleFlow differs:
12c12
<     forceElectronsInHGCAL = cms.bool(False),
---
>     forceElectronsInHGCAL = cms.bool(True),
== particleFlowEGamma: the same
== gedGsfElectronsTmp: the same
== gedGsfElectrons: the same
== gedPhotonsTmp: the same
== gedPhotons: the same
== muons1stStep: the same
== pfTICL (Phase-2)
    energyFromRegression = cms.bool(True),
    isTICLv5 = cms.bool(False),
    ticlCandidateSrc = cms.InputTag("ticlTrackstersMerge"),
    timingQualityThreshold = cms.double(0.5),
    trackTimeErrorMap = cms.InputTag("tofPID","sigmat0"),
    trackTimeQualityMap = cms.InputTag("mtdTrackQualityMVA","mtdQualMVA"),
    trackTimeValueMap = cms.InputTag("tofPID","t0"),
    useMTDTiming = cms.bool(True),
    useTimingAverage = cms.bool(False)
== PFMuonAlgoParameters (2025) vs pfMuonAlgoParameters of pfTICL
identical
```

(each of the two parameter blocks compared last is 21 lines long; `dumpPython()` of `particleFlowTmp` is 181 lines.) The
2025 build is the configuration our job ran: the `particleFlowTmp` block of `params_21_PFCand.txt`, with its indentation
and blank lines removed, has the same 181 lines as `$d/Run3_2025_particleFlowTmp.py`:

    sed -n '/^-- particleFlowTmp/,/^-- particleFlow$/p' 21_PFCand/out/params_21_PFCand.txt | sed '1,2d;$d' | sed 's/^   //' | sed '/^$/d' > /tmp/job_pft.py
    diff <(sed '/^$/d' $d/Run3_2025_particleFlowTmp.py) /tmp/job_pft.py && echo same     # same

In the Phase-2 dumps, `ecalDrivenGsfElectronsHGC` has `EleDNNPFid.enabled = False`, and the `SuperClusterImporter` of
`particleFlowBlock` reads `particleFlowSuperClusterECALBarrel` and `particleFlowSuperClusterECALEndcapWithPreshower`, as
in 2025.

### Our analysis code

`pfCands_21_PFCand.py`, section 2: for every track element with `muonRef()` of the block, the kind of the candidate it
ends in and the truth of the track; the PF muons with `isGlobalMuon()`, `isTrackerMuon()`, `numberOfMatchedStations()`
and the HCAL energy of the candidate; for each candidate of `particleFlowEGamma`, the PF candidate it became (matched by
its GSF track) or "rejected"; for each `gedGsfElectrons`, `ecalDriven()`, `eSuperClusterOverP()`, `hadronicOverEm()`
and the scores `dnn_signal_Isolated() + dnn_signal_nonIsolated()` and `dnn_bkg_nonIsolated()`, tested with the
thresholds of `PFEGammaFilters` (pT against `electron_iso_pt`, |eta| against 1.566); the truth of the PF electrons'
tracks.

## Step 2: charged hadrons, the track replaces the calorimeter

```mermaid
flowchart LR
  blk["a block: HCAL cluster,<br/>its tracks, their ECAL clusters"] --> cal["calibrate ECAL + HCAL<br/>PFEnergyCalibration::energyEmHad (Step 3)"]
  cal --> cmp{"p - E against<br/>nsigma x resolution<br/>PFAlgo.cc 2193-2466"}
  cmp -->|"p >> E"| bad["rejectTracks_Bad (2297)<br/>errorScale x ptError > pt_Error"]
  bad --> s45["rejectTracks_Step45 (2361)<br/>pixelLessStep, tobTecStep"]
  s45 --> ch["charged hadrons<br/>(track momentum)"]
  cmp -->|"compatible"| avg["weighted average if dp/p > 0.1 (2483)"] --> ch
  cmp -->|"E >> p"| neu["excess (Step 4)"]
  neu --> ch
```

### The commands

    grep -n "nsigma_TRACK\|pt_Error\|factors_45\|dptRel_DispVtx\|rejectTracks\|pf_nsigma" 21_PFCand/out/params_21_PFCand.txt
    sed -n 1964,1977p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # dpt x errorScale (blowError), the key of associatedTracks
    sed -n 2293,2340p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # rejectTracks_Bad: worst first, stop at |key| < ptError_
    sed -n 2358,2384p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # rejectTracks_Step45: "drop all tracks from 4th and 5th iteration"
    sed -n 2459,2535p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # compatible (2462), weighted average (2483)
    sed -n 3375,3390p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # neutralHadronEnergyResolution, nSigmaHCAL
    sed -n 86,115p $R/RecoParticleFlow/PFTracking/src/PFTrackAlgoTools.cc   # errorScale: default 1E9
    sed -n 232,234p $R/RecoParticleFlow/PFTracking/src/PFTrackAlgoTools.cc  # step5: tobTecStep, pixelLessStep
    sed -n 163,190p $R/RecoParticleFlow/PFTracking/src/PFTrackAlgoTools.cc  # isFifthStep: tobTecStep and the default -> true
    sed -n 365,392p $R/RecoParticleFlow/PFTracking/plugins/PFElecTkProducer.cc   # pfTrackElec drops GSF tracks of a "fifth step" KF track
    sed -n 185,186p $R/RecoParticleFlow/PFTracking/plugins/PFElecTkProducer.cc   # useFifthStepFor{TrackerDriven,EcalDriven}Gsf default false
    sed -n 3478,3496p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc               # isFromSecInt: T_TO_DISP / T_FROM_DISP
    grep -c displacedRegionalStep $R/RecoParticleFlow/PFTracking/src/PFTrackAlgoTools.cc   # 0
    sed -n 117p $R/DataFormats/TrackReco/interface/TrackBase.h                 # displacedRegionalStep = 26
    sed -n 117,119p $R/RecoTracker/IterativeTracking/python/iterativeTkConfig.py
    sed -n 33p $R/Configuration/Eras/python/Era_Run2_2017_cff.py               # displacedRegionalTracking in the chain
    sed -n 47,62p $R/RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py   # Phase-2 merger, vetoEndcap
    sed -n 99,137p $R/RecoHGCal/TICL/plugins/PFTICLProducer.cc                 # four-momentum copied (101, 137)
    grep -n "track_min_eta\|track_max_eta" $R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc   # lines 620-621: 1.48, 3

The parameters (`params_21_PFCand.txt`): `nsigma_TRACK = 1`, `pt_Error = 1`, `factors_45 = (10, 100)`,
`dptRel_DispVtx = 10`, `rejectTracks_Bad = True`, `rejectTracks_Step45 = True`, `pf_nsigma_HCAL = 1`,
`pf_nsigma_ECAL = 0`, `useProtectionsForJetMET = True`, `usePFNuclearInteractions = True`, `usePFConversions = True`,
`usePFDecays = False`.

### Our analysis code

`pfCands_21_PFCand.py`, section 3 (the charged hadrons, the dropped tracks, the block balance, the blocks of the b jet).
The tracks by iteration and the `displacedRegionalStep` tracks (script "tracks by iteration", new in V2):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 17_Vertex/out/dump_17_Vertex.root <<'EOF'
    # the tracks of the PF blocks by iteration: how many end in no PF candidate; the displacedRegionalStep tracks one by one
    import sys, collections, ROOT
    sys.path.insert(0, 'common')
    import recoCommon as rc
    ev = rc.Event(sys.argv[1])
    blocks = ev.get('vector<reco::PFBlock>', 'particleFlowBlock')
    KIND = {1: 'h', 2: 'e', 3: 'mu', 4: 'gamma', 5: 'h0', 6: 'h_HF', 7: 'egamma_HF'}
    used = {}
    for c in ev.get('vector<reco::PFCandidate>', 'particleFlow'):
        for ref, i in c.elementsInBlocks():
            used.setdefault((ref.key(), i), KIND.get(c.particleId(), '?'))
    truth = {}
    tf = ROOT.TFile.Open(sys.argv[2])
    for e in tf.Get('recoDump/trk'):
        if e.frac > 0:
            truth[int(e.idx)] = (int(e.tpev), int(e.tpbx), int(e.tppdg))
    tf.Close()
    n, p, nd, pd = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    disp = []
    for ib in range(blocks.size()):
        blk = blocks[ib]
        els = blk.elements()
        for i in range(els.size()):
            el = els[i]
            if el.type() != ROOT.reco.PFBlockElement.TRACK:
                continue
            tk = el.trackRef()
            algo = ROOT.reco.TrackBase.algoName(tk.algo())
            n[algo] += 1; p[algo] += tk.p()
            dropped = (ib, i) not in used
            if dropped:
                nd[algo] += 1; pd[algo] += tk.p()
            if algo == 'displacedRegionalStep':
                hcal = any(els[j].type() == ROOT.reco.PFBlockElement.HCAL and blk.dist(i, j, blk.linkData()) > 0 for j in range(els.size()))
                ptk = sum(els[j].trackRef().p() for j in range(els.size()) if els[j].type() == ROOT.reco.PFBlockElement.TRACK)
                tp = truth.get(tk.key())
                who = 'no particle' if tp is None or tp[0] < 0 else ('signal' if tp[:2] == (0, 0) else 'pileup') + ' pdg %d' % tp[2]
                disp.append('  %-7s p %5.2f pT %4.2f sigma(pT) %.3f dxy %+6.3f | block %3d (%3d el., tracks p %6.2f, HCAL link %s) | %s'
                            % ('DROPPED' if dropped else 'in ' + used[(ib, i)], tk.p(), tk.pt(), tk.ptError(), tk.dxy(), ib, els.size(), ptk, hcal, who))
    for a, k in n.most_common():
        print('%-22s %4d tracks p %8.2f GeV | in no candidate %3d p %6.2f GeV' % (a, k, p[a], nd[a], pd[a]))
    print('all %d tracks, in no candidate %d, p %.2f GeV' % (sum(n.values()), sum(nd.values()), sum(pd.values())))
    print('the displacedRegionalStep tracks:')
    print('\n'.join(sorted(disp)))
    EOF

prints

```
initialStep             471 tracks p  1315.32 GeV | in no candidate   0 p   0.00 GeV
lowPtQuadStep           422 tracks p   500.69 GeV | in no candidate   0 p   0.00 GeV
highPtTripletStep       251 tracks p   944.95 GeV | in no candidate   3 p  54.96 GeV
lowPtTripletStep        215 tracks p   363.07 GeV | in no candidate   0 p   0.00 GeV
pixelLessStep           112 tracks p   268.76 GeV | in no candidate  35 p  91.48 GeV
detachedTripletStep      56 tracks p    99.08 GeV | in no candidate   2 p   3.15 GeV
tobTecStep               53 tracks p    87.99 GeV | in no candidate  16 p  24.22 GeV
duplicateMerge           42 tracks p   132.89 GeV | in no candidate   0 p   0.00 GeV
detachedQuadStep         26 tracks p    30.08 GeV | in no candidate   0 p   0.00 GeV
pixelPairStep            18 tracks p    68.94 GeV | in no candidate   0 p   0.00 GeV
displacedRegionalStep    14 tracks p    22.62 GeV | in no candidate   4 p   5.98 GeV
mixedTripletStep         13 tracks p    17.79 GeV | in no candidate   0 p   0.00 GeV
muonSeededStepInOut       2 tracks p    13.04 GeV | in no candidate   0 p   0.00 GeV
all 1695 tracks, in no candidate 60, p 179.79 GeV
the displacedRegionalStep tracks:
  DROPPED p  0.77 pT 0.72 sigma(pT) 0.009 dxy +0.455 | block 192 (255 el., tracks p 410.50, HCAL link True) | pileup pdg 211
  DROPPED p  1.07 pT 0.59 sigma(pT) 0.016 dxy +7.246 | block 280 (187 el., tracks p 458.96, HCAL link True) | no particle
  DROPPED p  1.43 pT 0.54 sigma(pT) 0.020 dxy -4.918 | block 280 (187 el., tracks p 458.96, HCAL link True) | pileup pdg -11
  DROPPED p  2.70 pT 0.66 sigma(pT) 0.025 dxy -0.924 | block 125 (  9 el., tracks p  30.63, HCAL link True) | signal pdg 211
  in h    p  0.74 pT 0.73 sigma(pT) 0.010 dxy -4.773 | block 508 (  4 el., tracks p   5.75, HCAL link True) | no particle
  in h    p  1.49 pT 0.77 sigma(pT) 0.018 dxy -0.063 | block 503 (  2 el., tracks p   1.49, HCAL link True) | no particle
  in h    p  1.52 pT 1.04 sigma(pT) 0.021 dxy +0.411 | block 309 (  4 el., tracks p   5.17, HCAL link True) | pileup pdg 321
  in h    p  1.62 pT 1.21 sigma(pT) 0.012 dxy -5.600 | block 445 (  4 el., tracks p   4.37, HCAL link True) | pileup pdg 211
  in h    p  1.67 pT 0.49 sigma(pT) 0.024 dxy -5.763 | block 504 ( 15 el., tracks p  30.97, HCAL link True) | pileup pdg -11
  in h    p  1.71 pT 1.61 sigma(pT) 0.018 dxy -6.337 | block 192 (255 el., tracks p 410.50, HCAL link False) | pileup pdg -11
  in h    p  1.72 pT 0.58 sigma(pT) 0.013 dxy -1.714 | block  68 (  8 el., tracks p  12.20, HCAL link True) | pileup pdg 211
  in h    p  1.76 pT 0.59 sigma(pT) 0.016 dxy +0.608 | block 448 (  5 el., tracks p   6.18, HCAL link True) | no particle
  in h    p  2.07 pT 1.57 sigma(pT) 0.021 dxy -0.367 | block 506 (  1 el., tracks p   2.07, HCAL link False) | no particle
  in h    p  2.32 pT 1.27 sigma(pT) 0.024 dxy +0.159 | block 507 (  1 el., tracks p   2.32, HCAL link False) | pileup pdg 211
```

The 60 tracks and 179.79 GeV are those of `pfcands_21_PFCand.txt`, section 3. The 9 dropped tracks that are not of
`pixelLessStep` or `tobTecStep` (3 `highPtTripletStep`, 54.96 GeV; 2 `detachedTripletStep`, 3.15 GeV; 4
`displacedRegionalStep`, 5.98 GeV; together 64.09 GeV) are the 7 "other iteration, linked to HCAL" (58.49 GeV), the 1
"no calorimeter link" (0.94 GeV) and the 1 "linked to ECAL only" (4.66 GeV) of section 3; the four
`displacedRegionalStep` tracks are all linked to the HCAL (script above), so they are among the 7.

## Step 3: the hadron calibration

```mermaid
flowchart LR
  gt["global tag 150X_mcRun3_2025_realistic_v1"] --> rcd["PFCalibrationRcd, label ''<br/>PFCalibration_Run3_2024_offline_v1<br/>payload 6515b419..."]
  rcd --> beg["PFProducer::beginRun<br/>setCalibrationFunctions (PFProducer.cc 218-228)"]
  beg --> fn["20 TFormula: a, b, c (barrel, endcap),<br/>eta corrections"]
  fn --> emhad["PFEnergyCalibration::energyEmHad<br/>PFEnergyCalibration.cc 195-295"]
  emhad --> chg["PFAlgo::createCandidatesHCAL (2137)<br/>t = track momenta"]
  emhad --> unl["createCandidatesHCALUnlinked (3001)<br/>t = raw energy"]
```

### The commands

    grep -n "useCalibrationsFromDB\|calibrationsLabel\|useHO" 21_PFCand/out/params_21_PFCand.txt
    sed -n 183,187p $R/RecoParticleFlow/PFProducer/plugins/PFProducer.cc; sed -n 218,228p $R/RecoParticleFlow/PFProducer/plugins/PFProducer.cc
    sed -n 16,17p $R/RecoParticleFlow/PFClusterTools/src/PFEnergyCalibration.cc       # "calibChrisClean.C ... bhumika Nov, 2018"
    sed -n 195,295p $R/RecoParticleFlow/PFClusterTools/src/PFEnergyCalibration.cc     # energyEmHad: 208 barrel, 215 protection, 222 new t,
                                                                                      # 225-236 eta corrections and offsets, 239-283 endcap, 286-292 e<0/h<0
    sed -n 160,161p $R/RecoParticleFlow/PFClusterTools/interface/PFEnergyCalibration.h    # threshE = 3.5, threshH = 2.5
    grep -n "phase1_2024_realistic'\|phase1_2025_realistic'" $R/Configuration/AlCa/python/autoCond.py   # lines 95, 107
    for gt in 150X_mcRun3_2024_realistic_v2 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1; do
      conddb --nocolors list $gt | awk '$1 == "PFCalibrationRcd" || $1 == "HcalRespCorrsRcd" || $1 == "HcalPFCutsRcd" {print $1, $2, $3}'; done
    for t in PFCalibration_Run3_2024_offline_v1 PFCalibration_Run3_2024_online_v1 PFCalibration_Run3_mc_offline PFCalibration_Run3Summer21_MC_hlt \
             HcalRespCorrs_2025_MOY_v3_mc HcalRespCorrs_2024_v1.0_mc HcalPFCuts_2025_mc HcalPFCuts_2023_V1.0_mc; do conddb --nocolors list $t | tail -1; done

give

```
150X_mcRun3_2024_realistic_v2: HcalPFCutsRcd - HcalPFCuts_2023_V1.0_mc | HcalRespCorrsRcd - HcalRespCorrs_2024_v1.0_mc
                               PFCalibrationRcd - PFCalibration_Run3_2024_offline_v1 | PFCalibrationRcd HLT PFCalibration_Run3_2024_online_v1
150X_mcRun3_2025_realistic_v1: HcalPFCutsRcd - HcalPFCuts_2025_mc | HcalRespCorrsRcd - HcalRespCorrs_2025_MOY_v3_mc
                               PFCalibrationRcd - PFCalibration_Run3_2024_offline_v1 | PFCalibrationRcd HLT PFCalibration_Run3_2024_online_v1
150X_mcRun4_realistic_v1:      PFCalibrationRcd - PFCalibration_Run3_mc_offline | PFCalibrationRcd HLT PFCalibration_Run3Summer21_MC_hlt
PFCalibration_Run3_2024_offline_v1  1  2024-03-07 16:10:47  6515b419c286290aa372774a8ee2f63a330851b0  PerformancePayloadFromTFormula
PFCalibration_Run3_2024_online_v1   1  2024-03-07 15:55:32  b1a3c654e88da59a1a2251cb634d258d70481950  PerformancePayloadFromTFormula
PFCalibration_Run3_mc_offline       1  2021-11-29 15:57:57  148f185229cd6fd81e9261fb57776478bbe7cb14  PerformancePayloadFromTFormula
PFCalibration_Run3Summer21_MC_hlt   1  2022-07-26 10:55:48  c02bb87d94dd5ea3ec199c876bc24f17b315adf6  PerformancePayloadFromTFormula
HcalRespCorrs_2025_MOY_v3_mc        1  2025-01-31 21:13:18  b3f74de24363b7f60d5de311828bd7d1b36867f9  HcalRespCorrs
HcalRespCorrs_2024_v1.0_mc          1  2023-11-28 17:18:13  d936bb82f0702af1eee99a5929f3a3de0028ba37  HcalRespCorrs
HcalPFCuts_2025_mc                  1  2024-11-13 05:21:00  1b6d1abaacc48988a98dc3ad099c18003426b00b  HcalPFCuts
HcalPFCuts_2023_V1.0_mc             1  2023-04-05 15:13:21  35418f79b9966c9607299c9cfb2484ccdf4a196f  HcalPFCuts
```

(the output condensed to one line per global tag and per tag; the columns of `conddb list <tag>` are since, insertion
time, payload, type.)

### Our analysis code

`calibFunctions_21_PFCand.py` (all of `calibfunc_21_PFCand.txt`); `pfCands_21_PFCand.py`, section 4. The calibration
near its protection threshold (script "protection", new in V2):

    python3 - 21_PFCand/out/pfcalib_21_PFCand.xml <<'EOF'
    # energyEmHad for a hadron seen by the HCAL alone (t = its raw energy) just above the protection threshold
    import sys
    sys.path.insert(0, '21_PFCand')
    import calibFunctions_21_PFCand as cf
    F = cf.load(sys.argv[1])
    for eta in (0.5, 1.2):
        for raw in (2.00, 2.03, 2.04, 2.05, 2.06, 2.10, 2.20, 2.30, 2.50, 3.00):
            e, h, note = cf.energy_em_had(F, -1., 0., raw, eta)
            print('|eta| %.1f raw %.2f -> %.3f (x %.3f) | %s' % (eta, raw, h, h / raw, note))
    EOF

prints

```
|eta| 0.5 raw 2.00 -> 2.000 (x 1.000) | barrel a 1.000 c -0.287 at t 2.00 (< -0.25: the protection, unchanged)
|eta| 0.5 raw 2.03 -> 2.030 (x 1.000) | barrel a 1.000 c -0.259 at t 2.03 (< -0.25: the protection, unchanged)
|eta| 0.5 raw 2.04 -> 2.602 (x 1.275) | barrel a 1.000 c -0.250 at t 2.04; eta corrections E -0.219 H -0.199
|eta| 0.5 raw 2.05 -> 2.586 (x 1.261) | barrel a 1.000 c -0.241 at t 2.05; eta corrections E -0.193 H -0.174
|eta| 0.5 raw 2.06 -> 2.571 (x 1.248) | barrel a 1.000 c -0.232 at t 2.06; eta corrections E -0.168 H -0.149
|eta| 0.5 raw 2.10 -> 2.523 (x 1.201) | barrel a 1.000 c -0.197 at t 2.10; eta corrections E -0.073 H -0.056
|eta| 0.5 raw 2.20 -> 2.464 (x 1.120) | barrel a 1.000 c -0.115 at t 2.20; eta corrections E 0.129 H 0.144
|eta| 0.5 raw 2.30 -> 2.471 (x 1.074) | barrel a 1.000 c -0.041 at t 2.30; eta corrections E 0.290 H 0.303
|eta| 0.5 raw 2.50 -> 2.615 (x 1.046) | barrel a 1.000 c 0.086 at t 2.50; eta corrections E 0.526 H 0.536
|eta| 0.5 raw 3.00 -> 3.296 (x 1.099) | barrel a 1.000 c 0.319 at t 3.00; eta corrections E 0.826 H 0.831
|eta| 1.2 raw 2.00 -> 2.000 (x 1.000) | barrel a 1.000 c -0.287 at t 2.00 (< -0.25: the protection, unchanged)
|eta| 1.2 raw 2.03 -> 2.030 (x 1.000) | barrel a 1.000 c -0.259 at t 2.03 (< -0.25: the protection, unchanged)
|eta| 1.2 raw 2.04 -> 2.757 (x 1.352) | barrel a 1.000 c -0.250 at t 2.04; eta corrections E -0.616 H -0.505
|eta| 1.2 raw 2.05 -> 2.734 (x 1.334) | barrel a 1.000 c -0.241 at t 2.05; eta corrections E -0.584 H -0.475
|eta| 1.2 raw 2.06 -> 2.713 (x 1.317) | barrel a 1.000 c -0.232 at t 2.06; eta corrections E -0.553 H -0.445
|eta| 1.2 raw 2.10 -> 2.638 (x 1.256) | barrel a 1.000 c -0.197 at t 2.10; eta corrections E -0.435 H -0.334
|eta| 1.2 raw 2.20 -> 2.524 (x 1.147) | barrel a 1.000 c -0.115 at t 2.20; eta corrections E -0.182 H -0.095
|eta| 1.2 raw 2.30 -> 2.491 (x 1.083) | barrel a 1.000 c -0.041 at t 2.30; eta corrections E 0.022 H 0.097
|eta| 1.2 raw 2.50 -> 2.581 (x 1.033) | barrel a 1.000 c 0.086 at t 2.50; eta corrections E 0.323 H 0.380
|eta| 1.2 raw 3.00 -> 3.219 (x 1.073) | barrel a 1.000 c 0.319 at t 3.00; eta corrections E 0.722 H 0.751
```

The Phase-2 payload against ours (script "Phase-2 payload"; the dump of the Phase-2 payload is not kept in `out/`):

    conddb --nocolors dump 148f185229cd6fd81e9261fb57776478bbe7cb14 > /tmp/pfcalib_phase2.xml    # PFCalibration_Run3_mc_offline
    python3 - /tmp/pfcalib_phase2.xml 21_PFCand/out/pfcalib_21_PFCand.xml <<'EOF'
    # a neutral hadron seen by the HCAL alone (t = its raw energy): the Phase-2 payload against ours
    import sys
    sys.path.insert(0, '21_PFCand')
    import calibFunctions_21_PFCand as cf
    for name, path in (('Phase-2 PFCalibration_Run3_mc_offline', sys.argv[1]), ('2025 PFCalibration_Run3_2024_offline_v1', sys.argv[2])):
        F = cf.load(path)
        print('%-40s' % name + ' '.join('%5.0f -> %6.2f' % (raw, cf.energy_em_had(F, -1., 0., raw, 0.5)[1]) for raw in (10., 20., 50., 100.)))
    EOF

prints

```
Phase-2 PFCalibration_Run3_mc_offline      10 ->  11.41    20 ->  21.51    50 ->  50.14   100 ->  96.78
2025 PFCalibration_Run3_2024_offline_v1    10 ->  12.07    20 ->  22.63    50 ->  53.54   100 -> 104.20
```

## Step 4: photons and neutral hadrons, the excess

```mermaid
flowchart LR
  ecal["ECAL cluster, no track"] --> ph["photon, corrected energy<br/>createCandidatesECAL (3026, 3057)"]
  hcal["HCAL cluster, no track"] --> h0["neutral hadron, calibrated (t = raw)<br/>createCandidatesHCALUnlinked (2827, 3001)"]
  exc["block: E - p > nsigma x resolution<br/>PFAlgo.cc 2538"] --> split{"excess / slopeEcal<br/>< raw ECAL? (2616)"}
  split -->|"yes"| ph2["photon = excess / slopeEcal"]
  split -->|"no"| both["photon = ECAL (e/gamma calibration)<br/>+ neutral hadron if > 1 GeV (2659)"]
```

### The commands

    sed -n 2125,2150p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # the calibration of the linked clusters (2137), slopeEcal (2144)
    sed -n 2538,2547p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # the excess, ePhoton = excess / slopeEcal, "This is a fuzzy case"
    sed -n 2614,2672p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # the split (2616), "still needs review" (2634), > 1 GeV (2659)
    sed -n 2995,3004p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # unlinked HCAL: energyEmHad(-1, ...), HF skipped (2998-3000)
    sed -n 3050,3062p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # unlinked ECAL: the corrected energy (3057)
    sed -n 3183,3192p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc     # setTime of the charged hadron (3189-3191)
    sed -n 3337p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc          # "*TODO* cluster time is not reliable at the moment ..."
    sed -n 1554,1565p $R/RecoParticleFlow/PFProducer/src/PFEGammaAlgo.cc
    sed -n 80,105p $R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py   # TrackTimingImporter (phase2_timing_layer)
    sed -n 169,201p $R/RecoHGCal/TICL/plugins/PFTICLProducer.cc       # times of pfTICL (176 MTD for charged; 195 the comment)

### Our analysis code

`pfCands_21_PFCand.py`, sections 4 (the neutral hadrons from an HCAL cluster without a track, the ten largest) and 5
(photons and neutral hadrons by origin and region; the b jet against the generator).

## Step 5: HF candidates and the cleaning

```mermaid
flowchart LR
  hfb["HF blocks: HFEM + HFHAD,<br/>HFHAD alone, HFEM alone"] --> hf["createCandidatesHF<br/>PFAlgo.cc 1609-: h_HF, egamma_HF"]
  hf --> list["the list of candidates"]
  list --> hfc["postHFCleaning = False<br/>(PFAlgo.cc 205)"]
  list --> muc["PFMuonAlgo::postClean (210)<br/>cosmics, mismeasured, fakes, punch-through"]
  list --> add["addMissingMuons (214)"]
  hfc --> out["particleFlowTmp + its lists Cleaned*, AddedMuonsAndHadrons"]
  muc --> out
  add --> out
```

### The commands

    grep -n "calibHF\|resolHF_square\|postHFCleaning\|postMuonCleaning\|minPtForPostCleaning\|pf_nsigma_HF" 21_PFCand/out/params_21_PFCand.txt
    sed -n 454,463p $R/RecoParticleFlow/PFProducer/plugins/PFProducer.cc   # calibHF_use false, coefficients 1; "EPJC 53(2008)139"; resolHF_square
    sed -n 200,215p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc            # post-cleaning: HF (205), muons (210), missing muons (214)
    sed -n 1480,1496p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc          # the HF excess over tracks (1483-1495)
    sed -n 1546,1561p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc          # the tracks of an HF block become charged hadrons
    sed -n 1604,1612p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc          # "traditional PF HF candidate creation" (1609)
    sed -n 3392,3412p $R/RecoParticleFlow/PFProducer/src/PFAlgo.cc          # hfEnergyResolution, nSigmaHFEM, nSigmaHFHAD
    sed -n 342,344p $R/RecoParticleFlow/PFProducer/interface/PFAlgo.h       # nSigmaEConstHCAL/HFEM/HFHAD = 100
    sed -n 41,65p $R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py   # phase2_tracker: TRACK:HFEM, TRACK:HFHAD links
    sed -n 620,631p $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc         # sumetPU_ = 0.0 (622)
    grep -n "sumetPU_ =" $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc     # line 622 only
    sed -n 825,856p $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc         # METX_ - pfc.px() (829-830, 851-852)
    sed -n 884p $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc; sed -n 899,920p $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc
    sed -n 943,972p $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc         # METX_ - pfc.pt(), METY_ - pfc.pt() (953-954)
    sed -n 1043,1064p $R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc       # the defaults
    sed -n 52,53p $R/RecoHGCal/TICL/plugins/PFTICLProducer.cc                # PFMuonAlgo(..., false): postMuonCleaning off

### Our analysis code

`pfCands_21_PFCand.py`, section 6 (the HF candidates and the b-bar jet). The lists of the post-cleaning (script
"post-cleaning", new in V2):

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    # what the post-cleaning of particleFlowTmp removed or added (one product per kind of cleaning)
    import sys
    sys.path.insert(0, 'common')
    import recoCommon as rc
    ev = rc.Event(sys.argv[1])
    for inst in ('CleanedHF', 'CleanedCosmicsMuons', 'CleanedTrackerAndGlobalMuons', 'CleanedFakeMuons',
                 'CleanedPunchThroughMuons', 'CleanedPunchThroughNeutralHadrons', 'AddedMuonsAndHadrons'):
        c = ev.get('vector<reco::PFCandidate>', ('particleFlowTmp', inst))
        print('particleFlowTmp:%-34s %d candidates' % (inst, len(c)))
    mu = [c for c in ev.get('vector<reco::PFCandidate>', 'particleFlow') if c.particleId() == 3]
    print('PF muons %d, highest pT %.2f GeV (the cleaning looks at muons above 20 GeV)' % (len(mu), max(m.pt() for m in mu)))
    EOF

prints

```
particleFlowTmp:CleanedHF                          0 candidates
particleFlowTmp:CleanedCosmicsMuons                0 candidates
particleFlowTmp:CleanedTrackerAndGlobalMuons       0 candidates
particleFlowTmp:CleanedFakeMuons                   0 candidates
particleFlowTmp:CleanedPunchThroughMuons           0 candidates
particleFlowTmp:CleanedPunchThroughNeutralHadrons  0 candidates
particleFlowTmp:AddedMuonsAndHadrons               0 candidates
PF muons 4, highest pT 1.46 GeV (the cleaning looks at muons above 20 GeV)
```

(the 20 GeV of the last line holds for the mismeasured, fake and punch-through muons, `cleanMismeasured` and
`cleanPunchThroughAndFakes`, lines 856-857 and 950; the cosmic test, lines 692-712, has no threshold in pT.)

## The output file

The chapter makes no EDM file; it reads `15_CaloHit/out/step7_RECO_15_CaloHit.root` (56.6 MB for one event,
`chapter_15_CaloHit.md`). The products it uses, of the process `RECO`:

| product (type, label) | step | for our event | kB |
|---|---|---|---|
| `vector<reco::PFCandidate> particleFlow` | all | 2667 candidates | 109.4 |
| `vector<reco::PFBlock> particleFlowBlock` | all | the blocks of chapter 20 | 52.8 |
| `vector<reco::PFCandidate> particleFlowTmp:Cleaned*`, `:AddedMuonsAndHadrons` (7 lists) | 5 | all empty | 0.3 each |
| `vector<reco::PFCandidate> particleFlowEGamma` (+ its superclusters, clusters, conversions) | 1 | 3 electron candidates | 0.8 (+ 0.7, 0.7, 0.6, 0.2) |
| `vector<reco::GsfElectron> gedGsfElectrons`, `vector<reco::Photon> gedPhotons` | 1 | 3, 0 | 2.1, 0.2 |
| `vector<reco::Muon> muons1stStep` | 1 | 6 muons | 3.4 |
| `vector<reco::GenParticle> genParticles`, `vector<reco::GenJet> ak4GenJets` | 4, ledger | the stable particles of the signal, the two jets | (chapters 06, 07) |

The `particleFlowTmp` list itself is not kept; `particleFlow` is the same list linked to the final electrons, photons
and muons. The sizes:

    python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
    import sys, os, ROOT
    f = sys.argv[1]
    tf = ROOT.TFile.Open(f); t = tf.Get('Events')            # keep the file open while the tree is read
    want = ('_particleFlow__', '_particleFlowTmp_', '_particleFlowEGamma_', 'recoGsfElectrons_gedGsfElectrons__',
            'recoPhotons_gedPhotons__', 'recoPFBlocks_particleFlowBlock__', 'recoMuons_muons1stStep__')
    rows = [(b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches()
            if b.GetName().endswith('_RECO.') and any(w in b.GetName() for w in want)]
    print('%s: %d bytes on disk; the %d particle-flow products of the process RECO read here: %.1f kB compressed' % (
        os.path.basename(f), os.path.getsize(f), len(rows), sum(r[0] for r in rows)))
    for kb, n in sorted(rows, key=lambda r: r[1]): print('  %7.1f kB  %s' % (kb, n))
    EOF

prints

```
step7_RECO_15_CaloHit.root: 56568151 bytes on disk; the 17 particle-flow products of the process RECO read here: 172.9 kB compressed
      0.7 kB  recoCaloClusters_particleFlowEGamma_EBEEClusters_RECO.
      0.6 kB  recoCaloClusters_particleFlowEGamma_ESClusters_RECO.
      0.2 kB  recoConversions_particleFlowEGamma__RECO.
      2.1 kB  recoGsfElectrons_gedGsfElectrons__RECO.
      3.4 kB  recoMuons_muons1stStep__RECO.
     52.8 kB  recoPFBlocks_particleFlowBlock__RECO.
      0.8 kB  recoPFCandidates_particleFlowEGamma__RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_AddedMuonsAndHadrons_RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_CleanedCosmicsMuons_RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_CleanedFakeMuons_RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_CleanedHF_RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_CleanedPunchThroughMuons_RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_CleanedPunchThroughNeutralHadrons_RECO.
      0.3 kB  recoPFCandidates_particleFlowTmp_CleanedTrackerAndGlobalMuons_RECO.
    109.4 kB  recoPFCandidates_particleFlow__RECO.
      0.2 kB  recoPhotons_gedPhotons__RECO.
      0.7 kB  recoSuperClusters_particleFlowEGamma__RECO.
```

## The numbers

Every number of `chapter_21_PFCand.tex`, by section, with its source. `pfcands` is `21_PFCand/out/pfcands_21_PFCand.txt`
(its sections 1-6), `ledger` is `21_PFCand/out/ledger_21_PFCand.txt`, `calibfunc` is
`21_PFCand/out/calibfunc_21_PFCand.txt`, `params` is `21_PFCand/out/params_21_PFCand.txt`, `log` is
`21_PFCand/out/cand_21_PFCand.log`; "script X" is a block of "Our analysis code" above.

### What this chapter is about, From the previous chapter

- 3061.2 GeV of ECAL, HCAL and HO clusters, 1200.0 GeV as photons and neutral hadrons; 60 tracks, 179.8 GeV; 47 748.0
  GeV of elements, 2667 candidates of 45 764.4 GeV: `ledger` section 1. 1629 h, 2 e, 4 mu, 164 gamma, 69 h0, 799 HF
  (693 h_HF + 106 egamma_HF): `ledger` section 2.
- ECAL x up to 2, HCAL x 1.1 to 1.3 above a few GeV: `calibfunc`, "a hadron with ECAL and HCAL energy" (10 GeV at |eta|
  2.0: e 5 -> 11.56) and "a hadron seen by the HCAL alone" (5 to 100 GeV: x 1.04 to 1.40); block 148: ECAL x 2.19.
- A pion of 10 GeV to 1 % in the tracker, 30 % in the calorimeter: from the HCAL resolution of `PFAlgo.cc` line 3379,
  sqrt(1.02^2/10 + 0.065^2) = 0.33; the tracker figure is the order of magnitude of chapter 16 (not a number of our event).
- 995 collisions, crossings -12 to +3, 64 in its own: chapter 08 (`chapter_08_PU.tex`). b jet at eta -1.59, b-bar jet at
  eta -3.75: `pfcands` header (-1.589, -3.746).
- Photons to 0.3 GeV: 38.94 - 38.68 = 0.26 (Step 4). Four pions of pileup as muons, a kaon of pileup as an electron:
  `pfcands` section 2. 89 % of the energy uncalibrated: 40 821.59 / 45 764.36 = 0.892 (`ledger` section 1).
- 1695 tracks 3865.2 GeV, ECAL 357.2, HCAL 2701.9, HO 2.1, HF 40 821.6 GeV: `ledger` section 1.
- The HLT PF made no electron: `chapter_14_HLT.tex`, section 14_pf (no GSF tracks).

### Step 1: muons and electrons first

- `muon_HCAL`, `muon_ECAL`, `muon_HO`, the DNN thresholds, `electron_iso_pt`, `useEBModelInGap`, `photon_MinEt`, the
  photon thresholds: `params` (`particleFlowTmp`, `PFEGammaFiltersParameters`) and `particleFlow_cff.py` lines 13-34;
  1.566: `PFEGammaFilters.cc` line 16, used at 185 and 189-193; `useElePFidDnn` by `run3_common`: `particleFlow_cff.py`
  lines 44-49.
- Six tracks with a muon, four PF muons (pT 0.84 to 1.46, |eta| 1.884 to 2.092, one global, three tracker with one
  station, hcal 6.00 GeV), all pileup pions; the proton of pileup and the pi- of the signal as h: `pfcands` section 2.
  6.00 GeV = `muon_HCAL[0] + muon_HCAL[1]` (`PFAlgo.cc` line 1848).
- Three electron candidates, no photon: `pfcands` section 1 (`particleFlowEGamma: 3 candidates; gedGsfElectrons 3;
  gedPhotons 0`). The rejected one: E 9.27 at eta 1.824, `GsfElectron` pT 3.94, signal 0.034 < 0.075: section 2. The
  second: pT 6.30, eta 0.395, scores 0.279 / 0.651, K- of pileup of 4.25 GeV (true pT); the third: pT 12.50, E 31.19,
  eta -1.565, 0.928 / 0.052, conversion electron, true pT 11.87: section 2. r = 2.98 cm: `chapter_18_Lepton.tex` (section
  18_gsf). 0.001 inside the gap: 1.566 - 1.565. The positron as h of pT 3.64: section 5 (pdg -11). The electron of the B,
  pT 4.95: section 5 (generator electrons).

### Step 1, yellow: particle flow takes an electron on the word of a network, with no isolation (release CMSSW_15_0_5)

- `R/RecoParticleFlow/PFProducer/src/PFEGammaFilters.cc` lines 182-203 (the DNN branch; the TODO comment on lines
  202-203), 204-231 (the legacy branch with `isoDr03` and the bad-HCAL tests), 232 (`passEleSelection &&
  passGsfElePreSelWithOnlyConeHadem`), 455-466 (`passGsfElePreSelWithOnlyConeHadem`: `hadronicOverEm() >
  ele_ecalDrivenHademPreselCut_` only in `passCutBased`; `!ecalDrivenSeed()` and pT <= `ele_maxElePtForOnlyMVAPresel_`:
  `passMVA` alone). `electron_ecalDrivenHademPreselCut = 0.15`, `electron_maxElePtForOnlyMVAPresel = 50`,
  low-pT background threshold 0.75: `params`.
- The kaon: PF electron E 6.79, scores 0.279 and 0.651, `ECAL 7.87 GeV`: `pfcands` section 2. The b-jet electron:
  `ecalDriven False`, `H/E 1.280`: `pfcands` section 2.

### Step 1, yellow: the e/gamma networks of 2025 were trained on the simulation of 2021 (release CMSSW_15_0_5)

- `R/RecoEgamma/EgammaElectronProducers/python/gedGsfElectrons_cfi.py` lines 26-39 (model and scaler files of
  `Run3Summer21_120X` and `Run3Winter22_122X`), 57-61 (`run3_common`, `enabled = True`);
  `R/RecoEgamma/EgammaPhotonProducers/python/gedPhotonSequence_cff.py` lines 18-24, 58-62. The effective 2025 dumps
  (script of "The Phase-2 comparison") of `gedGsfElectronsTmp` and `gedPhotonsTmp` hold 6 and 4 file names with
  `Run3Summer21_120X`. The data packages: `data-RecoEgamma-ElectronIdentification/V01-14-00`,
  `data-RecoEgamma-PhotonIdentification/V01-08-00` (V1 companion, resolved in `CMSSW_SEARCH_PATH`). 12.0 and 12.2 read
  from the directory names (`120X`, `122X`); "2021" from `Summer21`.
- The working points the same for every Run-3 year: `particleFlow_cff.py` lines 13-34 have no year modifier (the only
  modifier of the file for these, lines 44-49, is `run3_common`).

### Step 1, red: the Run-3 e/gamma networks read isolation sums at 200 collisions (release CMSSW_15_0_5)

- `R/Configuration/Eras/python/Era_Phase2_cff.py` line 23 (`Run3_noMkFit.copyAndExclude([...])`, `run3_common` not
  excluded). The identical dumps: "The Phase-2 comparison" (Step 1).
- `R/RecoEgamma/ElectronIdentification/src/ElectronDNNEstimator.cc` lines 64, 69-70 (names), 115, 120-121 (values);
  `R/RecoEgamma/PhotonIdentification/src/PhotonDNNEstimator.cc` lines 35, 40-41 (names), 52, 57-58 (values).
- 0.928: `pfcands` section 2.

### Step 1, red: particle flow makes electrons and photons in the barrel only (release CMSSW_15_0_5)

- `R/Configuration/Geometry/python/GeometryExtendedRun4D110Reco_cff.py` lines 22-31 (`SelectedCalos`: HCAL, ZDC,
  EcalBarrel, TOWER, three HGCal; no EcalEndcap, no EcalPreshower); the `SuperClusterImporter` of the Phase-2
  `particleFlowBlock` dump (barrel and endcap-with-preshower superclusters, as in 2025).
- `R/RecoEgamma/EgammaElectronProducers/python/gsfElectrons_cfi.py` lines 31-38; `EleDNNPFid.enabled = False` in the
  Phase-2 dump of `ecalDrivenGsfElectronsHGC`; `R/RecoEgamma/EgammaPhotonProducers/python/photons_cfi.py` lines 141-143;
  both in the Phase-2 path only (comparison output).
- `R/RecoParticleFlow/PFProducer/python/pfLinker_cff.py` lines 11-12; `R/RecoParticleFlow/PFProducer/plugins/PFLinker.cc`
  line 75 (comment), lines 193-202; the dump difference `forceElectronsInHGCAL` (comparison output). eta -1.565:
  `pfcands` section 2.

### Step 2: charged hadrons, the track replaces the calorimeter

- `PFAlgo.cc` lines 3375 (resolution: barrel 1.02, 0.065; endcap 1.20, 0.028), 3386 (`nSigmaHCAL_ * (1 + exp(-E /
  nSigmaEConstHCAL))`, `nSigmaEConstHCAL = 100`, `PFAlgo.h` line 342), 2297 (`rejectTracks_Bad`), 2361
  (`rejectTracks_Step45`), 2466 (compatible), 2483 (weighted average if `maxDPovP > 0.1`), 2538 (excess); the factor of
  the iteration: `PFTrackAlgoTools.cc` lines 86-115 (1 for the listed iterations, `errorScale[0]` = 10 for
  `pixelLessStep`, `errorScale[1]` = 100 for `tobTecStep`); `pt_Error = 1`, `factors_45 = (10, 100)`, `dptRel_DispVtx
  = 10`, `nsigma_TRACK = 1`: `params`.
- 1695 tracks: 1629 h, 2 e, 4 mu; 60 in no candidate, p 179.79, pT 50.15; h E 3687.1 for p 3634.7: `pfcands` section 3.
  51 step 4-5 linked to HCAL (35 pixelLess 91.48, 16 tobTec 24.22), 7 others linked to HCAL 58.49, 1 no link, 1 ECAL
  only: section 3. Four of the 7 are `displacedRegionalStep`: script "tracks by iteration".
- The largest: p 34.14, pT 4.10 +- 1.12, 4 layers, block tracks 77.7, HCAL 16.6, pileup: section 3. Truth of the 60:
  47 / 8 / 5: section 3. 25 rescaled, 7.88 -> 22.31 `highPtTripletStep` pileup: section 3.
- 115 blocks: 69 compatible, 13 dropped, 33 excess: section 3 (69 + 33 + 13 = 115). Table 21_bjet_blocks: section 3,
  "the b jet: its blocks with charged hadrons" (the nine first rows).
- Block 148: five signal tracks, four charged pions (32.35 pi+, 5.84 pi+, 3.44 pi-, 1.85 pi+) and the positron of the
  conversion (p 9.08, pT 3.64, pdg -11): `20_PFBlock/out/pfblocks_20_PFBlock.txt` section 4 (V1 said "the five charged
  pions"; corrected after the chapter-20 agent's check). p 52.56, HCAL raw 36.77, ECAL raw 3.39, calibrated 53.59, |p - E| 1.02, window 1.591 x 8.82 = 14.04, the
  pion of 32.35 with 61.5 %, ECAL 4.57 (raw 2.09), HCAL 28.41 (raw 22.63): section 4. Block 4242: 26.78 and the K- of
  collision 20 (chapter 20), HCAL 29.11 -> 33.91, excess 5.53, window 11.29: section 4. Block 44: 14 tracks, 25.04, HCAL
  38.45, h0 27.71: section 3.
- Figure 21_balance: `cand_21_PFCand.pdf` page 3 (`balance_21_PFCand.txt`).

### Step 2, yellow: the tracks of displacedRegionalStep are always "badly measured" (release CMSSW_15_0_5)

- `R/Configuration/Eras/python/Era_Run2_2017_cff.py` line 33 (`displacedRegionalTracking` in the chain; the Run-3 eras
  build on it); `R/RecoTracker/IterativeTracking/python/iterativeTkConfig.py` lines 117-119 (the step appended);
  chapter 16, section 16_iterations (the step and its 14 tracks).
- `R/RecoParticleFlow/PFProducer/src/PFAlgo.cc` lines 1967-1968 (`dpt`, `blowError = errorScale(algo, factors45_)`),
  1970-1973 (blowError = 1 for a track of a recognised secondary interaction), 1976 (key `-dpt * blowError`), 2297-2330
  (bad if `|key| >= ptError_`, removed worst first while the momenta stay above the calorimeter energy);
  `R/RecoParticleFlow/PFTracking/src/PFTrackAlgoTools.cc` lines 86-115 (`default: return 1E9`; `grep -c
  displacedRegionalStep` gives 0); `R/DataFormats/TrackReco/interface/TrackBase.h` line 117.
- 4 of 14 dropped, sigma(pT) 0.009 to 0.025, the signal pi+ of p 2.70; the 10 others charged hadrons (`in h`): script
  "tracks by iteration".
- `isFifthStep`: `PFTrackAlgoTools.cc` lines 163-190 (`tobTecStep` and `default` return true; `displacedRegionalStep`
  not listed); `R/RecoParticleFlow/PFTracking/plugins/PFElecTkProducer.cc` lines 365-392 (line 367 the call), 185-186 (the
  two switches default false); in our job both `False` (`process.pfTrackElec` of
  `15_CaloHit/step7_RECO_15_CaloHit_cfg.py`: `useFifthStepForEcalDrivenGsf False useFifthStepForTrackerDrivenGsf
  False`). Whether a GSF track of our event was dropped this way: not checked (chapter 20 territory). Not rerun: that
  each of the four was removed by `rejectTracks_Bad` (the products do not say which rejection removed a track; they are
  linked to an HCAL cluster and not of the step-4/5 iterations, so `rejectTracks_Bad` is the only rejection of
  `createCandidatesHCAL` that can remove them).
- In Phase-2 the era excludes `displacedRegionalTracking` (`Era_Phase2_cff.py` line 23): the pitfall is Run-3 only.

### Step 2, red: Phase-2 runs this algorithm in the barrel and the HF only (release CMSSW_15_0_5)

- `R/RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py` lines 47-56 (`particleFlowTmpBarrel`,
  `PFCandidateListMerger`, `toReplaceWith`), 57-62 (`vetoEndcap = True` and its comment, lines 60-61); the dump
  difference: one line of 181 (comparison output).
- `R/RecoHGCal/TICL/plugins/PFTICLProducer.cc` lines 101 (`four_mom = ticl_cand.p4()`), 137 (`emplace_back(charge,
  four_mom, part_type)`); `R/RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` lines 620-621 (1.48, 3).
- 20 of 25 h (49.4 of 52.3 GeV), 9 of 12 gamma (19.4 of 22.8), the electron (12.5): `pfcands` section 1; 49.4 + 19.4 +
  12.5 = 81.3 of 87.6.

### Step 3: the hadron calibration

- `PFEnergyCalibration.cc` lines 195-295, 215 (protection); `PFEnergyCalibration.h` lines 160-161; the formulas in the
  text: lines 232-236 (barrel; e: threshE - threshH = 1 GeV with HCAL energy) and 280-282.
- `useCalibrationsFromDB = True`, `calibrationsLabel = ''`: `params`. The tag and payload: `pfcalib_21_PFCand.log`;
  20 formulas, 0-1000: `calibfunc` "the 20 formulas of the payload" and the XML.
- Table 21_calib and the protection thresholds 2.04, 2.23, 2.60, 3.61: `calibfunc`, "the energy functions against t",
  "a hadron seen by the HCAL alone".
- Block 148 (t 52.56, raw 3.39 / 36.77, eta -1.5923, a 1.826, b 1.141, cE 1.037, cH 1.040, 7.42, 46.16, 53.58) and
  block 4242 (t 29.11, c 1.032, cH 1.046, 33.91): `calibfunc`, "the two blocks of the b jet"; x 2.19, x 1.26: `pfcands`
  section 4 (2.189, 1.255). 53.58 (calibfunc) and 53.59 (job, `pfcands`) differ by rounding.
- The 28 neutral hadrons, largest difference 0.0016: `calibfunc` last block. 16 protected, 4 with t < 1 GeV, 8
  calibrated (7 barrel raised; eta -1.583: 2.426 -> 2.421): the same block, line by line. 19 of the barrel 39.8 -> 44.0:
  `pfcands` section 4.
- Up to 40 % between 5 and 20 GeV: `calibfunc`, |eta| 2.0: 10 -> 13.98; up to 90 %: the equal-share table, |eta| 2.0,
  10 GeV: e 5 -> 11.56 (the figure shows the ratio).
- Figure 21_calib: `cand_21_PFCand.pdf` page 4.

### Step 3, yellow: the hadron calibration of 2025 is the payload of 2024 (release CMSSW_15_0_5, conddb)

- The `conddb list` block of Step 3 "The commands"; `R/Configuration/AlCa/python/autoCond.py` lines 95
  (`phase1_2024_realistic`: `150X_mcRun3_2024_realistic_v2`) and 107 (`phase1_2025_realistic`:
  `150X_mcRun3_2025_realistic_v1`). Block 148: 53.58 for 52.56 (`calibfunc`). The HLT: `chapter_14_HLT.tex`, section
  14_calo (the yellow box "the 2025 corrections of the HLT are those of 2024").

### Step 3, yellow: the calibration jumps by a quarter at 2.04 GeV, then runs backwards (release CMSSW_15_0_5, conddb)

- `PFEnergyCalibration.cc` line 215 (`if (a < -0.25 || b < -0.25)`), lines 229-235 (`etaCorrH = 1.0 + aEtaBarrelH(t) +
  bEtaBarrelH(t) * cEtaBarrelH(absEta)`; `h = threshH + etaCorrH * b * h`); no test of `etaCorrH`.
- 2.03 -> 2.03, 2.04 -> 2.60 (x 1.275, c -0.250, cH -0.199), at 1.2: 2.76 (x 1.352, cH -0.505); 2.20 -> 2.46, 2.30 ->
  2.47, 2.50 -> 2.62 (2.615): script "protection".
- The three neutral hadrons: `calibfunc` last block: eta -1.134, HCAL 1.887 + HO 0.265 = 2.152 -> 2.554; eta -1.270,
  2.336 -> 2.495; eta 1.234, 2.568 -> 2.640.

### Step 3, red: the hadron calibration of Phase-2 is a Run-3 payload of 2021 (release CMSSW_15_0_5, conddb)

- `PFProducer.cc` lines 183-187 (`useCalibrationsFromDB`, `calibrationsLabel`), 218-228 (`beginRun`, line 226
  `setCalibrationFunctions`); `PFEnergyCalibration.cc` lines 16-152 (defaults; the comment on line 17), 208, 239-283;
  `PFEnergyCalibration.h` lines 160-161. Empty label in both jobs: `params` and the Phase-2 dump of
  `particleFlowTmpBarrel` (identical but for `vetoEndcap`).
- `PFCalibration_Run3_mc_offline`, 2021-11-29, `PFCalibration_Run3Summer21_MC_hlt` for the label HLT: the `conddb`
  block of Step 3. 10, 50, 100 -> 11.41, 50.14, 96.78 against 12.07, 53.54, 104.20 (ratios 0.945, 0.936, 0.929): script
  "Phase-2 payload".
- "A sixth to three quarters of ours" (the Phase-2 HCAL barrel PF thresholds against 2025): taken from the V1 chapter
  19 (its Phase-2 section), not re-verified here.
- 26 neutral hadrons of the barrel, 87.1 GeV: `pfcands` section 5.

### Step 4: photons and neutral hadrons, the excess

- `PFAlgo.cc` lines 3026, 3057, 2827, 2616, 2659; `pf_nsigma_HCAL = 1`, `pf_nsigma_ECAL = 0`, `useHO = True`: `params`;
  HO 0.27 (0.265): `calibfunc` (eta -1.134).
- 164 photons 254.3: 150 (221.1) + 14 (33.1); 124 barrel 129.3, 40 endcap 125.0; 69 neutral hadrons 945.7: 28 (58.9) +
  41 (886.8); 26 / 87.1, 27 / 232.5, 16 / 626.1: `pfcands` section 5. The ten largest, 38.77 to 70.40, |eta| 2.09 to 2.86,
  7 to 21 tracks: section 4.
- The b jet: table 21_bjet from section 5; 6.96 = pi- of a K0S of 7.96 (generator K0S pT 7.96 at eta -1.606, and the
  track's particle pdg -211 pT 6.85 not among the generator's charged particles: section 5 and the generator list); 3.64
  the positron (pdg -11); 22.80 + 12.50 + 3.64 = 38.94 against 38.68; two K0S 8.86; 18 pileup h 14.22: section 5.
- Two thirds of the neutral energy is pileup at the edge of the tracker (take-away): (232.5 + 626.1) / 945.7 = 0.91 of
  the neutral hadrons lie beyond |eta| 1.48, 626.1 / 945.7 = 0.66 at 2.5 < |eta| < 3; the ten largest are excesses over
  pileup tracks at |eta| 2.1 to 2.9 (section 4).
- Figure 21_bjet: `cand_21_PFCand_bjet_run1_event1.png`.

### Step 4, yellow: the test that makes a neutral hadron uses resolutions written in the C++ (release CMSSW_15_0_5)

- `PFAlgo.cc` lines 3375-3383, 3385-3390 (the two branches of `nSigmaHCAL` identical). No parameter: `params` has
  `pf_nsigma_HCAL` (the factor) but no resolution term for the HCAL. Block 4242: 5.53 against 11.29 (`pfcands` section 4).

### Step 4, yellow: a photon made from an excess is calibrated as a hadron (release CMSSW_15_0_5)

- `PFAlgo.cc` lines 2144 (`slopeEcal = calibEcal / totalEcal`), 2543-2545 (`ePhoton = (caloEnergy -
  totalChargedMomentum) / slopeEcal`), 2545-2547 (the comment), 2634 ("this part still needs review"). 14 photons 33.1
  GeV from an excess: `pfcands` section 5.

### Step 4, red: a time for the tracks, none for the clusters (release CMSSW_15_0_5)

- `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 80-95 (the importer: `tofPID:t0`,
  `timeQualityThreshold = 0.5`), 88-90 (comment), 102-105 (`phase2_timing_layer.toModify`); no `TrackTimingImporter`
  in the 2025 `particleFlowBlock` dump.
- `PFAlgo.cc` lines 3189-3191, 3337; `R/RecoParticleFlow/PFProducer/src/PFEGammaAlgo.cc` lines 1554 (comment) to 1565;
  `PFTICLProducer.cc` lines 169-201 (176: MTD for charged candidates; 177 and 195: "Ignore HGCAL/HGCal timing until it
  will be TOF corrected"; 172-174: the TICL time by default). MTD: chapter 17, section 17_fit (red box).
- "The perfect one of the simulation" (the time of the Phase-2 ECAL clusters): from the V1 chapter 19 (its Phase-2
  section), not re-verified here.
- 799 HF candidates, 89 %: `ledger`.

### Step 5: HF candidates and the cleaning

- `calibHF_use = False`, `pf_nsigma_HFEM = pf_nsigma_HFHAD = 1`, `resolHF_square = (7.834401, 0.012996, 0)`
  (2.799^2, 0.114^2), `postHFCleaning = False`, `postMuonCleaning = True`, `minPtForPostCleaning = 20`: `params`.
- `PFAlgo.cc` lines 202-214 (205, 210, 214); the seven lists empty, PF muons below 1.5 GeV (highest 1.46): script
  "post-cleaning".
- 799 HF: 556 (34 825.8) + 137 (4680.0) + 106 (1315.7); 40 821.59 in and out; the b-bar jet: 17 candidates, 16 h_HF,
  1 egamma_HF, pT 147.6 for 115.9; the tower 1894.35, pT 85.67, EM 637.43, HAD 1256.92: `pfcands` section 6. 27 %:
  147.6 / 115.9 = 1.27 (V1 said 32 %, corrected).
- Figure 21_hf: `cand_21_PFCand_hf_run1_event1.png`.

### Step 5, yellow: the HF calibration of particle flow is off, and its coefficients are all 1 (release CMSSW_15_0_5)

- `R/RecoParticleFlow/PFProducer/plugins/PFProducer.cc` lines 454-459 (`calibHF_use` false; the coefficient vectors);
  `params` lines 109-129 (the four vectors all 1, `calibHF_use = cms.bool(False)`). 40 821.59 in and out: `ledger`.
- The HLT: `chapter_14_HLT.tex`, section 14_pf (red box: `calibHF_use = False` in both menus).

### Step 5, yellow: the muon cleaning subtracts the pT of a muon from both components of the missing ET (release CMSSW_15_0_5)

- `R/RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc` lines 953-954 (`METX_ - pfc.pt()`, `METY_ - pfc.pt()`), against
  829-830 (`getMinMaxMET2`), 851-852 (`cleanMismeasured`), 903-904 (`tracksWithBetterMET`): `pfc.px()`, `pfc.py()`.
  `MET2NO` used on lines 963 (fake1), 968 (fake2), 972 (punch-through). `minPostCleaningPt_` line 950. Our event: script
  "post-cleaning".

### Step 5, red: HF: raw energies, a resolution of 2008, and tracks for the first time (release CMSSW_15_0_5)

- `particleFlowBlock_cfi.py` lines 41-65 (`phase2_tracker`: TRACK:HFEM, TRACK:HFHAD); `PFAlgo.cc` lines 1285-1606 (the
  branch with tracks), 1548, 1483-1495, 1609, 3409-3412; `PFAlgo.h` line 344; `PFProducer.cc` lines 461-463.
- 33 GeV for 50 GeV of tracks: sigma = sqrt(7.834401/50 + 0.012996) x 50 = 20.6 GeV; nsigma = 1 + exp(-0.5) = 1.61;
  1.61 x 20.6 = 33.1 GeV (plus the track errors in quadrature).
- Tracks up to |eta| 4.1 in Phase-2: chapter 16, section 16_truth (red box, the cut |eta| < 4.1).

### Step 5, red: the muon cleaning compares a missing energy with a sum that holds all the pileup (release CMSSW_15_0_5)

- `PFMuonAlgo.cc` lines 620-631 (`sumetPU_ = 0.0` on line 622, the only assignment: `grep -n "sumetPU_ ="`), 884
  (significance > `metSignificanceForRejection` = 4), 909-917 (`metSigForCleaning_` = 3, `metFactorCleaning` = 4), 966
  (`max(2, 2000/(sumet - pt - sumetPU))`), 1043-1064 (defaults); `params` (`PFMuonAlgoParameters`); identical in
  `pfTICL` (comparison output). `PFAlgo.cc` lines 209-214; `PFTICLProducer.cc` lines 52-53.
- sum ET 2893.4 GeV over 2667 candidates: `pfcands` section 1.

### Ledger and display

- Table 21_ledger: `ledger` sections 1-3. 3742.8 out, 179.8 dropped, 1861.2 = 3061.22 - 1199.97 behind the tracks; b jet
  87.6 (64.8 charged), generator 117.8, 80.3 without the neutrino (the ak4GenJet minus its neutrino; ak4GenJetsNoNu
  gives 79.82, chapter 15), pileup 14.2; b-bar 147.6 for 115.9: `ledger` section 3.
- Figure 21_types: `cand_21_PFCand_types_run1_event1.png`; figure 21_etaphi: `cand_21_PFCand.pdf` page 6, the sums
  1269.9, 132.0, 190.5, 1301.0: `log`.

### Moved, condensed or dropped from the V1 chapter

- Section "From blocks to particles" (`sec:21_numbers`) removed: its five subsections are now the five steps, with
  their labels kept as step labels: `sec:21_lep` (Step 1), `sec:21_chg` (Step 2), `sec:21_calib` (Step 3),
  `sec:21_neu` (Step 4), `sec:21_hf` (Step 5, now also the post-cleaning). The "What it does / The parameters / The
  numbers of the event" headings dropped; the texts kept.
- Section "Ledger and display" kept (B4), without label (`sec:21_ledger` removed, not cited elsewhere); `tab:21_ledger`
  and `fig:21_etaphi` kept; `fig:21_types` moved there from Step 1. `fig:21_etaphi`, `fig:21_balance` and
  `fig:21_calib` now include the PDF pages 6, 3 and 4 of `cand_21_PFCand.pdf` instead of the PNGs (simple plots, Rule E);
  `fig:21_types`, `fig:21_bjet`, `fig:21_hf` stay PNG (eta-phi displays).
- Table `tab:21_glance` dropped (not cited elsewhere); its content is in B1 (the counts) and the take-aways. The TikZ
  chain `fig:21_chain` redrawn with the steps.
- Section "Open problems for Phase-2" (`sec:21_phase2`) removed, now red boxes: paragraph 1 (barrel and HF only,
  `pfTICL`) -> Step 2 red, in `sec:21_chg`, except its last sentences (`forceElectronsInHGCAL`, `PFLinker`) -> Step 1 red
  2; paragraph 2 (the 2021 calibration) -> Step 3 red; paragraph 3 (e/gamma) split into Step 1 red 1 (networks and
  isolation) and Step 1 red 2 (barrel only); paragraph 4 (HF) -> Step 5 red 1; paragraph 5 (time) -> Step 4 red, in
  `sec:21_neu`; paragraph 6 (muon cleaning) -> Step 5 red 2. The two citations of `sec:21_phase2` elsewhere:
  `chapter_26_BReg.tex` line 360 (the pfTICL candidates beyond |eta| 1.48) -> `sec:21_chg`; `chapter_28_MiniAOD.tex`
  line 309 (MTD time for the charged hadrons, none for the cluster candidates) -> `sec:21_neu`.
- Pointers changed: `sec:19_phase2` (four places) -> `chapter~\ref{ch:19_PFCluster}`: the HGCAL replaces the endcaps
  (Step 2 red), the Phase-2 HCAL thresholds a sixth to three quarters of ours (Step 3 red), the track-HF links (Step 5
  red 1; chapter 20 is where the links are explained), the time of the Phase-2 ECAL clusters (Step 4 red); also the
  thresholds `HcalPFCuts` (Step 3 yellow 1) cite chapter 19. "chapter 18, step 4" -> `sec:18_gsf`; the muons of chapter
  18 -> `sec:18_muons`; `sec:17_fit` and `sec:16_truth` kept; new: `sec:16_iterations`, `sec:14_pf`, `sec:14_calo`,
  `sec:15_hf`, chapters 22, 24, 27 at chapter level. Removed the PFAlgo.cc 2997-3002 citation (HF clusters skip the
  calibration in the unlinked branch) from the calibration red box (kept in the commands of Step 4).
- New boxes (all yellow boxes are new): Step 1 yellow 1 (the network alone, no isolation, no H/E below 50 GeV) and 2 (the
  networks of 2021); Step 2 yellow (`displacedRegionalStep` unknown to PF); Step 3 yellow 1 (the payload of 2024) and 2
  (the jump at 2.04 GeV); Step 4 yellow 1 (resolutions in the C++) and 2 (the photon from an excess, "fuzzy case");
  Step 5 yellow 1 (`calibHF` off, coefficients 1) and 2 (`pfc.pt()` in both MET components). The take-aways are new.
- New numbers (scripts of "Our analysis code"): the tracks by iteration and the 14 `displacedRegionalStep` tracks; the
  calibration near the protection threshold; the seven post-cleaning lists (all empty); the sizes of the products.
- Corrected against V1:
  - "Of those 28, 16 are below the protection and keep their raw energy; the 12 others are raised" -> 16 protected and
    4 below t = 1 GeV keep their raw energy; 8 are calibrated, the 7 of the barrel raised, one of the endcap (eta
    -1.583) lowered from 2.426 to 2.421 GeV (`calibfunc`, last block).
  - `rejectTracks_Bad`: V1 "tracks with a large pT error (sigma(pT) > 1 GeV)" -> the pT error times the factor of the
    iteration (1, 10, 100, or 1E9 for an iteration not in the list) above 1 GeV; `factors_45` acts there, not only "in
    the weighted average".
  - "the largest change, a track of 7.88 GeV raised to 22.31 GeV": not the largest in GeV (a track of 24.74 GeV went to
    43.92 GeV, FWLite check, not quoted); now quoted as an example.
  - "Only `particleFlow` is in the file": the seven post-cleaning lists of `particleFlowTmp` are in it too.
  - Block 148: V1 "the five charged pions of the signal" -> four charged pions and the positron of the converted
    photon (`20_PFBlock/out/pfblocks_20_PFBlock.txt` section 4).
  - The b-bar jet: V1 "The 32 % too much" -> 27 % (147.6 / 115.9 = 1.27).
  - The line numbers: `calibHF` lines 454-458 -> 454-459; `energyEmHad` 195-296 ->
    195-295; `beginRun` 219-227 -> 218-228; `PFEGammaFilters.cc` barrel limit lines 15-16 -> 16-17, electron DNN
    185-192 -> 185-193; the HF track branch 1282-1606 -> 1285-1606, excess 1483-1494 -> 1483-1495; the post-cleaning
    209-215 -> 209-214; `particleFlow_cff.py` thresholds 13-28 -> 13-34 (photons included).
- Dropped as not needed or not re-verified: the V1 companion's full copies of `ledger`, `pfcands` and `calibfunc` (the
  files are in `out/`); the V1 Phase-2 cmsDriver.py commands (replaced by the python build); `LinkingAlgoByDirectionGeometric.cc`
  line 572 and `ecalDrivenGsfElectronCoresHGC_cff.py`, `photonCore_cfi.py` (not quoted); the "defaults (C++)" row of the
  calibration comparison and the ECAL+HCAL Phase-2 comparison (-7 to +2 %) of V1 (not quoted in V2).
- Not verifiable here: what Phase-2 would do to our event (no Phase-2 job); the samples the PF calibration payloads
  and the e/gamma networks were trained on (only names and dates); which rejection removed each dropped track (the
  products do not record it).
