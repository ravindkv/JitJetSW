#!/usr/bin/env python3
"""btagPages_25_BTag.py: the pages of chapter 25 (BTag).

    python3 btagPages_25_BTag.py <tracks_25_BTag.txt> <pdf> "<label>" > btagpages_25_BTag.log

Pages (btag_25_BTag.pdf; each also as btag_25_BTag_<page>_run1_event1.png):
  xy      step 1: the selected tracks of our b jet in the transverse plane near the primary vertex, as straight lines
          through their point of closest approach, coloured by origin; the true B and D decay vertices, the secondary
          vertex found
  rz      step 2: the same in the plane of z and the transverse distance along the jet
  scores  step 3: the class probabilities of DeepJet, ParticleNet and UParT for our b jet
  discr   step 4: the b-against-all discriminator of UParT and DeepJet for every jet, by hadron flavour
  etaphi  the ledger display: the jets, the charged constituents of the b jet by origin, the secondary vertices
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

ROOT.gErrorIgnoreLevel = ROOT.kWarning
COL = {'B-': ROOT.kRed + 1, 'B+': ROOT.kRed + 1, 'signal': ROOT.kAzure + 1, 'pileup': ROOT.kGray + 1,
       'fake': ROOT.kBlack, 'notrack': ROOT.kBlack}
CLASS_COL = {'b': ROOT.kRed + 1, 'c': ROOT.kGreen + 2, 'light': ROOT.kAzure + 1, 'g': ROOT.kGray + 1}


def read(path):
    D = dict(T=[], J=[], S=[], C=[], SC={}, GJ={})
    for line in open(path):
        v = line.split()
        if not v or v[0].startswith('#'):
            continue
        if v[0] in ('PV', 'GPV', 'BDEC', 'DDEC'):
            D[v[0]] = tuple(float(x) * 10 for x in v[1:4])  # mm
        elif v[0] == 'SV':
            D['SV'] = dict(x=float(v[1]) * 10, y=float(v[2]) * 10, z=float(v[3]) * 10, m=float(v[4]), pt=float(v[5]),
                           f3=float(v[6]) * 10, n=int(v[7]))
        elif v[0] == 'T':
            D['T'].append(dict(pt=float(v[2]), eta=float(v[3]), phi=float(v[4]), q=int(v[5]), pdg=int(v[6]),
                               ip2=float(v[7]) * 1e4, s2=float(v[8]), ip3=float(v[9]) * 1e4, s3=float(v[10]),
                               x=float(v[13]) * 10, y=float(v[14]) * 10, z=float(v[15]) * 10, px=float(v[16]),
                               py=float(v[17]), pz=float(v[18]), vtx=int(v[19]), insv=int(v[20]), o=v[21]))
        elif v[0] == 'J':
            D['J'].append(dict(i=int(v[1]), pt=float(v[2]), eta=float(v[3]), phi=float(v[4]), hf=int(v[5]),
                               dj=float(v[6]), up=float(v[7]), pn=float(v[8]), tag=v[9]))
        elif v[0] == 'S':
            D['S'].append(dict(x=float(v[1]) * 10, y=float(v[2]) * 10, z=float(v[3]) * 10, eta=float(v[4]),
                               phi=float(v[5]), pt=float(v[6]), m=float(v[7]), n=int(v[8])))
        elif v[0] == 'C':
            D['C'].append(dict(pt=float(v[1]), eta=float(v[2]), phi=float(v[3]), q=int(v[4]), pdg=int(v[5])))
        elif v[0] == 'SC':
            D['SC'][v[1]] = [float(x) for x in v[2:]]
        elif v[0] == 'SCN':
            D['SCN'] = v[1:]
        elif v[0] == 'GJ':
            D['GJ'][v[1]] = (float(v[2]), float(v[3]), float(v[4]))
    return D


FRAME = [0., 1., 0., 1.]


def frame(page, title, x1, x2, y1, y2, xt, yt):
    FRAME[:] = [x1, x2, y1, y2]
    return page.frame(title, x1, x2, y1, y2, xt, yt)


def clip(a, b):
    """The part of the segment a-b inside the frame (Liang-Barsky), or None."""
    x1, x2, y1, y2 = FRAME
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0., 1.
    for p, q in ((-dx, a[0] - x1), (dx, x2 - a[0]), (-dy, a[1] - y1), (dy, y2 - a[1])):
        if p == 0:
            if q < 0:
                return None
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
    if t0 > t1:
        return None
    return (a[0] + t0 * dx, a[1] + t0 * dy), (a[0] + t1 * dx, a[1] + t1 * dy)


def track_line(page, t, proj, t1, t2, width=2, style=1):
    p = math.sqrt(t['px'] ** 2 + t['py'] ** 2 + t['pz'] ** 2)
    a = proj(t['x'] + t1 * t['px'] / p, t['y'] + t1 * t['py'] / p, t['z'] + t1 * t['pz'] / p)
    b = proj(t['x'] + t2 * t['px'] / p, t['y'] + t2 * t['py'] / p, t['z'] + t2 * t['pz'] / p)
    seg = clip(a, b)
    if seg:
        page.line(seg[0][0], seg[0][1], seg[1][0], seg[1][1], COL.get(t['o'], ROOT.kBlack), width, style)


def vertices(page, D, proj, labels=True):
    pv, g, bd, dd, sv = D['PV'], D['GPV'], D['BDEC'], D['DDEC'], D['SV']
    for pt_, st, col, size, name in ((pv, 29, ROOT.kBlack, 2.6, 'primary vertex'), (bd, 30, rd.GEN_COLOR, 2.8, 'B^{-} decay (truth)'),
                                     (dd, 27, rd.GEN_COLOR, 2.4, 'D^{0} decay (truth)'), ((sv['x'], sv['y'], sv['z']), 20, ROOT.kRed + 1, 2.0, 'secondary vertex')):
        x, y = proj(*pt_)
        page.marker(x, y, st, col, size)


def page_xy(page, D, label):
    page.begin()
    pv = D['PV']
    proj = lambda x, y, z: (x, y)  # noqa: E731
    frame(page, 'Step 1: the tracks of the b jet in the transverse plane', -4.2, 1.8, -4.6, 1.0, 'x [mm]', 'y [mm]')
    for t in sorted(D['T'], key=lambda t: t['o'] == 'B-'):
        track_line(page, t, proj, -30., 30., 2 if t['o'] != 'pileup' else 1, 1 if t['o'] != 'pileup' else 2)
    vertices(page, D, proj)
    page.label(label)
    page.text('the 9 tracks pfImpactParameterTagInfos selects', 0.021)
    page.text('  in our b jet, straight lines through their point', 0.021)
    page.text('  of closest approach (a 1 GeV track bends', 0.021)
    page.text('  by 4#mum over 6 mm in the 3.8 T field)', 0.021)
    page.skip()
    page.text('red: from the B^{-}; blue: other signal;', 0.021)
    page.text('  grey dashed: pileup collisions', 0.021)
    page.text('black star: primary vertex; open magenta star:', 0.021)
    page.text('  B^{-} decay, magenta cross: D^{0} decay (truth);', 0.021)
    page.text('  red dot: the secondary vertex found', 0.021)
    page.skip()
    for t in sorted(D['T'], key=lambda t: -t['s3']):
        page.text('%5.2f GeV %s: IP_{2D} %+.0f#mum (%+.1f#sigma), IP_{3D} %+.0f#mum (%+.1f#sigma)%s'
                  % (t['pt'], {211: '#pi^{+}', -211: '#pi^{-}', 11: 'e^{-}', -11: 'e^{+}'}.get(t['pdg'], str(t['pdg'])),
                     t['ip2'], t['s2'], t['ip3'], t['s3'], ' SV' if t['insv'] else ''), 0.0175, COL.get(t['o'], 1))
    page.print('xy')


def page_rz(page, D, label):
    page.begin()
    pv = D['PV']
    bj = [j for j in D['J'] if j['tag'] == 'b'][0]
    c, s = math.cos(bj['phi']), math.sin(bj['phi'])
    proj = lambda x, y, z: (z, (x - pv[0]) * c + (y - pv[1]) * s)  # noqa: E731
    frame(page, 'Step 2: the tracks and the vertices along the beam', 22.5, 32.5, -1.0, 4.0, 'z [mm]',
          'transverse distance along the jet [mm]')
    for t in D['T']:
        track_line(page, t, proj, -40., 40., 2 if t['o'] != 'pileup' else 1, 1 if t['o'] != 'pileup' else 2)
    vertices(page, D, proj)
    sv = D['SV']
    x, y = proj(sv['x'], sv['y'], sv['z'])
    page.note(x + 0.25, y + 0.25, 'SV: %d tracks, %.2f GeV, %.1f mm' % (sv['n'], sv['m'], sv['f3']), ROOT.kRed + 1, 0.026)
    x, y = proj(*D['BDEC'])
    page.note(x + 0.3, y + 0.3, 'B^{-} decay', rd.GEN_COLOR, 0.026)
    x, y = proj(*pv)
    page.note(x + 0.2, y - 0.35, 'PV', ROOT.kBlack, 0.026)
    page.label(label)
    page.text('z along the beam; vertical: the transverse', 0.021)
    page.text('  distance from the primary vertex along the', 0.021)
    page.text('  direction of the b jet (#phi = %.2f)' % bj['phi'], 0.021)
    page.skip()
    pu = [t for t in D['T'] if t['o'] == 'pileup']
    page.text('%d tracks of pileup collisions: their closest' % len(pu), 0.021, COL['pileup'])
    page.text('  approach is %.0f to %.0f mm away in z,' % (min(abs(t['z'] - pv[2]) for t in pu), max(abs(t['z'] - pv[2]) for t in pu)), 0.021, COL['pileup'])
    page.text('  outside the frame: large IP_{3D}, small IP_{2D}', 0.021, COL['pileup'])
    page.skip()
    page.text('secondary vertex (inclusive vertex finder):', 0.021, ROOT.kRed + 1)
    page.text('  %d tracks, mass %.3f GeV, p_{T} %.1f GeV' % (sv['n'], sv['m'], sv['pt']), 0.021, ROOT.kRed + 1)
    page.text('  flight %.2f mm from the primary vertex' % sv['f3'], 0.021, ROOT.kRed + 1)
    bd, dd = D['BDEC'], D['DDEC']
    fl = math.sqrt(sum((bd[i] - D['GPV'][i]) ** 2 for i in range(3)))
    page.text('truth: the B^{-} flies %.2f mm, its D^{0}' % fl, 0.021, rd.GEN_COLOR)
    page.text('  %.0f#mum more' % (1000 * math.sqrt(sum((dd[i] - bd[i]) ** 2 for i in range(3)))), 0.021, rd.GEN_COLOR)
    page.print('rz')


def page_scores(page, D, label):
    page.begin()
    h = page.frame('Step 3: what the networks say about our b jet', 0., 1.0, 0., 3.0, 'probability', '')
    h.GetYaxis().SetLabelSize(0)
    h.GetYaxis().SetTickLength(0)
    names = D['SCN']
    vals = D['SC']['b']
    groups = {}
    for n, v in zip(names, vals):
        tag, cl = n.split(':')
        k = 'b' if cl in ('probb', 'probbb', 'problepb') else 'c' if cl == 'probc' else 'g' if cl == 'probg' else 'light'
        groups.setdefault(tag, {}).setdefault(k, 0.)
        groups[tag][k] += max(v, 0.)
    rows = [('UParT', 0.2), ('PNet', 1.2), ('DeepJet', 2.2)]
    for tag, y in rows:
        x = 0.
        for k in ('b', 'c', 'light', 'g'):
            w = groups[tag].get(k, 0.)
            if w > 0:
                page.box(x, y, x + w, y + 0.6, CLASS_COL[k], 1, 1, CLASS_COL[k])
                if w > 0.06:
                    page.note(x + w / 2, y + 0.3, '%s %.2f' % (k, w), ROOT.kWhite, 0.03, 22)
            x += w
        page.note(0.01, y + 0.68, tag, ROOT.kBlack, 0.032)
    page.label(label)
    page.text('the class probabilities of the three networks', 0.021)
    page.text('  for our b jet (slimmedJetsPuppi, p_{T} 78.8 GeV)', 0.021)
    page.text('red: b (b + bb + leptonic b), green: c,', 0.021)
    page.text('  blue: u, d, s, grey: gluon', 0.021)
    page.skip()
    for tag, y in reversed(rows):
        page.text('%s: b %.3f, c %.3f, light %.3f, g %.3f' % (tag, groups[tag].get('b', 0), groups[tag].get('c', 0),
                                                              groups[tag].get('light', 0), groups[tag].get('g', 0)), 0.021)
    page.skip()
    page.text('the b jet is a B^{-} #rightarrow D e^{-} #bar{#nu} decay: the tracks', 0.021)
    page.text('  the networks see are those of the D^{0}', 0.021)
    page.text('  (and a converted photon); the electron', 0.021)
    page.text('  of the B has no track (chapter 18)', 0.021)
    page.print('scores')
    return groups


def page_discr(page, D, label):
    page.begin()
    h = page.frame('Step 4: b against all, every jet of slimmedJetsPuppi', 8., 200., -0.15, 1.05, 'jet p_{T} [GeV]',
                   'b against all')
    h.GetXaxis().SetNoExponent()
    page.pad.SetLogx(True)
    page.line(8., 0., 200., 0., ROOT.kBlack, 1, 3)
    for j in D['J']:
        col = ROOT.kRed + 1 if j['hf'] == 5 else ROOT.kAzure + 1
        if j['up'] >= 0:
            page.marker(j['pt'], j['up'], 20, col, 2.0)
        else:
            page.marker(j['pt'], -0.08, 20, col, 2.0)
        page.marker(j['pt'], j['dj'], 24, col, 2.0)
    page.note(9., -0.115, 'no UParT score (|#eta| > 2.5)', ROOT.kBlack, 0.024)
    page.label(label)
    page.text('full circles: UParT, b against all = ', 0.021)
    page.text('  (b + bb + lepb) / (all classes)', 0.021)
    page.text('open circles: DeepJet, b + bb + lepb', 0.021)
    page.text('red: hadron flavour 5 (a B hadron in the jet),', 0.021)
    page.text('  blue: hadron flavour 0', 0.021)
    page.skip()
    for j in D['J']:
        page.text('%6.2f GeV #eta %+.2f: UParT %s, DeepJet %.3f%s' % (j['pt'], j['eta'], '%.3f' % j['up'] if j['up'] >= 0 else '-',
                                                                     j['dj'], {'b': ' (b)', 'bbar': ' (#bar{b})'}.get(j['tag'], '')),
                  0.0185, ROOT.kRed + 1 if j['hf'] == 5 else ROOT.kAzure + 1)
    page.print('discr')
    page.pad.SetLogx(False)


def page_etaphi(page, D, label):
    page.begin()
    page.frame('The b tagging of the event: jets, tracks, secondary vertices', -5., 5., -math.pi, math.pi)
    page.detector_lines()
    for name, (pt, eta, phi) in D['GJ'].items():
        page.circle(eta, phi, 0.4, rd.GEN_COLOR, 2, 1)
    for j in D['J']:
        col = ROOT.kRed + 1 if j['hf'] == 5 else ROOT.kAzure + 1
        page.circle(j['eta'], j['phi'], 0.4, col, 2, 2)
        txt = 'UParT %.2f' % j['up'] if j['up'] >= 0 else 'no score'
        crowded = any(k is not j and 0 < k['eta'] - j['eta'] < 1.2 and abs(rd.wrap(k['phi'] - j['phi'])) < 0.8 for k in D['J'])
        if j['eta'] > 3.5:
            page.note(4.95, j['phi'] + 0.5, '%.0f GeV, %s' % (j['pt'], txt), col, 0.022, 32)
        elif crowded and j['eta'] < -2.4:
            page.note(j['eta'], j['phi'] + 0.5, '%.0f GeV, %s' % (j['pt'], txt), col, 0.022, 21)
        elif crowded:
            page.note(j['eta'] - 0.45, j['phi'] - 0.45, '%.0f GeV, %s' % (j['pt'], txt), col, 0.022, 32)
        else:
            page.note(j['eta'] + 0.45, j['phi'] + 0.3, '%.0f GeV, %s' % (j['pt'], txt), col, 0.022)
    bj = [j for j in D['J'] if j['tag'] == 'b'][0]
    for t in D['T']:
        page.marker(t['eta'], t['phi'], 20 if t['s3'] > 3 else 24, COL.get(t['o'], 1), 0.9 + 0.25 * math.log(1 + t['pt']))
    for s in D['S']:
        page.marker(s['eta'], s['phi'], 33, ROOT.kRed + 1 if rd.wrap(s['phi'] - bj['phi']) ** 2 + (s['eta'] - bj['eta']) ** 2 < 0.16 else ROOT.kOrange + 1, 2.2)
    page.label(label)
    page.text('dashed circles: slimmedJetsPuppi (red: a B hadron', 0.021)
    page.text('  inside, hadron flavour 5), with the UParT', 0.021)
    page.text('  b-against-all score; magenta: the generator', 0.021)
    page.text('  jets of the b and the #bar{b}', 0.021)
    page.text('dots: the tracks selected in the b jet (full: 3D IP', 0.021)
    page.text('  significance above 3), red B^{-}, blue signal, grey pileup', 0.021)
    page.text('diamonds: the %d secondary vertices of the event' % len(D['S']), 0.021)
    page.text('the #bar{b} jet at #eta = %.2f has no track:' % [j for j in D['J'] if j['tag'] == 'bbar'][0]['eta'], 0.021)
    page.text('  beyond the tracker (|#eta| > 2.5, blue line)', 0.021)
    page.print('etaphi')


def main():
    table, pdf, label = sys.argv[1:4]
    D = read(table)
    page = rd.Page(pdf)
    page_xy(page, D, label)
    page_rz(page, D, label)
    g = page_scores(page, D, label)
    page_discr(page, D, label)
    page_etaphi(page, D, label)
    print('scores page: ' + '; '.join('%s %s' % (t, ', '.join('%s %.3f' % kv for kv in sorted(v.items()))) for t, v in g.items()))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
