"""recoTruth.py: the truth of the signal that the reconstruction chapters (18_Lepton, 19_PFCluster) compare with.

- ancestry(p, n): the pdgIds of the mothers of a generator particle, without repeats
- SimFamily(ev): the Geant4 record of the signal (g4SimHits of the process SIMFULL: SimTracks, SimVertices, the ECAL
  PCaloHits), carried into the RECO file by FEVTDEBUGHLT; the energy of the signal particles in each ECAL crystal and
  the generator particle each SimTrack comes from. The pileup has no SimTracks in the file.
Run under cmsenv; used by the FWLite scripts of the chapters.
"""
import collections


def ancestry(p, n=6):
    out = []
    while p.numberOfMothers() > 0 and len(out) < n:
        p = p.mother(0)
        if not out or out[-1] != p.pdgId():
            out.append(p.pdgId())
    return out


class SimFamily:
    """The Geant4 truth of the signal (g4SimHits of SIMFULL: SimTracks, SimVertices, ECAL PCaloHits): for every ECAL
    crystal the energy of the signal particles in it, by the SimTrack that entered the calorimeter; for each SimTrack its
    generator ancestor (the first SimTrack up the chain with a genpartIndex) and whether it descends from a given track.
    The pileup has no SimTracks in this file: its energy in a crystal is the rec-hit minus this."""

    def __init__(self, ev):
        self.gp = ev.get('vector<reco::GenParticle>', 'genParticles')
        st = ev.get('vector<SimTrack>', ('g4SimHits', '', 'SIMFULL'))
        sv = ev.get('vector<SimVertex>', ('g4SimHits', '', 'SIMFULL'))
        self.byid, self.parent = {}, {}
        for t in st:
            self.byid[t.trackId()] = t
            v = None if t.noVertex() else sv[t.vertIndex()]
            self.parent[t.trackId()] = v.parentIndex() if v is not None and not v.noParent() else -1
        self.sim = collections.defaultdict(list)
        for lab in ('EcalHitsEB', 'EcalHitsEE'):
            for h in ev.get('vector<PCaloHit>', ('g4SimHits', lab, 'SIMFULL')):
                self.sim[h.id()].append((h.geantTrackId(), h.energy()))
        self._anc = {}

    def ancestor(self, tid):
        if tid not in self._anc:
            a, n = tid, 0
            while a in self.byid and self.byid[a].genpartIndex() < 0 and n < 500:
                a, n = self.parent.get(a, -1), n + 1
            self._anc[tid] = a
        return self._anc[tid]

    def descends(self, tid, root):
        n = 0
        while tid in self.byid and n < 500:
            if tid == root:
                return True
            tid, n = self.parent.get(tid, -1), n + 1
        return False

    def in_crystals(self, hits_fractions, root=None):
        """Signal energy in the crystals (with their fractions): total, from the family of root, by generator ancestor."""
        tot, fam, by = 0., 0., collections.Counter()
        for detid, frac in hits_fractions:
            for tid, e in self.sim.get(detid, []):
                tot += e * frac
                if root is not None and self.descends(tid, root):
                    fam += e * frac
                a = self.byid.get(self.ancestor(tid))
                by[(a.type(), round(a.momentum().E(), 1), tuple(ancestry(self.gp[a.genpartIndex() - 1], 3)))
                   if a else (0, 0., ())] += e * frac
        return tot, fam, by


class TrackOrigin:
    """Where the track of a reconstructed candidate comes from (chapters 25-28): the candidate is matched to generalTracks
    by direction (dR < 0.01, the same charge; a PF electron carries the energy of its ECAL cluster, so the pT is not
    used), the track to its TrackingParticle by the hit association of chapter 16 (test/16_Track/out/dump_16_Track.root,
    tree trk: the TrackingParticle that made at least 75 % of its clusters), and the TrackingParticle, up its parents,
    to the generator particle of the signal (TrackingParticle::genParticles). The TrackingParticles of all crossings are
    in the RECO file (mix:MergedTrackTruth): a track of a pileup collision is told by its crossing and collision.

        to = TrackOrigin(reco_event, dump_path); o = to.of(candidate)
        o['kind']: 'B-', 'B+', 'signal' (the signal, not from a B hadron), 'pileup', 'fake' (no TrackingParticle),
                   'notrack' (no generalTrack in the direction); o['gen'] the generator particle (or None), o['text']
    """

    B_IDS = (511, 521, 531, 541, 5122, 5132, 5232, 5332, 513, 523, 533)

    def __init__(self, ev, dump_path):
        import recoCommon as rc
        self.rc = rc
        self.tracks = ev.get('vector<reco::Track>', 'generalTracks')
        self.tps = ev.get('vector<TrackingParticle>', ('mix', 'MergedTrackTruth'))
        self.trk = {r['idx']: r for r in rc.tree_rows(dump_path, 'trk')}
        self._dirs = [(t.eta(), t.phi(), t.charge(), t.pt()) for t in self.tracks]

    def track_of(self, c):
        best, bdr = -1, 0.01
        for i, (eta, phi, q, pt) in enumerate(self._dirs):
            if q != c.charge():
                continue
            d = self.rc.dr(eta, phi, c.eta(), c.phi())
            if d < bdr:
                best, bdr = i, d
        return best

    def gen_of_tp(self, tp, n=0):
        if tp.genParticles().size() > 0:
            return tp.genParticles()[0].get(), tp
        pv = tp.parentVertex()
        if n > 20 or pv.isNull() or pv.get().sourceTracks().size() == 0:
            return None, tp
        return self.gen_of_tp(pv.get().sourceTracks()[0].get(), n + 1)

    def of(self, c):
        i = self.track_of(c)
        if i < 0:
            return dict(kind='notrack', gen=None, track=-1, text='no generalTrack')
        r = self.trk.get(i)
        if r is None or r['tp'] < 0:
            return dict(kind='fake', gen=None, track=i, text='no TrackingParticle (track %d)' % i)
        tp = self.tps[int(r['tp'])]
        bx, evn = int(r['tpbx']), int(r['tpev'])
        if bx != 0 or evn != 0:
            return dict(kind='pileup', gen=None, track=i, bx=bx, ev=evn,
                        text='pileup (bx %d, collision %d), %s %d' % (bx, evn, 'TP', tp.pdgId()))
        g, root = self.gen_of_tp(tp)
        if g is None:
            return dict(kind='signal', gen=None, track=i, text='signal, Geant4 secondary %d' % tp.pdgId())
        ids = [g.pdgId()] + ancestry(g, 30)
        kind = 'B-' if -521 in ids else 'B+' if (521 in ids or 523 in ids) else 'B' if any(abs(x) in self.B_IDS for x in ids) else 'signal'
        via = ''
        for x in ids[1:]:
            if abs(x) in (310, 421, 423, 10421, 411, 413, 431, 4122):
                via = {310: 'K0S', 421: 'D0', 423: 'D*0', 10421: 'D*0_0', 411: 'D+', 413: 'D*+', 431: 'Ds', 4122: 'Lc'}[abs(x)]
                break
        sec = '' if root is tp else ' (Geant4 %d from it)' % tp.pdgId()
        return dict(kind=kind, gen=g, track=i, text='%s: %d%s%s' % (kind, g.pdgId(), (' of the ' + via) if via else '', sec))
