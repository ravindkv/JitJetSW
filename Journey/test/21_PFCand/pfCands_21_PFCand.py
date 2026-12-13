#!/usr/bin/env python3
"""pfCands_21_PFCand.py: the particle-flow candidates of the event of the book, ingredient by ingredient (chapter 21).

    python3 pfCands_21_PFCand.py step7_RECO_15_CaloHit.root pftrack_20_PFBlock.root dump_17_Vertex.root \\
        ledger_21_PFCand.txt > pfcands_21_PFCand.txt

Reads with FWLite
  - the RECO file of chapter 15: particleFlow (the PF candidates: PFLinker on particleFlowTmp, the output of PFProducer),
    particleFlowEGamma, gedGsfElectrons, gedPhotons, muons1stStep, genParticles, ak4GenJets; the blocks of chapter 20
    (particleFlowBlock, through load() of test/20_PFBlock/pfBlocks_20_PFBlock.py, with the pfTrack job of chapter 20)
  - the track dump of chapter 17 (the collision and the particle of each track)
and prints the numbers of the subsections: the candidates; muons and electrons; charged hadrons (the track against the
calorimeter, the tracks that are dropped); the calibration of the hadron energy; photons and neutral hadrons; the HF;
then writes the ledger: the energy of the elements (chapter 20) against the energy of the candidates, by kind, and the
two jets against the stable particles of the signal in their cones.
Each candidate is tied to its elements by elementsInBlocks() (block key, element index).
"""
import collections
import math
import os
import sys

import ROOT

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '20_PFBlock'))
from recoCommon import dr, visible_pt  # noqa: E402
from pfBlocks_20_PFBlock import load, CONE  # noqa: E402

NAMES = {0: 'X', 1: 'h', 2: 'e', 3: 'mu', 4: 'gamma', 5: 'h0', 6: 'h_HF', 7: 'egamma_HF'}
ORDER = ['h', 'e', 'mu', 'gamma', 'h0', 'h_HF', 'egamma_HF']
CHARGED = ('h', 'e', 'mu')
STEP45 = ('pixelLessStep', 'tobTecStep')  # PFTrackAlgoTools::step45 (with jetCoreRegionalStep, not in 2025 offline)


def region(eta):
    a = abs(eta)
    return '|eta|<1.48' if a < 1.48 else '1.48-2.5' if a < 2.5 else '2.5-3.0' if a < 3.0 else '>3.0'


class Cands:
    """The PF candidates with their elements, and the inverse map element -> candidates."""

    def __init__(self, B):
        self.B = B
        self.pf = B.ev.get('vector<reco::PFCandidate>', 'particleFlow')
        self.kind = [NAMES[p.particleId()] for p in self.pf]
        self.elems = []  # per candidate: list of (block, index)
        self.of = collections.defaultdict(list)  # (block, index) -> candidates
        for i, p in enumerate(self.pf):
            eib = p.elementsInBlocks()
            el = [(eib[k].first.key(), eib[k].second) for k in range(eib.size())]
            self.elems.append(el)
            for e in el:
                self.of[e].append(i)
        self.by_block = collections.defaultdict(list)
        for i, el in enumerate(self.elems):
            for b in sorted({e[0] for e in el}):
                self.by_block[b].append(i)

    def owner(self, x):
        """The charged candidate made from a track element, or None."""
        for i in self.of.get((x.block, x.index), []):
            if self.kind[i] in CHARGED and self.pf[i].trackRef().isNonnull() and self.pf[i].trackRef().key() == x.key:
                return i
        return None


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    reco, pfpath, truthpath, ledger_path = sys.argv[1:5]
    B = load(reco, pfpath)
    C = Cands(B)
    ev, pf, jets, elems = B.ev, C.pf, B.jets, B.elems
    gt_pid = collections.Counter(x.pid for x in elems if x.kind == 'TRACK').most_common(1)[0][0]
    tf = ROOT.TFile.Open(truthpath)
    truth = {}
    for e in tf.Get('recoDump/trk'):
        if e.frac > 0:
            truth[int(e.idx)] = (int(e.tpev), int(e.tpbx), int(e.tppdg), float(e.tppt))
    tf.Close()

    def origin_key(key):
        tp = truth.get(key)
        return 'no particle' if tp is None or tp[0] < 0 else 'signal' if tp[:2] == (0, 0) else 'pileup'

    print('== pfCands_21_PFCand: the particle-flow candidates of the event 1:1:1, the mixed event')
    for name in ('bbar', 'b'):
        j = jets[name]
        print('%-4s jet (generator): pt %.1f eta %.3f phi %.3f E %.1f, visible pt %.1f' %
              (name, j.pt(), j.eta(), j.phi(), j.energy(), visible_pt(j)))

    # ------------------------------------------------------------------------------------------------ 1. candidates
    print('\n-- 1. The candidates (particleFlow): %d, sum E %.1f GeV' % (pf.size(), sum(p.energy() for p in pf)))
    print('   kind        count      sum E    sum pT |  b jet: n    pT | bbar jet: n    pT   (Delta R < 0.4)')
    tot = collections.Counter()
    for k in ORDER:
        s = [p for p, kk in zip(pf, C.kind) if kk == k]
        line = '   %-10s %6d %10.1f %9.1f |' % (k, len(s), sum(p.energy() for p in s), sum(p.pt() for p in s))
        for name in ('b', 'bbar'):
            j = jets[name]
            c = [p for p in s if dr(p.eta(), p.phi(), j.eta(), j.phi()) < CONE]
            line += ' %10d %6.1f |' % (len(c), sum(p.pt() for p in c))
            tot[name] += sum(p.pt() for p in c)
        print(line)
    print('   in the cones: b jet pT %.1f, bbar jet pT %.1f GeV (scalar sums)' % (tot['b'], tot['bbar']))
    print('   all candidates: scalar sum of pT %.1f GeV' % sum(p.pt() for p in pf))
    jb = jets['b']
    inb = [(p, k) for p, k in zip(pf, C.kind) if dr(p.eta(), p.phi(), jb.eta(), jb.phi()) < CONE]
    for k in ('h', 'gamma', 'e'):
        s_all = [p for p, kk in inb if kk == k]
        s_ec = [p for p in s_all if abs(p.eta()) > 1.48]
        print('   b jet %-5s: %2d in the cone, %2d of them at |eta| > 1.48 (pT %.1f of %.1f GeV)' %
              (k, len(s_all), len(s_ec), sum(p.pt() for p in s_ec), sum(p.pt() for p in s_all)))
    print('   particleFlowEGamma: %d candidates; gedGsfElectrons %d; gedPhotons %d' %
          (ev.get('vector<reco::PFCandidate>', 'particleFlowEGamma').size(),
           ev.get('vector<reco::GsfElectron>', 'gedGsfElectrons').size(), ev.get('vector<reco::Photon>', 'gedPhotons').size()))
    print('   the elements of chapter 20 in the candidates (elementsInBlocks): by kind, in no candidate / in one / in more')
    for kind in ('TRACK', 'GSF', 'BREM', 'SC', 'ECAL', 'HCAL', 'HO', 'HFEM', 'HFHAD', 'PS1', 'PS2'):
        sel = [x for x in elems if x.kind == kind]
        n0 = [x for x in sel if not C.of.get((x.block, x.index))]
        n1 = [x for x in sel if len(C.of.get((x.block, x.index), [])) == 1]
        nm = [x for x in sel if len(C.of.get((x.block, x.index), [])) > 1]
        print('     %-6s %5d: none %5d (E %8.2f) | one %5d | more %4d' % (kind, len(sel), len(n0), sum(x.e for x in n0),
                                                                        len(n1), len(nm)))

    # -------------------------------------------------------------------------------------------- 2. muons, electrons
    print('\n-- 2. Muons and electrons first (PFMuonAlgo; particleFlowEGamma and PFEGammaFilters)')
    flagged = [x for x in elems if x.kind == 'TRACK' and 'muon' in x.flags]
    for x in flagged:
        i = C.owner(x)
        tp = truth.get(x.key)
        print('   track with a muon of muons1stStep: p %.2f pT %.2f eta %.3f -> %s | truth: %s, pdg %s' %
              (x.e, x.pt, x.veta, C.kind[i] if i is not None else 'no candidate', origin_key(x.key),
               tp[2] if tp else '-'))
    for i, p in enumerate(pf):
        if C.kind[i] == 'mu':
            mu = p.muonRef()
            print('   PF muon: pT %.2f E %.2f eta %.3f | global %s tracker %s, matched stations %d, hcal %.2f GeV' %
                  (p.pt(), p.energy(), p.eta(), mu.isGlobalMuon(), mu.isTrackerMuon(), mu.numberOfMatchedStations(),
                   p.hcalEnergy()))
    eg = ev.get('vector<reco::PFCandidate>', 'particleFlowEGamma')
    for c in eg:
        g = c.gsfTrackRef()
        passed = [i for i, p in enumerate(pf) if C.kind[i] == 'e' and p.gsfTrackRef().isNonnull() and g.isNonnull()
                  and p.gsfTrackRef().key() == g.key()]
        print('   particleFlowEGamma: %s E %.2f pT %.2f eta %.3f phi %.3f -> %s' %
              (NAMES[c.particleId()], c.energy(), c.pt(), c.eta(), c.phi(),
               'PF electron E %.2f' % pf[passed[0]].energy() if passed else 'rejected by PFEGammaFilters: its elements go back to the hadron algorithm'))
    print('   the electron network of PFEGammaFilters (useElePFidDnn): signal = dnn_signal_Isolated + nonIsolated, '
          'background = dnn_bkg_nonIsolated;')
    print('   pT > electron_iso_pt = 10 GeV: barrel (|eta| <= 1.566, useEBModelInGap) signal > 0.068 and bkg < 0.8, endcap '
          '> 0.056 and < 0.75; below 10 GeV: > 0.075 and < 0.75')
    for el in ev.get('vector<reco::GsfElectron>', 'gedGsfElectrons'):
        sig = el.dnn_signal_Isolated() + el.dnn_signal_nonIsolated()
        bkg = el.dnn_bkg_nonIsolated()
        if el.pt() > 10:
            cut = (0.068, 0.8, 'high pT, barrel') if abs(el.eta()) <= 1.566 else (0.056, 0.75, 'high pT, endcap')
        else:
            cut = (0.075, 0.75, 'low pT')
        print('   gedGsfElectron: E %.2f pT %.2f eta %.3f phi %.3f, ecalDriven %s, E/p %.2f, H/E %.3f | network signal %.3f '
              'bkg %.3f, %s cuts: %s' % (el.energy(), el.pt(), el.eta(), el.phi(), el.ecalDriven(), el.eSuperClusterOverP(),
                                        el.hadronicOverEm(), sig, bkg, cut[2],
                                        'passes' if sig > cut[0] and bkg < cut[1] else 'fails'))
    for i, p in enumerate(pf):
        if C.kind[i] == 'e':
            key = p.trackRef().key() if p.trackRef().isNonnull() else -1
            tp = truth.get(key) if p.trackRef().isNonnull() and p.trackRef().id().id() == gt_pid else None
            print('   PF electron: E %.2f pT %.2f eta %.3f | track p %.2f, ECAL %.2f GeV | truth %s pdg %s, true pT %s' %
                  (p.energy(), p.pt(), p.eta(), p.trackRef().p(), p.ecalEnergy(), origin_key(key),
                   tp[2] if tp else '-', '%.2f' % tp[3] if tp else '-'))

    # ------------------------------------------------------------------------------------- 3. charged hadrons
    print('\n-- 3. Charged hadrons: the track replaces the calorimeter')
    trk = [x for x in elems if x.kind == 'TRACK']
    made = collections.Counter()
    dropped = []
    rescaled = []
    for x in trk:
        i = C.owner(x)
        if i is None:
            dropped.append(x)
            continue
        made[C.kind[i]] += 1
        p = pf[i]
        if abs(p.p() - x.e) > 0.01 * x.e:
            rescaled.append((x, p))
    print('   track elements %d: charged hadrons %d, electrons %d, muons %d; in no candidate %d (p %.2f GeV, pT %.2f GeV)' %
          (len(trk), made['h'], made['e'], made['mu'], len(dropped), sum(x.e for x in dropped),
           sum(x.pt for x in dropped)))
    print('   the charged hadrons: E %.1f GeV for track p %.1f GeV (the pion mass: E = sqrt(p^2 + m^2))' %
          (sum(p.energy() for p, k in zip(pf, C.kind) if k == 'h'),
           sum(p.trackRef().p() for p, k in zip(pf, C.kind) if k == 'h')))
    print('   candidates whose momentum differs from the track by more than 1%%: %d' % len(rescaled))
    for x, p in rescaled[:6]:
        print('     track p %.2f -> candidate p %.2f (%s, %s)' % (x.e, p.p(), x.algo, origin_key(x.key)))
    cls = collections.Counter()
    clsp = collections.Counter()
    for x in dropped:
        tr = B.tracks[x.key] if x.pid == gt_pid else None
        perr = tr.ptError() if tr else 0.
        hc = 'HCAL' in B.linked[(x.block, x.index)]
        ec = 'ECAL' in B.linked[(x.block, x.index)]
        c = ('step 4-5 (%s)' % x.algo if x.algo in STEP45 else 'other iteration') + (', linked to HCAL' if hc else
                                                                                     ', linked to ECAL only' if ec else
                                                                                     ', no calorimeter link')
        cls[c] += 1
        clsp[c] += x.e
    print('   the tracks in no candidate, by iteration and link (PFAlgo: rejectTracks_Step45, rejectTracks_Bad, '
          'recoTracksNotHCAL):')
    for c, n in cls.most_common():
        print('     %-50s %3d  p %7.2f GeV' % (c, n, clsp[c]))
    print('   the five of highest momentum:')
    for x in sorted(dropped, key=lambda x: -x.e)[:5]:
        tr = B.tracks[x.key]
        blk = B.byblock[x.block]
        sp = sum(y.e for y in blk if y.kind == 'TRACK')
        hcal = sum(y.e for y in blk if y.kind == 'HCAL')
        print('     p %6.2f pT %5.2f sigma(pT) %5.2f GeV, %s, layers %d | block of %d: tracks p %.1f, HCAL %.1f GeV | %s' %
              (x.e, x.pt, tr.ptError(), x.algo, tr.hitPattern().trackerLayersWithMeasurement(), len(blk), sp, hcal,
               origin_key(x.key)))
    print('   truth of the tracks in no candidate: %s' %
          ', '.join('%s %d' % kv for kv in collections.Counter(origin_key(x.key) for x in dropped).most_common()))

    # the balance of the blocks: track momenta against the calibrated calorimeter energy, per HCAL cluster group
    print('   the blocks with tracks and an HCAL cluster: the momenta of their charged hadrons against the calibrated')
    print('   calorimeter energy of the block (the ECAL and HCAL energy of its charged and neutral candidates):')
    bal = collections.Counter()
    bal_rows = []
    for b, cands in C.by_block.items():
        blk = B.byblock[b]
        if not any(y.kind == 'HCAL' for y in blk) or not any(y.kind == 'TRACK' for y in blk):
            continue
        ch = [i for i in cands if C.kind[i] in ('h',)]
        # the neutral candidates made from the excess over the tracks list the tracks of their HCAL cluster among their
        # elements; a photon of an ECAL cluster without a track (createCandidatesECAL) does not
        neu = [i for i in cands if C.kind[i] in ('gamma', 'h0')
               and any(B.byblock[bb][kk].kind == 'TRACK' for bb, kk in C.elems[i])]
        if not ch:
            continue
        has_dropped = any(y.kind == "TRACK" and not C.of.get((y.block, y.index)) for y in blk)
        sp = sum(pf[i].p() for i in ch)
        cch = sum(pf[i].ecalEnergy() + pf[i].hcalEnergy() for i in ch)
        eg = sum(pf[i].energy() for i in neu if C.kind[i] == 'gamma')
        eh = sum(pf[i].energy() for i in neu if C.kind[i] == 'h0')
        hraw = sum(y.e for y in blk if y.kind == 'HCAL')
        c = 'neutral excess' if eg + eh > 0.5 else "tracks dropped" if has_dropped else 'compatible'
        bal[c] += 1
        bal_rows.append((b, len(blk), len(ch), sp, hraw, cch, eg, eh, int(has_dropped)))
    for c, n in bal.most_common():
        print('     %-25s %4d blocks' % (c, n))
    print('   the b jet: its blocks with charged hadrons')
    jb = jets['b']
    jids = {x.block for x in elems if x.in_cone(jb) and x.kind not in ('PS1', 'PS2', 'BREM')}
    print('     (p: the momenta of the charged hadrons; HCAL: the raw energy of the HCAL clusters of the block; to the')
    print('      charged hadrons: the calibrated ECAL + HCAL energy given to them; photons, neutral hadrons: the excess)')
    for b, n, nch, sp, hraw, cch, eg, eh, _ in sorted(bal_rows, key=lambda r: -r[3]):
        if b in jids and n <= 40:
            print('     block %4d (%2d el.): %2d charged hadrons p %6.2f | HCAL raw %6.2f | to the charged hadrons %6.2f | '
                  'photons %5.2f, neutral hadrons %5.2f GeV' % (b, n, nch, sp, hraw, cch, eg, eh))
    with open(os.path.splitext(ledger_path)[0].replace('ledger', 'balance') + '.txt', 'w') as F:
        F.write('# block elements n_charged p_charged hcal_raw calo_to_charged photons neutral_hadrons tracks_dropped\n')
        for r in bal_rows:
            F.write('%d %d %d %.3f %.3f %.3f %.3f %.3f %d\n' % r)

    # ------------------------------------------------------------------------------------------- 4. the calibration
    print('\n-- 4. The calibration of the hadron energy (PFEnergyCalibration, payload PFCalibrationRcd of the global tag)')
    print('   ECAL: 1 + cE a(t) E_raw (with HCAL) or 3.5 + cE a(t) E_raw; HCAL: 2.5 + cH b(t) E_raw (with ECAL) or 2.5 + '
          'cH c(t) E_raw (alone); t = max(track p, E_ECAL + E_HCAL)')
    for b in (148, 4242):
        cands = [i for i in C.by_block[b] if C.kind[i] == 'h']
        if not cands:
            continue
        er = sum(pf[i].rawEcalEnergy() for i in cands)
        hr = sum(pf[i].rawHcalEnergy() for i in cands)
        ec = sum(pf[i].ecalEnergy() for i in cands)
        hc = sum(pf[i].hcalEnergy() for i in cands)
        sp = sum(pf[i].p() for i in cands)
        eta = [y.eta for y in B.byblock[b] if y.kind == 'HCAL'][0]  # PFAlgo calibrates at the eta of the HCAL cluster
        # PFAlgo::neutralHadronEnergyResolution (barrel 1.02/sqrt(E) + 0.065, endcap 1.20/sqrt(E) + 0.028, in quadrature)
        # times the sum of the momenta, and nSigmaHCAL = pf_nsigma_HCAL (1) x (1 + exp(-p/100))
        ptot = sum(pf[i].p() for i in cands)
        a_, c_ = (1.02, 0.065) if abs(eta) < 1.48 else (1.20, 0.028)
        res = math.sqrt(a_ * a_ / ptot + c_ * c_) * ptot
        nsig = 1. * (1. + math.exp(-ptot / 100.))
        print('   block %d (eta of the HCAL cluster %.4f): t = track p %.2f; raw ECAL %.2f -> %.2f (x %.3f); raw HCAL %.2f -> %.2f (x %.3f); '
              'calibrated %.2f against p %.2f' % (b, eta, sp, er, ec, ec / er if er else 0, hr, hc, hc / hr if hr else 0,
                                                 ec + hc, sp))
        print('     the test of PFAlgo: |p - E| = %.2f against nsigma %.3f x resolution %.2f GeV = %.2f GeV (the track errors '
              'add to it): %s' % (abs(sp - ec - hc), nsig, res, nsig * res,
                                  'compatible' if abs(sp - ec - hc) < nsig * res else 'not compatible'))
        if er > 0:
            print('     ECAL with HCAL: cE a = (%.2f - 1.0)/%.2f = %.3f; HCAL: cH b = (%.2f - 2.5)/%.2f = %.3f' %
                  (ec, er, (ec - 1.0) / er, hc, hr, (hc - 2.5) / hr))
        else:
            print('     HCAL alone: cH c = (%.2f - 2.5)/%.2f = %.3f' % (hc, hr, (hc - 2.5) / hr))
        for i in cands:
            p = pf[i]
            print('     charged hadron p %6.2f: ECAL %.2f (raw %.2f), HCAL %.2f (raw %.2f): its share p/sum p = %.3f' %
                  (p.p(), p.ecalEnergy(), p.rawEcalEnergy(), p.hcalEnergy(), p.rawHcalEnergy(), p.p() / sp))
    h0 = [p for p, k in zip(pf, C.kind) if k == 'h0']
    h0a_idx = {i for i, k in enumerate(C.kind) if k == 'h0' and not any(B.byblock[b][e].kind == 'TRACK'
                                                                          for b, e in C.elems[i])}
    h0a = [pf[i] for i in sorted(h0a_idx)]
    print('   neutral hadrons from an HCAL cluster without a track: %d, raw HCAL %.1f -> calibrated %.1f GeV; by region:' %
          (len(h0a), sum(p.rawHcalEnergy() for p in h0a), sum(p.hcalEnergy() for p in h0a)))
    for reg in ('|eta|<1.48', '1.48-2.5', '2.5-3.0'):
        s = [p for p in h0a if region(p.eta()) == reg]
        if s:
            print('     %-10s %3d: raw %7.1f -> %7.1f GeV (x %.3f)' % (reg, len(s), sum(p.rawHcalEnergy() for p in s),
                                                                     sum(p.hcalEnergy() for p in s),
                                                                     sum(p.hcalEnergy() for p in s) /
                                                                     max(1e-9, sum(p.rawHcalEnergy() for p in s))))
    with open(os.path.splitext(ledger_path)[0].replace('ledger', 'calib') + '.txt', 'w') as F:
        F.write('# kind eta raw_ecal raw_hcal ecal hcal p_track (charged hadrons of blocks with one HCAL cluster; '
                'neutral hadrons without a track)\n')
        for i, k in enumerate(C.kind):
            p = pf[i]
            if k == 'h0' and i in h0a_idx:
                F.write('h0 %.4f %.4f %.4f %.4f %.4f 0\n' % (p.eta(), p.rawEcalEnergy(), p.rawHcalEnergy(), p.ecalEnergy(),
                                                            p.hcalEnergy()))
            elif k == 'h' and p.rawHcalEnergy() > 0:
                F.write('h %.4f %.4f %.4f %.4f %.4f %.4f\n' % (p.eta(), p.rawEcalEnergy(), p.rawHcalEnergy(),
                                                            p.ecalEnergy(), p.hcalEnergy(), p.p()))
    print('   the ten neutral hadrons of highest energy: E, raw HCAL of their block, eta, made from (tracks in the block)')
    for i in sorted([i for i, k in enumerate(C.kind) if k == 'h0'], key=lambda i: -pf[i].energy())[:10]:
        p = pf[i]
        nt = sum(1 for b, k in C.elems[i] if B.byblock[b][k].kind == 'TRACK')
        print('     E %7.2f raw %7.2f eta %6.3f phi %6.3f: %s' %
              (p.energy(), p.rawHcalEnergy(), p.eta(), p.phi(), 'excess over %d tracks' % nt if nt else 'an HCAL cluster without a track'))

    # -------------------------------------------------------------------------------- 5. photons and neutral hadrons
    print('\n-- 5. Photons and neutral hadrons: what the tracks do not explain')
    ph = [i for i, k in enumerate(C.kind) if k == 'gamma']
    alone = [i for i in ph if not any(B.byblock[b][k].kind == 'TRACK' for b, k in C.elems[i])]
    print('   photons %d (E %.1f GeV): from ECAL clusters without a track %d (E %.1f), from an excess over tracks %d (E %.1f)'
          % (len(ph), sum(pf[i].energy() for i in ph), len(alone), sum(pf[i].energy() for i in alone),
             len(ph) - len(alone), sum(pf[i].energy() for i in ph if i not in alone)))
    for reg in ('|eta|<1.48', '1.48-2.5'):
        s = [i for i in ph if region(pf[i].eta()) == reg]
        print('     %-10s %3d photons, E %.1f GeV' % (reg, len(s), sum(pf[i].energy() for i in s)))
    n0 = [i for i, k in enumerate(C.kind) if k == 'h0']
    alone0 = [i for i in n0 if not any(B.byblock[b][k].kind == 'TRACK' for b, k in C.elems[i])]
    print('   neutral hadrons %d (E %.1f GeV): from HCAL clusters without a track %d (E %.1f), from an excess over tracks '
          '%d (E %.1f)' % (len(n0), sum(pf[i].energy() for i in n0), len(alone0), sum(pf[i].energy() for i in alone0),
                          len(n0) - len(alone0), sum(pf[i].energy() for i in n0 if i not in alone0)))
    for reg in ('|eta|<1.48', '1.48-2.5', '2.5-3.0'):
        s = [i for i in n0 if region(pf[i].eta()) == reg]
        print('     %-10s %3d neutral hadrons, E %.1f GeV, pT %.1f GeV' % (reg, len(s), sum(pf[i].energy() for i in s),
                                                                         sum(pf[i].pt() for i in s)))
    # truth in the b jet: the stable particles of the signal in the cone
    gps = ev.get('vector<reco::GenParticle>', 'genParticles')
    print('   the b jet (Delta R < 0.4): PF candidates against the stable particles of the signal (genParticles, status 1)')
    gen = collections.Counter()
    for g in gps:
        if g.status() != 1 or dr(g.eta(), g.phi(), jb.eta(), jb.phi()) >= CONE:
            continue
        a = abs(g.pdgId())
        k = ('neutrinos' if a in (12, 14, 16) else 'photons' if a == 22 else 'electrons' if a == 11 else 'muons'
             if a == 13 else 'charged hadrons' if g.charge() != 0 else 'neutral hadrons')
        gen[k] += g.pt()
        gen['n ' + k] += 1
    pfc = collections.Counter()
    for i, p in enumerate(pf):
        if dr(p.eta(), p.phi(), jb.eta(), jb.phi()) < CONE:
            k = C.kind[i]
            if k == 'h':
                key = p.trackRef().key()
                k = 'h ' + origin_key(key)
            pfc[k] += p.pt()
            pfc['n ' + k] += 1
    for k in ('charged hadrons', 'electrons', 'muons', 'photons', 'neutral hadrons', 'neutrinos'):
        print('     generator %-16s %3d pT %6.2f' % (k, gen['n ' + k], gen[k]))
    for k in ('h signal', 'h pileup', 'h no particle', 'e', 'mu', 'gamma', 'h0'):
        print('     PF        %-16s %3d pT %6.2f' % (k, pfc['n ' + k], pfc[k]))
    print('   the charged hadrons of the signal in the cone, with the particle of their track (chapter 17: tracking particle)')
    for i, p in sorted(enumerate(pf), key=lambda ip: -ip[1].pt()):
        if C.kind[i] == 'h' and dr(p.eta(), p.phi(), jb.eta(), jb.phi()) < CONE and origin_key(p.trackRef().key()) == 'signal':
            tp = truth[p.trackRef().key()]
            print('     h pT %6.2f eta %7.3f | particle pdg %6d pT %6.2f' % (p.pt(), p.eta(), tp[2], tp[3]))
    print('   the stable charged particles of the signal in the cone (generator)')
    for g in sorted(gps, key=lambda g: -g.pt()):
        if g.status() == 1 and g.charge() != 0 and dr(g.eta(), g.phi(), jb.eta(), jb.phi()) < CONE:
            print('     pdg %6d pT %6.2f eta %7.3f' % (g.pdgId(), g.pt(), g.eta()))

    # ----------------------------------------------------------------------------------------------------- 6. HF
    print('\n-- 6. HF candidates (calibHF_use = False: the HF energy is not calibrated; postHFCleaning = False)')
    hfs = [i for i, k in enumerate(C.kind) if k in ('h_HF', 'egamma_HF')]
    comp = collections.Counter()
    compE = collections.Counter()
    for i in hfs:
        kinds = sorted(B.byblock[b][k].kind for b, k in C.elems[i])
        c = '%s from %s' % (C.kind[i], ' + '.join(kinds))
        comp[c] += 1
        compE[c] += pf[i].energy()
    for c, n in comp.most_common():
        print('   %-32s %4d  E %9.1f GeV' % (c, n, compE[c]))
    hfE = sum(x.e for x in elems if x.kind in ('HFEM', 'HFHAD'))
    print('   HF clusters %.2f GeV -> HF candidates %.2f GeV' % (hfE, sum(pf[i].energy() for i in hfs)))
    jbb = jets['bbar']
    inc = [i for i in hfs if dr(pf[i].eta(), pf[i].phi(), jbb.eta(), jbb.phi()) < CONE]
    print('   the bbar jet: %d HF candidates in the cone, pT %.1f GeV (h_HF %d, egamma_HF %d); generator pT %.1f' %
          (len(inc), sum(pf[i].pt() for i in inc), sum(1 for i in inc if C.kind[i] == 'h_HF'),
           sum(1 for i in inc if C.kind[i] == 'egamma_HF'), jbb.pt()))
    for i in sorted(inc, key=lambda i: -pf[i].energy())[:6]:
        p = pf[i]
        print('     %-9s E %7.2f pT %6.2f eta %6.3f phi %6.3f | EM %.2f HAD %.2f' %
              (C.kind[i], p.energy(), p.pt(), p.eta(), p.phi(), p.ecalEnergy(), p.hcalEnergy()))

    # ---------------------------------------------------------------------------------------------------- ledger
    eE = collections.Counter()
    for p, k in zip(pf, C.kind):
        eE[k] += p.energy()
    trk_in = sum(x.e for x in trk)
    ecal_in = sum(x.e for x in elems if x.kind == 'ECAL')
    hcal_in = sum(x.e for x in elems if x.kind == 'HCAL')
    ho_in = sum(x.e for x in elems if x.kind == 'HO')
    with open(ledger_path, 'w') as L:
        L.write('== ledger_21_PFCand: the elements of chapter 20 -> the particle-flow candidates, event 1:1:1\n\n')
        L.write('-- 1. Energy [GeV]: what goes in (the elements) and what comes out (the candidates)\n')
        L.write('   in : tracks |p| %9.2f | ECAL (corrected) %8.2f  HCAL %8.2f  HO %5.2f | HF %9.2f | all %9.2f\n' %
                (trk_in, ecal_in, hcal_in, ho_in, hfE, trk_in + ecal_in + hcal_in + ho_in + hfE))
        ch = eE['h'] + eE['e'] + eE['mu']
        L.write('   out: charged (h, e, mu) %9.2f | photons %8.2f  neutral hadrons %8.2f | HF %9.2f | all %9.2f\n' %
                (ch, eE['gamma'], eE['h0'], eE['h_HF'] + eE['egamma_HF'], sum(eE.values())))
        L.write('   tracks in no candidate: %d, p %.2f GeV; ECAL + HCAL + HO in: %.2f, as photons and neutral hadrons: %.2f '
                '(the rest is behind the tracks: the double counting removed)\n' %
                (len(dropped), sum(x.e for x in dropped), ecal_in + hcal_in + ho_in, eE['gamma'] + eE['h0']))
        L.write('\n-- 2. The candidates by kind\n')
        L.write('   kind        count      sum E     sum pT\n')
        for k in ORDER:
            s = [p for p, kk in zip(pf, C.kind) if kk == k]
            L.write('   %-10s %6d %10.1f %10.1f\n' % (k, len(s), sum(p.energy() for p in s), sum(p.pt() for p in s)))
        L.write('\n-- 3. The jets: pT of the PF candidates in the cone (Delta R < 0.4) against the generator [GeV]\n')
        for name in ('b', 'bbar'):
            j = jets[name]
            c = collections.Counter()
            for p, k in zip(pf, C.kind):
                if dr(p.eta(), p.phi(), j.eta(), j.phi()) < CONE:
                    c['charged' if k in CHARGED else 'neutral' if k in ('gamma', 'h0') else 'HF'] += p.pt()
            L.write('   %-4s jet: charged %6.2f  neutral %6.2f  HF %6.2f  all %6.2f | generator %.1f (visible %.1f)\n' %
                    (name, c['charged'], c['neutral'], c['HF'], sum(c.values()), j.pt(), visible_pt(j)))
        L.write('   b jet by truth: charged hadrons of the signal %.2f, of pileup %.2f, no particle %.2f; generator charged '
                'hadrons %.2f, photons %.2f (PF %.2f), neutral hadrons %.2f (PF %.2f)\n' %
                (pfc['h signal'], pfc['h pileup'], pfc['h no particle'], gen['charged hadrons'], gen['photons'],
                 pfc['gamma'], gen['neutral hadrons'], pfc['h0']))
        L.write('## ledger candidates=%d E=%.1f charged=%.1f photons=%.1f h0=%.1f hf=%.1f dropped_tracks=%d bjet_pt=%.1f '
                'bbarjet_pt=%.1f\n' % (pf.size(), sum(eE.values()), ch, eE['gamma'], eE['h0'], eE['h_HF'] + eE['egamma_HF'],
                                       len(dropped), tot['b'], tot['bbar']))


if __name__ == '__main__':
    main()
