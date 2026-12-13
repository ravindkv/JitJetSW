#!/usr/bin/env python3
"""met_27_MET.py: the missing transverse momentum of the event (chapter 27).

    python3 met_27_MET.py <MINIAOD24> <RECO15> <laser_27_MET.log> <ledger> <vectors> <cell dump of 15> > met_27_MET.txt

Reads, with FWLite, the MiniAOD of chapter 24 (slimmedMETs, slimmedMETsPuppi, packedPFCandidates, patJets,
patJetsPuppi, the TriggerResults of the PAT job with the MET flags) and the RECO file of chapter 15 (genParticles,
genMetTrue, genMetCalo, pfMet, caloMet, particleFlow, particleFlowClusterECAL, particleFlowRecHitECAL), the log of
laser_27_MET_cfg.py and the cell dump of chapter 15 (position and PF threshold of every crystal with a rec-hit).
Every MET is made again by hand from its inputs and compared with the stored one:
  0  the truth: the neutrinos of the generator, genMetTrue (minus the sum of the visible particles of the signal)
  1  the raw PF MET: minus the vector sum of the 2667 PF candidates, in groups (charged from the primary vertex, charged
     pileup, photons, neutral hadrons, HF); the jets above 15 GeV and the unclustered rest
  2  the PUPPI MET: the same sum with the weights of puppiNoLep (leptons weight 1); DeepMET, the charged-only METs
  3  the Type-1 correction: minus the sum over the jets with corrected pT > 15 GeV and EM fraction <= 0.9 of
     (L1L2L3 - L1) x raw (CHS) or (L2L3 - 1) x raw (PUPPI), PFJetMETcorrInputProducerT.h; the variants and shifts
  4  the MET flags: the 27 Flag_ paths of the PAT job; the ECAL laser filter from the log: the crystals it flags,
     their PF cluster and candidate; the MET significance
Writes the ledger and the vectors for metPages_27_MET.py.
"""
import math
import re
import sys

import os
import ROOT
ROOT.gROOT.SetBatch(True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import recoCommon as rc  # noqa: E402
from DataFormats.FWLite import Events, Handle  # noqa: E402

MINI, RECO, LASER, LEDGER, VEC, CELLS = sys.argv[1:7]
vec = open(VEC, 'w')


def ang(px, py):
    return math.hypot(px, py), math.atan2(py, px)


def dphi(a, b):
    d = a - b
    while d > math.pi:
        d -= 2 * math.pi
    while d < -math.pi:
        d += 2 * math.pi
    return d


def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, dphi(p1, p2))


def one(path):
    for e in Events(path):
        a = e.eventAuxiliary()
        if (a.run(), a.luminosityBlock(), a.event()) == (1, 1, 1):
            return e
    sys.exit('event 1:1:1 not in ' + path)


def get(e, type_, label):
    h = Handle(type_)
    e.getByLabel(label, h)
    return h.product() if h.isValid() else None


def vstr(px, py):
    pt, phi = ang(px, py)
    return '%7.2f GeV at phi %6.3f (px %7.2f, py %7.2f)' % (pt, phi, px, py)


# ================================================================================ RECO: truth, pfMet, PF candidates
reco = one(RECO)
gps = get(reco, 'std::vector<reco::GenParticle>', 'genParticles')
gmt = get(reco, 'std::vector<reco::GenMET>', 'genMetTrue')[0]
gmc = get(reco, 'std::vector<reco::GenMET>', 'genMetCalo')[0]
pfmet = get(reco, 'std::vector<reco::PFMET>', 'pfMet')[0]
calomet = get(reco, 'std::vector<reco::CaloMET>', 'caloMet')[0]
pfcands = get(reco, 'std::vector<reco::PFCandidate>', 'particleFlow')
clusters = get(reco, 'std::vector<reco::PFCluster>', 'particleFlowClusterECAL')

print('== met_27_MET: the missing transverse momentum of the event 1:1:1')
print('   MiniAOD %s; RECO %s' % (MINI.split('/')[-1], RECO.split('/')[-1]))
print()
print('-- 0. The truth: what the generator says is missing (genParticles of the signal; the pileup has none)')
nus = [g for g in gps if g.status() == 1 and abs(g.pdgId()) in (12, 14, 16)]
nx = sum(g.px() for g in nus)
ny = sum(g.py() for g in nus)
for g in nus:
    m = g.mother(0)
    while m and m.pdgId() == g.pdgId():
        m = m.mother(0)
    print('   neutrino pdgId %d: pT %.2f eta %.3f phi %.3f E %.2f, from %s' % (g.pdgId(), g.pt(), g.eta(), g.phi(), g.energy(),
                                                                       m.pdgId() if m else '-'))
print('   sum of the %d neutrinos: %s' % (len(nus), vstr(nx, ny)))
vis = [g for g in gps if g.status() == 1 and abs(g.pdgId()) not in (12, 14, 16)]
vx = -sum(g.px() for g in vis)
vy = -sum(g.py() for g in vis)
print('   minus the sum of the %d visible stable particles: %s' % (len(vis), vstr(vx, vy)))
print('   genMetTrue: pT %.2f phi %.3f sumEt %.2f (genParticlesForMETAllVisible: ignores 12, 14, 16 and BSM ids)'
      % (gmt.pt(), gmt.phi(), gmt.sumEt()))
mus = [g for g in vis if abs(g.pdgId()) == 13]
print('   genMetCalo: pT %.2f phi %.3f sumEt %.2f (genCandidatesForMET: also ignores the muons; %d stable muons)'
      % (gmc.pt(), gmc.phi(), gmc.sumEt(), len(mus)))
fid = [g for g in vis if abs(g.eta()) < 5.0]
fx = -sum(g.px() for g in fid)
fy = -sum(g.py() for g in fid)
out5 = [g for g in vis if abs(g.eta()) >= 5.0]
print('   minus the sum of the %d visible particles within |eta| < 5 (onlyFiducialParticles, GenSpecificAlgo.cc line 49): %s'
      % (len(fid), vstr(fx, fy)))
print('   the %d visible particles beyond |eta| = 5: sum pT %.2f, their vector sum %s' % (
    len(out5), sum(g.pt() for g in out5), vstr(sum(g.px() for g in out5), sum(g.py() for g in out5))))
vec.write('M gen %.4f %.4f\n' % (gmt.px(), gmt.py()))
for g in nus:
    vec.write('N %.4f %.4f %.4f\n' % (g.pt(), g.eta(), g.phi()))
print()

# ================================================================================ MiniAOD
mini = one(MINI)
mets = {lab: get(mini, 'std::vector<pat::MET>', lab)[0] for lab in ('slimmedMETs', 'slimmedMETsPuppi')}
packed = get(mini, 'std::vector<pat::PackedCandidate>', 'packedPFCandidates')
pj = {lab: get(mini, 'std::vector<pat::Jet>', lab) for lab in ('patJets', 'patJetsPuppi')}
rho_fj = get(mini, 'double', ('fixedGridRhoFastjetAll', '', 'RECO'))[0]
rho_all = get(mini, 'double', ('fixedGridRhoAll', '', 'RECO'))[0]
M, MP = mets['slimmedMETs'], mets['slimmedMETsPuppi']
P = ROOT.pat.MET


def group(c):
    a = abs(c.pdgId())
    if a in (1, 2):
        return 'HF'
    if c.charge() != 0:
        return 'charged, from PV' if c.fromPV() > 0 else 'charged, pileup'
    return 'photons' if a == 22 else 'neutral hadrons'


GROUPS = ('charged, from PV', 'charged, pileup', 'photons', 'neutral hadrons', 'HF')

print('-- 1. The raw PF MET: minus the vector sum of all PF candidates')
x = -sum(c.px() for c in pfcands)
y = -sum(c.py() for c in pfcands)
st = sum(c.pt() for c in pfcands)
print('   pfMet (RECO): pT %.3f phi %.4f sumEt %.2f' % (pfmet.pt(), pfmet.phi(), pfmet.sumEt()))
print('   by hand from particleFlow (%d candidates): %s, sum pT %.2f' % (pfcands.size(), vstr(x, y), st))
x = -sum(c.px() for c in packed)
y = -sum(c.py() for c in packed)
print('   by hand from packedPFCandidates (%d, MiniAOD precision): %s' % (packed.size(), vstr(x, y)))
print('   slimmedMETs raw: pT %.3f phi %.4f sumEt %.2f' % (M.uncorPt(), M.uncorPhi(), M.corSumEt(P.Raw)))
print('   caloMet (RECO, the towers): pT %.2f phi %.3f sumEt %.2f' % (calomet.pt(), calomet.phi(), calomet.sumEt()))
pfx, pfy = M.uncorPt() * math.cos(M.uncorPhi()), M.uncorPt() * math.sin(M.uncorPhi())
vec.write('M pfraw %.4f %.4f\n' % (pfx, pfy))
print('   the groups (fromPV() of the packed candidate: 0 = another vertex; HF: pdgId 1, 2):')
print('     %-18s %5s %9s   %s' % ('group', 'n', 'sum pT', 'minus their vector sum'))
grp = {g: [0, 0., 0., 0.] for g in GROUPS}
for c in packed:
    r = grp[group(c)]
    r[0] += 1
    r[1] += c.pt()
    r[2] -= c.px()
    r[3] -= c.py()
for g in GROUPS:
    r = grp[g]
    print('     %-18s %5d %9.2f   %s' % (g, r[0], r[1], vstr(r[2], r[3])))
    vec.write('G pf "%s" %.4f %.4f %d %.3f\n' % (g, r[2], r[3], r[0], r[1]))
dx, dy = pfx - gmt.px(), pfy - gmt.py()
print('   raw PF MET minus genMetTrue: %s' % vstr(dx, dy))
nox = sum(grp[g][2] for g in GROUPS if g != 'charged, pileup')
noy = sum(grp[g][3] for g in GROUPS if g != 'charged, pileup')
print('   without the charged pileup (the CHS candidates): %s; stored RawChs %.2f at %.3f'
      % (vstr(nox, noy), M.corPt(P.RawChs), M.corPhi(P.RawChs)))
r = grp['charged, from PV']
print('   the charged with fromPV() > 0: %s' % vstr(r[2], r[3]))
trk = [c for c in packed if c.charge() != 0 and c.pvAssociationQuality() >= 4 and c.vertexRef().key() == 0]
print('   the charged of the track MET (pvAssociationQuality() >= 4 and vertexRef().key() == 0, pfforTrkMET_cff.py '
      'line 5): %d, %s; stored RawTrk %.2f at %.3f' % (len(trk), vstr(-sum(c.px() for c in trk), -sum(c.py() for c in trk)),
                                                       M.corPt(P.RawTrk), M.corPhi(P.RawTrk)))
print()

# ------------------------------------------------------------------------------- the jets and the unclustered rest


def type1_jets(jets, l1):
    """The jets of the Type-1 correction (PATPFJetMETcorrInputProducer: corrected pT > 15, EM fraction <= 0.9; muons
    of the jet subtracted first: none here) with their shift -(corr - offset) x raw."""
    out = []
    for i, j in enumerate(jets):
        emf = j.chargedEmEnergyFraction() + j.neutralEmEnergyFraction()
        raw = j.correctedP4('Uncorrected')
        fc = j.correctedP4('L3Absolute').pt() / raw.pt()
        fo = j.correctedP4('L1FastJet').pt() / raw.pt() if l1 else 1.0
        g = j.genJet()
        out.append(dict(i=i, pt=raw.pt() * fc, raw=raw.pt(), eta=j.eta(), phi=j.phi(), emf=emf,
                        muf=j.muonEnergyFraction(), fc=fc, fo=fo, rpx=raw.px(), rpy=raw.py(),
                        dx=-(fc - fo) * raw.px(), dy=-(fc - fo) * raw.py(), gen=g.pt() if g else -1.,
                        used=raw.pt() * fc > 15. and emf <= 0.9))
    return out


T1 = {'CHS': type1_jets(pj['patJets'], True), 'PUPPI': type1_jets(pj['patJetsPuppi'], False)}
used = [j for j in T1['CHS'] if j['used']]
jx = -sum(j['rpx'] for j in used)
jy = -sum(j['rpy'] for j in used)
print('   the %d CHS jets of the Type-1 (raw pT %.1f to %.1f GeV): minus their raw vector sum %s' % (
    len(used), min(j['raw'] for j in used), max(j['raw'] for j in used), vstr(jx, jy)))
print('   the unclustered rest (raw MET minus that): %s' % vstr(pfx - jx, pfy - jy))
print()

print('-- 2. The PUPPI MET: minus the vector sum of the PF candidates weighted by puppiNoLep')
wx = -sum(c.puppiWeightNoLep() * c.px() for c in packed)
wy = -sum(c.puppiWeightNoLep() * c.py() for c in packed)
wst = sum(c.puppiWeightNoLep() * c.pt() for c in packed)
print('   slimmedMETsPuppi raw: pT %.3f phi %.4f sumEt %.2f' % (MP.uncorPt(), MP.uncorPhi(), MP.corSumEt(P.Raw)))
print('   by hand, puppiWeightNoLep x packed candidates: %s, sum w pT %.2f' % (vstr(wx, wy), wst))
ux = -sum(c.puppiWeight() * c.px() for c in packed)
uy = -sum(c.puppiWeight() * c.py() for c in packed)
print('   with the weights of the jets (puppiWeight) instead: %s' % vstr(ux, uy))
w = [c.puppiWeightNoLep() for c in packed]
print('   weights: %d at 0, %d at 1, %d between' % (sum(1 for a in w if a == 0), sum(1 for a in w if a == 1),
                                                  sum(1 for a in w if 0 < a < 1)))
ppx, ppy = MP.uncorPt() * math.cos(MP.uncorPhi()), MP.uncorPt() * math.sin(MP.uncorPhi())
vec.write('M puppiraw %.4f %.4f\n' % (ppx, ppy))
print('     %-18s %5s %9s %9s   %s' % ('group', 'n', 'sum pT', 'sum w pT', 'minus their weighted vector sum'))
gw = {g: [0, 0., 0., 0., 0.] for g in GROUPS}
for c in packed:
    r = gw[group(c)]
    a = c.puppiWeightNoLep()
    r[0] += 1
    r[1] += c.pt()
    r[2] += a * c.pt()
    r[3] -= a * c.px()
    r[4] -= a * c.py()
for g in GROUPS:
    r = gw[g]
    print('     %-18s %5d %9.2f %9.2f   %s' % (g, r[0], r[1], r[2], vstr(r[3], r[4])))
    vec.write('G puppi "%s" %.4f %.4f %d %.3f\n' % (g, r[3], r[4], r[0], r[2]))
print('   the leptons (weight 1 in puppiNoLep, PuppiContainer.cc line 309):')
for c in packed:
    if abs(c.pdgId()) in (11, 13):
        print('     pdgId %3d pT %6.2f eta %6.3f phi %6.3f fromPV %d  puppiWeight %.3f  puppiWeightNoLep %.3f' % (
            c.pdgId(), c.pt(), c.eta(), c.phi(), c.fromPV(), c.puppiWeight(), c.puppiWeightNoLep()))
dx, dy = ppx - gmt.px(), ppy - gmt.py()
print('   raw PUPPI MET minus genMetTrue: %s' % vstr(dx, dy))
print('   DeepMET (stored in slimmedMETs): response tune %.2f at %.3f, resolution tune %.2f at %.3f' % (
    M.corPt(P.RawDeepResponseTune), M.corPhi(P.RawDeepResponseTune), M.corPt(P.RawDeepResolutionTune),
    M.corPhi(P.RawDeepResolutionTune)))
for nm in ('RawDeepResponseTune', 'RawDeepResolutionTune'):
    t = getattr(P, nm)
    vec.write('M %s %.4f %.4f\n' % (nm, M.corPt(t) * math.cos(M.corPhi(t)), M.corPt(t) * math.sin(M.corPhi(t))))
print()

print('-- 3. The Type-1 correction: the JEC of the jets propagated to the MET')
res = {}
for coll, met in (('CHS', M), ('PUPPI', MP)):
    rx, ry = met.uncorPt() * math.cos(met.uncorPhi()), met.uncorPt() * math.sin(met.uncorPhi())
    js = T1[coll]
    u = [j for j in js if j['used']]
    sx = sum(j['dx'] for j in u)
    sy = sum(j['dy'] for j in u)
    tx, ty = rx + sx, ry + sy
    res[coll] = (rx, ry, tx, ty)
    print('   %s (%s, %d jets; offset %s): %d jets enter' % (coll, 'patJets' if coll == 'CHS' else 'patJetsPuppi', len(js),
                                                          'L1FastJet' if coll == 'CHS' else 'none', len(u)))
    print('     %3s %7s %7s %7s %7s %6s %6s %7s %7s %7s %7s' % ('i', 'raw', 'corr', 'eta', 'phi', 'EMf', 'muf', 'L1/raw',
                                                             'L123/raw', 'shift x', 'shift y'))
    for j in u:
        print('     %3d %7.2f %7.2f %7.3f %7.3f %6.3f %6.3f %7.4f %7.4f %7.2f %7.2f  gen jet %s' % (
            j['i'], j['raw'], j['pt'], j['eta'], j['phi'], j['emf'], j['muf'], j['fo'], j['fc'], j['dx'], j['dy'],
            '%.1f' % j['gen'] if j['gen'] > 0 else 'none'))
        vec.write('J %s %d %.4f %.4f %.4f %.4f %.4f %.4f %.2f\n' % (coll, j['i'], j['raw'], j['pt'], j['eta'], j['phi'],
                                                                    j['dx'], j['dy'], j['gen']))
    near = sorted((j for j in js if not j['used'] and j['pt'] > 10), key=lambda j: -j['pt'])[:4]
    print('     just below or out: ' + '; '.join('%.2f at eta %.2f (EMf %.2f)' % (j['pt'], j['eta'], j['emf'])
                                                for j in near))
    ng = [j for j in u if j['gen'] < 0]
    print('     shift %s; of it the %d jets without a generator jet: %s' % (
        vstr(sx, sy), len(ng), vstr(sum(j['dx'] for j in ng), sum(j['dy'] for j in ng))))
    print('     raw %s -> Type-1 by hand %s' % (vstr(rx, ry), vstr(tx, ty)))
    print('     stored Type-1: pT %.3f phi %.4f sumEt %.2f (raw sumEt %.2f)' % (met.pt(), met.phi(), met.sumEt(),
                                                                          met.corSumEt(P.Raw)))
    vec.write('M %s %.4f %.4f\n' % ('pft1' if coll == 'CHS' else 'puppit1', met.px(), met.py()))
    for nm in ('Type1XY', 'Type01', 'Type1Smear'):
        t = getattr(P, nm)
        print('     stored %-10s pT %.2f phi %.3f' % (nm, met.corPt(t), met.corPhi(t)))
    print('     the shifts of the Type-1 (uncertainties): ' + ', '.join(
        '%s %.2f' % (nm, met.shiftedPt(getattr(P, nm), P.Type1)) for nm in
        ('JetEnUp', 'JetEnDown', 'JetResUp', 'JetResDown', 'UnclusteredEnUp', 'UnclusteredEnDown')))
    print('     MET significance %.3f; covariance xx %.1f xy %.1f yy %.1f GeV^2' % (
        met.metSignificance(), met.getSignificanceMatrix()(0, 0), met.getSignificanceMatrix()(0, 1),
        met.getSignificanceMatrix()(1, 1)))
print('   rho: fixedGridRhoFastjetAll %.3f (the L1 of the jets), fixedGridRhoAll %.3f (the significance)'
      % (rho_fj, rho_all))
print()

# ================================================================================ 4. the flags
print('-- 4. The MET flags: the Flag_ paths of the PAT job (TriggerResults of the process PAT)')
hTR = Handle('edm::TriggerResults')
mini.getByLabel(('TriggerResults', '', 'PAT'), hTR)
tr = hTR.product()
names = mini.object().triggerNames(tr)
flags = [(names.triggerName(i), tr.accept(i)) for i in range(tr.size()) if names.triggerName(i).startswith('Flag_')]
for n, a in flags:
    print('   %-45s %s' % (n, 'pass' if a else 'FAIL'))
    vec.write('F %s %d\n' % (n, 1 if a else 0))
print('   %d flags, %d pass, failed: %s' % (len(flags), sum(1 for n, a in flags if a),
                                           ', '.join(n for n, a in flags if not a) or 'none'))
print()
print('   Flag_ecalLaserCorrFilter again (laser_27_MET_cfg.py, the laser corrections of the global tag):')
rows = {}
mod = None
for line in open(LASER):
    m = re.match(r'%MSG-i EcalLaserCorrFilter:\s+EcalLaserCorrFilter:(\w+)', line)
    if m:
        mod = m.group(1)
        continue
    m = re.match(r'RecHit (EB|EE) \S+ lasercalib (\S+) rechit ene (\S+) time \S+ (?:eta, phi, z|ix, iy, z) = (\S+) (\S+) (\S+)',
                 line)
    if m:
        rows.setdefault(mod, []).append((m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4)),
                                         int(m.group(5)), int(m.group(6))))
for name, what in (('std', 'flagged (E > 10 GeV, laser correction outside [0.3, 2] in EB, [0.3, 20] in EE)'),
                   ('all', 'all rec-hits above 10 GeV')):
    print('   %s: %d' % (what, len(rows.get(name, []))))
    for r in rows.get(name, []):
        print('     %s laser correction %8.3f  E %7.3f GeV  %s %d %d z %d' % (r[0], r[1], r[2], 'ix iy' if r[0] == 'EE'
                                                                             else 'ieta iphi', r[3], r[4], r[5]))
flagged = {(r[3], r[4], r[5]) for r in rows.get('std', [])}
every = rows.get('every', [])
for det, lo, hi in (('EB', 0.3, 2.0), ('EE', 0.3, 20.0)):
    L = sorted(r[1] for r in every if r[0] == det)
    n = len(L)
    print('   every %s rec-hit (reduced%s): %d, laser correction %.3f to %.3f, median %.3f; outside [%.1f, %.1f]: %d, of '
          'them above 10 GeV: %d' % (det, 'EcalRecHitsEB' if det == 'EB' else 'EcalRecHitsEE', n, L[0], L[-1], L[n // 2],
                                     lo, hi, sum(1 for a in L if a < lo or a > hi),
                                     sum(1 for r in every if r[0] == det and (r[1] < lo or r[1] > hi) and r[2] > 10)))
for r in every:
    vec.write('L %s %.5f %.4f %d %d %d %d\n' % (r[0], r[1], r[2], r[3], r[4], r[5], 1 if (r[3], r[4], r[5]) in flagged
                                                                                    and r[0] == 'EE' else 0))
EE = ROOT.EEDetId
ree = get(reco, 'edm::SortedCollection<EcalRecHit,edm::StrictWeakOrdering<EcalRecHit> >', 'reducedEcalRecHitsEE')
pfrh = get(reco, 'std::vector<reco::PFRecHit>', 'particleFlowRecHitECAL')
pfids = {h.detId() for h in pfrh}
cells = {r['detid']: r for r in rc.tree_rows(CELLS, 'cells')}
for rh in ree:
    d = EE(rh.detid())
    if (d.ix(), d.iy(), d.zside()) in flagged:
        c = cells.get(rh.detid().rawId())
        print('   rec-hit ix %d iy %d z %d: E %.3f GeV, time %.2f ns, kOutOfTime %d, kWeird %d, kDiWeird %d' % (
            d.ix(), d.iy(), d.zside(), rh.energy(), rh.time(), rh.checkFlag(ROOT.EcalRecHit.kOutOfTime),
            rh.checkFlag(ROOT.EcalRecHit.kWeird), rh.checkFlag(ROOT.EcalRecHit.kDiWeird)))
        if c:
            print('     eta %.3f phi %.3f (cell dump of 15); pT %.2f GeV; PF threshold of the crystal %.2f GeV '
                  '(EcalPFRecHitThresholds); a PF rec-hit: %s' % (c['eta'], c['phi'], rh.energy() / math.cosh(c['eta']),
                                                                  c['pfthr'], rh.detid().rawId() in pfids))
            vec.write('C %d %d %.4f %.4f %.4f %.4f\n' % (d.ix(), d.iy(), c['eta'], c['phi'], rh.energy(), c['pfthr']))
        else:
            print('     not in the cell dump of 15')
for key in sorted(flagged):
    ix, iy, z = key
    for k, cl in enumerate(clusters):
        hf = cl.hitsAndFractions()
        ids = [EE(hf[i].first) for i in range(hf.size()) if hf[i].first.subdetId() == 2]
        if any(d.ix() == ix and d.iy() == iy and d.zside() == z for d in ids):
            print('   crystal ix %d iy %d z %d: in PF cluster %d, E %.2f GeV, eta %.3f, phi %.3f, %d crystals' % (
                ix, iy, z, k, cl.energy(), cl.eta(), cl.phi(), hf.size()))
            best = sorted(((dr(c.eta(), c.phi(), cl.eta(), cl.phi()), c) for c in pfcands), key=lambda t: t[0])[:2]
            for d, c in best:
                print('     PF candidate within dR %.3f: pdgId %d pT %.2f E %.2f eta %.3f phi %.3f' % (
                    d, c.pdgId(), c.pt(), c.energy(), c.eta(), c.phi()))
            vec.write('X %d %d %.4f %.4f %.4f\n' % (ix, iy, cl.energy(), cl.eta(), cl.phi()))
            break
    else:
        print('   crystal ix %d iy %d z %d: in no PF cluster' % key)
        ix, iy, z = key
        near = []
        for k, cl in enumerate(clusters):
            hf = cl.hitsAndFractions()
            ds = [EE(hf[i].first) for i in range(hf.size()) if hf[i].first.subdetId() == 2]
            dd = [max(abs(d.ix() - ix), abs(d.iy() - iy)) for d in ds if d.zside() == z]
            if dd and min(dd) <= 3:
                near.append((min(dd), k, cl))
        for dmin, k, cl in sorted(near, key=lambda t: t[0])[:2]:
            print('     PF cluster %d with a crystal %d away: E %.2f GeV, eta %.3f, phi %.3f' % (k, dmin, cl.energy(),
                                                                                           cl.eta(), cl.phi()))
            vec.write('X %d %d %.4f %.4f %.4f\n' % (ix, iy, cl.energy(), cl.eta(), cl.phi()))
        if not near:
            print('     no PF cluster within 3 crystals')
print()

# ================================================================================ ledger
rows = [('genMetTrue (the antineutrino)', gmt.px(), gmt.py(), gmt.sumEt()),
        ('raw PF (pfMet)', pfx, pfy, M.corSumEt(P.Raw)),
        ('Type-1 PF (slimmedMETs)', M.px(), M.py(), M.sumEt()),
        ('raw PUPPI', ppx, ppy, MP.corSumEt(P.Raw)),
        ('Type-1 PUPPI (slimmedMETsPuppi)', MP.px(), MP.py(), MP.sumEt())]
for nm, lab in (('RawDeepResponseTune', 'DeepMET response tune'), ('RawDeepResolutionTune', 'DeepMET resolution tune')):
    t = getattr(P, nm)
    rows.append((lab, M.corPt(t) * math.cos(M.corPhi(t)), M.corPt(t) * math.sin(M.corPhi(t)), float('nan')))
with open(LEDGER, 'w') as L:
    L.write('== ledger_27_MET: the missing transverse momentum of the event 1:1:1 (MiniAOD of chapter 24)\n\n')
    L.write('-- 1. Energy: the sum of the transverse momenta seen, and what Type-1 adds to it [GeV]\n')
    L.write('   PF    sumEt raw %.2f -> Type-1 %.2f (%+.2f)\n' % (M.corSumEt(P.Raw), M.sumEt(), M.sumEt() - M.corSumEt(P.Raw)))
    L.write('   PUPPI sumEt raw %.2f -> Type-1 %.2f (%+.2f)\n' % (MP.corSumEt(P.Raw), MP.sumEt(),
                                                               MP.sumEt() - MP.corSumEt(P.Raw)))
    L.write('   the generator: sumEt of the visible particles %.2f\n\n' % gmt.sumEt())
    L.write('-- 2. Found: each MET against the true one (genMetTrue %.2f GeV at phi %.3f)\n' % (gmt.pt(), gmt.phi()))
    L.write('   %-33s %8s %8s %9s %9s %10s\n' % ('MET', 'pT', 'phi', 'pT/true', 'dphi', '|MET-true|'))
    for lab, px, py, s in rows:
        pt, phi = ang(px, py)
        L.write('   %-33s %8.2f %8.3f %9.3f %9.3f %10.2f\n' % (lab, pt, phi, pt / gmt.pt(), dphi(phi, gmt.phi()),
                                                            math.hypot(px - gmt.px(), py - gmt.py())))
    L.write('\n   flags: %d of %d pass; failed: %s\n' % (sum(1 for n, a in flags if a), len(flags),
                                                         ', '.join(n for n, a in flags if not a) or 'none'))
    L.write('## ledger gen=%.2f pfraw=%.2f pft1=%.2f puppiraw=%.2f puppit1=%.2f flags=%d/%d\n' % (
        gmt.pt(), M.uncorPt(), M.pt(), MP.uncorPt(), MP.pt(), sum(1 for n, a in flags if a), len(flags)))
print(open(LEDGER).read())

# jets for the display: the PUPPI jets of the MiniAOD above 10 GeV
for j in get(mini, 'std::vector<pat::Jet>', 'slimmedJetsPuppi'):
    if j.pt() > 10:
        vec.write('K %.4f %.4f %.4f %d\n' % (j.pt(), j.eta(), j.phi(), j.hadronFlavour()))
vec.close()
