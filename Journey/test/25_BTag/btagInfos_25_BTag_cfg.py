# btagInfos_25_BTag_cfg.py: the b tagging of the PAT job of chapter 24 made again on its MiniAOD, with the tag infos kept.
#   cmsRun btagInfos_25_BTag_cfg.py input=file:step8_MINIAOD_24_JEC.root output=btagInfos_25_BTag.root
# The MiniAOD stores the scores of the networks on the jets (slimmedJetsPuppi), not what the networks were given. This
# job runs, on the AK4 PUPPI jets of the MiniAOD, the recipe an analysis uses to tag MiniAOD jets again
# (updateJetCollection of PhysicsTools/PatAlgos/python/tools/jetTools.py, the same producers and the same models as
# applyDeepBtagging_cff.py ran in the PAT job, on the same inputs: packedPFCandidates, offlineSlimmedPrimaryVertices,
# slimmedSecondaryVertices), and keeps the tag infos:
#   pfImpactParameterTagInfosBTag25                the tracks of each jet and their impact parameters (step 1)
#   pfInclusiveSecondaryVertexFinderTagInfosBTag25 the secondary vertices of each jet (step 2)
#   pfDeepFlavourTagInfosBTag25                    the inputs of DeepJet (step 3)
# and the jets with the scores made again (updatedPatJetsTransientCorrectedBTag25), to be checked against those of the
# PAT job. The inputs of UParT cannot be written: btagbtvdeep::UnifiedParticleTransformerAK4Features has no ROOT
# dictionary in the release, so its tag info is dropped from the output (the UParT scores are kept on the jets).
# The output keeps the products of the MiniAOD as well ('keep *'), so that the references of the tag infos (to the
# packed candidates, the vertices) can be followed in one file.
import sys
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

args = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
gt = args.get('gt', 'auto:phase1_2025_realistic')

process = cms.Process('BTAG25', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, gt, '')
process.load('TrackingTools.TransientTrack.TransientTrackBuilder_cfi')
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(args.get('input', 'file:step8_MINIAOD_24_JEC.root')))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))

from PhysicsTools.PatAlgos.tools.jetTools import updateJetCollection
updateJetCollection(
    process,
    jetSource=cms.InputTag('slimmedJetsPuppi'),
    pvSource=cms.InputTag('offlineSlimmedPrimaryVertices'),
    svSource=cms.InputTag('slimmedSecondaryVertices'),
    jetCorrections=('AK4PFPuppi', ['L2Relative', 'L3Absolute'], 'None'),
    btagDiscriminators=['pfDeepFlavourJetTags:probb', 'pfDeepFlavourJetTags:probbb', 'pfDeepFlavourJetTags:problepb',
                        'pfDeepFlavourJetTags:probc', 'pfDeepFlavourJetTags:probuds', 'pfDeepFlavourJetTags:probg',
                        'pfUnifiedParticleTransformerAK4JetTags:probb', 'pfUnifiedParticleTransformerAK4JetTags:probbb',
                        'pfUnifiedParticleTransformerAK4JetTags:problepb', 'pfUnifiedParticleTransformerAK4JetTags:probc',
                        'pfUnifiedParticleTransformerAK4JetTags:probu', 'pfUnifiedParticleTransformerAK4JetTags:probd',
                        'pfUnifiedParticleTransformerAK4JetTags:probs', 'pfUnifiedParticleTransformerAK4JetTags:probg',
                        'pfUnifiedParticleTransformerAK4JetTags:ptcorr', 'pfUnifiedParticleTransformerAK4JetTags:ptnu'],
    btagInfos=['pfImpactParameterTagInfos', 'pfInclusiveSecondaryVertexFinderTagInfos', 'pfDeepFlavourTagInfos'],
    postfix='BTag25',
    printWarning=False,
)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(args.get('output', 'btagInfos_25_BTag.root')),
                               outputCommands=cms.untracked.vstring('keep *',
                                   'drop *_pfUnifiedParticleTransformerAK4TagInfosBTag25_*_*'))
from PhysicsTools.PatAlgos.tools.helpers import getPatAlgosToolsTask
process.endpath = cms.EndPath(process.out, getPatAlgosToolsTask(process))
