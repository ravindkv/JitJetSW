#!/usr/bin/env python3
"""pfBlocks_20_PFBlock.py: the particle-flow block of the event of the book, step by step (chapter 20, Rule L1).

    python3 pfBlocks_20_PFBlock.py step7_RECO_15_CaloHit.root pftrack_20_PFBlock.root ledger_20_PFBlock.txt \\
        dump_17_Vertex.root > pfblocks_20_PFBlock.txt

Reads with FWLite
  - the RECO file of chapter 15: particleFlowBlock (the blocks, their elements and the distance of every link),
    generalTracks, the clusters of chapter 19 (particleFlowClusterECAL, HCAL, HF, HO, PS), electronGsfTracks,
    particleFlowSuperClusterECAL, muons1stStep, the generator jets of chapter 07 (ak4GenJets)
  - the output of the small job of the chapter (pfTracks_20_PFBlock_cfg.py): pfTrack20, the tracks extrapolated to
    the calorimeters (the trajectory points at ECALShowerMax and at the HCAL entrance and exit, where the links are
    tested)
and prints the numbers of the three steps: the elements (what each importer brings in, and what it leaves out), the
links (how many of each kind, their distances, the test of one track of the b jet worked out), the blocks (their
sizes, their contents, the blocks of the two jets), then writes the ledger: the energy of the elements before and in
the blocks (nothing added or removed), and what the blocks of the two jets hold: the momenta of their tracks against
their calorimeter energy, the input of chapter 21.
The truth of the tracks (section 4) is that of the dump of chapter 17 (dump_17_Vertex.root, tree recoDump/trk: the
tracking particle of every generalTracks index, its collision tpev and crossing tpbx; the signal is 0, 0).
"""
import collections
import math
import sys

import ROOT

from recoCommon import Event, dr, dphi, signal_jets, visible_pt

ROOT.gROOT.SetBatch(True)
T = ROOT.reco.PFBlockElement
TYPES = {int(getattr(T, n)): n for n in ('TRACK', 'PS1', 'PS2', 'ECAL', 'HCAL', 'GSF', 'BREM', 'HFEM', 'HFHAD', 'SC', 'HO')}
ORDER = ['TRACK', 'GSF', 'BREM', 'SC', 'ECAL', 'PS1', 'PS2', 'HCAL', 'HO', 'HFEM', 'HFHAD']
TP = ROOT.reco.PFTrajectoryPoint
SHOWERMAX, HCALIN, HCALOUT, ECALIN = int(TP.ECALShowerMax), int(TP.HCALEntrance), int(TP.HCALExit), int(TP.ECALEntrance)
CONE = 0.4
# the settings of the GeneralTracksImporter in the 2025 job (params_20_PFBlock.txt)
DPT_CUTS = [10, 10, 10, 10, 10, 5]
NHIT_CUTS = [3, 3, 3, 3, 3, 3]
ALGO_INDEX = {'initialStep': 0, 'highPtTripletStep': 0, 'lowPtQuadStep': 0, 'lowPtTripletStep': 0, 'pixelPairStep': 0,
              'jetCoreRegionalStep': 0, 'duplicateMerge': 0, 'ctf': 0, 'detachedQuadStep': 1, 'detachedTripletStep': 1,
              'mixedTripletStep': 2, 'pixelLessStep': 3, 'tobTecStep': 4, 'muonSeededStepInOut': 5,
              'muonSeededStepOutIn': 5}  # every other algorithm: index 5 (PFTrackAlgoTools.cc, default case)


def tname(e):
    return TYPES.get(int(e.type()), '?')


class Elem:
    """One element of a block, with what the chapter needs: kind, position (eta, phi) at the calorimeter, energy or
    momentum, direction at the vertex (tracks), the reference key into its source collection."""

    def __init__(self, e, block, index, pftracks):
        self.kind = tname(e)
        self.block, self.index = block, index
        self.e = 0.
        self.eta = self.phi = None
        self.veta = self.vphi = None
        self.key = -1
        self.flags = []
        if self.kind == 'TRACK':
            tr = e.trackRef()
            self.key = tr.key()
            self.pid = tr.id().id()  # the product the track lives in (generalTracks, or the conversion tracks)
            self.e, self.pt = tr.p(), tr.pt()
            self.veta, self.vphi = tr.eta(), tr.phi()
            self.algo = tr.algoName()
            pf = pftracks.get(self.key)
            self.pf = pf
            if pf is not None and pf.extrapolatedPoint(SHOWERMAX).isValid():
                p = pf.extrapolatedPoint(SHOWERMAX).positionREP()
                self.eta, self.phi = p.eta(), p.phi()
            else:
                p = e.positionAtECALEntrance()
                if p.R() > 0:
                    self.eta, self.phi = p.eta(), p.phi()
            self.hcal = None
            if pf is not None and pf.extrapolatedPoint(HCALIN).isValid():
                p = pf.extrapolatedPoint(HCALIN).positionREP()
                self.hcal = (p.eta(), p.phi())
            if e.muonRef().isNonnull():
                self.flags.append('muon')
            if e.isLinkedToDisplacedVertex():
                self.flags.append('displaced')
            self.conv = e.convRefs().size() > 0
            for flag in ('T_FROM_DISP', 'T_TO_DISP', 'T_FROM_GAMMACONV', 'T_FROM_V0'):
                if e.trackType(getattr(T, flag)):
                    self.flags.append(flag)
        elif self.kind in ('ECAL', 'HCAL', 'HFEM', 'HFHAD', 'HO', 'PS1', 'PS2'):
            c = e.clusterRef()
            self.key = c.key()
            self.e = c.energy()
            self.raw = c.energy()
            if self.kind == 'ECAL':  # the ECAL clusters carry the correction of chapter 19: what particle flow uses
                self.e = c.correctedEnergy()
            self.eta, self.phi = c.eta(), c.phi()  # positionREP() is transient: not filled when read back
            self.cluster = c
        elif self.kind == 'GSF':
            g = e.GsftrackRef()
            self.key = g.key()
            self.e, self.pt = g.p(), g.pt()
            self.veta, self.vphi = g.eta(), g.phi()
            p = e.positionAtECALEntrance()
            self.eta, self.phi = (p.eta(), p.phi()) if p.R() > 0 else (g.eta(), g.phi())
        elif self.kind == 'BREM':
            self.dp = e.DeltaP()  # the momentum the GSF track lost at this point (counted with the GSF track)
            p = e.positionAtECALEntrance()
            self.eta, self.phi = (p.eta(), p.phi()) if p.R() > 0 else (None, None)
        elif self.kind == 'SC':
            s = e.superClusterRef()
            self.key = s.key()
            self.e = s.energy()
            self.eta, self.phi = s.eta(), s.phi()
        # the direction used for the cones: tracks by their momentum at the vertex, the rest by their position
        self.ceta = self.veta if self.veta is not None else self.eta
        self.cphi = self.vphi if self.vphi is not None else self.phi

    def et(self):
        return self.e / math.cosh(self.ceta) if self.ceta is not None else 0.

    def in_cone(self, jet, r=CONE):
        return self.ceta is not None and dr(self.ceta, self.cphi, jet.eta(), jet.phi()) < r


def quantiles(v):
    if not v:
        return '-'
    s = sorted(v)
    return 'min %.4f median %.4f max %.4f' % (s[0], s[len(s) // 2], s[-1])


def sigma_had(p, lost):
    return math.sqrt(1.20 ** 2 / p + 0.06 ** 2) / (1. + lost)


class Blocks:
    """The blocks of the event: B.elems (every element, Elem), B.byblock[i] (the elements of block i), B.links
    {(kind1, kind2): [distance]}, B.pairs [(block, i, j, distance)], B.linked[(block, i)][kind] = [(distance, Elem)]."""


def load(reco, pfpath):
    B = Blocks()
    B.ev = Event(reco)
    B.pfev = Event(pfpath)
    B.jets = signal_jets(B.ev)
    B.pftracks = {t.trackRef().key(): t for t in B.pfev.get('vector<reco::PFRecTrack>', 'pfTrack20')}
    B.blocks = B.ev.get('vector<reco::PFBlock>', 'particleFlowBlock')
    B.tracks = B.ev.get('vector<reco::Track>', 'generalTracks')
    B.elems, B.byblock = [], []
    for ib, b in enumerate(B.blocks):
        els = b.elements()
        row = [Elem(els[i], ib, i, B.pftracks) for i in range(els.size())]
        B.elems.extend(row)
        B.byblock.append(row)
    B.links = collections.defaultdict(list)
    B.pairs = []
    B.linked = collections.defaultdict(lambda: collections.defaultdict(list))
    for ib, b in enumerate(B.blocks):
        n = b.elements().size()
        if n < 2:
            continue
        ld = b.linkData()
        row = B.byblock[ib]
        for i in range(n):
            for j in range(i + 1, n):
                d = b.dist(i, j, ld)
                if d < 0:
                    continue
                a, c = row[i], row[j]
                k = tuple(sorted((a.kind, c.kind), key=ORDER.index))
                B.links[k].append(d)
                B.pairs.append((ib, i, j, d))
                B.linked[(ib, i)][c.kind].append((d, c))
                B.linked[(ib, j)][a.kind].append((d, a))
    return B


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    reco, pfpath, ledger_path, truthpath = sys.argv[1:5]
    B = load(reco, pfpath)
    ev, jets, blocks, tracks, pftracks = B.ev, B.jets, B.blocks, B.tracks, B.pftracks
    elems, byblock = B.elems, B.byblock
    print('== pfBlocks_20_PFBlock: the particle-flow block of the event 1:1:1, the mixed event')
    for name in ('bbar', 'b'):
        j = jets[name]
        print('%-4s jet (generator): pt %.1f eta %.3f phi %.3f E %.1f, visible pt %.1f' %
              (name, j.pt(), j.eta(), j.phi(), j.energy(), visible_pt(j)))
    kinds = collections.Counter(x.kind for x in elems)
    energy = collections.Counter()
    for x in elems:
        energy[x.kind] += x.e

    print('\n-- 1. The elements (step 1): what the importers of particleFlowBlock bring in')
    print('   %d elements in %d blocks' % (len(elems), blocks.size()))
    print('   kind     count    sum E or |p| [GeV]   sum E_T or pT [GeV]   in the b jet  in the bbar jet (Delta R < 0.4)')
    for k in ORDER:
        sel = [x for x in elems if x.kind == k]
        if not sel:
            continue
        sum_et = sum((x.pt if hasattr(x, 'pt') else x.et()) for x in sel)
        nb = sum(1 for x in sel if x.in_cone(jets['b']))
        nbb = sum(1 for x in sel if x.in_cone(jets['bbar']))
        print('   %-6s %7d  %18.2f  %20.2f  %12d  %14d' % (k, len(sel), energy[k], sum_et, nb, nbb))

    # the sources, to show that every cluster of chapter 19 and every good track is imported once
    src = {'ECAL': 'particleFlowClusterECAL', 'HCAL': 'particleFlowClusterHCAL', 'HO': 'particleFlowClusterHO',
           'PS': 'particleFlowClusterPS'}
    print('   the sources (chapter 19 and 16): every cluster is imported once')
    for k, lab in src.items():
        coll = ev.get('vector<reco::PFCluster>', lab)
        n_el = kinds[k] if k != 'PS' else kinds['PS1'] + kinds['PS2']
        e_el = energy[k] if k != 'PS' else energy['PS1'] + energy['PS2']
        print('     %-26s %5d clusters %10.2f GeV | elements %5d %10.2f GeV%s' %
              (lab, coll.size(), sum((c.correctedEnergy() if k == 'ECAL' else c.energy()) for c in coll), n_el, e_el,
               ' (corrected; raw %.2f)' % sum(c.energy() for c in coll) if k == 'ECAL' else ''))
    hf = ev.get('vector<reco::PFCluster>', 'particleFlowClusterHF')
    print('     %-26s %5d clusters %10.2f GeV | elements HFEM %d + HFHAD %d = %d, %10.2f GeV' %
          ('particleFlowClusterHF', hf.size(), sum(c.energy() for c in hf), kinds['HFEM'], kinds['HFHAD'],
           kinds['HFEM'] + kinds['HFHAD'], energy['HFEM'] + energy['HFHAD']))

    # the tracks: generalTracks -> high purity -> the pT-resolution test of GeneralTracksImporter
    hp = ROOT.reco.TrackBase.qualityByName('highPurity')
    gt_pid = collections.Counter(x.pid for x in elems if x.kind == 'TRACK').most_common(1)[0][0]
    imported = {x.key for x in elems if x.kind == 'TRACK' and x.pid == gt_pid}
    n_hp = 0
    rejected = []
    algo_in = collections.Counter()
    for i, t in enumerate(tracks):
        if not t.quality(hp):
            continue
        n_hp += 1
        if i in imported:
            algo_in[t.algoName()] += 1
            continue
        lost = t.numberOfLostHits()
        idx = ALGO_INDEX.get(t.algoName(), 5)
        sh = sigma_had(t.p(), lost)
        r, nl = t.ptError() / t.pt(), t.hitPattern().trackerLayersWithMeasurement()
        why = ' and '.join(w for w, bad in (('resolution', r > DPT_CUTS[idx] * sh), ('layers', nl < NHIT_CUTS[idx])) if bad)
        rejected.append('track %d: algo %s, p %.2f GeV, pT %.2f, dpT/pT %.3f %s %g x sigma_had %.3f = %.3f; '
                        'layers with hits %d (cut %d); lost hits %d; fails: %s' %
                        (i, t.algoName(), t.p(), t.pt(), r, '>' if r > DPT_CUTS[idx] * sh else '<', DPT_CUTS[idx], sh,
                         DPT_CUTS[idx] * sh, nl, NHIT_CUTS[idx], lost, why))
    sum_hp_p = sum(t.p() for i, t in enumerate(tracks) if t.quality(hp))
    print('   generalTracks %d (sum |p| %.2f GeV), of high purity %d (sum |p| %.2f GeV), imported %d (sum |p| %.2f GeV)' %
          (tracks.size(), sum(t.p() for t in tracks), n_hp, sum_hp_p, kinds['TRACK'], energy['TRACK']))
    convlegs = [x for x in elems if x.kind == 'TRACK' and x.pid == gt_pid and not tracks[x.key].quality(hp)]
    print('   not imported, high purity: %d (sum |p| %.2f GeV); imported, not of high purity: %d (sum |p| %.2f GeV: '
          'legs of conversions, ConversionTrackImporter)' % (len(rejected), sum(float(r.split('p ')[1].split(' GeV')[0])
                                                              for r in rejected), len(convlegs),
                                                              sum(x.e for x in convlegs)))
    for r in rejected:
        print('     ' + r)
    print('   imported tracks by iteration: ' + ', '.join('%s %d' % kv for kv in algo_in.most_common()))
    flags = collections.Counter(f for x in elems if x.kind == 'TRACK' for f in x.flags)
    print('   tracks flagged: ' + ', '.join('%s %d' % kv for kv in sorted(flags.items())))
    for x in elems:
        if x.kind == 'TRACK' and 'muon' in x.flags:
            print('     muon track: p %.2f pT %.2f eta %.3f phi %.3f' % (x.e, x.pt, x.veta, x.vphi))

    # the extrapolation (pfTrack): which tracks reach the ECAL and the HCAL
    n_sm = sum(1 for x in elems if x.kind == 'TRACK' and x.pf is not None and x.pf.extrapolatedPoint(SHOWERMAX).isValid())
    n_hin = sum(1 for x in elems if x.kind == 'TRACK' and x.hcal is not None)
    notpf = [x for x in elems if x.kind == 'TRACK' and x.pf is None]
    print('   pfTrack20 (the small job): %d PFRecTrack; imported tracks not among them: %d (%s)' %
          (len(pftracks), len(notpf), '; '.join('track %d of product %d (generalTracks: %d) %s, pT %.2f, conversion %s, flags %s' %
                                                (x.key, x.pid, gt_pid, x.algo, x.pt, x.conv, ' '.join(x.flags))
                                                for x in notpf)))

    maxd = 0.
    for x in elems:
        if x.kind != 'TRACK' or x.pf is None:
            continue
        a = x.pf.extrapolatedPoint(ECALIN)
        if a.isValid():
            p = blocks[x.block].elements()[x.index].positionAtECALEntrance()
            maxd = max(maxd, math.sqrt((p.x() - a.position().x()) ** 2 + (p.y() - a.position().y()) ** 2 +
                                       (p.z() - a.position().z()) ** 2))
    print('   check: the ECAL entrance of pfTrack20 against the one the block elements carry: largest difference %.2e cm'
          % maxd)
    print('   tracks with a point at ECALShowerMax: %d of %d; at the HCAL entrance: %d' % (n_sm, kinds['TRACK'], n_hin))
    lost = sorted((x for x in elems if x.kind == 'TRACK' and not (x.pf and x.pf.extrapolatedPoint(SHOWERMAX).isValid())),
                  key=lambda x: -x.pt)
    if lost:
        print('   tracks that do not reach ECALShowerMax: %d, pT max %.3f GeV, median %.3f GeV' %
              (len(lost), lost[0].pt, sorted(x.pt for x in lost)[len(lost) // 2]))
    reach = [x.pt for x in elems if x.kind == 'TRACK' and x.pf and x.pf.extrapolatedPoint(SHOWERMAX).isValid()
             and abs(x.veta) < 1.0]
    print('   in the barrel (|eta| < 1): the smallest pT that reaches ECALShowerMax %.3f GeV' % (min(reach) if reach else 0))

    gsf = [x for x in elems if x.kind == 'GSF']
    for x in gsf:
        print('   GSF track: p %.2f pT %.2f eta %.3f phi %.3f, %d brems in its block' %
              (x.e, x.pt, x.veta, x.vphi, sum(1 for y in byblock[x.block] if y.kind == 'BREM')))
    for x in elems:
        if x.kind == 'SC':
            print('   supercluster: E %.2f eta %.3f phi %.3f (E_T %.2f)' % (x.e, x.eta, x.phi, x.et()))
    scs = [sc for inst in ('particleFlowSuperClusterECALBarrel', 'particleFlowSuperClusterECALEndcapWithPreshower')
           for sc in ev.get('vector<reco::SuperCluster>', 'particleFlowSuperClusterECAL:' + inst)]
    print('   particleFlowSuperClusterECAL: %d superclusters, E_T %s GeV; above E_T 10 GeV (the cut of the '
          'SuperClusterImporter, with H/E < 0.5): %s' %
          (len(scs), ', '.join('%.2f' % (sc.energy() / math.cosh(sc.eta())) for sc in scs),
           ', '.join('E %.2f eta %.3f' % (sc.energy(), sc.eta()) for sc in scs
                     if sc.energy() / math.cosh(sc.eta()) > 10) or 'none'))
    print('   (the superclusters among the elements are those of the ECAL-driven GSF tracks, brought by the GSFTrackImporter)')

    # -------------------------------------------------------------------------------------------- the links
    links, pairs, linked = B.links, B.pairs, B.linked
    print('\n-- 2. The links (step 2): every pair of elements of a block with a link, and its distance')
    print('   %d links' % len(pairs))
    print('   link          count   distance (Delta R in eta-phi; HFEM:HFHAD in cm; TRACK:TRACK 1)')
    for k in sorted(links, key=lambda k: -len(links[k])):
        print('   %-12s %6d   %s' % ('%s:%s' % k, len(links[k]), quantiles(links[k])))

    tk = [x for x in elems if x.kind == 'TRACK']
    def nlink(x, kind):
        return len(linked[(x.block, x.index)].get(kind, []))
    cls = collections.Counter()
    for x in tk:
        e_, h_ = nlink(x, 'ECAL') > 0, nlink(x, 'HCAL') > 0
        cls[('ECAL+HCAL' if e_ and h_ else 'ECAL only' if e_ else 'HCAL only' if h_ else 'no calorimeter')] += 1
    print('   the tracks: ' + ', '.join('%s %d' % kv for kv in cls.most_common()))
    for lo, hi in ((0, 1), (1, 3), (3, 10), (10, 1e9)):
        sel = [x for x in tk if lo <= x.pt < hi]
        if sel:
            nc = sum(1 for x in sel if nlink(x, 'ECAL') + nlink(x, 'HCAL') > 0)
            print('     pT %4.0f-%-4s %4d tracks, %4d linked to a calorimeter (%.0f%%)' %
                  (lo, '%g' % hi if hi < 1e9 else 'inf', len(sel), nc, 100. * nc / len(sel)))
    ne = collections.Counter(nlink(x, 'ECAL') for x in tk)
    nh = collections.Counter(nlink(x, 'HCAL') for x in tk)
    print('   ECAL links per track: ' + ', '.join('%d: %d' % kv for kv in sorted(ne.items())))
    print('   HCAL links per track: ' + ', '.join('%d: %d' % kv for kv in sorted(nh.items())) +
          ' (nMaxHcalLinksPerTrack = 1: the nearest only, unless the track comes from a displaced vertex)')
    for x in tk:
        if nlink(x, 'HCAL') > 1:
            print('     track p %.2f pT %.2f eta %.3f, %d HCAL links, flags: %s; block of %d elements' %
                  (x.e, x.pt, x.veta, nlink(x, 'HCAL'), ' '.join(x.flags), len(byblock[x.block])))
    for kind in ('ECAL', 'HCAL', 'HFEM', 'HFHAD', 'HO'):
        cl = [x for x in elems if x.kind == kind]
        if not cl:
            continue
        nt = sum(1 for x in cl if nlink(x, 'TRACK') + nlink(x, 'GSF') > 0)
        et = sum(x.e for x in cl if nlink(x, 'TRACK') + nlink(x, 'GSF') > 0)
        print('   %-5s clusters linked to a track: %4d of %4d, %9.2f of %9.2f GeV' %
              (kind, nt, len(cl), et, sum(x.e for x in cl)))
    hfe = [x for x in elems if x.kind == 'HFEM']
    print('   HF: HFEM clusters with an HFHAD partner %d of %d; HFHAD with an HFEM partner %d of %d' %
          (sum(1 for x in hfe if nlink(x, 'HFHAD') > 0), len(hfe),
           sum(1 for x in elems if x.kind == 'HFHAD' and nlink(x, 'HFEM') > 0), kinds['HFHAD']))
    ecal25 = [x for x in elems if x.kind == 'ECAL' and abs(x.eta) > 2.5]
    print('   ECAL clusters beyond |eta| = 2.5 (the only ones the ECAL:HCAL linker may link): %d; ECAL:HCAL links: %d' %
          (len(ecal25), len(links.get(('ECAL', 'HCAL'), []))))

    # the worked example: the most energetic track of the b jet
    bj = jets['b']
    cand = sorted((x for x in tk if x.in_cone(bj)), key=lambda x: -x.e)
    print('   the tracks of the b jet (direction within Delta R < 0.4), by momentum:')
    for x in cand[:12]:
        el = sorted(linked[(x.block, x.index)].get('ECAL', []), key=lambda t: t[0])
        hl = linked[(x.block, x.index)].get('HCAL', [])
        print('     p %6.2f pT %6.2f eta %6.3f phi %6.3f | ECAL %s | HCAL %s %s' %
              (x.e, x.pt, x.veta, x.vphi,
               ', '.join('%.2f GeV at %.4f' % (c.e, d) for d, c in el) or '-',
               ', '.join('%.2f GeV at %.4f' % (c.e, d) for d, c in hl) or '-', ' '.join(x.flags)))
    if cand:
        x = cand[0]
        pf = x.pf
        print('   worked example: the track of p %.2f GeV (pT %.2f), charge %d' % (x.e, x.pt, tracks[x.key].charge()))
        ca = pf.extrapolatedPoint(0)
        print('     %-15s z %.3f cm, momentum %.2f GeV (eta %.4f, phi %.4f)' %
              ('ClosestApproach', ca.position().z(), ca.momentum().P(), ca.momentum().Eta(), ca.momentum().Phi()))
        for lay, name in ((ECALIN, 'ECALEntrance'), (SHOWERMAX, 'ECALShowerMax'),
                          (HCALIN, 'HCALEntrance'), (HCALOUT, 'HCALExit')):
            p = pf.extrapolatedPoint(lay)
            if p.isValid():
                print('     %-15s eta %7.4f phi %7.4f  R %6.1f cm  z %7.1f cm' %
                      (name, p.positionREP().eta(), p.positionREP().phi(), p.position().Rho(), p.position().z()))
        p1, p2 = pf.extrapolatedPoint(ECALIN), pf.extrapolatedPoint(SHOWERMAX)
        if p1.isValid() and p2.isValid():
            print('     ECALShowerMax - ECALEntrance: %.2f cm (0.89 cm x (7.3 + ln %.2f) = %.2f cm, not behind the preshower)' %
                  ((p2.position() - p1.position()).R(), x.e, 0.89 * (7.3 + math.log(x.e))))
        for d, c in sorted(linked[(x.block, x.index)].get('ECAL', []), key=lambda t: t[0]):
            cl = c.cluster
            fr = cl.recHitFractions()
            print('     linked ECAL cluster: E %.2f GeV, eta %.4f phi %.4f, %d crystals, layer %d; distance %.4f '
                  '(= Delta R from the point at ECALShowerMax: %.4f)' %
                  (c.e, c.eta, c.phi, fr.size(), cl.layer(), d, dr(x.eta, x.phi, c.eta, c.phi)))
            n = fr.size()
            f = min(1., x.pt / 2.)
            if cl.layer() == -1:  # barrel: PFLayer::ECAL_BARREL = -1
                print('       barrel test: |deta|, |dphi| to a crystal < its size x (2 + 1/(%d x %.2f))/2 = %.3f x size' %
                      (n, f, (2. + 1. / (n * f)) / 2.))
            else:
                print('       endcap test: the point inside a crystal whose corners are pushed out by (1 + 0.5/%d/%.2f) = '
                      '%.3f times their distance from its centre' % (n, f, 1. + 0.5 / n / f))
        for d, c in linked[(x.block, x.index)].get('HCAL', []):
            hin, hout = pf.extrapolatedPoint(HCALIN), pf.extrapolatedPoint(HCALOUT)
            deta = hout.positionREP().eta() - hin.positionREP().eta()
            dph = dphi(hout.positionREP().phi(), hin.positionREP().phi())
            n = c.cluster.recHitFractions().size()
            print('     linked HCAL cluster: E %.2f GeV, eta %.4f phi %.4f, %d cells; distance %.4f, from the point a tenth '
                  'of the way from the entrance to the exit (eta %.4f, phi %.4f)' %
                  (c.e, c.eta, c.phi, n, d, hin.positionREP().eta() + 0.1 * deta, hin.positionREP().phi() + 0.1 * dph))
            print('       HCAL test: |deta| < (cell x (1.5 + 0.5/%d) + 0.2 x %.4f)/2, |dphi| < (cell x (1.5 + 0.5/%d) + '
                  '0.2 x %.4f)/2' % (n, abs(deta), n, abs(dph)))

    # -------------------------------------------------------------------------------------------- the blocks
    print('\n-- 3. The blocks (step 3): the elements joined by their links')
    sizes = collections.Counter(len(r) for r in byblock)
    print('   %d blocks; by size: %s' % (blocks.size(), ', '.join('%d: %d' % kv for kv in sorted(sizes.items()))))

    def composition(row):
        k = collections.Counter(x.kind for x in row)
        t = k['TRACK'] + k['GSF']
        e = k['ECAL'] + k['SC']
        h = k['HCAL'] + k['HO']
        f = k['HFEM'] + k['HFHAD']
        p = k['PS1'] + k['PS2']
        if f and not (t or e or h):
            return 'HF only'
        if p and not (t or e or h or f):
            return 'preshower only'
        if t and e and h:
            return 'tracks + ECAL + HCAL'
        if t and e:
            return 'tracks + ECAL'
        if t and h:
            return 'tracks + HCAL'
        if t:
            return 'tracks only'
        if e and h:
            return 'ECAL + HCAL'
        if e:
            return 'ECAL only'
        if h:
            return 'HCAL only'
        return 'other'
    comp = collections.Counter()
    compE = collections.Counter()
    for r in byblock:
        c = composition(r)
        comp[c] += 1
        compE[c] += sum(x.e for x in r if x.kind not in ('PS1', 'PS2', 'BREM', 'SC'))
    print('   by content (count, sum of track |p| and cluster E without PS/BREM/SC):')
    for c, n in comp.most_common():
        print('     %-22s %5d  %10.2f GeV' % (c, n, compE[c]))
    big = sorted(range(len(byblock)), key=lambda i: -len(byblock[i]))[:6]
    print('   the largest blocks:')
    for i in big:
        r = byblock[i]
        k = collections.Counter(x.kind for x in r)
        etas = [x.eta for x in r if x.eta is not None and x.kind in ('HCAL', 'ECAL')]
        hc = [x for x in r if x.kind == 'HCAL']
        print('     block %4d: %3d elements (%s); HCAL clusters %d, %.1f GeV, |eta| %.2f-%.2f; tracks %d, sum p %.1f GeV' %
              (i, len(r), ', '.join('%s %d' % kv for kv in sorted(k.items(), key=lambda kv: ORDER.index(kv[0]))),
               len(hc), sum(x.e for x in hc), min(abs(e) for e in etas) if etas else 0,
               max(abs(e) for e in etas) if etas else 0, k['TRACK'], sum(x.e for x in r if x.kind == 'TRACK')))
    # the HCAL clusters with many tracks: the rings of chapter 19
    for i in big[:3]:
        r = byblock[i]
        for x in sorted((x for x in r if x.kind == 'HCAL'), key=lambda x: -x.e)[:2]:
            print('       HCAL cluster of block %d: E %.1f GeV, eta %.3f, %d cells, %d tracks linked' %
                  (i, x.e, x.eta, x.cluster.recHitFractions().size(), nlink(x, 'TRACK')))

    # the blocks of the two jets
    jet_blocks = {}
    for name in ('b', 'bbar'):
        j = jets[name]
        ids = sorted({x.block for x in elems if x.in_cone(j) and x.kind not in ('PS1', 'PS2', 'BREM')})
        jet_blocks[name] = ids
        print('   the blocks of the %s jet (an element within Delta R < 0.4: tracks by direction, clusters by position): %d'
              % (name, len(ids)))
        tot = collections.Counter()
        for i in sorted(ids, key=lambda i: -sum(x.e for x in byblock[i] if x.in_cone(j))):
            r = byblock[i]
            k = collections.Counter(x.kind for x in r)
            sp = sum(x.e for x in r if x.kind in ('TRACK', 'GSF'))
            se = sum(x.e for x in r if x.kind == 'ECAL')
            sh = sum(x.e for x in r if x.kind == 'HCAL')
            sf = sum(x.e for x in r if x.kind in ('HFEM', 'HFHAD'))
            inc = sum(1 for x in r if x.in_cone(j) and x.kind not in ('PS1', 'PS2', 'BREM'))
            tot['p'] += sp
            tot['ecal'] += se
            tot['hcal'] += sh
            tot['hf'] += sf
            if len(r) > 40:
                print('     block %4d: %3d elements, %d in the cone: one of the large blocks above (tracks sum p %.1f, '
                      'ECAL %.1f, HCAL %.1f GeV)' % (i, len(r), inc, sp, se, sh))
                continue
            print('     block %4d: %2d elements (%s), %d in the cone; tracks p %.2f, ECAL %.2f, HCAL %.2f, HF %.2f GeV' %
                  (i, len(r), ', '.join('%s %d' % kv for kv in sorted(k.items(), key=lambda kv: ORDER.index(kv[0]))),
                   inc, sp, se, sh, sf))
        print('     sum over these blocks: tracks %.2f, ECAL %.2f, HCAL %.2f, HF %.2f GeV' %
              (tot['p'], tot['ecal'], tot['hcal'], tot['hf']))

    # -------------------------------------------------------------------------------------------- 4. the truth
    print('\n-- 4. The truth of the tracks (the dump of chapter 17: the collision of the tracking particle of each track)')
    tf = ROOT.TFile.Open(truthpath)
    truth = {}
    for e in tf.Get('recoDump/trk'):
        if e.frac > 0:  # frac 0: no tracking particle (the other fields are then 0)
            truth[int(e.idx)] = (int(e.tpev), int(e.tpbx), int(e.tppdg), float(e.tppt))
    tf.Close()

    def origin(x):
        tp = truth.get(x.key) if x.kind == 'TRACK' and x.pid == gt_pid else None
        if tp is None or tp[0] < 0:
            return 'no particle'
        return 'signal' if tp[:2] == (0, 0) else 'pileup'

    jb = jets['b']
    cone = [x for x in elems if x.kind == 'TRACK' and dr(x.veta, x.vphi, jb.eta(), jb.phi()) < CONE]
    by = collections.defaultdict(list)
    for x in cone:
        by[origin(x)].append(x)
    print('   the tracks of the b jet (direction within Delta R < 0.4): %d, %s' %
          (len(cone), ', '.join('%s %d (pT %.2f GeV)' % (k, len(v), sum(x.pt for x in v)) for k, v in sorted(by.items()))))
    for x in sorted(cone, key=lambda x: -x.e)[:12]:
        tp = truth.get(x.key)
        print('     p %6.2f pT %5.2f: %-11s collision %3s, pdg %5s, true pT %5.2f; its block %3d elements' %
              (x.e, x.pt, origin(x), tp[0] if tp else '-', tp[2] if tp else '-', tp[3] if tp else 0., len(byblock[x.block])))
    nsig = nmix = 0
    for r in byblock:
        o = {origin(x) for x in r if x.kind == 'TRACK'}
        nsig += 'signal' in o
        nmix += 'signal' in o and 'pileup' in o
    print('   blocks with a track of the signal: %d; with tracks of the signal and of a pileup collision: %d' % (nsig, nmix))
    ids = {x.block for x in elems if x.in_cone(jb) and x.kind not in ('PS1', 'PS2', 'BREM')}
    mixed = sorted((len(byblock[i]), i) for i in ids if {'signal', 'pileup'} <= {origin(x) for x in byblock[i] if x.kind == 'TRACK'})
    print('   the blocks of the b jet with tracks of the signal and of pileup: %d of %d (%s)' %
          (len(mixed), len(ids), ', '.join('block %d: %d elements' % (i, n) for n, i in mixed)))
    def links_of(x):
        return ', '.join('%s %.2f at %.4f' % (c.kind, c.e, d) for k, lst in sorted(linked[(x.block, x.index)].items())
                         if k not in ('BREM', 'PS1', 'PS2') for d, c in sorted(lst, key=lambda t: t[0])) or 'none'

    print('   the blocks of the b jet with tracks of the signal (at most 40 elements): each track, its truth, its links')
    for i in sorted(ids, key=lambda i: -len(byblock[i])):
        r = byblock[i]
        if len(r) > 40 or 'signal' not in {origin(x) for x in r if x.kind == 'TRACK'}:
            continue
        print('     block %d (%d elements; ECAL %s; HCAL %s GeV)' %
              (i, len(r), ', '.join('%.2f' % x.e for x in r if x.kind == 'ECAL') or '-',
               ', '.join('%.2f' % x.e for x in r if x.kind == 'HCAL') or '-'))
        for x in r:
            if x.kind == 'TRACK':
                tp = truth.get(x.key)
                print('       track p %6.2f pT %5.2f: %-11s collision %3s pdg %5s | links: %s' %
                      (x.e, x.pt, origin(x), tp[0] if tp else '-', tp[2] if tp else '-', links_of(x)))
    print('   the tracks of the b jet above pT 3 GeV without a calorimeter link: the nearest clusters')
    for x in cone:
        if x.pt < 3 or any(k in linked[(x.block, x.index)] for k in ('ECAL', 'HCAL')):
            continue
        near = []
        for k, pt in (('ECAL', (x.eta, x.phi)), ('HCAL', x.hcal)):
            if pt and pt[0] is not None:
                d, c = min((dr(pt[0], pt[1], c.eta, c.phi), c) for c in elems if c.kind == k)
                near.append('%s %.2f GeV at Delta R %.3f from its point' % (k, c.e, d))
        print('     track p %.2f pT %.2f (%s): %s' % (x.e, x.pt, origin(x), '; '.join(near)))
    win = [x for x in cone if 1.48 < abs(x.veta) < 3.0]
    hard = [x for x in win if x.pt > 1.]
    print('   the tracks of the b jet with 1.48 < |eta| < 3.0 (the window of the HGCAL linking of Phase-2): %d of %d; '
          'pT > 1 GeV: %d (pT %.2f GeV), below: %d (pT %.2f GeV)' %
          (len(win), len(cone), len(hard), sum(x.pt for x in hard), len(win) - len(hard),
           sum(x.pt for x in win if x.pt <= 1.)))

    # -------------------------------------------------------------------------------------------- the ledger
    ecal_in = sum(c.correctedEnergy() for c in ev.get('vector<reco::PFCluster>', 'particleFlowClusterECAL'))
    ecal_raw = sum(c.energy() for c in ev.get('vector<reco::PFCluster>', 'particleFlowClusterECAL'))
    hcal_in = sum(c.energy() for c in ev.get('vector<reco::PFCluster>', 'particleFlowClusterHCAL'))
    ho_in = sum(c.energy() for c in ev.get('vector<reco::PFCluster>', 'particleFlowClusterHO'))
    hf_in = sum(c.energy() for c in hf)
    ps_in = sum(c.energy() for c in ev.get('vector<reco::PFCluster>', 'particleFlowClusterPS'))
    once = len({(x.kind, x.key) for x in elems if x.key >= 0}) == sum(1 for x in elems if x.key >= 0)
    with open(ledger_path, 'w') as L:
        L.write('== ledger_20_PFBlock: the elements of particle flow and their blocks, event 1:1:1, the mixed event\n\n')
        L.write('-- 1. Energy [GeV]: the inputs (chapters 16, 19) -> the elements of the blocks; nothing is added or removed\n')
        L.write('                    inputs        elements      change\n')
        rows = [('tracks |p|', sum_hp_p, energy['TRACK'], 'high-purity generalTracks; %d not imported' % len(rejected)),
                ('ECAL', ecal_in, energy['ECAL'], 'particleFlowClusterECAL, corrected energy; raw %.2f' % ecal_raw),
                ('HCAL', hcal_in, energy['HCAL'], 'particleFlowClusterHCAL'),
                ('HF', hf_in, energy['HFEM'] + energy['HFHAD'], 'particleFlowClusterHF'),
                ('HO', ho_in, energy['HO'], 'particleFlowClusterHO'),
                ('PS', ps_in, energy['PS1'] + energy['PS2'], 'particleFlowClusterPS')]
        for name, a, b, note in rows:
            L.write('%-14s %14.2f %14.2f %10.2f   (%s)\n' % (name, a, b, b - a, note))
        cal_in = ecal_in + hcal_in + hf_in + ho_in
        cal_el = energy['ECAL'] + energy['HCAL'] + energy['HFEM'] + energy['HFHAD'] + energy['HO']
        L.write('%-14s %14.2f %14.2f %10.2f\n' % ('calorimeters', cal_in, cal_el, cal_el - cal_in))
        L.write('every element in exactly one block: %s; GSF tracks %d (p %.2f GeV) and superclusters %d (E %.2f GeV) are '
                'second views of tracks and ECAL clusters already counted\n' %
                (once, kinds['GSF'], energy['GSF'], kinds['SC'], energy['SC']))
        L.write('\n-- 2. The blocks: %d, %d with one element; links %d\n' % (blocks.size(), sizes[1], len(pairs)))
        for c, n in comp.most_common():
            L.write('   %-22s %5d  %10.2f GeV\n' % (c, n, compE[c]))
        L.write('\n-- 3. The blocks of the two jets: the momenta of their tracks against their calorimeter energy [GeV]\n')
        L.write('          blocks  tracks |p|    ECAL     HCAL      HF   | in the cone: tracks pT   calo E_T   | generator pT (visible)\n')
        for name in ('b', 'bbar'):
            j = jets[name]
            r = [x for i in jet_blocks[name] for x in byblock[i]]
            small = [x for i in jet_blocks[name] if len(byblock[i]) <= 40 for x in byblock[i]]
            sp = sum(x.e for x in small if x.kind in ('TRACK',))
            se = sum(x.e for x in small if x.kind == 'ECAL')
            sh = sum(x.e for x in small if x.kind == 'HCAL')
            sf = sum(x.e for x in small if x.kind in ('HFEM', 'HFHAD'))
            cpt = sum(x.pt for x in elems if x.kind == 'TRACK' and x.in_cone(j))
            cet = sum(x.et() for x in elems if x.kind in ('ECAL', 'HCAL', 'HFEM', 'HFHAD', 'HO') and x.in_cone(j))
            L.write('%-4s jet %6d %10.2f %8.2f %8.2f %8.2f   | %21.2f %10.2f   | %.1f (%.1f)\n' %
                    (name, len(jet_blocks[name]), sp, se, sh, sf, cpt, cet, j.pt(), visible_pt(j)))
        L.write('(blocks: those with an element in the cone, without the large blocks of more than 40 elements; '
                'tracks by their direction at the vertex, clusters by their position)\n')
        L.write('## ledger tracks=%.2f ecal=%.2f hcal=%.2f hf=%.2f ho=%.3f blocks=%d links=%d\n' %
                (energy['TRACK'], energy['ECAL'], energy['HCAL'], energy['HFEM'] + energy['HFHAD'], energy['HO'],
                 blocks.size(), len(pairs)))


if __name__ == '__main__':
    main()
