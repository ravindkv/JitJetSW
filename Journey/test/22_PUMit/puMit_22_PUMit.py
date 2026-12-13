#!/usr/bin/env python3
"""puMit_22_PUMit.py: the numbers of chapter 22 (PUMit): charged-hadron subtraction (CHS) and PUPPI on the particle-flow
candidates of the event 1:1:1, the mixed event.

    python3 puMit_22_PUMit.py <RECO file> <pumit_22_PUMit.root> <dump_17_Vertex.root> <ledger_22_PUMit.txt> \\
        > pumit_22_PUMit.txt

Inputs: particleFlow, offlinePrimaryVertices, the PUPPI weights (ValueMap 'puppi'), the jets ak4PFJets, ak4PFJetsCHS,
ak4PFJetsPuppi, ak8PFJetsPuppi, fixedGridRhoFastjetAll, genParticles, ak4GenJets of the RECO file; the products of the
small job of the chapter (process PU22: goodOfflinePrimaryVertices22, pfPileUpJME22, pfNoPileUpJME22, puppi22 with its
diagnostics, ak4PFJetsCHS22, ak4PFJetsPuppi22); the truth of every track (the dump of chapter 17).

Sections of the output:
  1  the pileup in our jets: the charged hadrons of the cones by their collision (truth), rho x area
  2  CHS: PFPileUpAlgo redone (the vertex of highest fit weight among goodOfflinePrimaryVertices; vertex 1 or 2 within
     0.2 cm of vertex 0 kept; no vertex kept) and checked against pfPileUpJME22; the truth of what is removed and kept
  3  PUPPI: the class of every particle as PuppiProducer gives it (1 vertex 0, 2 pileup, 0 neither: weighted), the
     number of vertices of the neutral threshold, the median and RMS of alpha per region, the weights recomputed from
     the diagnostics (alpha, median, RMS) and checked against the ValueMap; the weighted pT by kind and region
  4  CHS and PUPPI side by side: the jets, the cones of the two jets of the signal, the jets above 5 GeV
The ledger file ends with a line "## ledger ...". The table of every candidate (cands_22_PUMit.txt, next to the
ledger) feeds the pages.
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
from recoCommon import Event, dr, signal_jets, visible_pt, tree_rows  # noqa: E402
import ROOT  # noqa: E402

NAMES = {1: 'h', 2: 'e', 3: 'mu', 4: 'gamma', 5: 'h0', 6: 'h_HF', 7: 'egamma_HF'}
ORDER = ('h', 'e', 'mu', 'gamma', 'h0', 'h_HF', 'egamma_HF')
CONE = 0.4
# PUPPI of the RECO job (params_22_PUMit.txt): the regions in |eta| and their settings
REGIONS = [  # name, eta min, eta max, MinNeutralPt, MinNeutralPtSlope, MedEtaSF, RMSEtaSF, useCharged, rmsPtMin
    ('|eta|<2.5', 0.0, 2.5, 0.2, 0.015, 1.0, 1.0, True, 0.1),
    ('2.5-3.0', 2.5, 3.0, 1.7, 0.08, 0.9, 1.2, False, 0.5),
    ('|eta|>3.0', 3.0, 10.0, 2.0, 0.08, 0.75, 0.95, False, 0.5),
]
P = dict(DeltaZCut=0.3, DeltaZCutForChargedFromPUVtxs=0.2, EtaMinUseDeltaZ=2.4, NumOfPUVtxsForCharged=2, PtMaxCharged=20.,
         PtMinForFromPV2Recovery=4., PtMaxPhotons=20., EtaMaxPhotons=2.5, PtMaxNeutrals=200., PtMaxNeutralsStartSlope=20.,
         MinPuppiWeight=0.01, vtxNdofCut=4, vtxZCut=24.)


def region(eta):
    for r in REGIONS:
        if r[1] <= abs(eta) < r[2]:
            return r
    return None


def main():
    reco, pumit, dump17, ledger_path = sys.argv[1:5]
    ev = Event(reco)
    ev22 = Event(pumit)
    pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
    opv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
    good = ev22.get('vector<reco::Vertex>', 'goodOfflinePrimaryVertices22')
    jets = signal_jets(ev)
    kind = [NAMES[p.particleId()] for p in pf]
    n = pf.size()

    # truth of the tracks (chapter 17): (collision, crossing, pdg, pt); frac = 0: no particle
    truth = {}
    for e in tree_rows(dump17, 'trk'):
        if float(e['frac']) > 0:
            truth[int(e['idx'])] = (int(e['tpev']), int(e['tpbx']), int(e['tppdg']), float(e['tppt']))

    def origin(i):
        p = pf[i]
        if p.trackRef().isNull():
            return 'no track'
        t = truth.get(p.trackRef().key())
        if t is None:
            return 'no particle'
        if t[:2] == (0, 0):
            return 'signal'
        return 'pileup in time' if t[1] == 0 else 'pileup out of time'

    def weights_of(vertices):
        w = []
        for v in vertices:
            d = {}
            for k in range(v.tracksSize()):
                r = v.trackRefAt(k)
                wt = v.trackWeight(r)
                if wt > 0:
                    d[r.key()] = wt
            w.append(d)
        return w

    print('== puMit_22_PUMit: CHS and PUPPI on the particle-flow candidates of the event 1:1:1, the mixed event')
    for name in ('bbar', 'b'):
        j = jets[name]
        print('%-4s jet (generator): pt %.1f eta %.3f phi %.3f, visible pt %.1f' %
              (name, j.pt(), j.eta(), j.phi(), visible_pt(j)))
    rho = ev.get('double', 'fixedGridRhoFastjetAll')
    rho = rho[0] if hasattr(rho, '__getitem__') else float(rho)
    area = math.pi * CONE ** 2
    print('rho (fixedGridRhoFastjetAll) %.3f GeV per unit area; a cone of R = 0.4 (area %.4f): rho x area %.2f GeV' %
          (rho, area, rho * area))

    # -------------------------------------------------------------------------------------- 1. the pileup in the jets
    print('\n-- 1. The pileup in our jets: the charged hadrons in the cones (Delta R < 0.4) by the collision of their track')
    cones = {}
    for name in ('b', 'bbar'):
        j = jets[name]
        cones[name] = [i for i in range(n) if dr(pf[i].eta(), pf[i].phi(), j.eta(), j.phi()) < CONE]
    for name in ('b', 'bbar'):
        c = collections.Counter()
        cp = collections.Counter()
        for i in cones[name]:
            k = kind[i]
            o = origin(i) if k in ('h', 'e', 'mu') else ('HF' if 'HF' in k else 'neutral')
            c[o] += 1
            cp[o] += pf[i].pt()
        print('   %-4s jet: %s' % (name, ', '.join('%s %d (pT %.2f)' % (o, c[o], cp[o]) for o in
                                                  ('signal', 'pileup in time', 'pileup out of time', 'no particle',
                                                   'no track', 'neutral', 'HF') if c[o])))
    ch_all = collections.Counter()
    ch_allp = collections.Counter()
    for i in range(n):
        if kind[i] == 'h':
            o = origin(i)
            ch_all[o] += 1
            ch_allp[o] += pf[i].pt()
    print('   all charged hadrons: %s' % ', '.join('%s %d (pT %.1f)' % (o, ch_all[o], ch_allp[o]) for o in
                                                  ('signal', 'pileup in time', 'pileup out of time', 'no particle')))

    # ----------------------------------------------------------------------------------------------------- 2. CHS
    print('\n-- 2. CHS (pfPileUpJME, PFPileUpAlgo): a charged hadron is removed if its track has its largest fit weight in')
    print('   a vertex of goodOfflinePrimaryVertices other than the first, unless that vertex is the 2nd or 3rd and the')
    print('   candidate is within 0.2 cm of the first in z; electrons, muons and neutral particles are never touched')
    print('   offlinePrimaryVertices %d, goodOfflinePrimaryVertices %d (not fake, ndof >= 4, |z| <= 24 cm, rho <= 2 cm)' %
          (opv.size(), good.size()))
    gw = weights_of(good)
    z0 = good[0].z()
    chs = {}   # index -> (decision, vertex index)
    for i in range(n):
        if kind[i] != 'h':
            continue
        key = pf[i].trackRef().key()
        best, iv = 0., -1
        for k, d in enumerate(gw):
            if d.get(key, 0.) > best:
                best, iv = d[key], k
        if iv == -1:
            chs[i] = ('kept: in no vertex fit', iv)
        elif iv == 0:
            chs[i] = ('kept: vertex 0', iv)
        elif iv <= 2 and abs(pf[i].vertex().z() - z0) < 0.2:
            chs[i] = ('kept: vertex 1 or 2 within 0.2 cm', iv)
        else:
            chs[i] = ('removed: another vertex', iv)
    pu22 = ev22.get('vector<edm::FwdPtr<reco::PFCandidate> >', 'pfPileUpJME22')
    nopu22 = ev22.get('vector<edm::FwdPtr<reco::PFCandidate> >', 'pfNoPileUpJME22')
    removed_job = {pu22[k].ptr().key() for k in range(pu22.size())}
    removed_here = {i for i, (d, _) in chs.items() if d.startswith('removed')}
    print('   the job: pfPileUpJME22 %d candidates, pfNoPileUpJME22 %d; redone here: %d removed; the same set: %s' %
          (pu22.size(), nopu22.size(), len(removed_here), removed_here == removed_job))
    dec = collections.Counter(d for d, _ in chs.values())
    decp = collections.Counter()
    for i, (d, _) in chs.items():
        decp[d] += pf[i].pt()
    for d in ('kept: vertex 0', 'kept: vertex 1 or 2 within 0.2 cm', 'kept: in no vertex fit', 'removed: another vertex'):
        print('     %-36s %5d charged hadrons, pT %7.1f GeV' % (d, dec[d], decp[d]))
    print('   by truth (charged hadrons; pT in GeV):')
    print('     %-36s %18s %18s %18s %18s' % ('', 'signal', 'pileup in time', 'pileup out of time', 'no particle'))
    for d in ('kept: vertex 0', 'kept: vertex 1 or 2 within 0.2 cm', 'kept: in no vertex fit', 'removed: another vertex'):
        row = []
        for o in ('signal', 'pileup in time', 'pileup out of time', 'no particle'):
            s = [i for i, (dd, _) in chs.items() if dd == d and origin(i) == o]
            row.append('%5d %11.2f' % (len(s), sum(pf[i].pt() for i in s)))
        print('     %-36s %s' % (d, ' '.join('%18s' % r for r in row)))
    # why a track is in no fit of goodOfflinePrimaryVertices: the track selection of the vertex finding (chapter 17,
    # TrackFilterForPVFinding: |eta| < 2.4, IP significance to the beam line < 4, >= 2 pixel and >= 5 silicon layers,
    # chi2/ndof < 10), a vertex that fails goodOfflinePrimaryVertices, or a weight 0 in every fit
    bs = ev.get('reco::BeamSpot', 'offlineBeamSpot')
    allw = weights_of(opv)
    goodz = {round(v.z(), 6) for v in good}
    reason = collections.Counter()
    reasonp = collections.Counter()
    reason_o = collections.Counter()
    for i, (d, _) in chs.items():
        if d != 'kept: in no vertex fit':
            continue
        t = pf[i].trackRef()
        hp = t.hitPattern()
        sig = abs(t.dxy(bs.position())) / math.hypot(t.dxyError(), bs.BeamWidthX())
        if abs(t.eta()) >= 2.4:
            r = 'track |eta| >= 2.4'
        elif sig >= 4:
            r = 'impact parameter to the beam line >= 4 sigma'
        elif hp.pixelLayersWithMeasurement() < 2 or hp.trackerLayersWithMeasurement() < 5 or t.normalizedChi2() >= 10:
            r = 'fewer than 2 pixel or 5 silicon layers, or chi2/ndof >= 10'
        elif any(allw[k].get(t.key(), 0.) > 0 for k in range(opv.size()) if round(opv[k].z(), 6) not in goodz):
            r = 'in the fit of a vertex not in goodOfflinePrimaryVertices'
        else:
            r = 'selected, but no fit gave it a weight'
        reason[r] += 1
        reasonp[r] += pf[i].pt()
        reason_o[(r, 'pileup' if origin(i).startswith('pileup') else origin(i))] += pf[i].pt()
    print('   the charged hadrons in no vertex fit, by reason (the track selection of the vertex finding redone; the '
          'significance with the beam width %.4f cm):' % bs.BeamWidthX())
    for r in ('track |eta| >= 2.4', 'impact parameter to the beam line >= 4 sigma',
              'fewer than 2 pixel or 5 silicon layers, or chi2/ndof >= 10',
              'in the fit of a vertex not in goodOfflinePrimaryVertices', 'selected, but no fit gave it a weight'):
        print('     %-60s %4d  pT %6.1f GeV (signal %.1f, pileup %.1f, no particle %.1f)' % (
            r, reason[r], reasonp[r], reason_o[(r, 'signal')], reason_o[(r, 'pileup')], reason_o[(r, 'no particle')]))
    pu_tot = sum(pf[i].pt() for i in chs if origin(i).startswith('pileup'))
    pu_rem = sum(pf[i].pt() for i in removed_here if origin(i).startswith('pileup'))
    sig_tot = sum(pf[i].pt() for i in chs if origin(i) == 'signal')
    sig_rem = sum(pf[i].pt() for i in removed_here if origin(i) == 'signal')
    print('   pileup charged hadrons: %.1f of %.1f GeV removed (%.1f %%); signal: %.2f of %.2f GeV removed' %
          (pu_rem, pu_tot, 100 * pu_rem / pu_tot, sig_rem, sig_tot))
    for i in sorted(removed_here, key=lambda i: -pf[i].pt()):
        if origin(i) == 'signal':
            t = truth[pf[i].trackRef().key()]
            print('     signal removed: pT %.2f eta %.3f, vertex %d (z %.3f cm, the candidate at z %.3f cm, vertex 0 at %.3f cm)'
                  ' | pdg %d' % (pf[i].pt(), pf[i].eta(), chs[i][1], good[chs[i][1]].z(), pf[i].vertex().z(), z0, t[2]))
    for name in ('b', 'bbar'):
        c = [i for i in cones[name] if kind[i] == 'h']
        print('   %-4s jet cone: charged hadrons %d (pT %.2f): ' % (name, len(c), sum(pf[i].pt() for i in c)) +
              ', '.join('%s %d (pT %.2f, of it pileup %.2f)' % (d, sum(1 for i in c if chs[i][0] == d),
                                                               sum(pf[i].pt() for i in c if chs[i][0] == d),
                                                               sum(pf[i].pt() for i in c if chs[i][0] == d and
                                                                   origin(i).startswith('pileup')))
                        for d in ('kept: vertex 0', 'kept: vertex 1 or 2 within 0.2 cm', 'kept: in no vertex fit',
                                  'removed: another vertex') if any(chs[i][0] == d for i in c)))

    # why the hardest tracks of the b jet are in no vertex fit: their impact parameters, and their generator particle
    print('   the charged candidates of the b jet cone above 2 GeV: impact parameters to vertex 0 and the generator particle')
    v0 = opv[0]
    gp = ev.get('vector<reco::GenParticle>', 'genParticles')
    jb = jets['b']
    for i in sorted(cones['b'], key=lambda i: -pf[i].pt()):
        p = pf[i]
        if p.charge() == 0 or p.pt() < 2 or p.trackRef().isNull():
            continue
        t = p.trackRef()
        dxy, dz = t.dxy(v0.position()), t.dz(v0.position())
        best = None
        for g in gp:
            if g.status() != 1 or g.charge() == 0:
                continue
            d = dr(g.eta(), g.phi(), p.eta(), p.phi())
            if d < 0.02 and abs(g.pt() - p.pt()) < 0.3 * p.pt() and (best is None or d < best[0]):
                best = (d, g)
        txt = 'no generator particle within Delta R 0.02 and 30 % in pT'
        if best:
            g = best[1]
            chain, m = [], g
            while m.numberOfMothers() > 0 and len(chain) < 5:
                m = m.mother(0)
                chain.append(m.pdgId())
            txt = 'generator pdg %d pT %.2f made at rho %.3f cm, z %.3f cm; mothers %s' % (
                g.pdgId(), g.pt(), math.hypot(g.vx(), g.vy()), g.vz(), ' '.join('%d' % c for c in chain))
        print('     %-3s pT %6.2f eta %7.3f | dxy %7.4f +- %.4f cm (%4.1f sigma), dz %7.4f +- %.4f cm (%4.1f sigma) | %s | %s' % (
            kind[i], p.pt(), p.eta(), dxy, t.dxyError(), abs(dxy) / t.dxyError(), dz, t.dzError(), abs(dz) / t.dzError(),
            chs[i][0] if i in chs else 'not a charged hadron', txt))
    print('   vertex 0 at x %.4f, y %.4f, z %.4f cm' % (v0.x(), v0.y(), v0.z()))

    # ---------------------------------------------------------------------------------------------------- 3. PUPPI
    print('\n-- 3. PUPPI (puppi, PuppiProducer)')
    npu = sum(1 for v in opv if not v.isFake() and v.ndof() >= P['vtxNdofCut'] and abs(v.z()) <= P['vtxZCut'])
    print('   vertices counted for the neutral threshold (offlinePrimaryVertices, not fake, ndof >= 4, |z| <= 24 cm): %d' % npu)
    for r in REGIONS:
        print('     %-10s neutral threshold %.3f + %.3f x %d = %.2f GeV; alpha from %s; median x %.2f, RMS x %.2f' %
              (r[0], r[3], r[4], npu, r[3] + r[4] * npu, 'the charged particles of vertex 0' if r[7] else 'all particles',
               r[5], r[6]))
    ow = weights_of(opv)
    pclass = []
    nearest = {}  # charged in no fit: the vertex nearest in dz, its |dz|, and |dz| to vertex 0
    for i in range(n):
        p = pf[i]
        if p.charge() == 0:
            pclass.append((0, 'neutral'))
            continue
        tref = p.trackRef()
        gref = p.gsfTrackRef()
        pdz = -9999.
        if tref.isNonnull():
            pdz = tref.dz(opv[0].position())
        elif gref.isNonnull():
            pdz = gref.dz(opv[0].position())
        closest, vid = None, 0
        curdz, cfu = 9999., -9999
        for k, v in enumerate(opv):
            if tref.isNonnull() and ow[k].get(tref.key(), 0.) > 0:
                closest, vid = k, k
                break
            tmp = 99999.
            if tref.isNonnull():
                tmp = tref.dz(v.position())
            elif gref.isNonnull():
                tmp = gref.dz(v.position())
            if abs(tmp) < curdz:
                curdz, cfu = abs(tmp), k
        if closest is not None:
            if vid == 0:
                pclass.append((1, 'charged: in the fit of vertex 0'))
            elif vid <= P['NumOfPUVtxsForCharged'] and abs(pdz) < P['DeltaZCutForChargedFromPUVtxs']:
                pclass.append((1, 'charged: vertex 1 or 2, within 0.2 cm of vertex 0'))
            else:
                pclass.append((2, 'charged: in the fit of another vertex'))
            continue
        frompv = 2 if cfu == 0 else 1
        nearest[i] = (cfu, curdz, abs(pdz))
        if p.pt() > P['PtMaxCharged']:
            pclass.append((1, 'charged: in no fit, above 20 GeV'))
        elif abs(p.eta()) >= P['EtaMinUseDeltaZ'] and abs(pdz) < P['DeltaZCut']:
            pclass.append((1, 'charged: in no fit, |eta| >= 2.4 and |dz| < 0.3 cm'))
        elif frompv == 2 and p.pt() > P['PtMinForFromPV2Recovery']:
            pclass.append((1, 'charged: in no fit, vertex 0 nearest, above 4 GeV'))
        else:
            pclass.append((0, 'charged: in no fit, weighted'))
    cls = collections.Counter(c for _, c in pclass)
    clsp = collections.Counter()
    for i, (_, c) in enumerate(pclass):
        clsp[c] += pf[i].pt()
    print('   the class of each particle (id of PuppiProducer: 1 weight 1, 2 weight 0, 0 a weight from alpha):')
    for c in ('charged: in the fit of vertex 0', 'charged: vertex 1 or 2, within 0.2 cm of vertex 0',
              'charged: in no fit, above 20 GeV', 'charged: in no fit, |eta| >= 2.4 and |dz| < 0.3 cm',
              'charged: in no fit, vertex 0 nearest, above 4 GeV', 'charged: in the fit of another vertex',
              'charged: in no fit, weighted', 'neutral'):
        print('     %-52s %5d  pT %8.1f GeV' % (c, cls[c], clsp[c]))

    wm = ev.get('edm::ValueMap<float>', 'puppi')
    wm22 = ev22.get('edm::ValueMap<float>', 'puppi22')
    pid, pid22 = wm.begin().id(), wm22.begin().id()
    w = [wm.get(pid, i) for i in range(n)]
    w22 = [wm22.get(pid22, i) for i in range(n)]
    print('   the weights of the RECO job (ValueMap puppi) and of puppi22: %d candidates, largest difference %.2g' %
          (n, max(abs(a - b) for a, b in zip(w, w22))))
    alphas = list(ev22.get('vector<double>', 'puppi22:PuppiAlphas'))
    med = list(ev22.get('vector<double>', 'puppi22:PuppiAlphasMed'))
    rms = list(ev22.get('vector<double>', 'puppi22:PuppiAlphasRms'))
    raw = list(ev22.get('vector<double>', 'puppi22:PuppiRawAlphas'))
    print('   diagnostics: PuppiAlphas %d, PuppiAlphasMed %d, PuppiAlphasRms %d, PuppiRawAlphas %d (2 algorithms x %d)' %
          (len(alphas), len(med), len(rms), len(raw), n))
    medrms = collections.OrderedDict()
    for i in range(n):
        r = region(pf[i].eta())
        if r is not None:
            medrms.setdefault(r[0], set()).add((round(med[i], 4), round(rms[i], 4)))
    for r in REGIONS:
        print('     %-10s median of alpha %s, RMS %s' % (r[0], ', '.join('%.4f' % m for m, _ in sorted(medrms[r[0]])),
                                                          ', '.join('%.4f' % s for _, s in sorted(medrms[r[0]]))))
    # the reference: the alphas of the charged particles of pileup vertices with |eta| < 2 (EtaMaxExtrap) and pT > rmsPtMin
    ref_c = [raw[i] for i in range(n) if pclass[i][0] == 2 and abs(pf[i].eta()) < 2.0 and pf[i].pt() > 0.1]
    ref_f = [raw[n + i] for i in range(n) if pclass[i][0] == 2 and abs(pf[i].eta()) < 2.0 and pf[i].pt() > 0.5]
    print('   the reference of the median and RMS: the charged particles of pileup vertices with |eta| < 2.0: %d (central '
          'alpha, pT > 0.1 GeV), %d (forward alpha, pT > 0.5 GeV)' % (len(ref_c), len(ref_f)))
    # the median and RMS redone as PuppiAlgo::computeMedRMS does: two algorithms (central: alpha from the charged
    # particles of vertex 0; forward: alpha from all particles, one algorithm for 2.5-3.0 and > 3.0 with factors per
    # region); the RMS from the alphas below the median only; then the low-pileup correction
    for ia, (aname, ptmin, sfs) in enumerate((('central', 0.1, ((1.0, 1.0, '|eta|<2.5'),)),
                                              ('forward', 0.5, ((0.9, 1.2, '2.5-3.0'), (0.75, 0.95, '|eta|>3.0'))))):
        pups = sorted(raw[ia * n + i] for i in range(n) if pclass[i][0] == 2 and abs(pf[i].eta()) < 2.0 and
                      pf[i].pt() >= ptmin)
        pv = [raw[ia * n + i] for i in range(n) if pclass[i][0] == 1 and abs(pf[i].eta()) < 2.0 and pf[i].pt() >= ptmin]
        num0 = max([k for k, a_ in enumerate(pups) if a_ == 0] or [0])
        m = pups[num0 + int((len(pups) - num0) * 0.5)]
        below = [a_ for a_ in pups if a_ != 0 and a_ <= m]
        r0 = math.sqrt(sum((a_ - m) ** 2 for a_ in below) / len(below))
        npv = sum(1 for a_ in pv if a_ <= m)
        adj = npv / (npv + 0.5 * len(pups))
        q = math.sqrt(ROOT.Math.chisquared_quantile(adj, 1.) * r0) if adj > 0 else 0.
        print('   %s alpha: %d pileup particles (|eta| < 2, pT >= %.1f GeV), %d of them with alpha 0 (no particle in the '
              'cone): median %.4f, RMS of the %d below it %.4f; vertex-0 particles below the median %d of %d -> adjust '
              '%.4f, both lowered by %.4f: median %.4f, RMS %.4f' %
              (aname, len(pups), ptmin, sum(1 for a_ in pups if a_ == 0), m, len(below), r0, npv, len(pv), adj, q, m - q,
               r0 - q))
        for msf, rsf, rg in sfs:
            print('     %-10s x %.2f, x %.2f: median %.4f, RMS %.4f' % (rg, msf, rsf, (m - q) * msf, (r0 - q) * rsf))
    nv0 = sum(1 for i in range(n) if pclass[i][0] == 1 and abs(pf[i].eta()) < 2.0)
    print('   the charged particles of vertex 0 with |eta| < 2.0 (the low-pileup correction compares them with the median): %d'
          % nv0)

    # the weight recomputed for the class 0 from alpha, median and RMS
    def weight(i):
        p = pf[i]
        r = region(p.eta())
        if r is None:
            return 0.
        if pclass[i][0] == 1:
            wt = 1.
        elif pclass[i][0] == 2:
            wt = 0.
        else:
            a = alphas[i]
            if a == 0:
                a = med[i]
            chi2 = (a - med[i]) * abs(a - med[i]) / rms[i] / rms[i]
            wt = ROOT.Math.chisquared_cdf(chi2, 1.) if chi2 > 0 else 0.
        if wt * p.pt() < r[3] + r[4] * npu and pclass[i][0] == 0:
            wt = 0.
        if p.particleId() == 4 and abs(p.eta()) < P['EtaMaxPhotons'] and p.pt() > P['PtMaxPhotons']:
            wt = 1.
        elif pclass[i][0] == 0:
            v = (p.pt() - P['PtMaxNeutralsStartSlope']) / (P['PtMaxNeutrals'] - P['PtMaxNeutralsStartSlope'])
            wt = min(max(v, wt), 1.)
        if wt < P['MinPuppiWeight']:
            wt = 0.
        return wt
    wre = [weight(i) for i in range(n)]
    diff = [abs(a - b) for a, b in zip(w, wre)]
    print('   the weights recomputed here from alpha, median and RMS: largest difference to the job %.2g (%d differ by '
          'more than 1e-4)' % (max(diff), sum(1 for d in diff if d > 1e-4)))
    # what decides the weight of the class 0
    why = collections.Counter()
    whyp = collections.Counter()
    for i in range(n):
        if pclass[i][0] != 0:
            continue
        p = pf[i]
        r = region(p.eta())
        a = alphas[i]
        chi2 = (a - med[i]) * abs(a - med[i]) / rms[i] / rms[i] if a != 0 else 0.
        w0 = ROOT.Math.chisquared_cdf(chi2, 1.) if chi2 > 0 else 0.
        if p.particleId() == 4 and abs(p.eta()) < P['EtaMaxPhotons'] and p.pt() > P['PtMaxPhotons']:
            c = 'photon above 20 GeV: weight 1'
        elif w[i] == 0 and w0 == 0:
            c = 'alpha below the median: weight 0'
        elif w[i] == 0:
            c = 'weighted pT below the threshold: weight 0'
        elif w[i] >= 0.999:
            c = 'weight 1 (alpha far above the median)'
        else:
            c = 'weight between 0 and 1'
        why[(r[0] if r else 'none', c)] += 1
        whyp[(r[0] if r else 'none', c)] += p.pt()
    print('   the particles of class 0 (neutral, and charged in no fit) by region and outcome: count, pT before -> after')
    for (rg, c) in sorted(why):
        s = [i for i in range(n) if pclass[i][0] == 0 and region(pf[i].eta()) and region(pf[i].eta())[0] == rg]
        print('     %-10s %-44s %5d  pT %8.1f' % (rg, c, why[(rg, c)], whyp[(rg, c)]))
    print('   the weighted pT by kind and region [GeV]: sum pT -> sum w pT')
    for k in ORDER:
        s = [i for i in range(n) if kind[i] == k]
        line = '     %-10s %5d: %8.1f -> %8.1f |' % (k, len(s), sum(pf[i].pt() for i in s), sum(w[i] * pf[i].pt() for i in s))
        for r in REGIONS:
            ss = [i for i in s if region(pf[i].eta()) == r]
            line += ' %s %.1f -> %.1f;' % (r[0], sum(pf[i].pt() for i in ss), sum(w[i] * pf[i].pt() for i in ss))
        print(line)
    print('   the charged hadrons by truth: sum pT -> sum w pT')
    for o in ('signal', 'pileup in time', 'pileup out of time', 'no particle'):
        s = [i for i in range(n) if kind[i] == 'h' and origin(i) == o]
        print('     %-20s %5d: %8.1f -> %8.1f' % (o, len(s), sum(pf[i].pt() for i in s), sum(w[i] * pf[i].pt() for i in s)))
    sig0 = [i for i in range(n) if kind[i] == 'h' and origin(i) == 'signal' and w[i] == 0]
    print('   signal charged hadrons of weight 0: %d, pT %.2f GeV; of them removed by CHS %d (pT %.2f), kept by CHS %d '
          '(pT %.2f)' % (len(sig0), sum(pf[i].pt() for i in sig0), sum(1 for i in sig0 if i in removed_here),
                         sum(pf[i].pt() for i in sig0 if i in removed_here), sum(1 for i in sig0 if i not in removed_here),
                         sum(pf[i].pt() for i in sig0 if i not in removed_here)))
    for name in ('b', 'bbar'):
        print('   the %s jet cone: the candidates of pT > 1 GeV with their class and weight' % name)
        for i in sorted(cones[name], key=lambda i: -pf[i].pt()):
            if pf[i].pt() < 1.:
                continue
            near = ' | nearest vertex %d (|dz| %.4f cm; to vertex 0 %.4f cm)' % nearest[i] if i in nearest else ''
            print('     %-10s pT %7.2f eta %7.3f | %-50s alpha %7.3f median %6.3f RMS %5.3f (%.1f RMS) -> weight %.3f | '
                  'CHS %s | %s%s' %
                  (kind[i], pf[i].pt(), pf[i].eta(), pclass[i][1], alphas[i], med[i], rms[i], (alphas[i] - med[i]) / rms[i],
                   w[i], chs[i][0] if i in chs else '-', origin(i) if kind[i] in ('h', 'e', 'mu') else '-', near))

    # ------------------------------------------------------------------------------------------ 4. side by side
    print('\n-- 4. CHS and PUPPI side by side')
    pj = ev.get('vector<reco::PFJet>', 'ak4PFJets')
    cj = ev.get('vector<reco::PFJet>', 'ak4PFJetsCHS')
    uj = ev.get('vector<reco::PFJet>', 'ak4PFJetsPuppi')
    cj22 = ev22.get('vector<reco::PFJet>', 'ak4PFJetsCHS22')
    uj22 = ev22.get('vector<reco::PFJet>', 'ak4PFJetsPuppi22')
    a8 = ev.get('vector<reco::PFJet>', 'ak8PFJetsPuppi')

    def same(a, b):
        return a.size() == b.size() and all(abs(x.pt() - y.pt()) < 1e-3 and abs(x.eta() - y.eta()) < 1e-4
                                            for x, y in zip(a, b))
    print('   the jets clustered again (process PU22) equal those of the RECO file: CHS %s, PUPPI %s' %
          (same(cj, cj22), same(uj, uj22)))
    print('   jets above 5 GeV (jetPtMin): ak4PFJets %d, ak4PFJetsCHS %d, ak4PFJetsPuppi %d; above 30 GeV: %d, %d, %d' %
          (pj.size(), cj.size(), uj.size(), sum(1 for j in pj if j.pt() > 30), sum(1 for j in cj if j.pt() > 30),
           sum(1 for j in uj if j.pt() > 30)))

    def match(coll, g):
        best = None
        for j in coll:
            d = dr(j.eta(), j.phi(), g.eta(), g.phi())
            if d < 0.4 and (best is None or d < best[0]):
                best = (d, j)
        return best[1] if best else None
    jl = {}
    for name in ('b', 'bbar'):
        g = jets[name]
        print('   %-4s jet: generator pT %.1f (visible %.1f)' % (name, g.pt(), visible_pt(g)))
        for lab, coll in (('ak4PFJets', pj), ('ak4PFJetsCHS', cj), ('ak4PFJetsPuppi', uj), ('ak8PFJetsPuppi', a8)):
            j = match(coll, g) if lab != 'ak8PFJetsPuppi' else None
            if lab == 'ak8PFJetsPuppi':
                best = None
                for jj in coll:
                    d = dr(jj.eta(), jj.phi(), g.eta(), g.phi())
                    if d < 0.8 and (best is None or d < best[0]):
                        best = (d, jj)
                j = best[1] if best else None
            if j is None:
                print('     %-16s none' % lab)
                continue
            jl[(name, lab)] = j.pt()
            print('     %-16s pT %7.2f eta %7.3f, %3d constituents, area %.3f | charged had. %.3f, neutral had. %.3f, '
                  'photons %.3f, HF had. %.3f, HF EM %.3f (energy fractions)' %
                  (lab, j.pt(), j.eta(), j.nConstituents(), j.jetArea(), j.chargedHadronEnergyFraction(),
                   j.neutralHadronEnergyFraction(), j.photonEnergyFraction(), j.HFHadronEnergyFraction(),
                   j.HFEMEnergyFraction()))
    # the cones: PF -> CHS -> PUPPI by kind (scalar sum of pT)
    print('   the cones (Delta R < 0.4), scalar sum of pT [GeV]: PF -> CHS -> PUPPI')
    cone_sum = {}
    for name in ('b', 'bbar'):
        for grp, ks in (('charged', ('h', 'e', 'mu')), ('photons', ('gamma',)), ('neutral hadrons', ('h0',)),
                        ('HF', ('h_HF', 'egamma_HF'))):
            s = [i for i in cones[name] if kind[i] in ks]
            a = sum(pf[i].pt() for i in s)
            b = sum(pf[i].pt() for i in s if i not in removed_here)
            c = sum(w[i] * pf[i].pt() for i in s)
            cone_sum[(name, grp)] = (a, b, c)
            print('     %-4s jet %-16s %7.2f -> %7.2f -> %7.2f' % (name, grp, a, b, c))
        a = sum(pf[i].pt() for i in cones[name])
        b = sum(pf[i].pt() for i in cones[name] if i not in removed_here)
        c = sum(w[i] * pf[i].pt() for i in cones[name])
        cone_sum[(name, 'all')] = (a, b, c)
        print('     %-4s jet %-16s %7.2f -> %7.2f -> %7.2f   (generator visible %.1f)' % (name, 'all', a, b, c,
                                                                                          visible_pt(jets[name])))
    lost = collections.Counter()
    lostp = collections.Counter()
    for i in cones['b']:
        if w[i] == 0 and i not in removed_here:
            key = '%s, %s' % (kind[i], origin(i) if kind[i] in ('h', 'e', 'mu') else 'neutral')
            lost[key] += 1
            lostp[key] += pf[i].pt()
    print('   b jet cone: kept by CHS, weight 0 in PUPPI: %s' % ', '.join('%s %d (pT %.2f)' % (k, lost[k], lostp[k])
                                                                         for k in sorted(lost)))
    soft = [i for i in cones['b'] if kind[i] == 'gamma' and w[i] == 0]
    print('   b jet cone: photons of weight 0: %d, pT %.2f GeV, the hardest %.2f GeV; photons of weight > 0: %d, pT %.2f' %
          (len(soft), sum(pf[i].pt() for i in soft), max(pf[i].pt() for i in soft) if soft else 0.,
           sum(1 for i in cones['b'] if kind[i] == 'gamma' and w[i] > 0),
           sum(pf[i].pt() * w[i] for i in cones['b'] if kind[i] == 'gamma')))
    nofit = [i for i in cones['b'] if kind[i] == 'h' and chs[i][0] == 'kept: in no vertex fit']
    print('   b jet cone: charged hadrons kept by CHS whose track is in no vertex fit: %d, pT %.2f GeV (truth: %s)' %
          (len(nofit), sum(pf[i].pt() for i in nofit), ', '.join(origin(i) for i in nofit)))
    cjb = match(cj, jets['b'])
    if cjb is not None:
        # the constituents of the CHS b jet: those charged hadrons whose track is in no fit
        keys = set()
        for k in range(cjb.numberOfDaughters()):
            c = cjb.daughterPtr(k)
            keys.add(c.key())
        nf = [i for i in keys if i < n and kind[i] == 'h' and chs[i][0] == 'kept: in no vertex fit']
        print('   the CHS b jet (ak4PFJetsCHS, pT %.2f): %d constituents; charged hadrons in no vertex fit %d, pT %.2f GeV' %
              (cjb.pt(), len(keys), len(nf), sum(pf[i].pt() for i in nf)))

    # ------------------------------------------------------------------------------------------ the ledger and table
    tot = collections.OrderedDict()
    for grp, ks in (('charged', ('h', 'e', 'mu')), ('photons', ('gamma',)), ('neutral hadrons', ('h0',)),
                    ('HF', ('h_HF', 'egamma_HF'))):
        s = [i for i in range(n) if kind[i] in ks]
        tot[grp] = (len(s), sum(pf[i].pt() for i in s), sum(pf[i].pt() for i in s if i not in removed_here),
                    sum(w[i] * pf[i].pt() for i in s), sum(1 for i in s if i not in removed_here),
                    sum(1 for i in s if w[i] > 0))
    with open(ledger_path, 'w') as F:
        F.write('== ledger_22_PUMit: the particle-flow candidates of chapter 21 -> CHS -> PUPPI, event 1:1:1\n\n')
        F.write('-- 1. Scalar sum of pT [GeV] (counts: candidates; CHS: kept; PUPPI: weight > 0)\n')
        F.write('   %-16s %6s %9s | %6s %9s | %6s %9s\n' % ('', 'PF', 'pT', 'CHS', 'pT', 'PUPPI', 'sum w pT'))
        for g, (nn, a, b, c, nb, nc) in tot.items():
            F.write('   %-16s %6d %9.1f | %6d %9.1f | %6d %9.1f\n' % (g, nn, a, nb, b, nc, c))
        F.write('   %-16s %6d %9.1f | %6d %9.1f | %6d %9.1f\n' % (
            'all', sum(v[0] for v in tot.values()), sum(v[1] for v in tot.values()), sum(v[4] for v in tot.values()),
            sum(v[2] for v in tot.values()), sum(v[5] for v in tot.values()), sum(v[3] for v in tot.values())))
        F.write('   the pileup charged hadrons (truth): %.1f GeV; CHS removes %.1f; PUPPI keeps %.1f\n' %
                (pu_tot, pu_rem, sum(w[i] * pf[i].pt() for i in chs if origin(i).startswith('pileup'))))
        F.write('\n-- 2. The two jets of the signal: the cone (Delta R < 0.4) and the jet, pT [GeV]\n')
        for name in ('b', 'bbar'):
            a, b, c = cone_sum[(name, 'all')]
            F.write('   %-4s jet: cone PF %.2f -> CHS %.2f -> PUPPI %.2f | jets ak4PFJets %.2f, CHS %.2f, PUPPI %.2f | '
                    'generator %.1f (visible %.1f); rho x area %.2f\n' %
                    (name, a, b, c, jl.get((name, 'ak4PFJets'), 0), jl.get((name, 'ak4PFJetsCHS'), 0),
                     jl.get((name, 'ak4PFJetsPuppi'), 0), jets[name].pt(), visible_pt(jets[name]), rho * area))
        F.write('## ledger npu=%d chs_removed=%d puppi_sumwpt=%.1f bjet_puppi=%.2f bbarjet_puppi=%.2f\n' %
                (npu, len(removed_here), sum(v[3] for v in tot.values()), jl.get(('b', 'ak4PFJetsPuppi'), 0),
                 jl.get(('bbar', 'ak4PFJetsPuppi'), 0)))
    with open(os.path.join(os.path.dirname(ledger_path) or '.', 'cands_22_PUMit.txt'), 'w') as F:
        F.write('# index kind pt eta phi z puppi_class weight alpha median rms chs origin\n')
        for i in range(n):
            F.write('%d %s %.4f %.4f %.4f %.4f %d %.5f %.4f %.4f %.4f %s %s\n' % (
                i, kind[i], pf[i].pt(), pf[i].eta(), pf[i].phi(), pf[i].vertex().z(), pclass[i][0], w[i], alphas[i],
                med[i], rms[i], ('removed' if i in removed_here else 'kept') if i in chs else '-',
                origin(i).replace(' ', '_') if kind[i] in ('h', 'e', 'mu') else '-'))
        F.write('# vertices of goodOfflinePrimaryVertices22: index z\n')
        for k, v in enumerate(good):
            F.write('#V %d %.4f\n' % (k, v.z()))


if __name__ == '__main__':
    main()
