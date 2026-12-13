#!/usr/bin/env python3
"""caloPages_15_CaloHit.py: the pages of chapter 15 (the calorimeters reconstructed offline), drawn from the RECO file
of the chapter and the event-setup dump of plugins/RecoDump.cc.

    python3 caloPages_15_CaloHit.py out/step7_RECO_15_CaloHit.root out/dump_15_CaloHit.root out/calo_15_CaloHit.pdf "label"

Pages (out/calo_15_CaloHit.pdf, and out/calo_15_CaloHit_<page>_run1_event1.png):
  etaphi   the rec-hits of all calorimeters (ECAL, HCAL barrel/endcap, HF) on the tower grid, E_T per cell of 5 x 5
           degrees, with the generator jets of the signal
  ecalfit  the ECAL crystal of the b jet with the most energy: its ten samples and the pulses the multifit fitted to them
  mahi     the HCAL cell of the b jet with the most energy: the charge of its eight samples, and what MAHI and M0 made of them
  bjet     the rec-hits around the b jet: crystals (squares, area ~ E_T) and HCAL cells (boxes, E_T written)
  bbarjet  the HF rec-hits around the bbar jet, long and short fibres apart
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

SORTED = 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >'


def coll(ev, t, label):
    return ev.get(SORTED % (t, t), label)


def phi_width(sub, ieta, iphi_step=None):
    """The phi width of a cell in units of 5 degrees: 1 for ECAL and the HCAL towers up to |ieta| 20, 2 beyond and in
    the HF, 4 for the HF rings 40 and 41."""
    a = abs(ieta)
    if sub in (1, 2, 3):
        return 0
    if sub == 6:
        return 4 if a >= 40 else 2
    return 2 if a >= 21 else 1


def main():
    reco, dumpf, pdf, label = sys.argv[1:5]
    ev = rc.Event(reco)
    cells = {r['detid']: r for r in rc.tree_rows(dumpf, 'cells')}
    jets = rc.signal_jets(ev)
    gen_all = [j for j in ev.get('vector<reco::GenJet>', 'ak4GenJets') if j.pt() > 30]
    page = rd.Page(pdf)

    hits = []  # (subdet, detid, energy)
    for sub, t, lab in ((1, 'EcalRecHit', ('ecalRecHit', 'EcalRecHitsEB')), (2, 'EcalRecHit', ('ecalRecHit', 'EcalRecHitsEE')),
                        (4, 'HBHERecHit', 'hbhereco'), (6, 'HFRecHit', 'hfreco')):
        for h in coll(ev, t, lab):
            hits.append((h.id().rawId(), h.energy()))

    # ------------------------------------------------------------------------------------------------ etaphi
    page.begin(logz=True)
    hmap = page.tower_map('the calorimeter rec-hits of the event, E_{T} per 5#circ #times 5#circ cell [GeV]')
    sums = {}
    for detid, e in hits:
        c = cells.get(detid)
        if c is None or e <= 0:
            continue
        etv = rc.et(e, c['eta'])
        sub = rc.CALO[c['subdet']]
        sums[sub] = sums.get(sub, 0.0) + etv
        w = phi_width(c['subdet'], c['ieta'])
        if w <= 1:
            hmap.Fill(c['eta'], c['phi'], etv)
        else:  # a cell of 10 or 20 degrees: shared over the 5-degree bins it covers
            for k in range(w):
                ph = rd.wrap(c['phi'] + (k - (w - 1) / 2.0) * 2 * math.pi / 72)
                hmap.Fill(c['eta'], ph, etv / w)
    hmap.SetMinimum(0.1)
    hmap.SetMaximum(max(100., hmap.GetMaximum()))
    hmap.Draw('COLZ')
    page.detector_lines()
    for j in gen_all:
        page.circle(j.eta(), j.phi(), 0.4, rd.GEN_COLOR, 2)
    for name, j in jets.items():
        page.note(j.eta() + 0.45, j.phi() + 0.45, '%s jet (gen %.0f GeV)' % ('b' if name == 'b' else '#bar{b}', j.pt()),
                  rd.GEN_COLOR, 0.03, 12, True)
    page.label(label)
    page.text('rec-hits with E > 0, E_{T} summed per cell:')
    for sub in ('EB', 'EE', 'HB', 'HE', 'HF'):
        if sub in sums:
            page.text('  %s  %.1f GeV' % (sub, sums[sub]), 0.024, ROOT.kBlack, 82)
    page.skip()
    page.text('circles: generator jets above 30 GeV, R = 0.4', 0.022, rd.GEN_COLOR)
    page.text('grey lines: |#eta| = 1.479 and 3.0', 0.022)
    page.text('HCAL cells of 10#circ and 20#circ: shared', 0.022)
    page.text('over the 5#circ bins they cover', 0.022)
    page.print('etaphi')

    # ------------------------------------------------------------------------------------------------ ecalfit
    in_b = lambda detid: detid in cells and rc.dr(cells[detid]['eta'], cells[detid]['phi'], jets['b'].eta(), jets['b'].phi()) < 0.4
    ecal = [(d, e) for d, e in hits if cells.get(d, {}).get('subdet') in (1, 2) and in_b(d)]
    bid = max(ecal, key=lambda x: x[1])[0]
    c = cells[bid]
    uc = {}
    for lab in ('EcalUncalibRecHitsEB', 'EcalUncalibRecHitsEE'):
        for u in coll(ev, 'EcalUncalibratedRecHit', ('ecalMultiFitUncalibRecHit', lab)):
            uc[u.id().rawId()] = u
    u = uc[bid]
    digis = ev.get('EEDigiCollection' if c['subdet'] == 2 else 'EBDigiCollection', ('ecalDigis', 'eeDigis' if c['subdet'] == 2 else 'ebDigis'))
    frame = None
    for i in range(digis.size()):
        if digis[i].id() == bid:
            frame = (ROOT.EEDataFrame if c['subdet'] == 2 else ROOT.EBDataFrame)(digis[i])
    samples = [frame.sample(s).adc() - c['ped12'] for s in range(10)]
    shape = c['shape']
    amps = {0: u.amplitude()}
    for k in range(10):
        if k != 5:
            amps[k - 5] = u.outOfTimeAmplitude(k)

    def pulse(bx, s):  # the template sample k sits on digi sample k + 3 for the in-time crossing (peak at sample 5)
        k = s - 3 - bx
        return shape[k] if 0 <= k < len(shape) else 0.0

    page.begin()
    ymax = max(samples) * 1.35
    page.frame('ECAL crystal of the b jet: the ten samples and the multifit', -0.5, 9.5, -0.1 * ymax, ymax,
               'sample (25 ns each)', 'ADC counts above the pedestal')
    g = page.k(ROOT.TGraph(10))
    for s in range(10):
        g.SetPoint(s, s, samples[s])
    g.SetMarkerStyle(20)
    g.SetMarkerSize(1.6)
    colors = {0: ROOT.kRed + 1}
    xs = [x / 10.0 for x in range(0, 91)]
    total = page.k(ROOT.TGraph(len(xs)))
    for i, x in enumerate(xs):
        total.SetPoint(i, x, 0)
    for bx, a in sorted(amps.items()):
        if a <= 0:
            continue
        gr = page.k(ROOT.TGraph(10))
        for s in range(10):
            gr.SetPoint(s, s, a * pulse(bx, s))
        gr.SetLineColor(colors.get(bx, ROOT.kAzure + 1))
        gr.SetLineWidth(3 if bx == 0 else 2)
        gr.SetLineStyle(1 if bx == 0 else 2)
        gr.Draw('L')
    fit = page.k(ROOT.TGraph(10))
    for s in range(10):
        fit.SetPoint(s, s, sum(a * pulse(bx, s) for bx, a in amps.items()))
    fit.SetLineColor(ROOT.kBlack)
    fit.SetLineWidth(1)
    fit.Draw('L')
    g.Draw('P')
    page.line(-0.5, 0, 9.5, 0, ROOT.kGray + 1, 1, 2)
    page.label(label)
    page.text('%s crystal (%s %d, %s %d), #eta = %.3f' % (rc.CALO[c['subdet']], 'ix' if c['subdet'] == 2 else 'i#eta',
                                                         c['ieta'], 'iy' if c['subdet'] == 2 else 'i#phi', c['iphi'], c['eta']))
    page.text('pedestal %.1f ADC (gain 12), noise %.2f' % (c['ped12'], c['pedrms12']))
    page.text('dots: the samples minus the pedestal')
    page.text('red: the in-time pulse, %.1f ADC' % u.amplitude(), 0.024, ROOT.kRed + 1)
    page.text('blue dashed: out-of-time pulses', 0.024, ROOT.kAzure + 1)
    page.text('  ' + ', '.join('bx %+d: %.1f' % (b, a) for b, a in sorted(amps.items()) if b and a > 0), 0.022, ROOT.kAzure + 1)
    page.text('black: their sum; #chi^{2} = %.2f' % u.chi2())
    page.skip()
    page.text('to GeV (ecalRecHit):')
    page.text('  %.1f ADC #times %.5f (ADC to GeV)' % (u.amplitude(), c['adc2gev']), 0.024, ROOT.kBlack, 82)
    page.text('  #times %.4f (intercalibration)' % c['ic'], 0.024, ROOT.kBlack, 82)
    page.text('  #times %.4f (laser correction)' % c['lc'], 0.024, ROOT.kBlack, 82)
    page.text('  = %.2f GeV, E_{T} = %.2f GeV' % (u.amplitude() * c['adc2gev'] * c['ic'] * c['lc'],
                                                  rc.et(u.amplitude() * c['adc2gev'] * c['ic'] * c['lc'], c['eta'])), 0.024, ROOT.kBlack, 82)
    page.print('ecalfit')

    # ------------------------------------------------------------------------------------------------ mahi
    hbhe = coll(ev, 'HBHERecHit', 'hbhereco')
    infos = {i.id().rawId(): i for i in coll(ev, 'HBHEChannelInfo', 'hbhereco')}
    hb = max((h for h in hbhe if in_b(h.id().rawId())), key=lambda h: h.energy())
    info = infos[hb.id().rawId()]
    hc = cells[hb.id().rawId()]
    n = info.nSamples()
    soi = info.soi()
    vals = [(info.tsRawCharge(t) - info.tsPedestal(t)) * info.tsGain(t) for t in range(n)]
    page.begin()
    ymax = max(max(vals), hb.energy(), hb.eraw()) * 1.25
    page.frame('HCAL cell of the b jet: the eight samples and MAHI', -0.5, n - 0.5, -0.05 * ymax, ymax,
               'sample (25 ns each)', '(charge - pedestal) #times gain [GeV]')
    hist = page.k(ROOT.TH1F('mahiTS', '', n, -0.5, n - 0.5))
    for t in range(n):
        hist.SetBinContent(t + 1, vals[t])
    hist.SetFillColor(ROOT.kGreen - 9)
    hist.SetLineColor(ROOT.kGreen + 3)
    hist.Draw('HIST SAME')
    page.box(soi - 0.5, 0, soi + 1.5, vals[soi] * 1.08, ROOT.kBlack, 2, 2)
    page.note(soi - 0.45, vals[soi] * 1.12, 'M0 window: samples %d + %d' % (soi, soi + 1), ROOT.kBlack, 0.026)
    # the energies of the pulse (not of one sample): horizontal lines across the plot
    page.line(-0.5, hb.eraw(), n - 0.5, hb.eraw(), ROOT.kBlack, 2, 2)
    page.note(n - 0.6, hb.eraw() * 1.03, 'M0 = %.2f GeV' % hb.eraw(), ROOT.kBlack, 0.028, 31)
    page.line(-0.5, hb.energy(), n - 0.5, hb.energy(), ROOT.kRed + 1, 3, 1)
    page.note(n - 0.6, hb.energy() * 0.97, 'MAHI, in time = %.2f GeV' % hb.energy(), ROOT.kRed + 1, 0.028, 33)
    page.line(-0.5, hb.eaux(), n - 0.5, hb.eaux(), ROOT.kAzure + 1, 2, 1)
    page.note(-0.4, hb.eaux() + 0.03 * ymax, 'MAHI, next crossing = %.2f GeV' % hb.eaux(), ROOT.kAzure + 1, 0.028, 11)
    page.label(label)
    page.text('%s ieta %d iphi %d depth %d, #eta = %.3f' % (rc.CALO[hc['subdet']], hc['ieta'], hc['iphi'], hc['depth'], hc['eta']))
    page.text('bars: (charge - pedestal) #times gain per sample')
    page.text('lines: the energy of the pulse (MAHI, M0)')
    page.text('sample of the bunch crossing (SOI): %d' % soi)
    page.text('charge [fC]: ' + ' '.join('%.0f' % info.tsRawCharge(t) for t in range(n)), 0.02)
    page.text('pedestal [fC]: %.1f, gain %.5f GeV/fC' % (info.tsPedestal(soi), info.tsGain(soi)), 0.022)
    page.skip()
    page.text('M0 (2 samples, containment corrected): %.2f GeV' % hb.eraw())
    page.text('MAHI (8 crossings -3..+4 fitted): %.2f GeV' % hb.energy(), 0.024, ROOT.kRed + 1)
    page.text('#chi^{2} = %.2f, time %.2f ns' % (hb.chi2(), hb.time()))
    page.print('mahi')

    # ------------------------------------------------------------------------------------------------ jet zooms
    def zoom(name, j, deta, subs, title, pagename):
        page.begin()
        x1, x2 = j.eta() - deta, j.eta() + deta
        y1, y2 = j.phi() - deta, j.phi() + deta
        page.frame(title, x1, x2, y1, y2)
        page.circle(j.eta(), j.phi(), 0.4, rd.GEN_COLOR, 3)
        tot = {}
        # crystals: squares, side ~ sqrt(E_T); HCAL and HF: one box per tower (HB, HE: the depths summed; HF: long and
        # short fibres apart), E_T written inside
        towers = {}
        for d, e in hits:
            cc = cells.get(d)
            if cc is None or cc['subdet'] not in subs or e <= 0:
                continue
            if not (x1 < cc['eta'] < x2 and abs(rd.wrap(cc['phi'] - j.phi())) < deta):
                continue
            etv = rc.et(e, cc['eta'])
            ph = j.phi() + rd.wrap(cc['phi'] - j.phi())
            sub = rc.CALO[cc['subdet']]
            if rc.dr(cc['eta'], cc['phi'], j.eta(), j.phi()) < 0.4:
                tot[sub] = tot.get(sub, 0.0) + etv
            if cc['subdet'] in (1, 2):
                s = 0.6 + 2.2 * math.sqrt(etv)
                page.marker(cc['eta'], ph, 21, ROOT.kRed + 1 if cc['subdet'] == 1 else ROOT.kOrange + 7, s)
                continue
            key = (cc['subdet'] == 6, cc['ieta'], cc['iphi'], cc['depth'] if cc['subdet'] == 6 else 0)
            t = towers.setdefault(key, {'et': 0.0, 'eta': [], 'ph': ph, 'cc': cc})
            t['et'] += etv
            t['eta'].append(cc['eta'])
        labels = []
        for (is_hf, ieta, iphi, depth), t in towers.items():
            a = abs(ieta)
            lo, hi = rd.TOWER_EDGES[min(a, 40) - 1], rd.TOWER_EDGES[min(a, 40)]
            if is_hf:
                lo, hi = rd.HF_EDGES[a - 29], rd.HF_EDGES[a - 28]
            sgn = 1 if ieta > 0 else -1
            e1, e2 = sorted((sgn * lo, sgn * hi))
            w = phi_width(t['cc']['subdet'], ieta) * math.pi / 72
            col = ROOT.kGreen + 2 if not is_hf else (ROOT.kBlue + 1 if depth == 1 else ROOT.kCyan + 2)
            if e1 < x1 or e2 > x2 or abs(t['ph'] - j.phi()) + w > deta:
                continue  # a tower that does not fit in the frame
            page.box(e1, t['ph'] - w, e2, t['ph'] + w, col, 1)
            labels.append((t, e1, e2, w, depth, is_hf, col))
        for t, e1, e2, w, depth, is_hf, col in labels:  # the numbers last, on white, above the crystals
            if t['et'] > 0.5:
                yoff = 0.0 if not is_hf else (-0.35 * w if depth == 1 else 0.35 * w)
                page.note(0.5 * (e1 + e2), t['ph'] + yoff, '%.1f' % t['et'], col, 0.022, 22, not is_hf)
        page.label(label)
        for line in pagelines(name, j, tot):
            page.text(line[0], 0.024, line[1])
        page.print(pagename)

    def pagelines(name, j, tot):
        out = [('generator jet: p_{T} %.1f GeV, #eta %.2f, #phi %.2f' % (j.pt(), j.eta(), j.phi()), rd.GEN_COLOR),
               ('E_{T} of the rec-hits within #DeltaR < 0.4:', ROOT.kBlack)]
        for sub in ('EB', 'EE', 'HB', 'HE', 'HF'):
            if sub in tot:
                out.append(('  %s: %.1f GeV' % (sub, tot[sub]), ROOT.kBlack))
        out.append(('  all: %.1f GeV' % sum(tot.values()), ROOT.kBlack))
        if name == 'b':
            out += [('squares: crystals (EB red, EE orange),', ROOT.kBlack), ('  side ~ #sqrt{E_{T}}', ROOT.kBlack),
                    ('green boxes: HCAL towers, the depths summed;', ROOT.kGreen + 2),
                    ('  E_{T} > 0.5 GeV written', ROOT.kGreen + 2)]
        else:
            out += [('boxes: HF towers of 10#circ, E_{T} > 0.5 GeV written:', ROOT.kBlack),
                    ('  blue, below: long fibres (depth 1)', ROOT.kBlue + 1),
                    ('  cyan, above: short fibres (depth 2)', ROOT.kCyan + 2)]
        return out

    zoom('b', jets['b'], 0.6, (1, 2, 4, 5), 'the rec-hits around the b jet', 'bjet')
    zoom('bbar', jets['bbar'], 0.8, (6,), 'the HF rec-hits around the #bar{b} jet', 'bbarjet')
    for p in page.close():
        print('  page %s' % os.path.basename(p))


if __name__ == '__main__':
    main()
