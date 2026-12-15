#!/usr/bin/env python3
"""mini_28_MiniAOD.py: what MiniAOD keeps of the event (chapter 28).

    python3 mini_28_MiniAOD.py <MINIAOD24> <RECO15> <size_reco> <size_mini> <ledger> <vectors> > mini_28_MiniAOD.txt

Reads, with FWLite, the RECO file of chapter 15 and the MiniAOD of chapter 24, and the output of edmEventSize -v on both:
  1  the event content: the products of each file, split into the standard content of the data tier (the keep/drop
     rules of RECOSIMEventContent and MINIAODSIMEventContent of the release, with the era Run3_2025) and what the book
     keeps in addition; the size per event, by kind of object
  2  the packed PF candidates against the PF candidates: one for one, matched by pdgId and direction; the rounding of
     pT, eta, phi, the energy; the track details and their covariance schema; the PUPPI weights; our b jet
  3  the slimming of jets, generator, vertices, leptons: the thresholds, what is dropped, the truth that survives
Writes the ledger (RECO -> MiniAOD, collection by collection: count and energy) and the vectors for miniPages_28_MiniAOD.py.
"""
import collections
import fnmatch
import math
import sys

import ROOT
ROOT.gROOT.SetBatch(True)
from DataFormats.FWLite import Events, Handle  # noqa: E402
import FWCore.ParameterSet.Config as cms  # noqa: E402
from Configuration.Eras.Era_Run3_2025_cff import Run3_2025  # noqa: E402

MINI, RECO, SIZE_RECO, SIZE_MINI, LEDGER, VEC = sys.argv[1:7]
vec = open(VEC, 'w')


def dphi(a, b):
    d = a - b
    while d > math.pi:
        d -= 2 * math.pi
    while d < -math.pi:
        d += 2 * math.pi
    return d


def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, dphi(p1, p2))


def one(path):
    for e in Events(path):
        a = e.eventAuxiliary()
        if (a.run(), a.luminosityBlock(), a.event()) == (1, 1, 1):
            return e
    sys.exit('event 1:1:1 not in ' + path)


def get(e, type_, label):
    h = Handle(type_)
    e.getByLabel(label, h)
    return h.product() if h.isValid() else None


# =================================================================================== 1. the event content
process = cms.Process('CONTENT', Run3_2025)
process.load('Configuration.EventContent.EventContent_cff')
RULES = {'RECO': list(process.RECOSIMEventContent.outputCommands),
         'MINI': list(process.MINIAODSIMEventContent.outputCommands)}


def kept(branch, rules):
    """The keep/drop rules of an output module applied to a branch type_module_instance_process (last match wins)."""
    fields = branch.split('_')
    if len(fields) != 4:
        return False
    keep = False
    for r in rules:
        what, pattern = r.split(None, 1)
        if what not in ('keep', 'drop'):
            continue
        p = pattern.strip().split('_')
        if len(p) != 4:
            if pattern.strip() == '*':
                keep = what == 'keep'
            continue
        if all(fnmatch.fnmatchcase(f, q) for f, q in zip(fields, p)):
            keep = what == 'keep'
    return keep


KINDS = (('PF candidates', ('PFCandidate', 'PackedCandidate', 'PFBlock')), ('jets', ('Jet',)), ('MET', ('MET',)),
         ('tracks and hits', ('Track', 'SiPixel', 'SiStrip', 'TrackingRecHit', 'Phase2', 'Trajectory', 'DeDx', 'PreId',
                           'ChargedRefCandidate')),
         ('e/gamma', ('Electron', 'Photon', 'SuperCluster', 'Conversion', 'Gsf', 'Egamma')),
         ('calorimeter', ('RecHit', 'CaloTower', 'CaloCluster', 'PFCluster', 'HGCal', 'Digi')),
         ('muons', ('Muon', 'DT', 'CSC', 'RPC', 'GEM')), ('taus', ('Tau',)), ('vertices', ('Vertex', 'BeamSpot')),
         ('generator and simulation', ('Gen', 'PileupSummary', 'LHE', 'HepMC', 'Simulated')),
         ('trigger', ('Trigger', 'L1', 'l1t', 'HLT', 'Scouting', 'BXVector', 'GlobalAlgBlk', 'GlobalExtBlk')))


def kind(branch):
    t, m = branch.split('_')[0], branch.split('_')[1]
    if branch.endswith('_HLT') or m.startswith('hlt') or 'Scouting' in t:
        return 'trigger'
    if t.startswith('Sim') or t.startswith('PSim') or t.startswith('PCalo') or m.startswith('g4Sim') or m.startswith('mix'):
        return 'generator and simulation'
    for k, keys in KINDS:
        if any(x in t for x in keys):
            return k
    return 'other'


def sizes(path, tier):
    rows = []
    for line in open(path):
        v = line.split()
        # edmEventSize prints sizes of 1e6 bytes and more in exponent notation (1.475e+06): read them as floats
        if len(v) == 3 and v[0].endswith('.') and v[1][0].isdigit():
            b = v[0][:-1]
            rows.append(dict(branch=b, raw=float(v[1]), comp=float(v[2]), std=kept(b, RULES[tier]), kind=kind(b)))
    return rows


S = {'RECO': sizes(SIZE_RECO, 'RECO'), 'MINI': sizes(SIZE_MINI, 'MINI')}
print('== mini_28_MiniAOD: what MiniAOD keeps of the event 1:1:1')
print('   RECO %s (chapter 15); MiniAOD %s (chapter 24)' % (RECO.split('/')[-1], MINI.split('/')[-1]))
print()
print('-- 1. The event content (edmEventSize -v; bytes per event, compressed)')
for tier, name in (('RECO', 'RECOSIM'), ('MINI', 'MINIAODSIM')):
    R = S[tier]
    std = [r for r in R if r['std']]
    ext = [r for r in R if not r['std']]
    print('   %s file: %d products, %.1f kB (%.1f kB uncompressed); of them the %s content: %d products, %.1f kB; kept '
          'in addition by the book: %d products, %.1f kB' % (tier, len(R), sum(r['comp'] for r in R) / 1e3,
                                                            sum(r['raw'] for r in R) / 1e3, name, len(std),
                                                            sum(r['comp'] for r in std) / 1e3, len(ext),
                                                            sum(r['comp'] for r in ext) / 1e3))
    top = collections.Counter()
    for r in ext:
        top[r['branch'].split('_')[1]] += r['comp']
    print('     the additions by module: ' + ', '.join('%s %.1f kB' % (m, b / 1e3) for m, b in top.most_common(8)))
    for r in std:
        vec.write('S %s %s %d\n' % (tier, r['kind'].replace(' ', '~'), r['comp']))
tot = {t: sum(r['comp'] for r in S[t] if r['std']) for t in S}
print('   standard content: RECOSIM %.1f kB -> MINIAODSIM %.1f kB per event: %.1f %%' % (
    tot['RECO'] / 1e3, tot['MINI'] / 1e3, 100. * tot['MINI'] / tot['RECO']))
print('   by kind (standard content, kB):   %-16s %9s %9s' % ('', 'RECOSIM', 'MINIAOD'))
for k in [k for k, _ in KINDS] + ['other']:
    a = sum(r['comp'] for r in S['RECO'] if r['std'] and r['kind'] == k)
    b = sum(r['comp'] for r in S['MINI'] if r['std'] and r['kind'] == k)
    print('     %-30s %9.1f %9.1f' % (k, a / 1e3, b / 1e3))
for tier in ('RECO', 'MINI'):
    print('   the largest products of the %s content:' % ('RECOSIM' if tier == 'RECO' else 'MINIAODSIM'))
    for r in sorted((r for r in S[tier] if r['std']), key=lambda r: -r['comp'])[:12]:
        print('     %-75s %8.1f kB  (%s)' % (r['branch'], r['comp'] / 1e3, r['kind']))
print()

# =================================================================================== 2. packed candidates
reco = one(RECO)
mini = one(MINI)
pf = get(reco, 'std::vector<reco::PFCandidate>', 'particleFlow')
pk = get(mini, 'std::vector<pat::PackedCandidate>', 'packedPFCandidates')
print('-- 2. The packed PF candidates (packedPFCandidates) against the PF candidates (particleFlow)')
print('   particleFlow %d, packedPFCandidates %d' % (pf.size(), pk.size()))
by = collections.defaultdict(list)
for i, c in enumerate(pf):
    by[c.pdgId()].append(i)
used = set()
pairs = []
for j, p in enumerate(pk):
    best, bd = None, 9.
    for i in by[p.pdgId()]:
        if i in used:
            continue
        c = pf[i]
        d = dr(c.eta(), c.phi(), p.eta(), p.phi()) + abs(c.pt() - p.pt()) / max(c.pt(), 1e-3)
        if d < bd:
            best, bd = i, d
    if best is not None and bd < 0.05:
        used.add(best)
        pairs.append((best, j))
print('   matched one to one (same pdgId, dR + |dpT|/pT < 0.05): %d' % len(pairs))
rel, deta, dph, dE = [], [], [], []
for i, j in pairs:
    c, p = pf[i], pk[j]
    rel.append((p.pt() - c.pt()) / c.pt())
    deta.append(p.eta() - c.eta())
    dph.append(dphi(p.phi(), c.phi()))
    dE.append(p.energy() - c.energy())
    vec.write('P %d %.5f %.6e %.6e %.6e %.4f %d\n' % (p.pdgId(), c.pt(), rel[-1], deta[-1], dph[-1], p.eta(),
                                                       1 if p.charge() != 0 else 0))


def stats(v):
    a = sorted(abs(x) for x in v)
    return '|max| %.3e, median |.| %.3e, rms %.3e' % (a[-1], a[len(a) // 2], math.sqrt(sum(x * x for x in v) / len(v)))


print('   pT:   (packed - PF)/PF  %s  (pT kept as a 16-bit float, PackedCandidate.cc line 19)' % stats(rel))
print('   eta:  packed - PF       %s  (16-bit integer over +-6, step %.2e, line 20)' % (stats(deta), 6. / 32767))
print('   phi:  packed - PF       %s  (16-bit integer over +-3.2, step %.2e, line 21)' % (stats(dph), 3.2 / 32767))
print('   energy: sum over all PF %.3f GeV, over the packed %.3f GeV: %+.3f GeV; sum pT %.3f -> %.3f GeV' % (
    sum(c.energy() for c in pf), sum(p.energy() for p in pk), sum(p.energy() for p in pk) - sum(c.energy() for c in pf),
    sum(c.pt() for c in pf), sum(p.pt() for p in pk)))
ch = [p for p in pk if p.charge() != 0]
print('   charged %d, neutral %d; with track details %d' % (len(ch), pk.size() - len(ch),
                                                         sum(1 for p in pk if p.hasTrackDetails())))
sch = collections.Counter(p.covarianceSchema() for p in pk if p.hasTrackDetails())
print('   covariance schema of the track details: ' + ', '.join('%d: %d' % kv for kv in sorted(sch.items())) +
      '  (8 / 264: pT > 0.95 GeV or in a secondary vertex, with / without pixel hits; 520 / 776: the others)')
print('   charged above 0.95 GeV: %d; isolated charged hadrons above 3 GeV flagged: %d' % (
    sum(1 for p in ch if p.pt() > 0.95), sum(1 for p in pk if p.isIsolatedChargedHadron())))
w = [p.puppiWeight() for p in pk]
vals = sorted(set(round(x * 255) for x in w))
print('   puppiWeight: %d at 0, %d at 1, %d between; %d distinct values, all multiples of 1/255: %s' % (
    sum(1 for x in w if x == 0), sum(1 for x in w if x == 1), sum(1 for x in w if 0 < x < 1), len(vals),
    all(abs(x * 255 - round(x * 255)) < 1e-3 for x in w)))
lost = get(mini, 'std::vector<pat::PackedCandidate>', 'lostTracks')
trk = get(reco, 'std::vector<reco::Track>', 'generalTracks')
print('   generalTracks %d: %d in PF candidates as charged; lostTracks %d (tracks of no PF candidate, pT > 0.95 GeV or '
      'from a V0, with hits)' % (trk.size(), len(ch), lost.size()))

# our b jet: its daughters
jets = get(mini, 'std::vector<pat::Jet>', 'slimmedJetsPuppi')
b = [j for j in jets if j.hadronFlavour() == 5 and abs(j.eta()) < 2.5][0]
raw = b.correctedP4('Uncorrected')
dsum = ROOT.Math.LorentzVector('ROOT::Math::PxPyPzE4D<double>')(0, 0, 0, 0)
print('   our b jet (slimmedJetsPuppi, raw pT %.2f GeV): %d daughters (packed candidates)' % (raw.pt(), b.numberOfDaughters()))
for k in range(b.numberOfDaughters()):
    d = b.daughter(k)
    p = d.p4() * d.puppiWeight()
    dsum += p
    vec.write('D %d %.4f %.4f %.4f %.4f %d\n' % (d.pdgId(), d.pt(), d.eta(), d.phi(), d.puppiWeight(),
                                                 1 if d.hasTrackDetails() else 0))
print('     sum of puppiWeight x p4 of the daughters: pT %.3f GeV (raw jet %.3f GeV)' % (dsum.pt(), raw.pt()))
vec.write('B %.4f %.4f %.4f\n' % (b.pt(), b.eta(), b.phi()))
near = [p for p in pk if dr(p.eta(), p.phi(), b.eta(), b.phi()) < 0.6]
for p in near:
    vec.write('Q %d %.4f %.4f %.4f %.4f %d\n' % (p.pdgId(), p.pt(), p.eta(), p.phi(), p.puppiWeight(),
                                                 1 if p.hasTrackDetails() else 0))
print()

# =================================================================================== 3. the slimming
print('-- 3. The slimming of jets, generator particles, vertices and leptons')
L = []


def coll(label_r, type_r, label_m, type_m, what, ev_r=reco, ev_m=mini, haspt=True):
    r = get(ev_r, type_r, label_r)
    m = get(ev_m, type_m, label_m)
    nr, nm = (r.size() if r is not None else -1), (m.size() if m is not None else -1)
    sr = sum(x.pt() for x in r) if haspt and r is not None and nr > 0 else -1.
    sm = sum(x.pt() for x in m) if haspt and m is not None and nm > 0 else -1.
    L.append((what, label_r if isinstance(label_r, str) else label_r[0], nr, sr,
              label_m if isinstance(label_m, str) else label_m[0], nm, sm))
    return r, m


pj, sj = coll('patJets', 'std::vector<pat::Jet>', 'slimmedJets', 'std::vector<pat::Jet>', 'AK4 CHS jets',
              ev_r=mini)
pp, sp = coll('patJetsPuppi', 'std::vector<pat::Jet>', 'slimmedJetsPuppi', 'std::vector<pat::Jet>', 'AK4 PUPPI jets',
              ev_r=mini)
for name, a, s, thr in (('CHS', pj, sj, 15.), ('PUPPI', pp, sp, 10.)):
    drop = [j for j in a if j.pt() <= thr]
    print('   %s: patJets%s %d (corrected pT %.1f to %.1f GeV) -> pt > %.0f -> slimmedJets%s %d; dropped %d with sum pT '
          '%.1f GeV (corrected), %.1f GeV raw' % (name, '' if name == 'CHS' else 'Puppi', a.size(), min(j.pt() for j in a),
                                                  max(j.pt() for j in a), thr, '' if name == 'CHS' else 'Puppi',
                                                  s.size(), len(drop), sum(j.pt() for j in drop),
                                                  sum(j.correctedP4('Uncorrected').pt() for j in drop)))
    for j in a:
        vec.write('J %s %.4f %.4f %d\n' % (name, j.pt(), j.eta(), 1 if j.pt() > thr else 0))
ak8r, ak8m = coll('ak8PFJetsPuppi', 'std::vector<reco::PFJet>', 'slimmedJetsAK8', 'std::vector<pat::Jet>',
                  'AK8 PUPPI jets')
print('   AK8: ak8PFJetsPuppi %d -> slimmedJetsAK8 %d (pT %s GeV)' % (ak8r.size(), ak8m.size(),
                                                                  ', '.join('%.1f' % j.pt() for j in ak8m)))
gj_r, gj_m = coll('ak4GenJetsNoNu', 'std::vector<reco::GenJet>', 'slimmedGenJets', 'std::vector<reco::GenJet>',
                  'AK4 generator jets')
print('   ak4GenJetsNoNu %d -> slimmedGenJets %d (cut empty: all kept); pT %.1f to %.1f GeV' % (
    gj_r.size(), gj_m.size(), min(j.pt() for j in gj_m), max(j.pt() for j in gj_m)))
gp, pr = coll('genParticles', 'std::vector<reco::GenParticle>', 'prunedGenParticles', 'std::vector<reco::GenParticle>',
              'generator particles (pruned)')
pg = get(mini, 'std::vector<pat::PackedGenParticle>', 'packedGenParticles')
st1 = [g for g in gp if g.status() == 1]
L.append(('stable generator particles', 'genParticles status 1', len(st1), sum(g.pt() for g in st1),
          'packedGenParticles', pg.size(), sum(g.pt() for g in pg)))
print('   genParticles %d (%d stable) -> prunedGenParticles %d + packedGenParticles %d (the stable ones with |y| < 6: %d)' % (
    gp.size(), len(st1), pr.size(), pg.size(), sum(1 for g in st1 if abs(g.rapidity()) < 6)))
cnt = collections.Counter()
for g in pr:
    a = abs(g.pdgId())
    cnt['quarks and gluons' if a <= 6 or a == 21 else 'B hadrons' if 500 <= a % 10000 < 600 or 5000 <= a % 10000 < 6000
        else 'D hadrons' if 400 <= a % 10000 < 500 or 4000 <= a % 10000 < 5000 else 'leptons' if a in (11, 13, 15)
        else 'neutrinos' if a in (12, 14, 16) else 'photons' if a == 22 else 'protons' if a == 2212
        else 'other hadrons'] += 1
print('     prunedGenParticles by kind: ' + ', '.join('%s %d' % kv for kv in cnt.most_common()))
bm = [g for g in pr if abs(g.pdgId()) == 521]
for g in bm:
    print('     B%s pT %.2f kept with %d daughters: %s' % ('-' if g.pdgId() < 0 else '+', g.pt(), g.numberOfDaughters(),
                                                          ', '.join(str(g.daughter(k).pdgId())
                                                                    for k in range(g.numberOfDaughters()))))
nus = [g for g in pr if abs(g.pdgId()) in (12, 14, 16)]
print('     neutrinos kept: ' + ', '.join('%d pT %.2f' % (g.pdgId(), g.pt()) for g in nus))
vx_r, vx_m = coll('offlinePrimaryVertices', 'std::vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices',
                  'std::vector<reco::Vertex>', 'primary vertices', haspt=False)
print('   offlinePrimaryVertices %d -> offlineSlimmedPrimaryVertices %d; tracks attached: %d -> %d' % (
    vx_r.size(), vx_m.size(), sum(v.tracksSize() for v in vx_r), sum(v.tracksSize() for v in vx_m)))
el_r, el_m = coll('gedGsfElectrons', 'std::vector<reco::GsfElectron>', 'slimmedElectrons', 'std::vector<pat::Electron>',
                  'electrons')
mu_r, mu_m = coll('muons', 'std::vector<reco::Muon>', 'slimmedMuons', 'std::vector<pat::Muon>', 'muons')
ph_r, ph_m = coll('gedPhotons', 'std::vector<reco::Photon>', 'slimmedPhotons', 'std::vector<pat::Photon>', 'photons')
ta_r, ta_m = coll('hpsPFTauProducer', 'std::vector<reco::PFTau>', 'slimmedTaus', 'std::vector<pat::Tau>', 'taus')
print('   electrons %d -> %d, muons %d -> %d (selectedPatMuons cut), photons %d -> %d, taus %d -> %d' % (
    el_r.size(), el_m.size(), mu_r.size(), mu_m.size(), ph_r.size(), ph_m.size(), ta_r.size(), ta_m.size()))
L.insert(0, ('PF candidates', 'particleFlow', pf.size(), sum(c.pt() for c in pf), 'packedPFCandidates', pk.size(),
             sum(p.pt() for p in pk)))
L.insert(1, ('tracks', 'generalTracks', trk.size(), sum(t.pt() for t in trk), 'packed (charged) + lostTracks',
             len(ch) + lost.size(), sum(p.pt() for p in ch) + sum(p.pt() for p in lost)))
print()

with open(LEDGER, 'w') as F:
    F.write('== ledger_28_MiniAOD: RECO -> MiniAOD of the event 1:1:1, collection by collection\n\n')
    F.write('-- 1. Energy: the scalar sum of pT [GeV] and the count\n')
    F.write('   %-28s %-26s %6s %10s   %-32s %6s %10s %9s\n' % ('', 'RECO', 'n', 'sum pT', 'MiniAOD', 'n', 'sum pT',
                                                             'kept'))
    for what, lr, nr, sr, lm, nm, sm in L:
        if sr < 0:
            F.write('   %-28s %-26s %6d %10s   %-32s %6d %10s %9s\n' % (what, lr, nr, '-', lm, nm, '-', '-'))
        else:
            F.write('   %-28s %-26s %6d %10.2f   %-32s %6d %10.2f %8.1f%%\n' % (what, lr, nr, sr, lm, nm, sm,
                                                                             100. * sm / sr if sr > 0 else 0.))
    F.write('\n-- 2. Found: the size of the event, standard content [kB per event, compressed]\n')
    F.write('   RECOSIM %.1f -> MINIAODSIM %.1f (%.1f %%)\n' % (tot['RECO'] / 1e3, tot['MINI'] / 1e3,
                                                             100. * tot['MINI'] / tot['RECO']))
    F.write('   the PF candidates: %.1f kB (particleFlow) -> %.1f kB (packedPFCandidates), %.1f B per candidate\n' % (
        sum(r['comp'] for r in S['RECO'] if r['branch'].startswith('recoPFCandidates_particleFlow__')) / 1e3,
        sum(r['comp'] for r in S['MINI'] if r['branch'].startswith('patPackedCandidates_packedPFCandidates__')) / 1e3,
        sum(r['comp'] for r in S['MINI'] if r['branch'].startswith('patPackedCandidates_packedPFCandidates__')) / pk.size()))
    F.write('## ledger reco_kB=%.1f mini_kB=%.1f pf=%d packed=%d\n' % (tot['RECO'] / 1e3, tot['MINI'] / 1e3, pf.size(),
                                                                      pk.size()))
print(open(LEDGER).read())
vec.close()
