#!/usr/bin/env python3
"""bregPages_26_BReg.py: the pages of chapter 26 (BReg).

    python3 bregPages_26_BReg.py <jets_26_BReg.txt> <pdf> "<label>" > bregpages_26_BReg.log

Pages (breg_26_BReg.pdf; each also as breg_26_BReg_<page>_run1_event1.png):
  miss   26.3.1: the generator jet of the b in eta-phi: its particles, the neutrino, the axes with and without it, the
         PUPPI jet
  reg    26.3.2: the factors on the raw pT of every jet: the JEC of chapter 24, the visible regression of UParT with its
         16-84 % band, ParticleNet, and the truth (generator jet without neutrinos over raw)
  num    26.3.3: our two jets after each correction against their generator jets
  event  the ledger display: the jets of the event with the JEC and the regressed pT, the generator jets, the neutrino
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

ROOT.gErrorIgnoreLevel = ROOT.kWarning
NETS = ('UParT', 'UParT V1', 'PNet')
C_JEC, C_UP, C_PN, C_V1 = ROOT.kAzure + 1, ROOT.kRed + 1, ROOT.kGreen + 2, ROOT.kOrange + 1


def read(path):
    D = dict(J=[], G={}, P=[])
    for line in open(path):
        v = line.split()
        if not v or v[0].startswith('#'):
            continue
        if v[0] == 'J':
            j = dict(i=int(v[1]), raw=float(v[2]), pt=float(v[3]), eta=float(v[4]), phi=float(v[5]), hf=int(v[6]),
                     bvsall=float(v[7]), gn=float(v[8]), gw=float(v[9]), tag=v[10] if v[10] != '-' else '')
            x = [float(a) for a in v[11:]]
            for k, net in enumerate(NETS):
                j[net] = dict(zip(('ptcorr', 'ptnu', 'reslow', 'reshigh'), x[4 * k:4 * k + 4]))
            D['J'].append(j)
        elif v[0] == 'G':
            D['G'][v[1]] = dict(pt=float(v[2]), eta=float(v[3]), phi=float(v[4]), ptn=float(v[5]), etan=float(v[6]),
                                phin=float(v[7]))
        elif v[0] == 'N':
            D['N'] = dict(pt=float(v[1]), eta=float(v[2]), phi=float(v[3]), e=float(v[4]))
        elif v[0] == 'P':
            D['P'].append(dict(pdg=int(v[1]), pt=float(v[2]), eta=float(v[3]), phi=float(v[4])))
    return D


def jet(D, tag):
    return [j for j in D['J'] if j['tag'] == tag][0]


def page_miss(page, D, label):
    page.begin()
    g, b = D['G']['b'], jet(D, 'b')
    e0, p0 = g['eta'], g['phi']
    page.frame('26.3.1: what the b jet is missing', e0 - 0.55, e0 + 0.55, p0 - 0.55, p0 + 0.55, '#eta', '#phi')
    page.circle(b['eta'], b['phi'], 0.4, ROOT.kRed + 1, 2, 2)
    page.circle(g['eta'], g['phi'], 0.4, rd.GEN_COLOR, 1, 3)
    for p in sorted(D['P'], key=lambda p: -p.get('pt')):
        a = abs(p['pdg'])
        col = ROOT.kGray + 1 if a == 22 else ROOT.kAzure + 1 if a in (211, 321, 2212) else ROOT.kGreen + 2 if a in (11, 13) \
            else rd.GEN_COLOR if a in (12, 14, 16) else ROOT.kBlack
        st = 29 if a in (12, 14, 16) else 20
        page.marker(p['eta'], rd.wrap(p['phi'] - p0) + p0, st, col, 0.8 + 0.55 * math.log(1 + p['pt']))
    n = D['N']
    page.note(n['eta'] + 0.04, n['phi'] + 0.06, '#bar{#nu}_{e} %.1f GeV' % n['pt'], rd.GEN_COLOR, 0.028)
    page.marker(g['eta'], g['phi'], 5, rd.GEN_COLOR, 2.2)
    page.marker(g['etan'], g['phin'], 2, rd.GEN_COLOR, 2.2)
    page.marker(b['eta'], b['phi'], 5, ROOT.kRed + 1, 2.2)
    page.label(label)
    page.text('the %d particles of the generator jet of the b' % len(D['P']), 0.021)
    page.text('  (ak4GenJets), marker size ~ log p_{T}: grey photons,', 0.021)
    page.text('  blue hadrons, green the electron, magenta star', 0.021)
    page.text('  the antineutrino of the B^{-} decay; black: neutral', 0.021)
    page.text('  hadrons (K^{0}, n)', 0.021)
    page.text('crosses: the axis with (x) and without (+) the', 0.021)
    page.text('  neutrino; red: the PUPPI jet (dashed, R = 0.4)', 0.021)
    page.skip()
    page.text('generator jet with the neutrino   %6.2f GeV' % g['pt'], 0.021, rd.GEN_COLOR)
    page.text('generator jet without it              %6.2f GeV' % g['ptn'], 0.021, rd.GEN_COLOR)
    page.text('the neutrino: p_{T} %.2f GeV, E %.2f GeV' % (n['pt'], n['e']), 0.021, rd.GEN_COLOR)
    page.text('raw PUPPI jet                             %6.2f GeV (%.3f)' % (b['raw'], b['raw'] / g['ptn']), 0.021, ROOT.kRed + 1)
    page.text('after the JEC (chapter 24)            %6.2f GeV (%.3f)' % (b['pt'], b['pt'] / g['ptn']), 0.021, C_JEC)
    page.text('  in brackets: the response to the jet without #nu', 0.019)
    page.print('miss')


def page_reg(page, D, label):
    page.begin()
    h = page.frame('26.3.2: the factors on the raw p_{T} of every jet', 4.5, 200., 0., 2.6, 'raw jet p_{T} [GeV]',
                   'factor on the raw p_{T}')
    page.pad.SetLogx(True)
    h.GetXaxis().SetNoExponent()
    page.line(4.5, 1., 200., 1., ROOT.kBlack, 1, 3)
    for j in D['J']:
        x = j['raw']
        page.marker(x, j['pt'] / j['raw'], 21, C_JEC, 1.6)
        u = j['UParT']
        if u['ptcorr'] > 0:
            page.line(x * 1.03, u['reslow'], x * 1.03, u['reshigh'], C_UP, 2, 1)
            page.marker(x * 1.03, u['ptcorr'], 20, C_UP, 1.7)
        p = j['PNet']
        if p['ptcorr'] > 0:
            page.line(x * 0.97, p['reslow'], x * 0.97, p['reshigh'], C_PN, 2, 1)
            page.marker(x * 0.97, p['ptcorr'], 22 if abs(j['eta']) < 2.5 else 26, C_PN, 1.7)
        if j['gn'] > 0:
            page.marker(x, j['gn'] / j['raw'], 29, rd.GEN_COLOR, 2.4)
        if j['tag']:
            page.note(x * 1.08, 0.25, '%s jet' % ('b' if j['tag'] == 'b' else '#bar{b}'), ROOT.kBlack, 0.026)
    page.label(label)
    page.text('blue squares: the JEC of chapter 24 (p_{T} / raw p_{T})', 0.021, C_JEC)
    page.text('red dots: UParT ptcorr, the visible regression,', 0.021, C_UP)
    page.text('  bars: ptreslow to ptreshigh (16 % to 84 %)', 0.021, C_UP)
    page.text('green triangles: ParticleNet ptcorr (open: the', 0.021, C_PN)
    page.text('  forward model, |#eta| > 2.5), with its band', 0.021, C_PN)
    page.text('magenta stars: the truth, the generator jet', 0.021, rd.GEN_COLOR)
    page.text('  without neutrinos over the raw jet (dR < 0.2)', 0.021, rd.GEN_COLOR)
    page.skip()
    for j in D['J']:
        u, p = j['UParT'], j['PNet']
        page.text('%6.2f GeV #eta %+.2f: JEC %.3f, UParT %s, PNet %s, true %s%s'
                  % (j['raw'], j['eta'], j['pt'] / j['raw'], '%.3f' % u['ptcorr'] if u['ptcorr'] > 0 else '-',
                     '%.3f' % p['ptcorr'] if p['ptcorr'] > 0 else '-', '%.3f' % (j['gn'] / j['raw']) if j['gn'] > 0 else '-',
                     {'b': ' (b)', 'bbar': ' (#bar{b})'}.get(j['tag'], '')), 0.0175)
    page.print('reg')
    page.pad.SetLogx(False)


def page_num(page, D, label):
    page.begin()
    h = page.frame('26.3.3: our two jets, correction by correction', 0., 175., 0., 2.2, 'jet p_{T} [GeV]', '')
    h.GetYaxis().SetLabelSize(0)
    h.GetYaxis().SetTickLength(0)
    rows = []
    for k, tag in enumerate(('bbar', 'b')):
        j = jet(D, tag)
        y0 = 0.15 + 1.05 * k
        steps = [('raw', j['raw'], ROOT.kGray + 1), ('JEC', j['pt'], C_JEC)]
        for net, col in (('UParT', C_UP), ('PNet', C_PN)):
            o = j[net]
            if o['ptcorr'] > 0:
                steps.append(('%s visible' % net, j['raw'] * o['ptcorr'], col))
                steps.append(('%s with #nu' % net, j['raw'] * o['ptcorr'] * o['ptnu'], col))
        dy = 0.85 / len(steps)
        for s, (name, v, col) in enumerate(steps):
            y = y0 + 0.85 - (s + 1) * dy
            page.box(0., y + 0.1 * dy, v, y + 0.9 * dy, col, 2, 1, col if 'with' not in name else None)
            page.note(v + 1.5, y + 0.5 * dy, '%s %.2f' % (name, v), col, 0.022)
            rows.append((tag, name, v))
        g = D['G'][tag]
        page.line(g['ptn'], y0, g['ptn'], y0 + 0.85, rd.GEN_COLOR, 2, 1)
        page.line(g['pt'], y0, g['pt'], y0 + 0.85, rd.GEN_COLOR, 2, 2)
        page.note(3., y0 + 0.92, '%s jet, #eta = %.2f' % ('b' if tag == 'b' else '#bar{b}', j['eta']), ROOT.kBlack, 0.03)
    page.label(label)
    page.text('bars: the p_{T} of our two PUPPI jets after each', 0.021)
    page.text('  correction (full: visible, open: with the', 0.021)
    page.text('  neutrino factor ptnu)', 0.021)
    page.text('magenta lines: the generator jet without (full)', 0.021, rd.GEN_COLOR)
    page.text('  and with (dashed) the neutrinos', 0.021, rd.GEN_COLOR)
    page.skip()
    for tag in ('b', 'bbar'):
        g = D['G'][tag]
        page.text('%s jet: generator %.2f GeV without #nu, %.2f with' % ('b' if tag == 'b' else '#bar{b}', g['ptn'], g['pt']), 0.021,
                  rd.GEN_COLOR)
    page.text('UParT and the central ParticleNet stop at |#eta| = 2.5:', 0.021)
    page.text('  the #bar{b} jet gets the forward ParticleNet', 0.021)
    page.print('num')
    return rows


def page_event(page, D, label):
    page.begin()
    page.frame('The regression of the event: JEC and regressed p_{T}', -5., 5., -math.pi, math.pi)
    page.detector_lines()
    for tag, g in D['G'].items():
        page.circle(g['eta'], g['phi'], 0.4, rd.GEN_COLOR, 2, 1)
    n = D['N']
    page.marker(n['eta'], n['phi'], 29, rd.GEN_COLOR, 2.4)
    for j in D['J']:
        col = ROOT.kRed + 1 if j['hf'] == 5 else ROOT.kAzure + 1
        page.circle(j['eta'], j['phi'], 0.4, col, 2, 2)
        u, p = j['UParT'], j['PNet']
        if u['ptcorr'] > 0:
            txt = '%.0f #rightarrow %.0f (%.0f)' % (j['pt'], j['raw'] * u['ptcorr'], j['raw'] * u['ptcorr'] * u['ptnu'])
        elif p['ptcorr'] > 0:
            txt = '%.0f #rightarrow %.0f fwd' % (j['pt'], j['raw'] * p['ptcorr'])
        else:
            txt = '%.0f' % j['pt']
        if j['eta'] > 3.5:
            page.note(4.95, j['phi'] + 0.5, txt, col, 0.022, 32)
        elif j['eta'] < -2.4 and any(0 < k['eta'] - j['eta'] < 1.2 and abs(rd.wrap(k['phi'] - j['phi'])) < 0.8 for k in D['J']):
            page.note(j['eta'], j['phi'] + 0.5, txt, col, 0.022, 21)
        elif any(k is not j and 0 < k['eta'] - j['eta'] < 1.2 and abs(rd.wrap(k['phi'] - j['phi'])) < 0.8 for k in D['J']):
            page.note(j['eta'] - 0.45, j['phi'] - 0.45, txt, col, 0.022, 32)
        else:
            page.note(j['eta'] + 0.45, j['phi'] + 0.3, txt, col, 0.022)
    page.label(label)
    page.text('dashed circles: slimmedJetsPuppi (red: hadron', 0.021)
    page.text('  flavour 5), labelled JEC p_{T} #rightarrow UParT visible', 0.021)
    page.text('  (with the neutrino factor) in GeV; beyond', 0.021)
    page.text('  |#eta| = 2.5 the forward ParticleNet', 0.021)
    page.text('magenta: the generator jets of the b and the #bar{b};', 0.021, rd.GEN_COLOR)
    page.text('  star: the antineutrino, %.1f GeV' % n['pt'], 0.021, rd.GEN_COLOR)
    page.print('event')


def main():
    table, pdf, label = sys.argv[1:4]
    D = read(table)
    page = rd.Page(pdf)
    page_miss(page, D, label)
    page_reg(page, D, label)
    rows = page_num(page, D, label)
    page_event(page, D, label)
    print('num page: ' + '; '.join('%s %s %.2f' % r for r in rows))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
