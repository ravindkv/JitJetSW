#!/usr/bin/env python3
"""trackPages_16_Track.py: the pages of chapter 16 (the tracks), from the RECO file of chapter 15 and the dump of
plugins/RecoDump.cc (doTracker, doTracks).

    python3 trackPages_16_Track.py ../15_CaloHit/out/step7_RECO_15_CaloHit.root out/dump_16_Track.root out/track_16_Track.pdf "label"

Pages (out/track_16_Track.pdf and out/track_16_Track_<page>_run1_event1.png):
  clusters  step 1: the pixel and strip clusters in the wedge of the b jet (|Delta phi| < 0.3), r against z, by origin
  followed  step 2: the track of the b jet followed through initialStep: its hits, the seed, the clusters around it
  iterations step 3: generalTracks by the iteration that found them, all and highPurity, by origin
  bjet      step 4: the tracks and the charged signal particles around the b jet, eta-phi
  etaphi    the ledger display: the highPurity tracks of the event, eta-phi, by origin, the generator jets
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

COL = {'signal': ROOT.kRed + 1, 'in-time': ROOT.kAzure + 1, 'out-of-time': ROOT.kGray + 1, 'none': ROOT.kBlack,
       'fake': ROOT.kOrange + 7}
LABEL = {'signal': 'signal', 'in-time': 'in-time pileup', 'out-of-time': 'out-of-time pileup', 'none': 'no particle',
         'fake': 'fake (no particle)'}
ITER_ORDER = ['initialStep', 'lowPtQuadStep', 'highPtTripletStep', 'lowPtTripletStep', 'detachedQuadStep',
              'detachedTripletStep', 'pixelPairStep', 'mixedTripletStep', 'pixelLessStep', 'tobTecStep',
              'jetCoreRegionalStep', 'displacedRegionalStep', 'muonSeededStepInOut', 'muonSeededStepOutIn']


def origin(tp, bx, ev, track=False):
    if tp < 0:
        return 'fake' if track else 'none'
    if bx != 0:
        return 'out-of-time'
    return 'signal' if ev == 0 else 'in-time'


def main():
    reco, dumpf, pdf, label = sys.argv[1:5]
    ev = rc.Event(reco)
    jets = rc.signal_jets(ev)
    gps = ev.get('vector<reco::GenParticle>', 'genParticles')
    pv = next(p for p in gps if abs(p.pdgId()) == 5 and p.status() == 23)
    vx, vy, vz = pv.vx(), pv.vy(), pv.vz()
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    HP = ROOT.reco.TrackBase.highPurity
    cl = rc.tree_rows(dumpf, 'tkcl')
    trk = rc.tree_rows(dumpf, 'trk')
    tps = rc.tree_rows(dumpf, 'tp')
    hits = {}
    for h in rc.tree_rows(dumpf, 'trkhit'):
        hits.setdefault(h['trk'], []).append(h)
    page = rd.Page(pdf)
    jb = jets['b']

    # ------------------------------------------------------------------------------------------------ clusters
    page.begin()
    page.frame('step 1: the clusters in the #phi wedge of the b jet (|#Delta#phi| < 0.3)', -280, 0, 0, 115, 'z [cm]', 'r [cm]')
    n = {}
    for o in ('out-of-time', 'in-time', 'none', 'signal'):
        g = page.k(ROOT.TGraph())
        for c in cl:
            if origin(c['tp'], c['tpbx'], c['tpev']) != o or c['z'] > 0:
                continue
            if abs(rd.wrap(math.atan2(c['y'], c['x']) - jb.phi())) > 0.3:
                continue
            g.SetPoint(g.GetN(), c['z'], math.hypot(c['x'], c['y']))
        n[o] = g.GetN()
        g.SetMarkerStyle(20)
        g.SetMarkerSize(0.45 if o != 'signal' else 0.7)
        g.SetMarkerColor(COL[o])
        if g.GetN():
            g.Draw('P')
    # the direction of the b jet from the signal collision
    th = 2 * math.atan(math.exp(-jb.eta()))
    page.line(vz, 0, vz + 115 / math.tan(th), 115, rd.GEN_COLOR, 2, 2)
    page.line(vz, 0, vz, 3, ROOT.kBlack, 2)
    page.label(label)
    page.text('clusters (pixel and strip, one dot each),', 0.024)
    page.text('their particle by the cluster association:', 0.024)
    for o in ('signal', 'in-time', 'out-of-time', 'none'):
        page.text('  %s: %d' % (LABEL[o], n[o]), 0.024, COL[o])
    page.text('a strip cluster sits at the middle of its strip:', 0.022)
    page.text('columns in the barrel, rows in the endcaps', 0.022)
    page.text('dashed: the b jet seen from the collision', 0.022, rd.GEN_COLOR)
    page.text('(#eta = %.2f), z < 0 half only' % jb.eta(), 0.022, rd.GEN_COLOR)
    page.print('clusters')

    # ------------------------------------------------------------------------------------------------ followed
    cand = [r for r in trk if r['tpbx'] == 0 and r['tpev'] == 0 and r['tp'] >= 0
            and rc.dr(gt[r['idx']].eta(), gt[r['idx']].phi(), jb.eta(), jb.phi()) < 0.4
            and ROOT.reco.TrackBase.algoName(gt[r['idx']].originalAlgo()) == 'initialStep']
    f = max(cand, key=lambda r: gt[r['idx']].pt())
    tr = gt[f['idx']]
    hs = sorted(hits[f['idx']], key=lambda h: math.hypot(h['x'], h['y']))
    seed_ids = set()
    try:
        seed_ids = {h.geographicalId().rawId() for h in tr.seedRef().get().recHits()}
    except Exception:  # noqa: BLE001
        pass
    page.begin()
    rr = lambda h: math.hypot(h['x'], h['y'])  # noqa: E731
    zmin = min(h['z'] - 0.5 * h['striplen'] for h in hs) - 8
    rmax = max(rr(h) + 0.5 * h['striplen'] for h in hs) + 6
    page.frame('step 2: a track of the b jet, from its seed to the last hit', zmin, vz + 5, 0, rmax, 'z [cm]', 'r [cm]')
    near = page.k(ROOT.TGraph())
    for c in cl:
        if abs(rd.wrap(math.atan2(c['y'] - vy, c['x'] - vx) - tr.phi())) < 0.05 and zmin < c['z'] < vz + 5:
            near.SetPoint(near.GetN(), c['z'], math.hypot(c['x'], c['y']))
    near.SetMarkerStyle(24)
    near.SetMarkerSize(0.6)
    near.SetMarkerColor(ROOT.kGray + 1)
    if near.GetN():
        near.Draw('P')
    # the track in r-z: a straight line (z grows linearly with the path length; r is the path length to 0.1 %
    # for a radius of curvature of metres), from its point of closest approach to the beam line
    sh = math.sinh(tr.eta())
    r_end = rmax - 6
    page.line(tr.vz(), 0, tr.vz() + r_end * sh, r_end, ROOT.kRed + 1, 2, 1)
    nseed = 0
    for h in hs:
        if h['subdet'] <= 2:
            st = 29 if h['detid'] in seed_ids else 20
            nseed += st == 29
            page.marker(h['z'], rr(h), st, ROOT.kBlack if st == 29 else ROOT.kRed + 1, 2.2 if st == 29 else 1.2)
        elif h['subdet'] in (3, 5):  # barrel strips run along z
            page.line(h['z'] - 0.5 * h['striplen'], rr(h), h['z'] + 0.5 * h['striplen'], rr(h), ROOT.kAzure + 2, 3)
        else:  # endcap strips run (nearly) radially
            page.line(h['z'], rr(h) - 0.5 * h['striplen'], h['z'], rr(h) + 0.5 * h['striplen'], ROOT.kAzure + 2, 3)
    page.label(label)
    page.text('generalTracks[%d], found by initialStep' % f['idx'])
    page.text('p_{T} = %.2f #pm %.2f GeV, #eta = %.3f' % (tr.pt(), tr.ptError(), tr.eta()))
    hp = tr.hitPattern()
    page.text('%d hits: %d pixel, %d strip; #chi^{2}/ndof = %.1f/%d' % (hp.numberOfValidHits(), hp.numberOfValidPixelHits(),
                                                                     hp.numberOfValidStripHits(), tr.chi2(), int(tr.ndof())))
    page.text('red line: the fitted track; stars: the %d pixel' % nseed, 0.024)
    page.text('hits of its seed; red dots: other pixel hits', 0.024)
    page.text('blue bars: its strip hits; a strip measures', 0.024, ROOT.kAzure + 2)
    page.text('one coordinate, the hit is somewhere on it', 0.024, ROOT.kAzure + 2)
    page.text('grey circles: other clusters within', 0.024, ROOT.kGray + 1)
    page.text('|#Delta#phi| < 0.05 of the track', 0.024, ROOT.kGray + 1)
    page.text('truth: %.0f %% of the hits from one signal' % (100 * f['frac']), 0.024)
    p = next((x for x in tps if x['idx'] == f['tp']), None)
    if p:
        page.text('particle, pdg %d, p_{T} = %.2f GeV' % (p['pdg'], p['pt']), 0.024)
    page.print('followed')

    # ------------------------------------------------------------------------------------------------ iterations
    page.begin()
    names = [n for n in ITER_ORDER if any(ROOT.reco.TrackBase.algoName(t.originalAlgo()) == n for t in gt)]
    hs_ = {}
    org = {r['idx']: origin(r['tp'], r['tpbx'], r['tpev'], True) for r in trk}
    stack = ROOT.THStack('itstack', 'step 3: generalTracks by the iteration that found them (highPurity)')
    page.k(stack)
    for o in ('signal', 'in-time', 'out-of-time', 'fake'):
        h = page.k(ROOT.TH1F('it_' + o, '', len(names), 0, len(names)))
        h.SetDirectory(0)
        h.SetFillColor(COL[o])
        h.SetLineColor(COL[o])
        hs_[o] = h
    allh = page.k(ROOT.TH1F('it_all', '', len(names), 0, len(names)))
    allh.SetDirectory(0)
    for i, t in enumerate(gt):
        nme = ROOT.reco.TrackBase.algoName(t.originalAlgo())
        k = names.index(nme)
        allh.Fill(k)
        if t.quality(HP):
            hs_[org[i]].Fill(k)
    for o in ('signal', 'in-time', 'out-of-time', 'fake'):
        stack.Add(hs_[o])
    stack.SetMaximum(allh.GetMaximum() * 1.15)
    stack.Draw('HIST')
    for k, nme in enumerate(names):
        stack.GetXaxis().SetBinLabel(k + 1, nme.replace('Step', '').replace('Regional', ''))
    stack.GetXaxis().SetLabelSize(0.04)
    stack.GetXaxis().LabelsOption('v')
    stack.GetYaxis().SetTitle('tracks')
    allh.SetLineColor(ROOT.kBlack)
    allh.SetLineStyle(2)
    allh.SetLineWidth(2)
    allh.Draw('HIST SAME')
    page.pad.SetBottomMargin(0.24)
    page.label(label)
    page.text('generalTracks: %d, highPurity %d' % (gt.size(), sum(1 for t in gt if t.quality(HP))))
    page.text('filled: highPurity tracks, by origin:', 0.024)
    for o in ('signal', 'in-time', 'out-of-time', 'fake'):
        page.text('  %s: %d' % (LABEL[o], int(hs_[o].Integral())), 0.024, COL[o])
    page.text('dashed: all tracks of the iteration', 0.024)
    page.print('iterations')
    page.pad.SetBottomMargin(0.10)

    # ------------------------------------------------------------------------------------------------ bjet
    page.begin()
    d = 0.6
    page.frame('step 4: the tracks of the b jet and the truth', jb.eta() - d, jb.eta() + d, jb.phi() - d, jb.phi() + d)
    page.circle(jb.eta(), jb.phi(), 0.4, rd.GEN_COLOR, 3)
    sig = [p for p in tps if p['ev'] == 0 and p['pt'] > 0.9 and abs(p['eta']) < 2.4 and math.hypot(p['vx'], p['vy']) < 3.5
           and abs(p['vz']) < 30]
    nmiss = 0
    for p in sig:
        if abs(p['eta'] - jb.eta()) < d and abs(rd.wrap(p['phi'] - jb.phi())) < d and p['trk'] < 0:
            page.marker(p['eta'], jb.phi() + rd.wrap(p['phi'] - jb.phi()), 24, ROOT.kRed + 1, 1.0 + 0.5 * math.sqrt(p['pt']))
            nmiss += 1
    cnt = {}
    for i, t in enumerate(gt):
        if not t.quality(HP) or t.pt() < 0.5:
            continue
        if abs(t.eta() - jb.eta()) < d and abs(rd.wrap(t.phi() - jb.phi())) < d:
            o = org[i]
            cnt[o] = cnt.get(o, 0) + 1
            page.marker(t.eta(), jb.phi() + rd.wrap(t.phi() - jb.phi()), 20, COL[o], 0.6 + 0.5 * math.sqrt(t.pt()))
    page.label(label)
    page.text('highPurity tracks with p_{T} > 0.5 GeV (dots,', 0.024)
    page.text('size ~ #sqrt{p_{T}}), by origin:', 0.024)
    for o in ('signal', 'in-time', 'out-of-time', 'fake'):
        page.text('  %s: %d' % (LABEL[o], cnt.get(o, 0)), 0.024, COL[o])
    page.text('open red circles: trackable signal particles', 0.024, ROOT.kRed + 1)
    page.text('  without a track: %d' % nmiss, 0.024, ROOT.kRed + 1)
    page.text('magenta: the generator jet, R = 0.4', 0.024, rd.GEN_COLOR)
    page.print('bjet')

    # ------------------------------------------------------------------------------------------------ etaphi
    page.begin()
    page.frame('the highPurity tracks of the event (p_{T} > 1 GeV)', -4.4, 4.4, -math.pi, math.pi)
    page.eta_lines((2.5,), ROOT.kAzure - 4, 2)
    cnt = {}
    for i, t in enumerate(gt):
        if not t.quality(HP) or t.pt() < 1:
            continue
        o = org[i]
        cnt[o] = cnt.get(o, 0) + 1
        page.marker(t.eta(), t.phi(), 20, COL[o], 0.5 + 0.4 * math.sqrt(t.pt()))
    for name, j in jets.items():
        page.circle(j.eta(), j.phi(), 0.4, rd.GEN_COLOR, 2)
        page.note(j.eta() + 0.3, j.phi() + 0.5,
                  '%s jet' % ('b' if name == 'b' else '#bar{b}'), rd.GEN_COLOR, 0.03, 12, True)
    page.label(label)
    page.text('highPurity tracks, p_{T} > 1 GeV (size ~ #sqrt{p_{T}}):', 0.024)
    for o in ('signal', 'in-time', 'out-of-time', 'fake'):
        page.text('  %s: %d' % (LABEL[o], cnt.get(o, 0)), 0.024, COL[o])
    page.text('blue dashed: |#eta| = 2.5, the end of the strip', 0.022, ROOT.kAzure - 4)
    page.text('tracker; the pixel disks reach |#eta| #approx 3', 0.022, ROOT.kAzure - 4)
    page.text('the #bar{b} jet (#eta = %.2f) is beyond both' % jets['bbar'].eta(), 0.022, rd.GEN_COLOR)
    page.print('etaphi')
    for p_ in page.close():
        print('  page %s' % os.path.basename(p_))


if __name__ == '__main__':
    main()
