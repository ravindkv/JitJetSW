"""recoDisplay.py: the pages of the reconstruction chapters (15_CaloHit .. 19_PFCluster), drawn by their FWLite scripts.

The page is the one of the C++ analyzers of chapters 12-14 (plugins/L1TDisplay.h, Page): a 1400 x 900 canvas, a
drawing pad on the left two thirds, a text panel on the right with a large text, so that a page can be shown whole or
cropped to its drawing pad in the book (\\includegraphics[trim=0 0 475 0,clip]). The pages of a script go into one
PDF; when it is closed, every page is also rendered as <stem>_<page>_run1_event1.png by pdftoppm from the PDF, as
plugins/PdfPng.h does (long side 1400 pixels, without the resolution chunk, so that the trims of the book hold).

    page = Page('out/calo_15_CaloHit.pdf')
    page.begin(); frame = page.frame(...); ...; page.text('...'); page.print('etaphi')
    page.close()
"""
import math
import os
import shutil
import struct
import subprocess

import ROOT

ROOT.gROOT.SetBatch(True)
ROOT.gStyle.SetOptStat(0)
ROOT.gStyle.SetPaperSize(29., 20.)
ROOT.gStyle.SetNumberContours(64)
ROOT.gStyle.SetTitleFontSize(0.04)
ROOT.gStyle.SetPalette(ROOT.kBird)

GEN_COLOR = ROOT.kMagenta + 1
TEXT_SCALE = 1.75

# the eta edges of the calorimeter towers (one side; plugins/L1TDisplay.h): ieta 1..28 and 30..41 of the trigger
# grid, the HCAL tower 28 holding 28 + 29
TOWER_EDGES = [0., 0.087, 0.174, 0.261, 0.348, 0.435, 0.522, 0.609, 0.696, 0.783, 0.870, 0.957, 1.044, 1.131, 1.218,
               1.305, 1.392, 1.479, 1.566, 1.653, 1.740, 1.830, 1.930, 2.043, 2.172, 2.322, 2.500, 2.650, 3.000, 3.139,
               3.314, 3.489, 3.664, 3.839, 4.013, 4.191, 4.363, 4.538, 4.716, 4.889, 5.191]


# the eta edges of the HF rings ieta 29..41 (the HCAL geometry; the trigger grid above merges 29 into its tower 30)
HF_EDGES = [2.853, 2.964, 3.139, 3.314, 3.489, 3.664, 3.839, 4.013, 4.191, 4.363, 4.538, 4.716, 4.889, 5.191]


def wrap(phi):
    while phi > math.pi:
        phi -= 2 * math.pi
    while phi <= -math.pi:
        phi += 2 * math.pi
    return phi


def _drop_png_resolution(png):
    """Remove the pHYs chunk of a PNG (as plugins/PdfPng.h): pdfTeX then takes the PNG at 72 dpi."""
    with open(png, 'rb') as f:
        d = f.read()
    out, i, dropped = d[:8], 8, False
    while i + 12 <= len(d):
        n = struct.unpack('>I', d[i:i + 4])[0]
        if d[i + 4:i + 8] == b'pHYs':
            dropped = True
        else:
            out += d[i:i + 12 + n]
        i += 12 + n
    if dropped:
        with open(png, 'wb') as f:
            f.write(out)


class Page:
    def __init__(self, pdf, png=True, run=1, event=1):
        self.pdf = pdf
        self.png = png and shutil.which('pdftoppm') is not None
        self.suffix = '_run%d_event%d' % (run, event)
        self.canvas = ROOT.TCanvas('canvas_' + os.path.basename(pdf), '', 1400, 900)
        self.pad = ROOT.TPad('pad', '', 0., 0., 0.66, 1.)
        self.side = ROOT.TPad('side', '', 0.66, 0., 1., 1.)
        self.pad.SetLeftMargin(0.10)
        self.pad.SetRightMargin(0.14)
        self.pad.SetTopMargin(0.07)
        self.canvas.cd()
        self.pad.Draw()
        self.side.Draw()
        self.keep = []
        self.pages = []
        self.y = 0.965
        self.canvas.Print(self.pdf + '[')

    # ------------------------------------------------------------------------------------------- a page
    def begin(self, logz=False, logy=False):
        self.pad.Clear()
        self.side.Clear()
        self.keep = []
        self.pad.SetLogz(logz)
        self.pad.SetLogy(logy)
        self.pad.SetLogx(False)
        self.pad.SetGridx(False)
        self.pad.SetGridy(False)
        self.pad.cd()
        self.y = 0.965

    def k(self, obj):
        self.keep.append(obj)
        return obj

    def text(self, s, size=0.024, color=ROOT.kBlack, font=42):
        self.side.cd()
        t = self.k(ROOT.TLatex(0.02, self.y, s))
        t.SetNDC()
        t.SetTextSize(size * TEXT_SCALE)
        t.SetTextColor(color)
        t.SetTextFont(font)
        t.Draw()
        self.y -= size * 1.3
        self.pad.cd()

    def skip(self, dy=0.01):
        self.y -= dy

    def label(self, s):
        for line in s.split('|'):
            self.text(line, 0.026)
        self.skip()

    def frame(self, title, x1, x2, y1, y2, xtitle='#eta', ytitle='#phi'):
        h = self.k(ROOT.TH2F('frame%d' % len(self.keep), title, 10, x1, x2, 10, y1, y2))
        h.SetDirectory(0)
        h.SetStats(False)
        h.GetXaxis().SetTitle(xtitle)
        h.GetYaxis().SetTitle(ytitle)
        h.GetYaxis().SetTitleOffset(1.0)
        h.Draw('AXIS')
        return h

    def circle(self, x, y, r, color, width=2, style=1):
        e = self.k(ROOT.TEllipse(x, y, r, r))
        e.SetFillStyle(0)
        e.SetLineColor(color)
        e.SetLineWidth(width)
        e.SetLineStyle(style)
        e.Draw()

    def box(self, x1, y1, x2, y2, color, width=1, style=1, fill=None):
        b = self.k(ROOT.TBox(x1, y1, x2, y2))
        if fill is None:
            b.SetFillStyle(0)
        else:
            b.SetFillColor(fill)
            b.SetFillStyle(1001)
        b.SetLineColor(color)
        b.SetLineWidth(width)
        b.SetLineStyle(style)
        b.Draw('l' if fill is None else '')
        return b

    def line(self, x1, y1, x2, y2, color, width=1, style=1):
        l = self.k(ROOT.TLine(x1, y1, x2, y2))
        l.SetLineColor(color)
        l.SetLineWidth(width)
        l.SetLineStyle(style)
        l.Draw()

    def marker(self, x, y, style, color, size):
        m = self.k(ROOT.TMarker(x, y, style))
        m.SetMarkerColor(color)
        m.SetMarkerSize(size)
        m.Draw()

    def note(self, x, y, s, color=ROOT.kBlack, size=0.022, align=12, white=False):
        """Text at (x, y) in the coordinates of the drawing; white=True puts it on a white box (over a busy map)."""
        if white:
            p = self.k(ROOT.TPaveText(0, 0, 1, 1, 'NDC'))  # replaced below by the box of the text in pad coordinates
            t = ROOT.TLatex(x, y, s)
            t.SetTextSize(size)
            t.SetTextFont(42)
            t.SetTextAlign(align)
            self.pad.Update()
            w = t.GetXsize()
            hgt = t.GetYsize()
            x1 = x - (w if align // 10 == 3 else w / 2 if align // 10 == 2 else 0)
            y1 = y - hgt / 2
            p = self.k(ROOT.TPave(x1 - 0.01 * w, y1 - 0.15 * hgt, x1 + 1.02 * w, y1 + 1.15 * hgt, 0, 'br'))
            p.SetFillColor(ROOT.kWhite)
            p.SetLineColor(ROOT.kWhite)
            p.Draw()
        t = self.k(ROOT.TLatex(x, y, s))
        t.SetTextSize(size)
        t.SetTextColor(color)
        t.SetTextFont(42)
        t.SetTextAlign(align)
        t.Draw()

    def eta_lines(self, etas=(1.479, 3.0), color=ROOT.kGray + 1, style=3, y1=-math.pi, y2=math.pi):
        for e in etas:
            self.line(e, y1, e, y2, color, 1, style)
            self.line(-e, y1, -e, y2, color, 1, style)

    def detector_lines(self):
        """The barrel-endcap and endcap-HF boundaries (grey) and the end of the tracker (blue)."""
        self.eta_lines((1.479, 3.0), ROOT.kGray + 1, 3)
        self.eta_lines((2.5,), ROOT.kAzure - 4, 2)

    def gen_jets(self, jets, labels=None, r=0.4):
        """Circles of radius r around generator jets; labels: {index: text} written next to them."""
        for i, j in enumerate(jets):
            self.circle(j.eta(), j.phi(), r, GEN_COLOR, 2, 1)
            if labels and i in labels:
                self.note(j.eta() + r + 0.05, j.phi() + r, labels[i], GEN_COLOR, 0.026)

    def tower_map(self, title):
        """An empty eta-phi histogram on the tower grid of the calorimeters (82 x 72 cells of 5 degrees)."""
        edges = [-e for e in reversed(TOWER_EDGES[1:])] + TOWER_EDGES
        import array
        h = self.k(ROOT.TH2F('towers%d' % len(self.keep), title, len(edges) - 1, array.array('d', edges), 72,
                             -math.pi, math.pi))
        h.SetDirectory(0)
        h.SetStats(False)
        h.GetXaxis().SetTitle('#eta')
        h.GetYaxis().SetTitle('#phi')
        h.GetYaxis().SetTitleOffset(0.8)
        return h

    def print(self, name):
        self.canvas.cd()
        self.canvas.Update()
        self.canvas.Print(self.pdf)
        self.pages.append(name)

    def close(self):
        self.canvas.Print(self.pdf + ']')
        pngs = []
        if self.png:
            stem = self.pdf[:-4] if self.pdf.endswith('.pdf') else self.pdf
            for n, name in enumerate(self.pages, 1):
                out = '%s_%s%s' % (stem, name, self.suffix)
                subprocess.run(['pdftoppm', '-cropbox', '-singlefile', '-png', '-f', str(n), '-l', str(n), '-scale-to',
                                '1400', self.pdf, out], stderr=subprocess.DEVNULL, check=False)
                if os.path.exists(out + '.png'):
                    _drop_png_resolution(out + '.png')
                    pngs.append(out + '.png')
        return pngs
