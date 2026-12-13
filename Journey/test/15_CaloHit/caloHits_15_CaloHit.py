#!/usr/bin/env python3
"""caloHits_15_CaloHit.py: the numbers of chapter 15 (the calorimeters reconstructed offline), read with FWLite from the
RECO file of the chapter and from the event-setup dump of plugins/RecoDump.cc (positions, conditions).

    python3 caloHits_15_CaloHit.py out/step7_RECO_15_CaloHit.root out/dump_15_CaloHit.root out/ledger_15_CaloHit.txt \
        ../13_FED/out/ledger_13_FED.txt > out/hits_15_CaloHit.txt
The ledger (third argument) collects the energy of every subdetector from the frames of the raw event to the rec-hits.

Sections (one per subsection of B3 of the chapter):
  1  the raw data unpacked: digis per subdetector (ecalDigis, ecalPreshowerDigis, hcalDigis)
  2  ECAL, the amplitude of a pulse: the multifit (ecalMultiFitUncalibRecHit), its in-time and out-of-time amplitudes
  3  ECAL, from ADC counts to GeV (ecalRecHit): the constants, the flags, the dead channels; the preshower
  4  HCAL barrel and endcap: MAHI (hbhereco), the charge per time sample (HBHEChannelInfo), M0 against MAHI
  5  HF and HO (hfprereco, hfreco, horeco)
  6  offline and HLT side by side (hltEcalRecHit, hltHbhereco, hltHfreco, hltHoreco of chapter 14)
  7  the two jets of the signal: the rec-hits within Delta R < 0.4 of the generator jets
Every energy is in GeV; E_T = E / cosh(eta) with eta of the cell centre seen from (0, 0, 0) (CaloGeometry).
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import ROOT  # noqa: E402

GEV = '%.1f'


def main():
    reco, dumpf, ledger_path, fed_ledger = sys.argv[1:5]
    L = collections.defaultdict(dict)  # the ledger: L[subdet][key]
    ev = rc.Event(reco)
    cells = {r['detid']: r for r in rc.tree_rows(dumpf, 'cells')}
    jets = rc.signal_jets(ev)
    print('== caloHits_15_CaloHit: the calorimeters reconstructed offline, event 1:1:1')
    for name in ('b', 'bbar'):
        j = jets[name]
        print('signal jet %-4s ak4GenJet pt %.1f (visible %.1f) eta %.3f phi %.3f' % (name, j.pt(), rc.visible_pt(j), j.eta(), j.phi()))

    def in_jet(detid, name, r=0.4):
        c = cells.get(detid)
        j = jets[name]
        return c is not None and rc.dr(c['eta'], c['phi'], j.eta(), j.phi()) < r

    def cell_et(detid, e):
        c = cells.get(detid)
        return rc.et(e, c['eta']) if c else 0.0

    # ------------------------------------------------------------------------------------------------ 1. unpacking
    print('\n-- 1. The raw data unpacked (RAW2DIGI)')
    eb = ev.get('EBDigiCollection', ('ecalDigis', 'ebDigis'))
    ee = ev.get('EEDigiCollection', ('ecalDigis', 'eeDigis'))
    es = ev.get('ESDigiCollection', 'ecalPreshowerDigis')
    q11 = ev.get('HcalDataFrameContainer<QIE11DataFrame>', 'hcalDigis')
    q10 = ev.get('HcalDataFrameContainer<QIE10DataFrame>', 'hcalDigis')
    hod = ev.get('edm::SortedCollection<HODataFrame,edm::StrictWeakOrdering<HODataFrame> >', 'hcalDigis')
    nhb = sum(1 for i in range(q11.size()) if ROOT.HcalDetId(q11[i].id()).subdet() == 1)
    for sub, n in (('EB', eb.size()), ('EE', ee.size()), ('ES', es.size()), ('HB', nhb), ('HE', q11.size() - nhb), ('HF', q10.size()), ('HO', hod.size())):
        L[sub]['unpacked'] = n
    print('unpacked: EB %d EE %d ES %d | QIE11 %d (HB %d, HE %d) QIE10 (HF) %d HO %d' % (
        eb.size(), ee.size(), es.size(), q11.size(), nhb, q11.size() - nhb, q10.size(), hod.size()))
    # the gains of the ECAL frames: a sample leaves gain 12 (gainId 1) when the pulse is large
    def gains(coll, frame_type):
        n = collections.Counter()
        for i in range(coll.size()):
            df = frame_type(coll[i])
            g = max(df.sample(s).gainId() for s in range(df.size()))
            n[g] += 1
        return dict(n)
    print('ECAL frames by their highest gain id (1 = x12, 2 = x6, 3 = x1): EB %s EE %s' % (gains(eb, ROOT.EBDataFrame), gains(ee, ROOT.EEDataFrame)))
    # zero-suppression marks of the HCAL frames (QIE11: the uHTR marks a frame that failed the zero suppression but was
    # sent anyway, 'mark and pass')
    zsm = sum(1 for i in range(q11.size()) if ROOT.QIE11DataFrame(q11[i]).zsMarkAndPass())
    print('QIE11 frames marked "mark and pass" by the zero suppression: %d' % zsm)

    # ------------------------------------------------------------------------------------------------ 2. multifit
    print('\n-- 2. ECAL, the amplitude of a pulse: the multifit (ecalMultiFitUncalibRecHit)')
    urh = {}
    for sub, label in (('EB', 'EcalUncalibRecHitsEB'), ('EE', 'EcalUncalibRecHitsEE')):
        coll = ev.get('edm::SortedCollection<EcalUncalibratedRecHit,edm::StrictWeakOrdering<EcalUncalibratedRecHit> >',
                      ('ecalMultiFitUncalibRecHit', label))
        for u in coll:
            urh[u.id().rawId()] = u
        gev = lambda u: u.amplitude() * cal_factor(cells, u.id().rawId())
        tot_in = sum(u.amplitude() * cal_factor(cells, u.id().rawId()) for u in coll)
        oot = collections.Counter()
        for u in coll:
            f = cal_factor(cells, u.id().rawId())
            for k in range(10):
                if k == 5:
                    continue
                oot[k - 5] += u.outOfTimeAmplitude(k) * f
        chi2 = sorted(u.chi2() for u in coll)
        L[sub]['fit_in'] = tot_in
        L[sub]['fit_oot'] = sum(oot.values())
        print('%s: %d uncalibrated rec-hits, in-time amplitude %.1f GeV (with the constants of section 3), out-of-time %.1f GeV'
              % (sub, coll.size(), tot_in, sum(oot.values())))
        print('   out-of-time by bunch crossing [GeV]: ' + ' '.join('bx%+d=%.1f' % (b, oot[b]) for b in sorted(oot)))
        print('   chi2: median %.1f, 90%% %.1f; amplitude > 10 ADC: %d' % (chi2[len(chi2) // 2], chi2[int(0.9 * len(chi2))],
                                                                       sum(1 for u in coll if u.amplitude() > 10)))
        # the naive amplitude: the highest sample minus the pedestal, in the gain of that sample
        naive = 0.0
        for u in coll:
            naive += naive_amplitude(eb if sub == 'EB' else ee, u.id().rawId(), cells) * cal_factor(cells, u.id().rawId())
        print('   the naive estimate (highest sample - pedestal, every frame): %.1f GeV' % naive)
        L[sub]['naive'] = naive

    # ------------------------------------------------------------------------------------------------ 3. calibration
    print('\n-- 3. ECAL, from ADC counts to GeV (ecalRecHit), and the preshower (ecalPreshowerRecHit)')
    rh = {}
    flag_names = ['kGood', 'kPoorReco', 'kOutOfTime', 'kFaultyHardware', 'kNoisy', 'kPoorCalib', 'kSaturated',
                  'kLeadingEdgeRecovered', 'kNeighboursRecovered', 'kTowerRecovered', 'kDead', 'kKilled', 'kTPSaturated',
                  'kL1SpikeFlag', 'kWeird', 'kDiWeird', 'kHasSwitchToGain6', 'kHasSwitchToGain1']
    for sub, label, digis in (('EB', 'EcalRecHitsEB', eb), ('EE', 'EcalRecHitsEE', ee)):
        coll = ev.get('edm::SortedCollection<EcalRecHit,edm::StrictWeakOrdering<EcalRecHit> >', ('ecalRecHit', label))
        ids = set()
        for r in coll:
            rh[r.id().rawId()] = r
            ids.add(r.id().rawId())
        e = [r.energy() for r in coll]
        ets = [cell_et(r.id().rawId(), r.energy()) for r in coll]
        flags = collections.Counter()
        for r in coll:
            for k, n in enumerate(flag_names):
                if r.checkFlag(k):
                    flags[n] += 1
        print('%s: %d rec-hits of %d frames; sum E %.1f GeV (positive %.1f, negative %.1f, %d hits < 0), sum E_T %.1f GeV, max E %.2f GeV'
              % (sub, coll.size(), digis.size(), sum(e), sum(x for x in e if x > 0), sum(x for x in e if x < 0),
                 sum(1 for x in e if x < 0), sum(ets), max(e)))
        print('   flags: ' + ' '.join('%s=%d' % (n, flags[n]) for n in flag_names if flags[n]))
        L[sub].update(rechits=coll.size(), E=sum(e), ET=sum(ets))
        for r in coll:
            if r.checkFlag(10) or r.checkFlag(9) or r.checkFlag(8):
                c = cells.get(r.id().rawId(), {})
                print('   rec-hit flagged dead/recovered: detid %d ix/ieta %d iy/iphi %d channel status %d, E %.3f GeV' % (
                    r.id().rawId(), c.get('ieta', 0), c.get('iphi', 0), c.get('status', -1), r.energy()))
        missing = [digis[i].id() for i in range(digis.size()) if digis[i].id() not in ids]
        for m in missing:
            c = cells.get(m, {})
            print('   frame without a rec-hit: detid %d ieta/ix %d iphi/iy %d channel status %d' % (
                m, c.get('ieta', 0), c.get('iphi', 0), c.get('status', -1)))
        ccs = [cells[i] for i in ids if i in cells]
        for key in ('adc2gev', 'ic', 'lc', 'pfthr'):
            v = sorted(c[key] for c in ccs)
            print('   %-8s min %.4f median %.4f max %.4f' % (key, v[0], v[len(v) // 2], v[-1]))
        pe = sorted(c['pedrms12'] * c['adc2gev'] * c['ic'] * c['lc'] for c in ccs)
        print('   noise of a crystal (pedestal rms at gain 12 x the constants): median %.3f GeV' % pe[len(pe) // 2])
    esr = ev.get('edm::SortedCollection<EcalRecHit,edm::StrictWeakOrdering<EcalRecHit> >', ('ecalPreshowerRecHit', 'EcalRecHitsES'))
    ese = [r.energy() for r in esr]
    L['ES'].update(rechits=esr.size(), E=sum(ese), ET=sum(rc.et(r.energy(), cells[r.id().rawId()]['eta']) for r in esr if r.id().rawId() in cells))
    print('ES: %d rec-hits of %d digis, sum E %.1f MeV (positive %.1f), %d above 1 MeV' % (
        esr.size(), es.size(), 1000 * sum(ese), 1000 * sum(x for x in ese if x > 0), sum(1 for x in ese if x > 0.001)))

    # ------------------------------------------------------------------------------------------------ 4. MAHI
    print('\n-- 4. HCAL barrel and endcap: MAHI (hbhereco)')
    infos = ev.get('edm::SortedCollection<HBHEChannelInfo,edm::StrictWeakOrdering<HBHEChannelInfo> >', 'hbhereco')
    hbhe = ev.get('edm::SortedCollection<HBHERecHit,edm::StrictWeakOrdering<HBHERecHit> >', 'hbhereco')
    print('HBHEChannelInfo (the input of the reconstructor, one per frame it reconstructs): %d' % infos.size())
    info_by = {i.id().rawId(): i for i in infos}
    for subcode, sub in ((1, 'HB'), (2, 'HE')):
        hits = [h for h in hbhe if h.id().subdet() == subcode]
        e = sum(h.energy() for h in hits)
        m0 = sum(h.eraw() for h in hits)
        aux = sum(h.eaux() for h in hits)
        ets = sum(cell_et(h.id().rawId(), h.energy()) for h in hits)
        print('%s: %d rec-hits, MAHI sum E %.1f GeV (E_T %.1f), M0 (charge of 2 samples from the bunch crossing) %.1f GeV, MAHI of the next crossing %.1f GeV; '
              'E > 0: %d, E > 1 GeV: %d' % (sub, len(hits), e, ets, m0, aux, sum(1 for h in hits if h.energy() > 0),
                                             sum(1 for h in hits if h.energy() > 1)))
        L[sub].update(rechits=len(hits), E=e, ET=ets, m0=m0)
        q11ids = {q11[i].id() for i in range(q11.size()) if ROOT.HcalDetId(q11[i].id()).subdet() == subcode}
        dropped = [cells[d] for d in q11ids if d not in info_by and d in cells]
        st = collections.Counter(c_['hstatus'] for c_ in dropped)
        L[sub]['dropped_db'] = len(dropped)
        print('   frames without a rec-hit: %d; their HcalChannelQuality status words: %s' % (
            len(q11ids) - len(hits), ' '.join('0x%x (%d frames)' % (k, v) for k, v in sorted(st.items()))))
        thr = sorted(cells[h.id().rawId()]['pfnoise'] for h in hits if h.id().rawId() in cells)
        if thr:
            print('   particle-flow noise thresholds of these cells (HcalPFCuts, chapter 19): %s GeV' % sorted(set(round(t, 3) for t in thr)))

    # ------------------------------------------------------------------------------------------------ 5. HF, HO
    print('\n-- 5. HF and HO')
    pre = ev.get('edm::SortedCollection<HFPreRecHit,edm::StrictWeakOrdering<HFPreRecHit> >', 'hfprereco')
    hf = ev.get('edm::SortedCollection<HFRecHit,edm::StrictWeakOrdering<HFRecHit> >', 'hfreco')
    ho = ev.get('edm::SortedCollection<HORecHit,edm::StrictWeakOrdering<HORecHit> >', 'horeco')
    print('HF: %d QIE10 frames -> %d pre-rec-hits (a pair of anodes) -> %d rec-hits; sum E %.1f GeV, E_T %.1f GeV' % (
        q10.size(), pre.size(), hf.size(), sum(h.energy() for h in hf), sum(cell_et(h.id().rawId(), h.energy()) for h in hf)))
    by_depth = collections.Counter()
    for h in hf:
        by_depth[h.id().depth()] += h.energy()
    print('   E by depth (1: long fibres, 2: short fibres; the anodes of the PMTs combined): ' + ' '.join('d%d=%.1f' % (d, by_depth[d]) for d in sorted(by_depth)))
    hfflags = collections.Counter()
    for h in hf:
        for bit in range(32):
            if h.flagField(bit, 1):
                hfflags[bit] += 1
    print('   flag bits set (DataFormats/METReco/interface/HcalPhase1FlagLabels.h: 0 HFLongShort, 3 HFS8S1Ratio, 4 HFPET, '
          '5 HFSignalAsymmetry, 6 HFAnomalousHit, 20 TimingFromTDC): %s' % dict(hfflags))
    print('   rec-hits above 50 GeV: %d; with a noise flag (bits 0, 3, 4, 5, 6): %d' % (
        sum(1 for h in hf if h.energy() > 50), sum(1 for h in hf if any(h.flagField(b, 1) for b in (0, 3, 4, 5, 6)))))
    L['HF'].update(rechits=hf.size(), E=sum(h.energy() for h in hf), ET=sum(cell_et(h.id().rawId(), h.energy()) for h in hf))
    L['HO'].update(rechits=ho.size(), E=sum(h.energy() for h in ho), ET=sum(cell_et(h.id().rawId(), h.energy()) for h in ho))
    print('HO: %d frames -> %d rec-hits, sum E %.2f GeV: %s' % (hod.size(), ho.size(), sum(h.energy() for h in ho),
                                                                 ' '.join('%.2f' % h.energy() for h in ho)))

    # ------------------------------------------------------------------------------------------------ 6. HLT
    print('\n-- 6. Offline and HLT side by side')
    pairs = [('EB', ('ecalRecHit', 'EcalRecHitsEB'), ('hltEcalRecHit', 'EcalRecHitsEB'), 'EcalRecHit'),
             ('EE', ('ecalRecHit', 'EcalRecHitsEE'), ('hltEcalRecHit', 'EcalRecHitsEE'), 'EcalRecHit'),
             ('HBHE', 'hbhereco', 'hltHbhereco', 'HBHERecHit'), ('HF', 'hfreco', 'hltHfreco', 'HFRecHit'),
             ('HO', 'horeco', 'hltHoreco', 'HORecHit')]
    for sub, off, hlt, t in pairs:
        typ = 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >' % (t, t)
        a = {h.id().rawId(): h.energy() for h in ev.get(typ, off)}
        b = {h.id().rawId(): h.energy() for h in ev.get(typ, hlt)}
        both = set(a) & set(b)
        same = sum(1 for i in both if abs(a[i] - b[i]) < 1e-4 * max(1., abs(a[i])))
        L[sub].update(hlt_n=len(b), hlt_E=sum(b.values()))
        print('%-4s offline %5d hits %9.1f GeV (E_T %7.1f) | HLT %5d hits %9.1f GeV (E_T %7.1f) | both %d, equal energy %d; only offline %d (%.1f GeV), only HLT %d (%.1f GeV)' % (
            sub, len(a), sum(a.values()), sum(cell_et(i, e) for i, e in a.items()), len(b), sum(b.values()),
            sum(cell_et(i, e) for i, e in b.items()), len(both), same, len(set(a) - set(b)), sum(a[i] for i in set(a) - set(b)),
            len(set(b) - set(a)), sum(b[i] for i in set(b) - set(a))))
        if both:
            d = sorted(((a[i] - b[i]), i) for i in both)
            print('     offline - HLT on the common hits: sum %.2f GeV, largest %+.2f and %+.2f GeV' % (sum(x for x, _ in d), d[0][0], d[-1][0]))

    # ------------------------------------------------------------------------------------------------ 7. jets
    print('\n-- 7. The rec-hits of the two signal jets (Delta R < 0.4 of the generator jet)')
    colls = [('EB', 'EcalRecHit', ('ecalRecHit', 'EcalRecHitsEB')), ('EE', 'EcalRecHit', ('ecalRecHit', 'EcalRecHitsEE')),
             ('HBHE', 'HBHERecHit', 'hbhereco'), ('HF', 'HFRecHit', 'hfreco'), ('HO', 'HORecHit', 'horeco')]
    for name in ('b', 'bbar'):
        parts = []
        tot = 0.0
        for sub, t, lab in colls:
            typ = 'edm::SortedCollection<%s,edm::StrictWeakOrdering<%s> >' % (t, t)
            hits = [h for h in ev.get(typ, lab) if in_jet(h.id().rawId(), name)]
            s = sum(cell_et(h.id().rawId(), h.energy()) for h in hits)
            tot += s
            parts.append('%s %d hits E_T %.1f' % (sub, len(hits), s))
            L['jet_' + name][sub] = s
        print('%-4s jet: %s | all E_T %.1f GeV' % (name, '; '.join(parts), tot))

    # ------------------------------------------------------------------------------------------------ worked examples
    print('\n-- 8. Worked examples')
    # the ECAL crystal with the most energy in the b jet
    best = max((r for i, r in rh.items() if in_jet(i, 'b')), key=lambda r: r.energy())
    bid = best.id().rawId()
    c = cells[bid]
    u = urh[bid]
    digis = ee if c['subdet'] == 2 else eb
    frame = None
    for i in range(digis.size()):
        if digis[i].id() == bid:
            frame = (ROOT.EEDataFrame if c['subdet'] == 2 else ROOT.EBDataFrame)(digis[i])
    print('ECAL crystal of the b jet with the most energy: %s detid %d (ix/ieta %d, iy/iphi %d), eta %.3f phi %.3f' % (
        rc.CALO[c['subdet']], bid, c['ieta'], c['iphi'], c['eta'], c['phi']))
    print('   samples (ADC, gain id): ' + ' '.join('%d/%d' % (frame.sample(s).adc(), frame.sample(s).gainId()) for s in range(frame.size())))
    print('   pedestal at gain 12 %.2f ADC (rms %.2f), gain ratios 12/6 %.3f 6/1 %.3f' % (c['ped12'], c['pedrms12'], c['g12o6'], c['g6o1']))
    print('   pulse-shape template (12 samples, EcalPulseShapes): ' + ' '.join('%.4f' % x for x in c['shape']))
    print('   multifit: amplitude %.2f ADC, chi2 %.2f, jitter %.3f (x 25 ns), out-of-time amplitudes [ADC]: %s' % (
        u.amplitude(), u.chi2(), u.jitter(), ' '.join('bx%+d=%.2f' % (k - 5, u.outOfTimeAmplitude(k)) for k in range(10) if k != 5)))
    print('   constants: ADCToGeV %.5f, intercalibration %.5f, laser correction %.5f -> %.5f GeV per ADC count' % (
        c['adc2gev'], c['ic'], c['lc'], c['adc2gev'] * c['ic'] * c['lc']))
    print('   rec-hit: E %.3f GeV (amplitude x constants = %.3f), time %.2f ns, E_T %.3f GeV' % (
        best.energy(), u.amplitude() * c['adc2gev'] * c['ic'] * c['lc'], best.time(), cell_et(bid, best.energy())))
    # the same for the HBHE cell with the most energy in the b jet
    hb = max((h for h in hbhe if in_jet(h.id().rawId(), 'b')), key=lambda h: h.energy())
    hid = hb.id().rawId()
    hc = cells[hid]
    info = info_by[hid]
    print('HCAL cell of the b jet with the most energy: %s ieta %d iphi %d depth %d, eta %.3f phi %.3f' % (
        rc.CALO[hc['subdet']], hc['ieta'], hc['iphi'], hc['depth'], hc['eta'], hc['phi']))
    print('   samples: %d, sample of the bunch crossing (SOI) %d' % (info.nSamples(), info.soi()))
    print('   charge per sample [fC]: ' + ' '.join('%.1f' % info.tsRawCharge(t) for t in range(info.nSamples())))
    print('   pedestal per sample [fC]: ' + ' '.join('%.1f' % info.tsPedestal(t) for t in range(info.nSamples())))
    print('   gain per sample [GeV/fC]: ' + ' '.join('%.5f' % info.tsGain(t) for t in range(info.nSamples())))
    print('   (charge - pedestal) x gain [GeV]: ' + ' '.join(
        '%.2f' % ((info.tsRawCharge(t) - info.tsPedestal(t)) * info.tsGain(t)) for t in range(info.nSamples())))
    print('   rec-hit: MAHI %.3f GeV, M0 %.3f GeV, MAHI of the next crossing %.3f GeV, chi2 %.2f, time %.2f ns; respcorr %.4f' % (
        hb.energy(), hb.eraw(), hb.eaux(), hb.chi2(), hb.time(), hc['respcorr']))
    # the HF cell of the bbar jet with the most energy
    hfb = max((h for h in hf if in_jet(h.id().rawId(), 'bbar')), key=lambda h: h.energy())
    fc = cells[hfb.id().rawId()]
    print('HF cell of the bbar jet with the most energy: ieta %d iphi %d depth %d, eta %.3f: E %.2f GeV, E_T %.2f GeV, time %.2f ns' % (
        fc['ieta'], fc['iphi'], fc['depth'], fc['eta'], hfb.energy(), cell_et(hfb.id().rawId(), hfb.energy()), hfb.time()))

    # ------------------------------------------------------------------------------------------------ truth
    print('\n-- 9. Against the truth: the in-time deposits of the signal in the ECAL crystals (its PCaloHits, 0 <= t < 100 ns,'
          ' as in 13_FED; the pileup hits are not in the file)')
    for sub, lab in (('EB', 'EcalHitsEB'), ('EE', 'EcalHitsEE')):
        edep = {}
        for h in ev.get('std::vector<PCaloHit>', ('g4SimHits', lab)):
            if 0 <= h.time() < 100:
                edep[h.id()] = edep.get(h.id(), 0.) + h.energy()
        for thr in (0.5, 1.0, 2.0):
            sel = [k for k, v in edep.items() if v > thr and k in rh]
            if sel:
                se = sum(edep[k] for k in sel)
                sr = sum(rh[k].energy() for k in sel)
                print('%s: crystals with a signal deposit > %.1f GeV and a rec-hit: %d, deposit %.2f GeV, rec-hit %.2f GeV, ratio %.3f' % (
                    sub, thr, len(sel), se, sr, sr / se))
        inb = [k for k in edep if in_jet(k, 'b')]
        print('%s: b jet (Delta R < 0.4): signal deposit %.2f GeV in %d crystals, of them with a rec-hit %.2f GeV; rec-hits of these crystals %.2f GeV' % (
            sub, sum(edep[k] for k in inb), len(inb), sum(edep[k] for k in inb if k in rh), sum(rh[k].energy() for k in inb if k in rh)))
        if bid in edep:
            print('   the crystal of the worked example: signal deposit %.3f GeV, rec-hit %.3f GeV' % (edep[bid], rh[bid].energy()))
    write_ledger(ledger_path, fed_ledger, L)


def write_ledger(path, fed_ledger, L):
    """The ledger of the chapter: per subdetector, from the frames of the raw event (13_FED) to the rec-hits, and the
    energy the pulse fits took away as out-of-time pileup."""
    written = {}
    names = {'ECAL barrel (EB)': 'EB', 'ECAL endcaps (EE)': 'EE', 'preshower (ES)': 'ES', 'HCAL barrel (HB)': 'HB',
             'HCAL endcap (HE)': 'HE', 'HCAL forward (HF)': 'HF', 'HCAL outer (HO)': 'HO'}
    for line in open(fed_ledger):
        for k, v in names.items():
            if line.startswith(k):
                written[v] = int(line[len(k):].split()[1])
    with open(path, 'w') as f:
        w = lambda s='': f.write(s + '\n')
        w('== ledger_15_CaloHit: the calorimeters reconstructed offline (RECO), event 1:1:1, the mixed event')
        w()
        w('-- 1. Frames: written by the readout (13_FED) -> unpacked here (RAW2DIGI) -> rec-hits')
        w('%-4s %9s %9s %9s   %s' % ('', 'written', 'unpacked', 'rec-hits', 'frames without a rec-hit'))
        why = {'EB': 'channel status on the excluded list (EcalChannelStatus)', 'EE': '', 'ES': '',
               'HB': '', 'HE': 'channel tagged bad in the database (HcalChannelQuality)',
               'HF': 'two anodes per rec-hit (hfprereco pairs them)', 'HO': ''}
        for sub in ('EB', 'EE', 'ES', 'HB', 'HE', 'HF', 'HO'):
            d = L[sub]
            w('%-4s %9s %9d %9d   %s' % (sub, written.get(sub, '-'), d.get('unpacked', 0), d.get('rechits', 0),
                                     why[sub] if d.get('unpacked', 0) != d.get('rechits', 0) else ''))
        w()
        w('-- 2. Energy [GeV]: what arrives in the samples, what the fit takes away as out-of-time pileup, the rec-hits')
        w('%-4s %16s %16s %14s %12s %12s' % ('', 'before the fit', 'out of time', 'rec-hits E', 'E_T', 'HLT E'))
        for sub in ('EB', 'EE'):
            d = L[sub]
            w('%-4s %16.1f %16.1f %14.1f %12.1f %12.1f   (multifit: in time %.1f + out of time, bx -5..-1 and +1..+4)'
              % (sub, d['fit_in'] + d['fit_oot'], d['fit_oot'], d['E'], d['ET'], d['hlt_E'], d['fit_in']))
        for sub in ('HB', 'HE'):
            d = L[sub]
            w('%-4s %16.1f %16.1f %14.1f %12.1f %12s   (before: M0, two samples; out of time: M0 - MAHI)'
              % (sub, d['m0'], d['m0'] - d['E'], d['E'], d['ET'], '-'))
        hb = L['HBHE']['hlt_E']
        w('HBHE %16s %16s %14.1f %12.1f %12.1f' % ('', '', L['HB']['E'] + L['HE']['E'], L['HB']['ET'] + L['HE']['ET'], hb))
        for sub, how in (('HF', 'no fit: the charge of the sample of the crossing, the anodes of a PMT combined'),
                         ('HO', 'no fit: the charge of a window of samples (HcalRecoParams), as at the HLT')):
            d = L[sub]
            w('%-4s %16s %16s %14.1f %12.1f %12.1f   (%s)' % (sub, '-', '-', d['E'], d['ET'], d['hlt_E'], how))
        d = L['ES']
        w('%-4s %16s %16s %14.4f %12.4f %12s   (preshower: the sum over the three samples, in GeV)' % ('ES', '-', '-', d['E'], d['ET'], '-'))
        tot = sum(L[s]['E'] for s in ('EB', 'EE', 'HB', 'HE', 'HF', 'HO'))
        tet = sum(L[s]['ET'] for s in ('EB', 'EE', 'HB', 'HE', 'HF', 'HO'))
        w('all  %16s %16s %14.1f %12.1f   (EB, EE, HB, HE, HF, HO)' % ('', '', tot, tet))
        w()
        w('-- 3. The two jets of the signal: E_T of the rec-hits within Delta R < 0.4 of the generator jet [GeV]')
        for name in ('b', 'bbar'):
            d = L['jet_' + name]
            w('%-4s jet: ' % name + '  '.join('%s %.1f' % (k, v) for k, v in d.items() if v) + '  | all %.1f' % sum(d.values()))
        w('## ledger EB=%.1f EE=%.1f HB=%.1f HE=%.1f HF=%.1f HO=%.2f ET_all=%.1f' % (
            L['EB']['E'], L['EE']['E'], L['HB']['E'], L['HE']['E'], L['HF']['E'], L['HO']['E'], tet))


def cal_factor(cells, detid):
    c = cells.get(detid)
    return c['adc2gev'] * c['ic'] * c['lc'] if c else 0.0


def naive_amplitude(digis, detid, cells, _cache={}):
    key = id(digis)
    if key not in _cache:
        frames = {}
        typ = ROOT.EBDataFrame if digis.size() and ROOT.DetId(digis[0].id()).subdetId() == 1 else ROOT.EEDataFrame
        for i in range(digis.size()):
            frames[digis[i].id()] = typ(digis[i])
        _cache[key] = frames
    df = _cache[key].get(detid)
    c = cells.get(detid)
    if df is None or c is None:
        return 0.0
    gain = {1: 1.0, 2: c['g12o6'], 3: c['g12o6'] * c['g6o1']}
    best = 0.0
    for s in range(df.size()):
        smp = df.sample(s)
        g = smp.gainId()
        if g == 0:
            continue
        ped = c['ped12'] if g == 1 else c['ped12']  # pedestals of gains 6 and 1 differ; frames out of gain 12 are rare
        best = max(best, (smp.adc() - ped) * gain.get(g, 1.0))
    return best


if __name__ == '__main__':
    main()
