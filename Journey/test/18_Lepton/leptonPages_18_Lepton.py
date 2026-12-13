#!/usr/bin/env python3
"""leptonPages_18_Lepton.py: the pages of chapter 18 (muons and electrons), from the RECO file of chapter 15, the dump of
plugins/RecoDump.cc (doMuons, doTracks) and the cell dump of chapter 15 (the positions of the ECAL crystals).

    python3 leptonPages_18_Lepton.py ../15_CaloHit/out/step7_RECO_15_CaloHit.root out/dump_18_Lepton.root \\
        ../15_CaloHit/out/dump_15_CaloHit.root out/lepton_18_Lepton.pdf "label"

Pages (out/lepton_18_Lepton.pdf and out/lepton_18_Lepton_<page>_run1_event1.png):
  muon   steps 1-2: the muon chambers in r-z: the segments and hits, where the muons of the truth were made, the muons
  brem   steps 3-4: the electron of the B in the transverse plane: the photons it radiates, where they convert, the
         reconstructed tracks around it
  ecal   steps 3-4: the ECAL around the b jet in eta-phi: the rec-hits, the superclusters with their H/E, where the
         photons of the electron and the GSF tracks reach the ECAL
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
import recoDisplay as rd  # noqa: E402
import ROOT  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leptons_18_Lepton import brem_chain  # noqa: E402
from recoTruth import SimFamily  # noqa: E402

B_FIELD = 3.8          # T, inside the solenoid
R_EB, Z_EE = 129.0, 315.4   # cm: the front of the ECAL barrel, the front face of the endcap
KCOL = {1: ROOT.kGreen + 2, 2: ROOT.kAzure + 1, 3: ROOT.kOrange + 7, 4: ROOT.kViolet + 1}
KNAME = {1: 'DT segment', 2: 'CSC segment', 3: 'GEM hit', 4: 'RPC hit'}
KMARK = {1: 21, 2: 21, 3: 20, 4: 22}


def helix(x, y, z, px, py, pz, q, rmax=R_EB, zmax=Z_EE, step=0.5):
    """Points of a helix in the uniform field (steps of 0.5 cm in the transverse plane) until r = rmax or |z| = zmax."""
    pt = math.hypot(px, py)
    phi = math.atan2(py, px)
    k = -q * 0.003 * B_FIELD / pt   # dphi / ds [1/cm]: a positive charge turns clockwise
    pts = [(x, y, z)]
    for _ in range(4000):
        x += math.cos(phi) * step
        y += math.sin(phi) * step
        z += pz / pt * step
        phi += k * step
        pts.append((x, y, z))
        if math.hypot(x, y) > rmax or abs(z) > zmax:
            break
    return pts


def straight(x, y, z, px, py, pz, rmax=R_EB, zmax=Z_EE):
    """A photon: from (x, y, z) along p to r = rmax or |z| = zmax."""
    pt = math.hypot(px, py)
    # r(t)^2 = (x + px t)^2 + (y + py t)^2 = rmax^2
    a, b, c = pt * pt, 2 * (x * px + y * py), x * x + y * y - rmax * rmax
    t = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    if abs(z + pz * t) > zmax:
        t = (math.copysign(zmax, pz) - z) / pz
    return x + px * t, y + py * t, z + pz * t


def crystal_etaphi(detid):
    """The approximate centre of an ECAL crystal from its indices (for the crystals without a rec-hit, which have no
    entry in the cell dump): barrel 0.0174 per index, iphi 1 at -10 degrees; endcap 2.862 cm per index at |z| 315.4 cm."""
    if ROOT.DetId(detid).subdetId() == 1:
        d = ROOT.EBDetId(detid)
        return math.copysign((abs(d.ieta()) - 0.5) * 0.0174, d.ieta()), rd.wrap((d.iphi() - 10.5) * math.pi / 180.)
    d = ROOT.EEDetId(detid)
    return etaphi((d.ix() - 50.5) * 2.862, (d.iy() - 50.5) * 2.862, d.zside() * Z_EE)


def etaphi(x, y, z):
    r = math.hypot(x, y)
    return -math.log(math.tan(0.5 * math.atan2(r, z))), math.atan2(y, x)


def main():
    reco, dumpf, celldump, pdf, label = sys.argv[1:6]
    ev = rc.Event(reco)
    jets = rc.signal_jets(ev)
    jb = jets['b']
    gp = ev.get('vector<reco::GenParticle>', 'genParticles')
    gen_e = [p for p in gp if abs(p.pdgId()) == 11 and p.status() == 1][0]
    steps = brem_chain(ev, gen_e)
    gt = ev.get('vector<reco::Track>', 'generalTracks')
    gsf = ev.get('vector<reco::GsfTrack>', 'electronGsfTracks')
    trk = {r['idx']: r for r in rc.tree_rows(dumpf, 'trk')}
    page = rd.Page(pdf)

    # ------------------------------------------------------------------------------------------------ muon
    page.begin()
    page.frame('steps 1-2: the muon chambers, the muons of the truth and the reconstructed muons', -1100, 1100, 0, 800,
               'z [cm]', 'r [cm]')
    for e, txt in ((0.9, '0.9'), (1.2, '1.2'), (2.4, '2.4')):
        th = 2 * math.atan(math.exp(-e))
        for s in (1, -1):
            zz = s * min(1100, 800 / math.tan(th))
            page.line(0, 0, zz, abs(zz) * math.tan(th), ROOT.kGray + 1, 1, 3)
        zz = 0.8 * min(1100, 800 / math.tan(th))
        page.note(zz + 15, zz * math.tan(th), '|#eta| = ' + txt, ROOT.kGray + 2, 0.022)
    rows = rc.tree_rows(dumpf, 'mu')
    for r in rows:
        k = int(r['kind'])
        page.marker(r['z'], math.hypot(r['x'], r['y']), KMARK[k], KCOL[k], 1.4 if k <= 2 else 1.0)
    tpall = ev.get('vector<TrackingParticle>', ('mix', 'MergedTrackTruth'))
    n_in, n_out = 0, 0
    for t in tpall:
        if abs(t.pdgId()) != 13 or t.numberOfHits() == t.numberOfTrackerHits():
            continue
        v = t.vertex()
        intime = t.eventId().bunchCrossing() == 0
        n_in += intime
        n_out += not intime
        page.marker(v.z(), math.hypot(v.x(), v.y()), 24, ROOT.kRed + 1 if intime else ROOT.kGray + 2, 1.3)
    # the reconstructed muons: a label at the CSC segment of their first matched chamber
    mus = ev.get('vector<reco::Muon>', 'muons')
    segs = {int(r['detid']): r for r in rows if int(r['kind']) == 2}
    groups = []   # muons whose segments lie within 40 cm of each other share one label
    for i, m in enumerate(mus):
        for mm in m.matches():
            if mm.segmentMatches.size() > 0 and mm.id.rawId() in segs:
                s = segs[mm.id.rawId()]
                z, r = s['z'], math.hypot(s['x'], s['y'])
                for g in groups:
                    if math.hypot(g[0] - z, g[1] - r) < 40:
                        g[2].append(i)
                        break
                else:
                    groups.append([z, r, [i]])
                break
    for z, r, idx in groups:
        page.note(z + (30 if z > 0 else -30), r + 25, '#mu_{%s}' % ','.join(map(str, idx)), ROOT.kBlack, 0.028,
                  32 if z < 0 else 12, white=True)
    page.label(label)
    cnt = collections.Counter(int(r['kind']) for r in rows)
    for k in (2, 3, 4, 1):
        page.text('%s: %d' % (KNAME[k] + 's', cnt[k]), 0.024, KCOL[k])
    page.text('open circles: where the %d muons of the' % (n_in + n_out), 0.024)
    page.text('truth with hits in the chambers were made', 0.024)
    page.text('  crossing 0: %d (red), other crossings: %d' % (n_in, n_out), 0.024, ROOT.kRed + 1)
    page.text('  (grey); none from the signal', 0.024, ROOT.kGray + 2)
    page.text('#mu_{i}: the %d reconstructed muons, at the' % mus.size(), 0.024)
    page.text('segment of their first matched chamber', 0.024)
    page.text('dotted: |#eta| = 0.9, 1.2, 2.4 (DT |#eta| < 1.2,', 0.024, ROOT.kGray + 2)
    page.text('CSC 0.9 < |#eta| < 2.4)', 0.024, ROOT.kGray + 2)
    page.print('muon')

    # ------------------------------------------------------------------------------------------------ brem
    page.begin()
    x1, x2, y1, y2 = -125, 15, -140, 0
    page.frame('steps 3-4: the electron of the B in the transverse plane', x1, x2, y1, y2, 'x [cm]', 'y [cm]')
    arc = page.k(ROOT.TGraph())
    for i in range(361):
        a = math.pi + 0.5 * math.pi * i / 360.
        arc.SetPoint(i, R_EB * math.cos(a), R_EB * math.sin(a))
    arc.SetLineColor(ROOT.kGray + 1)
    arc.SetLineStyle(2)
    arc.SetLineWidth(2)
    arc.Draw('L')
    page.note(-92, -95, 'ECAL front (r = 129 cm)', ROOT.kGray + 2, 0.022, 32)
    # reconstructed tracks within Delta R 0.3 of the electron, above 0.9 GeV
    ntrk = collections.Counter()
    for i, t in enumerate(gt):
        if t.pt() < 0.9 or rc.dr(t.eta(), t.phi(), gen_e.eta(), gen_e.phi()) > 0.3:
            continue
        r = trk.get(i)
        sig = r is not None and r['tp'] >= 0 and r['tpev'] == 0 and r['tpbx'] == 0
        ntrk['signal' if sig else 'other'] += 1
        g = page.k(ROOT.TGraph())
        for n, (x, y, z) in enumerate(helix(t.vx(), t.vy(), t.vz(), t.px(), t.py(), t.pz(), t.charge())):
            g.SetPoint(n, x, y)
        g.SetLineColor(ROOT.kAzure - 4 if sig else ROOT.kGray)
        g.SetLineWidth(2 if sig else 1)
        g.Draw('L')
    for t in gsf:
        if rc.dr(t.eta(), t.phi(), gen_e.eta(), gen_e.phi()) > 0.3:
            continue
        g = page.k(ROOT.TGraph())
        for n, (x, y, z) in enumerate(helix(t.vx(), t.vy(), t.vz(), t.pxMode(), t.pyMode(), t.pzMode(), t.charge())):
            g.SetPoint(n, x, y)
        g.SetLineColor(ROOT.kBlue + 1)
        g.SetLineWidth(3)
        g.SetLineStyle(7)
        g.Draw('L')
    # the electron: helix arcs between the points where it radiates; the photons: straight to conversion or ECAL
    for n, s in enumerate(steps):
        nx = steps[n + 1] if n + 1 < len(steps) else None
        rstop = math.hypot(nx['x'], nx['y']) if nx else R_EB
        g = page.k(ROOT.TGraph())
        for m, (x, y, z) in enumerate(helix(s['x'], s['y'], s['z'], s['px'], s['py'], s['pz'], gen_e.charge(),
                                            rmax=rstop)):
            g.SetPoint(m, x, y)
        g.SetLineColor(ROOT.kRed + 1)
        g.SetLineWidth(3)
        g.Draw('L')
        ph = s['photon']
        if ph is None:
            continue
        px, py, pz = math.cos(ph['phi']), math.sin(ph['phi']), math.sinh(ph['eta'])
        if ph['conv']:
            ex, ey = ph['conv'][0], ph['conv'][1]
        else:
            ex, ey, _ = straight(ph['x'], ph['y'], ph['z'], px, py, pz)
        page.line(ph['x'], ph['y'], ex, ey, ROOT.kOrange + 1, 2, 2)
        if ph['conv']:
            page.marker(ex, ey, 24, ROOT.kOrange + 7, 1.4)
        page.marker(ph['x'], ph['y'], 20, ROOT.kRed + 1, 1.0)
        page.note(ph['x'] + 2.5, ph['y'] + (2.5 if n % 2 else -2.5), '%d' % (n + 1), ROOT.kRed + 1, 0.022)
    # the superclusters in the frame: their position, energy and H/E
    for lab in ('particleFlowSuperClusterECALBarrel', 'particleFlowSuperClusterECALEndcapWithPreshower'):
        for sc in ev.get('vector<reco::SuperCluster>', ('particleFlowSuperClusterECAL', lab)):
            p = sc.position()
            if x1 < p.x() < x2 and y1 < p.y() < y2 and rc.dr(sc.eta(), sc.phi(), jb.eta(), jb.phi()) < 0.6:
                page.marker(p.x(), p.y(), 29, ROOT.kGreen + 2 if 'Barrel' in lab else ROOT.kGreen - 6, 2.2)
    page.label(label)
    rad, e0, elast, nph, nconv = (sum(s['photon']['e'] for s in steps if s['photon']), steps[0]['e'], steps[-1]['e'],
                                  sum(1 for s in steps if s['photon']),
                                  sum(1 for s in steps if s['photon'] and s['photon']['conv']))
    page.text('red: the electron of the B (Geant4), %.1f GeV' % e0, 0.024, ROOT.kRed + 1)
    page.text('dots 1-%d: where it radiates a photon' % nph, 0.024, ROOT.kRed + 1)
    for n, s in enumerate(steps[:-1]):
        ph = s['photon']
        page.text('  %d: r %.0f cm, #gamma %.2f GeV, e^{-} %.2f GeV after' % (
            n + 1, math.hypot(ph['x'], ph['y']), ph['e'], steps[n + 1]['e']), 0.021, ROOT.kRed + 1)
    page.text('orange dashed: the photons, %d of them' % nph, 0.024, ROOT.kOrange + 7)
    page.text('convert (open circles) before the ECAL', 0.024, ROOT.kOrange + 7)
    page.text('radiated: %.1f of %.1f GeV (%.0f %%)' % (rad, e0, 100 * rad / e0), 0.024)
    page.text('blue: tracks of the signal, grey: others', 0.024, ROOT.kAzure - 4)
    page.text('(generalTracks above 0.9 GeV, #DeltaR < 0.3);', 0.024, ROOT.kAzure - 4)
    page.text('none of them is the electron', 0.024, ROOT.kAzure - 4)
    page.text('thick dashed: GSF tracks (the conversion pair)', 0.024, ROOT.kBlue + 1)
    page.text('stars: the superclusters of the b jet (dark: barrel)', 0.024, ROOT.kGreen + 2)
    page.print('brem')

    # ------------------------------------------------------------------------------------------------ ecal
    page.begin(logz=True)
    e1, e2, f1, f2 = -1.95, -1.15, -2.55, -1.62
    nb = int(round((e2 - e1) / 0.0174))
    h = page.k(ROOT.TH2F('ecalmap', 'steps 3-4: the ECAL around the b jet: rec-hits, superclusters, where the electrons '
                         'arrive;#eta;#phi', nb, e1, e2, int(round((f2 - f1) / 0.0174)), f1, f2))
    h.SetDirectory(0)
    h.SetStats(False)
    pos = {}
    for r in rc.tree_rows(celldump, 'cells'):
        if int(r['subdet']) in (1, 2):
            pos[int(r['detid'])] = (r['eta'], r['phi'])
    for lab in ('EcalRecHitsEB', 'EcalRecHitsEE'):
        for hit in ev.get('edm::SortedCollection<EcalRecHit,edm::StrictWeakOrdering<EcalRecHit> >',
                          ('ecalRecHit', lab)):
            p = pos.get(hit.id().rawId())
            if p and hit.energy() > 0.1:
                h.Fill(p[0], p[1], hit.energy())
    h.SetMinimum(0.1)
    h.GetZaxis().SetTitle('ECAL rec-hit energy per bin [GeV]')
    h.GetYaxis().SetTitleOffset(1.0)
    h.Draw('COLZ')
    page.line(-1.479, f1, -1.479, f2, ROOT.kGray + 2, 1, 3)
    page.note(-1.47, f2 - 0.03, 'barrel', ROOT.kGray + 2, 0.022)
    page.note(-1.49, f2 - 0.03, 'endcap', ROOT.kGray + 2, 0.022, 32)
    page.circle(jb.eta(), jb.phi(), 0.4, rd.GEN_COLOR, 2, 1)
    # the crystals where the electron of the B and its photons leave energy (Geant4, above 50 MeV)
    fam = SimFamily(ev)
    efam = collections.Counter()
    for detid, lst in fam.sim.items():
        for tid, e in lst:
            if fam.descends(tid, brem_chain.root):
                efam[detid] += e
    nshown = collections.Counter()
    for detid, e in efam.items():
        p = pos.get(detid)
        q = p or crystal_etaphi(detid)
        if e > 0.05 and e1 + 0.01 < q[0] < e2 - 0.01 and f1 + 0.01 < q[1] < f2 - 0.01:
            page.box(q[0] - 0.0087, q[1] - 0.0087, q[0] + 0.0087, q[1] + 0.0087, ROOT.kRed + 1, 2, 1 if p else 2)
            nshown['read' if p else 'not'] += 1
    # where the photons of the electron and the electron itself reach the ECAL
    for s in steps:
        ph = s['photon']
        if ph and not ph['conv']:
            x, y, z = straight(ph['x'], ph['y'], ph['z'], math.cos(ph['phi']), math.sin(ph['phi']), math.sinh(ph['eta']))
            ee, ff = etaphi(x, y, z)
            page.marker(ee, ff, 26, ROOT.kOrange + 7, 1.8)
    last = steps[-1]
    x, y, z = helix(last['x'], last['y'], last['z'], last['px'], last['py'], last['pz'], gen_e.charge())[-1]
    ee, ff = etaphi(x, y, z)
    page.marker(ee, ff, 29, ROOT.kRed + 1, 2.4)
    page.marker(gen_e.eta(), gen_e.phi(), 30, ROOT.kRed + 1, 2.4)
    gsf_at = []
    for t in gsf:
        if rc.dr(t.eta(), t.phi(), jb.eta(), jb.phi()) > 0.6:
            continue
        x, y, z = helix(t.vx(), t.vy(), t.vz(), t.pxMode(), t.pyMode(), t.pzMode(), t.charge())[-1]
        ee, ff = etaphi(x, y, z)
        page.marker(ee, ff, 25, ROOT.kBlue + 1, 2.0)
        gsf_at.append((ff, 'e^{%s} %.1f GeV' % ('+' if t.charge() > 0 else '-', t.pt())))
    scs = []
    hbhe = ev.get('edm::SortedCollection<HBHERecHit,edm::StrictWeakOrdering<HBHERecHit> >', 'hbhereco')
    hcells = {}
    for r in rc.tree_rows(celldump, 'cells'):
        if int(r['subdet']) in (4, 5):
            hcells[int(r['detid'])] = r
    hh = [(c['eta'], c['phi'], x.energy()) for x in hbhe for c in [hcells.get(x.id().rawId())]
          if c is not None and x.energy() > c['pfnoise']]
    for lab in ('particleFlowSuperClusterECALBarrel', 'particleFlowSuperClusterECALEndcapWithPreshower'):
        for sc in ev.get('vector<reco::SuperCluster>', ('particleFlowSuperClusterECAL', lab)):
            if e1 < sc.eta() < e2 and f1 < sc.phi() < f2:
                had = sum(e for (a, b, e) in hh if rc.dr(a, b, sc.eta(), sc.phi()) < 0.15)
                scs.append((sc.energy(), sc.eta(), sc.phi(), had / sc.energy()))
                page.marker(sc.eta(), sc.phi(), 5, ROOT.kBlack, 2.6)
    for n, (e, a, b, hoe) in enumerate(sorted(scs, reverse=True)):
        page.note(a + 0.01, b + 0.02, '%d' % (n + 1), ROOT.kBlack, 0.028, 12, white=True)
    page.label(label)
    page.text('colours: the ECAL rec-hits above 0.1 GeV', 0.024)
    page.text('magenta circle: the b jet (generator, R = 0.4)', 0.024, rd.GEN_COLOR)
    page.text('colour bins: 0.0174 #times 0.0174 (a barrel crystal)', 0.022)
    page.text('#times n: the superclusters (mustache), E and H/E:', 0.024)
    for n, (e, a, b, hoe) in enumerate(sorted(scs, reverse=True)):
        page.text('  %d: %.1f GeV at #eta %.2f, H/E %.2f' % (n + 1, e, a, hoe), 0.022)
    page.text('the ECAL-driven seeds need H/E < 0.15: none', 0.024)
    page.text('red squares: the crystals with > 50 MeV of the', 0.024, ROOT.kRed + 1)
    page.text('electron of the B and its photons (Geant4):', 0.024, ROOT.kRed + 1)
    page.text('  %d read out (solid), %d not read (dashed)' % (nshown['read'], nshown['not']), 0.024, ROOT.kRed + 1)
    page.text('open red star: the electron of the B at birth', 0.024, ROOT.kRed + 1)
    page.text('full red star: where its remaining %.1f GeV' % last['e'], 0.024, ROOT.kRed + 1)
    page.text('reach the ECAL; triangles: its photons that', 0.024, ROOT.kRed + 1)
    page.text('do not convert', 0.024, ROOT.kOrange + 7)
    page.text('blue squares: the GSF tracks at the ECAL:', 0.024, ROOT.kBlue + 1)
    page.text('  ' + ' (upper), '.join(x[1] for x in sorted(gsf_at, reverse=True)) + ' (lower)', 0.024, ROOT.kBlue + 1)
    page.print('ecal')
    for png in page.close():
        print('page', png)


if __name__ == '__main__':
    main()
