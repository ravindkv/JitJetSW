# jecPayloads_24_JEC_cfg.py: the jet energy corrections of the global tag, written to text, one file per level.
#   cmsRun jecPayloads_24_JEC_cfg.py gt=auto:phase1_2025_realistic prefix=jec_24_JEC labels=AK4PFchs,AK4PFPuppi
# JetCorrectorDBReader (CondTools/JetMET/plugins/JetCorrectorDBReader.cc) reads the JetCorrectorParametersCollection of
# each label from the JetCorrectionsRecord of the global tag and writes <prefix>_<level>_<label>.txt in the current
# directory: the same text format as the JEC files of the JME group, read back by JetCorrectorParameters.
# The PAT job of the chapter reads the same payloads (patJetCorrFactors: AK4PFchs, patJetCorrFactorsPuppi: AK4PFPuppi).
import sys
import FWCore.ParameterSet.Config as cms
args = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
gt = args.get('gt', 'auto:phase1_2025_realistic')
prefix = args.get('prefix', 'jec_24_JEC')
labels = args.get('labels', 'AK4PFchs,AK4PFPuppi').split(',')
process = cms.Process('JEC24')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, gt, '')
process.source = cms.Source('EmptySource', firstRun=cms.untracked.uint32(1))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(1))
process.p = cms.Path()
for label in labels:
    reader = cms.EDAnalyzer('JetCorrectorDBReader', payloadName=cms.untracked.string(label),
                            globalTag=cms.untracked.string(prefix), printScreen=cms.untracked.bool(False),
                            createTextFile=cms.untracked.bool(True))
    setattr(process, 'read' + label, reader)
    process.p += reader
print('jecPayloads_24_JEC_cfg: global tag %s, labels %s, files %s_<level>_<label>.txt' % (process.GlobalTag.globaltag.value(), labels, prefix))
