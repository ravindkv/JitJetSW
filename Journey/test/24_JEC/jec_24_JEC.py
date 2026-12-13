#!/usr/bin/env python3
"""jec_24_JEC.py: the jet energy corrections of the event, level by level (chapter 24, FWLite).

    python3 jec_24_JEC.py step8_MINIAOD_24_JEC.root step7_RECO_15_CaloHit.root <payload prefix> ledger_24_JEC.txt \
        > jec_24_JEC.txt

Reads the PAT jets of the MiniAOD job of the chapter (patJets, patJetsPuppi: every CHS and PUPPI jet of the RECO file
above 5 GeV raw, with the factors of patJetCorrFactors and patJetCorrFactorsPuppi; slimmedJets, slimmedJetsPuppi), rho
and the vertices, the generator jets of the RECO file (ak4GenJetsNoNu; genParticles for our two jets) and the HLT jets
of chapter 14, and the payloads of the global tag as text (<prefix>_<level>_<label>.txt, written by
jecPayloads_24_JEC_cfg.py). For each level it prints what the payload says (formula, bins, ranges), evaluates it by
hand for our two jets, and checks the factors of PAT against the release's FactorizedJetCorrector on the text payloads.
The factor of a level is cumulative, as PAT stores it: jecFactor(level) / jecFactor('Uncorrected'); the factor of one
level alone is the ratio of two consecutive cumulative factors.
Also writes the ledger and jets_24_JEC.txt (the table read by jecPages_24_JEC.py).
"""
import math
import os
import sys

import ROOT

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
from recoCommon import Event, dr, signal_jets  # noqa: E402

ROOT.gROOT.SetBatch(True)
ROOT.gSystem.Load('libCondFormatsJetMETObjects')

LEVELS = {'AK4PFchs': ['L1FastJet', 'L2Relative', 'L3Absolute'], 'AK4PFPuppi': ['L2Relative', 'L3Absolute']}
COLL = {'AK4PFchs': 'patJets', 'AK4PFPuppi': 'patJetsPuppi'}
SLIM = {'AK4PFchs': 'slimmedJets', 'AK4PFPuppi': 'slimmedJetsPuppi'}
NAME = {'AK4PFchs': 'CHS', 'AK4PFPuppi': 'PUPPI'}


class Payload:
    """One level of one label, read from the text file as JetCorrectorParameters reads it."""

    def __init__(self, path):
        self.path = path
        head = open(path).readline().strip().strip('{}').split()
        nbin = int(head[0])
        self.binvars = head[1:1 + nbin]
        nvar = int(head[1 + nbin])
        self.vars = head[2 + nbin:2 + nbin + nvar]
        self.formula = head[2 + nbin + nvar]
        self.level = head[-1]
        self.rows = []
        for line in open(path).readlines()[1:]:
            v = line.split()
            if not v:
                continue
            lo, hi, npar = float(v[0]), float(v[1]), int(v[2])
            nums = [float(x) for x in v[3:3 + npar]]
            ranges = [(nums[2 * i], nums[2 * i + 1]) for i in range(nvar)]
            self.rows.append((lo, hi, ranges, nums[2 * nvar:]))

    def bin(self, eta):
        for k, (lo, hi, ranges, par) in enumerate(self.rows):
            if lo <= eta < hi:
                return k, lo, hi, ranges, par
        return None

    def describe(self, level):
        etas = sorted(set([r[0] for r in self.rows] + [r[1] for r in self.rows]))
        out = ['%s: bins in %s: %d (%.3f to %.3f); variables %s; formula %s' % (
            level, ','.join(self.binvars), len(self.rows), etas[0], etas[-1], ', '.join(self.vars), self.formula)]
        for i, v in enumerate(self.vars):
            los = [r[2][i][0] for r in self.rows]
            his = [r[2][i][1] for r in self.rows]
            out.append('      range of %s: lower edge %g to %g, upper edge %g to %g over the bins' % (
                v, min(los), max(los), min(his), max(his)))
        return out


def corrector(prefix, label, levels):
    v = ROOT.std.vector('JetCorrectorParameters')()
    for lev in levels:
        v.push_back(ROOT.JetCorrectorParameters('%s_%s_%s.txt' % (prefix, lev, label)))
    return ROOT.FactorizedJetCorrector(v)


def sub_corrections(corr, pt, eta, area, rho):
    corr.setJetEta(eta)
    corr.setJetPt(pt)
    corr.setJetA(area)
    corr.setRho(rho)
    return list(corr.getSubCorrections())


def clamp(x, rng):
    return min(max(x, rng[0]), rng[1])


def l1_by_hand(pl, pt, eta, area, rho):
    """L1FastJet of AK4PFchs: max(0.0001, 1 - (z/y) * ([1] * (x - [0]) * (1 + [2] * log(y/15)))), x = Rho, y = JetPt,
    z = JetA, each clamped to its range (SimpleJetCorrector::correction). Returns the factor, the offset and the bin."""
    k, lo, hi, ranges, par = pl.bin(eta)
    x = clamp(rho, ranges[0])
    y = clamp(pt, ranges[1])
    z = clamp(area, ranges[2])
    off_rel = (z / y) * (par[1] * (x - par[0]) * (1. + par[2] * math.log(y / 15.)))
    f = max(0.0001, 1. - off_rel)
    return f, pt * (1. - f), (k, lo, hi, ranges, par, x, y, z)


def raw(j):
    return j.correctedJet('Uncorrected')


def cum(j, level):
    return j.jecFactor(level) / j.jecFactor('Uncorrected')


def match(jets, g, rmax=0.4):
    best = None
    for j in jets:
        d = dr(j.eta(), j.phi(), g.eta(), g.phi())
        if d < rmax and (best is None or d < best[0]):
            best = (d, j)
    return best


def main():
    mini_path, reco_path, prefix, ledger_path = sys.argv[1:5]
    ev = Event(mini_path)
    reco = Event(reco_path)
    rho = ev.get('double', 'fixedGridRhoFastjetAll')[0]
    vtx = reco.get('vector<reco::Vertex>', 'offlinePrimaryVertices')  # read by patJetCorrFactors (useNPV), RECO file
    gen = signal_jets(reco)
    gjnn = reco.get('vector<reco::GenJet>', 'ak4GenJetsNoNu')
    slimgen = ev.get('vector<reco::GenJet>', 'slimmedGenJets')
    jets = {lab: ev.get('vector<pat::Jet>', COLL[lab]) for lab in LEVELS}
    slim = {lab: ev.get('vector<pat::Jet>', SLIM[lab]) for lab in LEVELS}
    recojets = {'AK4PFchs': reco.get('vector<reco::PFJet>', 'ak4PFJetsCHS'),
                'AK4PFPuppi': reco.get('vector<reco::PFJet>', 'ak4PFJetsPuppi')}
    gref = {name: match(gjnn, gen[name])[1] for name in ('b', 'bbar')}
    ours = {}
    for lab in LEVELS:
        for name in ('b', 'bbar'):
            m = match(jets[lab], gen[name])
            ours[(lab, name)] = m[1] if m else None

    print('== jec_24_JEC: the jet energy corrections of the event 1:1:1, the mixed event')
    print('rho (fixedGridRhoFastjetAll) %.3f GeV; %d offline vertices (offlinePrimaryVertices)' % (rho, vtx.size()))
    for name in ('b', 'bbar'):
        print('%-4s generator jet: ak4GenJetsNoNu pT %.2f eta %.3f (the reference of the response)' % (
            name, gref[name].pt(), gref[name].eta()))

    # ---------------------------------------------------------------------------------------------------------------
    print('\n-- 1. The PAT job and the payloads')
    for lab in LEVELS:
        js = jets[lab]
        print('   %-10s %s: %d jets (all %s jets of the RECO file, %d), levels %s, set %s' % (
            lab, COLL[lab], js.size(), recojets[lab].size() and ('ak4PFJetsCHS' if lab == 'AK4PFchs' else 'ak4PFJetsPuppi'),
            recojets[lab].size(), ', '.join(str(x) for x in js[0].availableJECLevels()),
            ', '.join(str(x) for x in js[0].availableJECSets())))
        same = all(abs(raw(a).pt() - b.pt()) < 1e-3 and abs(a.eta() - b.eta()) < 1e-4
                   for a, b in zip(sorted(js, key=lambda j: -raw(j).pt()), recojets[lab]))
        print('      raw jets of PAT = the RECO jets, in the same order of raw pT: %s' % same)
        s = slim[lab]
        print('      %s: %d jets, corrected pT %.2f to %.2f GeV (selectedPatJets%s: %s); levels %s, set %s' % (
            SLIM[lab], s.size(), min(j.pt() for j in s), max(j.pt() for j in s), '' if lab == 'AK4PFchs' else 'Puppi',
            'pt > 15' if lab == 'AK4PFchs' else 'pt > 10', ', '.join(str(x) for x in s[0].availableJECLevels()),
            ', '.join(str(x) for x in s[0].availableJECSets())))
    for lab in LEVELS:
        print('   the payloads of %s in the global tag (%s_<level>_%s.txt):' % (lab, os.path.basename(prefix), lab))
        for lev in ('L1FastJet', 'L1RC', 'L2Relative', 'L3Absolute', 'L2L3Residual'):
            path = '%s_%s_%s.txt' % (prefix, lev, lab)
            if os.path.exists(path):
                for line in Payload(path).describe(lev):
                    print('     ' + line)
            else:
                print('     %s: not in the collection' % lev)
        up = '%s_Uncertainty_%s.txt' % (prefix, lab)
        if os.path.exists(up):
            u = Payload(up)
            print('     Uncertainty: bins in %s: %d; per bin a table in %s' % (','.join(u.binvars), len(u.rows), u.vars[0]))

    # closure: PAT against the release's FactorizedJetCorrector on the text payloads
    print('   PAT against FactorizedJetCorrector on the text payloads (rho %.3f, the area of each jet):' % rho)
    for lab, levels in LEVELS.items():
        corr = corrector(prefix, lab, levels)
        dmax = 0.
        for j in jets[lab]:
            r = raw(j)
            sub = sub_corrections(corr, r.pt(), r.eta(), j.jetArea(), rho)
            for k, lev in enumerate(levels):
                dmax = max(dmax, abs(sub[k] - cum(j, lev)))
        print('     %-10s %d jets, largest difference of a cumulative factor %.1e' % (lab, jets[lab].size(), dmax))

    # ---------------------------------------------------------------------------------------------------------------
    print('\n-- 2. L1FastJet: the pileup offset (AK4PFchs)')
    pl1 = Payload('%s_L1FastJet_AK4PFchs.txt' % prefix)
    print('   formula %s; x = Rho, y = JetPt (raw), z = JetA; each clamped to its range' % pl1.formula)
    for name in ('b', 'bbar'):
        j = ours[('AK4PFchs', name)]
        r = raw(j)
        f, off, (k, lo, hi, ranges, par, x, y, z) = l1_by_hand(pl1, r.pt(), r.eta(), j.jetArea(), rho)
        print('   %-4s CHS jet: raw pT %.2f eta %.3f area %.4f; bin %d (%.3f to %.3f): p0 %.4f p1 %.4f p2 %.4f; ranges Rho '
              '%g-%g, JetPt %g-%g, JetA %g-%g' % (name, r.pt(), r.eta(), j.jetArea(), k, lo, hi, par[0], par[1], par[2],
                                                 ranges[0][0], ranges[0][1], ranges[1][0], ranges[1][1], ranges[2][0],
                                                 ranges[2][1]))
        print('        offset = A p1 (rho - p0) (1 + p2 ln(pT/15)) = %.4f x %.4f x (%.3f - %.4f) x (1 + %.4f x %.4f) = %.2f GeV; '
              'rho A = %.2f GeV; factor 1 - offset/pT = %.4f (by hand) %.4f (PAT); pT after L1 %.2f' % (
                  z, par[1], x, par[0], par[2], math.log(y / 15.), off, rho * j.jetArea(), f, cum(j, 'L1FastJet'),
                  r.pt() * cum(j, 'L1FastJet')))
        for rr in (0., 20., 39.565, 70., 120., 150.):
            print('        at rho %6.2f: offset %.2f GeV' % (rr, l1_by_hand(pl1, r.pt(), r.eta(), j.jetArea(), rr)[1]))
    js = jets['AK4PFchs']
    tot_raw = sum(raw(j).pt() for j in js)
    tot_l1 = sum(raw(j).pt() * cum(j, 'L1FastJet') for j in js)
    e_raw = sum(raw(j).energy() for j in js)
    e_l1 = sum(raw(j).energy() * cum(j, 'L1FastJet') for j in js)
    floor = [j for j in js if cum(j, 'L1FastJet') < 0.00011]
    hf = [j for j in js if abs(j.eta()) > 3.]
    e_hf = sum(raw(j).energy() * (1. - cum(j, 'L1FastJet')) for j in hf)
    print('   all %d CHS jets: raw sum pT %.1f, after L1 %.1f (offset %.1f GeV); energy %.1f -> %.1f (%.1f GeV removed)' % (
        js.size(), tot_raw, tot_l1, tot_raw - tot_l1, e_raw, e_l1, e_raw - e_l1))
    print('      of the energy removed, %.1f GeV in the %d jets beyond abs(eta) = 3 (%.1f GeV in those below 20 GeV raw)' % (
        e_hf, len(hf), sum(raw(j).energy() * (1. - cum(j, 'L1FastJet')) for j in hf if raw(j).pt() < 20)))
    print('      sum of rho A over the jets %.1f GeV; %d jets at the floor 0.0001 (offset larger than the jet), %.1f GeV raw' % (
        sum(rho * j.jetArea() for j in js), len(floor), sum(raw(j).pt() for j in floor)))
    for thr in (10., 15., 20., 30.):
        print('      jets above %2.0f GeV: raw %3d, after L1 %3d, after L1L2L3 %3d' % (
            thr, sum(1 for j in js if raw(j).pt() > thr), sum(1 for j in js if raw(j).pt() * cum(j, 'L1FastJet') > thr),
            sum(1 for j in js if j.pt() > thr)))
    fl = sorted(cum(j, 'L1FastJet') for j in js if raw(j).pt() > 20)
    print('      L1 factor of the %d jets above 20 GeV raw: %.3f to %.3f' % (len(fl), fl[0], fl[-1]))
    pl1p = Payload('%s_L1FastJet_AK4PFPuppi.txt' % prefix)
    print('   L1FastJet of AK4PFPuppi in the global tag: formula "%s", %d bin; not asked by patJetCorrFactorsPuppi' % (
        pl1p.formula, len(pl1p.rows)))
    print('   L1RC of AK4PFchs (random cones): formula %s; not asked by PAT' % Payload('%s_L1RC_AK4PFchs.txt' % prefix).formula)

    # ---------------------------------------------------------------------------------------------------------------
    print('\n-- 3. L2Relative and L3Absolute: the response (AK4PFchs)')
    pl2 = Payload('%s_L2Relative_AK4PFchs.txt' % prefix)
    print('   formula %s; x = JetPt after the previous levels, clamped to its range' % pl2.formula)
    print('   L3Absolute: formula "%s" (= 1), L2L3Residual: formula "%s" (data only; not asked by PAT for simulation)' % (
        Payload('%s_L3Absolute_AK4PFchs.txt' % prefix).formula, Payload('%s_L2L3Residual_AK4PFchs.txt' % prefix).formula))
    for name in ('b', 'bbar'):
        j = ours[('AK4PFchs', name)]
        r = raw(j)
        k, lo, hi, ranges, par = pl2.bin(r.eta())
        ptl1 = r.pt() * cum(j, 'L1FastJet')
        l2 = cum(j, 'L2Relative') / cum(j, 'L1FastJet')
        print('   %-4s CHS jet: bin %d (%.3f to %.3f), JetPt range %.2f to %.2f, constant %.4f below %.1f GeV; evaluated at %.2f '
              'GeV (after L1)%s: L2 alone %.4f, L3 alone %.4f' % (
                  name, k, lo, hi, ranges[0][0], ranges[0][1], par[9], par[10], ptl1,
                  ' -> clamped to %.2f' % clamp(ptl1, ranges[0]) if clamp(ptl1, ranges[0]) != ptl1 else '', l2,
                  cum(j, 'L3Absolute') / cum(j, 'L2Relative')))
        g = gref[name]
        print('        raw %.2f -> L1 %.2f -> L2 %.2f -> L3 %.2f GeV; total factor %.4f; response to ak4GenJetsNoNu (%.2f): '
              'raw %.3f, after L1 %.3f, corrected %.3f' % (
                  r.pt(), ptl1, r.pt() * cum(j, 'L2Relative'), j.pt(), cum(j, 'L3Absolute'), g.pt(), r.pt() / g.pt(),
                  ptl1 / g.pt(), j.pt() / g.pt()))
    l2s = sorted(cum(j, 'L2Relative') / cum(j, 'L1FastJet') for j in js if raw(j).pt() > 20)
    print('   L2 alone of the %d CHS jets above 20 GeV raw: %.3f to %.3f' % (len(l2s), l2s[0], l2s[-1]))
    jmax = max((j for j in js if raw(j).pt() > 20), key=lambda j: cum(j, 'L2Relative') / cum(j, 'L1FastJet'))
    print('      the largest: raw %.2f eta %.3f, %.2f GeV after L1 (the constant of its bin below its threshold), '
          'corrected %.2f' % (raw(jmax).pt(), jmax.eta(), raw(jmax).pt() * cum(jmax, 'L1FastJet'), jmax.pt()))
    e_cor = sum(j.energy() for j in js)
    print('   all CHS jets: energy after L1 %.1f -> after L2L3 %.1f (%.1f GeV added); sum pT %.1f -> %.1f' % (
        e_l1, e_cor, e_cor - e_l1, tot_l1, sum(j.pt() for j in js)))

    # ---------------------------------------------------------------------------------------------------------------
    print('\n-- 4. PUPPI jets (AK4PFPuppi): L2Relative and L3Absolute only')
    pl2p = Payload('%s_L2Relative_AK4PFPuppi.txt' % prefix)
    for name in ('b', 'bbar'):
        j = ours[('AK4PFPuppi', name)]
        r = raw(j)
        k, lo, hi, ranges, par = pl2p.bin(r.eta())
        g = gref[name]
        print('   %-4s PUPPI jet: raw pT %.2f eta %.3f area %.4f; bin %d (%.3f to %.3f), JetPt range %.2f to %.2f: L2 %.4f, '
              'L3 %.4f -> %.2f GeV; response raw %.3f, corrected %.3f' % (
                  name, r.pt(), r.eta(), j.jetArea(), k, lo, hi, ranges[0][0], ranges[0][1], cum(j, 'L2Relative'),
                  cum(j, 'L3Absolute') / cum(j, 'L2Relative'), j.pt(), r.pt() / g.pt(), j.pt() / g.pt()))
        cj = ours[('AK4PFchs', name)]
        rc = raw(cj)
        sub = sub_corrections(corrector(prefix, 'AK4PFPuppi', ['L2Relative']), rc.pt(), rc.eta(), cj.jetArea(), rho)
        print('        the PUPPI L2 at the raw pT of the CHS jet (%.2f GeV): %.4f; the CHS L2 alone at the PUPPI raw pT: %.4f' % (
            rc.pt(), sub[0], sub_corrections(corrector(prefix, 'AK4PFchs', ['L2Relative']), r.pt(), r.eta(),
                                             j.jetArea(), rho)[0]))
    jp = jets['AK4PFPuppi']
    print('   all %d PUPPI jets: raw sum pT %.1f -> %.1f; energy %.1f -> %.1f (%.1f GeV added)' % (
        jp.size(), sum(raw(j).pt() for j in jp), sum(j.pt() for j in jp), sum(raw(j).energy() for j in jp),
        sum(j.energy() for j in jp), sum(j.energy() - raw(j).energy() for j in jp)))
    for j in sorted(jp, key=lambda x: -x.pt()):
        m = match(gjnn, j)
        print('      PUPPI jet raw %6.2f eta %6.3f -> %6.2f (L2 %.3f)  %s' % (
            raw(j).pt(), j.eta(), j.pt(), cum(j, 'L2Relative'),
            'ak4GenJetsNoNu %.2f' % m[1].pt() if m else 'no generator jet'))

    # ---------------------------------------------------------------------------------------------------------------
    print('\n-- 5. The jets after the corrections; the uncertainty; the HLT corrections of chapter 14')
    for lab in LEVELS:
        js_ = jets[lab]
        print('   %s jets above 30 GeV: raw %d, corrected %d; of the corrected, without a generator jet within 0.4: %d' % (
            NAME[lab], sum(1 for j in js_ if raw(j).pt() > 30), sum(1 for j in js_ if j.pt() > 30),
            sum(1 for j in js_ if j.pt() > 30 and not match(gjnn, j))))
        for j in sorted(js_, key=lambda x: -x.pt())[:8]:
            m = match(gjnn, j)
            print('      %-5s raw %6.2f eta %6.3f area %.3f  L1 %.3f  L2L3 %.3f  -> %6.2f   %s' % (
                NAME[lab], raw(j).pt(), j.eta(), j.jetArea(), cum(j, 'L1FastJet') if lab == 'AK4PFchs' else 1.,
                cum(j, 'L3Absolute') / (cum(j, 'L1FastJet') if lab == 'AK4PFchs' else 1.), j.pt(),
                'ak4GenJetsNoNu %.2f (corrected/gen %.3f)' % (m[1].pt(), j.pt() / m[1].pt()) if m else 'no generator jet'))
    for lab in LEVELS:
        u = ROOT.JetCorrectionUncertainty(ROOT.JetCorrectorParameters('%s_Uncertainty_%s.txt' % (prefix, lab)))
        for name in ('b', 'bbar'):
            j = ours[(lab, name)]
            u.setJetEta(j.eta())
            u.setJetPt(j.pt())
            up = u.getUncertainty(True)
            print('   uncertainty of the %-5s %-4s jet (Uncertainty payload, at the corrected pT %.2f, eta %.3f): +-%.4f '
                  '(%.2f GeV)' % (NAME[lab], name, j.pt(), j.eta(), up, up * j.pt()))
    hlt_raw = reco.get('vector<reco::PFJet>', 'hltAK4PFJets')
    hlt_cor = reco.get('vector<reco::PFJet>', 'hltAK4PFJetsCorrected')
    for name in ('b', 'bbar'):
        mr = match(hlt_raw, gen[name])
        mc = match(hlt_cor, gen[name])
        if mr and mc:
            print('   HLT (chapter 14) %-4s jet: raw %.2f -> corrected %.2f (factor %.4f; AK4PFHLT); offline CHS %.2f -> %.2f, '
                  'PUPPI %.2f -> %.2f' % (name, mr[1].pt(), mc[1].pt(), mc[1].pt() / mr[1].pt(),
                                         raw(ours[('AK4PFchs', name)]).pt(), ours[('AK4PFchs', name)].pt(),
                                         raw(ours[('AK4PFPuppi', name)]).pt(), ours[('AK4PFPuppi', name)].pt()))
    print('   slimmedGenJets (ak4GenJetsNoNu above 8 GeV): %d jets; b %.2f, bbar %.2f' % (
        slimgen.size(), match(slimgen, gen['b'])[1].pt(), match(slimgen, gen['bbar'])[1].pt()))

    # ---------------------------------------------------------------------------------------------------------------
    with open(ledger_path, 'w') as F:
        F.write('== ledger_24_JEC: the jet energy corrections of the event 1:1:1 (PAT, global tag payloads)\n')
        F.write('\n-- 1. Energy: what the corrections remove and add, all jets of patJets / patJetsPuppi [GeV]\n')
        F.write('   %-6s %5s | %10s %10s %10s | %10s %10s\n' % ('jets', 'n', 'E raw', 'E L1', 'E L1L2L3', 'L1', 'L2L3'))
        F.write('   %-6s %5d | %10.1f %10.1f %10.1f | %+10.1f %+10.1f\n' % ('CHS', js.size(), e_raw, e_l1, e_cor,
                                                                          e_l1 - e_raw, e_cor - e_l1))
        e_rp = sum(raw(j).energy() for j in jp)
        e_cp = sum(j.energy() for j in jp)
        F.write('   %-6s %5d | %10.1f %10s %10.1f | %10s %+10.1f\n' % ('PUPPI', jp.size(), e_rp, '-', e_cp, '-', e_cp - e_rp))
        F.write('\n-- 2. Found: our two jets, raw -> L1 -> L2 -> L3 [GeV pT] and the response to ak4GenJetsNoNu\n')
        for name in ('b', 'bbar'):
            g = gref[name]
            j = ours[('AK4PFchs', name)]
            r = raw(j).pt()
            F.write('   %-4s gen %.2f | CHS %.2f -> %.2f -> %.2f -> %.2f (%.3f -> %.3f) | ' % (
                name, g.pt(), r, r * cum(j, 'L1FastJet'), r * cum(j, 'L2Relative'), j.pt(), r / g.pt(), j.pt() / g.pt()))
            j = ours[('AK4PFPuppi', name)]
            r = raw(j).pt()
            F.write('PUPPI %.2f -> %.2f -> %.2f (%.3f -> %.3f)\n' % (r, r * cum(j, 'L2Relative'), j.pt(), r / g.pt(),
                                                                     j.pt() / g.pt()))
        F.write('## ledger rho=%.3f chs_b=%.2f chs_bbar=%.2f puppi_b=%.2f puppi_bbar=%.2f\n' % (
            rho, ours[('AK4PFchs', 'b')].pt(), ours[('AK4PFchs', 'bbar')].pt(), ours[('AK4PFPuppi', 'b')].pt(),
            ours[('AK4PFPuppi', 'bbar')].pt()))
    with open(os.path.join(os.path.dirname(ledger_path) or '.', 'jets_24_JEC.txt'), 'w') as F:
        F.write('# R rho\nR %.4f\n' % rho)
        F.write('# J label index rawpt eta phi area fL1 fL2 fL3 pt genpt signal(b/bbar/-)\n')
        for lab in LEVELS:
            for k, j in enumerate(jets[lab]):
                m = match(gjnn, j)
                tag = [n for n in ('b', 'bbar') if ours[(lab, n)] is not None and
                       abs(ours[(lab, n)].pt() - j.pt()) < 1e-6 and abs(ours[(lab, n)].eta() - j.eta()) < 1e-6]
                f1 = cum(j, 'L1FastJet') if lab == 'AK4PFchs' else 1.
                F.write('J %s %d %.4f %.4f %.4f %.4f %.6f %.6f %.6f %.4f %.4f %s\n' % (
                    lab, k, raw(j).pt(), j.eta(), j.phi(), j.jetArea(), f1, cum(j, 'L2Relative'), cum(j, 'L3Absolute'),
                    j.pt(), m[1].pt() if m else -1, tag[0] if tag else '-'))
        F.write('# G ak4GenJetsNoNu pt eta phi signal\n')
        for g in gjnn:
            if g.pt() > 10:
                tag = [n for n in ('b', 'bbar') if abs(gref[n].pt() - g.pt()) < 1e-6]
                F.write('G %.4f %.4f %.4f %s\n' % (g.pt(), g.eta(), g.phi(), tag[0] if tag else '-'))
        for name in ('b', 'bbar'):
            mr = match(hlt_raw, gen[name])
            mc = match(hlt_cor, gen[name])
            if mr and mc:
                F.write('H %s %.4f %.4f\n' % (name, mr[1].pt(), mc[1].pt()))


if __name__ == '__main__':
    main()
