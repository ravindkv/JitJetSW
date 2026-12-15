# [E--] Chapter 22, PUMit: technical companion

The technical companion of `doc/chapter/chapter_22_PUMit.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis code,
the content of the output file, and every number the chapter quotes with its source. All commands are run from `test/`
of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`; `$J` is
`$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the
development branch), and `$R` below is `$CMSSW_RELEASE_BASE/src`.

What is new here and explained here: the charged-hadron subtraction (`goodOfflinePrimaryVertices`, `particleFlowPtrs`,
`pfPileUpJME` = `PFPileUp` with `PFPileUpAlgo`, `pfNoPileUpJME` = a `TopProjector`), PUPPI (`puppi` = `PuppiProducer`
with `PuppiContainer` and `PuppiAlgo`: the classes, alpha, the median and RMS of the pileup reference, the low-pileup
correction, the weight and the cuts), the inputs of the CHS and PUPPI jets (`ak4PFJetsCHS`, `ak4PFJetsPuppi`), and the
small job of the chapter, `22_PUMit/pumit_22_PUMit_cfg.py`. Explained elsewhere and only pointed to: the particle-flow
candidates (`chapter_21_PFCand.md`), the vertices and the JME numbers of `primaryVertexAssociationJME`
(`chapter_17_Vertex.md`), the track dump with the truth of every track (`chapter_16_Track.md`, `chapter_17_Vertex.md`),
the pileup draw (`chapter_08_PU.md`), the time windows of the tracker digitisers (`chapter_11_DIGI.md`), rho and the jet
clustering (`chapter_23_RecoJet.md`), the corrections of the CHS and PUPPI jets (`chapter_24_JEC.md`), `packedpuppi` and
the MiniAOD weights (`chapter_24_JEC.md`, `chapter_28_MiniAOD.md`).

The V1 version of this chapter (Constitution V1: one section "Taking the pileup out" with four subsections, a "Ledger
and display" section and an "Open problems for Phase-2" section) is in the git history; what moved where is listed at
the end.

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>particleFlow, offlinePrimaryVertices,<br/>puppi (ValueMap), ak4PFJets(CHS, Puppi), fixedGridRhoFastjetAll"]
  reco --> job["22_PUMit/pumit_22_PUMit_cfg.py<br/>process PU22: goodOfflinePrimaryVertices22, particleFlowPtrs22,<br/>pfPileUpJME22, pfNoPileUpJME22, puppi22 (diagnostics),<br/>ak4PFJetsCHS22, ak4PFJetsPuppi22"] --> jobr["out/pumit_22_PUMit.root"]
  cfg15["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> part["out/params_22_PUMit.txt"]
  dump["17_Vertex/out/dump_17_Vertex.root<br/>(tree trk: the truth of every track)"] --> num
  reco --> num["22_PUMit/puMit_22_PUMit.py"]
  jobr --> num
  num --> numt["out/pumit_22_PUMit.txt<br/>out/ledger_22_PUMit.txt<br/>out/cands_22_PUMit.txt"]
  numt --> pages["22_PUMit/puPages_22_PUMit.py<br/>(common/recoDisplay.py)"]
  reco --> pages
  pages --> pdf["out/pu_22_PUMit.pdf (6 pages), .png, .log"]
  numt --> next["chapters 23-29"]
```

The chapter has no reconstruction job of its own: CHS and PUPPI ran in the RECO job of chapter 15. One small `cmsRun`
job (step 2) runs them again with the diagnostics of PUPPI, and three python scripts read the files.

### How to run

    ./22_PUMit/run_22_PUMit.sh

It takes `PU`, `BUNCHES`, `YEAR=2025`, `EVENT=1:1:1` and the conditions from `common/jitjet_common.sh`
(`auto:phase1_2025_realistic` = `150X_mcRun3_2025_realistic_v1`, `Run3_2025`); `RUN=0` or `ANALYZE=0` stop after the
checks. Its inputs come through `jitjet_prev`: `15_CaloHit/out/step7_RECO_15_CaloHit.root` and
`17_Vertex/out/dump_17_Vertex.root`. Everything it writes goes to `22_PUMit/out/`. No `conddb` command: CHS and PUPPI
read no conditions (`PuppiProducer.cc`, `PFPileUp.cc` and `TopProjector.cc` have no `esConsumes` nor `getData`, only the
`EventSetup` argument of `produce`;
`goodOfflinePrimaryVertices` is a string cut), so every number of the chapter is in the python or C++ of the release.

### The scripts

    cd 22_PUMit/out
    python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py goodOfflinePrimaryVertices \
      particleFlowPtrs pfPileUpJME pfNoPileUpJME puppi ak4PFJetsCHS ak4PFJetsPuppi > params_22_PUMit.txt
    python3 ../puMit_22_PUMit.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root pumit_22_PUMit.root \
      ../../17_Vertex/out/dump_17_Vertex.root ledger_22_PUMit.txt > pumit_22_PUMit.txt
    python3 ../puPages_22_PUMit.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root cands_22_PUMit.txt pu_22_PUMit.pdf \
      "chapter 22: pileup mitigation|bbbar, pTHat > 100 GeV, 13.6 TeV|with PU = 60 per bx, bx -12..3" > pu_22_PUMit.log

- `recoParams.py` (`chapter_15_CaloHit.md`): the effective configuration of the seven modules in the RECO job, as it ran.
- `puMit_22_PUMit.py` (FWLite, `common/recoCommon.py`), sections 1-4 of `pumit_22_PUMit.txt`: 1 = step 1, 2 = step 2,
  3 = steps 3 and 4, 4 = step 5. It writes `ledger_22_PUMit.txt` and `cands_22_PUMit.txt` (every candidate: index,
  kind, pT, eta, phi, z, PUPPI class, weight, alpha, median, RMS, CHS decision, truth of the track; then `#V` lines with
  the z of the 48 vertices of `goodOfflinePrimaryVertices22`).
- `puPages_22_PUMit.py` (`common/recoDisplay.py`) reads `cands_22_PUMit.txt` and draws `pu_22_PUMit.pdf`, pages 1
  `zview` (figure 22.2, as PNG), 2 `chs` (22.3, PNG), 3 `alpha` (22.4, PDF page), 4 `weights` (22.5, PNG), 5 `hf` (22.6,
  PNG), 6 `etaphi` (22.7, PDF page), and the PNGs `pu_22_PUMit_<page>_run1_event1.png`.
- The inline blocks of the steps below (no file): the classes against CHS (`cross`, step 3), the rescue beyond 2.4 and
  the HF cone (`rescue`, steps 3 and 5), the schedule of the RECO job (`schedule`, step 3), the weights by hand and the
  low-pileup switch (`weights`, step 4), the eras (`eras`, step 4), the content of the two files (`RECO file`, `PU22
  file`). Each was run once from `test/`; its output is shown under it.

## Step 1: the pileup in our jets

```mermaid
flowchart LR
  dump["17_Vertex/out/dump_17_Vertex.root<br/>tree trk: tp, tpbx, tpev, frac"] --> truth["the truth of each charged hadron:<br/>signal (crossing 0, collision 0), pileup in time,<br/>pileup out of time, no particle (frac = 0)"]
  pf["particleFlow::RECO (2667)"] --> truth
  pf --> rho["fixedGridRhoFastjetAll::RECO<br/>median pT density, |y| < 5"]
  gen["ak4GenJetsNoNu, genParticles"] --> cones["the cones Delta R < 0.4<br/>of the b and bbar jets"]
  truth --> cones
  rho --> cones
```

### The commands

    sed -n '1,/^-- 2/p' 22_PUMit/out/pumit_22_PUMit.txt

Nothing new: `fixedGridRhoFastjetAll` (`RecoJets/JetProducers/python/fixedGridRhoProducerFastjet_cfi.py`, lines 4-6,
`pfCandidatesTag = "particleFlow"`) and its grid are explained in `chapter_23_RecoJet.md`, step 2 (section
`sec:23_rho` of the .tex); the track dump in `chapter_17_Vertex.md`.

### Our analysis code

`puMit_22_PUMit.py`, section 1: each PF candidate with a track is matched to its entry in the tree `recoDump/trk` of
the dump of chapter 17 (the same `generalTracks`); `frac` = 0 means no particle (a fake), `tpbx` != 0 another crossing,
`tpev` = 0 in crossing 0 the signal. The cones are Delta R < 0.4 around the generator jets of `ak4GenJetsNoNu`; the
visible pT of the b jet (80.3 GeV) is that of chapter 15. Page `zview` of `puPages_22_PUMit.py`: the charged hadrons
within 0.6 cm of vertex 0 in z, coloured by truth, filled if kept by CHS, with the `#V` vertices.

## Step 2: charged-hadron subtraction (CHS)

```mermaid
flowchart LR
  pv["offlinePrimaryVertices::RECO (50)"] --> good["goodOfflinePrimaryVertices<br/>VertexSelector: !isFake, ndof >= 4,<br/>|z| <= 24, rho <= 2 (48)"]
  pf["particleFlow::RECO"] --> ptrs["particleFlowPtrs<br/>FwdPtr to every candidate (2667)"]
  ptrs --> pu["pfPileUpJME (PFPileUp, PFPileUpAlgo)<br/>charged hadrons whose largest fit weight<br/>is in another good vertex (947)"]
  good --> pu
  ptrs --> nopu["pfNoPileUpJME (TPPFCandidatesOnPFCandidates)<br/>particleFlowPtrs minus pfPileUpJME (1720)"]
  pu --> nopu
  nopu --> chsjet["ak4PFJetsCHS (chapter 23)"]
```

### The commands

The small job of the chapter, `22_PUMit/pumit_22_PUMit_cfg.py` (process `PU22`, era `Run3_2025`,
`auto:phase1_2025_realistic`, `Configuration/StandardSequences/Reconstruction_cff`), the only new configuration, with
the arguments of `VarParsing('analysis')`:

    cd 22_PUMit/out
    cmsRun ../pumit_22_PUMit_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
      outputFile=pumit_22_PUMit.root eventsToProcess=1:1:1 > pumit_22_PUMit.log 2>&1

- Why it is needed: the RECO file keeps the PUPPI weights and the jets, but not the CHS lists (`pfPileUpJME`,
  `pfNoPileUpJME`), nor `goodOfflinePrimaryVertices`, nor what PUPPI computes on the way (section "The output file").
- `inputFiles`, `outputFile`; `eventsToProcess` (new here): `run:lumi:event`.
- The modules are clones of the release modules with the suffix `22` and their inputs pinned to the RECO file by
  process name: `goodOfflinePrimaryVertices22` (`src = offlinePrimaryVertices::RECO`), `particleFlowPtrs22`
  (`particleFlow::RECO`), `pfPileUpJME22`, `pfNoPileUpJME22`, `puppi22` (`candName = particleFlow::RECO`,
  `vertexName = offlinePrimaryVertices::RECO`, `puppiDiagnostics = True`), `ak4PFJetsCHS22`, `ak4PFJetsPuppi22`.
- Output `keep *_*_*_PU22` (section "The output file"). Nothing in these modules is random: the products equal those
  of the RECO job (`pumit_22_PUMit.txt`, sections 2, 3 and 4).

The parameters (`P`, `-- pfPileUpJME` and `-- goodOfflinePrimaryVertices`):

    sed -n '/^-- goodOfflinePrimaryVertices/,/^-- puppi/p' 22_PUMit/out/params_22_PUMit.txt
    sed -n 1,40p $R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py
    sed -n 5p $R/CommonTools/ParticleFlow/python/goodOfflinePrimaryVertices_cfi.py
    sed -n 10,84p $R/CommonTools/ParticleFlow/src/PFPileUpAlgo.cc
    sed -n 172,186p $R/CommonTools/ParticleFlow/plugins/PFPileUp.cc; sed -n 200,212p $R/CommonTools/ParticleFlow/plugins/PFPileUp.cc

| module | parameter | value |
|---|---|---|
| `goodOfflinePrimaryVertices` | `cut` | `!isFake && ndof >= 4.0 && abs(z) <= 24.0 && abs(position.Rho) <= 2.0` |
| `pfPileUpJME` | `Vertices`, `PFCandidates` | `goodOfflinePrimaryVertices`, `particleFlowPtrs` |
| | `NumOfPUVtxsForCharged`, `DzCutForChargedFromPUVtxs` | 2, 0.2 cm (copied from `primaryVertexAssociationJME`, lines 30-31) |
| | `checkClosestZVertex`, `useVertexAssociation`, `vertexAssociationQuality` | False (line 29; plugin default True), False, 0 |
| `pfNoPileUpJME` | `topCollection`, `bottomCollection` | `pfPileUpJME`, `particleFlowPtrs` |

### Our analysis code

`puMit_22_PUMit.py`, section 2: CHS redone as `PFPileUpAlgo` does it (`PFPileUpAlgo.cc` lines 10-84: the vertex of
largest `trackWeight` among `goodOfflinePrimaryVertices22`; kept if none, if vertex 0, or if vertex 1 or 2 and
`abs(cand.vertex().z() - z0) < 0.2`) and compared with `pfPileUpJME22` (the same 947); the decisions against the truth
(table 22.1); the tracks in no fit by reason, from the track selection of the vertex finding (`TrackFilterForPVFinding`,
`chapter_17_Vertex.md` step 2: |eta| < 2.4, impact parameter to the beam line below 4 sigma with the beam width
0.0008 cm in quadrature, >= 2 pixel and >= 5 silicon layers, chi2/ndof < 10; then a vertex not in
`goodOfflinePrimaryVertices`; then no weight); the 16 signal tracks removed; the impact parameters and the generator
particle (PDG id, production point, chain of mothers) of the charged candidates of the b jet above 2 GeV. Page `chs`:
the charged candidates within 0.5 of the b-jet axis by truth and decision, photons in green.

## Step 3: PUPPI, the vertex decides first

```mermaid
flowchart LR
  pf["particleFlow::RECO"] --> loop["PuppiProducer::produce, lines 217-296<br/>first vertex of offlinePrimaryVertices (50)<br/>whose fit holds the track (trackWeight > 0)"]
  pv["offlinePrimaryVertices::RECO"] --> loop
  loop --> c1["class 1, weight 1: vertex 0;<br/>vertex 1-2 within 0.2 cm;<br/>rescues: pT > 20, |eta| >= 2.4 and |dz| < 0.3,<br/>vertex 0 nearest and pT > 4"]
  loop --> c2["class 2, weight 0: another vertex"]
  loop --> c0["class 0: neutral, and charged in no fit<br/>not rescued: to step 4"]
  c1 --> app["PuppiContainer.cc 304-307<br/>applyCHS = True"]
  c2 --> app
```

### The commands

    sed -n '/^-- puppi/,/^-- ak4PFJetsCHS/p' 22_PUMit/out/params_22_PUMit.txt
    sed -n 28,47p $R/CommonTools/PileupAlgos/python/Puppi_cff.py
    sed -n 217,296p $R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc
    sed -n 300,310p $R/CommonTools/PileupAlgos/src/PuppiContainer.cc
    sed -n 8,34p $R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py

The class parameters of `puppi` (`P`): `applyCHS` True, `useVertexAssociation` False, `vertexAssociationQuality` 0,
`vertexName` `offlinePrimaryVertices`, `PtMaxCharged` 20, `EtaMaxCharged` 99999, `EtaMinUseDeltaZ` 2.4, `DeltaZCut`
0.3, `UseDeltaZCut` True, `UseDeltaZCutForPileup` False, `NumOfPUVtxsForCharged` 2, `DeltaZCutForChargedFromPUVtxs`
0.2, `UseFromPV2Recovery` True, `PtMinForFromPV2Recovery` 4, `UseFromPVLooseTight` False, `puppiNoLep` False. The five
numbers of `Puppi_cff.py` lines 32-36 are those of `primaryVertexAssociationJME` (`pfNoPileUpJME_cff.py` lines 11-19).

Which modules the RECO job runs (the yellow box): `primaryVertexAssociationJME` is defined but in no path, endpath or
task of the schedule:

```
python3 - 15_CaloHit/step7_RECO_15_CaloHit_cfg.py <<'EOF'
# the modules of the chapter in the RECO job of chapter 15: defined? scheduled (in a path, an endpath or a task of the schedule)?
import sys, runpy
p = runpy.run_path(sys.argv[1])['process']
on = set()
for seq in list(p.paths_().values()) + list(p.endpaths_().values()):
    on |= set(seq.moduleNames())
for t in p.schedule_()._tasks if p.schedule_() is not None else []:
    on |= set(t.moduleNames())
for lab in ('goodOfflinePrimaryVertices', 'particleFlowPtrs', 'pfPileUpJME', 'pfNoPileUpJME', 'puppi', 'puppiNoLep',
            'primaryVertexAssociation', 'primaryVertexAssociationJME', 'fixedGridRhoFastjetAll', 'ak4PFJets',
            'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak8PFJetsPuppi'):
    print('%-28s defined %-5s scheduled %s' % (lab, hasattr(p, lab), lab in on))
EOF
```
```
goodOfflinePrimaryVertices   defined True  scheduled True
particleFlowPtrs             defined True  scheduled True
pfPileUpJME                  defined True  scheduled True
pfNoPileUpJME                defined True  scheduled True
puppi                        defined True  scheduled True
puppiNoLep                   defined True  scheduled True
primaryVertexAssociation     defined True  scheduled True
primaryVertexAssociationJME  defined True  scheduled False
fixedGridRhoFastjetAll       defined True  scheduled True
ak4PFJets                    defined True  scheduled True
ak4PFJetsCHS                 defined True  scheduled True
ak4PFJetsPuppi               defined True  scheduled True
ak8PFJetsPuppi               defined True  scheduled True
```

### Our analysis code

`puMit_22_PUMit.py`, section 3, first part: the class of every candidate as `PuppiProducer` gives it (lines 217-296:
the first vertex of `offlinePrimaryVertices` whose fit holds the track, otherwise the vertex nearest in `dz`; the
rescues of lines 272-294), the count N of lines 166-174, and the candidates of the b-jet cone above 1 GeV with class,
alpha and weight. The classes against the decisions of CHS, for the charged hadrons (`cross`):

```
python3 - 22_PUMit/out/cands_22_PUMit.txt <<'EOF'
# step 3: the charged hadrons by CHS decision (step 2) and PUPPI class (1 weight 1, 2 weight 0, 0 weighted), by truth
import sys, collections
n, pt = collections.Counter(), collections.Counter()
for l in open(sys.argv[1]):
    f = l.split()
    if l.startswith('#') or f[1] != 'h': continue
    k = (f[11], f[6], f[12]); n[k] += 1; pt[k] += float(f[2])
for k in sorted(n): print('CHS %-7s PUPPI class %s %-15s %4d  pT %7.2f GeV' % (k + (n[k], pt[k])))
EOF
```
```
CHS kept    PUPPI class 0 no_particle       79  pT   53.62 GeV
CHS kept    PUPPI class 0 pileup_in_time   475  pT  343.04 GeV
CHS kept    PUPPI class 0 signal            33  pT   32.69 GeV
CHS kept    PUPPI class 1 no_particle        9  pT    6.26 GeV
CHS kept    PUPPI class 1 pileup_in_time    11  pT    8.41 GeV
CHS kept    PUPPI class 1 signal            69  pT   84.68 GeV
CHS kept    PUPPI class 2 pileup_in_time     6  pT    4.66 GeV
CHS removed PUPPI class 2 no_particle       38  pT   14.29 GeV
CHS removed PUPPI class 2 pileup_in_time   893  pT  685.53 GeV
CHS removed PUPPI class 2 signal            16  pT   13.20 GeV
```

The rescue beyond |eta| = 2.4 by truth (step 3), and the HF candidates in the cone of the bbar jet (step 5) (`rescue`):

```
python3 - 22_PUMit/out/cands_22_PUMit.txt <<'EOF'
# step 3: the charged particles rescued to class 1 beyond |eta| = 2.4 (no fit, |dz| < 0.3 cm), by truth;
# step 5: the HF candidates in the cone of the bbar jet (generator eta -3.746, phi 1.008), alpha in RMS above the median
import sys, math, collections
rows = [l.split() for l in open(sys.argv[1]) if not l.startswith('#')]
n, pt = collections.Counter(), collections.Counter()
for r in rows:
    if r[6] == '1' and abs(float(r[3])) >= 2.4: n[r[12]] += 1; pt[r[12]] += float(r[2])
print('class 1 with |eta| >= 2.4:', ', '.join('%s %d (%.1f GeV)' % (k, n[k], pt[k]) for k in sorted(n)), '| all %d (%.1f GeV)' % (sum(n.values()), sum(pt.values())))
cone = []
for r in rows:
    if not r[1].endswith('_HF'): continue
    dphi = (float(r[4]) - 1.008 + math.pi) % (2 * math.pi) - math.pi
    if math.hypot(float(r[3]) + 3.746, dphi) < 0.4: cone.append((float(r[2]), float(r[7]), (float(r[8]) - float(r[9])) / float(r[10]), float(r[8])))
cone.sort(reverse=True)
for w in (1, 0):
    s = [c for c in cone if (c[1] > 0) == bool(w)]
    print('bbar cone, weight %s: %d candidates, %.2f GeV, pT %.2f to %.2f GeV, (alpha - median)/RMS %.1f to %.1f, alpha %.2f to %.2f' % (
        '> 0' if w else '0', len(s), sum(c[0] for c in s), min(c[0] for c in s), max(c[0] for c in s), min(c[2] for c in s), max(c[2] for c in s), min(c[3] for c in s), max(c[3] for c in s)))
EOF
```
```
class 1 with |eta| >= 2.4: no_particle 2 (1.7 GeV), pileup_in_time 8 (7.5 GeV), signal 12 (7.7 GeV) | all 22 (16.9 GeV)
bbar cone, weight > 0: 5 candidates, 125.03 GeV, pT 6.36 to 85.67 GeV, (alpha - median)/RMS 7.1 to 12.0, alpha 9.35 to 12.43
bbar cone, weight 0: 12 candidates, 22.59 GeV, pT 0.25 to 3.56 GeV, (alpha - median)/RMS 6.5 to 12.0, alpha 8.91 to 12.41
```

## Step 4: PUPPI, a weight for every other particle

```mermaid
flowchart LR
  c["the classes of step 3"] --> alpha["PuppiContainer.cc 74-176<br/>alpha = ln sum (pT/dR)^2, dR < 0.4<br/>central: class-1 charged; forward: all"]
  alpha --> ref["PuppiAlgo::add, computeMedRMS (lines 87-179)<br/>reference: class 2, |eta| < 2, pT >= rmsPtMin<br/>median, RMS below it, low-PU correction,<br/>MedEtaSF / RMSEtaSF per region"]
  ref --> w["PuppiAlgo::compute (183-216)<br/>chi2 cdf, 1 dof"]
  alpha --> w
  w --> cuts["PuppiContainer.cc 304-330<br/>classes 1/2 -> 1/0; threshold MinNeutralPt + slope x N;<br/>photons > 20 GeV; neutrals > 20 GeV; w < 0.01 -> 0"]
  cuts --> vm["puppi: ValueMap<float> (RECO file)<br/>diagnostics in PU22 only"]
  vm --> pj["ak4PFJetsPuppi (chapter 23)"]
```

### The commands

    sed -n '/^-- puppi/,/^-- ak4PFJetsCHS/p' 22_PUMit/out/params_22_PUMit.txt
    sed -n 1,109p $R/CommonTools/PileupAlgos/python/Puppi_cff.py
    sed -n 87,216p $R/CommonTools/PileupAlgos/src/PuppiAlgo.cc; sed -n 244,257p $R/CommonTools/PileupAlgos/src/PuppiAlgo.cc
    sed -n 33p $R/CommonTools/PileupAlgos/interface/PuppiAlgo.h
    sed -n 74,122p $R/CommonTools/PileupAlgos/src/PuppiContainer.cc; sed -n 286,330p $R/CommonTools/PileupAlgos/src/PuppiContainer.cc
    sed -n 166,174p $R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc

| PSet | parameter | value |
|---|---|---|
| `puppi.algos[0]` (central, defaults of `PuppiAlgo.cc` 250-257) | `etaMin`, `etaMax`, `MinNeutralPt`, `MinNeutralPtSlope`, `MedEtaSF`, `RMSEtaSF`, `EtaMaxExtrap` | 0, 2.5, 0.2, 0.015, 1, 1, 2 |
| | `puppiAlgos` (`puppiCentral`, lines 3-13): `algoId`, `useCharged`, `cone`, `rmsPtMin`, `applyLowPUCorr`, `rmsScaleFactor` | 5, True, 0.4, 0.1 GeV, True, 1.0 |
| `puppi.algos[1]` (forward, lines 48-59) | `etaMin`, `etaMax` | (2.5, 3.0), (3.0, 10.0) |
| | `MinNeutralPt`, `MinNeutralPtSlope`, `MedEtaSF`, `RMSEtaSF`, `EtaMaxExtrap` | (1.7, 2.0), (0.08, 0.08), (0.90, 0.75), (1.20, 0.95), 2.0 |
| | `puppiAlgos` (`puppiForward`, lines 15-25) | 5, False, 0.4, 0.5 GeV, True, 1.0 |
| `puppi` | `PtMaxPhotons`, `EtaMaxPhotons`, `PtMaxNeutrals`, `PtMaxNeutralsStartSlope`, `MinPuppiWeight` | 20 GeV, 2.5, 200 GeV, 20 GeV, 0.01 |
| | `vtxNdofCut`, `vtxZCut`, `useExp`, `invertPuppi`, `puppiDiagnostics` | 4, 24 cm, False, False, False (True in PU22) |

The eras (the two yellow boxes and the red boxes): `puppi`, `pfPileUpJME` and `goodOfflinePrimaryVertices` as each era
builds them, with the numbers of the regions (no cmsRun: the python configuration only) (`eras`):

```
for era in Run2_2016 Run2_2018 Run3 Run3_2025 Phase2C17I13M9; do python3 - $era <<'EOF' 2>/dev/null
# CHS and PUPPI as each era builds them (python only, nothing runs): md5 of dumpPython() and the numbers of the regions
import sys, hashlib, importlib, FWCore.ParameterSet.Config as cms
era = sys.argv[1]
p = cms.Process('X', getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % era), era))
p.load('CommonTools.PileupAlgos.Puppi_cff'); p.load('CommonTools.ParticleFlow.pfNoPileUpJME_cff')
md5 = lambda m: hashlib.md5(m.dumpPython().encode()).hexdigest()[:8]
get = lambda a, k, d: list(getattr(a, k).value()) if hasattr(a, k) else d      # the defaults: PuppiAlgo.cc 250-257
regions = ['%s-%s: %s+%sN med x%s rms x%s %s' % (lo, hi, mn, sl, me, rm, 'charged' if a.puppiAlgos[0].useCharged.value() else 'all')
           for a in p.puppi.algos for lo, hi, mn, sl, me, rm in zip(get(a, 'etaMin', [0.]), get(a, 'etaMax', [2.5]),
           get(a, 'MinNeutralPt', [0.2]), get(a, 'MinNeutralPtSlope', [0.015]), get(a, 'MedEtaSF', [1.]), get(a, 'RMSEtaSF', [1.]))]
print('%-15s puppi %s pfPileUpJME %s goodOfflinePrimaryVertices %s | DeltaZCut %s EtaMinUseDeltaZ %s | %s' % (era,
      md5(p.puppi), md5(p.pfPileUpJME), md5(p.goodOfflinePrimaryVertices), p.puppi.DeltaZCut.value(),
      p.puppi.EtaMinUseDeltaZ.value(), '; '.join(regions)))
EOF
done
```
```
Run2_2016       puppi 0ba0f619 pfPileUpJME 9e484b30 goodOfflinePrimaryVertices 0532c0d7 | DeltaZCut 0.3 EtaMinUseDeltaZ 2.4 | 0-2.5: 0.2+0.015N med x1 rms x1 charged; 2.5-3.0: 1.7+0.08N med x0.9 rms x1.2 all; 3.0-10.0: 2.0+0.08N med x0.75 rms x0.95 all
Run2_2018       puppi 0ba0f619 pfPileUpJME 9e484b30 goodOfflinePrimaryVertices 0532c0d7 | DeltaZCut 0.3 EtaMinUseDeltaZ 2.4 | 0-2.5: 0.2+0.015N med x1 rms x1 charged; 2.5-3.0: 1.7+0.08N med x0.9 rms x1.2 all; 3.0-10.0: 2.0+0.08N med x0.75 rms x0.95 all
Run3            puppi 0ba0f619 pfPileUpJME 9e484b30 goodOfflinePrimaryVertices 0532c0d7 | DeltaZCut 0.3 EtaMinUseDeltaZ 2.4 | 0-2.5: 0.2+0.015N med x1 rms x1 charged; 2.5-3.0: 1.7+0.08N med x0.9 rms x1.2 all; 3.0-10.0: 2.0+0.08N med x0.75 rms x0.95 all
Run3_2025       puppi 0ba0f619 pfPileUpJME 9e484b30 goodOfflinePrimaryVertices 0532c0d7 | DeltaZCut 0.3 EtaMinUseDeltaZ 2.4 | 0-2.5: 0.2+0.015N med x1 rms x1 charged; 2.5-3.0: 1.7+0.08N med x0.9 rms x1.2 all; 3.0-10.0: 2.0+0.08N med x0.75 rms x0.95 all
Phase2C17I13M9  puppi 66a7736c pfPileUpJME 9e484b30 goodOfflinePrimaryVertices 0532c0d7 | DeltaZCut 0.1 EtaMinUseDeltaZ 4.0 | 0.0-2.5: 0.2+0.015N med x1.0 rms x1.0 charged; 2.5-3.5: 0.2+0.03N med x1.0 rms x1.0 charged; 3.5-10.0: 2.0+0.08N med x0.75 rms x1.0 all
```

The RECO job of the book builds the same three modules as the `Run3_2025` line:

```
python3 - 15_CaloHit/step7_RECO_15_CaloHit_cfg.py <<'EOF' 2>/dev/null | tail -1
import sys, runpy, hashlib
sys.argv = [sys.argv[1]]; p = runpy.run_path(sys.argv[0])['process']
md5 = lambda m: hashlib.md5(m.dumpPython().encode()).hexdigest()[:8]
print('step7 (the RECO job of the book): puppi %s pfPileUpJME %s goodOfflinePrimaryVertices %s' % (md5(p.puppi), md5(p.pfPileUpJME), md5(p.goodOfflinePrimaryVertices)))
EOF
```
```
step7 (the RECO job of the book): puppi 0ba0f619 pfPileUpJME 9e484b30 goodOfflinePrimaryVertices 0532c0d7
```

### Our analysis code

`puMit_22_PUMit.py`, section 3, second part: the median and RMS redone from `PuppiRawAlphas` of `puppi22` as
`PuppiAlgo::computeMedRMS` does it (the reference: class 2, |eta| < `EtaMaxExtrap`, pT >= `rmsPtMin`; the median from
the index of the last alpha 0, line 133; the RMS of the non-zero values at or below the median, lines 138-154; the
adjustment `n/(n + 0.5 N_ref)` and the shift `sqrt(chi2_quantile(adjust, 1) x RMS)`, lines 159-170; the factors per
region, lines 175-178); every weight redone from `PuppiAlphas`, the median, the RMS, the threshold and the protections,
and compared with the job (largest difference 2.7e-8); the outcomes of class 0 by region; the weighted pT by kind and
by truth. Pages `alpha` (the alphas of |eta| < 2 by class, the median and median + RMS) and `weights` (every candidate
in eta-phi by weight).

The two weights of the worked example and the effect of `applyLowPUCorr` on |eta| < 2.5 (`weights`):

```
python3 - 22_PUMit/out/cands_22_PUMit.txt <<'EOF'
# step 4: two weights by hand, and what applyLowPUCorr does to |eta| < 2.5 (central algorithm, N = 48 vertices)
import sys, math, ROOT
rows = [l.split() for l in open(sys.argv[1]) if not l.startswith('#')]
thr = 0.2 + 0.015 * 48
def weight(a, med, rms, pt, kind):           # PuppiAlgo::compute and the cuts of PuppiContainer.cc, for class 0
    a = med if a == 0 else a
    chi2 = (a - med) * abs(a - med) / rms ** 2
    w = ROOT.Math.chisquared_cdf(chi2, 1.) if chi2 > 0 else 0.
    if w * pt < thr: w = 0.
    w = 1. if (kind == 'gamma' and pt > 20) else min(max((pt - 20) / 180., w), 1.)
    return 0. if w < 0.01 else w
for i in ('1095', '2586'):
    r = next(r for r in rows if r[0] == i); a, med, rms, pt = map(float, (r[8], r[9], r[10], r[2]))
    chi2 = (a - med) * abs(a - med) / rms ** 2
    print('candidate %s %s pT %.2f eta %.3f phi %.3f: alpha %.4f, (alpha - median)|alpha - median|/RMS^2 = %.3f -> '
          'weight %.5f (job %s), w pT %.2f GeV (threshold %.2f)' % (i, r[1], pt, float(r[3]), float(r[4]), a, chi2,
          weight(a, med, rms, pt, r[1]), r[7], weight(a, med, rms, pt, r[1]) * pt, thr))
ref = sorted(float(r[8]) for r in rows if r[6] == '2' and abs(float(r[3])) < 2 and float(r[2]) >= 0.1)
k0 = max([k for k, a in enumerate(ref) if a == 0] or [0])
m = ref[k0 + int((len(ref) - k0) * 0.5)]                       # PuppiAlgo.cc lines 125-134
nz = [a for a in ref if a != 0]; below = [a for a in nz if a <= m]
rms_below = math.sqrt(sum((a - m) ** 2 for a in below) / len(below))
rms_all = math.sqrt(sum((a - m) ** 2 for a in nz) / len(nz))
print('reference: %d alphas, median %.4f; RMS of the %d non-zero below it %.4f, of all %d non-zero %.4f' %
      (len(ref), m, len(below), rms_below, len(nz), rms_all))
for name, med, rms in (('the job (applyLowPUCorr = True: RMS below the median, both lowered)', 2.7785, 1.6979),
                       ('RMS below the median, not lowered', m, rms_below),
                       ('applyLowPUCorr = False (RMS of all non-zero alphas, not lowered)', m, rms_all)):
    ws = [(weight(float(r[8]), med, rms, float(r[2]), r[1]), float(r[2])) for r in rows
          if r[6] == '0' and abs(float(r[3])) < 2.5]
    print('%-70s median %.4f RMS %.4f: %d of %d weighted particles of |eta| < 2.5 keep a weight, sum w pT %.1f GeV' %
          (name, med, rms, sum(1 for w, p in ws if w > 0), len(ws), sum(w * p for w, p in ws)))
EOF
```
```
candidate 1095 h0 pT 3.08 eta -1.994 phi -2.458: alpha 3.9400, (alpha - median)|alpha - median|/RMS^2 = 0.468 -> weight 0.50608 (job 0.50607), w pT 1.56 GeV (threshold 0.92)
candidate 2586 gamma pT 2.34 eta -1.433 phi -2.306: alpha 8.6642, (alpha - median)|alpha - median|/RMS^2 = 12.016 -> weight 0.99947 (job 0.99947), w pT 2.34 GeV (threshold 0.92)
reference: 801 alphas, median 2.8811; RMS of the 250 non-zero below it 1.8006, of all 469 non-zero 2.1519
the job (applyLowPUCorr = True: RMS below the median, both lowered)    median 2.7785 RMS 1.6979: 26 of 645 weighted particles of |eta| < 2.5 keep a weight, sum w pT 76.0 GeV
RMS below the median, not lowered                                      median 2.8811 RMS 1.8006: 24 of 645 weighted particles of |eta| < 2.5 keep a weight, sum w pT 71.9 GeV
applyLowPUCorr = False (RMS of all non-zero alphas, not lowered)       median 2.8811 RMS 2.1519: 22 of 645 weighted particles of |eta| < 2.5 keep a weight, sum w pT 67.0 GeV
```

The cands file holds alpha, median and RMS to four decimals, hence 0.50608 against 0.50607. The third line switches the
correction off by hand in the same event (the median also skips the zeros and the shift is not applied); a job with
`applyLowPUCorr = False` was not run.

## Step 5: CHS and PUPPI side by side

```mermaid
flowchart LR
  pf["particleFlow::RECO"] --> all["ak4PFJets<br/>all 2667 candidates"]
  nopu["pfNoPileUpJME (step 2)"] --> chs["ak4PFJetsCHS<br/>src = pfNoPileUpJME"]
  pf --> pj["ak4PFJetsPuppi<br/>applyWeight = True, srcWeights = puppi"]
  w["puppi (step 4)"] --> pj
  all --> cmp["the b and bbar jets:<br/>cones and matched jets"]
  chs --> cmp
  pj --> cmp
```

### The commands

    sed -n '/^-- 4/,$p' 22_PUMit/out/pumit_22_PUMit.txt
    sed -n 6,23p $R/RecoJets/JetProducers/python/ak4PFJets_cfi.py
    sed -n '/^-- ak4PFJetsCHS/,$p' 22_PUMit/out/params_22_PUMit.txt

The parameters of the jets (`P`): `ak4PFJetsCHS` `src = pfNoPileUpJME`, `applyWeight = False`; `ak4PFJetsPuppi`
`src = particleFlow`, `srcWeights = puppi`, `applyWeight = True`; both `rParam = 0.4`, `jetPtMin = 5`,
`doAreaFastjet = True` (the clustering: `chapter_23_RecoJet.md`).

### Our analysis code

`puMit_22_PUMit.py`, section 4: the jets of the RECO file and of process PU22 (equal), the jets above 5 and 30 GeV, the
jets matched to the two generator jets (pT, constituents, area, energy fractions), the cones PF -> CHS -> PUPPI by kind,
what PUPPI removes from the b-jet cone beyond CHS, and the constituents of the CHS b jet. Pages `hf` (the HF candidates
around the bbar jet by weight, pT written in the cone) and `etaphi` (the scalar pT against eta, bins of 0.2, PF, CHS,
PUPPI). The HF cone of the bbar jet: the `rescue` block of step 3.

## The output file

The chapter reads the RECO file of chapter 15 (one event) and writes `out/pumit_22_PUMit.root` (2.1 MB, one event: the
size is mostly the metadata of the file). What the RECO file keeps of the modules of the chapter (`RECO file`):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# what the RECO file keeps of the modules of the chapter: branch, compressed size (one event: sizes include the overhead)
import sys, re, ROOT
f = ROOT.TFile.Open(sys.argv[1]); t = f.Get('Events')
pat = re.compile(r'_(puppi|puppiNoLep|pfPileUpJME|pfNoPileUpJME|particleFlowPtrs|goodOfflinePrimaryVertices|primaryVertexAssociationJME|fixedGridRhoFastjetAll|ak4PFJets|ak4PFJetsCHS|ak4PFJetsPuppi|ak8PFJetsPuppi)_')
for b in sorted(t.GetListOfBranches(), key=lambda b: b.GetName()):
    if pat.search(b.GetName()): print('%7.1f kB  %s' % (b.GetZipBytes('*') / 1024., b.GetName()))
EOF
```
```
    0.2 kB  double_ak4PFJetsCHS_rho_RECO.
    0.2 kB  double_ak4PFJetsCHS_sigma_RECO.
    0.2 kB  double_ak4PFJetsPuppi_rho_RECO.
    0.2 kB  double_ak4PFJetsPuppi_sigma_RECO.
    0.2 kB  double_ak4PFJets_rho_RECO.
    0.2 kB  double_ak4PFJets_sigma_RECO.
    0.2 kB  double_ak8PFJetsPuppi_rho_RECO.
    0.2 kB  double_ak8PFJetsPuppi_sigma_RECO.
    0.2 kB  double_fixedGridRhoFastjetAll__RECO.
    0.2 kB  doubles_ak4PFJetsCHS_rhos_RECO.
    0.2 kB  doubles_ak4PFJetsCHS_sigmas_RECO.
    0.2 kB  doubles_ak4PFJetsPuppi_rhos_RECO.
    0.2 kB  doubles_ak4PFJetsPuppi_sigmas_RECO.
    0.2 kB  doubles_ak4PFJets_rhos_RECO.
    0.2 kB  doubles_ak4PFJets_sigmas_RECO.
    0.2 kB  doubles_ak8PFJetsPuppi_rhos_RECO.
    0.2 kB  doubles_ak8PFJetsPuppi_sigmas_RECO.
    0.6 kB  floatedmValueMap_puppiNoLep__RECO.
    0.6 kB  floatedmValueMap_puppi__RECO.
    5.6 kB  recoPFCandidateedmFwdPtrs_particleFlowPtrs__RECO.
    8.9 kB  recoPFJets_ak4PFJetsCHS__RECO.
    1.0 kB  recoPFJets_ak4PFJetsPuppi__RECO.
   12.1 kB  recoPFJets_ak4PFJets__RECO.
    0.5 kB  recoPFJets_ak8PFJetsPuppi__RECO.
```

So the RECO file has the weights (`ValueMap<float>` of `puppi` and `puppiNoLep`), `particleFlowPtrs` and the jets, but
no weighted PUPPI candidates, no `pfPileUpJME` / `pfNoPileUpJME`, no `goodOfflinePrimaryVertices` and no diagnostics.
The small job adds (process `PU22`) (`PU22 file`):

```
python3 - 22_PUMit/out/pumit_22_PUMit.root <<'EOF'
# the products of the small job (process PU22): label, type, compressed size for our event
import sys, os, ROOT
tf = ROOT.TFile.Open(sys.argv[1]); t = tf.Get('Events')
br = sorted(((b.GetZipBytes('*') / 1024., b.GetName()) for b in t.GetListOfBranches() if b.GetName().endswith('_PU22.')), reverse=True)
print('%s: %d bytes on disk, %d products of PU22 (%.1f kB compressed)' % (os.path.basename(sys.argv[1]), os.path.getsize(sys.argv[1]), len(br), sum(b[0] for b in br)))
for kb, n in br: print('  %7.1f kB  %s' % (kb, n))
EOF
```
```
pumit_22_PUMit.root: 2103606 bytes on disk, 24 products of PU22 (182.0 kB compressed)
     79.3 kB  recoPFCandidates_puppi22__PU22.
     29.6 kB  doubles_puppi22_PuppiRawAlphas_PU22.
     15.2 kB  doubles_puppi22_PuppiAlphas_PU22.
     14.0 kB  recoPFJets_ak4PFJetsCHS22__PU22.
      8.5 kB  doubleROOTMathPxPyPzE4DROOTMathLorentzVectoredmValueMap_puppi22__PU22.
      7.4 kB  recoVertexs_goodOfflinePrimaryVertices22__PU22.
      6.4 kB  recoPFJets_ak4PFJetsPuppi22__PU22.
      6.3 kB  recoPFCandidateedmFwdPtrs_particleFlowPtrs22__PU22.
      4.4 kB  recoPFCandidateedmFwdPtrs_pfNoPileUpJME22__PU22.
      3.8 kB  recoCandidateedmPtredmValueMap_puppi22__PU22.
      2.9 kB  recoPFCandidateedmFwdPtrs_pfPileUpJME22__PU22.
      0.6 kB  floatedmValueMap_puppi22__PU22.
      0.6 kB  doubles_puppi22_PuppiAlphasRms_PU22.
      0.6 kB  doubles_puppi22_PuppiAlphasMed_PU22.
      0.3 kB  edmTriggerResults_TriggerResults__PU22.
      0.2 kB  doubles_ak4PFJetsPuppi22_sigmas_PU22.
      0.2 kB  doubles_ak4PFJetsPuppi22_rhos_PU22.
      0.2 kB  doubles_ak4PFJetsCHS22_sigmas_PU22.
      0.2 kB  doubles_ak4PFJetsCHS22_rhos_PU22.
      0.2 kB  double_ak4PFJetsPuppi22_sigma_PU22.
      0.2 kB  double_ak4PFJetsPuppi22_rho_PU22.
      0.2 kB  double_ak4PFJetsCHS22_sigma_PU22.
      0.2 kB  double_puppi22_PuppiNAlgos_PU22.
      0.2 kB  double_ak4PFJetsCHS22_rho_PU22.
```

| product | type | step |
|---|---|---|
| `goodOfflinePrimaryVertices22` | `vector<reco::Vertex>` (48) | 2 |
| `particleFlowPtrs22`, `pfPileUpJME22`, `pfNoPileUpJME22` | `vector<edm::FwdPtr<reco::PFCandidate>>` (2667, 947, 1720) | 2 |
| `puppi22` | `ValueMap<float>` (the weights), `vector<reco::PFCandidate>` (the weighted candidates), `ValueMap<LorentzVector>`, `ValueMap<Ptr<Candidate>>` | 3, 4 |
| `puppi22:PuppiNAlgos`, `:PuppiRawAlphas` (2 x 2667), `:PuppiAlphas`, `:PuppiAlphasMed`, `:PuppiAlphasRms` | `double`, `vector<double>` (the diagnostics) | 4 |
| `ak4PFJetsCHS22`, `ak4PFJetsPuppi22` (+ `rho`, `sigma`) | `vector<reco::PFJet>` | 5 |

The per-product sizes of one event include the overhead of each branch (see `chapter_17_Vertex.md`).

## The numbers

Sources: `N` = `22_PUMit/out/pumit_22_PUMit.txt` (section), `L` = `22_PUMit/out/ledger_22_PUMit.txt`, `P` =
`22_PUMit/out/params_22_PUMit.txt` (line), `C` = `22_PUMit/out/cands_22_PUMit.txt`, `G` = `22_PUMit/out/pu_22_PUMit.log`,
the inline blocks above (`cross`, `rescue`, `schedule`, `weights`, `eras`, `step7`, `RECO file`, `PU22 file`), the
release (`$R/...`, file and line). No conditions enter (section "How to run").

### What this chapter is about, From the previous chapter

- 2667 candidates, 2893.4 GeV; after CHS 1720, 2180.3 GeV; after PUPPI 124 of weight > 0, sum w pT 331.9 GeV: `L` 1.
- 1629 charged hadrons, 1385 of pileup: `N` 1 ("all charged hadrons: signal 118 ..., pileup in time 1385 ...") with
  `N` 2 (65 + 0 + 617 + 947 = 1629).
- The b-jet cone holds 14.22 GeV of pileup tracks: `N` 1.
- Jets above 5 GeV 152 / 127 / 11: `N` 4 ("jets above 5 GeV (jetPtMin)").
- b jet 85.63 / 73.62 / 69.65 (rounded 85.6, 73.6, 69.7), visible 80.3; bbar jet 146.56 / 146.56 / 124.47, generator
  115.9: `L` 2 and `N` 4. The 80.3 against 79.82 of `ak4GenJetsNoNu`: `chapter_15_CaloHit.md`.
- NanoAOD `Jet` = `slimmedJetsPuppi`: `$R/PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` lines 52-55.
- 50 vertices, vertex 0 at z = 3.114 cm: `N` 2 ("offlinePrimaryVertices 50", "vertex 0 at x 0.0274, y -0.0168, z
  3.1140 cm"); vertices 4 and 19 at z 3.049 and 3.206 cm (0.65 and 0.92 mm away): `N` 2, the list of the signal
  removed.
- b jet at eta -1.589, phi -2.084, pT 117.8, visible 80.3; bbar jet eta -3.746, 115.9: `N` header lines.
- The RECO file keeps the weights and the jets, not the CHS lists nor the diagnostics: `RECO file`. CHS removes the
  same 947 ("the same set: True"), the weights equal ("largest difference 0"), the jets equal ("CHS True, PUPPI True"):
  `N` 2, 3, 4.

### Step 1: the pileup in our jets

- rho over |y| < 5: `chapter_23_RecoJet.tex` section `sec:23_rho` (maxRapidity 5.0); rho = 39.565 GeV, area 0.5027,
  rho x area 19.89 GeV: `N` header.
- 118 (130.6), 1385 (1041.6), 126 (74.2), 0 out of time: `N` 1.
- b-jet cone: 7 signal (49.92) with the electron of 12.50 (`N` 2, "e pT 12.50"), 18 pileup (14.22), 1 fake (0.67),
  12 photons (22.80); bbar: 17 HF (147.62): `N` 1.
- Figure 22.2: `pu_22_PUMit_zview_run1_event1.png` (`G`).
- Take-away: the same numbers, rounded (39.6, 19.9, 14.2).

### Step 2: charged-hadron subtraction (CHS)

- Rules: `$R/CommonTools/ParticleFlow/src/PFPileUpAlgo.cc` lines 15-21 (only `reco::PFCandidate::h`), 25-27 (kept if
  vertex -1 or 0, or vertex <= `NumOfPUVtxsForCharged` and `|cand.vertex().z() - vertices[0].z()| < DzCut`), 40-62
  (largest `trackWeight`). Parameters: `pfNoPileUpJME_cff.py` lines 27-32 (29: `checkClosestZVertex = False`, 30-31 the
  two copied numbers), `goodOfflinePrimaryVertices_cfi.py` line 5; `P` lines 24-30 (`pfPileUpJME`: 24
  `checkClosestZVertex` False, 27 `useVertexAssociation` False).
- 48 of 50 good; 947 the same set: `N` 2.
- Table 22.1: `N` 2, "by truth" (the out-of-time column is 0 everywhere and is left out).
- 65.8 % (685.5 of 1041.6), 13.20 GeV of signal in 16 tracks: `N` 2; 12 of them in vertices 4 and 19: the list of the
  16 in `N` 2 (vertex 4: 6, vertex 19: 6; the others in 7, 18, 36, 43). The vertex-1-or-2 rescue used by none: `N` 2
  ("kept: vertex 1 or 2 within 0.2 cm 0").
- 617 in no fit, 471.1 GeV, 355.2 of pileup; reasons 236/158.0, 158/142.6, 178/110.6, 39/55.2, 6/4.7: `N` 2, "by
  reason".
- b jet: 17 removed (13.82, all pileup), 2 vertex 0 (2.57), 6 in no fit (35.93, 0.40 pileup): `N` 2 ("b jet cone").
- 13.21 GeV: generator `pdg 211`, `mothers 213 421 10421 -521 5` (pi+ <- rho+ <- D0 <- PDG 10421 <- B-); 11.05 GeV:
  `pdg -211`, `mothers -323 421 10421 -521 5` (pi- <- K*- <- D0 ...); both made at rho 0.320 cm, z 2.385 cm; dz 6.7 and
  6.8 sigma: `N` 2 ("the charged candidates of the b jet cone above 2 GeV"). The names: `TDatabasePDG` / Pythia 8
  `ParticleData.xml` (213 `rho+`, -323 `K*-`, 421 `D0`, 10421 `D*_00`, -521 `B-`). Distance to vertex 0 (z 3.114):
  sqrt(0.32^2 + 0.73^2) = 0.80 cm.
- 6.96 and 3.64 GeV: dxy 10.7 and 9.2 sigma: `N` 2; the K0S pion and the positron of the conversion: `chapter_21_PFCand.tex`
  section `sec:21_neu` (lines 451-455) and `chapter_16_Track.tex` table `tab:16_bjet`.
- Figure 22.3: `pu_22_PUMit_chs_run1_event1.png`.
- Take-away: 947, 713.0 (`N` 2, "removed: another vertex 947 ... 713.0"), the rest as above.

### Step 2, yellow: CHS keeps a third of the charged pileup (release CMSSW_15_0_5, our event)

- `pfNoPileUpJME_cff.py` line 29 `checkClosestZVertex = cms.bool(False)`; `$R/CommonTools/ParticleFlow/plugins/PFPileUp.cc`
  line 206 `desc.add<bool>("checkClosestZVertex", true);`; `PFPileUpAlgo.cc` lines 64-83 (the closest-z fallback, only
  `if (checkClosestZVertex_)`, else `return -1`).
- 489 pileup hadrons, 355.2 GeV in no fit, kept: table 22.1 (`N` 2); a third: 355.2 / 1041.6 = 34 %.
- By reason, the pileup part: 139.7 (|eta| >= 2.4), 88.7 (impact parameter), 88.3 (layers or chi2), 33.9 (selected,
  no weight), 4.7 (vertex not good): `N` 2, "by reason" (the "pileup" column).

### Step 2, red: CHS enters Phase-2 unchanged (release CMSSW_15_0_5)

- `goodOfflinePrimaryVertices`, `pfPileUpJME` identical in `Run3_2025` and `Phase2C17I13M9` (md5 `0532c0d7`,
  `9e484b30`): `eras`. V1 compared `pfNoPileUpJME`, `particleFlowPtrs`, `ak4PFJetsCHS` with `cmsDriver.py --no_exec`
  dumps of the Phase-2 RECO+PAT step (`Run4D110`, `auto:phase2_realistic_T33`): identical (the V1 companion, in git).
- Fit weights only: `PFPileUpAlgo.cc` lines 40-62. The 0.2-cm window holding about 7.5 collisions at 200:
  `chapter_17_Vertex.tex`, sections `sec:17_beamspot` (line 139) and `sec:17_assoc` (line 574).
- `pfNoPileUpJME_cff.py` lines 20-25 (`phase2_common.toModify(primaryVertexAssociationJME, assignment = dict(
  maxDzForPrimaryAssignment = 0.1, EtaMinUseDz = 4.0))`), lines 30-31 (the two copied numbers, unchanged).
- Tracks linked to the HF in Phase-2: `chapter_20_PFBlock.tex` section `sec:20_links`; vertex tracks up to |eta| =
  4.0: `chapter_17_Vertex.tex` section `sec:17_clustering` (`OfflinePrimaryVertices_cfi.py` lines 137-140, "higher eta
  cut for the phase 2 tracker"). The bbar jet keeps 146.6 under CHS: `L` 2. Not verified (no Phase-2 job): what CHS
  would remove from such a jet.

### Step 3: PUPPI, the vertex decides first

- Classes: `$R/CommonTools/PileupAlgos/plugins/PuppiProducer.cc` lines 217-296 (vertex loop 223-251, the first vertex
  with `trackWeight > 0` and `break` 236-239; class 2 and the vertex-1-or-2 rule 272-276, class 1 277-278; rescues
  279-294: `PtMaxCharged` 281-282, `EtaMaxCharged` 283-284, the dz rescue 285-286, `UseFromPV2Recovery` 287-288);
  `PuppiContainer.cc` lines 304-307 (`applyCHS`); `Puppi_cff.py` lines 32-36 (the JME numbers), 39-40 (4-GeV rescue).
- 66 / 74.8, 22 / 16.9, 2 / 20.2, 958 / 728.7, 587 / 429.4, 1032 / 1623.5; none vertex 1-2, none above 20 GeV: `N` 3
  ("the class of each particle").
- 947 removed all class 2; of the 682 kept, 89 class 1 (9 + 11 + 69), 587 class 0, 6 class 2 (4.66 GeV, pileup):
  `cross`. The 6 are the "in the fit of a vertex not in goodOfflinePrimaryVertices 6 pT 4.7" of `N` 2.
- Rescue beyond 2.4: 12 signal (7.7), 8 pileup (7.5), 2 fakes (1.7): `rescue`. About three collisions within +-0.3 cm
  of vertex 0: 5.2 per cm at the signal (`chapter_17_Vertex.tex` line 113, section `sec:17_beamspot`) x 0.6 cm = 3.1.
- 13.21 (pi+) and 6.96 (pi-): "vertex 0 nearest, above 4 GeV", |dz| 0.0256 and 0.0014 cm; 11.05: "in no fit,
  weighted", nearest vertex 4 (0.0244) against vertex 0 (0.0313); 3.64: "in no fit, weighted": `N` 3, "the b jet cone".
- Take-away: 66 + 22 + 2 = 90 at 111.9 GeV; 958 at 728.7; 429.4 + 1623.5 = 2052.9 GeV.

### Step 3, yellow: the association made for CHS and PUPPI is read by neither (release CMSSW_15_0_5, our event)

- The quotation: `$R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py` lines 8-10 ("It is not run by default to
  save computing time ... Instead its parameters are used as input to faster implementations in pfPileUpJME and pfCHS
  and puppi.").
- Not scheduled in the RECO job: `schedule`. `useVertexAssociation = False`: `P` lines 27 (`pfPileUpJME`) and 115
  (`puppi`).
- CHS: largest weight among 48 good vertices (`PFPileUpAlgo.cc` 40-62, `N` 2); PUPPI: first of 50 with weight > 0
  (`PuppiProducer.cc` 223-239); neither has the jet-axis rule (`BTrack`) of `PrimaryVertexAssignment`, and neither
  gives a track in no fit to the vertex nearest in dz (`PFPileUpAlgo.cc` 64-83 is off; `PuppiProducer.cc` 259-260 and
  287-288 use the nearest vertex only for the 4-GeV rescue) (`chapter_17_Vertex.md`, step 5).
- 6 pileup hadrons, 4.66 GeV, CHS keeps, PUPPI 0: `cross`.
- The JME rules give 11.05 and 3.64 to vertex 4 and 6.96 to vertex 19 (`BTrack`): `chapter_17_Vertex.tex` section
  `sec:17_assoc` (yellow box "the vertex of a track depends on the rule set") and `chapter_17_Vertex.md` (step 5,
  yellow). In this chapter all three keep the weight 1 and stay in the CHS jet: `N` 2 and 3 ("b jet cone").
- `PFPileUp.cc` lines 172-182: with `useVertexAssociation`, every candidate with `PVOrig.key() > 0` and `quality >=
  vertexAssociationQuality` goes to the pileup list; `vertexAssociationQuality = 0`: `P` line 30.

### Step 3, red: a forward jet with tracks: the vertex decides, the dz rescue does not (release CMSSW_15_0_5)

- Weight from the fit in every region: `PuppiContainer.cc` lines 304-307. Rescues: `PuppiProducer.cc` lines 279-288
  (pT > 20: 281-282; dz: 285-286; FromPV2: 287-288).
- `Puppi_cff.py` lines 77-78 (`EtaMinUseDeltaZ = 4.0`, `DeltaZCut = 0.1` under `phase2_common`); also `eras`
  (Phase2C17I13M9: DeltaZCut 0.1, EtaMinUseDeltaZ 4.0).
- Tracks to the HF: `sec:20_links`; vertices to 4.0: `sec:17_clustering`; the dz numbers: `sec:17_assoc`.
- Charged alpha ends at 3.5 (between 3.5 and 4.0 alpha from all particles): `Puppi_cff.py` lines 90-99 (`etaMin 3.5`,
  `puppiForward`, `useCharged = False`, lines 15-25).
- 146.6 -> 124.5 GeV without a track: `L` 2. Not verified (no Phase-2 job): what PUPPI would do to such a jet.

### Step 3, red: the time of the MTD: neither CHS nor PUPPI reads it (release CMSSW_15_0_5)

- `$R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 80-105 (`phase2_timing_layer`,
  `TrackTimingImporter`, `tofPID:t0`, `mtdTrackQualityMVA`, threshold 0.5); `$R/RecoParticleFlow/PFProducer/src/PFAlgo.cc`
  lines 3189-3191 (`setTime`). Vertex time from the tracks: `chapter_17_Vertex.tex` section `sec:17_fit`.
- `PFPileUpAlgo.cc` lines 40-62 (fit weights only). `PuppiProducer.cc` lines 186-192 (pt, eta, phi, m, rapidity,
  charge, pdgId), 264-265 (dZ, d0), 223-251 (vertex by fit or dz). `$R/CommonTools/PileupAlgos/interface/RecoObj.h`
  lines 16 (`time(0)`) and 32 (`float time, depth;  // Usefule Info`); `grep -n -i time` over
  `$R/CommonTools/PileupAlgos/{plugins,src,interface}`: only these two lines.
- `$R/PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py` lines 26 (`storeTiming = False`) and 47-48
  (`phase2_timing.toModify(..., storeTiming = True)`).
- `$R/CommonTools/RecoAlgos/plugins/PrimaryVertexSorter.h` line 377 (`useTiming` default false); `useTiming False` in
  `primaryVertexAssociation` and `primaryVertexAssociationJME` of both eras: `chapter_17_Vertex.md` (`eras` of step 5).
- Three times denser: 200 / 65.

### Step 4: PUPPI, a weight for every other particle

- alpha (`algoId 5`, `cone 0.4`): `PuppiContainer.cc` lines 74-122 (case 5, `log` of the sum of `pt^2/dr^2`);
  `useCharged`: `Puppi_cff.py` lines 6 and 18.
- Reference and weight: `PuppiAlgo.cc` lines 88-89 (`rmsPtMin`), 99-103 (the quotation), 104-106 (class-1 alphas
  "for the low PU case"), 125-154 (median and RMS: zeros skipped 140-141, only values <= median 143-144), 159-170
  (adjust = n/(n + 0.5 N_ref), line 165; the shift, lines 167-168), 175-178 (per-region factors), 204-206 (alpha 0 ->
  median; the chi2 argument), 214 (`chisquared_cdf`); cuts: `PuppiContainer.cc` lines 319-330; N: `PuppiProducer.cc`
  lines 166-174; 0.68 at one RMS: the chi2 cdf with 1 dof at 1.
- Parameters: `Puppi_cff.py` lines 3-13, 15-25, 37-38, 46, 48-59; `PuppiAlgo.cc` lines 250-257; `P` (the table of
  step 4 above).
- N = 48; thresholds 0.92, 5.54, 5.84; central reference 801 (332 zeros), median 2.8811, RMS 1.8006 of 250, 26 of 51,
  adjust 0.0610, shift 0.1026, 2.7785 / 1.6979; forward 485 -> 6.4479 / 0.6639 -> 5.8031 / 0.7967 and 4.8359 / 0.6307;
  2.7e-8: `N` 3. 26 / (26 + 400.5) = 0.061: arithmetic on `N` 3.
- Worked example: candidates 1095 (h0, 3.08 GeV, alpha 3.940, 0.468, weight 0.506, w pT 1.56) and 2586 (photon 2.34
  GeV, alpha 8.664, 12.02, 0.9995): `weights`; "half a unit from the b jet": Delta R to (-1.589, -2.084) = 0.55; 3.5 RMS:
  `N` 3 (the b-jet cone list, "gamma pT 2.34 ... (3.5 RMS)").
- 645 class 0 in |eta| < 2.5: 447 / 363.8, 172 / 108.2, 17 / 55.6, 9 / 34.7; 2.5-3.0: 41 + 2 + 152 = 195, 2 keep;
  beyond 3.0: 762 / 1138.7, 11, 5 + 1 = 6: `N` 3 ("the particles of class 0 ... by region and outcome").
- 124 of 2667 above 0: `L` 1; 104 above 0.999: the legend of page 4 of `pu_22_PUMit.pdf` (grey 2543, orange 20, red
  104; `puPages_22_PUMit.py` line 192, `w < 0.999` is orange); exactly 1 in `C`: 100.
- Pileup tracks 1041.6 -> 22.5, signal 130.6 -> 99.4, 16 removed by CHS + 18.00 GeV more: `N` 3 ("the charged hadrons
  by truth", "signal charged hadrons of weight 0: 47, pT 31.20 ...; removed by CHS 16 (pT 13.20), kept by CHS 31 (pT
  18.00)").
- 11.05 and 3.64 GeV: alpha 13.241 and 13.389, 6.2 RMS, weight 1: `N` 3 ("the b jet cone").
- Figures 22.4 (`pu_22_PUMit.pdf` page 3) and 22.5 (`pu_22_PUMit_weights_run1_event1.png`).
- Take-away: 220.0 = 331.9 - 111.9 (class 1 at weight 1, class 2 at 0); 125.0 = the five HF towers of weight 1 beyond
  3.0 (`N` 3, "|eta|>3.0 weight 1 ... 5 pT 125.0").

### Step 4, yellow: the PUPPI of 2025 is the PUPPI of 2016 (release CMSSW_15_0_5)

- `Puppi_cff.py`: the only modifiers are `phase2_common` (lines 74-102) and `pp_on_AA` (104-105); lines 60-72 the
  commented-out PSet (`MinNeutralPtSlope 0.07`, `RMSEtaSF 1.10`, `MedEtaSF 0.90`, `# RMSEtaSF = cms.double(1.18)`,
  `# MedEtaSF = cms.double(0.4397)`); the comments of the file: lines 5, 17 (`#0 is default Puppi`), 27, 41, 46, 83, 93.
- Identical `puppi` for `Run2_2016`, `Run2_2018`, `Run3`, `Run3_2025` (md5 `0ba0f619`): `eras`; the book's RECO job
  the same: `step7`.
- Thresholds at N = 48 and 762 of 779 beyond |eta| = 3 (762 + 11 + 5 + 1): `N` 3.
- Not verified: for which data and when the numbers were chosen (the release has no history, the file no comment on it).

### Step 4, yellow: applyLowPUCorr also chooses the RMS (release CMSSW_15_0_5, our event)

- `Puppi_cff.py` lines 7 and 19; `PuppiAlgo.cc` line 104 (the comment), lines 143-144 (`if (fAdjust[iAlgo] &&
  fPups[i0] > lMed) continue;`), 167-168 (the same shift for median and RMS).
- 2.8811 / 2.1519 (all 469 non-zero), 2.7785 / 1.6979; 26 particles 76.0 GeV, 24 / 71.9, 22 / 67.0: `weights`. The
  shift 0.1026 (median) and 0.1027 (RMS, 1.8006 - 1.6979): `N` 3.
- Not verified: a job with `applyLowPUCorr = False` (the third line of `weights` recomputes by hand).

### Step 4, red: the Phase-2 tune: the charged alpha stops at 3.5 (release CMSSW_15_0_5)

- `Puppi_cff.py` lines 74-102: 77-78 (`EtaMinUseDeltaZ = 4.0`, `DeltaZCut = 0.1`), 80-89 (central PSet: `etaMin 0, 2.5`,
  `etaMax 2.5, 3.5`, `MinNeutralPt 0.2, 0.2`, `MinNeutralPtSlope 0.015, 0.030`, `RMSEtaSF 1.0, 1.0`, `MedEtaSF 1.0,
  1.0`, `puppiCentral`), 90-99 (forward: `etaMin 3.5`, `MinNeutralPt 2.0`, `MinNeutralPtSlope 0.08`, `RMSEtaSF 1.0`,
  `MedEtaSF 0.75`, `puppiForward`), 83 and 93 (`#Normally 0`); the 2025 forward PSet lines 48-59. The same numbers in
  `eras` (Phase2C17I13M9).
- Vertex tracks to 4.0: `sec:17_clustering`; the bbar jet at eta -3.75: `N` header; RMS factor 0.95 against 1.0:
  lines 54 and 96.
- `puppiNoLep = puppi.clone(puppiNoLep = True)`: lines 107-109.

### Step 4, red: the pileup reference stays at |eta| < 2 (release CMSSW_15_0_5)

- `EtaMaxExtrap` 2.0: `PuppiAlgo.cc` line 257; `Puppi_cff.py` lines 56, 88, 98. The 2025 factors for 2.5-3.0:
  lines 54-55.
- `applyLowPUCorr` with no modifier: `Puppi_cff.py` lines 7, 19 (no `toModify` of `puppiCentral` or `puppiForward`);
  `useExp`: `PuppiContainer.cc` lines 290-296, `P` line 113.

### Step 4, red: the neutral threshold at 200 collisions (release CMSSW_15_0_5)

- `PuppiAlgo.h` line 33 (`neutralPt = cur_NeutralPtMin + iPUProxy * cur_NeutralPtSlope`); `PuppiContainer.cc` line
  319; N: `PuppiProducer.cc` lines 166-174; 50 vertices, N = 48: `N` 2 and 3.
- Slopes per 100 vertices: 1.5, 3, 8 GeV (0.015, 0.030, 0.08 x 100: `Puppi_cff.py` lines 85, 95); 0.2 + 0.03 N <
  2.0 + 0.08 N for all N >= 0.
- Protections: `Puppi_cff.py` lines 37-38; `PuppiContainer.cc` lines 322-328; `P` (`PtMaxNeutrals 200`,
  `EtaMaxPhotons 2.5`). 19 against 7 collisions per cm at the centre: `chapter_17_Vertex.tex` lines 137-138
  (`sec:17_beamspot`).
- The soft towers of the bbar jet below 5.84 GeV: `rescue` (12 at weight 0, 3.56 GeV and below).

### Step 5: CHS and PUPPI side by side

- `ak4PFJets_cfi.py` lines 6-12 (`ak4PFJets`), 15-17 (CHS), 19-23 (PUPPI); `ak8PFJetsPuppi` in the RECO job:
  `schedule` and `RECO file`.
- 152 / 127 / 11, 10 / 6 / 2: `N` 4. Cones: charged 64.81 / 50.99 / 49.92, photons 22.80 / 22.80 / 19.99, all 87.61 /
  73.79 / 69.91: `N` 4 ("the cones").
- PUPPI beyond CHS: 1 pileup (0.40), 1 fake (0.67), 5 photons (2.81, hardest 0.60): `N` 4 ("b jet cone: kept by CHS,
  weight 0 in PUPPI", "photons of weight 0").
- 38.94 within 0.3 of 38.68: `chapter_21_PFCand.tex` lines 451-456 (section `sec:21_neu`).
- Jets 85.63 (38), 73.62 (22), 69.65 (14): `N` 4.
- HF towers 85.67, 12.99, 11.00, 9.01, 6.36, alpha 9.3 to 12.4, median 4.84, RMS 0.63: `N` 3 ("the bbar jet cone");
  twelve from 3.56 down, 22.59 GeV, 6.5 to 12 RMS: `rescue`. 146.56 (17) -> 124.47 (5): `N` 4; 22.1 = 146.56 -
  124.47; 19.9: `N` header.
- Figure 22.6: `pu_22_PUMit_hf_run1_event1.png`.
- Take-away: 12.0 = 85.63 - 73.62; 16.0 = 85.63 - 69.65; 22.1 as above.

### Ledger and display

- Table 22.2: `L` 1 and 2. 11 % = 331.9 / 2893.4 = 11.5 %; 147.0, 23.8, 30.1, 131.0: `L` 1; 685.5 and 22.5: `L` 1 last
  line.
- Figure 22.7: `pu_22_PUMit.pdf` page 6 (`page_etaphi`: bins of 0.2 from -5.191, PF grey, CHS `kAzure+1`, PUPPI
  `kRed+1`); the sums: `G` line 1.
- The two jets against the generator: `L` 2.

### Moved, condensed or dropped from the V1 chapter

- **Sections removed**: "Taking the pileup out" (`sec:22_numbers`): its four subsections are now steps 1, 2, 4 and 5
  (`sec:22_pu`, `sec:22_chs`, `sec:22_puppi`, `sec:22_cmp`), and the first half of the PUPPI subsection (the classes)
  is the new step 3 (`sec:22_class`). "Ledger and display" keeps its content without a label (`sec:22_ledger`
  removed). "Open problems for Phase-2" (`sec:22_phase2`): its five paragraphs are now red boxes: "PUPPI is the only
  one of the two with a Phase-2 tune" -> step 4 red "the Phase-2 tune" (the regions) and step 3 red "a forward jet with
  tracks" (the tracks to the HF, the dz rescue); "The pileup reference is still measured within |eta| < 2" -> step 4
  red; "The neutral threshold rises by a fixed amount per vertex" -> step 4 red; "CHS enters Phase-2 unchanged" -> step
  2 red (the association part to the step 3 yellow); "The time of the MTD" -> step 3 red.
- **Condensed or dropped**: the table "at a glance" (`tab:22_glance`) is dropped (the take-aways say it); the paragraph
  of B2 on `useVertexAssociation` became the step 3 yellow box. From the MTD paragraph: the description of the MTD
  (`Configuration/Geometry/README.md` lines 136, 143, 178) and the lines of `PrimaryVertexAssignment.cc` are left to
  chapter 17 (`sec:17_assoc`). The V1 method of the Phase-2 comparison (two `cmsDriver.py --no_exec` files and
  per-module dumps in a scratch area) is replaced by the `eras` block, which reads the same python without a driver.
  The V1 tables of the full `pumit_22_PUMit.txt` and ledger are not copied: the files are in `out/`.
- **Labels**: removed `sec:22_numbers`, `sec:22_ledger`, `sec:22_phase2`, `tab:22_glance`; new `sec:22_class`. Kept:
  `ch:22_PUMit`, `sec:22_pu`, `sec:22_chs`, `sec:22_puppi` (now step 4, the weight), `sec:22_cmp`, `fig:22_chain`,
  `fig:22_zview`, `fig:22_chs`, `fig:22_alpha`, `fig:22_weights`, `fig:22_hf`, `fig:22_etaphi`, `tab:22_chs`,
  `tab:22_ledger`. The statements other chapters cite from `sec:22_phase2` are now under: PUPPI narrows the dz window
  0.3 -> 0.1 cm (`Puppi_cff.py` 74-78; chapter 25 line 532) -> `sec:22_class`; the vertices get a time from the tracks,
  not read by CHS or PUPPI (chapter 25 line 545) -> `sec:22_class`; the Phase-2 `packedPFCandidates` store a time
  (chapter 25 line 548) -> `sec:22_class`; dz < 0.1 and the new eta regions (chapter 26 line 344) -> `sec:22_puppi`
  (the regions) and `sec:22_class` (the dz rescue); tracks fitted into a vertex get the weight 1 or 0 (chapter 26 line
  400) -> `sec:22_class`; `puppiNoLep` takes the Phase-2 regions and cuts (chapter 27 line 449) -> `sec:22_puppi`; the
  Phase-2 tune has no time input (chapter 28 line 331) -> `sec:22_puppi` (the tune) and `sec:22_class` (no time).
- **New boxes**: step 2 yellow "CHS keeps a third of the charged pileup"; step 3 yellow "the association made for CHS
  and PUPPI is read by neither" (from the B2 paragraph of V1); step 4 yellows "the PUPPI of 2025 is the PUPPI of 2016"
  and "applyLowPUCorr also chooses the RMS"; step 4 plain-words box on alpha and the weight.
- **Corrected against V1**: (1) the V1 companion said the RECO file keeps the PUPPI "weights and candidates": it keeps
  the `ValueMap<float>` weights of `puppi` and `puppiNoLep` and no weighted candidates (`RECO file`). (2) V1 called
  the 13.21 and 11.05 GeV tracks "pions of the decay of the D0": exact chain now (pi+ of a rho+ and pi- of a K*- of
  D0 -> K*- rho+, the D0 from the B- through PDG id 10421), matching `tab:16_bjet` of chapter 16. (3) The low-pileup
  correction: V1 said "according to the fraction of vertex-0 particles below the median"; the code takes n/(n + 0.5
  N_ref) (`PuppiAlgo.cc` line 165), 0.061 here. (4) The PUPPI vertex is the first vertex with the track in its fit, CHS
  the largest weight among the good vertices: V1 said both "redo the association themselves"; they do not redo the JME
  rules (step 3 yellow). (5) The V1 citation `sec:19_phase2` for the tracks linked to the HF is now `sec:20_links`.
  (6) The 6.96 GeV pi-: V1 said "the pion of the K0S"; it is the pi- of a K0S decay made 3.3 cm from the beam line
  (`tab:16_bjet`, `sec:21_neu`); the dump of this chapter finds no generator particle for it (`N` 2), since Geant4
  made it.
- **Found wrong elsewhere** (not changed here): `test/22_PUMit/run_22_PUMit.sh` lines 1-23 still describe the V1
  layout ("the five sections of Rule B, B3 in one subsection per ingredient", "Rule H", "Rule E").
