#!/usr/bin/env python3
"""jecPages_24_JEC.py: the pages of chapter 24 (JEC).

    python3 jecPages_24_JEC.py <jets_24_JEC.txt> <payload prefix> <pdf> "<label>" > jecpages_24_JEC.log

Pages (jec_24_JEC.pdf; each also as jec_24_JEC_<page>_run1_event1.png):
  l1     L1FastJet: the offset of our two CHS jets as a function of rho (the payload of the global tag), against rho A
  l2pt   L2Relative: the factor as a function of pT in the eta bins of our two jets, CHS and PUPPI
  l2eta  L2Relative: the factor as a function of eta at pT 30 and 100 GeV, CHS and PUPPI
  steps  our two jets level by level: raw, L1, L2, L3, against the generator jet without neutrinos
  jets   all CHS and PUPPI jets: corrected against raw pT
The curves are evaluated with the release's FactorizedJetCorrector on the text payloads (<prefix>_<level>_<label>.txt).
"""
import array
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

ROOT.gSystem.Load('libCondFormatsJetMETObjects')
ROOT.gErrorIgnoreLevel = ROOT.kWarning
CHS_COLOR, PUPPI_COLOR = ROOT.kAzure + 1, ROOT.kRed + 1


def read(path):
    J, G, H, rho = [], [], {}, None
    for line in open(path):
        v = line.split()
        if not v or v[0].startswith('#'):
            continue
        if v[0] == 'R':
            rho = float(v[1])
        elif v[0] == 'J':
            J.append(dict(label=v[1], idx=int(v[2]), raw=float(v[3]), eta=float(v[4]), phi=float(v[5]),
                          area=float(v[6]), f1=float(v[7]), f2=float(v[8]), f3=float(v[9]), pt=float(v[10]),
                          gen=float(v[11]), sig=v[12]))
        elif v[0] == 'G':
            G.append(dict(pt=float(v[1]), eta=float(v[2]), phi=float(v[3]), sig=v[4]))
        elif v[0] == 'H':
            H[v[1]] = (float(v[2]), float(v[3]))
    return J, G, H, rho


class Corr:
    def __init__(self, prefix, label, levels):
        self.v = ROOT.std.vector('JetCorrectorParameters')()
        for lev in levels:
            self.v.push_back(ROOT.JetCorrectorParameters('%s_%s_%s.txt' % (prefix, lev, label)))
        self.c = ROOT.FactorizedJetCorrector(self.v)

    def __call__(self, pt, eta, area=0.5, rho=0.):
        self.c.setJetEta(eta)
        self.c.setJetPt(pt)
        self.c.setJetA(area)
        self.c.setRho(rho)
        return self.c.getCorrection()


def graph(page, xs, ys, colr, width=3, style=1):
    gr = page.k(ROOT.TGraph(len(xs), array.array('d', xs), array.array('d', ys)))
    gr.SetLineColor(colr)
    gr.SetLineWidth(width)
    gr.SetLineStyle(style)
    gr.Draw('L')
    return gr


def ours(J, label, sig):
    return [j for j in J if j['label'] == label and j['sig'] == sig][0]


def page_l1(page, J, prefix, rho, label):
    page.begin()
    page.frame('L1FastJet: the pileup offset of our two CHS jets', 0., 150., -5., 80., '#rho [GeV]',
               'offset subtracted [GeV]')
    l1 = Corr(prefix, 'AK4PFchs', ['L1FastJet'])
    xs = [0.5 * k for k in range(301)]
    out = {}
    for sig, colr in (('b', CHS_COLOR), ('bbar', PUPPI_COLOR)):
        j = ours(J, 'AK4PFchs', sig)
        ys = [j['raw'] * (1. - l1(j['raw'], j['eta'], j['area'], x)) for x in xs]
        graph(page, xs, ys, colr)
        off = j['raw'] * (1. - j['f1'])
        page.marker(rho, off, 20, colr, 1.6)
        out[sig] = (off, j['raw'] * (1. - l1(j['raw'], j['eta'], j['area'], 150.)))
    a = ours(J, 'AK4PFchs', 'b')['area']
    graph(page, [0., 150.], [0., 150. * a], ROOT.kGray + 2, 2, 2)
    page.note(100., 100. * a + 2.5, '#rho A (A = %.3f)' % a, ROOT.kGray + 2, 0.026)
    page.line(rho, -5., rho, 80., ROOT.kBlack, 1, 2)
    page.note(rho + 1.5, 74., '#rho of the event %.1f GeV' % rho, ROOT.kBlack, 0.026)
    page.line(120., -5., 120., 80., ROOT.kGray + 1, 1, 3)
    page.note(121., 5., 'end of the #rho range', ROOT.kGray + 2, 0.024)
    page.note(121., 1., 'of the payload', ROOT.kGray + 2, 0.024)
    page.label(label)
    page.text('L1FastJet of AK4PFchs (global tag):', 0.022)
    page.text('  offset = A p_{1} (#rho - p_{0}) (1 + p_{2} ln(p_{T}/15)),', 0.022)
    page.text('  p_{0}, p_{1}, p_{2} per bin of #eta (82 bins)', 0.022)
    for sig, colr in (('b', CHS_COLOR), ('bbar', PUPPI_COLOR)):
        j = ours(J, 'AK4PFchs', sig)
        page.text('%s CHS jet, raw %.2f GeV, #eta %.2f:' % ('b' if sig == 'b' else '#bar{b}', j['raw'], j['eta']), 0.022, colr)
        page.text('  offset %.2f GeV at #rho %.1f (factor %.3f)' % (out[sig][0], rho, j['f1']), 0.022, colr)
        page.text('  %.2f GeV from #rho = 120 GeV on' % out[sig][1], 0.022, colr)
    page.skip()
    page.text('#rho A = %.2f GeV for both jets; the payload' % (rho * a), 0.022)
    page.text('  subtracts less in the barrel-endcap bin of the b', 0.022)
    page.text('  jet, where CHS has already removed the charged', 0.022)
    page.text('  pileup, and more in the HF, where it has not', 0.022)
    page.print('l1')
    return out


def page_l2pt(page, J, prefix, label):
    page.begin()
    page.pad.SetLogx(True)
    page.frame('L2Relative: the factor against p_{T} in the #eta bins of our jets', 5., 3000., 0.8, 1.8,
               'p_{T} after the previous levels [GeV]', 'L2Relative')
    c2 = {lab: Corr(prefix, lab, ['L2Relative']) for lab in ('AK4PFchs', 'AK4PFPuppi')}
    xs = [5. * (3000. / 5.) ** (k / 300.) for k in range(301)]
    for lab, colr in (('AK4PFchs', CHS_COLOR), ('AK4PFPuppi', PUPPI_COLOR)):
        for sig, style in (('b', 1), ('bbar', 2)):
            j = ours(J, lab, sig)
            graph(page, xs, [c2[lab](x, j['eta']) for x in xs], colr, 3, style)
            x = j['raw'] * j['f1']
            page.marker(x, j['f2'] / j['f1'], 20 if sig == 'b' else 24, colr, 1.8)
    page.line(5., 1., 3000., 1., ROOT.kBlack, 1, 3)
    page.label(label)
    page.text('L2Relative alone, evaluated at the p_{T} after', 0.022)
    page.text('  L1FastJet (CHS) or at the raw p_{T} (PUPPI);', 0.022)
    page.text('  beyond the p_{T} range of its bin the payload', 0.022)
    page.text('  takes the edge: the curve is flat there', 0.022)
    for lab, colr, name in (('AK4PFchs', CHS_COLOR, 'CHS'), ('AK4PFPuppi', PUPPI_COLOR, 'PUPPI')):
        for sig, style in (('b', 'solid, full circle'), ('bbar', 'dashed, open circle')):
            j = ours(J, lab, sig)
            page.text('%s %s jet (%s):' % (name, 'b' if sig == 'b' else '#bar{b}', style), 0.022, colr)
            page.text('  %.4f at %.2f GeV, #eta %.2f' % (j['f2'] / j['f1'], j['raw'] * j['f1'], j['eta']), 0.022, colr)
    page.print('l2pt')
    page.pad.SetLogx(False)


def page_l2eta(page, J, prefix, label):
    page.begin()
    page.frame('L2Relative against #eta at fixed p_{T}', -5.2, 5.2, 0.8, 2.2, '#eta', 'L2Relative')
    c2 = {lab: Corr(prefix, lab, ['L2Relative']) for lab in ('AK4PFchs', 'AK4PFPuppi')}
    xs = [-5.19 + 10.38 * k / 1000. for k in range(1001)]
    for lab, colr in (('AK4PFchs', CHS_COLOR), ('AK4PFPuppi', PUPPI_COLOR)):
        for pt, style in ((30., 2), (100., 1)):
            graph(page, xs, [c2[lab](pt, x) for x in xs], colr, 2, style)
        for sig in ('b', 'bbar'):
            j = ours(J, lab, sig)
            page.marker(j['eta'], j['f2'] / j['f1'], 20, colr, 1.8)
    for x in (-3.0, -2.5, -1.3, 1.3, 2.5, 3.0):
        page.line(x, 0.8, x, 2.2, ROOT.kGray + 1, 1, 3)
    page.line(-5.2, 1., 5.2, 1., ROOT.kBlack, 1, 3)
    for x, txt in ((0., 'barrel'), (-1.9, 'endcap'), (1.9, 'endcap'), (-4.1, 'HF'), (4.1, 'HF')):
        page.note(x, 2.1, txt, ROOT.kGray + 2, 0.026, 21)
    page.label(label)
    page.text('L2Relative alone at p_{T} = 100 GeV (solid) and', 0.022)
    page.text('  30 GeV (dashed); CHS blue, PUPPI red', 0.022)
    page.text('the markers: our two jets, at their own p_{T}', 0.022)
    page.skip()
    page.text('the factor is near 1.1 in the barrel and grows', 0.022)
    page.text('  where the detector responds least: the gap', 0.022)
    page.text('  between the endcap and the HF (#eta 2.5 to 3)', 0.022)
    page.text('  and at low p_{T}; L3Absolute = 1 everywhere', 0.022)
    page.print('l2eta')


def page_steps(page, J, G, H, label):
    page.begin()
    h = page.frame('our two jets level by level', 0., 4., 55., 160., '', 'p_{T} [GeV]')
    h.GetXaxis().SetLabelSize(0)
    h.GetXaxis().SetNdivisions(4)
    h.Draw('AXIS')
    steps = ('raw', 'L1FastJet', 'L2Relative', 'L3Absolute')
    for k, s in enumerate(steps):
        page.note(k + 0.5, 57., s, ROOT.kBlack, 0.028, 21)
    gen = {g['sig']: g['pt'] for g in G if g['sig'] != '-'}
    rows = []
    for lab, colr, name in (('AK4PFchs', CHS_COLOR, 'CHS'), ('AK4PFPuppi', PUPPI_COLOR, 'PUPPI')):
        for sig, mk in (('b', 20), ('bbar', 21)):
            j = ours(J, lab, sig)
            ys = [j['raw'], j['raw'] * j['f1'], j['raw'] * j['f2'], j['raw'] * j['f3']]
            graph(page, [0.5, 1.5, 2.5, 3.5], ys, colr, 2, 1 if sig == 'b' else 2)
            for k, y in enumerate(ys):
                page.marker(k + 0.5, y, mk, colr, 1.4)
            rows.append((name, sig, colr, ys))
    for sig in ('b', 'bbar'):
        page.line(0., gen[sig], 4., gen[sig], rd.GEN_COLOR, 2, 3)
        page.note(3.95, gen[sig] + 1.5, 'generator %s %.2f GeV' % ('b' if sig == 'b' else '#bar{b}', gen[sig]),
                  rd.GEN_COLOR, 0.024, 31)
    page.label(label)
    page.text('p_{T} after each level (cumulative, as PAT', 0.022)
    page.text('  stores it); dotted: ak4GenJetsNoNu', 0.022)
    for name, sig, colr, ys in rows:
        page.text('%s %s: %s' % (name, 'b' if sig == 'b' else '#bar{b}', ' #rightarrow '.join('%.1f' % y for y in ys)),
                  0.021, colr)
        page.text('  response %.3f #rightarrow %.3f' % (ys[0] / gen[sig], ys[-1] / gen[sig]), 0.021, colr)
    if H:
        page.skip()
        page.text('HLT (chapter 14, AK4PFHLT):', 0.022)
        for sig in ('b', 'bbar'):
            if sig in H:
                page.text('  %s %.1f #rightarrow %.1f' % ('b' if sig == 'b' else '#bar{b}', *H[sig]), 0.022)
    page.print('steps')
    return rows


def page_jets(page, J, label):
    page.begin(logz=False)
    page.pad.SetLogx(True)
    page.pad.SetLogy(True)
    page.frame('all jets: corrected against raw p_{T}', 1., 300., 0.0005, 300., 'raw p_{T} [GeV]',
               'corrected p_{T} [GeV]')
    graph(page, [1., 300.], [1., 300.], ROOT.kBlack, 1, 3)
    for lab, colr, cut in (('AK4PFchs', CHS_COLOR, 15.), ('AK4PFPuppi', PUPPI_COLOR, 10.)):
        for j in J:
            if j['label'] != lab:
                continue
            page.marker(j['raw'], max(j['pt'], 0.0006), 20 if j['sig'] == '-' else 29, colr,
                        1.0 if j['sig'] == '-' else 2.6)
        page.line(1., cut, 300., cut, colr, 1, 2)
    page.label(label)
    chs = [j for j in J if j['label'] == 'AK4PFchs']
    pup = [j for j in J if j['label'] == 'AK4PFPuppi']
    page.text('every jet of patJets (CHS, %d) and' % len(chs), 0.022)
    page.text('  patJetsPuppi (PUPPI, %d); stars: our two jets' % len(pup), 0.022)
    page.text('CHS: L1FastJet removes #rho A-like offsets;', 0.022, CHS_COLOR)
    page.text('  %d jets fall to the floor 0.0001 of the factor' % sum(1 for j in chs if j['f1'] < 0.00011), 0.022,
              CHS_COLOR)
    page.text('  above 30 GeV: %d raw, %d corrected' % (sum(1 for j in chs if j['raw'] > 30),
                                                     sum(1 for j in chs if j['pt'] > 30)), 0.022, CHS_COLOR)
    page.text('PUPPI: no offset, every factor above 1', 0.022, PUPPI_COLOR)
    page.text('  above 30 GeV: %d raw, %d corrected' % (sum(1 for j in pup if j['raw'] > 30),
                                                     sum(1 for j in pup if j['pt'] > 30)), 0.022, PUPPI_COLOR)
    page.skip()
    page.text('dashed: the cuts of MiniAOD on the corrected p_{T},', 0.022)
    page.text('  15 GeV for slimmedJets (%d jets),' % sum(1 for j in chs if j['pt'] > 15), 0.022, CHS_COLOR)
    page.text('  10 GeV for slimmedJetsPuppi (%d jets)' % sum(1 for j in pup if j['pt'] > 10), 0.022, PUPPI_COLOR)
    page.print('jets')
    page.pad.SetLogx(False)
    page.pad.SetLogy(False)


def main():
    table, prefix, pdf, label = sys.argv[1:5]
    J, G, H, rho = read(table)
    page = rd.Page(pdf)
    out = page_l1(page, J, prefix, rho, label)
    page_l2pt(page, J, prefix, label)
    page_l2eta(page, J, prefix, label)
    rows = page_steps(page, J, G, H, label)
    page_jets(page, J, label)
    print('l1 page: offset at rho %.3f / at rho >= 120: %s' % (rho, ', '.join('%s %.2f / %.2f' % (k, *v)
                                                                        for k, v in out.items())))
    print('steps page: %s' % '; '.join('%s %s %s' % (n, s, ' -> '.join('%.2f' % y for y in ys)) for n, s, c, ys in rows))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
