#!/usr/bin/env python3
"""jetPages_23_RecoJet.py: the pages of chapter 23 (RecoJet).

    python3 jetPages_23_RecoJet.py <RECO file> <jets_23_RecoJet.txt> <pdf> "<label>" > jet_23_RecoJet.log

Pages (jet_23_RecoJet.pdf; each also as jet_23_RecoJet_<page>_run1_event1.png):
  bjet      step 1: the b jet and its neighbours: every candidate coloured by the jet that took it (jetPtMin = 0)
  ptmin     step 1: the number of jets above a pT threshold, PF, CHS, PUPPI, calorimeter, generator
  rho       step 2: the 18 x 11 cells of fixedGridRhoFastjetAll: pT per unit area, and the median
  calo      step 3: the towers of the b calorimeter jet, and the PF, CHS, PUPPI and calorimeter jets
  response  step 4: the raw pT of our two jets in each collection against the generator jet without neutrinos
  etaphi    the ledger display: the jets above 5 GeV of the three PF collections, and the generator jets
"""
import array
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
from recoCommon import Event, dr, signal_jets, visible_pt  # noqa: E402
import ROOT  # noqa: E402

COLORS = [ROOT.kRed + 1, ROOT.kAzure + 1, ROOT.kGreen + 2, ROOT.kOrange + 1, ROOT.kViolet + 1, ROOT.kCyan + 2,
          ROOT.kPink + 6, ROOT.kSpring - 6, ROOT.kTeal + 3, ROOT.kYellow + 3]


def read(path):
    J, J0, C, T, GJ, F = collections.defaultdict(list), collections.defaultdict(list), [], [], [], {}
    G = None
    for l in open(path):
        f = l.split()
        if not f or f[0].startswith('#'):
            continue
        if f[0] in ('J', 'J0'):
            (J if f[0] == 'J' else J0)[f[1]].append(dict(i=int(f[2]), pt=float(f[3]), eta=float(f[4]), phi=float(f[5]),
                                                         area=float(f[6]), n=int(f[7])))
        elif f[0] == 'C':
            C.append(dict(i=int(f[1]), kind=f[2], pt=float(f[3]), eta=float(f[4]), phi=float(f[5]), w=float(f[6]),
                          jet=int(f[7])))
        elif f[0] == 'G':
            G = (int(f[1]), int(f[2]), float(f[3]), float(f[4]), [float(x) for x in f[5:]])
        elif f[0] == 'T':
            T.append(dict(eta=float(f[1]), phi=float(f[2]), et=float(f[3]), jet=f[4]))
        elif f[0] == 'GJ':
            GJ.append(dict(pt=float(f[1]), eta=float(f[2]), phi=float(f[3])))
        elif f[0] == 'F':
            F[(f[1], f[2])] = [float(x) for x in f[3:]]
    return J, J0, C, G, T, GJ, F


def msize(pt, lo=0.5, hi=3.0, ptmax=20.):
    return lo + (hi - lo) * min(1., math.log10(1. + pt) / math.log10(1. + ptmax))


def nearest(jets, eta, phi):
    return min(jets, key=lambda j: dr(j['eta'], j['phi'], eta, phi))


def page_bjet(page, J0, C, gen, label):
    g = gen['b']
    box = (g.eta() - 0.9, g.eta() + 0.9, g.phi() - 0.9, g.phi() + 0.9)
    page.begin()
    page.frame('the b jet and its neighbours: who took each candidate', *box)
    jets = J0['ak4PFJets']
    inbox = [c for c in C if box[0] < c['eta'] < box[1] and box[2] < c['phi'] < box[3]]
    owners = collections.Counter(c['jet'] for c in inbox)
    order = [k for k, _ in sorted(owners.items(), key=lambda kv: -jets[kv[0]]['pt'])]
    col = {k: COLORS[m % len(COLORS)] for m, k in enumerate(order)}
    jb = nearest(jets, g.eta(), g.phi())
    for k in order:
        j = jets[k]
        if j['pt'] > 5:
            page.circle(j['eta'], j['phi'], 0.4, col[k], 1, 2)
    page.circle(jb['eta'], jb['phi'], 0.4, ROOT.kRed + 1, 3, 1)
    for c in inbox:
        page.marker(c['eta'], c['phi'], 20 if c['kind'] in ('h', 'e', 'mu') else 21, col[c['jet']], msize(c['pt']))
    page.marker(g.eta(), g.phi(), 34, rd.GEN_COLOR, 2.0)
    page.label(label)
    page.text('all candidates within 0.9 of the b jet, coloured', 0.022)
    page.text('  by the AK4 jet that took them (jetPtMin = 0):', 0.022)
    page.text('  dots charged, squares neutral; size ~ log(1 + p_{T})', 0.022)
    for k in order[:7]:
        j = jets[k]
        page.text('  jet p_{T} %6.2f GeV, %2d constituents, %2d here' % (j['pt'], j['n'], owners[k]), 0.021, col[k], 82)
    if len(order) > 7:
        page.text('  ... and %d softer jets' % (len(order) - 7), 0.021)
    page.skip()
    page.text('circles R = 0.4 around the jet axes (dashed: other', 0.022)
    page.text('  jets above 5 GeV); star: the generator b jet', 0.022, rd.GEN_COLOR)
    page.text('the b jet, red: %d constituents, all within' % jb['n'], 0.022, ROOT.kRed + 1)
    page.text('  0.4 of its axis but one, which came in with', 0.022, ROOT.kRed + 1)
    page.text('  a soft neighbour: anti-k_{T} grows a hard jet as a', 0.022, ROOT.kRed + 1)
    page.text('  disc, the soft particles cluster among themselves', 0.022, ROOT.kRed + 1)
    page.print('bjet')


def page_ptmin(page, J0, GJ, label):
    page.begin(logy=True)
    page.pad.SetLogx(True)
    page.frame('the number of jets above a p_{T} threshold', 0.5, 200., 0.8, 400., 'p_{T} threshold [GeV]',
               'jets above the threshold')
    curves = (('ak4PFJets', 'PF', ROOT.kGray + 2, 1), ('ak4PFJetsCHS', 'CHS', ROOT.kAzure + 1, 1),
              ('ak4PFJetsPuppi', 'PUPPI', ROOT.kRed + 1, 1), ('ak4CaloJets', 'calorimeter', ROOT.kOrange + 1, 2))
    xs = [0.5 * (200. / 0.5) ** (k / 200.) for k in range(201)]
    out = {}
    for lab, name, colr, style in curves:
        pts = sorted(j['pt'] for j in J0[lab])
        ys = [max(0.81, sum(1 for p in pts if p > x)) for x in xs]
        gr = page.k(ROOT.TGraph(len(xs), array.array('d', xs), array.array('d', ys)))
        gr.SetLineColor(colr)
        gr.SetLineWidth(3)
        gr.SetLineStyle(style)
        gr.Draw('L')
        out[name] = (len(pts), sum(1 for p in pts if p > 5), sum(1 for p in pts if p > 10), sum(1 for p in pts if p > 30))
    gp = sorted(g['pt'] for g in GJ)
    ys = [max(0.81, sum(1 for p in gp if p > x)) for x in xs]
    gr = page.k(ROOT.TGraph(len(xs), array.array('d', xs), array.array('d', ys)))
    gr.SetLineColor(rd.GEN_COLOR)
    gr.SetLineWidth(3)
    gr.SetLineStyle(3)
    gr.Draw('L')
    for x, txt in ((5., 'jetPtMin 5 GeV (PF)'), (10., '10 GeV (calo)'), (30., '30 GeV')):
        page.line(x, 0.8, x, 400., ROOT.kGray + 1, 1, 2)
        page.note(x * 1.05, 250. if x == 5. else 120. if x == 10. else 50., txt, ROOT.kGray + 2, 0.022)
    page.label(label)
    page.text('the jets of the job of the chapter (jetPtMin = 0):', 0.022)
    page.text('  all / above 5 / above 10 / above 30 GeV', 0.022)
    for lab, name, colr, style in curves:
        page.text('  %-11s %3d / %3d / %3d / %2d' % (name, *out[name]), 0.022, colr, 82)
    page.text('  generator  %3d jets of the signal,' % len(gp), 0.022, rd.GEN_COLOR, 82)
    page.text('             %d of them above 20 GeV (dotted)' % sum(1 for p in gp if p > 20), 0.022, rd.GEN_COLOR, 82)
    page.skip()
    page.text('the calorimeter jets start from the towers above', 0.022)
    page.text('  0.3 GeV; PUPPI from the 124 weighted candidates', 0.022)
    page.print('ptmin')
    page.pad.SetLogx(False)
    return out


def page_rho(page, G, rho, gen, label):
    ny, nphi, dy, dphi, cells = G
    page.begin()
    h = page.k(ROOT.TH2F('rho_cells', 'fixedGridRhoFastjetAll: p_{T} per unit area of the 198 cells;rapidity y;#phi',
                         ny, -5., 5., nphi, 0., 2 * math.pi))
    h.SetDirectory(0)
    h.SetStats(False)
    area = dy * dphi
    for iy in range(ny):
        for ip in range(nphi):
            h.SetBinContent(iy + 1, ip + 1, cells[iy * nphi + ip] / area)
    h.SetMaximum(200.)
    h.SetMinimum(0.)
    h.GetZaxis().SetTitle('GeV per unit area')
    h.GetZaxis().SetTitleOffset(1.2)
    h.GetYaxis().SetTitleOffset(0.8)
    ROOT.gStyle.SetPalette(ROOT.kBird)
    h.Draw('COLZ')
    for name, g in gen.items():
        page.circle(g.rapidity() if hasattr(g, 'rapidity') else g.eta(), g.phi() % (2 * math.pi), 0.4, rd.GEN_COLOR, 2)
    vals = sorted(c / area for c in cells)
    above = sum(1 for v in vals if v > 200.)
    page.label(label)
    page.text('the candidates summed in 18 x 11 cells of', 0.022)
    page.text('  %.3f x %.3f in y and #phi (area %.3f)' % (dy, dphi, area), 0.022)
    page.text('#rho = the median of p_{T} / area over all cells:', 0.022)
    page.text('  %.3f GeV per unit area' % rho, 0.024, ROOT.kRed + 1)
    page.text('  the cells: lowest %.1f, highest %.1f GeV per' % (vals[0], vals[-1]), 0.022)
    page.text('  unit area; %d cells above the top of the scale' % above, 0.022)
    page.skip()
    page.text('magenta: the two generator jets (R = 0.4); a jet', 0.022, rd.GEN_COLOR)
    page.text('  fills one or two cells, too few to move the', 0.022, rd.GEN_COLOR)
    page.text('  median: #rho measures the pileup and the', 0.022, rd.GEN_COLOR)
    page.text('  underlying event, not the jets', 0.022, rd.GEN_COLOR)
    page.print('rho')


def page_calo(page, J, T, gen, label):
    g = gen['b']
    box = (g.eta() - 0.7, g.eta() + 0.7, g.phi() - 0.7, g.phi() + 0.7)
    page.begin()
    page.frame('the b jet: towers and jets', *box)
    page.line(-1.479, box[2], -1.479, box[3], ROOT.kGray + 2, 2, 2)
    page.note(-1.479 + 0.01, box[3] - 0.05, '|#eta| = 1.479', ROOT.kGray + 2, 0.022)
    n_in = n_lo = 0
    et_lo = 0.
    for t in T:
        if not (box[0] < t['eta'] < box[1] and box[2] < t['phi'] < box[3]):
            continue
        s = 0.087 * min(1., math.sqrt(t['et'] / 20.)) / 2
        inj = t['jet'] == 'b'
        page.box(t['eta'] - s, t['phi'] - s, t['eta'] + s, t['phi'] + s, ROOT.kOrange + 7 if inj else ROOT.kGray + 1,
                 1, 1, ROOT.kOrange - 3 if inj else ROOT.kGray)
        if inj:
            n_in += 1
            if abs(t['eta']) < 1.479:
                n_lo += 1
                et_lo += t['et']
    styles = (('ak4PFJets', ROOT.kGray + 2, 1), ('ak4PFJetsCHS', ROOT.kAzure + 1, 2), ('ak4PFJetsPuppi', ROOT.kRed + 1, 1),
              ('ak4CaloJets', ROOT.kOrange + 7, 1))
    pts = {}
    for lab, colr, st in styles:
        j = nearest(J[lab], g.eta(), g.phi())
        pts[lab] = j['pt']
        page.circle(j['eta'], j['phi'], 0.4, colr, 2, st)
        page.marker(j['eta'], j['phi'], 5, colr, 2.0)
    page.marker(g.eta(), g.phi(), 34, rd.GEN_COLOR, 2.0)
    page.label(label)
    page.text('calorimeter towers (towerMaker), side ~ #sqrt{E_{T}}:', 0.022)
    page.text('  orange: the %d towers of the b calorimeter jet' % n_in, 0.022, ROOT.kOrange + 7)
    page.text('  (%d of them, %.2f GeV, at |#eta| < 1.479)' % (n_lo, et_lo), 0.022, ROOT.kOrange + 7)
    page.text('  grey: the other towers', 0.022, ROOT.kGray + 2)
    page.skip()
    page.text('the jets matched to the b jet (circles R = 0.4,', 0.022)
    page.text('  crosses: their axes, all within 0.02):', 0.022)
    for lab, colr, st in styles:
        page.text('  %-15s %6.2f GeV' % (lab, pts[lab]), 0.022, colr, 82)
    page.text('  generator (star) %.2f GeV, without its' % g.pt(), 0.022, rd.GEN_COLOR)
    page.text('  neutrino %.2f GeV' % visible_pt(g), 0.022, rd.GEN_COLOR)
    page.print('calo')


def page_response(page, resp, label):
    page.begin()
    labs = ('ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak4CaloJets', 'hltAK4PFJets')
    names = ('PF', 'CHS', 'PUPPI', 'calo', 'HLT PF')
    page.frame('raw p_{T} / p_{T} of the generator jet without neutrinos', 0., 5., 0.6, 1.4, '', 'response')
    hs = []
    for m, (name, colr) in enumerate((('b', ROOT.kAzure + 1), ('bbar', ROOT.kRed + 1))):
        h = page.k(ROOT.TH1F('resp_' + name, '', 5, 0., 5.))
        h.SetDirectory(0)
        for k, lab in enumerate(labs):
            h.SetBinContent(k + 1, resp[(name, lab)])
            h.GetXaxis().SetBinLabel(k + 1, names[k])
        h.SetBarWidth(0.35)
        h.SetBarOffset(0.12 + 0.4 * m)
        h.SetFillColor(colr)
        h.SetLineColor(colr)
        h.SetMinimum(0.6)
        h.SetMaximum(1.4)
        hs.append(h)
    hs[0].SetStats(False)
    hs[0].SetTitle('raw p_{T} / p_{T} of the generator jet without neutrinos')
    hs[0].GetYaxis().SetTitle('response')
    hs[0].GetXaxis().SetLabelSize(0.05)
    hs[0].Draw('BAR')
    hs[1].Draw('BAR SAME')
    page.line(0., 1., 5., 1., ROOT.kBlack, 2, 2)
    page.label(label)
    page.text('the raw jets, before any correction, divided by', 0.022)
    page.text('  the generator jet of ak4GenJetsNoNu:', 0.022)
    for name, colr in (('b', ROOT.kAzure + 1), ('bbar', ROOT.kRed + 1)):
        page.text('  %s jet (generator %.2f GeV):' % ('b' if name == 'b' else '#bar{b}', resp[(name, 'gen')]), 0.022, colr)
        for k, lab in enumerate(labs):
            page.text('    %-7s %7.2f GeV  %.3f' % (names[k], resp[(name, lab)] * resp[(name, 'gen')], resp[(name, lab)]),
                      0.021, colr, 82)
    page.skip()
    page.text('above 1: pileup added (and, in the HF, an energy', 0.022)
    page.text('  scale not yet corrected); below 1: the response', 0.022)
    page.text('  of the calorimeters to hadrons; chapter 24 corrects', 0.022)
    page.text('  both', 0.022)
    page.print('response')


def page_etaphi(page, J, GJ, label):
    page.begin()
    page.frame('the jets above 5 GeV', -5.2, 5.2, -math.pi, math.pi)
    page.detector_lines()
    for lab, colr, st, wid in (('ak4PFJets', ROOT.kGray + 1, 1, 1), ('ak4PFJetsCHS', ROOT.kAzure + 1, 2, 1),
                               ('ak4PFJetsPuppi', ROOT.kRed + 1, 1, 3)):
        for j in J[lab]:
            page.marker(j['eta'], j['phi'], 20 if lab != 'ak4PFJetsCHS' else 24, colr, msize(j['pt'], 0.4, 3.4, 150.))
            if lab == 'ak4PFJetsPuppi':
                page.circle(j['eta'], j['phi'], 0.4, colr, wid, st)
    for g in GJ:
        if g['pt'] > 20:
            page.circle(g['eta'], g['phi'], 0.4, rd.GEN_COLOR, 2, 2)
    page.label(label)
    page.text('the jet axes, size ~ log(1 + p_{T}):', 0.022)
    page.text('  grey dots: ak4PFJets (%d)' % len(J['ak4PFJets']), 0.022, ROOT.kGray + 2)
    page.text('  blue rings: ak4PFJetsCHS (%d)' % len(J['ak4PFJetsCHS']), 0.022, ROOT.kAzure + 1)
    page.text('  red, with circles: ak4PFJetsPuppi (%d)' % len(J['ak4PFJetsPuppi']), 0.022, ROOT.kRed + 1)
    page.text('magenta dashed: the generator jets above 20 GeV', 0.022, rd.GEN_COLOR)
    page.skip()
    page.text('every particle is in a jet; a jet above 5 GeV', 0.022)
    page.text('  without a generator jet is made of pileup', 0.022)
    page.print('etaphi')


def main():
    reco, table, pdf, label = sys.argv[1:5]
    J, J0, C, G, T, GJ, F = read(table)
    ev = Event(reco)
    gen = signal_jets(ev)
    rho = ev.get('double', 'fixedGridRhoFastjetAll')
    rho = float(rho[0]) if hasattr(rho, '__getitem__') else float(rho)
    gjnn = ev.get('vector<reco::GenJet>', 'ak4GenJetsNoNu')
    hj = ev.get('vector<reco::PFJet>', 'hltAK4PFJets')
    resp = {}
    for name, g in gen.items():
        gnn = min(gjnn, key=lambda j: dr(j.eta(), j.phi(), g.eta(), g.phi()))
        resp[(name, 'gen')] = gnn.pt()
        for lab in ('ak4PFJets', 'ak4PFJetsCHS', 'ak4PFJetsPuppi', 'ak4CaloJets'):
            resp[(name, lab)] = nearest(J[lab], g.eta(), g.phi())['pt'] / gnn.pt()
        h = min(hj, key=lambda j: dr(j.eta(), j.phi(), g.eta(), g.phi()))
        resp[(name, 'hltAK4PFJets')] = h.pt() / gnn.pt()
    page = rd.Page(pdf)
    page_bjet(page, J0, C, gen, label)
    out = page_ptmin(page, J0, GJ, label)
    page_rho(page, G, rho, gen, label)
    page_calo(page, J, T, gen, label)
    page_response(page, resp, label)
    page_etaphi(page, J, GJ, label)
    print('ptmin page: %s' % ', '.join('%s %d/%d/%d/%d' % (k, *v) for k, v in out.items()))
    print('response page: %s' % ', '.join('%s %s %.3f' % (n, l, v) for (n, l), v in sorted(resp.items()) if l != 'gen'))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
