#!/usr/bin/env python3
"""calibFunctions_21_PFCand.py: the hadron calibration of particle flow, evaluated from the payload of the global tag.

    conddb dump <hash of PFCalibration_Run3_2024_offline_v1> > pfcalib_21_PFCand.xml
    python3 calibFunctions_21_PFCand.py pfcalib_21_PFCand.xml [RECO file] > calibfunc_21_PFCand.txt

The payload (PFCalibrationRcd, a PerformancePayloadFromTFormula) holds 20 formulas of one variable, each with the code
of the function it stands for (CondFormats/PhysicsToolsObjects/interface/PerformanceResult.h: 3001 PFfa_BARREL ...
3024 PFfdEta_ENDCAPEH). PFEnergyCalibration::energyEmHad (RecoParticleFlow/PFClusterTools/src/PFEnergyCalibration.cc,
lines 195-296) is redone here line by line: t = max(t_in, e + h), nothing below t = 1 GeV; barrel |eta| < 1.48:
a = aBarrel(t), b = bBarrel(t) with ECAL energy, b = cBarrel(t) without; thresholds threshE = 3.5, threshH = 2.5 GeV
(PFEnergyCalibration.h, lines 160-161); a protection (a or b < -0.25: no calibration); the eta corrections.
Prints the functions on a grid of t, the calibrated energy of hadrons of a few energies, and the two blocks of the b
jet that chapter 21 follows (the inputs as PFAlgo gave them: t = the sum of the track momenta, the raw ECAL energy of
the linked clusters, the HCAL cluster energy and its eta), to compare with the candidates of the RECO file. With the RECO file it redoes
the calibration of every neutral hadron made from an HCAL cluster without a track (t = -1: the raw energy; the HO
energy is added to the HCAL energy, useHO = True) and compares with the energy the job gave it.
"""
import math
import os
import re
import sys

import ROOT

CODES = {3001: 'aB', 3002: 'aE', 3003: 'bB', 3004: 'bE', 3005: 'cB', 3006: 'cE', 3007: 'aEtaB', 3008: 'aEtaE',
         3009: 'bEtaB', 3010: 'bEtaE', 3011: 'aEtaBH', 3012: 'aEtaEH', 3013: 'bEtaBH', 3014: 'bEtaEH', 3015: 'aEtaBEH',
         3016: 'aEtaEEH', 3017: 'bEtaBEH', 3018: 'bEtaEEH', 3019: 'cEtaBH', 3020: 'cEtaBEH', 3021: 'cEtaEH',
         3022: 'cEtaEEH', 3023: 'dEtaEH', 3024: 'dEtaEEH'}
THRESH_E, THRESH_H = 3.5, 2.5


def load(path):
    txt = open(path).read()
    forms = re.findall(r'<item>(.*?)</item>', re.search(r'<formulas-.*?</formulas->', txt, re.S).group(0))
    res = [int(x) for x in re.findall(r'<item>(\d+)</item>', re.search(r'<results-.*?</results->', txt, re.S).group(0))]
    f = {}
    for i, (form, code) in enumerate(zip(forms, res)):
        form = form.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
        f[CODES[code]] = (ROOT.TFormula('pfcalib_%d' % i, form), form)
    return f


def ev(F, k, x):
    return F[k][0].Eval(x)


def energy_em_had(F, t_in, e, h, eta):
    """PFEnergyCalibration::energyEmHad: returns the calibrated (e, h) and the coefficients used."""
    ee, hh = e, h
    a_eta = abs(eta)
    t = min(999.9, max(t_in, e + h))
    if t < 1.:
        return e, h, 't < 1 GeV: unchanged'
    if a_eta < 1.48:
        a = ev(F, 'aB', t) if e > 0 else 1.
        b = ev(F, 'bB', t) if e > 0 else ev(F, 'cB', t)
        thresh = THRESH_E if e > 0 else THRESH_H
        note = 'barrel a %.3f %s %.3f at t %.2f' % (a, 'b' if e > 0 else 'c', b, t)
        if a < -0.25 or b < -0.25:
            a, b, thresh = 1., 1., 0.
            note += ' (< -0.25: the protection, unchanged)'
        t = min(999.9, max(t_in, thresh + a * e + b * h))
        if e > 0 and thresh > 0:
            ce = 1. + ev(F, 'aEtaBEH', t) + 1.3 * ev(F, 'bEtaBEH', t) * ev(F, 'cEtaBEH', a_eta)
            ch = 1.
        else:
            ce = 1. + ev(F, 'aEtaBH', t) + 1.3 * ev(F, 'bEtaBH', t) * ev(F, 'cEtaBH', a_eta)
            ch = 1. + ev(F, 'aEtaBH', t) + ev(F, 'bEtaBH', t) * ev(F, 'cEtaBH', a_eta)
    else:
        a = ev(F, 'aE', t) if e > 0 else 1.
        b = ev(F, 'bE', t) if e > 0 else ev(F, 'cE', t)
        thresh = THRESH_E if e > 0 else THRESH_H
        note = 'endcap a %.3f %s %.3f at t %.2f' % (a, 'b' if e > 0 else 'c', b, t)
        if a < -0.25 or b < -0.25:
            a, b, thresh = 1., 1., 0.
            note += ' (< -0.25: the protection, unchanged)'
        t = min(999.9, max(t_in, thresh + a * e + b * h))
        d_eta = abs(a_eta - 1.5)
        if e > 0 and thresh > 0:
            if a_eta < 2.5:
                ce = 1. + ev(F, 'aEtaEEH', t) + ev(F, 'bEtaEEH', t) * ev(F, 'cEtaEEH', a_eta)
            else:
                ce = 1. + ev(F, 'aEtaEEH', t) + 1.3 * ev(F, 'bEtaEEH', t) * ev(F, 'dEtaEEH', a_eta)
            ch = 1. + ev(F, 'aEtaEEH', t) + ev(F, 'bEtaEEH', t) * (0.04 + d_eta ** 4)
        else:
            ce = 1.
            if a_eta < 2.5:
                ch = 1. + ev(F, 'aEtaEH', t) + ev(F, 'bEtaEH', t) * ev(F, 'cEtaEH', a_eta)
            else:
                ch = 1. + ev(F, 'aEtaEH', t) + ev(F, 'bEtaEH', t) * ev(F, 'dEtaEH', a_eta)
    if e > 0 and thresh > 0:
        e = THRESH_E - THRESH_H + ce * a * e if h > 0 else THRESH_E + ce * a * e
    if h > 0 and thresh > 0:
        h = THRESH_H + ch * b * h
    if e < 0:
        e = ee
    if h < 0:
        h = hh
    return e, h, note + ('; eta corrections E %.3f H %.3f' % (ce, ch) if thresh > 0 else '')


def main():
    F = load(sys.argv[1])
    print('== calibFunctions_21_PFCand: PFEnergyCalibration::energyEmHad with the payload %s' % sys.argv[1])
    print('-- the %d formulas of the payload' % len(F))
    for k in sorted(F):
        print('   %-8s %s' % (k, F[k][1]))
    print('\n-- the energy functions against t [GeV] (a: ECAL, b: HCAL with ECAL, c: HCAL alone)')
    print('       t    aBarrel  bBarrel  cBarrel |  aEndcap  bEndcap  cEndcap')
    for t in (1, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 15, 20, 30, 50, 100, 200, 500):
        print('   %5.1f  %8.3f %8.3f %8.3f | %8.3f %8.3f %8.3f' %
              (t, ev(F, 'aB', t), ev(F, 'bB', t), ev(F, 'cB', t), ev(F, 'aE', t), ev(F, 'bE', t), ev(F, 'cE', t)))
    for k, what in (('cB', 'cBarrel'), ('cE', 'cEndcap'), ('aB', 'aBarrel'), ('aE', 'aEndcap')):
        t = 1.
        while ev(F, k, t) < -0.25 and t < 50.:
            t += 0.001
        print('   %s < -0.25 (the protection: no calibration) up to t = %.2f GeV' % (what, t))
    print('\n-- a hadron seen by the HCAL alone (a neutral hadron: t = its raw energy)')
    print('     raw E   |eta| 0.5   |eta| 1.2   |eta| 1.6   |eta| 2.0   |eta| 2.7')
    for h in (1, 1.5, 2, 2.5, 3, 5, 10, 20, 50, 100):
        print('   %7.1f' % h + ''.join('  %10.2f' % energy_em_had(F, -1., 0., h, eta)[1] for eta in (0.5, 1.2, 1.6, 2.0, 2.7)))
    print('\n-- a hadron with ECAL and HCAL energy, equal raw shares (t = e + h)')
    print('   raw e + h   |eta| 0.5 (e, h)        |eta| 2.0 (e, h)')
    for x in (2, 5, 10, 20, 50):
        e1, h1, _ = energy_em_had(F, -1., x / 2., x / 2., 0.5)
        e2, h2, _ = energy_em_had(F, -1., x / 2., x / 2., 2.0)
        print('   %9.1f   %6.2f (%5.2f, %5.2f)    %6.2f (%5.2f, %5.2f)' % (x, e1 + h1, e1, h1, e2 + h2, e2, h2))
    print('\n-- the two blocks of the b jet of chapter 21 (inputs: pfcands_21_PFCand.txt and chapter 20)')
    for name, t, e, h, eta in (('block 148: 5 tracks, 2 ECAL clusters, 1 HCAL cluster', 52.56, 3.39, 36.77, -1.5923),
                               ('block 4242: 2 tracks, 1 HCAL cluster', 28.37, 0., 29.11, -1.5234)):
        ec, hc, note = energy_em_had(F, t, e, h, eta)
        print('   %s: t %.2f, raw ECAL %.2f, raw HCAL %.2f, eta %.4f -> ECAL %.2f, HCAL %.2f, sum %.2f' %
              (name, t, e, h, eta, ec, hc, ec + hc))
        print('     %s' % note)
    if len(sys.argv) > 2:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
        from recoCommon import Event
        event = Event(sys.argv[2])  # kept alive: the collection belongs to it
        pf = event.get('vector<reco::PFCandidate>', 'particleFlow')
        print('\n-- the neutral hadrons of the event from an HCAL cluster without a track: the job against this code')
        n = bad = 0
        worst = 0.
        for p in pf:
            if p.particleId() != 5:
                continue
            eib = p.elementsInBlocks()
            if any(eib[k].first.get().elements()[eib[k].second].type() == 1 for k in range(eib.size())):
                continue
            e, h = p.rawEcalEnergy(), p.rawHcalEnergy() + p.rawHoEnergy()
            ec, hc, note = energy_em_had(F, -1., e, h, p.eta())
            job = p.ecalEnergy() + p.hcalEnergy() + p.hoEnergy()
            n += 1
            worst = max(worst, abs(ec + hc - job))
            bad += abs(ec + hc - job) > 0.01
            print('   eta %7.3f raw ECAL %5.2f HCAL %6.3f HO %5.3f -> job %7.3f, this code %7.3f | %s' %
                  (p.eta(), e, p.rawHcalEnergy(), p.rawHoEnergy(), job, ec + hc, note))
        print('   %d neutral hadrons, %d differ by more than 0.01 GeV (largest difference %.4f GeV)' % (n, bad, worst))


if __name__ == '__main__':
    main()
