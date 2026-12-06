#!/usr/bin/env python3
# ledger_13_FED.py: the ledger of chapter 13 (FED), from the '## key=value' lines of readout_13_FED.txt and raw_13_FED.txt.
#   python3 ledger_13_FED.py <test/13_FED/out>  > out/ledger_13_FED.txt
# The readout is the one stage after the digitisation at which the event loses energy: what the back-end boards do
# not write is gone. Three parts:
#   1. the digis: held by the front-ends (chapter 11), written by the readout, and found again by the unpackers in the bytes
#   2. the energy: what the ECAL writes and drops (the energy its own zero-suppression filter sees, the deposits of the
#      signal), the preshower, the HCAL (frames only: the file has no energy scale of the HCAL), the tracker (unchanged here)
#   3. the raw event: FEDs and bytes by subsystem
import os, re, sys
from collections import defaultdict

out = sys.argv[1]
rec = defaultdict(dict)
for name in ('readout_13_FED.txt', 'raw_13_FED.txt'):
    for l in open(os.path.join(out, name)):
        if l.startswith('## '):
            w = l[3:].split()
            key = ' '.join(x for x in w if '=' not in x)
            rec[key].update({k: v for k, v in (x.split('=', 1) for x in w if '=' in x)})


def g(key, field, cast=float, default=None):
    try:
        return cast(rec[key][field])
    except (KeyError, ValueError):
        return default


def i(key, field):
    return g(key, field, int, -1)


print('== ledger_13_FED: the readout after the Level-1 accept, the raw event')
print('accept: FinalOR=%s, %s algorithms fired (chapter 12)' % (rec['accept'].get('finalOR'), rec['accept'].get('fired')))

# ---------------------------------------------------------------------------------------------------------------- 1
print('\n-- 1. The digis: held by the front-ends (chapter 11) -> written by the readout -> unpacked from the raw event')
print('%-30s %9s %9s %9s %12s   %s' % ('', 'held', 'written', 'unpacked', 'identical', 'what decides'))
rows = (('pixels', 'digis pixel', 'roundtrip pixel_digis', 'the readout chip, before the accept (chapter 11)'),
        ('strips', 'digis strip', 'roundtrip strip_digis', 'the FED algorithm, run by the digitiser (chapter 11)'),
        ('ECAL barrel (EB)', 'frames EB', 'roundtrip ECAL_barrel_frames', 'the DCC: selective readout'),
        ('ECAL endcaps (EE)', 'frames EE', 'roundtrip ECAL_endcap_frames', 'the DCC: selective readout'),
        ('preshower (ES)', 'frames ES', 'roundtrip preshower_frames', 'the ES FED: zero suppression'),
        ('HCAL barrel (HB)', 'frames HB', None, 'the uHTR: zero suppression'),
        ('HCAL endcap (HE)', 'frames HE', None, 'the uHTR: zero suppression'),
        ('HCAL forward (HF)', 'frames HF', 'roundtrip HCAL_HF_frames_(QIE10)', 'none: read in full'),
        ('HCAL outer (HO)', 'frames HO', 'roundtrip HCAL_HO_frames', 'the uHTR: zero suppression'))
written_all = 0
for label, held, rt, where in rows:
    h, w = i(held, 'held'), i(held, 'written')
    written_all += w
    u = i(rt, 'unpacked') if rt else -1
    s = i(rt, 'identical') if rt else -1
    print('%-30s %9d %9d %9s %12s   %s' % (label, h, w, u if u >= 0 else '', s if s >= 0 else '', where))
hb = 'roundtrip HCAL_HB+HE_frames_(QIE11)'
print('%-30s %9s %9d %9d %12d' % ('   HB + HE (QIE11) unpacked', '', i('frames HB', 'written') + i('frames HE', 'written'), i(hb, 'unpacked'), i(hb, 'identical')))
for label, key, where in (('CSC strip digis', 'CSC_strip', 'the packer: chambers with a CLCT pre-trigger (%d of %d)'),
                          ('CSC wire digis', 'CSC_wire', 'the packer: chambers with an ALCT (%d of %d)'),
                          ('CSC comparator digis (*)', 'CSC_comparator', 'the packer: chambers with a CLCT (%d of %d)'),
                          ('DT digis', 'DT', 'none'),
                          ('RPC digis', 'RPC', 'the windows of the trigger links (bx -2..+2)'),
                          ('GEM digis', 'GEM', 'the packer: bx -3..+4, written at bx 0')):
    r = 'roundtrip ' + key
    c = 'csc ' + key.split('_')[1] if key.startswith('CSC') else None
    if c:
        where = where % (i(c, 'chambers_read'), i(c, 'chambers_held'))
    if key != 'CSC_comparator':
        written_all += i(r, 'written')
    extra = i(r, 'extra')
    print('%-30s %9d %9d %9d %12d   %s%s' % (label, i(r, 'packed'), i(r, 'written'), i(r, 'unpacked'), i(r, 'identical'), where,
                                          '; + %d strips with zero samples' % extra if extra > 0 else ''))
print('%-30s %9d %9d %9s %12s   %.1f %% of the digis written' % ('all (*: comparators not counted)', i('all', 'held'), written_all, '', '',
                                                              100. * written_all / max(i('all', 'held'), 1)))
print('## all held=%d written=%d' % (i('all', 'held'), written_all))

# ---------------------------------------------------------------------------------------------------------------- 2
print('\n-- 2. The energy')
for part in ('EB', 'EE'):
    e, s = rec['efir ' + part], rec['signal ' + part]
    print('ECAL %s, the energy its zero-suppression filter sees (the weights of the DCC: in time, pedestal and out-of-time pileup subtracted):' % part)
    print('   held %8.1f GeV  (positive %.1f, negative %.1f)' % (g('efir ' + part, 'held'), g('efir ' + part, 'held_pos'), g('efir ' + part, 'held_neg')))
    print('   written %5.1f GeV  (positive %.1f, negative %.1f)' % (g('efir ' + part, 'written'), g('efir ' + part, 'written_pos'), g('efir ' + part, 'written_neg')))
    print('   dropped %5.1f GeV  (positive %.1f, negative %.1f)' % (g('efir ' + part, 'dropped'), g('efir ' + part, 'dropped_pos'), g('efir ' + part, 'dropped_neg')))
    print('   the signal (its in-time deposits): %.2f GeV in %d crystals, written %.2f GeV in %d crystals (%.0f %%)' % (
        g('signal ' + part, 'deposit'), i('signal ' + part, 'crystals'), g('signal ' + part, 'written_deposit'), i('signal ' + part, 'written'),
        100. * g('signal ' + part, 'written_deposit') / max(g('signal ' + part, 'deposit'), 1e-9)))
print('preshower, the signal: %.2f MeV in %d strips, written %.2f MeV in %d strips (%.0f %%)' % (
    g('signal ES', 'deposit_mev'), i('signal ES', 'strips'), g('signal ES', 'written_deposit_mev'), i('signal ES', 'written'),
    100. * g('signal ES', 'written_deposit_mev') / max(g('signal ES', 'deposit_mev'), 1e-9)))
print('HCAL: frames only (the zero suppression compares the code of one sample with the level of the channel; the energy scale is in the')
print('   conditions, not in the file): HB %d -> %d, HE %d -> %d, HO %d -> %d, HF %d -> %d (read in full)' % (
    i('frames HB', 'held'), i('frames HB', 'written'), i('frames HE', 'held'), i('frames HE', 'written'), i('frames HO', 'held'),
    i('frames HO', 'written'), i('frames HF', 'held'), i('frames HF', 'written')))
print('tracker: unchanged here (the pixels and the strips arrive suppressed from chapter 11)')

# ---------------------------------------------------------------------------------------------------------------- 3
print('\n-- 3. The raw event (rawDataCollector)')
print('%-18s %6s %10s %7s' % ('subsystem', 'FEDs', 'kB', 'share'))
total = g('raw all', 'bytes')
subs = sorted((k[4:], v) for k, v in rec.items() if k.startswith('raw ') and k != 'raw all')
for name, v in sorted(subs, key=lambda kv: -int(kv[1]['bytes'])):
    print('%-18s %6s %10.1f %6.1f%%' % (name.replace('_', ' '), v['feds'], int(v['bytes']) / 1024., 100. * int(v['bytes']) / total))
print('%-18s %6d %10.1f' % ('all', i('raw all', 'feds'), total / 1024.))
