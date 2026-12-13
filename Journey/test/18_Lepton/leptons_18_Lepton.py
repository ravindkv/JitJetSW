#!/usr/bin/env python3
"""leptons_18_Lepton.py: the numbers of chapter 18 (muons and electrons), read with FWLite from the RECO file of
chapter 15, from the dump of plugins/RecoDump.cc (doMuons: the segments and hits of the muon chambers; doTracks: the
TrackingParticle of every track and the charged TrackingParticles of crossing 0) and from the cell dump of chapter 15
(the positions and particle-flow thresholds of the HCAL cells, for the H/E of the electron seeds).

    python3 leptons_18_Lepton.py ../15_CaloHit/out/step7_RECO_15_CaloHit.root out/dump_18_Lepton.root \\
        ../15_CaloHit/out/dump_15_CaloHit.root out/ledger_18_Lepton.txt > out/leptons_18_Lepton.txt

Sections (one per step of the chapter):
  1  the muon chambers: the muons of the truth that reach them, the segments and hits, the standalone muons
  2  the global and tracker muons (muons1stStep, muons): the truth of the tracker track and of the muon hits
  3  the ECAL superclusters (the mustache) and the electron seeds (ECAL-driven, tracker-driven)
  4  the GSF tracks and the conversions; the electrons that particle flow will make (chapter 21)
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
from recoTruth import SimFamily, ancestry  # noqa: E402,F401
import ROOT  # noqa: E402

SUBDET = {1: 'DT', 2: 'CSC', 3: 'RPC', 4: 'GEM', 5: 'ME0'}
KIND = {1: 'DT segment', 2: 'CSC segment', 3: 'GEM hit', 4: 'RPC hit'}
SIMCLASS = {0: 'not matched', 1: 'punch-through', 11: 'electron', 4: 'primary muon', 3: 'muon from heavy flavour',
            2: 'muon from light flavour', -1: 'ghost punch-through', -11: 'ghost electron', -4: 'ghost primary muon',
            -3: 'ghost muon from heavy flavour', -2: 'ghost muon from light flavour', 999: 'unknown'}
RANGEMAP = 'edm::RangeMap<{0},edm::OwnVector<{1},edm::ClonePolicy<{1}> >,edm::ClonePolicy<{1}> >'


def sel(m, bit):
    # reco::Muon::passed(Selector) shifts the bit; PyROOT picks passed(uint64_t) and would take the index as a mask
    return int((m.selectors() >> int(bit)) & 1)


def brem_chain(ev, gen_e):
    """The Geant4 history of a generator electron (the signal only: g4SimHits of SIMFULL). CMS saves a SimTrack for
    every photon above its threshold and restarts the electron as a new SimTrack at each such brem; the chain is the
    electron after each brem, with the photon it radiated and where that photon converts (process 14)."""
    st = ev.get('vector<SimTrack>', ('g4SimHits', '', 'SIMFULL'))
    sv = ev.get('vector<SimVertex>', ('g4SimHits', '', 'SIMFULL'))
    kids = collections.defaultdict(list)
    for t in st:
        if not t.noVertex() and not sv[t.vertIndex()].noParent():
            kids[sv[t.vertIndex()].parentIndex()].append(t)

    def pos(t):
        p = sv[t.vertIndex()].position()
        return p.x(), p.y(), p.z()

    el = min((t for t in st if t.type() == gen_e.pdgId()),
             key=lambda t: abs(t.momentum().pt() - gen_e.pt()) + abs(t.momentum().eta() - gen_e.eta()))
    steps = []
    cur = el
    brem_chain.root = el.trackId()
    while True:
        x, y, z = pos(cur)
        steps.append(dict(x=x, y=y, z=z, e=cur.momentum().E(), px=cur.momentum().px(), py=cur.momentum().py(),
                          pz=cur.momentum().pz(), photon=None))
        nxt = [k for k in kids[cur.trackId()] if sv[k.vertIndex()].processType() == 3]
        els = [k for k in nxt if k.type() == gen_e.pdgId()]
        phs = [k for k in nxt if k.type() == 22]
        if not els or not phs:
            break
        ph = max(phs, key=lambda k: k.momentum().E())
        conv = [k for k in kids[ph.trackId()] if sv[k.vertIndex()].processType() == 14]
        px, py, pzz = pos(ph)
        steps[-1]['photon'] = dict(x=px, y=py, z=pzz, e=ph.momentum().E(), eta=ph.momentum().eta(),
                                   phi=ph.momentum().phi(), conv=pos(conv[0]) if conv else None)
        cur = max(els, key=lambda k: k.momentum().E())
    return steps


def main():
    reco, dumpf, celldump, ledger_path = sys.argv[1:5]
    ev = rc.Event(reco)
    jets = rc.signal_jets(ev)
    jb, jbb = jets['b'], jets['bbar']
    L = collections.OrderedDict()
    print('== leptons_18_Lepton: muons and electrons of the event 1:1:1, the mixed event')
    print('b jet (generator): pt %.1f eta %.3f phi %.3f; bbar jet: pt %.1f eta %.3f phi %.3f' % (
        jb.pt(), jb.eta(), jb.phi(), jbb.pt(), jbb.eta(), jbb.phi()))
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    trk = {r['idx']: r for r in rc.tree_rows(dumpf, 'trk')}
    tps = rc.tree_rows(dumpf, 'tp')

    def track_truth(key):
        r = trk.get(key)
        if r is None or r['tp'] < 0:
            return 'fake'
        return '%s %d (pt %.2f), %s' % ('particle', r['tppdg'], r['tppt'],
                                         'signal' if r['tpev'] == 0 and r['tpbx'] == 0 else
                                         'pileup collision %d of crossing %d' % (r['tpev'], r['tpbx']))

    def tp_match(eta, phi, q, pt):
        best = None
        for t in tps:
            if t['q'] != q:
                continue
            d = rc.dr(eta, phi, t['eta'], t['phi'])
            if d < 0.05 and (best is None or d < best[0]):
                best = (d, t)
        return best

    def tp_desc(t):
        return 'pdg %d pt %.2f eta %.3f, made at r %.2f cm z %.2f cm, %s' % (
            t['pdg'], t['pt'], t['eta'], math.hypot(t['vx'], t['vy']), t['vz'],
            'signal' if t['ev'] == 0 else 'pileup collision %d' % t['ev'])

    # -------------------------------------------------------------------------------------- the leptons of the truth
    print('\n-- 0. The leptons of the truth')
    gp = ev.get('vector<reco::GenParticle>', 'genParticles')
    sig_leptons = []
    for i, p in enumerate(gp):
        if abs(p.pdgId()) in (11, 13) and p.status() == 1:
            sig_leptons.append(p)
            print('generator: pdg %d pt %.2f eta %.3f phi %.3f E %.2f, made at r %.3f cm z %.3f cm, from %s; Delta R to the b jet %.2f' % (
                p.pdgId(), p.pt(), p.eta(), p.phi(), p.energy(), math.hypot(p.vx(), p.vy()), p.vz(), ancestry(p),
                rc.dr(p.eta(), p.phi(), jb.eta(), jb.phi())))
    sec = [t for t in tps if abs(t['pdg']) in (11, 13) and t['ev'] == 0 and t['pt'] > 2 and t['gen'] == 0]
    for t in sorted(sec, key=lambda t: -t['pt']):
        print('simulation (Geant4, the signal, above 2 GeV): ' + tp_desc(t))
    pairs = collections.defaultdict(list)
    for t in sec:
        if abs(t['pdg']) == 11:
            pairs[(round(t['vx'], 3), round(t['vy'], 3), round(t['vz'], 3))].append(t)
    L['pair'] = None
    for (vx, vy, vz), ts in pairs.items():
        if len(ts) == 2 and ts[0]['q'] + ts[1]['q'] == 0:
            eg = sum(t['pt'] * math.cosh(t['eta']) for t in ts)
            L['pair'] = dict(r=math.hypot(vx, vy), z=vz, e=eg, legs=sorted(ts, key=lambda t: t['q']))
            print('   a photon of %.1f GeV converts at r %.2f cm z %+.2f cm into an e- of pt %.2f and an e+ of pt %.2f' % (
                eg, math.hypot(vx, vy), vz, L['pair']['legs'][0]['pt'], L['pair']['legs'][1]['pt']))
    L['truth_e'] = sig_leptons
    for p in sig_leptons:
        steps = brem_chain(ev, p)
        L['chain'] = steps
        print('the Geant4 history of the electron of %.2f GeV (the electron after each photon it radiates with a SimTrack):'
              % p.energy())
        print('   made at r %.2f cm z %+.2f cm with %.2f GeV' % (math.hypot(steps[0]['x'], steps[0]['y']), steps[0]['z'],
                                                                steps[0]['e']))
        for s, nx in zip(steps[:-1], steps[1:]):
            ph = s['photon']
            print('   at r %5.1f cm z %+6.1f cm it radiates a photon of %.2f GeV%s and goes on with %.2f GeV' % (
                math.hypot(ph['x'], ph['y']), ph['z'], ph['e'], ' (it converts at r %.1f cm)' % math.hypot(
                    ph['conv'][0], ph['conv'][1]) if ph['conv'] else ' (it reaches the calorimeter)', nx['e']))
        rad = sum(s['photon']['e'] for s in steps if s['photon'])
        print('   radiated in photons: %.2f GeV of %.2f (%.0f %%), in %d photons; the electron leaves the last brem with %.2f GeV'
              % (rad, steps[0]['e'], 100 * rad / steps[0]['e'], sum(1 for s in steps if s['photon']), steps[-1]['e']))
        L['radiated'] = (rad, steps[0]['e'], steps[-1]['e'], sum(1 for s in steps if s['photon']),
                         sum(1 for s in steps if s['photon'] and s['photon']['conv']))
    # the muons of the truth that reach the muon chambers (all crossings of the window)
    tpall = ev.get('vector<TrackingParticle>', ('mix', 'MergedTrackTruth'))
    mu_tp = []
    nmu = collections.Counter()
    mother = collections.Counter()
    for t in tpall:
        if abs(t.pdgId()) != 13:
            continue
        e = t.eventId()
        nmu['all'] += 1
        pv = t.parentVertex()
        src = [abs(x.pdgId()) for x in pv.sourceTracks()] if pv.isNonnull() else []
        mother[src[0] if src else 0] += 1
        nm = t.numberOfHits() - t.numberOfTrackerHits()
        if nm > 0:
            v = t.vertex()
            mu_tp.append((e.bunchCrossing(), e.event(), t.pdgId(), t.pt(), t.eta(), t.phi(), math.hypot(v.x(), v.y()), v.z(), nm))
    print('muons of the truth (TrackingParticles, crossings -12..3): %d; with hits in the muon chambers: %d '
          '(crossing 0: %d; the signal: %d)' % (nmu['all'], len(mu_tp), sum(1 for m in mu_tp if m[0] == 0),
                                                sum(1 for m in mu_tp if m[0] == 0 and m[1] == 0)))
    print('   their mother (the tracking particle that decayed): %s (0: none, a muon of the collision itself)' % ', '.join(
        '%d: %d' % kv for kv in mother.most_common()))
    byx = collections.Counter(m[0] for m in mu_tp)
    print('   by crossing: ' + ', '.join('%+d: %d' % kv for kv in sorted(byx.items())))
    for m in sorted(mu_tp):
        print('   crossing %+3d collision %2d: pdg %+d pt %.2f eta %+.2f phi %+.2f, made at r %.1f cm z %.1f cm, %d hits in the '
              'muon chambers' % m)
    L['mu_tp'] = mu_tp

    # -------------------------------------------------------------------------------------------- 1. muon chambers
    print('\n-- 1. The muon chambers: segments, hits, standalone muons')
    rows = rc.tree_rows(dumpf, 'mu')
    cnt = collections.Counter((KIND[int(r['kind'])], int(r['station'])) for r in rows)
    for k in (1, 2, 3, 4):
        n = sum(v for (kk, s), v in cnt.items() if kk == KIND[k])
        print('%-12s %3d   by station: %s' % (KIND[k] + 's', n, ', '.join(
            '%d: %d' % (s, v) for (kk, s), v in sorted(cnt.items()) if kk == KIND[k]) or '-'))
    for r in rows:
        print('   %-11s station %d, %d hits, at r %.0f cm, z %+.0f cm, eta %+.2f, phi %+.2f' % (
            KIND[int(r['kind'])], r['station'], r['dim'], math.hypot(r['x'], r['y']), r['z'],
            -math.log(math.tan(0.5 * math.atan2(math.hypot(r['x'], r['y']), r['z']))), math.atan2(r['y'], r['x'])))
    gseg = ev.get(RANGEMAP.format('GEMDetId', 'GEMSegment'), 'gemSegments')
    print('gemSegments: %d' % (gseg.size() if gseg is not None else -1))
    L['segments'] = cnt
    for lab in ('standAloneMuons', 'displacedStandAloneMuons'):
        sa = ev.get('vector<reco::Track>', lab)
        print('%s: %d' % (lab, sa.size()))
        for t in sa:
            hp = t.hitPattern()
            print('   pt %.2f +- %.2f GeV, eta %+.2f, phi %+.2f; hits: DT %d, CSC %d, RPC %d, GEM %d; stations %d; '
                  'chi2 %.1f / %d' % (t.pt(), t.ptError(), t.eta(), t.phi(), hp.numberOfValidMuonDTHits(),
                                     hp.numberOfValidMuonCSCHits(), hp.numberOfValidMuonRPCHits(),
                                     hp.numberOfValidMuonGEMHits(), hp.muonStationsWithValidHits(), t.chi2(), t.ndof()))

    # -------------------------------------------------------------------------------------------- 2. muons
    print('\n-- 2. Global and tracker muons')
    for lab in ('globalMuons',):
        for l in ev.get('vector<reco::MuonTrackLinks>', lab):
            g = l.globalTrack()
            print('%s: tracker track %.2f GeV (generalTracks[%d]) + standalone %.2f GeV -> global %.2f GeV, chi2 %.1f / %d, '
                  'hits: tracker %d, muon %d' % (lab, l.trackerTrack().pt(), l.trackerTrack().key(),
                                                 l.standAloneTrack().pt(), g.pt(), g.chi2(), g.ndof(),
                                                 g.hitPattern().numberOfValidTrackerHits(),
                                                 g.hitPattern().numberOfValidMuonHits()))
    m1 = ev.get('vector<reco::Muon>', 'muons1stStep')
    mus = ev.get('vector<reco::Muon>', 'muons')
    info = ev.get('edm::ValueMap<reco::MuonSimInfo>', 'muonSimClassifier')
    print('muons1stStep %d, muons %d (the same %d, with the particle-flow flag and the identification added)' % (
        m1.size(), mus.size(), mus.size()))
    mrows = []
    for i, m in enumerate(mus):
        s = info.get(i)
        stations = collections.Counter((SUBDET.get(mm.detector(), '?'), mm.station()) for mm in m.matches()
                                       if mm.segmentMatches.size() > 0)
        key = m.innerTrack().key() if m.innerTrack().isNonnull() else -1
        r = dict(pt=m.pt(), eta=m.eta(), phi=m.phi(), glb=m.isGlobalMuon(), trk=m.isTrackerMuon(), sta=m.isStandAloneMuon(),
                 pf=m.isPFMuon(), loose=sel(m, ROOT.reco.Muon.CutBasedIdLoose),
                 medium=sel(m, ROOT.reco.Muon.CutBasedIdMedium), tight=sel(m, ROOT.reco.Muon.CutBasedIdTight),
                 nst=m.numberOfMatchedStations(), seg=dict(stations), key=key,
                 tk=track_truth(key) if key >= 0 else '-', cls=s.primaryClass, bx=s.tpBX, ev=s.tpEvent,
                 simpt=s.p4.pt(), mother=s.motherPdgId, prodr=s.vertex.rho(), prodz=s.vertex.z(), pdg=s.pdgId,
                 dz=gt[key].dz() if key >= 0 else 0.,
                 tkpdg=int(trk[key]['tppdg']) if key in trk and trk[key]['tp'] >= 0 else 0,
                 tkbx=int(trk[key]['tpbx']) if key in trk and trk[key]['tp'] >= 0 else -99,
                 t=m.time().timeAtIpInOut, terr=m.time().timeAtIpInOutErr, tndof=m.time().nDof)
        mrows.append(r)
        print('muon %d: pt %.2f eta %+.3f phi %+.3f; global %d tracker %d standalone %d; PF %d; ID loose %d medium %d '
              'tight %d; matched stations %d (with a segment: %s)' % (
                  i, r['pt'], r['eta'], r['phi'], r['glb'], r['trk'], r['sta'], r['pf'], r['loose'], r['medium'],
                  r['tight'], r['nst'], ', '.join('%s%d' % k for k in sorted(r['seg'])) or 'none'))
        print('   Delta R to the b jet %.2f, to the bbar jet %.2f' % (rc.dr(r['eta'], r['phi'], jb.eta(), jb.phi()),
                                                              rc.dr(r['eta'], r['phi'], jbb.eta(), jbb.phi())))
        print('   its time at the interaction point (the chamber hits, inside-out): %+.1f +- %.1f ns (%d hits)' % (
            r['t'], r['terr'], r['tndof']))
        print('   its tracker track (generalTracks[%d], dz %.2f cm): %s' % (key, r['dz'], r['tk']))
        print('   muonSimClassifier (muon and tracker hits): %s; pdg %d, pt %.2f, from %d, crossing %+d, collision %d, made '
              'at r %.1f cm z %.1f cm' % (SIMCLASS.get(r['cls'], r['cls']), r['pdg'], r['simpt'], r['mother'], r['bx'],
                                         r['ev'], r['prodr'], r['prodz']))
    L['muons'] = mrows
    for lab in ('earlyMuons', 'displacedMuons'):
        c = ev.get('vector<reco::Muon>', lab)
        print('%s: %d (%s)' % (lab, c.size(), ', '.join('%.2f' % m.pt() for m in c)))

    # -------------------------------------------------------------------------------------------- 3. superclusters
    print('\n-- 3. ECAL superclusters and electron seeds')
    cells = {}
    for r in rc.tree_rows(celldump, 'cells'):
        if int(r['subdet']) in (4, 5):
            cells[int(r['detid'])] = r
    hbhe = ev.get('edm::SortedCollection<HBHERecHit,edm::StrictWeakOrdering<HBHERecHit> >', 'hbhereco')
    hits = []
    for h in hbhe:
        c = cells.get(h.id().rawId())
        if c is not None and h.energy() > c['pfnoise']:
            hits.append((c['eta'], c['phi'], h.energy()))
    fam = SimFamily(ev)
    root = brem_chain.root
    print('HB/HE rec-hits above their particle-flow noise threshold (HcalPFCutsRcd, the threshold of the seeds' "'"
          ' H/E, usePFThresholdsFromDB): %d' % len(hits))
    seeds = ev.get('vector<reco::ElectronSeed>', 'ecalDrivenElectronSeeds')
    per_sc = collections.Counter()
    for s in seeds:
        cc = s.caloCluster()
        sc = cc.get()
        per_sc[(round(sc.eta(), 4), round(sc.phi(), 4))] += 1
    scs = []
    for part, lab in (('EB', 'particleFlowSuperClusterECALBarrel'), ('EE', 'particleFlowSuperClusterECALEndcapWithPreshower')):
        for s in ev.get('vector<reco::SuperCluster>', ('particleFlowSuperClusterECAL', lab)):
            had = sum(e for (eta, phi, e) in hits if rc.dr(eta, phi, s.eta(), s.phi()) < 0.15)
            tot, efam, by = fam.in_crystals([(hf.first.rawId(), hf.second) for hf in s.hitsAndFractions()], root)
            top = by.most_common(1)[0] if by else ((0, 0., ()), 0.)
            scs.append(dict(part=part, e=s.energy(), raw=s.rawEnergy(), et=s.energy() / math.cosh(s.eta()), eta=s.eta(),
                            phi=s.phi(), n=s.clustersSize(), etaw=s.etaWidth(), phiw=s.phiWidth(), had=had,
                            hoe=had / s.energy(), seeds=per_sc[(round(s.eta(), 4), round(s.phi(), 4))], sim=tot, efam=efam,
                            top=top,
                            dRb=rc.dr(s.eta(), s.phi(), jb.eta(), jb.phi())))
    print('particleFlowSuperClusterECAL: barrel %d, endcap %d' % (sum(1 for s in scs if s['part'] == 'EB'),
                                                                  sum(1 for s in scs if s['part'] == 'EE')))
    print('%3s %7s %7s %6s %7s %7s %3s %6s %6s %6s %6s %5s %6s | %6s %6s  %s' % (
        '', 'E', 'raw', 'Et', 'eta', 'phi', 'cl', 'etaW', 'phiW', 'H', 'H/E', 'seeds', 'dR(b)', 'sim', 'B e', 'most from'))
    for s in scs:
        (pdg, eanc, anc), etop = s['top']
        print('%3s %7.2f %7.2f %6.2f %+7.3f %+7.3f %3d %6.3f %6.3f %6.2f %6.2f %5d %6.2f | %6.2f %6.2f  %s' % (
            s['part'], s['e'], s['raw'], s['et'], s['eta'], s['phi'], s['n'], s['etaw'], s['phiw'], s['had'], s['hoe'],
            s['seeds'], s['dRb'], s['sim'], s['efam'],
            '%.2f GeV of a generator %s of %.1f GeV (from %s)' % (etop, {22: 'photon', 11: 'electron', -11: 'positron'}.get(
                pdg, 'particle %d' % pdg), eanc, ' <- '.join('%d' % x for x in anc)) if etop > 0
            else 'no signal particle (pileup)'))
    print('   H: the energy of the HB/HE rec-hits above their threshold within Delta R < 0.15 of the supercluster '
          '(recomputed here as ElectronHcalHelper does); the seeds need H/E < 0.15. sim: the energy of the signal particles '
          '(Geant4) in its crystals; B e: of it, from the electron of the B and its photons; most from: the generator '
          'particle that gave most of the sim energy')
    efam_all = collections.Counter()
    per = collections.Counter()
    for detid, lst in fam.sim.items():
        for tid, e in lst:
            if fam.descends(tid, root):
                efam_all['EB' if ROOT.DetId(detid).subdetId() == 1 else 'EE'] += e
                per[detid] += e
    in_sc = sum(s['efam'] for s in scs)
    read = set()
    for lab in ('EcalRecHitsEB', 'EcalRecHitsEE'):
        for h in ev.get('edm::SortedCollection<EcalRecHit,edm::StrictWeakOrdering<EcalRecHit> >', ('ecalRecHit', lab)):
            read.add(h.id().rawId())
    srf = {f.id().rawId(): f.value() for f in ev.get(
        'edm::SortedCollection<EBSrFlag,edm::StrictWeakOrdering<EBSrFlag> >', ('simEcalDigis', 'ebSrFlags', 'DIGI2RAW'))}
    e_read = sum(e for d, e in per.items() if d in read)
    notread = {d: e for d, e in per.items() if d not in read}
    flags = collections.Counter(srf.get(ROOT.EBDetId(d).tower().rawId(), -1) for d, e in notread.items()
                                if ROOT.DetId(d).subdetId() == 1 and e > 0.05)
    print('the electron of the B and its photons in the ECAL crystals (Geant4): %.2f GeV in %d crystals (barrel %.2f, '
          'endcap %.2f)' % (sum(efam_all.values()), len(per), efam_all['EB'], efam_all['EE']))
    print('   in crystals that were read out (with a rec-hit): %.2f GeV in %d crystals; of it in the crystals of a '
          'supercluster: %.2f GeV' % (e_read, sum(1 for d in per if d in read), in_sc))
    print('   in crystals not read out: %.2f GeV in %d crystals, %d of them with more than 50 MeV (largest %.3f GeV); the '
          'selective-readout flags of the towers of those in the barrel: %s (1 = zero suppression, 3 = full readout)' % (
              sum(notread.values()), len(notread), sum(1 for e in notread.values() if e > 0.05), max(notread.values()),
              dict(flags)))
    L['efam'] = (sum(efam_all.values()), efam_all['EB'], efam_all['EE'], in_sc, e_read, len(per),
                 sum(1 for d in per if d in read))
    L['scs'] = scs
    for sc in scs:
        if sc['efam'] > 0.05:
            near = [(p.energy(), p.pdgId(), rc.dr(p.eta(), p.phi(), sc['eta'], sc['phi']), ancestry(p, 3)) for p in gp
                    if p.status() == 1 and p.charge() != 0 and abs(p.pdgId()) > 100 and p.energy() > 5
                    and rc.dr(p.eta(), p.phi(), sc['eta'], sc['phi']) < 0.2]
            print('charged hadrons of the signal above 5 GeV within Delta R 0.2 of the supercluster of %.2f GeV (generator '
                  'direction): %s' % (sc['e'], '; '.join('pdg %d E %.1f GeV at Delta R %.3f, from %s' % (
                      pdg, e, d, ' <- '.join('%d' % x for x in a)) for e, pdg, d, a in sorted(near, reverse=True))))
    merged = ev.get('vector<reco::ElectronSeed>', 'electronMergedSeeds')
    tds = ev.get('vector<reco::ElectronSeed>', ('trackerDrivenElectronSeeds', 'SeedsForGsf'))
    print('ecalDrivenElectronSeeds %d (from %d superclusters), trackerDrivenElectronSeeds %d, electronMergedSeeds %d '
          '(ECAL-driven %d, tracker-driven %d, both %d)' % (
              seeds.size(), sum(1 for s in scs if s['seeds']), tds.size(), merged.size(),
              sum(1 for s in merged if s.isEcalDriven()), sum(1 for s in merged if s.isTrackerDriven()),
              sum(1 for s in merged if s.isEcalDriven() and s.isTrackerDriven())))
    for s in tds:
        t = s.ctfTrack()
        print('   tracker-driven seed from generalTracks[%d]: pt %.2f eta %+.3f phi %+.3f; %s' % (
            t.key(), t.pt(), t.eta(), t.phi(), track_truth(t.key())))
    L['seeds'] = (seeds.size(), tds.size(), merged.size())

    # -------------------------------------------------------------------------------------------- 4. GSF, conversions
    print('\n-- 4. GSF tracks and conversions')
    gsf = ev.get('vector<reco::GsfTrack>', 'electronGsfTracks')
    print('electronGsfTracks: %d' % gsf.size())
    grows = []
    for g in gsf:
        sk = g.extra().seedRef().key()
        sd = merged[sk]
        m = tp_match(g.eta(), g.phi(), g.charge(), g.pt())
        grows.append(dict(pt=g.pt(), mode=g.ptMode(), eta=g.eta(), phi=g.phi(), q=g.charge(), hits=g.numberOfValidHits(),
                          ecal=sd.isEcalDriven(), tkd=sd.isTrackerDriven(), truth=m[1] if m else None))
        print('   pt %6.2f (mode %6.2f) eta %+.3f phi %+.3f q %+d hits %2d chi2/ndf %.1f; seed %s; truth: %s' % (
            g.pt(), g.ptMode(), g.eta(), g.phi(), g.charge(), g.numberOfValidHits(), g.normalizedChi2(),
            '+'.join(x for x, y in (('ECAL', sd.isEcalDriven()), ('tracker', sd.isTrackerDriven())) if y),
            tp_desc(m[1]) + ' (Delta R %.3f)' % m[0] if m else 'none within Delta R 0.05'))
    L['gsf'] = grows
    for lab in ('allConversions', 'conversions'):
        cv = ev.get('vector<reco::Conversion>', lab)
        print('%s: %d' % (lab, cv.size()))
        if lab != 'allConversions':
            continue
        L['conv'] = []
        for c in cv:
            v = c.conversionVertex()
            legs = []
            for k in range(c.nTracks()):
                t = c.tracks()[k]
                isgsf = 'Gsf' in type(t.get()).__name__
                if not isgsf and t.key() < gt.size() and abs(gt[t.key()].pt() - t.pt()) < 1e-4:
                    # a track of generalTracks: its particle from the association by hits of the dump
                    legs.append('generalTracks[%d] %.2f GeV (%s)' % (t.key(), t.pt(), track_truth(t.key())))
                    continue
                m = tp_match(t.eta(), t.phi(), t.charge(), t.pt())
                legs.append('%s %.2f GeV (%s)' % ('GSF' if isgsf else 'track', t.pt(),
                                                  ('pdg %d, %s, made at r %.2f; matched in Delta R' % (
                                                      m[1]['pdg'], 'signal' if m[1]['ev'] == 0 else 'pileup %d' % m[1]['ev'],
                                                      math.hypot(m[1]['vx'], m[1]['vy']))) if m else 'no particle'))
            Q = ROOT.reco.Conversion
            L['conv'].append(dict(r=math.hypot(v.x(), v.y()), pt=c.pairMomentum().rho(), legs=legs,
                                  signal=all('signal' in x for x in legs)))
            print('   vertex at r %.2f cm z %+.2f cm, pair pt %.2f GeV, fit probability %.3f, algo %d, highPurity %d, '
                  'arbitratedMerged %d, generalTracksOnly %d: %s' % (
                      math.hypot(v.x(), v.y()), v.z(), c.pairMomentum().rho(), ROOT.TMath.Prob(v.chi2(), int(v.ndof())),
                      c.algo(), c.quality(Q.highPurity), c.quality(Q.arbitratedMerged), c.quality(Q.generalTracksOnly),
                      '; '.join(legs)))
    ele = ev.get('vector<reco::GsfElectron>', 'gedGsfElectrons')
    print('gedGsfElectrons (made with particle flow, chapter 21): %d' % ele.size())
    erows = []
    for e in ele:
        m = tp_match(e.gsfTrack().eta(), e.gsfTrack().phi(), e.charge(), e.pt())
        erows.append(dict(pt=e.pt(), eta=e.eta(), phi=e.phi(), truth=m[1] if m else None))
        print('   pt %.2f eta %+.3f phi %+.3f, supercluster %.2f GeV, seed %s; truth: %s' % (
            e.pt(), e.eta(), e.phi(), e.superCluster().energy(),
            '+'.join(x for x, y in (('ECAL', e.ecalDrivenSeed()), ('tracker', e.trackerDrivenSeed())) if y),
            tp_desc(m[1]) if m else 'none'))
    L['ele'] = erows
    write_ledger(ledger_path, L, jb)


def write_ledger(path, L, jb):
    with open(path, 'w') as f:
        w = lambda s='': f.write(s + '\n')  # noqa: E731
        w('== ledger_18_Lepton: muons and electrons of the event 1:1:1, the mixed event')
        w()
        w('-- 1. Energy: nothing added, nothing removed (the leptons are made of the tracks, segments and ECAL clusters')
        w('      of chapters 15-17; the energy of the event is that of chapter 15)')
        w()
        w('-- 2. Found: the leptons of the truth against the reconstructed ones')
        p = L['truth_e'][0]
        rad, e0, elast, nph, nconv = L['radiated']
        efam, eb, ee, in_sc, e_read, ncr, nread = L['efam']
        sc = [s for s in L['scs'] if s['efam'] > 0.05]
        g = [x for x in L['gsf'] if x['truth'] is not None and x['truth']['gen'] > 0]
        w('the electron of the B: pt %.2f GeV, E %.2f GeV, eta %+.3f (Delta R %.2f to the b jet)' % (
            p.pt(), p.energy(), p.eta(), rc.dr(p.eta(), p.phi(), jb.eta(), jb.phi())))
        w('   in the tracker: radiates %.2f GeV (%.0f %%) in %d photons (%d of them convert); leaves with %.2f GeV' % (
            rad, 100 * rad / e0, nph, nconv, elast))
        w('   track (generalTracks): none; GSF track: %s' % (', '.join('%.2f' % x['pt'] for x in g) or 'none'))
        w('   in the ECAL crystals (Geant4): %.2f GeV in %d crystals (barrel %.2f, endcap %.2f); read out (a rec-hit): '
          '%.2f GeV in %d crystals; in a supercluster: %.2f GeV' % (efam, ncr, eb, ee, e_read, nread, in_sc))
        for s in sc:
            (pdg, eanc, anc), etop = s['top']
            w('   that supercluster: %.2f GeV at eta %+.3f, signal %.2f GeV in its crystals (%.2f of the electron, %.2f of '
              'a photon of %.1f GeV); H/E %.2f: %s' % (s['e'], s['eta'], s['sim'], s['efam'], etop, eanc, s['hoe'],
                                                       'no ECAL-driven seed' if s['hoe'] > 0.15 else 'seeded'))
        pr = L['pair']
        if pr:
            w('the photon conversion of the b jet: photon %.1f GeV at r %.2f cm, e- pt %.2f, e+ pt %.2f' % (
                pr['e'], pr['r'], pr['legs'][0]['pt'], pr['legs'][1]['pt']))
            gl = [x for x in L['gsf'] if x['truth'] is not None and x['truth']['ev'] == 0 and abs(x['truth']['pdg']) == 11
                  and abs(math.hypot(x['truth']['vx'], x['truth']['vy']) - pr['r']) < 0.1]
            w('   GSF tracks: %s (seeds: %s)' % (', '.join('%.2f %s' % (x['pt'], 'e-' if x['q'] < 0 else 'e+') for x in gl),
                                                 ', '.join('tracker' if x['tkd'] and not x['ecal'] else 'ECAL'
                                                           for x in gl)))
            cs = [c for c in L['conv'] if c['signal']]
            w('   allConversions: %s' % '; '.join('r %.2f cm, pair pt %.2f GeV' % (c['r'], c['pt']) for c in cs))
            es = [e for e in L['ele'] if e['truth'] is not None and e['truth']['ev'] == 0]
            w('   electrons (gedGsfElectrons, chapter 21): %s' % (', '.join('%.2f' % e['pt'] for e in es) or 'none'))
        nsig_gsf = sum(1 for x in L['gsf'] if x['truth'] is not None and x['truth']['ev'] == 0)
        w('all GSF tracks: %d (of the signal %d, of pileup %d, of no particle %d); electrons: %d (of the signal %d)' % (
            len(L['gsf']), nsig_gsf, sum(1 for x in L['gsf'] if x['truth'] is not None and x['truth']['ev'] != 0),
            sum(1 for x in L['gsf'] if x['truth'] is None), len(L['ele']),
            sum(1 for e in L['ele'] if e['truth'] is not None and e['truth']['ev'] == 0)))
        mu_tp = L['mu_tp']
        w('muons of the truth with hits in the muon chambers: %d (crossing 0: %d, the signal: %d)' % (
            len(mu_tp), sum(1 for m in mu_tp if m[0] == 0), sum(1 for m in mu_tp if m[0] == 0 and m[1] == 0)))
        mr = L['muons']
        w('reconstructed muons: %d (global %d, tracker-only %d); their tracker track is a hadron of crossing 0: %d; '
          'their muon hits are from a muon of another crossing: %d' % (
              len(mr), sum(1 for m in mr if m['glb']), sum(1 for m in mr if m['trk'] and not m['glb']),
              sum(1 for m in mr if m['tkbx'] == 0 and abs(m['tkpdg']) not in (11, 13, 0)),
              sum(1 for m in mr if m['bx'] != 0)))
        w('   their time in the chambers: %s ns; their crossing (truth): %s' % (
            ', '.join('%+.0f' % m['t'] for m in mr), ', '.join('%+d' % m['bx'] for m in mr)))
        w('   particle-flow muons %d, loose %d, medium %d, tight %d' % (
            sum(1 for m in mr if m['pf']), sum(m['loose'] for m in mr), sum(m['medium'] for m in mr),
            sum(m['tight'] for m in mr)))
        w('## ledger muons=%d pfmuons=%d signal_muons=0 gsf=%d gsf_signal=%d electrons=%d b_electron_found=%d '
          'b_electron_ecal_gev=%.2f' % (len(mr), sum(1 for m in mr if m['pf']), len(L['gsf']), nsig_gsf, len(L['ele']),
                                        int(bool(g)), efam))


if __name__ == '__main__':
    main()
