"""pfTracks_20_PFBlock_cfg.py: the tracks of particle flow extrapolated to the calorimeters (pfTrack), made again on the
RECO file of chapter 15 with the module of the release, to write what the RECO job computes and does not keep.

    cmsRun pfTracks_20_PFBlock_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root outputFile=pftrack_20_PFBlock.root \\
        eventsToProcess=1:1:1

pfTrack (PFTrackProducer, RecoParticleFlow/PFTracking/python/pfTrack_cfi.py, with the settings of the RECO job, see
params_20_PFBlock.txt) turns every high-purity track of generalTracks into a reco::PFRecTrack: the track and its
trajectory points, the positions where the helix crosses the beam pipe, the ECAL entrance, the depth of the maximum of
an electromagnetic shower (ECALShowerMax), the HCAL entrance and exit, the HO. The PF block (particleFlowBlock) links a
track to an ECAL cluster at ECALShowerMax and to an HCAL cluster at the HCAL entrance and exit: those are the points
this job writes. The block elements of the RECO file keep only the track and its position at the ECAL entrance.
PFTrackProducer draws no random number: its output is the one of the RECO job (pfBlocks_20_PFBlock.py checks that its
tracks are the TRACK elements of the blocks, and that the point at the ECAL entrance is the one the elements carry).
Nothing of the RECO file is changed: the products are written to a new file (process PF20).
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

options = VarParsing('analysis')
options.register('eventsToProcess', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'run:lumi:event')
options.parseArguments()

process = cms.Process('PF20', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')  # defines pfTrack and the ES it needs (propagators)
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase1_2025_realistic', '')
process.MessageLogger.cerr.FwkReport.reportEvery = 1

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(options.inputFiles))
if options.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(options.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))

# the same module, its inputs read from the RECO file by their process name
process.pfTrack20 = process.pfTrack.clone(TkColList=['generalTracks::RECO'], GsfTrackModuleLabel='electronGsfTracks::RECO',
                                          MuColl='muons1stStep::RECO', PrimaryVertexLabel='offlinePrimaryVertices::RECO')

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(options.outputFile),
                               outputCommands=cms.untracked.vstring('drop *', 'keep *_*_*_PF20'))
process.p = cms.Path(process.pfTrack20)
process.e = cms.EndPath(process.out)
