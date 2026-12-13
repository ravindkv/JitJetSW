#!/usr/bin/env python3
"""ttbarMass_30_TTbar.py: the masses of the b and bbar jets, of the W+ and W-, of the t and tbar, at every stop of the
TTbar journey (chapter 30_TTbar): one number per particle and stop.

    python3 ttbarMass_30_TTbar.py <test dir> <out dir of 30_TTbar> > masses_30_TTbar.txt

Reads the outputs of test/TTbar/<stop>/out/, the pileup of the bbbar journey (test/09_G4, test/10_SIM) and the cell
trees of out/cells_<kind>_30_TTbar.root (plugins/TTbarCellDump.cc, test/common/ttbarCells_cfg.py). Writes, next to the
printout, out/jets_30_TTbar.txt (the six jets of every stop) and out/ledger_30_TTbar.txt (the masses, one line per stop;
'## stop' lines for ttbarPages_30_TTbar.py).

The procedure, the same at every stop:
  1. the objects of the stop (the quarks, the particles, the cells, the tracks, the clusters, the candidates or the jets
     the stop makes; the table STOPS below), clustered with anti-kT R = 0.4 (fastjet) when they are not jets already;
  2. the six quarks of the top decays (b, bbar and the quark and antiquark of each W, as the hard process made them:
     common/ttbarTruth.py, the last copy of each before its final-state radiation, the copy whose direction its jet
     follows; for 01-05 those of the stop's own generator record, from 06 on those of the full generator event) are
     each given a jet with the rules of the parton matching of PAT (patJetPartonMatch, PhysicsTools/PatAlgos/python/
     mcMatchLayer0/jetMatch_cfi.py: maxDeltaR 0.4, maxDPtRel 3.0, one jet per quark): in order of decreasing quark pT,
     the nearest jet not yet taken within Delta R < 0.4 with |pT(jet) - pT(quark)| / pT(jet) < 3 (a jet below a
     quarter of the quark's pT is a fragment, not its jet) (truth matching, no combinatorics); at the three stops of
     tracks alone (16-18) the pT rule is not applied: a track jet holds the charged part of a jet only (some 60%, less
     for a b jet);
  3. m(b) = m(b jet), m(W+) = m(jet q+ + jet qbar+), m(t) = m(b jet + jets of the W+), and the same for bbar, W-, tbar.
A quark without a jet leaves the masses that need it undefined at that stop ('-').
"""
import math
import os
import sys

import ROOT
import fastjet as fj

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
from ttbarTruth import QUARKS, six_quarks  # noqa: E402

ROOT.gROOT.SetBatch(True)
ROOT.gErrorIgnoreLevel = ROOT.kWarning
from DataFormats.FWLite import Events, Handle  # noqa: E402

R, DRMATCH, DPTREL = 0.4, 0.4, 3.0   # anti-kT R; the maxDeltaR and maxDPtRel of patJetPartonMatch
TRACK_STOPS = ('16_Track', '17_Vertex', '18_Lepton')   # jets of tracks alone: matched by Delta R only
MPI = 0.13957  # the pion mass given to a track
EVENT = (1, 1, 1)
SKIP, NPU = 746, 64  # the in-time collisions of the bbbar draw: library events SKIP+1 .. SKIP+NPU (jitjet_common.sh)
NU = (12, 14, 16)


# ---------------------------------------------------------------------------------------------------- small tools
class P4:

    def __init__(self, px=0., py=0., pz=0., e=0.):
        self.px, self.py, self.pz, self.e = px, py, pz, e

    @staticmethod
    def of(c):  # any candidate / jet / Lorentz vector with px() .. energy()
        return P4(c.px(), c.py(), c.pz(), c.energy())

    @staticmethod
    def ptetaphim(pt, eta, phi, m):
        px, py, pz = pt * math.cos(phi), pt * math.sin(phi), pt * math.sinh(eta)
        return P4(px, py, pz, math.sqrt(px * px + py * py + pz * pz + m * m))

    @staticmethod
    def massless(e, eta, phi):
        pt = e / math.cosh(eta)
        return P4(pt * math.cos(phi), pt * math.sin(phi), pt * math.sinh(eta), e)

    def __add__(self, o):
        return P4(self.px + o.px, self.py + o.py, self.pz + o.pz, self.e + o.e)

    def scaled(self, f):
        return P4(self.px * f, self.py * f, self.pz * f, self.e * f)

    def pt(self):
        return math.hypot(self.px, self.py)

    def m(self):
        return math.sqrt(max(self.e ** 2 - self.px ** 2 - self.py ** 2 - self.pz ** 2, 0.))

    def eta(self):
        p = math.sqrt(self.px ** 2 + self.py ** 2 + self.pz ** 2)
        if p == abs(self.pz):
            return math.copysign(99., self.pz)
        return 0.5 * math.log((p + self.pz) / (p - self.pz))

    def phi(self):
        return math.atan2(self.py, self.px)


def dr(eta1, phi1, eta2, phi2):
    d = abs(phi1 - phi2)
    if d > math.pi:
        d = 2 * math.pi - d
    return math.hypot(eta1 - eta2, d)


def _banner_off():
    """fastjet prints its banner on stdout at the first clustering: cluster once with stdout closed."""
    sys.stdout.flush()
    keep = os.dup(1)
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    try:
        fj.ClusterSequence([fj.PseudoJet(1., 0., 0., 1.)], fj.JetDefinition(fj.antikt_algorithm, R)).inclusive_jets()
    finally:
        os.dup2(keep, 1)
        os.close(null)
        os.close(keep)


def antikt(objs, ptmin=0.):
    """anti-kT R = 0.4 of a list of P4: the jets as P4 with their number of constituents (n)."""
    ps = [fj.PseudoJet(o.px, o.py, o.pz, o.e) for o in objs if o.e > 0 and o.pt() > 1e-6]
    if not ps:
        return []
    cs = fj.ClusterSequence(ps, fj.JetDefinition(fj.antikt_algorithm, R))
    out = []
    for j in cs.inclusive_jets(ptmin):
        p = P4(j.px(), j.py(), j.pz(), j.e())
        p.n = len(j.constituents())
        out.append(p)
    return out


class Event:
    """The event 1:1:1 of a FWLite file (or the events of a list of ids), get(type, label)."""

    def __init__(self, path, ids=(EVENT,)):
        self.path = path
        self.events = Events(path)
        self.handles = {}
        self.ids = set(ids)

    def each(self):
        for e in self.events:
            a = e.eventAuxiliary()
            if (a.run(), a.luminosityBlock(), a.event()) in self.ids:
                self.ev = e
                yield self

    def one(self):
        for x in self.each():
            return x
        sys.exit('event %s not found in %s' % (sorted(self.ids), self.path))

    def get(self, type_, label):
        key = (type_, label)
        if key not in self.handles:
            self.handles[key] = Handle(type_)
        h = self.handles[key]
        self.ev.getByLabel(label, h)
        if not h.isValid():
            sys.exit('no %s %s in %s' % (type_, label, self.path))
        return h.product()


# ---------------------------------------------------------------------------------------------------- the stops
class Stops:
    def __init__(self, test, out30):
        self.T = os.path.join(test, 'TTbar')
        self.B = test
        self.out30 = out30
        self.notes = {}   # stop -> extra words for the printout (checks, scores)
        self.files = {}

    def f(self, stop, name):
        p = os.path.join(self.T, stop, 'out', name)
        if not os.path.exists(p):
            sys.exit('missing %s: run test/TTbar/%s/run_%s.sh' % (p, stop, stop))
        self.files.setdefault(stop, []).append(os.path.relpath(p, self.B))
        return p

    def bb(self, stop, name):
        p = os.path.join(self.B, stop, 'out', name)
        if not os.path.exists(p):
            sys.exit('missing %s of the bbbar journey' % p)
        self.files.setdefault('bbbar', []).append(os.path.relpath(p, self.B))
        return p

    # the generator stops: the status 1 particles of the stop's own GEN file
    def gen(self, stop, nu=True):
        ev = Event(self.f(stop, 'step1_GEN_%s.root' % stop)).one()
        gps = ev.get('vector<reco::GenParticle>', 'genParticles')
        objs = [P4.of(p) for p in gps if p.status() == 1 and (nu or abs(p.pdgId()) not in NU)]
        return objs, None, quark_p4(gps)

    def genjets(self, path, label):
        ev = Event(path).one()
        return None, [P4.of(j) for j in ev.get('vector<reco::GenJet>', label)], None

    # 09: the primaries Geant4 accepted (SimTracks with a generator particle), signal + the in-time pileup
    def g4(self):
        objs = []
        sig = Event(self.f('09_G4', 'step2_G4_signal_09_G4.root')).one()
        for t in sig.get('vector<SimTrack>', 'g4SimHits'):
            if t.genpartIndex() >= 0:
                objs.append(P4.of(t.momentum()))
        nsig = len(objs)
        pu = Event(self.bb('09_G4', 'step2_G4_pileup_09_G4.root'), [(1, 1, k) for k in range(SKIP + 1, SKIP + NPU + 1)])
        npu = 0
        for e in pu.each():
            npu += 1
            for t in e.get('vector<SimTrack>', 'g4SimHits'):
                if t.genpartIndex() >= 0:
                    objs.append(P4.of(t.momentum()))
        self.notes['09_G4'] = '%d primaries of the signal, %d of the %d in-time collisions' % (nsig, len(objs) - nsig, npu)
        return objs, None, None

    # 10, 11, 13, 15: the calorimeter cells (TTbarCellDump), a massless four-vector per cell at its centre
    def cells(self, stop, kinds, cut):
        e = {}
        n = 0
        for kind in kinds:
            path = os.path.join(self.out30, 'cells_%s_30_TTbar.root' % kind)
            if not os.path.exists(path):
                sys.exit('missing %s: run the cell dumps of run_30_TTbar.sh' % path)
            self.files.setdefault(stop, []).append(os.path.relpath(path, self.B))
            f = ROOT.TFile.Open(path)
            for c in f.Get('cells/cells'):
                n += 1
                if c.e <= 0 or (cut and c.e < c.thr):
                    continue
                key = c.detid
                if key in e:   # the same cell in several events (the signal and the in-time pileup of the SIM stop)
                    e[key] = (e[key][0] + c.e, c.eta, c.phi, c.sub)
                else:
                    e[key] = (c.e, c.eta, c.phi, c.sub)
            f.Close()
        objs = [P4.massless(v[0], v[1], v[2]) for v in e.values()]
        esum = {}
        for v in e.values():
            esum[v[3]] = esum.get(v[3], 0.) + v[0]
        self.notes[stop] = '%d cell rows, %d cells with energy%s; E: %s GeV' % (
            n, len(e), ' above the PF threshold' if cut else '',
            ', '.join('%s %.0f' % (s, esum.get(k, 0.)) for k, s in ((1, 'EB'), (2, 'EE'), (3, 'HB'), (4, 'HE'), (5, 'HF'))))
        return objs, None, None

    def l1(self):
        ev = Event(self.f('12_L1T', 'step4_L1_12_L1T.root')).one()
        jets = ev.get('BXVector<l1t::Jet>', 'simCaloStage2Digis')
        out = [P4.ptetaphim(jets.at(0, i).pt(), jets.at(0, i).eta(), jets.at(0, i).phi(), 0.) for i in range(jets.size(0))]
        mp = ev.get('BXVector<l1t::Jet>', ('simCaloStage2Digis', 'MP'))
        # the towers of the main processors (bx 0), for the quarks without a jet: a jet needs a seed tower >= 4 GeV
        # (jetSeedThreshold of the L1TCaloParamsRcd payload, chapter 12); hwPt in steps of 0.5 GeV
        ROOT.gInterpreter.Declare('#include "L1Trigger/L1TCalorimeter/interface/CaloTools.h"')
        CT = ROOT.l1t.CaloTools
        tw = ev.get('BXVector<l1t::CaloTower>', ('simCaloStage2Digis', 'MP'))
        self.l1_towers = []
        for i in range(tw.size(0)):
            t = tw.at(0, i)
            if t.hwPt() > 0:
                self.l1_towers.append((0.5 * t.hwPt(), CT.towerEta(t.hwEta()), CT.towerPhi(t.hwEta(), t.hwPhi())))
        self.notes['12_L1T'] = '%d Level-1 jets in bx 0 (massless), %d before the demultiplexer (MP): %s GeV' % (
            len(out), mp.size(0), ', '.join('%.1f' % j.pt() for j in sorted(out, key=lambda j: -j.pt())))
        return None, out, None

    # the RECO and MiniAOD events are kept open: the products (and the references into them, such as the pat::Jet of
    # self.patjets) live only as long as the FWLite event and its handles
    def reco(self):
        if not hasattr(self, '_reco'):
            self._reco = Event(self.f('15_CaloHit', 'step7_RECO_15_CaloHit.root')).one()
        return self._reco

    def mini(self):
        if not hasattr(self, '_mini'):
            self._mini = Event(self.f('24_JEC', 'step8_MINIAOD_24_JEC.root')).one()
        return self._mini

    def pv_tracks(self, ev):
        """{generalTracks index: P4} of the tracks that the JME association gives to vertex 0 (pvJME:original of
        TTbar/17_Vertex/out/assoc_17_Vertex.root, the small job of chapter 17: the rules CHS and PUPPI apply), with the
        momentum of the candidate (pion mass), and the notes on our vertex: the reconstructed vertex nearest in z to the
        generated one, vertex 0 in the bbbar book. In this event the sorter ranks first a pileup vertex 0.64 mm from ours,
        which got the displaced tracks of our b jets (chapter 17, step 4); the JME rules give vertex 0 the tracks that the
        fit of vertex 1 or 2 took within 2 mm of it, our tracks among them."""
        vs = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
        z0 = ev.get('ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>',
                    ('genParticles', 'xyz0')).z()
        iv = min(range(vs.size()), key=lambda i: abs(vs[i].z() - z0))
        fit = lambda v: sum(1 for k in range(v.tracksSize()) if v.trackWeight(v.trackRefAt(k)) > 0.5)
        if not hasattr(self, '_assoc'):
            self._assoc = Event(self.f('17_Vertex', 'assoc_17_Vertex.root')).one()
        av = self._assoc
        cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
        ass = av.get('edm::Association<vector<reco::Vertex> >', ('pvJME', 'original'))
        score = av.get('edm::ValueMap<float>', 'pvRECO')
        sid = score.begin().id()
        reco_v = av.get('edm::Association<vector<reco::Vertex> >', 'pvRECO')
        reco_q = av.get('edm::ValueMap<int>', 'pvRECO')
        objs = {}
        self.sorter_tracks = []   # (eta, phi, pt, vertex of the RECO rules, quality) of every track the sorter got
        for k in range(cands.size()):
            c = cands[k]
            a = ass.get(k)
            if a.isNonnull() and a.key() == 0:
                objs[c.track().key()] = P4(c.px(), c.py(), c.pz(), c.energy())
            r = reco_v.get(k)
            self.sorter_tracks.append((c.eta(), c.phi(), c.pt(), r.key() if r.isNonnull() else -1, reco_q.get(k),
                                       P4(c.px(), c.py(), c.pz(), c.energy())))
        self.our_vertex = iv
        pu = [x for x in ev.get('vector<PileupSummaryInfo>', 'addPileupInfo') if x.getBunchCrossing() == 0][0]
        zpu = min(pu.getPU_zpositions(), key=lambda z: abs(z - vs[0].z()))
        self.vertex_note = ('our vertex: rank %d of %d, z %.6f +- %.6f cm (generated %.6f), %d tracks in its fit, score %.0f; '
                            'vertex 0: z %.6f +- %.6f cm, %d tracks in its fit, score %.0f, the nearest of the %d in-time '
                            'pileup collisions generated at z %.4f cm; the JME association gives vertex 0 %d of the %d tracks '
                            'of the sorter' % (iv, vs.size(), vs[iv].z(), vs[iv].zError(), z0, fit(vs[iv]), score.get(sid, iv),
                                               vs[0].z(), vs[0].zError(), fit(vs[0]), score.get(sid, 0),
                                               pu.getPU_NumInteractions(), zpu, len(objs), cands.size()))
        return objs

    def tracks(self, pv_only):
        ev = self.reco()
        if pv_only:
            return ev, self.pv_tracks(ev)
        trk = ev.get('vector<reco::Track>', 'generalTracks')
        objs = {}
        hp = ROOT.reco.TrackBase.qualityByName('highPurity')
        for i, t in enumerate(trk):
            if not t.quality(hp):
                continue
            p = t.p()
            objs[i] = P4(t.px(), t.py(), t.pz(), math.sqrt(p * p + MPI * MPI))
        return ev, objs

    def track_jets(self, pv_only):
        ev, objs = self.tracks(pv_only)
        stop = '17_Vertex' if pv_only else '16_Track'
        self.notes[stop] = ('%d tracks of vertex 0 (JME association); ' % len(objs) + self.vertex_note) if pv_only else \
            '%d high-purity tracks' % len(objs)
        return list(objs.values()), None, None

    def leptons(self):
        ev, objs = self.tracks(True)
        nmu = nel = 0
        for mu in ev.get('vector<reco::Muon>', 'muons'):
            if not (mu.isGlobalMuon() or mu.isTrackerMuon()) or mu.innerTrack().isNull():
                continue
            k = mu.innerTrack().key()
            if k in objs:
                objs[k] = P4.of(mu)
                nmu += 1
        for el in ev.get('vector<reco::GsfElectron>', 'gedGsfElectrons'):
            ref = el.closestCtfTrackRef()
            if ref.isNull():
                continue
            if ref.key() in objs:
                objs[ref.key()] = P4.of(el)
                nel += 1
        self.notes['18_Lepton'] = '%d tracks of vertex 0 (JME association), %d replaced by a muon, %d by an electron' % (
            len(objs), nmu, nel)
        return list(objs.values()), None, None

    def pf_clusters(self):
        ev = self.reco()
        objs, n = [], {}
        for label in ('particleFlowClusterECAL', 'particleFlowClusterHCAL', 'particleFlowClusterHF'):
            cl = ev.get('vector<reco::PFCluster>', label)
            n[label] = cl.size()
            for c in cl:
                e = c.correctedEnergy() if label == 'particleFlowClusterECAL' else c.energy()
                objs.append(P4.massless(e, c.eta(), c.phi()))
        self.notes['19_PFCluster'] = ', '.join('%s %d' % (k.replace('particleFlowCluster', ''), v) for k, v in n.items())
        return objs, None, None

    def pf_blocks(self):
        ev = self.reco()
        T = ROOT.reco.PFBlockElement
        kinds = {int(T.TRACK): 'TRACK', int(T.ECAL): 'ECAL', int(T.HCAL): 'HCAL', int(T.HFEM): 'HFEM', int(T.HFHAD): 'HFHAD'}
        objs, n = [], {}
        seen = set()
        for b in ev.get('vector<reco::PFBlock>', 'particleFlowBlock'):
            els = b.elements()
            for i in range(els.size()):
                e = els[i]
                k = kinds.get(int(e.type()))
                if k is None:
                    continue
                if k == 'TRACK':
                    t = e.trackRef()
                    key = ('T', t.key())
                    p = t.p()
                    v = P4(t.px(), t.py(), t.pz(), math.sqrt(p * p + MPI * MPI))
                else:
                    c = e.clusterRef()
                    key = (k, c.key())
                    v = P4.massless(c.correctedEnergy() if k == 'ECAL' else c.energy(), c.eta(), c.phi())
                if key in seen:
                    continue
                seen.add(key)
                n[k] = n.get(k, 0) + 1
                objs.append(v)
        self.notes['20_PFBlock'] = 'elements: ' + ', '.join('%s %d' % (k, n.get(k, 0)) for k in ('TRACK', 'ECAL', 'HCAL', 'HFEM', 'HFHAD'))
        return objs, None, None

    def pf_cands(self, puppi):
        ev = self.reco()
        pf = ev.get('vector<reco::PFCandidate>', 'particleFlow')
        if not puppi:
            self.notes['21_PFCand'] = '%d PF candidates' % pf.size()
            self.check_jets = [P4.of(j) for j in ev.get('vector<reco::PFJet>', 'ak4PFJets')]
            return [P4.of(p) for p in pf], None, None
        wm = ev.get('edm::ValueMap<float>', 'puppi')
        pid = wm.begin().id()
        objs = []
        for i, p in enumerate(pf):
            w = wm.get(pid, i)
            if w > 0:
                objs.append(P4.of(p).scaled(w))
        self.notes['22_PUMit'] = '%d of %d PF candidates with a PUPPI weight > 0' % (len(objs), pf.size())
        self.check_jets = [P4.of(j) for j in ev.get('vector<reco::PFJet>', 'ak4PFJetsPuppi')]
        return objs, None, None

    def reco_jets(self, stop, label):
        ev = self.reco() if stop != '14_HLT' else Event(self.f('14_HLT', 'step6_HLT_14_HLT.root')).one()
        return None, [P4.of(j) for j in ev.get('vector<reco::PFJet>', label)], None

    def pat_jets(self):
        ev = self.mini()
        self.patjets = list(ev.get('vector<pat::Jet>', 'slimmedJetsPuppi'))
        return None, [P4.of(j) for j in self.patjets], None

    def packed(self):
        ev = self.mini()
        objs = [P4.of(p).scaled(p.puppiWeight()) for p in ev.get('vector<pat::PackedCandidate>', 'packedPFCandidates')
                if p.puppiWeight() > 0]
        self.notes['28_MiniAOD'] = '%d packed candidates with a PUPPI weight > 0' % len(objs)
        return objs, None, None


def regression(j):
    """The b-jet regression of chapter 26 for a pat::Jet: raw pT x ptcorr x ptnu of UParT (ParticleNet, as NanoAOD, where
    UParT gives none): the factor on the corrected jet, and the name of the network."""
    raw = j.correctedJet('Uncorrected').pt()
    for name, tag in (('UParT', 'pfUnifiedParticleTransformerAK4JetTags'),
                      ('PNet', 'pfParticleNetFromMiniAODAK4PuppiCentralJetTags' if abs(j.eta()) < 2.5
                       else 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags')):
        c, nu = j.bDiscriminator(tag + ':ptcorr'), j.bDiscriminator(tag + ':ptnu')
        if c > 0:
            return raw * c * nu / j.pt(), name, c, nu
    return 1., 'none', 0., 0.


# ---------------------------------------------------------------------------------------------------- matching, masses
def quark_p4(gps):
    """The six quarks as P4 (copies of the numbers: the GenParticles die with their FWLite event), each the last copy
    before its final-state radiation (common/ttbarTruth.py), the direction its jet follows. At 01 (no shower) these
    are the quarks of the hard process themselves."""
    q = six_quarks(gps, 'beforeFSR')
    return {k: P4.of(q[k]) for k in QUARKS}


def match(quarks, jets, dptrel=DPTREL):
    """{quark name: (jet index, dR)}: in order of decreasing quark pT, the nearest free jet within dR < DRMATCH with
    |pT(jet) - pT(quark)| / pT(jet) < DPTREL (patJetPartonMatch)."""
    taken, out = set(), {}
    for name in sorted(QUARKS, key=lambda k: -quarks[k].pt()):
        q = quarks[name]
        best = None
        for i, j in enumerate(jets):
            if i in taken or j.pt() <= 0 or (dptrel and abs(j.pt() - q.pt()) / j.pt() >= dptrel):
                continue
            d = dr(q.eta(), q.phi(), j.eta(), j.phi())
            if d < DRMATCH and (best is None or d < best[1]):
                best = (i, d)
        if best:
            taken.add(best[0])
            out[name] = best
    return out


def masses(jets, m):
    def tot(names):
        if not all(n in m for n in names):
            return None
        s = P4()
        for n in names:
            s = s + jets[m[n][0]]
        return s.m()
    return {'b': tot(['b']), 'bbar': tot(['bbar']), 'W+': tot(['q+', 'qbar+']), 'W-': tot(['q-', 'qbar-']),
            't': tot(['b', 'q+', 'qbar+']), 'tbar': tot(['bbar', 'q-', 'qbar-'])}


STOPS = [
    ('01_ME', 'the six quarks of the top decays (no clustering)'),
    ('02_PS', 'anti-kT 0.4 of the status 1 partons (showers)'),
    ('03_MnM', 'as 02 (nothing matched or merged)'),
    ('04_MPI', 'anti-kT 0.4 of the status 1 partons (+ MPI, remnants)'),
    ('05_Had', 'anti-kT 0.4 of the primary hadrons'),
    ('06_Decay', 'anti-kT 0.4 of the stable particles, neutrinos included'),
    ('07_GenJet', 'ak4GenJetsNoNu (the CMS generator jets)'),
    ('08_PU', 'ak4GenJetsNoNuPU (+ 64 in-time collisions)'),
    ('09_G4', 'anti-kT 0.4 of the Geant4 primaries (signal + in-time)'),
    ('10_SIM', 'anti-kT 0.4 of the calorimeter SimHits, calibrated scale'),
    ('11_DIGI', 'anti-kT 0.4 of the front-end frames above the PF threshold'),
    ('12_L1T', 'the Level-1 jets (bx 0, massless)'),
    ('13_FED', 'anti-kT 0.4 of the read-out frames above the PF threshold'),
    ('14_HLT', 'hltAK4PFJetsCorrected'),
    ('15_CaloHit', 'anti-kT 0.4 of the rec-hits above the PF threshold'),
    ('16_Track', 'anti-kT 0.4 of the high-purity tracks'),
    ('17_Vertex', 'anti-kT 0.4 of the tracks of vertex 0 (JME association)'),
    ('18_Lepton', 'as 17, the lepton tracks replaced by the leptons'),
    ('19_PFCluster', 'anti-kT 0.4 of the PF clusters (ECAL, HCAL, HF)'),
    ('20_PFBlock', 'anti-kT 0.4 of the block elements (tracks + clusters)'),
    ('21_PFCand', 'anti-kT 0.4 of the PF candidates'),
    ('22_PUMit', 'anti-kT 0.4 of the PUPPI-weighted PF candidates'),
    ('23_RecoJet', 'ak4PFJetsPuppi (raw)'),
    ('24_JEC', 'slimmedJetsPuppi (L2L3-corrected)'),
    ('25_BTag', 'as 24 (the b tag changes no energy)'),
    ('26_BReg', 'as 24, the b and bbar jets regressed (UParT)'),
    ('27_MET', 'as 26 (the MET changes no jet)'),
    ('28_MiniAOD', 'anti-kT 0.4 of the packed candidates x PUPPI, x the factors of 26'),
    ('29_NanoAOD', 'NanoAOD Jet (rounded), the b and bbar jets regressed'),
]


def main():
    test, out30 = sys.argv[1:3]
    _banner_off()
    S = Stops(test, out30)
    q06 = None
    rows = []
    jet_lines = []
    for stop, what in STOPS:
        objs = jets = quarks = None
        S.check_jets = None
        if stop == '01_ME':
            ev = Event(S.f(stop, 'step1_GEN_01_ME.root')).one()
            quarks = quark_p4(ev.get('vector<reco::GenParticle>', 'genParticles'))
            jets = [quarks[k] for k in QUARKS]
        elif stop in ('02_PS', '03_MnM', '04_MPI', '05_Had', '06_Decay'):
            objs, jets, quarks = S.gen(stop)
            if stop == '06_Decay':
                q06 = quarks
        elif stop == '07_GenJet':
            objs, jets, quarks = S.genjets(S.f(stop, 'step2_GENJET_07_GenJet.root'), 'ak4GenJetsNoNu')
        elif stop == '08_PU':
            objs, jets, quarks = S.genjets(S.f(stop, 'step2_GENJETPU_08_PU.root'), 'ak4GenJetsNoNuPU')
        elif stop == '09_G4':
            objs, jets, quarks = S.g4()
        elif stop == '10_SIM':
            objs, jets, quarks = S.cells(stop, ('sim', 'simpu'), False)
        elif stop == '11_DIGI':
            objs, jets, quarks = S.cells(stop, ('digi',), True)
        elif stop == '12_L1T':
            objs, jets, quarks = S.l1()
        elif stop == '13_FED':
            objs, jets, quarks = S.cells(stop, ('readout',), True)
        elif stop == '14_HLT':
            objs, jets, quarks = S.reco_jets(stop, 'hltAK4PFJetsCorrected')
        elif stop == '15_CaloHit':
            objs, jets, quarks = S.cells(stop, ('rechit',), True)
        elif stop == '16_Track':
            objs, jets, quarks = S.track_jets(False)
        elif stop == '17_Vertex':
            objs, jets, quarks = S.track_jets(True)
        elif stop == '18_Lepton':
            objs, jets, quarks = S.leptons()
        elif stop == '19_PFCluster':
            objs, jets, quarks = S.pf_clusters()
        elif stop == '20_PFBlock':
            objs, jets, quarks = S.pf_blocks()
        elif stop == '21_PFCand':
            objs, jets, quarks = S.pf_cands(False)
        elif stop == '22_PUMit':
            objs, jets, quarks = S.pf_cands(True)
        elif stop == '23_RecoJet':
            objs, jets, quarks = S.reco_jets(stop, 'ak4PFJetsPuppi')
        elif stop in ('24_JEC', '25_BTag', '26_BReg', '27_MET'):
            objs, jets, quarks = S.pat_jets()
        elif stop == '28_MiniAOD':
            objs, jets, quarks = S.packed()
        elif stop == '29_NanoAOD':
            jets = nano_jets(S)
        if quarks is None:
            quarks = q06
        if objs is not None:
            jets = antikt(objs)
        m = match(quarks, jets, None if stop in TRACK_STOPS else DPTREL)
        if stop == '17_Vertex':   # where the sorter (RECO rules, chapter 17 step 4) put the tracks of our jets
            QN = {7: 'UsedInFit', 6: 'PrimaryDz', 5: 'PrimaryV0', 4: 'BTrack', 3: 'Unused', 2: 'OtherDz',
                  1: 'NotReconstructedPrimary', 0: 'Unassigned'}
            parts = []
            for name in QUARKS:
                q = quarks[name]
                acc = {}
                for eta, phi, pt, v, qual, _ in S.sorter_tracks:
                    if dr(eta, phi, q.eta(), q.phi()) < R:
                        key = 'vertex 0' if v == 0 else 'ours' if v == S.our_vertex else 'other'
                        acc[(key, QN.get(qual, '?'))] = acc.get((key, QN.get(qual, '?')), 0.) + pt
                parts.append('%s: %s' % (name, ', '.join('%s %s %.1f' % (k[0], k[1], v) for k, v in
                                                        sorted(acc.items(), key=lambda x: -x[1]) if v >= 1.0)))
            S.notes[stop] += '; the track pT within dR < 0.4 of each quark by the vertex and quality the sorter gave ' \
                'it (RECO rules, >= 1 GeV): ' + '; '.join(parts)
            for key, iv in (('vertex 0 of the sorter', 0), ('our vertex of the sorter', S.our_vertex)):
                vj = antikt([t[5] for t in S.sorter_tracks if t[3] == iv])
                near = []
                for name in QUARKS:
                    q = quarks[name]
                    d, j = min(((dr(q.eta(), q.phi(), j.eta(), j.phi()), j) for j in vj), key=lambda x: x[0])
                    near.append('%s %.1f (dR %.2f)' % (name, j.pt(), d))
                S.notes[stop] += '; the nearest jet of the tracks of %s: %s' % (key, ', '.join(near))
        if stop == '12_L1T':   # the towers of the quarks without an L1 jet, and of those with one
            parts = []
            for name in QUARKS:
                q = quarks[name]
                near = sorted([t for t in S.l1_towers if dr(t[1], t[2], q.eta(), q.phi()) < R], key=lambda t: -t[0])
                parts.append('%s%s: %d towers %.1f GeV, largest %.1f' % (name, '' if name in m else ' (no jet)', len(near),
                                                                     sum(t[0] for t in near), near[0][0] if near else 0.))
            S.notes[stop] += '; the towers within dR < 0.4 of each quark (MP, bx 0): ' + '; '.join(parts)
        if stop == '14_HLT':
            ev = Event(S.f(stop, 'step6_HLT_14_HLT.root')).one()
            tr = ev.get('edm::TriggerResults', ('TriggerResults', '', 'HLT'))
            names = ev.ev.object().triggerNames(tr)
            paths = [names.triggerName(i) for i in range(tr.size()) if names.triggerName(i).startswith('HLT_')]
            acc = [names.triggerName(i) for i in range(tr.size()) if names.triggerName(i).startswith('HLT_') and tr.accept(i)]
            S.notes[stop] = S.notes.get(stop, '') + '%d of %d HLT paths accept the event, among them %s' % (
                len(acc), len(paths), ', '.join(a for a in acc if 'QuadPFJet30_PNet2BTag' in a or a.startswith('HLT_PFHT280_')))
        if stop == '29_NanoAOD':
            nano_regress(S, jets, m)

        # the stops that change the jets of an earlier stop after the matching
        if stop in ('25_BTag', '26_BReg', '27_MET'):
            scores = []
            for name in ('b', 'bbar'):
                if name in m:
                    j = S.patjets[m[name][0]]
                    scores.append('%s BvsAll %.3f' % (name, j.bDiscriminator('pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll')))
                    if stop != '25_BTag':
                        f, net, c, nu = regression(j)
                        jets[m[name][0]] = jets[m[name][0]].scaled(f)
                        scores.append('%s regression %s x%.3f (ptcorr %.3f ptnu %.3f)' % (name, net, f, c, nu))
            if stop == '27_MET':
                met = S.mini().get('vector<pat::MET>', 'slimmedMETsPuppi')[0]
                scores.append('PUPPI MET %.1f GeV' % met.pt())
            if 'b' not in m or 'bbar' not in m:
                scores.append('no jet for %s' % ' and '.join(k for k in ('b', 'bbar') if k not in m))
            S.notes[stop] = '; '.join(scores)
        if stop == '28_MiniAOD':   # the factors of the slimmed jet nearest each matched jet (JEC, and the regression for b)
            ev = S.mini()
            sj = list(ev.get('vector<pat::Jet>', 'slimmedJetsPuppi'))
            fac = []
            for name, (i, d) in m.items():
                j = jets[i]
                near = min(sj, key=lambda s: dr(s.eta(), s.phi(), j.eta(), j.phi()))
                f = near.pt() / near.correctedJet('Uncorrected').pt()
                if name in ('b', 'bbar'):
                    f *= regression(near)[0]
                jets[i] = j.scaled(f)
                fac.append('%s x%.3f' % (name, f))
            S.notes[stop] = S.notes.get(stop, '') + '; factors ' + ', '.join(fac)
        if S.check_jets is not None:   # 21, 22: our clustering against the jets of the RECO job (matched jets > 15 GeV)
            diffs = []
            for name, (i, d) in m.items():
                j = jets[i]
                if j.pt() < 15:
                    continue
                near = min(S.check_jets, key=lambda s: dr(s.eta(), s.phi(), j.eta(), j.phi()))
                if dr(near.eta(), near.phi(), j.eta(), j.phi()) < 0.1:
                    diffs.append(abs(near.pt() - j.pt()))
            S.notes[stop] = S.notes.get(stop, '') + '; %d matched jets above 15 GeV, largest pT difference to the RECO jets ' \
                '%.3g GeV' % (len(diffs), max(diffs) if diffs else float('nan'))

        ms = masses(jets, m)
        rows.append((stop, what, ms, len(objs) if objs is not None else None, len(jets), m))
        for name in QUARKS:
            q = quarks[name]
            if name in m:
                j = jets[m[name][0]]
                jet_lines.append('%-12s %-6s quark pT %7.2f eta %+6.3f phi %+6.3f | jet pT %7.2f eta %+6.3f phi %+6.3f m %6.2f E %7.2f'
                                 ' dR %.3f' % (stop, name, q.pt(), q.eta(), q.phi(), j.pt(), j.eta(), j.phi(), j.m(), j.e, m[name][1]))
            else:
                jet_lines.append('%-12s %-6s quark pT %7.2f eta %+6.3f phi %+6.3f | no jet within dR < %.1f%s' % (
                    stop, name, q.pt(), q.eta(), q.phi(), DRMATCH, '' if stop in TRACK_STOPS else ' and dPt/Pt < %.0f' % DPTREL))

    # ------------------------------------------------------------------------------------------------ printout
    fmt = lambda v: '%7.2f' % v if v is not None else '      -'
    print('== ttbarMass_30_TTbar: the masses of the all-hadronic ttbar event 1:1:1 at every stop [GeV]')
    print('   jets: anti-kT R = %.1f; each of the six quarks of the top decays gets the nearest free jet within dR < %.1f with'
          ' |pT(jet) - pT(quark)| / pT(jet) < %.0f (patJetPartonMatch; Delta R alone at the track stops 16-18)' % (
              R, DRMATCH, DPTREL))
    print('%-12s %7s %7s %7s %7s %7s %7s %7s %5s  %s' % ('stop', 'b', 'bbar', 'W+', 'W-', 't', 'tbar', 'objects', 'jets',
                                                         'the jets of the stop'))
    for stop, what, ms, nobj, njet, m in rows:
        print('%-12s %s %s %s %s %s %s %7s %5d  %s' % (stop, fmt(ms['b']), fmt(ms['bbar']), fmt(ms['W+']), fmt(ms['W-']),
                                                       fmt(ms['t']), fmt(ms['tbar']), nobj if nobj is not None else '-',
                                                       njet, what))
    print('\n-- notes of the stops')
    for stop, _, _, _, _, _ in rows:
        if stop in S.notes:
            print('%-12s %s' % (stop, S.notes[stop]))
    print('\n-- the files read')
    for k, v in S.files.items():
        print('%-12s %s' % (k, ', '.join(sorted(set(v)))))
    # the event must give every quark a jet at every stop (TTbar/01_ME/run_01_ME.sh): the stops where one is missing
    missing = [(stop, [k for k in QUARKS if k not in m]) for stop, _, _, _, _, m in rows]
    missing = [(stop, ks) for stop, ks in missing if ks]
    warn = os.path.join(out30, 'WARNING_incomplete_30_TTbar.txt')
    if missing:
        with open(warn, 'w') as W:
            W.write('quarks without a jet (dR < %.1f, dPt/Pt < %.0f): %s\n' % (DRMATCH, DPTREL, '; '.join('%s %s' % (s_, ' '.join(ks)) for s_, ks in missing)))
        print('\nWARNING: quarks without a jet: ' + '; '.join('%s %s' % (s_, ' '.join(ks)) for s_, ks in missing))
    elif os.path.exists(warn):
        os.remove(warn)
    with open(os.path.join(out30, 'jets_30_TTbar.txt'), 'w') as J:
        J.write('# the six quarks of the top decays and the jet each gets, stop by stop (ttbarMass_30_TTbar.py)\n')
        J.write('\n'.join(jet_lines) + '\n')
    with open(os.path.join(out30, 'ledger_30_TTbar.txt'), 'w') as L:
        L.write('== ledger_30_TTbar: the masses of b, bbar, W+, W-, t, tbar [GeV] at every stop of the TTbar journey\n')
        L.write('%-12s %7s %7s %7s %7s %7s %7s\n' % ('stop', 'b', 'bbar', 'W+', 'W-', 't', 'tbar'))
        for stop, what, ms, nobj, njet, m in rows:
            L.write('%-12s %s %s %s %s %s %s\n' % (stop, fmt(ms['b']), fmt(ms['bbar']), fmt(ms['W+']), fmt(ms['W-']),
                                                    fmt(ms['t']), fmt(ms['tbar'])))
        L.write('\n')
        for stop, what, ms, nobj, njet, m in rows:
            L.write('## stop %s %s\n' % (stop, ' '.join('%s=%s' % (k, '%.4f' % ms[k] if ms[k] is not None else 'nan')
                                                       for k in ('b', 'bbar', 'W+', 'W-', 't', 'tbar'))))


def nano_jets(S):
    """29: the Jet table of the flat NanoAOD (PyROOT), the b-jet regression applied afterwards like in 26."""
    path = S.f('29_NanoAOD', 'step9_NANO_29_NanoAOD.root')
    f = ROOT.TFile.Open(path)
    t = f.Get('Events')
    t.GetEntry(0)
    n = int(t.GetLeaf('nJet').GetValue(0))
    jets = []
    S.nano = []
    for i in range(n):
        v = lambda b: t.GetLeaf(b).GetValue(i)
        p = P4.ptetaphim(v('Jet_pt'), v('Jet_eta'), v('Jet_phi'), v('Jet_mass'))
        p.reg = (v('Jet_rawFactor'), v('Jet_UParTAK4RegPtRawCorr'), v('Jet_UParTAK4RegPtRawCorrNeutrino'))
        jets.append(p)
    f.Close()
    S.nano_jets = jets
    return jets


def nano_regress(S, jets, m):
    notes = []
    for name in ('b', 'bbar'):
        if name in m:
            j = jets[m[name][0]]
            raw, c, nu = j.reg
            if c > 0:
                f = (1 - raw) * c * nu
                jets[m[name][0]] = j.scaled(f)
                notes.append('%s x%.3f (rawFactor %.3f, UParT ptcorr %.3f ptnu %.3f)' % (name, f, raw, c, nu))
    missing = [k for k in ('b', 'bbar') if k not in m]
    S.notes['29_NanoAOD'] = 'regression ' + '; '.join(notes + (['no jet for ' + ' and '.join(missing)] if missing else []))


if __name__ == '__main__':
    main()
