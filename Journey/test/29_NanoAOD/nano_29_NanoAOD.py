"""nano_29_NanoAOD.py: what NanoAOD keeps of the event (chapter 29).

    python3 nano_29_NanoAOD.py <NANO> <NANOFULL> <MINIAOD24> <NANO cfg> <ledger> <vectors> > nano_29_NanoAOD.txt

Reads the flat NANO file with PyROOT (the tree Events, one entry), the same file written at full precision by
fullPrecision_29_NanoAOD_cfg.py, and the MiniAOD of chapter 24 with FWLite:
  1  the tables: the branches of Events grouped by table (the prefix before '_'; nX is the size of table X), their
     kind (collection, single row, trigger bits), the number of variables and rows, the bytes of the numbers of our
     event (rows x variables x size of the type, before compression) and the compressed bytes of the file
  2  the precision: for every float branch the precision of the configuration (the 'precision' of the variable in its
     table producer: the bits of the mantissa kept, -1 = all 23), the bits used by the stored values (23 minus the
     trailing zeros of the mantissa) and the relative change against the full-precision file
  3  our event: the jets (Jet: slimmedJetsPuppi above 15 GeV), the MET, the trigger bits and objects, the generator
     particles and jets, the pileup, the leptons; each compared with the MiniAOD object it comes from
Writes the ledger (MiniAOD -> NanoAOD, collection by collection: count and scalar sum of pT) and the vectors for
nanoPages_29_NanoAOD.py.
"""
import collections
import math
import struct
import sys

import ROOT
ROOT.gROOT.SetBatch(True)
from DataFormats.FWLite import Events, Handle  # noqa: E402

NANO, NANOFULL, MINI, CFG, LEDGER, VEC = sys.argv[1:7]
vec = open(VEC, 'w')
SIZES = {'Float_t': 4, 'Int_t': 4, 'UInt_t': 4, 'Bool_t': 1, 'UChar_t': 1, 'Char_t': 1, 'Short_t': 2, 'UShort_t': 2,
         'Long64_t': 8, 'ULong64_t': 8, 'Double_t': 8}


def dphi(a, b):
    d = a - b
    while d > math.pi:
        d -= 2 * math.pi
    while d < -math.pi:
        d += 2 * math.pi
    return d


def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, dphi(p1, p2))


def bits_used(x):
    """The bits of the 23-bit mantissa of the float x that are used: 23 minus its trailing zeros."""
    if x == 0 or math.isnan(x) or math.isinf(x):
        return 0
    m = struct.unpack('<I', struct.pack('<f', x))[0] & 0x7FFFFF
    if m == 0:
        return 0
    tz = 0
    while m & 1 == 0:
        m >>= 1
        tz += 1
    return 23 - tz


def leaf_values(tree, name):
    br = tree.GetBranch(name)
    leaf = br.GetLeaf(name)
    n = leaf.GetLen()
    return leaf.GetTypeName(), [leaf.GetValue(i) for i in range(n)]


fn = ROOT.TFile.Open(NANO)
tn = fn.Get('Events')
tn.GetEntry(0)
ff = ROOT.TFile.Open(NANOFULL)
tf = ff.Get('Events')
tf.GetEntry(0)
if (tn.run, tn.luminosityBlock, tn.event) != (1, 1, 1):
    sys.exit('the NANO file does not hold the event 1:1:1')

# ---------------------------------------------------------------------------------------------- the configuration
_scope = {}
exec(open(CFG).read(), _scope)
process = _scope['process']
import FWCore.ParameterSet.Config as cms  # noqa: E402
in_path = set()    # the modules the schedule runs: those of its paths and of the tasks attached to it
for path in process.schedule_():
    in_path |= set(path.moduleNames())
for t in process.schedule_()._tasks:
    in_path |= set(t.moduleNames())
PREC = {}    # branch -> precision (int or expression) from the configuration, of the producers that run
PROD = {}    # table name -> producers that run
for name, mod in sorted(process.producers_().items()):
    tab = getattr(mod, 'name', None)
    if tab is None or not hasattr(tab, 'value') or name not in in_path:
        continue
    PROD.setdefault(tab.value(), []).append(name)
    for psname in ('variables', 'externalVariables'):
        ps = getattr(mod, psname, None)
        if not isinstance(ps, cms.PSet):
            continue
        for v in ps.parameterNames_():
            p = getattr(ps, v)
            if isinstance(p, cms.PSet) and hasattr(p, 'precision'):
                PREC['%s_%s' % (tab.value(), v)] = p.precision.value()

# ---------------------------------------------------------------------------------------------- 1. the tables
print('== nano_29_NanoAOD: the NANO file of the event %d:%d:%d (%s)' % (tn.run, tn.luminosityBlock, tn.event, NANO))
print()
print('-- 1. The tables of the file')
branches = [b.GetName() for b in tn.GetListOfBranches()]
counters = {b[1:] for b in branches if b.startswith('n') and b[1:] in {x.split('_')[0] for x in branches}}
TABLES = collections.OrderedDict()
for b in branches:
    if b in ('run', 'luminosityBlock', 'event', 'bunchCrossing', 'orbitNumber', 'genWeight'):
        tab = 'event header'
    elif b.startswith('n') and b[1:] in counters:
        tab = b[1:]
    else:
        tab = b.split('_')[0]
    T = TABLES.setdefault(tab, dict(branches=[], bytes=0, zip=0, tot=0, rows=None))
    T['branches'].append(b)
    br = tn.GetBranch(b)
    typ, vals = leaf_values(tn, b)
    T['bytes'] += SIZES.get(typ, 4) * len(vals)
    T['zip'] += br.GetZipBytes('*')
    T['tot'] += br.GetTotBytes('*')
    if tab in counters:
        T['rows'] = int(getattr(tn, 'n' + tab))
TRIG = ('HLT', 'L1', 'Flag', 'DST', 'Dataset')
nb = len(branches)
payload = sum(T['bytes'] for T in TABLES.values())
zipb = sum(T['zip'] for T in TABLES.values())
print('   tree Events: %d branches in %d tables; the file %.3f MB (%s)' % (nb, len(TABLES), fn.GetSize() / 1e6, NANO))
print('   the numbers of our event: %d bytes before compression; the branches of Events take %.1f kB compressed'
      ' (%.0f B per branch: the fixed cost of a branch, which a file of many events shares)' %
      (payload, zipb / 1e3, zipb / nb))
kinds = collections.Counter()
for tab, T in TABLES.items():
    kind = 'trigger bits' if tab in TRIG else 'collection' if tab in counters else 'one row'
    T['kind'] = kind
    kinds[kind] += 1
print('   tables by kind: %s' % ', '.join('%s %d' % kv for kv in kinds.most_common()))
for k in ('trigger bits', 'collection', 'one row'):
    n = sum(len(T['branches']) for T in TABLES.values() if T['kind'] == k)
    b = sum(T['bytes'] for T in TABLES.values() if T['kind'] == k)
    print('     %-13s %4d branches, %6d bytes of our event' % (k, n, b))
print('   %-22s %-13s %5s %5s %8s %9s   %s' % ('table', 'kind', 'vars', 'rows', 'bytes', 'zip [B]', 'producers'))
for tab, T in sorted(TABLES.items(), key=lambda x: -x[1]['bytes']):
    nv = len(T['branches']) - (1 if T['kind'] == 'collection' else 0)
    prods = ', '.join(PROD.get(tab, []))[:70]
    print('   %-22s %-13s %5d %5s %8d %9d   %s' % (tab, T['kind'], nv, T['rows'] if T['rows'] is not None else '-',
                                                T['bytes'], T['zip'], prods))
    vec.write('S %s %s %d %s %d %d\n' % (tab.replace(' ', '~'), T['kind'].replace(' ', '~'), nv,
                                         T['rows'] if T['rows'] is not None else -1, T['bytes'], T['zip']))
nprod = sum(1 for n in process.producers_() if 'Table' in n or 'table' in n)
print('   table producers in the configuration: %d (in the schedule: %d)' %
      (nprod, sum(1 for n in process.producers_() if ('Table' in n or 'table' in n) and n in in_path)))
print('   JetCHS (jetsAK4_CHS_cff.py): %s' % ('in the file' if 'JetCHS' in TABLES else 'not in the file'))
print()

# ---------------------------------------------------------------------------------------------- 2. the precision
print('-- 2. The precision of the floats')
groups = collections.OrderedDict()
rows = []
for b in branches:
    leaf = tn.GetBranch(b).GetLeaf(b)
    if leaf.GetTypeName() != 'Float_t':
        continue
    _, dv = leaf_values(tn, b)
    _, fv = leaf_values(tf, b)
    if len(dv) != len(fv):
        print('   %s: %d values in the default file, %d in the full one' % (b, len(dv), len(fv)))
        continue
    p = PREC.get(b, None)
    key = 'code' if p is None else str(p)
    used = max([bits_used(x) for x in dv] or [0])
    usedf = max([bits_used(x) for x in fv] or [0])
    rel = [abs(d - f) / abs(f) for d, f in zip(dv, fv) if f != 0]
    mrel = max(rel) if rel else 0.
    G = groups.setdefault(key, dict(n=0, vals=0, used=0, rel=0., worst=''))
    G['n'] += 1
    G['vals'] += len(dv)
    G['used'] = max(G['used'], used)
    if mrel > G['rel']:
        G['rel'], G['worst'] = mrel, b
    rows.append((b, key, len(dv), used, usedf, mrel))
    if dv:
        vec.write('P %s %s %d %d %d %.6e\n' % (b, key.replace(' ', '~'), len(dv), used, usedf, mrel))
print('   %d float branches; by the precision of the configuration ("code": not in a variables PSet, set in the C++'
      ' of the producer or full):' % len(rows))
print('   %-10s %8s %7s %10s %12s %12s   %s' % ('precision', 'branches', 'values', 'bits used', 'max |rel|',
                                              '2^-(p+1)', 'worst branch'))


def pkey(k):
    try:
        return (0, int(k))
    except ValueError:
        return (1, k)


for k in sorted(groups, key=pkey):
    G = groups[k]
    try:
        half = '%.2e' % 2 ** -(int(k) + 1) if int(k) > 0 else '-'
    except ValueError:
        half = '-'
    print('   %-10s %8d %7d %10d %12.2e %12s   %s' % (k[:10], G['n'], G['vals'], G['used'], G['rel'], half, G['worst']))
code_rounded = [r for r in rows if r[1] == 'code' and r[2] > 0 and r[3] < 23 and r[4] < 23 and r[3] == r[4]]
print('   "code" branches whose values use fewer than 23 bits in both files: %d (%s)' %
      (len(code_rounded), ', '.join('%s %d' % (r[0], r[3]) for r in code_rounded[:12])))
print('   the jets (Jet), default -> full precision:')
for v in ('pt', 'eta', 'phi', 'mass', 'rawFactor', 'btagUParTAK4B', 'UParTAK4RegPtRawCorr', 'PNetRegPtRawCorr',
          'chHEF', 'neEmEF', 'area'):
    b = 'Jet_' + v
    _, dv = leaf_values(tn, b)
    _, fv = leaf_values(tf, b)
    print('     %-26s prec %-4s %s' % (b, PREC.get(b, 'code'), '  '.join('%.6g -> %.6g' % (d, f) for d, f in zip(dv, fv))))
print()

# ---------------------------------------------------------------------------------------------- 3. our event
mini = None
for e in Events(MINI):
    a = e.eventAuxiliary()
    if (a.run(), a.luminosityBlock(), a.event()) == (1, 1, 1):
        mini = e
        break
if mini is None:
    sys.exit('event 1:1:1 not in ' + MINI)


def get(type_, label):
    h = Handle(type_)
    mini.getByLabel(label, h)
    return h.product() if h.isValid() else None


def one(tree, b):
    """A single value: through the leaf, which also reads the uint8 branches as numbers."""
    return tree.GetBranch(b).GetLeaf(b).GetValue(0)


def col(tree, tab, *vars_):
    n = int(getattr(tree, 'n' + tab))
    return [{v: getattr(tree, '%s_%s' % (tab, v))[i] for v in vars_} for i in range(n)]


print('-- 3. Our event in NanoAOD')
jets = col(tn, 'Jet', 'pt', 'eta', 'phi', 'mass', 'rawFactor', 'hadronFlavour', 'btagUParTAK4B', 'btagPNetB',
           'UParTAK4RegPtRawCorr', 'PNetRegPtRawCorr', 'genJetIdx', 'nConstituents', 'puIdDisc')
jetsf = col(tf, 'Jet', 'pt', 'eta', 'phi')
mj = get('std::vector<pat::Jet>', 'slimmedJetsPuppi')
print('   Jet: %d jets (slimmedJetsPuppi: %d; the selection pt > 15 of jetPuppiTable)' % (len(jets), mj.size()))
used = set()
for i, j in enumerate(jets):
    k = min(range(mj.size()), key=lambda k: dr(j['eta'], j['phi'], mj[k].eta(), mj[k].phi()) if k not in used else 99)
    used.add(k)
    m = mj[k]
    raw = m.correctedP4('Uncorrected').pt()
    print('   %d pt %8.4f (full %8.4f; slimmedJetsPuppi[%d] %8.4f) eta %7.4f phi %7.4f mass %6.3f rawFactor %.4f '
          '(1 - raw/pt = %.4f) hadronFlavour %d UParTB %.4f PNetB %.4f UParTReg %.4f PNetReg %.4f genJetIdx %d nConst %d'
          % (i, j['pt'], jetsf[i]['pt'], k, m.pt(), j['eta'], j['phi'], j['mass'], j['rawFactor'], 1 - raw / m.pt(),
             j['hadronFlavour'], j['btagUParTAK4B'], j['btagPNetB'], j['UParTAK4RegPtRawCorr'], j['PNetRegPtRawCorr'],
             j['genJetIdx'], j['nConstituents']))
    vec.write('J %.4f %.4f %.4f %d %d\n' % (j['pt'], j['eta'], j['phi'], j['hadronFlavour'], k))
for k in range(mj.size()):
    if k not in used:
        m = mj[k]
        print('   dropped: slimmedJetsPuppi[%d] pt %.3f eta %.3f phi %.3f hadronFlavour %d' %
              (k, m.pt(), m.eta(), m.phi(), m.hadronFlavour()))
        vec.write('D %.4f %.4f %.4f %d\n' % (m.pt(), m.eta(), m.phi(), m.hadronFlavour()))
c1 = col(tn, 'CorrT1METJet', 'rawPt', 'eta', 'phi')
print('   CorrT1METJet: %d (the PUPPI jets below 15 GeV kept as raw pT for the Type-1 MET): %s' %
      (len(c1), ', '.join('%.2f at eta %.2f' % (c['rawPt'], c['eta']) for c in c1)))
gj = col(tn, 'GenJet', 'pt', 'eta', 'phi', 'hadronFlavour', 'partonFlavour')
mg = get('std::vector<reco::GenJet>', 'slimmedGenJets')
print('   GenJet: %d of the %d slimmedGenJets (pt from %.2f): %s' % (len(gj), mg.size(), min(g['pt'] for g in gj),
      ', '.join('%.2f (%d)' % (g['pt'], g['hadronFlavour']) for g in gj)))
for g in gj:
    vec.write('G %.4f %.4f %.4f %d\n' % (g['pt'], g['eta'], g['phi'], g['hadronFlavour']))
gp = col(tn, 'GenPart', 'pdgId', 'status', 'pt', 'eta', 'phi', 'mass', 'genPartIdxMother', 'statusFlags')
print('   GenPart: %d of the %d prunedGenParticles:' % (len(gp), get('std::vector<reco::GenParticle>',
                                                                     'prunedGenParticles').size()))
for i, g in enumerate(gp):
    print('     %2d pdgId %7d status %3d pt %9.3f eta %8.3f phi %6.3f mother %3d flags %d' %
          (i, g['pdgId'], g['status'], g['pt'], g['eta'], g['phi'], g['genPartIdxMother'], g['statusFlags']))
for tab in ('PuppiMET', 'RawPuppiMET', 'PFMET', 'RawPFMET', 'GenMET', 'CaloMET', 'TrkMET', 'DeepMETResponseTune',
            'DeepMETResolutionTune', 'FiducialMET'):
    pt = getattr(tn, tab + '_pt')
    phi = getattr(tn, tab + '_phi')
    ptf = getattr(tf, tab + '_pt')
    print('   %-22s pt %8.4f (full %8.4f) phi %7.4f' % (tab, pt, ptf, phi))
    vec.write('M %s %.4f %.4f\n' % (tab, pt, phi))
for lab, what in (('slimmedMETsPuppi', 'PuppiMET'), ('slimmedMETs', 'PFMET')):
    m = get('std::vector<pat::MET>', lab)[0]
    print('   MiniAOD %-18s pt %.4f phi %.4f, uncorrected %.4f; genMET %.4f' %
          (lab, m.pt(), m.phi(), m.uncorPt(), m.genMET().pt() if m.genMET() else -1))
print('   PuppiMET: significance %.3f, sumEt %.2f, unclustered up/down %.2f / %.2f' %
      (tn.PuppiMET_significance, tn.PuppiMET_sumEt, tn.PuppiMET_ptUnclusteredUp, tn.PuppiMET_ptUnclusteredDown))
for pre in ('HLT', 'L1', 'Flag'):
    bs = [b for b in branches if b.startswith(pre + '_')]
    on = [b for b in bs if getattr(tn, b)]
    print('   %s: %d bits, %d true' % (pre, len(bs), len(on)))
    if pre == 'HLT':
        print('     %s' % ' '.join(b[4:] for b in on))
    elif pre == 'L1':
        print('     %s' % ' '.join(b[3:] for b in on))
    else:
        print('     false: %s' % ' '.join(b[5:] for b in bs if not getattr(tn, b)))
to = col(tn, 'TrigObj', 'id', 'pt', 'eta', 'phi', 'filterBits', 'l1pt', 'l2pt')
for o in to:
    jm = min(range(len(jets)), key=lambda i: dr(o['eta'], o['phi'], jets[i]['eta'], jets[i]['phi']))
    print('   TrigObj id %d pt %.2f eta %.3f phi %.3f filterBits %d l1pt %.1f l2pt %.1f; nearest Jet %d at dR %.3f' %
          (o['id'], o['pt'], o['eta'], o['phi'], o['filterBits'], o['l1pt'], o['l2pt'], jm,
           dr(o['eta'], o['phi'], jets[jm]['eta'], jets[jm]['phi'])))
    vec.write('T %d %.4f %.4f %.4f %d\n' % (o['id'], o['pt'], o['eta'], o['phi'], o['filterBits']))
print('   Pileup nPU %d nTrueInt %.1f sumEOOT %d sumLOOT %d; PV npvs %d npvsGood %d z %.4f; OtherPV z %s' %
      (one(tn, 'Pileup_nPU'), one(tn, 'Pileup_nTrueInt'), one(tn, 'Pileup_sumEOOT'), one(tn, 'Pileup_sumLOOT'),
       one(tn, 'PV_npvs'), one(tn, 'PV_npvsGood'), one(tn, 'PV_z'),
       ' '.join('%.3f' % tn.OtherPV_z[i] for i in range(tn.nOtherPV))))
print('   Rho: %s' % ', '.join('%s %.3f' % (b[4:], one(tn, b)) for b in branches if b.startswith('Rho_')))
el = col(tn, 'Electron', 'pt', 'eta', 'phi', 'cutBased', 'pdgId')
for x in el:
    vec.write('E %.4f %.4f %.4f %d\n' % (x['pt'], x['eta'], x['phi'], x['pdgId']))
ta = col(tn, 'Tau', 'pt', 'eta', 'phi', 'decayMode')
print('   Electron: %s; Tau: %s; Muon %d, Photon %d, FatJet %d, PFCand %d, SV %d, LowPtElectron %d, SoftActivityJet %d' %
      (', '.join('%.2f at eta %.3f (cutBased %d)' % (x['pt'], x['eta'], x['cutBased']) for x in el),
       ', '.join('%.2f at eta %.3f (mode %d)' % (x['pt'], x['eta'], x['decayMode']) for x in ta), tn.nMuon,
       tn.nPhoton, tn.nFatJet, tn.nPFCand, tn.nSV, tn.nLowPtElectron, tn.nSoftActivityJet))
print()

# ---------------------------------------------------------------------------------------------- the ledger
L = open(LEDGER, 'w')
L.write('== ledger_29_NanoAOD: MiniAOD -> NanoAOD of the event 1:1:1, collection by collection\n\n')
L.write('-- 1. Energy: the count and the scalar sum of pT [GeV]\n')
L.write('   %-24s %-28s %5s %9s   %-16s %5s %9s %8s\n' % ('', 'MiniAOD', 'n', 'sum pT', 'NanoAOD', 'n', 'sum pT', 'kept'))


def lrow(what, lm, objs, ln, items):
    nm = objs.size() if objs is not None else 0
    sm = sum(o.pt() for o in objs) if objs is not None else 0.
    sn = sum(x['pt'] for x in items)
    L.write('   %-24s %-28s %5d %9.2f   %-16s %5d %9.2f %7.1f%%\n' % (what, lm, nm, sm, ln, len(items), sn,
                                                                     100 * sn / sm if sm > 0 else 0.))


lrow('AK4 PUPPI jets', 'slimmedJetsPuppi', mj, 'Jet', jets)
lrow('AK4 CHS jets', 'slimmedJets', get('std::vector<pat::Jet>', 'slimmedJets'), '-', [])
lrow('AK8 PUPPI jets', 'slimmedJetsAK8', get('std::vector<pat::Jet>', 'slimmedJetsAK8'), 'FatJet',
     col(tn, 'FatJet', 'pt'))
lrow('generator jets', 'slimmedGenJets', mg, 'GenJet', gj)
lrow('generator particles', 'prunedGenParticles', get('std::vector<reco::GenParticle>', 'prunedGenParticles'),
     'GenPart', gp)
lrow('stable generator', 'packedGenParticles', get('std::vector<pat::PackedGenParticle>', 'packedGenParticles'),
     '-', [])
lrow('PF candidates', 'packedPFCandidates', get('std::vector<pat::PackedCandidate>', 'packedPFCandidates'),
     'PFCand', col(tn, 'PFCand', 'pt'))
lrow('electrons', 'slimmedElectrons', get('std::vector<pat::Electron>', 'slimmedElectrons'), 'Electron', el)
lrow('muons', 'slimmedMuons', get('std::vector<pat::Muon>', 'slimmedMuons'), 'Muon', col(tn, 'Muon', 'pt'))
lrow('taus', 'slimmedTaus', get('std::vector<pat::Tau>', 'slimmedTaus'), 'Tau', ta)
lrow('photons', 'slimmedPhotons', get('std::vector<pat::Photon>', 'slimmedPhotons'), 'Photon',
     col(tn, 'Photon', 'pt'))
pv = get('std::vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices')
sv = get('std::vector<reco::VertexCompositePtrCandidate>', 'slimmedSecondaryVertices')
L.write('   %-24s %-28s %5d %9s   %-16s %5d %9s %8s\n' % ('primary vertices', 'offlineSlimmedPrimaryVertices',
                                                         pv.size(), '-', 'PV, OtherPV', 1 + tn.nOtherPV, '-', '-'))
L.write('   %-24s %-28s %5d %9.2f   %-16s %5d %9.2f %8s\n' % ('secondary vertices', 'slimmedSecondaryVertices',
                                                             sv.size(), sum(s.pt() for s in sv), 'SV', tn.nSV,
                                                             sum(tn.SV_pt[i] for i in range(tn.nSV)), ''))
for lab, what in (('slimmedMETsPuppi', 'PuppiMET'), ('slimmedMETs', 'PFMET')):
    m = get('std::vector<pat::MET>', lab)[0]
    L.write('   %-24s %-28s %5d %9.4f   %-16s %5d %9.4f\n' % ('MET (Type-1)', lab, 1, m.pt(), what, 1,
                                                              getattr(tn, what + '_pt')))
L.write('\n-- 2. Found: the numbers of the event\n')
L.write('   %d branches in %d tables; %d bytes of numbers before compression; float branches %d, of them %d rounded'
        ' by the configuration\n' % (nb, len(TABLES), payload, len(rows), sum(1 for r in rows if r[1] != 'code'
                                                                                and r[1] != '-1')))
L.write('## ledger branches=%d tables=%d payload=%d jets=%d\n' % (nb, len(TABLES), payload, len(jets)))
L.close()
print(open(LEDGER).read())
vec.close()
