# digiReadout_cff.py: where the DIGI step is cut between chapter 11 (DIGI) and chapter 12 (L1T).
#
# The production DIGI step (cmsDriver -s DIGI:pdigi_valid) does two different things in one job:
#   (a) the front-end electronics of every subdetector: the digitisers inside the MixingModule (pixel, strip, ecal,
#       hcal) and the muon digitisers after it. What they make is what each front-end holds in its pipeline while the
#       Level-1 trigger decides: every ECAL crystal and every HCAL channel, unsuppressed (simEcalUnsuppressedDigis,
#       simHcalUnsuppressedDigis). Two subdetectors suppress already here, as in the detector or as a shortcut of the
#       simulation: the pixels (the threshold of the readout chip, before the accept) and the strips (the digitiser
#       applies the zero suppression of the front-end driver itself, FedAlgorithm 4, without simulating pedestals and
#       common mode; in the detector the FED does it after the accept).
#   (b) six modules after the mixing that belong to the trigger and to the readout: the calorimeter trigger primitives
#       (simEcalTriggerPrimitiveDigis, simHcalTriggerPrimitiveDigis), made from the unsuppressed frames for the
#       Level-1 trigger at every bunch crossing, and, once the trigger has accepted the event, the suppression in the
#       back-end boards: the ECAL selective readout steered by the trigger-tower flags (simEcalDigis, in the DCC), the
#       preshower zero suppression (simEcalPreshowerDigis), the HCAL zero suppression (simHcalDigis, in the uHTR), and
#       the HCAL technical-trigger bits (simHcalTTPDigis, which FEVTDEBUG does not keep and which therefore never run).
# The book cuts the step there: chapter 11 runs (a), chapter 12 runs (b) around the Level-1 emulator. The modules,
# their parameters (python, era modifiers, global-tag payloads) and their inputs are the same as in the production
# DIGI step, and none of them draws a random number, so their products are the same as if they had run in the DIGI job.
#
#   chapter 11, DIGI job:  --customise_commands "from JitJetSW.Journey.digiReadout_cff import frontEnd; process = frontEnd(process)"
#   chapter 12, L1 job:    --customise_commands "from JitJetSW.Journey.digiReadout_cff import triggerAndReadout; process = triggerAndReadout(process)"
#   an L1 job without the readout (the CICADA cross-checks of run_12_L1T_2024.sh): triggerAndReadout(process, readout=False)
import FWCore.ParameterSet.Config as cms

# the modules of the DIGI step that chapter 12 runs instead (simHcalTTPDigis is removed and not added back: nothing keeps it)
TRIGGER_PRIMITIVES = ('simEcalTriggerPrimitiveDigis', 'simHcalTriggerPrimitiveDigis')
READOUT = ('simEcalDigis', 'simEcalPreshowerDigis', 'simHcalDigis')
REMOVED_FROM_DIGI = TRIGGER_PRIMITIVES + READOUT + ('simHcalTTPDigis',)


def frontEnd(process):
    """chapter 11: the DIGI step without the trigger primitives and the readout; the unsuppressed ECAL frames are kept"""
    for name in REMOVED_FROM_DIGI:
        if hasattr(process, name):
            delattr(process, name)          # also takes the module out of every Task, Sequence and Path
    for om in process.outputModules_().values():
        # FEVTDEBUG keeps the unsuppressed HCAL frames but not the ECAL ones (EB, EE, ES): they are the input of the
        # ECAL trigger primitives, of the selective readout and of the preshower zero suppression of chapter 12
        om.outputCommands.append('keep *_simEcalUnsuppressedDigis_*_*')
    return process


def triggerAndReadout(process, readout=True):
    """chapter 12: the trigger primitives in front of the Level-1 emulator, the readout behind its decision"""
    process.load('SimCalorimetry.EcalTrigPrimProducers.ecalTriggerPrimitiveDigis_cff')
    process.load('SimCalorimetry.HcalTrigPrimProducers.hcaltpdigi_cff')      # also the HCAL trigger-tower geometry and the TP scale
    # step 1: the primitives are run on demand, when calorimeter Layer-1 (simCaloStage2Layer1Digis) asks for them
    process.trigPrimTask = cms.Task(*[getattr(process, n) for n in TRIGGER_PRIMITIVES])
    process.L1simulation_step.associate(process.trigPrimTask)
    if not readout:
        return process
    process.load('SimCalorimetry.EcalSelectiveReadoutProducers.ecalDigis_cfi')
    process.load('SimCalorimetry.EcalZeroSuppressionProducers.ecalPreshowerDigis_cfi')
    process.load('SimCalorimetry.HcalZeroSuppressionProducers.hcalDigisRealistic_cfi')
    # step 7: the readout runs only if the global trigger accepted the event: the filter evaluates the final decision of
    # every algorithm of the menu (L1_*, after prescales and masks) in simGtStage2Digis, the OR of which is the FinalOR
    process.l1tAccept = cms.EDFilter('TriggerResultsFilter',
        triggerConditions=cms.vstring('L1_*'),
        hltResults=cms.InputTag(''),
        l1tResults=cms.InputTag('simGtStage2Digis'),
        l1tIgnoreMaskAndPrescale=cms.bool(False),
        throw=cms.bool(True),
    )
    process.readout_step = cms.Path(process.l1tAccept + process.simEcalDigis + process.simEcalPreshowerDigis + process.simHcalDigis)
    if process.schedule is not None:
        process.schedule.insert(list(process.schedule).index(process.L1simulation_step) + 1, process.readout_step)
    return process
