#!/usr/bin/env python3
"""tracks_16_Track.py: the numbers of chapter 16 (the tracks), read with FWLite from the RECO file of chapter 15 and
from the dump of plugins/RecoDump.cc (doTracker, doTracks: the clusters with their TrackingParticle, the tracks of
generalTracks with their TrackingParticle and their hits, the charged in-time TrackingParticles with their track).

    python3 tracks_16_Track.py ../15_CaloHit/out/step7_RECO_15_CaloHit.root out/dump_16_Track.root \\
        out/ledger_16_Track.txt > out/tracks_16_Track.txt

Sections (one per step of the chapter):
  1  clusters and hits: per subdetector, by origin (signal, in-time pileup, out-of-time pileup, no particle), in the jets
  2  one iteration (initialStep): seeds, candidates, tracks, the classifier; one track of the b jet followed
  3  the iterations: seeds, candidates, tracks, high purity; the clusters masked; the merging; generalTracks by iteration
  4  the tracks and the truth: efficiency, fakes, duplicates; the tracks of the two jets; the displaced tracks of the b jet
Origins: a cluster or a track is 'signal' if its TrackingParticle (by hits, quickTrackAssociatorByHits /
ClusterTPAssociation) comes from the signal collision (bunch crossing 0, event 0), 'in-time' from another collision of
crossing 0, 'out-of-time' from another crossing, 'fake' (track) or 'noise' (cluster) without one.
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import ROOT  # noqa: E402

ITERATIONS = ['initialStep', 'lowPtQuadStep', 'highPtTripletStep', 'lowPtTripletStep', 'detachedQuadStep',
              'detachedTripletStep', 'pixelPairStep', 'mixedTripletStep', 'pixelLessStep', 'tobTecStep']
# the masks of recoDump_cfg.py (bit k of 'mask': the cluster is masked when iteration MASKED_BY[k] runs)
MASKED_BY = ITERATIONS[1:]
# 'trackable': the defaults of the TrackingParticle selector of the tracking validation in CMSSW_15_0_5
# (CommonTools/RecoAlgos/python/trackingParticleRefSelector_cfi.py: ptMin 0.9, |rapidity| < 2.4, tip 3.5, lip 30 cm)
TRACKABLE = dict(ptmin=0.9, etamax=2.4, rmax=3.5, zmax=30.)


def origin_tp(tp, bx, ev):
    if tp < 0:
        return 'none'
    if bx != 0:
        return 'out-of-time'
    return 'signal' if ev == 0 else 'in-time'


def pixel_layer(raw):
    """Layer of a phase-1 pixel DetId (TrackerTopology, phase-1 bit layout): BPix layer 1-4, FPix disk 1-3."""
    sub = (raw >> 25) & 0x7
    if sub == 1:
        return 'BPix%d' % ((raw >> 20) & 0xF)
    if sub == 2:
        return 'FPix%d_%s' % ((raw >> 18) & 0xF, 'neg' if ((raw >> 23) & 0x3) == 1 else 'pos')
    return rc.TRACKER.get(sub, '?')


G4_PROCESS = {14: 'conversion', 201: 'decay', 121: 'hadronic interaction', 2: 'ionisation (delta ray)', 3: 'bremsstrahlung'}


def ancestry(tp):
    """Where a TrackingParticle comes from: the generator chain up to the b quark, or the Geant4 parent and process."""
    if not tp.genParticles().empty():
        g = tp.genParticles()[0].get()
        chain = []
        while g.numberOfMothers() > 0 and len(chain) < 6:
            g = g.mother(0)
            chain.append('%d' % g.pdgId())
            if abs(g.pdgId()) in (1, 2, 3, 4, 5, 21) or g.status() in (21, 23):
                break
        return 'generator: ' + ' <- '.join(chain)
    pv = tp.parentVertex()
    src = ['%d (pt %.1f)' % (x.pdgId(), x.pt()) for x in pv.sourceTracks()]
    proc = [G4_PROCESS.get(v.processType(), 'process %d' % v.processType()) for v in pv.g4Vertices()]
    return 'Geant4: %s of %s' % (proc[0] if proc else '?', src[0] if src else 'a particle without a TrackingParticle')


def main():
    reco, dumpf, ledger_path = sys.argv[1:4]
    ev = rc.Event(reco)
    jets = rc.signal_jets(ev)
    gps = ev.get('vector<reco::GenParticle>', 'genParticles')
    pv = next(p for p in gps if abs(p.pdgId()) == 5 and p.status() == 23)
    vx, vy, vz = pv.vx(), pv.vy(), pv.vz()
    bs = ev.get('reco::BeamSpot', 'offlineBeamSpot')
    L = collections.OrderedDict()
    print('== tracks_16_Track: the tracks of the event 1:1:1, the mixed event')
    print('signal collision at (%.4f, %.4f, %.3f) cm; beam spot (%.4f, %.4f, %.3f) cm, sigma_z %.2f cm, width x %.1f um y %.1f um' % (
        vx, vy, vz, bs.x0(), bs.y0(), bs.z0(), bs.sigmaZ(), 1e4 * bs.BeamWidthX(), 1e4 * bs.BeamWidthY()))
    for name in ('b', 'bbar'):
        j = jets[name]
        print('signal jet %-4s ak4GenJet pt %.1f eta %.3f phi %.3f' % (name, j.pt(), j.eta(), j.phi()))

    # -------------------------------------------------------------------------------------------- 1. clusters
    print('\n-- 1. Clusters and hits')
    cl = rc.tree_rows(dumpf, 'tkcl')
    by = collections.defaultdict(collections.Counter)
    injet = {n: collections.Counter() for n in jets}
    for c in cl:
        o = origin_tp(c['tp'], c['tpbx'], c['tpev'])
        sub = rc.TRACKER[c['subdet']]
        by[sub][o] += 1
        by[sub]['all'] += 1
        dx, dy, dz = c['x'] - vx, c['y'] - vy, c['z'] - vz
        r = math.hypot(dx, dy)
        eta = math.asinh(dz / r) if r > 0 else 0.
        phi = math.atan2(dy, dx)
        for n, j in jets.items():
            if rc.dr(eta, phi, j.eta(), j.phi()) < 0.4:
                injet[n][o] += 1
                injet[n]['all'] += 1
    origins = ['signal', 'in-time', 'out-of-time', 'none']
    print('%-6s %8s ' % ('', 'clusters') + ' '.join('%12s' % o for o in origins))
    tot = collections.Counter()
    for sub in ('PXB', 'PXF', 'TIB', 'TID', 'TOB', 'TEC'):
        d = by[sub]
        tot.update(d)
        print('%-6s %8d ' % (sub, d['all']) + ' '.join('%12d' % d[o] for o in origins))
    print('%-6s %8d ' % ('all', tot['all']) + ' '.join('%12d' % tot[o] for o in origins))
    L['clusters'] = tot
    for n in jets:
        d = injet[n]
        print('in the %s jet (Delta R < 0.4 seen from the signal collision): %d clusters; ' % (n, d['all']) +
              ', '.join('%s %d' % (o, d[o]) for o in origins))
    sizes = collections.defaultdict(list)
    for c in cl:
        sizes[rc.TRACKER[c['subdet']]].append(c['size'])
    print('cluster size (pixels or strips), median: ' + ' '.join('%s %d' % (s, sorted(v)[len(v) // 2]) for s, v in sizes.items()))
    pix = ev.get('edmNew::DetSetVector<SiPixelRecHit>', 'siPixelRecHits')
    mat = ev.get('edmNew::DetSetVector<SiStripMatchedRecHit2D>', ('siStripMatchedRecHits', 'matchedRecHit'))
    rphi = ev.get('edmNew::DetSetVector<SiStripRecHit2D>', ('siStripMatchedRecHits', 'rphiRecHit'))
    ster = ev.get('edmNew::DetSetVector<SiStripRecHit2D>', ('siStripMatchedRecHits', 'stereoRecHit'))
    print('rec-hits: pixel %d; strip r-phi %d, stereo %d, matched (r-phi + stereo pairs) %d' % (
        pix.dataSize(), rphi.dataSize() if rphi is not None else -1, ster.dataSize() if ster is not None else -1, mat.dataSize() if mat is not None else -1))

    # -------------------------------------------------------------------------------------------- 3 (counts first)
    def hp_count(label):
        m = ev.get('vector<unsigned char>', (label, 'QualityMasks'))
        return (sum(1 for q in m if ord(q) & 4), sum(1 for q in m if ord(q) & 1), m.size()) if m is not None else (-1, -1, -1)

    counts = collections.OrderedDict()
    loose = {}
    for it in ITERATIONS:
        loose[it] = hp_count(it)[1]
        s = ev.get('vector<TrajectorySeed>', it + 'Seeds')
        c = ev.get('vector<TrackCandidate>', it + 'TrackCandidates')
        t = ev.get('vector<reco::Track>', it + 'Tracks')
        counts[it] = (s.size(), c.size(), t.size(), hp_count(it)[0])
    for it, sl, cl_, tl, cls in (('jetCoreRegionalStep', ['jetCoreRegionalStepSeedsBarrel', 'jetCoreRegionalStepSeedsEndcap'],
                                  ['jetCoreRegionalStepBarrelTrackCandidates', 'jetCoreRegionalStepEndcapTrackCandidates'],
                                  'jetCoreRegionalStepTracks', 'jetCoreRegionalStep'),
                                 ('displacedRegionalStep', ['displacedRegionalStepSeeds'], ['displacedRegionalStepTrackCandidates'],
                                  'displacedRegionalStepTracks', 'displacedRegionalStep'),
                                 ('muonSeededStepInOut', ['muonSeededSeedsInOut'], [], 'muonSeededTracksInOut', 'muonSeededTracksInOutClassifier'),
                                 ('muonSeededStepOutIn', ['muonSeededSeedsOutIn'], [], 'muonSeededTracksOutIn', 'muonSeededTracksOutInClassifier')):
        ns = sum(x.size() for x in (ev.get('vector<TrajectorySeed>', l) for l in sl) if x is not None)
        nc = sum(x.size() for x in (ev.get('vector<TrackCandidate>', l) for l in cl_) if x is not None) if cl_ else -1
        t = ev.get('vector<reco::Track>', tl)
        counts[it] = (ns, nc, t.size() if t is not None else -1, hp_count(cls)[0])
        loose[it] = hp_count(cls)[1]
    jc = ev.get('vector<reco::CaloJet>', 'ak4CaloJetsForTrk')
    jcore = [j for j in jc if j.pt() > 100 and abs(j.eta()) < 2.5] if jc is not None else []
    calo_b = max((j for j in jc), key=lambda j: -rc.dr(j.eta(), j.phi(), jets['b'].eta(), jets['b'].phi())) if jc is not None and jc.size() else None

    # -------------------------------------------------------------------------------------------- 2. initialStep
    print('\n-- 2. One iteration: initialStep')
    s, c, t, h = counts['initialStep']
    m = ev.get('vector<float>', ('initialStep', 'MVAValues'))
    q = ev.get('vector<unsigned char>', ('initialStep', 'QualityMasks'))
    nl = sum(1 for x in q if ord(x) & 1)
    nt = sum(1 for x in q if ord(x) & 2)
    print('seeds (CA quadruplets of pixel hits) %d -> track candidates (mkFit) %d -> tracks (Kalman fit) %d -> '
          'classifier (DNN): loose %d, tight %d, highPurity %d' % (s, c, t, nl, nt, h))
    mv = sorted(m)
    print('   DNN output: min %.3f median %.3f max %.3f; cuts loose -0.35, tight 0.1, highPurity 0.28' % (mv[0], mv[len(mv) // 2], mv[-1]))
    seeds = ev.get('vector<TrajectorySeed>', 'initialStepSeeds')
    lay = collections.Counter()
    for sd in seeds:
        lay['+'.join(pixel_layer(h.geographicalId().rawId()) for h in sd.recHits())] += 1
    print('   seeds by layers: ' + ', '.join('%s %d' % (k, v) for k, v in lay.most_common()))
    L['initialStep'] = (s, c, t, h)

    # the tracks of the dump: generalTracks with their TrackingParticle
    trk = rc.tree_rows(dumpf, 'trk')
    tps = rc.tree_rows(dumpf, 'tp')
    truth = ev.get('vector<TrackingParticle>', ('mix', 'MergedTrackTruth'))  # tp['idx'] is the index in it
    tp_by = {p['idx']: p for p in tps}
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    hits = collections.defaultdict(list)
    for hrow in rc.tree_rows(dumpf, 'trkhit'):
        hits[hrow['trk']].append(hrow)
    HP = ROOT.reco.TrackBase.highPurity

    def tdir(i):
        tr = gt[i]
        return tr.eta(), tr.phi()

    def in_jet(i, name, r=0.4):
        e, p = tdir(i)
        return rc.dr(e, p, jets[name].eta(), jets[name].phi()) < r

    # the track of the b jet followed: the signal track of initialStep with the highest pt in the b jet
    cand = [r for r in trk if r['tpbx'] == 0 and r['tpev'] == 0 and r['tp'] >= 0 and in_jet(r['idx'], 'b')
            and ROOT.reco.TrackBase.algoName(gt[r['idx']].originalAlgo()) == 'initialStep']
    f = max(cand, key=lambda r: gt[r['idx']].pt())
    tr = gt[f['idx']]
    hp = tr.hitPattern()
    print('the track followed: generalTracks[%d], pt %.2f +- %.2f GeV, eta %.3f, phi %.3f, charge %+d, iteration %s, %s' % (
        f['idx'], tr.pt(), tr.ptError(), tr.eta(), tr.phi(), tr.charge(), ROOT.reco.TrackBase.algoName(tr.originalAlgo()),
        'highPurity' if tr.quality(HP) else 'not highPurity'))
    print('   hits: %d valid (pixel %d, strip %d), %d layers with a measurement (pixel %d), %d missing inner, %d lost; '
          'chi2/ndof %.2f/%d; dxy %.4f cm, dz %.3f cm (to the beam spot)' % (
              hp.numberOfValidHits(), hp.numberOfValidPixelHits(), hp.numberOfValidStripHits(),
              hp.trackerLayersWithMeasurement(), hp.pixelLayersWithMeasurement(),
              hp.numberOfLostHits(ROOT.reco.HitPattern.MISSING_INNER_HITS),
              hp.numberOfLostHits(ROOT.reco.HitPattern.TRACK_HITS), tr.chi2(), int(tr.ndof()),
              tr.dxy(bs.position()), tr.dz(bs.position())))
    try:
        sd = tr.seedRef().get()
        print('   its seed: %d hits on %s' % (sd.nHits(), '+'.join(pixel_layer(h.geographicalId().rawId()) for h in sd.recHits())))
    except Exception as e:  # noqa: BLE001
        print('   its seed: not readable (%s)' % type(e).__name__)
    p = tp_by.get(f['tp'])
    if p:
        print('   its TrackingParticle (%.0f %% of the hits shared): pdg %d, pt %.2f GeV, eta %.3f, produced at r = %.3f cm, z = %.3f cm, %d tracker hits on %d layers' % (
            100 * f['frac'], p['pdg'], p['pt'], p['eta'], math.hypot(p['vx'], p['vy']), p['vz'], p['hits'], p['layers']))
    hs = sorted(hits[f['idx']], key=lambda hrow: math.hypot(hrow['x'], hrow['y']))
    print('   hits (subdetector+layer: r, z in cm, the middle of the strip for a strip hit, and the strip length):')
    for hrow in hs:
        print('      %s%d  r %6.2f  z %8.2f  %s' % (rc.TRACKER[hrow['subdet']], hrow['layer'], math.hypot(hrow['x'], hrow['y']), hrow['z'],
                                              'pixel' if hrow['subdet'] <= 2 else 'strip %.1f cm' % hrow['striplen']))
    L['followed'] = (f['idx'], tr.pt(), p['pt'] if p else 0)

    # -------------------------------------------------------------------------------------------- 3. iterations
    print('\n-- 3. The iterations and the merged collection')
    print('%-22s %8s %10s %8s %8s %8s' % ('iteration', 'seeds', 'candidates', 'tracks', 'loose', 'HP'))
    for it, (s, c, t, h) in counts.items():
        print('%-22s %8d %10s %8d %8d %8d' % (it, s, c if c >= 0 else '-', t, loose[it], h))
    print('sum over the ten iterations of iterativeTkConfig.py: tracks %d, loose %d, highPurity %d' % (
        sum(counts[it][2] for it in ITERATIONS), sum(loose[it] for it in ITERATIONS), sum(counts[it][3] for it in ITERATIONS)))
    print('jets for the jet-core iteration (ak4CaloJetsForTrk, pt > 100 GeV, |eta| < 2.5): %d; the calo jet nearest the b jet: pt %.1f GeV, eta %.2f' % (
        len(jcore), calo_b.pt() if calo_b is not None else 0, calo_b.eta() if calo_b is not None else 0))
    masked = collections.Counter()
    for c_ in cl:
        for k, it in enumerate(MASKED_BY):
            if c_['mask'] & (1 << k):
                masked[(it, c_['subdet'] <= 2)] += 1
    npix = sum(1 for c_ in cl if c_['subdet'] <= 2)
    nstr = len(cl) - npix
    print('clusters masked (used by the iterations before, removed from the hits an iteration sees): pixel of %d, strip of %d' % (npix, nstr))
    for it in MASKED_BY:
        print('   when %-20s runs: pixel %6d (%4.1f %%), strip %6d (%4.1f %%)' % (
            it, masked[(it, True)], 100. * masked[(it, True)] / npix, masked[(it, False)], 100. * masked[(it, False)] / nstr))
    # the strip clusters masked first before mixedTripletStep: pixelPairStep used few; the charge cut
    # (chargeCut2069Clusters, a ClusterChargeMasker with SiStripClusterChargeCutTight) hides the clusters of low charge
    kp, km = MASKED_BY.index('pixelPairStep'), MASKED_BY.index('mixedTripletStep')
    new = collections.Counter(origin_tp(c_['tp'], c_['tpbx'], c_['tpev']) for c_ in cl
                              if c_['subdet'] > 2 and c_['mask'] & (1 << km) and not c_['mask'] & (1 << kp))
    allstrip = collections.Counter(origin_tp(c_['tp'], c_['tpbx'], c_['tpev']) for c_ in cl if c_['subdet'] > 2)
    print('strip clusters masked first when mixedTripletStep runs (the charge cut): %d: ' % sum(new.values()) +
          ', '.join('%s %d (%.0f %% of the strip clusters of that origin)' % (o, new[o], 100. * new[o] / max(1, allstrip[o]))
                    for o in ('signal', 'in-time', 'out-of-time', 'none')))
    for lab in ('hltPixelTracks', 'hltMergedTracks'):
        x = ev.get('vector<reco::Track>', lab)
        print('the HLT of chapter 14, kept in the file: %-18s %d' % (lab, x.size() if x is not None else -1))
    for lab in ('earlyGeneralTracks', 'preDuplicateMergingGeneralTracks', 'duplicateTrackCandidates', 'mergedDuplicateTracks', 'generalTracks'):
        x = ev.get('vector<reco::Track>', lab) if lab != 'duplicateTrackCandidates' else ev.get('vector<TrackCandidate>', (lab, 'candidates'))
        print('%-34s %d' % (lab, x.size() if x is not None else -1))
    algo = collections.Counter()
    algo_hp = collections.Counter()
    for tr in gt:
        n = ROOT.reco.TrackBase.algoName(tr.originalAlgo())
        algo[n] += 1
        if tr.quality(HP):
            algo_hp[n] += 1
    print('generalTracks by the iteration that found them (originalAlgo): all / highPurity')
    for n, v in algo.most_common():
        print('   %-24s %5d %5d' % (n, v, algo_hp[n]))
    print('   %-24s %5d %5d' % ('all', sum(algo.values()), sum(algo_hp.values())))
    L['algo'] = (algo, algo_hp)

    # -------------------------------------------------------------------------------------------- 4. truth
    print('\n-- 4. The tracks and the truth (quickTrackAssociatorByHits)')
    orig = collections.Counter()
    orig_hp = collections.Counter()
    best = collections.Counter(r['tp'] for r in trk if r['tp'] >= 0)
    for r in trk:
        o = origin_tp(r['tp'], r['tpbx'], r['tpev'])
        o = 'fake' if o == 'none' else o
        orig[o] += 1
        if gt[r['idx']].quality(HP):
            orig_hp[o] += 1
    print('generalTracks by origin: ' + ', '.join('%s %d (HP %d)' % (o, orig[o], orig_hp[o]) for o in ('signal', 'in-time', 'out-of-time', 'fake')))
    dup = sum(v - 1 for v in best.values() if v > 1)
    print('duplicates (tracks beyond the first matched to the same TrackingParticle): %d' % dup)
    L['origin'] = (orig, orig_hp, dup)

    def trackable(p):
        return (p['pt'] > TRACKABLE['ptmin'] and abs(p['eta']) < TRACKABLE['etamax'] and math.hypot(p['vx'], p['vy']) < TRACKABLE['rmax']
                and abs(p['vz']) < TRACKABLE['zmax'])
    sig = [p for p in tps if p['ev'] == 0]
    pu = [p for p in tps if p['ev'] != 0]
    for name, sel in (('signal', sig), ('in-time pileup', pu)):
        tk = [p for p in sel if trackable(p)]
        found = [p for p in tk if p['trk'] >= 0]
        found_hp = [p for p in found if gt[p['trk']].quality(HP)]
        print('%s: %d charged TrackingParticles of crossing 0 with tracker hits; trackable (pt > 0.9 GeV, |eta| < 2.4, '
              'produced within 3.5 cm of the beam line, |z| < 30 cm) %d; found %d (%.1f %%), as highPurity %d (%.1f %%)' % (
                  name, len(sel), len(tk), len(found), 100. * len(found) / max(1, len(tk)), len(found_hp), 100. * len(found_hp) / max(1, len(tk))))
        if name == 'signal':
            L['eff'] = (len(tk), len(found), len(found_hp))
            for lo, hi in ((0.9, 2), (2, 5), (5, 20), (20, 1e9)):
                b_ = [p for p in tk if lo <= p['pt'] < hi]
                print('   pt %4.1f-%-6s: %3d trackable, %3d found' % (lo, '%g' % hi if hi < 1e8 else 'inf', len(b_), sum(1 for p in b_ if p['trk'] >= 0)))
            missed = sorted((p for p in tk if p['trk'] < 0), key=lambda p: -p['pt'])
            print('   the missed ones with pt > 2 GeV:')
            for p in missed:
                if p['pt'] > 2:
                    print('      pdg %6d pt %.1f eta %.2f phi %.2f, produced at r %.2f cm, %d hits on %d layers; %s' % (
                        p['pdg'], p['pt'], p['eta'], p['phi'], math.hypot(p['vx'], p['vy']), p['hits'], p['layers'], ancestry(truth[p['idx']])))
    # the jets
    for name in ('b', 'bbar'):
        j = jets[name]
        tp_in = [p for p in sig if rc.dr(p['eta'], p['phi'], j.eta(), j.phi()) < 0.4]
        tk_in = [p for p in tp_in if trackable(p)]
        ptsum = lambda ps: sum(p['pt'] for p in ps)
        trk_in = [r for r in trk if in_jet(r['idx'], name) and gt[r['idx']].quality(HP)]
        by_o = collections.defaultdict(float)
        n_o = collections.Counter()
        for r in trk_in:
            o = origin_tp(r['tp'], r['tpbx'], r['tpev'])
            o = 'fake' if o == 'none' else o
            by_o[o] += gt[r['idx']].pt()
            n_o[o] += 1
        print('%s jet: signal charged TrackingParticles within Delta R < 0.4: %d, sum pt %.1f GeV; trackable %d, sum pt %.1f; '
              'found %d, sum of their track pt %.1f GeV' % (
                  name, len(tp_in), ptsum(tp_in), len(tk_in), ptsum(tk_in), sum(1 for p in tk_in if p['trk'] >= 0),
                  sum(gt[p['trk']].pt() for p in tk_in if p['trk'] >= 0)))
        print('   highPurity tracks within Delta R < 0.4: %d, sum pt %.1f GeV: ' % (len(trk_in), sum(by_o.values())) +
              ', '.join('%s %d (%.1f GeV)' % (o, n_o[o], by_o[o]) for o in ('signal', 'in-time', 'out-of-time', 'fake')))
        L['jet_' + name] = (len(tp_in), ptsum(tp_in), len(tk_in), ptsum(tk_in), sum(1 for p in tk_in if p['trk'] >= 0),
                            sum(gt[p['trk']].pt() for p in tk_in if p['trk'] >= 0), dict(by_o), dict(n_o))
    # the displaced tracks of the b jet: signal particles produced away from the collision
    disp = [p for p in sig if rc.dr(p['eta'], p['phi'], jets['b'].eta(), jets['b'].phi()) < 0.4
            and math.hypot(p['vx'] - vx, p['vy'] - vy) > 0.01 and trackable(p)]
    print('b jet: trackable signal particles produced more than 100 um (transverse) from the collision: %d' % len(disp))
    for p in sorted(disp, key=lambda p: math.hypot(p['vx'] - vx, p['vy'] - vy)):
        line = '   pdg %5d pt %5.2f eta %6.3f produced at r %.3f cm, z %.3f cm (%s)' % (
            p['pdg'], p['pt'], p['eta'], math.hypot(p['vx'] - vx, p['vy'] - vy), p['vz'], ancestry(truth[p['idx']]))
        if p['trk'] >= 0:
            tr = gt[p['trk']]
            sig_ip = tr.dxy(bs.position()) / max(tr.dxyError(), 1e-6)
            line += ' -> track pt %.2f, dxy %.4f +- %.4f cm (%.1f sigma), %s, %s' % (
                tr.pt(), tr.dxy(bs.position()), tr.dxyError(), sig_ip, ROOT.reco.TrackBase.algoName(tr.originalAlgo()),
                'HP' if tr.quality(HP) else 'not HP')
        else:
            line += ' -> no track'
        print(line)
    L['displaced'] = (len(disp), sum(1 for p in disp if p['trk'] >= 0))
    n_fwd = sum(1 for tr in gt if abs(tr.eta()) > 2.5)
    n_fwd_hp = sum(1 for tr in gt if abs(tr.eta()) > 2.5 and tr.quality(HP))
    print('tracks with |eta| > 2.5: %d (highPurity %d), the largest |eta| %.2f (the pixel disks reach beyond the strips); '
          'the bbar jet at eta %.2f is beyond every layer of the tracker' % (
              n_fwd, n_fwd_hp, max(abs(tr.eta()) for tr in gt), jets['bbar'].eta()))
    write_ledger(ledger_path, L, counts)


def write_ledger(path, L, counts):
    with open(path, 'w') as f:
        w = lambda s='': f.write(s + '\n')
        w('== ledger_16_Track: the tracks of the event 1:1:1, the mixed event')
        w()
        w('-- 1. Energy: nothing added, nothing removed (the tracker measures momenta). The charged pt of the two jets,')
        w('      true (signal TrackingParticles, Delta R < 0.4) and tracked [GeV]')
        w('%-6s %10s %10s %12s %12s %10s %14s' % ('jet', 'charged', 'pt', 'trackable', 'pt', 'found', 'track pt'))
        for n in ('b', 'bbar'):
            d = L['jet_' + n]
            w('%-6s %10d %10.1f %12d %12.1f %10d %14.1f' % (n, d[0], d[1], d[2], d[3], d[4], d[5]))
        for n in ('b', 'bbar'):
            d = L['jet_' + n]
            w('%-6s highPurity tracks in the cone: ' % n + ', '.join('%s %d (%.1f GeV)' % (o, d[7].get(o, 0), d[6].get(o, 0.0))
                                                                for o in ('signal', 'in-time', 'out-of-time', 'fake')))
        w()
        w('-- 2. What was found')
        c = L['clusters']
        w('clusters: %d (signal %d, in-time pileup %d, out-of-time pileup %d, no particle %d)' % (
            c['all'], c['signal'], c['in-time'], c['out-of-time'], c['none']))
        w('iterations: seeds / candidates / tracks / highPurity')
        for it, (s, cc, t, h) in counts.items():
            w('   %-22s %7d %7s %6d %6d' % (it, s, cc if cc >= 0 else '-', t, h))
        algo, algo_hp = L['algo']
        w('generalTracks: %d, highPurity %d' % (sum(algo.values()), sum(algo_hp.values())))
        o, oh, dup = L['origin']
        w('   by origin: ' + ', '.join('%s %d (HP %d)' % (k, o[k], oh[k]) for k in ('signal', 'in-time', 'out-of-time', 'fake')) +
          '; duplicates %d' % dup)
        e = L['eff']
        w('signal efficiency: %d trackable, %d found (%.1f %%), %d highPurity (%.1f %%)' % (e[0], e[1], 100. * e[1] / e[0], e[2], 100. * e[2] / e[0]))
        w('b jet, displaced signal particles (> 100 um): %d, tracked %d' % L['displaced'])
        w('## ledger tracks=%d hp=%d eff=%.3f bjet_true=%.1f bjet_found=%.1f' % (
            sum(algo.values()), sum(algo_hp.values()), 1. * e[1] / e[0], L['jet_b'][3], L['jet_b'][5]))


if __name__ == '__main__':
    main()
