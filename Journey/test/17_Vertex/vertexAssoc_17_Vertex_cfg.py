"""vertexAssoc_17_Vertex_cfg.py: the sorting of the primary vertices and the association of the tracks to them, run
again on the RECO file of chapter 15 with the modules of the release, to write next to what the RECO job keeps the inputs it
does not keep: the score of each vertex and, for each track, its vertex and the quality of the assignment.

    cmsRun vertexAssoc_17_Vertex_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root outputFile=assoc_17_Vertex.root \\
        eventsToProcess=1:1:1

Modules (RecoVertex/Configuration/python/RecoVertex_cff.py under the era Run3_2025):
  trackWithVertexRefSelectorBeforeSorting, trackRefsForJetsBeforeSorting   the tracks given to the sorter (as in RECO)
  pvRECO   = offlinePrimaryVertices (RecoChargedRefCandidatePrimaryVertexSorter) with its RECO settings: the same sorted
             collection as offlinePrimaryVertices of the file (checked by vertices_17_Vertex.py), plus the score of
             each vertex (ValueMap<float>) and the vertex and quality of each track
  goodOfflinePrimaryVertices                                               the vertices that CHS uses (chapter 22)
  pvJME    = the settings of primaryVertexAssociationJME (CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py: the
             assignment, qualityForPrimary, the jets ak4PFJets, the vertices goodOfflinePrimaryVertices, the
             association to the vertices in their original order), the rules that CHS and PUPPI apply to the charged
             particles; here applied to the tracks (the particle-flow candidates are made in chapter 21)
Nothing of the RECO file is changed: the products are written to a new file (process VTX17).
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

options = VarParsing('analysis')
options.register('eventsToProcess', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'run:lumi:event')
options.parseArguments()

process = cms.Process('VTX17', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
process.load('RecoVertex.Configuration.RecoVertex_cff')
process.load('CommonTools.ParticleFlow.goodOfflinePrimaryVertices_cfi')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase1_2025_realistic', '')
process.MessageLogger.cerr.FwkReport.reportEvery = 1

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(options.inputFiles))
if options.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(options.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))

# every input read from the RECO file by its process name: the modules loaded above define the same labels in VTX17
process.trackWithVertexRefSelectorBeforeSorting.src = 'generalTracks::RECO'
process.trackWithVertexRefSelectorBeforeSorting.vertexTag = 'unsortedOfflinePrimaryVertices::RECO'
process.goodOfflinePrimaryVertices.src = 'offlinePrimaryVertices::RECO'

from CommonTools.ParticleFlow.pfNoPileUpJME_cff import primaryVertexAssociationJME
process.pvRECO = process.offlinePrimaryVertices.clone(vertices='unsortedOfflinePrimaryVertices::RECO',
                                                      jets='ak4CaloJetsForTrk::RECO')
# primaryVertexAssociationJME is a PFCandidatePrimaryVertexSorter; the same settings on the tracks: the association to
# the vertices in their original order (goodOfflinePrimaryVertices, sorted as in RECO), no new sorting
process.pvJME = process.offlinePrimaryVertices.clone(
    vertices='goodOfflinePrimaryVertices', jets='ak4PFJets::RECO',
    assignment=primaryVertexAssociationJME.assignment.clone(),
    qualityForPrimary=primaryVertexAssociationJME.qualityForPrimary,
    produceAssociationToOriginalVertices=True, produceSortedVertices=False)

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(options.outputFile),
                               outputCommands=cms.untracked.vstring('drop *', 'keep *_*_*_VTX17'))
process.p = cms.Path(process.trackWithVertexRefSelectorBeforeSorting + process.trackRefsForJetsBeforeSorting +
                     process.pvRECO + process.goodOfflinePrimaryVertices + process.pvJME)
process.e = cms.EndPath(process.out)
