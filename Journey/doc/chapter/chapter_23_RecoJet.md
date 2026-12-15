# [E0] Chapter 23, RecoJet: technical companion

The technical companion of `doc/chapter/chapter_23_RecoJet.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the files the chapter reads and writes, and every number the chapter quotes with its source. All
commands are run from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd
JitJetSW/Journey/test`, `$J` is `$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under
`$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch), and a path below that starts with a package
name (`RecoJets/...`) is relative to it. `R` below is `RecoJets/JetProducers`.

What is new here and explained here: the jet producers of the RECO job (`FastjetJetProducer`, `VirtualJetProducer`),
the jet area and its ghosts, the grid median $\rho$ (`FixedGridRhoProducerFastjet`, `FixedGridRhoProducer`), the
calorimeter jets of the offline job, the track jets, the AK8 PUPPI jets and their soft drop, the energy fractions of a
PF jet (`JetSpecific.cc`), the small job `23_RecoJet/jets_23_RecoJet_cfg.py` and the scripts
`23_RecoJet/recoJets_23_RecoJet.py` and `23_RecoJet/jetPages_23_RecoJet.py`. Explained elsewhere and only pointed to:
the anti-kT algorithm (`chapter_07_GenJet.md`), the RECO job, `keepReco`, `recoParams.py` and `recoCommon.py`
(`chapter_15_CaloHit.md`), the towers and the HLT jets (`chapter_14_HLT.md`), the tracks (`chapter_16_Track.md`), the
vertices and the jet-axis rule of the vertex sorter (`chapter_17_Vertex.md`), the PF candidates
(`chapter_21_PFCand.md`), CHS and PUPPI (`chapter_22_PUMit.md`). Chapters 24-30 point here for the raw jets, $\rho$
and the areas.

History: the V1 version of this chapter (Constitution V1: a ledger section and an "Open problems for Phase-2" section)
is in the git history; what moved where is listed at the end. The outputs in `23_RecoJet/out/` are those of 12 December
2026 (not rerun for V2).

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>RAW2DIGI,L1Reco,RECO,RECOSIM (chapter 15)<br/>jets, towers, rho, PF candidates, puppi weights"] --> small
  small["cmsRun 23_RecoJet/jets_23_RecoJet_cfg.py (process JET23)<br/>ak4PFJets23, ak4PFJetsCHS23, ak4PFJetsPuppi23, ak4CaloJets23<br/>jetPtMin 0; CHS candidates made again"] --> sroot["out/jets_23_RecoJet.root"]
  cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> ptxt["out/params_23_RecoJet.txt"]
  reco --> num["23_RecoJet/recoJets_23_RecoJet.py (FWLite, common/recoCommon.py)"]
  sroot --> num
  num --> ntxt["out/recojets_23_RecoJet.txt<br/>out/ledger_23_RecoJet.txt<br/>out/jets_23_RecoJet.txt"]
  reco --> pages["23_RecoJet/jetPages_23_RecoJet.py (common/recoDisplay.py)"]
  ntxt --> pages
  pages --> pdf["out/jet_23_RecoJet.pdf (6 pages)<br/>jet_23_RecoJet_{bjet,ptmin,rho,calo,response,etaphi}_run1_event1.png"]
  ntxt --> next["chapters 24-30"]
```

No RECO job of its own: the offline reconstruction is one `cmsRun` job, run in chapter 15 (its `cmsDriver.py` command
and configuration are in `chapter_15_CaloHit.md`). The jets are the part `jetGlobalReco` / `recoPFJets` of
`reconstruction_step` (`RecoJets/Configuration/python/RecoPFJets_cff.py`, `RecoJets_cff.py`). The chapter runs one
small `cmsRun` job on the RECO file (the AK4 jets again without a threshold), one python script that prints the module
parameters as the job ran them, and two FWLite scripts (the numbers, the pages).

### How to run

    ./23_RecoJet/run_23_RecoJet.sh

It takes `EVENT=1:1:1` (the event of the small job) and `PU`, `BUNCHES`, `PTHATMIN` (the label of the pages) from
`common/jitjet_common.sh`; the era `Run3_2025` and the conditions `auto:phase1_2025_realistic` of the small job are set
in its configuration. Its input comes through `jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root` (line 29); `RUN=0` or
`ANALYZE=0` stop after printing the input (line 31). The commands it runs are those below (lines 34-46).

### The small job and its arguments

The RECO file keeps the jets of the RECO job only above their thresholds (`jetPtMin` 5 GeV for the AK4 PF jets, 10 GeV
for the calorimeter jets), and it does not keep the CHS candidates `pfNoPileUpJME` (only `particleFlowPtrs`; see "The
output file"). To show that every candidate ends in exactly one jet, `23_RecoJet/jets_23_RecoJet_cfg.py` (process
`JET23`, era `Run3_2025`, `auto:phase1_2025_realistic`) clones the modules of the release with `jetPtMin = 0` and reads
their inputs from the RECO file by process name:

| module | clone of | input | changed |
|---|---|---|---|
| `ak4PFJets23` | `ak4PFJets` | `particleFlow::RECO` | `jetPtMin 0` |
| `goodOfflinePrimaryVertices23`, `particleFlowPtrs23`, `pfPileUpJME23`, `pfNoPileUpJME23` | the CHS chain of chapter 22 | `offlinePrimaryVertices::RECO`, `particleFlow::RECO` | none (made again) |
| `ak4PFJetsCHS23` | `ak4PFJetsCHS` | `pfNoPileUpJME23` | `jetPtMin 0` |
| `ak4PFJetsPuppi23` | `ak4PFJetsPuppi` | `particleFlow::RECO`, weights `puppi::RECO` | `jetPtMin 0` |
| `ak4CaloJets23` | `ak4CaloJets` | `towerMaker::RECO`, `offlinePrimaryVertices::RECO` | `jetPtMin 0` (towers still above 0.3 GeV) |

    cd 23_RecoJet/out
    cmsRun ../jets_23_RecoJet_cfg.py inputFiles=file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
      outputFile=jets_23_RecoJet.root eventsToProcess=1:1:1 > jets_23_RecoJet.log 2>&1

Arguments (`VarParsing('analysis')`): `inputFiles`, `outputFile`, `eventsToProcess` (run:lumi:event). The output keeps
`*_ak4*_*_JET23` and `pfNoPileUpJME23`. Above the thresholds of the RECO job its jets are those of the RECO file, jet by
jet (`recojets_23_RecoJet.txt`, section 1: "the jets of the job above 5 GeV equal those of the RECO file: ak4PFJets
True, ak4PFJetsCHS True, ak4PFJetsPuppi True"). The job is used in steps 1 (the energy table, the jets below 5 GeV, the
b-jet figure), 2 (the areas of all jets) and 3 (the calorimeter jets without threshold).

### The scripts

| script | what | output |
|---|---|---|
| `23_RecoJet/jets_23_RecoJet_cfg.py` | the small job above | `jets_23_RecoJet.root`, `.log` |
| `common/recoParams.py <cfg> <module>...` | `dumpPython()` of each module after the era and the customisations | `params_23_RecoJet.txt` |
| `23_RecoJet/recoJets_23_RecoJet.py <reco> <jets23> <ledger>` | the numbers of the four steps (sections 1-4) and the ledger file | `recojets_23_RecoJet.txt`, `ledger_23_RecoJet.txt`, `jets_23_RecoJet.txt` |
| `23_RecoJet/jetPages_23_RecoJet.py <reco> <jets.txt> <pdf> <label>` | the six pages and their PNGs (`recoDisplay.Page`) | `jet_23_RecoJet.pdf`, `jet_23_RecoJet_<page>_run1_event1.png`, `jet_23_RecoJet.log` |

    cd 23_RecoJet/out
    python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py ak4PFJets ak4PFJetsCHS ak4PFJetsPuppi \
      ak4CaloJets ak4TrackJets ak8PFJetsPuppi ak8PFJetsPuppiSoftDrop fixedGridRhoFastjetAll fixedGridRhoFastjetCentral \
      fixedGridRhoFastjetCentralChargedPileUp fixedGridRhoFastjetCentralNeutral fixedGridRhoFastjetAllCalo fixedGridRhoAll \
      towerMaker > params_23_RecoJet.txt
    python3 ../recoJets_23_RecoJet.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root jets_23_RecoJet.root \
      ledger_23_RecoJet.txt > recojets_23_RecoJet.txt
    python3 ../jetPages_23_RecoJet.py ../../15_CaloHit/out/step7_RECO_15_CaloHit.root jets_23_RecoJet.txt \
      jet_23_RecoJet.pdf "<label>" > jet_23_RecoJet.log

`recoJets_23_RecoJet.py` matches a jet to the generator jets of the signal with `signal_jets` of
`common/recoCommon.py` (the generator jets nearest to the $b$ and $\bar b$ quarks) within $\Delta R=0.4$. The pages of
`jet_23_RecoJet.pdf`: 1 `bjet`, 2 `ptmin`, 3 `rho`, 4 `calo`, 5 `response`, 6 `etaphi` (513 x 822 pt, rotated). The
.tex takes pages 2 and 5 from the PDF (simple plots, Rule E; checked with `pdftoppm -cropbox -r 70 -f 2 -l 2` and `-f 5
-l 5`) and the four others as PNG (event displays and the grid of cells).

## Step 1: anti-kT jets of the particle-flow candidates

```mermaid
flowchart LR
  pf["particleFlow<br/>vector&lt;reco::PFCandidate&gt;<br/>RecoParticleFlow/PFProducer (chapter 21)"] --> ak4["ak4PFJets<br/>FastjetJetProducer<br/>RecoJets/JetProducers"]
  pf --> ptr["particleFlowPtrs, pfPileUpJME, pfNoPileUpJME<br/>CommonTools/ParticleFlow (chapter 22)"] --> chs["ak4PFJetsCHS<br/>FastjetJetProducer"]
  pf --> pup["ak4PFJetsPuppi<br/>FastjetJetProducer, applyWeight<br/>RecoJets/JetProducers"]
  w["puppi<br/>ValueMap&lt;float&gt;, PuppiProducer<br/>CommonTools/PileupAlgos (chapter 22)"] --> pup
  ak4 --> out1["vector&lt;reco::PFJet&gt; (jetPtMin 5 GeV)"]
  chs --> out1
  pup --> out1
```

### The commands

None of its own (the RECO job of chapter 15). The parameters: `params_23_RecoJet.txt` (`-- ak4PFJets`, `-- ak4PFJetsCHS`,
`-- ak4PFJetsPuppi`) and the files `R/python/ak4PFJets_cfi.py` (lines 6-12 `ak4PFJets` with `jetAlgorithm "AntiKt"`,
`rParam 0.4`; 15-17 CHS `src = "pfNoPileUpJME"`; 19-23 PUPPI `src = "particleFlow"`, `applyWeight = True`, `srcWeights
= puppi`; 38-41 `pp_on_AA` only), `R/python/PFJetParameters_cfi.py` (line 7 `jetPtMin 5.0`, 8 `inputEMin 0`, 9
`inputEtMin 0`, 10 `doPVCorrection False`), `R/plugins/VirtualJetProducer.cc` (lines 299-301 the weights read, 481-493:
`if (applyWeight_)` ... a candidate of weight 0 skipped, the others scaled by the weight) and
`R/plugins/FastjetJetProducer.cc` line 367 (`fjJets_ = fastjet::sorted_by_pt(fjClusterSeq_->inclusive_jets(jetPtMin_))`).

### Our analysis code

`recoJets_23_RecoJet.py`, section 1: the jets of process JET23 (constituents and distinct constituents by
`daughterPtr(k).key()`, the sum of the jet energies against the inputs), the comparison with the RECO jets, the leading
PF jets and their nearest generator jet, the b PF jet (its constituents beyond $\Delta R=0.4$, the candidates of its
cone in other jets, the sum of its constituents with `ROOT.Math.PxPyPzEVector`).

Script A, the PUPPI jet as the weighted PF jet (new for V2):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# step 1: the PUPPI jet is the PF jet with every constituent scaled by its PUPPI weight
import sys
sys.path.insert(0, 'common')
import recoCommon as rc
import ROOT
ev = rc.Event(sys.argv[1])
pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
wm = ev.get('edm::ValueMap<float>', 'puppi')
w = [wm.get(wm.begin().id(), i) for i in range(pf.size())]
print('PUPPI weights of the %d candidates: w = 0 %d, w = 1 %d, in between %d' % (len(w), sum(1 for x in w if x == 0),
      sum(1 for x in w if x == 1), sum(1 for x in w if 0 < x < 1)))
gen = rc.signal_jets(ev)
pfj, puj = ev.get('vector<reco::PFJet>', 'ak4PFJets'), ev.get('vector<reco::PFJet>', 'ak4PFJetsPuppi')
for name in ('b', 'bbar'):
    g = gen[name]
    j = min(pfj, key=lambda x: rc.dr(x.eta(), x.phi(), g.eta(), g.phi()))
    jp = min(puj, key=lambda x: rc.dr(x.eta(), x.phi(), g.eta(), g.phi()))
    keys = [j.daughterPtr(k).key() for k in range(j.numberOfDaughters())]
    sw = ROOT.Math.PxPyPzEVector()
    for i in keys:
        p = pf[i]
        sw += ROOT.Math.PxPyPzEVector(w[i] * p.px(), w[i] * p.py(), w[i] * p.pz(), w[i] * p.energy())
    nz = [w[i] for i in keys if w[i] > 0]
    print('%-4s PF jet pT %.2f, %d constituents: %d with w = 0, %d with w from %.4f to %.4f; weighted sum pT %.2f;'
          ' PUPPI jet pT %.2f, %d constituents' % (name, j.pt(), len(keys), len(keys) - len(nz), len(nz), min(nz), max(nz),
                                                  sw.pt(), jp.pt(), jp.numberOfDaughters()))
EOF
```

prints

```
PUPPI weights of the 2667 candidates: w = 0 2543, w = 1 98, in between 26
b    PF jet pT 85.63, 38 constituents: 24 with w = 0, 14 with w from 0.9995 to 1.0000; weighted sum pT 69.65; PUPPI jet pT 69.65, 14 constituents
bbar PF jet pT 146.56, 17 constituents: 12 with w = 0, 5 with w from 1.0000 to 1.0000; weighted sum pT 124.47; PUPPI jet pT 124.47, 5 constituents
```

Script B, who reads the jet collections in the 2025 RECO job (the scheduled modules of the paths, end paths and the
tasks of the schedule, without the output modules and `logErrorHarvester`; used in steps 1 and 3):

```
python3 - 15_CaloHit/step7_RECO_15_CaloHit_cfg.py <<'EOF'
# the scheduled modules of the 2025 RECO job that read each jet collection or the calo rho
import sys, importlib.util, re
arg = sys.argv[1]; sys.argv = [arg]
spec = importlib.util.spec_from_file_location('cfg', arg); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
P = mod.process
S = set()
for p in list(P.paths_().values()) + list(P.endpaths_().values()): S |= set(p.moduleNames())
sch = P.schedule_()
if sch is not None:
    for t in getattr(sch, '_tasks', []): S |= set(t.moduleNames())
S = sorted(n for n in S if hasattr(P, n) and hasattr(getattr(P, n), 'type_') and 'Output' not in str(getattr(P, n).type_()) and n != 'logErrorHarvester')
print(len(S), 'modules')
for lab in ('ak4CaloJets', 'fixedGridRhoFastjetAllCalo', 'ak4TrackJets', 'ak8PFJetsPuppi', 'ak8PFJetsPuppiSoftDropMass', 'ak4PFJetsPuppi', 'ak4PFJetsCHS', 'ak4PFJets'):
    print(lab, '<-', [n for n in S if n != lab and re.search(r"['\"]%s['\"]" % lab, getattr(P, n).dumpPython())])
EOF
```

prints

```
785 modules
ak4CaloJets <- ['JetPlusTrackAddonSeedReco', 'JetPlusTrackZSPCorJetAntiKt4', 'ak4JetExtender', 'ak4JetID', 'ak4JetTracksAssociatorAtCaloFace', 'ak4JetTracksAssociatorAtVertex', 'ak4JetTracksAssociatorAtVertexJPT', 'displacedMuons1stStep', 'earlyDisplacedMuons', 'earlyMuons', 'muons1stStep', 'muonsFromCosmics', 'muonsFromCosmics1Leg']
fixedGridRhoFastjetAllCalo <- []
ak4TrackJets <- ['JetPlusTrackAddonSeedReco', 'JetPlusTrackZSPCorJetAntiKt4']
ak8PFJetsPuppi <- ['ak8PFJetsPuppiConstituents', 'ak8PFJetsPuppiSoftDropMass', 'pfParticleNetTagInfos']
ak8PFJetsPuppiSoftDropMass <- []
ak4PFJetsPuppi <- []
ak4PFJetsCHS <- ['ak4JetTracksAssociatorAtVertexPF', 'ak4JetTracksAssociatorExplicit', 'pfDeepFlavourTagInfos', 'pfImpactParameterTagInfos', 'pfParticleNetAK4TagInfosForRECO', 'pixelClusterTagInfos', 'softPFElectronsTagInfos', 'softPFMuonsTagInfos']
ak4PFJets <- ['ak4PFJetTracksAssociatorAtVertex', 'ak4PFJetsLegacyHPSPiZeros', 'ak4PFJetsRecoTauChargedHadrons', 'combinatoricRecoTaus', 'hcalnoise', 'primaryVertexAssociation', 'recoTauAK4PFJets08Region']
```

(785 here and 793 in script F below: the 8 left out here are `FEVTDEBUGHLToutput`, `logErrorHarvester` and, through
the test on the word `Output` in the type, the six `MkFitOutputConverter` modules of the tracking (`*TrackCandidates`),
which read no jet.)

## Step 2: jet areas and the pileup density rho

```mermaid
flowchart LR
  spec["Active_Area_Repeats, GhostArea, Ghost_EtaMax<br/>PFJetParameters_cfi.py"] --> ghost["fastjet::GhostedAreaSpec<br/>VirtualJetProducer.cc line 240"] --> area["jetArea() of every jet<br/>reco::Jet"]
  pf["particleFlow"] --> rho["fixedGridRhoFastjetAll<br/>FixedGridRhoProducerFastjet<br/>RecoJets/JetProducers (fastjet::GridMedianBackgroundEstimator)"] --> d["double"]
  pf --> rhoc["fixedGridRhoFastjetCentral, ...CentralChargedPileUp, ...CentralNeutral<br/>RecoJets/Configuration/python/RecoPFJets_cff.py"]
  tw["towerMaker"] --> rhot["fixedGridRhoFastjetAllCalo, ...CentralCalo"]
  pft["particleFlowTmp"] --> rhotmp["fixedGridRhoFastjetAllTmp (egamma)"]
  pf --> rhoold["fixedGridRhoAll<br/>FixedGridRhoProducer<br/>RecoJets/JetAlgorithms/src/FixedGridEnergyDensity.cc"]
```

### The commands

None of its own. The parameters: `params_23_RecoJet.txt` (`-- fixedGridRhoFastjetAll` ... `-- fixedGridRhoAll`) and
`R/python/PFJetParameters_cfi.py` (17 `doAreaFastjet True`, 18 `doRhoFastjet False`, 20 `Active_Area_Repeats 1`, 21
`GhostArea 0.01`, 22 `Ghost_EtaMax 5.0`, 23 `Rho_EtaMax 4.4`, 25 `useDeterministicSeed True`, 26 `minSeed 14327`);
`R/plugins/VirtualJetProducer.cc` lines 238-250 (`GhostedAreaSpec(ghostEtaMax_, activeAreaRepeats_, ghostArea_)` at
240, `fjSelector_ = SelectorAbsRapMax(rhoEtaMax_)` at 249); `R/plugins/FixedGridRhoProducerFastjet.cc` (11 the include of
`GridMedianBackgroundEstimator`, 30 `bge_(maxRapidity, gridSpacing)`, 40-45 every candidate as `px, py, pz, E` and
`bge_.rho()`, 50-51 the defaults 5.0 and 0.55); `R/python/fixedGridRhoProducerFastjet_cfi.py` lines 4-10;
`RecoJets/Configuration/python/RecoPFJets_cff.py` lines 16-28 (the three central siblings, `maxRapidity 2.5`);
`RecoJets/Configuration/python/RecoJets_cff.py` lines 12-14 (`fixedGridRhoFastjetCentralCalo`, 2.5). FastJet 3.4.1 of
the release (`scram tool tag fastjet FASTJET_BASE`): `include/fastjet/tools/GridMedianBackgroundEstimator.hh` lines
47-52 ("median of (scalar pt sum/cell area) for all cells"), `include/fastjet/RectangularGrid.hh` lines 130-132 (every
tile good without a selector) and 135-140 (the tile area), `BackgroundEstimatorBase.hh` lines 353-364 (`_percentile`).

### Our analysis code

`recoJets_23_RecoJet.py`, section 2: `jetArea()` of our jets and of all jets of process JET23; the eight $\rho$ of the
file; `grid_rho(parts, ymax, spacing=0.55)`, the grid of FastJet redone: `ny = int(2 ymax / 0.55 + 0.5)` rows in
rapidity, `nphi = int(2 pi / 0.55 + 0.5)` columns, the scalar $p_T$ per cell over the cell area, the median over all
cells with the interpolation of `_percentile` (position N/2 - 0.5 between two sorted values); on the PF candidates
(their rapidity) and on the towers (massless: rapidity = eta); $\rho A$ for our jets.

Script C0, the ghosts (new for V2):

```
PYTHONPATH=$(scram tool tag fastjet FASTJET_BASE)/lib/python3.9/site-packages:$PYTHONPATH python3 - <<'EOF'
# step 2: the ghosts of the jet areas, as VirtualJetProducer.cc line 240 asks FastJet for them
import fastjet as fj
s = fj.GhostedAreaSpec(5.0, 1, 0.01)  # Ghost_EtaMax, Active_Area_Repeats, GhostArea (PFJetParameters_cfi.py, 20-22)
print('ghosts up to |y| = %.1f: %d of area %.5f (requested 0.01); %d x %.5f = %.2f = 2 x 5 x 2 pi' % (
      s.ghost_maxrap(), s.n_ghosts(), s.actual_ghost_area(), s.n_ghosts(), s.actual_ghost_area(), s.n_ghosts() * s.actual_ghost_area()))
EOF
```

prints

```
ghosts up to |y| = 5.0: 6300 of area 0.00997 (requested 0.01); 6300 x 0.00997 = 62.83 = 2 x 5 x 2 pi
```

Script C, the worked example: $\rho$ by hand and by FastJet itself (new for V2; the python binding of the FastJet of
the release):

```
PYTHONPATH=$(scram tool tag fastjet FASTJET_BASE)/lib/python3.9/site-packages:$PYTHONPATH \
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# step 2: rho of the event redone by hand (the 198 cells, their median) and by FastJet itself
import sys, math
sys.path.insert(0, 'common')
import recoCommon as rc
import fastjet as fj
ev = rc.Event(sys.argv[1])
pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
ymax, spacing = 5.0, 0.55
ny, nphi = int(2 * ymax / spacing + 0.5), int(2 * math.pi / spacing + 0.5)
dy, dphi = 2 * ymax / ny, 2 * math.pi / nphi
cells = [0.] * (ny * nphi); outside = 0
for p in pf:
    y, phi = p.rapidity(), p.phi()
    if abs(y) >= ymax: outside += 1; continue
    cells[min(int((y + ymax) / dy), ny - 1) * nphi + min(int((phi % (2 * math.pi)) / dphi), nphi - 1)] += p.pt()
area = dy * dphi
rhos = sorted(c / area for c in cells)
print('%d x %d = %d cells of %.4f x %.4f, area %.5f; %d candidates outside |y| < 5; %d empty cells' % (ny, nphi, ny * nphi, dy, dphi, area, outside, sum(1 for c in cells if c == 0)))
print('lowest %.1f, highest %.1f GeV per unit area; sum pT in the cells %.1f GeV' % (rhos[0], rhos[-1], sum(cells)))
print('sorted cells 99 and 100 (of 198): %.3f and %.3f -> median %.3f' % (rhos[98], rhos[99], 0.5 * (rhos[98] + rhos[99])))
print('cells above 2 rho: %d, above 4 rho: %d' % (sum(1 for r in rhos if r > 2 * 39.565), sum(1 for r in rhos if r > 4 * 39.565)))
gen = rc.signal_jets(ev)
for name in ('b', 'bbar'):
    g = gen[name]; iy = int((g.rapidity() + ymax) / dy); ip = int((g.phi() % (2 * math.pi)) / dphi)
    c = cells[iy * nphi + ip] / area
    print('%-4s gen jet y %.3f phi %.3f: cell (%d, %d) %.1f GeV per unit area, rank %d of 198' % (name, g.rapidity(), g.phi(), iy, ip, c, 1 + rhos.index(c)))
parts = [fj.PseudoJet(p.px(), p.py(), p.pz(), p.energy()) for p in pf]
bge = fj.GridMedianBackgroundEstimator(ymax, spacing)
bge.set_particles(parts)
v = ev.get('double', 'fixedGridRhoFastjetAll')
print('FastJet GridMedianBackgroundEstimator: rho %.3f, sigma %.3f; file %.3f' % (bge.rho(), bge.sigma(), v[0] if hasattr(v, '__getitem__') else v))
EOF
```

prints

```
18 x 11 = 198 cells of 0.5556 x 0.5712, area 0.31733; 36 candidates outside |y| < 5; 0 empty cells
lowest 13.1, highest 423.9 GeV per unit area; sum pT in the cells 2821.9 GeV
sorted cells 99 and 100 (of 198): 39.516 and 39.614 -> median 39.565
cells above 2 rho: 9, above 4 rho: 2
b    gen jet y -1.580 phi -2.084: cell (6, 7) 252.1 GeV per unit area, rank 197 of 198
bbar gen jet y -3.744 phi 1.008: cell (2, 1) 423.9 GeV per unit area, rank 198 of 198
FastJet GridMedianBackgroundEstimator: rho 39.565, sigma 5.953; file 39.565
```

Script D, the edge of the ghosts and of the grid (new for V2):

```
python3 - <<'EOF'
# step 2: the candidates beyond |y| = 5 and the areas of the jets near the edge
import sys, collections
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event('15_CaloHit/out/step7_RECO_15_CaloHit.root')
ev23 = rc.Event('23_RecoJet/out/jets_23_RecoJet.root')
pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
out = [p for p in pf if abs(p.rapidity()) >= 5.0]
print('PF candidates |y| >= 5: %d, sum pT %.2f GeV, max |eta| %.3f, max |y| %.3f' % (len(out), sum(p.pt() for p in out), max(abs(p.eta()) for p in pf), max(abs(p.rapidity()) for p in pf)))
for lab in ('ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi'):
    js = ev.get('vector<reco::PFJet>', lab)
    edge = [j for j in js if abs(j.rapidity()) > 4.6]
    print(lab, 'jets with |y| > 4.6: %d;' % len(edge), ['pt %.1f y %.2f area %.3f' % (j.pt(), j.rapidity(), j.jetArea()) for j in edge])
b = collections.defaultdict(list)
for j in ev23.get('vector<reco::PFJet>', 'ak4PFJets23'):
    if j.pt() > 10: b[min(int(abs(j.rapidity()) / 0.5), 9)].append(j.jetArea())
for k in sorted(b): print('  |y| %.1f-%.1f: %d jets above 10 GeV, mean area %.3f' % (0.5 * k, 0.5 * k + 0.5, len(b[k]), sum(b[k]) / len(b[k])))
EOF
```

prints (the CHS list is the same as the PF list)

```
PF candidates |y| >= 5: 36, sum pT 71.46 GeV, max |eta| 5.079, max |y| 5.079
ak4PFJets jets with |y| > 4.6: 18; ['pt 25.8 y 4.73 area 0.509', 'pt 19.3 y 4.63 area 0.439', 'pt 16.8 y -4.79 area 0.379', 'pt 14.4 y -4.64 area 0.439', 'pt 12.9 y -4.63 area 0.439', 'pt 12.5 y -4.67 area 0.379', 'pt 12.3 y -4.89 area 0.249', 'pt 11.9 y 4.68 area 0.219', 'pt 11.6 y 4.67 area 0.349', 'pt 10.9 y 4.61 area 0.399', 'pt 10.1 y 4.91 area 0.259', 'pt 7.8 y 4.79 area 0.160', 'pt 6.8 y 5.01 area 0.130', 'pt 6.2 y -5.02 area 0.110', 'pt 5.6 y -5.03 area 0.050', 'pt 5.6 y -4.99 area 0.160', 'pt 5.5 y 4.81 area 0.160', 'pt 5.1 y 5.07 area 0.030']
ak4PFJetsPuppi jets with |y| > 4.6: 1; ['pt 6.0 y 4.84 area 0.339']
  |y| 0.0-0.5: 12 jets above 10 GeV, mean area 0.394
  |y| 0.5-1.0: 8 jets above 10 GeV, mean area 0.484
  |y| 1.0-1.5: 10 jets above 10 GeV, mean area 0.468
  |y| 1.5-2.0: 13 jets above 10 GeV, mean area 0.433
  |y| 2.0-2.5: 11 jets above 10 GeV, mean area 0.451
  |y| 2.5-3.0: 11 jets above 10 GeV, mean area 0.476
  |y| 3.0-3.5: 12 jets above 10 GeV, mean area 0.422
  |y| 3.5-4.0: 12 jets above 10 GeV, mean area 0.456
  |y| 4.0-4.5: 11 jets above 10 GeV, mean area 0.457
  |y| 4.5-5.0: 15 jets above 10 GeV, mean area 0.372
```

Script E, the $\rho$ products that the jet collections declare (yellow box 1 of step 2; new for V2):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# step 2, yellow: the rho of every jet collection is declared (a branch exists) but not written
import sys, ROOT
sys.path.insert(0, 'common')
import recoCommon as rc
from DataFormats.FWLite import Handle
reco = sys.argv[1]
tf = ROOT.TFile.Open(reco); t = tf.Get('Events')
labs = sorted(set((b.GetName().split('_')[1], b.GetName().split('_')[3].rstrip('.')) for b in t.GetListOfBranches()
                  if b.GetName().startswith('double_') and b.GetName().split('_')[2] == 'rho'))
ev = rc.Event(reco)
for lab, proc in labs:
    h = Handle('double'); ev.ev.getByLabel((lab, 'rho', proc), h)
    print('%-28s %-5s rho product %s' % (lab, proc, ('%.3f' % h.product()[0]) if h.isValid() else 'not written'))
EOF
```

prints

```
ak4CaloJets                  RECO  rho product not written
ak4GenJets                   DIGI  rho product not written
ak4GenJetsNoNu               DIGI  rho product not written
ak4PFJets                    RECO  rho product not written
ak4PFJetsCHS                 RECO  rho product not written
ak4PFJetsPuppi               RECO  rho product not written
ak4TrackJets                 RECO  rho product not written
ak8GenJets                   DIGI  rho product not written
ak8GenJetsNoNu               DIGI  rho product not written
ak8PFJetsPuppi               RECO  rho product not written
ak8PFJetsPuppiSoftDrop       RECO  rho product not written
hltAK4CaloJets               HLT   rho product not written
hltAK4PFJets                 HLT   rho product not written
hltAK4PFJetsForTaus          HLT   rho product not written
hltScoutingPFPacker          HLT   rho product 31.711
```

(14 jet collections; `hltScoutingPFPacker` is the scouting packer of the HLT, not a jet producer.)

Script F2, `fixedGridRhoAll` redone as `FixedGridEnergyDensity.cc` computes it (yellow box 2 of step 2; new for V2):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# step 2, yellow: fixedGridRhoAll redone as FixedGridEnergyDensity.cc computes it (18 x 10 cells in eta, phi)
import sys, math
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event(sys.argv[1])
pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
cand = [(p.pt(), p.eta(), p.phi()) for p in pf]
etab = [-5.1 + 0.6 * i for i in range(18)]
phib = [-math.pi + (2 * i + 1) * 2 * math.pi / 20. for i in range(10)]
de, dp = 0.6, 2 * math.pi / 10
def dphi(a, b):
    d = a - b
    while d > math.pi: d -= 2 * math.pi
    while d <= -math.pi: d += 2 * math.pi
    return d
sums = sorted(sum(pt for pt, eta, phi in cand if abs(e - eta) <= de / 2 and abs(dphi(p, phi)) <= dp / 2) for e in etab for p in phib)
n = len(sums)
med = (sums[n // 2] + sums[(n - 2) // 2]) / 2.
v = ev.get('double', 'fixedGridRhoAll')
print('%d cells of %.2f x %.4f (area %.4f); median sum pT %.3f GeV -> %.3f per unit area (file %.3f)' % (n, de, dp, de * dp, med, med / (de * dp), v[0] if hasattr(v, '__getitem__') else v))
EOF
```

prints

```
180 cells of 0.60 x 0.6283 (area 0.3770); median sum pT 14.202 GeV -> 37.673 per unit area (file 37.673)
```

Script G, who reads which $\rho$ in the 2025 PAT job of chapter 24 (yellow box 2 of step 2; new for V2):

```
python3 - 24_JEC/step8_MINIAOD_24_JEC_cfg.py <<'EOF'
# step 2, yellow: who reads which rho in the 2025 PAT job of chapter 24 (scheduled modules, outputs excluded)
import sys, re, importlib.util
arg = sys.argv[1]; sys.argv = [arg]
spec = importlib.util.spec_from_file_location('cfg', arg); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
P = mod.process
S = set()
for p in list(P.paths_().values()) + list(P.endpaths_().values()):
    S |= set(p.moduleNames())
if P.schedule_() is not None:
    for t in getattr(P.schedule_(), '_tasks', []):
        S |= set(t.moduleNames())
S = sorted(n for n in S if hasattr(P, n) and hasattr(getattr(P, n), 'type_') and 'Output' not in str(getattr(P, n).type_())
           and n != 'logErrorHarvester')
print('%d scheduled modules' % len(S))
for r in ('fixedGridRhoAll', 'fixedGridRhoFastjetAll', 'fixedGridRhoFastjetAllCalo', 'fixedGridRhoFastjetCentralNeutral'):
    u = [n for n in S if n != r and re.search(r"['\"]%s['\"]" % r, getattr(P, n).dumpPython())]
    print('%s: %d readers%s' % (r, len(u), (': ' + ', '.join(u)) if len(u) < 14 else
          ' (egamma IDs: %s; jet corrections: %d)' % ([n for n in u if n.startswith('egm')], sum(1 for n in u if 'Corr' in n or 'L1Fastjet' in n))))
EOF
```

prints

```
912 scheduled modules
fixedGridRhoAll: 11 readers: boostedDeepTau20161718v2p0BoostedForMini, deepTau2018v2p5ForMini, patCHSMet, patCaloMet, patMETs, patMETsNoHF, patMETsPuppi, patPFMet, patPFMetNoHF, patPFMetPuppi, patTrkMet
fixedGridRhoFastjetAll: 39 readers (egamma IDs: ['egmGsfElectronIDs', 'egmPhotonIDs']; jet corrections: 19)
fixedGridRhoFastjetAllCalo: 1 readers: ak4CaloL1FastjetCorrector
fixedGridRhoFastjetCentralNeutral: 2 readers: patDisplacedMuons, patMuons
```

## Step 3: the other jets of the RECO job

```mermaid
flowchart LR
  rh["ecalRecHit EB/EE, hbhereco, hfreco<br/>(chapter 15)"] --> tw["towerMaker<br/>CaloTowersCreator (UseHO False)<br/>RecoLocalCalo/CaloTowersCreator"]
  map["CaloTowerConstituentsMapBuilder (ES)<br/>Geometry/CaloEventSetup"] --> tw
  tw --> cj["ak4CaloJets<br/>FastjetJetProducer (CaloJet)<br/>RecoJets/JetProducers"]
  gt["generalTracks"] --> tsel["trackWithVertexRefSelector<br/>TrackWithVertexRefSelector<br/>CommonTools/RecoAlgos"] --> tref["trackRefsForJets<br/>ChargedRefCandidateProducer"] --> tj["ak4TrackJets<br/>FastjetJetProducer (TrackJet)"]
  pv["offlinePrimaryVertices"] --> tj
  pf["particleFlow + puppi"] --> a8["ak8PFJetsPuppi<br/>FastjetJetProducer"] --> a8c["ak8PFJetsPuppiConstituents<br/>PFJetConstituentSelector"] --> sd["ak8PFJetsPuppiSoftDrop<br/>FastjetJetProducer (useSoftDrop)"]
  a8 --> sdm["ak8PFJetsPuppiSoftDropMass<br/>RecoJetDeltaRValueMapProducer<br/>CommonTools/RecoAlgos"]
  sd --> sdm
```

### The commands

None of its own. The parameters: `params_23_RecoJet.txt` (`-- towerMaker`, `-- ak4CaloJets`, `-- ak4TrackJets`, `--
ak8PFJetsPuppi`, `-- ak8PFJetsPuppiSoftDrop`) and `params_extra` below for the track selection. The files:

- Towers: `R/python/CaloTowerSchemeB_cfi.py` lines 5-7 (`towerMaker = calotowermaker.clone(UseHO = False)`);
  `RecoLocalCalo/CaloTowersCreator/python/calotowermaker_cfi.py` lines 5 (`EBSumThreshold 0.2`), 13 (`EESumThreshold
  0.45`), 27 (`HF1Threshold 0.5`), 50 (`EBThreshold 0.07`), 52 (`EEThreshold 0.3`), 67 (`HF2Threshold 0.85`), 178-180
  (`run3_HB`: HB 0.1, 0.2, 0.3), 184-186 (`hcalPfCutsFromDB`: `usePFThresholdsFromDB = True`);
  `RecoLocalCalo/CaloTowersCreator/src/CaloTowersCreationAlgo.cc` lines 1286-1292 (HB: the python thresholds if
  `hcalCuts == nullptr`, else `HcalPFCut::noiseThreshold()`), 1300-1319 (the same for HE). The effective values:
  `params_23_RecoJet.txt` (`usePFThresholdsFromDB = cms.bool(True)`, `UseHO = cms.bool(False)`). The payload
  `HcalPFCuts_2025_mc` and its values: chapter 14 (`tab:14_towercuts`) and chapter 19.
- Calo jets: `R/python/ak4CaloJets_cfi.py` lines 6-12; `R/python/CaloJetParameters_cfi.py` lines 4 (`src towerMaker`), 8
  (`jetPtMin 10.0`), 10 (`inputEtMin 0.3`), 14 (`doPVCorrection True`); `R/python/caloJetsForTrk_cff.py` lines 6-14
  (`caloTowerForTrk`, `ak4CaloJetsForTrk`), 30-31 (`run3_HB`: `hbheInput = "hbhereco"`).
- Track jets: `R/plugins/FastjetJetProducer.cc` lines 61-66 (the parameters), 255-274 (the loop over the tracks of a vertex), 213-215 (the outer loop over the good
  vertices: not fake, `ndof >= MinVtxNdof`, `|z| <= MaxVtxZ`), 257-262 (`DzTrVtxMax`, `DxyTrVtxMax`), 264 (comment "now
  loop over the good vertices a second time"), 265-266 (the inner loop over `itVtx2`), 267 (`if (itVtx->isFake() ||
  itVtx->ndof() < minVtxNdof_ || fabs(itVtx->z()) > maxVtxZ_)`: the outer vertex), 270-273 (a nearer vertex claims
  the track); `CommonTools/RecoAlgos/src/TrackWithVertexSelector.cc` lines 49-60 (`testTrack`), 116-121 (`nVertices_
  == 0`: no vertex test).
- AK8 and soft drop: `R/python/ak8PFJets_cfi.py` lines 10-12 (`rParam 0.8`, `jetPtMin 50.0`), 18-22 (`ak8PFJetsPuppi`),
  55-57 (`ak8PFJetsPuppiConstituents`, `cut = "pt > 100.0 && abs(rapidity()) < 2.4"`), 97-107 (`ak8PFJetsCHSSoftDrop`:
  `zcut 0.1` line 100, `beta 0.0` line 101, `R0 0.8` line 102, `jetPtMin 100.0` line 106), 119-123
  (`ak8PFJetsPuppiSoftDrop`, a clone with the PUPPI weights); `R/python/ak8PFJetsPuppi_groomingValueMaps_cfi.py` lines
  6-11 (`src ak8PFJetsPuppi`, `matched ak8PFJetsPuppiSoftDrop`, `distMax 0.8`, `value 'mass'`);
  `CommonTools/RecoAlgos/plugins/JetDeltaRValueMapProducer.cc` line 82 (`ValueVector values(h_jets1->size(), -99999)`),
  113-122 (a value only for a match within `distMax`).

The effective parameters of the track selection, not in `params_23_RecoJet.txt`:

    python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py trackWithVertexRefSelector trackRefsForJets

gives `quality 'highPurity'`, `ptMin 0.3`, `ptMax 500`, `ptErrorCut 0.2`, `etaMax 5`, `nVertices 0`, `useVtx True`,
`zetaVtx 1`, `rhoVtx 0.2`; `trackRefsForJets`: `ChargedRefCandidateProducer`, `particleType 'pi+'`. With `nVertices 0`
the `zetaVtx` and `rhoVtx` of the selector are not used (`TrackWithVertexSelector.cc`, lines 116-121); the vertex
windows that act are `DzTrVtxMax 1` and `DxyTrVtxMax 0.2` of `ak4TrackJets` (`params_23_RecoJet.txt`, with `MaxVtxZ
15`, `MinVtxNdof 5`, `UseOnlyOnePV False`, `UseOnlyVertexTracks False`, `jetPtMin 3`, `srcPVs offlinePrimaryVertices`).

### Our analysis code

`recoJets_23_RecoJet.py`, section 3: the towers (`towerMaker`, `emEt`, `hadEt`), the calo jets and the towers of the
$b$ and $\bar b$ calo jets (`getCaloConstituents()`) by $|\eta|$ (1.479, 3.0); the track jets near our jets with their
vertex (`primaryVertex()`) and tracks; the AK8 PUPPI jets, the soft-drop jets and mass; the HLT PF jets of chapter 14.
Script B (step 1) lists the readers of `ak4CaloJets`.

Script H, the track jets redone with the vertex test as coded and as commented (yellow box 1 of step 3; new for V2):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# step 3, yellow: ak4TrackJets redone as FastjetJetProducer.cc does it (lines 213-274), and with the test of line 267 on
# the inner vertex as its comment says
import sys
from collections import Counter
sys.path.insert(0, 'common')
import recoCommon as rc
import ROOT
ev = rc.Event(sys.argv[1])
tj = ev.get('vector<reco::TrackJet>', 'ak4TrackJets')
gt = ev.get('vector<reco::Track>', 'generalTracks')
vx = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
HP = ROOT.reco.TrackBase.qualityByName('highPurity')
def sel(t):  # trackWithVertexRefSelector: TrackWithVertexSelector::testTrack (nVertices 0: no vertex test)
    return (t.ptError() / t.pt() * max(1., t.normalizedChi2()) <= 0.2 and t.quality(HP) and 0.3 <= t.pt() <= 500.
            and abs(t.eta()) <= 5.)
inp = [i for i in range(gt.size()) if sel(gt[i])]
good = lambda v: not (v.isFake() or v.ndof() < 5 or abs(v.z()) > 15.)
print('selected tracks %d; vertices %d, good %d; not good: %s' % (len(inp), vx.size(), sum(1 for v in vx if good(v)),
      ['%d (ndof %.1f, z %.2f)' % (k, v.ndof(), v.z()) for k, v in enumerate(vx) if not good(v)]))
def assign(as_coded):
    left, out = list(inp), {}
    for k, v in enumerate(vx):
        if not good(v):
            continue
        keep = []
        for i in left:
            t = gt[i]
            dz, dxy = t.dz(v.position()), t.dxy(v.position())
            if abs(dz) > 1.0 or abs(dxy) > 0.2:
                keep.append(i); continue
            if any(k2 != k and (as_coded or good(v2)) and abs(t.dz(v2.position())) < abs(dz) for k2, v2 in enumerate(vx)):
                keep.append(i); continue
            out[i] = k
        left = keep
    return out
coded, meant = assign(True), assign(False)
lost = sorted(set(meant) - set(coded), key=lambda i: -gt[i].pt())
print('tracks given a vertex: as coded %d, as commented %d; lost %d, sum pT %.2f GeV, largest %.2f' %
      (len(coded), len(meant), len(lost), sum(gt[i].pt() for i in lost), gt[lost[0]].pt()))
nearest = lambda i: min(range(vx.size()), key=lambda k: abs(gt[i].dz(vx[k].position())))
print('the vertices that take them:', dict(Counter(nearest(i) for i in lost)))
ok = sum(1 for j in tj for k in range(j.numberOfTracks()) if coded.get(j.track(k).key()) == j.primaryVertex().key())
print('the %d track jets of the file: %d constituents, %d at the vertex of the code as it is' %
      (tj.size(), sum(j.numberOfTracks() for j in tj), ok))
jb = rc.signal_jets(ev)['b']
print('lost tracks within 0.4 of the b jet: %d' % sum(1 for i in lost if rc.dr(gt[i].eta(), gt[i].phi(), jb.eta(), jb.phi()) < 0.4))
EOF
```

prints

```
selected tracks 1388; vertices 50, good 47; not good: ['36 (ndof 2.6, z 7.27)', '47 (ndof 2.7, z -2.73)', '48 (ndof 4.4, z 1.04)']
tracks given a vertex: as coded 1196, as commented 1216; lost 20, sum pT 12.24 GeV, largest 1.06
the vertices that take them: {36: 10, 47: 5, 48: 5}
the 50 track jets of the file: 156 constituents, 156 at the vertex of the code as it is
lost tracks within 0.4 of the b jet: 0
```

The reproduction checks the order of the loops too: the outer loop takes the vertices in the order of the collection
and removes the tracks it assigns (`allInputs.erase(itIn)`, line 281). `j.track(k)` is a `Ptr` into `generalTracks`, so its key is
the index of the track in `generalTracks`, as in the reproduction.

## Step 4: our two jets and their generator jets

```mermaid
flowchart LR
  gen["ak4GenJets, ak4GenJetsNoNu<br/>vector&lt;reco::GenJet&gt; (chapter 07, process DIGI)"] --> m["matching within Delta R 0.4<br/>recoJets_23_RecoJet.py (signal_jets, recoCommon.py)"]
  j["ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi, ak4CaloJets<br/>hltAK4PFJets (chapter 14)"] --> m
  m --> r["raw response pT / pT(ak4GenJetsNoNu)"]
  j --> f["energy fractions, multiplicities<br/>reco::PFJet::Specific (JetSpecific.cc)"]
  r --> next["chapter 24 (JEC)"]
  f --> next
```

### The commands

None of its own. The fractions: `R/src/JetSpecific.cc` lines 250 (the weight of a constituent), 254-306 (the switch on
the PF type: 211, 130, 22, 11, 13, 1 `h_HF` at 288-293, 2 `egamma_HF` at 295-300; other types ignored, 302-305), 313-333
(stored; 321-333 the multiplicities rounded with `std::round`). The NanoAOD variables:
`PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` lines 106-107 (multiplicities), 109-115 (`chHEF`, `neHEF`, `chEmEF`,
`neEmEF`, `hfHEF`, `hfEmEF`, `muEF`); no `jetId`. The jet-ID code:
`PhysicsTools/SelectorUtils/interface/PFJetIDSelectionFunctor.h` lines 30-46 (the versions), 336-338 (the total energy
of a PF jet: charged + neutral hadrons + photons + electrons + muons + `HFEMEnergy`), 340-344 (the fractions), 598-651
(the cuts of the Run-3 CHS versions).

### Our analysis code

`recoJets_23_RecoJet.py`, section 4: the jets matched within $\Delta R=0.4$ to the generator jets of the $b$ and
$\bar b$, the ratio to `ak4GenJetsNoNu`; the energy fractions and multiplicities of the PF jets
(`PFJet::*EnergyFraction`); the jets above 20 and 30 GeV with no generator jet within 0.4 (`ak4GenJets`, all of the
signal).

Script I, the seven fractions of our PF jets and their sum (yellow box of step 4; new for V2):

```
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
# step 4, yellow: the seven energy fractions of our PF jets (those NanoAOD stores) and their sum
import sys
sys.path.insert(0, 'common')
import recoCommon as rc
ev = rc.Event(sys.argv[1])
gen = rc.signal_jets(ev)
js = ev.get('vector<reco::PFJet>', 'ak4PFJets')
for name in ('b', 'bbar'):
    g = gen[name]; j = min(js, key=lambda x: rc.dr(x.eta(), x.phi(), g.eta(), g.phi()))
    f = [('chHEF', j.chargedHadronEnergyFraction()), ('neHEF', j.neutralHadronEnergyFraction()),
         ('chEmEF', j.chargedEmEnergyFraction()), ('neEmEF', j.neutralEmEnergyFraction()), ('muEF', j.muonEnergyFraction()),
         ('hfHEF', j.HFHadronEnergyFraction()), ('hfEmEF', j.HFEMEnergyFraction())]
    print('%-4s PF jet %.2f GeV: %s; sum %.3f' % (name, j.pt(), ', '.join('%s %.3f' % x for x in f), sum(v for _, v in f)))
EOF
```

prints

```
b    PF jet 85.63 GeV: chHEF 0.591, neHEF 0.000, chEmEF 0.143, neEmEF 0.266, muEF 0.000, hfHEF 0.000, hfEmEF 0.000; sum 1.000
bbar PF jet 146.56 GeV: chHEF 0.000, neHEF 0.994, chEmEF 0.000, neEmEF 0.006, muEF 0.000, hfHEF 0.994, hfEmEF 0.006; sum 2.000
```

## The output file

The chapter reads the RECO file of chapter 15 (56.6 MB, one event) and writes `out/jets_23_RecoJet.root` (2.0 MB, one
event: the size is the metadata of the file, not the products). The products read, and those the small job adds
(process `JET23`), with their compressed size in the file:

| product | type | kB | step |
|---|---|---|---|
| `particleFlow::RECO` | `vector<reco::PFCandidate>` | 109.4 | 1, 2 |
| `particleFlowPtrs::RECO` | `vector<edm::FwdPtr<reco::PFCandidate>>` | 5.6 | 1 (no `pfNoPileUpJME` in the file) |
| `puppi::RECO` | `ValueMap<float>` | 0.6 | 1 |
| `ak4PFJets::RECO`, `ak4PFJetsCHS::RECO`, `ak4PFJetsPuppi::RECO` | `vector<reco::PFJet>` | 12.1, 8.9, 1.0 | 1, 2, 4 |
| `fixedGridRhoFastjetAll::RECO`, `fixedGridRhoAll::RECO` and the six siblings | `double` | 0.2 each | 2 |
| `ak4PFJets:rho::RECO` ... (14 jet collections, with `sigma`, `rhos`, `sigmas`) | `double`, `vector<double>` | 0.2-0.3 each, empty | 2 (yellow) |
| `towerMaker::RECO` | `SortedCollection<CaloTower>` | 71.2 | 2, 3 |
| `ak4CaloJets::RECO` | `vector<reco::CaloJet>` | 6.7 | 3, 4 |
| `ak4TrackJets::RECO` | `vector<reco::TrackJet>` | 1.9 | 3 |
| `ak8PFJetsPuppi::RECO` | `vector<reco::PFJet>` | 0.5 | 3 |
| `ak8PFJetsPuppiSoftDrop::RECO`, `:SubJets` | `vector<reco::BasicJet>`, `vector<reco::PFJet>` | 0.3, 0.3 | 3 |
| `ak8PFJetsPuppiSoftDropMass::RECO` | `ValueMap<float>` | 0.3 | 3 |
| `hltAK4PFJets::HLT` | `vector<reco::PFJet>` | 11.5 | 4 |
| `ak4GenJets::DIGI`, `ak4GenJetsNoNu::DIGI` | `vector<reco::GenJet>` | 2.0, 2.0 | 4 |
| `ak4PFJets23::JET23`, `ak4PFJetsCHS23::JET23`, `ak4PFJetsPuppi23::JET23` | `vector<reco::PFJet>` (217, 205, 51) | 19.2, 17.0, 7.7 | 1, 2 (new) |
| `ak4CaloJets23::JET23` | `vector<reco::CaloJet>` (210) | 17.5 | 3 (new) |
| `pfNoPileUpJME23::JET23` | `vector<edm::FwdPtr<reco::PFCandidate>>` (1720) | 4.4 | 1 (new) |

The small job also writes the empty `rho`, `sigma`, `rhos`, `sigmas` of its four jet collections (0.2 kB each). The
sizes of the table:

```
for f in "23_RecoJet/out/jets_23_RecoJet.root" "15_CaloHit/out/step7_RECO_15_CaloHit.root particleFlow,puppi,pfNoPileUpJME,particleFlowPtrs,towerMaker,ak4PFJets,ak4PFJetsCHS,ak4PFJetsPuppi,ak8PFJetsPuppi,ak8PFJetsPuppiSoftDrop,ak8PFJetsPuppiSoftDropMass,ak4CaloJets,ak4TrackJets,fixedGridRhoFastjetAll,fixedGridRhoAll,ak4GenJets,ak4GenJetsNoNu,hltAK4PFJets"; do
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

prints (shortened: of the `rho`, `sigma`, `rhos`, `sigmas` products of the jet collections, 0.2-0.3 kB each, one line
per file is kept, and the three value maps `particleFlow:electrons`, `:muons`, `:photons`, 0.3-0.4 kB, are left out)

```
ak4PFJets23:rho::JET23                           edm::Wrapper<double>                                            0.2 kB
pfNoPileUpJME23::JET23                           edm::Wrapper<vector<edm::FwdPtr<reco::PFCandidate> > >          4.4 kB
ak4CaloJets23::JET23                             edm::Wrapper<vector<reco::CaloJet> >                           17.5 kB
ak4PFJets23::JET23                               edm::Wrapper<vector<reco::PFJet> >                             19.2 kB
ak4PFJetsCHS23::JET23                            edm::Wrapper<vector<reco::PFJet> >                             17.0 kB
ak4PFJetsPuppi23::JET23                          edm::Wrapper<vector<reco::PFJet> >                              7.7 kB
ak4GenJets::DIGI                                 edm::Wrapper<vector<reco::GenJet> >                             2.0 kB
ak4GenJetsNoNu::DIGI                             edm::Wrapper<vector<reco::GenJet> >                             2.0 kB
hltAK4PFJets::HLT                                edm::Wrapper<vector<reco::PFJet> >                             11.5 kB
fixedGridRhoAll::RECO                            edm::Wrapper<double>                                            0.2 kB
fixedGridRhoFastjetAll::RECO                     edm::Wrapper<double>                                            0.2 kB
ak4PFJets:rho::RECO                              edm::Wrapper<double>                                            0.2 kB
towerMaker::RECO                                 edm::Wrapper<edm::SortedCollection<CaloTower,edm::StrictWeakOrdering<CaloTower> > >     71.2 kB
ak8PFJetsPuppiSoftDropMass::RECO                 edm::Wrapper<edm::ValueMap<float> >                             0.3 kB
puppi::RECO                                      edm::Wrapper<edm::ValueMap<float> >                             0.6 kB
particleFlowPtrs::RECO                           edm::Wrapper<vector<edm::FwdPtr<reco::PFCandidate> > >          5.6 kB
ak8PFJetsPuppiSoftDrop::RECO                     edm::Wrapper<vector<reco::BasicJet> >                           0.3 kB
ak4CaloJets::RECO                                edm::Wrapper<vector<reco::CaloJet> >                            6.7 kB
particleFlow::RECO                               edm::Wrapper<vector<reco::PFCandidate> >                      109.4 kB
ak4PFJets::RECO                                  edm::Wrapper<vector<reco::PFJet> >                             12.1 kB
ak4PFJetsCHS::RECO                               edm::Wrapper<vector<reco::PFJet> >                              8.9 kB
ak4PFJetsPuppi::RECO                             edm::Wrapper<vector<reco::PFJet> >                              1.0 kB
ak8PFJetsPuppi::RECO                             edm::Wrapper<vector<reco::PFJet> >                              0.5 kB
ak8PFJetsPuppiSoftDrop:SubJets::RECO             edm::Wrapper<vector<reco::PFJet> >                              0.3 kB
ak4TrackJets::RECO                               edm::Wrapper<vector<reco::TrackJet> >                           1.9 kB
```

`pfNoPileUpJME` is not in the RECO file (no line for it): this is why the small job makes the CHS candidates again.

## The numbers

Sources: `J` = `23_RecoJet/out/recojets_23_RecoJet.txt` (section and line), `L` = `23_RecoJet/out/ledger_23_RecoJet.txt`,
`P` = `23_RecoJet/out/params_23_RecoJet.txt`, `G` = `23_RecoJet/out/jet_23_RecoJet.log` (the `ptmin` and `response`
lines), the scripts A-I above, script F (the configuration comparison, under "How the red boxes were checked"), the
release (file and line) and FastJet 3.4.1 of the release.

The two files in full, as the run of 12 December 2026 wrote them:

```
== ledger_23_RecoJet: the particle-flow candidates -> AK4 jets, event 1:1:1

-- 1. Energy: the clustering keeps every particle (jetPtMin = 0, process JET23)
                   inputs    E [GeV] |   jets    E [GeV]   jets > 5
   ak4PFJets         2667    45764.4 |    217    45764.4        152
   ak4PFJetsCHS      1720    44092.9 |    205    44092.9        127
   ak4PFJetsPuppi     124     3655.0 |     51     3655.0         11

-- 2. Found: the two jets of the signal (raw pT [GeV]; ratio to ak4GenJetsNoNu)
   b    ak4GenJetsNoNu 79.82 | ak4PFJets 85.63 (1.073) | ak4PFJetsCHS 73.62 (0.922) | ak4PFJetsPuppi 69.65 (0.873) | ak4CaloJets 64.19 (0.804)
   bbar ak4GenJetsNoNu 115.94 | ak4PFJets 146.56 (1.264) | ak4PFJetsCHS 146.56 (1.264) | ak4PFJetsPuppi 124.47 (1.074) | ak4CaloJets 152.03 (1.311)
   jets above 30 GeV without a generator jet: ak4PFJets 5 of 10, ak4PFJetsCHS 2 of 6, ak4PFJetsPuppi 0 of 2, ak4CaloJets 4 of 7
## ledger rho=39.565 njets_pf=152 njets_chs=127 njets_puppi=11 b_pf=85.63 bbar_pf=146.56
```

```
== recoJets_23_RecoJet: the jets of the event 1:1:1, the mixed event
b    generator jet (ak4GenJets): pT 117.79 eta -1.589 phi -2.084, visible pT 80.34, 24 constituents
bbar generator jet (ak4GenJets): pT 115.94 eta -3.746 phi 1.008, visible pT 115.94, 18 constituents

-- 1. Step 1: anti-kT, R = 0.4 (FastjetJetProducer; jetPtMin = 0 in the job of the chapter)
   inputs: particleFlow 2667 candidates, E 45764.4 GeV, scalar sum pT 2893.4 GeV; with PUPPI weights > 0: 124, sum w E 3655.0 GeV
   ak4PFJets       jetPtMin 0:  217 jets, 2667 constituents (2667 distinct), sum of jet energies 45764.4 GeV; above 5 GeV 152, above 30 GeV 10
   ak4PFJetsCHS    jetPtMin 0:  205 jets, 1720 constituents (1720 distinct), sum of jet energies 44092.9 GeV; above 5 GeV 127, above 30 GeV  6
   ak4PFJetsPuppi  jetPtMin 0:   51 jets,  124 constituents (124 distinct), sum of jet energies 3655.0 GeV; above 5 GeV  11, above 30 GeV  2
   ak4PFJets23: the jets below 5 GeV: 65, sum pT 151.7 GeV; below 1 GeV: 13; jets of one constituent: 22
   the jets of the job above 5 GeV equal those of the RECO file: ak4PFJets True, ak4PFJetsCHS True, ak4PFJetsPuppi True
   ak4PFJets       152 jets above 5 GeV, 47 above 20 GeV, 10 above 30 GeV, 2 above 50 GeV
   ak4PFJetsCHS    127 jets above 5 GeV, 29 above 20 GeV,  6 above 30 GeV, 2 above 50 GeV
   ak4PFJetsPuppi   11 jets above 5 GeV,  3 above 20 GeV,  2 above 30 GeV, 2 above 50 GeV
   the ten leading ak4PFJets (pT, eta, phi, constituents, area; the nearest generator jet within Delta R 0.4):
     pT  146.56 eta -3.762 phi  1.000 n  17 area 0.499 | generator jet pT 115.94 (Delta R 0.018)
     pT   85.63 eta -1.586 phi -2.074 n  38 area 0.499 | generator jet pT 117.79 (Delta R 0.011)
     pT   48.80 eta  0.433 phi -2.822 n  42 area 0.509 | no generator jet
     pT   44.06 eta  1.260 phi  2.464 n  35 area 0.519 | generator jet pT 13.76 (Delta R 0.126)
     pT   40.95 eta -2.164 phi  1.095 n  39 area 0.568 | no generator jet
     pT   38.26 eta -3.569 phi -0.078 n  16 area 0.479 | generator jet pT 4.59 (Delta R 0.268)
     pT   37.46 eta  0.684 phi -0.364 n  34 area 0.559 | no generator jet
     pT   35.93 eta -2.307 phi -3.115 n  35 area 0.608 | generator jet pT 3.70 (Delta R 0.327)
     pT   32.21 eta -4.011 phi  2.452 n  15 area 0.499 | no generator jet
     pT   31.02 eta  1.106 phi -3.060 n  28 area 0.479 | no generator jet
   the b PF jet: 38 constituents, 1 of them beyond Delta R 0.4 from the axis (h pT 0.13 at 0.705); candidates within 0.4 of the axis 38, of them not in the jet 1 (h pT 1.48 at 0.397)
   the b PF jet as the sum of its constituents: pT 85.6254, E 218.3446, mass 14.9567; the jet: pT 85.6254, E 218.3446, mass 14.9567

-- 2. Step 2: jet areas and rho
   ak4PFJets       b    jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJets       bbar jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJetsCHS    b    jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJetsCHS    bbar jet: area 0.499 (pi R^2 = 0.503)
   ak4PFJetsPuppi  b    jet: area 0.509 (pi R^2 = 0.503)
   ak4PFJetsPuppi  bbar jet: area 0.509 (pi R^2 = 0.503)
   ak4PFJets23: mean area 0.288 over 217 jets; jets above 20 GeV: mean 0.484, min 0.319, max 0.608; total area of all jets 62.5 (the ghosts cover 2 x 5 x 2 pi = 62.8)
   fixedGridRhoFastjetAll                      39.565 GeV per unit area
   fixedGridRhoFastjetCentral                  39.886 GeV per unit area
   fixedGridRhoFastjetCentralChargedPileUp     30.436 GeV per unit area
   fixedGridRhoFastjetCentralNeutral            6.404 GeV per unit area
   fixedGridRhoFastjetAllCalo                  26.545 GeV per unit area
   fixedGridRhoFastjetCentralCalo              17.101 GeV per unit area
   fixedGridRhoFastjetAllTmp                   39.565 GeV per unit area
   fixedGridRhoAll                             37.673 GeV per unit area
   fixedGridRhoFastjetAll redone: 18 x 11 cells of 0.5556 x 0.5712 (area 0.3173), 0 empty: median 39.565 (the file 39.565)
   fixedGridRhoFastjetCentral redone: 9 x 11 cells of 0.5556 x 0.5712 (area 0.3173), 0 empty: median 39.886 (the file 39.886)
   fixedGridRhoFastjetAllCalo redone on the 1958 towers: 1 empty cells, median 26.545 (the file 26.545)
   ak4PFJets       b    jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 85.63)
   ak4PFJets       bbar jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 146.56)
   ak4PFJetsCHS    b    jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 73.62)
   ak4PFJetsCHS    bbar jet: rho x area = 39.565 x 0.499 = 19.73 GeV (the pT 146.56)
   ak4PFJetsPuppi  b    jet: rho x area = 39.565 x 0.509 = 20.12 GeV (the pT 69.65)
   ak4PFJetsPuppi  bbar jet: rho x area = 39.565 x 0.509 = 20.12 GeV (the pT 124.47)

-- 3. Step 3: the other jets of the RECO job
   towerMaker: 1958 towers, sum ET 2194.9 GeV (EM 691.2, hadronic 1503.7, HO 0.0 in their ET); towers above 0.3 GeV (inputEtMin) 1665
   ak4CaloJets: 81 jets above 10 GeV (jetPtMin), 7 above 30 GeV; with jetPtMin 0: 210 jets of 1665 towers
   b    calo jet: pT 64.19 eta -1.581, 30 towers (sum ET 65.18), EM fraction 0.537, area 0.499; towers at |eta| < 1.479: 9, ET 7.75 GeV; at 1.479-3.0: 21, ET 57.42; beyond 3.0: 0, ET 0.00
   bbar calo jet: pT 152.03 eta -3.721, 16 towers (sum ET 153.56), EM fraction 0.293, area 0.519; towers at |eta| < 1.479: 0, ET 0.00 GeV; at 1.479-3.0: 0, ET 0.00; beyond 3.0: 16, ET 153.56
   ak4TrackJets: 50 jets above 3 GeV (jetPtMin; high-purity tracks of trackRefsForJets, clustered vertex by vertex, each track with the vertex nearest in dz within 1 cm in z and 0.2 cm transverse)
   b    jet: track jet of vertex 0, pT 37.62 eta -1.572, 6 tracks of pT 13.21, 11.34, 6.96, 3.64, 2.09, 0.47
   b    jet: track jet of vertex 4, pT 11.05 eta -1.532, 1 tracks of pT 11.05
   bbar jet: no track jet within 0.4 (beyond the tracker)
   ak8PFJetsPuppi: 2 jets above 50 GeV; ak8PFJetsPuppiSoftDrop: 0 jets (soft drop only above 100 GeV and |y| < 2.4)
     pT 124.47 eta -3.753 mass 15.10, 5 constituents, area 2.005; soft-drop mass -99999
     pT 87.81 eta -1.642 mass 22.87, 28 constituents, area 2.035; soft-drop mass -99999
   hltAK4PFJets (chapter 14) b    jet: pT 79.52 eta -1.569, 22 constituents
   hltAK4PFJets (chapter 14) bbar jet: pT 146.52 eta -3.762, 17 constituents

-- 4. Step 4: our two jets and their generator jets (raw jets: no correction yet)
   b    jet: ak4GenJets pT 117.79 (visible 80.34), ak4GenJetsNoNu pT 79.82
     ak4PFJets       pT   85.63 eta  -1.586, Delta R to the generator jet 0.011; pT / ak4GenJetsNoNu 1.073
     ak4PFJetsCHS    pT   73.62 eta  -1.575, Delta R to the generator jet 0.016; pT / ak4GenJetsNoNu 0.922
     ak4PFJetsPuppi  pT   69.65 eta  -1.575, Delta R to the generator jet 0.014; pT / ak4GenJetsNoNu 0.873
     ak4CaloJets     pT   64.19 eta  -1.581, Delta R to the generator jet 0.019; pT / ak4GenJetsNoNu 0.804
   bbar jet: ak4GenJets pT 115.94 (visible 115.94), ak4GenJetsNoNu pT 115.94
     ak4PFJets       pT  146.56 eta  -3.762, Delta R to the generator jet 0.018; pT / ak4GenJetsNoNu 1.264
     ak4PFJetsCHS    pT  146.56 eta  -3.762, Delta R to the generator jet 0.018; pT / ak4GenJetsNoNu 1.264
     ak4PFJetsPuppi  pT  124.47 eta  -3.753, Delta R to the generator jet 0.007; pT / ak4GenJetsNoNu 1.074
     ak4CaloJets     pT  152.03 eta  -3.721, Delta R to the generator jet 0.026; pT / ak4GenJetsNoNu 1.311
   the composition of the PF jets (energy fractions; PFJet::*EnergyFraction; multiplicities):
     ak4PFJets       b    charged had. 0.591, neutral had. 0.000 (HF had. 0.000), photons 0.266, electrons 0.143, muons 0.000, HF EM 0.000 | charged EM 0.143, neutral EM 0.266 | charged multiplicity 26, neutral 12
     ak4PFJets       bbar charged had. 0.000, neutral had. 0.994 (HF had. 0.994), photons 0.000, electrons 0.000, muons 0.000, HF EM 0.006 | charged EM 0.000, neutral EM 0.006 | charged multiplicity 0, neutral 17
     ak4PFJetsCHS    b    charged had. 0.519, neutral had. 0.000 (HF had. 0.000), photons 0.313, electrons 0.168, muons 0.000, HF EM 0.000 | charged EM 0.168, neutral EM 0.313 | charged multiplicity 10, neutral 12
     ak4PFJetsCHS    bbar charged had. 0.000, neutral had. 0.994 (HF had. 0.994), photons 0.000, electrons 0.000, muons 0.000, HF EM 0.006 | charged EM 0.000, neutral EM 0.006 | charged multiplicity 0, neutral 17
     ak4PFJetsPuppi  b    charged had. 0.530, neutral had. 0.000 (HF had. 0.000), photons 0.292, electrons 0.178, muons 0.000, HF EM 0.000 | charged EM 0.178, neutral EM 0.292 | charged multiplicity 7, neutral 7
     ak4PFJetsPuppi  bbar charged had. 0.000, neutral had. 1.000 (HF had. 1.000), photons 0.000, electrons 0.000, muons 0.000, HF EM 0.000 | charged EM 0.000, neutral EM 0.000 | charged multiplicity 0, neutral 5
   the jets with no generator jet within Delta R 0.4 (ak4GenJets, all of the signal):
     ak4PFJets       above 20 GeV:  47 jets,  36 without a generator jet
     ak4PFJets       above 30 GeV:  10 jets,   5 without a generator jet
     ak4PFJetsCHS    above 20 GeV:  29 jets,  21 without a generator jet
     ak4PFJetsCHS    above 30 GeV:   6 jets,   2 without a generator jet
     ak4PFJetsPuppi  above 20 GeV:   3 jets,   0 without a generator jet
     ak4PFJetsPuppi  above 30 GeV:   2 jets,   0 without a generator jet
     ak4CaloJets     above 20 GeV:  28 jets,  21 without a generator jet
     ak4CaloJets     above 30 GeV:   7 jets,   4 without a generator jet
   ak4GenJets: 27 jets, above 20 GeV 2, above 30 GeV 2
```

`G`:

```
ptmin page: PF 217/152/115/10, CHS 205/127/78/6, PUPPI 51/11/4/2, calorimeter 210/117/81/7
response page: b ak4CaloJets 0.804, b ak4PFJets 1.073, b ak4PFJetsCHS 0.922, b ak4PFJetsPuppi 0.873, b hltAK4PFJets 0.996, bbar ak4CaloJets 1.311, bbar ak4PFJets 1.264, bbar ak4PFJetsCHS 1.264, bbar ak4PFJetsPuppi 1.074, bbar hltAK4PFJets 1.264
```

### What this chapter is about, From the previous chapter

- 2667 candidates, 1720 CHS, 124 PUPPI with w > 0: `J` 1 (inputs), `L` 1.
- The event: 995 collisions of crossings -12 to +3, 64 in time: `chapter_08_PU.md` and `chapter_11_DIGI.md` (as in
  chapters 15-22).
- b jet eta -1.59 (-1.589), 117.79 with the neutrino, 79.82 without (`ak4GenJetsNoNu`); bbar eta -3.75 (-3.746),
  115.94: `J` header and section 4. The b jet has 80.34 GeV of visible particles in `ak4GenJets` (`J` header): the
  difference to 79.82 is an edge pion of 0.5 GeV that `ak4GenJetsNoNu` gives to a neighbour, explained in chapter 15
  (`chapter_15_CaloHit.tex`, lines 66-67) and chapter 07. The .tex quotes 79.82 (the reference of the response).
- RECO file content, no `pfNoPileUpJME`: "The output file" above. The small job equal to the RECO jets above the
  thresholds: `J` 1 ("... True, True, True").
- HLT PF jets 79.52 (22 constituents) and 146.52 (17): `J` 3 (last two lines).

### Step 1: anti-kT jets of the particle-flow candidates

- Parameters and lines: "The commands" of step 1 (each line read with `sed -n` in CMSSW_15_0_5).
- Readers of `ak4PFJets` (taus, `hcalnoise`), `ak4PFJetsCHS` (b-tag infos), none of `ak4PFJetsPuppi` in RECO: script B.
- 217 / 205 / 51 jets, 2667 / 1720 / 124 constituents, 45764.4 / 44092.9 / 3655.0 GeV, > 5 GeV 152 / 127 / 11, > 30 GeV
  10 / 6 / 2: `J` 1 and `L` 1 (table `tab:23_energy`).
- 65 below 5 GeV, 151.7 GeV, 13 below 1 GeV, 22 single-constituent: `J` 1.
- The ten leading PF jets, 146.56 (17), 85.63 (38), five without a generator jet, three with 13.76, 4.59, 3.70: `J` 1.
- The b jet: 37 of 38 within 0.4, h 0.13 at 0.705, h 1.48 at 0.397; 85.6254, 218.3446, 14.9567: `J` 1 (last two lines).
- PUPPI weights: 2543 / 98 / 26; b: 24 at 0, 14 from 0.9995 to 1, weighted sum 69.65 = PUPPI jet (14 constituents); bbar:
  12 at 0, 5 at 1 (all HF hadrons: `J` 4, PUPPI bbar 5 neutral, HF had. 1.000), 124.47: script A.
- Figures: `fig:23_bjet` = `jet_23_RecoJet_bjet_run1_event1.png`; `fig:23_ptmin` = `jet_23_RecoJet.pdf` page 2 (`G`
  ptmin line).

### Step 1, red: Phase-2 clusters its jets with the producers of 2025 (release CMSSW_15_0_5)

- The same `dumpPython()` for `ak4PFJets`, `ak4PFJetsCHS`, `ak4PFJetsPuppi`, `ak8PFJetsPuppi`, `ak8PFJetsPuppiSoftDrop`,
  `ak4CaloJets`, `ak4CaloJetsForTrk`, `ak4TrackJets`: script F (md5 equal). `ak4PFJets_cfi.py` lines 38-41,
  `ak8PFJets_cfi.py` lines 28-30: `pp_on_AA` only.
- No FastjetJetProducer reads anything but `particleFlow`, `pfNoPileUpJME`, the towers, the tracks or the AK8
  constituents: script F ("inputs of the scheduled FastjetJetProducer").
- `pfTICL` merged into `particleFlow`: `RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py` lines 46-56
  (`particleFlowTmpBarrel = particleFlowTmp.clone()`, `_phase2_hgcal_particleFlowTmp = PFCandidateListMerger` of
  `particleFlowTmpBarrel` and `pfTICL`, `phase2_hgcal.toReplaceWith(particleFlowTmp, ...)`); script F (`particleFlowTmp
  PFCandidateListMerger` in Phase-2). Chapter 19 cited at chapter level.
- Only `puppi` differs between the candidates and the jets: script F (`puppi` md5 0ba0f6190c / 66a7736cc3;
  `pfPileUpJME`, `pfNoPileUpJME` equal). What differs in `puppi` is chapter 22's subject (reported, not described here).
- `jetPtMin 5.0`: `PFJetParameters_cfi.py` line 7; 152 and 127: `J` 1.

### Step 2: jet areas and the pileup density rho

- Parameters and lines: "The commands" of step 2. 6300 ghosts of 0.00997 up to y = 5, 62.8 units: script C0 (FastJet
  3.4.1 of the release). The grid: script C (18 x 11, 0.5556 x 0.5712, 0.31733).
- Areas 0.499 / 0.509, pi R^2 0.503; mean 0.288; above 20 GeV 0.484 (0.319-0.608); 62.5 of 62.8: `J` 2.
- 14 PUPPI constituents of the b jet: script A.
- 36 candidates, 71.46 GeV (71.5 in the .tex) beyond |y| = 5; the 18 PF jets above 5 GeV at |y| > 4.6 with areas 0.509 to 0.030 (5.1 GeV at
  y 5.07): script D. HF edge 5.191: `Geometry/HcalTowerAlgo/src/HcalHardcodeGeometryData.h` line 13.
- Worked example: 2631 = 2667 - 36 candidates, 2821.9 GeV, no empty cell, 423.9 (bbar cell), 252.1 (b cell), 9 cells
  above 2 rho, 39.516 / 39.614, 39.565, FastJet 39.565: script C. The interpolation point N/2 - 0.5 = 98.5 (counted from 0, between the 99th and the 100th value):
  `recoJets_23_RecoJet.py` `grid_rho` (as FastJet's `_percentile`, `BackgroundEstimatorBase.hh` lines 353-364, whose
  source is not shipped; the equality with FastJet itself in script C is the check).
- Central 39.886 (99 cells), towers 26.545 (1 empty cell), 30.436, 6.404, 17.101, AllTmp 39.565: `J` 2.
- rho A 19.73 and 20.12; a quarter (19.73 / 85.63 = 0.23) and an eighth (19.73 / 146.56 = 0.13): `J` 2.
- Figure `fig:23_rho` = `jet_23_RecoJet_rho_run1_event1.png`.

### Step 2, yellow: every jet collection announces a rho it never writes (release CMSSW_15_0_5)

- `R/plugins/VirtualJetProducer.cc` lines 258-261 (`produces<vector<double>>("rhos")`, `("sigmas")`,
  `produces<double>("rho")`, `("sigma")`, unconditional), 617 (`if (doRhoFastjet_) {`), 651-652 and 673-674 (the `put`s,
  inside that block), 249 (`fjSelector_ = ... SelectorAbsRapMax(rhoEtaMax_)`), 665 (`get_median_rho_and_sigma(*fjSelector_,
  ...)`). `PFJetParameters_cfi.py` line 18 (`doRhoFastjet False`), line 23 (`Rho_EtaMax 4.4`).
- 14 jet collections, every rho "not written": script E; 0.2 kB branches: "The output file".

### Step 2, yellow: fixedGridRhoAll is not the rho of the jet corrections (release CMSSW_15_0_5)

- 37.673 against 39.565 (5 % lower: 37.673 / 39.565 = 0.952): `J` 2; redone exactly (180 cells of 0.60 x 0.6283): script F2.
- `R/python/fixedGridRhoProducer_cfi.py` lines 13-16 (`FixedGridRhoProducer`, `particleFlow`, `EtaRegion "All"`);
  `RecoJets/JetAlgorithms/src/FixedGridEnergyDensity.cc` lines 13-16 (10 phi bins), 29-31 (18 eta bins centred at -5.1 +
  0.6 i: -5.1 ... 5.1, half width 0.3, so up to 5.4), 46-52 (sum of pT within the half widths), 56-62 (median of the sums,
  mean of the two middle ones for an even count, over `etadist * phidist`).
- NanoAOD: `PhysicsTools/NanoAOD/python/globals_cff.py` line 25 (`fixedGridRhoAll`, "rho from all PF Candidates, no
  foreground removal (for isolation of prompt photons)") and line 26 (`fixedGridRhoFastjetAll`, "used e.g. for JECs").
- The readers in the 2025 PAT job: script G (11 readers of `fixedGridRhoAll`: two deepTau and nine PAT MET producers;
  `egmGsfElectronIDs` and `egmPhotonIDs` among the 39 readers of `fixedGridRhoFastjetAll`). In the RECO job
  `fixedGridRhoAll` has no reader: script F (RECO, Phase-2 and 2025).

### Step 2, red: one median over three reconstructions (release CMSSW_15_0_5)

- The same eight rho modules in both configurations: script F (md5). `FixedGridRhoProducerFastjet.cc` lines 50-51.
- The rows (edges at -5 + k x 0.5556): |y| < 1.111, 4 rows, below the EB edge 85 x 0.017453 = 1.4835
  (`DataFormats/EcalDetId/interface/EBDetId.h` line 136 `MAX_IETA = 85`; `DataFormats/EcalDetId/src/EBDetId.cc` line 8
  `crystalUnitToEta = 0.017453292519943295`); 1.667 < |y| < 2.778, 4 rows, between 1.4835 and the HF start 2.853
  (`HcalHardcodeGeometryData.h` line 12, first value of `theHFEtaBounds`); |y| > 3.333, 6 rows; 1.111-1.667 and
  2.778-3.333, 4 rows, straddle. (That the HGCAL covers 1.5-3.0 is the geometry of chapter 15 and 19; not re-derived.)
- 39.6 and 39.9: `J` 2. HF candidates with tracks: chapter 19 (cited at chapter level).
- The central siblings at 2.5: `RecoPFJets_cff.py` lines 16-28, `RecoJets_cff.py` lines 12-14. The Phase-2 tracker to
  |eta| ~ 4: chapter 16, step 4 red box (`sec:16_truth`).
- `photonsHGC` reads `fixedGridRhoFastjetAllTmp`, as `gedPhotons`: script F (Phase-2 "users of fixedGridRhoFastjetAllTmp").

### Step 3: the other jets of the RECO job

- Parameters and lines: "The commands" of step 3; the HCAL thresholds of `HcalPFCuts_2025_mc`: chapter 14
  (`tab:14_towercuts`) and chapter 19.
- 1958 towers, 2194.9 GeV (691.2 / 1503.7), 1665 above 0.3; 210 / 81 / 7 calo jets: `J` 3.
- b calo jet 64.19, 30 towers, EMF 0.537, 9 towers 7.75 GeV below 1.479, 21 towers 57.42 GeV at 1.479-3.0; bbar 152.03,
  16 HF towers: `J` 3. Figure `fig:23_calo` = `jet_23_RecoJet_calo_run1_event1.png`.
- `ak4CaloJetsForTrk` and its 64.3 GeV jet: `chapter_16_Track.tex` line 106 and `chapter_17_Vertex.tex` line 466.
- 1388 selected tracks, 50 vertices, 47 good, 1196 assigned: script H; 50 track jets above 3 GeV: `J` 3 and script H.
- b track jet of vertex 0, 37.62, tracks 13.21, 11.34, 6.96, 3.64, 2.09, 0.47; vertex 4, 11.05; bbar none: `J` 3. Their
  origins ($\pi^+$ of the $B^-$, $e^-$ and $e^+$ of a conversion, $\pi^-$ of a $K^0_S$, $\pi^-$ of the $B^-$): chapter 16,
  `tab:16_bjet` (`chapter_16_Track.tex` lines 552-558).
- AK8: 87.81 (m 22.87, 28, area 2.035), 124.47 (m 15.10, 5, area 2.005), soft drop empty: `J` 3.

### Step 3, yellow: the track jets test the wrong vertex (release CMSSW_15_0_5)

- `R/plugins/FastjetJetProducer.cc` lines 213-215 (outer loop, the good-vertex test on `itVtx`), 264 (the comment), 265-266
  (inner loop over `itVtx2`), 267 (the test on `itVtx` again), 270-273 (`closervtx = true`).
- Vertices 36, 47, 48 not good (ndof 2.6, 2.7, 4.4); 20 tracks, 12.24 GeV, taken by them (10, 5, 5); 1196 against 1216;
  156 of 156 constituents reproduced; 0 in the b-jet cone: script H.

### Step 3, yellow: a soft-drop mass of -99999 (release CMSSW_15_0_5)

- `R/python/ak8PFJetsPuppi_groomingValueMaps_cfi.py` lines 6-11; `CommonTools/RecoAlgos/plugins/JetDeltaRValueMapProducer.cc`
  line 82; `ak8PFJets_cfi.py` line 57. Both AK8 jets -99999: `J` 3.

### Step 3, red: no tower between the ECAL barrel and the HF (release CMSSW_15_0_5)

- `towerMaker`, `caloTowerForTrk` the same, inputs EB/EE rec-hits, `hbhereco`, `hfreco`, `horeco`, `usePFThresholdsFromDB
  True`: script F. ES `CaloTowerConstituentsMapBuilder`: 2025 `MapFile 'Geometry/CaloTopology/data/CaloTowerEEGeometric.map.gz'
  SkipHE False`, Phase-2 `MapFile '' SkipHE True`: script F; `RecoJets/Configuration/python/CaloTowersES_cfi.py` lines
  5-7 (the EE map) and 9-10 (`phase2_hgcal.toModify(..., MapFile = "", SkipHE = True)`);
  `Geometry/CaloEventSetup/plugins/CaloTowerConstituentsMapBuilder.cc` lines 73-84 (`useStandardHB`, HE only `if
  (!skipHE_)`, HF, HO, EB; the EE only from a map file, or `MapAuto` when HE is kept).
- The 9 towers, 7.75 GeV: `J` 3. The BTrack rule (`ak4CaloJetsForTrk` above 25 GeV, within 0.5): chapter 17,
  `sec:17_leading`.
- 44 of 198 cells always empty: the 4 rows at 1.67 < |y| < 2.78 (edges 1.667, 2.222, 2.778 on each side) x 11; the median of 198 values (mean of the 99th and 100th) with 44 zeros is the
  mean of the 55th and 56th of the 154 others: 55.5 / 154 = 36 %. `ak4CaloL1FastjetCorrector` reads
  `fixedGridRhoFastjetAllCalo`: script G.
- `calotowermaker_cfi.py` lines 184-186; `CaloTowersCreationAlgo.cc` lines 1286-1292. The Phase-2 hard-coded HB
  cuts 0.1, 0.2, 0.3, 0.3 GeV by depth (`CalibCalorimetry/HcalAlgos/src/HcalDbHardcode.cc` lines 187-196,
  `cuts_Phase1` at line 190) against 0.6, 0.4, 0.4, 0.5 GeV of `HcalPFCuts_2025_mc` in depths 1-4 (the cell dump of
  chapter 19, step 1): 0.1 / 0.6 is a sixth (depth 1), 0.3 / 0.4 three quarters (depth 3). The red boxes of chapter 11
  (`sec:11_hcal`), chapter 18 (`sec:18_sc`) and chapter 19 say the same. "Three times the pileup": 200 against our 64
  collisions in time (chapter 08).

### Step 3, red: the soft drop stops at the Run-3 tracker (release CMSSW_15_0_5)

- `ak8PFJets_cfi.py` line 57; `ak8PFJetsPuppiConstituents` the same in both: script F.
- `CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py` line 18 (`EtaMinUseDz = 2.4`), 20-25 (`phase2_common`:
  `maxDzForPrimaryAssignment 0.1`, `EtaMinUseDz 4.0`); `CommonTools/PileupAlgos/python/Puppi_cff.py` line 33
  (`EtaMinUseDeltaZ` copied from the association), lines 74-78 (`phase2_common`: `EtaMinUseDeltaZ = 4.0`, `DeltaZCut =
  0.1`). Chapter 17, `sec:17_assoc`.

### Step 4: our two jets and their generator jets

- The matching (Delta R 0.4, `signal_jets`): `recoJets_23_RecoJet.py`, section 4.
- Table `tab:23_response`: `L` 2, `J` 4, `J` 3 (HLT 79.52, 146.52), `G` response line (HLT 0.996, 1.264).
- All four b jets within 0.02 (0.011, 0.016, 0.014, 0.019): `J` 4.
- CHS: 16 charged constituents fewer (26 - 10) and 12.0 GeV less (85.63 - 73.62 = 12.01): `J` 4 and 1.
- The fractions 0.591 / 0.266 / 0.143 / 0; 26 / 12; CHS 0.519 / 0.313 / 0.168, 10; PUPPI 0.530 / 0.292 / 0.178, 7 / 7;
  bbar 0 charged, 17 neutral, 0.994 HF hadrons, 0.006 HF EM: `J` 4.
- Pileup jets 5 of 10, 2 of 6, 0 of 2, 4 of 7; 36 of 47, 21 of 29, 0 of 3, 21 of 28; 2 generator jets above 20 GeV:
  `J` 4. The 11 PUPPI jets: `J` 1.
- "Up to 30 %": the largest deviation from 1 in the table, 1.311 (calo bbar).
- Figures: `fig:23_response` = `jet_23_RecoJet.pdf` page 5; `fig:23_etaphi` = `jet_23_RecoJet_etaphi_run1_event1.png`.
- The jet ID left to the analysis: chapter 29 (`chapter_29_NanoAOD.tex`, lines 366-385); `jetsAK4_Puppi_cff.py` has no
  `jetId` (grep of the file and of `jetsAK4_CHS_cff.py`: only the pileup ID).

### Step 4, yellow: the HF energy is counted in two fractions (release CMSSW_15_0_5)

- `R/src/JetSpecific.cc` lines 288-293 (`case 1: // PFCandidate::h_HF`: `HFHadronEnergy +=` and `neutralHadronEnergy
  +=`) and 295-300 (`case 2: // PFCandidate::egamma_HF`: `HFEMEnergy +=` and `neutralEmEnergy +=`).
- bbar: neHEF 0.994 = hfHEF 0.994, the sum of the seven 2.000; b: 1.000: script I.
- `PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py` lines 110 (`neHEF`), 112 (`neEmEF`), 113 (`hfHEF`), 114 (`hfEmEF`).
- `PFJetIDSelectionFunctor.h` lines 336-338 (`jetEnergyUncorrected = chargedHadronEnergy + neutralHadronEnergy +
  photonEnergy + electronEnergy + muonEnergy + HFEMEnergy`: the HF hadrons once, in the neutral hadrons; the HF EM once,
  since `photonEnergy` does not hold it).

### Step 4, red: the fractions of a Phase-2 jet follow other rules (release CMSSW_15_0_5)

- `RecoParticleFlow/PFProducer/src/PFAlgo.cc` lines 1548-1560 (the tracks linked to an HFHAD cluster made into charged
  hadrons, `reconstructTrack`). That Phase-2 links tracks to the HF clusters: chapter 19 (cited at chapter level).
- `RecoHGCal/TICL/plugins/TrackstersMergeProducer.cc` line 366 (`energyRegressionAndID(layerClusters, tfSession_, ...)`),
  371-375 (`isHad`: P(photon) + P(electron) < 0.5), 382-383 (with a track: 211 or 11), 394-396 (without: 130 or 22),
  407-409 (tracks without trackster: 211).
- `PFJetIDSelectionFunctor.h` lines 30-46 (the versions, from `FIRSTDATA` to `RUN2ULPUPPI`; the Run-3 ones
  `RUN3CHSrunsBCDEprompt`, `RUN3PUPPIrunsBCDEprompt`, `RUN3CHSruns2022FGruns2023CD`, `RUN3PUPPIruns2022FGruns2023CD`;
  none for Phase-2); 598-651 (the cuts of `SUMMER18`, `RUN2ULCHS` and the two Run-3 CHS versions: |eta| <= 2.6,
  2.6-2.7, 2.7-3.0, > 3.0 with `NHF_FW`, `NEF_FW`, `nNeutrals_FW` only).

### How the red boxes were checked (release CMSSW_15_0_5)

As in chapters 16 and 17: the configuration of our 2025 RECO job (`15_CaloHit/step7_RECO_15_CaloHit_cfg.py`, written by
`cmsDriver.py` in chapter 15) against the default Phase-2 RECO configuration, built in python from the standard
sequences that `cmsDriver.py -s RAW2DIGI,RECO,RECOSIM` loads, with the era `Phase2C17I13M9` and the geometry
`ExtendedRun4D110` of the default Phase-2 version `Run4D110` (see `chapter_16_Track.md`). No `cmsRun`: the configurations
are only built; the scheduled modules are those of the paths and end paths with the tasks of the schedule. Then every
line of the release quoted in a box was read in `$CMSSW_RELEASE_BASE/src` with `sed -n`. The PAT readers of $\rho$ come
from the 2025 PAT job of chapter 24 (script G); no Phase-2 PAT job was built for V2 (V1 wrote one with `cmsDriver.py ... -s RAW2DIGI,RECO,RECOSIM,PAT --no_exec`).

Script F (one configuration per python process):

```
for cfg in 15_CaloHit/step7_RECO_15_CaloHit_cfg.py phase2; do
python3 - $cfg <<'EOF'
# The jet, rho and tower modules of a RECO configuration: argument = a cfg file, or 'phase2' (the default Phase-2 RECO,
# built from the standard sequences with the era Phase2C17I13M9 and the geometry Run4D110). One configuration per process.
import sys, hashlib, importlib.util
import FWCore.ParameterSet.Config as cms
arg = sys.argv[1]
if arg == 'phase2':
    from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
    P = cms.Process('RECO', Phase2C17I13M9)
    for f in ('Services_cff', 'MagneticField_cff', 'RawToDigi_cff', 'Reconstruction_cff', 'RecoSim_cff'):
        P.load('Configuration.StandardSequences.' + f)
    P.load('Configuration.Geometry.GeometryExtendedRun4D110Reco_cff')
    P.p1, P.p2, P.p3 = cms.Path(P.RawToDigi), cms.Path(P.reconstruction), cms.Path(P.recosim)
    tag = 'Phase-2'
else:
    sys.argv = [arg]
    spec = importlib.util.spec_from_file_location('cfg', arg)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    P, tag = mod.process, '2025'
S = set()
for p in list(P.paths_().values()) + list(P.endpaths_().values()):
    S |= set(p.moduleNames())
sch = P.schedule_()
if sch is not None:
    for t in getattr(sch, '_tasks', []):
        S |= set(t.moduleNames())
S = sorted(n for n in S if hasattr(P, n) and hasattr(getattr(P, n), 'type_'))
print(tag, ': %d modules scheduled' % len(S))
labels = ['ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak8PFJetsPuppi', 'ak8PFJetsPuppiConstituents', 'ak8PFJetsPuppiSoftDrop',
          'ak8PFJetsPuppiSoftDropMass', 'ak4CaloJets', 'ak4CaloJetsForTrk', 'ak4TrackJets', 'trackWithVertexRefSelector',
          'trackRefsForJets', 'towerMaker', 'caloTowerForTrk', 'fixedGridRhoAll', 'fixedGridRhoFastjetAll',
          'fixedGridRhoFastjetCentral', 'fixedGridRhoFastjetCentralChargedPileUp', 'fixedGridRhoFastjetCentralNeutral',
          'fixedGridRhoFastjetAllCalo', 'fixedGridRhoFastjetCentralCalo', 'fixedGridRhoFastjetAllTmp', 'pfPileUpJME',
          'pfNoPileUpJME', 'puppi', 'particleFlowTmp', 'particleFlow']
for n in labels:
    if not hasattr(P, n): print(tag, ': %-40s absent' % n); continue
    m = getattr(P, n)
    print(tag, ': %-40s %-30s %s md5 %s' % (n, m.type_(), 'scheduled' if n in S else 'NOT scheduled',
          hashlib.md5(m.dumpPython().encode()).hexdigest()[:10]))
print(tag, ': FastjetJetProducer scheduled:', [n for n in S if getattr(P, n).type_() == 'FastjetJetProducer'])
print(tag, ': inputs of the scheduled FastjetJetProducer:', sorted(set(getattr(P, n).src.value() for n in S if getattr(P, n).type_() == 'FastjetJetProducer')))
for n, m in P.es_producers_().items():
    if m.type_() == 'CaloTowerConstituentsMapBuilder':
        print(tag, ': ES %s MapFile %r SkipHE %s' % (n, m.MapFile.value(), m.SkipHE.value() if hasattr(m, 'SkipHE') else '-'))
m = P.towerMaker
print(tag, ': towerMaker inputs', [x.value() for x in m.ecalInputs], m.hbheInput.value(), m.hfInput.value(), m.hoInput.value(),
      'usePFThresholdsFromDB', m.usePFThresholdsFromDB.value() if hasattr(m, 'usePFThresholdsFromDB') else '-')
users = {}
for n in S:
    d = getattr(P, n).dumpPython()
    for r in ('fixedGridRhoAll', 'fixedGridRhoFastjetAll"', 'fixedGridRhoFastjetAllTmp', 'fixedGridRhoFastjetAllCalo',
              'fixedGridRhoFastjetCentralNeutral', 'fixedGridRhoFastjetCentralChargedPileUp', 'fixedGridRhoFastjetCentral"',
              'fixedGridRhoFastjetCentralCalo'):
        if r in d and n != r.strip('"') and n != 'logErrorHarvester' and 'Output' not in getattr(P, n).type_(): users.setdefault(r.strip('"'), []).append(n)
for r, u in sorted(users.items()): print(tag, ': users of %s: %s' % (r, u))
EOF
done
```

prints (the md5 lines of the jet, tower and rho modules shortened: they are equal in the two configurations)

```
2025 : 793 modules scheduled
2025 : ak4PFJets                                FastjetJetProducer             scheduled md5 c8ab3c0708
2025 : ak4PFJetsCHS                             FastjetJetProducer             scheduled md5 49802235ac
2025 : ak4PFJetsPuppi                           FastjetJetProducer             scheduled md5 71b3d368d5
2025 : ak8PFJetsPuppi                           FastjetJetProducer             scheduled md5 0375488162
2025 : ak8PFJetsPuppiConstituents               PFJetConstituentSelector       scheduled md5 cdc7b9dac1
2025 : ak8PFJetsPuppiSoftDrop                   FastjetJetProducer             scheduled md5 f5351af80a
2025 : ak8PFJetsPuppiSoftDropMass               RecoJetDeltaRValueMapProducer  scheduled md5 bfc8cc18d7
2025 : ak4CaloJets                              FastjetJetProducer             scheduled md5 b312fb16a7
2025 : ak4CaloJetsForTrk                        FastjetJetProducer             scheduled md5 6a425c616a
2025 : ak4TrackJets                             FastjetJetProducer             scheduled md5 c2d77d341f
2025 : trackWithVertexRefSelector               TrackWithVertexRefSelector     scheduled md5 654202c77d
2025 : trackRefsForJets                         ChargedRefCandidateProducer    scheduled md5 6f77cc05de
2025 : towerMaker                               CaloTowersCreator              scheduled md5 f7470bcf31
2025 : caloTowerForTrk                          CaloTowersCreator              scheduled md5 8c2b1eb32d
2025 : fixedGridRhoAll                          FixedGridRhoProducer           scheduled md5 8acfba5a50
2025 : fixedGridRhoFastjetAll                   FixedGridRhoProducerFastjet    scheduled md5 6bc31704a5
   ... (the six siblings, pfPileUpJME, pfNoPileUpJME: equal in both)
2025 : puppi                                    PuppiProducer                  scheduled md5 0ba0f6190c
2025 : particleFlowTmp                          PFProducer                     scheduled md5 da24db5aab
2025 : particleFlow                             PFLinker                       scheduled md5 82a9e935b5
2025 : FastjetJetProducer scheduled: ['ak4CaloJets', 'ak4CaloJetsForTrk', 'ak4CaloJetsForTrkPreSplitting', 'ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak4TrackJets', 'ak8PFJetsPuppi', 'ak8PFJetsPuppiSoftDrop']
2025 : inputs of the scheduled FastjetJetProducer: ['ak8PFJetsPuppiConstituents:constituents', 'caloTowerForTrk', 'caloTowerForTrkPreSplitting', 'particleFlow', 'pfNoPileUpJME', 'towerMaker', 'trackRefsForJets']
2025 : ES CaloTowerConstituentsMapBuilder MapFile 'Geometry/CaloTopology/data/CaloTowerEEGeometric.map.gz' SkipHE False
2025 : towerMaker inputs ['ecalRecHit:EcalRecHitsEB', 'ecalRecHit:EcalRecHitsEE'] hbhereco hfreco horeco usePFThresholdsFromDB True
2025 : users of fixedGridRhoFastjetAll: ['ak4PFCHSL1FastjetCorrector', 'ak4PFL1FastjetCorrector', 'hpsPFTauBasicDiscriminators', 'hpsPFTauBasicDiscriminatorsdR03', 'lowPtGsfElectronID', 'lowPtGsfElectrons']
2025 : users of fixedGridRhoFastjetAllTmp: ['gedGsfElectrons', 'gedPhotons', 'gedPhotonsTmp', 'lowPtGsfElectronSeeds', 'ootPhotons', 'ootPhotonsTmp', 'photons']
Phase-2 : 687 modules scheduled
   ... (the same md5 for every jet, tower and rho module, pfPileUpJME and pfNoPileUpJME)
Phase-2 : puppi                                    PuppiProducer                  scheduled md5 66a7736cc3
Phase-2 : particleFlowTmp                          PFCandidateListMerger          scheduled md5 e288c7a447
Phase-2 : particleFlow                             PFLinker                       scheduled md5 9f7c424ca7
Phase-2 : FastjetJetProducer scheduled: ['ak4CaloJets', 'ak4CaloJetsForTrk', 'ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak4TrackJets', 'ak8PFJetsPuppi', 'ak8PFJetsPuppiSoftDrop']
Phase-2 : inputs of the scheduled FastjetJetProducer: ['ak8PFJetsPuppiConstituents:constituents', 'caloTowerForTrk', 'particleFlow', 'pfNoPileUpJME', 'towerMaker', 'trackRefsForJets']
Phase-2 : ES CaloTowerConstituentsMapBuilder MapFile '' SkipHE True
Phase-2 : towerMaker inputs ['ecalRecHit:EcalRecHitsEB', 'ecalRecHit:EcalRecHitsEE'] hbhereco hfreco horeco usePFThresholdsFromDB True
Phase-2 : users of fixedGridRhoFastjetAll: ['ak4PFCHSL1FastjetCorrector', 'ak4PFL1FastjetCorrector', 'hpsPFTauBasicDiscriminators', 'hpsPFTauBasicDiscriminatorsdR03', 'lowPtGsfElectronID', 'lowPtGsfElectrons']
Phase-2 : users of fixedGridRhoFastjetAllTmp: ['gedGsfElectrons', 'gedPhotons', 'gedPhotonsTmp', 'lowPtGsfElectronSeeds', 'ootPhotons', 'ootPhotonsTmp', 'photons', 'photonsHGC']
```

The only FastjetJetProducer that one job schedules and the other not is `ak4CaloJetsForTrkPreSplitting` of the 2025
tracking (the jet-core cluster splitting, chapter 16, step 1). No jet of HGCAL or TICL objects in the Phase-2 schedule.

### Moved, condensed or dropped from the V1 chapter

- **Section "Ledger and display" (B4, `sec:23_ledger`) removed** (the chapter is [E0]): its "Energy" part is now table
  `tab:23_energy` in Step 1 (with the column above 30 GeV); its "Found" part is table `tab:23_response` in Step 4 (with
  the HLT PF column and the row above 20 GeV); the display `fig:23_etaphi` is in Step 4 with the paragraph "What the
  stage leaves". `tab:23_ledger` is gone (no other chapter cites it).
- **Section "Open problems for Phase-2" (B5, `sec:23_phase2`) removed**, each problem now a box in the step it
  concerns:
  - "Phase-2 makes its jets with the producers of our 2025 event, unchanged, and adds none" -> Step 1, red; its last
    part, the soft drop at |y| < 2.4 against the PUPPI boundary 4.0 -> Step 3, red "the soft drop stops at the Run-3
    tracker"; the ghost sentences (6300 ghosts, y = 5 against the HF edge 5.191) -> Step 2 text (parameters and the
    edge, with script D); `Rho_EtaMax` inert -> Step 2, yellow "every jet collection announces a rho it never writes"
    (a 2025 problem: the products exist and are empty in our file).
  - "rho is one median over 198 cells ..." -> Step 2, red "one median over three reconstructions"; its sentence on
    `fixedGridRhoAll` (older code, its users) -> Step 2, yellow "fixedGridRhoAll is not the rho of the jet corrections"
    (with the NanoAOD description and script F2).
  - "The towers of Phase-2 stop at the end of the ECAL barrel ..." -> Step 3, red "no tower between the ECAL barrel and
    the HF" (with the BTrack rule, the calo rho and the HB thresholds). The V1 list of other readers of `ak4CaloJets`
    (muons, JPT, `ak4JetID`, calo MET corrections) is now in the companion only (script B); the sentence "the D110
    geometry has no ECAL endcap anyway (`sec:15_phase2`)" is dropped.
  - "A PUPPI jet is the anti-kT jet of the weighted candidates: in Phase-2 only the weights change" -> the jet part
    (weighting in `VirtualJetProducer.cc` 481-493, the ghosts carry no weight) is in Step 1 and Step 2 text and in the
    Step-1 red box ("only `puppi` changes"); the Phase-2 parameters of `puppi` (DeltaZCut 0.1, EtaMinUseDeltaZ 4.0,
    `useCharged` to 3.5, the forward settings, `PuppiProducer.cc` 279-286, `PuppiAlgo.h` 33, `Puppi_cff.py` 77-89, 48-59
    and 90-99) and the sentence "the tracks that Phase-2 links to the HF clusters could let CHS act on a jet like our bbar
    jet" are dropped here: they belong to chapter 22 (PUMit) and are reported to its author.
  - "The inputs of the jet identification ..." -> Step 4, red "the fractions of a Phase-2 jet follow other rules"; the
    HF double counting that the V1 text mentioned in passing ("whose energy is added to the neutral hadrons") -> Step 4,
    yellow "the HF energy is counted in two fractions".
  - The method paragraph of `sec:23_phase2` -> "How the red boxes were checked" above (V1 used `cmsDriver.py --no_exec`
    configurations with PAT; V2 builds the RECO configurations in python, as chapters 16 and 17, and takes the PAT readers
    from the 2025 PAT job of chapter 24).
- **New**: Step 2 worked example ($\rho$ by hand, the two middle cells, FastJet itself: script C); the edge of the ghosts
  (script D); Step 1 worked example of the PUPPI weights (script A); Step 3 yellow "the track jets test the wrong vertex"
  (script H); Step 3 yellow "a soft-drop mass of -99999"; Step 2 yellow "every jet collection announces a rho it never
  writes" (script E); Step 2 yellow "fixedGridRhoAll is not the rho of the jet corrections" (scripts F2, G); Step 4
  yellow "the HF energy is counted in two fractions" (script I); the tower thresholds in the Step 3 parameters (cited by
  chapter 15, line 298); the readers of the jet collections (script B).
- **Condensed**: table `tab:23_glance` dropped (as in chapter 16); `fig:23_chain` kept with the reference to it removed.
  Figures 23.3 (`fig:23_ptmin`) and 23.6 (`fig:23_response`) come from the PDF pages 2 and 5 (Rule E); 23.2, 23.4, 23.5
  and 23.7 stay PNG. The anti-kT distance is no longer written out (it is in chapter 07, `sec:07_antikt`).
- **Labels**: removed `sec:23_step1`, `sec:23_step2`, `sec:23_step3`, `sec:23_step4`, `sec:23_ledger`, `sec:23_phase2`,
  `tab:23_glance`, `tab:23_ledger`; new `sec:23_antikt`, `sec:23_rho`, `sec:23_others`, `sec:23_response`,
  `tab:23_energy`, `tab:23_response`. Kept: `ch:23_RecoJet`, `fig:23_chain`, `fig:23_bjet`, `fig:23_ptmin`,
  `fig:23_rho`, `fig:23_calo`, `fig:23_response`, `fig:23_etaphi`. No other chapter cites a `sec:`, `fig:` or `tab:`
  label of this chapter (grep of `chapter_*.tex` for `23_`); they cite `ch:23_RecoJet` only. V1 cited `sec:19_phase2`
  four times; V2 cites chapter 19 at chapter level (Step 1 red: `pfTICL`; Step 2 red and Step 4 red: tracks linked to
  the HF clusters) and chapter 11 (`sec:11_hcal`) for the Phase-2 HB thresholds.
- **Corrected against V1**:
  - The track selection of the track jets: V1 (the parameter table of the companion) listed `zetaVtx 1 cm`, `rhoVtx
    0.2 cm` of `trackWithVertexRefSelector` as cuts; with `nVertices 0` they are not used (`TrackWithVertexSelector.cc`,
    lines 116-121); the windows that act are `DzTrVtxMax` and `DxyTrVtxMax` of `ak4TrackJets`.
  - The track of 11.34 GeV: V1 called it "the track of the electron"; it is the electron of a photon conversion
    (chapter 16, `tab:16_bjet`), and the 3.64 GeV track the positron of the same pair.
  - The 13.21 and 11.05 GeV tracks: V1 called them "the signal tracks of chapter 22"; their origin is given by chapter 16
    (`tab:16_bjet`).
  - The PF b jet above 1: V1 said "by its pileup, 14.2 GeV of tracks (chapter 22)"; not found in this chapter's outputs.
    V2 quotes the difference to the CHS jet, 12.0 GeV and 16 charged constituents (`J` 1, 4).
  - Two line ranges widened to the last line of their block: the PUPPI weighting of `VirtualJetProducer.cc` is lines
    481-493 (V1: 481-492), the cuts of the Run-3 CHS jet ID in `PFJetIDSelectionFunctor.h` 598-651 (V1: 598-650); the
    calorimeter-tower switch `usePFThresholdsFromDB` is lines 184-186 of `calotowermaker_cfi.py` (V1: 183-186, line 183 is
    a comment). All other V1 lines kept by V2 were read again and are unchanged.
- **Not verifiable here**:
  - What Phase-2 would do to our event: no Phase-2 job (the boxes say "would" and "could").
  - Whether a calorimeter jet above 25 GeV would remain near our b jet in Phase-2.
  - The performance of the rho median at 200 collisions (only the grid and the cell counts are stated).
  - The algorithm of FastJet's `_percentile` from its source (not shipped with the release): checked by equality with
    FastJet itself (script C).
