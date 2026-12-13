#!/usr/bin/env python3
"""vertexPages_17_Vertex.py: the pages of chapter 17 (the primary vertices), from the RECO file of chapter 15, the dump
of plugins/RecoDump.cc (doTracks) and the output of vertexAssoc_17_Vertex_cfg.py.

    python3 vertexPages_17_Vertex.py ../15_CaloHit/out/step7_RECO_15_CaloHit.root out/dump_17_Vertex.root \\
        out/assoc_17_Vertex.root out/vertex_17_Vertex.pdf "label"

Pages (out/vertex_17_Vertex.pdf and out/vertex_17_Vertex_<page>_run1_event1.png):
  beamspot  step 1: the z of the true collisions of the crossing and the beam spot of the global tag
  zview     steps 2-3: the tracks along the beam line (z at closest approach, pt), the vertices, the true collisions
  zoom      step 4: the 1 cm around the signal: the vertices, and the tracks of the b jet with the vertex they are given
  match     the ledger display: the true collisions against the vertices, matched, merged, split, fake, lost
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

COL = {'signal': ROOT.kRed + 1, 'pileup': ROOT.kAzure + 1, 'fake': ROOT.kOrange + 7}


def main():
    reco, dumpf, assocf, pdf, label = sys.argv[1:6]
    ev = rc.Event(reco)
    av = rc.Event(assocf)
    jets = rc.signal_jets(ev)
    jb = jets['b']
    bs = ev.get('reco::BeamSpot', 'offlineBeamSpot')
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    HP = ROOT.reco.TrackBase.highPurity
    opv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
    tvs = ev.get('vector<TrackingVertex>', ('mix', 'MergedTrackTruth'))
    col = {}
    for tv in tvs:
        e = tv.eventId()
        if e.bunchCrossing() == 0 and e.event() not in col:
            col[e.event()] = tv.position().z()
    trk = {r['idx']: r for r in rc.tree_rows(dumpf, 'trk')}

    def truth(i):
        r = trk.get(i)
        if r is None or r['tp'] < 0 or r['tpbx'] != 0:
            return 'fake', -1
        return ('signal' if r['tpev'] == 0 else 'pileup'), r['tpev']

    # the collision of each vertex (the one with most of the weight of its tracks)
    vcoll = []
    for v in opv:
        w = collections.Counter()
        for k in range(v.tracksSize()):
            ref = v.trackRefAt(k)
            if v.trackWeight(ref) > 0.5:
                w[truth(ref.key())[1]] += v.trackWeight(ref)
        w.pop(-1, None)
        vcoll.append(w.most_common(1)[0][0] if w else -1)
    page = rd.Page(pdf)

    # ------------------------------------------------------------------------------------------------ beamspot
    page.begin()
    h = page.k(ROOT.TH1F('zcoll', 'step 1: the collisions of the crossing along the beam line;z [cm];collisions per cm',
                         30, -15, 15))
    h.SetDirectory(0)
    for z in col.values():
        h.Fill(z)
    h.SetLineColor(ROOT.kAzure + 1)
    h.SetFillColor(ROOT.kAzure - 9)
    h.SetLineWidth(2)
    h.SetMaximum(1.5 * max(h.GetMaximum(), len(col) / (math.sqrt(2 * math.pi) * bs.sigmaZ())))
    h.SetStats(False)
    h.Draw('HIST')
    f = page.k(ROOT.TF1('bsg', '[0]*exp(-0.5*((x-[1])/[2])^2)/(sqrt(2*pi)*[2])', -15, 15))
    f.SetParameters(len(col), bs.z0(), bs.sigmaZ())
    f.SetLineColor(ROOT.kBlack)
    f.SetLineWidth(2)
    f.SetLineStyle(2)
    f.Draw('SAME')
    page.marker(col[0], 0.3, 23, ROOT.kRed + 1, 2.5)
    page.label(label)
    page.text('the %d collisions of crossing 0 with a' % len(col), 0.024)
    page.text('tracking vertex (blue histogram)', 0.024)
    page.text('red triangle: the signal, z = %.3f cm' % col[0], 0.024, ROOT.kRed + 1)
    page.text('dashed: the beam spot of the global tag,', 0.024)
    page.text('z_{0} = %.3f cm, #sigma_{z} = %.3f cm,' % (bs.z0(), bs.sigmaZ()), 0.024)
    page.text('width %.1f #times %.1f #mum in x, y' % (1e4 * bs.BeamWidthX(), 1e4 * bs.BeamWidthY()), 0.024)
    page.print('beamspot')

    # ------------------------------------------------------------------------------------------------ zview
    def zview(name, title, z1, z2, mark_b=False):
        page.begin(logy=True)
        page.frame(title, z1, z2, 0.25, 50, 'z of the track at the beam line [cm]', 'p_{T} [GeV]')
        for i, v in enumerate(opv):
            if z1 < v.z() < z2:
                c = ROOT.kRed + 1 if vcoll[i] == 0 else ROOT.kGray + 1
                page.line(v.z(), 0.25, v.z(), 50, c, 2 if i == 0 else 1, 1)
        for k, z in col.items():
            if z1 < z < z2:
                page.marker(z, 0.3, 23, ROOT.kRed + 1 if k == 0 else ROOT.kAzure + 2, 1.6 if k == 0 else 1.1)
        cnt = collections.Counter()
        for i, t in enumerate(gt):
            if not t.quality(HP) or t.pt() < 0.3:
                continue
            z = t.dz(bs.position()) + bs.z0()
            if not z1 < z < z2:
                continue
            o, _ = truth(i)
            cnt[o] += 1
            injet = rc.dr(t.eta(), t.phi(), jb.eta(), jb.phi()) < 0.4
            if mark_b and injet and o == 'signal':
                page.marker(z, t.pt(), 29, COL[o], 2.4)
            else:
                page.marker(z, t.pt(), 20, COL[o], 0.55 if not mark_b else 0.9)
        return cnt

    cnt = zview('zview', 'steps 2-3: the tracks and the vertices along the beam line', -12, 12)
    page.label(label)
    page.text('dots: the highPurity tracks above 0.3 GeV at', 0.024)
    page.text('their z at the beam line, by origin:', 0.024)
    for o, lab in (('signal', 'signal'), ('pileup', 'pileup'), ('fake', 'fake')):
        page.text('  %s: %d' % (lab, cnt[o]), 0.024, COL[o])
    page.text('vertical lines: the %d vertices' % opv.size(), 0.024, ROOT.kGray + 2)
    page.text('(red: the one of the signal, vertex 0)', 0.024, ROOT.kRed + 1)
    page.text('triangles: the true collisions', 0.024, ROOT.kAzure + 2)
    page.print('zview')

    # ------------------------------------------------------------------------------------------------ resolution
    # the first vertex of each collision (by the weight of its tracks): its z minus the true z, against its ndof
    page.begin()
    page.pad.SetLogx(True)
    fr = page.frame('step 3: how well the fit finds the z of a collision', 1, 300, -400, 400, 'ndof of the vertex',
                    'vertex z minus true z [#mum]')
    fr.GetYaxis().SetTitleOffset(1.35)
    fr.GetXaxis().SetMoreLogLabels(True)
    page.line(1, 0, 300, 0, ROOT.kGray + 1, 1, 2)
    best = {}
    for i, v in enumerate(opv):
        c = vcoll[i]
        if c < 0:
            continue
        w = sum(v.trackWeight(v.trackRefAt(k)) for k in range(v.tracksSize())
                if v.trackWeight(v.trackRefAt(k)) > 0.5 and truth(v.trackRefAt(k).key())[1] == c)
        if c not in best or w > best[c][0]:
            best[c] = (w, i)
    gr = page.k(ROOT.TGraphErrors())
    pulls = []
    for c, (w, i) in best.items():
        v = opv[i]
        dz = 1e4 * (v.z() - col[c])
        n_ = gr.GetN()
        gr.SetPoint(n_, max(v.ndof(), 1.05), dz)
        gr.SetPointError(n_, 0, 1e4 * v.zError())
        pulls.append(dz / (1e4 * v.zError()))
    gr.SetMarkerStyle(20)
    gr.SetMarkerSize(0.8)
    gr.SetMarkerColor(ROOT.kAzure + 1)
    gr.SetLineColor(ROOT.kAzure + 1)
    gr.Draw('P SAME')
    v0 = opv[0]
    page.marker(v0.ndof(), 1e4 * (v0.z() - col[0]), 29, ROOT.kRed + 1, 2.2)
    rms = math.sqrt(sum(x * x for x in pulls) / len(pulls))
    within = sum(1 for x in pulls if abs(x) < 1) / len(pulls)
    page.label(label)
    page.text('the %d collisions with a vertex: the z of' % len(best), 0.024)
    page.text('their vertex minus the true z, with the', 0.024)
    page.text('error the fit gives (bars), against ndof', 0.024)
    page.text('(ndof = 2 #times the sum of the track weights - 3)', 0.024)
    page.text('red star: the signal, vertex 0', 0.024, ROOT.kRed + 1)
    page.text('miss / error: rms %.2f; %.0f %% within 1' % (rms, 100 * within), 0.024)
    page.print('resolution')
    print('resolution: %d vertices, the miss over the error of the fit: rms %.2f, %.0f %% within 1' % (len(best), rms, 100 * within))

    # ------------------------------------------------------------------------------------------------ zoom
    cnt = zview('zoom', 'step 4: one centimetre around the signal', col[0] - 0.5, col[0] + 0.5, mark_b=True)
    # the vertex given to each B-jet track by the JME rules
    cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
    assoc = av.get('edm::Association<vector<reco::Vertex> >', ('pvJME', 'original'))
    good = av.get('vector<reco::Vertex>', 'goodOfflinePrimaryVertices')
    moved = []
    for k in range(cands.size()):
        c = cands[k]
        key = c.track().key()
        if rc.dr(c.eta(), c.phi(), jb.eta(), jb.phi()) >= 0.4 or truth(key)[0] != 'signal':
            continue
        a = assoc.get(k)
        if a.isNull():
            continue
        z = gt[key].dz(bs.position()) + bs.z0()
        zv = good[a.key()].z()
        if abs(zv - col[0]) < 0.5:
            page.line(z, gt[key].pt(), zv, gt[key].pt() * 1.6, ROOT.kRed + 1 if a.key() == 0 else ROOT.kViolet, 2, 2)
        if a.key() != 0:
            moved.append((gt[key].pt(), a.key(), zv))
    for i, v in enumerate(opv):
        if abs(v.z() - col[0]) < 0.5:
            page.note(v.z(), 38, '%d' % i, ROOT.kRed + 1 if i == 0 else ROOT.kGray + 2, 0.03, 21, True)
    page.label(label)
    page.text('dots: highPurity tracks, by origin', 0.024)
    page.text('stars: the signal tracks of the b jet', 0.024, ROOT.kRed + 1)
    page.text('dashed: to the vertex the JME rules give', 0.024)
    page.text('them (red: vertex 0; violet: another)', 0.024, ROOT.kViolet)
    for pt, kv, zv in sorted(moved, reverse=True):
        page.text('  %.2f GeV -> vertex %d (z = %.3f cm)' % (pt, kv, zv), 0.022, ROOT.kViolet)
    page.text('numbers: the rank of each vertex', 0.024, ROOT.kGray + 2)
    page.print('zoom')

    # ------------------------------------------------------------------------------------------------ match
    page.begin()
    fr = page.frame('the true collisions (top) and the vertices (bottom)', -8, 8, 0.5, 2.5, 'z [cm]', '')
    fr.GetYaxis().SetLabelSize(0)
    fr.GetYaxis().SetTickLength(0)
    page.line(-8, 2, 8, 2, ROOT.kGray, 1)
    page.line(-8, 1, 8, 1, ROOT.kGray, 1)
    page.note(-7.8, 2.2, 'true collisions', ROOT.kAzure + 2, 0.035, 12)
    page.note(-7.8, 0.8, 'vertices', ROOT.kGreen + 2, 0.035, 12)
    owners = collections.Counter(c for c in vcoll if c >= 0)
    found = set(c for c in vcoll if c >= 0)
    ncls = collections.Counter()
    seen = set()
    for i, v in enumerate(opv):
        c = vcoll[i]
        if c < 0:
            cls, colr = 'fake', ROOT.kBlack
        elif c in seen:
            cls, colr = 'split', ROOT.kViolet
        else:
            cls, colr = 'matched', ROOT.kGreen + 2
        seen.add(c)
        ncls[cls] += 1
        if -8 < v.z() < 8:
            page.marker(v.z(), 1, 21 if i else 29, ROOT.kRed + 1 if c == 0 else colr, 1.0 if i else 2.4)
            if c >= 0 and -8 < col[c] < 8:
                page.line(v.z(), 1.05, col[c], 1.95, colr, 1)
    nlost = 0
    for k, z in col.items():
        if -8 < z < 8:
            lost = k not in found
            nlost += lost
            page.marker(z, 2, 5 if lost else 22, ROOT.kRed + 1 if k == 0 else (ROOT.kOrange + 7 if lost else ROOT.kAzure + 2),
                        1.6 if lost else 1.2)
    page.label(label)
    page.text('top: the %d true collisions (triangles)' % len(col), 0.024, ROOT.kAzure + 2)
    page.text('bottom: the %d vertices (squares), joined' % opv.size(), 0.024, ROOT.kGreen + 2)
    page.text('to the collision of most of their tracks', 0.024, ROOT.kGreen + 2)
    page.text('violet: a second vertex of the same collision', 0.024, ROOT.kViolet)
    page.text('black: no collision behind it (fake)', 0.024)
    page.text('orange crosses: collisions without a vertex', 0.024, ROOT.kOrange + 7)
    page.text('red: the signal and vertex 0', 0.024, ROOT.kRed + 1)
    page.print('match')
    for p_ in page.close():
        print('  page %s' % os.path.basename(p_))


if __name__ == '__main__':
    main()
