#!/usr/bin/env python3
# readout_13_FED.py: chapter 13, the readout after the Level-1 accept, read with FWLite from the DIGI2RAW file of the
# chapter, which holds the frames the front-ends held (the unsuppressed ECAL and HCAL frames, kept from chapter 11) next
# to the frames the readout writes. No cmsRun: it only reads what run_13_FED.sh wrote, the configuration of the job (its
# global tag) and, with conddb, the EcalSRSettings payload of that global tag (the weights and thresholds of the ECAL
# zero suppression).
#   python3 readout_13_FED.py <test/13_FED/out> <test/13_FED/step5_RAW_13_FED_cfg.py>  > out/readout_13_FED.txt
# Sections:
#   1. the accept: the FinalOR of the global trigger and the paths of the job (readout_step: the filter l1tAccept,
#      then the readout; digi2raw_step: the packers)
#   2. the ECAL selective readout (simEcalDigis): the trigger-tower flags of the primitives of chapter 12 and the
#      selective-readout flags they give, the towers read in full and why; the frames written of those held, in the
#      units read in full and by the zero suppression; the zero suppression replayed (the FIR filter of the DCC, the
#      algorithm of EcalSelectiveReadoutSuppressor::accept, on every frame held): the threshold it implies and the energy
#      of the frames written and dropped; the crystals in which the signal deposited energy (its PCaloHits, the only
#      ones in the file), written or not
#   3. the preshower zero suppression (simEcalPreshowerDigis): the strips held and written, the deposits of the signal
#   4. the HCAL zero suppression (simHcalDigis): the frames held (simHcalUnsuppressedDigis) and the frames written
#   5. the muon chambers and the tracker: the digis that go to the packers unchanged
#   6. what the readout sends: frames held by the front-ends, frames read out, per subdetector
# Lines starting with '## ' repeat the numbers in key=value form for ledger_13_FED.py.
import math, os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from collections import Counter
import ROOT
ROOT.gROOT.SetBatch(True)
ROOT.gSystem.Load('libFWCoreFWLite')
ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle

out, cfg = sys.argv[1], sys.argv[2]
rawfile = os.path.join(out, 'step5_RAW_13_FED.root')

# the parameters of the selective readout as the job had them: with configFromCondDB = True (the python of the release)
# they are the EcalSRSettings payload of the global tag of the job, read here with conddb (list, then dump)
sys.argv = [cfg]
ns = {}
exec(compile(open(cfg).read(), cfg, 'exec'), ns)
gtag = ns['process'].GlobalTag.globaltag.value()
srtag = None
for l in subprocess.run(['conddb', 'list', gtag], capture_output=True, text=True).stdout.splitlines():
    w = l.split()
    if len(w) >= 3 and w[0] == 'EcalSRSettingsRcd' and w[1] == '-':     # the unlabelled one (also: 'fullReadout', for premixing)
        srtag = w[2]
tmp = tempfile.mkdtemp(prefix='readout_13_FED_')
with open(os.path.join(tmp, 'sr.xml'), 'w') as f:
    subprocess.run(['conddb', 'dump', srtag], stdout=f, stderr=subprocess.DEVNULL, check=True, cwd=tmp)
root = ET.parse(os.path.join(tmp, 'sr.xml')).getroot()[0]
def payload(name):
    el = root.find(name + '-')
    items = [x for x in el.iter('item') if len(x) == 0]
    return [float(x.text) for x in items] if items else [float(el.text)]
weights = payload('dccNormalizedWeights')
first_sample = int(payload('ecalDccZs1stSample')[0])
adc2gev = {'EB': payload('ebDccAdcToGeV')[0], 'EE': payload('eeDccAdcToGeV')[0]}
zs_low = dict(zip(('EB', 'EE'), payload('srpLowInterestChannelZS')))
symetric = int(payload('symetricZS')[0])
fir = [int(round(w * 1024)) for w in weights]      # EcalSelectiveReadoutSuppressor::getFIRWeigths: 11+1 signed bits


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


def dcc_fir(df):
    """the zero-suppression filter of the DCC (EcalSelectiveReadoutSuppressor::accept): the weighted sum of the samples
    firstFIRSample..firstFIRSample+5 in integer arithmetic, the 8 lowest bits discarded: in units of 1/4 ADC count.
    Returns (acc, gain12 saturated)"""
    acc, sat = 0, False
    for i, w in enumerate(fir):
        s = df.sample(first_sample - 1 + i)
        if s.gainId() != 1:
            sat = True
        acc += s.adc() * w
    acc = ((acc + (1 << 30)) >> 8) - (1 << (30 - 8))
    return acc, sat


ev = first_event(rawfile)
print('== readout_13_FED: %s' % os.path.basename(rawfile))
print('the zero suppression of the DCC: global tag %s, payload %s (conddb dump): weights %s on the samples %d-%d (x1024: %s),'
      ' %.4f GeV per ADC count in EB, %.4f in EE; low-interest thresholds EB %.4f GeV, EE %.4f GeV; symmetric %d' % (
    gtag, srtag, ['%.4f' % x for x in weights], first_sample, first_sample + len(weights) - 1, fir, adc2gev['EB'], adc2gev['EE'],
    zs_low['EB'], zs_low['EE'], symetric))
print('## srsettings tag=%s eb_thr_gev=%.4f ee_thr_gev=%.4f eb_adc2gev=%.4f ee_adc2gev=%.4f' % (srtag, zs_low['EB'], zs_low['EE'], adc2gev['EB'], adc2gev['EE']))

# ---------------------------------------------------------------- 1. the accept
print('\n-- 1. The accept')
gt = get(ev, 'BXVector<GlobalAlgBlk>', 'simGtStage2Digis')
if gt is not None and gt.size(0) > 0:
    blk = gt.at(0, 0)
    nfired = sum(1 for i in range(512) if blk.getAlgoDecisionFinal(i))
    print('  global trigger, bunch crossing 0: FinalOR=%d (algorithms with a final decision: %d)' % (blk.getFinalOR(), nfired))
    print('## accept finalOR=%d fired=%d' % (blk.getFinalOR(), nfired))
tr = get(ev, 'edm::TriggerResults', ('TriggerResults', '', 'DIGI2RAW'))
if tr is not None:
    names = ev.object().triggerNames(tr)
    for i in range(tr.size()):
        print('  path %-24s %s' % (names.triggerName(i), 'accepted' if tr.accept(i) else 'rejected'))

# ---------------------------------------------------------------- 2. ECAL selective readout
print('\n-- 2. The ECAL selective readout (simEcalDigis), steered by the trigger-tower flags of the primitives of chapter 12')
tps = get(ev, 'edm::SortedCollection<EcalTriggerPrimitiveDigi,edm::StrictWeakOrdering<EcalTriggerPrimitiveDigi> >', 'simEcalTriggerPrimitiveDigis')
ttflag, tpet = {}, {}
for tp in tps:
    k = (tp.id().ieta(), tp.id().iphi())
    ttflag[k] = tp.ttFlag()
    tpet[k] = tp.compressedEt() * 0.5
for part in ('EB', 'EE'):
    sel = [k for k in ttflag if (abs(k[0]) <= 17) == (part == 'EB')]
    c = Counter(ttflag[k] for k in sel)
    print('  trigger-tower flags of the %s primitives (%d towers): low(0)=%d mid(1)=%d high(3)=%d other=%d' % (
        part, len(sel), c[0], c[1], c[3], sum(v for f, v in c.items() if f not in (0, 1, 3))))
    print('## ttflags %s low=%d mid=%d high=%d' % (part, c[0], c[1], c[3]))


def eb_index(ieta):
    return ieta + 17 if ieta < 0 else ieta + 16          # 0..33, -1 and +1 next to each other


for part, ctype, dtype, hitlabel, srtype, nunit, unit in (
        ('EB', 'EBDigiCollection', 'EBDataFrame', 'EcalHitsEB', 'EBSrFlag', 2448, 'trigger towers'),
        ('EE', 'EEDigiCollection', 'EEDataFrame', 'EcalHitsEE', 'EESrFlag', 624, 'supercrystals')):
    held = get(ev, ctype, ('simEcalUnsuppressedDigis', ''))
    written = get(ev, ctype, ('simEcalDigis', part.lower() + 'Digis'))
    srf = get(ev, 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >' % (srtype, srtype), ('simEcalDigis', part.lower() + 'SrFlags'))
    flags = Counter(f.value() for f in srf)
    flag_of = {f.id().rawId(): f.value() for f in srf}
    full = set(k for k, v in flag_of.items() if (v & 3) == 3)
    unit_of = (lambda raw: ROOT.EBDetId(raw).tower().rawId()) if part == 'EB' else (lambda raw: ROOT.EEDetId(raw).sc().rawId())
    print('\n  %s: selective-readout flags of the %d %s (value: n; 0 suppress, 1 zero suppression, 3 read in full) %s; read in full: %d' % (
        part, nunit, unit, sorted(flags.items()), len(full)))
    if part == 'EB':
        high = [k for k in ttflag if abs(k[0]) <= 17 and ttflag[k] == 3]
        why = Counter()
        for f in srf:
            if (f.value() & 3) != 3:
                continue
            k = (f.id().ieta(), f.id().iphi())
            if ttflag.get(k) == 3:
                reason = 'high itself'
            elif ttflag.get(k) == 1:
                reason = 'mid itself'
            elif any(abs(eb_index(k[0]) - eb_index(h[0])) <= 1 and min((k[1] - h[1]) % 72, (h[1] - k[1]) % 72) <= 1 for h in high):
                reason = 'next to a high one'
            else:
                reason = 'other'
            why[reason] += 1
            print('    EB tower read in full: ieta=%d iphi=%d ecalTP=%.1f GeV ttFlag=%d (%s)' % (k[0], k[1], tpet.get(k, 0.), ttflag.get(k, -1), reason))
        print('    EB towers read in full: %d = %s' % (len(full), ', '.join('%s %d' % kv for kv in sorted(why.items()))))
        print('## srfull EB towers=%d %s' % (len(full), ' '.join('%s=%d' % (r.replace(' ', '_'), n) for r, n in sorted(why.items()))))
    else:
        print('## srfull EE supercrystals=%d' % len(full))
    w = set()
    infull = 0
    for i in range(written.size()):
        raw = getattr(ROOT, dtype)(written[i]).id().rawId()
        w.add(raw)
        infull += unit_of(raw) in full
    amps, accs = {}, {}
    nsat = 0
    for i in range(held.size()):
        df = getattr(ROOT, dtype)(held[i])
        raw = df.id().rawId()
        amps[raw] = ecal_amp(df)
        accs[raw] = dcc_fir(df)
    # the zero suppression replayed: a frame of a unit not read in full is written if its filter output reaches the
    # threshold of the payload (in 1/4 ADC counts, EcalSelectiveReadoutSuppressor::internalThreshold) or if a sample left
    # gain 12. In the endcaps the DCC finds the readout unit of a crystal through the electronics mapping, in which the
    # crystals of a partial supercrystal at the edge of the endcap are read through the channel of a neighbouring one;
    # EEDetId::sc() (used here, FWLite has no electronics mapping) does not know that, so a frame written with an output
    # below the threshold is one of a unit read in full that sc() put elsewhere
    thr_q = int(round(zs_low[part] / (adc2gev[part] / 4.)))
    outside = [k for k in accs if unit_of(k) not in full]
    below_w = [k for k in outside if k in w and accs[k][0] < thr_q and not accs[k][1]]
    above_d = [k for k in outside if k not in w and (accs[k][0] >= thr_q or accs[k][1])]
    sat_w = sum(1 for k in outside if k in w and accs[k][1])
    infull_all = infull + len(below_w)
    zs = written.size() - infull_all
    print('    frames held by the front-ends %d, written %d: %d in the %d %s read in full, %d passed the zero suppression elsewhere' % (
        held.size(), written.size(), infull_all, len(full), unit, zs))
    print('## frames %s held=%d written=%d infull=%d zs=%d' % (part, held.size(), written.size(), infull_all, zs))
    zs_w = [accs[k][0] for k in outside if k in w and k not in below_w and not accs[k][1]]
    zs_d = [accs[k][0] for k in outside if k not in w]
    print('    the zero suppression replayed (the filter of the DCC on every frame held): threshold %.4f GeV = %d/4 = %.2f ADC counts;'
          ' frames written by it: output %d to %d; frames dropped: output %d to %d; dropped at or above the threshold: %d (%s);'
          ' written because a sample left gain 12: %d' % (zs_low[part], thr_q, thr_q / 4., min(zs_w), max(zs_w), min(zs_d), max(zs_d),
                                                         len(above_d), 'the replay agrees with the DCC' if not above_d else 'DISAGREES', sat_w))
    if below_w:
        print('    written with an output below the threshold: %d frames, all of units read in full through the electronics mapping'
              ' (partial supercrystals; EEDetId::sc() gives another supercrystal)' % len(below_w))
    print('## zs %s threshold_quarter=%d threshold_adc=%.2f threshold_gev=%.4f dropped_above=%d below_written=%d' % (
        part, thr_q, thr_q / 4., zs_low[part], len(above_d), len(below_w)))
    # the energy the filter sees (E = output/4 x GeV per count): in time, the pedestal removed, the out-of-time pileup
    # subtracted (the weights sum to about zero: a pulse of an early crossing gives a negative output)
    def esum(keys, sign=0):
        v = [accs[k][0] / 4. * adc2gev[part] for k in keys]
        return sum(x for x in v if (sign == 0 or (sign > 0 and x > 0) or (sign < 0 and x < 0)))
    keys_w = [k for k in accs if k in w]
    keys_d = [k for k in accs if k not in w]
    print('    energy seen by the DCC filter, GeV: held %.1f (positive %.1f, negative %.1f); written %.1f (positive %.1f, negative %.1f); '
          'dropped %.1f (positive %.1f, negative %.1f)' % (esum(accs), esum(accs, 1), esum(accs, -1), esum(keys_w), esum(keys_w, 1), esum(keys_w, -1),
                                                           esum(keys_d), esum(keys_d, 1), esum(keys_d, -1)))
    print('## efir %s held=%.2f held_pos=%.2f held_neg=%.2f written=%.2f written_pos=%.2f written_neg=%.2f dropped=%.2f dropped_pos=%.2f dropped_neg=%.2f' % (
        part, esum(accs), esum(accs, 1), esum(accs, -1), esum(keys_w), esum(keys_w, 1), esum(keys_w, -1), esum(keys_d), esum(keys_d, 1), esum(keys_d, -1)))
    big = [k for k in keys_d if accs[k][0] / 4. * adc2gev[part] > 0.2]
    print('    dropped frames with more than 0.2 GeV in the filter: %d, %.1f GeV' % (len(big), sum(accs[k][0] / 4. * adc2gev[part] for k in big)))
    for thr in (15., 30.):
        n = sum(1 for a in amps.values() if a >= thr)
        nw = sum(1 for k, a in amps.items() if a >= thr and k in w)
        print('    frames with an amplitude >= %.0f ADC (max - pedestal): %d, of them written %d' % (thr, n, nw))
    # the crystals in which the signal deposited energy in time (its PCaloHits; the pileup hits are not in the file)
    edep = {}
    for h in get(ev, 'std::vector<PCaloHit>', ('g4SimHits', hitlabel)):
        if 0 <= h.time() < 100:
            edep[h.id()] = edep.get(h.id(), 0.) + h.energy()
    ew = sum(v for k, v in edep.items() if k in w)
    print('    crystals with an in-time deposit of the signal: %d (%.2f GeV), of them written: %d (%.2f GeV); written frames with no deposit of the signal: %d' % (
        len(edep), sum(edep.values()), sum(1 for k in edep if k in w), ew, sum(1 for k in w if k not in edep)))
    print('## signal %s crystals=%d deposit=%.3f written=%d written_deposit=%.3f nosignal_written=%d' % (
        part, len(edep), sum(edep.values()), sum(1 for k in edep if k in w), ew, sum(1 for k in w if k not in edep)))
    for thr in (0.1, 0.5, 1.0):
        sel = [k for k, v in edep.items() if v > thr]
        print('    signal deposit > %.1f GeV: %d crystals (%.2f GeV), %d of them written (%.2f GeV; %d in a full-readout unit)' % (
            thr, len(sel), sum(edep[k] for k in sel), sum(1 for k in sel if k in w), sum(edep[k] for k in sel if k in w),
            sum(1 for k in sel if k in w and unit_of(k) in full)))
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
                print('    EE crystals with a signal deposit > 1 GeV %s: %d, |eta| %.2f-%.2f (approx.), deposits %.2f-%.2f GeV (sum %.2f), amplitude %.0f-%.0f ADC' % (
                    'written' if flag else 'NOT written', len(sel), min(x[0] for x in sel), max(x[0] for x in sel),
                    min(x[1] for x in sel), max(x[1] for x in sel), sum(x[1] for x in sel), min(x[3] for x in sel), max(x[3] for x in sel)))

# ---------------------------------------------------------------- 3. preshower
print('\n-- 3. The preshower zero suppression (simEcalPreshowerDigis)')
esh = get(ev, 'ESDigiCollection', ('simEcalUnsuppressedDigis', ''))
esw = get(ev, 'ESDigiCollection', ('simEcalPreshowerDigis', ''))
print('  ES strips: 137216; frames held (strips with a hit, and noise-only frames where the noise passes 3 sigma): %d; written: %d' % (
    esh.size() if esh else -1, esw.size() if esw else -1))
print('## frames ES held=%d written=%d' % (esh.size(), esw.size()))
wes = set(ROOT.ESDataFrame(esw[i]).id().rawId() for i in range(esw.size()))
edes = {}
for h in get(ev, 'std::vector<PCaloHit>', ('g4SimHits', 'EcalHitsES')):
    if 0 <= h.time() < 100:
        edes[h.id()] = edes.get(h.id(), 0.) + h.energy()
print('  strips with an in-time deposit of the signal: %d (%.2f MeV), of them written: %d (%.2f MeV)' % (
    len(edes), 1e3 * sum(edes.values()), sum(1 for k in edes if k in wes), 1e3 * sum(v for k, v in edes.items() if k in wes)))
print('## signal ES strips=%d deposit_mev=%.3f written=%d written_deposit_mev=%.3f' % (
    len(edes), 1e3 * sum(edes.values()), sum(1 for k in edes if k in wes), 1e3 * sum(v for k, v in edes.items() if k in wes)))

# ---------------------------------------------------------------- 4. HCAL
print('\n-- 4. The HCAL zero suppression (simHcalDigis)')
n = {}
for lab in ('simHcalUnsuppressedDigis', 'simHcalDigis'):
    q11 = get(ev, 'HcalDataFrameContainer<QIE11DataFrame>', (lab, 'HBHEQIE11DigiCollection'))
    q10 = get(ev, 'HcalDataFrameContainer<QIE10DataFrame>', (lab, 'HFQIE10DigiCollection'))
    ho = get(ev, 'edm::SortedCollection<HODataFrame,edm::StrictWeakOrdering<HODataFrame> >', lab)
    nhb = nhe = 0
    for i in range(q11.size()):
        if ROOT.HcalDetId(ROOT.QIE11DataFrame(q11[i]).id()).subdet() == 1:
            nhb += 1
        else:
            nhe += 1
    n[lab] = (q11.size(), q10.size(), ho.size() if ho is not None else -1, nhb, nhe)
u, z = n['simHcalUnsuppressedDigis'], n['simHcalDigis']
print('  HCAL held -> written: HBHE(QIE11) %d -> %d (HB %d -> %d, HE %d -> %d), HF(QIE10) %d -> %d, HO %d -> %d' % (
    u[0], z[0], u[3], z[3], u[4], z[4], u[1], z[1], u[2], z[2]))
print('## frames HB held=%d written=%d' % (u[3], z[3]))
print('## frames HE held=%d written=%d' % (u[4], z[4]))
print('## frames HF held=%d written=%d' % (u[1], z[1]))
print('## frames HO held=%d written=%d' % (u[2], z[2]))

# ---------------------------------------------------------------- 5. muons and tracker
print('\n-- 5. The digis that reach the packers as the digitisers of chapter 11 made them')
ROOT.gInterpreter.Declare('''
template <class C> int jitjetCountMuonDigis(const C& c) {
  int n = 0;
  for (auto it = c.begin(); it != c.end(); ++it) { auto r = (*it).second; n += r.second - r.first; }
  return n;
}''')
pix = get(ev, 'edm::DetSetVector<PixelDigi>', ('simSiPixelDigis', ''))
strip = get(ev, 'edm::DetSetVector<SiStripDigi>', ('simSiStripDigis', 'ZeroSuppressed'))
npix = sum(ds.size() for ds in pix) if pix is not None else -1
nstrip = sum(ds.size() for ds in strip) if strip is not None else -1
print('  pixels: %d digis (suppressed by the readout chip before the accept)' % npix)
print('  strips: %d digis (the zero suppression of the FED, applied by the digitiser of chapter 11)' % nstrip)
print('## digis pixel held=%d written=%d' % (npix, npix))
print('## digis strip held=%d written=%d' % (nstrip, nstrip))
mu = {}
for name, typ, label in (('CSC strip', 'MuonDigiCollection<CSCDetId,CSCStripDigi>', ('simMuonCSCDigis', 'MuonCSCStripDigi')),
                         ('CSC wire', 'MuonDigiCollection<CSCDetId,CSCWireDigi>', ('simMuonCSCDigis', 'MuonCSCWireDigi')),
                         ('CSC comparator', 'MuonDigiCollection<CSCDetId,CSCComparatorDigi>', ('simMuonCSCDigis', 'MuonCSCComparatorDigi')),
                         ('DT', 'MuonDigiCollection<DTLayerId,DTDigi>', ('simMuonDTDigis', '')),
                         ('RPC', 'MuonDigiCollection<RPCDetId,RPCDigi>', ('simMuonRPCDigis', '')),
                         ('GEM', 'MuonDigiCollection<GEMDetId,GEMDigi>', ('simMuonGEMDigis', ''))):
    c = get(ev, typ, label)
    mu[name] = ROOT.jitjetCountMuonDigis(c) if c is not None else -1
    print('  %-15s %6d digis (%s:%s)' % (name, mu[name], label[0], label[1]))
    print('## digis %s held=%d' % (name.replace(' ', '_'), mu[name]))

# ---------------------------------------------------------------- 6. summary
print('\n-- 6. What the readout sends (frames held by the front-ends -> frames read out)')
eb = get(ev, 'EBDigiCollection', ('simEcalDigis', 'ebDigis'))
ee = get(ev, 'EEDigiCollection', ('simEcalDigis', 'eeDigis'))
ebh = get(ev, 'EBDigiCollection', ('simEcalUnsuppressedDigis', ''))
eeh = get(ev, 'EEDigiCollection', ('simEcalUnsuppressedDigis', ''))
print('  pixels: %d digis (suppressed before the accept)' % npix)
print('  strips: %d digis (zero suppression of the FED, applied by the digitiser)' % nstrip)
print('  ECAL: EB %d of %d, EE %d of %d frames; ES %d of %d held' % (eb.size(), ebh.size(), ee.size(), eeh.size(), esw.size(), esh.size()))
print('  HCAL: HBHE %d of %d, HF %d of %d, HO %d of %d frames' % (z[0], u[0], z[1], u[1], z[2], u[2]))
print('  muons: %s' % ', '.join('%s %d' % kv for kv in mu.items()))
# the muon digis counted as the DigiAnalyzer counts them (chapter 11): wires, strips, DT, RPC, GEM; the CSC comparator
# digis (the half-strip hits of the trigger) are listed above but not added
nmu = sum(v for k, v in mu.items() if v > 0 and k != 'CSC comparator')
held_all = npix + nstrip + ebh.size() + eeh.size() + esh.size() + u[0] + u[1] + u[2] + nmu
sent_all = npix + nstrip + eb.size() + ee.size() + esw.size() + z[0] + z[1] + z[2] + nmu
print('  all: %d digis and frames held, %d read out (the muon digis, %d without the comparator digis, as they reach the packers)' % (held_all, sent_all, nmu))
print('## all held=%d written=%d' % (held_all, sent_all))
