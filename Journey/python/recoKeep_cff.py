# recoKeep_cff.py: the products of the RECO job of the book (chapter 15_CaloHit, step7) that its event content
# FEVTDEBUGHLT drops and that the chapters 15-19 show. One event, so they cost little.
#
# Why a list and not 'keep *_*_*_RECO': an output module runs every module whose products it keeps, and the Run-3
# configuration of CMSSW_15_0_5 still defines (and puts in its tasks) modules that no other module of the 2025 job
# consumes and that therefore never run, e.g. initialStepClassifier1, a TrackMVAClassifierPrompt that asks for the
# GBRForest "MVASelectorIter0_13TeV", which the 2025 global tag does not have. 'keep *_*_*_RECO' made the job run it
# and stop. Every label below is one that the 2025 job runs anyway (checked on 2026-12-11 with the Tracer service
# against the job without these keeps: 742 modules run), so keeping it changes no product, it only writes it.
#
# Usage (a --customise_commands line of cmsDriver):
#   from JitJetSW.Journey.recoKeep_cff import keepReco; process = keepReco(process)

# the iterations of the Run-3 tracking (RecoTracker/IterativeTracking/python/iterativeTkConfig.py,
# _iterations_trackingPhase1); the module named after the iteration is its classifier (the track selection)
ITERATIONS = ['initialStep', 'lowPtQuadStep', 'highPtTripletStep', 'lowPtTripletStep', 'detachedQuadStep',
              'detachedTripletStep', 'pixelPairStep', 'mixedTripletStep', 'pixelLessStep', 'tobTecStep']

LABELS = (
    # 15_CaloHit: the unpacked calorimeter digis, the uncalibrated ECAL rec-hits (multifit), the HF pre-rec-hits
    ['ecalDigis', 'ecalPreshowerDigis', 'hcalDigis', 'ecalMultiFitUncalibRecHit', 'hfprereco']
    # 16_Track: clusters and hits, every iteration (seeds, candidates, tracks, classifier, the masks of the hits used
    # before), the jet-core iteration, the displaced regional iteration (added on 2026-12-11; it runs in the 2025 job and
    # its tracks enter generalTracks), the muon-seeded iterations, the merging
    + ['siPixelClusters', 'siPixelRecHits', 'siStripClusters', 'siStripMatchedRecHits']
    + [it + s for it in ITERATIONS for s in ('Seeds', 'TrackCandidates', 'Tracks', '')]
    + [it + 'Clusters' for it in ITERATIONS if it != 'initialStep']
    + ['jetCoreRegionalStepSeedsBarrel', 'jetCoreRegionalStepSeedsEndcap', 'jetCoreRegionalStepBarrelTrackCandidates',
       'jetCoreRegionalStepEndcapTrackCandidates', 'jetCoreRegionalStepBarrelTracks', 'jetCoreRegionalStepEndcapTracks',
       'jetCoreRegionalStepTracks', 'jetCoreRegionalStep', 'jetCoreRegionalStepBarrel', 'jetCoreRegionalStepEndcap']
    + ['displacedRegionalStepSeeds', 'displacedRegionalStepTrackCandidates', 'displacedRegionalStepTracks',
       'displacedRegionalStep', 'displacedRegionalStepClusters']
    + ['muonSeededSeedsInOut', 'muonSeededSeedsOutIn', 'muonSeededTracksInOut', 'muonSeededTracksOutIn',
       'muonSeededTracksInOutClassifier', 'muonSeededTracksOutInClassifier', 'earlyGeneralTracks',
       'preDuplicateMergingGeneralTracks', 'duplicateTrackCandidates', 'duplicateTrackClassifier', 'mergedDuplicateTracks']
    # 17_Vertex: the vertices before the sorting, and those of the first iteration (used by the later ones)
    + ['unsortedOfflinePrimaryVertices', 'firstStepPrimaryVertices', 'firstStepPrimaryVerticesUnsorted']
    # 18_Lepton: muon segments and tracks, electron seeds, GSF tracks, superclusters, conversions
    + ['dt4DSegments', 'cscSegments', 'rpcRecHits', 'gemRecHits', 'gemSegments', 'standAloneMuons',
       'refittedStandAloneMuons', 'globalMuons', 'tevMuons', 'muons1stStep', 'earlyMuons',
       'particleFlowSuperClusterECAL', 'ecalDrivenElectronSeeds', 'trackerDrivenElectronSeeds', 'electronMergedSeeds',
       'electronCkfTrackCandidates', 'electronGsfTracks', 'allConversions', 'conversions']
    # 19_PFCluster: the particle-flow rec-hits and every cluster collection
    + ['particleFlowRecHit' + s for s in ('ECAL', 'HBHE', 'HF', 'HO', 'PS')]
    + ['particleFlowCluster' + s for s in ('ECALUncorrected', 'ECAL', 'HBHE', 'HCAL', 'HF', 'HO', 'PS')]
)


def keepReco(process, output='FEVTDEBUGHLToutput', process_name='RECO'):
    out = getattr(process, output)
    out.outputCommands.extend(['keep *_%s_*_%s' % (label, process_name) for label in LABELS])
    return process
