# [E+-] Chapter 19, PFCluster: technical companion

The technical companion of `doc/chapter/chapter_19_PFCluster.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis code,
the content of the file the chapter reads, and every number the chapter quotes with its source. All commands are run
from `test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`, `$J` is
`$CMSSW_BASE/src/JitJetSW/Journey`); the release files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the
development branch), written `R=$CMSSW_RELEASE_BASE/src` below, and `P=$R/RecoParticleFlow/PFClusterProducer`. A path
that starts with a package name (`RecoParticleFlow/...`) is relative to `$R`.

What is new here and explained here: the particle-flow rec-hits and their thresholds (`PFRecHitProducer`, the quality
tests, the payloads `EcalPFRecHitThresholds` and `HcalPFCuts`), the seeds (`LocalMaximumSeedFinder`), the topological
clusters (`Basic2DGenericTopoClusterizer`) and the neighbours of the navigators, the Gaussian sharing
(`Basic2DGenericPFlowClusterizer`), the ECAL cluster regression (`PFClusterEMEnergyCorrector`), the merging of the HCAL
depths (`PFMultiDepthClusterizer`), the HF PF rec-hits (`PFHFRecHitCreator`), and the scripts
`19_PFCluster/pfClusters_19_PFCluster.py` and `19_PFCluster/pfPages_19_PFCluster.py`. Explained elsewhere and only
pointed to: the RECO job, `keepReco`, the cell dump (`recoDump_cfg.py`, `plugins/RecoDump.cc`), `recoParams.py`,
`recoCommon.py` and the hard-coded HCAL conditions of Phase-2: `chapter_15_CaloHit.md`; the ECAL selective readout:
`chapter_13_FED.md`; the superclusters built from the ECAL clusters: `chapter_18_Lepton.md`; the PF block that links the
clusters: `chapter_20_PFBlock.md`.

History of the outputs: the files of `test/19_PFCluster/out/` were made on 11 December 2026 and are unchanged by the V2
rewrite (13 December 2026); the V1 version of this chapter (a section of five subsections, a ledger section and an
"Open problems for Phase-2" section) is in the git history, and what moved where is listed at the end. The new numbers of
the V2 boxes come from the copy-pastable blocks of "The numbers".

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>(the RECO job of chapter 15, + keepReco)"] --> num
  cells["15_CaloHit/out/dump_15_CaloHit.root<br/>tree cells: position, pfthr, pfnoise, pfseed"] --> num
  num["19_PFCluster/pfClusters_19_PFCluster.py<br/>(FWLite, common/recoCommon.py, common/recoTruth.py)"] --> ntxt["out/pfclusters_19_PFCluster.txt<br/>out/ledger_19_PFCluster.txt"]
  cfg["15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> ptxt["out/params_19_PFCluster.txt"]
  reco --> pages["19_PFCluster/pfPages_19_PFCluster.py<br/>(common/recoDisplay.py)"]
  cells --> pages
  pages --> pdf["out/pf_19_PFCluster.pdf (6 pages)<br/>pf_19_PFCluster_{threshold,ecal,hcal,ecalcorr,hf,etaphi}_run1_event1.png"]
  reco --> next["chapters 20-29"]
```

No job of its own: the offline reconstruction is one `cmsRun` job, run in chapter 15 (its `cmsDriver.py` command and
configuration are in `chapter_15_CaloHit.md`). The modules of this chapter are the task `particleFlowClusterTask` of
`reconstruction_step` (`RecoParticleFlow/PFClusterProducer/python/particleFlowCluster_cff.py`), after the local
reconstruction of the calorimeters. The event content `FEVTDEBUGHLT` keeps the clusters but not the PF rec-hits (Step 3,
yellow); `keepReco` of `python/recoKeep_cff.py` (called in `test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py`) adds them and
every cluster collection by name. The topological clusters and the neighbours of each PF rec-hit are transient: they
exist only inside `PFClusterProducer`; `pfClusters_19_PFCluster.py` rebuilds them (Step 2).

### How to run

    ./19_PFCluster/run_19_PFCluster.sh

It takes `PU`, `BUNCHES`, `PTHATMIN` and the conditions from `common/jitjet_common.sh`; `RUN=0` or `ANALYZE=0` stop
after the check of the input. Its inputs come through `jitjet_prev 15_CaloHit step7_RECO_15_CaloHit.root` and
`jitjet_prev 15_CaloHit dump_15_CaloHit.root`. It runs the three commands below (a minute in all).

    python3 common/recoParams.py 15_CaloHit/step7_RECO_15_CaloHit_cfg.py particleFlowRecHitECAL \
      particleFlowRecHitHBHE particleFlowRecHitHF particleFlowRecHitHO particleFlowRecHitPS \
      particleFlowClusterECALUncorrected particleFlowClusterECAL particleFlowClusterHBHE particleFlowClusterHCAL \
      particleFlowClusterHF particleFlowClusterHO particleFlowClusterPS > 19_PFCluster/out/params_19_PFCluster.txt
    python3 19_PFCluster/pfClusters_19_PFCluster.py 15_CaloHit/out/step7_RECO_15_CaloHit.root \
      15_CaloHit/out/dump_15_CaloHit.root 19_PFCluster/out/ledger_19_PFCluster.txt > 19_PFCluster/out/pfclusters_19_PFCluster.txt
    python3 19_PFCluster/pfPages_19_PFCluster.py 15_CaloHit/out/step7_RECO_15_CaloHit.root \
      15_CaloHit/out/dump_15_CaloHit.root 19_PFCluster/out/pf_19_PFCluster.pdf "<label>" > 19_PFCluster/out/pf_19_PFCluster.log

### The scripts

| script | what | output |
|---|---|---|
| `common/recoParams.py <cfg> <module>...` | `dumpPython()` of each module after the era and the customisations | `params_19_PFCluster.txt` (789 lines) |
| `19_PFCluster/pfClusters_19_PFCluster.py <reco> <cells> <ledger>` | the numbers of the five steps (sections 1-5 of the output) and the ledger | `pfclusters_19_PFCluster.txt`, `ledger_19_PFCluster.txt` |
| `19_PFCluster/pfPages_19_PFCluster.py <reco> <cells> <pdf> <label>` | the six pages and their PNGs | `pf_19_PFCluster.pdf`, `pf_19_PFCluster_<page>_run1_event1.png` |

The pages of `pf_19_PFCluster.pdf` (ROOT, `Page rot: 90`; check with `pdftoppm -cropbox`): 1 `threshold` (figure
19_threshold, PNG: 2000 points), 2 `ecal` (19_ecal, PNG: an event display), 3 `hcal` (19_hcal, PNG), 4 `ecalcorr`
(19_ecalcorr, included as PDF page 4: a scatter of 201 points), 5 `hf` (19_hf, PNG: two maps), 6 `etaphi` (19_etaphi,
PNG: a map).

### The analysis of the chapter: the display and the ledger (B4)

`pfClusters_19_PFCluster.py`, function `ledger`, writes `ledger_19_PFCluster.txt`: per calorimeter the energy of the
rec-hits of chapter 15, of the PF rec-hits (Step 1), of the PF rec-hits inside a cluster (the others reach no seed, Step
2), and after the ECAL correction (Step 4, the endcap with the preshower energy of its clusters); for the two jets the
E_T within Delta R < 0.4 of the generator jet (`ak4GenJets` of the RECO file; rec-hits and PF rec-hits by cell, clusters
by their position); the counts. HB and HE clusters are counted by the layer of their seed. The display
(`pfPages_19_PFCluster.py`, page `etaphi`): E_T of the corrected ECAL, the merged HCAL, the HF and the HO clusters,
summed in cells of 5 x 5 degrees at the position of each cluster.

### The Phase-2 comparison

The red boxes compare the 2025 RECO configuration of chapter 15 with a Phase-2 process built in python with the era of
the default Phase-2 workflow `Run4D110` (`Phase2C17I13M9`, geometry `ExtendedRun4D110`, as in `chapter_15_CaloHit.md`;
nothing runs, no `cmsDriver.py` is needed). The md5 of `dumpPython()` of the twelve modules of the chapter, which of the
Phase-2 modules are scheduled, and the time chain of Step 4:

```bash
for era in Phase2C17I13M9 Run3_2025; do python3 - $era <<'EOF'
# the PF rec-hit and cluster modules of the RECO job for one era, built in python as cmsDriver.py would build them (nothing runs)
import sys, hashlib, importlib, FWCore.ParameterSet.Config as cms
era = sys.argv[1]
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
mods = ['particleFlowRecHit' + k for k in ('ECAL', 'HBHE', 'HF', 'HO', 'PS')] + ['particleFlowCluster' + k for k in ('ECALUncorrected', 'ECAL', 'HBHE', 'HCAL', 'HF', 'HO', 'PS')]
print('== %s: %s' % (era, ' '.join('%s=%s' % (l[len('particleFlow'):], hashlib.md5(getattr(p, l).dumpPython().encode()).hexdigest()[:8]) for l in mods)))
print('   in the reconstruction: %s' % ' '.join('%s=%s' % (l, l in run) for l in mods + ['particleFlowTimeAssignerECAL', 'ecalBarrelClusterFastTimer', 'particleFlowRecHitHGC', 'particleFlowClusterHGCal', 'pfTICL', 'particleFlowTmpBarrel']))
print('   particleFlowClusterECAL.inputECAL = %s' % p.particleFlowClusterECAL.inputECAL.value())
if hasattr(p, 'ecalBarrelClusterFastTimer'):
    t = p.ecalBarrelClusterFastTimer
    print('   ecalBarrelClusterFastTimer: ebTimeHits %s, resolutionModels %s; ecalDetailedTimeRecHit EBTimeDigiCollection %s' % (
        t.ebTimeHits.value(), [r.modelName.value() for r in t.resolutionModels], p.ecalDetailedTimeRecHit.EBTimeDigiCollection.value()))
print('   particleFlowTmp: %s %s' % (p.particleFlowTmp.type_(), [x.value() if hasattr(x, 'value') else x for x in getattr(p.particleFlowTmp, 'src', [])]))
EOF
done
```

prints

```
== Phase2C17I13M9: RecHitECAL=dfef7830 RecHitHBHE=c49ce803 RecHitHF=6838f656 RecHitHO=8022f739 RecHitPS=ea22faa0 ClusterECALUncorrected=ab56892e ClusterECAL=d193e281 ClusterHBHE=2ae055d4 ClusterHCAL=a3a500d7 ClusterHF=a1038c24 ClusterHO=3b37a2d0 ClusterPS=e33f07b8
   in the reconstruction: particleFlowRecHitECAL=True particleFlowRecHitHBHE=True particleFlowRecHitHF=True particleFlowRecHitHO=True particleFlowRecHitPS=True particleFlowClusterECALUncorrected=True particleFlowClusterECAL=True particleFlowClusterHBHE=True particleFlowClusterHCAL=True particleFlowClusterHF=True particleFlowClusterHO=True particleFlowClusterPS=True particleFlowTimeAssignerECAL=True ecalBarrelClusterFastTimer=True particleFlowRecHitHGC=True particleFlowClusterHGCal=True pfTICL=True particleFlowTmpBarrel=True
   particleFlowClusterECAL.inputECAL = particleFlowTimeAssignerECAL
   ecalBarrelClusterFastTimer: ebTimeHits ecalDetailedTimeRecHit:EcalRecHitsEB, resolutionModels ['PerfectResolutionModel']; ecalDetailedTimeRecHit EBTimeDigiCollection mix:EBTimeDigi
   particleFlowTmp: PFCandidateListMerger ['particleFlowTmpBarrel', 'pfTICL']
== Run3_2025: RecHitECAL=dfef7830 RecHitHBHE=c49ce803 RecHitHF=6838f656 RecHitHO=8022f739 RecHitPS=ea22faa0 ClusterECALUncorrected=ab56892e ClusterECAL=1395d31e ClusterHBHE=2ae055d4 ClusterHCAL=a3a500d7 ClusterHF=a1038c24 ClusterHO=3b37a2d0 ClusterPS=e33f07b8
   in the reconstruction: particleFlowRecHitECAL=True particleFlowRecHitHBHE=True particleFlowRecHitHF=True particleFlowRecHitHO=True particleFlowRecHitPS=True particleFlowClusterECALUncorrected=True particleFlowClusterECAL=True particleFlowClusterHBHE=True particleFlowClusterHCAL=True particleFlowClusterHF=True particleFlowClusterHO=True particleFlowClusterPS=True particleFlowTimeAssignerECAL=False ecalBarrelClusterFastTimer=False particleFlowRecHitHGC=False particleFlowClusterHGCal=False pfTICL=False particleFlowTmpBarrel=False
   particleFlowClusterECAL.inputECAL = particleFlowClusterECALUncorrected
   ecalBarrelClusterFastTimer: ebTimeHits ecalDetailedTimeRecHit:EcalRecHitsEB, resolutionModels ['PerfectResolutionModel']; ecalDetailedTimeRecHit EBTimeDigiCollection mix:EBTimeDigi
   particleFlowTmp: PFProducer []
```

All twelve modules have the same configuration in both eras except `particleFlowClusterECAL` (its input);
`ecalBarrelClusterFastTimer` is defined in both processes but scheduled only in Phase-2 (`in the reconstruction`). The
conditions of the two global tags (`conddb list`, the last IOV of each tag, its insertion date, hash and type):

```bash
python3 - 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1 <<'EOF'
import sys, re, subprocess
# the payloads of chapter 19 in the 2025 and the Phase-2 global tags: record, label, tag, insertion and hash of its last IOV
want = ('EcalPFRecHitThresholdsRcd', 'EcalPFSeedingThresholdsRcd', 'HcalPFCutsRcd', 'EcalLaserAPDPNRatiosRcd', 'EcalSRSettingsRcd', 'GBRDWrapperRcd')
def clean(cmd):
    return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(cmd, capture_output=True, text=True).stdout)
def inserted(tag, cache={}):
    if tag not in cache:
        rows = [l.split() for l in clean(['conddb', 'list', tag]).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)]
        cache[tag] = '%s %s %s' % (rows[-1][1], [w for w in rows[-1] if re.fullmatch(r'[0-9a-f]{40}', w)][0][:8], rows[-1][-1])
    return cache[tag]
for gt in sys.argv[1:]:
    print('==', gt)
    seen = set()
    for l in clean(['conddb', 'list', gt]).splitlines():
        w = l.split()
        if len(w) >= 3 and w[0] in want and (w[0] != 'GBRDWrapperRcd' or w[1].startswith('ecalPFClusterCor2017V2_')):
            seen.add(w[0])
            print('  %-26s %-46s %-50s %s' % (w[0], w[1], w[2], inserted(w[2])))
    print('  records absent: %s' % ', '.join(r for r in want if r not in seen))
EOF
```

prints

```
== 150X_mcRun3_2025_realistic_v1
  EcalLaserAPDPNRatiosRcd    -                                              EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc 2024-11-19 387461fb EcalLaserAPDPNRatios
  EcalPFRecHitThresholdsRcd  -                                              EcalPFRecHitThresholds_34sigma_TL235               2020-05-15 6bf33ca1 EcalCondObjectContainer<float>
  EcalSRSettingsRcd          -                                              EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc        2024-11-05 59c33b07 EcalSRSettings
  EcalSRSettingsRcd          fullReadout                                    EcalSRSettings_fullReadout_v01_mc                  2014-03-14 7e59a8d7 EcalSRSettings
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin1_mean_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin1_mean_25ns   2021-11-29 146c9ad0 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin1_sigma_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin1_sigma_25ns  2021-11-29 319b2ec9 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin2_mean_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin2_mean_25ns   2021-11-29 19002622 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin2_sigma_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin2_sigma_25ns  2021-11-29 4349fe3e GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin3_mean_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin3_mean_25ns   2021-11-29 5a2efe38 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin3_sigma_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin3_sigma_25ns  2021-11-29 00364e40 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_ZS_mean_25ns         ecalPFClusterCorRun3_V0_EB_ZS_mean_25ns            2021-11-29 8509fc9c GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_ZS_sigma_25ns        ecalPFClusterCorRun3_V0_EB_ZS_sigma_25ns           2021-11-29 7ffb8f7d GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin1_mean_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin1_mean_25ns   2021-11-29 0d9bfa2a GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin1_sigma_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin1_sigma_25ns  2021-11-29 97628d73 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin2_mean_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin2_mean_25ns   2021-11-29 d35e5c33 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin2_sigma_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin2_sigma_25ns  2021-11-29 ce3aae04 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin3_mean_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin3_mean_25ns   2021-11-29 61149f69 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin3_sigma_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin3_sigma_25ns  2021-11-29 862ef400 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_ZS_mean_25ns         ecalPFClusterCorRun3_V0_EE_ZS_mean_25ns            2021-11-29 820f0b0a GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_ZS_sigma_25ns        ecalPFClusterCorRun3_V0_EE_ZS_sigma_25ns           2021-11-29 52efa9fe GBRForestD
  HcalPFCutsRcd              -                                              HcalPFCuts_2025_mc                                 2024-11-13 1b6d1aba HcalPFCuts
  records absent: EcalPFSeedingThresholdsRcd
== 150X_mcRun4_realistic_v1
  EcalLaserAPDPNRatiosRcd    -                                              EcalLaserAPDPNRatios_TL1000_upgrade_8deg_mc        2017-05-04 0d5d576c EcalLaserAPDPNRatios
  EcalPFRecHitThresholdsRcd  -                                              EcalPFRecHitThresholds_phase2_mixed                2019-04-18 11b90184 EcalCondObjectContainer<float>
  EcalSRSettingsRcd          -                                              EcalSRSettings_TL1000_upgrade_8deg_mc              2019-04-29 bafda08f EcalSRSettings
  EcalSRSettingsRcd          fullReadout                                    EcalSRSettings_fullReadout_v01_mc                  2014-03-14 7e59a8d7 EcalSRSettings
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin1_mean_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin1_mean_25ns   2021-11-29 146c9ad0 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin1_sigma_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin1_sigma_25ns  2021-11-29 319b2ec9 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin2_mean_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin2_mean_25ns   2021-11-29 19002622 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin2_sigma_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin2_sigma_25ns  2021-11-29 4349fe3e GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin3_mean_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin3_mean_25ns   2021-11-29 5a2efe38 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_Full_ptbin3_sigma_25ns ecalPFClusterCorRun3_V0_EB_Full_ptbin3_sigma_25ns  2021-11-29 00364e40 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_ZS_mean_25ns         ecalPFClusterCorRun3_V0_EB_ZS_mean_25ns            2021-11-29 8509fc9c GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EB_ZS_sigma_25ns        ecalPFClusterCorRun3_V0_EB_ZS_sigma_25ns           2021-11-29 7ffb8f7d GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin1_mean_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin1_mean_25ns   2021-11-29 0d9bfa2a GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin1_sigma_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin1_sigma_25ns  2021-11-29 97628d73 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin2_mean_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin2_mean_25ns   2021-11-29 d35e5c33 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin2_sigma_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin2_sigma_25ns  2021-11-29 ce3aae04 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin3_mean_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin3_mean_25ns   2021-11-29 61149f69 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_Full_ptbin3_sigma_25ns ecalPFClusterCorRun3_V0_EE_Full_ptbin3_sigma_25ns  2021-11-29 862ef400 GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_ZS_mean_25ns         ecalPFClusterCorRun3_V0_EE_ZS_mean_25ns            2021-11-29 820f0b0a GBRForestD
  GBRDWrapperRcd             ecalPFClusterCor2017V2_EE_ZS_sigma_25ns        ecalPFClusterCorRun3_V0_EE_ZS_sigma_25ns           2021-11-29 52efa9fe GBRForestD
  HcalPFCutsRcd              -                                              HcalPFCuts_2023_V1.0_mc                            2023-04-05 35418f79 HcalPFCuts
  records absent: EcalPFSeedingThresholdsRcd
```

## Step 1: the PF rec-hits, a threshold per cell

```mermaid
flowchart LR
  ecal["ecalRecHit:EcalRecHitsEB, EE<br/>(chapter 15)"] --> pfe["particleFlowRecHitECAL<br/>PFRecHitProducer: PFEBRecHitCreator, PFEERecHitCreator<br/>PFRecHitQTestDBThreshold + PFRecHitQTestECAL<br/>navigator PFRecHitECALNavigator"]
  thr[("EcalPFRecHitThresholdsRcd<br/>EcalPFRecHitThresholds_34sigma_TL235")] --> pfe
  hbhe["hbhereco"] --> pfh["particleFlowRecHitHBHE<br/>PFHBHERecHitCreator<br/>PFRecHitQTestHCALThresholdVsDepth (usePFThresholdsFromDB)<br/>navigator PFRecHitHCALDenseIdNavigator"]
  cuts[("HcalPFCutsRcd<br/>HcalPFCuts_2025_mc")] --> pfh
  hf["hfreco"] --> pff["particleFlowRecHitHF<br/>PFHFRecHitCreator (L - S, 2 S, x 1.07 at |ieta| <= 32)<br/>python thresholds 1.2, 1.8 GeV"]
  ho["horeco"] --> pfo["particleFlowRecHitHO<br/>PFRecHitQTestThreshold 0.05 GeV"]
  es["ecalPreshowerRecHit:EcalRecHitsES"] --> pfs["particleFlowRecHitPS<br/>PFRecHitQTestES (the flags of ESRecHitSimAlgo)"]
  pfe --> s2["Step 2"]
  pfh --> s2
  pff --> s2
  pfo --> s2
  pfs --> s2
```

All in `RecoParticleFlow/PFClusterProducer` (`plugins/PFRecHitProducer.cc`, `interface/PFRecHitQTests.h`,
`interface/PFHFRecHitCreator.h`, the `python/particleFlowRecHit*_cfi.py`).

### The commands

    grep -n "usePFThresholdsFromDB\|threshold\|HFCalib29\|cleaningThreshold" 19_PFCluster/out/params_19_PFCluster.txt | head -40
    sed -n 82,84p $P/interface/PFRecHitQTests.h          # ECAL: kept if hit.energy() > threshold of the payload
    sed -n 475,491p $P/interface/PFRecHitQTests.h        # PFRecHitQTestECAL: TT recovered, out of time above 2 GeV, kWeird / kDiWeird
    sed -n 314,323p $P/interface/PFRecHitQTests.h        # HCAL: thres = cutsFromDB ? noiseThreshold() : python; rejected if E < thres
    sed -n 524,540p $P/interface/PFRecHitQTests.h        # PFRecHitQTestES: the preshower flags
    sed -n 1,8p $P/python/particleFlowRecHitHBHE_cfi.py; sed -n 54,69p $P/python/particleFlowRecHitHBHE_cfi.py
    sed -n 4,15p $P/python/particleFlowClusterHBHE_cfi.py; sed -n 138,171p $P/python/particleFlowClusterHBHE_cfi.py
    sed -n 10,36p $P/python/particleFlowRecHitHF_cfi.py
    sed -n 103,171p $P/interface/PFHFRecHitCreator.h     # HF_EM = L - S, HF_HAD = 2 S (S + L), x HFCalib29 at |ieta| <= 32
    sed -n 255,280p $R/RecoLocalCalo/EcalRecAlgos/src/ESRecHitSimAlgo.cc
    sed -n 181,216p $R/CalibCalorimetry/HcalAlgos/src/HcalDbHardcode.cc    # makePFCut (Phase-2)
    sed -n 86,119p $R/SLHCUpgradeSimulations/Configuration/python/aging.py; sed -n 201,229p $R/SLHCUpgradeSimulations/Configuration/python/aging.py
    conddb list HcalPFCuts_2025_mc; conddb dump 1b6d1abaacc48988a98dc3ad099c18003426b00b   # "No XML converter for payload class HcalPFCuts"

`conddb dump` of an `HcalPFCuts` payload tries to build a converter in `$CMSSW_BASE/src/fakeSubSys4pl` and stops; the
values of `HcalPFCuts_2025_mc` are read by the cell dump of chapter 15 (`pfnoise`, `pfseed` of the tree `cells`, from
`HcalPFCutsRcd` in the RECO job).

### Our analysis code

`pfClusters_19_PFCluster.py`, section 1 of its output: each rec-hit of chapter 15 checked against the rule of its
calorimeter (ECAL: `E > pfthr` of the cell dump; HB, HE: `E > pfnoise`, the `noiseThreshold()` of `HcalPFCuts`; HO:
`E > 0.05`), with 0 rec-hits breaking the rule; the `Cleaned` collections (all empty); the Geant4 truth of the signal in
the crystals kept and dropped (`SimFamily` of `common/recoTruth.py`: the `PCaloHit`s of the signal grouped by their
generator particle); the thresholds of the cells with a rec-hit by region and depth; the HF combination emulated from
`hfreco` (`PFHFRecHitCreator.h`, lines 103-171: HF_EM = L - S, HF_HAD = 2 S, or S + L if L - S < 0.4 GeV, times 1.07
for |ieta| <= 32; the fibre cleaning L > 120 GeV and S/L < 0.01, or S > 60 GeV and L/S < 0.1) and compared with
`particleFlowRecHitHF` (identical); the preshower rec-hits counted by the first flag of `PFRecHitQTestES` that rejects
them. Page `threshold` of `pfPages_19_PFCluster.py` draws every ECAL and HB/HE rec-hit against eta with the threshold of
its cell.

## Step 2: seeds and topological clusters

```mermaid
flowchart LR
  pf["PF rec-hits of Step 1<br/>with their neighbours (navigators)"] --> cl["seedCleaners<br/>ECAL: FlagsCleanerECAL (empty list)"]
  cl --> seed["LocalMaximumSeedFinder<br/>ECAL nNeighbours 8; HBHE 4; HF 0"]
  seed --> topo["Basic2DGenericTopoClusterizer<br/>useCornerCells: ECAL, HBHE yes; HF no"]
  cuts[("HcalPFCutsRcd: seedThreshold, noiseThreshold<br/>(usePFThresholdsFromDB, HBHE only)")] --> seed
  cuts --> topo
  topo --> s3["Step 3 (all inside one PFClusterProducer:<br/>particleFlowClusterECALUncorrected, HBHE, HF, HO, PS)"]
  pf --> ours["our rebuild: pfClusters_19_PFCluster.py<br/>ecal_neighbours, hcal_neighbours, rebuild"]
  ours --> check["same seeds, same cells as the PF clusters"]
```

### The commands

    grep -n "nNeighbours\|seedingThreshold\|gatheringThreshold\|useCornerCells\|seedCleaners" 19_PFCluster/out/params_19_PFCluster.txt
    sed -n 96,210p $P/plugins/LocalMaximumSeedFinder.cc        # 132-136 seed threshold from the DB; 140 the cut; 159 case 0 (HF); 171-205 local maximum, masking
    sed -n 78,137p $P/plugins/Basic2DGenericTopoClusterizer.cc # 105-109 gathering threshold from the DB; 124 the 4 or 8 neighbours
    sed -n 221,247p $P/interface/PFHCALDenseIdNavigator.h      # checkSameSubDet: East/West never into another subdetector
    sed -n 4,5p $P/python/particleFlowRecHitECAL_cfi.py        # EB and EE clustered apart
    sed -n 36,63p $P/python/particleFlowClusterECALUncorrected_cfi.py; sed -n 130,140p $P/python/particleFlowClusterECALUncorrected_cfi.py
    sed -n 22,47p $P/plugins/FlagsCleanerECAL.cc
    grep -n "Rcd" $P/plugins/ECALPFSeedCleaner.cc                # EcalPFSeedingThresholdsRcd
    sed -n 66,76p $P/python/particleFlowCluster_cff.py          # the HGCAL task under phase2_hgcal
    sed -n 22,30p $P/python/particleFlowRecHitHGC_cfi.py; sed -n 47,56p $P/python/particleFlowClusterHGC_cfi.py
    sed -n 25,29p $R/DataFormats/HGCalReco/interface/Trackster.h
    sed -n 107,108p $R/RecoHGCal/TICL/python/iterativeTICL_cff.py
    sed -n 45,62p $R/RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py
    sed -n 15,38p $R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py

The parameters (`params_19_PFCluster.txt`): `particleFlowClusterECALUncorrected`: seeds EB 0.23 GeV, EE 0.6 GeV and pT
0.15 GeV, `nNeighbours = 8`; gathering 0.08 / 0.3 GeV, `useCornerCells = True`; `seedCleaners = FlagsCleanerECAL` with
`RecHitFlagsToBeExcluded = []`; `usePFThresholdsFromDB = False`. `particleFlowClusterHBHE`: `nNeighbours = 4`,
`useCornerCells = True`, `usePFThresholdsFromDB = True` (the python seeds 0.125, 0.25, 0.35, 0.35 not read).
`particleFlowClusterHF`: `nNeighbours = 0`, seeds 1.4 GeV, gathering 0.8 GeV, `useCornerCells = False`.
`particleFlowClusterHO`: 0.08, 0.05 GeV; `particleFlowClusterPS`: 0.00012, 0.00006 GeV.

### Our analysis code

`pfClusters_19_PFCluster.py`, section 2: the neighbours as the navigators give them (`ecal_neighbours`: the 8 crystals
around, `EBDetId` / `EEDetId` indices, barrel and endcap apart, ieta jumping from -1 to +1, iphi wrapping at 360;
`hcal_neighbours`: in eta and phi at the same depth, HB and HE apart, cells of 10 degrees above |ieta| 20 (iphi step 2),
returning the 4 nearest and the 8 with the corners); `rebuild`: the PF rec-hits above the seeding threshold in
decreasing energy become seeds if no neighbour (4 in the HCAL, 8 in the ECAL) has more energy, and mask their
neighbours; from each seed a topological cluster grows through the 8 neighbours above the gathering threshold. The
result is compared with the seeds and the cells of `particleFlowClusterECALUncorrected` and `particleFlowClusterHBHE`:
identical (section 2 of the output). The simplification against `LocalMaximumSeedFinder.cc` (lines 181-205, the HCAL
seed masks only neighbours of its own depth on the swiss cross) changes nothing here: the HCAL neighbours of the rebuild
are of the same depth, and the 4 nearest are the cross.

What the border between HB and HE does: the same rebuild with links between HB |ieta| 16 and HE |ieta| 17 of the same
depth (iphi +-1 among the 8 neighbours, the same iphi among the 4):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys
sys.path.insert(0, 'common'); sys.path.insert(0, '19_PFCluster')
import recoCommon as rc
import pfClusters_19_PFCluster as pc
# the HCAL seeds and topological clusters rebuilt as in the release (HB and HE never neighbours), then again with
# same-depth links between HB |ieta| 16 and HE |ieta| 17 (iphi +-1 among the 8 neighbours, same iphi among the 4)
P = pc.PF(sys.argv[1], sys.argv[2]); hits = P.hcal_hits; bj = P.jets['b']
n4, n8 = pc.hcal_neighbours(hits)
seed_cut, gath_cut = (lambda h: not h.E < h.seedthr), (lambda h: h.E >= h.gath)
seed0, topo0 = pc.rebuild(hits, n4, n8, seed_cut, gath_cut)
by = {(h.sub, h.ieta, h.iphi, h.depth): h.i for h in hits}
m4 = [list(x) for x in n4]; m8 = [list(x) for x in n8]
for h in hits:
    if h.sub == 'HB' and abs(h.ieta) == 16:
        for dp in (-1, 0, 1):
            j = by.get(('HE', 17 * (1 if h.ieta > 0 else -1), (h.iphi - 1 + dp) % 72 + 1, h.depth))
            if j is None: continue
            m8[h.i].append(j); m8[j].append(h.i)
            if dp == 0: m4[h.i].append(j); m4[j].append(h.i)
seed1, topo1 = pc.rebuild(hits, m4, m8, seed_cut, gath_cut)
print('as in the release: %d seeds, %d topological clusters; with HB-HE links: %d seeds, %d topological clusters' % (sum(seed0), len(topo0), sum(seed1), len(topo1)))
for i, h in enumerate(hits):
    if seed0[i] != seed1[i]:
        print('  seed %s -> %s: %s (%d,%d,d%d) %.3f GeV' % (seed0[i], seed1[i], h.sub, h.ieta, h.iphi, h.depth, h.E))
t0 = {k: n for n, t in enumerate(topo0) for k in t}
for t in topo1:
    old = sorted({t0[k] for k in t if k in t0})
    inb = sum(hits[k].E for k in t if rc.dr(hits[k].eta, hits[k].phi, bj.eta(), bj.phi()) < 0.4)
    if len(old) > 1 and inb > 0:
        print('  b jet: %d topological clusters (%s) would join into one of %d cells, %.2f GeV (%.2f GeV within Delta R < 0.4)' % (
            len(old), ', '.join('%s %d cells %.2f GeV' % ('/'.join(sorted({hits[k].sub for k in topo0[o]})), len(topo0[o]), sum(hits[k].E for k in topo0[o])) for o in old),
            len(t), sum(hits[k].E for k in t), inb))
# the merged HCAL cluster (particleFlowClusterHCAL, Step 5) of a cell: the one that holds it with the largest fraction
hcal = {}
for m, c in enumerate(P.cl['HCAL']):
    for f in c.recHitFractions():
        d = f.recHitRef().detId()
        if f.fraction() > hcal.get(d, (None, 0.))[1]: hcal[d] = (m, f.fraction())
def merged(k):
    m = hcal[hits[k].d][0]; c = P.cl['HCAL'][m]
    return '%.2f GeV (%s)' % (c.energy(), '+'.join(sorted({pc.LAYER[int(f.recHitRef().layer())] for f in c.recHitFractions()})))
for i, h in enumerate(hits):
    if seed0[i] != seed1[i]:
        g = by.get(('HE', 17 * (1 if h.ieta > 0 else -1), h.iphi, h.depth))
        print('  the changed seed %.3f GeV -> merged HCAL cluster %s; its HE neighbour (%d,%d,d%d) %.3f GeV -> %s' % (
            h.E, merged(i), hits[g].ieta, hits[g].iphi, hits[g].depth, hits[g].E, merged(g)))
for t in topo1:
    old = sorted({t0[k] for k in t if k in t0})
    if len(old) > 1 and any(rc.dr(hits[k].eta, hits[k].phi, bj.eta(), bj.phi()) < 0.4 for k in t):
        for o in old:
            print('  b jet, %s %d cells: seeds %s' % ('/'.join(sorted({hits[k].sub for k in topo0[o]})), len(topo0[o]),
                  ', '.join('(%d,%d,d%d) -> %s' % (hits[k].ieta, hits[k].iphi, hits[k].depth, merged(k)) for k in topo0[o] if seed0[k])))
EOF
```

prints

```
as in the release: 632 seeds, 209 topological clusters; with HB-HE links: 631 seeds, 203 topological clusters
  seed True -> False: HB (16,62,d2) 1.102 GeV
  b jet: 4 topological clusters (HB 4 cells 3.61 GeV, HB 2 cells 1.23 GeV, HE 1 cells 0.89 GeV, HE 11 cells 23.70 GeV) would join into one of 18 cells, 29.44 GeV (28.54 GeV within Delta R < 0.4)
  the changed seed 1.102 GeV -> merged HCAL cluster 6.80 GeV (HB+HE); its HE neighbour (17,62,d2) 1.207 GeV -> 6.80 GeV (HB+HE)
  b jet, HB 4 cells: seeds (-15,49,d2) -> 2.05 GeV (HB), (-16,48,d2) -> 36.77 GeV (HB+HE)
  b jet, HB 2 cells: seeds (-16,45,d2) -> 5.38 GeV (HB+HE)
  b jet, HE 1 cells: seeds (-17,44,d2) -> 5.38 GeV (HB+HE)
  b jet, HE 11 cells: seeds (-18,48,d2) -> 36.77 GeV (HB+HE), (-18,50,d2) -> 29.11 GeV (HB+HE)
```

The changed seed and its HE neighbour end in the same merged HCAL cluster of Step 5 (6.80 GeV, HB and HE), and of
the six seeds of the b jet that the links would join only (-15,49,d2) keeps an HCAL cluster of the barrel alone
(2.05 GeV): `PFMultiDepthClusterizer` joins HB and HE clusters of different depths (Step 5). Whether the alpaka
version of the HLT (`RecoParticleFlow/PFRecHitProducer/plugins/alpaka/PFRecHitTopologyESProducer.cc`, lines 212-215,
no subdetector check) gives HB-HE neighbours was not checked: `HcalTopology::incAIEta` and `decAIEta`
(`Geometry/CaloTopology/src/HcalTopology.cc`, lines 701-770) step from the last HB ring into depth 1 of the HE only, and
the topology cannot be run without `cmsRun`.

## Step 3: the Gaussian sharing, one PF cluster per seed

```mermaid
flowchart LR
  topo["topological clusters of Step 2"] --> pfl["Basic2DGenericPFlowClusterizer<br/>showerSigma: ECAL 1.5, HCAL/HF/HO 10, PS 0.3 cm<br/>excludeOtherSeeds, maxIterations 50, stoppingTolerance 1e-8"]
  pos["positionCalc: Basic2DGenericPFlowPositionCalc<br/>ECAL: ECAL2DPositionCalcWithDepthCorr"] --> pfl
  pfl --> e["particleFlowClusterECALUncorrected (201)"]
  pfl --> h["particleFlowClusterHBHE (632)"]
  pfl --> f["particleFlowClusterHF (1355)"]
  pfl --> o["particleFlowClusterHO (6)"]
  pfl --> p["particleFlowClusterPS (3714)"]
  e --> s4["Step 4"]
  h --> s5["Step 5"]
```

### The commands

    grep -n "showerSigma\|excludeOtherSeeds\|maxIterations\|stoppingTolerance\|minFractionToKeep" 19_PFCluster/out/params_19_PFCluster.txt
    sed -n 206p $P/plugins/Basic2DGenericPFlowClusterizer.cc       # the stopping rule
    sed -n 236,246p $P/plugins/Basic2DGenericPFlowClusterizer.cc   # recHitEnergyNorm from the DB (HBHE)
    sed -n 255,299p $P/plugins/Basic2DGenericPFlowClusterizer.cc   # d2 = |delta|^2 / sigma^2 (259); the fraction (268-273), normalised
    sed -n 323,327p $P/plugins/Basic2DGenericPFlowClusterizer.cc   # minFractionToKeep
    sed -n 1,80p $R/RecoParticleFlow/Configuration/python/RecoParticleFlow_EventContent_cff.py

### Our analysis code

`pfClusters_19_PFCluster.py`, section 3: the fractions of `recHitFractions()` of every PF cluster, their sum per PF
rec-hit (1 to 1e-6), the energy of every cluster against the sum of fraction times energy; the two ECAL topological
clusters with two seeds crystal by crystal with the Geant4 signal by particle (table 19_share); the HCAL example of the
b jet. The yellow box of this step, the references of the fractions in a file without the PF rec-hits, is checked by the
block in "The numbers".

## Step 4: the ECAL cluster corrections

```mermaid
flowchart LR
  unc["particleFlowClusterECALUncorrected"] --> cor["particleFlowClusterECAL<br/>CorrectedECALPFClusterProducer<br/>PFClusterEMEnergyCorrector"]
  ps["particleFlowClusterPS"] --> cor
  sr["ecalDigis: EBSrFlags, EESrFlags<br/>(the selective readout, chapter 13)"] --> cor
  gbr[("GBRDWrapperRcd: ecalPFClusterCor2017V2_*_25ns<br/>-> ecalPFClusterCorRun3_V0_* (2021-11-29)")] --> cor
  cor --> s5["the PF block (chapter 20), the superclusters (chapter 18)"]
  t["Phase-2 only: ecalBarrelClusterFastTimer -> particleFlowTimeAssignerECAL"] -.-> cor
```

### The commands

    grep -n "applyMVACorrections\|srfAwareCorrection\|maxPtForMVAEvaluation\|inputECAL\|inputPS" 19_PFCluster/out/params_19_PFCluster.txt
    sed -n 1,13p $P/python/particleFlowClusterECAL_cff.py         # 90 GeV, then 300 and srfAware under run2_ECAL_2016 | 2017
    sed -n 20,36p $P/src/PFClusterEMEnergyCorrector.cc             # the bounds -0.336, 0.916
    sed -n 110,128p $P/src/PFClusterEMEnergyCorrector.cc           # the labels ecalPFClusterCor2017V2_*
    sed -n 297,440p $P/src/PFClusterEMEnergyCorrector.cc           # pT cap 306-309, reducedHits 311-314, SR flag 334-349, categories 366-378, inputs 391-404, ecor 426-428
    sed -n 78,90p $P/python/particleFlowCluster_cff.py; sed -n 5,8p $P/python/particleFlowClusterTimeAssigner_cfi.py
    sed -n 161,189p $R/RecoParticleFlow/PFSimProducer/plugins/EcalBarrelClusterFastTimer.cc; sed -n 76p $R/RecoParticleFlow/PFSimProducer/plugins/EcalBarrelClusterFastTimer.cc
    sed -n 1,8p $R/SimCalorimetry/EcalSimProducers/python/ecalTimeDigiParameters_cff.py
    sed -n 1,11p $R/SimTracker/TrackAssociation/plugins/PerfectResolutionModel.cc
    sed -n 25,27p $R/SimCalorimetry/EcalSelectiveReadoutProducers/python/ecalDigis_cfi.py

### Our analysis code

`pfClusters_19_PFCluster.py`, section 4: per ECAL cluster the raw energy (`particleFlowClusterECALUncorrected`), the
preshower energy of its associated clusters (the `edm::Ptr` pairs of `particleFlowClusterECAL`), the corrected energy,
the response = corrected / (raw + preshower), and the category from the selective-readout flag of the tower of the seed
(`ecalDigis`; ZS if bit 0 set and bit 1 not, else FR by the pT of the cluster: < 2.5, 2.5-6, >= 6 GeV, as
`PFClusterEMEnergyCorrector.cc`, lines 366-378); the clusters of the b jet with the Geant4 signal in their crystals and
their main particle. Page `ecalcorr` draws the response against the raw energy (figure 19_ecalcorr, PDF page 4).

## Step 5: the HCAL depths, the HF, the HO and the preshower

```mermaid
flowchart LR
  hbhe["particleFlowClusterHBHE<br/>(one cluster per seed and depth)"] --> hcal["particleFlowClusterHCAL<br/>PFMultiDepthClusterizer<br/>nSigmaEta = nSigmaPhi = 2"]
  hf["particleFlowRecHitHF"] --> hfc["particleFlowClusterHF<br/>nNeighbours 0: every PF rec-hit above 1.4 GeV a seed"]
  ho["particleFlowRecHitHO"] --> hoc["particleFlowClusterHO"]
  ps["particleFlowRecHitPS"] --> psc["particleFlowClusterPS<br/>(tied to the EE clusters in Step 4)"]
  hcal --> blk["the PF block, chapter 20"]
  hfc --> blk
  hoc --> blk
  psc --> blk
```

### The commands

    grep -n -A3 "nSigmaEta\|minFractionToKeep" 19_PFCluster/out/params_19_PFCluster.txt | head -20
    sed -n 88,92p $P/plugins/PFMultiDepthClusterizer.cc     # nSigmaEta, nSigmaPhi squared
    sed -n 146,255p $P/plugins/PFMultiDepthClusterizer.cc   # widths (at least 0.1) 146-168; links 170-204 (185: not the same layer); prune 206-255
    sed -n 30,110p $P/python/particleFlowClusterHF_cfi.py
    sed -n 557,576p $P/interface/PFRecHitQTests.h           # PFRecHitQTestHCALCalib29: |ieta| == 29 only
    grep -n "HFCalib_\|<= 32" $P/interface/PFHFRecHitCreator.h
    sed -n 41,65p $R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py   # Phase-2: TRACK:HFEM, TRACK:HFHAD (chapter 20)

### Our analysis code

`pfClusters_19_PFCluster.py`, section 5: the HBHE depth clusters against the merged HCAL clusters (the energy, the depths
each holds), the clusters of the two jets by their position (Delta R < 0.4), the HF_EM and HF_HAD clusters, the HO and
preshower clusters, and the preshower-ECAL association. Pages `hcal` (the b jet: towers, depth clusters, merged
clusters) and `hf` (the HF_EM and HF_HAD PF rec-hits of the side of the bbar jet).

## The output file

No file of its own: the chapter reads `15_CaloHit/out/step7_RECO_15_CaloHit.root` (`chapter_15_CaloHit.md`, "The output
file": 56.6 MB, 4106 products, 866 of the process `RECO`). Its products of this chapter, with the compressed size for our
event and the statement that keeps them (`FEVTDEBUGHLT` alone, or `keepReco`; the last `keep`/`drop` statement of
`FEVTDEBUGHLTEventContent` that matches decides):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, ROOT
# the products of chapter 19 in the RECO file: compressed size, and whether FEVTDEBUGHLT alone would keep them
from Configuration.EventContent.EventContent_cff import FEVTDEBUGHLTEventContent as F
import fnmatch
def kept(n):   # the last matching statement wins, as in the PoolOutputModule
    st = None
    for c in F.outputCommands:
        w = c.split()
        if fnmatch.fnmatch(n.rstrip('.'), w[1]): st = (w[0] == 'keep')
    return st
tf = ROOT.TFile.Open(sys.argv[1]); t = tf.Get('Events')
rows = []
for b in t.GetListOfBranches():
    n = b.GetName()
    if ('_particleFlowRecHit' in n or '_particleFlowCluster' in n) and n.endswith('_RECO.'):
        rows.append((b.GetZipBytes('*') / 1024., n, kept(n)))
for kb, n, k in sorted(rows, reverse=True):
    print('  %7.1f kB  %-70s %s' % (kb, n, 'FEVTDEBUGHLT' if k else 'keepReco'))
print('  %d products, %.1f kB' % (len(rows), sum(r[0] for r in rows)))
EOF
```

prints

```
    161.0 kB  recoPFClusters_particleFlowClusterHBHE__RECO.                          keepReco
    147.9 kB  recoPFClusters_particleFlowClusterHCAL__RECO.                          FEVTDEBUGHLT
    145.2 kB  recoPFClusters_particleFlowClusterPS__RECO.                            FEVTDEBUGHLT
     57.7 kB  recoPFClusters_particleFlowClusterHF__RECO.                            FEVTDEBUGHLT
     51.0 kB  recoPFRecHits_particleFlowRecHitPS__RECO.                              keepReco
     17.2 kB  recoPFRecHits_particleFlowRecHitHBHE__RECO.                            keepReco
     14.9 kB  recoPFRecHits_particleFlowRecHitHF__RECO.                              keepReco
      9.0 kB  recoPFClusters_particleFlowClusterECAL__RECO.                          FEVTDEBUGHLT
      7.5 kB  recoPFClusters_particleFlowClusterECALUncorrected__RECO.               keepReco
      2.9 kB  recoPFRecHits_particleFlowRecHitECAL__RECO.                            keepReco
      0.7 kB  recoPFClusters_particleFlowClusterHO__RECO.                            FEVTDEBUGHLT
      0.7 kB  ulongrecoPFClusteredmPtrstdpairs_particleFlowClusterECAL__RECO.        keepReco
      0.4 kB  recoPFRecHits_particleFlowRecHitHO__RECO.                              keepReco
      0.3 kB  recoPFRecHits_particleFlowRecHitHBHE_Cleaned_RECO.                     FEVTDEBUGHLT
      0.3 kB  recoPFRecHits_particleFlowRecHitECAL_Cleaned_RECO.                     FEVTDEBUGHLT
      0.3 kB  recoPFRecHits_particleFlowRecHitPS_Cleaned_RECO.                       FEVTDEBUGHLT
      0.3 kB  recoPFRecHits_particleFlowRecHitHO_Cleaned_RECO.                       FEVTDEBUGHLT
      0.3 kB  recoPFRecHits_particleFlowRecHitHF_Cleaned_RECO.                       FEVTDEBUGHLT
  18 products, 617.6 kB
```

| product | what | step |
|---|---|---|
| `recoPFRecHits_particleFlowRecHit{ECAL,HBHE,HF,HO,PS}` | the PF rec-hits, with their neighbours (transient: not stored); `Cleaned`: those removed by the cleaning (all empty here) | 1 |
| `recoPFClusters_particleFlowClusterECALUncorrected`, `HBHE` | one PF cluster per seed, the cells with `recHitFractions()` | 2, 3 |
| `recoPFClusters_particleFlowClusterECAL`, the `edm::Ptr` pairs | the corrected ECAL clusters and their preshower clusters | 4 |
| `recoPFClusters_particleFlowClusterHCAL`, `HF`, `HO`, `PS` | the HBHE clusters merged over the depths; the HF, HO, preshower clusters | 3, 5 |
| `ecalRecHit`, `ecalPreshowerRecHit`, `hbhereco`, `hfreco`, `horeco` | the rec-hits of chapter 15 | 1 |
| `ecalDigis` (`EBSrFlags`, `EESrFlags`) | the selective-readout flag of each tower: the category of the regression | 4 |
| `g4SimHits:EcalHitsEB`, `EcalHitsEE`, `SimTracks` (`SIMFULL`) | the Geant4 truth of the signal in the crystals | 1, 3, 4 |

## The numbers

The files: `19_PFCluster/out/pfclusters_19_PFCluster.txt` (N, with its section number), `ledger_19_PFCluster.txt` (L),
`params_19_PFCluster.txt` (P), `pf_19_PFCluster.log`; the blocks below and above; the cell dump of chapter 15. N in full:

```
== pfClusters_19_PFCluster: the particle-flow rec-hits and clusters of the event 1:1:1, the mixed event
bbar jet (generator): pt 115.9 eta -3.746 phi 1.008 E 2457.4
b    jet (generator): pt 117.8 eta -1.589 phi -2.084 E 301.0

-- 1. The particle-flow rec-hits (particleFlowRecHitECAL, HBHE, HF, HO, PS): which rec-hits of chapter 15 become PF rec-hits
   rule: ECAL kept if E > the threshold of the crystal (EcalPFRecHitThresholds of the global tag); HB/HE kept if E > the noise threshold of the cell (HcalPFCuts, usePFThresholdsFromDB = True); HO if E > 0.05 GeV; rec-hits that break the rule: 0
   PF rec-hits removed by the cleaning (the "Cleaned" collections): ECAL 0, HBHE 0, HF 0, HO 0, PS 0
        rechit         E      E_T |     PF         E      E_T |   drop         E      E_T    % E
   EB      759    172.27   125.98 |    160    124.35    90.42 |    599     47.92    35.56  27.8%
   EE      623    439.49   109.47 |     80    165.74    53.48 |    543    273.75    55.99  62.3%
   HB     2518    660.58   478.59 |    259    268.98   178.67 |   2259    391.60   299.93  59.3%
   HE     4448   2690.31   512.05 |   1802   2513.91   461.34 |   2646    176.40    50.71   6.6%
   HO       11      2.21     1.70 |      8      2.21     1.71 |      3     -0.00    -0.00  -0.1%
   ECAL: the signal (Geant4 energy of the signal particles in the crystals, no pileup) in the kept and the dropped crystals, and the rec-hit energy kept and dropped [GeV]:
     EB                     signal kept   17.77 dropped   2.84
     EB |eta| <1.479        signal kept   17.77 dropped   2.84 | rec-hits kept  124.35 dropped   47.92
     EE                     signal kept   67.48 dropped  35.26
     EE |eta| 1.479-2.0     signal kept   65.30 dropped  26.46 | rec-hits kept  115.96 dropped   58.63
     EE |eta| 2.0-2.5       signal kept    2.17 dropped   6.63 | rec-hits kept   49.78 dropped  101.05
     EE |eta| >2.5          signal kept    0.00 dropped   2.17 | rec-hits kept    0.00 dropped  114.06
     b jet EB               signal kept    6.66 dropped   0.64 | rec-hits kept    7.16 dropped    1.75
     b jet EE               signal kept   62.30 dropped  22.49 | rec-hits kept   66.85 dropped   22.84
   the thresholds of the cells with a rec-hit (cell dump of chapter 15):
     EB |eta| 0.000-1.5: 759 crystals, threshold min 0.331, median 0.357, max 0.485 GeV
     EE |eta| 1.479-2.0: 422 crystals, threshold min 0.248, median 0.693, max 1.967 GeV
     EE |eta| 2.000-2.5: 135 crystals, threshold min 1.254, median 2.989, max 13.095 GeV
     EE |eta| 2.500-3.0: 66 crystals, threshold min 2.361, median 11.457, max 54.226 GeV
     HB depth 1: rec-hit threshold 0.60 GeV, seed 1.000 GeV, |ieta| 1-15
     HB depth 1: rec-hit threshold 1.20 GeV, seed 1.500 GeV, |ieta| 16
     HB depth 2: rec-hit threshold 0.40 GeV, seed 0.600 GeV, |ieta| 1-16
     HB depth 3: rec-hit threshold 0.40 GeV, seed 0.600 GeV, |ieta| 1-16
     HB depth 4: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 1-15
     HE depth 1: rec-hit threshold 0.20 GeV, seed 0.300 GeV, |ieta| 18-29
     HE depth 2: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-29
     HE depth 2: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 17
     HE depth 3: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-29
     HE depth 3: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 17
     HE depth 4: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-28
     HE depth 4: rec-hit threshold 0.50 GeV, seed 0.800 GeV, |ieta| 16
     HE depth 5: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 18-28
     HE depth 6: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 19-28
     HE depth 7: rec-hit threshold 0.30 GeV, seed 0.500 GeV, |ieta| 26-28
   HF (PFHFRecHitCreator): rec-hits 1728 (long 864, short 864), 40617.7 GeV; above the threshold (1.2 GeV long, 1.8 GeV short): 1477, 40559.8 GeV; below: 251, 57.89 GeV
     the long (L) and the short (S) fibre of a tower combined: HF_EM = L - S, HF_HAD = 2 S (S + L if L - S < 0.4 GeV), times 1.07 for |ieta| <= 32
     emulated: HF_EM 680 hits 15056.93 GeV, HF_HAD 693 hits 25769.40 GeV; in the file: HF_EM 680 hits 15056.93 GeV, HF_HAD 693 hits 25769.40 GeV
     the energy, step by step: rec-hits 40617.7 GeV; above the thresholds 40559.8 GeV (57.9 dropped); combined (L + S is kept: L - S plus 2 S), without the factor 1.07: 40559.8 GeV; hits removed by the fibre cleaning (L > 120 GeV and S/L < 0.01, or S > 60 GeV and L/S < 0.1): 0; with the factor 1.07 (|ieta| 29-32): 40826.3 GeV (+266.6)
   PS: rec-hits 18287, of them 18287 with E > 0 (4.9674 GeV); PF rec-hits: PS1 2598 (0.9503 GeV), PS2 2697 (1.0077 GeV)
     PFRecHitQTestES (topologicalCleaning): the rec-hits by the first flag of the pulse shape that rejects them: kESBadRatioFor23Upper 6398 (1.3763 GeV), kept 5295 (1.9580 GeV), kESBadRatioFor12 3838 (0.9356 GeV), kESBadRatioFor23Lower 1369 (0.1743 GeV), kESTS3Largest 1329 (0.4563 GeV), kESTS13Sigmas 54 (0.0664 GeV), kESDead 4 (0.0004 GeV)
   the jets: E_T of the rec-hits and of the PF rec-hits within Delta R < 0.4 of the generator jet [GeV]
     b    EB 4.01 -> 3.22  EE 34.89 -> 26.27  HB 3.91 -> 3.25  HE 31.30 -> 29.49
     bbar HF 152.92 -> 152.14

-- 2. Seeds and topological clusters (rebuilt from the PF rec-hits; checked against the PF clusters)
   ECAL: PF rec-hits 240; seeds rebuilt 201, PF clusters 201, same seeds: True; topological clusters 199; hits in them 238, in PF clusters 238, same hits: True
     seeds per topological cluster: 1: 197, 2: 2
     PF rec-hits in no cluster (no seed in reach): 2, 0.84 GeV: EE 0.338 GeV, EE 0.501 GeV
     hits above the seeding threshold 235, seeds 201 (the others have a neighbour with more energy)
     EE: 80 PF rec-hits, 0 above 0.6 GeV but below pT 0.15 GeV
     a large one: 2 seeds, 9 hits, 25.4 GeV, eta -1.59..-1.54, phi -2.09..-1.99, depths [1]
     a large one: 2 seeds, 7 hits, 11.8 GeV, eta -1.64..-1.57, phi -1.98..-1.92, depths [1]
     b jet: 13 topological clusters reach into it, with 15 seeds, 32 hits, 74.0 GeV
   HBHE: PF rec-hits 2061; seeds rebuilt 632, PF clusters 632, same seeds: True; topological clusters 209; hits in them 1916, in PF clusters 1916, same hits: True
     seeds per topological cluster: 1: 171, 2: 20, 3: 2, 4: 1, 6: 1, 7: 1, 9: 1, 10: 2, 11: 1, 16: 2, 20: 1, 24: 1, 37: 1, 54: 1, 61: 1, 63: 1, 67: 1
     PF rec-hits in no cluster (no seed in reach): 145, 80.98 GeV (HB 120 hits 71.00 GeV, HE 25 hits 9.98 GeV)
       by depth: HB 1: 40, HB 2: 32, HB 3: 28, HB 4: 20, HE 1: 4, HE 2: 7, HE 3: 6, HE 4: 5, HE 5: 1, HE 6: 1, HE 7: 1
     hits above the seeding threshold 1598, seeds 632 (the others have a neighbour with more energy)
     a large one: 67 seeds, 267 hits, 383.1 GeV, eta 1.61..2.93, phi -3.05..3.05, depths [1]
     a large one: 63 seeds, 305 hits, 443.2 GeV, eta -2.93..-1.61, phi -3.05..3.05, depths [1]
     a large one: 61 seeds, 221 hits, 274.2 GeV, eta 1.61..2.93, phi -3.05..3.05, depths [2]
     b jet: 14 topological clusters reach into it, with 188 seeds, 749 hits, 1168.7 GeV
   HF: PF rec-hits 1373, PF clusters (= seeds) 1355, hits in no cluster 6 (4.74 GeV)
   HO: PF rec-hits 8, PF clusters (= seeds) 6, hits in no cluster 1 (0.07 GeV)
   PS: PF rec-hits 5295, PF clusters (= seeds) 3714, hits in no cluster 718 (0.11 GeV)
     HF: every PF rec-hit above 1.4 GeV is a seed (nNeighbours = 0: no local-maximum condition); the topological growth takes the four nearest cells above 0.8 GeV

-- 3. Sharing the energy between the seeds of a topological cluster (Basic2DGenericPFlowClusterizer)
   f_ij = E_i exp(-d_ij^2 / 2 sigma^2) / sum_k E_k exp(-d_kj^2 / 2 sigma^2), iterated with the positions of the clusters until they move by less than the tolerance; sigma = 1.5 cm (ECAL), 10.0 cm (HCAL), 10.0 cm (HF), 0.3 cm (PS); a seed keeps all of its own energy (excludeOtherSeeds)
   ECAL: hits in clusters 238, shared by two or more clusters 8 (10.0 of 289.2 GeV); sum of the fractions of a hit: 1.000000 to 1.000000; energy of the clusters 289.25 GeV = sum of fraction x energy 289.25 GeV
   HBHE: hits in clusters 1916, shared by two or more clusters 1198 (1244.2 of 2701.9 GeV); sum of the fractions of a hit: 1.000000 to 1.000000; energy of the clusters 2701.90 GeV = sum of fraction x energy 2701.90 GeV
   HF: hits in clusters 1367, shared by two or more clusters 12 (13.0 of 40821.6 GeV); sum of the fractions of a hit: 0.999999 to 1.000000; energy of the clusters 40821.59 GeV = sum of fraction x energy 40821.59 GeV
   ECAL topological cluster with 2 seeds, 9 crystals, 25.40 GeV: crystals (ix, iy), E [GeV], the fractions given to S1 (28,11), S2 (31,7); the signal in the crystal (Geant4) by particle
     the main particle of each seed crystal (Geant4): S1: pdg 22 E 3.6 GeV from 111 <- 5 <- -2, S2: pdg 22 E 44.3 GeV from 111 <- 10421 <- -521
     (31,7) seed  8.385 GeV: S1 0.000  S2 1.000 | signal 7.882: of S1 0.000, of S2 7.799, other 0.083 (pdg 310 E 20.6: 0.081, pdg 22 E 9.4: 0.002)
     (30,8)       4.080 GeV: S1 0.000  S2 1.000 | signal 4.129: of S1 0.000, of S2 2.724, other 1.404 (pdg 310 E 20.6: 1.403, pdg 22 E 9.4: 0.001)
     (30,7)       3.404 GeV: S1 0.000  S2 1.000 | signal 3.485: of S1 0.000, of S2 2.790, other 0.696 (pdg 310 E 20.6: 0.689, pdg 310 E 338.5: 0.007)
     (29,8)       2.865 GeV: S1 0.000  S2 1.000 | signal 2.934: of S1 0.002, of S2 2.892, other 0.040 (pdg 310 E 20.6: 0.039, pdg 22 E 9.4: 0.001)
     (28,11) seed  2.861 GeV: S1 1.000  S2 0.000 | signal 2.602: of S1 2.535, of S2 0.009, other 0.058 (pdg 22 E 15.6: 0.046, pdg 310 E 20.6: 0.011)
     (31,8)       2.144 GeV: S1 0.000  S2 1.000 | signal 2.029: of S1 0.000, of S2 1.963, other 0.066 (pdg 310 E 20.6: 0.065, pdg 22 E 9.4: 0.001)
     (27,10)       0.577 GeV: S1 1.000  S2 0.000 | signal 0.680: of S1 0.034, of S2 0.624, other 0.023 (pdg 310 E 20.6: 0.021, pdg 211 E 32.6: 0.001)
     (28,8)       0.562 GeV: S1 0.025  S2 0.975 | signal 0.370: of S1 0.002, of S2 0.335, other 0.032 (pdg 310 E 20.6: 0.032)
     (28,9)       0.525 GeV: S1 1.000  S2 0.000 | signal 0.435: of S1 0.006, of S2 0.408, other 0.020 (pdg 310 E 20.6: 0.018, pdg 211 E 32.6: 0.001)
     cluster S1: E 3.976 GeV (seed 2.861), eta -1.580, phi -2.084, 5 crystals
     cluster S2: E 21.426 GeV (seed 8.385), eta -1.557, phi -2.012, 7 crystals
   ECAL topological cluster with 2 seeds, 7 crystals, 11.80 GeV: crystals (ix, iy), E [GeV], the fractions given to S1 (34,7), S2 (34,10); the signal in the crystal (Geant4) by particle
     the main particle of each seed crystal (Geant4): S1: pdg 22 E 44.3 GeV from 111 <- 10421 <- -521, S2: pdg 22 E 9.4 GeV from 111 <- 5 <- -2
     (34,10) seed  4.550 GeV: S1 0.000  S2 1.000 | signal 4.517: of S1 0.002, of S2 4.495, other 0.019 (pdg 310 E 20.6: 0.012, pdg 22 E 7.9: 0.006)
     (33,10)       1.706 GeV: S1 0.000  S2 1.000 | signal 1.971: of S1 0.041, of S2 1.907, other 0.022 (pdg 310 E 20.6: 0.021, pdg 11 E 10.9: 0.001)
     (34,9)       1.531 GeV: S1 0.023  S2 0.977 | signal 1.273: of S1 0.007, of S2 1.233, other 0.033 (pdg 22 E 7.9: 0.033, pdg 310 E 20.6: 0.000)
     (34,7) seed  1.169 GeV: S1 1.000  S2 0.000 | signal 1.297: of S1 1.217, of S2 0.006, other 0.074 (pdg 22 E 7.9: 0.074, pdg 11 E 10.9: 0.001)
     (35,8)       1.128 GeV: S1 0.997  S2 0.003 | signal 0.876: of S1 0.055, of S2 0.023, other 0.798 (pdg 22 E 7.9: 0.798)
     (35,10)       1.086 GeV: S1 0.000  S2 1.000 | signal 0.219: of S1 0.004, of S2 0.214, other 0.001 (pdg 22 E 7.9: 0.001, pdg 11 E 10.9: 0.000)
     (34,8)       0.633 GeV: S1 0.987  S2 0.013 | signal 0.584: of S1 0.050, of S2 0.031, other 0.502 (pdg 22 E 7.9: 0.502)
     cluster S1: E 2.953 GeV (seed 1.169), eta -1.591, phi -1.930, 6 crystals
     cluster S2: E 8.849 GeV (seed 4.550), eta -1.631, phi -1.955, 6 crystals
   the b jet, a topological cluster of the HCAL: 2 seeds, 11 cells, 23.70 GeV, depth [2]
   the b jet, a topological cluster of the HCAL: 2 seeds, 4 cells, 3.61 GeV, depth [2]
   the b jet, a topological cluster of the HCAL: 2 seeds, 4 cells, 2.95 GeV, depth [4]
   worked example (the first above): cells (ieta, iphi, depth), E [GeV], the fractions given to the seeds S1 (-18,48,2), S2 (-18,50,2)
     (-18,48,2) seed 9.521 GeV: S1 1.000  S2 0.000
     (-19,48,2)      4.098 GeV: S1 1.000  S2 0.000
     (-18,47,2)      2.939 GeV: S1 1.000  S2 0.000
     (-20,48,2)      1.841 GeV: S1 1.000  S2 0.000
     (-17,47,2)      1.599 GeV: S1 1.000  S2 0.000
     (-20,49,2)      0.848 GeV: S1 0.985  S2 0.015
     (-18,50,2) seed 0.741 GeV: S1 0.000  S2 1.000
     (-17,51,2)      0.664 GeV: S1 0.000  S2 1.000
     (-18,51,2)      0.554 GeV: S1 0.000  S2 1.000
     (-18,49,2)      0.541 GeV: S1 0.952  S2 0.048
     (-18,46,2)      0.351 GeV: S1 1.000  S2 0.000
     cluster S1: E 21.700 GeV (seed 9.521), eta -1.548, phi -2.155, 10 cells
     cluster S2: E 1.998 GeV (seed 0.741), eta -1.523, phi -1.928, 7 cells

-- 4. The ECAL cluster corrections (particleFlowClusterECAL, CorrectedECALPFClusterProducer, PFClusterEMEnergyCorrector)
   EB: 141 clusters, raw 124.35 GeV, preshower 0.000 GeV, corrected 156.13 GeV (+31.78 GeV, +25.6%)
     categories (selective-readout flag of the seed tower, then pT): FR pT 2.5-6 1, FR pT<2.5 19, ZS 121
     raw E    0-  1 GeV: 108 clusters, response exp(mean) 1.257 (1.249 to 1.330)
     raw E    1-  2 GeV:  26 clusters, response exp(mean) 1.262 (1.241 to 1.330)
     raw E    2-  5 GeV:   7 clusters, response exp(mean) 1.237 (1.228 to 1.258)
   EE: 60 clusters, raw 164.90 GeV, preshower 0.084 GeV, corrected 201.05 GeV (+36.15 GeV, +21.9%)
     categories (selective-readout flag of the seed tower, then pT): FR pT 2.5-6 2, FR pT<2.5 8, FR pT>6 1, ZS 49
     raw E    0-  1 GeV:  12 clusters, response exp(mean) 1.258 (1.251 to 1.267)
     raw E    1-  2 GeV:  24 clusters, response exp(mean) 1.257 (1.250 to 1.268)
     raw E    2-  5 GeV:  19 clusters, response exp(mean) 1.254 (1.228 to 1.268)
     raw E    5- 10 GeV:   3 clusters, response exp(mean) 1.225 (1.165 to 1.258)
     raw E   10-100 GeV:   2 clusters, response exp(mean) 1.113 (1.090 to 1.135)
   the b jet: the ECAL clusters within Delta R < 0.4 (raw, preshower, flag, response, corrected; the signal of Geant4 in its crystals, weighted by the fractions; its main particle: pdg, generator energy, its ECAL energy in Geant4)
     EE E  21.43 ps 0.000 flag 3 FR pT>6     resp 1.090 ->  23.35 | eta -1.557 phi -2.012 hits  7 | signal  20.82; main pdg 22 E_gen 44.3 (18.50 here of 39.45 in the ECAL), from 111 <- 10421 <- -521
     EE E  13.64 ps 0.000 flag 3 FR pT 2.5-6 resp 1.135 ->  15.48 | eta -1.636 phi -2.110 hits  1 | signal  12.78; main pdg 22 E_gen 15.6 (12.70 here of 15.33 in the ECAL), from 111 <- 5 <- -2
     EE E   8.85 ps 0.000 flag 3 FR pT 2.5-6 resp 1.165 ->  10.31 | eta -1.631 phi -1.955 hits  6 | signal   7.96; main pdg 22 E_gen 9.4 (7.82 here of 9.03 in the ECAL), from 111 <- 5 <- -2
     EE E   4.90 ps 0.000 flag 3 FR pT<2.5   resp 1.228 ->   6.02 | eta -1.571 phi -2.276 hits  3 | signal   4.77; main pdg 22 E_gen 44.3 (4.73 here of 39.45 in the ECAL), from 111 <- 10421 <- -521
     EE E   4.56 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   5.70 | eta -1.560 phi -2.177 hits  2 | signal   4.18; main pdg 22 E_gen 44.3 (4.15 here of 39.45 in the ECAL), from 111 <- 10421 <- -521
     EB E   4.22 ps 0.000 flag 3 FR pT<2.5   resp 1.230 ->   5.19 | eta -1.423 phi -2.305 hits  2 | signal   4.45; main pdg 22 E_gen 5.2 (4.45 here of 5.15 in the ECAL), from 111 <- 5 <- -2
     EE E   3.98 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   4.97 | eta -1.580 phi -2.084 hits  5 | signal   3.73; main pdg 22 E_gen 3.6 (2.58 here of 3.46 in the ECAL), from 111 <- 5 <- -2
     EE E   2.95 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   3.69 | eta -1.591 phi -1.930 hits  6 | signal   2.78; main pdg 22 E_gen 7.9 (1.37 here of 5.85 in the ECAL), from 111 <- 5 <- -2
     EE E   2.83 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   3.54 | eta -1.522 phi -2.145 hits  2 | signal   2.68; main pdg 211 E_gen 32.6 (2.67 here of 3.45 in the ECAL), from 213 <- 421 <- 10421
     EE E   1.26 ps 0.001 flag 1 ZS          resp 1.260 ->   1.59 | eta -1.697 phi -1.805 hits  1 | signal   0.11; main pdg 310 E_gen 20.6 (0.08 here of 10.15 in the ECAL), from -311 <- -323 <- 421
     EE E   1.24 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   1.55 | eta -1.602 phi -2.039 hits  1 | signal   1.64; main pdg 310 E_gen 20.6 (1.58 here of 10.15 in the ECAL), from -311 <- -323 <- 421
     EE E   1.22 ps 0.000 flag 3 FR pT<2.5   resp 1.250 ->   1.52 | eta -1.589 phi -1.802 hits  1 | signal   0.87; main pdg 22 E_gen 7.9 (0.86 here of 5.85 in the ECAL), from 111 <- 5 <- -2
     EB E   1.06 ps 0.000 flag 1 ZS          resp 1.252 ->   1.32 | eta -1.475 phi -1.877 hits  1 | signal   1.04; main pdg 11 E_gen 10.9 (1.04 here of 7.39 in the ECAL), from -521 <- 5 <- -2
     EB E   1.03 ps 0.000 flag 1 ZS          resp 1.249 ->   1.28 | eta -1.423 phi -2.070 hits  1 | signal   1.18; main pdg 11 E_gen 10.9 (1.17 here of 7.39 in the ECAL), from -521 <- 5 <- -2
     EB E   0.86 ps 0.000 flag 1 ZS          resp 1.255 ->   1.08 | eta -1.458 phi -1.911 hits  1 | signal   0.00; main pdg 0 E_gen 0.0 (0.00 here of 1.33 in the ECAL), from 
   b jet sum: raw 74.01 GeV (E_T 29.42), corrected 86.60 GeV (E_T 34.46); the signal in their crystals 68.97 GeV

-- 5. HCAL depths merged (particleFlowClusterHCAL, PFMultiDepthClusterizer), HF, HO, PS clusters
   HBHE depth clusters 632 (2701.90 GeV) -> HCAL clusters 197 (2701.90 GeV); HCAL clusters by the number of depths they hold: 1: 69, 2: 53, 3: 30, 4: 17, 5: 8, 6: 6, 7: 14
   b jet: depth clusters 15 (72.69 GeV, E_T 29.70) -> HCAL clusters 3 (67.93 GeV, E_T 27.56)
     HCAL cluster 36.77 GeV at eta -1.592 phi -2.163, 21 cells, depths {1: 5, 2: 13, 3: 1, 4: 2}
     HCAL cluster 29.11 GeV at eta -1.523 phi -1.917, 15 cells, depths {1: 5, 2: 7, 3: 1, 4: 1, 5: 1}
     HCAL cluster 2.05 GeV at eta -1.262 phi -2.069, 3 cells, depths {2: 3}
   HF_EM clusters 662 (15052.2 GeV); in the bbar jet 15 (983.0 GeV, E_T 45.48), the largest 637.4, 61.0, 50.4, 42.7 GeV
   HF_HAD clusters 693 (25769.4 GeV); in the bbar jet 16 (2213.8 GeV, E_T 104.51), the largest 1256.9, 230.1, 204.2, 138.3 GeV
   HO clusters 6 (2.13 GeV); PS clusters PS1 1821, PS2 1893 (1.8517 GeV)
   preshower clusters associated to endcap ECAL clusters: 129 pairs, 32 ECAL clusters, 0.0842 GeV

-- 6. Ledger (ledger_19_PFCluster.txt)
   == ledger_19_PFCluster: the calorimeter energy in particle-flow clusters, event 1:1:1, the mixed event
   
   -- 1. Energy [GeV]: the rec-hits of chapter 15 -> PF rec-hits (thresholds) -> in clusters (no seed in reach: dropped) -> after the ECAL correction
          rec-hits   PF rec-hits   in clusters   corrected    change
   EB        172.3         124.3         124.3       156.1     -16.1   (-9.4%)
   EE        439.5         165.7         164.9       201.1    -238.4   (-54.3%)
   HB        660.6         269.0         198.0       198.0    -462.6   (-70.0%)
   HE       2690.3        2513.9        2503.9      2503.9    -186.4   (-6.9%)
   HF      40617.7       40826.3       40821.6     40821.6    +203.9   (+0.5%)
   HO          2.2           2.2           2.1         2.1      -0.1   (-3.3%)
   all     44582.5       43901.5       43814.9     43882.8    -699.7   (-1.6%)
   (HB, HE: the clusters of particleFlowClusterHBHE, by the layer of their seed; EE corrected includes the preshower energy of its clusters; PS PF rec-hits 1.9580 GeV)
   
   -- 2. The two jets of the signal: E_T within Delta R < 0.4 of the generator jet [GeV] (rec-hits and PF rec-hits by cell; clusters by their position)
   b    jet: rec-hits 74.1 -> PF rec-hits 62.2 -> in clusters, by cell 61.4; clusters by position 59.1 -> corrected 64.2
   bbar jet: rec-hits 152.9 -> PF rec-hits 152.1 -> in clusters, by cell 152.1; clusters by position 150.0 -> corrected 150.0
   
   -- 3. Counts
          rec-hits   PF rec-hits   topological   seeds = clusters
   ECAL       1382           240           199           201
   HBHE       6966          2061           209           632   (merged over the depths: 197)
   HF         1728          1373             -          1355
   HO           11             8             -             6
   ## ledger EB=156.1 EE=201.1 HB=198.0 HE=2503.9 HF=40821.6 HO=2.13 all_rechits=44582.5 all_corrected=43882.8 bjet_ET=64.2 bbarjet_ET=150.0
```

`pf_19_PFCluster.log`:

```
etaphi page: E_T of the PF clusters ECAL 178.0 GeV, HCAL 579.1 GeV, HF 1310.4 GeV, HO 1.6 GeV
  page pf_19_PFCluster_threshold_run1_event1.png
  page pf_19_PFCluster_ecal_run1_event1.png
  page pf_19_PFCluster_hcal_run1_event1.png
  page pf_19_PFCluster_ecalcorr_run1_event1.png
  page pf_19_PFCluster_hf_run1_event1.png
  page pf_19_PFCluster_etaphi_run1_event1.png
```

### What this chapter is about, From the previous chapter

- 1382 crystals (759 EB + 623 EE) and 6966 HCAL cells (2518 + 4448): N section 1.
- The thresholds remove 947.6 GeV (EB 47.92 + EE 273.75 + HB 391.60 + HE 176.40 + HF 57.89, N section 1) of 44582.5 GeV
  (L); 59 % of HB and 62 % of EE (N section 1); 86.6 GeV in PF rec-hits that no seed reaches (43901.5 - 43814.9, L);
  the ECAL regression adds 67.9 GeV (43882.8 - 43814.9, L); the factor 1.07 adds 266.6 GeV (N section 1, HF).
- 995 collisions in bx -12..3, 64 in bx 0: `chapter_10_SIM.md`, `chapter_11_DIGI.md`. The same 201 ECAL and 632 HBHE
  seeds: N section 2 (`same seeds: True`, `same hits: True`).
- The two jets: N header lines (`b`: ak4GenJet pt 117.8, eta -1.589, phi -2.084; `bbar`: 115.9, eta -3.746); 80.3 GeV
  without the neutrinos: `recoCommon.visible_pt`, the value our out/ files use; chapters 12, 14 and 24 quote 79.8 GeV
  (the `ak4GenJetsNoNu` jet), and `chapter_15_CaloHit.md` ("What this chapter is about") explains the difference.

### Step 1: the PF rec-hits, a threshold per cell

- Table 19_pfrh: N section 1 (the rows EB to HO, the signal kept and dropped, `b jet EE`; HF and PS lines).
- The thresholds by region (0.331-0.485, median 0.357 in EB; 0.693, 1.967; 2.989; 11.457, 54.226): N section 1, "the
  thresholds of the cells with a rec-hit". HCAL by depth: the same lines (HB 0.60 / 1.20 at |ieta| 16, 0.40, 0.40, 0.50;
  HE 0.20, 0.30, 0.50 at |ieta| 16-17).
- One in five (160/759), one in eight (80/623), one in ten (259/2518), two in five (1802/4448): N section 1. 391.6 GeV
  in 2259 cells = 0.17 GeV per cell. The mean energy of a rec-hit: HE 2690.31 / 4448 = 0.60 GeV, HB 660.58 / 2518 = 0.26
  GeV. Beyond |eta| 2.5: 114.06 dropped, signal 2.17 (N section 1).
- The b jet in the endcap: 22.84 dropped, 22.49 of it signal, of 62.30 + 22.49 = 84.79 GeV (N section 1, `b jet EE`).
- The HF: N section 1, `HF (PFHFRecHitCreator)` lines (1728 = 864 + 864, 251 below, 57.89 GeV; 680 HF_EM 15056.93, 693
  HF_HAD 25769.40; +266.6; 0 removed by the fibre cleaning). The preshower: N section 1, `PS` and `PFRecHitQTestES` lines
  (5295 of 18287, 1.9580 of 4.9674 GeV; 6398 + 3838 + 1369 + 1329 + 54 + 4 = 12992 rejected).
- The parameters and their lines: P (`particleFlowRecHitECAL`, `HBHE`, `HF`, `HO`, `PS`) and the commands of Step 1.

### Step 1, yellow: the HCAL thresholds in the python files are not those of the job (release CMSSW_15_0_5, conddb)

- `particleFlowRecHitHBHE_cfi.py` lines 3, 5, 8, 54-58, 60-63, 65-69; `particleFlowClusterHBHE_cfi.py` lines 4-15,
  138-160, 168-171; P: `particleFlowRecHitHBHE` shows `threshold = cms.vdouble(0.1, 0.2, 0.3, 0.3)` and
  `usePFThresholdsFromDB = cms.bool(True)`; `run3_egamma_2023` is not in our era (P shows the 2021 values, not 0.4, 0.3,
  0.3, 0.3).
- `PFRecHitQTests.h` line 320; `LocalMaximumSeedFinder.cc` lines 132-136; `Basic2DGenericTopoClusterizer.cc` lines
  105-109; `Basic2DGenericPFlowClusterizer.cc` lines 240-244 (all: `item->noiseThreshold()` or `seedThreshold()` when
  `hcalCuts != nullptr`).
- `conddb dump 1b6d1abaacc48988a98dc3ad099c18003426b00b` (`HcalPFCuts_2025_mc`): "WARNING: No XML converter for payload
  class HcalPFCuts found in the built-in library."
- 0.6, 0.4, 0.4, 0.5 GeV: N section 1 (the cell dump); "up to six times": 0.6 / 0.1.

### Step 1, yellow: the ECAL thresholds were made for 235 fb-1, the 2025 crystals are at 470 (release CMSSW_15_0_5, conddb)

The tags and their insertion: the global-tag block of the Overview (`EcalPFRecHitThresholds_34sigma_TL235` 2020-05-15,
one IOV; `EcalLaserAPDPNRatios_TL470fb_moy_2025_outliers_cleaned_3sigma_mc` 2024-11-19). The threshold in units of the
noise of each crystal, the noise as in chapter 15 (Step 3 there: the pedestal width at gain 12 times `adc2gev`, the
intercalibration and the laser correction):

```bash
python3 - 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys, statistics
sys.path.insert(0, 'common')
import recoCommon as rc
# the ECAL crystals of our event (cell dump of chapter 15): the 2025 noise of a crystal in GeV (pedestal width at gain 12
# times the ADC-to-GeV constant, the intercalibration and the laser correction) and its PF threshold in units of it
rows = [r for r in rc.tree_rows(sys.argv[1], 'cells') if r['subdet'] in (1, 2)]
for name, lo, hi, sub in (('EB', 0, 1.5, 1), ('EE 1.479-2.0', 1.479, 2.0, 2), ('EE 2.0-2.5', 2.0, 2.5, 2), ('EE >2.5', 2.5, 3.1, 2)):
    s = [r for r in rows if r['subdet'] == sub and lo <= abs(r['eta']) < hi]
    noise = [r['pedrms12'] * r['adc2gev'] * r['ic'] * r['lc'] for r in s]
    ratio = [r['pfthr'] / n for r, n in zip(s, noise) if n > 0]
    print('%-13s %4d crystals: noise median %.3f GeV, threshold/noise median %.2f (%.2f-%.2f), laser correction median %.2f' % (
        name, len(s), statistics.median(noise), statistics.median(ratio), min(ratio), max(ratio), statistics.median(r['lc'] for r in s)))
EOF
```

prints

```
EB             766 crystals: noise median 0.186 GeV, threshold/noise median 1.99 (1.51-4.40), laser correction median 1.46
EE 1.479-2.0   422 crystals: noise median 0.220 GeV, threshold/noise median 3.12 (2.27-7.88), laser correction median 1.80
EE 2.0-2.5     135 crystals: noise median 1.071 GeV, threshold/noise median 2.82 (2.09-4.43), laser correction median 6.09
EE >2.5         66 crystals: noise median 2.816 GeV, threshold/noise median 3.69 (2.08-64.53), laser correction median 32.16
```

The 766 barrel crystals are the frames read (759 rec-hits plus 7 of bad status, chapter 15). "Two widths, three to
four": the medians 1.99 and 2.82-3.69.

### Step 1, red: the Phase-2 barrel crystals are cut a third higher (release CMSSW_15_0_5, conddb)

The two payloads over all crystals (`conddb dump` of the last IOV of each tag):

```bash
python3 - EcalPFRecHitThresholds_34sigma_TL235 EcalPFRecHitThresholds_phase2_mixed <<'EOF'
import sys, re, subprocess, statistics
# the ECAL PF rec-hit thresholds of a payload tag (EcalPFRecHitThresholds): barrel and endcap statistics, and how many
# crystals lie below the python seeding / gathering thresholds of particleFlowClusterECALUncorrected
for tag in sys.argv[1:]:
    iovs = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout)
    h = re.findall(r'\b[0-9a-f]{40}\b', iovs)[-1]
    xml = subprocess.run(['conddb', 'dump', h], capture_output=True, text=True).stdout
    for part, seed, gath in (('eb-', 0.23, 0.08), ('ee-', 0.60, 0.30)):
        v = [float(x) for x in re.findall(r'<item>([^<]+)</item>', re.search(r'<%s.*?</%s>' % (part, part), xml, re.S).group(0))]
        print('%s %s %s: %d crystals, min %.4f median %.4f max %.4f GeV; below the seeding threshold %.2f: %d, below the gathering threshold %.2f: %d'
              % (tag, h[:8], part[:2].upper(), len(v), min(v), statistics.median(v), max(v), seed, sum(x < seed for x in v), gath, sum(x < gath for x in v)))
EOF
```

prints

```
EcalPFRecHitThresholds_34sigma_TL235 6bf33ca1 EB: 61200 crystals, min 0.1842 median 0.3814 max 0.9114 GeV; below the seeding threshold 0.23: 2, below the gathering threshold 0.08: 0
EcalPFRecHitThresholds_34sigma_TL235 6bf33ca1 EE: 14648 crystals, min 0.2198 median 0.9723 max 90.8610 GeV; below the seeding threshold 0.60: 2557, below the gathering threshold 0.30: 136
EcalPFRecHitThresholds_phase2_mixed 11b90184 EB: 61200 crystals, min 0.3237 median 0.5004 max 1.2005 GeV; below the seeding threshold 0.23: 0, below the gathering threshold 0.08: 0
EcalPFRecHitThresholds_phase2_mixed 11b90184 EE: 14648 crystals, min 0.1284 median 0.6103 max 120.0000 GeV; below the seeding threshold 0.60: 7240, below the gathering threshold 0.30: 1505
```

"A third higher": 0.5004 / 0.3814 = 1.31. The barrel rec-hits of our event cut with each payload (the payload values in
the order of `EBDetId::hashedIndex()`; the 2025 payload reproduces the 160 PF rec-hits of N section 1):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root EcalPFRecHitThresholds_34sigma_TL235 EcalPFRecHitThresholds_phase2_mixed <<'EOF'
import sys, re, subprocess, ROOT
sys.path.insert(0, 'common'); sys.path.insert(0, '19_PFCluster')
import recoCommon as rc
import pfClusters_19_PFCluster as pc
# the ECAL barrel rec-hits of our event cut with the PF thresholds of each payload (PFRecHitQTestDBThreshold: kept if
# E > threshold); the payload read with conddb dump, the barrel values in the order of EBDetId::hashedIndex()
def barrel(tag):
    iovs = re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(['conddb', 'list', tag], capture_output=True, text=True).stdout)
    xml = subprocess.run(['conddb', 'dump', re.findall(r'\b[0-9a-f]{40}\b', iovs)[-1]], capture_output=True, text=True).stdout
    return [float(x) for x in re.findall(r'<item>([^<]+)</item>', re.search(r'<eb-.*?</eb->', xml, re.S).group(0))]
ev = rc.Event(sys.argv[1])
hits = [(ROOT.EBDetId(h.id().rawId()).hashedIndex(), h.energy()) for h in ev.get(pc.coll('EcalRecHit'), ('ecalRecHit', 'EcalRecHitsEB'))]
for tag in sys.argv[2:]:
    thr = barrel(tag)
    kept = [e for i, e in hits if e > thr[i]]
    print('%-40s EB: %d of %d rec-hits kept, %.2f of %.2f GeV; thresholds of these crystals: median %.3f GeV' % (
        tag, len(kept), len(hits), sum(kept), sum(e for i, e in hits), sorted(thr[i] for i, e in hits)[len(hits) // 2]))
EOF
```

prints

```
EcalPFRecHitThresholds_34sigma_TL235     EB: 160 of 759 rec-hits kept, 124.35 of 172.27 GeV; thresholds of these crystals: median 0.357 GeV
EcalPFRecHitThresholds_phase2_mixed      EB: 121 of 759 rec-hits kept, 105.70 of 172.27 GeV; thresholds of these crystals: median 0.498 GeV
```

`aging.py` lines 201-229 (0.103, 0.175, 0.435, 0.707; seed multiplier 2.5; applied only inside its customisation); the
default Phase-2 job does not call it: `particleFlowClusterECALUncorrected` has the same md5 in both eras (the Phase-2
comparison of the Overview).

### Step 1, red: the Phase-2 HCAL barrel is cut at a sixth to three quarters of our thresholds (release CMSSW_15_0_5)

`HcalDbHardcode.cc` lines 187-196 (lumi 0), 198-211 (the aged table and the match to 1e-6); `iLumi = -1` and
`es_prefer_hcalHardcode`: `chapter_15_CaloHit.md` (the Phase-2 comparison, `es_hardcode: 26 records [..., 'PFCuts'],
iLumi -1; es_prefer_hcalHardcode True`); `aging.py` lines 86-119. A sixth: 0.1 / 0.6; three quarters: 0.3 / 0.4; seeds
0.125 / 1.0 = an eighth to 0.35 / 0.6 = 0.58, three fifths. The barrel of our event rebuilt with both sets (the same
rebuild as `pfClusters_19_PFCluster.py`; the 2025 line reproduces N sections 1 and 2: 259 PF rec-hits, 120 that reach
no seed):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys, math, ROOT
sys.path.insert(0, 'common'); sys.path.insert(0, '19_PFCluster')
import recoCommon as rc
import pfClusters_19_PFCluster as pc
# the HCAL barrel of our event cut and clustered with the 2025 thresholds (HcalPFCuts_2025_mc, from the cell dump of
# chapter 15) and with the Phase-2 ones (HcalDbHardcode.cc makePFCut at lumi 0: cuts 0.1 0.2 0.3 0.3, seeds 0.125 0.25
# 0.35 0.35 by depth); the same rebuild as pfClusters_19_PFCluster.py (4 neighbours for the seeds, 8 for the growth)
ev = rc.Event(sys.argv[1]); cells = {r['detid']: r for r in rc.tree_rows(sys.argv[2], 'cells')}
P2 = {1: (0.1, 0.125), 2: (0.2, 0.25), 3: (0.3, 0.35), 4: (0.3, 0.35)}
class H: pass
rh = []
for h in ev.get(pc.coll('HBHERecHit'), ('hbhereco', '')):
    d = ROOT.HcalDetId(h.id().rawId())
    if d.subdet() != 1: continue
    x = H(); x.d, x.E, x.sub, x.ieta, x.iphi, x.depth = h.id().rawId(), h.energy(), 'HB', d.ieta(), d.iphi(), d.depth()
    c = cells[x.d]; x.eta, x.phi = c['eta'], c['phi']; x.y25 = (c['pfnoise'], c['pfseed']); x.p2 = P2[x.depth]
    rh.append(x)
for name, key in (('2025 (HcalPFCuts_2025_mc)', 'y25'), ('Phase-2 (makePFCut, lumi 0)', 'p2')):
    hits = [x for x in rh if x.E >= getattr(x, key)[0]]     # PFRecHitQTestHCALThresholdVsDepth: rejected if E < cut
    for i, x in enumerate(hits): x.i = i
    n4, n8 = pc.hcal_neighbours(hits)
    seed, topo = pc.rebuild(hits, n4, n8, lambda h: not h.E < getattr(h, key)[1], lambda h: True)
    big = max(topo, key=len)
    out = sum(1 for x in hits if not any(x.i in t for t in topo))
    print('HB %-28s: %d of %d rec-hits kept (%.1f of %.1f GeV), %d seeds, %d topological clusters, %d kept hits reach no seed; the largest: %d cells, %d seeds, %.1f GeV, %d of 72 iphi'
          % (name, len(hits), len(rh), sum(x.E for x in hits), sum(x.E for x in rh), sum(seed), len(topo), out,
             len(big), sum(seed[k] for k in big), sum(hits[k].E for k in big), len({hits[k].iphi for k in big})))
EOF
```

prints

```
HB 2025 (HcalPFCuts_2025_mc)   : 259 of 2518 rec-hits kept (269.0 of 660.6 GeV), 101 seeds, 95 topological clusters, 120 kept hits reach no seed; the largest: 4 cells, 2 seeds, 4.2 GeV, 3 of 72 iphi
HB Phase-2 (makePFCut, lumi 0) : 985 of 2518 rec-hits kept (485.9 of 660.6 GeV), 590 seeds, 379 topological clusters, 91 kept hits reach no seed; the largest: 16 cells, 8 seeds, 4.5 GeV, 5 of 72 iphi
```

### Step 2: seeds and topological clusters

- 201 seeds, 199 topological clusters (197 + 2), 238 of 240, the two left out 0.338 and 0.501 GeV, 235 above the
  seeding threshold: N section 2, ECAL. The b jet: 13 topological clusters, 15 seeds, 74.0 GeV (N section 2).
- HBHE: 2061 PF rec-hits, 632 seeds, 209 topological clusters, the rings (67 seeds 267 hits 383.1 GeV; 63, 305, 443.2;
  61 in depth 2), 120 HB PF rec-hits with 71.00 GeV in no cluster, b jet 14 / 188 / 749 / 1168.7: N section 2. HF 1355
  for 1373: N section 2.
- The border: the block of "Our analysis code" of Step 2 (632 -> 631 seeds, 209 -> 203; the changed seed HB (16,62,d2)
  1.102 GeV and its HE neighbour 1.207 GeV, both in the merged HCAL cluster of 6.80 GeV; the 4 clusters of the b jet, 18
  cells, 29.44 GeV; only (-15,49,d2) alone in an HB cluster of 2.05 GeV, also N section 5).
- The lines of the neighbours and the parameters: the commands of Step 2.

### Step 2, yellow: in the barrel, the ECAL seeding threshold and the seed cleaners do nothing (release CMSSW_15_0_5, conddb)

- `particleFlowClusterECALUncorrected_cfi.py` lines 36-41 (empty list, line 39 commented), 43-46, 53-60 (0.23 at line
  58, pT 0.0 at line 59), 69-76 (0.08 at line 70), 135 (commented), 136 (active); `FlagsCleanerECAL.cc` lines 28-47.
- "All but 2 of 61200", the lowest 0.1842 GeV, 0 below 0.08: the block of Step 1, red 1.
- `EcalPFSeedingThresholdsRcd`: `ECALPFSeedCleaner.cc` line 1 and 17; "records absent: EcalPFSeedingThresholdsRcd" in
  both global tags (the global-tag block of the Overview).

### Step 2, red: the HGCAL clusters have no seed, no topological cluster and no sharing (release CMSSW_15_0_5)

- The same configuration in both eras except `particleFlowClusterECAL`: the Phase-2 comparison of the Overview.
- `particleFlowCluster_cff.py` lines 72-76; `particleFlowRecHitHGC_cfi.py` lines 25-29; `particleFlowClusterHGC_cfi.py`
  lines 47-55; `Trackster.h` lines 27-28; `iterativeTICL_cff.py` lines 107-108; `RecoParticleFlow_cff.py` lines 47-56;
  `particleFlowBlock_cfi.py` lines 15-38. Who reads the HGCAL clusters, and `isTICLv5`, in the Phase-2 process built in
  python:

```bash
python3 - <<'EOF'
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C17I13M9_cff import Phase2C17I13M9
# the Phase-2 RECO process built in python (nothing runs): pfTICL, who reads the HGCAL PF clusters, the PF block inputs
p = cms.Process('RECO', Phase2C17I13M9)
for m in ('Configuration.StandardSequences.Services_cff', 'Configuration.Geometry.GeometryExtendedRun4D110Reco_cff', 'Configuration.StandardSequences.MagneticField_cff',
          'Configuration.StandardSequences.RawToDigi_cff', 'Configuration.StandardSequences.Reconstruction_cff', 'Configuration.StandardSequences.FrontierConditions_GlobalTag_cff'):
    p.load(m)
p.reconstruction_step = cms.Path(p.reconstruction)
run = set()
class V:
    def enter(self, x):
        try: run.add(x.label_())
        except Exception: pass
    def leave(self, x): pass
p.reconstruction_step.visit(V())
print('pfTICL: %s, isTICLv5 %s' % (p.pfTICL.type_(), p.pfTICL.isTICLv5.value()))
print('modules of the reconstruction that read particleFlowClusterHGCal: %s' % sorted(
    l for l in run if hasattr(p, l) and isinstance(getattr(p, l), cms.EDProducer) and l != 'particleFlowClusterHGCal' and 'particleFlowClusterHGCal' in getattr(p, l).dumpPython()))
print('PF block importers: %s' % [(i.importerName.value(), i.source.value() if hasattr(i, 'source') else '') for i in p.particleFlowBlock.elementImporters])
print('PF block links with the HF: %s' % [l.linkType.value() for l in p.particleFlowBlock.linkDefinitions if 'HF' in l.linkType.value()])
sc = [i for i in p.particleFlowBlock.elementImporters if i.importerName.value() == 'SuperClusterImporter'][0]
print('PF block superclusters: %s, %s' % (sc.source_eb.value(), sc.source_ee.value()))
EOF
```

prints

```
pfTICL: PFTICLProducer, isTICLv5 False
modules of the reconstruction that read particleFlowClusterHGCal: ['logErrorHarvester', 'particleFlowSuperClusterHGCal', 'simPFProducer']
PF block importers: [('GSFTrackImporter', 'pfTrackElec'), ('ConvBremTrackImporter', 'pfTrackElec'), ('SuperClusterImporter', ''), ('ConversionTrackImporter', 'pfConversions'), ('NuclearInteractionTrackImporter', 'pfDisplacedTrackerVertex'), ('GeneralTracksImporter', 'pfTrack'), ('ECALClusterImporter', 'particleFlowClusterECAL'), ('GenericClusterImporter', 'particleFlowClusterHCAL'), ('GenericClusterImporter', 'particleFlowBadHcalPseudoCluster'), ('GenericClusterImporter', 'particleFlowClusterHO'), ('GenericClusterImporter', 'particleFlowClusterHF'), ('GenericClusterImporter', 'particleFlowClusterPS'), ('TrackTimingImporter', '')]
PF block links with the HF: ['HFEM:HFHAD', 'TRACK:HFEM', 'TRACK:HFHAD']
PF block superclusters: particleFlowSuperClusterECAL:particleFlowSuperClusterECALBarrel, particleFlowSuperClusterECAL:particleFlowSuperClusterECALEndcapWithPreshower
```

  (`logErrorHarvester` lists every module; `simPFProducer` is the truth-based PF of the validation.) The PF block imports
  no HGCAL cluster and only the ECAL superclusters of `particleFlowSuperClusterECAL`.

### Step 3: the Gaussian sharing, one PF cluster per seed

- The sums: N section 3 (289.25, 2701.90, 40821.59 GeV; 8 of 238 shared; 1198 of 1916).
- Table 19_share and the text: N section 3, the first ECAL example (the K0S 20.6 GeV: 0.081 + 1.403 + 0.689 + 0.039 +
  0.065 + 0.975 x 0.032 = 2.31 GeV; 1.03 GeV of the converted photon in (27,10) and (28,9): 0.624 + 0.408); the second
  example (8.849 and 2.953 GeV; the converted photon in S1: 1.217 + 0.997 x 0.055 + 0.987 x 0.050 + ... = 1.3 GeV;
  1.37 GeV of the photon of 7.9 GeV, N section 4); the HCAL example (21.700, 1.998; 0.985 / 0.015, 0.952 / 0.048).
- The plain-words box: exp(-0.5 (2.9/1.5)^2) = 0.15, exp(-0.5 (5.8/1.5)^2) = 0.0006.

### Step 3, yellow: the fractions point to PF rec-hits that a RECO file does not keep (release CMSSW_15_0_5)

- `RecoParticleFlow_EventContent_cff.py` lines 4-10 (AOD: only the `Cleaned` PF rec-hits), 52-58 (RECO: the clusters),
  67 (RECO extends AOD), 74-77 (FEVT = RECO); `FEVTDEBUGHLT` and `RECOSIM` (the output block of "The output file": only
  the `Cleaned` PF rec-hits are `FEVTDEBUGHLT`):

```bash
python3 - <<'EOF'
from Configuration.EventContent.EventContent_cff import FEVTDEBUGHLTEventContent as F, RECOSIMEventContent as R
# the statements about PF rec-hits and PF clusters in two standard event contents
for n, ec in (('FEVTDEBUGHLT', F), ('RECOSIM', R)):
    print(n, [c for c in ec.outputCommands if 'particleFlowRecHit' in c or 'particleFlowCluster' in c])
EOF
```

prints

```
FEVTDEBUGHLT ['keep recoPFClusters_particleFlowClusterECAL_*_*', 'keep recoPFClusters_particleFlowClusterHCAL_*_*', 'keep recoPFClusters_particleFlowClusterHO_*_*', 'keep recoPFClusters_particleFlowClusterHF_*_*', 'keep recoPFClusters_particleFlowClusterPS_*_*', 'keep recoPFRecHits_particleFlowRecHitECAL_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitHBHE_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitHF_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitHO_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitPS_Cleaned_*']
RECOSIM ['keep recoPFClusters_particleFlowClusterECAL_*_*', 'keep recoPFClusters_particleFlowClusterHCAL_*_*', 'keep recoPFClusters_particleFlowClusterHO_*_*', 'keep recoPFClusters_particleFlowClusterHF_*_*', 'keep recoPFClusters_particleFlowClusterPS_*_*', 'keep recoPFRecHits_particleFlowRecHitECAL_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitHBHE_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitHF_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitHO_Cleaned_*', 'keep recoPFRecHits_particleFlowRecHitPS_Cleaned_*']
```

- The test: a copy of our file without the five PF rec-hit products (57 MB, written to `$TMPDIR`), the first fraction of
  the first corrected ECAL cluster followed in both:

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root ${TMPDIR:-/tmp}/noPFRecHits_19.root <<'EOF'
import sys, ROOT
sys.path.insert(0, 'common')
import recoCommon as rc
# a copy of the RECO file without the PF rec-hits (as FEVTDEBUGHLT or RECO would write it), then the first rec-hit
# fraction of the first corrected ECAL cluster, followed in the original and in the copy
fin = ROOT.TFile.Open(sys.argv[1]); fout = ROOT.TFile(sys.argv[2], 'RECREATE')
for k in fin.GetListOfKeys():
    o = k.ReadObj(); fout.cd()
    if o.InheritsFrom('TTree'):
        if k.GetName() == 'Events':
            for b in o.GetListOfBranches():
                if b.GetName().startswith('recoPFRecHits_particleFlowRecHit') and '_Cleaned_' not in b.GetName():
                    o.SetBranchStatus(b.GetName() + '*', 0)
        o.CloneTree(-1, 'fast').Write()
    else:
        o.Write(k.GetName())
fout.Close()
for path in sys.argv[1:3]:
    ev = rc.Event(path)
    c = ev.get('vector<reco::PFCluster>', 'particleFlowClusterECAL')[0]
    ref = c.recHitFractions()[0].recHitRef()
    try:
        e = '%.3f GeV' % ref.energy()
    except Exception as x:
        e = 'exception: ' + [l for l in str(x).splitlines() if 'category' in l][0].strip()
    print('%s: cluster 0 %.2f GeV, its first PF rec-hit isAvailable %s, energy %s' % (path.split('/')[-1], c.energy(), ref.isAvailable(), e))
EOF
```

prints

```
step7_RECO_15_CaloHit.root: cluster 0 13.64 GeV, its first PF rec-hit isAvailable True, energy 13.636 GeV
noPFRecHits_19.root: cluster 0 13.64 GeV, its first PF rec-hit isAvailable False, energy exception: Exception: An exception of category 'ProductNotFound' occurred.
```

  (remove `${TMPDIR:-/tmp}/noPFRecHits_19.root` afterwards.)

### Step 4: the ECAL cluster corrections

- 141 clusters, 124.35 -> 156.13 GeV, +25.6 %, 121 ZS / 20 FR; 60, 164.90 + 0.084 -> 201.05, +21.9 %; the responses by
  energy (1.25, 1.33 for FR pT < 2.5): N section 4. The signal 17.8 of 124.4 GeV: N section 1 (EB signal kept 17.77).
- The photons of the b jet (13.64 -> 15.48, 12.70 of 15.33; 4.22 -> 5.19; 8.85 -> 10.31, 7.96 signal) and the b jet sum
  (74.01 -> 86.60, E_T 29.42 -> 34.46, signal 68.97): N section 4. 5.0 GeV given back to the b jet (B4): 34.46 - 29.42.
- The lines of the corrector: the commands of Step 4; `srfAwareCorrection = True`, `maxPtForMVAEvaluation = 300`: P.

### Step 4, yellow: the 2025 clusters are corrected by a regression of November 2021 under 2017 names (release CMSSW_15_0_5, conddb)

- `PFClusterEMEnergyCorrector.cc` lines 110-128 (the labels); `particleFlowClusterECAL_cff.py` lines 5, 8-12; P shows
  300 and `srfAwareCorrection = True` in our Run-3 job (the era inherits `run2_ECAL_2017`).
- The 16 labels mapped to `ecalPFClusterCorRun3_V0_*`, inserted 2021-11-29, type `GBRForestD`; the laser
  `TL470fb_moy_2025` and `EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc` (2024-11-05): the global-tag block of the
  Overview. Run 3 began on 5 July 2022 (the first collisions at 13.6 TeV), after the insertion.
- The photon of 9.4 GeV: N section 4 (8.85 -> 10.31, 7.96 of signal in its crystals).

### Step 4, red: the Phase-2 barrel is corrected with the Run-3 regression (release CMSSW_15_0_5, conddb)

- The same labels to the same `ecalPFClusterCorRun3_V0_*` tags in the Phase-2 global tag (the global-tag block);
  `particleFlowClusterECAL` differs between the eras only by `inputECAL` (the Phase-2 comparison).
- `PFClusterEMEnergyCorrector.cc` lines 335-378; `ecalDigis_cfi.py` line 26; `EcalSRSettings_TL1000_upgrade_8deg_mc`
  (2019-04-29) against `EcalSRSettings_2024_EBZS9.5_EEZS6.0_DCC2_mc`: the global-tag block. The Phase-2 barrel and its
  selective readout: `chapter_13_FED.md` (red box of its Step 2).

### Step 4, red: the time of a Phase-2 ECAL cluster is the simulation truth (release CMSSW_15_0_5)

- `particleFlowCluster_cff.py` lines 78-90; `particleFlowClusterTimeAssigner_cfi.py` lines 5-8;
  `EcalBarrelClusterFastTimer.cc` lines 161-189 (the crystal with the largest fraction times energy) and 76 (the default
  `ecalDetailedTimeRecHit:EcalRecHitsEB`); `ecalTimeDigiParameters_cff.py` line 4; `PerfectResolutionModel.cc` line 8.
- The chain in the Phase-2 process (the Phase-2 comparison of the Overview): `inputECAL = particleFlowTimeAssignerECAL`,
  `ebTimeHits ecalDetailedTimeRecHit:EcalRecHitsEB`, `resolutionModels ['PerfectResolutionModel']`,
  `ecalDetailedTimeRecHit EBTimeDigiCollection mix:EBTimeDigi`.

### Step 5: the HCAL depths, the HF, the HO and the preshower

- 632 -> 197, by depths held 69 / 53 / 30 / 17 / 8 / 6 / 14, 2701.90 GeV; the b jet 15 (72.69, E_T 29.70) -> 3 (67.93,
  E_T 27.56), the three clusters 36.77, 29.11, 2.05; HF_EM 662 (15052.2) and HF_HAD 693 (25769.4), the bbar jet 15 / 983.0
  / 45.48 and 16 / 2213.8 / 104.51, the largest 637.4 and 1256.9; HO 6 (2.13); PS 1821 + 1893 (1.8517); 32 ECAL clusters,
  0.0842 GeV: N section 5. Table 19_hcal: N section 5.
- `PFMultiDepthClusterizer.cc` lines 90-91 (`nSigmaEta_ = pow(nSigmaEta, 2)`: the link if Delta eta^2 / (w1^2 + w2^2) <
  4, "twice their combined widths"), 146-168, 170-204, 185, 206-255; `nSigmaEta = nSigmaPhi = 2.0`: P.

### Step 5, yellow: a factor named for ring 29 multiplies four HF rings (release CMSSW_15_0_5)

- `particleFlowRecHitHF_cfi.py` line 20 (no comment); `PFHFRecHitCreator.h` lines 33, 119-120, 128-129, 154-155,
  164-165; `PFRecHitQTests.h` lines 558 ("Quality test that calibrates tower 29 of HCAL") and 570-575 (`abs(detId.ieta())
  == 29`).
- The PF rec-hits it touches, in all and in the bbar jet:

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys, ROOT
sys.path.insert(0, 'common')
import recoCommon as rc
# the HF PF rec-hits scaled by HFCalib29 = 1.07 (|ieta| <= 32): how many, the energy the factor adds, and in the bbar jet
ev = rc.Event(sys.argv[1])
cells = {r['detid']: r for r in rc.tree_rows(sys.argv[2], 'cells')}
bb = rc.signal_jets(ev)['bbar']
hf = ev.get('vector<reco::PFRecHit>', 'particleFlowRecHitHF')
tot = [0, 0., 0.]; jet = [0, 0., 0., 0.]
rings = set()
for h in hf:
    d = ROOT.HcalDetId(h.detId())
    c = cells.get(h.detId()); eta, phi = (c['eta'], c['phi']) if c else (h.positionREP().eta(), h.positionREP().phi())
    inj = rc.dr(eta, phi, bb.eta(), bb.phi()) < 0.4
    if inj: jet[3] += rc.et(h.energy(), eta)
    if abs(d.ieta()) <= 32:
        add = h.energy() * (1 - 1 / 1.07)
        tot[0] += 1; tot[1] += h.energy(); tot[2] += add
        if inj: jet[0] += 1; jet[1] += rc.et(h.energy(), eta); jet[2] += rc.et(add, eta); rings.add(abs(d.ieta()))
print('HF PF rec-hits at |ieta| <= 32: %d of %d, %.1f GeV, of which the factor 1.07 adds %.1f GeV' % (tot[0], hf.size(), tot[1], tot[2]))
print('in the bbar jet (Delta R < 0.4): %d of them (rings %s), E_T %.2f GeV, the factor adds E_T %.2f GeV of the %.2f GeV of the jet PF rec-hits' % (jet[0], sorted(rings), jet[1], jet[2], jet[3]))
EOF
```

prints

```
HF PF rec-hits at |ieta| <= 32: 332 of 1373, 4074.5 GeV, of which the factor 1.07 adds 266.6 GeV
in the bbar jet (Delta R < 0.4): 3 of them (rings [32]), E_T 2.85 GeV, the factor adds E_T 0.19 GeV of the 152.14 GeV of the jet PF rec-hits
```

- "More than the ECAL regression": 266.6 > 67.9 GeV. The rings 29 to 32 cover about 2.9 < |eta| < 3.5 (the mean |eta|
  of their cells in the cell dump; the edges 2.853 and 3.489 of the HF rings):

```bash
python3 - 15_CaloHit/out/dump_15_CaloHit.root <<'EOF'
import sys, collections
sys.path.insert(0, 'common')
import recoCommon as rc
# the mean |eta| of the HF cells (subdet 6 of the cell dump of chapter 15) of the rings 29 to 33
d = collections.defaultdict(list)
for r in rc.tree_rows(sys.argv[1], 'cells'):
    if r['subdet'] == 6 and abs(r['ieta']) <= 33: d[abs(r['ieta'])].append(abs(r['eta']))
print('  '.join('ring %d: |eta| %.3f' % (k, sum(v) / len(v)) for k, v in sorted(d.items())))
EOF
```

prints

```
ring 29: |eta| 2.911  ring 30: |eta| 3.054  ring 31: |eta| 3.229  ring 32: |eta| 3.404  ring 33: |eta| 3.579
```

### Step 5, red: the HF keeps the thresholds of 64 collisions at 200 (release CMSSW_15_0_5)

- `particleFlowRecHitHF_cfi.py` lines 30, 34; `particleFlowClusterHF_cfi.py` lines 39, 43, 56, 60; the same md5 of
  `particleFlowRecHitHF` and `particleFlowClusterHF` in both eras (the Phase-2 comparison).
- 150.0 for 115.9 GeV: L section 2. The PF block of the Phase-2 era links tracks to the HF (`TRACK:HFEM`, `TRACK:HFHAD`
  under `phase2_tracker`, `particleFlowBlock_cfi.py` lines 41-65; the Step 2 red block above prints them): this belongs
  to chapter 20, which the box points to.

### Ledger and display

- Table 19_ledger: L in full (below). "Without the HF": 44582.5 - 40617.7 = 3964.8 rec-hits; the loss 699.7 + 203.9 =
  903.6 GeV, 23 %. The b jet: 74.1 - 62.2 = 11.9 GeV to the thresholds; 5.0 GeV back (Step 4); 64.2 against 80.3.
- The display: `pf_19_PFCluster.log` (`etaphi page: E_T of the PF clusters ECAL 178.0 GeV, HCAL 579.1 GeV, HF 1310.4 GeV,
  HO 1.6 GeV`). "About four hundred ECAL and HCAL clusters": 201 + 197.

```
== ledger_19_PFCluster: the calorimeter energy in particle-flow clusters, event 1:1:1, the mixed event

-- 1. Energy [GeV]: the rec-hits of chapter 15 -> PF rec-hits (thresholds) -> in clusters (no seed in reach: dropped) -> after the ECAL correction
       rec-hits   PF rec-hits   in clusters   corrected    change
EB        172.3         124.3         124.3       156.1     -16.1   (-9.4%)
EE        439.5         165.7         164.9       201.1    -238.4   (-54.3%)
HB        660.6         269.0         198.0       198.0    -462.6   (-70.0%)
HE       2690.3        2513.9        2503.9      2503.9    -186.4   (-6.9%)
HF      40617.7       40826.3       40821.6     40821.6    +203.9   (+0.5%)
HO          2.2           2.2           2.1         2.1      -0.1   (-3.3%)
all     44582.5       43901.5       43814.9     43882.8    -699.7   (-1.6%)
(HB, HE: the clusters of particleFlowClusterHBHE, by the layer of their seed; EE corrected includes the preshower energy of its clusters; PS PF rec-hits 1.9580 GeV)

-- 2. The two jets of the signal: E_T within Delta R < 0.4 of the generator jet [GeV] (rec-hits and PF rec-hits by cell; clusters by their position)
b    jet: rec-hits 74.1 -> PF rec-hits 62.2 -> in clusters, by cell 61.4; clusters by position 59.1 -> corrected 64.2
bbar jet: rec-hits 152.9 -> PF rec-hits 152.1 -> in clusters, by cell 152.1; clusters by position 150.0 -> corrected 150.0

-- 3. Counts
       rec-hits   PF rec-hits   topological   seeds = clusters
ECAL       1382           240           199           201
HBHE       6966          2061           209           632   (merged over the depths: 197)
HF         1728          1373             -          1355
HO           11             8             -             6
## ledger EB=156.1 EE=201.1 HB=198.0 HE=2503.9 HF=40821.6 HO=2.13 all_rechits=44582.5 all_corrected=43882.8 bjet_ET=64.2 bbarjet_ET=150.0
```

### Moved, condensed or dropped from the V1 chapter

- Section removed: "From rec-hits to particle-flow clusters" (`sec:19_numbers`): its five subsections are now the five
  steps, with their labels kept as step labels: `sec:19_pfrechit` (Step 1), `sec:19_topo` (Step 2), `sec:19_share`
  (Step 3), `sec:19_emcorr` (Step 4), `sec:19_hcal` (Step 5). The HCAL rings moved from the numbers of 19.3.2 into a
  worked example of Step 2 (still `sec:19_topo`).
- Section kept as B4: "Ledger and display" (label `sec:19_ledger` dropped; `tab:19_ledger`, `fig:19_etaphi` kept).
- Section removed: "Open problems for Phase-2" (`sec:19_phase2`), now red boxes: paragraph 1 (the clustering kept in
  the barrel and the HF; HGCAL, TICL, pfTICL, the merge in `particleFlowTmp`, the PF-block veto, the rings gone) -> Step
  2 red (`sec:19_topo`); paragraph 2 (ECAL thresholds) -> Step 1 red 1 (`sec:19_pfrechit`), its sentence on the seeding
  and gathering thresholds and the commented seed cleaner -> Step 2 yellow (a 2025 problem); paragraph 3 (HCAL barrel
  thresholds) -> Step 1 red 2 (`sec:19_pfrechit`), its python-versus-payload part -> Step 1 yellow 1; paragraph 4 (HF
  thresholds, the TRACK:HF links) -> Step 5 red (`sec:19_hcal`), the links reduced to a pointer to chapter 20, where they
  belong; paragraph 5 (the regression, the perfect clock) -> Step 4 yellow (the 2017 labels, a 2025 problem), Step 4 red
  1 (the Run-3 regression in Phase-2) and red 2 (the time) (`sec:19_emcorr`).
- Where the statements cited by other chapters are now: the Phase-2 HCAL thresholds, a sixth to three quarters of ours
  -> `sec:19_pfrechit`; HGCAL, TICL, `pfTICL` and the merge in `particleFlowTmp` -> `sec:19_topo`; the (perfect) time of
  the Phase-2 ECAL clusters -> `sec:19_emcorr`; the Phase-2 links of tracks to the HF -> chapter 20 (the HF thresholds
  they meet: `sec:19_hcal`); the HCAL endcap rings -> `sec:19_topo` (unchanged).
- Condensed: B1 (the table `tab:19_glance` dropped: its content is in the take-aways and the ledger; the TikZ chain
  redrawn in the style of chapter 15, `fig:19_chain` kept); B2 (the footnote on the out/ files moved here).
- Figures: `fig:19_ecalcorr` is now page 4 of `pf_19_PFCluster.pdf` (a simple scatter, Rule E); the other five stay PNG
  (dense displays and maps). Labels kept: `ch:19_PFCluster`, `fig:19_chain`, `tab:19_pfrh`, `fig:19_threshold`,
  `fig:19_ecal`, `tab:19_share`, `fig:19_ecalcorr`, `tab:19_hcal`, `fig:19_hcal`, `fig:19_hf`, `tab:19_ledger`,
  `fig:19_etaphi`, and the five step labels. Removed: `sec:19_numbers`, `sec:19_ledger`, `sec:19_phase2`, `tab:19_glance`.
- New: the five take-aways; the yellow boxes (the HCAL python thresholds; the ECAL thresholds of 235 fb-1; the ECAL
  seeding threshold and seed cleaners; the fractions without their PF rec-hits; the regression of 2021 under 2017 names;
  the factor HFCalib29 on four rings); in the red boxes the numbers of our event under the Phase-2 thresholds (ECAL 121
  instead of 160 barrel PF rec-hits; HCAL 985 instead of 259, 590 seeds instead of 101, no ring at 64 collisions); the
  paragraph on the HB-HE border in Step 2 (631 instead of 632 seeds with HB-HE links).
- Corrected against V1: the HGCAL PF clusters "feed only the e/gamma superclusters" -> read by
  `particleFlowSuperClusterHGCal` (and `simPFProducer`), not by the PF block; the time chain "read from mix:EBTimeDigi"
  -> read from `ecalDetailedTimeRecHit:EcalRecHitsEB`, rec-hits made from `mix:EBTimeDigi`; `PFClusterEMEnergyCorrector.cc`
  "lines 109-126" (labels) -> 110-128, "338-369" (categories) -> 335-378; `HcalDbHardcode.cc` "181-215" -> 181-216 (the
  function), 187-196 (lumi 0); `aging.py` "202-229" -> 201-229 and "88-119" -> 86-119; `PFHFRecHitCreator.h` "107-167"
  -> 103-171; `PFMultiDepthClusterizer.cc` "145-167, 170-201, 203-240" -> 146-168, 170-204, 206-255;
  `particleFlowBlock_cfi.py` "15-37" -> 15-38; `particleFlowClusterHBHE_cfi.py` "138-142" -> 138-148;
  `RecoParticleFlow_cff.py` "47-56" kept.
- Not claimed any more: "with cuts below 0.2 GeV ... the barrel at 200 collisions could grow such rings too" (V1, Phase-2
  paragraph 3): at 64 collisions the Phase-2 cuts make no ring in the barrel (the block of Step 1, red 2), and 200 was
  not tested.
