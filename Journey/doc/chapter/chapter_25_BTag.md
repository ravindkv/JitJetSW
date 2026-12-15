# [E0] Chapter 25, BTag: technical companion

The technical companion of `doc/chapter/chapter_25_BTag.tex` (Rule C of `ConstitutionV2.txt`): the overview of the
chapter and how to run it, then one section per step of the .tex with the modules, the commands and our analysis
code, the content of the output file, and every number the chapter quotes with its source. All commands are run from
`test/` of an initialized CMSSW_15_0_5 (`cd CMSSW_15_0_5/src && cmsenv && cd JitJetSW/Journey/test`); the release
files are under `$CMSSW_RELEASE_BASE/src` (CMSSW_15_0_5, never the development branch, Rule D6); the weights of the
networks are in the data package `RecoBTag-Combined V01-29-00`, under
`/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00/RecoBTag/Combined/data` (`$D` below). `conddb`
needs the same environment (its output carries colour codes: the scripts strip them).

What is new here and explained here: the small job `25_BTag/btagInfos_25_BTag_cfg.py` (the b tagging of the PAT job
made again on the MiniAOD, with the tag infos kept), and the scripts `25_BTag/btag_25_BTag.py` (FWLite: the numbers,
the ledger and the table of the pages) and `25_BTag/btagPages_25_BTag.py` (the pages). Explained elsewhere and only
pointed to: the PAT job that made the b tagging of the book (`chapter_24_JEC.md`, Overview); the RECO job that made the
secondary vertices and the FWLite helpers `common/recoCommon.py`, `common/recoParams.py`, `common/recoDisplay.py`
(`chapter_15_CaloHit.md`); the hit association of the tracks, `16_Track/out/dump_16_Track.root` (`chapter_16_Track.md`);
the vertices (`chapter_17_Vertex.md`); PUPPI (`chapter_22_PUMit.md`); `cmsDriver.py --no_exec` for the configuration
comparisons (`chapter_24_JEC.md`, Step 1).

One sample, the mixed event. The input is `24_JEC/out/step8_MINIAOD_24_JEC.root`; the truth comes from
`15_CaloHit/out/step7_RECO_15_CaloHit.root` and `16_Track/out/dump_16_Track.root`. The small job ran on 12 December 2026
(`25_BTag/out/btagInfos_25_BTag.log`, first record at 12:09:00).

## Overview

```mermaid
flowchart LR
  reco["15_CaloHit/out/step7_RECO_15_CaloHit.root<br/>particleFlow, offlinePrimaryVertices,<br/>generalTracks, TrackingParticles"] --> ivf["RECO job (15): inclusiveCandidateVertexFinder<br/>... inclusiveCandidateSecondaryVertices"]
  ivf --> mini
  pat["PAT job (24): applyDeepBtagging_cff.py<br/>IP, SV, DeepJet, ParticleNet, UParT, DeepCSV,<br/>patJetFlavourAssociation"] --> mini["24_JEC/out/step8_MINIAOD_24_JEC.root<br/>slimmedJetsPuppi (scores), packedPFCandidates,<br/>offlineSlimmedPrimaryVertices, slimmedSecondaryVertices"]
  mini --> small["25_BTag/btagInfos_25_BTag_cfg.py<br/>updateJetCollection (process BTAG25)"]
  gt["global tag 150X_mcRun3_2025_realistic_v1<br/>BTagTrackProbability2D/3DRcd"] --> small
  data["data package RecoBTag-Combined V01-29-00<br/>ONNX models"] --> small
  small --> info["out/btagInfos_25_BTag.root<br/>tag infos + jets with the scores made again"]
  pcfg["24_JEC/step8_MINIAOD_24_JEC_cfg.py<br/>15_CaloHit/step7_RECO_15_CaloHit_cfg.py"] --> par["common/recoParams.py"] --> part["params_25_BTag.txt"]
  info --> ana["25_BTag/btag_25_BTag.py (FWLite)"]
  reco --> ana
  dump["16_Track/out/dump_16_Track.root"] --> ana
  ana --> anat["btag_25_BTag.txt, ledger_25_BTag.txt,<br/>tracks_25_BTag.txt"]
  anat --> pages["25_BTag/btagPages_25_BTag.py"] --> pdf["btag_25_BTag.pdf + 5 PNG pages"]
```

The b tagging of the book is that of the PAT job of chapter 24; MiniAOD keeps only its scores
(`pat::Jet::bDiscriminator`), not the tag infos. A small `cmsRun` job makes it again on the MiniAOD and keeps the tag
infos; `recoParams.py` prints the effective parameters of the modules of the PAT and RECO jobs; two scripts compute
the numbers (`btag_25_BTag.py`) and draw the pages (`btagPages_25_BTag.py`).

### How to run

    ./25_BTag/run_25_BTag.sh          # the small job, the parameters, the analysis, the pages

`run_25_BTag.sh` takes `YEAR=2025` (and from it `CONDITIONS = auto:phase1_2025_realistic`), `EVENT=1:1:1`, `PU=60`,
`BUNCHES=-12,3` and `PTHATMIN` (the last three only in the labels of the pages) from `common/jitjet_common.sh`; the
common switches `RUN=0` (stop before the job) and `ANALYZE=0` (skip the analysis) apply. It has no variable of its own.
The job takes about 30 seconds (its log: input opened at 12:08:34, closed at 12:09:02).

### The cmsDriver.py command

None: the b tagging is made by the PAT job of chapter 24 (`cmsDriver.py step8 -s PAT ...`, `chapter_24_JEC.md`,
Overview), which runs `PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py` on `slimmedJetsPuppi` (DeepJet,
ParticleNet central and forward, UParT V01 and V00, with the IP and SV tag infos) and on `slimmedJets` (ParticleNet
CHS); DeepCSV, track counting and jet probability run in `patJets` and `patJetsPuppi`; the secondary vertices come from
the RECO job of chapter 15 (`RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py`).

### The cmsRun job

```bash
cd $CMSSW_BASE/src/JitJetSW/Journey/test/25_BTag/out
cmsRun ../btagInfos_25_BTag_cfg.py gt=auto:phase1_2025_realistic \
  input=file:../../24_JEC/out/step8_MINIAOD_24_JEC.root output=btagInfos_25_BTag.root > btagInfos_25_BTag.log 2>&1
```

- `updateJetCollection` (`PhysicsTools/PatAlgos/python/tools/jetTools.py`), process `BTAG25` with the era `Run3_2025`:
  `jetSource = slimmedJetsPuppi`, `pvSource = offlineSlimmedPrimaryVertices`, `svSource = slimmedSecondaryVertices`,
  `jetCorrections = AK4PFPuppi, L2Relative L3Absolute`, the DeepJet and UParT discriminators, `btagInfos =
  pfImpactParameterTagInfos, pfInclusiveSecondaryVertexFinderTagInfos, pfDeepFlavourTagInfos`, `postfix = BTag25`.
- The output keeps everything (`keep *`): the references of the tag infos point to the vertices and candidates of
  MiniAOD, which must be in the same file. The UParT tag info is dropped: `btagbtvdeep::UnifiedParticleTransformerAK4Features`
  has no ROOT dictionary (`DataFormats/BTauReco/src/classes_def.xml` declares `reco::UnifiedParticleTransformerAK4TagInfo`,
  lines 475-479, but not its features; `btagbtvdeep::DeepFlavourFeatures` is at line 446), and writing it stops the job.
- The modules are unscheduled; the EndPath carries `getPatAlgosToolsTask(process)`, without which nothing runs.
- The scores made again agree with the stored ones to 0.0367 at most (Step 3).

### The analysis of the chapter: the numbers, the display and the ledger

```bash
cd $CMSSW_BASE/src/JitJetSW/Journey/test/25_BTag/out
python3 ../../common/recoParams.py ../../24_JEC/step8_MINIAOD_24_JEC_cfg.py \
  pfImpactParameterTagInfosSlimmedPuppiWithDeepTags pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags \
  pfDeepFlavourTagInfosSlimmedPuppiWithDeepTags pfDeepFlavourJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags \
  pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags \
  pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags \
  pfUnifiedParticleTransformerAK4DiscriminatorsJetTagsSlimmedPuppiWithDeepTags \
  pfImpactParameterTagInfosPuppi pfTrackCountingHighEffBJetTagsPuppi patJetFlavourAssociationPuppi \
  slimmedSecondaryVertices > params_25_BTag.txt
python3 ../../common/recoParams.py ../../15_CaloHit/step7_RECO_15_CaloHit_cfg.py inclusiveCandidateVertexFinder \
  candidateVertexMerger candidateVertexArbitrator inclusiveCandidateSecondaryVertices >> params_25_BTag.txt
python3 ../btag_25_BTag.py btagInfos_25_BTag.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root ledger_25_BTag.txt \
  tracks_25_BTag.txt ../../16_Track/out/dump_16_Track.root > btag_25_BTag.txt
python3 ../btagPages_25_BTag.py tracks_25_BTag.txt $PWD/btag_25_BTag.pdf "<label>" > btagpages_25_BTag.log
```

- `btag_25_BTag.py` (FWLite) writes `btag_25_BTag.txt`: the header (the primary vertex against the generator; the
  $B^-$, its $D^0$, the $B^+$, the stable charged products of the $B^-$); section 0, the jets of `slimmedJetsPuppi`
  with hadron and parton flavour and the number of ghost hadrons; section 1, the tracks of
  `pfImpactParameterTagInfosBTag25` per jet, for our $b$ jet each track with IP2D, IP3D, significances, distance to
  the axis, decay length, vertex, `dz()` of the packed candidate and origin, track counting by hand and stored, jet
  probability, the charged constituents and why the IP step drops them; section 2, the secondary vertices of RECO and
  MiniAOD, the vertex of the tag info against the truth; section 3, the DeepJet inputs of the $b$ jet, the class
  probabilities of all taggers for our two jets, the scores made again against the stored ones; section 4, the
  discriminators of every jet, UParT BvsAll, CvsB, CvsL by hand, the CHS jets. It also writes `ledger_25_BTag.txt` and
  `tracks_25_BTag.txt` (the table of the pages, cm and GeV).
- The truth of a track: `TrackOrigin` in `common/recoTruth.py`: a packed candidate is matched to `generalTracks` by
  direction ($\Delta R<0.01$, same charge), the track to the `TrackingParticle` that left at least 75 % of its clusters
  (tree `trk` of `dump_16_Track.root`), the `TrackingParticle` to its generator particle, up its parent vertices for a
  particle made by Geant4.
- `btagPages_25_BTag.py` (`common/recoDisplay.py`) draws `btag_25_BTag.pdf`, pages 1 `xy`, 2 `rz`, 3 `scores`, 4
  `discr`, 5 `etaphi`, and the same pages as `btag_25_BTag_<page>_run1_event1.png`. The chapter includes pages 3 and 4
  of the PDF and the PNGs of `xy`, `rz` and `etaphi` (dense track displays, Rule E).

What the MiniAOD gives the b tagging (the .tex, From the previous chapter):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
# what the MiniAOD of chapter 24 gives the b tagging, and how many packed candidates its own generator link matches
ev = Event(sys.argv[1])
pc = ev.get('vector<pat::PackedCandidate>', 'packedPFCandidates')
print('slimmedJetsPuppi %d, packedPFCandidates %d (%d with track details), offlineSlimmedPrimaryVertices %d, slimmedSecondaryVertices %d, lostTracks %d'
      % (ev.get('vector<pat::Jet>', 'slimmedJetsPuppi').size(), pc.size(), sum(1 for c in pc if c.hasTrackDetails()),
         ev.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices').size(),
         ev.get('vector<reco::VertexCompositePtrCandidate>', 'slimmedSecondaryVertices').size(),
         ev.get('vector<pat::PackedCandidate>', 'lostTracks').size()))
a = ev.get('edm::Association<vector<reco::GenParticle> >', 'packedPFCandidateToGenAssociation')
print('packedPFCandidateToGenAssociation: %d of %d packed candidates linked to a generator particle'
      % (sum(1 for k in range(pc.size()) if a.get(a.ids()[0].first, k).isNonnull()), pc.size()))
EOF
```

prints

```
slimmedJetsPuppi 9, packedPFCandidates 2667 (1635 with track details), offlineSlimmedPrimaryVertices 50, slimmedSecondaryVertices 3, lostTracks 67
packedPFCandidateToGenAssociation: 2 of 2667 packed candidates linked to a generator particle
```

## Step 1: the tracks that miss the vertex

```mermaid
flowchart LR
  pc["packedPFCandidates<br/>(pseudo-tracks)"] --> ip["pfImpactParameterTagInfosSlimmedPuppiWithDeepTags<br/>CandIPProducer, RecoBTag/ImpactParameter"]
  pv["offlineSlimmedPrimaryVertices[0]"] --> ip
  jets["updatedPatJetsSlimmedPuppiWithDeepTags"] --> ip
  gt["BTagTrackProbability2D/3DRcd<br/>(global tag)"] --> ip
  pfc["particleFlow (RECO), offlinePrimaryVertices"] --> ipr["pfImpactParameterTagInfosPuppi<br/>CandIPProducer (in patJetsPuppi)"]
  ipr --> tc["pfTrackCountingHighEffBJetTagsPuppi<br/>JetTagProducer, candidateTrackCounting3D2ndComputer"]
  ipr --> jp["pfJetProbabilityBJetTagsPuppi<br/>JetTagProducer, candidateJetProbabilityComputer"]
  tc --> sj["slimmedJetsPuppi (bDiscriminator)"]
  jp --> sj
  ip --> deep["DeepJet, ParticleNet, UParT (Step 3)"]
```

### The commands

The small job and `recoParams.py` of the Overview. Release lines (relative to `$CMSSW_RELEASE_BASE/src`):
`RecoBTag/ImpactParameter/python/pfImpactParameterTagInfos_cfi.py` (8-13: `minimumNumberOfPixelHits = 1`,
`minimumNumberOfHits = 0`, `maximumTransverseImpactParameter = 0.2`, `minimumTransverseMomentum = 1.0`,
`maximumChiSquared = 5.0`, `maximumLongitudinalImpactParameter = 17.0`); `RecoBTag/ImpactParameter/plugins/IPProducer.h`
(88 `explicitJTA` false unless set; 105-114 without it, every candidate with a track within `maxDeltaR` of the axis;
145-146 the tokens of `BTagTrackProbability2DRcd` and `BTagTrackProbability3DRcd`; 290-294 the cuts; 389-396 the
probability of each track from the calibration); `RecoBTag/ImpactParameter/python/candidateTrackCounting3D2ndComputer_cfi.py`
(10 `impactParameterType = 0` (3D), 11 `maximumDistanceToJetAxis = 0.07`, 13 `maximumDecayLength = 5.0`, 14
`nthTrack = 2`); `RecoBTag/ImpactParameter/interface/TemplatedTrackCountingComputer.h` (61 returns -100 without the
n-th track); `RecoBTag/ImpactParameter/python/candidateJetProbabilityComputer_cfi.py` (8 `impactParameterType = 0`,
10 0.07, 13 5.0); `RecoBTag/ImpactParameter/interface/TemplatedJetProbabilityComputer.h` (124-155 `jetProbability`:
147-148 $P=1$ without tracks, 155 `return -log10(ProbJet) / 4.`); `RecoBTag/FeatureTools/src/TrackInfoBuilder.cc`
(44 `bestTrack()` of a PF candidate, 48 `pseudoTrack()` of a packed one, 85-93 the IP through the transient track);
`DataFormats/PatCandidates/interface/PackedCandidate.h` (776-780 `dzError()` = `sqrt((*m_)(4, 4))`, commented
"uncertainty on dz"); `DataFormats/PatCandidates/src/PackedCandidate.cc` (85-96 `packCovariance`, 219-237
`unpackTrk`: the pseudo-track is a `reco::Track` with `*m_` as covariance, lines 230-237);
`DataFormats/TrackReco/interface/TrackBase.h` (775 `dszError() = error(i_dsz)`, 778 `dzError() = error(i_dsz) *
sqrt(p2() / pt2())`); `DataFormats/PatCandidates/src/CovarianceParameterization.cc` (81-83 one file per version,
`DataFormats/PatCandidates/data/CovarianceParameterization_version%d.root`; 143 the names `qoverp lambda phi dxy dsz`;
151-178 `meanValue`, the table; 180-194 `pack`, relative to the table); `PhysicsTools/PatAlgos/python/slimming/packedPFCandidates_cfi.py`
(19 `minPtForTrackProperties = 0.95`, 21 `covarianceVersion = cms.int32(0), #so far: 0 is Phase0, 1 is Phase1`, 31-32
`phase1Pixel` sets 1); `RecoBTag/FeatureTools/plugins/ParticleNetFeatureEvaluator.cc` (549 `jet_pfcand_dzsig =
|dz| / dzError()` of the candidate); `RecoBTag/SecondaryVertex/python/trackSelection_cff.py` (12-13
`maxDistToAxis = 0.07`, `maxDecayLen = 5`); `RecoBTag/SecondaryVertex/src/TrackSelector.cc` (86-87);
`RecoBTag/FeatureTools/plugins/DeepFlavourTagInfoProducer.cc` (175 `shallow_tag_infos = pfDeepCSVTagInfos`, 306-307
`bTagToFeatures`); `CommonTools/PileupAlgos/python/Puppi_cff.py` (74-78, `phase2_common`: `EtaMinUseDeltaZ = 4.0`,
`DeltaZCut = 0.1`).

### Our analysis code

The charged candidates around our $b$ jet that pass the cuts of `pfImpactParameterTagInfos` (red box 1), and their
$d_z$ significance with the two errors (yellow box 2):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, math, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
# the charged packed candidates within dR 0.4 of our b PUPPI jet that pass the cuts of pfImpactParameterTagInfos:
# in the jet or not, fromPV, PUPPI weight, d_z to vertex 0, and d_z over two errors: dzError() of the candidate and of
# its pseudo-track (the RECO track matched in direction as a check)
mini, reco = Event(sys.argv[1]), Event(sys.argv[2])
jet = [j for j in mini.get('vector<pat::Jet>', 'slimmedJetsPuppi') if abs(j.eta() + 1.575) < 0.01][0]
pv = mini.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices')[0]
keys = set(jet.daughterPtr(i).key() for i in range(jet.numberOfDaughters()))
trk = list(reco.get('vector<reco::Track>', 'generalTracks'))
print('   pT    eta  jet fromPV PUPPI  dz [um]  dzError: cand. pseudo RECO [um]  cosh(eta)  dz/err: cand. pseudo')
for k, c in enumerate(mini.get('vector<pat::PackedCandidate>', 'packedPFCandidates')):
    if c.charge() == 0 or c.bestTrack() is None or math.hypot(c.eta() - jet.eta(), math.remainder(c.phi() - jet.phi(), 2 * math.pi)) >= 0.4:
        continue
    t = c.pseudoTrack()
    if not (t.pt() > 1.0 and t.hitPattern().numberOfValidPixelHits() >= 1 and t.normalizedChi2() < 5
            and abs(t.dxy(pv.position())) < 0.2 and abs(t.dz(pv.position())) < 17):
        continue
    m = [r for r in trk if r.charge() == c.charge() and math.hypot(r.eta() - c.eta(), math.remainder(r.phi() - c.phi(), 2 * math.pi)) < 0.01]
    dz = t.dz(pv.position())
    print('%6.2f %6.3f  %-3s  %d    %.2f %8.1f      %6.1f %6.1f %6.1f      %.2f    %8.1f %7.1f' % (c.pt(), c.eta(), 'yes' if k in keys else 'no',
          c.fromPV(), c.puppiWeight(), dz * 1e4, c.dzError() * 1e4, t.dzError() * 1e4, m[0].dzError() * 1e4 if m else -1,
          math.cosh(c.eta()), dz / c.dzError(), dz / t.dzError()))
EOF
```

prints

```
   pT    eta  jet fromPV PUPPI  dz [um]  dzError: cand. pseudo RECO [um]  cosh(eta)  dz/err: cand. pseudo
 13.21 -1.544  yes  2    1.00   -255.7        15.6   38.3   38.3      2.45       -16.3    -6.7
 12.50 -1.565  yes  2    1.00   -202.0        31.2   78.0   76.8      2.50        -6.5    -2.6
  6.96 -1.603  yes  2    1.00    -14.2        30.4   78.4   78.4      2.58        -0.5    -0.2
  2.09 -1.686  yes  3    1.00     79.1        48.0  134.0  134.0      2.79         1.6     0.6
  1.39 -1.551  no   0    0.00 -50081.1       144.9  357.0  357.0      2.46      -345.7  -140.3
 11.05 -1.532  yes  1    1.00   -313.2        19.1   46.2   46.2      2.42       -16.4    -6.8
  1.45 -1.650  no   0    0.00 -64902.5       117.8  317.9  317.8      2.70      -551.2  -204.2
  1.31 -1.526  no   0    0.00  -3784.1        68.4  164.7  164.7      2.41       -55.3   -23.0
  1.38 -1.695  no   0    0.00 -43212.6        68.7  193.5  193.5      2.82      -628.8  -223.3
```

(The 9 of the tag info; `btag_25_BTag.txt` prints `dz()` of the packed candidate, which is taken at the vertex the
candidate is associated with and shifted to vertex 0: the same for the pileup tracks to 0.1 mm, $-0.41$ against
$-0.31\mm$ for the $\pi^-$ of 11.05 GeV, associated with vertex 4.)

The charged constituents of our $b$ jet that the tag info drops, and the origin of the tracks of the three slimmed
secondary vertices (Steps 1 and 2):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root 15_CaloHit/out/step7_RECO_15_CaloHit.root 16_Track/out/dump_16_Track.root <<'EOF'
import sys, math, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
from recoTruth import TrackOrigin
# the three slimmed secondary vertices with the origin of their tracks; the charged constituents of our b PUPPI jet that
# pfImpactParameterTagInfos does not select, with the quantities of its cuts (pseudo-track of the packed candidate)
mini, reco = Event(sys.argv[1]), Event(sys.argv[2])
org = TrackOrigin(reco, sys.argv[3])
pv = mini.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices')[0]
for sv in mini.get('vector<reco::VertexCompositePtrCandidate>', 'slimmedSecondaryVertices'):
    d = math.sqrt((sv.vx() - pv.x()) ** 2 + (sv.vy() - pv.y()) ** 2 + (sv.vz() - pv.z()) ** 2) * 10
    print('SV mass %.3f GeV, pT %.2f, %d tracks, %.3f mm from vertex 0:' % (sv.mass(), sv.pt(), sv.numberOfSourceCandidatePtrs(), d))
    for i in range(sv.numberOfSourceCandidatePtrs()):
        c = sv.sourceCandidatePtr(i).get()
        print('    track pT %5.2f  %s' % (c.pt(), org.of(c)['text']))
jet = [j for j in mini.get('vector<pat::Jet>', 'slimmedJetsPuppi') if abs(j.eta() + 1.575) < 0.01][0]
for i in range(jet.numberOfDaughters()):
    c = jet.daughterPtr(i).get()
    if c.charge() == 0 or c.bestTrack() is None: continue
    t = c.pseudoTrack()
    if t.pt() > 1.0 and t.normalizedChi2() < 5 and t.hitPattern().numberOfValidPixelHits() >= 1: continue
    print('constituent pT %.2f pdgId %d: pixel hits %d, hits %d, chi2/ndof %.1f, d_xy %.4f cm  %s' % (c.pt(), c.pdgId(), t.hitPattern().numberOfValidPixelHits(),
          t.hitPattern().numberOfValidHits(), t.normalizedChi2(), t.dxy(pv.position()), org.of(c)['text']))
EOF
```

prints (after the lines of `TrackOrigin` loading)

```
SV mass 0.661 GeV, pT 2.50, 2 tracks, 7.343 mm from vertex 0:
    track pT  1.29  pileup (bx 0, collision 57), TP 211
    track pT  1.21  signal: 211
SV mass 0.501 GeV, pT 3.18, 2 tracks, 1.142 mm from vertex 0:
    track pT  2.09  signal: 211
    track pT  1.09  signal: -211
SV mass 0.670 GeV, pT 36.76, 3 tracks, 5.877 mm from vertex 0:
    track pT 11.05  B-: -211 of the D0
    track pT 13.21  B-: 211 of the D0
    track pT 12.50  B-: 22 of the D*0_0 (Geant4 11 from it)
constituent pT 0.47 pdgId 211: pixel hits 3, hits 16, chi2/ndof 0.0, d_xy -0.0090 cm  signal: 211
constituent pT 3.64 pdgId 211: pixel hits 3, hits 19, chi2/ndof 9.0, d_xy -0.0685 cm  B-: 22 of the D*0_0 (Geant4 -11 from it)
```

(The positron of the conversion is a PF charged hadron, pdgId 211; its $\chi^2/n_\mathrm{dof}$ of 9 fails
`maximumChiSquared = 5`. The pion of 0.47 GeV fails `minimumTransverseMomentum = 1.0`.)

The track-probability calibrations of jet probability in both global tags (yellow box 1, red box 2):

```bash
python3 - 150X_mcRun3_2025_realistic_v1 150X_mcRun4_realistic_v1 <<'EOF'
import sys, re, subprocess
# the track-probability calibrations of jet probability in a global tag: tag and date of the last IOV inserted
def sh(*a): return re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run(a, capture_output=True, text=True).stdout)
for g in sys.argv[1:]:
    for r in [l.split() for l in sh('conddb', 'list', g).splitlines() if len(l.split()) >= 3]:
        if r[0] in ('BTagTrackProbability2DRcd', 'BTagTrackProbability3DRcd'):
            iov = [l.split() for l in sh('conddb', 'list', r[2]).splitlines() if re.search(r'\b[0-9a-f]{40}\b', l)][-1]
            print('%-30s %-26s %-40s inserted %s' % (g, r[0], r[2], iov[1]))
EOF
```

prints

```
150X_mcRun3_2025_realistic_v1  BTagTrackProbability2DRcd  TrackProbabilityCalibration_2D_MC53X_v3  inserted 2013-12-04
150X_mcRun3_2025_realistic_v1  BTagTrackProbability3DRcd  JPcalib_MC94X_2017_v1                    inserted 2017-12-07
150X_mcRun4_realistic_v1       BTagTrackProbability2DRcd  TrackProbabilityCalibration_2D_MC53X_v3  inserted 2013-12-04
150X_mcRun4_realistic_v1       BTagTrackProbability3DRcd  JPcalib_MC81X_v1                         inserted 2017-04-28
```

(`auto:phase1_2025_realistic` = `150X_mcRun3_2025_realistic_v1` and `auto:phase2_realistic_T33` =
`150X_mcRun4_realistic_v1`: `Configuration/AlCa/python/autoCond.py`, printed with `python3 -c "from
Configuration.AlCa.autoCond import autoCond; print(autoCond['phase1_2025_realistic'],
autoCond['phase2_realistic_T33'][0])"`.)

The packing of the track errors with the tables of versions 0 and 1, on the tracks of our event (red box 2):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, os, math, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
# the packing of the track errors in MiniAOD: the tables of covariance versions 0 (Phase-2 job) and 1 (our job), and the
# d_xy and d_sz errors of the generalTracks of our event (pT > 0.95 GeV, a pixel hit) packed and unpacked with each;
# for version 1 the d_xy error that our MiniAOD stores for the same particle (packed candidate within dR 0.01)
ROOT.gSystem.Load('libDataFormatsPatCandidates')
ROOT.gInterpreter.Declare('#include "DataFormats/PatCandidates/interface/CovarianceParameterization.h"')
D = os.path.expandvars('$CMSSW_RELEASE_BASE/external/el9_amd64_gcc12/data/DataFormats/PatCandidates/data')
ev, mini = Event(sys.argv[1]), Event(sys.argv[2])
pc = [c for c in mini.get('vector<pat::PackedCandidate>', 'packedPFCandidates') if c.charge() != 0 and c.hasTrackDetails()]
trk = [t for t in ev.get('vector<reco::Track>', 'generalTracks')
       if t.pt() > 0.95 and t.hitPattern().numberOfValidPixelHits() >= 1]
print('generalTracks with pT > 0.95 GeV and a pixel hit: %d, %d of them beyond |eta| = 2.5' % (len(trk), sum(1 for t in trk if abs(t.eta()) > 2.5)))
for v in (0, 1):
    f = ROOT.TFile.Open('%s/CovarianceParameterization_version%d.root' % (D, v))
    ax = f.Get('covariance_dxy_dxy_pixel_parametrization').GetYaxis(); p = f.Get('schemas/8/33/param')
    c = ROOT.CovarianceParameterization(); c.load(v)
    rel, off = [], []
    for t in trk:
        nh, npx = t.hitPattern().numberOfValidHits(), t.hitPattern().numberOfValidPixelHits()
        r = [math.sqrt(c.unpack(int(c.pack(t.covariance(i, i), 8, i, i, t.pt(), t.eta(), nh, npx)), 8, i, i, t.pt(), t.eta(), nh, npx) / t.covariance(i, i)) for i in (3, 4)]
        rel.append(abs(r[0] - 1))
        if max(abs(x - 1) for x in r) > 0.01:
            m = [c for c in pc if c.charge() == t.charge() and math.hypot(c.eta() - t.eta(), math.remainder(c.phi() - t.phi(), 2 * math.pi)) < 0.01]
            off.append((t.pt(), t.eta(), r[0], r[1], t.dxyError() * 1e4, '%.0f um' % (m[0].dxyError() * 1e4) if m else 'no packed candidate'))
    rel.sort()
    print('version %d: |eta| axis %d bins %.1f-%.1f; schema 8, d_xy: method %d (2 = logPack), target %d (1 = ratio to the table), range [%g, %g]'
          % (v, ax.GetNbins(), ax.GetXmin(), ax.GetXmax(), f.Get('schemas/8/33/method').GetVal(), f.Get('schemas/8/33/target').GetVal(), p[0], p[1]))
    print('   sigma(d_xy) packed/original - 1: median %.1e, 99 %% quantile %.1e; tracks off by more than 1 %% (d_xy or d_sz): %d' % (rel[len(rel) // 2], rel[int(0.99 * len(rel))], len(off)))
    for o in off: print('      pT %.2f eta %6.3f   sigma ratio d_xy %.3f  d_sz %.3f   d_xy error %.0f um%s' % (o[:5] + (', in our MiniAOD %s' % o[5] if v == 1 else '',)))
EOF
```

prints

```
generalTracks with pT > 0.95 GeV and a pixel hit: 357, 36 of them beyond |eta| = 2.5
version 0: |eta| axis 20 bins 0.0-2.5; schema 8, d_xy: method 2 (2 = logPack), target 1 (1 = ratio to the table), range [-4, 4]
   sigma(d_xy) packed/original - 1: median 5.6e-05, 99 % quantile 1.2e-04; tracks off by more than 1 % (d_xy or d_sz): 2
      pT 1.49 eta -2.836   sigma ratio d_xy 0.774  d_sz 0.690   d_xy error 1861 um
      pT 8.40 eta -2.781   sigma ratio d_xy 0.447  d_sz 1.000   d_xy error 5539 um
version 1: |eta| axis 20 bins 0.0-2.5; schema 8, d_xy: method 2 (2 = logPack), target 1 (1 = ratio to the table), range [-4, 4]
   sigma(d_xy) packed/original - 1: median 6.1e-05, 99 % quantile 1.2e-01; tracks off by more than 1 % (d_xy or d_sz): 8
      pT 1.47 eta  2.772   sigma ratio d_xy 1.000  d_sz 0.722   d_xy error 1384 um, in our MiniAOD 1026 um
      pT 1.12 eta  0.581   sigma ratio d_xy 1.000  d_sz 1.479   d_xy error 94 um, in our MiniAOD 94 um
      pT 1.49 eta -2.836   sigma ratio d_xy 0.875  d_sz 0.463   d_xy error 1861 um, in our MiniAOD 1629 um
      pT 8.40 eta -2.781   sigma ratio d_xy 0.137  d_sz 1.000   d_xy error 5539 um, in our MiniAOD no packed candidate
      pT 1.03 eta -2.714   sigma ratio d_xy 1.000  d_sz 0.863   d_xy error 1408 um, in our MiniAOD 1408 um
      pT 1.30 eta -2.779   sigma ratio d_xy 0.654  d_sz 0.534   d_xy error 1730 um, in our MiniAOD 1731 um
      pT 1.02 eta -1.588   sigma ratio d_xy 4.897  d_sz 1.000   d_xy error 106 um, in our MiniAOD 517 um
      pT 1.01 eta -0.163   sigma ratio d_xy 1.000  d_sz 0.888   d_xy error 334 um, in our MiniAOD 334 um
```

(The $d_{xy}$ errors stored in our MiniAOD, packed with version 1, agree with the script for 6 of the 7 tracks that
have a packed candidate, among them the factor 4.9 of the track at $\eta=-1.588$ (106 µm stored as 517 µm); for the
track at $\eta=2.772$ the script keeps 1384 µm and MiniAOD stores 1026 µm, not explained. The table also has 40 bins
in pT from 0.1 to 500 GeV and hits from 3 to 25.)

## Step 2: the secondary vertices

```mermaid
flowchart LR
  pf["particleFlow (tracks), offlinePrimaryVertices"] --> f["inclusiveCandidateVertexFinder<br/>InclusiveCandidateVertexFinder, RecoVertex/AdaptiveVertexFinder"]
  f --> m["candidateVertexMerger<br/>CandidateVertexMerger"] --> a["candidateVertexArbitrator<br/>CandidateVertexArbitrator"] --> s["inclusiveCandidateSecondaryVertices<br/>CandidateVertexMerger"]
  s --> sl["slimmedSecondaryVertices<br/>PATSecondaryVertexSlimmer (PAT)"]
  sl --> ti["pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags<br/>CandSecondaryVertexProducer, RecoBTag/SecondaryVertex"]
  ip["pfImpactParameterTagInfos... (Step 1)"] --> ti
  ti --> deep["DeepJet, ParticleNet, UParT (Step 3)"]
  sl --> deep
```

### The commands

`recoParams.py` on the RECO configuration of chapter 15 (Overview). Release lines:
`RecoVertex/AdaptiveVertexFinder/plugins/InclusiveVertexFinder.h` (56-57 `tracks = particleFlow`, `minHits = 0` for
candidates; 62-65 `maximumLongitudinalImpactParameter = 0.3`, `maximumTimeSignificance = 3.0`, `minPt = 0.8`,
`maxNTracks = 30`; 70-73 `seedMin3DIPSignificance = 1.2`, `seedMin3DIPValue = 0.005`, `clusterMaxDistance = 0.05`,
`clusterMaxSignificance = 4.5`; 76 clusterizer `maxTimeSignificance = 3.5`; 79-81 `vertexMinAngleCosine = 0.95`,
`vertexMinDLen2DSig = 2.5`, `vertexMinDLenSig = 0.5`; 89-91 `avr`, `primcut 1`, `seccut 3`; 159-163 the track filter;
207 the $|d_z|$ cut; 209-214 the time cut, `if (edm::isFinite(tt.timeExt()) && pv.covariance(3, 3) > 0.) {  // only
apply if time available`; 241 clusters with more than `maxNTracks` skipped; 287-289 the 2.5$\sigma$ on its own fit);
`RecoVertex/AdaptiveVertexFinder/python/inclusiveCandidateVertexFinder_cfi.py` (a clone of the defaults);
`candidateVertexMerger_cfi.py` (5-6 `maxFraction = 0.7`, `minSignificance = 2`);
`RecoVertex/AdaptiveVertexFinder/plugins/VertexArbitrators.cc` (68-78 `dRCut 0.4`, `distCut 0.04`, `sigCut 5.0`,
`trackMinLayers 4`, `trackMinPt 0.4`, `trackMinPixels 1`, `maxTimeSignificance 3.5`);
`RecoVertex/AdaptiveVertexFinder/python/inclusiveVertexing_cff.py` (23-26 `inclusiveCandidateSecondaryVertices`: 0.2,
10; 61-68 only `pp_on_XeXe_2017` and `pp_on_AA` modify the chain); `RecoVertex/AdaptiveVertexFinder/src/TracksClusteringFromDisplacedSeed.cc`
(15, 45-48, 75: the time of a seed and its tracks); `RecoVertex/AdaptiveVertexFinder/interface/TrackVertexArbitration.h`
(100, 199-207, 223); `TrackingTools/TransientTrack/src/TransientTrackBuilder.cc` (32-41: a candidate gives its track a
time only if it has one); `TrackingTools/TransientTrack/interface/CandidatePtrTransientTrack.h` (85-86, NaN without);
`RecoVertex/PrimaryVertexProducer/interface/VertexTimeAlgorithmBase.h` (37-49, the time error of a vertex);
`RecoVertex/AdaptiveVertexFinder/interface/SVTimeHelpers.h` (11-31, the time of a secondary vertex from its tracks);
`RecoBTag/SecondaryVertex/python/pfInclusiveSecondaryVertexFinderTagInfos_cfi.py` (7 `extSVCollection`, 8
`extSVDeltaRToJet = 0.3`, 9 `useExternalSV`, 10 `fracPV = 0.79`, 11 `distSig2dMin = 2.0`);
`RecoBTag/SecondaryVertex/python/vertexCuts_cff.py` (5-19: `distVal2dMax = 2.5`, `maxDeltaRToJetAxis = 0.4`,
`v0Filter.k0sMassWindow = 0.05`, `multiplicityMin = 2`, `massMax = 6.5`, `distVal2dMin = 0.01`);
`PhysicsTools/PatAlgos/python/slimming/MicroEventContent_cff.py` (224-226, `offlineSlimmedPrimaryVertices4D` kept under
`phase2_timing`); `RecoTauTag/RecoTau/python/tools/runTauIdMVA.py` (991, the 4D vertices of `deepTau2026v2p5`).

### Our analysis code

The tracks that enter the vertex finder in our event, and the times (red boxes 1 and 2):

```bash
python3 - 15_CaloHit/out/step7_RECO_15_CaloHit.root <<'EOF'
import sys, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
# the tracks that enter inclusiveCandidateVertexFinder (PF candidates with a track, pT >= 0.8 GeV, |dz(PV0)| <= 0.3 cm),
# the vertex each was fitted into (weight > 0.5), the vertices within 0.3 cm of vertex 0; the times of the event
ev = Event(sys.argv[1])
pv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
pfs = [c for c in ev.get('vector<reco::PFCandidate>', 'particleFlow') if c.trackRef().isNonnull()]
win = [c for c in pfs if c.trackRef().pt() >= 0.8 and abs(c.trackRef().dz(pv[0].position())) <= 0.3]
def fitted(t):
    for i, v in enumerate(pv):
        if v.trackWeight(ROOT.reco.TrackBaseRef(t)) > 0.5: return i
    return -1
w = [fitted(c.trackRef()) for c in win]
print('PF candidates with a track %d; in the window (pT >= 0.8, |dz(PV0)| <= 0.3 cm) %d: fitted into vertex 0 %d, another vertex %d, none %d'
      % (len(pfs), len(win), w.count(0), sum(1 for x in w if x > 0), w.count(-1)))
print('vertices within 0.3 cm of vertex 0 in z (vertex 0 included): %d of %d' % (sum(1 for v in pv if abs(v.z() - pv[0].z()) <= 0.3), len(pv)))
print('PF candidates with a track and a valid time: %d; vertex 0: t = %g ns, covariance(3,3) = %g'
      % (sum(1 for c in pfs if c.isTimeValid()), pv[0].t(), pv[0].covariance(3, 3)))
EOF
```

prints

```
PF candidates with a track 1635; in the window (pT >= 0.8, |dz(PV0)| <= 0.3 cm) 63: fitted into vertex 0 22, another vertex 20, none 21
vertices within 0.3 cm of vertex 0 in z (vertex 0 included): 5 of 50
PF candidates with a track and a valid time: 0; vertex 0: t = 0 ns, covariance(3,3) = 0
```

The vertices near the $b$ jet and their tracks: `btag_25_BTag.txt` section 2 and the secondary-vertex block of Step 1.

## Step 3: the networks

```mermaid
flowchart LR
  pc["packedPFCandidates, lostTracks"] --> dfti["pfDeepFlavourTagInfos...<br/>DeepFlavourTagInfoProducer, RecoBTag/FeatureTools"]
  sv["slimmedSecondaryVertices"] --> dfti
  csv["pfDeepCSVTagInfos... (IP + SV, Steps 1-2)"] --> dfti
  dfti --> dfjt["pfDeepFlavourJetTags...<br/>DeepFlavourONNXJetTagsProducer, RecoBTag/ONNXRuntime<br/>DeepJet_Run3_122X.onnx"]
  pc --> pnti["pfParticleNetFromMiniAODAK4PuppiCentral/ForwardTagInfos...<br/>ParticleNetFeatureEvaluator"]
  sv --> pnti
  pnti --> pnjt["...JetTags<br/>BoostedJetONNXJetTagsProducer<br/>ParticleNetFromMiniAODAK4/PUPPI/*"]
  pc --> uti["pfUnifiedParticleTransformerAK4(V1)TagInfos...<br/>UnifiedParticleTransformerAK4TagInfoProducer"]
  sv --> uti
  uti --> ujt["...JetTags<br/>UnifiedParticleTransformerAK4ONNXJetTagsProducer<br/>UParTAK4/PUPPI/V01 (V1: V00)"]
  dfjt --> jets["updatedPatJets... -> slimmedJetsPuppi"]
  pnjt --> jets
  ujt --> jets
```

### The commands

The small job and `recoParams.py` of the Overview. Release lines: `PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py`
(21-38 CHS: `pfParticleNetFromMiniAODAK4CHSCentralJetTagsAll`; 49-61 the PUPPI discriminators: DeepJet, ParticleNet
central and forward, UParT, UParT V1; 63-75 `updateJetCollection` of the PUPPI jets, 71 `AK4PFPuppi`);
`RecoBTag/FeatureTools/plugins/DeepFlavourTagInfoProducer.cc` (175 `shallow_tag_infos`, 176 `jet_radius = 0.4`, 188
`run_deepVertex = false`, 191-192 `min_jet_pt = 15`, `max_jet_eta = 2.5`, 265 the loop over all jets, 298
`jetToFeatures`, 300 `npv = vtxs->size()`, 306-307 `bTagToFeatures`, 317 the vertices within `jet_radius`, without
the cuts of the tag info, 500-501 the only use of `max_jet_eta` and `min_jet_pt`, inside `run_deepVertex`);
`RecoBTag/FeatureTools/interface/ChargedCandidateConverter.h` (56 and 58: `Sip3dSig`, `Sip2dSig` bounded below at
-1); `RecoBTag/ONNXRuntime/plugins/DeepFlavourONNXJetTagsProducer.cc` (44-51 the input sizes: 15 global, 25 x 16
charged, 25 x 6 neutral, 4 x 12 vertices, the jet pT; 83-84 the default `model_path`
`RecoBTag/Combined/data/DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx`; 118-135 every tag info evaluated);
`RecoBTag/ONNXRuntime/plugins/UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` (95-96 the default model
`UParTAK4/PUPPI/V01/modelfile/model.onnx`; 137-138 -1 unless the features are filled; 173-176 at most 29 charged, 5 lost
tracks, 25 neutral, 5 vertices); `RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc`
(174-175 defaults `min_jet_pt = 0`, `max_jet_eta = 2.5`; 228-233 `is_filled = false` beyond them);
`RecoBTag/ONNXRuntime/python/pfUnifiedParticleTransformerAK4V1_cff.py` (12 `UParTAK4/PUPPI/V00/UParTAK4.onnx`);
`RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py` (15-24 CHS forward, 26-32 PUPPI central $|\eta|$
0-2.5, 34-40 PUPPI forward 2.5-5.0, 43-48 the CHS central model, 91-96 the PUPPI central model, 115-120 the forward
classes `probq probg` and the regression); `RecoBTag/Combined/python/pfDeepCSVJetTags_cfi.py` (13-19 `phase1Pixel` ->
`DeepCSV_PhaseI.json`, 21-27 `phase2_common` -> `DeepCSV_PhaseII.json`); `PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py`
(353-355, `phase2_common`: `deepTau2026v2p5`); `HLTrigger/Configuration/python/HLT_75e33/modules/hltPfDeepFlavourJetTags_cfi.py`
(20, `DeepFlavourV02_PhaseII/DeepJet_retraining_phase2_new_inputs.onnx`). The data package:
`$CMSSW_RELEASE_BASE/config/toolbox/el9_amd64_gcc12/tools/selected/cmsswdata.xml` (69
`RecoBTag/Combined=V01-29-00`, 173 the search path); `$D/ParticleNetFromMiniAODAK4/README.md` (lines 5-6 "The training
sample consists of about 80M jets sampled uniformly in pT and eta and taken from a large mix of physics processes
including ggH, DY, QCD, and tt from the Run2UL2018 samples."; 8-9 "The scope of the forward network is reduced with
respect to the central training, performing q vs. g tagging and jet pT regression."); `ls $D/UParTAK4/PUPPI/V00
$D/UParTAK4/PUPPI/V01/modelfile $D/DeepFlavourV04_12X_training` lists `UParTAK4.onnx`, `model.onnx`,
`DeepJet_Run3_122X.onnx` and nothing else.

### Our analysis code

The inputs and outputs of the networks, from the files of the data package:

```bash
python3 - /cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/data-RecoBTag-Combined/V01-29-00/RecoBTag/Combined/data <<'EOF'
import sys, os, json
import onnxruntime as ort
# the inputs and outputs of the networks of the PAT job: shapes from the ONNX files of the data package (-1: free)
D = sys.argv[1]
for f in ('DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx', 'ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx',
          'ParticleNetFromMiniAODAK4/PUPPI/Forward/modelfile/model.onnx', 'UParTAK4/PUPPI/V01/modelfile/model.onnx', 'UParTAK4/PUPPI/V00/UParTAK4.onnx'):
    s = ort.InferenceSession(os.path.join(D, f), providers=['CPUExecutionProvider'])
    shp = lambda x: 'x'.join(str(d) if isinstance(d, int) else '-1' for d in x.shape)
    print('%s\n   in : %s\n   out: %s' % (f, ', '.join('%s %s' % (i.name, shp(i)) for i in s.get_inputs()),
                                         ', '.join('%s %s' % (o.name, shp(o)) for o in s.get_outputs())))
for f in ('ParticleNetFromMiniAODAK4/PUPPI/Central/preprocess.json', 'ParticleNetFromMiniAODAK4/PUPPI/Forward/preprocess.json'):
    j = json.load(open(os.path.join(D, f)))
    print('%s: %s; classes %s' % (f, ', '.join('%s %d x %d' % (k, j[k]['max_length'], len(j[k]['var_names'])) for k in j['input_names']), j['output_names']))
EOF
```

prints

```
DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx
   in : input_1 -1x15, input_2 -1x25x16, input_3 -1x25x6, input_4 -1x4x12, input_5 -1x1
   out: ID_pred/Softmax:0 -1x6, jet_pt -1x1
ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx
   in : pf_points -1x2x-1, pf_features -1x41x-1, pf_mask -1x1x-1, sv_points -1x2x-1, sv_features -1x10x-1, sv_mask -1x1x-1, lt_points -1x2x-1, lt_features -1x19x-1, lt_mask -1x1x-1
   out: output -1x20
ParticleNetFromMiniAODAK4/PUPPI/Forward/modelfile/model.onnx
   in : pf_points -1x2x-1, pf_features -1x40x-1, pf_mask -1x1x-1, sv_points -1x2x-1, sv_features -1x10x-1, sv_mask -1x1x-1, lt_points -1x2x-1, lt_features -1x19x-1, lt_mask -1x1x-1
   out: output -1x6
UParTAK4/PUPPI/V01/modelfile/model.onnx
   in : input_1 -1x-1x25, input_2 -1x-1x18, input_3 -1x-1x8, input_4 -1x-1x14, input_5 -1x-1x4, input_6 -1x-1x4, input_7 -1x-1x4, input_8 -1x-1x4
   out: softmax -1x30
UParTAK4/PUPPI/V00/UParTAK4.onnx
   in : input_1 1x-1x25, input_2 1x-1x18, input_3 1x-1x8, input_4 1x-1x14, input_5 1x-1x4, input_6 1x-1x4, input_7 1x-1x4, input_8 1x-1x4
   out: softmax -1x30
ParticleNetFromMiniAODAK4/PUPPI/Central/preprocess.json: pf_points 50 x 2, pf_features 50 x 41, pf_mask 50 x 1, sv_points 5 x 2, sv_features 5 x 10, sv_mask 5 x 1, lt_points 5 x 2, lt_features 5 x 19, lt_mask 5 x 1; classes ['label_mu', 'label_el', 'label_taup_1h0p', 'label_taup_1h1p', 'label_taup_1h2p', 'label_taup_3h0p', 'label_taup_3h1p', 'label_taum_1h0p', 'label_taum_1h1p', 'label_taum_1h2p', 'label_taum_3h0p', 'label_taum_3h1p', 'label_b', 'label_c', 'label_uds', 'label_g', 'target_pt', 'target_pt_q16', 'target_pt_q84', 'target_pt_nu']
ParticleNetFromMiniAODAK4/PUPPI/Forward/preprocess.json: pf_points 35 x 2, pf_features 35 x 40, pf_mask 35 x 1, sv_points 5 x 2, sv_features 5 x 10, sv_mask 5 x 1, lt_points 5 x 2, lt_features 5 x 19, lt_mask 5 x 1; classes ['label_q', 'label_g', 'target_pt', 'target_pt_q16', 'target_pt_q84', 'target_pt_nu']
```

(UParT: input 1 charged x 25, 2 lost tracks x 18, 3 neutral x 8, 4 vertices x 14, 5-8 the four-vectors of each for
the pair features; the numbers of objects, 29, 5, 25, 5, in `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` lines
173-176. Its 30 outputs: the `flav_names` of `params_25_BTag.txt`.)

The neutral constituents of our $b$ jet (the DeepJet neutral inputs):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, math, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
# the neutral constituents of our b PUPPI jet (DeepJet takes those above min_candidate_pt = 0.95 GeV)
ev = Event(sys.argv[1])
jet = [j for j in ev.get('vector<pat::Jet>', 'slimmedJetsPuppi') if abs(j.eta() + 1.575) < 0.01][0]
neu = []
for i in range(jet.numberOfDaughters()):
    c = jet.daughterPtr(i).get()
    if c.charge() == 0:
        neu.append((c.pt(), c.pdgId(), c.puppiWeight()))
for pt, pid, w in sorted(neu, reverse=True):
    print('neutral constituent pT %.2f pdgId %d PUPPI weight %.2f' % (pt, pid, w))
print('%d neutral constituents, %d above 0.95 GeV' % (len(neu), sum(1 for n in neu if n[0] > 0.95)))
EOF
```

prints

```
neutral constituent pT 5.76 pdgId 22 PUPPI weight 1.00
neutral constituent pT 3.86 pdgId 22 PUPPI weight 1.00
neutral constituent pT 2.38 pdgId 22 PUPPI weight 1.00
neutral constituent pT 2.34 pdgId 22 PUPPI weight 1.00
neutral constituent pT 2.28 pdgId 22 PUPPI weight 1.00
neutral constituent pT 1.95 pdgId 22 PUPPI weight 1.00
neutral constituent pT 1.43 pdgId 22 PUPPI weight 1.00
7 neutral constituents, 7 above 0.95 GeV
```

The two configurations compared (red box): the effective configurations of the default 2025 and Phase-2 RECO+PAT jobs,
written by `cmsDriver.py --no_exec` into a scratch directory (nothing runs), the dependency closure of `slimmedJets`,
`slimmedJetsPuppi` and `slimmedSecondaryVertices` (every `InputTag` followed, the cases of a `SwitchProducer`
included), the md5 of `dumpPython()` of the modules of b tagging and truth flavour, the model files they read, and a
few parameters of the packing and of the vertex finder (Steps 1 and 2):

```bash
S=/tmp/$USER/btag25; mkdir -p $S
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/p2_cfg.py --no_exec > $S/p2_driver.log 2>&1
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename $S/r3_cfg.py --no_exec > $S/r3_driver.log 2>&1
for c in p2 r3; do echo "== $c"; python3 - $S/${c}_cfg.py slimmedJets,slimmedJetsPuppi,slimmedSecondaryVertices \
  'TagInfos|JetTags|candidateVertex|inclusiveCandidate|SecondaryVertices|FlavourAssociation|patJetPartons|pixelClusterTagInfos' <<'EOF'
import sys, re, hashlib, importlib.util
import FWCore.ParameterSet.Config as cms
# the b-tagging modules of one effective configuration (cmsDriver --no_exec; nothing runs): the modules needed for
# slimmedJets, slimmedJetsPuppi, slimmedSecondaryVertices (following every InputTag), the md5 of dumpPython() of the
# b-tagging and truth-flavour ones, and every model file they read
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
def mod(l):
    x = getattr(p, l, None)
    return x if isinstance(x, (cms.EDProducer, cms.EDFilter)) or (x is not None and type(x).__name__.startswith('SwitchProducer')) else None
def tags(ps):
    out = []
    for n in ps.parameterNames_():
        v = getattr(ps, n)
        if isinstance(v, cms.InputTag): out.append(v.getModuleLabel())
        elif isinstance(v, cms.VInputTag): out += [cms.InputTag(t).getModuleLabel() if isinstance(t, str) else t.getModuleLabel() for t in v]
        elif isinstance(v, cms.PSet): out += tags(v)
        elif isinstance(v, cms.VPSet): [out.extend(tags(x)) for x in v]
    return out
def deps(x):
    if type(x).__name__.startswith('SwitchProducer'):
        r = []
        for c in x.parameterNames_():
            cx = getattr(x, c); r += tags(cx) if hasattr(cx, 'parameterNames_') else []
        return r
    return tags(x)
seen, todo = set(), sys.argv[2].split(',')
while todo:
    l = todo.pop()
    if l in seen or mod(l) is None: continue
    seen.add(l); todo += deps(mod(l))
pat = re.compile(sys.argv[3])
bt = sorted(l for l in seen if pat.search(l))
print('closure %d modules, %d of b tagging and truth flavour' % (len(seen), len(bt)))
for l in bt:
    x = mod(l); x = getattr(x, 'cpu', x) if type(x).__name__.startswith('SwitchProducer') else x
    print('%-75s %s %s' % (l, x.type_(), hashlib.md5(x.dumpPython().encode()).hexdigest()[:8]))
files = set()
for l in seen:
    x = mod(l); d = x.dumpPython()
    for f in re.findall(r"'(RecoBTag/Combined/data/[^']+)'", d): files.add((f, l))
print('model files read by the closure:')
for f in sorted(set(f for f, l in files)): print('   ', f)
allp = [l for l in p.producers_()]
print('any producer of the whole configuration naming PhaseII or DeepFlavourV0[12]:', [l for l in allp if re.search('PhaseII|DeepFlavourV0[12]_|phase2_new', p.producers_()[l].dumpPython())])
EOF
python3 - $S/${c}_cfg.py <<'EOF'
import sys, importlib.util
# a few parameters of one effective configuration: the packing of the candidates, the vertex finder, the 4D vertices
spec = importlib.util.spec_from_file_location('cfg', sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); p = m.process
g = lambda l: getattr(p, l, None)
pk = g('packedPFCandidates')
print('packedPFCandidates covarianceVersion %s storeTiming %s' % (pk.covarianceVersion.value(), pk.storeTiming.value()))
v = g('inclusiveCandidateVertexFinder')
print('inclusiveCandidateVertexFinder maximumLongitudinalImpactParameter %s maximumTimeSignificance %s minPt %s maxNTracks %s clusterizer.maxTimeSignificance %s primaryVertices %s tracks %s' % (
    v.maximumLongitudinalImpactParameter.value(), v.maximumTimeSignificance.value(), v.minPt.value(), v.maxNTracks.value(),
    v.clusterizer.maxTimeSignificance.value(), v.primaryVertices.value(), v.tracks.value()))
a = g('candidateVertexArbitrator'); print('candidateVertexArbitrator maxTimeSignificance', a.maxTimeSignificance.value() if hasattr(a, 'maxTimeSignificance') else 'default')
print('offlineSlimmedPrimaryVertices4D:', 'present' if g('offlineSlimmedPrimaryVertices4D') is not None else 'absent')
readers = [l for l, x in p.producers_().items() if 'offlineSlimmedPrimaryVertices4D' in x.dumpPython()]
print('producers reading offlineSlimmedPrimaryVertices4D:', readers)
ec = [c for c in p.MINIAODSIMoutput.outputCommands if '4D' in c]
print('MINIAODSIMoutput keeps:', ec)
print('tau IDs with 2026:', [l for l in p.producers_() if '2026' in l])
EOF
done
```

prints, for Phase-2 (`p2`) in full, and the lines where 2025 (`r3`) differs:

```
== p2
closure 598 modules, 51 of b tagging and truth flavour
candidateVertexArbitrator                                                   CandidateVertexArbitrator 423e8669
candidateVertexArbitratorCvsL                                               CandidateVertexArbitrator 172cebc3
candidateVertexMerger                                                       CandidateVertexMerger 18577e72
candidateVertexMergerCvsL                                                   CandidateVertexMerger e61035d4
inclusiveCandidateSecondaryVertices                                         CandidateVertexMerger 316446dd
inclusiveCandidateSecondaryVerticesCvsL                                     CandidateVertexMerger 6d402475
inclusiveCandidateVertexFinder                                              InclusiveCandidateVertexFinder 7bd49bb6
inclusiveCandidateVertexFinderCvsL                                          InclusiveCandidateVertexFinder b88a21c7
inclusiveSecondaryVertices                                                  VertexMerger aea71c6f
patJetFlavourAssociation                                                    JetFlavourClustering b6f20e45
patJetFlavourAssociationLegacy                                              JetFlavourIdentifier ea927637
patJetFlavourAssociationLegacyPuppi                                         JetFlavourIdentifier 3bbef403
patJetFlavourAssociationPuppi                                               JetFlavourClustering 7d79c0e9
patJetPartons                                                               HadronAndPartonSelector 835621ae
patJetPartonsLegacy                                                         PartonSelector 674125ca
pfDeepCSVJetTags                                                            DeepFlavourJetTagsProducer cd6e67e4
pfDeepCSVJetTagsPuppi                                                       DeepFlavourJetTagsProducer e81dc0fe
pfDeepCSVTagInfos                                                           DeepNNTagInfoProducer 1fcdd52d
pfDeepCSVTagInfosPuppi                                                      DeepNNTagInfoProducer b8df7118
pfDeepCSVTagInfosSlimmedPuppiWithDeepTags                                   DeepNNTagInfoProducer 74416c1e
pfDeepFlavourJetTagsSlimmedPuppiWithDeepTags                                DeepFlavourONNXJetTagsProducer e7f1ace0
pfDeepFlavourTagInfosSlimmedPuppiWithDeepTags                               DeepFlavourTagInfoProducer 31d513df
pfImpactParameterTagInfos                                                   CandIPProducer f10417a8
pfImpactParameterTagInfosPuppi                                              CandIPProducer 8a55b788
pfImpactParameterTagInfosSlimmedPuppiWithDeepTags                           CandIPProducer c9a3141f
pfInclusiveSecondaryVertexFinderTagInfos                                    CandSecondaryVertexProducer a4af3e76
pfInclusiveSecondaryVertexFinderTagInfosPuppi                               CandSecondaryVertexProducer 6e8e8437
pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags            CandSecondaryVertexProducer ae2039d8
pfJetBProbabilityBJetTags                                                   JetTagProducer 8e56791d
pfJetBProbabilityBJetTagsPuppi                                              JetTagProducer ed6ad3ca
pfJetProbabilityBJetTags                                                    JetTagProducer 360c35e5
pfJetProbabilityBJetTagsPuppi                                               JetTagProducer 2217c2cc
pfParticleNetFromMiniAODAK4CHSCentralDiscriminatorsJetTagsSlimmedDeepFlavour BTagProbabilityToDiscriminator 9f601c01
pfParticleNetFromMiniAODAK4CHSCentralJetTagsSlimmedDeepFlavour              BoostedJetONNXJetTagsProducer 56fa6bee
pfParticleNetFromMiniAODAK4CHSCentralTagInfosSlimmedDeepFlavour             ParticleNetFeatureEvaluator 0233b063
pfParticleNetFromMiniAODAK4PuppiCentralDiscriminatorsJetTagsSlimmedPuppiWithDeepTags BTagProbabilityToDiscriminator eac8b28e
pfParticleNetFromMiniAODAK4PuppiCentralJetTagsSlimmedPuppiWithDeepTags      BoostedJetONNXJetTagsProducer 6a4c4cdd
pfParticleNetFromMiniAODAK4PuppiCentralTagInfosSlimmedPuppiWithDeepTags     ParticleNetFeatureEvaluator 48416c97
pfParticleNetFromMiniAODAK4PuppiForwardDiscriminatorsJetTagsSlimmedPuppiWithDeepTags BTagProbabilityToDiscriminator 1864b6d9
pfParticleNetFromMiniAODAK4PuppiForwardJetTagsSlimmedPuppiWithDeepTags      BoostedJetONNXJetTagsProducer ea9f8857
pfParticleNetFromMiniAODAK4PuppiForwardTagInfosSlimmedPuppiWithDeepTags     ParticleNetFeatureEvaluator fadc6c66
pfTrackCountingHighEffBJetTags                                              JetTagProducer 089ad3e4
pfTrackCountingHighEffBJetTagsPuppi                                         JetTagProducer 4867b246
pfUnifiedParticleTransformerAK4DiscriminatorsJetTagsSlimmedPuppiWithDeepTags BTagProbabilityToDiscriminator 0bfe33d8
pfUnifiedParticleTransformerAK4JetTagsSlimmedPuppiWithDeepTags              UnifiedParticleTransformerAK4ONNXJetTagsProducer 2197b3ae
pfUnifiedParticleTransformerAK4TagInfosSlimmedPuppiWithDeepTags             UnifiedParticleTransformerAK4TagInfoProducer a12a3d62
pfUnifiedParticleTransformerAK4V1DiscriminatorsJetTagsSlimmedPuppiWithDeepTags BTagProbabilityToDiscriminator 4aa97cf0
pfUnifiedParticleTransformerAK4V1JetTagsSlimmedPuppiWithDeepTags            UnifiedParticleTransformerAK4ONNXJetTagsProducer d0557a16
pfUnifiedParticleTransformerAK4V1TagInfosSlimmedPuppiWithDeepTags           UnifiedParticleTransformerAK4TagInfoProducer a12a3d62
pixelClusterTagInfos                                                        PixelClusterTagInfoProducer 477f9a75
slimmedSecondaryVertices                                                    PATSecondaryVertexSlimmer 8d182887
model files read by the closure:
    RecoBTag/Combined/data/DeepCSV_PhaseII.json
    RecoBTag/Combined/data/DeepFlavourV04_12X_training/DeepJet_Run3_122X.onnx
    RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/CHS/Central/modelfile/model.onnx
    RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/CHS/Central/preprocess.json
    RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/Central/modelfile/model.onnx
    RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/Central/preprocess.json
    RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/Forward/modelfile/model.onnx
    RecoBTag/Combined/data/ParticleNetFromMiniAODAK4/PUPPI/Forward/preprocess.json
    RecoBTag/Combined/data/UParTAK4/PUPPI/V00/UParTAK4.onnx
    RecoBTag/Combined/data/UParTAK4/PUPPI/V01/modelfile/model.onnx
any producer of the whole configuration naming PhaseII or DeepFlavourV0[12]: ['particleFlowSuperClusterECAL', 'particleFlowSuperClusterECALBox', 'particleFlowSuperClusterECALMustache', 'particleFlowSuperClusterECALOnly', 'particleFlowSuperClusterHGCal', 'particleFlowSuperClusterOOTECAL', 'pfDeepCSVJetTags', 'pfNegativeDeepCSVJetTags', 'pfPositiveDeepCSVJetTags', 'photonMVAValueMapProducer', 'pfDeepCSVJetTagsPuppi']
packedPFCandidates covarianceVersion 0 storeTiming True
inclusiveCandidateVertexFinder maximumLongitudinalImpactParameter 0.3 maximumTimeSignificance 3 minPt 0.8 maxNTracks 30 clusterizer.maxTimeSignificance 3.5 primaryVertices offlinePrimaryVertices tracks particleFlow
candidateVertexArbitrator maxTimeSignificance 3.5
offlineSlimmedPrimaryVertices4D: present
producers reading offlineSlimmedPrimaryVertices4D: ['deepTau2026v2p5ForMini']
MINIAODSIMoutput keeps: ['keep *_offlineSlimmedPrimaryVertices4D_*_*']
tau IDs with 2026: ['deepTau2026v2p5ForMini']
== r3 (only the lines that differ)
closure 679 modules, 51 of b tagging and truth flavour
pfDeepCSVJetTags                                                            DeepFlavourJetTagsProducer 00321a35
pfDeepCSVJetTagsPuppi                                                       DeepFlavourJetTagsProducer 165b179c
    RecoBTag/Combined/data/DeepCSV_PhaseI.json          (instead of DeepCSV_PhaseII.json)
any producer of the whole configuration naming PhaseII or DeepFlavourV0[12]: [... the same six superclusters, 'photonMVAValueMapProducer']
packedPFCandidates covarianceVersion 1 storeTiming False
producers reading offlineSlimmedPrimaryVertices4D: []
MINIAODSIMoutput keeps: []
tau IDs with 2026: []
```

So 49 of the 51 modules have the same `dumpPython()` in both jobs; the two DeepCSV modules differ by their JSON file.
The files of the Phase-2 DeepJet trainings, over the Python of the packages that could read them:

```bash
cd $CMSSW_RELEASE_BASE/src
grep -rn --include=*.py 'DeepFlavourV0[12]_PhaseII' RecoBTag PhysicsTools/PatAlgos/python PhysicsTools/NanoAOD/python \
  HLTrigger/Configuration/python | cut -c1-150
```

prints

```
HLTrigger/Configuration/python/HLT_75e33/modules/hltPfDeepFlavourJetTagsModEta2p4_cfi.py:20:    model_path = cms.FileInPath('RecoBTag/Combined/data/DeepFlavourV02_PhaseII/DeepJet_retrainin
HLTrigger/Configuration/python/HLT_75e33/modules/hltPfDeepFlavourJetTags_cfi.py:20:    model_path = cms.FileInPath('RecoBTag/Combined/data/DeepFlavourV02_PhaseII/DeepJet_retraining_phase
```

(`DeepFlavourV01_PhaseII/model.onnx` is read by no configuration file of these packages; neither appears among the
producers of the Phase-2 RECO+PAT configuration above.) The networks read no time: `grep -n -i time` over
`$CMSSW_RELEASE_BASE/src/RecoBTag/FeatureTools/{src,interface,plugins}/*` finds only "sometimes"
(`TrackInfoBuilder.cc` line 44) and "ONNXRuntime" (`deep_helpers.h` line 22).

## Step 4: the decision

```mermaid
flowchart LR
  jt["pf...JetTags (Step 3)"] --> d["pfUnifiedParticleTransformerAK4DiscriminatorsJetTags...<br/>pfParticleNetFromMiniAODAK4PuppiCentral/ForwardDiscriminatorsJetTags...<br/>BTagProbabilityToDiscriminator, RecoBTag/Combined"]
  d --> j["updatedPatJets... -> slimmedJetsPuppi<br/>pat::Jet::bDiscriminator(name)"]
  jt --> j
  gen["genParticles (B, C hadrons, partons)"] --> hp["patJetPartons<br/>HadronAndPartonSelector"]
  hp --> fa["patJetFlavourAssociationPuppi<br/>JetFlavourClustering, PhysicsTools/JetMCAlgos<br/>ghosts, anti-kT 0.4, PUPPI weights"]
  fa --> j
```

### The commands

The analysis of the Overview (section 4 of `btag_25_BTag.txt`, the ledger). Release lines:
`RecoBTag/Combined/plugins/BTagProbabilityToDiscriminator.cc` (157: -10 if the denominator is 0 or the numerator
negative); `RecoBTag/ONNXRuntime/python/pfUnifiedParticleTransformerAK4DiscriminatorsJetTags_cfi.py` and the
`discriminators` of `params_25_BTag.txt` (BvsAll = (b+bb+lepb)/(b+bb+lepb+c+u+d+s+g), CvsB = c/(c+b+bb+lepb), CvsL =
c/(c+u+d+s+g)); `RecoBTag/ONNXRuntime/plugins/BoostedJetONNXJetTagsProducer.cc` (177-185, zeros unless the features are
filled); `RecoBTag/Combined/plugins/DeepFlavourJetTagsProducer.cc` (229-231 `defaulted` without selected tracks (and
vertices), 272 -1); `RecoBTag/ImpactParameter/interface/TemplatedTrackCountingComputer.h` (61, -100);
`RecoBTag/ImpactParameter/interface/TemplatedJetProbabilityComputer.h` (147-148 and 155, 0 without tracks);
`DataFormats/PatCandidates/src/Jet.cc` (353-354, `bDiscriminator` returns -1000 for a name the jet does not hold);
`RecoBTag/ONNXRuntime/python/pfUnifiedParticleTransformerAK4V1_cff.py` (12); `PhysicsTools/NanoAOD/python/jetsAK4_Puppi_cff.py`
(81 `btagUParTAK4B` from `pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll`, 97-99 `UParTAK4V1RegPtRawCorr`
from `pfUnifiedParticleTransformerAK4V1JetTags`); `RecoBTag/FeatureTools/plugins/UnifiedParticleTransformerAK4TagInfoProducer.cc`
(174-175, 228-233); `RecoBTag/ONNXRuntime/python/pfParticleNetFromMiniAODAK4_cff.py` (26-40, 115-120). The flavour:
`patJetFlavourAssociationPuppi` in `params_25_BTag.txt` (`jets = ak4PFJetsPuppi`, `jetAlgorithm = AntiKt`, `rParam =
0.4`, `ghostRescaling = 1e-18`, `weights = puppi`, `hadronFlavourHasPriority = False`).

### Our analysis code

What MiniAOD stores for our $\bar b$ jet, where the taggers of tracks could not look (yellow box 1, red box):

```bash
python3 - 24_JEC/out/step8_MINIAOD_24_JEC.root <<'EOF'
import sys, ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, 'common')
from recoCommon import Event
# what MiniAOD stores for our bbar PUPPI jet (eta -3.753), where no tagger of tracks could look: one score per module
ev = Event(sys.argv[1])
jet = [j for j in ev.get('vector<pat::Jet>', 'slimmedJetsPuppi') if abs(j.eta() + 3.753) < 0.01][0]
print('discriminators stored per jet: %d' % jet.getPairDiscri().size())
for n in ('pfDeepFlavourJetTags:probb', 'pfParticleNetFromMiniAODAK4PuppiCentralJetTags:probb',
          'pfParticleNetFromMiniAODAK4PuppiCentralDiscriminatorsJetTags:BvsAll', 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags:probq',
          'pfUnifiedParticleTransformerAK4JetTags:probb', 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll',
          'pfDeepCSVJetTags:probb', 'pfTrackCountingHighEffBJetTags', 'pfJetProbabilityBJetTags', 'pfDeepFlavorJetTags:probb'):
    print('   %-66s %.4f' % (n, jet.bDiscriminator(n)))
print('constituents: %d, charged %d, pdgId %s' % (jet.numberOfDaughters(), sum(1 for i in range(jet.numberOfDaughters()) if jet.daughter(i).charge() != 0), sorted(jet.daughter(i).pdgId() for i in range(jet.numberOfDaughters()))))
EOF
```

prints

```
discriminators stored per jet: 125
   pfDeepFlavourJetTags:probb                                         0.0136
   pfParticleNetFromMiniAODAK4PuppiCentralJetTags:probb               0.0000
   pfParticleNetFromMiniAODAK4PuppiCentralDiscriminatorsJetTags:BvsAll -10.0000
   pfParticleNetFromMiniAODAK4PuppiForwardJetTags:probq               0.6754
   pfUnifiedParticleTransformerAK4JetTags:probb                       -1.0000
   pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll        -10.0000
   pfDeepCSVJetTags:probb                                             -1.0000
   pfTrackCountingHighEffBJetTags                                     -100.0000
   pfJetProbabilityBJetTags                                           -0.0000
   pfDeepFlavorJetTags:probb                                          -1000.0000
constituents: 5, charged 0, pdgId [1, 1, 1, 1, 1]
```

(`pfDeepFlavorJetTags` is a misspelling on purpose; pdgId 1 is a hadronic HF candidate.)

## The output file

`btagInfos_25_BTag.root`, the output of the small job: the MiniAOD of chapter 24 (`keep *`) and the products of
process `BTAG25`:

```bash
python3 - 25_BTag/out/btagInfos_25_BTag.root <<'EOF'
import sys, os, subprocess, collections
# the products of the small job per process and the compressed size of those of process BTAG25 (edmEventSize -v:
# <type_label_instance_process.> <uncompressed> <compressed>, bytes per event); one event: sizes include the branch overhead
out = subprocess.run(['edmEventSize', '-v', sys.argv[1]], capture_output=True, text=True)
rows = [l.split() for l in (out.stdout + out.stderr).splitlines() if len(l.split()) == 3 and l.split()[0].endswith('.')]
name = lambda r: r[0].rstrip('.').split('_')          # type, label, instance, process
proc = collections.Counter(name(r)[3] for r in rows)
kb = collections.defaultdict(float)
for r in rows: kb[name(r)[3]] += float(r[2]) / 1024
print('file %d bytes; %d products: %s' % (os.path.getsize(sys.argv[1]), len(rows), ', '.join('%s %d' % kv for kv in proc.most_common())))
print('compressed per event: BTAG25 %.1f kB' % kb['BTAG25'])
lab = collections.defaultdict(lambda: [0, 0.0, set()])
for r in rows:
    t, l, i, p = name(r)
    if p == 'BTAG25': lab[l][0] += 1; lab[l][1] += float(r[2]) / 1024; lab[l][2].add(t)
for l, (n, k, ts) in sorted(lab.items(), key=lambda x: -x[1][1]):
    print('   %-58s %2d product%s %6.1f kB  %s' % (l, n, ' ' if n == 1 else 's', k, ', '.join(sorted(ts))[:60]))
EOF
```

prints

```
file 2830818 bytes; 206 products: PAT 90, BTAG25 60, RECO 29, HLT 15, DIGI 5, GEN 2, DIGI2RAW 1, SIMFULL 1, GENJET 1, MIX 1, L1 1
compressed per event: BTAG25 1137.9 kB
   pfUnifiedParticleTransformerAK4JetTagsBTag25               30 products  278.4 kB  recoJetedmRefToBaseProdTofloatsAssociationVector
   selectedUpdatedPatJetsBTag25                                5 products  222.1 kB  CaloTowers, patJets, recoBaseTagInfosOwned, recoGenJets, rec
   packedpuppiNoLep                                            4 products  122.6 kB  doubleROOTMathPxPyPzE4DROOTMathLorentzVectoredmValueMap, flo
   packedpuppi                                                 4 products  120.5 kB  doubleROOTMathPxPyPzE4DROOTMathLorentzVectoredmValueMap, flo
   updatedPatJetsTransientCorrectedBTag25                      2 products  108.1 kB  patJets, recoBaseTagInfosOwned
   updatedPatJetsBTag25                                        2 products   98.6 kB  patJets, recoBaseTagInfosOwned
   pfDeepFlavourJetTagsBTag25                                  6 products   51.9 kB  recoJetedmRefToBaseProdTofloatsAssociationVector
   pfImpactParameterTagInfosBTag25                             2 products   51.7 kB  recoCandidateedmPtrsrecoJetTagInforecoIPTagInfos, recoTracks
   pfDeepFlavourTagInfosBTag25                                 1 product    31.8 kB  btagbtvdeepDeepFlavourFeaturesrecoFeaturesTagInfos
   patJetCorrFactorsTransientCorrectedBTag25                   1 product    17.6 kB  patJetCorrFactorsedmValueMap
   patJetCorrFactorsBTag25                                     1 product    16.1 kB  patJetCorrFactorsedmValueMap
   pfInclusiveSecondaryVertexFinderTagInfosBTag25              1 product    12.5 kB  recoCandidateedmPtrsrecoJetTagInforecoIPTagInforecoVertexCom
   pfDeepCSVTagInfosBTag25                                     1 product     6.0 kB  recoShallowTagInfos
```

The products the chapter reads:

| product (label, process BTAG25) | what it is |
|---|---|
| `pfImpactParameterTagInfosBTag25` (`reco::CandIPTagInfo`) | per jet the selected tracks, their IP and significances, distance to the axis, decay length (Step 1); the second product, `reco::Track`, holds the ghost tracks |
| `pfInclusiveSecondaryVertexFinderTagInfosBTag25` | per jet the secondary vertices that pass the cuts (Step 2) |
| `pfDeepFlavourTagInfosBTag25` (`btagbtvdeep::DeepFlavourFeatures`) | the DeepJet inputs: charged, neutral, vertices, global (Step 3) |
| `updatedPatJetsTransientCorrectedBTag25` | the 9 PUPPI jets with the scores made again (Step 3) |
| `packedpuppi`, `packedpuppiNoLep` | PUPPI weights made again on the packed candidates by the update of the jets (not used by the chapter) |

The MiniAOD products the chapter reads: `slimmedJetsPuppi` (scores, flavour), `slimmedJets` (CHS scores),
`packedPFCandidates`, `offlineSlimmedPrimaryVertices`, `slimmedSecondaryVertices`, `slimmedKshortVertices` (the
Overview block and `btag_25_BTag.txt`). The full list: `edmDumpEventContent 25_BTag/out/btagInfos_25_BTag.root`.

## The numbers

The files: `25_BTag/out/btag_25_BTag.txt` (N, with its section number; N0 is the header and section 0),
`25_BTag/out/ledger_25_BTag.txt` (L), `25_BTag/out/params_25_BTag.txt` (P), `25_BTag/out/tracks_25_BTag.txt` (T, the
table of the pages); the blocks of this companion: the MiniAOD block (Overview), the IP-window block, the
constituent/SV block, the calibration block, the packing block (Step 1), the vertex-finder block (Step 2), the shapes
block, the neutral block, the comparison block (Step 3), the $\bar b$ block (Step 4), the output-file block; the
earlier chapters where named.

### What this chapter is about, From the previous chapter

- $c\tau_0$ 0.491 mm ($B^\pm$) and 0.123 mm ($D^0$), 5.279 GeV: chapter 6 (`chapter_06_Decay.tex`, Step 2); $p/m =
  44.7$, 7.83 mm: N0 ("p 235.8 GeV", "gamma beta 44.7", "flight 7.828 mm").
- Table 25.1 (`tab:25_glance`): $b$ jet 78.79 GeV at $-1.575$, $\bar b$ jet 126.74 at $-3.753$: N0; 9 tracks, 6.8 and
  5.4$\sigma$, 5.40: N1; 3 tracks, 0.670 GeV, 5.88 mm, 2.6$\sigma$, 1.97 mm: N2; 0.62/0.37, 0.26/0.74, 0.50/0.50
  (UParT $b+bb+$lepb 0.4950 and $c$ 0.5036): N3; DeepJet light 0.67 ($uds$ 0.6720), forward ParticleNet 0.68 and 0.32:
  N3; 0.495, flavour 5, $-10$: N4.
- 995 collisions, bunch crossings $-12$ to $+3$, 64 in bx 0: chapters 10 and 11 (as in chapter 24).
- 9 jets, 2667 packed candidates, 1635 with track details, 50 vertices, 3 secondary vertices; 2 of 2667 linked by
  `packedPFCandidateToGenAssociation`: the MiniAOD block. The primary vertex $(0.2740, -0.1683, 31.1403)$ mm and
  $-2.6$, 0.7, 20.9 µm: N0.
- $B^-$: \pt{} 94.28, $\eta$ $-1.567$, decay at $(-1.2825, -2.8831, 23.9442)$ mm, 7.828 and 3.130 mm; the $D^0$ 100.2
  µm further; the products 4.95, 11.00, 13.31 GeV: N0. The photon of 44.3 GeV converted at $r=2.98$ cm: chapter 18
  (`chapter_18_Lepton.tex`, Step 4); its electron 12.50 GeV: N1. The $B^+$: 117.3 mm, 5.5 mm transverse, $\eta$
  $-3.747$: N0.

### Step 1: the tracks that miss the vertex

- The cuts: P (`pfImpactParameterTagInfosSlimmedPuppiWithDeepTags`) and the cfi lines of Step 1; track counting and
  jet probability: the cfi lines of Step 1.
- 0 to 9 selected tracks per jet, none for the jets at $-3.753$ and 4.835: N1. Table 25.2 (`tab:25_tracks`): N1 (the
  `dz` column is `dz()` of the packed candidate, see the note under the IP-window block).
- 156 and 105 µm, 6.8 and 5.4$\sigma$; 86 µm, 2.0$\sigma$; 488 µm, $-10.3\sigma$: N1. The $K^0_S$ decayed 64.8 mm from
  the vertex: N2 (`slimmedKshortVertices`).
- The four pileup tracks: not constituents, PUPPI weight 0, `fromPV` 0: the IP-window block; collisions 26, 24, 52, 44,
  $d_z$ 3.78 to 64.67 mm, IP3D up to 24 040.9 µm and 156.55$\sigma$, distance to the axis 0.145 to 2.35 cm: N1.
- Five tracks, 6.77 5.40 1.98 $-0.80$ $-10.33$; 5.3982 by hand, 5.3999 stored; jet probability 0.4602: N1. $P =
  10^{-4 \times 0.460} = 0.0145$.
- 7 charged constituents, the pion of 0.47 GeV, the positron of 3.64 GeV with $\chi^2/n_\mathrm{dof} = 9.0$ and $d_{xy}$
  $-0.0685$ cm: N1 and the constituent/SV block; 685 µm, 9.1$\sigma$: N3 (DeepJet charged, first row: 685.2, 9.11); the
  conversion 3 cm from the beam: chapter 18.
- Figure 25.2 (`fig:25_xy`): `btag_25_BTag_xy_run1_event1.png` (page 1 of `btag_25_BTag.pdf`), $6 \times 5.6$ mm: the
  page.

### Step 1, yellow: jet probability measures 2025 tracks against the resolution of 2017 (release CMSSW_15_0_5, conddb)

- The records and their use: `IPProducer.h` 145-146, 389-396; `candidateJetProbabilityComputer_cfi.py` 8. The tags and
  dates: the calibration block. 0.460 and 1.4 %: N1. "Eight years": 2017 to 2025.

### Step 1, yellow: dzError() of a packed candidate is the error of d_sz (release CMSSW_15_0_5)

- `PackedCandidate.h` 776-780; `PackedCandidate.cc` 230-237; `CovarianceParameterization.cc` 143; `TrackBase.h` 775,
  778; `ParticleNetFeatureEvaluator.cc` 549. The $\pi^+$ at $\eta=-1.544$: 15.6 against 38.3 µm (the RECO track 38.3),
  $d_z$ $-255.7$ µm, $-16.3$ and $-6.7\sigma$: the IP-window block. The factor: $\cosh 1.575 = 2.51$ (2.45 at the
  $\eta$ of the pion), $\cosh 2.9 = 9.1$.

### Step 1, red: at 200 collisions the windows in z are those of Run 3 (release CMSSW_15_0_5)

- `IPProducer.h` 88, 105-114; `pfImpactParameterTagInfos_cfi.py` 8-13 (`maximumLongitudinalImpactParameter = 17.0`).
  The 4 tracks of other collisions, 0.378 to 6.490 cm away, weight 0: the IP-window block. `DeepFlavourTagInfoProducer.cc`
  306-307; `trackSelection_cff.py` 12-13; `TrackSelector.cc` 86-87. $0.07 \cosh 1.575 = 0.176$ cm.
- The default Phase-2 job and its global tag: the comparison block (cmsDriver lines) and the autoCond line of Step 1;
  the IP, track-counting, jet-probability and DeepCSV tag-info modules SAME: the comparison block.
- 19 and 6.9 collisions per cm at the centre: chapter 17 (`chapter_17_Vertex.tex`, Step 1); $2 \times 0.176 \times 19 =
  6.7$, $2 \times 0.176 \times 6.9 = 2.4$ (the text says 2.5 with 7 per cm). `Puppi_cff.py` 74-78 (chapter 22).

### Step 1, red: the references of the track errors are those of older trackers (release CMSSW_15_0_5, conddb)

- The table and its binning, `logPack` in $[-4, 4]$: the packing block and `CovarianceParameterization.cc` 81-83,
  151-194. Version 0 in the Phase-2 job: `packedPFCandidates_cfi.py` 21 (the comment quoted), 31-32, and the comparison
  block (`covarianceVersion 0` against 1). 357 tracks; 2 off with version 0, both at $|\eta| > 2.7$; 8 with version
  1, 5 of them beyond 2.5: the packing block. `JPcalib_MC81X_v1` (2017-04-28) and the 2D calibration of 2013 in the
  Phase-2 global tag: the calibration block.

### Step 2: the secondary vertices

- The parameters of the finder, merger, arbitrator and final merger: P (the RECO part) and the lines of Step 2; the tag
  info: P (`pfInclusiveSecondaryVertexFinderTagInfosSlimmedPuppiWithDeepTags`) and the lines of Step 2.
- 3 vertices in RECO and MiniAOD; the vertex of the $b$ jet $(-0.876, -2.162, 25.733)$ mm, $\Delta R$ 0.03, 3 tracks,
  0.670 GeV, 36.76 GeV (47 % of 78.79), 5.877 mm (2.57$\sigma$), 2.302 mm (2.46$\sigma$), 0.9998, 1.971 and 2.071 mm,
  the only vertex of the tag info: N2. Its tracks: N2 and the constituent/SV block. $5.877/2.57 = 2.29$ mm.
- The second vertex: $\Delta R$ 0.35, 0.501 GeV, 1.142 mm: N2; its tracks 2.09 and 1.09 GeV of the signal: the
  constituent/SV block; $-39$ µm: N1; 0.433 mm, 1.01$\sigma$: N3 (DeepJet vertices). `InclusiveVertexFinder.h` 287-289.
  The third: 7.343 mm, collision 57: N2 and the constituent/SV block.
- Figure 25.3 (`fig:25_rz`): `btag_25_BTag_rz_run1_event1.png` (page 2).

### Step 2, red: the vertex finder keeps its window of Run 3 (release CMSSW_15_0_5)

- `InclusiveVertexFinder.h` 62, 64, 65, 207, 241. 63, 22, 20, 21, 5: the vertex-finder block. $0.6 \times 19 = 11.4$,
  $0.6 \times 6.9 = 4.1$. The four modules SAME, the parameters in both: the comparison block;
  `inclusiveVertexing_cff.py` 61-68.

### Step 2, red: the time of the MTD: the vertex finder would use it by itself (release CMSSW_15_0_5)

- `InclusiveVertexFinder.h` 63, 209-214 (the comment quoted); `TracksClusteringFromDisplacedSeed.cc` 45-48, 75;
  `TrackVertexArbitration.h` 199-207; `TransientTrackBuilder.cc` 32-41; `CandidatePtrTransientTrack.h` 85-86;
  `VertexTimeAlgorithmBase.h` 37-49. 0 of 1635, $t = 0$, `covariance(3,3) = 0`: the vertex-finder block. The Phase-2
  candidate and vertex times: chapter 22 (`particleFlowBlock_cfi.py` 80-105, `PFAlgo.cc` 3189-3191) and chapter 17.
  `maximumTimeSignificance 3`, clusterizer and arbitrator 3.5 in both jobs, no modifier: the comparison block.
  `SVTimeHelpers.h` 11-31. No time in `RecoBTag/FeatureTools`: the grep of Step 3. `MicroEventContent_cff.py` 224-226,
  `runTauIdMVA.py` 991; readers of `offlineSlimmedPrimaryVertices4D` and the MINIAODSIM output: the comparison block.

### Step 3: the networks

- The inputs: DeepJet 25 x 16, 25 x 6, 4 x 12, 15: `DeepFlavourONNXJetTagsProducer.cc` 44-51 and the shapes block;
  ParticleNet 50 x 41, 5 x 10, 5 x 19, 20 outputs (electron, muon, ten $\tau$, $b$, $c$, $uds$, $g$, four regression
  targets), forward $q$ and $g$: the shapes block; UParT 29 x 25, 25 x 8, 5 x 14, 5 x 18: the shapes block and
  `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` 173-176. The data package: `cmsswdata.xml` 69. The parameters
  (`min_candidate_pt = 0.95`, `max_jet_eta = 2.5`, `min_jet_pt = 0`, `min_candidate_pt = 0.1`): P.
- 69.65 GeV, 6 charged, 7 neutral, 2 vertices, `npv` 50; the order by 2D significance, 685.2 µm 9.11$\sigma$; $-1.00$:
  N3. `ChargedCandidateConverter.h` 56, 58. Seven photons, 1.43 to 5.76 GeV: the neutral block. Both vertices:
  N3; `DeepFlavourTagInfoProducer.cc` 317.
- Table 25.3 (`tab:25_scores`): N3 (UParT $uds$ = 0.0004 + 0.0004 + 0.0002); the sums 0.6219 (DeepJet) and 0.4950
  (UParT, N4 "0.4950 / 0.9998"); ParticleNet remainder $1 - 0.9988 = 0.0012$, UParT $1 - 0.9997 = 0.0003$. The text:
  0.62/0.37, 0.26/0.74, 0.495/0.504 (UParT CvsB 0.5043 is $c/(c+b)$; $c$ itself is 0.5036, the text rounds to 0.504),
  0.12 and 0.17, light and gluon $\le 0.007$: N3.
- The small job: 0.5024 against 0.5014, 0.3185 against 0.3184, 0.5034 against 0.5036; 0.0367 for the `ptcorr` of
  UParT, jet of 10.27 GeV: N3.
- Figure 25.4 (`fig:25_scores`): `btag_25_BTag.pdf` page 3 (its legend prints the same numbers, `btagpages_25_BTag.log`).

### Step 3, yellow: networks trained for other years (release CMSSW_15_0_5)

- The README lines 5-6 (quoted in the commands of Step 3); `DeepFlavourONNXJetTagsProducer.cc` 84; the `ls` of the
  UParT and DeepJet directories (Step 3 commands): no description file. 0.258, 0.622, 0.495: N3 and N4.

### Step 3, yellow: DeepJet answers where its max_jet_eta says it does not look (release CMSSW_15_0_5)

- `DeepFlavourTagInfoProducer.cc` 191-192, 500-501, 265; `DeepFlavourONNXJetTagsProducer.cc` 118-135; `run_deepVertex
  = False`, `min_jet_pt = 15`, `max_jet_eta = 2.5`: P. The $\bar b$ jet: $uds$ 0.6720, $g$ 0.2552, $b+bb+$lepb 0.0178
  (N3, N4); five neutral HF candidates, no charged: the $\bar b$ block. The jets of 10.03 to 10.28 GeV with DeepJet
  scores: N4.

### Step 3, red: the networks of the Phase-2 MiniAOD are those of 2025 (release CMSSW_15_0_5)

- 51 modules, 49 SAME, 2 DIFF; the model files; the $\eta$ ranges (`max_jet_eta` in the SAME dumps); `DeepCSV_PhaseII.json`
  the only Phase-2-named file read by the closure: the comparison block. `pfDeepCSVJetTags_cfi.py` 13-27. The two
  Phase-2 DeepJet trainings in the data package (`ls $D`: `DeepFlavourV01_PhaseII/model.onnx`,
  `DeepFlavourV02_PhaseII/DeepJet_retraining_phase2_new_inputs.onnx`); read by no module of the Phase-2 RECO+PAT job
  (comparison block) and by the HLT only: the grep of Step 3. `miniAOD_tools.py` 353-355 and `deepTau2026v2p5ForMini`:
  the comparison block.

### Step 4: the decision

- `BTagProbabilityToDiscriminator.cc` 157 and the formulas: Step 4 commands. The working points are not in the
  release (no file of `RecoBTag` defines them; the BTV group publishes them).
- The flavour: P (`patJetFlavourAssociationPuppi`); flavours 5 and 0, one $B$ and one $C$ ghost per signal jet, parton
  flavours 5 and $-5$: N0.
- 0.4950/0.9998 = 0.4951, CvsB 0.5043, CvsL 0.9976: N4. The next highest 0.2148 (jet of 10.28 GeV at 0.644), DeepJet
  0.1643: N4. DeepCSV $b + bb$ = 0.4289 + 0.0036 = 0.4325: N3. ParticleNet CHS 0.1187: N4 (CHS jets). The $\bar b$
  jet: $-10$, forward $q$ 0.6754, $g$ 0.3246: N3, N4. The $B^+$: $112.62 \cosh 3.747 = 2.39$ TeV (N0). The jets at
  $-2.664$, $-2.711$, 4.835 with $-10$: N4.
- Table 25.4 (`tab:25_all`): N4 (rounded to three decimals). Figure 25.5 (`fig:25_discr`): `btag_25_BTag.pdf` page 4.
- The ledger, table 25.5 (`tab:25_ledger`): L sections 1 and 2; 72 %, 24.27 GeV, 36.76 GeV: L section 1; selected
  tracks 9, displaced 2: L section 1 and N1. Figure 25.6 (`fig:25_etaphi`): `btag_25_BTag_etaphi_run1_event1.png`
  (page 5).

### Step 4, yellow: no score is -1, 0, -10, -100 or -1000 (release CMSSW_15_0_5)

- The lines of Step 4 commands (UParT 137-138, ParticleNet 177-185, discriminators 157, DeepCSV 272, track counting 61,
  jet probability 147-155, `Jet.cc` 353-354). Each value for our $\bar b$ jet: the $\bar b$ block. DeepCSV $b+bb = -2$
  for 5 of the 9 CHS jets: N4 (CHS jets).

### Step 4, yellow: UParTAK4V1 is the training V00 (release CMSSW_15_0_5)

- `UnifiedParticleTransformerAK4ONNXJetTagsProducer.cc` 95-96; `pfUnifiedParticleTransformerAK4V1_cff.py` 12; both
  model files in the closure: the comparison block. 0.4951 and 0.6899: N4 (`UParT V1 BvsAll`). `jetsAK4_Puppi_cff.py`
  81, 97-99.

### Step 4, red: the Phase-2 tracker would reach |eta| = 4; the taggers stop at 2.5 (release CMSSW_15_0_5)

- `UnifiedParticleTransformerAK4TagInfoProducer.cc` 174-175, 228-233; `pfParticleNetFromMiniAODAK4_cff.py` 26-40,
  115-120; the README lines 8-9 (quoted); the same ranges in Phase-2: the comparison block. The $\bar b$ jet: the
  $\bar b$ block and N3; the $B^+$ flight 117.3 mm: N0. Tracks to $|\eta| = 4$ and the HF links: chapter 17 (Step 2)
  and chapter 20 (Step 2), as in chapter 24 (the comparison block of `chapter_24_JEC.md`: `maxEta 4.0`, `TRACK:HFEM
  TRACK:HFHAD`). The table ending at 2.5: the packing block.

### Moved, condensed or dropped from the V1 chapter

- The four V1 steps keep their place and get V2 labels: `sec:25_step1` -> `sec:25_ip`, `sec:25_step2` -> `sec:25_sv`,
  `sec:25_step3` -> `sec:25_nets`, `sec:25_step4` -> `sec:25_decision` (no other chapter cited the old ones). The V1
  section "Ledger and display" moved into Step 4 (its table and figure keep `tab:25_ledger` and `fig:25_etaphi`), as in
  chapter 23. The scores and discriminator figures are now pages 3 and 4 of `btag_25_BTag.pdf` (Rule E); the track
  displays and the $\eta$-$\phi$ display stay PNG.
- Labels kept: `ch:25_BTag`, `fig:25_chain`, `tab:25_glance`, `tab:25_tracks`, `fig:25_xy`, `fig:25_rz`,
  `tab:25_scores`, `fig:25_scores`, `tab:25_all`, `fig:25_discr`, `tab:25_ledger`, `fig:25_etaphi`. Removed:
  `sec:25_step1` to `sec:25_step4` (renamed), `sec:25_ledger` (the section is gone), `sec:25_phase2` (the section is gone,
  its problems are the red boxes). New: `sec:25_ip`, `sec:25_sv`, `sec:25_nets`, `sec:25_decision`.
- "Open problems for Phase-2" went into the red boxes: P1 (the networks of Phase-2 are those of 2025; ParticleNet of
  Run2UL2018; DeepCSV PhaseII the only Phase-2 file; the two Phase-2 DeepJet trainings read only by the HLT;
  `deepTau2026v2p5`) into Step 3 red, the training years also into Step 3 yellow 1; P2 split: the acceptance
  (tracker to 4, taggers to 2.5, DeepJet answers) into Step 4 red, the covariance packing of version 0 into Step 1 red 2;
  P3 split: the IP window, track counting at 0.07 cm and the PUPPI 0.1 cm into Step 1 red 1, the vertex finder at 0.3
  cm and `maxNTracks` into Step 2 red 1; P4 (the MTD time in the vertex finder, the networks read no time, the 4D
  vertices read only by the tau network) into Step 2 red 2. The two statements other chapters cite from `sec:25_phase2`
  are in Step 3 red (`sec:25_nets`): the two Phase-2 DeepJet trainings that no module of the Phase-2 job reads
  (`chapter_26_BReg.tex` line 319), and the UParT and ParticleNet modules, their $\eta$ ranges and model files, the
  same in Phase-2 (`chapter_29_NanoAOD.tex` line 404); the $\eta$ ranges are also in Step 4 red (`sec:25_decision`).
- New boxes (not in V1): Step 1 grey (the sign), yellow 1 (jet probability calibrated on 2017 simulation), yellow 2
  (`dzError()`); Step 3 yellow 1 (training years, from P1), yellow 2 (DeepJet's `max_jet_eta`, from the V1 companion);
  Step 4 yellow 1 (the no-score values, from the V1 companion "found, not in the text": DeepCSV $-1$), yellow 2
  (`UParTAK4V1` = V00).
- Condensed: the V1 paragraphs "The parameters" of the four steps (every parameter of each module) are now the values
  the text uses, each with its file and line in the release; the full lists are `params_25_BTag.txt` and the commands of
  each step above (the DeepJet and ParticleNet-central parameters of the V1 Step 3 paragraph are kept in the text); the
  V1 paragraph heads "What the step does." are dropped; the V1 P1 paragraph on
  DeepCSV (66 inputs, six dense layers, V1 companion) is now "an older network on summary variables"; the V1 opener of
  25.5 ("this section describes CMSSW_15_0_5 ...") is Rule D6 and the first paragraph of this companion; the "30
  seconds" of the small job is now only in this companion (How to run).
- Corrected against V1: the closures have 598 (Phase-2) and 679 (2025) modules for RECO+PAT (V1: 602 and 683, with
  NANO in the configuration); the parameters of the vertex finder are set in `InclusiveVertexFinder.h`
  (`fillDescriptions`), not in `inclusiveVertexing_cff.py`, which only clones and modifies them for heavy ions; the
  `SVTimeHelpers.h` lines are 11-31 (V1: 11-30); the $B$ of the $\bar b$ jet is the $B^+$ that decays (V1 wrote
  $B^{*+}$, which decays to it).
- Found, not in the text: `pixelClusterTagInfos` is the same in Phase-2 with `isPhase1 = True` (layers and disks 1 to 4,
  `RecoBTag/PixelCluster/plugins/PixelClusterTagInfoProducer.cc` lines 100-106, 165-166; V1 companion); the comment
  `//0.98` next to `vertexMinAngleCosine = 0.95` (`InclusiveVertexFinder.h` line 138); the version-1 packing of one
  track at $\eta=-1.59$ ($d_{xy}$ error 106 µm stored as 517 µm, not in our jet; the packing block), not explained;
  the small job reruns PUPPI on the packed candidates (`packedpuppi`, the output-file block), a possible cause of the
  small differences of its scores, not checked.
- Not verified, and not claimed: the training samples of DeepJet and UParT; how the networks would score a jet at
  $\eta=-3.75$ with Phase-2 tracks; whether the Phase-2 track errors between $|\eta|$ 2.5 and 4 fit the packing table;
  the time resolution of the MTD and whether the time cuts would keep the tracks of a $b$ decay; how often a cluster
  of the vertex finder would exceed 30 tracks at 200 collisions; the working points.
- Found wrong elsewhere (not edited here): `test/25_BTag/run_25_BTag.sh` header lines 3-4 ("Rule L1", "B1, B2, one
  section per step, B4, B5": the V1 layout; V2 has no B4 for [E0] and no B5), 14 ("Rule H", "Rule E"), 17 ("Rule L"),
  in their V1 meaning; `chapter_26_BReg.tex` line 319 and `chapter_29_NanoAOD.tex` line 404 cite `sec:25_phase2`, which
  no longer exists (both statements are in `sec:25_nets`).
