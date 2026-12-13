#!/usr/bin/env python3
"""recoParams.py: the parameters of the RECO modules a chapter explains, as the job of the book ran them.

The configuration is the cmsDriver file of chapter 15 (test/15_CaloHit/step7_RECO_15_CaloHit_cfg.py); the era
Run3_2025 and the customisations are already applied in it, so what is printed is what ran (the modifiers of the era
included), not the _cfi.py defaults. A SwitchProducer prints the case that ran on this computer (cpu).

    python3 recoParams.py step7_RECO_15_CaloHit_cfg.py ecalMultiFitUncalibRecHit ecalRecHit hbhereco ... > params_15_CaloHit.txt

For every module: its C++ type, then its parameters as python (dumpPython). A name of the form 'esp:<label>' prints an
event-setup producer or source instead; a PSet of the process (a trajectory filter, a builder) is printed as well.
"""
import importlib.util
import sys


def load(cfg):
    sys.argv = [cfg]  # the cmsDriver files have no VarParsing, but keep argv clean
    spec = importlib.util.spec_from_file_location('reco_cfg', cfg)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.process


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cfg, names = sys.argv[1], sys.argv[2:]
    process = load(cfg)
    print('== the parameters of the job (%s), era and customisations applied' % cfg.split('/')[-1])
    for name in names:
        if name.startswith('esp:'):
            label = name[4:]
            obj = process.es_producers_().get(label) or process.es_sources_().get(label)
        else:
            label = name
            obj = getattr(process, label, None)
        print('\n-- %s' % name)
        if obj is None:
            print('   (not in the configuration)')
            continue
        if type(obj).__name__ == 'SwitchProducerCPU' or hasattr(obj, 'cpu'):
            print('   SwitchProducer: case cpu, the one that ran')
            obj = obj.cpu
        print('   type %s' % (obj.type_() if hasattr(obj, 'type_') else type(obj).__name__))  # a PSet has no C++ type
        for line in obj.dumpPython().splitlines():
            print('   ' + line)


if __name__ == '__main__':
    main()
