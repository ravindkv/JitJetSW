#!/usr/bin/env python3
"""nanoPages_29_NanoAOD.py: the pages of chapter 29 (NanoAOD).

    python3 nanoPages_29_NanoAOD.py <vectors_29_NanoAOD.txt> <pdf> "<label>" > nanopages_29_NanoAOD.log

Pages (nano_29_NanoAOD.pdf; each also as nano_29_NanoAOD_<page>_run1_event1.png):
  tables     Step 1: the tables of the file with the most bytes in our event (rows x variables x bytes of the type)
  precision  Step 2: every float branch: the largest relative change against the full-precision file, by the
             precision (mantissa bits) of its configuration, with half a step of that mantissa
  event      the ledger display: the jets of NanoAOD (Jet, pT > 15 GeV), the PUPPI jets of MiniAOD it drops, the
             generator jets, the trigger objects, the electrons and the directions of the MET, in eta-phi
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

ROOT.gErrorIgnoreLevel = ROOT.kWarning
KCOL = {'collection': ROOT.kAzure + 1, 'one row': ROOT.kGreen + 2, 'trigger bits': ROOT.kGray + 1}


def read(path):
    D = dict(S=[], P=[], J=[], D=[], G=[], M={}, T=[], E=[])
    for line in open(path):
        v = line.split()
        if not v:
            continue
        if v[0] == 'S':
            D['S'].append(dict(tab=v[1].replace('~', ' '), kind=v[2].replace('~', ' '), nv=int(v[3]), rows=int(v[4]), bytes=int(v[5]),
                               zip=int(v[6])))
        elif v[0] == 'P':
            D['P'].append(dict(b=v[1], prec=v[2], n=int(v[3]), used=int(v[4]), usedf=int(v[5]), rel=float(v[6])))
        elif v[0] in ('J', 'D', 'G'):
            D[v[0]].append(dict(pt=float(v[1]), eta=float(v[2]), phi=float(v[3]), fl=int(v[4])))
        elif v[0] == 'M':
            D['M'][v[1]] = (float(v[2]), float(v[3]))
        elif v[0] == 'T':
            D['T'].append(dict(id=int(v[1]), pt=float(v[2]), eta=float(v[3]), phi=float(v[4])))
        elif v[0] == 'E':
            D['E'].append(dict(pt=float(v[1]), eta=float(v[2]), phi=float(v[3])))
    return D


def page_tables(page, D, label):
    page.begin()
    page.pad.SetLogx(True)
    rows = sorted(D['S'], key=lambda s: -s['bytes'])[:20]
    n = len(rows)
    h = page.frame('Step 1: the tables of the file, by the bytes of our event', 1, 4000, -0.6, n - 0.4,
                   'bytes of the numbers of our event (before compression)', '')
    h.GetYaxis().SetLabelSize(0)
    h.GetYaxis().SetTickLength(0)
    for i, s in enumerate(rows):
        y = n - 1 - i
        page.box(1, y - 0.35, s['bytes'], y + 0.35, KCOL[s['kind']], 1, 1, KCOL[s['kind']])
        what = ('%d bits' % s['nv']) if s['kind'] == 'trigger bits' else \
            ('%d rows #times %d' % (s['rows'], s['nv'])) if s['kind'] == 'collection' else ('%d values' % s['nv'])
        page.note(s['bytes'] * 1.1, y, '%s  (%s)' % (s['tab'], what), ROOT.kBlack, 0.022, 12)
    tot = sum(s['bytes'] for s in D['S'])
    page.label(label)
    page.text('the %d tables with most bytes in our event:' % n, 0.024)
    page.text('rows #times variables #times bytes of the type', 0.024)
    page.text('#color[%d]{collections}, #color[%d]{one row}, #color[%d]{trigger bits}' %
              (KCOL['collection'], KCOL['one row'], KCOL['trigger bits']), 0.024)
    page.skip()
    page.text('all %d tables: %d bytes' % (len(D['S']), tot), 0.024)
    page.text('%d tables have no row in our event' % sum(1 for s in D['S'] if s['rows'] == 0), 0.024)
    page.print('tables')


def page_precision(page, D, label):
    page.begin(logy=True)
    h = page.frame('Step 2: the rounding of every float of the file', 4.5, 25.5, 5e-8, 0.1,
                   'precision of the configuration [bits of the mantissa]', 'largest |#Deltax| / |x|')
    h.GetYaxis().SetTitleOffset(1.2)
    for p in (6, 7, 8, 10, 12, 14, 16):
        half = 2. ** -(p + 1)
        page.line(p - 0.45, half, p + 0.45, half, ROOT.kRed + 1, 2, 1)
    cnt = {}
    for q in D['P']:
        if q['n'] == 0:
            continue
        try:
            p = int(q['prec'])
        except ValueError:
            p = 20 if q['prec'] != 'code' else 25
        x0 = 23 if p == -1 else p
        k = cnt.get(x0, 0)
        cnt[x0] = k + 1
        x = x0 + ((k * 0.137) % 0.8) - 0.4
        y = max(q['rel'], 1e-7)
        col = ROOT.kAzure + 1 if q['b'].startswith('Jet_') else ROOT.kOrange + 7 if 'MET' in q['b'] else ROOT.kGray + 2
        page.marker(x, y, 20, col, 0.6)
    page.note(5, 1.3e-7, 'no change', ROOT.kGray + 2, 0.022, 12)
    page.line(4.5, 1.6e-7, 25.5, 1.6e-7, ROOT.kGray, 1, 3)
    page.note(19.6, 3e-2, 'expression', ROOT.kBlack, 0.02, 22)
    page.note(23, 3e-2, '-1 (all)', ROOT.kBlack, 0.02, 22)
    page.note(25, 3e-2, 'C++', ROOT.kBlack, 0.02, 22)
    page.label(label)
    page.text('every float branch of the file: the largest', 0.024)
    page.text('relative change of its values against the same', 0.024)
    page.text('job with all precisions at #minus1 (full float)', 0.024)
    page.text('#color[%d]{Jet}, #color[%d]{MET}, #color[%d]{other tables}' % (ROOT.kAzure + 1, ROOT.kOrange + 7,
                                                                            ROOT.kGray + 2), 0.024)
    page.text('#color[%d]{red}: 2^{#minus(p+1)}, half a step of p bits' % (ROOT.kRed + 1), 0.024)
    page.skip()
    page.text('20: GenPart_mass (an expression: 20 or 8)', 0.022)
    page.text('C++: precision set in the producer (PV, TrigObj)', 0.022)
    page.text('branches without a value in our event not drawn', 0.022)
    page.print('precision')


def page_event(page, D, label):
    page.begin()
    page.frame('the event in NanoAOD', -5, 5, -math.pi, math.pi)
    page.detector_lines()
    for tab, col, st, x, dy, al in (('PuppiMET', ROOT.kRed + 1, 1, 4.95, 0.08, 31),
                                    ('GenMET', rd.GEN_COLOR, 2, 4.95, -0.1, 33),
                                    ('PFMET', ROOT.kOrange + 7, 3, 4.95, 0.08, 31)):
        pt, phi = D['M'][tab]
        page.line(-5, phi, 5, phi, col, 2, st)
        page.note(x, phi + dy, '%s %.1f GeV' % (tab, pt), col, 0.022, al)
    for t in D['T']:
        page.marker(t['eta'], t['phi'], 29, ROOT.kViolet + 1, 2.6)
    for g in D['G']:
        page.marker(g['eta'], g['phi'], 5, rd.GEN_COLOR, 2.0)
    for j in D['D']:
        page.circle(j['eta'], j['phi'], 0.4, ROOT.kGray + 1, 2, 2)
        page.note(j['eta'] + 0.45, j['phi'] - 0.3, '%.1f' % j['pt'], ROOT.kGray + 1, 0.022, 12)
    for j in D['J']:
        page.circle(j['eta'], j['phi'], 0.4, ROOT.kAzure + 1, 3, 1)
        page.note(j['eta'] + 0.45, j['phi'] + 0.3, '%.1f%s' % (j['pt'], ' (b)' if j['fl'] == 5 else ''),
                  ROOT.kAzure + 1, 0.024, 12)
    for e in D['E']:
        page.marker(e['eta'], e['phi'], 23, ROOT.kGreen + 2, 1.4)
    page.label(label)
    page.text('#color[%d]{Jet}: the %d jets of NanoAOD (p_{T} > 15 GeV)' % (ROOT.kAzure + 1, len(D['J'])), 0.024)
    page.text('#color[%d]{dashed}: the %d PUPPI jets of MiniAOD it drops' % (ROOT.kGray + 1, len(D['D'])), 0.024)
    page.text('#color[%d]{crosses}: GenJet (%d); #color[%d]{stars}: TrigObj (%d)' %
              (rd.GEN_COLOR, len(D['G']), ROOT.kViolet + 1, len(D['T'])), 0.024)
    page.text('#color[%d]{triangles}: Electron (%d)' % (ROOT.kGreen + 2, len(D['E'])), 0.024)
    page.text('lines: the #phi of the MET (no #eta)', 0.024)
    page.print('event')


def main():
    D = read(sys.argv[1])
    label = sys.argv[3]
    page = rd.Page(sys.argv[2])
    page_tables(page, D, label)
    page_precision(page, D, label)
    page_event(page, D, label)
    page.close()
    print('  pages: %s' % ', '.join(page.pages))


if __name__ == '__main__':
    main()
