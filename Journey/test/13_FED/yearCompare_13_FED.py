#!/usr/bin/env python3
# yearCompare_13_FED.py: chapter 13, the readout of 2025 (the chapter) against the readout of 2024 (run_13_FED_2024.sh),
# from the '## key=value' lines of readout_13_FED.txt, raw_13_FED.txt and ledger_13_FED.txt of the two runs.
#   python3 yearCompare_13_FED.py <test/13_FED/out> <test/13_FED/out2024>  > out2024/compare_13_FED.txt
# Every number of the two runs, side by side, the ones that differ marked; the selective-readout settings (the payload of
# each global tag) first.
import os, sys
from collections import OrderedDict

d25, d24 = sys.argv[1], sys.argv[2]


def read(d):
    rec = OrderedDict()
    for name in ('readout_13_FED.txt', 'raw_13_FED.txt', 'ledger_13_FED.txt'):
        p = os.path.join(d, name)
        if not os.path.exists(p):
            continue
        for l in open(p):
            if l.startswith('## '):
                w = l[3:].split()
                key = ' '.join(x for x in w if '=' not in x)
                for k, v in (x.split('=', 1) for x in w if '=' in x):
                    rec['%s %s' % (key, k)] = v
    return rec


a, b = read(d25), read(d24)
print('== yearCompare_13_FED: %s (2025) against %s (2024)' % (d25, d24))
print('%-52s %22s %22s' % ('', '2025', '2024'))
ndiff = 0
for k in list(a) + [k for k in b if k not in a]:
    va, vb = a.get(k, '-'), b.get(k, '-')
    mark = '' if va == vb else '   <- differs'
    ndiff += bool(mark)
    print('%-52s %22s %22s%s' % (k, va, vb, mark))
print('\n%d of %d numbers differ' % (ndiff, len(set(a) | set(b))))
