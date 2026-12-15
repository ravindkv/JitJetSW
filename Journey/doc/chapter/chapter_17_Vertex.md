# [E0] Chapter 17, Vertex: technical companion

The technical companion of `doc/chapter/chapter_17_Vertex.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis code,
the content of the output file, and every number the chapter quotes with its source. All commands are run from `test/`
of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`; `$J` is
`$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the
development branch), and `$R` below is `$CMSSW_RELEASE_BASE/src`.

What is new here and explained here: the beam spot of the reconstruction (`offlineBeamSpot`), the primary-vertex
producer (`PrimaryVertexProducer`: `TrackFilterForPVFinding`, the deterministic annealing `DA_vect`, the
`AdaptiveVertexFitter`), the sorter (`PrimaryVertexSorter`: the rules of `PrimaryVertexAssignment`, the score of
`PrimaryVertexSorting`), and the associations that chapters 18-29 read: `primaryVertexAssociation` (PAT, `fromPV()`)
and the JME numbers (`primaryVertexAssociationJME`, copied by CHS and PUPPI). Explained elsewhere and only pointed to:
the luminous region of the generator (`chapter_01_ME.md`, `chapter_08_PU.md`), the pileup draw (`chapter_08_PU.md`),
the tracks and the hit association (`chapter_16_Track.md`), the HLT pixel vertices (`chapter_14_HLT.md`, step 3), the
particle-flow candidates (`chapter_21_PFCand.md`), CHS and PUPPI (`chapter_22_PUMit.md`), MiniAOD (`chapter_28_MiniAOD.md`).

The V1 version of this chapter (Constitution V1: four steps, a "Ledger and display" section and an "Open problems for
Phase-2" section) is in the git history; what moved where is listed at the end.

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>offlineBeamSpot, generalTracks,<br/>unsorted/offlinePrimaryVertices(WithBS),<br/>ak4CaloJetsForTrk, ak4PFJets, mix:MergedTrackTruth"]
  reco --> dump["common/recoDump_cfg.py doTracks=1<br/>plugins/RecoDump.cc + quickTrackAssociatorByHits"] --> dumpr["out/dump_17_Vertex.root<br/>(trees trk, tp)"]
  reco --> assoc["17_Vertex/vertexAssoc_17_Vertex_cfg.py<br/>process VTX17: pvRECO, goodOfflinePrimaryVertices, pvJME"] --> assocr["out/assoc_17_Vertex.root"]
  cfg15["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> part["out/params_17_Vertex.txt"]
  reco --> num["17_Vertex/vertices_17_Vertex.py"]
  dumpr --> num
  assocr --> num
  num --> numt["out/vertices_17_Vertex.txt<br/>out/ledger_17_Vertex.txt"]
  reco --> pages["17_Vertex/vertexPages_17_Vertex.py<br/>(common/recoDisplay.py)"]
  dumpr --> pages
  assocr --> pages
  pages --> pdf["out/vertex_17_Vertex.pdf (5 pages), .png, .log"]
  numt --> next["chapters 18-29"]
```

The chapter has no reconstruction job of its own: the vertices were made in the RECO job of chapter 15. Two `cmsRun`
jobs (the dump and the small job) and three python scripts read that file.

### How to run

    ./17_Vertex/run_17_Vertex.sh

It takes `PU`, `BUNCHES`, `YEAR=2025`, `EVENT=1:1:1` and the conditions from `common/jitjet_common.sh`
(`auto:phase1_2025_realistic` = `150X_mcRun3_2025_realistic_v1`, `Run3_2025`); `RUN=0` or `ANALYZE=0` stop after the
checks. Its input comes through `jitjet_prev`: `15_CaloHit/out/step7_RECO_15_CaloHit.root`. Everything it writes goes to
`17_Vertex/out/`.

### The small job and its arguments

`17_Vertex/vertexAssoc_17_Vertex_cfg.py` (process `VTX17`, era `Run3_2025`, `auto:phase1_2025_realistic`), the only
new configuration of the chapter, with the arguments of `VarParsing('analysis')` and one of its own:

    cd 17_Vertex/out
    cmsRun ../vertexAssoc_17_Vertex_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
      outputFile=assoc_17_Vertex.root eventsToProcess=1:1:1

- `inputFiles`, `outputFile`: the RECO file of chapter 15 and the output; `eventsToProcess` (new): `run:lumi:event`.
- It loads `RecoVertex/Configuration/python/RecoVertex_cff.py` and `CommonTools/ParticleFlow/python/goodOfflinePrimaryVertices_cfi.py`
  and pins every input to the RECO file by its process name (`generalTracks::RECO`, `unsortedOfflinePrimaryVertices::RECO`,
  `offlinePrimaryVertices::RECO`, `ak4CaloJetsForTrk::RECO`, `ak4PFJets::RECO`): the modules it loads define the same labels.
- Path: `trackWithVertexRefSelectorBeforeSorting` + `trackRefsForJetsBeforeSorting` (the 1445 tracks of step 4, which
  the RECO file does not keep) + `pvRECO` (a clone of `offlinePrimaryVertices` on the RECO vertices) +
  `goodOfflinePrimaryVertices` + `pvJME` (a clone with the `assignment` PSet and `qualityForPrimary` of
  `primaryVertexAssociationJME`, the jets `ak4PFJets`, the vertices `goodOfflinePrimaryVertices`,
  `produceAssociationToOriginalVertices = True`, `produceSortedVertices = False`).
- Output `keep *_*_*_VTX17` (section "The output file"). Log: `out/assoc_17_Vertex.log`.

### The scripts

    cd 17_Vertex/out
    cmsRun ../../common/recoDump_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
      outputFile=dump_17_Vertex.root globalTag=auto:phase1_2025_realistic era=Run3_2025 eventsToProcess=1:1:1 doTracks=1
    python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py offlineBeamSpot \
      unsortedOfflinePrimaryVertices offlinePrimaryVertices offlinePrimaryVerticesWithBS \
      trackWithVertexRefSelectorBeforeSorting trackRefsForJetsBeforeSorting > params_17_Vertex.txt
    python3 ../../common/recoParams.py ../vertexAssoc_17_Vertex_cfg.py goodOfflinePrimaryVertices pvJME >> params_17_Vertex.txt
    python3 ../vertices_17_Vertex.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_17_Vertex.root \
      assoc_17_Vertex.root ledger_17_Vertex.txt > vertices_17_Vertex.txt
    python3 ../vertexPages_17_Vertex.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root dump_17_Vertex.root \
      assoc_17_Vertex.root vertex_17_Vertex.pdf \
      "chapter 17: the vertices|bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3" > vertex_17_Vertex.log

- `recoDump_cfg.py` (`plugins/RecoDump.cc`, `doTracks`; see `chapter_16_Track.md`): the trees `trk` (each track of
  `generalTracks` with its TrackingParticle: `tp`, `tpbx`, `tpev` = the collision, 0 the signal) and `tp` (the charged
  TrackingParticles of crossing 0 with their production point).
- `vertices_17_Vertex.py` (FWLite, `common/recoCommon.py`), sections 1-4 = steps 1-5 of the .tex (section 4 holds steps 4
  and 5). The collision of a track is that of its TrackingParticle (none: a fake; another crossing: out-of-time); the
  collision of a vertex is the one with the largest sum of the weights of its tracks of weight > 0.5. A vertex is
  "matched" if it is the first vertex of its collision, "merged" if in addition a second collision has more than 30 % of
  the weight of the first, "split" if its collision already has a vertex, "fake" if no collision is behind it. The
  filter of step 2 is recomputed from the cuts of `TrackFilterForPVFinding` (`$R/RecoVertex/PrimaryVertexProducer/src/TrackFilterForPVFinding.cc`,
  lines 25-40), with the significance of `d_xy` to the beam spot, the beam width added in quadrature; it gives 0 tracks
  in a vertex that it does not select.
- `vertexPages_17_Vertex.py` (`common/recoDisplay.py`): `vertex_17_Vertex.pdf`, pages 1 `beamspot` (figure 17.2),
  2 `zview` (17.3, as PNG), 3 `resolution` and 5 `match` (17.4, side by side), 4 `zoom` (17.5, as PNG); it prints the
  numbers of the `resolution` page to `vertex_17_Vertex.log`.
- The inline blocks of the steps below (no file): the densities of step 1, the two configurations of the eras (steps 2-5),
  the score of step 4, the neighbours of step 3, the count of step 5, the sizes. Each was run once from `test/`; its output
  is shown under it.

## Step 1: the beam spot

```mermaid
flowchart LR
  gt["global tag 150X_mcRun3_2025_realistic_v1<br/>BeamSpotObjectsRcd:<br/>BeamSpotObjects_Realistic25ns_13p6TeVCollisions_Winter25_mc_v1"] --> bs["offlineBeamSpot<br/>BeamSpotProducer<br/>RecoVertex/BeamSpotProducer"]
  bs --> uses["d_xy of the tracks (step 2)<br/>constraint of WithBS (step 3)<br/>tracking regions (chapter 16)"]
  sim["SimBeamSpotObjectsRcd: SimBeamSpot_..._Early2024...v1_mc<br/>BetafuncEvtVtxGenerator (chapters 01, 08)"] --> truth["mix:MergedTrackTruth<br/>TrackingVertex: the 63 collisions"]
```

### The commands

    sed -n '/^-- offlineBeamSpot/,/^-- unsorted/p' 17_Vertex/out/params_17_Vertex.txt
    conddb list 150X_mcRun3_2025_realistic_v1 | grep -i beamspot
    conddb list 150X_mcRun4_realistic_v1 | grep -i beamspot
    conddb list BeamSpotObjects_Realistic25ns_13p6TeVCollisions_Winter25_mc_v1    # 1 IOV, 2024-12-10 12:47:43, bc4c19ec...
    conddb list BeamSpotObjects_HLLHC_z4p3cm_t193ns_14TeV_nominal_mc              # 1 IOV, 2016-12-12 22:00:50, 7a767b6c...
    conddb dump bc4c19ecc872f5335f55e46020fc2c3d51964b2a | sed -n '/<position/,/<betaStar/p'
    conddb dump 7a767b6cea1e1776dea10e02fcb4cc0c06735754 | sed -n '/<position/,/<betaStar/p'
    conddb list SimBeamSpot_Realistic25ns13p6TeVEarly2024CollisionVtxSmearingParameters_v1_mc   # 1 IOV, 2223f0e4...
    conddb dump 2223f0e4e230c6c0e0e887bb366612aa500d5822 | grep '<f'
    sed -n 86,88p $R/IOMC/EventVertexGenerators/src/BetafuncEvtVtxGenerator.cc       # width / sqrt(2)
    sed -n 111p $R/Configuration/AlCa/python/autoCond.py                             # phase2_realistic
    sed -n 4616,4617p $R/Configuration/PyReleaseValidation/python/relval_steps.py     # AVE_200_BX_25ns

The two `BeamSpotObjects` dumps hold, in order, the position (x, y, z), `sigmaZ`, the widths and their errors, the
slopes `dxdz` and `dydz`, the 7x7 covariance, `type`, the emittances and `betaStar`: 2025 `0.0285402 -0.0165855 0.403687`, `sigmaZ 3.59449`, widths
`8.25e-4 8.02e-4` cm, slopes `-1.104e-6 -9.565e-7`; Phase-2 `9.2e-6 -2.4e-7 0.0196`, `sigmaZ 4.25743`, widths
`1.093e-3 5.37e-4` cm, slopes 0. The simulated luminous region of 2025 (`SimBeamSpot_Realistic25ns13p6TeVEarly2024CollisionVtxSmearingParameters_v1_mc`,
the `SimBeamSpotObjectsRcd` of the same global tag, one IOV inserted 2024-08-01 10:38:26): `X0 0.0284683`, `Y0 -0.016576`, `Z0 0.416038`, `SigmaZ 3.6`, `BetaStar 30`,
`Emittance 5.725e-8`.

### Our analysis code

`vertices_17_Vertex.py`, section 1: `offlineBeamSpot`, the first `TrackingVertex` of each collision of crossing 0 in
`mix:MergedTrackTruth`, their mean and spread, the pileup collisions nearest to the signal, and the Gaussian
expectation for the 62 pileup collisions with a `TrackingVertex`. The densities of the red box (no Phase-2 job:
arithmetic on the two `sigmaZ` above) and the transverse width of the simulated luminous region:

```
python3 - 4.25743 3.59449 5.725e-08 30 <<'EOF'
# collisions per cm at the centre of a Gaussian luminous region, and in windows around it (no Phase-2 job: arithmetic)
import math, sys
sz2, sz3, eps, beta = (float(x) for x in sys.argv[1:5])
d = {}
for n, sz in ((200, sz2), (64, sz3)):
    d[n] = n / (math.sqrt(2 * math.pi) * sz)
    print('%3d collisions, sigma_z %.3f cm: %.1f per cm at the centre (one every %.2f mm); within +-1 mm %.1f, '
          'within +-0.2 cm %.1f' % (n, sz, d[n], 10 / d[n], 0.2 * d[n], 0.4 * d[n]))
print('ratio of the densities: %.2f' % (d[200] / d[64]))
print('simulated luminous region of 2025: sqrt(eps beta*) = %.1f um per beam, divided by sqrt(2): %.2f um' % (
    1e4 * math.sqrt(eps * beta), 1e4 * math.sqrt(eps * beta / 2)))
EOF
```

prints

```
200 collisions, sigma_z 4.257 cm: 18.7 per cm at the centre (one every 0.53 mm); within +-1 mm 3.7, within +-0.2 cm 7.5
 64 collisions, sigma_z 3.594 cm: 7.1 per cm at the centre (one every 1.41 mm); within +-1 mm 1.4, within +-0.2 cm 2.8
ratio of the densities: 2.64
simulated luminous region of 2025: sqrt(eps beta*) = 13.1 um per beam, divided by sqrt(2): 9.27 um
```

## Step 2: the tracks clustered in z

```mermaid
flowchart LR
  tk["generalTracks (chapter 16)"] --> f["TkFilterParameters<br/>TrackFilterForPVFinding<br/>RecoVertex/PrimaryVertexProducer"]
  bs["offlineBeamSpot"] --> f
  f --> da["TkClusParameters: DA_vect<br/>DAClusterizerInZ_vect<br/>RecoVertex/PrimaryVertexProducer"]
  da --> pv["unsortedOfflinePrimaryVertices<br/>PrimaryVertexProducer (steps 2 and 3)"]
  p2["Phase-2 only: unsortedOfflinePrimaryVertices4D<br/>DA2D_vect, DAClusterizerInZT_vect<br/>RecoVertex/Configuration RecoVertex_phase2_timing_cff"] -.-> tof["tofPID (TOFPIDProducer, RecoMTD/TimingIDTools)"]
```

### The commands

    sed -n '/^-- unsortedOfflinePrimaryVertices/,/^-- offlinePrimaryVertices$/p' 17_Vertex/out/params_17_Vertex.txt
    sed -n 10,44p $R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py    # filter (20: trackQuality), annealing
    sed -n '70,88p;135,140p' $R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py   # blocks; maxEta 4.0
    sed -n 16,40p $R/RecoVertex/PrimaryVertexProducer/src/TrackFilterForPVFinding.cc        # "any" = undefQuality
    sed -n 185,207p $R/RecoVertex/PrimaryVertexProducer/src/DAClusterizerInZ_vect.cc      # z error, d0 weight
    sed -n 4,19p $R/RecoVertex/Configuration/python/RecoVertex_phase2_timing_cff.py
    sed -n '504p;510,514p;1564,1570p' $R/RecoVertex/PrimaryVertexProducer/src/DAClusterizerInZT_vect.cc
    sed -n 660,728p $R/Configuration/PyReleaseValidation/python/upgradeWorkflowComponents.py

### Our analysis code

`vertices_17_Vertex.py`, section 2: the filter cut after cut, the truth of the tracks it loses at the impact parameter,
the selected tracks by origin, and the tracks of weight > 0 in a vertex of `unsortedOfflinePrimaryVertices`.

The configurations of the two eras, used by the red boxes of steps 2 to 5. No `cmsDriver.py` and no `cmsRun`: the
python configuration of the RECO and PAT steps is built for each era and the parameters are read from it (V1 compared
two `edmConfigDump` files of `cmsDriver.py --no_exec`; this block reads the same modules directly). The list of the
modules that read the 4D vertices is taken over all the producers and filters of the loaded configuration, before the
schedule prunes anything. Run once per era (about a minute each):

```
for e in 2025 Phase2; do echo "== $e"; python3 - $e <<'EOF'
# the vertex modules of the RECO and PAT steps, as the era sets them (no cmsRun: the python configuration only)
import sys
import FWCore.ParameterSet.Config as cms
if sys.argv[1] == '2025':
    from Configuration.Eras.Era_Run3_2025_cff import Run3_2025 as era
else:
    from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9 as era
p = cms.Process('RECO', era)
for cff in ('Configuration.StandardSequences.Reconstruction_cff', 'Configuration.StandardSequences.PATMC_cff',
            'CommonTools.ParticleFlow.pfNoPileUpJME_cff'):
    p.load(cff)
def get(path):
    obj = p
    for a in path.split('.'):
        obj = getattr(obj, a, None)
        if obj is None:
            return None
    return obj.value() if hasattr(obj, 'value') else obj
U, DA = 'unsortedOfflinePrimaryVertices', 'unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters'
for it in [U + '.TkFilterParameters.maxEta', U + '.TkClusParameters.algorithm'] + \
          [DA + '.' + k for k in ('coolingFactor', 'Tmin', 'Tpurge', 'Tstop', 'vertexSize', 'd0CutOff', 'dzCutOff',
                                  'zmerge', 'uniquetrkweight', 'runInBlocks')] + \
          ['offlinePrimaryVertices.jets', 'offlinePrimaryVertices.assignment.useTiming',
           'caloTowerForTrk.ecalInputs', 'caloTowerForTrk.hbheInput', 'caloTowerForTrk.hfInput', 'caloTowerForTrk.hoInput',
           'primaryVertexAssociation.vertices', 'primaryVertexAssociation.jets', 'primaryVertexAssociation.qualityForPrimary',
           'primaryVertexAssociation.assignment.useTiming', 'packedPFCandidates.vertexAssociator',
           'packedPFCandidates.storeTiming',
           'primaryVertexAssociationJME.assignment.maxDzForPrimaryAssignment',
           'primaryVertexAssociationJME.assignment.EtaMinUseDz',
           'primaryVertexAssociationJME.assignment.DzCutForChargedFromPUVtxs',
           'primaryVertexAssociationJME.assignment.useTiming', 'puppi.DeltaZCut', 'puppi.EtaMinUseDeltaZ',
           'puppi.vertexName', 'puppi.useVertexAssociation', 'pfPileUpJME.useVertexAssociation',
           'particleFlowTmp.vertexCollection',
           'particleFlowTmpBarrel.vertexCollection', 'goodOfflinePrimaryVertices.src',
           'offlineSlimmedPrimaryVertices.src', 'unsortedOfflinePrimaryVertices4D.TkClusParameters.algorithm',
           'offlinePrimaryVertices4D.assignment.useTiming', 'tofPID.vtxsSrc']:
    print('%-72s %s' % (it, get(it)))
print('%-72s %s' % (U + ' vertexTimeParameters',
                    [v.vertexTimeParameters.algorithm.value() if hasattr(v, 'vertexTimeParameters') else None
                     for v in p.unsortedOfflinePrimaryVertices.vertexCollections]))
def labels(ps):  # the module labels of every InputTag of a module
    for n in ps.parameterNames_():
        v = getattr(ps, n)
        if isinstance(v, cms.InputTag):
            yield v.getModuleLabel()
        elif isinstance(v, cms.VInputTag):
            for x in v:
                yield cms.InputTag(x).getModuleLabel() if isinstance(x, str) else x.getModuleLabel()
        elif isinstance(v, cms.PSet):
            yield from labels(v)
        elif isinstance(v, cms.VPSet):
            for x in v:
                yield from labels(x)
mods = dict(list(p.producers_().items()) + list(p.filters_().items()))
for target in ('unsortedOfflinePrimaryVertices4D', 'offlinePrimaryVertices4D'):
    print('%-72s %s' % ('modules that read ' + target, sorted(l for l, m in mods.items() if target in labels(m))))
EOF
done
```

prints (the blanks between name and value shortened)

```
== 2025
unsortedOfflinePrimaryVertices.TkFilterParameters.maxEta   2.4
unsortedOfflinePrimaryVertices.TkClusParameters.algorithm   DA_vect
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.coolingFactor 0.6
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.Tmin  2.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.Tpurge 2.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.Tstop 0.5
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.vertexSize 0.006
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.d0CutOff 3.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.dzCutOff 3.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.zmerge 0.01
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.uniquetrkweight 0.8
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.runInBlocks False
offlinePrimaryVertices.jets   ak4CaloJetsForTrk
offlinePrimaryVertices.assignment.useTiming   False
caloTowerForTrk.ecalInputs   [cms.InputTag("ecalRecHit","EcalRecHitsEB"), cms.InputTag("ecalRecHit","EcalRecHitsEE")]
caloTowerForTrk.hbheInput   hbhereco
caloTowerForTrk.hfInput   hfreco
caloTowerForTrk.hoInput   horeco
primaryVertexAssociation.vertices   offlinePrimaryVertices
primaryVertexAssociation.jets   ak4PFJets
primaryVertexAssociation.qualityForPrimary   2
primaryVertexAssociation.assignment.useTiming   False
packedPFCandidates.vertexAssociator   primaryVertexAssociation:original
packedPFCandidates.storeTiming   False
primaryVertexAssociationJME.assignment.maxDzForPrimaryAssignment   0.3
primaryVertexAssociationJME.assignment.EtaMinUseDz   2.4
primaryVertexAssociationJME.assignment.DzCutForChargedFromPUVtxs   0.2
primaryVertexAssociationJME.assignment.useTiming   False
puppi.DeltaZCut   0.3
puppi.EtaMinUseDeltaZ   2.4
puppi.vertexName   offlinePrimaryVertices
puppi.useVertexAssociation   False
pfPileUpJME.useVertexAssociation   False
particleFlowTmp.vertexCollection   offlinePrimaryVertices
particleFlowTmpBarrel.vertexCollection   offlinePrimaryVertices
goodOfflinePrimaryVertices.src   offlinePrimaryVertices
offlineSlimmedPrimaryVertices.src   offlinePrimaryVertices
unsortedOfflinePrimaryVertices4D.TkClusParameters.algorithm   DA2D_vect
offlinePrimaryVertices4D.assignment.useTiming   True
tofPID.vtxsSrc   unsortedOfflinePrimaryVertices4DwithPID
unsortedOfflinePrimaryVertices vertexTimeParameters   [None, None]
modules that read unsortedOfflinePrimaryVertices4D   ['offlinePrimaryVertices4D', 'offlinePrimaryVertices4DWithBS', 'trackWithVertexRefSelectorBeforeSorting4D']
modules that read offlinePrimaryVertices4D   ['ecalBarrelClusterFastTimer', 'offlineSlimmedPrimaryVertices4D', 'trackExtenderWithMTD', 'trackExtenderWithMTDBase']
== Phase2
unsortedOfflinePrimaryVertices.TkFilterParameters.maxEta   4.0
unsortedOfflinePrimaryVertices.TkClusParameters.algorithm   DA_vect
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.coolingFactor 0.6
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.Tmin  2.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.Tpurge 2.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.Tstop 0.5
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.vertexSize 0.006
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.d0CutOff 3.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.dzCutOff 3.0
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.zmerge 0.01
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.uniquetrkweight 0.8
unsortedOfflinePrimaryVertices.TkClusParameters.TkDAClusParameters.runInBlocks False
offlinePrimaryVertices.jets   ak4CaloJetsForTrk
offlinePrimaryVertices.assignment.useTiming   False
caloTowerForTrk.ecalInputs   [cms.InputTag("ecalRecHit","EcalRecHitsEB"), cms.InputTag("ecalRecHit","EcalRecHitsEE")]
caloTowerForTrk.hbheInput   hbhereco
caloTowerForTrk.hfInput   hfreco
caloTowerForTrk.hoInput   horeco
primaryVertexAssociation.vertices   offlinePrimaryVertices
primaryVertexAssociation.jets   ak4PFJets
primaryVertexAssociation.qualityForPrimary   2
primaryVertexAssociation.assignment.useTiming   False
packedPFCandidates.vertexAssociator   primaryVertexAssociation:original
packedPFCandidates.storeTiming   True
primaryVertexAssociationJME.assignment.maxDzForPrimaryAssignment   0.1
primaryVertexAssociationJME.assignment.EtaMinUseDz   4.0
primaryVertexAssociationJME.assignment.DzCutForChargedFromPUVtxs   0.2
primaryVertexAssociationJME.assignment.useTiming   False
puppi.DeltaZCut   0.1
puppi.EtaMinUseDeltaZ   4.0
puppi.vertexName   offlinePrimaryVertices
puppi.useVertexAssociation   False
pfPileUpJME.useVertexAssociation   False
particleFlowTmp.vertexCollection   None
particleFlowTmpBarrel.vertexCollection   offlinePrimaryVertices
goodOfflinePrimaryVertices.src   offlinePrimaryVertices
offlineSlimmedPrimaryVertices.src   offlinePrimaryVertices
unsortedOfflinePrimaryVertices4D.TkClusParameters.algorithm   DA2D_vect
offlinePrimaryVertices4D.assignment.useTiming   True
tofPID.vtxsSrc   unsortedOfflinePrimaryVertices4D
unsortedOfflinePrimaryVertices vertexTimeParameters   ['fromTracksPID', 'fromTracksPID']
modules that read unsortedOfflinePrimaryVertices4D   ['offlinePrimaryVertices4D', 'offlinePrimaryVertices4DWithBS', 'tofPID', 'trackWithVertexRefSelectorBeforeSorting4D']
modules that read offlinePrimaryVertices4D   ['ecalBarrelClusterFastTimer', 'offlineSlimmedPrimaryVertices4D', 'trackExtenderWithMTD', 'trackExtenderWithMTDBase']
```

In Phase-2 `particleFlowTmp` is a `PFCandidateListMerger` (barrel and HGCAL particles); the producer of the barrel,
`particleFlowTmpBarrel`, reads `offlinePrimaryVertices`. `trackExtenderWithMTDBase` is the template that
`trackExtenderWithMTD` is cloned from. The era `Phase2C17I13M9` is that of the workflows of the baseline geometry D110
(`upgradeWorkflowComponents.py`, lines 3171-3176: `ExtendedRun4D110`, `auto:phase2_realistic_T33`, `Phase2C17I13M9`;
D110 is the baseline: `Configuration/Geometry/README.md`, line 178).

## Step 3: the vertex fit

```mermaid
flowchart LR
  da["the clusters of step 2"] --> fit["AdaptiveVertexFitter + GeometricAnnealing<br/>RecoVertex/AdaptiveVertexFit, RecoVertex/VertexTools"]
  bs["offlineBeamSpot"] --> fitbs["the same with the beam constraint (WithBS)"]
  da --> fitbs
  fit --> u["unsortedOfflinePrimaryVertices<br/>PrimaryVertexProducer<br/>RecoVertex/PrimaryVertexProducer"]
  fitbs --> ubs["unsortedOfflinePrimaryVertices:WithBS"]
  u --> s4["step 4: offlinePrimaryVertices"]
  ubs --> s4bs["offlinePrimaryVerticesWithBS"]
  first["firstStepPrimaryVertices (chapter 16)"]
```

### The commands

    sed -n 46,62p $R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py    # the two fits
    sed -n 78,102p $R/RecoVertex/PrimaryVertexProducer/plugins/PrimaryVertexProducer.cc     # fitter, maxDistanceToBeam
    sed -n 280,290p $R/RecoVertex/PrimaryVertexProducer/plugins/PrimaryVertexProducer.cc    # vertex times, sum pt2 sort
    sed -n 1,40p $R/RecoVertex/VertexTools/src/GeometricAnnealing.cc
    sed -n 355,366p $R/RecoVertex/VertexPrimitives/src/CachingVertex.cc                    # ndof = 2 sum w - 3
    sed -n 87,90p $R/RecoVertex/Configuration/python/RecoVertex_cff.py                      # Phase-2: fromTracksPID
    sed -n 37,49p $R/RecoVertex/PrimaryVertexProducer/interface/VertexTimeAlgorithmBase.h
    sed -n 80,95p $R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py           # tofPID:t0

### Our analysis code

`vertices_17_Vertex.py`, section 3: the collections, vertex 0 with and without the beam constraint, the table of the
50 vertices with their collision, purity and class, the composition of the vertices near the signal and their signal
tracks, the collisions without a vertex, and the miss in z; `vertexPages_17_Vertex.py` the pull of page 3
(`vertex_17_Vertex.log`). The rules that the signal tracks of vertices 4 and 19 meet in steps 4 and 5 (the pitfall of
step 3):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 17_Vertex/out/assoc_17_Vertex.root 17_Vertex/out/dump_17_Vertex.root <<'EOF'
# step 3: the signal tracks in the fits of vertices 4 and 19, and the vertex that the RECO and JME rules give them
import sys
sys.path.insert(0, 'common')
import recoCommon as rc
reco, assocf, dumpf = sys.argv[1:4]
ev, av = rc.Event(reco), rc.Event(assocf)
opv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
good = av.get('vector<reco::Vertex>', 'goodOfflinePrimaryVertices')
cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
key2cand = {cands[k].track().key(): k for k in range(cands.size())}
Q = {7: 'UsedInFit', 6: 'PrimaryDz', 4: 'BTrack', 2: 'OtherDz', 1: 'NotReconstructedPrimary'}
rules = {lab: (av.get('edm::Association<vector<reco::Vertex> >', lab), av.get('edm::ValueMap<int>', lab))
         for lab in ('pvRECO', ('pvJME', 'original'))}
trk = {r['idx']: r for r in rc.tree_rows(dumpf, 'trk')}
for iv in (4, 19):
    v = opv[iv]
    for j in range(v.tracksSize()):
        ref = v.trackRefAt(j)
        r = trk.get(ref.key())
        if v.trackWeight(ref) <= 0.5 or r is None or r['tp'] < 0 or r['tpbx'] != 0 or r['tpev'] != 0:
            continue
        k = key2cand.get(ref.key())
        out = []
        for lab, (a, q) in rules.items():
            if k is None:
                out.append('not given to the sorter')
                continue
            vtx = a.get(k)
            # pvJME is an association to goodOfflinePrimaryVertices: give the z, to compare with the ranks of opv
            out.append('%s: z %.4f (%s)' % (lab if isinstance(lab, str) else 'pvJME', vtx.z(), Q[q.get(k)]))
        print('vertex %2d (z %.4f): signal track pt %.2f, weight %.2f, highPurity %d -> %s' % (
            iv, v.z(), ref.pt(), v.trackWeight(ref), ref.quality(ref.highPurity), '; '.join(out)))
EOF
```

prints

```
vertex  4 (z 3.0486): signal track pt 0.20, weight 0.95, highPurity 1 -> not given to the sorter; not given to the sorter
vertex  4 (z 3.0486): signal track pt 0.23, weight 0.95, highPurity 1 -> not given to the sorter; not given to the sorter
vertex  4 (z 3.0486): signal track pt 1.22, weight 0.92, highPurity 1 -> pvRECO: z 3.0486 (UsedInFit); pvJME: z 3.0486 (UsedInFit)
vertex  4 (z 3.0486): signal track pt 1.97, weight 0.74, highPurity 1 -> pvRECO: z 3.0486 (UsedInFit); pvJME: z 3.0486 (UsedInFit)
vertex  4 (z 3.0486): signal track pt 0.63, weight 0.85, highPurity 1 -> pvRECO: z 3.0486 (UsedInFit); pvJME: z 3.0486 (UsedInFit)
vertex  4 (z 3.0486): signal track pt 0.67, weight 0.64, highPurity 1 -> pvRECO: z 3.0486 (UsedInFit); pvJME: z 3.0486 (UsedInFit)
vertex 19 (z 3.2057): signal track pt 0.65, weight 0.94, highPurity 1 -> pvRECO: z 3.2057 (UsedInFit); pvJME: z 3.2057 (UsedInFit)
vertex 19 (z 3.2057): signal track pt 1.21, weight 0.93, highPurity 1 -> pvRECO: z 3.2057 (UsedInFit); pvJME: z 3.2057 (UsedInFit)
vertex 19 (z 3.2057): signal track pt 0.93, weight 0.93, highPurity 1 -> pvRECO: z 3.2057 (UsedInFit); pvJME: z 3.2057 (UsedInFit)
vertex 19 (z 3.2057): signal track pt 0.71, weight 0.94, highPurity 1 -> pvRECO: z 3.2057 (UsedInFit); pvJME: z 3.2057 (UsedInFit)
vertex 19 (z 3.2057): signal track pt 0.65, weight 0.93, highPurity 1 -> pvRECO: z 3.2057 (UsedInFit); pvJME: z 3.2057 (UsedInFit)
vertex 19 (z 3.2057): signal track pt 0.69, weight 0.92, highPurity 1 -> pvRECO: z 3.2057 (UsedInFit); pvJME: z 3.2057 (UsedInFit)
```

The two tracks of 0.20 and 0.23 GeV are below the 0.3 GeV of `trackWithVertexRefSelectorBeforeSorting`.

## Step 4: the leading vertex

```mermaid
flowchart LR
  tk["generalTracks"] --> sel["trackWithVertexRefSelectorBeforeSorting<br/>TrackWithVertexRefSelector<br/>CommonTools/RecoAlgos"]
  u["unsortedOfflinePrimaryVertices"] --> sel
  sel --> cand["trackRefsForJetsBeforeSorting<br/>ChargedRefCandidateProducer ('pi+')<br/>CommonTools/RecoAlgos"]
  ct["caloTowerForTrk<br/>CaloTowersCreator<br/>RecoLocalCalo/CaloTowersCreator"] --> cj["ak4CaloJetsForTrk<br/>FastjetJetProducer<br/>RecoJets/JetProducers"]
  cand --> sort["offlinePrimaryVertices (and WithBS)<br/>RecoChargedRefCandidatePrimaryVertexSorter<br/>CommonTools/RecoAlgos: PrimaryVertexAssignment, PrimaryVertexSorting"]
  u --> sort
  cj --> sort
  sort --> again["small job: pvRECO (the same module on the RECO products)"]
```

### The commands

    sed -n '/^-- offlinePrimaryVertices$/,/^-- offlinePrimaryVerticesWithBS/p;/^-- trackWithVertexRef/,/^== /p' 17_Vertex/out/params_17_Vertex.txt
    sed -n '182,220p;311,389p' $R/CommonTools/RecoAlgos/plugins/PrimaryVertexSorter.h   # assign, score q >= 3, sort; defaults
    sed -n 18,27p $R/CommonTools/RecoAlgos/interface/PrimaryVertexAssignment.h            # the qualities
    sed -n 15,189p $R/CommonTools/RecoAlgos/src/PrimaryVertexAssignment.cc                 # the rules
    sed -n 18,73p $R/CommonTools/RecoAlgos/src/PrimaryVertexSorting.cc                     # the score
    sed -n 5,8p $R/RecoJets/JetProducers/python/TracksForJets_cff.py                       # 'pi+'
    sed -n '6,14p;31p' $R/RecoJets/JetProducers/python/caloJetsForTrk_cff.py
    sed -n '116p;178p' $R/Configuration/Geometry/README.md                                  # C18, D110

### Our analysis code

`vertices_17_Vertex.py`, section 4: the signal vertex, the stored scores (`pvRECO`, `ValueMap<float>`), and the
1445 tracks by quality and vertex with the RECO and the JME rules. The score of the first vertices, recomputed from the
association of the small job with the code of `PrimaryVertexSorting.cc` (a plain anti-kT in python: it gives the
stored value), and the two pions of the b-hadron decay:

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 17_Vertex/out/assoc_17_Vertex.root 17_Vertex/out/dump_17_Vertex.root <<'EOF'
# step 4: the score of the first vertices recomputed from the association of the small job, and two tracks of the b jet
import sys, math, collections
sys.path.insert(0, 'common')
import recoCommon as rc
reco, assocf, dumpf = sys.argv[1:4]
ev, av = rc.Event(reco), rc.Event(assocf)
gt = ev.get('vector<reco::Track>', 'generalTracks')
opv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
assoc = av.get('edm::Association<vector<reco::Vertex> >', 'pvRECO')
qual = av.get('edm::ValueMap<int>', 'pvRECO')
score = av.get('edm::ValueMap<float>', 'pvRECO')
trk = {r['idx']: r for r in rc.tree_rows(dumpf, 'trk')}
def origin(i):
    r = trk.get(i)
    return 'fake' if r is None or r['tp'] < 0 else ('signal' if r['tpbx'] == 0 and r['tpev'] == 0 else 'pileup')
def antikt(ps, R=0.4):  # plain anti-kT on (px, py, pz, E), as fastjet does it for a few tens of particles
    ps, jets = [list(p) for p in ps], []
    while ps:
        k = [(math.hypot(p[0], p[1]), 0.5 * math.log((p[3] + p[2]) / (p[3] - p[2])), math.atan2(p[1], p[0])) for p in ps]
        best = min((1 / k[i][0] ** 2, i, -1) for i in range(len(ps)))
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                dphi = abs(k[i][2] - k[j][2]); dphi = min(dphi, 2 * math.pi - dphi)
                d = min(k[i][0] ** -2, k[j][0] ** -2) * ((k[i][1] - k[j][1]) ** 2 + dphi ** 2) / R ** 2
                best = min(best, (d, i, j))
        _, i, j = best
        if j < 0:
            jets.append(ps.pop(i))
        else:
            ps[i] = [a + b for a, b in zip(ps[i], ps[j])]; ps.pop(j)
    return jets
byv = collections.defaultdict(list)
for k in range(cands.size()):
    a = assoc.get(k)
    if a.isNonnull() and qual.get(k) >= 3:  # qualityForPrimary = 3: UsedInFit, PrimaryDz, PrimaryV0, BTrack, Unused
        byv[a.key()].append(k)
for iv in (0, 1, 2, 4):
    ps, who = [], collections.Counter()
    for k in byv[iv]:
        c = cands[k]; t = gt[c.track().key()]
        s = max(0., (c.pt() - t.ptError()) / c.pt())
        if s > 0:
            ps.append((c.px() * s, c.py() * s, c.pz() * s, c.energy() * s))
        who[origin(c.track().key())] += 1
    jets = antikt(ps)
    jpt = sorted((math.hypot(j[0], j[1]) for j in jets), reverse=True)
    s2 = sum(0.64 * p * p for p in jpt)
    met = math.hypot(sum(j[0] for j in jets), sum(j[1] for j in jets)) - 2 * math.sqrt(sum(jpt))
    mpt = math.hypot(sum(j[0] for j in jets), sum(j[1] for j in jets))
    print('vertex %d: %d tracks of quality >= 3 (%s); %d track jets, the first %s GeV; sum (0.8 pt)^2 %.1f; missing pt %.1f, '
          '2 sqrt(sum ET) %.1f, MET term %.1f; score %.1f, stored %.1f' % (
              iv, len(byv[iv]), ', '.join('%s %d' % kv for kv in who.most_common()), len(jets),
              ', '.join('%.1f' % p for p in jpt[:3]), s2, mpt, 2 * math.sqrt(sum(jpt)), max(met, 0) ** 2,
              s2 + max(met, 0) ** 2, score.get(iv)))
calo = [j for j in ev.get('vector<reco::CaloJet>', 'ak4CaloJetsForTrk') if j.pt() > 25]
print('ak4CaloJetsForTrk above 25 GeV: %d, of which %d within |eta| < 2.5' % (len(calo), sum(abs(j.eta()) < 2.5 for j in calo)))
Q = {7: 'UsedInFit', 6: 'PrimaryDz', 4: 'BTrack', 2: 'OtherDz', 1: 'NotReconstructedPrimary'}
for k in range(cands.size()):
    c = cands[k]; t = gt[c.track().key()]
    if not any(abs(c.pt() - x) < 0.005 for x in (13.21, 11.05)):
        continue
    j = min(calo, key=lambda j: rc.dr(j.eta(), j.phi(), c.eta(), c.phi()))
    print('track pt %.2f eta %.2f: sigma_dz %.4f cm; ' % (c.pt(), c.eta(), t.dzError()) + '; '.join(
        'to vertex %d dz %+.4f cm, dz/sqrt(sigma_dz^2 + sigma_z(vertex)^2) %.1f' % (
            iv, t.dz(opv[iv].position()), abs(t.dz(opv[iv].position())) / math.hypot(t.dzError(), opv[iv].zError()))
        for iv in (0, 4)) + '; nearest calo jet above 25 GeV: %.1f GeV at eta %.2f, Delta R %.3f; RECO rules: vertex %d, %s' % (
            j.pt(), j.eta(), rc.dr(j.eta(), j.phi(), c.eta(), c.phi()), assoc.get(k).key(), Q[qual.get(k)]))
EOF
```

prints

```
vertex 0: 70 tracks of quality >= 3 (signal 63, fake 6, pileup 1); 37 track jets, the first 36.9, 8.8, 7.4 GeV; sum (0.8 pt)^2 1023.2; missing pt 41.6, 2 sqrt(sum ET) 19.8, MET term 476.2; score 1499.4, stored 1499.4
vertex 1: 53 tracks of quality >= 3 (pileup 51, fake 2); 28 track jets, the first 28.0, 16.2, 6.5 GeV; sum (0.8 pt)^2 757.7; missing pt 5.0, 2 sqrt(sum ET) 18.9, MET term 0.0; score 757.7, stored 757.7
vertex 2: 102 tracks of quality >= 3 (pileup 99, fake 3); 54 track jets, the first 15.7, 6.8, 6.6 GeV; sum (0.8 pt)^2 397.8; missing pt 9.0, 2 sqrt(sum ET) 22.5, MET term 0.0; score 397.8, stored 397.8
vertex 4: 19 tracks of quality >= 3 (pileup 11, signal 6, fake 2); 15 track jets, the first 10.9, 2.5, 1.9 GeV; sum (0.8 pt)^2 87.5; missing pt 10.8, 2 sqrt(sum ET) 10.0, MET term 0.7; score 88.2, stored 88.2
ak4CaloJetsForTrk above 25 GeV: 12, of which 3 within |eta| < 2.5
track pt 13.21 eta -1.54: sigma_dz 0.0038 cm; to vertex 0 dz -0.0256 cm, dz/sqrt(sigma_dz^2 + sigma_z(vertex)^2) 5.9; to vertex 4 dz +0.0300 cm, dz/sqrt(sigma_dz^2 + sigma_z(vertex)^2) 5.6; nearest calo jet above 25 GeV: 64.3 GeV at eta -1.58, Delta R 0.038; RECO rules: vertex 0, BTrack
track pt 11.05 eta -1.53: sigma_dz 0.0046 cm; to vertex 0 dz -0.0313 cm, dz/sqrt(sigma_dz^2 + sigma_z(vertex)^2) 6.2; to vertex 4 dz +0.0244 cm, dz/sqrt(sigma_dz^2 + sigma_z(vertex)^2) 4.1; nearest calo jet above 25 GeV: 64.3 GeV at eta -1.58, Delta R 0.047; RECO rules: vertex 4, PrimaryDz
```

The closest vertex in z significance (`PrimaryVertexAssignment.cc`, line 89) divides by the track error alone: for the
13.21 GeV pion 0.0256/0.0038 = 6.7 to vertex 0 and 0.0300/0.0038 = 7.9 to vertex 4, so vertex 0 is the closest, and the
test of `PrimaryDz` (lines 115-122, the vertex error added) gives 5.9 > 5; for the 11.05 GeV pion vertex 4 is the
closest (5.3 against 6.8) and the test gives 4.1 < 5.

## Step 5: the association for the later chapters

```mermaid
flowchart LR
  pf["particleFlow (chapter 21)"] --> pva["primaryVertexAssociation<br/>PFCandidatePrimaryVertexSorter<br/>CommonTools/RecoAlgos"]
  opv["offlinePrimaryVertices"] --> pva
  pfj["ak4PFJets"] --> pva
  pva -->|original| pk["packedPFCandidates<br/>PATPackedCandidateProducer<br/>PhysicsTools/PatAlgos"] --> fpv["fromPV() (PackedCandidate.h)<br/>chapter 28"]
  opv --> good["goodOfflinePrimaryVertices<br/>VertexSelector, CommonTools/RecoAlgos"]
  jme["primaryVertexAssociationJME (not run)<br/>CommonTools/ParticleFlow pfNoPileUpJME_cff"] -.numbers.-> chs["pfPileUpJME (PFPileUp)<br/>CommonTools/ParticleFlow"]
  jme -.numbers.-> pup["puppi (PuppiProducer)<br/>CommonTools/PileupAlgos"]
  good --> pvjme["small job: pvJME<br/>(the JME numbers on the 1445 tracks)"]
```

### The commands

    sed -n '/^-- goodOfflinePrimaryVertices/,$p' 17_Vertex/out/params_17_Vertex.txt
    cat -n $R/CommonTools/RecoAlgos/python/primaryVertexAssociation_cfi.py | sed -n 1,9p
    sed -n '6p;8p;47,48p' $R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py
    sed -n '37p;285,289p' $R/PhysicsTools/PatAlgos/plugins/PATPackedCandidateProducer.cc
    sed -n 719,743p $R/DataFormats/PatCandidates/interface/PackedCandidate.h
    sed -n 8,32p $R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py
    sed -n '28,36p;74,78p' $R/CommonTools/PileupAlgos/python/Puppi_cff.py
    sed -n 92,101p $R/CommonTools/RecoAlgos/src/PrimaryVertexAssignment.cc                  # the time, if useTiming
    python3 common/recoParams.py 24_JEC/step8_MINIAOD_24_JEC_cfg.py primaryVertexAssociation  # the PAT job of the book

The last command prints `PFCandidatePrimaryVertexSorter` with `jets ak4PFJets`, `particles particleFlow`, `vertices
offlinePrimaryVertices`, `qualityForPrimary 2`, `maxDzForPrimaryAssignment 0.1`, `maxDzSigForPrimaryAssignment 5`,
`maxDzErrorForPrimaryAssignment 0.05`, `useTiming False`, `produceAssociationToOriginalVertices True`,
`produceSortedVertices False`.

### Our analysis code

`vertices_17_Vertex.py`, section 4: the 1445 tracks by quality and vertex with the JME rules, the changes from the
RECO rules, and the tracks of the b jet (with the RECO and JME vertex of each and the production point of the signal
particle); it writes `ledger_17_Vertex.txt` (the b-jet table). The count of the changes:

```
python3 - 17_Vertex/out/vertices_17_Vertex.txt <<'EOF'
# step 5: how many of the 1445 tracks change their quality or leave or join vertex 0 between the RECO and the JME rules
import re, sys
line = next(l for l in open(sys.argv[1]) if l.startswith('RECO rules -> JME rules'))
pairs = re.findall(r'(\S+) -> (\S+) (\d+)', line.split(':', 1)[1])
print('%d kinds of change, %d tracks' % (len(pairs), sum(int(n) for _, _, n in pairs)))
print('to BTrack: %d; PrimaryDz/other before: %d' % (
    sum(int(n) for a, b, n in pairs if b.startswith('BTrack')), sum(int(n) for a, b, n in pairs if a == 'PrimaryDz/other')))
EOF
```

prints

```
16 kinds of change, 213 tracks
to BTrack: 87; PrimaryDz/other before: 136
```

(87 new `BTrack` plus the 4 of the RECO rules that stay = 91.)

## The output file

The chapter reads the RECO file of chapter 15 (56.6 MB, one event) and writes `out/assoc_17_Vertex.root` (1.9 MB, one
event: the size is the metadata of the file, not the products) and `out/dump_17_Vertex.root` (0.57 MB, the trees `trk`
and `tp`). The products read, and those the small job adds (process `VTX17`), with their compressed size in the file:

| product | type | kB | step |
|---|---|---|---|
| `offlineBeamSpot::RECO` | `reco::BeamSpot` | 0.4 | 1 |
| `mix:MergedTrackTruth::DIGI` | `vector<TrackingVertex>` / `vector<TrackingParticle>` | 4734.9 / 18638.9 | truth |
| `generalTracks::RECO` | `vector<reco::Track>` | 191.1 | 2 |
| `unsortedOfflinePrimaryVertices::RECO`, `:WithBS` | `vector<reco::Vertex>` | 6.4, 6.3 | 2, 3 |
| `offlinePrimaryVertices::RECO` | `vector<reco::Vertex>` + `Association` + `ValueMap<float>` (score) + `ValueMap<int>` (quality) | 6.4 + 1.8 + 0.5 + 0.7 | 4 |
| `offlinePrimaryVerticesWithBS::RECO` | the same | 6.3 + 1.8 + 0.5 + 0.7 | 3, 4 |
| `firstStepPrimaryVertices::RECO` | `vector<reco::Vertex>` | 3.8 | 3 |
| `ak4CaloJetsForTrk::RECO` | `vector<reco::CaloJet>` | 6.5 | 4 |
| `ak4PFJets::RECO` | `vector<reco::PFJet>` | 12.1 | 5 |
| `trackWithVertexRefSelectorBeforeSorting::VTX17` | `RefVector<vector<reco::Track>>` | 3.4 | 4 (new) |
| `trackRefsForJetsBeforeSorting::VTX17` | `vector<reco::RecoChargedRefCandidate>` (1445) | 35.3 | 4 (new) |
| `pvRECO::VTX17` | `vector<reco::Vertex>` + `Association` + `ValueMap<float>` + `ValueMap<int>` | 7.3 + 2.4 + 0.5 + 0.7 | 4 (new) |
| `goodOfflinePrimaryVertices::VTX17` | `vector<reco::Vertex>` (48) | 7.4 | 5 (new) |
| `pvJME:original::VTX17` | `Association` + `ValueMap<float>` + `ValueMap<int>` | 2.4 + 0.5 + 0.7 | 5 (new) |

The `Association` and `ValueMap<int>` of `offlinePrimaryVertices::RECO` hold the vertex and the quality of 1445 entries,
but the 1445 candidates they refer to (`trackRefsForJetsBeforeSorting::RECO`) are not in the file: this is why the small
job remakes them. The score `ValueMap<float>` of the file is readable and equal to that of `pvRECO`:

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# what the RECO file keeps of the sorter of step 4
import sys
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event(sys.argv[1])
s = ev.get('edm::ValueMap<float>', 'offlinePrimaryVertices')
q = ev.get('edm::ValueMap<int>', 'offlinePrimaryVertices')
a = ev.get('edm::Association<vector<reco::Vertex> >', 'offlinePrimaryVertices')
print('score map size %d, ids %d; first five %s' % (s.size(), s.ids().size(), ['%.1f' % s.get(i) for i in range(5)]))
print('quality map size %d; association size %d' % (q.size(), a.size()))
print('trackRefsForJetsBeforeSorting in the file:', ev.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting') is not None)
EOF
```

prints

```
score map size 50, ids 1; first five ['1499.4', '757.7', '397.8', '143.3', '88.2']
quality map size 1445; association size 1445
trackRefsForJetsBeforeSorting in the file: False
```

The sizes of the table:

```
for f in "17_Vertex/out/assoc_17_Vertex.root" "15_CaloHit/out/step7_RECO_15_CaloHit.root offlineBeamSpot,generalTracks,unsortedOfflinePrimaryVertices,offlinePrimaryVertices,offlinePrimaryVerticesWithBS,firstStepPrimaryVertices,ak4CaloJetsForTrk,mix,ak4PFJets"; do
python3 - $f <<'EOF'
# the branches of the Events tree: label, type, compressed size in the file (one event: the sizes include the overhead)
import sys, ROOT
ROOT.gErrorIgnoreLevel = ROOT.kError
f = ROOT.TFile.Open(sys.argv[1]); t = f.Get('Events')
want = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for b in t.GetListOfBranches():
    n = b.GetName()
    if not n.endswith('.') or n.startswith('EventAux') or (want and not any(n.split('_')[1] == w for w in want)):
        continue
    typ, lab, inst, proc = n[:-1].split('_')
    print('%-48s %-58s %8.1f kB' % (lab + (':' + inst if inst else '') + '::' + proc, b.GetClassName(), b.GetZipBytes('*') / 1024.))
EOF
done
```

prints

```
pvRECO::VTX17                                    edm::Wrapper<edm::Association<vector<reco::Vertex> > >          2.4 kB
pvJME:original::VTX17                            edm::Wrapper<edm::Association<vector<reco::Vertex> > >          2.4 kB
trackWithVertexRefSelectorBeforeSorting::VTX17   edm::Wrapper<edm::RefVector<vector<reco::Track>,reco::Track,edm::refhelper::FindUsingAdvance<vector<reco::Track>,reco::Track> > >      3.4 kB
TriggerResults::VTX17                            edm::Wrapper<edm::TriggerResults>                               0.3 kB
pvRECO::VTX17                                    edm::Wrapper<edm::ValueMap<float> >                             0.5 kB
pvJME:original::VTX17                            edm::Wrapper<edm::ValueMap<float> >                             0.5 kB
pvRECO::VTX17                                    edm::Wrapper<edm::ValueMap<int> >                               0.7 kB
pvJME:original::VTX17                            edm::Wrapper<edm::ValueMap<int> >                               0.7 kB
trackRefsForJetsBeforeSorting::VTX17             edm::Wrapper<vector<reco::RecoChargedRefCandidate> >           35.3 kB
goodOfflinePrimaryVertices::VTX17                edm::Wrapper<vector<reco::Vertex> >                             7.4 kB
pvRECO::VTX17                                    edm::Wrapper<vector<reco::Vertex> >                             7.3 kB
mix::MIX                                         edm::Wrapper<CrossingFramePlaybackInfoNew>                      1.4 kB
mix::DIGI                                        edm::Wrapper<CrossingFramePlaybackInfoNew>                      1.4 kB
mix:MergedTrackTruth::DIGI                       edm::Wrapper<vector<TrackingParticle> >                     18638.9 kB
mix:MergedTrackTruth::DIGI                       edm::Wrapper<vector<TrackingVertex> >                        4734.9 kB
mix:AffectedAPVList::DIGI                        edm::Wrapper<vector<pair<int,bitset<6> > > >                    0.3 kB
ak4PFJets:rho::RECO                              edm::Wrapper<double>                                            0.2 kB
ak4PFJets:sigma::RECO                            edm::Wrapper<double>                                            0.2 kB
firstStepPrimaryVertices::RECO                   edm::Wrapper<edm::Association<vector<reco::Vertex> > >          0.9 kB
offlinePrimaryVertices::RECO                     edm::Wrapper<edm::Association<vector<reco::Vertex> > >          1.8 kB
offlinePrimaryVerticesWithBS::RECO               edm::Wrapper<edm::Association<vector<reco::Vertex> > >          1.8 kB
generalTracks::RECO                              edm::Wrapper<edm::OwnVector<TrackingRecHit,edm::ClonePolicy<TrackingRecHit> > >    138.2 kB
firstStepPrimaryVertices::RECO                   edm::Wrapper<edm::ValueMap<float> >                             0.5 kB
offlinePrimaryVertices::RECO                     edm::Wrapper<edm::ValueMap<float> >                             0.5 kB
offlinePrimaryVerticesWithBS::RECO               edm::Wrapper<edm::ValueMap<float> >                             0.5 kB
firstStepPrimaryVertices::RECO                   edm::Wrapper<edm::ValueMap<int> >                               0.4 kB
offlinePrimaryVertices::RECO                     edm::Wrapper<edm::ValueMap<int> >                               0.7 kB
offlinePrimaryVerticesWithBS::RECO               edm::Wrapper<edm::ValueMap<int> >                               0.7 kB
offlineBeamSpot::RECO                            edm::Wrapper<reco::BeamSpot>                                    0.4 kB
ak4PFJets:rhos::RECO                             edm::Wrapper<vector<double> >                                   0.2 kB
ak4PFJets:sigmas::RECO                           edm::Wrapper<vector<double> >                                   0.2 kB
generalTracks:MVAValues::RECO                    edm::Wrapper<vector<float> >                                    6.7 kB
ak4CaloJetsForTrk::RECO                          edm::Wrapper<vector<reco::CaloJet> >                            6.5 kB
ak4PFJets::RECO                                  edm::Wrapper<vector<reco::PFJet> >                             12.1 kB
generalTracks::RECO                              edm::Wrapper<vector<reco::Track> >                            191.1 kB
generalTracks::RECO                              edm::Wrapper<vector<reco::TrackExtra> >                       949.3 kB
firstStepPrimaryVertices::RECO                   edm::Wrapper<vector<reco::Vertex> >                             3.8 kB
offlinePrimaryVertices::RECO                     edm::Wrapper<vector<reco::Vertex> >                             6.4 kB
offlinePrimaryVerticesWithBS::RECO               edm::Wrapper<vector<reco::Vertex> >                             6.3 kB
unsortedOfflinePrimaryVertices::RECO             edm::Wrapper<vector<reco::Vertex> >                             6.4 kB
unsortedOfflinePrimaryVertices:WithBS::RECO      edm::Wrapper<vector<reco::Vertex> >                             6.3 kB
```

## The numbers

Sources: `V` = `17_Vertex/out/vertices_17_Vertex.txt` (section and line), `L` = `17_Vertex/out/ledger_17_Vertex.txt`,
`P` = `17_Vertex/out/params_17_Vertex.txt`, `G` = `17_Vertex/out/vertex_17_Vertex.log`, the inline blocks above
(`density`, `eras`, `score`, `neighbours`, `changes`, `RECO file`), the release (`$R/...`, file and line) and `conddb`.

### What this chapter is about, From the previous chapter

- 65 collisions, 64 of pileup: `V` 1 ("the collisions [11, 28] of 0-64"), `chapter_08_PU.md` (NPU=64); luminous region
  about 10 um wide and 3.6 cm long: `V` 1 (spreads 10.4 / 7.9 um, 3.329 cm) and the payload `SigmaZ 3.6`.
- generalTracks 1957, 1696 high purity: `V` 2 ("generalTracks: 1957, highPurity 1696"); 63 of 65 collisions with a
  TrackingVertex, 11 and 28 without: `V` 1.
- sigma_z 3.6 cm around z 0.416 cm; 9.3 um = sqrt(eps beta*/2), 13 um per beam: the SimBeamSpot payload (step 1
  commands) and `density`; `BetafuncEvtVtxGenerator.cc` lines 86-88 (`X = sigma_x(z)/sqrt(2)`, "need sqrt(2) for
  beamspot width relative to single beam width").
- HLT: 27 pixel vertices, signal first, three kept: `chapter_14_HLT.tex` lines 407-413 and
  `14_HLT/out/ledger_14_HLT.txt` lines 78-80; PF vertex 0 at z = 3.1145 cm: the same ledger, line 71 ("vertex PF 0:
  z=3.1145 ... sim=signal").
- The score, association and quality of 1445 entries in the RECO file, without the candidates: `RECO file` block; the
  same 50 vertices in the same order: `V` 3 ("the sorter run again ... gives the same sorted collection: True"), the
  same scores: `RECO file` and `score` blocks.

### Step 1: the beam spot

- x0 0.0285, y0 -0.0166, z0 0.404 cm, sigma_z 3.594 cm, widths 8.3 / 8.0 um, slopes 1e-6: `V` 1 line 1 and the
  `conddb dump` (`0.0285402 -0.0165855 0.403687`, `3.59449`, `-1.104e-6 -9.565e-7`); payload name and global tag:
  step 1 commands.
- 63 collisions, mean x 0.0284, y -0.0167, z 0.595 cm, spreads 10.4 / 7.9 um / 3.33 cm; signal at z 3.112 cm: `V` 1.
- 0.75 sigma_z; 62 pileup collisions; 6.9 per cm at the centre, 5.2 at the signal, 2.1 within 0.2 cm, 10.4 within 1 cm:
  `V` 1 ("expected from the beam spot ..."); the event has 2 and 10, nearest 0.064 and 0.094 cm: `V` 1.
- "a thousand times the resolution": 3.6 cm against the 11 to 40 um errors of the first vertices (`V` 3 table: 20 um
  for vertex 0, 3.6 cm / 20 um = 1800).

### Step 1, red: 200 collisions in a luminous region of 4.3 cm (release CMSSW_15_0_5, conddb)

- `$R/Configuration/AlCa/python/autoCond.py` line 111: `'phase2_realistic' : '150X_mcRun4_realistic_v1'` (line 107:
  `'phase1_2025_realistic' : '150X_mcRun3_2025_realistic_v1'`).
- `conddb list 150X_mcRun4_realistic_v1`: `BeamSpotObjectsRcd` = `BeamSpotObjects_HLLHC_z4p3cm_t193ns_14TeV_nominal_mc`;
  `conddb list` of the tag: one IOV, inserted 2016-12-12 22:00:50, hash `7a767b6cea1e...`; `conddb dump`: position
  `9.23526e-06 -2.44781e-07 1.96042e-02`, `sigmaZ 4.25743`, widths `1.093e-3` and `5.37e-4` cm, `dxdz = dydz = 0`.
- 200 collisions: `$R/Configuration/PyReleaseValidation/python/relval_steps.py` lines 4616-4617 (`elif 'Run4' in ds:`
  ... `'--pileup':'AVE_200_BX_25ns'`).
- 19 (18.7) per cm, one every 0.53 mm; 7 (7.1) per cm, one every 1.41 mm; +-1 mm 3.7 against 1.4; +-0.2 cm 7.5 against
  2.8; ratio 2.6: `density`. Gaussian arithmetic, no Phase-2 job (not verifiable here: the true spread of a Phase-2
  crossing).

### Step 2: the tracks clustered in z

- The cuts and the annealing numbers: `P` (`-- unsortedOfflinePrimaryVertices`) and
  `OfflinePrimaryVertices_cfi.py` lines 10-21 and 23-44 with their comments (line 31 "end of vertex splitting", 32
  "cleaning", 33 "end of annealing", 34 "added in quadrature to track-z resolutions", 38 "require at least two tracks
  with this weight at T=Tpurge"); the track z error and the d0 weight: `DAClusterizerInZ_vect.cc` lines 190-201; the
  final assignment above 0.5 (`mintrkweight_`, line 23).
- 1156 of 1957; signal 78, pileup 984, fake 94; 281 lost at the impact parameter (119 / 89 / 73); 258 at |eta| < 2.4
  (1647 - 1389); 1108 in a vertex (74 / 949 / 85); 48 in none: `V` 2. The table of the cuts: `V` 2, line 1.

### Step 2, yellow: any track quality enters the vertex finding (release CMSSW_15_0_5)

- `OfflinePrimaryVertices_cfi.py` line 20: `trackQuality = cms.string("any")`; `TrackFilterForPVFinding.cc` lines
  17-18 ("any" sets `undefQuality`) and 36 (`undefQuality` passes the quality test); the sorter of step 4 asks for `quality = 'highPurity'` (`P`,
  `-- trackWithVertexRefSelectorBeforeSorting`).
- 94 fakes selected, 85 in a fit: `V` 2; vertex 0: signal 49.1, fake 9.7, purity 0.80: `V` 3 ("rank  0 z 3.1140: signal
  49.1, fake 9.7, PU 50 0.9, PU 18 0.9, PU 24 0.7").

### Step 2, red: the annealing of Run 3 for 200 collisions (release CMSSW_15_0_5)

- `OfflinePrimaryVertices_cfi.py` lines 19 and 137-140 (`# higher eta cut for the phase 2 tracker`,
  `phase2_tracker.toModify(..., maxEta = 4.0)`); lines 26-42 the annealing; lines 81-88 `(phase2_tracker &
  vertexInBlocks)`: `block_size = 512`, `overlap_frac = 0.5`.
- The two configurations differ in `maxEta` only, of all the numbers printed: `eras` (2025 against Phase2).
- `vertexInBlocks` only in `UpgradeWorkflow_weightedVertex`: `upgradeWorkflowComponents.py` lines 660-728 (line 693
  `'--procModifiers': 'weightedVertexing,vertexInBlocks'`, line 701 `fragment == "TTbar_14TeV"`, suffixes
  `_weightedVertex` line 708 and `_weightedVertexTrackingOnly` line 716).
- 45 of 57 collisions with their own vertex, the 12 others within 0.053 cm of a neighbour's vertex: `V` 3 (the 12
  "collision ... has no vertex of its own" lines, the largest distance 0.053 cm); 0.53 mm and 1.4 mm: `density`.
- That PUPPI scales with the number of vertices: chapter 22 (`chapter_22_PUMit.md`), only pointed to.

### Step 2, red: the annealing in z and time has two FIXMEs (release CMSSW_15_0_5)

- `RecoVertex_phase2_timing_cff.py` lines 4-19 (`DA2D_vect`, `Tmin 4.0`, `Tpurge 4.0`, `Tstop 2.0`).
- `DAClusterizerInZT_vect.cc` line 504 (`//delta = max(std::abs(vertices.t[ ivertex ] - tnew), delta); // FIXME`),
  lines 510-514 (the FIXME quoted, `vertices.tvtx[ivertex] = 0;`), lines 1566-1569 (`tmerge 0.1`, `dtCutOff 4.`,
  `t0Max 1.0`, `vertexSizeTime 0.008`, each "// 4D only", in `fillPSetDescription`, lines 1564-1570).
- `tofPID` reads `unsortedOfflinePrimaryVertices4D` in Phase-2: `eras` (`tofPID.vtxsSrc`) and
  `RecoVertex_phase2_timing_cff.py` line 71.

### Step 3: the vertex fit

- `chi2cutoff 2.5`, `minNdof 0 / 2`, `maxDistanceToBeam 1.0`: `P` and `OfflinePrimaryVertices_cfi.py` lines 46-62; the
  weight and T from 256 to 1: `GeometricAnnealing.h` line 16 and `.cc` lines 7-37 (T = 256, ratio 0.25, annealed below
  1.02; weight `phi(chi2)/(phi(chi2)+phi(cutoff^2))`, `phi = exp(-chi2/2T)`); ndof `2 sum w - 3`:
  `CachingVertex.cc` lines 355-366; the transverse distance to the beam: `PrimaryVertexProducer.cc` lines 99-102
  (`VertexCompatibleWithBeam(VertexDistanceXY(), maxDistanceToBeam)`).
- 50 / 50 / 50 / 41 / 48 vertices: `V` 3 line 1; matched 33, merged 12, split 4, fake 1; 63 / 57 / 45: `V` 3
  ("classes", "true collisions"); collision 33 at -1.837 with 25 tracks, 0.005 cm from rank 3 (collision 26): `V` 3.
- median -5 um, 68 % within 54 um: `V` 3 last line; rms 0.98, 64 % within 1: `G`; 11 um for 100 tracks, ndof 176.9
  (rank 2) and errors above 100 um for 3 to 10 tracks (ranks 9, 43, 44, 45, 47, 49): `V` 3 table.
- Vertex 0: z 3.1140 +- 0.0020, x 0.0274, y -0.0168 +- 0.0011, ndof 122.2; WithBS 0.0282, -0.0166 +- 0.0007; truth
  0.0277, -0.0169, 3.1119; 69 tracks; 21 um: `V` 3 and 4 ("+21 um"); composition 49.1 / 9.7 / 0.9 + 0.9 + 0.7 = 2.5:
  `V` 3; vertices 4 and 19 at 0.65 and 0.92 mm: 3.1140 - 3.0486 and 3.2057 - 3.1140 (`V` 3 table).
- The table of the vertices: `V` 3 table, ranks 0-5, 9, 19.

### Step 3, yellow: a pileup vertex next to ours holds signal tracks (CMSSW_15_0_5, our event)

- Vertex 4: PU 34 7.3, signal 5.0, six signal tracks of pt 0.20-1.97 GeV with sigma_dz 0.026-0.081 cm; vertex 19: PU 4
  12.6, signal 5.6, six of 0.65-1.21 GeV: `V` 3 ("the composition of the vertices near the signal", "its signal track"
  lines); both `merged`: `V` 3 table.
- Ten above 0.3 GeV given to vertices 4 and 19 as `UsedInFit` by both rule sets: `neighbours`; the rule:
  `PrimaryVertexAssignment.cc` lines 20-31, 78-79 (the JME recovery of lines 74-76 is for vertices 1 and 2 only).

### Step 3, red: the vertices everyone reads are found in z alone, and get a time after the fit (release CMSSW_15_0_5)

- `particleFlowBlock_cfi.py` lines 82-83 (`TrackTimingImporter`, `timeValueMap = cms.InputTag("tofPID:t0")`), line 87
  (`timeQualityThreshold = cms.double(0.5)`).
- `DA_vect` in both eras, `vertexTimeParameters` `fromTracksPID` for both collections in Phase-2, the readers of
  `offlinePrimaryVertices` (`particleFlowTmpBarrel`, `goodOfflinePrimaryVertices`, `puppi`, `primaryVertexAssociation`,
  `offlineSlimmedPrimaryVertices`) and of the 4D vertices: `eras`; `RecoVertex_cff.py` lines 87-90.
- `VertexTimeAlgorithmBase.h` lines 37-49 (`fill_vertex_times`: `err(3, 3) = vtxTimeError * vtxTimeError`, the
  `weightMap` copied; comment line 34 "this implementation does not alter the weights from the previous fit").

### Step 4: the leading vertex

- The selection of the 1445 tracks (`quality 'highPurity'`, `ptMin 0.3`, `zetaVtx 1.0`, `rhoVtx 0.2`) and
  `particleType 'pi+'`: `P`; `TracksForJets_cff.py` line 7; 1445: `V` 4.
- `PrimaryVertexSorter.h` lines 182-187 (assignment), 190-209 (score for quality >= `qualityCut`), 211-220 (sort), 387
  (`qualityForPrimary` 3); the rule numbers (0.1, 5, 0.05; 0.5, 25, 0.07, 0.1, 0.1; 0.01, 2): `P`
  (`-- offlinePrimaryVertices`); the qualities: `PrimaryVertexAssignment.h` lines 18-27; the rules:
  `PrimaryVertexAssignment.cc` lines 20-31, 78-79, 114-122, 136-174 (dzError < 0.05 cm also for the jet, line 145),
  176-180 (`vertices[0]`: the first of the input), 184-186.
- `caloJetsForTrk_cff.py` lines 6-14; 12 calo jets above 25 GeV, 3 within |eta| < 2.5: `score`.
- The score: `PrimaryVertexSorting.cc` lines 18-73 (the pt scaled by `(pt - ptError)/pt` and clamped at 0; leptons
  lines 45-50; `(0.8 pt)^2` line 62; the missing pt term lines 66-69, `usePVMET True` in `P`).
- Plain words box: one track jet of 37 GeV (the 36.9 of vertex 0, rounded) counts (0.8 x 37)^2, as much as 37^2 = 1369
  jets of 1 GeV, each (0.8 x 1)^2.
- The table of the rules: `V` 4 (the `pvRECO:` and `pvJME` lines); the sums 73 / 1372 and 85 / 1360 add the entries.
- The worked example: `score` (70 tracks, 63 / 6 / 1, 37 jets, 36.9 / 8.8 / 7.4, 1023.2, 41.6, 19.8, 476.2,
  1499.4; vertex 1: 28.0, 16.2, 757.7); 397.8 and 143.3: `V` 3 table; factor 2.0: `V` 4; sum pt2 188.8 and 143.8:
  `V` 3 table; the HLT order: `14_HLT/out/ledger_14_HLT.txt` lines 78-80 (pixel vertices 0, 1, 2: the signal, `pu13` at
  z 2.2485, `pu17` at z 2.5597, sumPt2 645.6, 306.0, 189.4); chapter 14 counts the pileup collisions from 0, so `pu13`
  and `pu17` are the collisions 14 and 18 here (the same offset for pixel vertices 3, 4 and 6: `pu25`, `pu34`, `pu51` at
  the z of the collisions 26, 35 and 52 of `V` 3).
- The pions: production point r 0.32, z 2.39 cm (`V` 4, b-jet list: "211 r=0.32 z=2.39"; r from the axis of the
  detector) against the signal at r 0.03, z 3.112 cm (`V` 1): about sqrt(0.3^2 + 0.72^2) = 0.8 cm; the misses, the significances, the calo jet of 64.3 GeV at eta -1.58 and Delta R
  0.038 / 0.047: `score`. That they come from the b hadron: a generator particle (`gen = 1` in the `tp` tree) made
  0.8 cm from the collision inside the b jet; its parent is not in the dump (see "Not verifiable here").

### Step 4, yellow: one signal track makes the score of a pileup vertex (CMSSW_15_0_5, our event)

- Vertex 4: rank 4 (fifth), score 88.2, 17 tracks, sum pt2 13.7: `V` 3 table; 19 tracks of quality >= 3, first track
  jet 10.9 GeV: `score`; (0.8 x 10.9)^2 = 76.0; the 11.05 GeV pion `PrimaryDz` to vertex 4 (`RECO:  4 (PrimaryDz)`): `V`
  4 and `score`.
- The 6.96 and 3.64 GeV tracks: `RECO:  0 (PrimaryDz)`, JME `BTrack` to vertices 19 and 4: `V` 4 b-jet list.

### Step 4, red: the jets of the jet-axis rule miss the HGCAL (release CMSSW_15_0_5)

- The sorter and `caloTowerForTrk` (`EcalRecHitsEB`, `EcalRecHitsEE`, `hbhereco`, `hfreco`, `horeco`) identical in the
  two eras: `eras`; `caloJetsForTrk_cff.py` lines 6-9 and 31 (`run3_HB`: `hbheInput = "hbhereco"`).
- `$R/Configuration/Geometry/README.md` line 116 (`C18: HGCal (v17 ...) + Phase2 HCAL and EB (used in Run4D92)`) and
  line 178 (`D110 = T35+C18+M11+I17+O9+F8 (Current Phase-2 baseline from CMSSW_14_1_0_pre2)`).
- The 64.3 GeV jet at eta -1.58: `score`; what remains of it in Phase-2: chapter 23 (only pointed to).

### Step 5: the association for the later chapters

- `primaryVertexAssociation_cfi.py` lines 4-9; the numbers in the PAT job of the book: `recoParams.py` on
  `24_JEC/step8_MINIAOD_24_JEC_cfg.py` (step 5 commands); `packedPFCandidates_cfi.py` line 8;
  `PATPackedCandidateProducer.cc` line 37 (`qualityMap[8] = {1, 0, 1, 1, 4, 4, 5, 6}`) and lines 285-289 (weight > 0.5
  and quality 7: `UsedInFitTight`); `PackedCandidate.h` lines 719-731 (`fromPV`), 736-743 (the qualities).
- `pfNoPileUpJME_cff.py` lines 8-10 (the comment quoted), 11-19 (the numbers), 27-32 (`pfPileUpJME`:
  `NumOfPUVtxsForCharged`, `DzCutForChargedFromPUVtxs`, `checkClosestZVertex False`); `Puppi_cff.py` lines 32-36;
  `useVertexAssociation = False` for `pfPileUpJME` and `puppi` in both eras: `eras`; `PuppiProducer.cc` line 515
  (default false).
- `goodOfflinePrimaryVertices` cut and 48 of 50: `P` (`-- goodOfflinePrimaryVertices`), `V` 3 line 1; the JME rules in
  `PrimaryVertexAssignment.cc` lines 74-76, 111-112, 123-130.
- 85 = 60 + 17 + 1 + 6 + 1; 68 / 38 / 29 / 33; 91 against 4: `V` 4 and `changes`. Why the jet axis is used far more:
  the JME numbers set `maxDzErrorForPrimaryAssignment = 1e10` (`P`, `-- pvJME`; `pfNoPileUpJME_cff.py` line 14), which
  also lifts the cut on the dz error of `BTrack` (`PrimaryVertexAssignment.cc` line 145), and their z rule stops at
  |eta| > 2.4, so the tracks that `PrimaryDz` took with the RECO numbers reach the jet-axis rule.
- CHS copies `NumOfPUVtxsForCharged` and `DzCutForChargedFromPUVtxs` (`pfNoPileUpJME_cff.py` lines 30-31); PUPPI the
  five numbers 2, 0.2 cm, 20 GeV, 2.4 and 0.3 cm (`Puppi_cff.py` lines 32-36); `OnlyUseFirstDz` is a switch of the
  sorter, not copied (PUPPI's own z test uses vertex 0 only).
- The b jet: 28 tracks (8 / 19 / 1), 27.1 and 22.9 GeV, 15.1 GeV, 0.7: `L` and `V` 4; the tracks (13.21 BTrack PV0;
  11.34 pdg 11 and 3.64 pdg -11 both at r 2.98, z -3.72; 2.09 and 0.47 pdg 211 at r 0.03; 11.05 and 3.64 BTrack vertex
  4; 6.96 pdg -211 at r 3.29, BTrack vertex 19; 1.28 pdg 11 at r 26.86, OtherDz vertex 28, dz(PV0) -1.158 cm): `V` 4
  b-jet list.

### Step 5, yellow: the vertex of a track depends on the rule set (CMSSW_15_0_5, our event)

- The 6.96 and 3.64 GeV tracks, RECO `PrimaryDz` vertex 0 and JME `BTrack` vertices 19 and 4: `V` 4 b-jet list
  (`PrimaryDz/PV0 -> BTrack/other 2` in the changes line); 213 tracks: `changes`.
- `primaryVertexAssociation`: the RECO numbers and `ak4PFJets` (step 5 commands); CHS copies two numbers, PUPPI five
  (`pfNoPileUpJME_cff.py` lines 27-32, `Puppi_cff.py` lines 32-36: step 5 above).

### Step 5, red: the JME rules for 200 collisions: two numbers changed, and no time (release CMSSW_15_0_5)

- `pfNoPileUpJME_cff.py` lines 20-25 (`phase2_common`: `maxDzForPrimaryAssignment=0.1`, `EtaMinUseDz = 4.0`);
  `Puppi_cff.py` lines 74-78 (`EtaMinUseDeltaZ = 4.0`, `DeltaZCut = 0.1`); `pfNoPileUpJME_cff.py` lines 15-17
  (`NumOfPUVtxsForCharged 2`, `DzCutForChargedFromPUVtxs 0.2`, `PtMaxCharged 20`) unchanged; the values in both eras
  and `useTiming False`: `eras`.
- 7.5 and 2.8 within +-0.2 cm: `density`.
- No time input in PUPPI: no `time` in `Puppi_cff.py` nor in `PuppiProducer.cc` (`grep -n -i time` on both files
  gives nothing).

### Step 5, red: fromPV() is decided without the time (release CMSSW_15_0_5)

- `packedPFCandidates_cfi.py` lines 47-48 (`phase2_timing.toModify(packedPFCandidates, storeTiming = cms.bool(True))`);
  `primaryVertexAssociation.assignment.useTiming False` and `vertices offlinePrimaryVertices` in both eras: `eras`.
- `PrimaryVertexAssignment.cc` lines 92-101 (`if (useTime) { double dtsig = dt / timeReso; dist += dtsig * dtsig; }`)
  and line 121 (the time test of `PrimaryDz`).

### Moved, condensed or dropped from the V1 chapter

- **Sections removed**: "Ledger and display" (`sec:17_ledger`): the b-jet table is now table 17.4 of step 5
  (`tab:17_bjet`, was `tab:17_ledger`), the display of the collisions and vertices (`fig:17_match`) is the right half
  of figure 17.4 of step 3, the decision (vertex 0 is the signal, score twice the next) is in step 4. "Open problems
  for Phase-2" (`sec:17_phase2`): its paragraphs are now red boxes. "Two vertex collections, and CHS and PUPPI read the
  one without time" -> step 3 red; "The annealing of Run 3 at 200 collisions" -> step 2 red (the densities to step 1
  red); "The 4D annealing: three numbers set, and FIXMEs" -> step 2 red; "The beam spot of Phase-2: one nominal
  payload" -> step 1 red; "The leading vertex is chosen as in Run 3" -> step 4 red; "The association for JME" -> step 5
  red (two numbers) and the new step 5 red on `fromPV()`.
- **Steps**: V1 step 4 ("the leading vertex and the tracks it owns") is now step 4 (the sorter: rules, score, sort) and
  step 5 (the associations that chapters 18-29 read, new: `primaryVertexAssociation`, `packedPFCandidates`, `fromPV()`).
- **Condensed or dropped**: the table "at a glance" (`tab:17_glance`) is dropped (the take-aways say it); the V1
  method of the Phase-2 comparison (two `cmsDriver.py --no_exec` files and `edmConfigDump`) is replaced by the `eras`
  block, which reads the same configurations without a driver; the reference to `sec:16_phase2` is dropped. Dropped
  from the beam-spot paragraph: the payload class has no time (`CondFormats/BeamSpotObjects/interface/BeamSpotObjects.h`,
  lines 113-125, verified) and the HL-LHC generator draws a time (`HLLHCEvtVtxGenerator.cc` lines 121-157, verified):
  true, but not a problem of the vertexing by itself (the vertex time comes from the tracks, step 3 red). Dropped from
  the 4D paragraph: `useMVACut = False` (`RecoVertex_phase2_timing_cff.py` line 15), `MVASel` of `tofPID4DnoPID`
  (`TOFPIDProducer.cc` line 216) and the modifier `vertex4DTrackSelMVA` (`RecoVertex_cff.py` lines 92-94, used by no
  workflow of `Configuration/PyReleaseValidation/python`): verified, left out to keep one problem per box.
- **Labels**: removed `sec:17_step1`, `sec:17_step2`, `sec:17_step3`, `sec:17_step4`, `sec:17_ledger`, `sec:17_phase2`,
  `tab:17_glance`, `tab:17_ledger`, `fig:17_resolution`, `fig:17_match`; new `sec:17_beamspot`, `sec:17_clustering`,
  `sec:17_fit`, `sec:17_leading`, `sec:17_assoc`, `tab:17_rules`, `tab:17_bjet`, `fig:17_fit` (resolution and match
  side by side). Kept: `ch:17_Vertex`, `fig:17_chain`, `fig:17_beamspot`, `fig:17_zview`, `fig:17_zoom`,
  `tab:17_filter`, `tab:17_vertices`. The statements other chapters cite are now under: the `BTrack` rule through
  `ak4CaloJetsForTrk` above 25 GeV (was `sec:17_step4`) -> `sec:17_leading`; Phase-2 vertices up to |eta| = 4.0 ->
  `sec:17_clustering`; `EtaMinUseDeltaZ` 2.4 -> 4.0 and `DeltaZCut` 0.3 -> 0.1 -> `sec:17_assoc`; 19 against 7
  collisions per cm, sigma_z = 4.257 cm, 7.5 in 0.2 cm, 3.7 against 1.4 in +-1 mm -> `sec:17_beamspot`; the number of
  vertices separated at 200 collisions -> `sec:17_clustering`; the vertex time from the tracks (`tofPID:t0`,
  `VertexTimeAlgorithmBase.h` lines 37-49) -> `sec:17_fit`; `fromPV()` from `primaryVertexAssociation` ->
  `sec:17_assoc`.
- **Corrected against V1**: (1) the RECO file does keep the score of each vertex (`offlinePrimaryVertices`,
  `ValueMap<float>`, equal to that of `pvRECO`) and the association and quality of the 1445 entries; what it lacks is
  the list of the 1445 tracks (`trackRefsForJetsBeforeSorting`), so the small job is still needed (V1: "the score ...
  and the association ... are not written out"). (2) "The pileup collisions 4 and 19 each took six soft signal tracks"
  stays, but only ten of the twelve (those above 0.3 GeV) are seen by the sorter and the associations. (3) V1 called the
  6.96 GeV pi- "the pion of the K0S": the dump has no parent; the text now says a pi- made 3.3 cm from the beam line.
  (4) V1 said CHS and PUPPI "apply these rules": they copy part of the numbers into their own code and do not read the
  association (`useVertexAssociation = False`); the outcome for a track can differ from `pvJME`. (5) The V1 list of the
  readers of `offlinePrimaryVertices4D` is confirmed (`eras`), but `unsortedOfflinePrimaryVertices4D` is also read by
  `tofPID`, so the 4D vertices do shape the track times of particle flow. (6) V1 cited `upgradeWorkflowComponents.py`
  lines 693-710, which hold the first of the two workflows only; the class spans lines 660-728, the second workflow
  (`_weightedVertexTrackingOnly`) at lines 715-728. (V1's `DAClusterizerInZT_vect.cc` lines 1564-1570, the function
  `fillPSetDescription`, are right; the .tex now cites the four defaults, lines 1566-1569.)
- **Not verifiable here**: no Phase-2 `cmsRun` was run (the configurations are read, not executed; how many vertices
  the annealing separates at 200 collisions is not measured); the densities are Gaussian arithmetic; that the 13.21 and
  11.05 GeV pions come from the B- decay (V1, chapter 23) is not in the outputs of this chapter (the dump has no
  parent): the text says "the decay chain of the b hadron" from the production point; the outcome of
  `primaryVertexAssociation` for our b-jet particles is not computed here (chapter 28).
