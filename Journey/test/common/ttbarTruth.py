#!/usr/bin/env python3
# ttbarTruth.py: the truth of the all-hadronic ttbar event of the TTbar journey (chapter 30_TTbar): the top quarks, the
# W bosons and the six quarks of their decays, t -> W+ b -> q qbar' b and tbar -> W- bbar -> q qbar' bbar, read from the
# genParticles of a generator file of test/TTbar/.
#
#   python3 ttbarTruth.py <GEN file> [--event 1:1:1] [--resolved] [--clean]
#
# prints the tops, the W bosons and the six quarks (first copy = as the hard process made them, last copy = after the
# showers, before the hadronisation), their masses, and with --resolved whether the event is "resolved": the six
# hard-process quarks have pT > PTMIN, |eta| < ETAMAX and are at least DRMIN apart from each other (exit status 0 if
# resolved, 3 if not), the condition under which the event of the TTbar journey is chosen (TTbar/01_ME/run_01_ME.sh).
# With --clean (a file of the full generator, every Pythia stage on) whether every quark makes its own jet: the nearest
# anti-kT 0.4 jet of the stable particles without neutrinos (fastjet) within dR < DRMIN of the quark (the last copy before
# its final-state radiation) is not the jet of another quark and carries CLEAN_LO..CLEAN_HI of the quark's pT (no hard
# radiation out of the jet, no large neutrino loss). Exit status 0 if clean, 3 if not (the resolved test belongs to the
# file of the matrix element, 01_ME: in a full generator file the hard-process copies are boosted by the showers).
#
# As a module: six_quarks(genParticles, copy='first'|'last') returns a dict
#   {'t', 'tbar', 'W+', 'W-', 'b', 'bbar', 'q+', 'qbar+', 'q-', 'qbar-'} -> reco::GenParticle
# where q+ / qbar+ are the quark and the antiquark of the W+ (u-type quark, d-type antiquark) and q- / qbar- those of the
# W- (d-type quark, u-type antiquark).
import math
import sys

PTMIN, ETAMAX, DRMIN = 30.0, 2.4, 0.4
CLEAN_LO, CLEAN_HI = 0.7, 1.3
QUARKS = ('b', 'bbar', 'q+', 'qbar+', 'q-', 'qbar-')
PARTICLES = ('b', 'bbar', 'W+', 'W-', 't', 'tbar')


def delta_r(a, b):
    dphi = abs(a.phi() - b.phi())
    if dphi > math.pi:
        dphi = 2 * math.pi - dphi
    return math.hypot(a.eta() - b.eta(), dphi)


def _last(p):
    """Follow the copies of a particle (a daughter with the same pdgId) down to the last one."""
    while True:
        nxt = None
        for i in range(p.numberOfDaughters()):
            d = p.daughter(i)
            if d.pdgId() == p.pdgId():
                nxt = d
                break
        if nxt is None:
            return p
        p = nxt


def _first(p):
    while p.numberOfMothers() > 0 and p.mother(0).pdgId() == p.pdgId():
        p = p.mother(0)
    return p


def _before_fsr(p):
    """Follow the copies down to the last one before the particle radiates (statusFlags isLastCopyBeforeFSR): the
    quark with every recoil of the event applied (ISR, the decay of its mother), without its own final-state
    radiation, the copy whose direction the jet follows."""
    while not p.statusFlags().isLastCopyBeforeFSR():
        nxt = None
        for i in range(p.numberOfDaughters()):
            d = p.daughter(i)
            if d.pdgId() == p.pdgId():
                nxt = d
                break
        if nxt is None:
            return p
        p = nxt
    return p


def six_quarks(gen, copy='first'):
    """The tops, Ws and six quarks of the hard process (isHardProcess flags; first copies, last copies, or the last
    copies before final-state radiation: copy = 'first', 'last' or 'beforeFSR')."""
    hard = [p for p in gen if p.statusFlags().isHardProcess()]
    out = {}
    for p in hard:
        pid = p.pdgId()
        mid = p.mother(0).pdgId() if p.numberOfMothers() else 0
        if pid == 6 and 't' not in out:
            out['t'] = _first(p)
        elif pid == -6 and 'tbar' not in out:
            out['tbar'] = _first(p)
        elif pid == 24 and 'W+' not in out:
            out['W+'] = _first(p)
        elif pid == -24 and 'W-' not in out:
            out['W-'] = _first(p)
        elif abs(pid) <= 5 and abs(mid) == 6:
            out['b' if pid > 0 else 'bbar'] = p
        elif abs(pid) <= 5 and mid == 24:
            out['q+' if pid > 0 else 'qbar+'] = p
        elif abs(pid) <= 5 and mid == -24:
            out['q-' if pid > 0 else 'qbar-'] = p
    missing = [k for k in ('t', 'tbar', 'W+', 'W-') + QUARKS if k not in out]
    if missing:
        raise RuntimeError('ttbarTruth: not an all-hadronic ttbar event, missing %s' % ', '.join(missing))
    if copy == 'last':
        out = {k: _last(v) for k, v in out.items()}
    elif copy == 'beforeFSR':
        out = {k: _before_fsr(v) for k, v in out.items()}
    return out


def resolved(q):
    """(True/False, reasons) for the six quarks q (dict of six_quarks)."""
    why = []
    for k in QUARKS:
        p = q[k]
        if p.pt() < PTMIN:
            why.append('%s pT %.1f < %.0f' % (k, p.pt(), PTMIN))
        if abs(p.eta()) > ETAMAX:
            why.append('%s |eta| %.2f > %.1f' % (k, abs(p.eta()), ETAMAX))
    for i, a in enumerate(QUARKS):
        for b in QUARKS[i + 1:]:
            dr = delta_r(q[a], q[b])
            if dr < DRMIN:
                why.append('dR(%s,%s) %.2f < %.1f' % (a, b, dr, DRMIN))
    return not why, why


def clean(gen):
    """(True/False, reasons, rows) for a full generator event: does every quark make its own jet (see the header)?"""
    import fastjet as fj
    q = six_quarks(gen, 'beforeFSR')
    ps = [fj.PseudoJet(p.px(), p.py(), p.pz(), p.energy()) for p in gen
          if p.status() == 1 and abs(p.pdgId()) not in (12, 14, 16)]
    jets = fj.ClusterSequence(ps, fj.JetDefinition(fj.antikt_algorithm, 0.4)).inclusive_jets(1.0)
    why, rows, taken = [], [], {}
    for k in QUARKS:
        p = q[k]
        best, dbest = None, DRMIN
        for i, j in enumerate(jets):
            d = math.hypot(j.eta() - p.eta(), math.remainder(j.phi() - p.phi(), 2 * math.pi))
            if d < dbest:
                best, dbest = i, d
        if best is None:
            why.append('%s: no jet within dR < %.1f' % (k, DRMIN))
            rows.append('%-6s quark pT %6.1f | no jet' % (k, p.pt()))
            continue
        r = jets[best].pt() / p.pt()
        rows.append('%-6s quark pT %6.1f | jet pT %6.1f (x%.2f) dR %.3f' % (k, p.pt(), jets[best].pt(), r, dbest))
        if best in taken:
            why.append('%s and %s share a jet' % (taken[best], k))
        taken[best] = k
        if not CLEAN_LO < r < CLEAN_HI:
            why.append('%s: jet pT / quark pT %.2f' % (k, r))
    return not why, why, rows


def p4_mass(parts):
    e = sum(p.energy() for p in parts)
    px = sum(p.px() for p in parts)
    py = sum(p.py() for p in parts)
    pz = sum(p.pz() for p in parts)
    return math.sqrt(max(e * e - px * px - py * py - pz * pz, 0.0))


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file')
    ap.add_argument('--event', default='', help='run:lumi:event (default: the first event of the file)')
    ap.add_argument('--resolved', action='store_true', help='exit status 0 if resolved, 3 if not')
    ap.add_argument('--clean', action='store_true', help='also every quark its own jet (full generator file)')
    a = ap.parse_args()
    from DataFormats.FWLite import Events, Handle
    h = Handle('std::vector<reco::GenParticle>')
    for ev in Events(a.file):
        aux = ev.eventAuxiliary()
        eid = '%d:%d:%d' % (aux.run(), aux.luminosityBlock(), aux.event())
        if a.event and eid != a.event:
            continue
        ev.getByLabel('genParticles', h)
        gen = h.product()
        first, last = six_quarks(gen, 'first'), six_quarks(gen, 'last')
        print('== ttbarTruth %s, event %s' % (a.file.split('/')[-1], eid))
        print('%-6s %6s %4s | %8s %7s %7s %8s | %8s %7s %7s %8s' % ('', 'pdgId', 'st', 'pT', 'eta', 'phi', 'mass',
                                                                     'pT last', 'eta', 'phi', 'mass'))
        for k in ('t', 'tbar', 'W+', 'W-') + QUARKS:
            f, l = first[k], last[k]
            print('%-6s %6d %4d | %8.2f %+7.3f %+7.3f %8.3f | %8.2f %+7.3f %+7.3f %8.3f' % (
                k, f.pdgId(), f.status(), f.pt(), f.eta(), f.phi(), f.mass(), l.pt(), l.eta(), l.phi(), l.mass()))
        # the decays as the hard process made them: m(W) from its two quarks, m(t) from the W and the b of the top
        # decay (first copies). Not m(b q qbar'): once the showers are on, the b radiates inside the decay with the W as
        # recoiler, and the quarks of the W hang on the recoiled copy of the W (Pythia8), so the first b and the quarks
        # of the W belong to two different moments of the shower.
        print('masses of the hard process: m(W+) %.3f, m(W-) %.3f, m(t) %.3f, m(tbar) %.3f GeV' % (
            p4_mass([first['q+'], first['qbar+']]), p4_mass([first['q-'], first['qbar-']]),
            p4_mass([first['W+'], first['b']]), p4_mass([first['W-'], first['bbar']])))
        print('the tops of the hard process: t pT %.3f eta %+.4f phi %+.4f, tbar pT %.3f eta %+.4f phi %+.4f' % (
            first['t'].pt(), first['t'].eta(), first['t'].phi(), first['tbar'].pt(), first['tbar'].eta(), first['tbar'].phi()))
        ok, why = resolved(first)
        print('resolved (six quarks pT > %.0f, |eta| < %.1f, dR > %.1f): %s%s' % (
            PTMIN, ETAMAX, DRMIN, 'yes' if ok else 'no', '' if ok else ' (' + '; '.join(why) + ')'))
        if a.clean:
            cok, cwhy, rows = clean(gen)
            for r in rows:
                print('  ' + r)
            print('clean (every quark its own jet, %.1f < jet pT / quark pT < %.1f): %s%s' % (
                CLEAN_LO, CLEAN_HI, 'yes' if cok else 'no', '' if cok else ' (' + '; '.join(cwhy) + ')'))
            ok = cok   # a full generator file: its hard-process copies are boosted, the resolved test is the ME's (01)
        if a.resolved or a.clean:
            sys.exit(0 if ok else 3)
        return
    sys.exit('ttbarTruth: event %s not found in %s' % (a.event, a.file))


if __name__ == '__main__':
    main()
