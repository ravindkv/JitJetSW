#!/usr/bin/env python3
"""blockPages_20_PFBlock.py: the pages of chapter 20 (PFBlock), from the RECO file of chapter 15 and the pfTrack job.

    python3 blockPages_20_PFBlock.py <RECO file> <pftrack_20_PFBlock.root> <cell dump of 15> <pdf> "<label>"   > block_20_PFBlock.log

The positions of the crystals and HCAL cells come from the cell dump of chapter 15 (dump_15_CaloHit.root).
Pages (block_20_PFBlock.pdf; each also as block_20_PFBlock_<page>_run1_event1.png):
  elements  step 1: the elements of the whole event in eta-phi, by kind (tracks at ECALShowerMax, clusters)
  links     step 2: the b jet: the tracks at ECALShowerMax and at the HCAL entrance, the crystals and cells of the
            clusters, and the links between them
  blocks    step 3: the b jet: the elements coloured by their block
  hf        step 3: the bbar jet in the HF: the HF_EM and HF_HAD clusters and their pairs
  sizes     step 3: the blocks by size and by content
  etaphi    the ledger: every element of the event, coloured by the size of its block
"""
import array
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pfBlocks_20_PFBlock import load, CONE  # noqa: E402

PALETTE = [ROOT.kRed + 1, ROOT.kBlue + 1, ROOT.kGreen + 2, ROOT.kOrange + 7, ROOT.kMagenta + 2, ROOT.kCyan + 2,
           ROOT.kViolet + 1, ROOT.kAzure + 7, ROOT.kSpring - 6, ROOT.kPink + 7, ROOT.kTeal + 3, ROOT.kYellow + 3,
           ROOT.kGray + 2, ROOT.kRed - 7, ROOT.kBlue - 7, ROOT.kGreen - 6]
KIND_COLOR = {'TRACK': ROOT.kBlack, 'GSF': ROOT.kMagenta + 2, 'ECAL': ROOT.kGreen + 2, 'HCAL': ROOT.kAzure + 1,
              'HFEM': ROOT.kOrange + 7, 'HFHAD': ROOT.kRed + 1, 'HO': ROOT.kViolet + 1, 'SC': ROOT.kGreen + 3,
              'PS1': ROOT.kGray + 1, 'PS2': ROOT.kGray + 1, 'BREM': ROOT.kPink + 6}
LINK_COLOR = {('TRACK', 'ECAL'): ROOT.kGreen + 2, ('TRACK', 'HCAL'): ROOT.kAzure + 1, ('GSF', 'ECAL'): ROOT.kMagenta,
              ('BREM', 'ECAL'): ROOT.kPink + 6, ('GSF', 'HCAL'): ROOT.kMagenta - 9, ('TRACK', 'GSF'): ROOT.kMagenta + 2,
              ('ECAL', 'PS1'): ROOT.kGray + 1, ('ECAL', 'PS2'): ROOT.kGray + 1, ('SC', 'ECAL'): ROOT.kGreen + 3,
              ('GSF', 'BREM'): ROOT.kPink + 6, ('ECAL', 'ECAL'): ROOT.kGreen - 6}
Z_EE = 315.4     # cm, the front face of the ECAL endcap
EE_SIDE = 2.862  # cm, an endcap crystal


def crystal_half(eta, barrel):
    """Half-sizes in eta and phi of a crystal (approximate for the endcap, whose crystals sit on an x-y grid)."""
    if barrel:
        return 0.0087, 0.0087
    th = 2 * math.atan(math.exp(-abs(eta)))
    r = Z_EE * math.tan(th)
    return 0.5 * EE_SIDE * math.cos(th) ** 2 / (Z_EE * math.sin(th)), 0.5 * EE_SIDE / r


def hcal_extent(ieta, iphi):
    a = abs(ieta)
    lo, hi = rd.TOWER_EDGES[a - 1], rd.TOWER_EDGES[a]
    s = 1 if ieta > 0 else -1
    e1, e2 = sorted((s * lo, s * hi))
    w = 1 if a < 21 else 2
    p1 = rd.wrap((iphi - 1) * 5. * math.pi / 180.)
    return e1, e2, p1, p1 + w * 5. * math.pi / 180.


def clipped_circle(page, x0, y0, r, box, color, width=2, style=1):
    x1, x2, y1, y2 = box
    seg = []
    for k in range(361):
        a = 2 * math.pi * k / 360
        x, y = x0 + r * math.cos(a), y0 + r * math.sin(a)
        if x1 <= x <= x2 and y1 <= y <= y2:
            seg.append((x, y))
        elif seg:
            polyline(page, seg, color, width, style)
            seg = []
    if seg:
        polyline(page, seg, color, width, style)


def polyline(page, seg, color, width, style=1):
    if len(seg) < 2:
        return
    pl = page.k(ROOT.TPolyLine(len(seg), array.array('d', [p[0] for p in seg]), array.array('d', [p[1] for p in seg])))
    pl.SetLineColor(color)
    pl.SetLineWidth(width)
    pl.SetLineStyle(style)
    pl.Draw()


def clip_line(page, box, x1, y1, x2, y2, color, width=1, style=1):
    """A line clipped to the frame box (Liang-Barsky): TLine is not clipped by the pad."""
    bx1, bx2, by1, by2 = box
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0., 1.
    for p, q in ((-dx, x1 - bx1), (dx, bx2 - x1), (-dy, y1 - by1), (dy, by2 - y1)):
        if p == 0:
            if q < 0:
                return
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return
    page.line(x1 + t0 * dx, y1 + t0 * dy, x1 + t1 * dx, y1 + t1 * dy, color, width, style)


def graph(page, xs, ys, style, color, size):
    if not xs:
        return None
    g = page.k(ROOT.TGraph(len(xs), array.array('d', xs), array.array('d', ys)))
    g.SetMarkerStyle(style)
    g.SetMarkerColor(color)
    g.SetMarkerSize(size)
    g.Draw('P')
    return g


def msize(e, lo=0.5, hi=3.0, emax=50.):
    return lo + (hi - lo) * min(1., math.log10(1. + e) / math.log10(1. + emax))


def page_elements(page, B, label):
    page.begin()
    page.frame('step 1: the elements of the block producer', -5.2, 5.2, -math.pi, math.pi)
    page.detector_lines()
    els = B.elems
    for kind, style, size in (('HFHAD', 25, None), ('HFEM', 21, None), ('HCAL', 24, None), ('ECAL', 21, None),
                              ('HO', 26, None)):
        for x in els:
            if x.kind == kind and x.eta is not None:
                page.marker(x.eta, x.phi, style, KIND_COLOR[kind], msize(x.e, 0.4, 2.2, 500. if kind[:2] == 'HF' else 50.))
    tx = [x for x in els if x.kind == 'TRACK' and x.eta is not None]
    graph(page, [x.eta for x in tx], [x.phi for x in tx], 20, ROOT.kBlack, 0.35)
    for name, j in B.jets.items():
        page.circle(j.eta(), j.phi(), CONE, rd.GEN_COLOR, 2)
        page.note(j.eta() + 0.45, j.phi() + 0.45, '%s jet' % ('b' if name == 'b' else '#bar{b}'), rd.GEN_COLOR, 0.03,
                  12, True)
    page.label(label)
    k = collections.Counter(x.kind for x in els)
    e = collections.Counter()
    for x in els:
        e[x.kind] += x.e
    page.text('%d elements (%d blocks):' % (len(els), B.blocks.size()), 0.024)
    page.text('black dots: %d tracks at ECALShowerMax' % k['TRACK'], 0.022)
    page.text('  (the rest: at the ECAL entrance)', 0.022)
    page.text('green squares: %d ECAL clusters, %.0f GeV' % (k['ECAL'], e['ECAL']), 0.022, KIND_COLOR['ECAL'])
    page.text('blue circles: %d HCAL clusters, %.0f GeV' % (k['HCAL'], e['HCAL']), 0.022, KIND_COLOR['HCAL'])
    page.text('orange: %d HF_EM, %.0f GeV' % (k['HFEM'], e['HFEM']), 0.022, KIND_COLOR['HFEM'])
    page.text('red open: %d HF_HAD, %.0f GeV' % (k['HFHAD'], e['HFHAD']), 0.022, KIND_COLOR['HFHAD'])
    page.text('violet triangles: %d HO clusters' % k['HO'], 0.022, KIND_COLOR['HO'])
    page.text('not drawn: %d preshower clusters, %d GSF' % (k['PS1'] + k['PS2'], k['GSF']), 0.022)
    page.text('  tracks with %d bremsstrahlung points, %d superclusters' % (k['BREM'], k['SC']), 0.022)
    page.text('marker size ~ log(1 + E)', 0.022)
    page.skip()
    page.text('circles: the generator jets, R = 0.4', 0.022, rd.GEN_COLOR)
    page.text('grey lines: |#eta| = 1.479, 3.0; blue: 2.5', 0.022)
    page.print('elements')


def draw_cluster_cells(page, B, x, color, box, fill=True):
    """The crystals or cells of a cluster (from the PF rec-hits of the RECO file), clipped to the frame."""
    x1, x2, y1, y2 = box
    pos = B.rechit_pos
    for hf in x.cluster.hitsAndFractions():
        d = hf.first.rawId()
        if d not in pos:
            continue
        eta, phi, kind, ie, ip = pos[d]
        if kind in ('EB', 'EE'):
            de, dp = crystal_half(eta, kind == 'EB')
            if x1 < eta < x2 and y1 < phi < y2:
                page.box(eta - 0.92 * de, phi - 0.92 * dp, eta + 0.92 * de, phi + 0.92 * dp, color, 1, 1,
                         color if fill else None)
        else:
            e1, e2, p1, p2 = hcal_extent(ie, ip)
            if e2 > x1 and e1 < x2 and p2 > y1 and p1 < y2:
                page.box(max(e1, x1), max(p1, y1), min(e2, x2), min(p2, y2), color, 1, 1, None)


def zoom_common(page, B, box, title):
    x1, x2, y1, y2 = box
    page.frame(title, x1, x2, y1, y2)
    jb = B.jets['b']
    clipped_circle(page, jb.eta(), jb.phi(), CONE, box, rd.GEN_COLOR, 2)
    page.marker(jb.eta(), jb.phi(), 34, rd.GEN_COLOR, 1.8)
    page.line(-1.479, y1, -1.479, y2, ROOT.kGray + 1, 1, 3)
    page.note(-1.47, y1 + 0.03, 'barrel', ROOT.kGray + 2, 0.024, 11)
    page.note(-1.49, y1 + 0.03, 'endcap', ROOT.kGray + 2, 0.024, 31)


def inside(box, eta, phi):
    return eta is not None and box[0] < eta < box[1] and box[2] < phi < box[3]


def page_links(page, B, label, box):
    page.begin()
    zoom_common(page, B, box, 'step 2: the links of the b jet')
    els = [x for x in B.elems if x.kind in ('ECAL', 'HCAL', 'TRACK', 'GSF', 'BREM') and inside(box, x.eta, x.phi)]
    for x in els:
        if x.kind == 'HCAL':
            draw_cluster_cells(page, B, x, ROOT.kAzure - 9, box, False)
    for x in els:
        if x.kind == 'ECAL':
            draw_cluster_cells(page, B, x, ROOT.kGreen - 8, box, True)
    # the links: lines between the points where they are tested
    nlink = collections.Counter()
    for ib, i, j, d in B.pairs:
        a, c = B.byblock[ib][i], B.byblock[ib][j]
        k = (a.kind, c.kind) if (a.kind, c.kind) in LINK_COLOR else (c.kind, a.kind)
        if k not in LINK_COLOR or k[1] in ('PS1', 'PS2') or k[0] in ('PS1', 'PS2'):
            continue
        p, q = (a, c) if k[0] == a.kind else (c, a)
        if not (inside(box, p.eta, p.phi) or inside(box, q.eta, q.phi)):
            continue
        pe, pp = (p.hcal if (q.kind == 'HCAL' and p.kind == 'TRACK' and p.hcal) else (p.eta, p.phi))
        if pe is None or q.eta is None:
            continue
        clip_line(page, box, pe, pp, q.eta, rd.wrap(q.phi), LINK_COLOR[k], 2 if k[1] == 'ECAL' else 1,
                  1 if k[1] == 'ECAL' else 2)
        nlink['%s:%s' % k] += 1
    for x in els:
        if x.kind == 'HCAL':
            page.marker(x.eta, x.phi, 24, KIND_COLOR['HCAL'], msize(x.e, 1.0, 3.0, 40.))
            if x.in_cone(B.jets['b'], 0.36):
                page.note(x.eta + 0.012, x.phi - 0.03, '%.1f' % x.e, KIND_COLOR['HCAL'], 0.022, 12, True)
        elif x.kind == 'ECAL':
            page.marker(x.eta, x.phi, 5, ROOT.kGreen + 3, 1.4)
            if x.e > 1.0:
                page.note(x.eta + 0.010, x.phi + 0.018, '%.1f' % x.e, ROOT.kGreen + 3, 0.022, 12, True)
    for x in els:
        if x.kind == 'TRACK':
            col = ROOT.kRed + 1 if x.in_cone(B.jets['b']) else ROOT.kBlack
            page.marker(x.eta, x.phi, 20, col, msize(x.pt, 0.6, 1.6, 15.))
            if x.hcal:
                clip_line(page, box, x.eta, x.phi, x.hcal[0], x.hcal[1], col, 1, 3)
                if inside(box, *x.hcal):
                    page.marker(x.hcal[0], x.hcal[1], 24, col, 0.7)
            if x.pt > 3:
                page.note(x.eta - 0.012, x.phi + 0.02, '%.1f' % x.e, col, 0.022, 32, True)
        elif x.kind == 'GSF':
            page.marker(x.eta, x.phi, 29, KIND_COLOR['GSF'], 1.8)
        elif x.kind == 'BREM':
            page.marker(x.eta, x.phi, 23, KIND_COLOR['BREM'], 0.7)
    page.label(label)
    page.text('the b jet (magenta, R = 0.4); the frame: |#Delta#eta| < %.2f' % (0.5 * (box[1] - box[0])), 0.022,
              rd.GEN_COLOR)
    page.text('dots: tracks at ECALShowerMax (red: direction', 0.022, ROOT.kRed + 1)
    page.text('  in the cone), p [GeV] above pT 3 GeV; small open', 0.022, ROOT.kRed + 1)
    page.text('  circles, dotted: the same at the HCAL entrance', 0.022, ROOT.kRed + 1)
    page.text('green squares: crystals of the ECAL clusters,', 0.022, ROOT.kGreen + 3)
    page.text('  crosses: the clusters, E [GeV]', 0.022, ROOT.kGreen + 3)
    page.text('blue boxes: cells of the HCAL clusters, circles:', 0.022, ROOT.kAzure + 1)
    page.text('  the clusters (depths merged), E [GeV]', 0.022, ROOT.kAzure + 1)
    page.text('star: the GSF track; triangles: its brems', 0.022, KIND_COLOR['GSF'])
    page.skip()
    page.text('links drawn (an end in the frame):', 0.022)
    for k, n in nlink.most_common():
        page.text('  %-12s %3d' % (k, n), 0.022, LINK_COLOR[tuple(k.split(':'))], 82)
    page.text('  solid: to ECAL; dashed: to HCAL (from the', 0.021)
    page.text('  HCAL entrance of the track)', 0.021)
    page.print('links')
    return nlink


def page_blocks(page, B, label, box):
    page.begin()
    zoom_common(page, B, box, 'step 3: the blocks of the b jet')
    jb = B.jets['b']
    ids = sorted({x.block for x in B.elems if x.in_cone(jb) and x.kind not in ('PS1', 'PS2', 'BREM')},
                 key=lambda i: -sum(y.e for y in B.byblock[i] if y.kind in ('TRACK', 'ECAL', 'HCAL')))
    col = {i: PALETTE[n % len(PALETTE)] for n, i in enumerate(ids)}
    for i in ids:
        for x in B.byblock[i]:
            if x.kind == 'HCAL' and inside(box, x.eta, x.phi):
                draw_cluster_cells(page, B, x, col[i], box, False)
    for i in ids:
        for x in B.byblock[i]:
            if x.kind == 'ECAL' and inside(box, x.eta, x.phi):
                draw_cluster_cells(page, B, x, col[i], box, True)
    others = [x for x in B.elems if x.block not in col and x.kind in ('TRACK', 'ECAL', 'HCAL') and inside(box, x.eta, x.phi)]
    for x in others:
        page.marker(x.eta, x.phi, 20 if x.kind == 'TRACK' else 24, ROOT.kGray, 0.5 if x.kind == 'TRACK' else 1.2)
    for i in ids:
        for x in B.byblock[i]:
            if not inside(box, x.eta, x.phi):
                continue
            if x.kind == 'TRACK':
                page.marker(x.eta, x.phi, 20, col[i], msize(x.pt, 0.6, 1.6, 15.))
            elif x.kind == 'HCAL':
                page.marker(x.eta, x.phi, 24, col[i], msize(x.e, 1.0, 3.0, 40.))
            elif x.kind == 'ECAL':
                page.marker(x.eta, x.phi, 5, col[i], 1.5)
            elif x.kind == 'GSF':
                page.marker(x.eta, x.phi, 29, col[i], 1.8)
    page.label(label)
    page.text('the %d blocks with an element in the cone,' % len(ids), 0.022)
    page.text('one colour each (dots tracks, crosses ECAL,', 0.022)
    page.text('circles HCAL); grey: other blocks', 0.022)
    page.skip()
    page.text('   n   tracks |p|   ECAL   HCAL [GeV]', 0.021)
    for n, i in enumerate(ids[:16]):
        r = B.byblock[i]
        k = collections.Counter(x.kind for x in r)
        tag = ' (%d el.)' % len(r) if len(r) > 40 else ''
        page.text('%3d %2dt %6.1f %6.1f %6.1f%s' % (len(r), k['TRACK'] + k['GSF'],
                                                    sum(x.e for x in r if x.kind == 'TRACK'),
                                                    sum(x.e for x in r if x.kind == 'ECAL'),
                                                    sum(x.e for x in r if x.kind == 'HCAL'), tag), 0.021, col[i], 82)
    page.print('blocks')
    return ids


def page_hf(page, B, label):
    jbb = B.jets['bbar']
    box = (jbb.eta() - 0.75, jbb.eta() + 0.75, jbb.phi() - 0.75, jbb.phi() + 0.75)
    page.begin()
    page.frame('step 3: the #bar{b} jet in the HF, one block per tower', *box)
    clipped_circle(page, jbb.eta(), jbb.phi(), CONE, box, rd.GEN_COLOR, 2)
    page.marker(jbb.eta(), jbb.phi(), 34, rd.GEN_COLOR, 1.8)
    els = [x for x in B.elems if x.kind in ('HFEM', 'HFHAD') and inside(box, x.eta, x.phi)]
    pairs = collections.Counter()
    for x in els:
        r = B.byblock[x.block]
        pairs[x.block] = len(r)
    for x in els:
        lab = 'EM' if x.kind == 'HFEM' else 'HAD'
        dx = -0.025 if x.kind == 'HFEM' else 0.025
        sz = msize(x.e, 0.5, 3.5, 1000.)
        page.marker(x.eta + dx, x.phi, 21 if x.kind == 'HFEM' else 25, KIND_COLOR[x.kind], sz)
        if x.e > 40 and x.in_cone(jbb):
            page.note(x.eta + 3 * dx, x.phi + (0.035 if x.kind == 'HFEM' else -0.035), '%.0f' % x.e,
                      KIND_COLOR[x.kind], 0.022, 32 if x.kind == 'HFEM' else 12, True)
    for i, n in pairs.items():
        r = B.byblock[i]
        if n == 2:
            a, c = r
            page.line(a.eta - 0.025, a.phi, c.eta + 0.025, c.phi, ROOT.kGray + 2, 1)
    page.label(label)
    inc = [x for x in B.elems if x.kind in ('HFEM', 'HFHAD') and x.in_cone(jbb)]
    blocks = {x.block for x in inc}
    n2 = sum(1 for i in blocks if len(B.byblock[i]) == 2)
    page.text('the #bar{b} jet (generator %.1f GeV), R = 0.4' % jbb.pt(), 0.022, rd.GEN_COLOR)
    page.text('orange squares: HF_EM clusters (L - S);', 0.022, KIND_COLOR['HFEM'])
    page.text('red open squares: HF_HAD (2 S), drawn', 0.022, KIND_COLOR['HFHAD'])
    page.text('  side by side; a grey line: the HFEM:HFHAD', 0.022, KIND_COLOR['HFHAD'])
    page.text('  link of the same tower (distance 0)', 0.022, KIND_COLOR['HFHAD'])
    page.text('E [GeV] above 40 GeV in the cone', 0.022)
    page.skip()
    page.text('in the cone: %d HF clusters in %d blocks,' % (len(inc), len(blocks)), 0.022)
    page.text('  %d of them EM + HAD pairs; no track:' % n2, 0.022)
    page.text('  |#eta| > 2.5 is beyond the tracker', 0.022)
    page.text('E_{T} in the cone: %.1f GeV' % sum(x.et() for x in inc), 0.022)
    page.print('hf')


def page_sizes(page, B, label):
    page.begin(logy=True)
    edges = [0.5, 1.5, 2.5, 3.5, 5.5, 10.5, 20.5, 40.5, 100.5, 300.5]
    h = page.k(ROOT.TH1F('sizes', 'step 3: the blocks by number of elements;elements in the block;blocks',
                         len(edges) - 1, array.array('d', edges)))
    h.SetDirectory(0)
    for r in B.byblock:
        h.Fill(len(r))
    h.SetLineWidth(2)
    h.SetFillColor(ROOT.kAzure - 9)
    h.SetMinimum(0.5)
    h.GetXaxis().SetMoreLogLabels()
    page.pad.SetLogx(True)
    h.Draw('HIST')
    for b in range(1, h.GetNbinsX() + 1):
        if h.GetBinContent(b) > 0:
            page.note(h.GetBinCenter(b), h.GetBinContent(b) * 1.3, '%d' % h.GetBinContent(b), ROOT.kBlack, 0.028, 21)
    page.label(label)
    comp = collections.Counter()
    for r in B.byblock:
        k = collections.Counter(x.kind for x in r)
        t, e, hc = k['TRACK'] + k['GSF'], k['ECAL'], k['HCAL'] + k['HO']
        f, p = k['HFEM'] + k['HFHAD'], k['PS1'] + k['PS2']
        c = ('HF only' if f and not (t or e or hc) else 'preshower only' if p and not (t or e or hc or f) else
             'tracks + ECAL + HCAL' if t and e and hc else 'tracks + ECAL' if t and e else 'tracks + HCAL' if t and hc
             else 'tracks only' if t else 'ECAL + HCAL' if e and hc else 'ECAL only' if e else 'HCAL only' if hc
             else 'other')
        comp[c] += 1
    page.text('%d blocks:' % B.blocks.size(), 0.024)
    for c, n in comp.most_common():
        page.text('  %-22s %5d' % (c, n), 0.023, ROOT.kBlack, 82)
    page.skip()
    big = sorted(B.byblock, key=len, reverse=True)[:5]
    page.text('the five largest:', 0.023)
    for r in big:
        k = collections.Counter(x.kind for x in r)
        page.text('  %3d: %3d tracks, %2d HCAL, %2d ECAL' % (len(r), k['TRACK'], k['HCAL'], k['ECAL']), 0.022,
                  ROOT.kBlack, 82)
    page.text('  the HCAL endcap rings of chapter 19', 0.022)
    page.text('  (|#eta| 2-2.9) join their tracks', 0.022)
    page.print('sizes')


def page_etaphi(page, B, label):
    page.begin()
    page.frame('the elements of the event, coloured by the size of their block', -5.2, 5.2, -math.pi, math.pi)
    page.detector_lines()
    classes = [(1, 1, ROOT.kGray + 1, 'alone (1)'), (2, 5, ROOT.kAzure + 1, '2 to 5'), (6, 40, ROOT.kGreen + 2, '6 to 40'),
               (41, 10000, ROOT.kRed + 1, 'more than 40')]
    count = collections.Counter()
    for lo, hi, col, name in classes:
        for x in B.elems:
            n = len(B.byblock[x.block])
            if not (lo <= n <= hi) or x.eta is None or x.kind in ('PS1', 'PS2', 'BREM', 'SC'):
                continue
            count[name] += 1
            st = 20 if x.kind in ('TRACK', 'GSF') else 21 if x.kind in ('ECAL', 'HFEM') else 24
            page.marker(x.eta, x.phi, st, col, 0.35 if x.kind == 'TRACK' else msize(x.e, 0.4, 1.8, 200.))
    for name, j in B.jets.items():
        page.circle(j.eta(), j.phi(), CONE, rd.GEN_COLOR, 2)
        page.note(j.eta() + 0.45, j.phi() + 0.45, '%s jet' % ('b' if name == 'b' else '#bar{b}'), rd.GEN_COLOR, 0.03,
                  12, True)
    page.label(label)
    page.text('elements (without PS, brems, superclusters)', 0.022)
    page.text('by the number of elements of their block:', 0.022)
    for lo, hi, col, name in classes:
        page.text('  %-14s %5d elements' % (name, count[name]), 0.023, col, 82)
    page.text('dots: tracks; squares: ECAL, HF_EM; circles:', 0.022)
    page.text('  HCAL, HF_HAD, HO; size ~ log(1 + E)', 0.022)
    page.skip()
    page.text('red: the five blocks of more than 40 elements,', 0.022, ROOT.kRed + 1)
    page.text('  HCAL endcap clusters that run round in #phi', 0.022, ROOT.kRed + 1)
    page.text('  (chapter 19) with the tracks that point at them', 0.022, ROOT.kRed + 1)
    page.text('circles: the generator jets of the signal', 0.022, rd.GEN_COLOR)
    page.print('etaphi')
    return count


def main():
    reco, pfpath, celldump, pdf, label = sys.argv[1:6]
    B = load(reco, pfpath)
    # the positions of the cells (the cell dump of chapter 15: PFRecHit::position() needs the cell geometry, which is
    # not stored), for the crystals and cells of the clusters
    B.rechit_pos = {}
    for c in rc.tree_rows(celldump, 'cells'):
        k = rc.CALO.get(c['subdet'])
        if k in ('EB', 'EE', 'HB', 'HE'):
            B.rechit_pos[int(c['detid'])] = (c['eta'], c['phi'], k if k[0] == 'E' else 'HCAL', c['ieta'], c['iphi'])
    jb = B.jets['b']
    box = (jb.eta() - 0.42, jb.eta() + 0.42, jb.phi() - 0.42, jb.phi() + 0.42)
    page = rd.Page(pdf)
    page_elements(page, B, label)
    nlink = page_links(page, B, label, box)
    ids = page_blocks(page, B, label, box)
    page_hf(page, B, label)
    page_sizes(page, B, label)
    count = page_etaphi(page, B, label)
    print('links page: %s' % ', '.join('%s %d' % kv for kv in nlink.most_common()))
    print('blocks page: %d blocks with an element in the cone of the b jet' % len(ids))
    print('etaphi page: %s' % ', '.join('%s %d' % kv for kv in count.items()))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
