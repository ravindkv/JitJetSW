# laser_27_MET_cfg.py: the MET flag our event fails, Flag_ecalLaserCorrFilter, run again with its reasons printed.
#   cmsRun laser_27_MET_cfg.py gt=<global tag> input=file:step7_RECO_15_CaloHit.root
# The PAT job of chapter 24 stores only the decision of each MET flag (TriggerResults of the process PAT). This job runs
# the module of the flag, EcalLaserCorrFilter (RecoMET/METFilters/python/ecalLaserCorrFilter_cfi.py, the same parameters
# as in the PAT job) on the reduced ECAL rec-hits of the RECO file of chapter 15, with the laser corrections of the
# global tag of the book, in tagging mode (it never stops the event) and with Debug = True (it prints, for every
# rec-hit outside its window, the laser correction, the energy and the crystal). Three copies:
#   std    the filter as in the PAT job: the rec-hits above 10 GeV with a laser correction outside [0.3, 2] (EB),
#          [0.3, 20] (EE); one is enough to fail the event
#   all    the window closed (EBLaserMAX = EELaserMAX = 1e9 is never reached, EBLaserMIN = EELaserMIN = 1e9 is always
#          missed): every rec-hit above 10 GeV
#   every  the energy threshold removed too: every rec-hit of reducedEcalRecHitsEB/EE, with its laser correction
# The messages go to the log; met_27_MET.py reads them.
import sys
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025

args = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
gt = args.get('gt', 'auto:phase1_2025_realistic')

process = cms.Process('LASER27', Run3_2025)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.load('Configuration.StandardSequences.GeometryRecoDB_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, gt, '')
process.load('CalibCalorimetry.EcalLaserCorrection.ecalLaserCorrectionService_cfi')
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(args.get('input', 'file:step7_RECO_15_CaloHit.root')))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(1))

from RecoMET.METFilters.ecalLaserCorrFilter_cfi import ecalLaserCorrFilter
process.std = ecalLaserCorrFilter.clone(Debug=True, taggingMode=True)
process.all = ecalLaserCorrFilter.clone(Debug=True, taggingMode=True, EBLaserMIN=1e9, EELaserMIN=1e9)
process.every = ecalLaserCorrFilter.clone(Debug=True, taggingMode=True, EBLaserMIN=1e9, EELaserMIN=1e9,
                                          EBEnegyMIN=-1e9, EEEnegyMIN=-1e9)
process.p1 = cms.Path(process.std)
process.p2 = cms.Path(process.all)
process.p3 = cms.Path(process.every)

process.MessageLogger.cerr.threshold = 'INFO'
process.MessageLogger.cerr.INFO = cms.untracked.PSet(limit=cms.untracked.int32(0))
process.MessageLogger.cerr.EcalLaserCorrFilter = cms.untracked.PSet(limit=cms.untracked.int32(100000))
process.MessageLogger.cerr.FwkReport.reportEvery = 1
