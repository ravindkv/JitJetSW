# [E-] Chapter 28, MiniAOD: technical companion

The technical companion of `doc/chapter/chapter_28_MiniAOD.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the products the chapter reads, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6). A kB is 1000 bytes
throughout (`chapter_24_JEC.md` divides by 1024 in its output-file block).

What is new here and explained here: no job runs. The chapter reads the RECO file of chapter 15 and the MiniAOD of
chapter 24 with `edmEventSize -v` (the size of every product), ROOT (the bytes of the numbers of a product,
`TBranch::GetEntry`, and its compressed baskets, `TBranch::GetZipBytes`) and FWLite, and applies the keep/drop rules of
the data tiers to every product. The scripts: `28_MiniAOD/mini_28_MiniAOD.py`, `28_MiniAOD/miniPages_28_MiniAOD.py`,
and the blocks below. Explained elsewhere and only pointed to: the PAT job that wrote the MiniAOD (step8) in
`chapter_24_JEC.md`; the RECO job (step7, `FEVTDEBUGHLT` plus `keepReco` of `python/recoKeep_cff.py` and
`hbhereco.saveInfos`) and the FWLite helpers `common/recoCommon.py` and `common/recoParams.py` in
`chapter_15_CaloHit.md`; the vertex association and `fromPV()` in `chapter_17_Vertex.md`; PUPPI and `puppiNoLep` in
`chapter_22_PUMit.md` and `chapter_27_MET.md`; the `cmsDriver.py --no_exec` comparison of a 2025 and a Phase-2
RECO+PAT configuration in `chapter_24_JEC.md` (the same two commands are used here).

One sample, the mixed event 1:1:1. The two input files are those of chapters 15 (11 December 2026) and 24 (12 December
2026); the outputs of `out/` were made on 12 December 2026, those of `mini_28_MiniAOD.py` and `miniPages_28_MiniAOD.py`
remade on 14 December 2026 (below).

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>4102 products (FEVTDEBUGHLT + keepReco)"] --> es1["edmEventSize -v"] --> sr["size_reco_28_MiniAOD.txt"]
  mini["24_JEC/out/step8_MINIAOD_24_JEC.root<br/>146 products (MINIAODSIM + patJets, patJetsPuppi)"] --> es2["edmEventSize -v"] --> sm["size_mini_28_MiniAOD.txt"]
  cfg["24_JEC/step8_MINIAOD_24_JEC_cfg.py"] --> par["common/recoParams.py"] --> part["params_28_MiniAOD.txt"]
  rules["RECOSIMEventContent, MINIAODSIMEventContent<br/>(era Run3_2025)"] --> ana
  reco --> ana["28_MiniAOD/mini_28_MiniAOD.py (FWLite)"]
  mini --> ana
  sr --> ana
  sm --> ana
  ana --> txt["mini_28_MiniAOD.txt, ledger_28_MiniAOD.txt,<br/>vectors_28_MiniAOD.txt"]
  txt --> pages["28_MiniAOD/miniPages_28_MiniAOD.py"] --> pdf["mini_28_MiniAOD.pdf + 4 PNG pages"]
  reco --> blocks["the blocks of this companion<br/>(ROOT, FWLite, cmsDriver --no_exec)"]
  mini --> blocks
```

`edmEventSize` lists the products of each file with their size, `recoParams.py` prints the effective parameters of the
slimming modules of the PAT job, `mini_28_MiniAOD.py` separates the standard content of each tier and compares the
collections, `miniPages_28_MiniAOD.py` draws the pages. The blocks of the steps below re-measure the sizes (the
analysis script misses the products that `edmEventSize` prints in exponent form, Step 1, yellow 2) and add the checks
of the boxes.

### How to run

    ./28_MiniAOD/run_28_MiniAOD.sh            # the chapter: edmEventSize, the parameters, the analysis, the pages

`run_28_MiniAOD.sh` takes `PTHATMIN`, `PU=60` and `BUNCHES=-12,3` (only in the labels of the pages) and `ANALYZE` from
`common/jitjet_common.sh`; it has no job to run and no variable of its own. It rewrites everything in `out/`. It needs
`24_JEC/out/step8_MINIAOD_24_JEC.root` and `15_CaloHit/out/step7_RECO_15_CaloHit.root`.

### The commands

What `run_28_MiniAOD.sh` runs (`$J` is `$CMSSW_BASE/src/JitJetSW/Journey`):

```bash
cd $J/test/28_MiniAOD/out
edmEventSize -v ../../15_CaloHit/out/step7_RECO_15_CaloHit.root > size_reco_28_MiniAOD.txt 2>&1
edmEventSize -v ../../24_JEC/out/step8_MINIAOD_24_JEC.root > size_mini_28_MiniAOD.txt 2>&1
python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py packedPFCandidates lostTracks \
  selectedPatJets selectedPatJetsPuppi slimmedJets slimmedJetsPuppi slimmedGenJets prunedGenParticles \
  packedGenParticles offlineSlimmedPrimaryVertices slimmedElectrons slimmedPhotons slimmedMuons > params_28_MiniAOD.txt
python3 ../mini_28_MiniAOD.py ../../24_JEC/out/step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  size_reco_28_MiniAOD.txt size_mini_28_MiniAOD.txt ledger_28_MiniAOD.txt vectors_28_MiniAOD.txt > mini_28_MiniAOD.txt
python3 ../miniPages_28_MiniAOD.py vectors_28_MiniAOD.txt mini_28_MiniAOD.pdf "<label>" > minipages_28_MiniAOD.log
```

| command | what it does |
|---|---|
| `edmEventSize -v <file>` | NEW: one line per product, `<type_module_instance_process.> <uncompressed> <compressed>`, in bytes per event (`PerfTools/EdmEvent/src/EdmEventSize.cc`). With one event the sizes are mostly the description of the products, and sizes from 10^6 bytes on are printed in exponent form (Step 1, the two yellow boxes). |
| `recoParams.py <cfg> <labels>` | as in `chapter_15_CaloHit.md`: the effective parameters of the named modules, era and customisations applied. |
| `mini_28_MiniAOD.py` | the analysis of the chapter (below). |
| `miniPages_28_MiniAOD.py` | the pages (below). |

### The analysis of the chapter: the numbers, the display and the ledger (B4)

- `mini_28_MiniAOD.py` (FWLite) writes, in `mini_28_MiniAOD.txt`: section 1, the event content (the products of each
  file, the standard content of its tier by the keep/drop rules of `RECOSIMEventContent` and `MINIAODSIMEventContent`
  for the era `Run3_2025`, the sizes by kind and the largest products, from `edmEventSize`); section 2, the packed PF
  candidates against the PF candidates (matched one to one: same pdgId, smallest dR + |dpT|/pT below 0.05; the rounding
  of pT, eta, phi, the energy; the covariance schemas; the PUPPI weights; our b jet); section 3, the slimming of jets,
  generator particles, vertices and leptons. It also writes `ledger_28_MiniAOD.txt` (section 1: count and sum of pT of
  each collection in RECO and MiniAOD; section 2: the sizes) and `vectors_28_MiniAOD.txt` (the input of the pages).
  The sizes are the compressed column of `edmEventSize -v` over the products that the rules of the tier keep in our
  files: `RECOSIM` 650 products and 7048.7 kB, `MINIAODSIM` 136 and 812.5 kB, 11.5 % (section 1 and the ledger tag
  `reco_kB=7048.7 mini_kB=812.5`). Its function `sizes` reads the columns as floats since 14 December 2026; until then
  it kept only the lines whose second column was an integer (`v[1].isdigit()`), dropped the 23 products that
  `edmEventSize` prints in exponent form, and gave `RECOSIM` 646 products and 4023.9 kB, 20.2 % (Step 1, yellow 2).
  The 650 include `HBHEChannelInfosSorted_hbhereco` (770.7 kB), written only because the RECO job sets
  `hbhereco.saveInfos`; the comparison of the tiers in the chapter (table 28.1, figure 28.2) takes the 649 products of
  a standard job and the bytes of the numbers of the event, from the Step 1 block below.
- `miniPages_28_MiniAOD.py` (`common/recoDisplay.py`) draws `mini_28_MiniAOD.pdf`, pages 1 `content` (titled "Step 1:",
  the `edmEventSize` compressed sizes by kind of the 650 and 136 products, from section 1), 2 `packed` ("Step 2:"),
  3 `slim` ("Step 3:"), 4 `event`, and the same pages as `mini_28_MiniAOD_<page>_run1_event1.png`. The chapter
  includes PDF pages 2 and 3 and the PNG of page 4 (the dense eta-phi display); figure 28.2 (`fig:28_content`) is drawn
  in TikZ from the bytes of the numbers of the Step 1 block, not page 1 (see "Moved, condensed or dropped").

## Step 1: the event content

```mermaid
flowchart LR
  ec["Configuration/EventContent/python/EventContent_cff.py<br/>RECOSIMEventContent (442-456), MINIAODSIMEventContent (952-959)"] --> rules["outputCommands: keep / drop<br/>type_module_instance_process, last match wins"]
  mec["PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py<br/>MicroEventContentMC"] --> ec
  hlt["HLTriggerMINIAOD"] --> ec
  era["era Run3_2025 (modifiers)"] --> rules
  rules --> out["PoolOutputModule<br/>RECOSIMoutput / MINIAODSIMoutput (IOPool/Output)"]
  out --> f["the products of the file"]
  f --> es["edmEventSize -v<br/>(PerfTools/EdmEvent)"]
  f --> root["ROOT: TBranch::GetEntry, GetZipBytes"]
```

### The commands

No new command beyond the Overview. Release lines (relative to `$CMSSW_RELEASE_BASE/src`):
`Configuration/EventContent/python/EventContent_cff.py` (442-456 `RECOSIMEventContent`: `drop *`, `splitLevel 0`, the
RECO lists of every subsystem and of the simulation; 943-950 `MINIAODEventContent`; 952-959 `MINIAODSIMEventContent`:
`drop *`, `eventAutoFlushCompressedSize = -900`, `compressionAlgorithm = "LZMA"`, `compressionLevel = 4`,
`MicroEventContentMC`, `HLTriggerMINIAOD`); `IOPool/Output/src/PoolOutputModule.cc` (504-509: "A value of -N changes
the behavior to flush after every Nth event"); `PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py` (16
`keep *_slimmedJPTJets_*_*`; 20 `keep *_slimmedJetsAK8_*_*`, 21-22 "# drop content created by MINIAOD DeepDoubleB
production", `drop recoBaseTagInfosOwned_slimmedJetsAK8_*_*`; 62-65 `slimmedPatTrigger` and the prescales
`patTrigger`, `l1max`, `l1min`; 66-76 "# old L1 trigger", "# stage 2 L1 trigger"; 132-139 the HCAL depths kept for
`run2_HCAL_2018`, dropped for `run3_common`; 220-222 `phase2_hgcal` adds `slimmedElectronsHGC`, `slimmedPhotonsHGC` to
`MicroEventContentMC`; 224-226 `phase2_timing` adds `offlineSlimmedPrimaryVertices4D` to `MicroEventContentMC`);
`PerfTools/EdmEvent/src/EdmEventSize.cc` (45-58 `getBasketSize`: `GetTotBytes`/`GetZipBytes` if the branch has
compressed bytes, else `GetTotalSize` in both columns; 60-66 `getTotalSize`: the branch object written to a buffer,
added to the uncompressed column if the branch has compressed bytes; 113 the sizes divided by the number of events; 156
`co << br.name << " " << br.uncompr_size << " " << br.compr_size`); `PerfTools/EdmEvent/interface/EdmEventSize.h` (40-41
`double compr_size; double uncompr_size;`).
`L1Trigger/Configuration/python/L1Trigger_EventContent_cff.py` (103-109 `_appendCICADAInformation`: `keep
L1CaloRegions_caloLayer1Digis_*_*`, `keep *_caloLayer1Digis_CICADAScore_*`; 110 "# Make CICADA available in AOD and
miniAOD from 2024 on"; 111-115 `stage2L1Trigger_2024` adds them to `L1TriggerAOD`, `MicroEventContent`,
`MicroEventContentMC`; 183-262 `_appendPhase2Digis`, "# adding phase2 trigger", 259-260 `l1tGTProducer`,
`l1tGTAlgoBlockProducer`; 265 applied with `phase2_muon` to `L1TriggerFEVTDEBUG`);
`PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` (489-493 "# EGamma objects from HGCal are not yet in GED", "#
so add companion collections for Phase-II MiniAOD production", `phase2_hgcal` adds `slimmedEgammaHGCTask`);
`PhysicsTools/PatAlgos/python/slimming/offlineSlimmedPrimaryVertices4D_cfi.py` (4 `src = offlinePrimaryVertices4D`);
`PhysicsTools/PatAlgos/python/triggerLayer1/triggerProducer_cfi.py` (5 `stageL1Trigger = 1`, 9 `l1tAlgBlkInputTag =
gtStage2Digis`, 37 `stage2L1Trigger` sets `stageL1Trigger = 2`).

### Our analysis code

The standard content of each tier and its size, three ways (table 28.1, figure 28.2, the takeaway, the two yellow
boxes, the ledger):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root \
  28_MiniAOD/out/size_reco_28_MiniAOD.txt 28_MiniAOD/out/size_mini_28_MiniAOD.txt <<'EOF'
import sys, fnmatch, ROOT
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025
from DataFormats.FWLite import Events, Handle
# The standard content of each tier: the rules of RECOSIMEventContent and MINIAODSIMEventContent (era Run3_2025) applied
# to every product as mini_28_MiniAOD.py does (fnmatch per field of type_module_instance_process, the last matching rule
# decides). For each product three sizes: the bytes of the numbers of our event (TBranch::GetEntry, before compression),
# the compressed bytes of its baskets (GetZipBytes over the branch and its sub-branches) and the two columns of
# edmEventSize -v, read as numbers (1.475e+06 included), as mini_28_MiniAOD.py does since 14 December 2026.
# 'std': the products the rules of the tier keep in our file (as mini_28_MiniAOD.py counts them). 'job': those a standard
# job writes: HBHEChannelInfosSorted_hbhereco, kept by RECOSIM (keep *_hbhereco_*_*), exists only because the RECO job of
# chapter 15 sets hbhereco.saveInfos, and is left out. The comparisons by kind and per product use 'job'.
BOOK = {'HBHEChannelInfosSorted_hbhereco__RECO'}
MINI, RECO, SRECO, SMINI = sys.argv[1:5]
p = cms.Process('CONTENT', Run3_2025); p.load('Configuration.EventContent.EventContent_cff')
RULES = {'RECO': list(p.RECOSIMEventContent.outputCommands), 'MINI': list(p.MINIAODSIMEventContent.outputCommands)}
def kept(br, rules):
    f = br.split('_'); k = False
    for r in rules:
        w, pat = r.split(None, 1); q = pat.strip().split('_')
        if len(q) != 4:
            if pat.strip() == '*': k = w == 'keep'
            continue
        if all(fnmatch.fnmatchcase(a, b) for a, b in zip(f, q)): k = w == 'keep'
    return k
KINDS = (('PF candidates', ('PFCandidate', 'PackedCandidate', 'PFBlock')), ('jets', ('Jet',)), ('MET', ('MET',)),
         ('tracks and hits', ('Track', 'SiPixel', 'SiStrip', 'TrackingRecHit', 'Phase2', 'Trajectory', 'DeDx', 'PreId', 'ChargedRefCandidate')),
         ('e/gamma', ('Electron', 'Photon', 'SuperCluster', 'Conversion', 'Gsf', 'Egamma')),
         ('calorimeter', ('RecHit', 'CaloTower', 'CaloCluster', 'PFCluster', 'HGCal', 'Digi')),
         ('muons', ('Muon', 'DT', 'CSC', 'RPC', 'GEM')), ('taus', ('Tau',)), ('vertices', ('Vertex', 'BeamSpot')),
         ('generator and simulation', ('Gen', 'PileupSummary', 'LHE', 'HepMC', 'Simulated')),
         ('trigger', ('Trigger', 'L1', 'l1t', 'HLT', 'Scouting', 'BXVector', 'GlobalAlgBlk', 'GlobalExtBlk')))
def kind(br):   # the kinds of mini_28_MiniAOD.py
    t, m = br.split('_')[0], br.split('_')[1]
    if br.endswith('_HLT') or m.startswith('hlt') or 'Scouting' in t: return 'trigger'
    if t.startswith(('Sim', 'PSim', 'PCalo')) or m.startswith(('g4Sim', 'mix')): return 'generator and simulation'
    for k, keys in KINDS:
        if any(x in t for x in keys): return k
    return 'other'
def zipb(b): return b.GetZipBytes() + sum(zipb(s) for s in b.GetListOfBranches())
S, F = {}, {}
for tier, root, size in (('RECO', RECO, SRECO), ('MINI', MINI, SMINI)):
    sz = {v[0][:-1]: v[1:] for v in (l.split() for l in open(size)) if len(v) == 3 and v[0].endswith('.')}
    F[tier] = ROOT.TFile.Open(root); t = F[tier].Get('Events'); R = []
    for b in t.GetListOfBranches():
        n = b.GetName().rstrip('.')
        if n not in sz: continue
        R.append(dict(name=n, ev=b.GetEntry(0), zip=zipb(b), own=b.GetZipBytes(), raw=float(sz[n][0]), comp=float(sz[n][1]),
                      expo=not sz[n][0].isdigit(), kind=kind(n), std=kept(n, RULES[tier]), job=kept(n, RULES[tier]) and n not in BOOK))
    S[tier] = R; std = [r for r in R if r['std']]; job = [r for r in R if r['job']]; expo = [r for r in R if r['expo']]
    tn = 'RECOSIM' if tier == 'RECO' else 'MINIAODSIM'
    print('%s file: %d products, edmEventSize %.1f kB compressed; %d of them printed as 1.475e+06 (%.1f kB), %d with no compressed bytes of their own'
          % (tier, len(R), sum(r['comp'] for r in R) / 1e3, len(expo), sum(r['comp'] for r in expo) / 1e3, sum(1 for r in R if r['own'] == 0)))
    print('   %s, the rules on our file: %d products; numbers %.1f kB, compressed %.1f kB; edmEventSize %.1f kB uncompressed, %.1f kB compressed'
          % (tn, len(std), sum(r['ev'] for r in std) / 1e3, sum(r['zip'] for r in std) / 1e3, sum(r['raw'] for r in std) / 1e3, sum(r['comp'] for r in std) / 1e3))
    for r in std:
        if r['name'] in BOOK: print('      of them %s, there only by hbhereco.saveInfos: numbers %.1f kB, compressed %.1f kB, edmEventSize %.1f kB' % (r['name'], r['ev'] / 1e3, r['zip'] / 1e3, r['comp'] / 1e3))
    print('   %s of a standard job: %d products; numbers %.1f kB, compressed %.1f kB; edmEventSize %.1f kB uncompressed, %.1f kB compressed; header of the tree %.1f kB'
          % (tn, len(job), sum(r['ev'] for r in job) / 1e3, sum(r['zip'] for r in job) / 1e3, sum(r['raw'] for r in job) / 1e3,
             sum(r['comp'] for r in job) / 1e3, F[tier].GetKey('Events').GetNbytes() / 1e3))
    tiny = [r for r in job if r['ev'] < 100]
    print('   %s products with fewer than 100 bytes of numbers: %d; compressed %.1f kB; edmEventSize %.1f kB, %.2f to %.2f kB each'
          % (tn, len(tiny), sum(r['zip'] for r in tiny) / 1e3, sum(r['comp'] for r in tiny) / 1e3, min(r['comp'] for r in tiny) / 1e3, max(r['comp'] for r in tiny) / 1e3))
    print('   %s products printed as 1.475e+06: ' % tn + ', '.join('%s %.1f kB' % (r['name'], r['comp'] / 1e3) for r in expo if r['std']))
    print('   largest %s products by numbers [kB]: ' % tn + ', '.join('%s %.1f' % (r['name'], r['ev'] / 1e3) for r in sorted(job, key=lambda r: -r['ev'])[:12]))
    if tier == 'MINI': print('   not in MINIAODSIM (kept by the book): ' + ', '.join(r['name'] for r in R if not r['std']))
def kb(tier, k, key, sel='job'): return sum(r[key] for r in S[tier] if r[sel] and (k == 'all' or r['kind'] == k)) / 1e3
print('%-26s %21s   %21s   %21s' % ('by kind, standard job [kB]', 'numbers', 'compressed', 'edmEventSize compr.'))
print('%-26s' % '' + '   %10s %10s' % ('RECOSIM', 'MINIAODSIM') * 3)
for k in [k for k, _ in KINDS] + ['other', 'all']:
    print('%-26s' % k + ''.join('   %10.1f %10.1f' % (kb('RECO', k, key), kb('MINI', k, key)) for key in ('ev', 'zip', 'comp')))
print('MINIAODSIM / RECOSIM: numbers %.1f %%, compressed %.1f %%, edmEventSize compressed %.1f %%' % tuple(100 * kb('MINI', 'all', key) / kb('RECO', 'all', key) for key in ('ev', 'zip', 'comp')))
print('   the same against RECOSIM as the rules keep it in our file: numbers %.1f %%, compressed %.1f %%, edmEventSize compressed %.1f %%' % tuple(100 * kb('MINI', 'all', key) / kb('RECO', 'all', key, 'std') for key in ('ev', 'zip', 'comp')))
def count(path, type_, label):
    h = Handle(type_)
    for e in Events(path):
        e.getByLabel(label, h); return h.product().size()
print('%-46s %5s %9s %8s %9s %8s %9s' % ('product', 'n', 'numbers', 'per obj.', 'compr.', 'per obj.', 'edmEvSize'))
for tier, path, rows in (('RECO', RECO, (('recoPFCandidates_particleFlow__RECO', 'std::vector<reco::PFCandidate>', 'particleFlow'),
                                         ('recoTracks_generalTracks__RECO', 'std::vector<reco::Track>', 'generalTracks'),
                                         ('recoTrackExtras_generalTracks__RECO', 'std::vector<reco::TrackExtra>', 'generalTracks'),
                                         ('recoVertexs_offlinePrimaryVertices__RECO', 'std::vector<reco::Vertex>', 'offlinePrimaryVertices'),
                                         ('recoGenParticles_genParticles__DIGI', 'std::vector<reco::GenParticle>', 'genParticles'))),
                         ('MINI', MINI, (('patPackedCandidates_packedPFCandidates__PAT', 'std::vector<pat::PackedCandidate>', 'packedPFCandidates'),
                                         ('patPackedCandidates_lostTracks__PAT', 'std::vector<pat::PackedCandidate>', 'lostTracks'),
                                         ('recoVertexs_offlineSlimmedPrimaryVertices__PAT', 'std::vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices'),
                                         ('recoGenParticles_prunedGenParticles__PAT', 'std::vector<reco::GenParticle>', 'prunedGenParticles'),
                                         ('patPackedGenParticles_packedGenParticles__PAT', 'std::vector<pat::PackedGenParticle>', 'packedGenParticles'),
                                         ('patJets_patJetsPuppi__PAT', 'std::vector<pat::Jet>', 'patJetsPuppi'),
                                         ('patJets_slimmedJetsPuppi__PAT', 'std::vector<pat::Jet>', 'slimmedJetsPuppi'),
                                         ('patJets_slimmedJets__PAT', 'std::vector<pat::Jet>', 'slimmedJets'),
                                         ('patPhotons_slimmedPhotons__PAT', 'std::vector<pat::Photon>', 'slimmedPhotons')))):
    for name, type_, label in rows:
        r = [x for x in S[tier] if x['name'] == name][0]; n = count(path, type_, label)
        print('%-46s %5d %9d %8s %9d %8s %9.0f' % (name, n, r['ev'], '%.0f' % (r['ev'] / n) if n else '-', r['zip'], '%.1f' % (r['zip'] / n) if n else '-', r['comp']))
for e in Events(MINI):
    for label in ('slimmedJetsPuppi', 'slimmedJets', 'patJetsPuppi'):
        h = Handle('std::vector<pat::Jet>'); e.getByLabel(label, h); j = h.product()[0]
        names = [j.getPairDiscri()[i].first for i in range(j.getPairDiscri().size())]
        print('%-16s jet 0: %3d discriminators (%4d characters of names), %d userFloats, %2d daughters, %d correction levels'
              % (label, len(names), sum(len(x) for x in names), j.userFloatNames().size(), j.numberOfDaughters(), j.availableJECLevels().size()))
EOF
```

prints (35 to 60 s)

```
RECO file: 4102 products, edmEventSize 64246.3 kB compressed; 23 of them printed as 1.475e+06 (40461.2 kB), 4102 with no compressed bytes of their own
   RECOSIM, the rules on our file: 650 products; numbers 18346.1 kB, compressed 5516.3 kB; edmEventSize 20050.5 kB uncompressed, 7048.7 kB compressed
      of them HBHEChannelInfosSorted_hbhereco__RECO, there only by hbhereco.saveInfos: numbers 3894.0 kB, compressed 768.3 kB, edmEventSize 770.7 kB
   RECOSIM of a standard job: 649 products; numbers 14452.1 kB, compressed 4748.0 kB; edmEventSize 16153.9 kB uncompressed, 6277.9 kB compressed; header of the tree 411.2 kB
   RECOSIM products with fewer than 100 bytes of numbers: 368; compressed 110.6 kB; edmEventSize 958.4 kB, 2.13 to 4.50 kB each
   RECOSIM products printed as 1.475e+06: TrackingRecHitsOwned_generalTracks__RECO 143.9 kB, HBHEChannelInfosSorted_hbhereco__RECO 770.7 kB, SiStripClusteredmNewDetSetVector_siStripClusters__RECO 1136.0 kB, recoTrackExtras_generalTracks__RECO 974.2 kB
   largest RECOSIM products by numbers [kB]: SiStripClusteredmNewDetSetVector_siStripClusters__RECO 2284.4, recoTrackExtras_generalTracks__RECO 1472.7, TrackingRecHitsOwned_generalTracks__RECO 1365.0, recoPFCandidates_particleFlow__RECO 956.5, recoPFBlocks_particleFlowBlock__RECO 869.0, recoTracks_generalTracks__RECO 679.1, recoPFClusters_particleFlowClusterPS__RECO 609.5, SiPixelClusteredmNewDetSetVector_siPixelClusters__RECO 572.6, SimTracks_g4SimHits__SIMFULL 483.4, EcalRecHitsSorted_ecalPreshowerRecHit_EcalRecHitsES_RECO 475.5, recoPFClusters_particleFlowClusterHCAL__RECO 430.9, CaloTowersSorted_towerMaker__RECO 424.6
MINI file: 146 products, edmEventSize 856.3 kB compressed; 0 of them printed as 1.475e+06 (0.0 kB), 146 with no compressed bytes of their own
   MINIAODSIM, the rules on our file: 136 products; numbers 636.5 kB, compressed 216.7 kB; edmEventSize 1316.1 kB uncompressed, 812.5 kB compressed
   MINIAODSIM of a standard job: 136 products; numbers 636.5 kB, compressed 216.7 kB; edmEventSize 1316.1 kB uncompressed, 812.5 kB compressed; header of the tree 40.5 kB
   MINIAODSIM products with fewer than 100 bytes of numbers: 67; compressed 21.3 kB; edmEventSize 194.6 kB, 2.14 to 13.63 kB each
   MINIAODSIM products printed as 1.475e+06: 
   largest MINIAODSIM products by numbers [kB]: patPackedCandidates_packedPFCandidates__PAT 189.4, patJets_slimmedJetsPuppi__PAT 70.5, patPackedGenParticles_packedGenParticles__PAT 47.2, patJets_slimmedJetsAK8__PAT 38.9, patJets_slimmedJets__PAT 27.5, Run3ScoutingParticles_hltScoutingPFPacker__HLT 25.4, patTriggerObjectStandAlones_slimmedPatTrigger__PAT 22.4, Run3ScoutingTracks_hltScoutingTrackPacker__HLT 19.1, FEDRawDataCollection_hltFEDSelectorL1__HLT 17.8, patElectrons_slimmedElectrons__PAT 17.2, patMuons_slimmedMuons__PAT 12.6, recoGenParticles_prunedGenParticles__PAT 11.3
   not in MINIAODSIM (kept by the book): recoBaseTagInfosOwned_patJets_tagInfos_PAT, recoBaseTagInfosOwned_patJetsPuppi_tagInfos_PAT, CaloTowers_patJets_caloTowers_PAT, CaloTowers_patJetsPuppi_caloTowers_PAT, patJets_patJets__PAT, patJets_patJetsPuppi__PAT, recoGenJets_patJets_genJets_PAT, recoGenJets_patJetsPuppi_genJets_PAT, recoPFCandidates_patJets_pfCandidates_PAT, recoPFCandidates_patJetsPuppi_pfCandidates_PAT
by kind, standard job [kB]               numbers              compressed     edmEventSize compr.
                                RECOSIM MINIAODSIM      RECOSIM MINIAODSIM      RECOSIM MINIAODSIM
PF candidates                    2041.1      195.1        179.8       48.7        223.3       84.9
jets                              352.8      156.1         97.0       54.4        232.7      240.8
MET                                 2.1        2.0          3.8        1.9         24.5        7.9
tracks and hits                  6940.3        8.8       2914.5        7.8       3134.6       45.0
e/gamma                            98.4       29.6         35.2       11.9        116.5       39.6
calorimeter                      3117.1        3.2        954.8        9.0       1118.2       75.5
muons                              30.8       13.0         28.8        6.8        148.8       26.1
taus                               57.3        9.5         16.3        3.5         65.8        9.6
vertices                          112.5       11.3         21.8       11.2         52.3       42.7
generator and simulation         1336.5       77.7        339.6       17.6        368.3       57.4
trigger                           194.8      124.5         62.7       36.0        200.4      125.9
other                             168.4        5.7         93.7        8.1        592.5       57.1
all                             14452.1      636.5       4748.0      216.7       6277.9      812.5
MINIAODSIM / RECOSIM: numbers 4.4 %, compressed 4.6 %, edmEventSize compressed 12.9 %
   the same against RECOSIM as the rules keep it in our file: numbers 3.5 %, compressed 3.9 %, edmEventSize compressed 11.5 %
product                                            n   numbers per obj.    compr. per obj. edmEvSize
recoPFCandidates_particleFlow__RECO             2667    956510      359    112030     42.0    114152
recoTracks_generalTracks__RECO                  1957    679098      347    195736    100.0    197774
recoTrackExtras_generalTracks__RECO             1957   1472650      753    972085    496.7    974203
recoVertexs_offlinePrimaryVertices__RECO          50     47086      942      6525    130.5      8687
recoGenParticles_genParticles__DIGI             1846    384115      208     39760     21.5     41882
patPackedCandidates_packedPFCandidates__PAT     2667    189362       71     46253     17.3     78042
patPackedCandidates_lostTracks__PAT               67      5574       83      2046     30.5      4180
recoVertexs_offlineSlimmedPrimaryVertices__PAT    50      4677       94      4469     89.4     15286
recoGenParticles_prunedGenParticles__PAT         114     11261       99      6424     56.4     21285
patPackedGenParticles_packedGenParticles__PAT    605     47201       78      7763     12.8     21187
patJets_patJetsPuppi__PAT                         11     14285     1299      2238    203.5      4204
patJets_slimmedJetsPuppi__PAT                      9     70518     7835     21543   2393.7     93920
patJets_slimmedJets__PAT                           9     27498     3055     18975   2108.3     89372
patPhotons_slimmedPhotons__PAT                     0        13        -       235        -      2273
slimmedJetsPuppi jet 0: 125 discriminators (6323 characters of names), 1 userFloats,  5 daughters, 3 correction levels
slimmedJets      jet 0:  34 discriminators (1707 characters of names), 4 userFloats, 17 daughters, 4 correction levels
patJetsPuppi     jet 0:   7 discriminators ( 171 characters of names), 1 userFloats,  5 daughters, 3 correction levels
```

The 2025 and the Phase-2 configurations (the two red boxes, and the red boxes of Steps 2 and 3): the effective
configurations of the default 2025 and Phase-2 RECO+PAT jobs, written by `cmsDriver.py --no_exec` into a scratch
directory (nothing runs; the same two commands as in `chapter_24_JEC.md`), one Python process per configuration; the
md5 of `dumpPython()` of each slimming module, its key parameters, the `MINIAODSIM` output commands, and where the 75
Phase-2 Level-1 commands of `_appendPhase2Digis` end up:

```bash
S=/tmp/$USER/mini28; mkdir -p $S
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/p2_cfg.py --no_exec > $S/p2_driver.log 2>&1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/r3_cfg.py --no_exec > $S/r3_driver.log 2>&1
for c in p2 r3; do echo "== $c"; python3 - $S/${c}_cfg.py $S/${c}_mini_out.txt <<'EOF'
import sys, hashlib, importlib.util
# one effective configuration (cmsDriver --no_exec; nothing runs): the slimming modules and the MINIAODSIM output commands
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
def mod(l):
    x = getattr(p, l, None)
    return getattr(x, 'cpu', x) if x is not None and type(x).__name__.startswith('SwitchProducer') else x
for l in ['packedPFCandidates', 'lostTracks', 'primaryVertexAssociation', 'offlineSlimmedPrimaryVertices', 'selectedPatJets', 'selectedPatJetsPuppi',
          'slimmedJets', 'slimmedJetsPuppi', 'slimmedJPTJets', 'slimmedCaloJets', 'slimmedMETs', 'slimmedMETsPuppi', 'prunedGenParticles', 'packedGenParticles', 'slimmedGenJets',
          'selectedPatElectrons', 'selectedPatPhotons', 'selectedPatMuons', 'slimmedElectrons', 'slimmedPhotons', 'patTrigger', 'slimmedElectronsHGC', 'slimmedPhotonsHGC',
          'selectedPatElectronsHGC', 'selectedPatPhotonsHGC', 'offlineSlimmedPrimaryVertices4D']:
    x = mod(l); print('%-32s %s' % (l, hashlib.md5(x.dumpPython().encode()).hexdigest()[:8] if x is not None else 'absent'))
pk = mod('packedPFCandidates'); lt = mod('lostTracks')
print('packedPFCandidates covarianceVersion %d storeTiming %s timeMap %s; lostTracks covarianceVersion %d' % (pk.covarianceVersion.value(), pk.storeTiming.value(), pk.timeMap.getModuleLabel() or 'empty', lt.covarianceVersion.value()))
print('primaryVertexAssociation useTiming %s' % mod('primaryVertexAssociation').assignment.useTiming.value())
print('cuts: selectedPatJets "%s", selectedPatJetsPuppi "%s", selectedPatElectrons "%s", selectedPatPhotons "%s"' % (mod('selectedPatJets').cut.value(), mod('selectedPatJetsPuppi').cut.value(), mod('selectedPatElectrons').cut.value(), mod('selectedPatPhotons').cut.value()))
for l in ('selectedPatElectronsHGC', 'selectedPatPhotonsHGC'):
    if mod(l) is not None: print('   %s "%s" (src %s)' % (l, mod(l).cut.value(), mod(l).src.value()))
if mod('patElectronsHGC') is not None: print('   patElectronsHGC from %s, patPhotonsHGC from %s' % (mod('patElectronsHGC').electronSource.value(), mod('patPhotonsHGC').photonSource.value()))
pt = mod('patTrigger'); print('patTrigger: stageL1Trigger %d, l1tAlgBlkInputTag %s' % (pt.stageL1Trigger.value(), pt.l1tAlgBlkInputTag.value()))
oc = list(p.MINIAODSIMoutput.outputCommands); fe = list(p.FEVTDEBUGHLToutput.outputCommands)
open(sys.argv[2], 'w').write('\n'.join(oc) + '\n')
print('MINIAODSIM output commands: %d; FEVTDEBUGHLT: %d' % (len(oc), len(fe)))
import L1Trigger.Configuration.L1Trigger_EventContent_cff as L1
class O: outputCommands = []
o = O(); L1._appendPhase2Digis(o)
print('the %d Phase-2 L1 commands (_appendPhase2Digis): in FEVTDEBUGHLT %d, in MINIAODSIM %d' % (len(o.outputCommands), sum(1 for c in o.outputCommands if c in fe), sum(1 for c in o.outputCommands if c in oc)))
sched = set()
for path in p.schedule: sched |= set(path.moduleNames())
for t in p.schedule._tasks: sched |= set(t.moduleNames())
print('scheduled: ' + ', '.join('%s %s' % (l, l in sched) for l in ('slimmedElectronsHGC', 'slimmedPhotonsHGC', 'offlineSlimmedPrimaryVertices4D', 'slimmedJPTJets')))
EOF
done; diff $S/r3_mini_out.txt $S/p2_mini_out.txt
```

prints

```
== p2
packedPFCandidates               feab14be
lostTracks                       3bfa8472
primaryVertexAssociation         873e5f16
offlineSlimmedPrimaryVertices    d18c9474
selectedPatJets                  7a8309ff
selectedPatJetsPuppi             c573d046
slimmedJets                      4505c16b
slimmedJetsPuppi                 d1a127a4
slimmedJPTJets                   40001a2e
slimmedCaloJets                  eb505808
slimmedMETs                      78ce815b
slimmedMETsPuppi                 45ab84bf
prunedGenParticles               38dda647
packedGenParticles               e542d4db
slimmedGenJets                   1d59b73f
selectedPatElectrons             a71e58f8
selectedPatPhotons               8879d74f
selectedPatMuons                 6604dbc4
slimmedElectrons                 6b7a11f0
slimmedPhotons                   57ec298e
patTrigger                       7f810b1f
slimmedElectronsHGC              719555a7
slimmedPhotonsHGC                e19c3839
selectedPatElectronsHGC          408c0a6e
selectedPatPhotonsHGC            18dbbc44
offlineSlimmedPrimaryVertices4D  0db6b241
packedPFCandidates covarianceVersion 0 storeTiming True timeMap empty; lostTracks covarianceVersion 0
primaryVertexAssociation useTiming False
cuts: selectedPatJets "pt > 15", selectedPatJetsPuppi "pt > 10", selectedPatElectrons "", selectedPatPhotons ""
   selectedPatElectronsHGC "!isEB && pt >= 10." (src patElectronsHGC)
   selectedPatPhotonsHGC "!isEB && pt >= 15." (src patPhotonsHGC)
   patElectronsHGC from cleanedEcalDrivenGsfElectronsHGC, patPhotonsHGC from photonsHGC
patTrigger: stageL1Trigger 2, l1tAlgBlkInputTag gtStage2Digis
MINIAODSIM output commands: 119; FEVTDEBUGHLT: 1022
the 75 Phase-2 L1 commands (_appendPhase2Digis): in FEVTDEBUGHLT 75, in MINIAODSIM 0
scheduled: slimmedElectronsHGC True, slimmedPhotonsHGC True, offlineSlimmedPrimaryVertices4D True, slimmedJPTJets True
== r3
packedPFCandidates               23d2f8a7
lostTracks                       9981b55a
primaryVertexAssociation         873e5f16
offlineSlimmedPrimaryVertices    d18c9474
selectedPatJets                  7a8309ff
selectedPatJetsPuppi             c573d046
slimmedJets                      4505c16b
slimmedJetsPuppi                 d1a127a4
slimmedJPTJets                   40001a2e
slimmedCaloJets                  eb505808
slimmedMETs                      78ce815b
slimmedMETsPuppi                 45ab84bf
prunedGenParticles               38dda647
packedGenParticles               e542d4db
slimmedGenJets                   1d59b73f
selectedPatElectrons             a71e58f8
selectedPatPhotons               8879d74f
selectedPatMuons                 062bb5ad
slimmedElectrons                 6b7a11f0
slimmedPhotons                   57ec298e
patTrigger                       7f810b1f
slimmedElectronsHGC              719555a7
slimmedPhotonsHGC                e19c3839
selectedPatElectronsHGC          408c0a6e
selectedPatPhotonsHGC            18dbbc44
offlineSlimmedPrimaryVertices4D  0db6b241
packedPFCandidates covarianceVersion 1 storeTiming False timeMap empty; lostTracks covarianceVersion 1
primaryVertexAssociation useTiming False
cuts: selectedPatJets "pt > 15", selectedPatJetsPuppi "pt > 10", selectedPatElectrons "", selectedPatPhotons ""
   selectedPatElectronsHGC "!isEB && pt >= 10." (src patElectronsHGC)
   selectedPatPhotonsHGC "!isEB && pt >= 15." (src patPhotonsHGC)
   patElectronsHGC from cleanedEcalDrivenGsfElectronsHGC, patPhotonsHGC from photonsHGC
patTrigger: stageL1Trigger 2, l1tAlgBlkInputTag gtStage2Digis
MINIAODSIM output commands: 118; FEVTDEBUGHLT: 776
the 75 Phase-2 L1 commands (_appendPhase2Digis): in FEVTDEBUGHLT 1, in MINIAODSIM 0
scheduled: slimmedElectronsHGC False, slimmedPhotonsHGC False, offlineSlimmedPrimaryVertices4D False, slimmedJPTJets True
108,109c108,110
< keep L1CaloRegions_caloLayer1Digis_*_*
< keep *_caloLayer1Digis_CICADAScore_*
---
> keep *_slimmedElectronsHGC_*_*
> keep *_slimmedPhotonsHGC_*_*
> keep *_offlineSlimmedPrimaryVertices4D_*_*
```

The Phase-2 data content, `MINIAOD`, against `MINIAODSIM` (Step 1, red 1):

```bash
python3 - <<'EOF'
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
# the MiniAOD contents of the Phase-2 era: collision data (MINIAOD) against simulation (MINIAODSIM)
p = cms.Process('C', Phase2C17I13M9); p.load('Configuration.EventContent.EventContent_cff')
for name in ('MINIAODEventContent', 'MINIAODSIMEventContent'):
    oc = list(getattr(p, name).outputCommands)
    print('%-24s %3d commands; HGC e/gamma: %s; 4D vertices: %s' % (name, len(oc), [c for c in oc if 'HGC' in c], [c for c in oc if 'Vertices4D' in c]))
EOF
```

prints

```
MINIAODEventContent       95 commands; HGC e/gamma: []; 4D vertices: []
MINIAODSIMEventContent   119 commands; HGC e/gamma: ['keep *_slimmedElectronsHGC_*_*', 'keep *_slimmedPhotonsHGC_*_*']; 4D vertices: ['keep *_offlineSlimmedPrimaryVertices4D_*_*']
```

## Step 2: the packed PF candidates

```mermaid
flowchart LR
  pf["particleFlow (2667)"] --> pk["packedPFCandidates<br/>PATPackedCandidateProducer<br/>PhysicsTools/PatAlgos"]
  pva["primaryVertexAssociation:original<br/>(chapter 17)"] --> pk
  sv["offlineSlimmedPrimaryVertices"] --> pk
  pup["puppi, puppiNoLep<br/>(chapters 22, 27)"] --> pk
  cov["CovarianceParameterization_version1.root<br/>(external data-DataFormats-PatCandidates)"] --> pk
  pk --> out["pat::PackedCandidate (2667)<br/>DataFormats/PatCandidates"]
  gt["generalTracks (1957)"] --> lt["lostTracks<br/>PATLostTracks<br/>PhysicsTools/PatAlgos"]
  pf --> lt
  lt --> lto["lostTracks (67)"]
```

### The commands

No new command. Release lines: `DataFormats/PatCandidates/src/PackedCandidate.cc` (19-22 the packing of pt, eta, phi,
mass: `MiniFloatConverter::float32to16`, `int16_t` over 6 and 3.2; 60-83 `unpack`, 62-66 the phi shift "to break
degeneracies in angular separations"; 85-93 `packCovariance`; 428-433 `setPuppiWeight`, 431 `packedPuppiweight_ =
std::numeric_limits<uint8_t>::max() * p;`, 432 `packedPuppiweightNoLepDiff_ = std::numeric_limits<int8_t>::max() *
(p_nolep - p);`, 435-442 the getters; 474-484 `packTimeError` "minimum value 0.002 = 2ps", "maximum value 0.5 ns",
"constant *relative* precision of about 2%"; 515-530 the time packing);
`DataFormats/PatCandidates/interface/PackedCandidate.h` (624-646 the hit masks; 716-731 `fromPV`; 736-743 the
qualities; 777-780 `dzError`; 977-991 `PackedCovariance`; 993-1013 `time`, `dtime`, `dtimeAssociatedPV`, relative to
`vertexRef()->t()`; 1073-1074 `packedTime_`, `packedTimeError_`; 1108-1122 `covarianceParameterization()`, 1114-1119
`call_once` and "Attempting to load multiple covariance version in same process. This is not supported.");
`PhysicsTools/PatAlgos/plugins/PATPackedCandidateProducer.cc` (37 `qualityMap`; 236 the loop over all candidates;
283-290 one packed candidate per PF candidate, the quality; 293-321 the covariance schemas; 332-335 the neutrals; 346-352
the isolated charged hadrons; 372-388 the HCAL depth fractions, only for `pfCandidateTypesForHcalDepth`; 397-403 the
PUPPI weights; 405-417 `storeTiming`); `PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py` (21
`covarianceVersion = cms.int32(0), #so far: 0 is Phase0, 1 is Phase1`; 26-28 `storeTiming = False`; 31-32 `phase1Pixel`
sets 1; 34-39 `run2_HCAL_2018`: `[130,11,22,211,13]`, endcap only; 41-45 `run3_common`: `pfCandidateTypesForHcalDepth =
[], # For now, no PF cand type is considered for addition of Hcal depth energy frac`; 47-48 `phase2_timing` sets
`storeTiming = True`); `PhysicsTools/PatAlgos/plugins/PATLostTracks.cc` (162-180 the tracks of PF candidates; 182-203
those of secondary vertices and V0s; 222-224 a track is kept if it is of a vertex, or unused and passes the cuts;
265-269 `passTrkCuts`: pT, hits and pixel hits, or a quality of `qualsToAutoAccept`, or `passThroughCut`);
`DataFormats/PatCandidates/src/CovarianceParameterization.cc` (14-49 `pack`, 43-44 `logPack` with `pack16log`; 81-84
the file `CovarianceParameterization_version%d.root`; 103-117 method, target, bit (the number of levels), params read
from it; 151-178 `meanValue`, hits clamped to 2..32; 180-195 `pack`); `DataFormats/Math/interface/liblogintpack.h` (27-43
`pack16log`, 62-72 `unpack16log`); `Configuration/Eras/python/Era_Run2_2017_cff.py` (32 `phase1Pixel`);
`Configuration/Eras/python/Era_Phase2_cff.py` (23 `Run3_noMkFit.copyAndExclude([phase1Pixel, ...])`). The tables:
`$CMSSW_RELEASE_BASE/external/$SCRAM_ARCH/data/DataFormats/PatCandidates/data/` (external
`data-DataFormats-PatCandidates/V01-01-00`: `CovarianceParameterization_version0.root`, `_version1.root`,
`README.md`).

### Our analysis code

The PUPPI weights, our b jet, the HCAL depths, the time and the dropped tracks (the yellow box, the takeaway, the
numbers of the step):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, math, collections, ROOT
sys.path.insert(0, 'common')
from recoCommon import Event, dr
# Step 2: the packed candidates against the PF candidates, matched one to one as mini_28_MiniAOD.py does (same pdgId,
# smallest dR + |dpT|/pT, below 0.05): the PUPPI weights stored against those of the RECO job, the daughters of our b jet,
# the HCAL depth fractions of RECO, the time fields
mini, reco = Event(sys.argv[1]), Event(sys.argv[2])
pf = reco.get('vector<reco::PFCandidate>', 'particleFlow')
pk = mini.get('vector<pat::PackedCandidate>', 'packedPFCandidates')
wm = reco.get('edm::ValueMap<float>', 'puppi'); wn = reco.get('edm::ValueMap<float>', 'puppiNoLep')
w = [wm.get(wm.begin().id(), i) for i in range(pf.size())]
wnl = [wn.get(wn.begin().id(), i) for i in range(pf.size())]
by = collections.defaultdict(list)
for i, c in enumerate(pf): by[c.pdgId()].append(i)
used, pairs = set(), []
for j, p in enumerate(pk):
    best, bd = None, 9.
    for i in by[p.pdgId()]:
        if i in used: continue
        d = dr(pf[i].eta(), pf[i].phi(), p.eta(), p.phi()) + abs(pf[i].pt() - p.pt()) / max(pf[i].pt(), 1e-3)
        if d < bd: best, bd = i, d
    if best is not None and bd < 0.05: used.add(best); pairs.append((best, j))
print('matched %d of %d packed candidates' % (len(pairs), pk.size()))
tr = sum(1 for i, j in pairs if abs(pk[j].puppiWeight() - math.floor(255 * w[i]) / 255.) < 1e-6)
rd = sum(1 for i, j in pairs if abs(pk[j].puppiWeight() - math.floor(255 * w[i] + 0.5) / 255.) < 1e-6)
print('puppiWeight: stored = floor(255 w)/255 (truncated) for %d; = the nearest multiple of 1/255 (rounded) for %d' % (tr, rd))
mid = [(i, j) for i, j in pairs if 0 < w[i] < 1]
print('   RECO weights 0: %d, 1: %d, between: %d; for those between, stored - RECO: mean %.5f, min %.5f, max %.5f (1/255 = %.5f)' % (
    sum(1 for x in w if x == 0), sum(1 for x in w if x == 1), len(mid), sum(pk[j].puppiWeight() - w[i] for i, j in mid) / len(mid),
    min(pk[j].puppiWeight() - w[i] for i, j in mid), max(pk[j].puppiWeight() - w[i] for i, j in mid), 1 / 255.))
print('   RECO weights above 254/255 and below 1: %d, all stored as 254/255 = %.6f: %s' % (sum(1 for x in w if 254 / 255. < x < 1), 254 / 255.,
    all(abs(pk[j].puppiWeight() - 254 / 255.) < 1e-6 for i, j in pairs if 254 / 255. < w[i] < 1)))
print('puppiWeightNoLep: stored - RECO |max| %.5f; differs from puppiWeight in RECO for %d candidates' % (
    max(abs(pk[j].puppiWeightNoLep() - wnl[i]) for i, j in pairs), sum(1 for i, j in pairs if wnl[i] != w[i])))
print('sum of weight x pT over all candidates: RECO %.3f GeV, stored %.3f GeV' % (sum(w[i] * pf[i].pt() for i, j in pairs),
    sum(pk[j].puppiWeight() * pk[j].pt() for i, j in pairs)))
jets = mini.get('vector<pat::Jet>', 'slimmedJetsPuppi')
b = [j for j in jets if j.hadronFlavour() == 5 and abs(j.eta()) < 2.5][0]
LV = ROOT.Math.LorentzVector('ROOT::Math::PxPyPzE4D<double>')
s0, s1, s2 = LV(0, 0, 0, 0), LV(0, 0, 0, 0), LV(0, 0, 0, 0)
inv = {j: i for i, j in pairs}
for k in range(b.numberOfDaughters()):
    d = b.daughterPtr(k); i = inv[d.key()]; v = LV(d.px(), d.py(), d.pz(), d.energy())
    s0 += v; s1 += v * d.puppiWeight(); s2 += LV(pf[i].px(), pf[i].py(), pf[i].pz(), pf[i].energy()) * w[i]
    print('   daughter %2d: pdgId %4d pT %6.3f GeV, RECO weight %.6f, stored %.6f' % (k, d.pdgId(), d.pt(), w[i], d.puppiWeight()))
print('our b jet (slimmedJetsPuppi): raw pT %.3f GeV, %d daughters; their sum: unweighted %.3f, x stored weight %.3f, '
      'PF candidates x RECO weight %.3f GeV' % (b.correctedP4('Uncorrected').pt(), b.numberOfDaughters(), s0.pt(), s1.pt(), s2.pt()))
dep = collections.Counter(abs(c.pdgId()) if c.pdgId() else 0 for c in pf if any(x > 0 for x in c.hcalDepthEnergyFractions()))
print('RECO PF candidates with HCAL depth fractions: %d (by |pdgId|: %s); in MiniAOD: product packedPFCandidates:hcalDepthEnergyFractions %s' % (
    sum(dep.values()), dict(dep.most_common()), 'present' if mini.get('edm::ValueMap<pat::HcalDepthEnergyFractions>', ('packedPFCandidates', 'hcalDepthEnergyFractions')) else 'absent'))
print('time: timeError() = %s for %d of %d packed candidates; dtimeAssociatedPV() != 0 for %d' % (
    sorted(set(p.timeError() for p in pk)), sum(1 for p in pk if p.timeError() == -1), pk.size(), sum(1 for p in pk if p.dtimeAssociatedPV() != 0)))
tk = reco.get('vector<reco::Track>', 'generalTracks'); lt = mini.get('vector<pat::PackedCandidate>', 'lostTracks')
inpf = set(c.trackRef().key() for c in pf if c.charge() != 0 and c.trackRef().isNonnull())
HP = ROOT.reco.TrackBase.qualityByName('highPurity')
lost = set()
for l in lt:
    m = [k for k, t in enumerate(tk) if k not in inpf and abs(t.eta() - l.eta()) < 1e-3 and abs(t.pt() - l.pt()) < 0.01 * t.pt()]
    if m: lost.add(m[0])
drop = [k for k in range(tk.size()) if k not in inpf and k not in lost]
print('generalTracks %d: in PF candidates %d, lostTracks %d (matched %d), dropped %d: highPurity %d, pT max %.2f GeV, sum pT %.2f GeV' % (
    tk.size(), len(inpf), lt.size(), len(lost), len(drop), sum(1 for k in drop if tk[k].quality(HP)),
    max(tk[k].pt() for k in drop), sum(tk[k].pt() for k in drop)))
EOF
```

prints

```
matched 2667 of 2667 packed candidates
puppiWeight: stored = floor(255 w)/255 (truncated) for 2667; = the nearest multiple of 1/255 (rounded) for 2653
   RECO weights 0: 2543, 1: 98, between: 26; for those between, stored - RECO: mean -0.00219, min -0.00392, max -0.00002 (1/255 = 0.00392)
   RECO weights above 254/255 and below 1: 6, all stored as 254/255 = 0.996078: True
puppiWeightNoLep: stored - RECO |max| 0.00391; differs from puppiWeight in RECO for 31 candidates
sum of weight x pT over all candidates: RECO 331.901 GeV, stored 331.708 GeV
   daughter  0: pdgId  211 pT  0.472 GeV, RECO weight 1.000000, stored 1.000000
   daughter  1: pdgId  211 pT 13.211 GeV, RECO weight 1.000000, stored 1.000000
   daughter  2: pdgId   11 pT 12.500 GeV, RECO weight 1.000000, stored 1.000000
   daughter  3: pdgId  211 pT  3.637 GeV, RECO weight 1.000000, stored 1.000000
   daughter  4: pdgId -211 pT  6.957 GeV, RECO weight 1.000000, stored 1.000000
   daughter  5: pdgId  211 pT  2.094 GeV, RECO weight 1.000000, stored 1.000000
   daughter  6: pdgId -211 pT 11.055 GeV, RECO weight 1.000000, stored 1.000000
   daughter  7: pdgId   22 pT  2.342 GeV, RECO weight 0.999472, stored 0.996078
   daughter  8: pdgId   22 pT  2.275 GeV, RECO weight 0.999996, stored 0.996078
   daughter  9: pdgId   22 pT  2.379 GeV, RECO weight 0.999848, stored 0.996078
   daughter 10: pdgId   22 pT  1.949 GeV, RECO weight 1.000000, stored 1.000000
   daughter 11: pdgId   22 pT  1.433 GeV, RECO weight 0.999947, stored 0.996078
   daughter 12: pdgId   22 pT  3.857 GeV, RECO weight 0.999960, stored 0.996078
   daughter 13: pdgId   22 pT  5.762 GeV, RECO weight 0.999998, stored 0.996078
our b jet (slimmedJetsPuppi): raw pT 69.652 GeV, 14 daughters; their sum: unweighted 69.662, x stored weight 69.592, PF candidates x RECO weight 69.652 GeV
RECO PF candidates with HCAL depth fractions: 2023 (by |pdgId|: {211: 1151, 1: 693, 2: 106, 130: 69, 13: 4}); in MiniAOD: product packedPFCandidates:hcalDepthEnergyFractions absent
time: timeError() = [-1.0] for 2667 of 2667 packed candidates; dtimeAssociatedPV() != 0 for 0
generalTracks 1957: in PF candidates 1635, lostTracks 67 (matched 67), dropped 255: highPurity 0, pT max 1.77 GeV, sum pT 110.26 GeV
```

The track errors against the two tables of the release (red 1):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, os, collections, ROOT
sys.path.insert(0, 'common')
from recoCommon import Event
# the track errors of the packed candidates against the two reference tables of the release (external
# data-DataFormats-PatCandidates: CovarianceParameterization_version0/1.root), looked up as
# CovarianceParameterization::meanValue does (bins of pt, |eta|, hits clamped to 2..32; the pixel table if pixel hits)
D = os.path.join(os.environ['CMSSW_RELEASE_BASE'], 'external', os.environ['SCRAM_ARCH'], 'data', 'DataFormats', 'PatCandidates', 'data')
print('tables:', os.path.realpath(D).split('/cms/')[1], sorted(os.listdir(D)))
T = {v: ROOT.TFile.Open(os.path.join(D, 'CovarianceParameterization_version%d.root' % v)) for v in (0, 1)}
NAME = ['qoverp', 'lambda', 'phi', 'dxy', 'dsz']
def table(v, i, pixel, pt, eta, nh):
    h = T[v].Get('covariance_%s_%s_%s_parametrization' % (NAME[i], NAME[i], 'pixel' if pixel else 'noPixel'))
    x = h.GetXaxis().FindBin(pt); y = h.GetYaxis().FindBin(abs(eta)); z = h.GetZaxis().FindBin(min(max(nh, 2), 32))
    return h.GetBinContent(x, y, z)
h = T[1].Get('covariance_qoverp_qoverp_pixel_parametrization')
for v in (0, 1):
    a = T[v].Get('covariance_qoverp_qoverp_pixel_parametrization')
    print('version %d: pt %d bins %.1f..%.0f, |eta| %d bins %.1f..%.1f, hits %d bins %.0f..%.0f' % (v, a.GetNbinsX(), a.GetXaxis().GetXmin(), a.GetXaxis().GetXmax(),
          a.GetNbinsY(), a.GetYaxis().GetXmin(), a.GetYaxis().GetXmax(), a.GetNbinsZ(), a.GetZaxis().GetXmin(), a.GetZaxis().GetXmax()))
for s in (8, 520):
    for el in ('00', '44'):
        f = 'schemas/%d/%s/' % (s, el)
        p = T[1].Get(f + 'param')
        print('schema %3d (%s,%s): method %d target %d bits %d params %s' % (s, el[0], el[1], T[1].Get(f + 'method').GetVal(), T[1].Get(f + 'target').GetVal(),
              T[1].Get(f + 'bit').GetVal(), [round(p[k], 3) for k in range(p.GetNoElements())]))
mini = Event(sys.argv[1])
pk = mini.get('vector<pat::PackedCandidate>', 'packedPFCandidates')
trk = [p for p in pk if p.hasTrackDetails()]
print('with track details %d, covarianceVersion %s, schemas %s' % (len(trk), sorted(set(p.covarianceVersion() for p in trk)),
      dict(collections.Counter(p.covarianceSchema() for p in trk))))
far = [p for p in trk if abs(p.eta()) > 2.5]
print('|eta| > 2.5: %d (schema %s), max |eta| %.3f' % (len(far), dict(collections.Counter(p.covarianceSchema() for p in far)), max(abs(p.eta()) for p in trk)))
r520 = collections.Counter(); rv = {0: [], 4: []}; r8 = []
for p in trk:
    pix = p.numberOfPixelHits() > 0; nh = p.numberOfHits(); c = p.pseudoTrack()
    if p.covarianceSchema() == 520:
        t = table(1, 0, pix, p.pt(), p.eta(), nh)
        r520[round(c.covariance(0, 0) / t, 4) if t else 'table 0'] += 1
        if t: rv[0].append(table(0, 0, pix, p.pt(), p.eta(), nh) / t)
    if p.covarianceSchema() == 8:
        t = table(1, 4, pix, p.pt(), p.eta(), nh)
        r8.append(c.covariance(4, 4) / t); rv[4].append(table(0, 4, pix, p.pt(), p.eta(), nh) / t)
print('schema 520, stored qoverp^2 / table v1:', ', '.join('%s x %d' % kv for kv in r520.most_common()))
r8.sort()
print('schema 8, stored dsz^2 / table v1: min %.4f, median %.3f, max %.2f; at e^-4 (0.0183): %d, at e^+4 (54.6): %d' % (
    r8[0], r8[len(r8) // 2], r8[-1], sum(1 for x in r8 if x < 0.0184), sum(1 for x in r8 if x > 54.5)))
for k, lab in ((0, 'qoverp^2 schema 520'), (4, 'dsz^2 schema 8')):
    a = sorted(rv[k]); n = len(a)
    print('table v0 / v1 at our candidates, %s: 10%% %.2f, median %.2f, 90%% %.2f' % (lab, a[n // 10], a[n // 2], a[9 * n // 10]))
EOF
```

prints

```
tables: data-DataFormats-PatCandidates/V01-01-00/DataFormats/PatCandidates/data ['CovarianceParameterization_version0.root', 'CovarianceParameterization_version1.root', 'README.md']
version 0: pt 40 bins 0.1..500, |eta| 20 bins 0.0..2.5, hits 22 bins 3..25
version 1: pt 40 bins 0.1..500, |eta| 20 bins 0.0..2.5, hits 22 bins 3..25
schema   8 (0,0): method 2 target 1 bits 16 params [-2.5, 2.5]
schema   8 (4,4): method 2 target 1 bits 16384 params [-4.0, 4.0]
schema 520 (0,0): method 2 target 1 bits 2 params [-3.0, 3.0]
schema 520 (4,4): method 2 target 1 bits 256 params [-4.0, 4.0]
with track details 1635, covarianceVersion [1], schemas {776: 40, 520: 1238, 264: 16, 8: 341}
|eta| > 2.5: 173 (schema {520: 141, 8: 32}), max |eta| 2.932
schema 520, stored qoverp^2 / table v1: 1.0 x 1035, 0.0498 x 202, table 0 x 1
schema 8, stored dsz^2 / table v1: min 0.0183, median 0.635, max 54.57; at e^-4 (0.0183): 1, at e^+4 (54.6): 6
table v0 / v1 at our candidates, qoverp^2 schema 520: 10% 0.44, median 0.85, 90% 1.14
table v0 / v1 at our candidates, dsz^2 schema 8: 10% 1.01, median 1.83, 90% 2.74
```

## Step 3: slimmed jets, MET, generator particles and vertices

```mermaid
flowchart LR
  pj["patJets (127)"] --> spj["selectedPatJets<br/>PATJetSelector, pt &gt; 15"] --> sj["... slimmedJets (9)<br/>PATJetSlimmer"]
  pjp["patJetsPuppi (11)"] --> spjp["selectedPatJetsPuppi<br/>pt &gt; 10"] --> sjp["... slimmedJetsPuppi (9)"]
  gp["genParticles (1846)"] --> gp1["prunedGenParticlesWithStatusOne"] --> pr["prunedGenParticles (114)<br/>GenParticlePruner<br/>PhysicsTools/HepMCCandAlgos"]
  gp1 --> pg["packedGenParticles (605)<br/>PATPackedGenParticleProducer"]
  pv["offlinePrimaryVertices (50)"] --> sv["offlineSlimmedPrimaryVertices (50)<br/>PATVertexSlimmer"]
  cj["ak4CaloJets"] --> scj["slimmedCaloJets (28)<br/>CaloJetSlimmer, pt&gt;20"]
  jpt["JetPlusTrackZSPCorJetAntiKt4 (52)"] --> sjpt["slimmedJPTJets (0)<br/>JPTJetSlimmer"]
  scj --> sjpt
  ele["gedGsfElectrons (3)"] --> se["slimmedElectrons (3)"]
  met["pfMet, puppi MET (chapter 27)"] --> sm["slimmedMETs, slimmedMETsPuppi"]
```

### The commands

No new command. Release lines: `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` (104 `selectedPatJets.cut =
"pt > 15"`; 105 the cut of `selectedPatMuons`; 107-108 `phase2_muon` adds the ME0 and GEM muon IDs; 424
`selectedPatJetsPuppi.cut = "pt > 10"`); `PhysicsTools/HepMCCandAlgos/plugins/GenParticlePruner.cc` (198-199 every
flag set to the default; 200-233 the rules in order, `flags_[i] = keepOrDrop` for every match, then the daughters
(`kAll`: `keep++`, `kFirst`: `keep+`) and the mothers (`++keep`, `+keep`)); `PhysicsTools/PatAlgos/plugins/PATVertexSlimmer.cc`
(51 `covariance4D()`; 52-58 `reduceMantissaToNbits<10>` for `i > 0`; 59 `reco::Vertex(v.position(), co, v.t(),
v.chi2(), v.ndof(), 0)`); `PhysicsTools/PatAlgos/plugins/JPTJetSlimmer.cc` (45-46 the selection; 47-48 "Add specific :
only reference to CaloJet collection. It is necessary for recalibration JPTJet at MiniAod."; 49-58 the search of the
calo jet in `srcCalo`, `deltaR2 <= 0.001`; 60-71 `if (icalo < 0) {` ... `jptJets->push_back(newJPTJet);` `}`, no else;
84-90 `fillDescriptions`, default `cut = "pt>20"`); `PhysicsTools/PatAlgos/python/slimming/slimmedJPTJets_cfi.py` (4-5
`src = JetPlusTrackZSPCorJetAntiKt4`, `srcCalo = slimmedCaloJets`; 6 `cut = "pt>25 && abs(eta) < 2.2"`);
`PhysicsTools/PatAlgos/python/slimming/slimmedCaloJets_cfi.py` (4 `src = ak4CaloJets`, 5 `cut = "pt>20"`);
`RecoEgamma/EgammaTools/python/slimmedEgammaHGC_cff.py` (46 `selectedPatElectronsHGC` `cut = "!isEB && pt >= 10."`, 97
`selectedPatPhotonsHGC` `cut = "!isEB && pt >= 15."`). The 33 rules of `prunedGenParticles`: `params_28_MiniAOD.txt`,
lines 126-158 (rules 4-6 at lines 129-131).

### Our analysis code

The JPT jets, the electrons against the HGCAL cut, the vertices, the MET and the b quarks (the yellow and red boxes, the
numbers of the step):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, ROOT
sys.path.insert(0, 'common')
from recoCommon import Event, dr
# Step 3: the JPT jets of RECO against slimmedJPTJets, the electrons against the cut of the Phase-2 HGCAL companions,
# the vertices (tracks, time, covariance), the MET
mini, reco = Event(sys.argv[1]), Event(sys.argv[2])
jpt = reco.get('vector<reco::JPTJet>', 'JetPlusTrackZSPCorJetAntiKt4')
calo = mini.get('vector<reco::CaloJet>', 'slimmedCaloJets')
sel = [j for j in jpt if j.pt() > 25 and abs(j.eta()) < 2.2]
print('JetPlusTrackZSPCorJetAntiKt4: %d JPT jets, %d pass "pt>25 && abs(eta) < 2.2"; slimmedCaloJets (pt>20): %d jets' % (jpt.size(), len(sel), calo.size()))
for j in sel:
    c = j.getCaloJetRef().get()
    found = [k for k, cj in enumerate(calo) if dr(cj.eta(), cj.phi(), c.eta(), c.phi()) ** 2 <= 0.001]
    print('   JPT pT %6.2f eta %6.3f: its calo jet pT %6.2f, in slimmedCaloJets: %s' % (j.pt(), j.eta(), c.pt(), 'yes (index %d)' % found[-1] if found else 'no'))
print('slimmedJPTJets: %d JPT jets, %d calo jets' % (mini.get('vector<reco::JPTJet>', 'slimmedJPTJets').size(), mini.get('vector<reco::CaloJet>', 'slimmedJPTJets').size()))
for e in mini.get('vector<pat::Electron>', 'slimmedElectrons'):
    print('slimmedElectrons: pT %6.2f eta %6.3f isEB %d -> "!isEB && pt >= 10.": %s' % (e.pt(), e.eta(), e.isEB(), not e.isEB() and e.pt() >= 10))
print('slimmedPhotons: %d' % mini.get('vector<pat::Photon>', 'slimmedPhotons').size())
pv = reco.get('vector<reco::Vertex>', 'offlinePrimaryVertices'); sv = mini.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices')
rel = [max(abs(s.covariance(a, b) / v.covariance(a, b) - 1) for a in range(3) for b in range(a, 3) if v.covariance(a, b) != 0) for v, s in zip(pv, sv)]
print('vertices: %d -> %d; tracks %d -> %d; t of the slimmed: %s, tError %s; covariance: vertex 0 relative change %.1e, vertices 1-%d at most %.1e (2^-11 = %.1e)' % (
    pv.size(), sv.size(), sum(v.tracksSize() for v in pv), sum(s.tracksSize() for s in sv), sorted(set(s.t() for s in sv)), sorted(set(s.tError() for s in sv)),
    rel[0], sv.size() - 1, max(rel[1:]), 2 ** -11))
print('offlineSlimmedPrimaryVertices4D: %s' % ('present' if mini.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices4D') else 'absent'))
for lab in ('slimmedMETs', 'slimmedMETsPuppi'):
    m = mini.get('vector<pat::MET>', lab)[0]
    print('%s: pT %.2f GeV, raw %.2f GeV' % (lab, m.pt(), m.uncorPt()))
pr = mini.get('vector<reco::GenParticle>', 'prunedGenParticles')
bq = [p for p in pr if abs(p.pdgId()) == 5]
print('prunedGenParticles %d: b quarks %d (%s), of which hard process %d' % (pr.size(), len(bq), ', '.join('%d st %d pT %.1f' % (p.pdgId(), p.status(), p.pt()) for p in bq[:12]), sum(1 for p in bq if p.isHardProcess())))
EOF
```

prints

```
JetPlusTrackZSPCorJetAntiKt4: 52 JPT jets, 3 pass "pt>25 && abs(eta) < 2.2"; slimmedCaloJets (pt>20): 28 jets
   JPT pT  81.31 eta -1.563: its calo jet pT  64.19, in slimmedCaloJets: yes (index 1)
   JPT pT  31.24 eta  0.421: its calo jet pT  30.49, in slimmedCaloJets: yes (index 5)
   JPT pT  26.52 eta  0.669: its calo jet pT  25.49, in slimmedCaloJets: yes (index 10)
slimmedJPTJets: 0 JPT jets, 0 calo jets
slimmedElectrons: pT  12.50 eta -1.565 isEB 0 -> "!isEB && pt >= 10.": True
slimmedElectrons: pT   6.30 eta  0.395 isEB 1 -> "!isEB && pt >= 10.": False
slimmedElectrons: pT   3.94 eta  1.861 isEB 0 -> "!isEB && pt >= 10.": False
slimmedPhotons: 0
vertices: 50 -> 50; tracks 1115 -> 0; t of the slimmed: [0.0], tError [0.0]; covariance: vertex 0 relative change 0.0e+00, vertices 1-49 at most 8.9e-04 (2^-11 = 4.9e-04)
offlineSlimmedPrimaryVertices4D: absent
slimmedMETs: pT 42.50 GeV, raw 60.80 GeV
slimmedMETsPuppi: pT 24.14 GeV, raw 42.95 GeV
prunedGenParticles 114: b quarks 13 (-5 st 23 pT 113.2, 5 st 23 pT 113.2, -5 st 44 pT 119.7, 5 st 44 pT 112.6, -5 st 44 pT 118.6, 5 st 44 pT 122.8, 5 st 52 pT 106.0, 5 st 52 pT 91.6, -5 st 52 pT 118.6, -5 st 62 pT 116.4, 5 st 62 pT 91.7, 5 st 71 pT 91.7), of which hard process 2
```

(The list of b quarks shows the first 12 of the 13.)

## The output file

The chapter writes no ROOT file. It reads, from `24_JEC/out/step8_MINIAOD_24_JEC.root` (146 products: 136 of
`MINIAODSIM` and the 10 of `patJets` and `patJetsPuppi` kept by the book) and from
`15_CaloHit/out/step7_RECO_15_CaloHit.root` (4102 products), these products:

| product (type, label) | file | what it is |
|---|---|---|
| `pat::PackedCandidate packedPFCandidates` | MiniAOD | the 2667 packed PF candidates (Step 2) |
| `pat::PackedCandidate lostTracks` | MiniAOD | the 67 tracks of no PF candidate kept (Step 2) |
| `pat::Jet slimmedJets`, `slimmedJetsPuppi` | MiniAOD | 9 + 9 jets (Step 3) |
| `pat::Jet patJets`, `patJetsPuppi` | MiniAOD | the 127 + 11 jets before the selection, kept by the book (Step 3, ledger) |
| `reco::JPTJet`, `reco::CaloJet slimmedJPTJets`; `reco::CaloJet slimmedCaloJets` | MiniAOD | 0 and 0; 28 (Step 3, yellow) |
| `reco::GenParticle prunedGenParticles`; `pat::PackedGenParticle packedGenParticles`; `reco::GenJet slimmedGenJets` | MiniAOD | 114; 605; 27 (Step 3) |
| `reco::Vertex offlineSlimmedPrimaryVertices` | MiniAOD | the 50 vertices, without tracks (Step 3) |
| `pat::Electron slimmedElectrons`, `pat::Photon slimmedPhotons`, `pat::MET slimmedMETs`, `slimmedMETsPuppi` | MiniAOD | 3, 0, 1, 1 (Step 3) |
| `reco::PFCandidate particleFlow`; `edm::ValueMap<float> puppi`, `puppiNoLep` | RECO | the 2667 PF candidates and their weights (Step 2) |
| `reco::Track generalTracks`; `reco::Vertex offlinePrimaryVertices` | RECO | 1957 tracks; 50 vertices with 1115 tracks (Steps 2, 3) |
| `reco::JPTJet JetPlusTrackZSPCorJetAntiKt4` | RECO | the 52 JPT jets (Step 3, yellow) |
| `reco::GenParticle genParticles`; `reco::GenJet ak4GenJetsNoNu` | RECO | 1846 particles; 27 jets (ledger) |

The full lists: `edmDumpEventContent` on the two files, or `out/size_reco_28_MiniAOD.txt` and
`out/size_mini_28_MiniAOD.txt`.

## The numbers

The files: `28_MiniAOD/out/mini_28_MiniAOD.txt` (N, with its section number), `28_MiniAOD/out/ledger_28_MiniAOD.txt`
(L), `28_MiniAOD/out/params_28_MiniAOD.txt` (P), `28_MiniAOD/out/size_reco_28_MiniAOD.txt` and
`size_mini_28_MiniAOD.txt` (E); the blocks above: the Step 1 block (S1), the configuration block (C) and the data
content block (D) of Step 1, the Step 2 block (S2), the covariance block (V), the Step 3 block (S3); the earlier
chapters where named.

### What this chapter is about, From the previous chapter

- 14.5 MB and 0.64 MB, 4.4 %: S1 (14452.1 and 636.5 kB). The energy to 2e-5: N section 2 (45764.357 -> 45765.294 GeV).
- Figure 28.1 (`fig:28_chain`): particleFlow 2667, generalTracks 1957, patJets 127, patJetsPuppi 11, genParticles 1846,
  offlinePrimaryVertices 50, packedPFCandidates 2667, track details 1635, lostTracks 67, slimmedJets 9,
  slimmedJetsPuppi 9, prunedGenParticles 114, packedGenParticles 605, offlineSlimmedPrimaryVertices 50: N sections 2
  and 3, L section 1; the thresholds 15 and 10 GeV: P.
- The RECO job writes `FEVTDEBUGHLT` + `keepReco` + `hbhereco.saveInfos`: `chapter_15_CaloHit.tex` section
  `sec:15_reco` and `15_CaloHit/run_15_CaloHit.sh`. 127 CHS and 11 PUPPI jets: L section 1. 995 collisions, 64 in bx
  0, bunch crossings -12 to +3: chapters 10 and 11.

### Step 1: the event content

- Product names, keep/drop, last match wins: `EventContent_cff.py` 442-456 and 952-959 (Step 1 commands); the grey
  box: `MicroEventContent_cff.py` 20-22.
- 118 commands in `MINIAODSIM` for `Run3_2025`: C (`MINIAODSIM output commands: 118`). 4102 and 146 products; 650
  match `RECOSIM` (S1 "the rules on our file", N section 1, L section 2); `HBHEChannelInfosSorted_hbhereco` 3894.0 kB
  of numbers, 768.3 kB compressed (S1 "of them"); kept by `keep *_hbhereco_*_*`:
  `RecoLocalCalo/Configuration/python/RecoLocalCalo_EventContent_cff.py` line 51; there because of
  `hbhereco.saveInfos`: `15_CaloHit/run_15_CaloHit.sh` line 53 and section `sec:15_reco`. 649 of a standard job and 136
  in `MINIAODSIM`, the 10 products kept by the book: S1.
- 14 452 kB of numbers and 4748 kB compressed, 636.5 and 216.7 kB, 4.4 and 4.6 %: S1 ("of a standard job" and the
  ratio line). Table 28.1 (`tab:28_content`) and figure 28.2 (`fig:28_content`): S1, the "by kind, standard job"
  columns "numbers" and "compressed".
- 6940 -> 8.8 kB (tracks and hits), 3117 -> 3.2 kB (calorimeter), 2041 -> 195 kB (PF candidates), 353 -> 156 kB
  (jets), 195 -> 125 kB (trigger): S1. The strip and pixel clusters 2284 and 573 kB, track extras 1473 kB, track hits
  1365 kB, the tracks 679 kB and 347 bytes each, the PF blocks 869 kB, `particleFlow` 956.5 kB and 359 bytes each,
  `packedPFCandidates` 189.4 kB and 71 bytes each: S1 (largest products and the per-object table). `slimmedJetsPuppi`
  70.5 kB, 7.8 kB per jet; 125 discriminators, 6323 characters per jet, 57 kB for the nine (9 x 6323 = 56.9 kB); 7 for
  `patJetsPuppi`: S1. The trigger products kept (scouting, trigger objects): S1, largest MINIAODSIM products.
- Takeaway: 10 057 kB = 6940.3 + 3117.1 (S1).

### Step 1, yellow: a file of one event measures the description of its products (release CMSSW_15_0_5)

- `EdmEventSize.cc` 113 (divided by the number of events), 51-53 and 60-66 (the branch object counted for a branch
  without compressed bytes of its own): Step 1 commands. "the top branch of every product of our two files": S1 ("4102
  with no compressed bytes of their own", "146 with no compressed bytes of their own"). The header of the tree, 40.5 kB
  (MiniAOD) and 411.2 kB (RECO) compressed for all branch descriptions: S1. The flush every 900 events of MiniAOD:
  `EventContent_cff.py` 954 and `PoolOutputModule.cc` 504-509.
- 812.5 kB against 216.7 kB, 6277.9 against 4748.0 kB, 12.9 % against 4.6 %: S1. 11.5 % and 7048.7 kB: L section 2
  and S1 (second ratio line); 770.7 kB of the HBHE infos: S1 and E (`770710`). `slimmedPhotons` 13 bytes of numbers,
  235 compressed, 2.27 kB (2273 bytes): S1 per-object table and E. The 67 products under 100 bytes of numbers, 194.6
  kB: S1. 29 bytes (78 042 / 2667 = 29.3), 17 (46 253 / 2667 = 17.3) and 71 bytes: S1 per-object table.

### Step 1, yellow: sizes from a megabyte on are printed as 1.475e+06 (release CMSSW_15_0_5)

- `EdmEventSize.h` 40-41, `EdmEventSize.cc` 156: Step 1 commands. 23 products in exponent form, 40 461.2 kB of the
  64 246.3 kB: S1. The history: `mini_28_MiniAOD.py` read the columns with `v[1].isdigit()` and `int()` until 14
  December 2026 (fixed by the coordinator of the book to `v[1][0].isdigit()` and `float()`, lines 110-113 of the
  script now). The four RECOSIM products printed in exponent form and their 3024.8 kB (143.9 + 770.7 + 1136.0 + 974.2):
  S1. The old values, 646 products, 4023.9 kB, 20.2 % (and the tracks and hits 880.5 kB): N section 1 and L section 2
  before the fix (backups of the coordinator, `pages_backup/28_MiniAOD/mini_28_MiniAOD.txt` and
  `ledger_28_MiniAOD.txt`); 650 - 4 = 646 and 7048.7 - 3024.8 = 4023.9. The new values, 650, 7048.7 kB, 11.5 %: N
  section 1 and L section 2 now.

### Step 1, red: Phase-2 MiniAOD: e/gamma of the HGCAL and vertices with a time, in the simulation content only (release CMSSW_15_0_5)

- `MicroEventContent_cff.py` 220-226, `miniAOD_tools.py` 489-493, `offlineSlimmedPrimaryVertices4D_cfi.py` 4,
  `L1Trigger_EventContent_cff.py` 103-115: Step 1 commands.
- 119 against 118 commands, the three added and the two CICADA lines removed: C (the `diff` at the end, and
  `MINIAODSIM output commands: 119` / `118`). The three modules scheduled in Phase-2 only: C (`scheduled:`). The
  Phase-2 `MINIAOD` with 95 commands and none of the three: D. The 4D vertices: `chapter_17_Vertex.tex`, red box of
  section `sec:17_fit`.
- This is the statement that `chapter_29_NanoAOD.tex` cites (it cited `sec:28_phase2`, which is gone): its label is now
  `sec:28_content`.

### Step 1, red: the Phase-2 Level-1 trigger is not in MiniAOD (release CMSSW_15_0_5)

- `MicroEventContent_cff.py` 62-76, `triggerProducer_cfi.py` 9 and 37, `L1Trigger_EventContent_cff.py` 183-262 and
  259-260: Step 1 commands. `patTrigger` the same in both configurations, `stageL1Trigger 2`, `gtStage2Digis`: C. The
  75 commands, 75 in the Phase-2 `FEVTDEBUGHLT`, 0 in its `MINIAODSIM`: C (`the 75 Phase-2 L1 commands`).

### Step 2: the packed PF candidates

- `PackedCandidate.cc` 19-22, `PATPackedCandidateProducer.cc` 236 and 293-321, `PATLostTracks.cc` 224 and 265-269:
  Step 2 commands. The parameters: P (`packedPFCandidates`, `lostTracks`). The HCAL depths: `packedPFCandidates_cfi.py`
  41-45, `MicroEventContent_cff.py` 137-139; 2023 RECO candidates: S2.
- The grey box: 2^-10, 2^-11 = 4.9e-4; 6/32767 = 1.83e-4; 3.2/32767 = 9.77e-5; the shift, at most 0.1 x 3.2/32767 =
  9.8e-6, `PackedCandidate.cc` 62-66. 4.83e-4, 9.2e-5, 5.8e-5: N section 2 (4.832e-04, 9.155e-05, 5.792e-05).
- 2667 one for one, median 1.68e-4, 45 764.36 -> 45 765.29 GeV, +0.94 GeV: N section 2. 1635 with track details;
  schemas 341, 16, 1238, 40; 352 above 0.95 GeV; 6 isolated: N section 2. 1957 tracks, 1635 in candidates, 67 lost,
  255 dropped, all below 1.8 GeV (1.77), none of high purity: S2 (last line). 20 values, 2543, 98, 26: N section 2. 14
  daughters, 7 charged and 1 photon at weight 1, six photons at 0.9961, 69.592 and 69.652 GeV: S2.
- Figure 28.3 (`fig:28_packed`): `mini_28_MiniAOD_packed_run1_event1.png` (page 2 of `mini_28_MiniAOD.pdf` as PNG: 2667 markers, Rule E2).
- Takeaway: 71 and 359 bytes: S1; 5e-4 and 2e-5: N section 2.

### Step 2, yellow: the PUPPI weights are cut down, not rounded (release CMSSW_15_0_5)

- `PackedCandidate.cc` 431-432: Step 2 commands. A `float` converted to `uint8_t` drops its fraction (the C++
  floating-integral conversion truncates toward zero). 2667 truncated, 2653 rounded; 26 between 0 and 1: mean -0.00219,
  min -0.00392; six weights above 254/255 stored as 0.996078; the photons 0.999472 to 0.999998, 0.3 to 0.4 % (1 -
  0.996078/0.999472 = 0.34 %, 1 - 0.996078/0.999998 = 0.39 %); NoLep |max| 0.00391; 69.592 against 69.652 GeV;
  331.708 against 331.901 GeV: S2.

### Step 2, red: the track errors of a Phase-2 candidate are packed against the table of the old pixel detector (release CMSSW_15_0_5)

- `PackedCandidate.cc` 85-93, `CovarianceParameterization.cc` 151-195, `liblogintpack.h` 27-43,
  `packedPFCandidates_cfi.py` 21 and 31-32, `Era_Run2_2017_cff.py` 32, `Era_Phase2_cff.py` 23, `PackedCandidate.h`
  1114-1119: Step 2 commands. The version 0 in the Phase-2 `packedPFCandidates` and `lostTracks`: C
  (`covarianceVersion 0` / `1`).
- 2 to 16 384 steps; schema 8: 16 384 levels on [-4, 4] for (4,4); schema 520: 2 levels on [-3, 3] for (0,0); the
  external with versions 0 and 1 only; both tables to |eta| = 2.5: V. 1035 and 202 of 1238 (1.0 x 1035, 0.0498 =
  e^-3 x 202, one with a table value 0): V. 173 of 1635 beyond 2.5, up to 2.932: V. 0.44 to 1.14 (10 % and 90 %
  quantiles, median 0.85): V. The Phase-2 tracker to |eta| = 4: section `sec:17_clustering` of chapter 17. The
  b-tagging side: `chapter_25_BTag.tex`, red box of Step 1.

### Step 2, red: a time in each Phase-2 candidate, and nothing links it to the 4D vertices (release CMSSW_15_0_5)

- `packedPFCandidates_cfi.py` 47-48, `PATPackedCandidateProducer.cc` 405-417, `PackedCandidate.h` 993-1013,
  `PackedCandidate.cc` 474-484 and 515-530: Step 2 commands. `storeTiming True` and the empty `timeMap` in Phase-2: C.
  The vertices found in z alone with a time after the fit: `chapter_17_Vertex.tex`, red box of `sec:17_fit`;
  `fromPV()` without the time: its red box of `sec:17_assoc`; PUPPI without time: `chapter_22_PUMit.tex`, red box of
  `sec:22_class`. `timeError()` -1 for 2667: S2.

### Step 3: slimmed jets, MET, generator particles and vertices

- `slimmedMETs` 42.50 GeV (60.80 raw), `slimmedMETsPuppi` 24.14 GeV: S3. JPT jets explained here (jet plus tracks).
- The parameters: P (`selectedPatJets`, `selectedPatJetsPuppi`, `slimmedJets`, `slimmedJetsPuppi`, `slimmedGenJets`,
  `prunedGenParticles` with its 33 rules, `packedGenParticles` `maxRapidity 6`, `offlineSlimmedPrimaryVertices`);
  `slimmedCaloJets_cfi.py` 5, `slimmedJPTJets_cfi.py` 6, `GenParticlePruner.cc` 198-233, `PATVertexSlimmer.cc` 52-59:
  Step 3 commands.
- 127 -> 9, 118 dropped with 426.3 GeV corrected and 1541.9 GeV raw; 11 -> 9, 17.5 GeV; 27 generator jets, 3.2 to
  115.9 GeV; 1846 -> 114 + 605 of 634 stable; the B- with 3 daughters (-12, 11, 10421), the B+ with 5, the neutrino
  37.46 GeV; 50 vertices, 1115 tracks -> 0; electrons 3/3, muons 4/6, photons 0/0, taus 2/47: N section 3. The 13 b
  quarks, 2 of the hard process; the covariance of vertex 0 unchanged, the others within 8.9e-4; 28 calorimeter jets:
  S3.
- Figure 28.4 (`fig:28_slim`): `mini_28_MiniAOD.pdf` page 3.

### Step 3, yellow: slimmedJPTJets keeps the JPT jets it was meant to link, and drops the others (release CMSSW_15_0_5)

- `JPTJetSlimmer.cc` 47-48, 49-58, 60-71; `slimmedJPTJets_cfi.py` 6; `slimmedCaloJets_cfi.py` 5;
  `MicroEventContent_cff.py` 16: Step 1 and Step 3 commands. `slimmedJPTJets` scheduled and the same in 2025 and
  Phase-2: C. 52 JPT jets, 3 pass, 81.31 GeV at eta -1.563 from a calo jet of 64.19 GeV, 31.24 and 26.52 GeV, all three
  calo jets in `slimmedCaloJets`, `slimmedJPTJets` empty: S3. The JPT version of our b jet: its eta matches our b jet
  (PUPPI daughters around eta -1.56, `fig:28_event`).

### Step 3, red: the HGCAL e/gamma come with cuts that the 2025 ones do not have (release CMSSW_15_0_5)

- `slimmedEgammaHGC_cff.py` 46 and 97, `miniAOD_tools.py` 107-108: Step 3 commands. The cuts, the sources
  `patElectronsHGC`, `patPhotonsHGC` and the empty cuts of `selectedPatElectrons` and `selectedPatPhotons` in both
  configurations; `patElectronsHGC` from `cleanedEcalDrivenGsfElectronsHGC`, `patPhotonsHGC` from `photonsHGC`; the
  modules the same in both (md5): C.
- The three electrons, 12.50 GeV at eta -1.565 (not barrel, passes), 6.30 at 0.395 (barrel), 3.94 at 1.861 (not
  barrel, fails): S3. The 12.50 GeV electron is that of a photon conversion: `chapter_18_Lepton.tex`, section
  `sec:18_gsf`; it is a daughter of our PUPPI b jet (S2, daughter 2).

### Ledger and display

- Table 28.2 (`tab:28_ledger`): L section 1 (counts and pT sums); the first size line: L section 2 (7048.7 and 812.5
  kB, 11.5 %; 114.2 and 78.0 kB, 29.3 bytes per candidate); the other two: S1 (14 452.1 and 636.5 kB, 4.4 %; 4748.0 and
  216.7 kB, 4.6 %; 956.5 and 189.4 kB, 359 and 71 bytes). The "Found" text: 4.4 % (S1), 11.5 % (L section 2).
- 1.5e-5: (2893.40 - 2893.36)/2893.36 (L: 2893.355 -> 2893.398 in N section 2). 92.8, 44.9, 94.6, 98.1 %: L section 1.
  The dropped tracks soft and of low quality: S2 (last line).
- Figure 28.5 (`fig:28_event`): `out/mini_28_MiniAOD_event_run1_event1.png` (page 4 of the PDF, kept as PNG: a dense
  display).

### Moved, condensed or dropped from the V1 chapter

- The V1 section "MiniAOD, ingredient by ingredient" (`sec:28_numbers`, three subsections) became the three steps,
  with the labels of its subsections: `sec:28_content` (Step 1), `sec:28_packed` (Step 2), `sec:28_slim` (Step 3).
  The V1 table "at a glance" (`tab:28_glance`) was dropped (the same numbers as the steps and the ledger; its size
  line, 20.2 %, came from the `isdigit` bug), as `chapter_24_JEC` dropped `tab:24_glance`.
- Labels kept: `ch:28_MiniAOD`, `fig:28_chain`, `sec:28_content`, `tab:28_content`, `fig:28_content`, `sec:28_packed`,
  `fig:28_packed`, `sec:28_slim`, `fig:28_slim`, `tab:28_ledger`, `fig:28_event`. Removed: `sec:28_numbers` (its
  content is in the steps), `sec:28_ledger` (B4 has no label), `sec:28_phase2` (the section is gone, its problems are
  red boxes), `tab:28_glance`. New: none. `chapter_29_NanoAOD.tex` (line 193 at the time of writing) cites
  `sec:28_phase2` for the Phase-2 MiniAOD content (HGCAL e/gamma, 4D vertices): it should cite `sec:28_content`.
- Figures: `fig:28_content` was the PNG of page 1. Page 1 is right since the coordinator fixed the script and remade
  the outputs (14 December 2026), but it shows the `edmEventSize` compressed sizes of the 650 products, the measure that
  Step 1, yellow 1, warns against for a file of one event (there the MiniAOD jets, 240.8 kB, come out larger than the
  RECO jets, 232.7 kB, and "other" holds the 770.7 kB of the HBHE infos). The text compares the bytes of the numbers of
  a standard job, so the figure stays in TikZ, drawn from S1. `fig:28_slim` is now page 3 of `mini_28_MiniAOD.pdf` (Rule
  E1); `fig:28_packed` (2667 markers, a large scatter plot) and `fig:28_event` stay PNG (Rule E2).
- "Open problems for Phase-2" went into the red boxes: P1 (the covariance table of version 0) into Step 2, red 1,
  condensed (the 7 of 341 schema-8 ratios at an edge of the range and the v0/v1 numbers of dsz, 1.01 to 2.74, median
  1.83, are in V and no longer in the text); P2 (the time) into Step 2, red 2, condensed to what MiniAOD stores: the
  association rules (`PrimaryVertexAssignment.cc` 78-79 and 114-122, `PrimaryVertexSorter.h` 366-368 and 377), the
  1022 + 166 associations, the neighbours of vertex 0 at 0.65 and 0.92 mm and the 3.7 against 1.4 collisions in
  +-1 mm are now pointers to the red boxes of chapter 17 (`sec:17_fit`, `sec:17_assoc`), which treat them; P3 split:
  the content (HGC e/gamma, 4D vertices, CICADA, 119 against 118) into Step 1, red 1, the cuts of the HGCAL
  companions and the modules that stay the same into Step 3, red; the bytes per packed candidate of P3 ("29 bytes
  each") moved to Step 1, yellow 1, as the example of what not to quote; P4 (the trigger) into Step 1, red 2. The V1
  opening sentence of the section is Rule D6 and the first paragraph of this companion.
- New boxes (not in V1): Step 1 grey (the last rule decides), yellow 1 (one-event sizes), yellow 2 (the exponent
  format); Step 2 grey (a number in 16 bits), yellow (PUPPI weights truncated); Step 3 yellow (`slimmedJPTJets`).
- Corrected against V1: the RECO job writes `FEVTDEBUGHLT` plus `keepReco`, not `RECOSIM` (V1 section "The event
  content"); the RECO file has 4102 products, not 4079, and `RECOSIM` 650 products, not 646 (649 in a standard job);
  the sizes compared are now the bytes of the numbers and the compressed baskets (4.4 and 4.6 %) instead of
  `edmEventSize` (V1: 20.2 % from 4023.9 kB, made by the `isdigit` bug; 11.5 % from 7048.7 kB since the fix); "29 bytes
  per packed candidate" is the `edmEventSize` value (now 71 bytes of numbers, 17 compressed); the tracks and hits of
  RECOSIM, 880.5 kB in V1, are 3134.6 kB in `edmEventSize`; the v0/v1 ratio
  of the q/p error reaches 1.14 at the 90 % quantile (V1: 1.13); `lostTracks` also accepts any track of high purity
  (`qualsToAutoAccept`; V1 named only the pT, hits and pass-through cuts).
- Fixed since, by the coordinator of the book (14 December 2026): `test/28_MiniAOD/mini_28_MiniAOD.py` read the
  `edmEventSize` columns as integers (`v[1].isdigit()`, line 110) and dropped the 23 products printed in exponent form;
  it reads them as floats now, and `mini_28_MiniAOD.txt`, `ledger_28_MiniAOD.txt` (tag `reco_kB=7048.7`),
  `vectors_28_MiniAOD.txt`, `mini_28_MiniAOD.pdf` and its PNGs were remade from it (the `edmEventSize` and parameter
  outputs were not rerun). The page titles of `test/28_MiniAOD/miniPages_28_MiniAOD.py` ("28.3.1", "28.3.2", "28.3.3",
  the V1 numbering) are now "Step 1:", "Step 2:", "Step 3:". `chapter_29_NanoAOD.tex` cited `sec:28_phase2`; the
  coordinator repoints it to `sec:28_content`.
- Found wrong elsewhere (not edited here): `test/28_MiniAOD/run_28_MiniAOD.sh` header lines 3-7 (the V1 layout
  "28.3.1 ...", "Rule L2"), 14, 31 and 33 ("Rule H", "Rule E" in their V1 meaning).
