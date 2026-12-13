#!/usr/bin/env python3
"""pfClusters_19_PFCluster.py: the numbers of chapter 19 (PFCluster), from the RECO file of chapter 15 (FWLite) and the
cell dump of chapter 15 (positions and particle-flow thresholds of every cell with a rec-hit).

    python3 pfClusters_19_PFCluster.py <RECO file> <cell dump of 15> <ledger out>   > pfclusters_19_PFCluster.txt

Sections (the subsections of 19.3 and the ledger of 19.4):
  1. the particle-flow rec-hits: the rec-hits of chapter 15 against the PF rec-hits, the thresholds of each calorimeter
     (ECAL: per crystal, EcalPFRecHitThresholds; HB/HE: per cell, HcalPFCuts; HF, HO, PS: python), the energy dropped,
     the signal part of it (Geant4, ECAL only), the HF long and short fibres combined
  2. seeds and topological clusters: rebuilt here from the PF rec-hits (the topological clusters are not written to the
     file), and checked against the PF clusters (one per seed, same cells)
  3. the sharing of the energy between the seeds of a topological cluster (Gaussian shower model), with a worked example
  4. the ECAL cluster corrections (particleFlowClusterECAL): the regression, its category, the preshower; the signal
  5. the HCAL depths merged (particleFlowClusterHCAL), the HF, HO and preshower clusters
  6. the ledger
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
from recoTruth import SimFamily  # noqa: E402
import ROOT  # noqa: E402

# PFLayer::Layer (DataFormats/ParticleFlowReco/interface/PFLayer.h)
LAYER = {-1: 'EB', -2: 'EE', -11: 'PS1', -12: 'PS2', 1: 'HB', 2: 'HO', 3: 'HE', 11: 'HF_EM', 12: 'HF_HAD'}
# the python thresholds of the job (params_19_PFCluster.txt)
ECAL_SEED = {'EB': (0.23, 0.0), 'EE': (0.6, 0.15)}       # seedingThreshold, seedingThresholdPt
ECAL_GATHER = {'EB': 0.08, 'EE': 0.3}                     # gatheringThreshold
HF_THR = {1: 1.2, 2: 1.8}                                 # PF rec-hit threshold, depth 1 (long) and 2 (short)
HF_CALIB29, HF_THRESH, HF_LONG_CUT, HF_SHORT_FRAC, HF_SHORT_CUT, HF_LONG_FRAC = 1.07, 0.4, 120., 0.01, 60., 0.1
HF_SEED, HF_GATHER = 1.4, 0.8
SIGMA = {'ECAL': 1.5, 'HCAL': 10.0, 'HF': 10.0, 'HO': 10.0, 'PS': 0.3}  # showerSigma [cm]
JET_R = 0.4

SORTED = 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >'


def coll(name):
    return SORTED % (name, name)


class Hit:
    """One PF rec-hit with what the rebuild needs: index in its collection, detid, energy, layer, position, indices."""
    __slots__ = ('i', 'd', 'E', 'lay', 'eta', 'phi', 'key', 'sub', 'ieta', 'iphi', 'depth', 'seedthr', 'gath', 'pt')

    def __init__(self, i, h, cell):
        self.i, self.d, self.E, self.lay = i, h.detId(), h.energy(), LAYER[int(h.layer())]
        self.eta, self.phi = cell['eta'], cell['phi']
        self.pt = self.E / math.cosh(self.eta)
        self.depth = h.depth()
        self.sub = self.lay
        if self.lay == 'EB':
            e = ROOT.EBDetId(self.d)
            self.key, self.ieta, self.iphi = ('EB', e.ieta(), e.iphi()), e.ieta(), e.iphi()
        elif self.lay == 'EE':
            e = ROOT.EEDetId(self.d)
            self.key, self.ieta, self.iphi = ('EE', e.zside(), e.ix(), e.iy()), e.ix(), e.iy()
        else:
            e = ROOT.HcalDetId(self.d)
            self.key, self.ieta, self.iphi, self.depth = (self.lay, e.ieta(), e.iphi(), e.depth()), e.ieta(), e.iphi(), e.depth()
        self.seedthr = cell['pfseed']
        self.gath = cell['pfnoise']


# --------------------------------------------------------------------------------------------- the neighbours
def ecal_neighbours(hits):
    """The 8 neighbours of each crystal among the PF rec-hits (EcalBarrelTopology, EcalEndcapTopology of the navigator
    PFRecHitECALNavigator: barrel and endcap apart; in the barrel ieta jumps from -1 to +1, iphi wraps at 360)."""
    by = {h.key: h.i for h in hits}
    out = []
    for h in hits:
        nb = []
        if h.key[0] == 'EB':
            for de in (-1, 0, 1):
                for dp in (-1, 0, 1):
                    if de == 0 and dp == 0:
                        continue
                    ne = h.ieta + de
                    if ne == 0:
                        ne += de
                    j = by.get(('EB', ne, (h.iphi - 1 + dp) % 360 + 1))
                    if j is not None:
                        nb.append(j)
        else:
            z = h.key[1]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        j = by.get(('EE', z, h.ieta + dx, h.iphi + dy))
                        if j is not None:
                            nb.append(j)
        out.append(nb)
    return out, out


def hcal_neighbours(hits):
    """The neighbours of each HB/HE cell among the PF rec-hits, as the navigator PFRecHitHCALDenseIdNavigator gives them
    from the HcalTopology: in eta and phi, at the same depth, HB and HE apart; phi cells of 5 degrees below |ieta| 21 and
    of 10 degrees above (iphi odd). Returns (the 4 nearest: north, south, east, west; the 8 with the corners)."""
    by = collections.defaultdict(list)
    for h in hits:
        by[(h.sub, h.ieta, h.depth)].append(h)

    def units(h):
        w = 1 if abs(h.ieta) < 21 else 2
        return set((h.iphi - 1 + k) % 72 for k in range(w))

    def step(ie, d):
        n = ie + d
        return n + d if n == 0 else n
    nb4, nb8 = [], []
    for h in hits:
        u = units(h)
        ext = set((x + s) % 72 for x in u for s in (-1, 0, 1))
        four, eight = [], []
        for de in (-1, 0, 1):
            ne = h.ieta if de == 0 else step(h.ieta, de)
            for g in by.get((h.sub, ne, h.depth), []):
                if g is h:
                    continue
                ug = units(g)
                if de == 0:
                    if ug & ext and not ug & u:
                        four.append(g.i)
                        eight.append(g.i)
                else:
                    if ug & u:
                        four.append(g.i)
                    if ug & ext:
                        eight.append(g.i)
        nb4.append(four)
        nb8.append(eight)
    return nb4, nb8


def rebuild(hits, nb_seed, nb_grow, seed_ok, gather_ok):
    """LocalMaximumSeedFinder and Basic2DGenericTopoClusterizer (RecoParticleFlow/PFClusterProducer/plugins): the hits
    above the seeding threshold, in decreasing energy, become seeds if no neighbour (nb_seed) has more energy, and mask
    their neighbours; from each seed a topological cluster grows through the neighbours (nb_grow) above the gathering
    threshold. Returns (seed flags, list of topological clusters as lists of hit indices)."""
    usable = [seed_ok(h) for h in hits]
    seed = [False] * len(hits)
    for i in sorted((h.i for h in hits if usable[h.i]), key=lambda k: -hits[k].E):
        if not usable[i]:
            continue
        if all(hits[j].E <= hits[i].E for j in nb_seed[i]):
            seed[i] = True
            for j in nb_seed[i]:
                usable[j] = False
    used = [False] * len(hits)
    topos = []
    for i in range(len(hits)):
        if not seed[i] or used[i]:
            continue
        stack, t = [i], []
        while stack:
            k = stack.pop()
            if used[k] or not gather_ok(hits[k]):
                continue
            used[k] = True
            t.append(k)
            stack.extend(j for j in nb_grow[k] if not used[j])
        topos.append(sorted(t))
    return seed, topos


# --------------------------------------------------------------------------------------------- the event
class PF:
    """The calorimeter content of the event: rec-hits (15), PF rec-hits, PF clusters, the rebuilt topological clusters."""

    def __init__(self, reco, celldump):
        self.ev = rc.Event(reco)
        ev = self.ev
        self.cells = {r['detid']: r for r in rc.tree_rows(celldump, 'cells')}
        self.jets = rc.signal_jets(ev)
        # the rec-hits of chapter 15
        self.rh = {}
        for lab, inst, cname in (('ecalRecHit', 'EcalRecHitsEB', 'EcalRecHit'), ('ecalRecHit', 'EcalRecHitsEE', 'EcalRecHit'),
                                 ('hbhereco', '', 'HBHERecHit'), ('hfreco', '', 'HFRecHit'), ('horeco', '', 'HORecHit')):
            for h in ev.get(coll(cname), (lab, inst)):
                self.rh[h.id().rawId()] = (h.energy(), h)
        self.es = ev.get(coll('EcalRecHit'), ('ecalPreshowerRecHit', 'EcalRecHitsES'))
        # the PF rec-hits
        self.pfrh = {k: ev.get('vector<reco::PFRecHit>', 'particleFlowRecHit' + k) for k in ('ECAL', 'HBHE', 'HF', 'HO', 'PS')}
        self.cleaned = {k: ev.get('vector<reco::PFRecHit>', ('particleFlowRecHit' + k, 'Cleaned')).size()
                        for k in ('ECAL', 'HBHE', 'HF', 'HO', 'PS')}
        self.cl = {k: ev.get('vector<reco::PFCluster>', 'particleFlowCluster' + k)
                   for k in ('ECALUncorrected', 'ECAL', 'HBHE', 'HCAL', 'HF', 'HO', 'PS')}
        # rebuilt topological clusters
        self.ecal_hits = [Hit(i, h, self.cells[h.detId()]) for i, h in enumerate(self.pfrh['ECAL'])]
        n_seed, n_grow = ecal_neighbours(self.ecal_hits)
        self.ecal_seed, self.ecal_topo = rebuild(
            self.ecal_hits, n_seed, n_grow,
            lambda h: not (h.E < ECAL_SEED[h.lay][0] or h.pt < ECAL_SEED[h.lay][1]),
            lambda h: h.E >= ECAL_GATHER[h.lay])
        self.hcal_hits = [Hit(i, h, self.cells[h.detId()]) for i, h in enumerate(self.pfrh['HBHE'])]
        n4, n8 = hcal_neighbours(self.hcal_hits)
        self.hcal_seed, self.hcal_topo = rebuild(self.hcal_hits, n4, n8, lambda h: not h.E < h.seedthr,
                                                 lambda h: h.E >= h.gath)

    def pos(self, detid):
        c = self.cells[detid]
        return c['eta'], c['phi']

    def in_jet(self, detid, jet):
        eta, phi = self.pos(detid)
        return rc.dr(eta, phi, jet.eta(), jet.phi()) < JET_R

    def fractions(self, which):
        """{hit key: [(cluster index, fraction)]} of a PF cluster collection."""
        out = collections.defaultdict(list)
        for n, c in enumerate(self.cl[which]):
            for f in c.recHitFractions():
                out[f.recHitRef().key()].append((n, f.fraction()))
        return out


def sub_of(cell):
    return rc.CALO[cell['subdet']]


def pct(a, b):
    return 100. * a / b if b else 0.


# --------------------------------------------------------------------------------------------- sections
def section1(P, L, fam):
    print('\n-- 1. The particle-flow rec-hits (particleFlowRecHitECAL, HBHE, HF, HO, PS): which rec-hits of chapter 15 '
          'become PF rec-hits')
    jets = P.jets
    # ECAL and HB/HE: one PF rec-hit per rec-hit above the threshold of its cell
    rows = collections.OrderedDict()
    sig = collections.defaultdict(lambda: [0., 0.])  # signal Geant4 energy in the crystals [kept, dropped]
    pfE = {}
    for k in ('ECAL', 'HBHE', 'HO'):
        for h in P.pfrh[k]:
            pfE[h.detId()] = h.energy()
    mism = 0
    for d, (e, _) in P.rh.items():
        c = P.cells[d]
        s = sub_of(c)
        if s == 'HF':
            continue
        thr = c['pfthr'] if s in ('EB', 'EE') else c['pfnoise'] if s in ('HB', 'HE') else 0.05
        kept = d in pfE
        if kept != (e > thr):
            mism += 1
        r = rows.setdefault(s, collections.Counter())
        r['n'] += 1
        r['E'] += e
        r['Et'] += rc.et(e, c['eta'])
        r['nk' if kept else 'nd'] += 1
        r['Ek' if kept else 'Ed'] += e
        r['Etk' if kept else 'Etd'] += rc.et(e, c['eta'])
        if s in ('EB', 'EE'):
            g4 = sum(x[1] for x in fam.sim.get(d, []))
            sig[s][0 if kept else 1] += g4
            band = '%s |eta| %s' % (s, '<1.479' if s == 'EB' else '1.479-2.0' if abs(c['eta']) < 2.0 else
                                    '2.0-2.5' if abs(c['eta']) < 2.5 else '>2.5')
            sig[band][0 if kept else 1] += g4
            r['%s_E%s' % (band, 'k' if kept else 'd')] += e
            for name, j in jets.items():
                if P.in_jet(d, j):
                    sig['%s jet %s' % (name, s)][0 if kept else 1] += g4
                    r['%s jet %s_E%s' % (name, s, 'k' if kept else 'd')] += e
        for name, j in jets.items():
            if P.in_jet(d, j):
                r['jet_%s_rh' % name] += rc.et(e, c['eta'])
                if kept:
                    r['jet_%s_pf' % name] += rc.et(e, c['eta'])
    print('   rule: ECAL kept if E > the threshold of the crystal (EcalPFRecHitThresholds of the global tag); HB/HE kept if '
          'E > the noise threshold of the cell (HcalPFCuts, usePFThresholdsFromDB = True); HO if E > 0.05 GeV; '
          'rec-hits that break the rule: %d' % mism)
    print('   PF rec-hits removed by the cleaning (the "Cleaned" collections): %s' % ', '.join(
        '%s %d' % kv for kv in P.cleaned.items()))
    print('   %-4s %6s %9s %8s | %6s %9s %8s | %6s %9s %8s %6s' % ('', 'rechit', 'E', 'E_T', 'PF', 'E', 'E_T', 'drop',
                                                                'E', 'E_T', '% E'))
    for s, r in rows.items():
        print('   %-4s %6d %9.2f %8.2f | %6d %9.2f %8.2f | %6d %9.2f %8.2f %5.1f%%' % (
            s, r['n'], r['E'], r['Et'], r['nk'], r['Ek'], r['Etk'], r['nd'], r['Ed'], r['Etd'], pct(r['Ed'], r['E'])))
    print('   ECAL: the signal (Geant4 energy of the signal particles in the crystals, no pileup) in the kept and the '
          'dropped crystals, and the rec-hit energy kept and dropped [GeV]:')
    for k in sorted(sig):
        rr = rows['EB' if k.startswith('EB') else 'EE'] if '|eta|' in k else rows[k[-2:]] if ' jet ' in k else None
        print('     %-22s signal kept %7.2f dropped %6.2f%s' % (k, sig[k][0], sig[k][1], (
            ' | rec-hits kept %7.2f dropped %7.2f' % (rr['%s_Ek' % k], rr['%s_Ed' % k])) if rr is not None else ''))
    L['rows'] = rows
    # the thresholds of the cells with a rec-hit
    print('   the thresholds of the cells with a rec-hit (cell dump of chapter 15):')
    for s, lo, hi in (('EB', 0, 1.479), ('EE', 1.479, 2.0), ('EE', 2.0, 2.5), ('EE', 2.5, 3.0)):
        v = sorted(c['pfthr'] for d, c in P.cells.items() if sub_of(c) == s and d in P.rh and lo <= abs(c['eta']) < hi)
        if v:
            print('     %s |eta| %.3f-%.1f: %d crystals, threshold min %.3f, median %.3f, max %.3f GeV' % (
                s, lo, hi, len(v), v[0], v[len(v) // 2], v[-1]))
    t = collections.defaultdict(set)
    for d, c in P.cells.items():
        if sub_of(c) in ('HB', 'HE'):
            t[(sub_of(c), c['depth'], round(c['pfnoise'], 3), round(c['pfseed'], 3))].add(abs(c['ieta']))
    for k in sorted(t):
        ie = sorted(t[k])
        print('     %s depth %d: rec-hit threshold %.2f GeV, seed %.3f GeV, |ieta| %s' % (
            k[0], k[1], k[2], k[3], '%d-%d' % (ie[0], ie[-1]) if len(ie) > 1 else ie[0]))
    # HF: the long and short fibres combined (PFHFRecHitCreator)
    hf = {}
    for d, (e, h) in P.rh.items():
        if sub_of(P.cells[d]) == 'HF':
            hid = ROOT.HcalDetId(d)
            hf[(hid.ieta(), hid.iphi(), hid.depth())] = e
    above = {k: e for k, e in hf.items() if e > HF_THR[k[2]]}
    below = {k: e for k, e in hf.items() if k not in above}

    def emulate(calib=True, cleaning=True, thresh=True):
        em, had = [], []
        for (ie, ip, dep), e in above.items():
            c = HF_CALIB29 if (calib and abs(ie) <= 32) else 1.
            if dep == 1:
                s = above.get((ie, ip, 2))
                if s is not None:
                    E = (e - s) * c
                    if not (cleaning and e > HF_LONG_CUT and s / e < HF_SHORT_FRAC) and (E > HF_THRESH or not thresh):
                        em.append(E)
                else:
                    E = e * c
                    if E > HF_THRESH or not thresh:
                        em.append(E)
            else:
                lg = above.get((ie, ip, 1))
                if lg is not None:
                    E = (e + lg if lg - e < HF_THRESH else 2 * e) * c
                    if not (cleaning and e > HF_SHORT_CUT and lg / e < HF_LONG_FRAC) and (E > HF_THRESH or not thresh):
                        had.append(E)
                else:
                    E = e * c
                    if E > HF_THRESH or not thresh:
                        had.append(E)
        return em, had
    em, had = emulate()
    em_nc, had_nc = emulate(cleaning=False)
    real = collections.Counter()
    for h in P.pfrh['HF']:
        real['n' + LAYER[int(h.layer())]] += 1
        real['E' + LAYER[int(h.layer())]] += h.energy()
    nocal = emulate(calib=False)
    tot_rh = sum(hf.values())
    print('   HF (PFHFRecHitCreator): rec-hits %d (long %d, short %d), %.1f GeV; above the threshold (%.1f GeV long, %.1f '
          'GeV short): %d, %.1f GeV; below: %d, %.2f GeV' % (
              len(hf), sum(1 for k in hf if k[2] == 1), sum(1 for k in hf if k[2] == 2), tot_rh, HF_THR[1], HF_THR[2],
              len(above), sum(above.values()), len(below), sum(below.values())))
    print('     the long (L) and the short (S) fibre of a tower combined: HF_EM = L - S, HF_HAD = 2 S (S + L if L - S < '
          '%.1f GeV), times %.2f for |ieta| <= 32' % (HF_THRESH, HF_CALIB29))
    print('     emulated: HF_EM %d hits %.2f GeV, HF_HAD %d hits %.2f GeV; in the file: HF_EM %d hits %.2f GeV, HF_HAD %d '
          'hits %.2f GeV' % (len(em), sum(em), len(had), sum(had), real['nHF_EM'], real['EHF_EM'], real['nHF_HAD'],
                             real['EHF_HAD']))
    print('     the energy, step by step: rec-hits %.1f GeV; above the thresholds %.1f GeV (%.1f dropped); combined (L + S '
          'is kept: L - S plus 2 S), without the factor %.2f: %.1f GeV; hits removed by the fibre cleaning (L > %.0f GeV '
          'and S/L < %.2f, or S > %.0f GeV and L/S < %.1f): %d; with the factor %.2f (|ieta| 29-32): %.1f GeV (+%.1f)' % (
              tot_rh, sum(above.values()), tot_rh - sum(above.values()), HF_CALIB29, sum(nocal[0]) + sum(nocal[1]),
              HF_LONG_CUT, HF_SHORT_FRAC, HF_SHORT_CUT, HF_LONG_FRAC, len(em_nc) + len(had_nc) - len(em) - len(had),
              HF_CALIB29, sum(em) + sum(had), sum(em) + sum(had) - sum(nocal[0]) - sum(nocal[1])))
    hfj = collections.Counter()
    for d, (e, h) in P.rh.items():
        if sub_of(P.cells[d]) == 'HF':
            for name, j in jets.items():
                if P.in_jet(d, j):
                    hfj[name + '_rh'] += rc.et(e, P.cells[d]['eta'])
    for h in P.pfrh['HF']:
        for name, j in jets.items():
            if P.in_jet(h.detId(), j):
                hfj[name + '_pf'] += rc.et(h.energy(), P.cells[h.detId()]['eta'])
    rows['HF'] = collections.Counter({'n': len(hf), 'E': tot_rh, 'nk': real['nHF_EM'] + real['nHF_HAD'],
                                      'Ek': real['EHF_EM'] + real['EHF_HAD'], 'nd': len(below), 'Ed': sum(below.values()),
                                      'jet_bbar_rh': hfj['bbar_rh'], 'jet_bbar_pf': hfj['bbar_pf'],
                                      'jet_b_rh': hfj['b_rh'], 'jet_b_pf': hfj['b_pf']})
    # the preshower
    esn = sum(1 for h in P.es)
    espos = [h.energy() for h in P.es if h.energy() > 0]
    flags = collections.Counter()
    fE = collections.Counter()
    for h in P.es:
        bad = [f for f in ('kESDead', 'kESTS13Sigmas', 'kESBadRatioFor12', 'kESBadRatioFor23Upper', 'kESBadRatioFor23Lower',
                           'kESTS1Largest', 'kESTS3Largest', 'kESTS3Negative') if h.checkFlag(getattr(ROOT.EcalRecHit, f))]
        key = bad[0] if bad else 'kept'
        flags[key] += 1
        fE[key] += h.energy()
    ps = collections.Counter()
    for h in P.pfrh['PS']:
        ps['n' + LAYER[int(h.layer())]] += 1
        ps['E' + LAYER[int(h.layer())]] += h.energy()
    print('   PS: rec-hits %d, of them %d with E > 0 (%.4f GeV); PF rec-hits: PS1 %d (%.4f GeV), PS2 %d (%.4f GeV)' % (
        esn, len(espos), sum(espos), ps['nPS1'], ps['EPS1'], ps['nPS2'], ps['EPS2']))
    print('     PFRecHitQTestES (topologicalCleaning): the rec-hits by the first flag of the pulse shape that rejects them: '
          '%s' % ', '.join('%s %d (%.4f GeV)' % (k, flags[k], fE[k]) for k in sorted(flags, key=lambda k: -flags[k])))
    L['ps_pf'] = ps['EPS1'] + ps['EPS2']
    print('   the jets: E_T of the rec-hits and of the PF rec-hits within Delta R < %.1f of the generator jet [GeV]' % JET_R)
    for name in ('b', 'bbar'):
        print('     %-4s ' % name + '  '.join('%s %.2f -> %.2f' % (s, r['jet_%s_rh' % name], r['jet_%s_pf' % name])
                                            for s, r in rows.items() if r['jet_%s_rh' % name] > 0))


def section2(P, L):
    print('\n-- 2. Seeds and topological clusters (rebuilt from the PF rec-hits; checked against the PF clusters)')
    for name, hits, seed, topos, clname in (('ECAL', P.ecal_hits, P.ecal_seed, P.ecal_topo, 'ECALUncorrected'),
                                            ('HBHE', P.hcal_hits, P.hcal_seed, P.hcal_topo, 'HBHE')):
        cl = P.cl[clname]
        cseeds = set(c.seed().rawId() for c in cl)
        rseeds = set(h.d for h in hits if seed[h.i])
        incl = set(P.fractions(clname))
        intopo = set(k for t in topos for k in t)
        nseeds = collections.Counter(sum(seed[k] for k in t) for t in topos)
        print('   %s: PF rec-hits %d; seeds rebuilt %d, PF clusters %d, same seeds: %s; topological clusters %d; hits in '
              'them %d, in PF clusters %d, same hits: %s' % (
                  name, len(hits), len(rseeds), cl.size(), rseeds == cseeds, len(topos), len(intopo), len(incl),
                  incl == intopo))
        print('     seeds per topological cluster: %s' % ', '.join('%d: %d' % kv for kv in sorted(nseeds.items())))
        out = [h for h in hits if h.i not in intopo]
        print('     PF rec-hits in no cluster (no seed in reach): %d, %.2f GeV%s' % (
            len(out), sum(h.E for h in out), (': ' + ', '.join('%s %.3f GeV' % (h.lay, h.E) for h in out)) if len(out) < 6 else
            ' (%s)' % ', '.join('%s %d hits %.2f GeV' % (lay, sum(1 for h in out if h.lay == lay),
                                                          sum(h.E for h in out if h.lay == lay))
                                for lay in sorted(set(h.lay for h in out)))))
        bydepth = collections.Counter()
        for h in out:
            bydepth[(h.lay, h.depth)] += 1
        if name == 'HBHE':
            print('       by depth: %s' % ', '.join('%s %d: %d' % (k[0], k[1], v) for k, v in sorted(bydepth.items())))
        cand = [h for h in hits if not (h.E < (ECAL_SEED[h.lay][0] if name == 'ECAL' else h.seedthr))]
        print('     hits above the seeding threshold %d, seeds %d (the others have a neighbour with more energy)' % (
            len(cand), len(rseeds)))
        if name == 'ECAL':
            ee = [h for h in hits if h.lay == 'EE']
            lowpt = [h for h in ee if h.E >= ECAL_SEED['EE'][0] and h.pt < ECAL_SEED['EE'][1]]
            print('     EE: %d PF rec-hits, %d above 0.6 GeV but below pT 0.15 GeV' % (len(ee), len(lowpt)))
        big = [t for t in sorted(topos, key=lambda t: -sum(seed[k] for k in t))[:3] if sum(seed[k] for k in t) > 1]
        for t in big:
            etas = [hits[k].eta for k in t]
            phis = [hits[k].phi for k in t]
            print('     a large one: %d seeds, %d hits, %.1f GeV, eta %.2f..%.2f, phi %.2f..%.2f, depths %s' % (
                sum(seed[k] for k in t), len(t), sum(hits[k].E for k in t), min(etas), max(etas), min(phis), max(phis),
                sorted(set(hits[k].depth for k in t))))
        for jn, j in P.jets.items():
            tj = [t for t in topos if any(rc.dr(hits[k].eta, hits[k].phi, j.eta(), j.phi()) < JET_R for k in t)]
            if tj:
                print('     %s jet: %d topological clusters reach into it, with %d seeds, %d hits, %.1f GeV' % (
                    jn, len(tj), sum(seed[k] for t in tj for k in t), sum(len(t) for t in tj),
                    sum(hits[k].E for t in tj for k in t)))
        L['topo_' + name] = (len(topos), len(rseeds), len(out), sum(h.E for h in out))
    # HF, HO, PS
    for k, rhk in (('HF', 'HF'), ('HO', 'HO'), ('PS', 'PS')):
        fr = P.fractions(k)
        n = P.pfrh[rhk].size()
        out = [i for i in range(n) if i not in fr]
        print('   %s: PF rec-hits %d, PF clusters (= seeds) %d, hits in no cluster %d (%.2f GeV)' % (
            k, n, P.cl[k].size(), len(out), sum(P.pfrh[rhk][i].energy() for i in out)))
        L['unclustered_' + k] = sum(P.pfrh[rhk][i].energy() for i in out)
    print('     HF: every PF rec-hit above %.1f GeV is a seed (nNeighbours = 0: no local-maximum condition); the topological '
          'growth takes the four nearest cells above %.1f GeV' % (HF_SEED, HF_GATHER))


def section3(P, L, fam):
    print('\n-- 3. Sharing the energy between the seeds of a topological cluster (Basic2DGenericPFlowClusterizer)')
    print('   f_ij = E_i exp(-d_ij^2 / 2 sigma^2) / sum_k E_k exp(-d_kj^2 / 2 sigma^2), iterated with the positions of the '
          'clusters until they move by less than the tolerance; sigma = %.1f cm (ECAL), %.1f cm (HCAL), %.1f cm (HF), '
          '%.1f cm (PS); a seed keeps all of its own energy (excludeOtherSeeds)' % (
              SIGMA['ECAL'], SIGMA['HCAL'], SIGMA['HF'], SIGMA['PS']))
    for k, clname in (('ECAL', 'ECALUncorrected'), ('HBHE', 'HBHE'), ('HF', 'HF')):
        fr = P.fractions(clname)
        shared = {i: v for i, v in fr.items() if len(v) > 1}
        sums = [sum(f for _, f in v) for v in fr.values()]
        E = sum(P.pfrh[k][i].energy() for i in fr)
        Es = sum(P.pfrh[k][i].energy() for i in shared)
        print('   %s: hits in clusters %d, shared by two or more clusters %d (%.1f of %.1f GeV); sum of the fractions of '
              'a hit: %.6f to %.6f; energy of the clusters %.2f GeV = sum of fraction x energy %.2f GeV' % (
                  k, len(fr), len(shared), Es, E, min(sums), max(sums), sum(c.energy() for c in P.cl[clname]),
                  sum(P.pfrh[k][i].energy() * f for i, v in fr.items() for _, f in v)))
    # worked example 1: the topological clusters of the ECAL with two seeds (both in the b jet), with the signal
    hits, seed = P.ecal_hits, P.ecal_seed
    fr = P.fractions('ECALUncorrected')
    cl = P.cl['ECALUncorrected']
    cidx = {c.seed().rawId(): n for n, c in enumerate(cl)}
    L['ecal_share'] = []
    for t in P.ecal_topo:
        seeds = [k for k in t if seed[k]]
        if len(seeds) < 2:
            continue
        L['ecal_share'].append(t)
        print('   ECAL topological cluster with %d seeds, %d crystals, %.2f GeV: crystals (ix, iy), E [GeV], the fractions '
              'given to %s; the signal in the crystal (Geant4) by particle' % (
                  len(seeds), len(t), sum(hits[k].E for k in t),
                  ', '.join('S%d (%d,%d)' % (n + 1, hits[k].ieta, hits[k].iphi) for n, k in enumerate(seeds))))
        mains = [fam.in_crystals([(hits[x].d, 1.)])[2].most_common(1)[0][0] for x in seeds]
        print('     the main particle of each seed crystal (Geant4): %s' % ', '.join(
            'S%d: pdg %d E %.1f GeV from %s' % (n + 1, m[0], m[1], ' <- '.join('%d' % a for a in m[2]))
            for n, m in enumerate(mains)))
        for k in sorted(t, key=lambda k: -hits[k].E):
            f = dict(fr.get(k, []))
            tot, _, by = fam.in_crystals([(hits[k].d, 1.)])
            per = [by.get(m, 0.) for m in mains]
            rest = by.most_common()
            other = [(key, v) for key, v in rest if key not in mains]
            print('     (%d,%d) %s %6.3f GeV: %s | signal %.3f: %s, other %.3f (%s)' % (
                hits[k].ieta, hits[k].iphi, 'seed' if seed[k] else '    ', hits[k].E,
                '  '.join('S%d %.3f' % (n + 1, f.get(cidx[hits[x].d], 0.)) for n, x in enumerate(seeds)), tot,
                ', '.join('of S%d %.3f' % (n + 1, v) for n, v in enumerate(per)), tot - sum(per),
                ', '.join('pdg %d E %.1f: %.3f' % (key[0], key[1], v) for key, v in other[:2])))
        for n, x in enumerate(seeds):
            c = cl[cidx[hits[x].d]]
            print('     cluster S%d: E %.3f GeV (seed %.3f), eta %.3f, phi %.3f, %d crystals' % (
                n + 1, c.energy(), hits[x].E, c.eta(), c.phi(), c.recHitFractions().size()))
    # worked example 2: a topological cluster of the HCAL in the b jet with 2 or 3 seeds and few cells
    jb = P.jets['b']
    hits, seed = P.hcal_hits, P.hcal_seed
    fr = P.fractions('HBHE')
    cl = P.cl['HBHE']
    cands = []
    for t in P.hcal_topo:
        ns = sum(seed[k] for k in t)
        if 2 <= ns <= 3 and len(t) <= 14 and any(rc.dr(hits[k].eta, hits[k].phi, jb.eta(), jb.phi()) < JET_R for k in t):
            cands.append((sum(hits[k].E for k in t), t))
    cands.sort(reverse=True)
    for E, t in cands[:3]:
        print('   the b jet, a topological cluster of the HCAL: %d seeds, %d cells, %.2f GeV, depth %s' % (
            sum(seed[k] for k in t), len(t), E, sorted(set(hits[k].depth for k in t))))
    if cands:
        E, t = cands[0]
        L['share_example'] = t
        seeds = [k for k in t if seed[k]]
        cidx = {c.seed().rawId(): n for n, c in enumerate(cl)}
        print('   worked example (the first above): cells (ieta, iphi, depth), E [GeV], the fractions given to the seeds %s' % (
            ', '.join('S%d (%d,%d,%d)' % (n + 1, hits[k].ieta, hits[k].iphi, hits[k].depth) for n, k in enumerate(seeds))))
        for k in sorted(t, key=lambda k: -hits[k].E):
            f = dict(fr.get(k, []))
            print('     (%d,%d,%d) %s %.3f GeV: %s' % (
                hits[k].ieta, hits[k].iphi, hits[k].depth, 'seed' if seed[k] else '    ', hits[k].E,
                '  '.join('S%d %.3f' % (n + 1, f.get(cidx[hits[s].d], 0.)) for n, s in enumerate(seeds))))
        for n, s in enumerate(seeds):
            c = cl[cidx[hits[s].d]]
            print('     cluster S%d: E %.3f GeV (seed %.3f), eta %.3f, phi %.3f, %d cells' % (
                n + 1, c.energy(), hits[s].E, c.eta(), c.phi(), c.recHitFractions().size()))


def sr_flag(ev, c):
    """The selective-readout flag of the trigger tower (barrel) or supercrystal (endcap) of the seed of a cluster, as
    PFClusterEMEnergyCorrector reads it (EcalReadoutTools::readOutUnitOf; ecalDigis)."""
    seed = c.seed()
    if seed.subdetId() == 1:
        tower = ROOT.EBDetId(seed.rawId()).tower().rawId()
        for f in ev.get(coll('EBSrFlag'), 'ecalDigis'):
            if f.id().rawId() == tower:
                return f.value()
    else:
        sc = ROOT.EEDetId(seed.rawId()).sc().rawId()
        for f in ev.get(coll('EESrFlag'), 'ecalDigis'):
            if f.id().rawId() == sc:
                return f.value()
    return 3


def ecal_rows(P, fam):
    """One row per ECAL cluster: raw and corrected energy, preshower, selective-readout flag, category of the regression,
    response; for the clusters of the b jet also the signal in its crystals (Geant4) and its main particle."""
    ev = P.ev
    unc, cor = P.cl['ECALUncorrected'], P.cl['ECAL']
    bys = {c.seed().rawId(): c for c in cor}
    # the preshower energy associated to each endcap cluster
    ps = collections.defaultdict(lambda: [0., 0.])
    for p in ev.get('vector<pair<unsigned long,edm::Ptr<reco::PFCluster> > >', 'particleFlowClusterECAL'):
        c = p.second
        ps[p.first][0 if int(c.layer()) == -11 else 1] += c.energy()
    rows = []
    for n, c in enumerate(cor):
        u = unc[n]
        assert u.seed().rawId() == c.seed().rawId()
        flag = sr_flag(ev, c)
        e1, e2 = ps.get(n, (0., 0.))
        iseb = int(c.layer()) == -1
        pt = c.energy() / math.cosh(c.eta())
        cat = 'ZS' if (flag & 1 and not flag >> 1 & 1) else 'FR pT<2.5' if pt < 2.5 else 'FR pT 2.5-6' if pt < 6 else 'FR pT>6'
        base = c.energy() + (0. if iseb else e1 + e2)
        rows.append(dict(n=n, lay='EB' if iseb else 'EE', E=c.energy(), Ec=c.correctedEnergy(), ps=e1 + e2, flag=flag,
                         cat=cat, resp=c.correctedEnergy() / base if base else 0., eta=c.eta(), phi=c.phi(),
                         nh=c.recHitFractions().size(), c=c))
    jb = P.jets['b']
    ecal = P.pfrh['ECAL']
    allc = fam.in_crystals([(d, 1.) for d in fam.sim])[2]  # all the ECAL energy of each signal particle (Geant4)
    for x in rows:
        x['inb'] = rc.dr(x['eta'], x['phi'], jb.eta(), jb.phi()) < JET_R
        if not x['inb']:
            continue
        hf = [(ecal[f.recHitRef().key()].detId(), f.fraction()) for f in x['c'].recHitFractions()]
        tot, _, by = fam.in_crystals(hf)
        main = by.most_common(1)[0] if by else ((0, 0., ()), 0.)
        (pdg, egen, anc), emain = main
        x.update(sig=tot, main_pdg=pdg, main_E=egen, main_in=emain, main_g4=allc.get(main[0], 0.), main_anc=anc)
    return rows


def section4(P, L, fam):
    print('\n-- 4. The ECAL cluster corrections (particleFlowClusterECAL, CorrectedECALPFClusterProducer, '
          'PFClusterEMEnergyCorrector)')
    rows = ecal_rows(P, fam)
    L['ecal_rows'] = rows
    for lay in ('EB', 'EE'):
        r = [x for x in rows if x['lay'] == lay]
        print('   %s: %d clusters, raw %.2f GeV, preshower %.3f GeV, corrected %.2f GeV (+%.2f GeV, +%.1f%%)' % (
            lay, len(r), sum(x['E'] for x in r), sum(x['ps'] for x in r), sum(x['Ec'] for x in r),
            sum(x['Ec'] - x['E'] for x in r), pct(sum(x['Ec'] - x['E'] for x in r), sum(x['E'] for x in r))))
        cats = collections.Counter(x['cat'] for x in r)
        print('     categories (selective-readout flag of the seed tower, then pT): %s' % ', '.join(
            '%s %d' % kv for kv in sorted(cats.items())))
        for lo, hi in ((0, 1), (1, 2), (2, 5), (5, 10), (10, 100)):
            rr = [x['resp'] for x in r if lo <= x['E'] < hi]
            if rr:
                print('     raw E %4.0f-%3.0f GeV: %3d clusters, response exp(mean) %.3f (%.3f to %.3f)' % (
                    lo, hi, len(rr), sum(rr) / len(rr), min(rr), max(rr)))
    # the clusters of the b jet, with the signal in their crystals
    print('   the b jet: the ECAL clusters within Delta R < %.1f (raw, preshower, flag, response, corrected; the signal of '
          'Geant4 in its crystals, weighted by the fractions; its main particle: pdg, generator energy, its ECAL energy '
          'in Geant4)' % JET_R)
    bj = []
    for x in sorted(rows, key=lambda x: -x['E']):
        if not x['inb']:
            continue
        tot, pdg, egen, emain, anc = x['sig'], x['main_pdg'], x['main_E'], x['main_in'], x['main_anc']
        bj.append(x)
        print('     %s E %6.2f ps %.3f flag %d %-11s resp %.3f -> %6.2f | eta %.3f phi %.3f hits %2d | signal %6.2f; main '
              'pdg %d E_gen %.1f (%.2f here of %.2f in the ECAL), from %s' % (
                  x['lay'], x['E'], x['ps'], x['flag'], x['cat'], x['resp'], x['Ec'], x['eta'], x['phi'], x['nh'], tot,
                  pdg, egen, emain, x['main_g4'], ' <- '.join('%d' % a for a in anc)))
    L['bjet_ecal'] = bj
    print('   b jet sum: raw %.2f GeV (E_T %.2f), corrected %.2f GeV (E_T %.2f); the signal in their crystals %.2f GeV' % (
        sum(x['E'] for x in bj), sum(rc.et(x['E'], x['eta']) for x in bj), sum(x['Ec'] for x in bj),
        sum(rc.et(x['Ec'], x['eta']) for x in bj), sum(x['sig'] for x in bj)))


def section5(P, L):
    print('\n-- 5. HCAL depths merged (particleFlowClusterHCAL, PFMultiDepthClusterizer), HF, HO, PS clusters')
    hb, hc = P.cl['HBHE'], P.cl['HCAL']
    byseed = {c.seed().rawId(): n for n, c in enumerate(hb)}
    hits = P.pfrh['HBHE']
    # which depth clusters went into which merged cluster: by the hits they share
    hitsof = [set(f.recHitRef().key() for f in c.recHitFractions()) for c in hb]
    owner = {}
    for n, c in enumerate(hb):
        for k in hitsof[n]:
            owner.setdefault(k, set()).add(n)
    sizes = collections.Counter()
    for c in hc:
        members = set()
        for f in c.recHitFractions():
            members |= owner.get(f.recHitRef().key(), set())
        depths = set(hits[f.recHitRef().key()].depth() for f in c.recHitFractions())
        sizes[len(depths)] += 1
    print('   HBHE depth clusters %d (%.2f GeV) -> HCAL clusters %d (%.2f GeV); HCAL clusters by the number of depths they '
          'hold: %s' % (hb.size(), sum(c.energy() for c in hb), hc.size(), sum(c.energy() for c in hc),
                        ', '.join('%d: %d' % kv for kv in sorted(sizes.items()))))
    for jn, j in P.jets.items():
        a = [c for c in hb if rc.dr(c.eta(), c.phi(), j.eta(), j.phi()) < JET_R]
        b = [c for c in hc if rc.dr(c.eta(), c.phi(), j.eta(), j.phi()) < JET_R]
        if a or b:
            print('   %s jet: depth clusters %d (%.2f GeV, E_T %.2f) -> HCAL clusters %d (%.2f GeV, E_T %.2f)' % (
                jn, len(a), sum(c.energy() for c in a), sum(rc.et(c.energy(), c.eta()) for c in a), len(b),
                sum(c.energy() for c in b), sum(rc.et(c.energy(), c.eta()) for c in b)))
            for c in sorted(b, key=lambda c: -c.energy()):
                ds = collections.Counter(hits[f.recHitRef().key()].depth() for f in c.recHitFractions())
                print('     HCAL cluster %.2f GeV at eta %.3f phi %.3f, %d cells, depths %s' % (
                    c.energy(), c.eta(), c.phi(), c.recHitFractions().size(), dict(sorted(ds.items()))))
    hf = P.cl['HF']
    jbb = P.jets['bbar']
    for lay in ('HF_EM', 'HF_HAD'):
        a = [c for c in hf if LAYER[int(c.layer())] == lay]
        aj = [c for c in a if rc.dr(c.eta(), c.phi(), jbb.eta(), jbb.phi()) < JET_R]
        print('   %s clusters %d (%.1f GeV); in the bbar jet %d (%.1f GeV, E_T %.2f), the largest %s GeV' % (
            lay, len(a), sum(c.energy() for c in a), len(aj), sum(c.energy() for c in aj),
            sum(rc.et(c.energy(), c.eta()) for c in aj),
            ', '.join('%.1f' % c.energy() for c in sorted(aj, key=lambda c: -c.energy())[:4])))
    ho = P.cl['HO']
    print('   HO clusters %d (%.2f GeV); PS clusters PS1 %d, PS2 %d (%.4f GeV)' % (
        ho.size(), sum(c.energy() for c in ho), sum(1 for c in P.cl['PS'] if int(c.layer()) == -11),
        sum(1 for c in P.cl['PS'] if int(c.layer()) == -12), sum(c.energy() for c in P.cl['PS'])))
    assoc = P.ev.get('vector<pair<unsigned long,edm::Ptr<reco::PFCluster> > >', 'particleFlowClusterECAL')
    print('   preshower clusters associated to endcap ECAL clusters: %d pairs, %d ECAL clusters, %.4f GeV' % (
        assoc.size(), len(set(p.first for p in assoc)), sum(p.second.energy() for p in assoc)))


def ledger(P, L, path):
    rows = L['rows']
    ecl = collections.defaultdict(float)
    for x in L['ecal_rows']:
        ecl[x['lay'] + 'raw'] += x['E']
        ecl[x['lay'] + 'cor'] += x['Ec']
    clE = {'EB': ecl['EBraw'], 'EE': ecl['EEraw'],
           'HB': sum(c.energy() for c in P.cl['HBHE'] if int(c.layer()) == 1),
           'HE': sum(c.energy() for c in P.cl['HBHE'] if int(c.layer()) == 3),
           'HF': sum(c.energy() for c in P.cl['HF']), 'HO': sum(c.energy() for c in P.cl['HO'])}
    corE = dict(clE, EB=ecl['EBcor'], EE=ecl['EEcor'])
    out = ['== ledger_19_PFCluster: the calorimeter energy in particle-flow clusters, event 1:1:1, the mixed event', '',
           '-- 1. Energy [GeV]: the rec-hits of chapter 15 -> PF rec-hits (thresholds) -> in clusters (no seed in reach: '
           'dropped) -> after the ECAL correction',
           '       rec-hits   PF rec-hits   in clusters   corrected    change']
    tot = [0., 0., 0., 0.]
    for s in ('EB', 'EE', 'HB', 'HE', 'HF', 'HO'):
        r = rows[s]
        a, b, c, d = r['E'], r['Ek'], clE[s], corE[s]
        tot = [tot[0] + a, tot[1] + b, tot[2] + c, tot[3] + d]
        out.append('%-4s %10.1f %13.1f %13.1f %11.1f %+9.1f   (%+.1f%%)' % (s, a, b, c, d, d - a, pct(d - a, a)))
    out.append('%-4s %10.1f %13.1f %13.1f %11.1f %+9.1f   (%+.1f%%)' % ('all', tot[0], tot[1], tot[2], tot[3],
                                                                        tot[3] - tot[0], pct(tot[3] - tot[0], tot[0])))
    out.append('(HB, HE: the clusters of particleFlowClusterHBHE, by the layer of their seed; EE corrected includes the '
               'preshower energy of its clusters; PS PF rec-hits %.4f GeV)' % L['ps_pf'])
    out += ['', '-- 2. The two jets of the signal: E_T within Delta R < %.1f of the generator jet [GeV] (rec-hits and PF '
            'rec-hits by cell; clusters by their position)' % JET_R]
    jets = P.jets
    for name in ('b', 'bbar'):
        j = jets[name]
        rh = sum(r['jet_%s_rh' % name] for r in rows.values())
        pf = sum(r['jet_%s_pf' % name] for r in rows.values())
        cl_raw = cl_cor = 0.
        for x in L['ecal_rows']:
            if rc.dr(x['eta'], x['phi'], j.eta(), j.phi()) < JET_R:
                cl_raw += rc.et(x['E'], x['eta'])
                cl_cor += rc.et(x['Ec'], x['eta'])
        for k in ('HBHE', 'HF', 'HO'):
            for c in P.cl[k]:
                if rc.dr(c.eta(), c.phi(), j.eta(), j.phi()) < JET_R:
                    cl_raw += rc.et(c.energy(), c.eta())
                    cl_cor += rc.et(c.energy(), c.eta())
        bycell = 0.
        for k, rk in (('ECALUncorrected', 'ECAL'), ('HBHE', 'HBHE'), ('HF', 'HF'), ('HO', 'HO')):
            for i, v in P.fractions(k).items():
                h = P.pfrh[rk][i]
                if P.in_jet(h.detId(), j):
                    bycell += rc.et(h.energy() * sum(f for _, f in v), P.cells[h.detId()]['eta'])
        out.append('%-4s jet: rec-hits %.1f -> PF rec-hits %.1f -> in clusters, by cell %.1f; clusters by position %.1f '
                   '-> corrected %.1f' % (name, rh, pf, bycell, cl_raw, cl_cor))
        L['jet_' + name] = (rh, pf, cl_raw, cl_cor)
    out += ['', '-- 3. Counts', '       rec-hits   PF rec-hits   topological   seeds = clusters']
    out.append('ECAL %10d %13d %13d %13d' % (rows['EB']['n'] + rows['EE']['n'], P.pfrh['ECAL'].size(),
                                            L['topo_ECAL'][0], P.cl['ECALUncorrected'].size()))
    out.append('HBHE %10d %13d %13d %13d   (merged over the depths: %d)' % (
        rows['HB']['n'] + rows['HE']['n'], P.pfrh['HBHE'].size(), L['topo_HBHE'][0], P.cl['HBHE'].size(),
        P.cl['HCAL'].size()))
    out.append('HF   %10d %13d %13s %13d' % (rows['HF']['n'], P.pfrh['HF'].size(), '-', P.cl['HF'].size()))
    out.append('HO   %10d %13d %13s %13d' % (rows['HO']['n'], P.pfrh['HO'].size(), '-', P.cl['HO'].size()))
    out.append('## ledger EB=%.1f EE=%.1f HB=%.1f HE=%.1f HF=%.1f HO=%.2f all_rechits=%.1f all_corrected=%.1f '
               'bjet_ET=%.1f bbarjet_ET=%.1f' % (corE['EB'], corE['EE'], corE['HB'], corE['HE'], corE['HF'], corE['HO'],
                                                 tot[0], tot[3], L['jet_b'][3], L['jet_bbar'][3]))
    with open(path, 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('\n-- 6. Ledger (%s)' % os.path.basename(path))
    print('\n'.join('   ' + x for x in out))


def main():
    reco, celldump, ledger_path = sys.argv[1:4]
    P = PF(reco, celldump)
    fam = SimFamily(P.ev)
    L = {}
    print('== pfClusters_19_PFCluster: the particle-flow rec-hits and clusters of the event 1:1:1, the mixed event')
    for name, j in P.jets.items():
        print('%-4s jet (generator): pt %.1f eta %.3f phi %.3f E %.1f' % (name, j.pt(), j.eta(), j.phi(), j.energy()))
    section1(P, L, fam)
    section2(P, L)
    section3(P, L, fam)
    section4(P, L, fam)
    section5(P, L)
    ledger(P, L, ledger_path)


if __name__ == '__main__':
    main()
