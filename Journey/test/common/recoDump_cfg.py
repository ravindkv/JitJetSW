# What the reconstruction chapters 15-19 read from the event setup, for the event of the book (plugins/RecoDump.cc):
# the positions and calibration constants of the calorimeter channels, the positions of the tracker clusters and of the
# hits of the tracks, the simulated particle behind every cluster and track, the muon segments and hits. One job per
# chapter, on the RECO file of chapter 15; the FWLite scripts of the chapter read the trees it writes.
#
#   cmsRun recoDump_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root eventsToProcess=1:1:1 outputFile=dump_15_CaloHit.root \
#          doCalo=1 doTracker=0 doTracks=0 doMuons=0
#
# The association to the TrackingParticles (doTracker, doTracks) runs here, not in the RECO job: tpClusterProducer
# (SimTracker/TrackerHitAssociation) links every cluster to the simulated particles whose hits made it, through the
# digi-simulation links of chapter 11 (simSiPixelDigis, simSiStripDigis); quickTrackAssociatorByHits
# (SimTracker/TrackAssociatorProducers) associates a track to the TrackingParticle that made at least 75 % of its
# clusters (Cut_RecoToSim = 0.75), the standard association of the tracking validation of CMSSW.
import importlib
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing

options = VarParsing('analysis')
options.inputFiles = 'file:step7_RECO_15_CaloHit.root'
options.outputFile = 'dump.root'
options.maxEvents = 1
options.register('globalTag', 'auto:phase1_2025_realistic', VarParsing.multiplicity.singleton, VarParsing.varType.string,
                 'global tag of the RECO step')
options.register('era', 'Run3_2025', VarParsing.multiplicity.singleton, VarParsing.varType.string,
                 'era of the RECO step (Configuration.Eras.Era_<era>_cff)')
options.register('eventsToProcess', '', VarParsing.multiplicity.singleton, VarParsing.varType.string,
                 'run:lumi:event, e.g. 1:1:1; empty: the first maxEvents events')
for flag, what in (('doCalo', 'calorimeter channels: positions and conditions (tree cells)'),
                   ('doTracker', 'tracker clusters with their simulated particle and iteration masks (tree tkcl)'),
                   ('doTracks', 'generalTracks and TrackingParticles associated by hits (trees trk, trkhit, tp)'),
                   ('doMuons', 'muon segments and hits (tree mu)')):
    options.register(flag, False, VarParsing.multiplicity.singleton, VarParsing.varType.bool, what)
options.register('withHLT', False, VarParsing.multiplicity.singleton, VarParsing.varType.bool,
                 'also the calorimeter rec-hits of the HLT (hltEcalRecHit, hltHbhereco, hltHfreco) in the tree cells')
options._tags, options._tagOrder = {}, []
options.parseArguments()

era = getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % options.era), options.era)
process = cms.Process('DUMP', era)
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 1
process.load('Configuration.StandardSequences.Services_cff')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
# the event-setup producers of the reconstruction (HcalDbService, the ECAL laser service, the tracker and muon
# geometries, ...): loading the reconstruction defines them; none of its modules is scheduled here
process.load('Configuration.StandardSequences.Reconstruction_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, options.globalTag, '')

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(options.inputFiles))
if options.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(options.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(options.maxEvents))
process.TFileService = cms.Service('TFileService', fileName=cms.string(options.outputFile))

ITERATIONS = ['lowPtQuadStep', 'highPtTripletStep', 'lowPtTripletStep', 'detachedQuadStep', 'detachedTripletStep',
              'pixelPairStep', 'mixedTripletStep', 'pixelLessStep', 'tobTecStep']
ecal = ['ecalRecHit:EcalRecHitsEB', 'ecalRecHit:EcalRecHitsEE', 'ecalPreshowerRecHit:EcalRecHitsES']
hbhe, hf, ho = ['hbhereco'], ['hfreco'], ['horeco']
if options.withHLT:
    ecal += ['hltEcalRecHit:EcalRecHitsEB', 'hltEcalRecHit:EcalRecHitsEE']
    hbhe += ['hltHbhereco']
    hf += ['hltHfreco']
process.recoDump = cms.EDAnalyzer('RecoDump',
    doCalo=cms.bool(options.doCalo), doTracker=cms.bool(options.doTracker), doTracks=cms.bool(options.doTracks),
    doMuons=cms.bool(options.doMuons),
    ecalRecHits=cms.VInputTag(*ecal), hbheRecHits=cms.VInputTag(*hbhe), hfRecHits=cms.VInputTag(*hf),
    hoRecHits=cms.VInputTag(*ho),
    ebDigis=cms.InputTag('ecalDigis', 'ebDigis'), eeDigis=cms.InputTag('ecalDigis', 'eeDigis'),
    hbheDigis=cms.InputTag('hcalDigis'),
    pixelClusters=cms.InputTag('siPixelClusters'), stripClusters=cms.InputTag('siStripClusters'),
    # the cluster masks of the iterations: the clusters that the earlier iterations used, hidden from this one
    trackMasks=cms.VInputTag(*[it + 'Clusters' for it in ITERATIONS]),
    clusterTP=cms.InputTag('tpClusterProducer'),
    tracks=cms.InputTag('generalTracks'), trackingParticles=cms.InputTag('mix', 'MergedTrackTruth'),
    associator=cms.InputTag('quickTrackAssociatorByHits'),
    dtSegments=cms.InputTag('dt4DSegments'), cscSegments=cms.InputTag('cscSegments'),
    gemRecHits=cms.InputTag('gemRecHits'), rpcRecHits=cms.InputTag('rpcRecHits'))

tasks = cms.Task()
if options.doTracker or options.doTracks:
    process.load('SimTracker.TrackerHitAssociation.tpClusterProducer_cfi')
    process.load('SimTracker.TrackAssociatorProducers.quickTrackAssociatorByHits_cfi')
    tasks.add(process.tpClusterProducer, process.quickTrackAssociatorByHits)
process.p = cms.Path(process.recoDump, tasks)
