"""jets_23_RecoJet_cfg.py: the AK4 jets of the RECO job clustered again on the RECO file of chapter 15 with no cut on
their pT, to show that the clustering keeps every particle: each candidate ends in exactly one jet.

    cmsRun jets_23_RecoJet_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root outputFile=jets_23_RecoJet.root \\
        eventsToProcess=1:1:1

Modules (the settings of the RECO job, see params_23_RecoJet.txt), all with jetPtMin = 0 instead of 5 GeV:
  ak4PFJets23        anti-kT R = 0.4 on all particle-flow candidates
  ak4PFJetsCHS23     the same on the CHS candidates (CHS made again as in chapter 22: goodOfflinePrimaryVertices23,
                     particleFlowPtrs23, pfPileUpJME23, pfNoPileUpJME23)
  ak4PFJetsPuppi23   the same on all candidates with their PUPPI weights (the ValueMap 'puppi' of the RECO file)
  ak4CaloJets23      anti-kT R = 0.4 on the calorimeter towers (towerMaker, towers above 0.3 GeV of ET), jetPtMin 0
                     instead of 10 GeV
The jets above the cuts of the RECO job are those of the RECO file (recoJets_23_RecoJet.py checks it). Nothing of the
RECO file is changed: the products are written to a new file (process JET23).
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

options = VarParsing('analysis')
options.register('eventsToProcess', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'run:lumi:event')
options.parseArguments()

process = cms.Process('JET23', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')  # defines the jet producers with the era
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase1_2025_realistic', '')
process.MessageLogger.cerr.FwkReport.reportEvery = 1

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(options.inputFiles))
if options.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(options.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))

# the same modules, their inputs read from the RECO file by their process name, jetPtMin = 0
process.ak4PFJets23 = process.ak4PFJets.clone(src='particleFlow::RECO', jetPtMin=0.0)
process.goodOfflinePrimaryVertices23 = process.goodOfflinePrimaryVertices.clone(src='offlinePrimaryVertices::RECO')
process.particleFlowPtrs23 = process.particleFlowPtrs.clone(src='particleFlow::RECO')
process.pfPileUpJME23 = process.pfPileUpJME.clone(PFCandidates='particleFlowPtrs23', Vertices='goodOfflinePrimaryVertices23')
process.pfNoPileUpJME23 = process.pfNoPileUpJME.clone(bottomCollection='particleFlowPtrs23', topCollection='pfPileUpJME23')
process.ak4PFJetsCHS23 = process.ak4PFJetsCHS.clone(src='pfNoPileUpJME23', jetPtMin=0.0)
process.ak4PFJetsPuppi23 = process.ak4PFJetsPuppi.clone(src='particleFlow::RECO', srcWeights='puppi::RECO', jetPtMin=0.0)
process.ak4CaloJets23 = process.ak4CaloJets.clone(src='towerMaker::RECO', srcPVs='offlinePrimaryVertices::RECO',
                                                  jetPtMin=0.0)

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(options.outputFile),
                               outputCommands=cms.untracked.vstring('drop *', 'keep *_ak4*_*_JET23', 'keep *_pfNoPileUpJME23_*_JET23'))
process.p = cms.Path(process.ak4PFJets23 + process.goodOfflinePrimaryVertices23 + process.particleFlowPtrs23 +
                     process.pfPileUpJME23 + process.pfNoPileUpJME23 + process.ak4PFJetsCHS23 + process.ak4PFJetsPuppi23 +
                     process.ak4CaloJets23)
process.e = cms.EndPath(process.out)
