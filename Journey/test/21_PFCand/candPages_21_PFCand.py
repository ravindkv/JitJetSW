#!/usr/bin/env python3
"""candPages_21_PFCand.py: the pages of chapter 21 (PFCand).

    python3 candPages_21_PFCand.py <RECO file> <pfcalib_21_PFCand.xml> <balance_21_PFCand.txt> <calib_21_PFCand.txt> \\
        <pdf> "<label>" > cand_21_PFCand.log

Pages (cand_21_PFCand.pdf; each also as cand_21_PFCand_<page>_run1_event1.png):
  types    the PF candidates of the event in eta-phi, by kind
  bjet     the b jet: the PF candidates against the stable particles of the signal
  balance  the blocks with tracks and an HCAL cluster: the momenta of the charged hadrons against the calibrated
           calorimeter energy (to the charged hadrons, and the neutral excess)
  calib    the hadron calibration of the payload: calibrated / raw against the raw energy, with the candidates
  hf       the bbar jet in the HF: h_HF and egamma_HF candidates
  etaphi   the ledger display: the pT of the candidates against eta, stacked by kind
"""
import array
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recoDisplay as rd  # noqa: E402
from recoCommon import Event, dr, signal_jets  # noqa: E402
import ROOT  # noqa: E402
from calibFunctions_21_PFCand import load as load_calib, energy_em_had  # noqa: E402

NAMES = {1: 'h', 2: 'e', 3: 'mu', 4: 'gamma', 5: 'h0', 6: 'h_HF', 7: 'egamma_HF'}
COLOR = {'h': ROOT.kBlack, 'e': ROOT.kMagenta + 2, 'mu': ROOT.kCyan + 2, 'gamma': ROOT.kGreen + 2, 'h0': ROOT.kAzure + 1,
         'h_HF': ROOT.kRed + 1, 'egamma_HF': ROOT.kOrange + 7}
STYLE = {'h': 20, 'e': 29, 'mu': 34, 'gamma': 21, 'h0': 24, 'h_HF': 25, 'egamma_HF': 21}
CONE = 0.4


def msize(e, lo=0.5, hi=3.0, emax=50.):
    return lo + (hi - lo) * min(1., math.log10(1. + e) / math.log10(1. + emax))


def graph(page, xs, ys, style, color, size, opt='P'):
    if not xs:
        return None
    g = page.k(ROOT.TGraph(len(xs), array.array('d', xs), array.array('d', ys)))
    g.SetMarkerStyle(style)
    g.SetMarkerColor(color)
    g.SetLineColor(color)
    g.SetMarkerSize(size)
    g.SetLineWidth(2)
    g.Draw(opt)
    return g


def clipped_circle(page, x0, y0, r, box, color, width=2):
    x1, x2, y1, y2 = box
    seg = []
    for k in range(361):
        a = 2 * math.pi * k / 360
        x, y = x0 + r * math.cos(a), y0 + r * math.sin(a)
        if x1 <= x <= x2 and y1 <= y <= y2:
            seg.append((x, y))
        elif seg:
            graph(page, [p[0] for p in seg], [p[1] for p in seg], 1, color, 0, 'L')
            seg = []
    if seg:
        graph(page, [p[0] for p in seg], [p[1] for p in seg], 1, color, 0, 'L')


def page_types(page, pf, jets, label):
    page.begin()
    page.frame('the particle-flow candidates of the event', -5.2, 5.2, -math.pi, math.pi)
    page.detector_lines()
    n = collections.Counter()
    e = collections.Counter()
    for kind in ('h_HF', 'egamma_HF', 'h0', 'gamma', 'h', 'e', 'mu'):
        for p in pf:
            if NAMES[p.particleId()] != kind:
                continue
            n[kind] += 1
            e[kind] += p.energy()
            size = 0.35 if kind == 'h' else msize(p.energy(), 0.4, 2.2, 500. if 'HF' in kind else 50.)
            page.marker(p.eta(), p.phi(), STYLE[kind], COLOR[kind], size)
    for name, j in jets.items():
        page.circle(j.eta(), j.phi(), CONE, rd.GEN_COLOR, 2)
        page.note(j.eta() + 0.45, j.phi() + 0.45, '%s jet' % ('b' if name == 'b' else '#bar{b}'), rd.GEN_COLOR, 0.03,
                  12, True)
    page.label(label)
    page.text('%d candidates, %.0f GeV:' % (pf.size(), sum(p.energy() for p in pf)), 0.024)
    for kind, what in (('h', 'charged hadrons (dots)'), ('e', 'electrons (stars)'), ('mu', 'muons'),
                       ('gamma', 'photons (squares)'), ('h0', 'neutral hadrons (circles)'),
                       ('h_HF', 'HF hadrons (open squares)'), ('egamma_HF', 'HF e/#gamma')):
        page.text('  %4d %-24s %7.0f GeV' % (n[kind], what, e[kind]), 0.022, COLOR[kind], 82)
    page.text('marker size ~ log(1 + E), at the direction of', 0.022)
    page.text('  the candidate (the vertex for the charged)', 0.022)
    page.skip()
    page.text('circles: the generator jets, R = 0.4', 0.022, rd.GEN_COLOR)
    page.print('types')


class Labels:
    """places short labels, moving each down until it does not overlap one already placed"""
    def __init__(self, page, dx, dy):
        self.page, self.dx, self.dy, self.done = page, dx, dy, []

    def put(self, x, y, s, color, size=0.021, align=12):
        for _ in range(12):
            if all(abs(x - u) > self.dx or abs(y - v) > self.dy for u, v in self.done):
                break
            y -= self.dy
        self.done.append((x, y))
        self.page.note(x, y, s, color, size, align, True)


def page_bjet(page, ev, pf, jets, label):
    jb = jets['b']
    box = (jb.eta() - 0.5, jb.eta() + 0.5, jb.phi() - 0.5, jb.phi() + 0.5)
    page.begin()
    page.frame('the b jet: PF candidates and the particles of the signal', *box)
    clipped_circle(page, jb.eta(), jb.phi(), CONE, box, rd.GEN_COLOR, 2)
    gps = ev.get('vector<reco::GenParticle>', 'genParticles')
    gen = collections.Counter()
    lab = Labels(page, 0.075, 0.03)
    nk0 = 0
    for g in gps:
        if g.status() != 1 or abs(g.pdgId()) in (12, 14, 16):
            continue
        if not (box[0] < g.eta() < box[1] and box[2] < g.phi() < box[3]):
            continue
        a = abs(g.pdgId())
        col = (COLOR['gamma'] if a == 22 else COLOR['e'] if a == 11 else COLOR['h'] if g.charge() != 0 else COLOR['h0'])
        page.marker(g.eta(), g.phi(), 25 if g.charge() == 0 else 24, col, msize(g.pt(), 1.0, 3.6, 15.))
        if g.pt() > 4.0:
            lab.put(g.eta() + 0.015, g.phi() - 0.03, '%.1f' % g.pt(), ROOT.kGray + 2, 0.02)
        if dr(g.eta(), g.phi(), jb.eta(), jb.phi()) < CONE:
            nk0 += abs(g.pdgId()) == 310
            gen['gamma' if a == 22 else 'e' if a == 11 else 'h' if g.charge() != 0 else 'h0'] += g.pt()
    pfc = collections.Counter()
    for p in pf:
        k = NAMES[p.particleId()]
        if not (box[0] < p.eta() < box[1] and box[2] < p.phi() < box[3]):
            continue
        page.marker(p.eta(), p.phi(), STYLE[k] if k != 'h0' else 20, COLOR[k], msize(p.pt(), 0.5, 2.6, 15.))
        if p.pt() > 4.0:
            lab.put(p.eta() - 0.015, p.phi() + 0.03, '%.1f' % p.pt(), COLOR[k], 0.021, 32)
        if dr(p.eta(), p.phi(), jb.eta(), jb.phi()) < CONE:
            pfc[k] += p.pt()
    page.label(label)
    page.text('the b jet (generator %.1f GeV), R = 0.4' % jb.pt(), 0.022, rd.GEN_COLOR)
    page.text('filled: PF candidates (pT [GeV] above 4):', 0.022)
    page.text('  dots charged hadrons, star electron,', 0.022)
    page.text('  squares photons', 0.022)
    page.text('open, large: the stable particles of the', 0.022, ROOT.kGray + 2)
    page.text('  signal (generator, pT in grey); circles', 0.022, ROOT.kGray + 2)
    page.text('  charged, squares neutral', 0.022, ROOT.kGray + 2)
    page.skip()
    page.text('pT in the cone [GeV]:      PF   generator', 0.022)
    for k, what in (('h', 'charged hadrons'), ('e', 'electrons'), ('gamma', 'photons'), ('h0', 'neutral hadrons')):
        page.text('  %-18s %6.1f   %6.1f' % (what, pfc[k], gen[k]), 0.022, COLOR[k], 82)
    page.text('  (the PF charged hadrons include pileup;', 0.021)
    page.text('  the generator neutral hadrons: %d K^{0}_{S},' % nk0, 0.021)
    page.text('  stable for the generator, decayed by Geant4)', 0.021)
    page.print('bjet')


def page_balance(page, rows, label):
    page.begin()
    page.pad.SetLogx(True)
    page.pad.SetLogy(True)
    page.pad.SetBottomMargin(0.12)
    page.pad.SetLeftMargin(0.12)
    h = page.frame('blocks with tracks and an HCAL cluster', 0.3, 700., 0.3, 1400., 'sum of the momenta of the charged '
                   'hadrons [GeV]', 'calibrated calorimeter energy [GeV]')
    h.GetXaxis().SetTitleOffset(1.3)
    h.GetYaxis().SetTitleOffset(1.3)
    graph(page, [0.3, 700.], [0.3, 700.], 1, ROOT.kGray + 1, 0, 'L')
    comp = [(r[3], r[5]) for r in rows if r[6] + r[7] <= 0.5 and not r[8]]
    drop = [(r[3], r[5]) for r in rows if r[6] + r[7] <= 0.5 and r[8]]
    exc = [(r[3], r[5] + r[6] + r[7]) for r in rows if r[6] + r[7] > 0.5]
    exc_ch = [(r[3], r[5]) for r in rows if r[6] + r[7] > 0.5]
    for (x, y1), (_, y2) in zip(exc, exc_ch):
        graph(page, [x, x], [max(0.3, y2), y1], 1, ROOT.kAzure - 4, 0, 'L')
    graph(page, [x for x, y in comp], [max(0.31, y) for x, y in comp], 20, ROOT.kBlack, 0.9)
    graph(page, [x for x, y in drop], [max(0.31, y) for x, y in drop], 23, ROOT.kOrange + 7, 1.2)
    graph(page, [x for x, y in exc], [y for x, y in exc], 21, ROOT.kAzure + 1, 1.0)
    graph(page, [x for x, y in exc_ch], [max(0.31, y) for x, y in exc_ch], 24, ROOT.kAzure + 1, 0.9)
    for b, n, nch, sp, hraw, cch, eg, eh, dropped in rows:
        if b in (148, 4242):
            page.marker(sp, cch + eg + eh, 30, ROOT.kRed + 1, 2.6)
            page.note(sp * 1.12, (cch + eg + eh) * 0.8, 'block %d' % b, ROOT.kRed + 1, 0.022, 12, True)
    page.label(label)
    page.text('one point per block (%d blocks):' % len(rows), 0.023)
    page.text('black dots: the calorimeter energy given to', 0.022)
    page.text('  the charged hadrons (%d blocks: compatible)' % len(comp), 0.022)
    page.text('orange triangles: %d blocks where tracks' % len(drop), 0.022, ROOT.kOrange + 7)
    page.text('  were dropped (the momenta of those kept)', 0.022, ROOT.kOrange + 7)
    page.text('blue: %d blocks with a neutral excess: open' % len(exc), 0.022, ROOT.kAzure + 1)
    page.text('  circle the share of the charged hadrons,', 0.022, ROOT.kAzure + 1)
    page.text('  square that plus the photons and neutral', 0.022, ROOT.kAzure + 1)
    page.text('  hadrons made from the excess', 0.022, ROOT.kAzure + 1)
    page.text('grey line: calorimeter = tracks', 0.022, ROOT.kGray + 2)
    page.text('red stars: the two blocks of the b jet', 0.022, ROOT.kRed + 1)
    page.skip()
    page.text('below the line: the calorimeter saw less than', 0.022)
    page.text('  the tracks: within the resolution the charged', 0.022)
    page.text('  hadrons keep their momenta; beyond it, the', 0.022)
    page.text('  worst-measured tracks are dropped', 0.022)
    page.print('balance')
    page.pad.SetBottomMargin(0.10)
    page.pad.SetLeftMargin(0.10)


def page_calib(page, F, calib, label):
    page.begin()
    page.pad.SetLogx(True)
    h = page.frame('the hadron calibration (PFCalibration, 2025 global tag)', 0.5, 300., 0.6, 2.0, 'raw energy [GeV]',
                   'calibrated / raw')
    h.GetXaxis().SetTitleOffset(1.2)
    xs = [10 ** (math.log10(0.5) + k * (math.log10(300.) - math.log10(0.5)) / 200.) for k in range(201)]
    curves = [('HCAL alone, |#eta| = 0.5', 0., 0.5, ROOT.kBlack, 1), ('HCAL alone, |#eta| = 2.0', 0., 2.0, ROOT.kAzure + 1, 1),
              ('ECAL = HCAL, |#eta| = 0.5', 1., 0.5, ROOT.kGreen + 2, 2), ('ECAL = HCAL, |#eta| = 2.0', 1., 2.0,
                                                                            ROOT.kOrange + 7, 2)]
    for name, frac, eta, col, st in curves:
        ys = []
        for x in xs:
            e, h, _ = energy_em_had(F, -1., frac * x / 2., x - frac * x / 2., eta)
            ys.append((e + h) / x)
        g = graph(page, xs, ys, 1, col, 0, 'L')
        g.SetLineStyle(st)
    graph(page, [0.5, 300.], [1., 1.], 1, ROOT.kGray + 1, 0, 'L')
    h0 = [r for r in calib if r[0] == 'h0']
    graph(page, [r[3] for r in h0], [r[5] / r[3] for r in h0], 33, ROOT.kRed + 1, 1.6)
    for name, t, e, h, eta in (('block 148', 52.56, 3.39, 36.77, -1.5923), ('block 4242', 28.37, 0., 29.11, -1.5234)):
        ec, hc, _ = energy_em_had(F, t, e, h, eta)
        page.marker(h, hc / h, 29, ROOT.kBlack, 2.4)
        page.note(h * 1.08, hc / h + (0.07 if '148' in name else -0.07), name, ROOT.kBlack, 0.022, 12, True)
    page.label(label)
    page.text('the calibrated energy over the raw one, for a', 0.022)
    page.text('hadron alone (t = its raw energy), from the', 0.022)
    page.text('payload PFCalibration_Run3_2024_offline_v1:', 0.022)
    for name, frac, eta, col, st in curves:
        page.text('  %s%s' % (name, ' (dashed)' if st == 2 else ''), 0.022, col)
    page.text('red diamonds: the %d neutral hadrons of the' % len(h0), 0.022, ROOT.kRed + 1)
    page.text('  event from an HCAL cluster without a track', 0.022, ROOT.kRed + 1)
    page.text('  (y: HCAL only; the one at 1.9 GeV has HO energy)', 0.022, ROOT.kRed + 1)
    page.text('black stars: the HCAL part of the two blocks', 0.022)
    page.text('  of the b jet, calibrated with t = the sum of', 0.022)
    page.text('  their track momenta', 0.022)
    page.skip()
    page.text('below 2.04 GeV (barrel) and 2.23 GeV (endcap):', 0.022)
    page.text('  unchanged (c < -0.25: the protection of the', 0.022)
    page.text('  code); just above, the offset of 2.5 GeV and a', 0.022)
    page.text('  negative #eta correction make a spike', 0.022)
    page.print('calib')


def page_hf(page, pf, jets, label):
    jbb = jets['bbar']
    box = (jbb.eta() - 0.75, jbb.eta() + 0.75, jbb.phi() - 0.75, jbb.phi() + 0.75)
    page.begin()
    page.frame('the #bar{b} jet in the HF: one candidate per tower', *box)
    clipped_circle(page, jbb.eta(), jbb.phi(), CONE, box, rd.GEN_COLOR, 2)
    page.marker(jbb.eta(), jbb.phi(), 34, rd.GEN_COLOR, 1.8)
    inc = []
    for p in pf:
        k = NAMES[p.particleId()]
        if k not in ('h_HF', 'egamma_HF') or not (box[0] < p.eta() < box[1] and box[2] < p.phi() < box[3]):
            continue
        page.marker(p.eta(), p.phi(), STYLE[k], COLOR[k], msize(p.energy(), 0.6, 3.8, 1000.))
        if dr(p.eta(), p.phi(), jbb.eta(), jbb.phi()) < CONE:
            inc.append(p)
            if p.energy() > 40:
                page.note(p.eta() + 0.03, p.phi() - 0.035, '%.0f' % p.energy(), COLOR[k], 0.022, 12, True)
    page.label(label)
    page.text('the #bar{b} jet (generator %.1f GeV), R = 0.4' % jbb.pt(), 0.022, rd.GEN_COLOR)
    page.text('red open squares: h_HF (HF_EM + HF_HAD', 0.022, COLOR['h_HF'])
    page.text('  of a tower, or HF_HAD alone)', 0.022, COLOR['h_HF'])
    page.text('orange: egamma_HF (HF_EM alone)', 0.022, COLOR['egamma_HF'])
    page.text('size ~ log(1 + E); E [GeV] above 40 in the cone', 0.022)
    page.skip()
    page.text('in the cone: %d candidates, pT %.1f GeV' % (len(inc), sum(p.pt() for p in inc)), 0.022)
    page.text('  the energy of the HF clusters, uncalibrated', 0.022)
    page.text('  (calibHF_use = False); pileup included', 0.022)
    page.print('hf')


def page_etaphi(page, pf, label):
    page.begin()
    edges = [-5.191 + k * 0.2 for k in range(53)]
    groups = [('HF', ('h_HF', 'egamma_HF'), ROOT.kRed - 7), ('neutral hadrons', ('h0',), ROOT.kAzure + 1),
              ('photons', ('gamma',), ROOT.kGreen + 2), ('charged (h, e, #mu)', ('h', 'e', 'mu'), ROOT.kGray + 2)]
    stack = page.k(ROOT.THStack('st', 'the p_{T} of the candidates against #eta, by kind;#eta;#sum p_{T} [GeV]'))
    totals = {}
    for name, kinds, col in groups:
        h = page.k(ROOT.TH1F('h_' + name.split()[0], '', len(edges) - 1, array.array('d', edges)))
        h.SetDirectory(0)
        for p in pf:
            if NAMES[p.particleId()] in kinds:
                h.Fill(p.eta(), p.pt())
        h.SetFillColor(col)
        h.SetLineColor(col)
        stack.Add(h)
        totals[name] = h.Integral()
    page.pad.SetLogy(False)
    page.pad.SetLeftMargin(0.12)
    stack.Draw('HIST')
    stack.GetYaxis().SetTitleOffset(1.2)
    page.label(label)
    page.text('the scalar sum of p_{T} of the candidates,', 0.022)
    page.text('stacked by kind, in bins of 0.2 in #eta:', 0.022)
    for name, kinds, col in reversed(groups):
        page.text('  %-22s %7.1f GeV' % (name, totals[name]), 0.022, col, 82)
    page.skip()
    page.text('|#eta| < 2.5: mostly charged hadrons, from', 0.022)
    page.text('  the tracks; 2.5-3.0: neutral hadrons (no', 0.022)
    page.text('  tracks there); beyond 3: the HF, signal and', 0.022)
    page.text('  pileup together (the #bar{b} jet at #eta = -3.7)', 0.022)
    page.print('etaphi')
    page.pad.SetLeftMargin(0.10)
    return totals


def main():
    reco, calibxml, balance, calibtxt, pdf, label = sys.argv[1:7]
    ev = Event(reco)
    pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
    jets = signal_jets(ev)
    F = load_calib(calibxml)
    rows = [tuple([int(v) for v in l.split()[:3]] + [float(v) for v in l.split()[3:8]] + [int(l.split()[8])])
            for l in open(balance) if not l.startswith('#')]
    calib = [tuple([l.split()[0]] + [float(v) for v in l.split()[1:]]) for l in open(calibtxt) if not l.startswith('#')]
    page = rd.Page(pdf)
    page_types(page, pf, jets, label)
    page_bjet(page, ev, pf, jets, label)
    page_balance(page, rows, label)
    page_calib(page, F, calib, label)
    page_hf(page, pf, jets, label)
    totals = page_etaphi(page, pf, label)
    print('etaphi page: %s' % ', '.join('%s %.1f' % kv for kv in totals.items()))
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
