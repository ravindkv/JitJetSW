"""pumit_22_PUMit_cfg.py: the pileup mitigation of the RECO job, charged-hadron subtraction (CHS) and PUPPI, made again
on the RECO file of chapter 15 with the modules of the release, to write what the RECO job computes and does not keep.

    cmsRun pumit_22_PUMit_cfg.py inputFiles=file:step7_RECO_15_CaloHit.root outputFile=pumit_22_PUMit.root \\
        eventsToProcess=1:1:1

Modules (Configuration/StandardSequences/Reconstruction_cff.py under the era Run3_2025; the settings of the RECO job,
see params_22_PUMit.txt):
  goodOfflinePrimaryVertices22  the vertices CHS uses: offlinePrimaryVertices, not fake, ndof >= 4, |z| <= 24 cm, rho <= 2 cm
  particleFlowPtrs22, pfPileUpJME22, pfNoPileUpJME22
                                CHS (CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py): the charged hadrons whose
                                track is in the fit of a vertex other than the first (PFPileUpAlgo); the RECO job keeps
                                only the jets made of what is left (ak4PFJetsCHS)
  puppi22                       PUPPI (CommonTools/PileupAlgos/python/Puppi_cff.py) with puppiDiagnostics = True: the
                                weights (the RECO file keeps them, ValueMap 'puppi') and the alpha of every particle, the
                                median and RMS of its region (PuppiAlphas, PuppiAlphasMed, PuppiAlphasRms, PuppiRawAlphas)
  ak4PFJetsCHS22, ak4PFJetsPuppi22
                                the jets clustered again from these inputs, to check them against the jets of the RECO file
PuppiProducer and PFPileUp draw no random number, and the jet areas use a deterministic seed: the products are those
of the RECO job (puMit_22_PUMit.py checks the weights and the jets). Nothing of the RECO file is changed: the products
are written to a new file (process PU22).
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

options = VarParsing('analysis')
options.register('eventsToProcess', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'run:lumi:event')
options.parseArguments()

process = cms.Process('PU22', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')  # defines puppi, pfPileUpJME, ... with the era
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase1_2025_realistic', '')
process.MessageLogger.cerr.FwkReport.reportEvery = 1

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(options.inputFiles))
if options.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(options.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))

# the same modules, their inputs read from the RECO file by their process name
process.goodOfflinePrimaryVertices22 = process.goodOfflinePrimaryVertices.clone(src='offlinePrimaryVertices::RECO')
process.particleFlowPtrs22 = process.particleFlowPtrs.clone(src='particleFlow::RECO')
process.pfPileUpJME22 = process.pfPileUpJME.clone(PFCandidates='particleFlowPtrs22', Vertices='goodOfflinePrimaryVertices22')
process.pfNoPileUpJME22 = process.pfNoPileUpJME.clone(bottomCollection='particleFlowPtrs22', topCollection='pfPileUpJME22')
process.puppi22 = process.puppi.clone(candName='particleFlow::RECO', vertexName='offlinePrimaryVertices::RECO',
                                      puppiDiagnostics=True)
process.ak4PFJetsCHS22 = process.ak4PFJetsCHS.clone(src='pfNoPileUpJME22')
process.ak4PFJetsPuppi22 = process.ak4PFJetsPuppi.clone(src='particleFlow::RECO', srcWeights='puppi22')

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(options.outputFile),
                               outputCommands=cms.untracked.vstring('drop *', 'keep *_*_*_PU22'))
process.p = cms.Path(process.goodOfflinePrimaryVertices22 + process.particleFlowPtrs22 + process.pfPileUpJME22 +
                     process.pfNoPileUpJME22 + process.puppi22 + process.ak4PFJetsCHS22 + process.ak4PFJetsPuppi22)
process.e = cms.EndPath(process.out)
