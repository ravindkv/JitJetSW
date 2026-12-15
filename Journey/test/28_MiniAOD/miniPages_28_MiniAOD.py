#!/usr/bin/env python3
"""miniPages_28_MiniAOD.py: the pages of chapter 28 (MiniAOD).

    python3 miniPages_28_MiniAOD.py <vectors_28_MiniAOD.txt> <pdf> "<label>" > minipages_28_MiniAOD.log

Pages (mini_28_MiniAOD.pdf; each also as mini_28_MiniAOD_<page>_run1_event1.png):
  content  Step 1: the size of the event by kind of object, standard RECOSIM against MINIAODSIM (kB per event)
  packed   Step 2: the rounding of the packed candidates: (packed - PF)/PF of pT against pT, charged and neutral
  slim     Step 3: the jets before and after the selection of the slimmed jets: CHS (pt > 15) and PUPPI (pt > 10)
  event    the ledger display: the packed candidates around our b jet in eta-phi, by PUPPI weight, with track details
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

ROOT.gErrorIgnoreLevel = ROOT.kWarning
KINDS = ('PF candidates', 'jets', 'MET', 'tracks and hits', 'e/gamma', 'calorimeter', 'muons', 'taus', 'vertices',
         'generator and simulation', 'trigger', 'other')


def read(path):
    D = dict(S={'RECO': {}, 'MINI': {}}, P=[], J=[], D=[], Q=[], B=None)
    for line in open(path):
        v = line.split()
        if not v:
            continue
        if v[0] == 'S':
            k = v[2].replace('~', ' ')
            D['S'][v[1]][k] = D['S'][v[1]].get(k, 0) + int(v[3])
        elif v[0] == 'P':
            D['P'].append(dict(pdg=int(v[1]), pt=float(v[2]), rel=float(v[3]), deta=float(v[4]), dphi=float(v[5]),
                               eta=float(v[6]), ch=int(v[7])))
        elif v[0] == 'J':
            D['J'].append(dict(coll=v[1], pt=float(v[2]), eta=float(v[3]), kept=int(v[4])))
        elif v[0] in ('D', 'Q'):
            D[v[0]].append(dict(pdg=int(v[1]), pt=float(v[2]), eta=float(v[3]), phi=float(v[4]), w=float(v[5]),
                                trk=int(v[6])))
        elif v[0] == 'B':
            D['B'] = [float(a) for a in v[1:4]]
    return D


def page_content(page, D, label):
    page.begin()
    page.pad.SetLogx(True)
    n = len(KINDS)
    page.frame('Step 1: the event by kind of object (standard content)', 3, 3000, -0.5, n - 0.5,
               'compressed size [kB per event]', '')
    h = page.keep[-1]
    h.GetYaxis().SetLabelSize(0)
    h.GetYaxis().SetTickLength(0)
    for i, k in enumerate(KINDS):
        y = n - 1 - i
        a, b = D['S']['RECO'].get(k, 0) / 1e3, D['S']['MINI'].get(k, 0) / 1e3
        if a > 0:
            page.box(3, y + 0.04, a, y + 0.36, ROOT.kGray + 2, 1, 1, ROOT.kGray + 1)
            page.note(a * 1.08, y + 0.2, '%.0f' % a, ROOT.kGray + 2, 0.02, 12)
        if b > 0:
            page.box(3, y - 0.36, b, y - 0.04, ROOT.kAzure + 2, 1, 1, ROOT.kAzure + 1)
            page.note(b * 1.08, y - 0.2, '%.0f' % b, ROOT.kAzure + 2, 0.02, 12)
        page.note(3.3, y + 0.5 - 0.06, k, ROOT.kBlack, 0.022, 13)
    tr = sum(D['S']['RECO'].values()) / 1e3
    tm = sum(D['S']['MINI'].values()) / 1e3
    page.label(label)
    page.text('the compressed size of each kind of object,', 0.024)
    page.text('summed over the products of the standard content:', 0.024)
    page.text('#color[%d]{RECOSIM (grey)}: %.0f kB per event' % (ROOT.kGray + 2, tr), 0.024)
    page.text('#color[%d]{MINIAODSIM (blue)}: %.0f kB per event (%.0f %%)' % (ROOT.kAzure + 2, tm, 100 * tm / tr), 0.024)
    page.skip()
    page.text('a file of one event: every product pays a fixed', 0.022)
    page.text('cost (an empty one about 2.3 kB), shared by all', 0.022)
    page.text('events in a real file', 0.022)
    page.print('content')


def page_packed(page, D, label):
    page.begin(logy=True)
    page.pad.SetLogx(True)
    h = page.frame('Step 2: the rounding of p_{T} in the packed candidates', 0.1, 300, 1e-7, 2e-3, 'p_{T} [GeV]',
                   '|#Deltap_{T}| / p_{T}')
    h.GetYaxis().SetTitleOffset(1.25)
    for p in D['P']:
        r = max(abs(p['rel']), 1.2e-7)
        page.marker(p['pt'], r, 20 if p['ch'] else 21, ROOT.kAzure + 1 if p['ch'] else ROOT.kOrange + 7, 0.45)
    page.line(0.1, 2 ** -11, 300, 2 ** -11, ROOT.kRed + 1, 2, 2)
    page.note(0.12, 2 ** -11 * 1.4, '2^{#minus11}: half a step of a 10-bit mantissa', ROOT.kRed + 1, 0.024, 11)
    rel = sorted(abs(p['rel']) for p in D['P'])
    page.label(label)
    page.text('every packed candidate against its PF candidate:', 0.024)
    page.text('the relative change of p_{T} (#color[%d]{charged},' % (ROOT.kAzure + 1), 0.024)
    page.text('#color[%d]{neutral}); exact copies drawn at 1.2#times10^{#minus7}' % (ROOT.kOrange + 7), 0.024)
    page.skip()
    page.text('p_{T}: 16-bit float, largest %.1e, median %.1e' % (rel[-1], rel[len(rel) // 2]), 0.022)
    de = sorted(abs(p['deta']) for p in D['P'])
    dp = sorted(abs(p['dphi']) for p in D['P'])
    page.text('#eta: 16-bit integer over #pm6, largest change %.1e' % de[-1], 0.022)
    page.text('#phi: 16-bit integer over #pm3.2, largest change %.1e' % dp[-1], 0.022)
    page.print('packed')


def page_slim(page, D, label):
    page.begin()
    page.pad.SetLogx(True)
    page.frame('Step 3: the jets kept in slimmedJets and slimmedJetsPuppi', 0.5, 300, -0.6, 1.6,
               'corrected jet p_{T} [GeV]', '')
    h = page.keep[-1]
    h.GetYaxis().SetLabelSize(0)
    h.GetYaxis().SetTickLength(0)
    for coll, y, thr, col in (('CHS', 1.0, 15., ROOT.kAzure + 1), ('PUPPI', 0.0, 10., ROOT.kRed + 1)):
        js = [j for j in D['J'] if j['coll'] == coll]
        for k, j in enumerate(sorted(js, key=lambda j: j['pt'])):
            x = max(j['pt'], 0.55)
            yy = y + 0.25 * ((k % 5) - 2) / 2.5
            page.marker(x, yy, 20 if j['kept'] else 24, col, 1.0 if j['kept'] else 0.8)
        page.line(thr, y - 0.4, thr, y + 0.4, ROOT.kBlack, 2, 2)
        page.note(thr * 1.05, y + 0.45, 'p_{T} > %.0f GeV' % thr, ROOT.kBlack, 0.024, 11)
        page.note(0.6, y + 0.45, '%s: %d jets, %d kept' % ('patJets' if coll == 'CHS' else 'patJetsPuppi', len(js),
                                                           sum(1 for j in js if j['kept'])), col, 0.026, 11)
    page.label(label)
    page.text('the jets of the PAT job before the selection', 0.024)
    page.text('(full: kept; open: dropped); corrected p_{T} at or', 0.024)
    page.text('below 0.55 GeV drawn at 0.55; the rows are spread', 0.024)
    page.text('vertically only to separate the markers', 0.024)
    page.print('slim')


def page_event(page, D, label):
    page.begin()
    e0, p0 = D['B'][1], D['B'][2]
    page.frame('the packed candidates around our b jet', e0 - 0.65, e0 + 0.65, p0 - 0.65, p0 + 0.65, '#eta', '#phi')
    page.circle(e0, p0, 0.4, ROOT.kRed + 1, 2, 2)
    dau = {(round(d['eta'], 3), round(d['phi'], 3)) for d in D['D']}
    for q in D['Q']:
        if abs(q['eta'] - e0) > 0.65 or abs(rd.wrap(q['phi'] - p0)) > 0.65:
            continue
        s = 0.6 + 0.5 * math.log10(max(q['pt'], 0.1) / 0.1)
        col = ROOT.kGray + 1 if q['w'] == 0 else ROOT.kGreen + 2 if q['w'] == 1 else ROOT.kOrange + 1
        style = 20 if q['pdg'] in (211, -211, 11, -11, 13, -13) else 21 if q['pdg'] == 22 else 22
        page.marker(q['eta'], p0 + rd.wrap(q['phi'] - p0), style, col, s)
        if q['trk']:
            page.marker(q['eta'], p0 + rd.wrap(q['phi'] - p0), 24, ROOT.kBlack, s + 0.4)
        if (round(q['eta'], 3), round(q['phi'], 3)) in dau and q['pt'] > 2:
            page.note(q['eta'] + 0.03, p0 + rd.wrap(q['phi'] - p0), '%.1f' % q['pt'], ROOT.kBlack, 0.02, 12)
    page.label(label)
    page.text('the packed candidates within #DeltaR < 0.65 of our', 0.024)
    page.text('b jet (red dashed: the jet, R = 0.4); size: p_{T}', 0.024)
    page.text('colour: PUPPI weight #color[%d]{0}, #color[%d]{1}, #color[%d]{between}' % (ROOT.kGray + 1, ROOT.kGreen + 2,
                                                                                    ROOT.kOrange + 1), 0.024)
    page.text('circle: charged; square: photon; triangle: neutral', 0.024)
    page.text('hadron; black ring: track details stored', 0.024)
    page.text('numbers: p_{T} of the daughters of the jet > 2 GeV', 0.024)
    page.skip()
    page.text('the jet: %d daughters; PUPPI weight 1: %d, between: %d' % (
        len(D['D']), sum(1 for d in D['D'] if d['w'] == 1), sum(1 for d in D['D'] if 0 < d['w'] < 1)), 0.024)
    page.print('event')


def main():
    D = read(sys.argv[1])
    label = sys.argv[3]
    page = rd.Page(sys.argv[2])
    page_content(page, D, label)
    page_packed(page, D, label)
    page_slim(page, D, label)
    page_event(page, D, label)
    page.close()
    print('  pages: %s' % ', '.join(page.pages))


if __name__ == '__main__':
    main()
