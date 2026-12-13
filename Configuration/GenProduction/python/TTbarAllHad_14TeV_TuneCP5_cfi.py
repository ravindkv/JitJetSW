# Pythia8 top-pair production with both W bosons decaying to quarks (the all-hadronic channel), tune CP5: the event of
# the TTbar journey of the JitJet book (chapter 30_TTbar, test/TTbar/).
# Modelled on Configuration/Generator/python/TTbar_14TeV_TuneCP5_cfi.py of CMSSW_15_0_5 (both production channels,
# gg -> ttbar and qqbar -> ttbar), with two changes:
#   6:m0 = 172.5      the top mass of the CMS production samples (the RelVal fragment of the release uses 175)
#   24:onMode         W -> q qbar' only (u, d, s, c, b), so that t -> W b -> q qbar' b for both tops
# The com energy is overridden by the driver script (13.6 TeV, as for the bbbar event); no pTHat cut (the top mass sets
# the scale; jitjet_common.sh passes PhaseSpace:pTHatMin = 0, the Pythia8 default).
import FWCore.ParameterSet.Config as cms
from Configuration.Generator.Pythia8CommonSettings_cfi import *
from Configuration.Generator.MCTunes2017.PythiaCP5Settings_cfi import *

generator = cms.EDFilter("Pythia8ConcurrentGeneratorFilter",
                         pythiaHepMCVerbosity = cms.untracked.bool(False),
                         maxEventsToPrint = cms.untracked.int32(0),
                         pythiaPylistVerbosity = cms.untracked.int32(0),
                         filterEfficiency = cms.untracked.double(1.0),
                         comEnergy = cms.double(14000.0),
                         PythiaParameters = cms.PSet(
        pythia8CommonSettingsBlock,
        pythia8CP5SettingsBlock,
        processParameters = cms.vstring(
            'Top:gg2ttbar = on ',
            'Top:qqbar2ttbar = on ',
            '6:m0 = 172.5 ',
            '24:onMode = off ',
            '24:onIfAny = 1 2 3 4 5 ',
            ),
        parameterSets = cms.vstring('pythia8CommonSettings',
                                    'pythia8CP5Settings',
                                    'processParameters',
                                    )
        )
                         )
ProductionFilterSequence = cms.Sequence(generator)
