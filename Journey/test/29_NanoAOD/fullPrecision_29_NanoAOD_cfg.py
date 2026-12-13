"""fullPrecision_29_NanoAOD_cfg.py: the NANO job of chapter 29 with every stored float at full precision.

    cmsRun fullPrecision_29_NanoAOD_cfg.py cfg=<step9_NANO_29_NanoAOD_cfg.py> output=<file.root>

Loads the NANO configuration that cmsDriver.py wrote, sets the 'precision' of every variable of every table producer
(the PSets 'variables' and 'externalVariables', and those of the extension tables) to -1, the full 23-bit mantissa of
a float, and writes the flat file under another name. The difference between the two files is the rounding of NanoAOD;
the variables whose precision is fixed in the C++ of a producer (for example VertexTableProducer.cc) keep it.
Prints the number of variables changed, by their precision in the default job.
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing

options = VarParsing()
options.register('cfg', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'the NANO cfg of cmsDriver')
options.register('output', 'step9_NANOfull_29_NanoAOD.root', VarParsing.multiplicity.singleton,
                 VarParsing.varType.string, 'the output file')
options.parseArguments()
_scope = {}
exec(open(options.cfg).read(), _scope)
process = _scope['process']

changed = {}
for name, mod in sorted(process.producers_().items()):
    for psname in ('variables', 'externalVariables'):
        ps = getattr(mod, psname, None)
        if not isinstance(ps, cms.PSet):
            continue
        for v in ps.parameterNames_():
            p = getattr(ps, v)
            if not isinstance(p, cms.PSet) or not hasattr(p, 'precision'):
                continue
            old = p.precision.value()
            if old == -1:
                continue
            p.precision = cms.int32(-1)
            changed[str(old)] = changed.get(str(old), 0) + 1
print('fullPrecision: variables set to precision -1, by their default precision: %s' %
      ', '.join('%s: %d' % (k, changed[k]) for k in sorted(changed, key=lambda k: (len(k), k))))
process.NANOAODSIMoutput.fileName = cms.untracked.string('file:' + options.output)
process.MessageLogger.cerr.FwkReport.reportEvery = 1
