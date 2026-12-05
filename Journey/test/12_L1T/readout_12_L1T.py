#!/usr/bin/env python3
# readout_12_L1T.py: step 7 of chapter 12, the readout after the Level-1 accept, read with FWLite from the L1 file of the
# chapter (the frames that the readout keeps) and from the mixed DIGI file of chapter 11 (the frames the front-ends held).
# No cmsRun: it only reads what run_12_L1T.sh and run_11_DIGI.sh wrote.
#   python3 readout_12_L1T.py <test/12_L1T/out> <test/11_DIGI/out/step3_DIGI_mixed_11_DIGI.root>  > out/readout_12_L1T.txt
# Sections:
#   1. the accept: the FinalOR of the global trigger and the path readout_step (the filter l1tAccept, then the readout)
#   2. the ECAL selective readout (simEcalDigis): the flags of the 2448 trigger towers and 624 supercrystals, the frames
#      written of the 75 848 held, those of full-readout towers and those that passed the zero suppression; the crystals
#      in which the signal deposited energy (its PCaloHits, the only ones in the file), written or not
#   3. the preshower zero suppression (simEcalPreshowerDigis): the strips held and the strips written
#   4. the HCAL zero suppression (simHcalDigis): the frames held (simHcalUnsuppressedDigis) and the frames written
#   5. what the readout sends: channels, frames held by the front-ends, frames read out, per subdetector
import math, os, sys
from collections import Counter
import ROOT
ROOT.gROOT.SetBatch(True)
ROOT.gSystem.Load('libFWCoreFWLite')
ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle

out = sys.argv[1]
digifile = sys.argv[2]
l1file = os.path.join(out, 'step4_L1_12_L1T.root')


def first_event(path):
    for ev in Events(path):
        return ev


def get(ev, typ, label):
    h = Handle(typ)
    ev.getByLabel(label, h)
    return h.product() if h.isValid() else None


def ecal_amp(df):
    """max sample - mean of the first three, in gain-12 counts (as the DigiAnalyzer)"""
    s = [df.sample(j).adc() * {1: 1., 2: 2., 3: 12.}.get(df.sample(j).gainId(), 1.) for j in range(df.size())]
    return max(s) - sum(s[:3]) / 3.


ev = first_event(l1file)
evd = first_event(digifile)
print('== readout_12_L1T: %s and %s' % (os.path.basename(l1file), os.path.basename(digifile)))

# ---------------------------------------------------------------- 1. the accept
print('\n-- 1. The accept')
gt = get(ev, 'BXVector<GlobalAlgBlk>', 'simGtStage2Digis')
if gt is not None and gt.size(0) > 0:
    blk = gt.at(0, 0)
    print('  global trigger, bunch crossing 0: FinalOR=%d (algorithms with a final decision: %d)' % (
        blk.getFinalOR(), sum(1 for i in range(512) if blk.getAlgoDecisionFinal(i))))
tr = get(ev, 'edm::TriggerResults', ('TriggerResults', '', 'L1'))
if tr is not None:
    names = ev.object().triggerNames(tr)
    for i in range(tr.size()):
        print('  path %-24s %s' % (names.triggerName(i), 'accepted' if tr.accept(i) else 'rejected'))

# ---------------------------------------------------------------- 2. ECAL selective readout
print('\n-- 2. The ECAL selective readout (simEcalDigis), driven by the trigger-tower flags of the primitives')
for part, ctype, dtype, hitlabel, srtype, nunit, unit in (
        ('EB', 'EBDigiCollection', 'EBDataFrame', 'EcalHitsEB', 'EBSrFlag', 2448, 'trigger towers'),
        ('EE', 'EEDigiCollection', 'EEDataFrame', 'EcalHitsEE', 'EESrFlag', 624, 'supercrystals')):
    held = get(evd, ctype, ('simEcalUnsuppressedDigis', ''))
    written = get(ev, ctype, ('simEcalDigis', part.lower() + 'Digis'))
    srf = get(ev, 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >' % (srtype, srtype), ('simEcalDigis', part.lower() + 'SrFlags'))
    flags = Counter(f.value() for f in srf)
    full = set(f.id().rawId() for f in srf if (f.value() & 3) == 3)
    unit_of = (lambda raw: ROOT.EBDetId(raw).tower().rawId()) if part == 'EB' else (lambda raw: ROOT.EEDetId(raw).sc().rawId())
    w = set()
    infull = 0
    for i in range(written.size()):
        raw = getattr(ROOT, dtype)(written[i]).id().rawId()
        w.add(raw)
        infull += unit_of(raw) in full
    amps = {}
    for i in range(held.size()):
        df = getattr(ROOT, dtype)(held[i])
        amps[df.id().rawId()] = ecal_amp(df)
    print('  %s: SR flags of the %d %s (value: n) %s; read in full: %d' % (part, nunit, unit, sorted(flags.items()), len(full)))
    print('    frames held by the front-ends %d, written %d: %d in the %d %s read in full, %d passed the zero suppression elsewhere' % (
        held.size(), written.size(), infull, len(full), unit, written.size() - infull))
    for thr in (15., 30.):
        n = sum(1 for a in amps.values() if a >= thr)
        nw = sum(1 for k, a in amps.items() if a >= thr and k in w)
        print('    frames with an amplitude >= %.0f ADC (max - pedestal): %d, of them written %d' % (thr, n, nw))
    # the crystals in which the signal deposited energy in time (its PCaloHits; the pileup hits are not in the file)
    edep = {}
    for h in get(ev, 'std::vector<PCaloHit>', ('g4SimHits', hitlabel)):
        if 0 <= h.time() < 100:
            edep[h.id()] = edep.get(h.id(), 0.) + h.energy()
    print('    crystals with an in-time deposit of the signal: %d (%.2f GeV), of them written: %d; written frames with no deposit of the signal: %d' % (
        len(edep), sum(edep.values()), sum(1 for k in edep if k in w), sum(1 for k in w if k not in edep)))
    for thr in (0.1, 0.5, 1.0):
        sel = [k for k, v in edep.items() if v > thr]
        print('    signal deposit > %.1f GeV: %d crystals, %d of them written (%d in a full-readout unit)' % (
            thr, len(sel), sum(1 for k in sel if k in w), sum(1 for k in sel if k in w and unit_of(k) in full)))
    if part == 'EE':
        rows = []
        for k, v in edep.items():
            if v > 1.0:
                e = ROOT.EEDetId(k)
                r = math.hypot(e.ix() - 50.5, e.iy() - 50.5) * 2.862
                eta = -math.log(math.tan(math.atan2(r, 317.) / 2)) * e.zside()
                rows.append((abs(eta), v, k in w, amps.get(k, 0.)))
        for flag in (True, False):
            sel = [x for x in rows if x[2] == flag]
            if sel:
                print('    EE crystals with a signal deposit > 1 GeV %s: %d, |eta| %.2f-%.2f (approx.), deposits %.2f-%.2f GeV, amplitude %.0f-%.0f ADC' % (
                    'written' if flag else 'NOT written', len(sel), min(x[0] for x in sel), max(x[0] for x in sel),
                    min(x[1] for x in sel), max(x[1] for x in sel), min(x[3] for x in sel), max(x[3] for x in sel)))

# ---------------------------------------------------------------- 3. preshower
print('\n-- 3. The preshower zero suppression (simEcalPreshowerDigis)')
esh = get(evd, 'ESDigiCollection', ('simEcalUnsuppressedDigis', ''))
esw = get(ev, 'ESDigiCollection', ('simEcalPreshowerDigis', ''))
print('  ES strips: 137216; frames held (strips with a hit, and noise-only frames where the noise passes 3 sigma): %d; written: %d' % (
    esh.size() if esh else -1, esw.size() if esw else -1))

# ---------------------------------------------------------------- 4. HCAL
print('\n-- 4. The HCAL zero suppression (simHcalDigis)')
n = {}
for lab in ('simHcalUnsuppressedDigis', 'simHcalDigis'):
    q11 = get(ev, 'HcalDataFrameContainer<QIE11DataFrame>', (lab, 'HBHEQIE11DigiCollection'))
    q10 = get(ev, 'HcalDataFrameContainer<QIE10DataFrame>', (lab, 'HFQIE10DigiCollection'))
    ho = get(ev, 'edm::SortedCollection<HODataFrame,edm::StrictWeakOrdering<HODataFrame> >', lab)
    n[lab] = (q11.size(), q10.size(), ho.size() if ho is not None else -1)
u, z = n['simHcalUnsuppressedDigis'], n['simHcalDigis']
print('  HCAL held -> written: HBHE(QIE11) %d -> %d, HF(QIE10) %d -> %d, HO %d -> %d' % (u[0], z[0], u[1], z[1], u[2], z[2]))

# ---------------------------------------------------------------- 5. summary
print('\n-- 5. What the readout sends (the tracker as the digitiser of chapter 11 made it: the pixels suppressed in the readout')
print('      chip, the strips by the digitiser with the algorithm of the front-end driver)')
pix = get(ev, 'edm::DetSetVector<PixelDigi>', ('simSiPixelDigis', ''))
strip = get(ev, 'edm::DetSetVector<SiStripDigi>', ('simSiStripDigis', 'ZeroSuppressed'))
npix = sum(ds.size() for ds in pix) if pix is not None else -1
nstrip = sum(ds.size() for ds in strip) if strip is not None else -1
eb = get(ev, 'EBDigiCollection', ('simEcalDigis', 'ebDigis'))
ee = get(ev, 'EEDigiCollection', ('simEcalDigis', 'eeDigis'))
print('  pixels: %d digis (suppressed before the accept)' % npix)
print('  strips: %d digis (zero suppression of the FED, applied by the digitiser)' % nstrip)
print('  ECAL: EB %d of 61200, EE %d of 14648 frames; ES %d of %d held' % (eb.size(), ee.size(), esw.size(), esh.size()))
print('  HCAL: HBHE %d of %d, HF %d of %d, HO %d of %d frames' % (z[0], u[0], z[1], u[1], z[2], u[2]))
