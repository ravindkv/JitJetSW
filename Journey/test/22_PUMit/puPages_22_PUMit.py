#!/usr/bin/env python3
"""puPages_22_PUMit.py: the pages of chapter 22 (PUMit).

    python3 puPages_22_PUMit.py <RECO file> <cands_22_PUMit.txt> <pdf> "<label>" > pu_22_PUMit.log

Pages (pu_22_PUMit.pdf; each also as pu_22_PUMit_<page>_run1_event1.png):
  zview    the charged hadrons near the signal vertex in z, by the CHS decision and their truth, with the vertices
  chs      the b jet: the charged hadrons kept and removed by CHS
  alpha    PUPPI: alpha of the particles of |eta| < 2.5 by class, with the median and RMS of the pileup reference
  weights  the PUPPI weight of every candidate of the event in eta-phi
  hf       the bbar jet in the HF: the PUPPI weights and the neutral threshold
  etaphi   the ledger display: the pT against eta, PF, CHS and PUPPI
"""
import array
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
from recoCommon import Event, dr, signal_jets  # noqa: E402
import ROOT  # noqa: E402

CONE = 0.4


def read(path):
    rows, verts = [], []
    for l in open(path):
        if l.startswith('#V'):
            _, k, z = l.split()
            verts.append((int(k), float(z)))
            continue
        if l.startswith('#'):
            continue
        f = l.split()
        rows.append(dict(i=int(f[0]), kind=f[1], pt=float(f[2]), eta=float(f[3]), phi=float(f[4]), z=float(f[5]),
                         cls=int(f[6]), w=float(f[7]), alpha=float(f[8]), med=float(f[9]), rms=float(f[10]), chs=f[11],
                         origin=f[12]))
    return rows, verts


def graph(page, xs, ys, style, color, size, opt='P'):
    if not xs:
        return None
    g = page.k(ROOT.TGraph(len(xs), array.array('d', xs), array.array('d', ys)))
    g.SetMarkerStyle(style)
    g.SetMarkerColor(color)
    g.SetLineColor(color)
    g.SetMarkerSize(size)
    g.Draw(opt)
    return g


def msize(pt, lo=0.5, hi=3.0, ptmax=20.):
    return lo + (hi - lo) * min(1., math.log10(1. + pt) / math.log10(1. + ptmax))


def page_zview(page, rows, verts, label):
    z0 = verts[0][1]
    page.begin(logy=True)
    page.frame('charged hadrons near the signal vertex', z0 - 0.6, z0 + 0.6, 0.15, 40., 'z of the track at the beam line [cm]',
               'p_{T} [GeV]')
    for k, z in verts:
        if abs(z - z0) < 0.6:
            col = ROOT.kRed + 1 if k == 0 else ROOT.kGray + 1
            page.line(z, 0.15, z, 40., col, 2 if k == 0 else 1, 1 if k == 0 else 2)
            page.note(z + 0.004, 28. if k % 2 == 0 else 20., '%d' % k, col, 0.02, 12, True)
    styles = {('kept', 'signal'): (20, ROOT.kRed + 1), ('removed', 'signal'): (24, ROOT.kRed + 1),
              ('kept', 'pileup'): (21, ROOT.kAzure + 1), ('removed', 'pileup'): (25, ROOT.kAzure + 1),
              ('kept', 'none'): (22, ROOT.kGray + 2), ('removed', 'none'): (26, ROOT.kGray + 2)}
    cnt = collections.Counter()
    for r in rows:
        if r['kind'] != 'h' or abs(r['z'] - z0) > 0.6:
            continue
        o = 'signal' if r['origin'] == 'signal' else 'pileup' if r['origin'].startswith('pileup') else 'none'
        st, col = styles[(r['chs'], o)]
        page.marker(r['z'], max(0.16, r['pt']), st, col, 1.1)
        cnt[(r['chs'], o)] += 1
    page.label(label)
    page.text('the charged hadrons within 0.6 cm of vertex 0', 0.022)
    page.text('(z: the reference point of the track);', 0.022)
    page.text('filled: kept by CHS, open: removed', 0.022)
    for (d, o), (st, col) in styles.items():
        if d == 'kept':
            page.text('  %-7s kept %3d, removed %3d' % (o, cnt[('kept', o)], cnt[('removed', o)]), 0.022, col, 82)
    page.text('  (none: the track matches no particle)', 0.021, ROOT.kGray + 2)
    page.skip()
    page.text('lines: the vertices of goodOfflinePrimaryVertices,', 0.022)
    page.text('  vertex 0 in red; a track goes with the vertex', 0.022)
    page.text('  whose fit gave it the largest weight', 0.022)
    page.text('the signal tracks fitted into vertices 4 and 19,', 0.022, ROOT.kRed + 1)
    page.text('  0.07 and 0.09 cm from vertex 0, are removed', 0.022, ROOT.kRed + 1)
    page.print('zview')


def page_chs(page, rows, jets, label):
    jb = jets['b']
    box = (jb.eta() - 0.5, jb.eta() + 0.5, jb.phi() - 0.5, jb.phi() + 0.5)
    page.begin()
    page.frame('the b jet: CHS', *box)
    page.circle(jb.eta(), jb.phi(), CONE, rd.GEN_COLOR, 2)
    n = collections.Counter()
    for r in rows:
        if not (box[0] < r['eta'] < box[1] and box[2] < r['phi'] < box[3]):
            continue
        if r['kind'] in ('gamma', 'h0'):
            page.marker(r['eta'], r['phi'], 21 if r['kind'] == 'gamma' else 20, ROOT.kGreen - 6, msize(r['pt']))
            continue
        if r['kind'] not in ('h', 'e', 'mu'):
            continue
        o = 'signal' if r['origin'] == 'signal' else 'pileup' if r['origin'].startswith('pileup') else 'none'
        col = ROOT.kRed + 1 if o == 'signal' else ROOT.kAzure + 1 if o == 'pileup' else ROOT.kGray + 2
        st = 24 if r['chs'] == 'removed' else 20
        page.marker(r['eta'], r['phi'], st, col, msize(r['pt']))
        if dr(r['eta'], r['phi'], jb.eta(), jb.phi()) < CONE:
            n[(r['chs'], o)] += 1
    page.label(label)
    page.text('the b jet (generator %.1f GeV), R = 0.4' % jb.pt(), 0.022, rd.GEN_COLOR)
    page.text('charged candidates, filled: kept by CHS,', 0.022)
    page.text('  open: removed; size ~ log(1 + p_{T})', 0.022)
    page.text('  red: signal, blue: pileup, grey: no particle', 0.022)
    page.text('  (truth of the track, chapter 17)', 0.022)
    page.text('green: photons, never touched by CHS', 0.022, ROOT.kGreen + 2)
    page.skip()
    page.text('in the cone:', 0.022)
    for o, col in (('signal', ROOT.kRed + 1), ('pileup', ROOT.kAzure + 1), ('none', ROOT.kGray + 2)):
        page.text('  %-7s kept %2d, removed %2d' % (o, n[('kept', o)], n[('removed', o)]), 0.022, col, 82)
    page.text('the hardest, all signal and kept: 13.2, 12.5 (e),', 0.022, ROOT.kRed + 1)
    page.text('  11.1, 7.0, 3.6 GeV, in the middle of the cone', 0.022, ROOT.kRed + 1)
    page.text('the four hardest signal tracks are in no vertex', 0.022)
    page.text('  fit (displaced: the decays of the B, a K^{0}_{S},', 0.022)
    page.text('  a conversion): CHS keeps them for that reason', 0.022)
    page.print('chs')


def page_alpha(page, rows, label):
    page.begin(logy=True)
    h = {}
    defs = (('pileup', 'charged, in the fit of a pileup vertex (class 2)', ROOT.kAzure + 1, 1001),
            ('pv', 'charged, in the fit of vertex 0 (class 1)', ROOT.kRed + 1, 0),
            ('neutral', 'neutral, and charged in no fit (class 0)', ROOT.kGreen + 2, 0))
    for key, _, col, fill in defs:
        hh = page.k(ROOT.TH1F('alpha_' + key, '', 50, -2., 18.))
        hh.SetDirectory(0)
        hh.SetLineColor(col)
        hh.SetLineWidth(2)
        if fill:
            hh.SetFillColor(col)
            hh.SetFillStyle(3004)
        h[key] = hh
    med = rms = None
    for r in rows:
        if abs(r['eta']) >= 2.0 or r['alpha'] == -1.0:
            continue
        key = 'pileup' if r['cls'] == 2 else 'pv' if r['cls'] == 1 else 'neutral'
        h[key].Fill(r['alpha'])
        med, rms = r['med'], r['rms']
    fr = page.frame('PUPPI: #alpha of the particles of |#eta| < 2', -2., 18., 0.5, 400., '#alpha = ln #Sigma (p_{T}/#DeltaR)^{2}',
                    'particles per 0.4')
    for key, _, _, _ in defs:
        h[key].Draw('HIST SAME')
    page.line(med, 0.5, med, 400., ROOT.kBlack, 2)
    page.line(med + rms, 0.5, med + rms, 400., ROOT.kBlack, 1, 2)
    page.label(label)
    page.text('#alpha of a particle: the p_{T} of the charged', 0.022)
    page.text('  particles of vertex 0 around it (#DeltaR < 0.4);', 0.022)
    page.text('  0 if there is none (the first bin)', 0.022)
    for key, what, col, _ in defs:
        page.text('  %s: %d' % (what, h[key].GetEntries()), 0.021, col)
    page.text('black: the median of the pileup reference,', 0.022)
    page.text('  %.3f, dashed: median + RMS (%.3f)' % (med, rms), 0.022)
    page.skip()
    page.text('weight = F_{#chi^{2}, 1}((#alpha - median)|#alpha - median|/RMS^{2}):', 0.022)
    page.text('  0 below the median; 0.68 at median + RMS;', 0.022)
    page.text('  then 0 if the weighted p_{T} is below the', 0.022)
    page.text('  neutral threshold (0.92 GeV here)', 0.022)
    page.text('the charged particles of class 1 and 2 get 1 and 0', 0.022)
    page.print('alpha')


def page_weights(page, rows, jets, label):
    page.begin()
    page.frame('the PUPPI weights of the candidates', -5.2, 5.2, -math.pi, math.pi)
    page.detector_lines()
    n = collections.Counter()
    for r in sorted(rows, key=lambda r: r['w']):
        if r['w'] == 0:
            col, st = ROOT.kGray, 20
            n['0'] += 1
        elif r['w'] < 0.999:
            col, st = ROOT.kOrange + 1, 20
            n['between'] += 1
        else:
            col, st = ROOT.kRed + 1, 20
            n['1'] += 1
        page.marker(r['eta'], r['phi'], st, col, 0.3 if r['w'] == 0 else msize(r['pt'], 0.6, 2.4, 50.))
    for name, j in jets.items():
        page.circle(j.eta(), j.phi(), CONE, rd.GEN_COLOR, 2)
    page.label(label)
    page.text('%d candidates; their PUPPI weight:' % len(rows), 0.022)
    page.text('  grey dots: 0 (%d)' % n['0'], 0.022, ROOT.kGray + 2)
    page.text('  orange: between 0 and 1 (%d)' % n['between'], 0.022, ROOT.kOrange + 1)
    page.text('  red: 1 (%d)' % n['1'], 0.022, ROOT.kRed + 1)
    page.text('  size ~ log(1 + p_{T}) for weights above 0', 0.022)
    page.text('circles: the generator jets, R = 0.4', 0.022, rd.GEN_COLOR)
    page.print('weights')


def page_hf(page, rows, jets, npu, label):
    jbb = jets['bbar']
    box = (jbb.eta() - 0.75, jbb.eta() + 0.75, jbb.phi() - 0.75, jbb.phi() + 0.75)
    page.begin()
    page.frame('the #bar{b} jet: PUPPI in the HF', *box)
    page.circle(jbb.eta(), jbb.phi(), CONE, rd.GEN_COLOR, 2)
    thr = 2.0 + 0.08 * npu
    for r in rows:
        if 'HF' not in r['kind'] or not (box[0] < r['eta'] < box[1] and box[2] < r['phi'] < box[3]):
            continue
        col = ROOT.kRed + 1 if r['w'] > 0 else ROOT.kGray + 1
        page.marker(r['eta'], r['phi'], 21 if r['w'] > 0 else 25, col, msize(r['pt'], 0.6, 3.6, 90.))
        if dr(r['eta'], r['phi'], jbb.eta(), jbb.phi()) < CONE and r['pt'] > 1.2:
            page.note(r['eta'] + 0.03, r['phi'] - 0.04, '%.1f' % r['pt'], col, 0.021, 12, True)
    page.label(label)
    page.text('the #bar{b} jet (generator %.1f GeV), R = 0.4' % jbb.pt(), 0.022, rd.GEN_COLOR)
    page.text('HF candidates (p_{T} [GeV] written in the cone):', 0.022)
    page.text('  red, filled: PUPPI weight 1', 0.022, ROOT.kRed + 1)
    page.text('  grey, open: weight 0', 0.022, ROOT.kGray + 2)
    page.skip()
    page.text('beyond |#eta| = 3: #alpha from all particles,', 0.022)
    page.text('  the median x 0.75 and the RMS x 0.95 of the', 0.022)
    page.text('  central pileup reference; neutral threshold', 0.022)
    page.text('  2.0 + 0.08 x %d = %.2f GeV: a tower below it' % (npu, thr), 0.022)
    page.text('  gets 0 whatever its #alpha', 0.022)
    page.print('hf')


def page_etaphi(page, rows, label):
    page.begin()
    edges = [-5.191 + k * 0.2 for k in range(53)]
    hs = []
    for name, col, fn in (('PF (chapter 21)', ROOT.kGray + 1, lambda r: r['pt']),
                          ('CHS', ROOT.kAzure + 1, lambda r: 0. if r['chs'] == 'removed' else r['pt']),
                          ('PUPPI', ROOT.kRed + 1, lambda r: r['w'] * r['pt'])):
        h = page.k(ROOT.TH1F('h_' + name.split()[0], '', len(edges) - 1, array.array('d', edges)))
        h.SetDirectory(0)
        for r in rows:
            h.Fill(r['eta'], fn(r))
        h.SetLineColor(col)
        h.SetLineWidth(3)
        if name.startswith('PF'):
            h.SetFillColor(ROOT.kGray)
        hs.append((name, col, h))
    page.pad.SetLeftMargin(0.12)
    hs[0][2].SetTitle('the p_{T} of the candidates against #eta;#eta;sum of p_{T} per bin [GeV]')
    hs[0][2].SetStats(False)
    hs[0][2].SetMinimum(0.)
    hs[0][2].GetYaxis().SetTitleOffset(1.2)
    hs[0][2].Draw('HIST')
    for _, _, h in hs[1:]:
        h.Draw('HIST SAME')
    page.label(label)
    page.text('the scalar sum of p_{T} in bins of 0.2 in #eta:', 0.022)
    for name, col, h in hs:
        page.text('  %-18s %7.1f GeV' % (name, h.Integral()), 0.022, col, 82)
    page.skip()
    page.text('CHS acts only where there are tracks and', 0.022)
    page.text('  vertices (|#eta| < 2.5); PUPPI everywhere,', 0.022)
    page.text('  with #alpha from all particles beyond 2.5', 0.022)
    page.print('etaphi')
    page.pad.SetLeftMargin(0.10)
    return hs


def main():
    reco, cands, pdf, label = sys.argv[1:5]
    rows, verts = read(cands)
    ev = Event(reco)
    jets = signal_jets(ev)
    opv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
    npu = sum(1 for v in opv if not v.isFake() and v.ndof() >= 4 and abs(v.z()) <= 24.)
    page = rd.Page(pdf)
    page_zview(page, rows, verts, label)
    page_chs(page, rows, jets, label)
    page_alpha(page, rows, label)
    page_weights(page, rows, jets, label)
    page_hf(page, rows, jets, npu, label)
    hs = page_etaphi(page, rows, label)
    print('etaphi page: %s' % ', '.join('%s %.1f' % (n, h.Integral()) for n, _, h in hs))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
