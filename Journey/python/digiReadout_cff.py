# digiReadout_cff.py: where the DIGI step is cut between chapter 11 (DIGI), chapter 12 (L1T) and chapter 13 (FED).
#
# The production DIGI step (cmsDriver -s DIGI:pdigi_valid) does three different things in one job:
#   (a) the front-end electronics of every subdetector: the digitisers inside the MixingModule (pixel, strip, ecal,
#       hcal) and the muon digitisers after it. What they make is what each front-end holds in its pipeline while the
#       Level-1 trigger decides: every ECAL crystal and every HCAL channel, unsuppressed (simEcalUnsuppressedDigis,
#       simHcalUnsuppressedDigis). Two subdetectors suppress already here, as in the detector or as a shortcut of the
#       simulation: the pixels (the threshold of the readout chip, before the accept) and the strips (the digitiser
#       applies the zero suppression of the front-end driver itself, FedAlgorithm 4, without simulating pedestals and
#       common mode; in the detector the FED does it after the accept).
#   (b) the calorimeter trigger primitives (simEcalTriggerPrimitiveDigis, simHcalTriggerPrimitiveDigis), made from the
#       unsuppressed frames for the Level-1 trigger at every bunch crossing;
#   (c) once the trigger has accepted the event, the suppression in the back-end boards, the front-end drivers (FEDs):
#       the ECAL selective readout steered by the trigger-tower flags of (b) (simEcalDigis, in the DCC), the preshower
#       zero suppression (simEcalPreshowerDigis), the HCAL zero suppression (simHcalDigis, in the uHTR); and the HCAL
#       technical-trigger bits (simHcalTTPDigis, which FEVTDEBUG does not keep and which therefore never run).
# The book cuts the step there: chapter 11 runs (a), chapter 12 runs (b) in front of the Level-1 emulator, chapter 13
# runs (c) behind its decision, followed by DIGI2RAW, the packing of every subdetector into the blocks of bytes of its
# FEDs and their collection into one raw event (rawDataCollector, the event builder). The modules, their parameters
# (python, era modifiers, global-tag payloads) and their inputs are the same as in the production DIGI step, and none
# of them draws a random number, so their products are the same as if they had run in the DIGI job.
#
#   chapter 11, DIGI job:      --customise_commands "from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)"
#   chapter 12, L1 job:        --customise_commands "from JitJetSW.Journey.digiReadout_cff import triggerPrimitives; process = triggerPrimitives(process)"
#   chapter 13, DIGI2RAW job:  --customise_commands "from JitJetSW.Journey.digiReadout_cff import readout; process = readout(process)"
# (until 5 December 2026 the readout ran in the L1 job of chapter 12, function triggerAndReadout, and DIGI2RAW in the
# HLT job of chapter 13; the products are the same)
import FWCore.ParameterSet.Config as cms

# the modules of the DIGI step that chapters 12 and 13 run instead (simHcalTTPDigis is removed and not added back: nothing keeps it)
TRIGGER_PRIMITIVES = ('simEcalTriggerPrimitiveDigis', 'simHcalTriggerPrimitiveDigis')
READOUT = ('simEcalDigis', 'simEcalPreshowerDigis', 'simHcalDigis')
REMOVED_FROM_DIGI = TRIGGER_PRIMITIVES + READOUT + ('simHcalTTPDigis',)
# FEVTDEBUG keeps the unsuppressed HCAL frames but not the ECAL ones (EB, EE, ES): they are the input of the ECAL trigger
# primitives (chapter 12), of the selective readout and of the preshower zero suppression (chapter 13), and the book
# compares them with what the readout writes, so every job from the DIGI on keeps them
KEEP_UNSUPPRESSED_ECAL = 'keep *_simEcalUnsuppressedDigis_*_*'


def _keep(process, command):
    for om in process.outputModules_().values():
        if command not in om.outputCommands:
            om.outputCommands.append(command)


def frontEnd(process):
    """chapter 11: the DIGI step without the trigger primitives and the readout; the unsuppressed ECAL frames are kept"""
    for name in REMOVED_FROM_DIGI:
        if hasattr(process, name):
            delattr(process, name)          # also takes the module out of every Task, Sequence and Path
    _keep(process, KEEP_UNSUPPRESSED_ECAL)
    return process


def triggerPrimitives(process):
    """chapter 12: the calorimeter trigger primitives in front of the Level-1 emulator (step 1 of the chapter)"""
    process.load('SimCalorimetry.EcalTrigPrimProducers.ecalTriggerPrimitiveDigis_cff')
    process.load('SimCalorimetry.HcalTrigPrimProducers.hcaltpdigi_cff')      # also the HCAL trigger-tower geometry and the TP scale
    # the primitives are run on demand, when calorimeter Layer-1 (simCaloStage2Layer1Digis) asks for them
    process.trigPrimTask = cms.Task(*[getattr(process, n) for n in TRIGGER_PRIMITIVES])
    process.L1simulation_step.associate(process.trigPrimTask)
    _keep(process, KEEP_UNSUPPRESSED_ECAL)      # for the readout of chapter 13
    return process


def readout(process):
    """chapter 13: the accept, the suppression in the FEDs, then DIGI2RAW (cmsDriver -s DIGI2RAW on the L1 file of chapter 12)"""
    process.load('SimCalorimetry.EcalSelectiveReadoutProducers.ecalDigis_cfi')
    process.load('SimCalorimetry.EcalZeroSuppressionProducers.ecalPreshowerDigis_cfi')
    process.load('SimCalorimetry.HcalZeroSuppressionProducers.hcalDigisRealistic_cfi')
    # the accept: the readout runs only if the global trigger accepted the event. The filter evaluates the final decision
    # of every algorithm of the menu (L1_*, after prescales and masks) in simGtStage2Digis, the OR of which is the FinalOR
    process.l1tAccept = cms.EDFilter('TriggerResultsFilter',
        triggerConditions=cms.vstring('L1_*'),
        hltResults=cms.InputTag(''),
        l1tResults=cms.InputTag('simGtStage2Digis'),
        l1tIgnoreMaskAndPrescale=cms.bool(False),
        throw=cms.bool(True),
    )
    process.readout_step = cms.Path(process.l1tAccept + process.simEcalDigis + process.simEcalPreshowerDigis + process.simHcalDigis)
    if process.schedule is not None:
        process.schedule.insert(list(process.schedule).index(process.digi2raw_step), process.readout_step)
    # DIGI2RAW packs the Level-1 record of chapter 12 too. In production the L1 and DIGI2RAW run in the same job; three
    # of the L1 products the packers read are not in the FEVTDEBUG content that chapter 12 wrote, and are remade here,
    # with the configuration of the L1 job: the ZDC energy sums (l1tZDCEtSums, from the HCAL trigger primitives; for the
    # heavy-ion menus), the DT stubs merged with the RPC hits by the TwinMux (simTwinMuxDigis, from
    # simDtTriggerPrimitiveDigis and simMuonRPCDigis; packed with the BMTF and OMTF records, with the parameters of the
    # event-setup producer of the L1 job) and the external conditions of the global trigger (simGtExtFakeStage2Digis:
    # the beam pick-ups, all true). None of them draws a random number.
    process.load('L1Trigger.L1TZDC.l1tZDCEtSums_cfi')
    process.load('L1Trigger.L1TTwinMux.simTwinMuxDigis_cfi')
    process.load('L1Trigger.Configuration.SimL1TechnicalTriggers_cff')
    from L1Trigger.L1TTwinMux.fakeTwinMuxParams_cff import twinmuxParamsSource, fakeTwinMuxParams
    process.twinmuxParamsSource = twinmuxParamsSource
    process.fakeTwinMuxParams = fakeTwinMuxParams
    for name in ('simGtExtFakeStage2Digis', 'simTwinMuxDigis', 'l1tZDCEtSums'):
        process.digi2raw_step.insert(0, getattr(process, name))
    # the packer of the PPS pixels: the forward proton spectrometer is not simulated in this chain, no digis to pack
    if hasattr(process, 'ctppsPixelRawData'):
        delattr(process, 'ctppsPixelRawData')
    # only an accepted event is read out and written; the unsuppressed ECAL frames stay in the file, for the book
    for om in process.outputModules_().values():
        om.SelectEvents = cms.untracked.PSet(SelectEvents=cms.vstring('readout_step'))
    _keep(process, KEEP_UNSUPPRESSED_ECAL)
    return process
