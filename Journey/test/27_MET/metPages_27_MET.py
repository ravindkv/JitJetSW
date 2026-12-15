#!/usr/bin/env python3
"""metPages_27_MET.py: the pages of chapter 27 (MET).

    python3 metPages_27_MET.py <vectors_27_MET.txt> <pdf> "<label>" > metpages_27_MET.log

Pages (met_27_MET.pdf; each also as met_27_MET_<page>_run1_event1.png), all in the transverse plane (px, py in GeV)
but the filters page:
  raw      Step 1: the raw PF MET as a chain of groups of candidates (minus their vector sum), against genMetTrue
  puppi    Step 2: the same chain with the weights of puppiNoLep; the raw PF MET and DeepMET for comparison
  type1    Step 3: from the raw MET to the Type-1 MET, jet by jet, for PF (CHS jets) and PUPPI
  filters  Step 4: every ECAL rec-hit kept in RECO: laser correction against energy, with the window of the laser
           filter; the 27 MET flags of the PAT job
  event    the ledger display: the PUPPI jets above 10 GeV as vectors, and every MET against the true one
"""
import math
import os
import shlex
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

ROOT.gErrorIgnoreLevel = ROOT.kWarning
GROUP_COLORS = {'charged, from PV': ROOT.kAzure + 1, 'charged, pileup': ROOT.kGray + 1, 'photons': ROOT.kOrange + 1,
                'neutral hadrons': ROOT.kGreen + 2, 'HF': ROOT.kViolet + 1}
C_GEN, C_PF, C_PUPPI, C_DEEP = rd.GEN_COLOR, ROOT.kBlue + 1, ROOT.kRed + 1, ROOT.kTeal + 2


def read(path):
    D = dict(M={}, N=[], G={'pf': [], 'puppi': []}, J={'CHS': [], 'PUPPI': []}, F=[], L=[], C=[], K=[])
    for line in open(path):
        v = shlex.split(line)
        if not v:
            continue
        if v[0] == 'M':
            D['M'][v[1]] = (float(v[2]), float(v[3]))
        elif v[0] == 'N':
            D['N'].append([float(a) for a in v[1:4]])
        elif v[0] == 'G':
            D['G'][v[1]].append(dict(name=v[2], px=float(v[3]), py=float(v[4]), n=int(v[5]), s=float(v[6])))
        elif v[0] == 'J':
            D['J'][v[1]].append(dict(i=int(v[2]), raw=float(v[3]), pt=float(v[4]), eta=float(v[5]), phi=float(v[6]),
                                     dx=float(v[7]), dy=float(v[8]), gen=float(v[9])))
        elif v[0] == 'F':
            D['F'].append((v[1], int(v[2])))
        elif v[0] == 'L':
            D['L'].append(dict(det=v[1], laser=float(v[2]), e=float(v[3]), flagged=int(v[7])))
        elif v[0] == 'C':
            D['C'].append(dict(ix=int(v[1]), iy=int(v[2]), eta=float(v[3]), phi=float(v[4]), e=float(v[5]), thr=float(v[6])))
        elif v[0] == 'K':
            D['K'].append(dict(pt=float(v[1]), eta=float(v[2]), phi=float(v[3]), hf=int(v[4])))
    return D


def arrow(page, x1, y1, x2, y2, color, width=2, style=1, size=0.012):
    if math.hypot(x2 - x1, y2 - y1) < 1e-3:
        return
    a = page.k(ROOT.TArrow(x1, y1, x2, y2, size, '|>'))
    a.SetLineColor(color)
    a.SetFillColor(color)
    a.SetLineWidth(width)
    a.SetLineStyle(style)
    a.Draw()


def pt_phi(x, y):
    return math.hypot(x, y), math.atan2(y, x)


def axes(page, title, pts, pad=8.):
    xs = [p[0] for p in pts] + [0.]
    ys = [p[1] for p in pts] + [0.]
    x1, x2, y1, y2 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    # the same scale on both axes: the pad is 0.66 x 1 of a 1400 x 900 canvas, minus its margins
    w, h = x2 - x1, y2 - y1
    aspect = (0.66 * 1400 * (1 - 0.10 - 0.14)) / (900 * (1 - 0.07 - 0.10))
    if w / h < aspect:
        c, w = 0.5 * (x1 + x2), h * aspect
        x1, x2 = c - w / 2, c + w / 2
    else:
        c, h = 0.5 * (y1 + y2), w / aspect
        y1, y2 = c - h / 2, c + h / 2
    page.frame(title, x1, x2, y1, y2, 'p_{x} [GeV]', 'p_{y} [GeV]')
    page.line(x1, 0, x2, 0, ROOT.kGray, 1, 3)
    page.line(0, y1, 0, y2, ROOT.kGray, 1, 3)
    return x1, x2, y1, y2


def chain(page, groups, color_of, width=3):
    x = y = 0.
    pts = []
    for g in groups:
        arrow(page, x, y, x + g['px'], y + g['py'], color_of(g), width)
        pts.append((x, y, x + g['px'], y + g['py'], g))
        x, y = x + g['px'], y + g['py']
    return pts


def page_raw(page, D, label, key, title, extra):
    page.begin()
    G = D['G'][key]
    xs, ys, pts = 0., 0., [(0., 0.)]
    for g in G:
        xs, ys = xs + g['px'], ys + g['py']
        pts.append((xs, ys))
    pts += [D['M'][m] for m in ('gen', 'pfraw') + extra]
    axes(page, title, pts)
    segs = chain(page, G, lambda g: GROUP_COLORS[g['name']])
    for x1, y1, x2, y2, g in segs:
        if math.hypot(g['px'], g['py']) > 3:
            up = 4 if g['name'] == 'charged, pileup' else 0
            page.note(0.5 * (x1 + x2) + 2, 0.5 * (y1 + y2) + up, g['name'], GROUP_COLORS[g['name']], 0.024, 12)
    tot = D['M']['pfraw' if key == 'pf' else 'puppiraw']
    if key == 'puppi':
        arrow(page, 0, 0, *D['M']['pfraw'], ROOT.kGray + 1, 2, 2)
        page.note(D['M']['pfraw'][0] + 1, D['M']['pfraw'][1] - 2, 'raw PF %.1f GeV' % pt_phi(*D['M']['pfraw'])[0],
                  ROOT.kGray + 1, 0.024, 13)
        for m, lab in (('RawDeepResponseTune', 'DeepMET resp.'), ('RawDeepResolutionTune', 'DeepMET resol.')):
            arrow(page, 0, 0, *D['M'][m], C_DEEP, 2, 1)
            page.note(D['M'][m][0], D['M'][m][1] - 3, lab, C_DEEP, 0.022, 23 if m.endswith('ResponseTune') else 21)
    arrow(page, 0, 0, *tot, ROOT.kBlack, 4)
    arrow(page, 0, 0, *D['M']['gen'], C_GEN, 3)
    pt, phi = pt_phi(*tot)
    if key == 'pf':
        page.note(tot[0] + 3, tot[1] - 1, 'raw PF MET %.1f GeV' % pt, ROOT.kBlack, 0.026, 13)
    else:
        page.note(tot[0] - 1, tot[1] + 3, 'raw PUPPI MET %.1f GeV' % pt, ROOT.kBlack, 0.026, 31)
    g = D['M']['gen']
    page.note(g[0] + 2, g[1] - 2, 'genMetTrue %.1f GeV' % pt_phi(*g)[0], C_GEN, 0.026, 13)
    page.label(label)
    page.text('the raw %s MET: minus the vector sum of the' % ('PF' if key == 'pf' else 'PUPPI'), 0.024)
    if key == 'pf':
        page.text('PF candidates, drawn group by group, head to', 0.024)
        page.text('tail; the sum is the black arrow', 0.024)
    else:
        page.text('PF candidates weighted by puppiWeightNoLep,', 0.024)
        page.text('drawn group by group, head to tail; the sum is', 0.024)
        page.text('the black arrow', 0.024)
    page.skip()
    for g in G:
        pt, phi = pt_phi(g['px'], g['py'])
        page.text('#color[%d]{%s}: %d, %s %.0f GeV' % (GROUP_COLORS[g['name']], g['name'], g['n'],
                                                        '#Sigma p_{T}' if key == 'pf' else '#Sigma w p_{T}', g['s']), 0.022)
        page.text('    #minus#Sigma p: %.1f GeV at #phi %.2f' % (pt, phi), 0.022)
    page.skip()
    page.text('#color[%d]{magenta: genMetTrue, the antineutrino}' % C_GEN, 0.022)
    if key == 'puppi':
        page.text('grey dashed: the raw PF MET; teal: DeepMET', 0.022)
    page.print(key if key == 'puppi' else 'raw')


def page_type1(page, D, label):
    page.begin()
    pts = [D['M'][m] for m in ('gen', 'pfraw', 'pft1', 'puppiraw', 'puppit1')]
    for coll, start in (('CHS', 'pfraw'), ('PUPPI', 'puppiraw')):
        x, y = D['M'][start]
        for j in D['J'][coll]:
            x, y = x + j['dx'], y + j['dy']
            pts.append((x, y))
    axes(page, 'Step 3: from the raw MET to Type-1, jet by jet', pts, 6.)
    arrow(page, 0, 0, *D['M']['gen'], C_GEN, 3)
    g = D['M']['gen']
    page.note(g[0] + 1.5, g[1], 'genMetTrue %.1f' % pt_phi(*g)[0], C_GEN, 0.024, 12)
    for coll, start, end, col in (('CHS', 'pfraw', 'pft1', C_PF), ('PUPPI', 'puppiraw', 'puppit1', C_PUPPI)):
        arrow(page, 0, 0, *D['M'][start], col, 2, 2)
        arrow(page, 0, 0, *D['M'][end], col, 3, 1)
        x, y = D['M'][start]
        for j in D['J'][coll]:
            nx, ny = x + j['dx'], y + j['dy']
            arrow(page, x, y, nx, ny, col, 2, 1, 0.008)
            if math.hypot(j['dx'], j['dy']) > 2.5:
                page.note(0.5 * (x + nx), 0.5 * (y + ny) + 0.8, '%d' % j['i'], col, 0.022, 21)
            x, y = nx, ny
        r = D['M'][start]
        t = D['M'][end]
        name = 'PF' if coll == 'CHS' else 'PUPPI'
        page.note(r[0] + 1, r[1] - 1.5, 'raw %s %.1f' % (name, pt_phi(*r)[0]), col, 0.024, 13)
        if coll == 'CHS':
            page.note(t[0] - 1, t[1] + 1.5, 'Type-1 %s %.1f' % (name, pt_phi(*t)[0]), col, 0.024, 31)
        else:
            page.note(t[0] + 1, t[1] + 1.2, 'Type-1 %s %.1f' % (name, pt_phi(*t)[0]), col, 0.024, 11)
    page.label(label)
    page.text('Type-1: the raw MET (dashed) plus, for every jet', 0.024)
    page.text('with corrected p_{T} > 15 GeV and EM fraction #leq 0.9,', 0.024)
    page.text('#minus(L123 #minus L1) #times raw p_{T} (small arrows,', 0.024)
    page.text('numbered as in the table); full: the Type-1 MET', 0.024)
    page.skip()
    for coll, col in (('CHS', C_PF), ('PUPPI', C_PUPPI)):
        page.text('#color[%d]{%s jets (%s)}' % (col, coll, 'L1 = L1FastJet' if coll == 'CHS' else 'no L1'), 0.022)
        for j in D['J'][coll]:
            page.text('#color[%d]{  %d: raw %.1f #rightarrow %.1f, #eta %.2f, shift %.1f; gen %s}' % (
                col, j['i'], j['raw'], j['pt'], j['eta'], math.hypot(j['dx'], j['dy']),
                '%.1f' % j['gen'] if j['gen'] > 0 else 'none'), 0.02)
        page.skip()
    page.print('type1')


def page_filters(page, D, label):
    page.begin(logy=True)
    page.pad.SetLogx(True)
    page.frame('Step 4: the ECAL rec-hits and the laser filter', 0.05, 60., 0.8, 300., 'rec-hit energy [GeV]',
               'laser correction')
    for det, col, style in (('EB', ROOT.kAzure + 1, 20), ('EE', ROOT.kRed + 1, 21)):
        for h in D['L']:
            if h['det'] == det and h['e'] > 0.05:
                page.marker(h['e'], h['laser'], style, col, 0.6)
    for x1, x2, y, col in ((10., 60., 2., ROOT.kAzure + 1), (10., 60., 20., ROOT.kRed + 1)):
        page.line(x1, y, x2, y, col, 2, 2)
    page.line(10., 0.8, 10., 300., ROOT.kBlack, 2, 2)
    page.note(11., 2.2, 'EB: fails above 2', ROOT.kAzure + 1, 0.024, 11)
    page.note(11., 22., 'EE: fails above 20', ROOT.kRed + 1, 0.024, 11)
    page.note(9.5, 200., 'E > 10 GeV', ROOT.kBlack, 0.024, 31)
    for c in D['C']:
        hit = [h for h in D['L'] if h['flagged'] and abs(h['e'] - c['e']) < 1e-3]
        if hit:
            page.marker(c['e'], hit[0]['laser'], 24, ROOT.kBlack, 2.2)
            page.note(c['e'] / 1.15, hit[0]['laser'], '#eta %.2f, %.1f GeV (PF threshold %.1f)' % (c['eta'], c['e'], c['thr']),
                      ROOT.kBlack, 0.022, 32)
    page.label(label)
    page.text('every rec-hit of reducedEcalRecHitsEB/EE above', 0.024)
    page.text('0.05 GeV (#color[%d]{EB}, #color[%d]{EE}): the laser correction of' % (ROOT.kAzure + 1, ROOT.kRed + 1),
              0.024)
    page.text('the global tag at its crystal against its energy;', 0.024)
    page.text('circled: the two that fail Flag_ecalLaserCorrFilter', 0.024)
    page.skip()
    page.text('the MET flags of the PAT job:', 0.024)
    for n, a in D['F']:
        page.text('#color[%d]{%s %s}' % (ROOT.kGreen + 2 if a else ROOT.kRed + 1, 'pass' if a else 'FAIL', n[5:]), 0.019)
    page.print('filters')


def page_event(page, D, label):
    page.begin()
    pts = [(j['pt'] * math.cos(j['phi']), j['pt'] * math.sin(j['phi'])) for j in D['K']]
    pts += list(D['M'].values())
    axes(page, 'the MET of the event: jets and every MET', pts, 12.)
    for j in D['K']:
        x, y = j['pt'] * math.cos(j['phi']), j['pt'] * math.sin(j['phi'])
        col = ROOT.kOrange + 7 if j['hf'] == 5 else ROOT.kGray + 2
        arrow(page, 0, 0, x, y, col, 2 if j['hf'] == 5 else 1)
        if j['pt'] > 15:
            page.note(x * 1.04, y * 1.04, '%.0f GeV (#eta %.1f)' % (j['pt'], j['eta']), col, 0.022,
                      12 if x >= 0 else 32)
    for m, col, style, lab in (('gen', C_GEN, 1, 'true'), ('pft1', C_PF, 1, 'PF T1'), ('pfraw', C_PF, 2, 'PF raw'),
                               ('puppit1', C_PUPPI, 1, 'PUPPI T1'), ('puppiraw', C_PUPPI, 2, 'PUPPI raw')):
        arrow(page, 0, 0, *D['M'][m], col, 3 if style == 1 else 2, style)
    page.label(label)
    page.text('the PUPPI jets above 10 GeV as vectors in p_{x}, p_{y}', 0.024)
    page.text('(#color[%d]{orange: the two b jets}; labelled above 15 GeV),' % (ROOT.kOrange + 7), 0.024)
    page.text('and the MET:', 0.024)
    page.skip()
    for m, col, lab in (('gen', C_GEN, 'genMetTrue'), ('pfraw', C_PF, 'raw PF (dashed)'), ('pft1', C_PF, 'Type-1 PF'),
                        ('puppiraw', C_PUPPI, 'raw PUPPI (dashed)'), ('puppit1', C_PUPPI, 'Type-1 PUPPI'),
                        ('RawDeepResponseTune', C_DEEP, 'DeepMET resp. (not drawn)')):
        pt, phi = pt_phi(*D['M'][m])
        page.text('#color[%d]{%s: %.1f GeV at #phi %.2f}' % (col, lab, pt, phi), 0.023)
    page.print('event')


def main():
    D = read(sys.argv[1])
    label = sys.argv[3]
    page = rd.Page(sys.argv[2])
    page_raw(page, D, label, 'pf', 'Step 1: the raw PF MET, group by group', ())
    page_raw(page, D, label, 'puppi', 'Step 2: the raw PUPPI MET, group by group',
             ('puppiraw', 'RawDeepResponseTune', 'RawDeepResolutionTune'))
    page_type1(page, D, label)
    page_filters(page, D, label)
    page_event(page, D, label)
    page.close()
    print('  pages: %s' % ', '.join(page.pages))


if __name__ == '__main__':
    main()
