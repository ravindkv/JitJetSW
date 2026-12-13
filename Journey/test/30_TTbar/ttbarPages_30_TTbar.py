#!/usr/bin/env python3
"""ttbarPages_30_TTbar.py: the figure of chapter 30_TTbar, the masses of the all-hadronic ttbar event at every stop.

    python3 ttbarPages_30_TTbar.py <ledger_30_TTbar.txt> <pdf> "<label>"

One page, three panels on a common axis of the 29 stops: the b and bbar jets, the W+ and W- (their two jets), the t and
tbar (the b jet and the jets of the W). One marker per particle and stop; a particle with a quark without a jet at a
stop gets an open marker on the floor of its panel; the dashed lines are the masses of the generator (Pythia 8 of the book: m_b 4.8, m_W 80.385, m_t 172.5
GeV). The grey bands mark the stops whose jets are made of something else than particles: the calorimeter cells
(10, 11, 13, 15) and the Level-1 jets (12).
"""
import math
import sys

import ROOT

ROOT.gROOT.SetBatch(True)
ROOT.gErrorIgnoreLevel = ROOT.kWarning
ROOT.gStyle.SetOptStat(0)
ROOT.gStyle.SetOptTitle(0)

PANELS = [
    (('b', 'bbar'), 'm(b jet) [GeV]', 4.8, 'm_{b} = 4.8', ('b', '#bar{b}')),
    (('W+', 'W-'), 'm(W) [GeV]', 80.385, 'm_{W} = 80.4', ('W^{+}', 'W^{-}')),
    (('t', 'tbar'), 'm(t) [GeV]', 172.5, 'm_{t} = 172.5', ('t', '#bar{t}')),
]
COL = (ROOT.kRed + 1, ROOT.kAzure + 2)
MARK = (20, 21)
CELLS = ('10_SIM', '11_DIGI', '12_L1T', '13_FED', '15_CaloHit')


def read(path):
    rows = []
    for line in open(path):
        if line.startswith('## stop '):
            v = line.split()
            d = dict(kv.split('=') for kv in v[3:])
            rows.append((v[2], {k: float(x) for k, x in d.items()}))
    return rows


def main():
    ledger, pdf, label = sys.argv[1:4]
    rows = read(ledger)
    n = len(rows)
    c = ROOT.TCanvas('c', '', 1400, 1500)
    keep = []
    tops = (0.97, 0.665, 0.36)
    bots = (0.665, 0.36, 0.0)
    for ip, (names, ytitle, ref, reftext, legnames) in enumerate(PANELS):
        c.cd()
        pad = ROOT.TPad('p%d' % ip, '', 0, bots[ip], 1, tops[ip])
        pad.SetLeftMargin(0.08)
        pad.SetRightMargin(0.02)
        pad.SetTopMargin(0.04 if ip else 0.08)
        pad.SetBottomMargin(0.30 if ip == 2 else 0.02)
        pad.SetGridx(True)
        pad.Draw()
        pad.cd()
        keep.append(pad)
        vals = [r[1][k] for r in rows for k in names if not math.isnan(r[1][k])]
        lo, hi = min(vals + [ref]), max(vals + [ref])
        span = max(hi - lo, 0.1 * ref, 2.)
        y1, y2 = max(0., lo - 0.15 * span), hi + 0.25 * span
        h = ROOT.TH1F('h%d' % ip, '', n, 0, n)
        for i, (stop, _) in enumerate(rows):
            h.GetXaxis().SetBinLabel(i + 1, stop.replace('_', ' '))
        h.SetMinimum(y1)
        h.SetMaximum(y2)
        h.GetYaxis().SetTitle(ytitle)
        h.GetYaxis().SetTitleSize(0.075 if ip < 2 else 0.052)
        h.GetYaxis().SetTitleOffset(0.5 if ip < 2 else 0.72)
        h.GetYaxis().SetLabelSize(0.065 if ip < 2 else 0.045)
        h.GetXaxis().SetLabelSize(0 if ip < 2 else 0.058)
        h.GetXaxis().LabelsOption('v')
        h.Draw('AXIS')
        keep.append(h)
        for i, (stop, _) in enumerate(rows):
            if stop in CELLS:
                b = ROOT.TBox(i, y1, i + 1, y2)
                b.SetFillColorAlpha(ROOT.kGray, 0.35)
                b.Draw()
                keep.append(b)
        ln = ROOT.TLine(0, ref, n, ref)
        ln.SetLineStyle(2)
        ln.SetLineColor(ROOT.kGray + 2)
        ln.SetLineWidth(2)
        ln.Draw()
        keep.append(ln)
        leg = ROOT.TLegend(0.10, 0.80 if ip else 0.74, 0.80, 0.93 if ip else 0.89)
        leg.SetNColumns(4)
        leg.SetBorderSize(0)
        leg.SetFillStyle(0)
        leg.SetTextSize(0.07 if ip < 2 else 0.05)
        nojet = False
        for k, name in enumerate(names):
            g = ROOT.TGraph()
            gm = ROOT.TGraph()   # no jet for a quark of this particle: an open marker on the floor of the panel
            for i, (stop, m) in enumerate(rows):
                x = i + 0.5 + (k - 0.5) * 0.25
                if not math.isnan(m[name]):
                    g.SetPoint(g.GetN(), x, m[name])
                else:
                    gm.SetPoint(gm.GetN(), x, y1 + 0.04 * (y2 - y1))
            if gm.GetN():
                nojet = True
                gm.SetMarkerStyle(MARK[k] + 4)
                gm.SetMarkerColor(COL[k])
                gm.SetMarkerSize(2.0)
                gm.Draw('P')
                keep.append(gm)
            g.SetMarkerStyle(MARK[k])
            g.SetMarkerColor(COL[k])
            g.SetLineColor(COL[k])
            g.SetMarkerSize(1.6)
            g.Draw('P')
            keep.append(g)
            leg.AddEntry(g, legnames[k], 'p')
        leg.AddEntry(ln, reftext, 'l')
        if nojet:   # a marker of the legend only: open, grey
            gl = ROOT.TGraph()
            gl.SetMarkerStyle(24)
            gl.SetMarkerColor(ROOT.kGray + 2)
            gl.SetMarkerSize(1.6)
            keep.append(gl)
            leg.AddEntry(gl, 'no jet (open, at the floor)', 'p')
        leg.Draw()
        keep.append(leg)
        h.Draw('AXIS SAME')
    c.cd()
    t = ROOT.TLatex()
    t.SetNDC()
    t.SetTextSize(0.016)
    t.SetTextFont(42)
    t.DrawLatex(0.08, 0.982, label.replace('|', ',  '))
    c.Print(pdf)
    print('  page: %s (%d stops)' % (pdf, n))


if __name__ == '__main__':
    main()
