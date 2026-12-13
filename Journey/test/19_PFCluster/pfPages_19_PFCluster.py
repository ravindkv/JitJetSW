#!/usr/bin/env python3
"""pfPages_19_PFCluster.py: the pages of chapter 19 (PFCluster), from the RECO file and the cell dump of chapter 15.

    python3 pfPages_19_PFCluster.py <RECO file> <cell dump of 15> <pdf> "<label>"   > pf_19_PFCluster.log

Pages (pf_19_PFCluster.pdf; each also as pf_19_PFCluster_<page>_run1_event1.png):
  threshold  the rec-hits of chapter 15 against the PF thresholds: ECAL (per crystal) and HB/HE (per cell), E vs eta
  ecal       the b jet in the ECAL: the PF rec-hits, coloured by the cluster that takes most of their energy; seeds,
             clusters, the rec-hits below threshold
  hcal       the b jet in the HCAL: the towers (depths summed), the clusters of each depth, the clusters merged over
             the depths (particleFlowClusterHCAL)
  ecalcorr   the response of the ECAL cluster regression against the raw energy; the photons of the b jet
  hf         the bbar jet in the HF: the PF rec-hits HF_EM (long - short) and HF_HAD (2 short), and the clusters
  etaphi     the PF clusters of the whole event, E_T per 5 x 5 degree cell
"""
import array
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import recoDisplay as rd  # noqa: E402
from recoTruth import SimFamily  # noqa: E402
import ROOT  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pfClusters_19_PFCluster import PF, LAYER, JET_R, ecal_rows  # noqa: E402

# distinct colours for the clusters of a zoom
PALETTE = [ROOT.kRed + 1, ROOT.kBlue + 1, ROOT.kGreen + 2, ROOT.kOrange + 7, ROOT.kMagenta + 2, ROOT.kCyan + 2,
           ROOT.kViolet + 1, ROOT.kAzure + 7, ROOT.kSpring - 6, ROOT.kPink + 7, ROOT.kTeal + 3, ROOT.kYellow + 3,
           ROOT.kGray + 2, ROOT.kRed - 7, ROOT.kBlue - 7, ROOT.kGreen - 6]
Z_EE = 315.4   # cm, the front face of the ECAL endcap
EE_SIDE = 2.862  # cm, an endcap crystal


def crystal_half(cell):
    """Half-sizes in eta and phi of a crystal (approximate for the endcap, whose crystals sit on an x-y grid)."""
    if cell['subdet'] == 1:
        return 0.0087, 0.0087
    th = 2 * math.atan(math.exp(-abs(cell['eta'])))
    r = Z_EE * math.tan(th)
    deta = 0.5 * EE_SIDE * math.cos(th) ** 2 / (Z_EE * math.sin(th))
    return deta, 0.5 * EE_SIDE / r


def hcal_extent(ieta, iphi):
    a = abs(ieta)
    lo, hi = rd.TOWER_EDGES[a - 1], rd.TOWER_EDGES[a]
    s = 1 if ieta > 0 else -1
    e1, e2 = sorted((s * lo, s * hi))
    w = 1 if a < 21 else 2
    p1 = (iphi - 1) * 5. * math.pi / 180.
    return e1, e2, p1, p1 + w * 5. * math.pi / 180.


def clipped_circle(page, x0, y0, r, box, color, width=2):
    """A circle drawn only inside the frame box = (x1, x2, y1, y2) (TEllipse would spill over the pad margins)."""
    x1, x2, y1, y2 = box
    seg = []
    for k in range(361):
        a = 2 * math.pi * k / 360
        x, y = x0 + r * math.cos(a), y0 + r * math.sin(a)
        if x1 <= x <= x2 and y1 <= y <= y2:
            seg.append((x, y))
        elif seg:
            segments_draw(page, seg, color, width)
            seg = []
    if seg:
        segments_draw(page, seg, color, width)


def segments_draw(page, seg, color, width):
    if len(seg) < 2:
        return
    pl = page.k(ROOT.TPolyLine(len(seg), array.array('d', [p[0] for p in seg]), array.array('d', [p[1] for p in seg])))
    pl.SetLineColor(color)
    pl.SetLineWidth(width)
    pl.Draw()


def graph(xs, ys, style, color, size):
    g = ROOT.TGraph(len(xs), array.array('d', xs or [0.]), array.array('d', ys or [0.]))
    g.SetMarkerStyle(style)
    g.SetMarkerColor(color)
    g.SetMarkerSize(size)
    return g


def page_threshold(page, P, label):
    page.begin()
    page.pad.Divide(1, 2, 0.001, 0.001)
    rows = {'ECAL': {'k': ([], []), 'd': ([], []), 't': ([], [])}, 'HCAL': {'k': ([], []), 'd': ([], []), 't': ([], [])}}
    pf = set()
    for k in ('ECAL', 'HBHE'):
        for h in P.pfrh[k]:
            pf.add(h.detId())
    neg = collections.Counter()
    for d, (e, _) in P.rh.items():
        c = P.cells[d]
        s = rc.CALO[c['subdet']]
        if s not in ('EB', 'EE', 'HB', 'HE'):
            continue
        g = 'ECAL' if s in ('EB', 'EE') else 'HCAL'
        thr = c['pfthr'] if g == 'ECAL' else c['pfnoise']
        if e <= 0:
            neg[g] += 1
            continue
        key = 'k' if d in pf else 'd'
        rows[g][key][0].append(c['eta'])
        rows[g][key][1].append(e)
        rows[g]['t'][0].append(c['eta'])
        rows[g]['t'][1].append(thr)
    titles = {'ECAL': 'ECAL rec-hits and the PF threshold of their crystal (EcalPFRecHitThresholds)',
              'HCAL': 'HB/HE rec-hits and the PF threshold of their cell (HcalPFCuts)'}
    for n, g in enumerate(('ECAL', 'HCAL'), 1):
        p = page.pad.cd(n)
        p.SetLogy(True)
        p.SetLeftMargin(0.10)
        p.SetRightMargin(0.03)
        p.SetTopMargin(0.09)
        p.SetBottomMargin(0.13)
        h = page.frame(titles[g], -3.1, 3.1, 0.01, 300., '#eta', 'E [GeV]')
        h.GetXaxis().SetTitleSize(0.06)
        h.GetXaxis().SetLabelSize(0.05)
        h.GetYaxis().SetTitleSize(0.06)
        h.GetYaxis().SetLabelSize(0.05)
        h.GetYaxis().SetTitleOffset(0.7)
        for key, style, col, size in (('d', 20, ROOT.kGray + 1, 0.45), ('k', 20, ROOT.kAzure + 2 if g == 'ECAL' else
                                                                         ROOT.kGreen + 2, 0.55), ('t', 1, ROOT.kBlack, 1)):
            gr = page.k(graph(rows[g][key][0], rows[g][key][1], 20 if key != 't' else 7, col, size if key != 't' else 0.5))
            gr.Draw('P')
        for e in (1.479, 3.0):
            page.line(e, 0.01, e, 300., ROOT.kGray + 1, 1, 3)
            page.line(-e, 0.01, -e, 300., ROOT.kGray + 1, 1, 3)
    page.pad.cd()
    page.label(label)
    r = {s: P.rows[s] for s in ('EB', 'EE', 'HB', 'HE')} if hasattr(P, 'rows') else {}
    page.text('top: ECAL, bottom: HB and HE', 0.024)
    page.text('rec-hits with E > 0 (log scale):', 0.024)
    page.text('  kept: a PF rec-hit (blue: ECAL, green: HCAL)', 0.022, ROOT.kAzure + 2)
    page.text('  grey: below the threshold, dropped', 0.022, ROOT.kGray + 2)
    page.text('  black dots: the threshold of the cell of each', 0.022)
    page.text('  rec-hit (the global tag: ECAL per crystal,', 0.022)
    page.text('  HCAL per depth, HcalPFCuts_2025_mc)', 0.022)
    page.skip()
    for s, x in r.items():
        page.text('%s: kept %d (%.1f GeV), dropped %d (%.1f GeV)' % (s, x['nk'], x['Ek'], x['nd'], x['Ed']), 0.022)
    page.text('rec-hits with no positive energy (not drawn):', 0.022)
    page.text('  ECAL %d, HCAL %d' % (neg['ECAL'], neg['HCAL']), 0.022)
    page.print('threshold')


def page_ecal(page, P, rows, label):
    jb = P.jets['b']
    x1, x2, y1, y2 = -1.80, -1.36, -2.36, -1.76
    page.begin()
    page.frame('the b jet in the ECAL: PF rec-hits, seeds and PF clusters', x1, x2, y1, y2)
    clipped_circle(page, jb.eta(), jb.phi(), JET_R, (x1, x2, y1, y2), rd.GEN_COLOR, 2)
    page.marker(jb.eta(), jb.phi(), 34, rd.GEN_COLOR, 2.0)
    page.line(-1.479, y1, -1.479, y2, ROOT.kGray + 1, 1, 3)
    page.note(-1.47, y2 - 0.02, 'barrel', ROOT.kGray + 2, 0.025, 13)
    page.note(-1.49, y2 - 0.02, 'endcap', ROOT.kGray + 2, 0.025, 33)
    hits = P.ecal_hits
    fr = P.fractions('ECALUncorrected')
    cl = P.cl['ECALUncorrected']
    inside = lambda eta, phi: x1 < eta < x2 and y1 < phi < y2
    # the clusters in the frame, numbered by energy
    shown = sorted([n for n, c in enumerate(cl) if inside(c.eta(), c.phi())], key=lambda n: -cl[n].energy())
    num = {n: i + 1 for i, n in enumerate(shown)}
    col = {n: PALETTE[i % len(PALETTE)] for i, n in enumerate(shown)}
    # the rec-hits below threshold: small grey open squares
    pf = set(h.d for h in hits)
    for d, (e, _) in P.rh.items():
        c = P.cells[d]
        if c['subdet'] in (1, 2) and d not in pf and e > 0 and inside(c['eta'], c['phi']):
            de, dp = crystal_half(c)
            page.box(c['eta'] - 0.6 * de, c['phi'] - 0.6 * dp, c['eta'] + 0.6 * de, c['phi'] + 0.6 * dp, ROOT.kGray + 1, 1)
    # the PF rec-hits: filled squares, side ~ sqrt(E), in the colour of the cluster with the largest fraction
    for h in hits:
        if not inside(h.eta, h.phi):
            continue
        f = fr.get(h.i)
        n = max(f, key=lambda x: x[1])[0] if f else None
        c = col.get(n, ROOT.kBlack)
        de, dp = crystal_half(P.cells[h.d])
        page.box(h.eta - 0.95 * de, h.phi - 0.95 * dp, h.eta + 0.95 * de, h.phi + 0.95 * dp, c, 1, 1, c)
        if h.E > 0.8:
            page.note(h.eta, h.phi - 0.55 * dp, '%.1f' % h.E, ROOT.kWhite, 0.017, 22)
        if P.ecal_seed[h.i]:
            page.marker(h.eta, h.phi + 0.45 * dp, 29, ROOT.kBlack, 1.2)
    for n in shown:
        c = cl[n]
        page.marker(c.eta(), c.phi(), 5, ROOT.kBlack, 1.6)
        if num[n] <= 12:
            page.note(c.eta() + 0.016, c.phi() + 0.016, '%d' % num[n], col[n], 0.032, 12, True)
    page.label(label)
    far = max(rc.dr(x, y, jb.eta(), jb.phi()) for x in (x1, x2) for y in (y1, y2))
    page.text('magenta cross: the axis of the b jet (generator);', 0.022, rd.GEN_COLOR)
    page.text('  the whole frame is within #DeltaR < %.2f of it' % far, 0.022, rd.GEN_COLOR)
    page.text('filled squares: PF rec-hits (E [GeV] above 0.8),', 0.022)
    page.text('  in the colour of the cluster that takes most', 0.022)
    page.text('  of their energy; stars: seeds', 0.022)
    page.text('crosses: PF clusters, numbered by energy', 0.022)
    page.text('small grey squares: rec-hits below the threshold', 0.022, ROOT.kGray + 2)
    page.skip()
    page.text('n   raw -> corrected [GeV]   main particle (Geant4)', 0.021)
    byseed = {x['c'].seed().rawId(): x for x in rows}
    for n in shown[:12]:
        x = byseed[cl[n].seed().rawId()]
        who = ''
        if x.get('sig', 0) > 0.3:
            who = '%s %.1f GeV (%.1f here)' % ({22: '#gamma', 11: 'e', -11: 'e', 211: '#pi^{+}', -211: '#pi^{-}',
                                               310: 'K^{0}_{S}', 130: 'K^{0}_{L}'}.get(x['main_pdg'], str(x['main_pdg'])),
                                              x['main_E'], x['main_in'])
        elif 'sig' in x:
            who = 'pileup'
        else:
            who = '(outside the jet)'
        page.text('%2d  %5.2f -> %5.2f  %s %s' % (num[n], x['E'], x['Ec'], x['lay'], who), 0.021, col[n], 82)
    page.print('ecal')


def page_hcal(page, P, label):
    jb = P.jets['b']
    x1, x2, y1, y2 = -2.05, -1.05, -2.62, -1.52
    page.begin()
    page.frame('the b jet in the HCAL: towers, clusters per depth, clusters merged over the depths', x1, x2, y1, y2)
    page.circle(jb.eta(), jb.phi(), JET_R, rd.GEN_COLOR, 2)
    hb, hc = P.cl['HBHE'], P.cl['HCAL']
    hits = P.pfrh['HBHE']
    inside = lambda eta, phi: x1 < eta < x2 and y1 < phi < y2
    merged = sorted([n for n, c in enumerate(hc) if inside(c.eta(), c.phi())], key=lambda n: -hc[n].energy())
    col = {n: PALETTE[i % len(PALETTE)] for i, n in enumerate(merged)}
    # which merged cluster takes most of each rec-hit
    owner = {}
    for n, c in enumerate(hc):
        for f in c.recHitFractions():
            k = f.recHitRef().key()
            if k not in owner or f.fraction() > owner[k][1]:
                owner[k] = (n, f.fraction())
    towers = collections.defaultdict(lambda: collections.Counter())
    for i, h in enumerate(hits):
        hid = ROOT.HcalDetId(h.detId())
        towers[(hid.ieta(), hid.iphi())][owner.get(i, (None, 0))[0]] += h.energy()
    for (ieta, iphi), by in towers.items():
        e1, e2, p1, p2 = hcal_extent(ieta, iphi)
        p1, p2 = rd.wrap(p1 + 1e-6), rd.wrap(p2 - 1e-6)
        if p2 < p1 or not (x1 <= e1 and e2 <= x2 and y1 <= p1 and p2 <= y2):
            continue
        E = sum(by.values())
        n = by.most_common(1)[0][0]
        c = col.get(n, ROOT.kGray + 1)
        page.box(e1, p1, e2, p2, c, 2 if n in col else 1)
        if E > 1.0:
            page.note(e1 + 0.008, p2 - 0.008, '%.1f' % E, c, 0.018, 13)
    # the clusters of each depth: their depth number at their position
    for n, c in enumerate(hb):
        if not inside(c.eta(), c.phi()):
            continue
        seedk = None
        for f in c.recHitFractions():
            if hits[f.recHitRef().key()].detId() == c.seed().rawId():
                seedk = f.recHitRef().key()
        m = owner.get(seedk, (None, 0))[0]
        page.marker(c.eta(), c.phi(), 20, col.get(m, ROOT.kGray + 2), 0.6 + 0.35 * math.sqrt(c.energy()))
        if c.energy() > 1.0:
            page.note(c.eta() + 0.012, c.phi() - 0.012, 'd%d' % c.depth(), col.get(m, ROOT.kGray + 2), 0.018, 13)
    for i, n in enumerate(merged):
        c = hc[n]
        page.marker(c.eta(), c.phi(), 28, col[n], 3.0)
    page.label(label)
    page.text('b jet: generator circle R = 0.4 (magenta)', 0.022, rd.GEN_COLOR)
    page.text('boxes: HCAL towers, the depths summed, E [GeV]', 0.022)
    page.text('  written top left above 1 GeV; colour: the merged', 0.022)
    page.text('  cluster that takes most of their energy', 0.022)
    page.text('dots: the clusters of one depth (above 1 GeV: d1..d7),', 0.022)
    page.text('  size ~ #sqrt{E} (particleFlowClusterHBHE)', 0.022)
    page.text('open crosses: the clusters merged over the', 0.022)
    page.text('  depths (particleFlowClusterHCAL)', 0.022)
    page.skip()
    for i, n in enumerate(merged[:10]):
        c = hc[n]
        depths = collections.Counter(hits[f.recHitRef().key()].depth() for f in c.recHitFractions())
        page.text('%.2f GeV at #eta %.2f, #phi %.2f: %d cells, depths %s' % (
            c.energy(), c.eta(), c.phi(), c.recHitFractions().size(), ','.join(str(d) for d in sorted(depths))),
            0.021, col[n])
    page.print('hcal')


def page_ecalcorr(page, P, rows, label):
    page.begin()
    page.pad.SetLogx(True)
    page.pad.SetLeftMargin(0.13)
    h = page.frame('the ECAL cluster regression: response exp(mean) against the raw energy', 0.25, 40., 0.95, 1.40,
                   'raw cluster energy [GeV]', 'corrected / raw')
    h.GetXaxis().SetTitleOffset(1.15)
    h.GetYaxis().SetTitleOffset(1.25)
    cats = (('ZS', ROOT.kGray + 1), ('FR pT<2.5', ROOT.kAzure + 2), ('FR pT 2.5-6', ROOT.kGreen + 2),
            ('FR pT>6', ROOT.kRed + 1))
    for cat, colr in cats:
        for lay, style in (('EB', 20), ('EE', 21)):
            xs = [x['E'] for x in rows if x['cat'] == cat and x['lay'] == lay]
            ys = [x['resp'] for x in rows if x['cat'] == cat and x['lay'] == lay]
            if xs:
                page.k(graph(xs, ys, style, colr, 1.1)).Draw('P')
    # the photons of the b jet that are mostly in one cluster: what they needed, E_gen / E_raw
    good = [x for x in rows if x.get('main_pdg') == 22 and x.get('main_g4', 0) > 0 and x['main_in'] / x['main_g4'] > 0.8]
    for x in good:
        need = x['main_E'] / x['E']
        page.line(x['E'], x['resp'], x['E'], need, ROOT.kMagenta + 1, 1, 2)
        page.marker(x['E'], need, 30, ROOT.kMagenta + 1, 2.4)
        page.note(x['E'] * 1.06, need, '#gamma %.1f' % x['main_E'], ROOT.kMagenta + 1, 0.026, 12)
    page.label(label)
    page.text('one point per ECAL cluster (dots EB, squares EE):', 0.022)
    page.text('  corrected / raw = exp(mean) of the regression', 0.022)
    page.text('  (EE: corrected / (raw + preshower))', 0.022)
    page.text('the payload is chosen by the readout of the seed', 0.022)
    page.text('tower and the p_{T} of the cluster:', 0.022)
    for cat, colr in cats:
        n = sum(1 for x in rows if x['cat'] == cat)
        page.text('  %-12s %3d clusters' % (cat.replace('pT', 'p_{T}'), n), 0.022, colr)
    page.text('  (ZS: zero suppression, FR: full readout)', 0.022)
    page.skip()
    page.text('stars: photons of the b jet with > 80% of their', 0.022, ROOT.kMagenta + 1)
    page.text('  ECAL energy in one cluster: E_{gen} / E_{raw}', 0.022, ROOT.kMagenta + 1)
    for x in good:
        page.text('  #gamma %.1f GeV: raw %.2f -> %.2f (needed %.2f)' % (x['main_E'], x['E'], x['Ec'], x['main_E']),
                  0.022, ROOT.kMagenta + 1)
    for lay in ('EB', 'EE'):
        r = [x for x in rows if x['lay'] == lay]
        page.text('%s: %d clusters, %.1f -> %.1f GeV' % (lay, len(r), sum(x['E'] for x in r), sum(x['Ec'] for x in r)),
                  0.022)
    page.print('ecalcorr')
    page.pad.SetLeftMargin(0.10)


def page_hf(page, P, label):
    jbb = P.jets['bbar']
    page.begin(logz=True)
    page.pad.Divide(2, 1, 0.001, 0.001)
    edges = [-e for e in reversed(rd.HF_EDGES)]
    hs = {}
    for n, lay in enumerate(('HF_EM', 'HF_HAD'), 1):
        p = page.pad.cd(n)
        p.SetLogz(True)
        p.SetRightMargin(0.16)
        p.SetLeftMargin(0.13)
        h = page.k(ROOT.TH2F('hf%d' % n, '%s: %s' % (lay, 'L - S' if lay == 'HF_EM' else '2 S'), len(edges) - 1,
                             array.array('d', edges), 36, -math.pi, math.pi))
        h.SetDirectory(0)
        h.SetStats(False)
        h.GetXaxis().SetTitle('#eta')
        h.GetYaxis().SetTitle('#phi')
        hs[lay] = h
    tot = collections.Counter()
    for hh in P.pfrh['HF']:
        lay = LAYER[int(hh.layer())]
        c = P.cells[hh.detId()]
        if c['eta'] > 0:
            continue
        hid = ROOT.HcalDetId(hh.detId())
        w = 2 if abs(hid.ieta()) >= 40 else 1
        for k in range(w):
            ph = rd.wrap(c['phi'] + (k - (w - 1) / 2.) * 2 * math.pi / 36)
            hs[lay].Fill(c['eta'], ph, hh.energy() / w)
        if rc.dr(c['eta'], c['phi'], jbb.eta(), jbb.phi()) < JET_R:
            tot[lay] += hh.energy()
    for n, lay in enumerate(('HF_EM', 'HF_HAD'), 1):
        page.pad.cd(n)
        h = hs[lay]
        h.GetXaxis().SetRangeUser(-4.9, -2.85)
        h.SetMinimum(0.5)
        h.SetMaximum(2000.)
        h.Draw('COLZ')
        page.circle(jbb.eta(), jbb.phi(), JET_R, rd.GEN_COLOR, 2)
        for c in P.cl['HF']:
            if LAYER[int(c.layer())] == lay and c.eta() < 0 and rc.dr(c.eta(), c.phi(), jbb.eta(), jbb.phi()) < JET_R:
                page.marker(c.eta(), c.phi(), 5, ROOT.kRed + 1, 1.0 + 0.25 * math.log(1 + c.energy()))
    page.pad.cd()
    page.label(label)
    page.text('the HF, negative side: the PF rec-hits per cell', 0.022)
    page.text('  of 10#circ (20#circ cells: shared by two bins)', 0.022)
    page.text('left: HF_EM = long - short fibre;', 0.022)
    page.text('right: HF_HAD = 2 S (S + L if L - S < 0.4 GeV)', 0.022)
    page.text('colour: E [GeV] (log scale)', 0.022)
    page.text('circle: the #bar{b} jet (generator), R = 0.4', 0.022, rd.GEN_COLOR)
    page.text('red crosses: its PF clusters, one per cell', 0.022, ROOT.kRed + 1)
    page.text('  above 1.4 GeV (every such cell is a seed)', 0.022, ROOT.kRed + 1)
    page.skip()
    page.text('in the #bar{b} jet (#DeltaR < 0.4): HF_EM %.0f GeV,' % tot['HF_EM'], 0.022)
    page.text('  HF_HAD %.0f GeV' % tot['HF_HAD'], 0.022)
    page.print('hf')


def page_etaphi(page, P, rows, label):
    page.begin(logz=True)
    hmap = page.tower_map('the PF clusters of the event, E_{T} per 5#circ #times 5#circ cell [GeV]')
    sums = collections.Counter()
    for x in rows:
        hmap.Fill(x['eta'], x['phi'], rc.et(x['Ec'], x['eta']))
        sums['ECAL'] += rc.et(x['Ec'], x['eta'])
    for k, name in (('HCAL', 'HCAL'), ('HF', 'HF'), ('HO', 'HO')):
        for c in P.cl[k]:
            hmap.Fill(c.eta(), c.phi(), rc.et(c.energy(), c.eta()))
            sums[name] += rc.et(c.energy(), c.eta())
    hmap.SetMinimum(0.1)
    hmap.SetMaximum(max(100., hmap.GetMaximum()))
    hmap.Draw('COLZ')
    page.detector_lines()
    gen_all = [j for j in P.ev.get('vector<reco::GenJet>', 'ak4GenJets') if j.pt() > 30]
    for j in gen_all:
        page.circle(j.eta(), j.phi(), 0.4, rd.GEN_COLOR, 2)
    for name, j in P.jets.items():
        page.note(j.eta() + 0.45, j.phi() + 0.45, '%s jet (gen %.0f GeV)' % ('b' if name == 'b' else '#bar{b}', j.pt()),
                  rd.GEN_COLOR, 0.03, 12, True)
    page.label(label)
    page.text('PF clusters, E_{T} at their position:', 0.024)
    for k in ('ECAL', 'HCAL', 'HF', 'HO'):
        page.text('  %-4s %.1f GeV' % (k, sums[k]), 0.024, ROOT.kBlack, 82)
    page.text('  (ECAL: corrected; HCAL: merged over the depths)', 0.022)
    page.skip()
    page.text('circles: generator jets above 30 GeV, R = 0.4', 0.022, rd.GEN_COLOR)
    page.text('grey lines: |#eta| = 1.479 and 3.0; blue: 2.5 (tracker)', 0.022)
    page.text('the HF cells are 10#circ wide: every other row', 0.022)
    page.print('etaphi')
    return sums


def main():
    reco, celldump, pdf, label = sys.argv[1:5]
    P = PF(reco, celldump)
    fam = SimFamily(P.ev)
    rows = ecal_rows(P, fam)
    # the counts of the threshold page
    P.rows = {}
    pf = set(h.detId() for k in ('ECAL', 'HBHE') for h in P.pfrh[k])
    for d, (e, _) in P.rh.items():
        s = rc.CALO[P.cells[d]['subdet']]
        if s in ('EB', 'EE', 'HB', 'HE'):
            r = P.rows.setdefault(s, collections.Counter())
            r['nk' if d in pf else 'nd'] += 1
            r['Ek' if d in pf else 'Ed'] += e
    page = rd.Page(pdf)
    page_threshold(page, P, label)
    page_ecal(page, P, rows, label)
    page_hcal(page, P, label)
    page_ecalcorr(page, P, rows, label)
    page_hf(page, P, label)
    sums = page_etaphi(page, P, rows, label)
    print('etaphi page: E_T of the PF clusters %s' % ', '.join('%s %.1f GeV' % kv for kv in sums.items()))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
