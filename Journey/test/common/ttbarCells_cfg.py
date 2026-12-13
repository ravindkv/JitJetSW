# The calorimeter cells of one stop of the TTbar journey (chapter 30_TTbar), for the stops made of cells: the SimHits of
# 10_SIM, the front-end frames of 11_DIGI, the frames read out in 13_FED, the rec-hits of 15_CaloHit
# (plugins/TTbarCellDump.cc). test/30_TTbar/run_30_TTbar.sh runs it once per stop; ttbarMass_30_TTbar.py clusters the cells.
#
#   cmsRun ttbarCells_cfg.py kind=sim inputFiles=file:step2_SIM_signal_10_SIM.root outputFile=cells_sim_30_TTbar.root
#   kind = sim | digi | readout | rechit
#
# kind=sim also runs on the pileup library of the bbbar journey (eventsToProcess = the in-time collisions).
# The event-setup producers of the reconstruction (HcalDbService, the ECAL laser service, the HCAL numbering constants of
# the relabelling) come with Reconstruction_cff, as in recoDump_cfg.py; none of its modules is scheduled here. The HCAL
# sampling factors are the hcalSimParameters of the era (the PSet the digitiser of 11_DIGI uses).
import importlib
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing

options = VarParsing('analysis')
options.outputFile = 'cells.root'
options.maxEvents = -1
options.register('kind', 'sim', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'sim, digi, readout or rechit')
options.register('globalTag', 'auto:phase1_2025_realistic', VarParsing.multiplicity.singleton, VarParsing.varType.string,
                 'global tag')
options.register('era', 'Run3_2025', VarParsing.multiplicity.singleton, VarParsing.varType.string,
                 'era (Configuration.Eras.Era_<era>_cff)')
options.register('eventsToProcess', '', VarParsing.multiplicity.singleton, VarParsing.varType.string,
                 'run:lumi:event or a range run:lumi:event-run:lumi:event; empty: every event')
options._tags, options._tagOrder = {}, []
options.parseArguments()

era = getattr(importlib.import_module('Configuration.Eras.Era_%s_cff' % options.era), options.era)
process = cms.Process('CELLS', era)
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 100
process.load('Configuration.StandardSequences.Services_cff')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
process.load('SimCalorimetry.HcalSimProducers.hcalSimParameters_cfi')   # with the modifiers of the era
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, options.globalTag, '')

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(options.inputFiles))
if options.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(options.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(options.maxEvents))
process.TFileService = cms.Service('TFileService', fileName=cms.string(options.outputFile))

T = cms.untracked.InputTag
collections = {
    'sim': dict(ebHits=T('g4SimHits', 'EcalHitsEB'), eeHits=T('g4SimHits', 'EcalHitsEE'), hcalHits=T('g4SimHits', 'HcalHits')),
    'digi': dict(ebDigis=T('simEcalUnsuppressedDigis'), eeDigis=T('simEcalUnsuppressedDigis'),
                 hbheDigis=T('simHcalUnsuppressedDigis', 'HBHEQIE11DigiCollection'),
                 hfDigis=T('simHcalUnsuppressedDigis', 'HFQIE10DigiCollection')),
    'readout': dict(ebDigis=T('simEcalDigis', 'ebDigis'), eeDigis=T('simEcalDigis', 'eeDigis'),
                    hbheDigis=T('simHcalDigis', 'HBHEQIE11DigiCollection'), hfDigis=T('simHcalDigis', 'HFQIE10DigiCollection')),
    'rechit': dict(ebRecHits=T('ecalRecHit', 'EcalRecHitsEB'), eeRecHits=T('ecalRecHit', 'EcalRecHitsEE'),
                   hbheRecHits=T('hbhereco'), hfRecHits=T('hfreco')),
}[options.kind]
process.cells = cms.EDAnalyzer('TTbarCellDump', kind=cms.untracked.string(options.kind),
                               hcalSimParameters=process.hcalSimParameters.clone(), **collections)
process.p = cms.Path(process.cells)
