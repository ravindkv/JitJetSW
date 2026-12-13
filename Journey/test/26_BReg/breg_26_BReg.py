#!/usr/bin/env python3
"""breg_26_BReg.py: the numbers of chapter 26 (BReg), the flavour-aware jet energy regression of UParT and ParticleNet.

    python3 breg_26_BReg.py <step8_MINIAOD_24_JEC.root> <step7_RECO_15_CaloHit.root> <ledger_26_BReg.txt> \
        <jets_26_BReg.txt> > breg_26_BReg.txt

The regression is made by the PAT job of chapter 24 together with the b tagging of chapter 25: the networks have, besides
their class probabilities, four outputs that are factors on the raw jet pT, stored as discriminators of the jets:
ptcorr (the visible pT, no neutrinos), ptnu (the neutrinos, on top of ptcorr), ptreslow and ptreshigh (the 16 % and 84 %
quantiles of ptcorr). Sections:
  0  the truth: the b quarks, the generator jets with and without neutrinos, the neutrinos of the event, the B- and its
     products in and out of the jet cone, genMetTrue
  1  what the jet is missing (subsection 26.3.1): raw, JEC (chapter 24) and the two generator jets, for our two jets
  2  the regression (subsection 26.3.2): the four outputs of every network for every jet
  3  the numbers of our two jets (subsection 26.3.3): the pT and the energy after each correction against the truth
  4  all jets: the response of the JEC and of the regression to their generator jets
The ledger: the energy each correction adds to our two jets, against the true neutrino.
The table jets_26_BReg.txt (for bregPages_26_BReg.py): the jets with their factors, the generator jets, the neutrino and
the stable particles of the b generator jet.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
from recoCommon import Event, dr, signal_jets  # noqa: E402

NU = (12, 14, 16)
TAGS = [('UParT', 'pfUnifiedParticleTransformerAK4JetTags'), ('UParT V1', 'pfUnifiedParticleTransformerAK4V1JetTags'),
        ('PNet', 'pfParticleNetFromMiniAODAK4PuppiCentralJetTags'),
        ('PNet fwd', 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags')]
OUTS = ('ptcorr', 'ptnu', 'ptreslow', 'ptreshigh')


def out(j, tag):
    return {o: j.bDiscriminator('%s:%s' % (tag, o)) for o in OUTS}


def nearest(jets, eta, phi, rmax=0.2):
    best = min(jets, key=lambda g: dr(g.eta(), g.phi(), eta, phi)) if len(jets) else None
    if best is None or dr(best.eta(), best.phi(), eta, phi) > rmax:
        return None
    return best


def stable_descendants(p, acc):
    if p.status() == 1:
        acc.append(p)
        return acc
    for i in range(p.numberOfDaughters()):
        stable_descendants(p.daughter(i), acc)
    return acc


def main():
    mini_path, reco_path, ledger_path, table_path = sys.argv[1:5]
    mini = Event(mini_path, '1:1:1')
    reco = Event(reco_path, '1:1:1')
    jets = mini.get('std::vector<pat::Jet>', 'slimmedJetsPuppi')
    chs = mini.get('std::vector<pat::Jet>', 'slimmedJets')
    gen = reco.get('vector<reco::GenJet>', 'ak4GenJets')
    gennonu = reco.get('vector<reco::GenJet>', 'ak4GenJetsNoNu')
    gps = reco.get('vector<reco::GenParticle>', 'genParticles')
    sig = signal_jets(reco)
    print('== breg_26_BReg: the jet energy regression of the event 1:1:1 (slimmedJetsPuppi of the MiniAOD of chapter 24)')

    # ---- 0. the truth
    print('\n-- 0. The truth')
    quarks = {('b' if p.pdgId() == 5 else 'bbar'): p for p in gps if abs(p.pdgId()) == 5 and p.status() == 23}
    G = {}
    for name in ('b', 'bbar'):
        q, gj = quarks[name], sig[name]
        gn = nearest(gennonu, gj.eta(), gj.phi())
        nus = [gj.daughter(i) for i in range(gj.numberOfDaughters()) if abs(gj.daughter(i).pdgId()) in NU]
        G[name] = dict(q=q, gj=gj, gn=gn)
        print('   %-4s quark (status 23): pT %.2f eta %.3f phi %.3f | ak4GenJets pT %.2f eta %.3f phi %.3f E %.2f, %d particles, '
              '%d neutrinos | ak4GenJetsNoNu pT %.2f E %.2f' % (name, q.pt(), q.eta(), q.phi(), gj.pt(), gj.eta(), gj.phi(),
                                                                 gj.energy(), gj.numberOfDaughters(), len(nus), gn.pt(), gn.energy()))
    nus = [p for p in gps if p.status() == 1 and abs(p.pdgId()) in NU]
    print('   stable neutrinos in genParticles (the signal): %d' % len(nus))
    for n in nus:
        m = n.mother(0)
        while m and abs(m.pdgId()) in NU:
            m = m.mother(0)
        print('      pdgId %d pT %.2f eta %.3f phi %.3f E %.2f, from %d; dR to the b generator jet %.3f'
              % (n.pdgId(), n.pt(), n.eta(), n.phi(), n.energy(), m.pdgId() if m else 0,
                 dr(n.eta(), n.phi(), G['b']['gj'].eta(), G['b']['gj'].phi())))
    nu = max(nus, key=lambda n: n.pt())
    met = reco.get('vector<reco::GenMET>', 'genMetTrue')[0]
    print('   genMetTrue: pT %.2f phi %.3f' % (met.pt(), met.phi()))
    bm = [p for p in gps if p.pdgId() == -521 and p.numberOfDaughters() > 0 and all(abs(p.daughter(i).pdgId()) != 521 for i in range(p.numberOfDaughters()))]
    if bm:
        B = bm[0]
        prods = stable_descendants(B, [])
        gb = G['b']['gj']
        inside = [p for p in prods if dr(p.eta(), p.phi(), gb.eta(), gb.phi()) < 0.4]
        vis_in = sum(p.pt() for p in inside if abs(p.pdgId()) not in NU)
        print('   B- pT %.2f E %.2f: %d stable products, %d within dR 0.4 of the b generator jet; visible pT sum inside %.2f'
              % (B.pt(), B.energy(), len(prods), len(inside), vis_in))
        for p in sorted(prods, key=lambda p: -p.pt()):
            print('      pdgId %5d pT %6.2f eta %.3f phi %.3f dR %.3f' % (p.pdgId(), p.pt(), p.eta(), p.phi(),
                                                                       dr(p.eta(), p.phi(), gb.eta(), gb.phi())))
    # the generator jet with neutrinos minus the one without: the neutrino, vectorially
    for name in ('b', 'bbar'):
        gj, gn = G[name]['gj'], G[name]['gn']
        dpx, dpy = gj.px() - gn.px(), gj.py() - gn.py()
        print('   %s: ak4GenJets - ak4GenJetsNoNu: pT %.2f - %.2f = %.2f (the vector difference %.2f), E %.2f'
              % (name, gj.pt(), gn.pt(), gj.pt() - gn.pt(), math.hypot(dpx, dpy), gj.energy() - gn.energy()))

    # ---- the PUPPI jets with their factors
    rows = []
    for i, j in enumerate(jets):
        raw = j.correctedJet('Uncorrected')
        r = dict(i=i, pt=j.pt(), eta=j.eta(), phi=j.phi(), e=j.energy(), raw=raw.pt(), rawe=raw.energy(),
                 hf=j.hadronFlavour(), pf=j.partonFlavour(),
                 bvsall=j.bDiscriminator('pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll'))
        for name, tag in TAGS:
            r[name] = out(j, tag)
        gn = nearest(gennonu, j.eta(), j.phi())
        gw = nearest(gen, j.eta(), j.phi())
        r['gn'] = gn.pt() if gn else -1.
        r['gw'] = gw.pt() if gw else -1.
        r['tag'] = ''
        for name in ('b', 'bbar'):
            if dr(j.eta(), j.phi(), G[name]['gj'].eta(), G[name]['gj'].phi()) < 0.2:
                r['tag'] = name
        # the factor NanoAOD would use for ParticleNet: central below |eta| 2.5, forward above
        r['PNet nano'] = r['PNet'] if abs(j.eta()) < 2.5 else r['PNet fwd']
        rows.append(r)
    J = {r['tag']: r for r in rows if r['tag']}

    # ---- 1. what the jet is missing
    print('\n-- 1. What the jet is missing (raw, JEC of chapter 24, the generator jets with and without neutrinos)')
    for name in ('b', 'bbar'):
        r = J[name]
        gn, gw = G[name]['gn'].pt(), G[name]['gj'].pt()
        print('   %-4s raw PUPPI %.2f (%.3f of NoNu, %.3f of with nu); JEC %.2f (%.3f, %.3f); NoNu %.2f, with nu %.2f; '
              'raw -> NoNu %.2f GeV, NoNu -> with nu %.2f GeV'
              % (name, r['raw'], r['raw'] / gn, r['raw'] / gw, r['pt'], r['pt'] / gn, r['pt'] / gw, gn, gw, gn - r['raw'],
                 gw - gn))
    for j in chs:
        for name in ('b', 'bbar'):
            if dr(j.eta(), j.phi(), G[name]['gj'].eta(), G[name]['gj'].phi()) < 0.2:
                o = out(j, 'pfParticleNetFromMiniAODAK4CHSCentralJetTags')
                raw = j.correctedJet('Uncorrected').pt()
                print('   %-4s CHS (slimmedJets): raw %.2f, JEC %.2f; ParticleNet CHS ptcorr %.4f ptnu %.4f -> %.2f, %.2f'
                      % (name, raw, j.pt(), o['ptcorr'], o['ptnu'], raw * o['ptcorr'], raw * o['ptcorr'] * o['ptnu']))

    # ---- 2. the regression outputs of every jet
    print('\n-- 2. The regression: the four outputs of each network (factors on the raw pT), every jet of slimmedJetsPuppi')
    print('   jet   raw pT    eta  hadFl | network   ptcorr    ptnu  ptreslow ptreshigh | (q84-q16)/2  /ptcorr')
    for r in rows:
        for name, _ in TAGS:
            o = r[name]
            half = 0.5 * (o['ptreshigh'] - o['ptreslow'])
            print('   %d %8.2f %6.3f %3d  | %-8s %8.4f %8.4f %8.4f %8.4f | %8.4f %8.4f %s'
                  % (r['i'], r['raw'], r['eta'], r['hf'], name, o['ptcorr'], o['ptnu'], o['ptreslow'], o['ptreshigh'],
                     half, half / o['ptcorr'] if o['ptcorr'] > 0 else -1, r['tag']))

    # ---- 3. our two jets
    print('\n-- 3. The numbers of our two jets: pT [GeV] after each correction and the response to the generator jets')
    for name in ('b', 'bbar'):
        r = J[name]
        gn, gw = G[name]['gn'].pt(), G[name]['gj'].pt()
        print('   %s jet (eta %.3f): generator NoNu %.2f, with nu %.2f; raw %.2f' % (name, r['eta'], gn, gw, r['raw']))
        print('      JEC (L2L3, chapter 24)      %7.2f   %.3f of NoNu  %.3f of with nu' % (r['pt'], r['pt'] / gn, r['pt'] / gw))
        for net in ('UParT', 'UParT V1', 'PNet', 'PNet fwd'):
            o = r[net]
            if o['ptcorr'] <= 0:
                print('      %-9s no regression (ptcorr %.1f)' % (net, o['ptcorr']))
                continue
            vis, full = r['raw'] * o['ptcorr'], r['raw'] * o['ptcorr'] * o['ptnu']
            lo, hi = r['raw'] * o['ptreslow'], r['raw'] * o['ptreshigh']
            print('      %-9s visible %7.2f   %.3f of NoNu (16-84%%: %.2f-%.2f) | with nu %7.2f   %.3f of with nu'
                  % (net, vis, vis / gn, lo, hi, full, full / gw))
    # the energy: the regression is a factor on pT; NanoAOD users scale the four-vector
    led = []
    print('\n   the energy, scaling the four-vector of the JEC jet by the ratio of pT (eta, phi and mass/pT kept):')
    for name in ('b', 'bbar'):
        r = J[name]
        best = 'UParT' if r['UParT']['ptcorr'] > 0 else 'PNet nano'
        o = r[best]
        full = r['raw'] * o['ptcorr'] * o['ptnu']
        vis = r['raw'] * o['ptcorr']
        e_full, e_vis = r['e'] * full / r['pt'], r['e'] * vis / r['pt']
        gj, gn = G[name]['gj'], G[name]['gn']
        print('   %-4s E: JEC %.2f, visible (%s) %.2f, with nu %.2f; generator NoNu %.2f, with nu %.2f'
              % (name, r['e'], best, e_vis, e_full, gn.energy(), gj.energy()))
        led.append((name, best, r, vis, full, e_vis, e_full, gn, gj))

    # ---- 4. all jets
    print('\n-- 4. All jets: response to the matched ak4GenJetsNoNu (dR < 0.2) after JEC and after the visible regression')
    print('   jet  raw pT    eta  hadFl  genNoNu   JEC/gen  UParT/gen  PNet/gen (central or forward)')
    for r in rows:
        if r['gn'] <= 0:
            print('   %d %7.2f %6.3f %3d   no generator jet within dR 0.2' % (r['i'], r['raw'], r['eta'], r['hf']))
            continue
        u = r['raw'] * r['UParT']['ptcorr'] / r['gn'] if r['UParT']['ptcorr'] > 0 else -1
        p = r['raw'] * r['PNet nano']['ptcorr'] / r['gn']
        print('   %d %7.2f %6.3f %3d  %7.2f    %.3f     %6.3f     %.3f %s' % (r['i'], r['raw'], r['eta'], r['hf'], r['gn'],
                                                                           r['pt'] / r['gn'], u, p, r['tag']))

    # ---- ledger
    with open(ledger_path, 'w') as L:
        L.write('== ledger_26_BReg: the jet energy regression of the event 1:1:1 (slimmedJetsPuppi of the MiniAOD of chapter 24)\n\n')
        L.write('-- 1. Energy: what the regression adds to our two jets [GeV], against the JEC of chapter 24 and the truth\n')
        L.write('   jet   network     E JEC   E visible  E with nu |  pT JEC  pT visible  pT with nu | gen NoNu E/pT   gen with nu E/pT\n')
        for name, best, r, vis, full, e_vis, e_full, gn, gj in led:
            L.write('   %-4s  %-9s %8.2f  %8.2f  %8.2f  | %7.2f  %8.2f  %8.2f  | %7.2f %6.2f   %7.2f %6.2f\n'
                    % (name, best, r['e'], e_vis, e_full, r['pt'], vis, full, gn.energy(), gn.pt(), gj.energy(), gj.pt()))
        L.write('   added to the b jet: %+.2f GeV of energy (%+.2f of pT) over the JEC; the true neutrino: E %.2f, pT %.2f\n'
                % (led[0][6] - led[0][2]['e'], led[0][4] - led[0][2]['pt'], nu.energy(), nu.pt()))
        L.write('\n-- 2. Found: the response of our two jets to their generator jets\n')
        for name, best, r, vis, full, e_vis, e_full, gn, gj in led:
            L.write('   %-4s JEC %.3f of NoNu, %.3f of with nu | %s visible %.3f of NoNu, with nu %.3f of with nu\n'
                    % (name, r['pt'] / gn.pt(), r['pt'] / gj.pt(), best, vis / gn.pt(), full / gj.pt()))
        b = led[0]
        L.write('## ledger b_jec=%.2f b_vis=%.2f b_full=%.2f b_gen_nonu=%.2f b_gen=%.2f nu_pt=%.2f\n'
                % (b[2]['pt'], b[3], b[4], b[7].pt(), b[8].pt(), nu.pt()))

    # ---- the table of the pages
    with open(table_path, 'w') as T:
        T.write('# J i raw pt eta phi hf bvsall gennonu genwith tag | ptcorr ptnu reslow reshigh for UParT, UParT V1, PNet (as NanoAOD)\n')
        for r in rows:
            vals = []
            for net in ('UParT', 'UParT V1', 'PNet nano'):
                vals += [r[net][o] for o in OUTS]
            T.write('J %d %.3f %.3f %.4f %.4f %d %.4f %.3f %.3f %s %s\n' % (r['i'], r['raw'], r['pt'], r['eta'], r['phi'], r['hf'],
                    r['bvsall'], r['gn'], r['gw'], r['tag'] or '-', ' '.join('%.4f' % v for v in vals)))
        for name in ('b', 'bbar'):
            gj, gn = G[name]['gj'], G[name]['gn']
            T.write('G %s %.3f %.4f %.4f %.3f %.4f %.4f\n' % (name, gj.pt(), gj.eta(), gj.phi(), gn.pt(), gn.eta(), gn.phi()))
        T.write('N %.3f %.4f %.4f %.3f\n' % (nu.pt(), nu.eta(), nu.phi(), nu.energy()))
        gb = G['b']['gj']
        for i in range(gb.numberOfDaughters()):
            d = gb.daughter(i)
            T.write('P %d %.3f %.4f %.4f\n' % (d.pdgId(), d.pt(), d.eta(), d.phi()))


if __name__ == '__main__':
    main()
