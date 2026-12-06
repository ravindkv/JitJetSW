#!/usr/bin/env python3
# rawData_13_FED.py: chapter 13, the raw event, read with FWLite from the two files of run_13_FED.sh:
#   step5_RAW_13_FED.root   the DIGI2RAW job: the raw event (FEDRawDataCollection rawDataCollector, one block of bytes per
#                           FED) next to the digis that were packed
#   unpack_13_FED.root      the RAW2DIGI job on it: the digis the unpackers of the release make from the bytes
#   python3 rawData_13_FED.py <test/13_FED/out> [<the config of the DIGI2RAW job>]  > out/raw_13_FED.txt
# Sections:
#   1. the raw event by subsystem: the FEDs that have data, their bytes, the share of the event (the FED numbers of
#      DataFormats/FEDRawData/interface/FEDNumbering.h, the grouping of plugins/HLTPathAnalyzer.cc)
#   2. the largest FEDs
#   3. the bytes per digi of every subsystem
#   4. the round trip: the digis packed against the digis unpacked, collection by collection (identical, only packed,
#      only unpacked); for the muon chambers digi by digi, against the rule of each packer (which CSC chambers it
#      reads, which crossings of GEM and RPC it keeps)
#   5. the Level-1 record: the decision of the global trigger packed and unpacked
# Lines starting with '## ' repeat the numbers in key=value form for ledger_13_FED.py.
import os, re, sys
from collections import Counter, defaultdict
import ROOT
ROOT.gROOT.SetBatch(True)
ROOT.gSystem.Load('libFWCoreFWLite')
ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle

out = sys.argv[1]
# the configuration of the DIGI2RAW job (the parameters of the packers): the second argument, or the one next to out/
cfgpath = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(out.rstrip('/'))), 'step5_RAW_13_FED_cfg.py')
rawfile = os.path.join(out, 'step5_RAW_13_FED.root')
unpfile = os.path.join(out, 'unpack_13_FED.root')

# the FED numbers, read from the header of the release
hdr = None
for base in (os.environ.get('CMSSW_BASE', ''), os.environ.get('CMSSW_RELEASE_BASE', '')):
    p = os.path.join(base, 'src/DataFormats/FEDRawData/interface/FEDNumbering.h')
    if base and os.path.exists(p):
        hdr = p
        break
F = {k: int(v) for k, v in re.findall(r'\b((?:MIN|MAX)\w+)\s*=\s*(\d+)', open(hdr).read())}


def subsystem(fed):
    def inr(a, b):
        return F[a] <= fed <= F[b]
    if inr('MINSiPixeluTCAFEDID', 'MAXSiPixeluTCAFEDID') or inr('MINSiPixelFEDID', 'MAXSiPixelFEDID'):
        return 'pixel'
    if inr('MINSiStripFEDID', 'MAXSiStripFEDID'):
        return 'strip'
    if inr('MINECALFEDID', 'MAXECALFEDID'):
        return 'ECAL'
    if inr('MINPreShowerFEDID', 'MAXPreShowerFEDID'):
        return 'preshower'
    if inr('MINHCALuTCAFEDID', 'MAXHCALuTCAFEDID') or inr('MINHCALFEDID', 'MAXHCALFEDID'):
        return 'HCAL'
    if inr('MINCSCFEDID', 'MAXCSCFEDID') or inr('MINCSCDDUFEDID', 'MAXCSCDDUFEDID'):
        return 'CSC'
    if inr('MINDTFEDID', 'MAXDTFEDID') or inr('MINDTUROSFEDID', 'MAXDTUROSFEDID'):
        return 'DT'
    if inr('MINRPCFEDID', 'MAXRPCFEDID'):
        return 'RPC'
    if F['MINGEMFEDID'] <= fed <= F['MINGEMFEDID'] + 11:
        return 'GEM'
    if inr('MINTriggerUpgradeFEDID', 'MAXTriggerUpgradeFEDID') or inr('MINRCTFEDID', 'MAXRCTFEDID') or inr('MINCalTrigUp', 'MAXCalTrigUp'):
        return 'Level-1 trigger'
    if inr('MINTotemT2FEDID', 'MAXTotemRPTimingVerticalFEDID') or inr('MINCTPPSPixelsFEDID', 'MAXCTPPSPixelsFEDID'):
        return 'PPS'
    if inr('MINTCDSuTCAFEDID', 'MAXTCDSuTCAFEDID'):
        return 'TCDS'
    return 'other'


def first_event(path):
    for ev in Events(path):
        return ev


def get(ev, typ, label):
    h = Handle(typ)
    ev.getByLabel(label, h)
    return h.product() if h.isValid() else None


ev = first_event(rawfile)
eu = first_event(unpfile)
print('== rawData_13_FED: %s, %s (FED numbers: %s)' % (os.path.basename(rawfile), os.path.basename(unpfile), hdr))

# ---------------------------------------------------------------- 1. the raw event by subsystem
raw = get(ev, 'FEDRawDataCollection', 'rawDataCollector')
sizes = {}
for fed in range(F['MAXFEDID'] + 1):
    n = raw.FEDData(fed).size()
    if n:
        sizes[fed] = n
total = sum(sizes.values())
by = defaultdict(lambda: [0, 0, 10**9, -1])
for fed, n in sizes.items():
    s = by[subsystem(fed)]
    s[0] += 1; s[1] += n; s[2] = min(s[2], fed); s[3] = max(s[3], fed)
print('\n-- 1. The raw event: %d FEDs with data, %d bytes = %.1f kB (1 kB = 1024 bytes)' % (len(sizes), total, total / 1024.))
print('%-18s %6s %12s %10s %7s   %s' % ('subsystem', 'FEDs', 'bytes', 'kB', 'share', 'FED numbers'))
for name, s in sorted(by.items(), key=lambda kv: -kv[1][1]):
    print('%-18s %6d %12d %10.1f %6.1f%%   %d-%d' % (name, s[0], s[1], s[1] / 1024., 100. * s[1] / total, s[2], s[3]))
    print('## raw %s feds=%d bytes=%d' % (name.replace(' ', '_'), s[0], s[1]))
print('## raw all feds=%d bytes=%d' % (len(sizes), total))
smallest = sorted(sizes.items(), key=lambda kv: kv[1])[:3]
print('the smallest blocks: %s bytes (a header and a trailer of 8 bytes each and little else)' % ', '.join('FED %d (%s) %d' % (f, subsystem(f), n) for f, n in smallest))

# ---------------------------------------------------------------- 2. the largest FEDs
print('\n-- 2. The ten largest FEDs')
for fed, n in sorted(sizes.items(), key=lambda kv: -kv[1])[:10]:
    print('  FED %4d  %-16s %7d bytes' % (fed, subsystem(fed), n))

# ---------------------------------------------------------------- 4 first (3 needs its counts): the round trip
ROOT.gInterpreter.Declare('''
#include <map>
template <class C> std::map<unsigned int, int> jitjetMuonDigisPerChamber(const C& c) {
  std::map<unsigned int, int> m;
  for (auto it = c.begin(); it != c.end(); ++it) { auto r = (*it).second; m[(*it).first.rawId()] += r.second - r.first; }
  return m;
}''')


def detsets(coll, key):
    s = Counter()
    if coll is None:
        return None
    for ds in coll:
        for d in ds:
            s[(ds.detId(),) + key(d)] += 1
    return s


def frames(coll, dtype, key):
    if coll is None:
        return None
    s = Counter()
    for i in range(coll.size()):
        df = getattr(ROOT, dtype)(coll[i])
        i_d = df.id()
        s[(i_d.rawId() if hasattr(i_d, 'rawId') else int(i_d),) + key(df)] += 1
    return s


def sorted_coll(coll, key):
    if coll is None:
        return None
    s = Counter()
    for x in coll:
        s[(x.id().rawId(),) + key(x)] += 1
    return s


def compare(name, a, b):
    """a: packed, b: unpacked (Counters of keys)"""
    if a is None or b is None:
        print('  %-26s not compared (%s missing)' % (name, 'packed' if a is None else 'unpacked'))
        return
    na, nb = sum(a.values()), sum(b.values())
    same = sum((a & b).values())
    print('  %-26s packed %7d  unpacked %7d  identical %7d  only packed %6d  only unpacked %6d  %s' % (
        name, na, nb, same, na - same, nb - same, 'LOSSLESS' if na == nb == same else 'DIFFERENT'))
    print('## roundtrip %s packed=%d unpacked=%d identical=%d' % (name.replace(' ', '_'), na, nb, same))
    return na, nb, same


print('\n-- 4. The round trip: the digis that were packed against the digis that the unpackers of the release make from the bytes')
print('      (identical = same channel and same content: samples, ADC, TDC, time)')
rt = {}
rt['pixel'] = compare('pixel digis', detsets(get(ev, 'edm::DetSetVector<PixelDigi>', ('simSiPixelDigis', '')), lambda d: (d.row(), d.column(), d.adc())),
                      detsets(get(eu, 'edm::DetSetVector<PixelDigi>', ('siPixelDigis', '')), lambda d: (d.row(), d.column(), d.adc())))
rt['strip'] = compare('strip digis', detsets(get(ev, 'edm::DetSetVector<SiStripDigi>', ('simSiStripDigis', 'ZeroSuppressed')), lambda d: (d.strip(), d.adc())),
                      detsets(get(eu, 'edm::DetSetVector<SiStripDigi>', ('siStripDigis', 'ZeroSuppressed')), lambda d: (d.strip(), d.adc())))
ecalkey = lambda df: tuple(df.sample(j).raw() for j in range(df.size()))
rt['EB'] = compare('ECAL barrel frames', frames(get(ev, 'EBDigiCollection', ('simEcalDigis', 'ebDigis')), 'EBDataFrame', ecalkey),
                   frames(get(eu, 'EBDigiCollection', ('ecalDigis', 'ebDigis')), 'EBDataFrame', ecalkey))
rt['EE'] = compare('ECAL endcap frames', frames(get(ev, 'EEDigiCollection', ('simEcalDigis', 'eeDigis')), 'EEDataFrame', ecalkey),
                   frames(get(eu, 'EEDigiCollection', ('ecalDigis', 'eeDigis')), 'EEDataFrame', ecalkey))
eskey = lambda df: tuple(df.sample(j).adc() for j in range(df.size()))
rt['ES'] = compare('preshower frames', frames(get(ev, 'ESDigiCollection', ('simEcalPreshowerDigis', '')), 'ESDataFrame', eskey),
                   frames(get(eu, 'ESDigiCollection', ('ecalPreshowerDigis', '')), 'ESDataFrame', eskey))
tpkey = lambda tp: (tp.compressedEt(), tp.fineGrain(), tp.ttFlag())
rt['ECAL TP'] = compare('ECAL trigger primitives', sorted_coll(get(ev, 'edm::SortedCollection<EcalTriggerPrimitiveDigi,edm::StrictWeakOrdering<EcalTriggerPrimitiveDigi> >', 'simEcalTriggerPrimitiveDigis'), tpkey),
                        sorted_coll(get(eu, 'edm::SortedCollection<EcalTriggerPrimitiveDigi,edm::StrictWeakOrdering<EcalTriggerPrimitiveDigi> >', ('ecalDigis', 'EcalTriggerPrimitives')), tpkey))
srkey = lambda f: (f.value(),)
rt['EB SR'] = compare('ECAL barrel SR flags', sorted_coll(get(ev, 'edm::SortedCollection<EBSrFlag,edm::StrictWeakOrdering<EBSrFlag> >', ('simEcalDigis', 'ebSrFlags')), srkey),
                      sorted_coll(get(eu, 'edm::SortedCollection<EBSrFlag,edm::StrictWeakOrdering<EBSrFlag> >', ('ecalDigis', '')), srkey))
q11key = lambda df: tuple((df[j].adc(), df[j].tdc()) for j in range(df.samples()))
q10key = lambda df: tuple((df[j].adc(), df[j].le_tdc()) for j in range(df.samples()))
rt['HBHE'] = compare('HCAL HB+HE frames (QIE11)', frames(get(ev, 'HcalDataFrameContainer<QIE11DataFrame>', ('simHcalDigis', 'HBHEQIE11DigiCollection')), 'QIE11DataFrame', q11key),
                     frames(get(eu, 'HcalDataFrameContainer<QIE11DataFrame>', ('hcalDigis', '')), 'QIE11DataFrame', q11key))
rt['HF'] = compare('HCAL HF frames (QIE10)', frames(get(ev, 'HcalDataFrameContainer<QIE10DataFrame>', ('simHcalDigis', 'HFQIE10DigiCollection')), 'QIE10DataFrame', q10key),
                   frames(get(eu, 'HcalDataFrameContainer<QIE10DataFrame>', ('hcalDigis', '')), 'QIE10DataFrame', q10key))
hokey = lambda df: tuple(df.sample(j).adc() for j in range(df.size()))
rt['HO'] = compare('HCAL HO frames', sorted_coll(get(ev, 'edm::SortedCollection<HODataFrame,edm::StrictWeakOrdering<HODataFrame> >', 'simHcalDigis'), hokey),
                   sorted_coll(get(eu, 'edm::SortedCollection<HODataFrame,edm::StrictWeakOrdering<HODataFrame> >', 'hcalDigis'), hokey))

# the muon chambers, digi by digi. Three of the four muon packers write only part of what the front-ends hold, by design:
#   CSC  (cscpacker, CSCDigiToRaw): a chamber is read out only if its trigger board saw something: the strips of a chamber
#        with a CLCT pre-trigger within preTriggerWindowMin..Max of the central crossing (usePreTriggers), the wires of a
#        chamber with an ALCT within alctWindowMin..Max, the comparators of a chamber with a CLCT within clctWindowMin..Max
#        (src/CSCDigiToRawAccept.cc; packEverything=False). The strip boards of a read chamber send all their strips: the
#        strips without a digi come back with zero samples.
#   GEM  (gemPacker, GEMDigiToRawModule, simulatePulseStretching): the digis of crossings minBunch..maxBunch are written in
#        the triggered crossing (bx 0), the others are not written.
#   RPC  the Run-3 'unpacker' of the simulation, muonRPCDigis = RPCDigiMerger, does not read the bytes: it takes the
#        simulated digis and keeps those inside the windows of the trigger links that carry the RPC data in Run 3
#        (TwinMux in the barrel, CPPF and OMTF in the endcaps; plugins/RPCDigiMerger.cc). The legacy packer rpcpacker
#        still writes its FEDs.
#   DT   (dtpacker, DTuROSDigiToRaw): all digis.
ROOT.gInterpreter.Declare('''
#include <sstream>
#include <set>
template <class C> std::vector<std::string> jitjetCscStrips(const C& c) {
  std::vector<std::string> v;
  for (auto it = c.begin(); it != c.end(); ++it) for (auto d = (*it).second.first; d != (*it).second.second; ++d) {
    std::ostringstream o; o << (*it).first.rawId() << " " << d->getStrip() << " ";
    for (int a : d->getADCCounts()) o << a << ",";
    v.push_back(o.str()); }
  return v; }
template <class C> std::vector<std::string> jitjetCscWires(const C& c) {
  std::vector<std::string> v;
  for (auto it = c.begin(); it != c.end(); ++it) for (auto d = (*it).second.first; d != (*it).second.second; ++d) {
    std::ostringstream o; o << (*it).first.rawId() << " " << d->getWireGroup() << " " << d->getTimeBin(); v.push_back(o.str()); }
  return v; }
template <class C> std::vector<std::string> jitjetCscComparators(const C& c) {
  std::vector<std::string> v;
  for (auto it = c.begin(); it != c.end(); ++it) for (auto d = (*it).second.first; d != (*it).second.second; ++d) {
    std::ostringstream o; o << (*it).first.rawId() << " " << d->getStrip() << " " << d->getComparator() << " " << d->getTimeBin(); v.push_back(o.str()); }
  return v; }
template <class C> std::vector<std::string> jitjetDtDigis(const C& c) {
  std::vector<std::string> v;
  for (auto it = c.begin(); it != c.end(); ++it) for (auto d = (*it).second.first; d != (*it).second.second; ++d) {
    std::ostringstream o; o << (*it).first.rawId() << " " << d->wire() << " " << d->countsTDC(); v.push_back(o.str()); }
  return v; }
template <class C> std::vector<std::string> jitjetStripBx(const C& c) {
  std::vector<std::string> v;
  for (auto it = c.begin(); it != c.end(); ++it) for (auto d = (*it).second.first; d != (*it).second.second; ++d) {
    std::ostringstream o; o << (*it).first.rawId() << " " << d->strip() << " " << d->bx(); v.push_back(o.str()); }
  return v; }
// the chambers whose trigger object (CLCT pre-trigger, ALCT, CLCT) lies within bxMin..bxMax of the central crossing
template <class C> std::vector<unsigned int> jitjetCscTriggered(const C& c, int bxMin, int bxMax, int central) {
  std::set<unsigned int> s;
  for (auto it = c.begin(); it != c.end(); ++it) for (auto d = (*it).second.first; d != (*it).second.second; ++d) {
    int bx = d->getBX() - central;
    if (bx >= bxMin && bx <= bxMax) s.insert((*it).first.rawId()); }
  return std::vector<unsigned int>(s.begin(), s.end()); }
''')
CSC_CENTRAL = {'ALCT': 3, 'CLCT': 7}   # CSCConstants::ALCT_CENTRAL_BX, CLCT_CENTRAL_BX (DataFormats/CSCDigi/interface/CSCConstants.h)
pk = {}
try:
    import FWCore.ParameterSet.Config as cms  # noqa: F401  (the packer parameters, from the config of the DIGI2RAW job)
    ns = {}
    exec(open(cfgpath).read(), ns)
    for m in ('cscpacker', 'gemPacker', 'muonRPCDigis'):
        if hasattr(ns['process'], m):
            mod = getattr(ns['process'], m)
            pk[m] = {k: getattr(mod, k).value() for k in mod.parameterNames_() if hasattr(getattr(mod, k), 'value')}
except Exception as e:  # the defaults of CMSSW_15_0_5
    print('  (packer parameters from the defaults: %s)' % e)
csc = pk.get('cscpacker', {})
gem = pk.get('gemPacker', {})
win = {'pre': (csc.get('preTriggerWindowMin', -3), csc.get('preTriggerWindowMax', 1)), 'alct': (csc.get('alctWindowMin', -3), csc.get('alctWindowMax', 3)),
       'clct': (csc.get('clctWindowMin', -3), csc.get('clctWindowMax', 3)), 'gem': (gem.get('minBunch', -3), gem.get('maxBunch', 4))}


def cscchamber(raw):
    """the chamber of a CSC layer id, ME1/1a (ring 4) folded onto ME1/1 (ring 1), as CSCDigiToRawAccept::chamberID"""
    d = ROOT.CSCDetId(int(raw)).chamberId()
    return ROOT.CSCDetId(d.endcap(), d.station(), 1, d.chamber(), 0).rawId() if d.ring() == 4 else d.rawId()


def fold11(x, comparator):
    w = x.split()
    d = ROOT.CSCDetId(int(w[0]))
    if d.ring() != 4:
        return x
    w[0] = str(ROOT.CSCDetId(d.endcap(), d.station(), 1, d.chamber(), d.layer()).rawId())
    if comparator:
        w[1] = str(int(w[1]) + 64)
    return ' '.join(w)


def chname(raw):
    d = ROOT.CSCDetId(int(raw))
    return 'ME%s%d/%d/%d' % ('+' if d.endcap() == 1 else '-', d.station(), d.ring(), d.chamber())


def keys(strings):
    return [x.decode() if isinstance(x, bytes) else str(x) for x in strings]


def mu_line(name, held, unp, expect, rule, extra_note=None):
    """held, unp: lists of 'rawId fields'; expect: the held digis the rule says are written (the same form as unp)"""
    ch, cu, ce = Counter(held), Counter(unp), Counter(expect)
    same = sum((ce & cu).values())
    extra = list((cu - ce).elements())
    if len(expect) > same:
        print('      missing: %s' % list((ce - cu).elements())[:6])
    print('  %-15s held %5d, written by the rule %5d (%s), unpacked %5d: identical %5d, missing %4d, unpacked but not held %4d' % (
        name, len(held), len(expect), rule, len(unp), same, len(expect) - same, len(extra)))
    if extra_note and extra:
        print('      %s' % extra_note(extra))
    print('## roundtrip %s packed=%d written=%d unpacked=%d identical=%d missing=%d extra=%d' % (
        name.replace(' ', '_'), len(held), len(expect), len(unp), same, len(expect) - same, len(extra)))
    return len(held), len(expect), len(unp), same


print('\n  the muon chambers, digi by digi (held = the digis of the front-ends, chapter 11; written = the digis the rule of the packer')
print('  keeps; identical = same channel and same content):')
mu = {}
T = lambda typ, lab: get(ev, typ, ('simCscTriggerPrimitiveDigis', lab))
pre = T('MuonDigiCollection<CSCDetId,CSCCLCTPreTriggerDigi>', '')
alct = T('MuonDigiCollection<CSCDetId,CSCALCTDigi>', '')
clct = T('MuonDigiCollection<CSCDetId,CSCCLCTDigi>', '')
S = 'MuonDigiCollection<CSCDetId,CSCStripDigi>'
W = 'MuonDigiCollection<CSCDetId,CSCWireDigi>'
K = 'MuonDigiCollection<CSCDetId,CSCComparatorDigi>'
cs = [get(ev, S, ('simMuonCSCDigis', 'MuonCSCStripDigi')), get(eu, S, ('muonCSCDigis', 'MuonCSCStripDigi'))]
if None not in cs and None not in (pre, alct, clct):
    trig = {'pre': set(ROOT.jitjetCscTriggered(pre, win['pre'][0], win['pre'][1], CSC_CENTRAL['CLCT'])),
            'alct': set(ROOT.jitjetCscTriggered(alct, win['alct'][0], win['alct'][1], CSC_CENTRAL['ALCT'])),
            'clct': set(ROOT.jitjetCscTriggered(clct, win['clct'][0], win['clct'][1], CSC_CENTRAL['CLCT']))}
    for name, typ, fn, which in (('CSC strip', S, ROOT.jitjetCscStrips, 'pre'), ('CSC wire', W, ROOT.jitjetCscWires, 'alct'),
                                 ('CSC comparator', K, ROOT.jitjetCscComparators, 'clct')):
        lab = 'MuonCSC%sDigi' % name.split()[1].capitalize()
        held = keys(fn(get(ev, typ, ('simMuonCSCDigis', lab))))
        unp = keys(fn(get(eu, typ, ('muonCSCDigis', lab))))
        expect = [x for x in held if cscchamber(x.split()[0]) in trig[which]]
        if name != 'CSC strip':
            # the unpacker gives the wires and comparators of ME1/1a (ring 4) under ME1/1 (ring 1), the comparators with the
            # strip numbering of the whole chamber (ME1/1a after the 64 strips of ME1/1b): fold the held digis the same way
            expect = [fold11(x, name == 'CSC comparator') for x in expect]
            held = [fold11(x, name == 'CSC comparator') for x in held]
        chheld = set(cscchamber(x.split()[0]) for x in held)
        chread = set(cscchamber(x.split()[0]) for x in unp)
        what = {'pre': 'a CLCT pre-trigger in bx %+d..%+d' % win['pre'], 'alct': 'an ALCT in bx %+d..%+d' % win['alct'],
                'clct': 'a CLCT in bx %+d..%+d' % win['clct']}[which]
        print('  %s: digis in %d chambers; %d chambers with %s; %d chambers in the raw event%s' % (
            name, len(chheld), len(trig[which] & chheld), what, len(chread),
            '' if chread <= trig[which] else ' (%d without a trigger object!)' % len(chread - trig[which])))
        if name == 'CSC strip':
            note = lambda ex: '%d of them with all samples zero: the other strips of the boards read out' % sum(
                1 for x in ex if set(x.split()[2].strip(',').split(',')) == {'0'})
        else:
            note = lambda ex: 'e.g. %s' % ex[:4]
        mu[name] = mu_line(name, held, unp, expect, 'chambers with ' + what, note)
        if name == 'CSC comparator':
            tb = lambda l: '%d..%d' % (min(int(x.split()[3]) for x in l), max(int(x.split()[3]) for x in l)) if l else '-'
            print('      time bins of the comparators written by the rule: %s, unpacked: %s (the unpacker reads a comparator from three'
                  ' consecutive time bins and stops two bins before the end of the readout window: src/CSCComparatorData.cc)' % (tb(expect), tb(unp)))
        print('## csc %s chambers_held=%d chambers_triggered=%d chambers_read=%d' % (
            name.split()[1], len(chheld), len(trig[which] & chheld), len(chread)))
        if name == 'CSC strip':
            left = Counter(chname(cscchamber(x.split()[0])) for x in held if cscchamber(x.split()[0]) not in trig[which])
            print('      chambers held but not read (strip digis): %s' % ', '.join('%s: %d' % kv for kv in sorted(left.items(), key=lambda kv: -kv[1])[:12]))
            print('      chambers read: %s' % ', '.join(sorted(chname(c) for c in chread)))
else:
    print('  CSC: not compared (the digis or the trigger primitives of chapter 12 are missing)')

D = 'MuonDigiCollection<DTLayerId,DTDigi>'
da, db = get(ev, D, ('simMuonDTDigis', '')), get(eu, D, ('muonDTDigis', ''))
if da is not None and db is not None:
    held = keys(ROOT.jitjetDtDigis(da))
    mu['DT'] = mu_line('DT', held, keys(ROOT.jitjetDtDigis(db)), held, 'all digis; content: wire, TDC counts')

R_ = 'MuonDigiCollection<RPCDetId,RPCDigi>'
ra, rb = get(ev, R_, ('simMuonRPCDigis', '')), get(eu, R_, ('muonRPCDigis', ''))
if ra is not None and rb is not None:
    rp = pk.get('muonRPCDigis', {})
    tw = (rp.get('bxMinTwinMux', -2), rp.get('bxMaxTwinMux', 2))
    om = (rp.get('bxMinOMTF', -3), rp.get('bxMaxOMTF', 4))
    cp = (rp.get('bxMinCPPF', -2), rp.get('bxMaxCPPF', 2))

    def rpc_kept(x):
        raw, strip, bx = x.split()
        d, bx = ROOT.RPCDetId(int(raw)), int(bx)
        if d.region() == 0:
            return tw[0] <= bx <= tw[1]
        ok = d.ring() == 3 and d.station() in (1, 2) and om[0] <= bx <= om[1]
        ok |= (d.ring() == 2 or (d.ring() == 3 and d.station() in (3, 4))) and cp[0] <= bx <= cp[1]
        return ok
    held = keys(ROOT.jitjetStripBx(ra))
    print('  RPC: muonRPCDigis is %s: in the simulation it takes simMuonRPCDigis, not the bytes (windows: TwinMux bx %+d..%+d,'
          ' OMTF %+d..%+d, CPPF %+d..%+d)' % (pk.get('muonRPCDigis', {}) and 'RPCDigiMerger' or 'RPCDigiMerger', tw[0], tw[1], om[0], om[1], cp[0], cp[1]))
    mu['RPC'] = mu_line('RPC', held, keys(ROOT.jitjetStripBx(rb)), [x for x in held if rpc_kept(x)], 'in the windows of the trigger links',
                        lambda ex: 'e.g. %s' % ex[:4])
    print('      held: %s' % ', '.join('bx %+d' % int(x.split()[2]) for x in held))

G = 'MuonDigiCollection<GEMDetId,GEMDigi>'
ga, gb = get(ev, G, ('simMuonGEMDigis', '')), get(eu, G, ('muonGEMDigis', ''))
if ga is not None and gb is not None:
    held = keys(ROOT.jitjetStripBx(ga))
    # the packer writes the digis of bx minBunch..maxBunch in the triggered crossing: one hit per strip
    expect = sorted(set('%s %s 0' % tuple(x.split()[:2]) for x in held if win['gem'][0] <= int(x.split()[2]) <= win['gem'][1]))
    print('  GEM: held digis by bx: %s; written: bx %+d..%+d, moved to bx 0 (one per strip)' % (
        ', '.join('%+d: %d' % kv for kv in sorted(Counter(int(x.split()[2]) for x in held).items())), win['gem'][0], win['gem'][1]))
    mu['GEM'] = mu_line('GEM', held, keys(ROOT.jitjetStripBx(gb)), expect, 'bx %+d..%+d, at bx 0' % win['gem'], lambda ex: 'e.g. %s' % ex[:4])

# ---------------------------------------------------------------- 5. the Level-1 record
print('\n-- 5. The Level-1 record: the global trigger packed (simGtStage2Digis) and unpacked (gtStage2Digis)')
for lab, e in (('simGtStage2Digis', ev), ('gtStage2Digis', eu)):
    gt = get(e, 'BXVector<GlobalAlgBlk>', lab)
    if gt is None or gt.size(0) == 0:
        print('  %-18s not in the file' % lab)
        continue
    blk = gt.at(0, 0)
    bits = [i for i in range(512) if blk.getAlgoDecisionFinal(i)]
    print('  %-18s FinalOR=%d, %d algorithms fired (final), bits %s...' % (lab, blk.getFinalOR(), len(bits), bits[:12]))
    print('## gt %s finalOR=%d fired=%d' % (lab, blk.getFinalOR(), len(bits)))

# ---------------------------------------------------------------- 3. bytes per digi
print('\n-- 3. Bytes per digi: the bytes of a subsystem divided by the digis (frames) it packed')
per = (('pixel', rt.get('pixel'), 'pixel digis'), ('strip', rt.get('strip'), 'strip digis'),
       ('ECAL', tuple(map(sum, zip(rt['EB'], rt['EE']))) if rt.get('EB') and rt.get('EE') else None, 'EB + EE frames (10 samples)'),
       ('preshower', rt.get('ES'), 'strips (3 samples)'),
       ('HCAL', tuple(map(sum, zip(*[rt[k] for k in ('HBHE', 'HF', 'HO') if rt.get(k)]))) if rt.get('HBHE') else None, 'frames'),
       ('CSC', (sum(mu[k][1] for k in mu if k.startswith('CSC')),) if any(k.startswith('CSC') for k in mu) else None,
        'strip + wire + comparator digis written'),
       ('GEM', (mu['GEM'][1],) if 'GEM' in mu else None, 'digis written'))
for name, r, what in per:
    if r is None or name not in by:
        continue
    print('  %-10s %9d bytes / %7d %s = %.1f bytes each' % (name, by[name][1], r[0], what, by[name][1] / max(r[0], 1)))
