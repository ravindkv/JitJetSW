#!/usr/bin/env python3
"""vertices_17_Vertex.py: the numbers of chapter 17 (the primary vertices), read with FWLite from the RECO file of
chapter 15, from the dump of plugins/RecoDump.cc (doTracks: the track -> TrackingParticle association) and from the
output of vertexAssoc_17_Vertex_cfg.py (the sorter run again: the score of each vertex, the vertex of each track).

    python3 vertices_17_Vertex.py ../15_CaloHit/out/step7_RECO_15_CaloHit.root out/dump_17_Vertex.root \\
        out/assoc_17_Vertex.root out/ledger_17_Vertex.txt > out/vertices_17_Vertex.txt

Sections (one per step of the chapter):
  1  the beam spot, against the true collisions of the crossing
  2  the tracks given to the vertex finding, and the clusters in z (the vertices before the fit cannot be read)
  3  the vertices after the fit, matched to the true collisions (by the tracks: the collision of most of their weight)
  4  the leading vertex and the association of the tracks (RECO and JME rules); the b jet
The true collision of a track: the collision of its TrackingParticle (quickTrackAssociatorByHits); a fake has none.
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import ROOT  # noqa: E402

QUALITY = {7: 'UsedInFit', 6: 'PrimaryDz', 5: 'PrimaryV0', 4: 'BTrack', 3: 'Unused', 2: 'OtherDz',
           1: 'NotReconstructedPrimary', 0: 'Unassigned'}


def collisions(ev):
    """The collisions of crossing 0: (event index) -> (x, y, z, number of charged TrackingParticles with hits)."""
    tvs = ev.get('vector<TrackingVertex>', ('mix', 'MergedTrackTruth'))
    first = {}
    for tv in tvs:
        e = tv.eventId()
        if e.bunchCrossing() != 0 or e.event() in first:
            continue
        p = tv.position()
        first[e.event()] = (p.x(), p.y(), p.z())
    return first


def main():
    reco, dumpf, assocf, ledger_path = sys.argv[1:5]
    ev = rc.Event(reco)
    av = rc.Event(assocf)
    jets = rc.signal_jets(ev)
    L = collections.OrderedDict()
    print('== vertices_17_Vertex: the primary vertices of the event 1:1:1, the mixed event')

    # -------------------------------------------------------------------------------------------- 1. beam spot
    print('\n-- 1. The beam spot')
    bs = ev.get('reco::BeamSpot', 'offlineBeamSpot')
    print('offlineBeamSpot (BeamSpotObjectsRcd of the global tag): x0 %.4f y0 %.4f z0 %.3f cm; sigma_z %.3f cm; width x %.1f y %.1f um; '
          'dx/dz %.2e dy/dz %.2e' % (bs.x0(), bs.y0(), bs.z0(), bs.sigmaZ(), 1e4 * bs.BeamWidthX(), 1e4 * bs.BeamWidthY(),
                                    bs.dxdz(), bs.dydz()))
    col = collisions(ev)
    zs = sorted(v[2] for v in col.values())
    n = len(zs)
    mz = sum(zs) / n
    sz = math.sqrt(sum((z - mz) ** 2 for z in zs) / (n - 1))
    mx = sum(v[0] for v in col.values()) / n
    my = sum(v[1] for v in col.values()) / n
    sx = math.sqrt(sum((v[0] - mx) ** 2 for v in col.values()) / (n - 1))
    sy = math.sqrt(sum((v[1] - my) ** 2 for v in col.values()) / (n - 1))
    print('true collisions of crossing 0 with a TrackingVertex (a particle with tracker hits): %d (the signal and %d of '
          'pileup); without one: the collisions %s of 0-%d' % (n, n - 1, sorted(set(range(max(col) + 1)) - set(col)), max(col)))
    print('   mean x %.4f y %.4f z %.3f cm; spread x %.1f um, y %.1f um, z %.3f cm' % (mx, my, mz, 1e4 * sx, 1e4 * sy, sz))
    sig = col[0]
    print('   the signal: x %.4f y %.4f z %.3f cm' % sig)
    near = sorted((abs(v[2] - sig[2]), k) for k, v in col.items() if k != 0)
    print('   the pileup collisions nearest in z to the signal: ' + ', '.join('%.3f cm' % d for d, _ in near[:4]))
    print('   pileup collisions within 0.2 cm of the signal: %d; within 1 cm: %d' % (
        sum(1 for d, _ in near if d < 0.2), sum(1 for d, _ in near if d < 1.0)))
    dens = (n - 1) / (math.sqrt(2 * math.pi) * bs.sigmaZ()) * math.exp(-0.5 * ((sig[2] - bs.z0()) / bs.sigmaZ()) ** 2)
    print('   expected from the beam spot for %d pileup collisions: %.1f per cm at the centre, %.1f per cm at the z of the '
          'signal (%.2f sigma_z from the centre): %.1f within 0.2 cm, %.1f within 1 cm' % (
              n - 1, (n - 1) / (math.sqrt(2 * math.pi) * bs.sigmaZ()), dens, (sig[2] - bs.z0()) / bs.sigmaZ(), 0.4 * dens,
              2 * dens))
    L['bs'] = (bs.z0(), bs.sigmaZ(), n, mz, sz)

    # -------------------------------------------------------------------------------------------- truth of the tracks
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    HP = ROOT.reco.TrackBase.highPurity
    trk = {r['idx']: r for r in rc.tree_rows(dumpf, 'trk')}
    tps = {r['idx']: r for r in rc.tree_rows(dumpf, 'tp')}

    def coll_of(i):
        r = trk.get(i)
        if r is None or r['tp'] < 0:
            return 'fake'
        if r['tpbx'] != 0:
            return 'oot'
        return r['tpev']

    ntrk_coll = collections.Counter(coll_of(i) for i in range(gt.size()) if gt[i].quality(HP))

    # -------------------------------------------------------------------------------------------- 2. selection
    print('\n-- 2. The tracks given to the vertex finding')
    unsorted = ev.get('vector<reco::Vertex>', 'unsortedOfflinePrimaryVertices')
    used = set()
    for v in unsorted:
        for k in range(v.tracksSize()):
            if v.trackWeight(v.trackRefAt(k)) > 0:
                used.add(v.trackRefAt(k).key())
    # TrackFilterForPVFinding (TkFilterParameters): the transverse impact parameter at the beam line, its significance
    # and error (the beam width added in quadrature: TransientTrack::stateAtBeamLine), the dz error, |eta|, chi2/ndof,
    # pixel and silicon layers with a measurement
    wx = bs.BeamWidthX()
    cuts = collections.OrderedDict((k, 0) for k in ('all', 'd0 significance < 4', 'd0 error < 1 cm', 'dz error < 1 cm',
                                                    '|eta| < 2.4', 'chi2/ndof < 10', 'pixel layers >= 2',
                                                    'silicon layers >= 5'))
    sel = set()
    lost_d0 = collections.Counter()
    for i, t in enumerate(gt):
        d0e = math.sqrt(t.dxyError() ** 2 + wx ** 2)
        tests = (True, abs(t.dxy(bs.position())) / d0e < 4, d0e < 1, t.dzError() < 1, abs(t.eta()) < 2.4,
                 t.normalizedChi2() < 10, t.hitPattern().pixelLayersWithMeasurement() >= 2,
                 t.hitPattern().trackerLayersWithMeasurement() >= 5)
        if not tests[1]:
            r_ = trk.get(i)
            if r_ is None or r_['tp'] < 0:
                lost_d0['fake'] += 1
            elif r_['tpbx'] != 0:
                lost_d0['out-of-time'] += 1
            else:
                tp = tps.get(int(r_['tp']))
                lost_d0['made more than 1 mm from the beam line' if tp and math.hypot(tp['vx'] - bs.x0(), tp['vy'] - bs.y0()) > 0.1
                        else 'made within 1 mm of the beam line'] += 1
        ok = True
        for k, passed in zip(cuts, tests):
            ok = ok and passed
            cuts[k] += ok
        if ok:
            sel.add(i)
    print('the track filter of the vertex finding (TkFilterParameters), cut after cut (the d0 significance with the beam '
          'width added in quadrature, as at the beam line): ' + ', '.join('%s %d' % kv for kv in cuts.items()))
    print('   the %d tracks that fail the d0 significance, by their particle: ' % sum(lost_d0.values()) +
          ', '.join('%s %d' % kv for kv in lost_d0.most_common()))
    c_sel = collections.Counter(coll_of(i) for i in sel)
    print('   selected: %d; signal %d, pileup %d, out-of-time %d, fake %d' % (
        len(sel), c_sel[0], sum(v for k, v in c_sel.items() if isinstance(k, int) and k > 0), c_sel['oot'], c_sel['fake']))
    print('   selected but in no vertex (weight > 0): %d; in a vertex but not selected here: %d' % (
        len(sel - used), len(used - sel)))
    L['sel'] = len(sel)
    print('generalTracks: %d, highPurity %d; tracks in a vertex fit (weight > 0) of unsortedOfflinePrimaryVertices: %d' % (
        gt.size(), sum(1 for t in gt if t.quality(HP)), len(used)))
    c_used = collections.Counter(coll_of(i) for i in used)
    print('   of which: signal %d, pileup %d, fake %d' % (c_used[0], sum(v for k, v in c_used.items() if isinstance(k, int) and k > 0),
                                                       c_used['fake']))
    L['used'] = len(used)

    # -------------------------------------------------------------------------------------------- 3. vertices
    print('\n-- 3. The vertices after the fit')
    opv = ev.get('vector<reco::Vertex>', 'offlinePrimaryVertices')
    wbs = ev.get('vector<reco::Vertex>', 'offlinePrimaryVerticesWithBS')
    fs = ev.get('vector<reco::Vertex>', 'firstStepPrimaryVertices')
    pvr = av.get('vector<reco::Vertex>', 'pvRECO')
    score = av.get('edm::ValueMap<float>', 'pvRECO')
    good = av.get('vector<reco::Vertex>', 'goodOfflinePrimaryVertices')
    print('unsortedOfflinePrimaryVertices %d, offlinePrimaryVertices %d (fake: %d), WithBS %d, firstStepPrimaryVertices %d, '
          'goodOfflinePrimaryVertices %d' % (unsorted.size(), opv.size(), sum(1 for v in opv if v.isFake()), wbs.size(),
                                              fs.size() if fs is not None else -1, good.size()))
    same = pvr.size() == opv.size() and all(abs(a.z() - b.z()) < 1e-6 and a.tracksSize() == b.tracksSize()
                                            for a, b in zip(pvr, opv))
    print('the sorter run again (vertexAssoc_17_Vertex_cfg.py) gives the same sorted collection: %s' % same)
    v0 = opv[0]
    vb = min(wbs, key=lambda v: abs(v.z() - v0.z()))
    print('vertex 0 without the beam-spot constraint: x %.4f +- %.4f, y %.4f +- %.4f, z %.4f +- %.4f cm, ndof %.1f' % (
        v0.x(), v0.xError(), v0.y(), v0.yError(), v0.z(), v0.zError(), v0.ndof()))
    print('the same vertex with it (offlinePrimaryVerticesWithBS): x %.4f +- %.4f, y %.4f +- %.4f, z %.4f +- %.4f cm, '
          'ndof %.1f' % (vb.x(), vb.xError(), vb.y(), vb.yError(), vb.z(), vb.zError(), vb.ndof()))
    print('   the true signal vertex: x %.4f y %.4f z %.4f' % sig)
    rows = []
    owner_of = {}
    for iv, v in enumerate(opv):
        if v.isFake():
            continue
        w = collections.defaultdict(float)
        ntr = 0
        sumpt2 = 0.
        for k in range(v.tracksSize()):
            ref = v.trackRefAt(k)
            wt = v.trackWeight(ref)
            if wt <= 0.5:
                continue
            ntr += 1
            sumpt2 += ref.pt() ** 2
            w[coll_of(ref.key())] += wt
        tot = sum(w.values())
        best = max(w.items(), key=lambda x: x[1]) if w else ('none', 0)
        rows.append(dict(i=iv, z=v.z(), ez=v.zError(), x=v.x(), y=v.y(), ndof=v.ndof(), chi2=v.chi2(), ntr=ntr,
                         sumpt2=sumpt2, score=score.get(iv) if score is not None else 0, coll=best[0],
                         purity=best[1] / tot if tot else 0, weights=dict(w)))
    # classification: matched (one vertex per collision), split (a second vertex of the same collision), fake
    by_coll = collections.defaultdict(list)
    for r in rows:
        if isinstance(r['coll'], int):
            by_coll[r['coll']].append(r)
    for c, rs in by_coll.items():
        rs.sort(key=lambda r: -r['weights'][c])
        rs[0]['class'] = 'matched'
        for r in rs[1:]:
            r['class'] = 'split'
    for r in rows:
        r.setdefault('class', 'fake')
        if r['class'] == 'matched':
            others = sorted((v, k) for k, v in r['weights'].items() if k != r['coll'] and isinstance(k, int))
            if others and others[-1][0] > 0.3 * r['weights'][r['coll']]:
                r['class'] = 'merged'
    print('%4s %9s %7s %6s %6s %8s %10s %10s %10s %7s %8s' % ('rank', 'z [cm]', 'dz[um]', 'ndof', 'tracks', 'sum pt2',
                                                           'score', 'collision', 'true z', 'purity', 'class'))
    for r in rows:
        tz = col[r['coll']][2] if isinstance(r['coll'], int) else float('nan')
        print('%4d %9.4f %7.0f %6.1f %6d %8.1f %10.1f %10s %10.4f %7.2f %8s' % (
            r['i'], r['z'], 1e4 * r['ez'], r['ndof'], r['ntr'], r['sumpt2'], r['score'],
            'signal' if r['coll'] == 0 else ('PU %s' % r['coll'] if isinstance(r['coll'], int) else r['coll']), tz,
            r['purity'], r['class']))
    print('the composition of the vertices near the signal (|z - z_signal| < 0.2 cm) [sum of track weights > 0.5, by collision]:')
    for r in rows:
        if abs(r['z'] - sig[2]) < 0.2:
            print('   rank %2d z %.4f: ' % (r['i'], r['z']) + ', '.join(
                '%s %.1f' % ('signal' if k == 0 else ('PU %s' % k if isinstance(k, int) else k), w)
                for k, w in sorted(r['weights'].items(), key=lambda x: -x[1])))
            if r['i'] == 0:
                continue
            v = opv[r['i']]
            for k in range(v.tracksSize()):
                ref = v.trackRefAt(k)
                wt = v.trackWeight(ref)
                if wt > 0.5 and coll_of(ref.key()) == 0:
                    tp = tps.get(int(trk[ref.key()]['tp']))
                    print('      its signal track: pt %.2f, weight %.2f; sigma_dz %.3f cm, dz to this vertex %+.3f, to vertex 0 '
                          '%+.3f; the particle: pdg %d, made at r %.2f cm, z %.2f cm' % (
                              ref.pt(), wt, ref.dzError(), ref.dz(v.position()), ref.dz(opv[0].position()), tp['pdg'],
                              math.hypot(tp['vx'], tp['vy']), tp['vz']))
    cls = collections.Counter(r['class'] for r in rows)
    print('classes: ' + ', '.join('%s %d' % (k, cls[k]) for k in ('matched', 'merged', 'split', 'fake')))
    # the collisions: found or not
    found = {r['coll'] for r in rows if r['class'] in ('matched', 'merged')}
    nfound = len(found)
    reco2 = [c for c in col if ntrk_coll[c] >= 2]
    print('true collisions: %d; with at least 2 highPurity tracks: %d; with a vertex of their own: %d' % (
        len(col), len(reco2), nfound))
    lost = sorted(c for c in reco2 if c not in found)
    for c in lost:
        nearest = min(rows, key=lambda r: abs(r['z'] - col[c][2]))
        print('   collision %2d (z %.3f cm, %d highPurity tracks) has no vertex of its own; the nearest vertex (rank %d) is %.3f cm '
              'away and belongs to %s' % (c, col[c][2], ntrk_coll[c], nearest['i'], abs(nearest['z'] - col[c][2]),
                                          'the signal' if nearest['coll'] == 0 else 'collision %s' % nearest['coll']))
    res = [1e4 * (r['z'] - col[r['coll']][2]) for r in rows if r['class'] in ('matched', 'merged')]
    res.sort()
    print('z of the vertex minus the true z, over the matched vertices [um]: median %.0f, 68 %% within %.0f' % (
        res[len(res) // 2], sorted(abs(x) for x in res)[int(0.68 * len(res))]))
    L['vertices'] = (len(rows), cls, len(col), len(reco2), nfound)

    # -------------------------------------------------------------------------------------------- 4. leading vertex
    print('\n-- 4. The leading vertex and the tracks it owns')
    sigr = [r for r in rows if r['coll'] == 0]
    sr = min(sigr, key=lambda r: r['i'])
    print('the signal vertex: rank %d, z %.4f +- %.4f cm, x %.4f y %.4f; true z %.4f: %+.0f um; %d tracks (weight > 0.5), '
          'purity %.2f' % (sr['i'], sr['z'], sr['ez'], sr['x'], sr['y'], sig[2], 1e4 * (sr['z'] - sig[2]), sr['ntr'], sr['purity']))
    print('scores (PrimaryVertexSorting::score: the tracks of the vertex, pt scaled by (pt - sigma_pt)/pt, clustered into '
          'anti-kT 0.4 jets; sum of (0.8 pt_jet)^2, plus (MET - 2 sqrt(sum ET))^2 if positive): ' +
          ', '.join('rank %d %.1f' % (r['i'], r['score']) for r in rows[:5]))
    print('the score of vertex 0 over vertex 1: %.1f' % (rows[0]['score'] / rows[1]['score']))
    L['signal'] = (sr['i'], sr['z'], sig[2], sr['ntr'], rows[0]['score'], rows[1]['score'])
    # association of the tracks: RECO and JME
    for lab in ('pvRECO', ('pvJME', 'original')):
        cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
        assoc = av.get('edm::Association<vector<reco::Vertex> >', lab)
        qual = av.get('edm::ValueMap<int>', lab)
        q = collections.Counter()
        for k in range(cands.size()):
            q[(qual.get(k), 'PV0' if assoc.get(k).isNonnull() and assoc.get(k).key() == 0 else
               ('other' if assoc.get(k).isNonnull() else 'none'))] += 1
        print('%s: the %d tracks given to the sorter (highPurity, pt > 0.3 GeV, near a vertex) by quality and vertex: ' % (
            lab if isinstance(lab, str) else 'pvJME (JME rules)', cands.size()) + ', '.join('%s/%s %d' % (QUALITY[a], b, v) for (a, b), v in sorted(q.items(), key=lambda x: -x[0][0])))
    cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
    qr_, qj_ = av.get('edm::ValueMap<int>', 'pvRECO'), av.get('edm::ValueMap<int>', ('pvJME', 'original'))
    ar_, aj_ = av.get('edm::Association<vector<reco::Vertex> >', 'pvRECO'), av.get('edm::Association<vector<reco::Vertex> >', ('pvJME', 'original'))
    trans = collections.Counter()
    for k in range(cands.size()):
        a, b = ar_.get(k), aj_.get(k)
        trans[(QUALITY[qr_.get(k)] + ('/PV0' if a.isNonnull() and a.key() == 0 else '/other'),
               QUALITY[qj_.get(k)] + ('/PV0' if b.isNonnull() and b.key() == 0 else '/other'))] += 1
    print('RECO rules -> JME rules, the tracks whose quality or vertex 0 changes: ' + ', '.join(
        '%s -> %s %d' % (a, b, n) for (a, b), n in sorted(trans.items(), key=lambda x: -x[1]) if a != b))
    # the b jet, JME association
    cands = av.get('vector<reco::RecoChargedRefCandidate>', 'trackRefsForJetsBeforeSorting')
    assoc = av.get('edm::Association<vector<reco::Vertex> >', ('pvJME', 'original'))
    qual = av.get('edm::ValueMap<int>', ('pvJME', 'original'))
    jb = jets['b']
    vjme = av.get('vector<reco::Vertex>', 'goodOfflinePrimaryVertices')
    a_reco = av.get('edm::Association<vector<reco::Vertex> >', 'pvRECO')
    q_reco = av.get('edm::ValueMap<int>', 'pvRECO')
    table = collections.defaultdict(lambda: [0, 0.0])
    lines = []
    for k in range(cands.size()):
        c = cands[k]
        if rc.dr(c.eta(), c.phi(), jb.eta(), jb.phi()) >= 0.4:
            continue
        key = c.track().key()  # the index in generalTracks (the track itself is in the RECO file, not in assocf)
        truth = coll_of(key)
        t = 'signal' if truth == 0 else ('pileup' if isinstance(truth, int) else 'fake')
        a = assoc.get(k)
        where = 'PV0' if a.isNonnull() and a.key() == 0 else ('other vertex' if a.isNonnull() else 'no vertex')
        table[(where, t)][0] += 1
        table[(where, t)][1] += c.pt()
        tp = tps.get(int(trk[key]['tp'])) if key in trk and trk[key]['tp'] >= 0 else None
        who = ('%d r=%.2f z=%.2f' % (tp['pdg'], math.hypot(tp['vx'], tp['vy']), tp['vz'])) if tp and t == 'signal' else ''
        ar = a_reco.get(k)
        lines.append((c.pt(), t, where, QUALITY[qual.get(k)], gt[key].dz(opv[0].position()),
                      a.key() if a.isNonnull() else -1, gt[key].dz(vjme[a.key()].position()) if a.isNonnull() else 0.,
                      who, (ar.key() if ar.isNonnull() else -1, QUALITY[q_reco.get(k)]), key))
    print('b jet (Delta R < 0.4): the tracks given to the sorter, by the JME association and by truth [number, sum pt GeV]:')
    for where in ('PV0', 'other vertex', 'no vertex'):
        print('   %-13s ' % where + ', '.join('%s %d (%.1f)' % (t, table[(where, t)][0], table[(where, t)][1])
                                              for t in ('signal', 'pileup', 'fake')))
    L['bjet'] = {k: tuple(v) for k, v in table.items()}
    print('   the tracks, by pt: pt, truth, JME: vertex (quality), its rank in goodOfflinePrimaryVertices and z, dz to it '
          'and to vertex 0 [cm]; RECO rules: vertex (quality); the signal particle: pdg id, production r and z [cm]')
    print('   (sigma_dz: the error of the track on dz; in a fit: the largest weight the track has in a vertex of '
          'unsortedOfflinePrimaryVertices)')
    for pt, t, where, qn, dz, kv, dza, who, (kr, qr), key in sorted(lines, reverse=True):
        wmax = max([v.trackWeight(v.trackRefAt(j)) for v in unsorted for j in range(v.tracksSize())
                    if v.trackRefAt(j).key() == key] or [0.])
        print('      pt %6.2f  %-7s -> %-13s (%-9s) vertex %2d (z %7.3f)  dz %+.3f  dz(PV0) %+.3f  sigma_dz %.3f  in a fit %.2f'
              ' | RECO: %2d (%-9s) | %s' % (pt, t, where, qn, kv, vjme[kv].z() if kv >= 0 else 0., dza, dz,
                                            gt[key].dzError(), wmax, kr, qr, who))
    write_ledger(ledger_path, L)


def write_ledger(path, L):
    with open(path, 'w') as f:
        w = lambda s='': f.write(s + '\n')  # noqa: E731
        w('== ledger_17_Vertex: the primary vertices of the event 1:1:1, the mixed event')
        w()
        w('-- 1. Energy: nothing added, nothing removed. The charged pt of the b jet (Delta R < 0.4, the tracks the')
        w('      sorter sees) by the vertex the JME association gives it, and by truth [number, GeV]')
        b = L['bjet']
        w('%-14s %16s %16s %16s' % ('', 'signal', 'pileup', 'fake'))
        for where in ('PV0', 'other vertex', 'no vertex'):
            w('%-14s ' % where + ' '.join('%5d %10.1f' % b.get((where, t), (0, 0.0)) for t in ('signal', 'pileup', 'fake')))
        w()
        w('-- 2. The decision: which collision is the leading vertex')
        nv, cls, ncol, nrec, nfound = L['vertices']
        w('true collisions of crossing 0: %d; with at least 2 highPurity tracks: %d; with a vertex of their own: %d' % (ncol, nrec, nfound))
        w('vertices (offlinePrimaryVertices, not fake): %d: ' % nv + ', '.join('%s %d' % (k, cls[k]) for k in ('matched', 'merged', 'split', 'fake')))
        rank, z, tz, ntr, s0, s1 = L['signal']
        w('the signal vertex: rank %d; z %.4f cm, true %.4f cm (%+.0f um); %d tracks; score of vertex 0 %.1f, of vertex 1 %.1f (ratio %.1f)' % (
            rank, z, tz, 1e4 * (z - tz), ntr, s0, s1, s0 / s1))
        w('## ledger vertices=%d leading_is_signal=%d dz_um=%.0f bjet_PV0_signal=%.1f bjet_PV0_pileup=%.1f' % (
            nv, int(rank == 0), 1e4 * (z - tz), b.get(('PV0', 'signal'), (0, 0.0))[1], b.get(('PV0', 'pileup'), (0, 0.0))[1]))


if __name__ == '__main__':
    main()
