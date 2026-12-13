#!/usr/bin/env python3
"""recoJets_23_RecoJet.py: the numbers of chapter 23 (RecoJet): the jets of the RECO job of chapter 15, event 1:1:1,
the mixed event.

    python3 recoJets_23_RecoJet.py <RECO file> <jets_23_RecoJet.root> <ledger_23_RecoJet.txt> > recojets_23_RecoJet.txt

Inputs: particleFlow, the PUPPI weights, towerMaker, the jets ak4PFJets, ak4PFJetsCHS, ak4PFJetsPuppi, ak8PFJetsPuppi,
ak8PFJetsPuppiSoftDrop (and its mass), ak4CaloJets, ak4TrackJets, hltAK4PFJets, the rho values (fixedGridRho*),
genParticles, ak4GenJets, ak4GenJetsNoNu of the RECO file; the jets of the small job of the chapter (process JET23,
jetPtMin = 0).

Sections of the output:
  1  step 1, anti-kT R = 0.4: the inputs; every candidate in one jet (jetPtMin = 0); the jets above 5 GeV and the RECO
     file; the leading jets; the shape of the b jet (its constituents and the candidates of its cone)
  2  step 2, areas and rho: the jet areas; rho recomputed (the grid median of FastJet) and the rho of the file
  3  step 3, the other jets: calorimeter jets (towers), track jets, AK8 PUPPI and soft drop, the HLT PF jets
  4  step 4, our two jets and their generator jets: the matching, the raw response, the composition; the jets without
     a generator jet
The ledger file ends with a line "## ledger ...". The table of the jets and constituents (jets_23_RecoJet.txt, next to
the ledger) feeds the pages.
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
from recoCommon import Event, dr, signal_jets, visible_pt  # noqa: E402
import ROOT  # noqa: E402

NAMES = {1: 'h', 2: 'e', 3: 'mu', 4: 'gamma', 5: 'h0', 6: 'h_HF', 7: 'egamma_HF'}
TOWERS = 'edm::SortedCollection<CaloTower,edm::StrictWeakOrdering<CaloTower> >'


def grid_rho(parts, ymax, spacing=0.55):
    """FastJet GridMedianBackgroundEstimator: cells in rapidity and phi, the median of sum pT / cell area over all
    cells (empty included), with the interpolation of BackgroundEstimatorBase::_percentile."""
    ny = int(2 * ymax / spacing + 0.5)
    nphi = int(2 * math.pi / spacing + 0.5)
    dy, dphi = 2 * ymax / ny, 2 * math.pi / nphi
    cells = [0.] * (ny * nphi)
    for pt, y, phi in parts:
        if abs(y) >= ymax:
            continue
        iy = int((y + ymax) / dy)
        ip = int((phi % (2 * math.pi)) / dphi)
        cells[min(iy, ny - 1) * nphi + min(ip, nphi - 1)] += pt
    area = dy * dphi
    rhos = sorted(c / area for c in cells)
    pos = len(rhos) * 0.5 - 0.5
    lo = int(pos)
    return rhos[lo] * (1 - (pos - lo)) + rhos[lo + 1] * (pos - lo), ny, nphi, dy, dphi, cells


def main():
    reco, jets23, ledger_path = sys.argv[1:4]
    ev = Event(reco)
    ev23 = Event(jets23)
    pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
    n = pf.size()
    kind = [NAMES[p.particleId()] for p in pf]
    wm = ev.get('edm::ValueMap<float>', 'puppi')
    w = [wm.get(wm.begin().id(), i) for i in range(n)]
    gen = signal_jets(ev)
    gj = ev.get('vector<reco::GenJet>', 'ak4GenJets')
    gjnn = ev.get('vector<reco::GenJet>', 'ak4GenJetsNoNu')
    coll = collections.OrderedDict()
    for lab in ('ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi'):
        coll[lab] = ev.get('vector<reco::PFJet>', lab)
    c23 = collections.OrderedDict((lab, ev23.get('vector<reco::PFJet>', lab + '23')) for lab in coll)
    print('== recoJets_23_RecoJet: the jets of the event 1:1:1, the mixed event')
    for name in ('b', 'bbar'):
        g = gen[name]
        print('%-4s generator jet (ak4GenJets): pT %.2f eta %.3f phi %.3f, visible pT %.2f, %d constituents' %
              (name, g.pt(), g.eta(), g.phi(), visible_pt(g), g.nConstituents()))

    # --------------------------------------------------------------------------------------------- 1. anti-kT
    print('\n-- 1. Step 1: anti-kT, R = 0.4 (FastjetJetProducer; jetPtMin = 0 in the job of the chapter)')
    epf = sum(p.energy() for p in pf)
    ptpf = sum(p.pt() for p in pf)
    ew = sum(w[i] * pf[i].energy() for i in range(n))
    nw = sum(1 for x in w if x > 0)
    print('   inputs: particleFlow %d candidates, E %.1f GeV, scalar sum pT %.1f GeV; with PUPPI weights > 0: %d, sum w E '
          '%.1f GeV' % (n, epf, ptpf, nw, ew))
    for lab, jc in c23.items():
        ncon = sum(j.nConstituents() for j in jc)
        esum = sum(j.energy() for j in jc)
        keys = []
        for j in jc:
            for k in range(j.numberOfDaughters()):
                keys.append(j.daughterPtr(k).key())
        print('   %-15s jetPtMin 0: %4d jets, %4d constituents (%d distinct), sum of jet energies %.1f GeV; above 5 GeV %3d, '
              'above 30 GeV %2d' % (lab, jc.size(), ncon, len(set(keys)), esum, sum(1 for j in jc if j.pt() > 5),
                                     sum(1 for j in jc if j.pt() > 30)))
    j0 = c23['ak4PFJets']
    print('   ak4PFJets23: the jets below 5 GeV: %d, sum pT %.1f GeV; below 1 GeV: %d; jets of one constituent: %d' %
          (sum(1 for j in j0 if j.pt() < 5), sum(j.pt() for j in j0 if j.pt() < 5), sum(1 for j in j0 if j.pt() < 1),
           sum(1 for j in j0 if j.nConstituents() == 1)))

    def same(a, b, ptmin):
        bb = [j for j in b if j.pt() > ptmin]
        return a.size() == len(bb) and all(abs(x.pt() - y.pt()) < 1e-3 and abs(x.eta() - y.eta()) < 1e-4
                                           for x, y in zip(a, bb))
    print('   the jets of the job above 5 GeV equal those of the RECO file: %s' %
          ', '.join('%s %s' % (lab, same(coll[lab], c23[lab], 5.0)) for lab in coll))
    for lab, jc in coll.items():
        print('   %-15s %3d jets above 5 GeV, %2d above 20 GeV, %2d above 30 GeV, %d above 50 GeV' %
              (lab, jc.size(), sum(1 for j in jc if j.pt() > 20), sum(1 for j in jc if j.pt() > 30),
               sum(1 for j in jc if j.pt() > 50)))
    print('   the ten leading ak4PFJets (pT, eta, phi, constituents, area; the nearest generator jet within Delta R 0.4):')
    for j in list(coll['ak4PFJets'])[:10]:
        m = min(gj, key=lambda g: dr(g.eta(), g.phi(), j.eta(), j.phi()))
        d = dr(m.eta(), m.phi(), j.eta(), j.phi())
        print('     pT %7.2f eta %6.3f phi %6.3f n %3d area %.3f | %s' % (
            j.pt(), j.eta(), j.phi(), j.nConstituents(), j.jetArea(),
            'generator jet pT %.2f (Delta R %.3f)' % (m.pt(), d) if d < 0.4 else 'no generator jet'))

    def match(jc, g, rmax=0.4):
        best = None
        for j in jc:
            d = dr(j.eta(), j.phi(), g.eta(), g.phi())
            if d < rmax and (best is None or d < best[0]):
                best = (d, j)
        return best[1] if best else None
    # the shape of the b jet: constituents and the candidates of the cone
    jb = match(coll['ak4PFJets'], gen['b'])
    keys = {jb.daughterPtr(k).key() for k in range(jb.numberOfDaughters())}
    dmax = max(dr(pf[k].eta(), pf[k].phi(), jb.eta(), jb.phi()) for k in keys)
    cone = [i for i in range(n) if dr(pf[i].eta(), pf[i].phi(), jb.eta(), jb.phi()) < 0.4]
    out_of_jet = [i for i in cone if i not in keys]
    far = [k for k in keys if dr(pf[k].eta(), pf[k].phi(), jb.eta(), jb.phi()) >= 0.4]
    print('   the b PF jet: %d constituents, %d of them beyond Delta R 0.4 from the axis (%s); candidates within 0.4 of the '
          'axis %d, of them not in the jet %d (%s)' % (
              len(keys), len(far), ', '.join('%s pT %.2f at %.3f' % (kind[k], pf[k].pt(), dr(pf[k].eta(), pf[k].phi(),
                                                                                              jb.eta(), jb.phi()))
                                             for k in far), len(cone), len(out_of_jet),
              ', '.join('%s pT %.2f at %.3f' % (kind[i], pf[i].pt(), dr(pf[i].eta(), pf[i].phi(), jb.eta(), jb.phi()))
                        for i in out_of_jet)))
    psum = ROOT.Math.PxPyPzEVector()
    for k in keys:
        psum += ROOT.Math.PxPyPzEVector(pf[k].px(), pf[k].py(), pf[k].pz(), pf[k].energy())
    print('   the b PF jet as the sum of its constituents: pT %.4f, E %.4f, mass %.4f; the jet: pT %.4f, E %.4f, mass %.4f' %
          (psum.Pt(), psum.E(), psum.M(), jb.pt(), jb.energy(), jb.mass()))

    # ------------------------------------------------------------------------------------------ 2. areas and rho
    print('\n-- 2. Step 2: jet areas and rho')
    for lab, jc in coll.items():
        for name in ('b', 'bbar'):
            j = match(jc, gen[name])
            print('   %-15s %-4s jet: area %.3f (pi R^2 = %.3f)' % (lab, name, j.jetArea(), math.pi * 0.16))
    areas = [j.jetArea() for j in c23['ak4PFJets']]
    hard = [j.jetArea() for j in c23['ak4PFJets'] if j.pt() > 20]
    print('   ak4PFJets23: mean area %.3f over %d jets; jets above 20 GeV: mean %.3f, min %.3f, max %.3f; total area of all '
          'jets %.1f (the ghosts cover 2 x 5 x 2 pi = %.1f)' % (sum(areas) / len(areas), len(areas),
                                                                 sum(hard) / len(hard), min(hard), max(hard), sum(areas),
                                                                 20 * math.pi))
    rhos = collections.OrderedDict()
    for lab in ('fixedGridRhoFastjetAll', 'fixedGridRhoFastjetCentral', 'fixedGridRhoFastjetCentralChargedPileUp',
                'fixedGridRhoFastjetCentralNeutral', 'fixedGridRhoFastjetAllCalo', 'fixedGridRhoFastjetCentralCalo',
                'fixedGridRhoFastjetAllTmp', 'fixedGridRhoAll'):
        rhos[lab] = float(ev.get('double', lab)[0]) if hasattr(ev.get('double', lab), '__getitem__') else float(ev.get('double', lab))
        print('   %-42s %7.3f GeV per unit area' % (lab, rhos[lab]))
    parts = [(p.pt(), p.rapidity(), p.phi()) for p in pf]
    for lab, ymax in (('fixedGridRhoFastjetAll', 5.0), ('fixedGridRhoFastjetCentral', 2.5)):
        r, ny, nphi, dy, dphi, cells = grid_rho(parts, ymax)
        print('   %s redone: %d x %d cells of %.4f x %.4f (area %.4f), %d empty: median %.3f (the file %.3f)' %
              (lab, ny, nphi, dy, dphi, dy * dphi, sum(1 for c in cells if c == 0), r, rhos[lab]))
        if ymax == 5.0:
            grid = (ny, nphi, dy, dphi, cells)
    tw = ev.get(TOWERS, 'towerMaker')
    tparts = [(t.pt(), t.eta(), t.phi()) for t in tw]  # towers are massless: rapidity = eta
    r, ny, nphi, dy, dphi, cells = grid_rho(tparts, 5.0)
    print('   fixedGridRhoFastjetAllCalo redone on the %d towers: %d empty cells, median %.3f (the file %.3f)' %
          (tw.size(), sum(1 for c in cells if c == 0), r, rhos['fixedGridRhoFastjetAllCalo']))
    for lab in coll:
        for name in ('b', 'bbar'):
            j = match(coll[lab], gen[name])
            print('   %-15s %-4s jet: rho x area = %.3f x %.3f = %.2f GeV (the pT %.2f)' %
                  (lab, name, rhos['fixedGridRhoFastjetAll'], j.jetArea(), rhos['fixedGridRhoFastjetAll'] * j.jetArea(),
                   j.pt()))

    # ------------------------------------------------------------------------------------------ 3. other jets
    print('\n-- 3. Step 3: the other jets of the RECO job')
    cj = ev.get('vector<reco::CaloJet>', 'ak4CaloJets')
    cj23 = ev23.get('vector<reco::CaloJet>', 'ak4CaloJets23')
    print('   towerMaker: %d towers, sum ET %.1f GeV (EM %.1f, hadronic %.1f, HO %.1f in their ET); towers above 0.3 GeV '
          '(inputEtMin) %d' % (tw.size(), sum(t.et() for t in tw), sum(t.emEt() for t in tw), sum(t.hadEt() for t in tw),
                               sum(t.outerEt() for t in tw), sum(1 for t in tw if t.et() > 0.3)))
    print('   ak4CaloJets: %d jets above 10 GeV (jetPtMin), %d above 30 GeV; with jetPtMin 0: %d jets of %d towers' %
          (cj.size(), sum(1 for j in cj if j.pt() > 30), cj23.size(), sum(j.nConstituents() for j in cj23)))
    calo = {}
    for name in ('b', 'bbar'):
        j = match(cj, gen[name])
        calo[name] = j
        cons = j.getCaloConstituents()
        lo = [c for c in cons if abs(c.eta()) < 1.479]
        print('   %-4s calo jet: pT %.2f eta %.3f, %d towers (sum ET %.2f), EM fraction %.3f, area %.3f; towers at |eta| < '
              '1.479: %d, ET %.2f GeV; at 1.479-3.0: %d, ET %.2f; beyond 3.0: %d, ET %.2f' % (
                  name, j.pt(), j.eta(), cons.size(), sum(c.et() for c in cons), j.emEnergyFraction(), j.jetArea(),
                  len(lo), sum(c.et() for c in lo), sum(1 for c in cons if 1.479 <= abs(c.eta()) < 3.0),
                  sum(c.et() for c in cons if 1.479 <= abs(c.eta()) < 3.0), sum(1 for c in cons if abs(c.eta()) >= 3.0),
                  sum(c.et() for c in cons if abs(c.eta()) >= 3.0)))
    tj = ev.get('vector<reco::TrackJet>', 'ak4TrackJets')
    print('   ak4TrackJets: %d jets above 3 GeV (jetPtMin; high-purity tracks of trackRefsForJets, clustered vertex by '
          'vertex, each track with the vertex nearest in dz within 1 cm in z and 0.2 cm transverse)' % tj.size())
    for name in ('b', 'bbar'):
        near = [j for j in tj if dr(j.eta(), j.phi(), gen[name].eta(), gen[name].phi()) < 0.4]
        if not near:
            print('   %-4s jet: no track jet within 0.4 (beyond the tracker)' % name)
        for j in near:
            pv = j.primaryVertex()
            print('   %-4s jet: track jet of vertex %s, pT %.2f eta %.3f, %d tracks of pT %s' % (
                name, pv.key() if pv.isNonnull() else '-', j.pt(), j.eta(), j.numberOfDaughters(),
                ', '.join('%.2f' % j.daughter(k).pt() for k in range(j.numberOfDaughters()))))
    a8 = ev.get('vector<reco::PFJet>', 'ak8PFJetsPuppi')
    sd = ev.get('vector<reco::BasicJet>', 'ak8PFJetsPuppiSoftDrop')
    sdm = ev.get('edm::ValueMap<float>', 'ak8PFJetsPuppiSoftDropMass')
    print('   ak8PFJetsPuppi: %d jets above 50 GeV; ak8PFJetsPuppiSoftDrop: %d jets (soft drop only above 100 GeV and |y| < 2.4)'
          % (a8.size(), sd.size()))
    for k, j in enumerate(a8):
        print('     pT %.2f eta %.3f mass %.2f, %d constituents, area %.3f; soft-drop mass %.0f' %
              (j.pt(), j.eta(), j.mass(), j.nConstituents(), j.jetArea(), sdm.get(sdm.begin().id(), k)))
    hj = ev.get('vector<reco::PFJet>', 'hltAK4PFJets')
    for name in ('b', 'bbar'):
        j = match(hj, gen[name])
        print('   hltAK4PFJets (chapter 14) %-4s jet: pT %.2f eta %.3f, %d constituents' %
              (name, j.pt(), j.eta(), j.nConstituents()))

    # ------------------------------------------------------------------------------------------ 4. our two jets
    print('\n-- 4. Step 4: our two jets and their generator jets (raw jets: no correction yet)')
    resp = collections.OrderedDict()
    for name in ('b', 'bbar'):
        g = gen[name]
        gnn = match(gjnn, g)
        print('   %-4s jet: ak4GenJets pT %.2f (visible %.2f), ak4GenJetsNoNu pT %.2f' % (name, g.pt(), visible_pt(g), gnn.pt()))
        for lab, jc in list(coll.items()) + [('ak4CaloJets', cj)]:
            j = match(jc, g)
            resp[(name, lab)] = (j.pt(), j.pt() / gnn.pt(), dr(j.eta(), j.phi(), g.eta(), g.phi()))
            print('     %-15s pT %7.2f eta %7.3f, Delta R to the generator jet %.3f; pT / ak4GenJetsNoNu %.3f' %
                  (lab, j.pt(), j.eta(), resp[(name, lab)][2], resp[(name, lab)][1]))
    print('   the composition of the PF jets (energy fractions; PFJet::*EnergyFraction; multiplicities):')
    fr = {}
    for lab in coll:
        for name in ('b', 'bbar'):
            j = match(coll[lab], gen[name])
            f = (j.chargedHadronEnergyFraction(), j.neutralHadronEnergyFraction(), j.photonEnergyFraction(),
                 j.electronEnergyFraction(), j.muonEnergyFraction(), j.HFHadronEnergyFraction(), j.HFEMEnergyFraction(),
                 j.chargedEmEnergyFraction(), j.neutralEmEnergyFraction(), j.chargedMultiplicity(), j.neutralMultiplicity())
            fr[(lab, name)] = f
            print('     %-15s %-4s charged had. %.3f, neutral had. %.3f (HF had. %.3f), photons %.3f, electrons %.3f, muons '
                  '%.3f, HF EM %.3f | charged EM %.3f, neutral EM %.3f | charged multiplicity %d, neutral %d' %
                  (lab, name, f[0], f[1], f[5], f[2], f[3], f[4], f[6], f[7], f[8], f[9], f[10]))
    # the jets without a generator jet: pileup jets
    print('   the jets with no generator jet within Delta R 0.4 (ak4GenJets, all of the signal):')
    pu = {}
    for lab, jc in list(coll.items()) + [('ak4CaloJets', cj)]:
        for ptmin in (20., 30.):
            sel = [j for j in jc if j.pt() > ptmin]
            nm = [j for j in sel if min(dr(g.eta(), g.phi(), j.eta(), j.phi()) for g in gj) > 0.4]
            pu[(lab, ptmin)] = (len(sel), len(nm))
            print('     %-15s above %2.0f GeV: %3d jets, %3d without a generator jet' % (lab, ptmin, len(sel), len(nm)))
    print('   ak4GenJets: %d jets, above 20 GeV %d, above 30 GeV %d' %
          (gj.size(), sum(1 for g in gj if g.pt() > 20), sum(1 for g in gj if g.pt() > 30)))

    # --------------------------------------------------------------------------------------------- ledger, table
    with open(ledger_path, 'w') as F:
        F.write('== ledger_23_RecoJet: the particle-flow candidates -> AK4 jets, event 1:1:1\n\n')
        F.write('-- 1. Energy: the clustering keeps every particle (jetPtMin = 0, process JET23)\n')
        F.write('   %-15s %6s %10s | %6s %10s %10s\n' % ('', 'inputs', 'E [GeV]', 'jets', 'E [GeV]', 'jets > 5'))
        for lab, jc in c23.items():
            if lab == 'ak4PFJetsPuppi':
                ni, ei = nw, ew
            elif lab == 'ak4PFJetsCHS':
                nopu = ev23.get('vector<edm::FwdPtr<reco::PFCandidate> >', 'pfNoPileUpJME23')
                ni = nopu.size()
                ei = sum(pf[nopu[k].ptr().key()].energy() for k in range(ni))
            else:
                ni, ei = n, epf
            F.write('   %-15s %6d %10s | %6d %10.1f %10d\n' % (lab, ni, '%.1f' % ei if ei is not None else '-', jc.size(),
                                                              sum(j.energy() for j in jc), sum(1 for j in jc if j.pt() > 5)))
        F.write('\n-- 2. Found: the two jets of the signal (raw pT [GeV]; ratio to ak4GenJetsNoNu)\n')
        for name in ('b', 'bbar'):
            gnn = match(gjnn, gen[name])
            F.write('   %-4s ak4GenJetsNoNu %.2f | %s\n' % (name, gnn.pt(), ' | '.join(
                '%s %.2f (%.3f)' % (lab, resp[(name, lab)][0], resp[(name, lab)][1])
                for lab in ('ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak4CaloJets'))))
        F.write('   jets above 30 GeV without a generator jet: %s\n' % ', '.join(
            '%s %d of %d' % (lab, pu[(lab, 30.)][1], pu[(lab, 30.)][0])
            for lab in ('ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak4CaloJets')))
        F.write('## ledger rho=%.3f njets_pf=%d njets_chs=%d njets_puppi=%d b_pf=%.2f bbar_pf=%.2f\n' % (
            rhos['fixedGridRhoFastjetAll'], coll['ak4PFJets'].size(), coll['ak4PFJetsCHS'].size(),
            coll['ak4PFJetsPuppi'].size(), resp[('b', 'ak4PFJets')][0], resp[('bbar', 'ak4PFJets')][0]))
    with open(os.path.join(os.path.dirname(ledger_path) or '.', 'jets_23_RecoJet.txt'), 'w') as F:
        F.write('# J collection index pt eta phi area nconstituents\n')
        for lab, jc in list(coll.items()) + [('ak4CaloJets', cj)]:
            for k, j in enumerate(jc):
                F.write('J %s %d %.4f %.4f %.4f %.4f %d\n' % (lab, k, j.pt(), j.eta(), j.phi(), j.jetArea(), j.nConstituents()))
        F.write('# J0 ak4PFJets23 (jetPtMin 0): index pt eta phi area nconstituents\n')
        for lab, jc in list(c23.items()) + [('ak4CaloJets', cj23)]:
            for k, j in enumerate(jc):
                F.write('J0 %s %d %.4f %.4f %.4f %.4f %d\n' % (lab, k, j.pt(), j.eta(), j.phi(), j.jetArea(), j.nConstituents()))
        F.write('# C candidate: index kind pt eta phi weight jet (index in ak4PFJets23)\n')
        owner = {}
        for k, j in enumerate(c23['ak4PFJets']):
            for d in range(j.numberOfDaughters()):
                owner[j.daughterPtr(d).key()] = k
        for i in range(n):
            F.write('C %d %s %.4f %.4f %.4f %.5f %d\n' % (i, kind[i], pf[i].pt(), pf[i].eta(), pf[i].phi(), w[i],
                                                         owner.get(i, -1)))
        F.write('# G grid of fixedGridRhoFastjetAll: ny nphi dy dphi, then the sum pT of each cell (row-major in y)\n')
        ny, nphi, dy, dphi, cells = grid
        F.write('G %d %d %.6f %.6f %s\n' % (ny, nphi, dy, dphi, ' '.join('%.4f' % c for c in cells)))
        F.write('# T tower: eta phi et (and the index of the b / bbar calo jet it belongs to, -1 if none)\n')
        tkeys = {}
        for name in ('b', 'bbar'):
            j = calo[name]
            for d in range(j.numberOfDaughters()):
                tkeys[j.daughterPtr(d).key()] = name
        for k, t in enumerate(tw):
            F.write('T %.4f %.4f %.4f %s\n' % (t.eta(), t.phi(), t.et(), tkeys.get(k, '-')))
        F.write('# GJ generator jets (ak4GenJets): pt eta phi\n')
        for g in gj:
            F.write('GJ %.4f %.4f %.4f\n' % (g.pt(), g.eta(), g.phi()))
        F.write('# F fractions: collection jet chf nhf phf elf muf hfhf hfemf\n')
        for (lab, name), f in fr.items():
            F.write('F %s %s %s\n' % (lab, name, ' '.join('%.4f' % x for x in f[:7])))


if __name__ == '__main__':
    main()
