#!/usr/bin/env python3
"""btag_25_BTag.py: the b tagging of the event, step by step (chapter 25, FWLite).

    python3 btag_25_BTag.py btagInfos_25_BTag.root step7_RECO_15_CaloHit.root ledger_25_BTag.txt tracks_25_BTag.txt \
        dump_16_Track.root > btag_25_BTag.txt

Reads the output of btagInfos_25_BTag_cfg.py (the MiniAOD of chapter 24 with the tag infos made again: the tracks and
their impact parameters, the secondary vertices, the inputs of DeepJet) and the generator particles of the RECO file of
chapter 15 (the decay vertices of the B hadrons). Sections:
  0  the jets, the vertices and the truth
  1  step 1, the tracks that miss the vertex: the impact parameters of the tracks of our b jet, their origin
  2  step 2, the secondary vertices: the inclusive vertex finder, the vertex of our b jet against the B and D decays
  3  step 3, the networks: what DeepJet is given; the outputs of DeepJet, ParticleNet and UParT; the scores made again
  4  step 4, the decision: the discriminators of every jet, the flavour of the jets
Writes the ledger and tracks_25_BTag.txt (the table read by btagPages_25_BTag.py).
The origin of a track is found by recoTruth.TrackOrigin: the candidate is matched to generalTracks of the RECO file, the
track to its TrackingParticle by the hit association of chapter 16 (dump_16_Track.root), the TrackingParticle to the
generator particle of the signal or to its pileup collision. (The MiniAOD link packedPFCandidateToGenAssociation is not
used: in this file it gives a generator particle to 2 of the 2667 packed candidates.)
"""
import math
import os
import sys

import ROOT

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
from recoCommon import Event, dr, signal_jets  # noqa: E402
from recoTruth import TrackOrigin  # noqa: E402

PUPPI = 'slimmedJetsPuppi'
REMADE = 'updatedPatJetsTransientCorrectedBTag25'
IPTI = 'vector<reco::IPTagInfo<vector<edm::Ptr<reco::Candidate> >,reco::JetTagInfo> >'
SVTI = ('vector<reco::TemplatedSecondaryVertexTagInfo<reco::IPTagInfo<vector<edm::Ptr<reco::Candidate> >,'
        'reco::JetTagInfo>,reco::VertexCompositePtrCandidate> >')
DFTI = 'vector<reco::FeaturesTagInfo<btagbtvdeep::DeepFlavourFeatures> >'
B_IDS = (511, 521, 531, 541, 5122, 5132, 5232, 5332)
TAGGERS = [  # (short name, discriminator prefix, classes summed into "b")
    ('DeepJet', 'pfDeepFlavourJetTags', ['probb', 'probbb', 'problepb'], ['probc'], ['probuds', 'probg']),
    ('PNet', 'pfParticleNetFromMiniAODAK4PuppiCentralJetTags', ['probb'], ['probc'], ['probuds', 'probg']),
    ('UParT', 'pfUnifiedParticleTransformerAK4JetTags', ['probb', 'probbb', 'problepb'], ['probc'],
     ['probu', 'probd', 'probs', 'probg']),
]
DISCR = [('PNet', 'pfParticleNetFromMiniAODAK4PuppiCentralDiscriminatorsJetTags'),
         ('UParT', 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags'),
         ('UParTV1', 'pfUnifiedParticleTransformerAK4V1DiscriminatorsJetTags')]


def dist3(a, b):
    return math.sqrt((a.x() - b.x()) ** 2 + (a.y() - b.y()) ** 2 + (a.z() - b.z()) ** 2)


def dist2(a, b):
    return math.hypot(a.x() - b.x(), a.y() - b.y())


def ancestors(p):
    out = []
    while p.numberOfMothers() > 0:
        p = p.mother(0)
        out.append(p)
    return out


def disc(j, name):
    return j.bDiscriminator(name)


def main():
    infos_path, reco_path, ledger_path, table_path, dump_path = sys.argv[1:6]
    E = Event(infos_path)
    R = Event(reco_path)
    out = []
    P = out.append

    pvs = E.get('vector<reco::Vertex>', 'offlineSlimmedPrimaryVertices')
    pv = pvs[0]
    gps = R.get('vector<reco::GenParticle>', 'genParticles')
    gen_pv = None
    bminus = bplus = d0 = None
    for p in gps:
        if p.pdgId() == -521 and p.status() == 2 and bminus is None:
            bminus = p
        if p.pdgId() == 521 and p.status() == 2 and bplus is None:
            bplus = p
    gen_pv = bminus.vertex()
    bdecay = bminus.daughter(0).vertex()
    for i in range(bminus.numberOfDaughters()):
        d = bminus.daughter(i)
        for k in range(d.numberOfDaughters()):
            if abs(d.daughter(k).pdgId()) == 421:
                d0 = d.daughter(k)
    d0decay = d0.daughter(0).vertex()
    bpdecay = bplus.daughter(0).vertex()
    sig = signal_jets(R)

    jets = E.get('vector<pat::Jet>', PUPPI)
    remade = E.get('vector<pat::Jet>', REMADE)
    chs = E.get('vector<pat::Jet>', 'slimmedJets')

    def ours(coll):
        found = {}
        for name, g in sig.items():
            best = min(range(len(coll)), key=lambda i: dr(coll[i].eta(), coll[i].phi(), g.eta(), g.phi()))
            found[name] = best
        return found

    ij = ours(jets)
    bj, bbj = jets[ij['b']], jets[ij['bbar']]

    P('== btag_25_BTag: the b tagging of the event 1:1:1, the mixed event (MiniAOD of chapter 24, tag infos made again)')
    P('primary vertex (offlineSlimmedPrimaryVertices[0]): x %.4f y %.4f z %.4f mm, %d tracks (ndof %.1f); %d vertices in the event'
      % (pv.x() * 10, pv.y() * 10, pv.z() * 10, pv.tracksSize(), pv.ndof(), len(pvs)))
    P('generator primary vertex of the signal: x %.4f y %.4f z %.4f mm; reconstructed - generated: %.1f %.1f %.1f um'
      % (gen_pv.x() * 10, gen_pv.y() * 10, gen_pv.z() * 10, (pv.x() - gen_pv.x()) * 1e4, (pv.y() - gen_pv.y()) * 1e4,
         (pv.z() - gen_pv.z()) * 1e4))
    P('B- (the b jet): pT %.2f eta %.3f, p %.1f GeV, decays at x %.4f y %.4f z %.4f mm: flight %.3f mm (transverse %.3f mm), gamma beta %.1f'
      % (bminus.pt(), bminus.eta(), bminus.p(), bdecay.x() * 10, bdecay.y() * 10, bdecay.z() * 10, dist3(bdecay, gen_pv) * 10,
         dist2(bdecay, gen_pv) * 10, bminus.p() / bminus.mass()))
    P('   its D0: pT %.2f, decays at x %.4f y %.4f z %.4f mm, %.1f um after the B decay (%.3f mm from the primary vertex)'
      % (d0.pt(), d0decay.x() * 10, d0decay.y() * 10, d0decay.z() * 10, dist3(d0decay, bdecay) * 1e4, dist3(d0decay, gen_pv) * 10))
    P('B+ (the bbar jet): pT %.2f eta %.3f, decays %.1f mm from the primary vertex (transverse %.1f mm)'
      % (bplus.pt(), bplus.eta(), dist3(bpdecay, gen_pv) * 10, dist2(bpdecay, gen_pv) * 10))
    P('the stable charged products of the B-:')
    for p in gps:
        if p.status() != 1 or p.charge() == 0:
            continue
        a = ancestors(p)
        if any(x.pdgId() == -521 for x in a):
            P('   %5d pT %6.2f eta %.3f phi %.3f' % (p.pdgId(), p.pt(), p.eta(), p.phi()))
    P('   and the K0S (neutral, decays in the tracker, made by Geant4)')

    P('')
    P('-- 0. The jets (%s, %d jets) and their flavour' % (PUPPI, len(jets)))
    P('   jet      pT    eta     phi  hadronFlavour partonFlavour  B hadrons C hadrons (ghosts)  signal')
    for i, j in enumerate(jets):
        fi = j.jetFlavourInfo()
        tag = 'b' if i == ij['b'] else 'bbar' if i == ij['bbar'] else ''
        P('   %d  %7.2f %6.3f %7.3f   %3d %3d   %d %d   %s' % (i, j.pt(), j.eta(), j.phi(), j.hadronFlavour(), j.partonFlavour(),
                                                         fi.getbHadrons().size(), fi.getcHadrons().size(), tag))
    P('   (the ghost hadrons are references to a product of the PAT job that is not stored: only their number is read)')
    P('   generator jets of the signal (ak4GenJets): b %.2f eta %.3f, bbar %.2f eta %.3f'
      % (sig['b'].pt(), sig['b'].eta(), sig['bbar'].pt(), sig['bbar'].eta()))

    # ------------------------------------------------------------------ step 1
    org = TrackOrigin(R, dump_path)
    ipti = E.get(IPTI, 'pfImpactParameterTagInfosBTag25')
    svti = E.get(SVTI, 'pfInclusiveSecondaryVertexFinderTagInfosBTag25')
    dfti = E.get(DFTI, 'pfDeepFlavourTagInfosBTag25')

    def ti_of(tis, j):
        for t in tis:
            tj = t.jet()
            if abs(tj.eta() - j.eta()) < 1e-3 and abs(tj.phi() - j.phi()) < 1e-3:
                return t
        return None

    P('')
    P('-- 1. Step 1: the tracks that miss the vertex (pfImpactParameterTagInfos)')
    P('   selection: pT > 1 GeV, >= 1 pixel hit, |IP_xy| < 0.2 cm, |dz| < 17 cm, chi2/ndof < 5, dR(jet) < 0.4 (params_25_BTag.txt)')
    for i, j in enumerate(jets):
        t = ti_of(ipti, j)
        P('   jet %d pT %.2f eta %.3f: %d tracks selected' % (i, j.pt(), j.eta(), t.selectedTracks().size() if t else -1))
    t = ti_of(ipti, bj)
    trk = t.selectedTracks()
    ipd = t.impactParameterData()
    rows = []
    for k in range(trk.size()):
        c = trk[k].get()
        d = ipd[k]
        o = org.of(c)
        dl = math.sqrt((d.closestToJetAxis.x() - pv.x()) ** 2 + (d.closestToJetAxis.y() - pv.y()) ** 2 +
                       (d.closestToJetAxis.z() - pv.z()) ** 2)
        vk = c.vertexRef().key()
        rows.append(dict(k=trk[k].key(), pt=c.pt(), eta=c.eta(), phi=c.phi(), q=c.charge(), pdg=c.pdgId(),
                         ip2=d.ip2d.value(), s2=d.ip2d.significance(), ip3=d.ip3d.value(), s3=d.ip3d.significance(),
                         dist=d.distanceToJetAxis.value(), dl=dl, vtx=vk, fromPV=c.fromPV(), dz=c.dz(), dxy=c.dxy(),
                         origin=o['text'], o=o['kind'], vx=c.vx(), vy=c.vy(), vz=c.vz(), px=c.px(), py=c.py(), pz=c.pz()))
    P('   our b jet: %d tracks selected (the jet as the tag info sees it: pT %.2f, the raw PUPPI jet)' % (len(rows), t.jet().pt()))
    P('   pT [GeV]  pdgId   IP2D [um] sig2D   IP3D [um]  sig3D   dist to axis [um]  decay length [mm]  vertex  dz [mm]  origin')
    for r in sorted(rows, key=lambda r: -r['s3']):
        P('   %6.2f %6d %10.1f %6.2f %10.1f %7.2f %10.1f %8.3f   %3d %8.2f   %s'
          % (r['pt'], r['pdg'], r['ip2'] * 1e4, r['s2'], r['ip3'] * 1e4, r['s3'], r['dist'] * 1e4, r['dl'] * 10, r['vtx'],
             r['dz'] * 10, r['origin']))
    good = [r for r in rows if abs(r['dist']) < 0.07 and r['dl'] < 5.0]
    s3 = sorted((r['s3'] for r in good), reverse=True)
    tche = s3[1] if len(s3) > 1 else -100
    P('   tracks with |distance to the jet axis| < 0.07 cm and decay length < 5 cm (the cuts of the track counting): %d' % len(good))
    P('   their 3D significances in decreasing order: %s' % ' '.join('%.2f' % x for x in s3))
    P('   track counting (the second largest): %.4f by hand on the packed candidates; stored %.4f (pfTrackCountingHighEffBJetTagsPuppi of the PAT job, on the PF candidates of RECO, before the packing); slimmedJets (CHS) %.4f'
      % (tche, disc(bj, 'pfTrackCountingHighEffBJetTags'), disc(chs[ours(chs)['b']], 'pfTrackCountingHighEffBJetTags')))
    P('   jet probability (pfJetProbabilityBJetTags) %.4f, jet B probability %.4f (stored; they need the track-probability calibration of the global tag)'
      % (disc(bj, 'pfJetProbabilityBJetTags'), disc(bj, 'pfJetBProbabilityBJetTags')))
    # all charged constituents of the jet and why the others were not selected
    nch = 0
    reasons = {}
    sel = set(r['k'] for r in rows)
    chrows = []
    for k in range(bj.numberOfDaughters()):
        dp = bj.daughterPtr(k)
        c = dp.get()
        if c.charge() == 0:
            continue
        nch += 1
        o = org.of(c)
        why = 'selected' if dp.key() in sel else ('pT < 1 GeV' if c.pt() < 1 else 'no track details' if not c.hasTrackDetails()
                                                    else 'no pixel hit' if c.numberOfPixelHits() < 1 else
                                                    '|IP_xy| > 0.2 cm' if abs(c.dxy()) > 0.2 else 'other cut')
        reasons[why] = reasons.get(why, 0) + 1
        chrows.append((c.pt(), c.pdgId(), why, o['text'], c.puppiWeight()))
    P('   charged constituents of the b jet: %d; %s' % (nch, ', '.join('%s %d' % kv for kv in sorted(reasons.items()))))
    for pt, pdg, why, lab, w in sorted(chrows, reverse=True):
        P('      pT %6.2f pdgId %5d PUPPI weight %.2f  %-12s %s' % (pt, pdg, w, why, lab))
    tb = ti_of(ipti, bbj)
    P('   our bbar jet (eta %.3f): %d tracks selected (beyond the tracker, |eta| > 2.5)' % (bbj.eta(), tb.selectedTracks().size() if tb else -1))

    # ------------------------------------------------------------------ step 2
    P('')
    P('-- 2. Step 2: the secondary vertices')
    ivf = R.get('vector<reco::VertexCompositePtrCandidate>', 'inclusiveCandidateSecondaryVertices')
    slim = E.get('vector<reco::VertexCompositePtrCandidate>', 'slimmedSecondaryVertices')
    ks = E.get('vector<reco::VertexCompositePtrCandidate>', 'slimmedKshortVertices')
    P('   inclusiveCandidateSecondaryVertices (RECO): %d; slimmedSecondaryVertices (MiniAOD): %d; slimmedKshortVertices %d'
      % (len(ivf), len(slim), len(ks)))
    inb = [s for s in slim if dr(s.eta(), s.phi(), bj.eta(), bj.phi()) < 0.4]
    P('   slimmed secondary vertices within dR 0.4 of the b jet: %d' % len(inb))
    svrows = []
    for s in slim:
        d3 = math.sqrt((s.vx() - pv.x()) ** 2 + (s.vy() - pv.y()) ** 2 + (s.vz() - pv.z()) ** 2)
        P('      SV x %.3f y %.3f z %.3f mm: %d tracks, mass %.3f GeV, pT %.2f, eta %.3f phi %.3f, %.3f mm from the PV, dR to the b jet %.2f'
          % (s.vx() * 10, s.vy() * 10, s.vz() * 10, s.numberOfSourceCandidatePtrs(), s.mass(), s.pt(), s.eta(), s.phi(), d3 * 10,
             dr(s.eta(), s.phi(), bj.eta(), bj.phi())))
    sti = ti_of(svti, bj)
    P('   the vertices of the b jet in pfInclusiveSecondaryVertexFinderTagInfos: %d' % sti.nVertices())
    for k in range(sti.nVertices()):
        s = sti.secondaryVertex(k)
        f3, f2 = sti.flightDistance(k), sti.flightDistance(k, 2)
        dirv = ROOT.Math.XYZVector(s.vx() - pv.x(), s.vy() - pv.y(), s.vz() - pv.z())
        cosang = (dirv.x() * s.px() + dirv.y() * s.py() + dirv.z() * s.pz()) / (math.sqrt(dirv.Mag2()) * s.p())
        P('   SV %d: x %.3f y %.3f z %.3f mm; %d tracks, mass %.3f GeV, pT %.2f GeV (%.0f%% of the jet pT %.2f), chi2 %.2f ndof %.2f'
          % (k, s.vx() * 10, s.vy() * 10, s.vz() * 10, s.numberOfSourceCandidatePtrs(), s.mass(), s.pt(), 100 * s.pt() / bj.pt(),
             bj.pt(), s.vertexChi2(), s.vertexNdof()))
        P('        flight distance 3D %.3f mm (significance %.2f), 2D %.3f mm (significance %.2f); cos(flight, momentum) %.4f'
          % (f3.value() * 10, f3.significance(), f2.value() * 10, f2.significance(), cosang))
        P('        against the truth: B- decay vertex %.3f mm away (3D flight of the B- %.3f mm), D0 decay vertex %.3f mm away'
          % (dist3(ROOT.Math.XYZPoint(s.vx(), s.vy(), s.vz()), bdecay) * 10, dist3(bdecay, gen_pv) * 10,
             dist3(ROOT.Math.XYZPoint(s.vx(), s.vy(), s.vz()), d0decay) * 10))
        for m in range(s.numberOfSourceCandidatePtrs()):
            cp = s.daughterPtr(m)
            c = cp.get()
            o = org.of(c)
            P('        track pT %6.2f pdgId %5d  dxy %.1f um dz %.1f um  %s' % (c.pt(), c.pdgId(), c.dxy() * 1e4, c.dz() * 1e4,
                                                                         o['text']))
            svrows.append((k, cp.key()))
        sv_pt, sv_m, sv_n = s.pt(), s.mass(), s.numberOfSourceCandidatePtrs()
        sv_x, sv_y, sv_z, sv_f3, sv_s3 = s.vx(), s.vy(), s.vz(), f3.value(), f3.significance()
    near_ks = [v for v in ks if dr(v.eta(), v.phi(), bj.eta(), bj.phi()) < 0.4]
    for v in near_ks:
        P('   K0S vertex in the b jet (slimmedKshortVertices): x %.2f y %.2f z %.2f mm, %.1f mm from the PV, mass %.4f GeV, pT %.2f'
          % (v.vx() * 10, v.vy() * 10, v.vz() * 10, math.sqrt((v.vx() - pv.x()) ** 2 + (v.vy() - pv.y()) ** 2 + (v.vz() - pv.z()) ** 2) * 10,
             v.mass(), v.pt()))
    if not near_ks:
        P('   no K0S vertex of slimmedKshortVertices within dR 0.4 of the b jet')

    # ------------------------------------------------------------------ step 3
    P('')
    P('-- 3. Step 3: the networks')
    fi = ti_of(dfti, bj).features()
    P('   DeepJet (pfDeepFlavourTagInfos) of the b jet: jet pT %.2f eta %.3f; %d charged candidates (of at most 25), %d neutral (25), %d secondary vertices (4), npv %d'
      % (fi.jet_features.pt, fi.jet_features.eta, fi.c_pf_features.size(), fi.n_pf_features.size(), fi.sv_features.size(), fi.npv))
    P('   charged: pT ratio, dR, 2D IP [um] and significance, 3D IP [um] and significance, distance to the jet axis [um], vertex association, PUPPI weight')
    for c in fi.c_pf_features:
        P('      %.3f %.3f %8.1f %7.2f %8.1f %7.2f %8.1f %d %.2f' % (c.btagPf_trackPtRatio, c.btagPf_trackDeltaR,
                                                             c.btagPf_trackSip2dVal * 1e4, c.btagPf_trackSip2dSig,
                                                             c.btagPf_trackSip3dVal * 1e4, c.btagPf_trackSip3dSig,
                                                             c.btagPf_trackJetDistVal * 1e4, c.vtx_ass, c.puppiw))
    P('   neutral: pT ratio, dR, is a photon, HCAL fraction, PUPPI weight')
    for c in fi.n_pf_features:
        P('      %.3f %.3f %d %.2f %.2f' % (c.ptrel, c.deltaR, c.isGamma, c.hadFrac, c.puppiw))
    P('   secondary vertices: pT, mass, tracks, 3D flight [mm] and significance, 2D flight [mm] and significance')
    for s in fi.sv_features:
        P('      %.2f %.3f %d %.3f %.2f %.3f %.2f' % (s.pt, s.mass, s.ntracks, s.d3d * 10, s.d3dsig, s.dxy * 10, s.dxysig))
    for name, j in (('b', bj), ('bbar', bbj)):
        P('   the %s jet (pT %.2f eta %.3f):' % (name, j.pt(), j.eta()))
        for tag, pre, bcl, ccl, lcl in TAGGERS:
            allc = bcl + ccl + lcl
            vals = ['%s %.4f' % (c, disc(j, '%s:%s' % (pre, c))) for c in allc]
            P('      %-8s %s' % (tag, ', '.join(vals)))
        vals = ['%s %.4f' % (c, disc(j, 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags:%s' % c)) for c in ('probq', 'probg')]
        P('      %-8s %s' % ('PNetFwd', ', '.join(vals)))
        vals = ['%s %.4f' % (c, disc(j, 'pfUnifiedParticleTransformerAK4V1JetTags:%s' % c)) for c in ('probb', 'probbb', 'problepb', 'probc')]
        P('      %-8s %s' % ('UParTV1', ', '.join(vals)))
        vals = ['%s %.4f' % (c, disc(j, 'pfDeepCSVJetTags:%s' % c)) for c in ('probb', 'probbb', 'probc', 'probudsg')]
        P('      %-8s %s' % ('DeepCSV', ', '.join(vals)))
        lept = [(c, disc(j, 'pfUnifiedParticleTransformerAK4JetTags:%s' % c)) for c in ('probele', 'probmu')]
        P('      UParT lepton classes: %s' % ', '.join('%s %.4f' % x for x in lept))
    # the scores made again against those of the PAT job
    names = ['pfDeepFlavourJetTags:%s' % c for c in ('probb', 'probbb', 'problepb', 'probc', 'probuds', 'probg')] + \
            ['pfUnifiedParticleTransformerAK4JetTags:%s' % c for c in ('probb', 'probbb', 'problepb', 'probc', 'probg', 'ptcorr', 'ptnu')]
    worst = (0, '', '')
    for jr in remade:
        js = min(jets, key=lambda x: dr(x.eta(), x.phi(), jr.eta(), jr.phi()))
        for n in names:
            d = abs(disc(jr, n) - disc(js, n))
            if d > worst[0]:
                worst = (d, n, '%.2f' % js.pt())
    P('   the scores made again by btagInfos_25_BTag_cfg.py against those of the PAT job, %d jets: largest difference %.4f (%s, jet %s GeV)'
      % (len(remade), worst[0], worst[1], worst[2]))
    jr = min(remade, key=lambda x: dr(x.eta(), x.phi(), bj.eta(), bj.phi()))
    P('   b jet: DeepJet probb %.4f (stored %.4f), UParT probb %.4f (stored %.4f), UParT probc %.4f (stored %.4f)'
      % (disc(jr, 'pfDeepFlavourJetTags:probb'), disc(bj, 'pfDeepFlavourJetTags:probb'),
         disc(jr, 'pfUnifiedParticleTransformerAK4JetTags:probb'), disc(bj, 'pfUnifiedParticleTransformerAK4JetTags:probb'),
         disc(jr, 'pfUnifiedParticleTransformerAK4JetTags:probc'), disc(bj, 'pfUnifiedParticleTransformerAK4JetTags:probc')))

    # ------------------------------------------------------------------ step 4
    P('')
    P('-- 4. Step 4: the decision: the discriminators of every jet of %s' % PUPPI)
    P('   jet     pT    eta  hadFl | DeepJet b+bb+lepb | PNet BvsAll CvsB CvsL | UParT BvsAll CvsB CvsL | UParT V1 BvsAll')
    jrows = []
    for i, j in enumerate(jets):
        dj = sum(disc(j, 'pfDeepFlavourJetTags:%s' % c) for c in ('probb', 'probbb', 'problepb'))
        pn = [disc(j, 'pfParticleNetFromMiniAODAK4PuppiCentralDiscriminatorsJetTags:%s' % c) for c in ('BvsAll', 'CvsB', 'CvsL')]
        up = [disc(j, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:%s' % c) for c in ('BvsAll', 'CvsB', 'CvsL')]
        v1 = disc(j, 'pfUnifiedParticleTransformerAK4V1DiscriminatorsJetTags:BvsAll')
        tag = 'b' if i == ij['b'] else 'bbar' if i == ij['bbar'] else ''
        P('   %d %7.2f %6.3f %3d | %.4f | %7.4f %7.4f %7.4f | %7.4f %7.4f %7.4f | %7.4f  %s'
          % (i, j.pt(), j.eta(), j.hadronFlavour(), dj, pn[0], pn[1], pn[2], up[0], up[1], up[2], v1, tag))
        jrows.append((i, j.pt(), j.eta(), j.phi(), j.hadronFlavour(), dj, up[0], pn[0], tag))
    ub = [disc(bj, 'pfUnifiedParticleTransformerAK4JetTags:%s' % c) for c in ('probb', 'probbb', 'problepb', 'probc', 'probu', 'probd', 'probs', 'probg')]
    P('   UParT BvsAll by hand for the b jet: (b + bb + lepb) / (b + bb + lepb + c + u + d + s + g) = %.4f / %.4f = %.4f (stored %.4f)'
      % (sum(ub[:3]), sum(ub), sum(ub[:3]) / sum(ub), disc(bj, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll')))
    P('   UParT CvsB by hand: c / (c + b + bb + lepb) = %.4f (stored %.4f); CvsL: c / (c + u + d + s + g) = %.4f (stored %.4f)'
      % (ub[3] / (ub[3] + sum(ub[:3])), disc(bj, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:CvsB'),
         ub[3] / (ub[3] + sum(ub[4:])), disc(bj, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:CvsL')))
    P('   CHS jets (slimmedJets, %d): ParticleNet CHS BvsAll, DeepCSV b+bb, track counting' % len(chs))
    for i, j in enumerate(chs):
        P('      %d %7.2f %6.3f hadFl %d | PNet CHS BvsAll %7.4f | DeepCSV %7.4f | TCHE %8.3f' % (
            i, j.pt(), j.eta(), j.hadronFlavour(),
            disc(j, 'pfParticleNetFromMiniAODAK4CHSCentralDiscriminatorsJetTags:BvsAll'),
            disc(j, 'pfDeepCSVJetTags:probb') + disc(j, 'pfDeepCSVJetTags:probbb'), disc(j, 'pfTrackCountingHighEffBJetTags')))

    # ------------------------------------------------------------------ ledger
    q_tracks = sum(r['pt'] for r in rows)
    q_disp = sum(r['pt'] for r in rows if r['s3'] > 3 and abs(r['dist']) < 0.07)
    ch_pt = sum(bj.daughter(k).pt() for k in range(bj.numberOfDaughters()) if bj.daughter(k).charge() != 0)
    raw = bj.correctedJet('Uncorrected')
    L = []
    L.append('== ledger_25_BTag: the b tagging of the event 1:1:1 (slimmedJetsPuppi of the MiniAOD of chapter 24)')
    L.append('')
    L.append('-- 1. Energy: b tagging adds and removes nothing; the jets keep the energy of chapter 24 [GeV]')
    L.append('   jet    E (24)    E (25)    pT (24)   pT (25)')
    for name, j in (('b', bj), ('bbar', bbj)):
        jr = min(remade, key=lambda x: dr(x.eta(), x.phi(), j.eta(), j.phi()))
        L.append('   %-5s %8.2f %8.2f %8.2f %8.2f' % (name, j.energy(), jr.energy(), j.pt(), jr.pt()))
    L.append('   what the stage made of the b jet (raw PUPPI pT %.2f): charged constituents %.2f GeV of pT (%.0f%%); selected tracks %d, %.2f GeV;'
             % (raw.pt(), ch_pt, 100 * ch_pt / raw.pt(), len(rows), q_tracks))
    L.append('      displaced (3D significance > 3, near the axis) %d tracks, %.2f GeV; secondary vertex: %d tracks, %.2f GeV (%.0f%% of the raw pT), mass %.3f GeV'
             % (sum(1 for r in rows if r['s3'] > 3 and abs(r['dist']) < 0.07), q_disp, sv_n, sv_pt, 100 * sv_pt / raw.pt(), sv_m))
    L.append('')
    L.append('-- 2. Decision: the scores of our two jets and their truth flavour')
    for name, j in (('b', bj), ('bbar', bbj)):
        L.append('   %-4s pT %.2f eta %.3f hadronFlavour %d partonFlavour %d | DeepJet b %.4f | PNet BvsAll %.4f | UParT BvsAll %.4f CvsB %.4f | UParT V1 BvsAll %.4f | PNet forward q %.4f g %.4f'
                 % (name, j.pt(), j.eta(), j.hadronFlavour(), j.partonFlavour(),
                    sum(disc(j, 'pfDeepFlavourJetTags:%s' % c) for c in ('probb', 'probbb', 'problepb')),
                    disc(j, 'pfParticleNetFromMiniAODAK4PuppiCentralDiscriminatorsJetTags:BvsAll'),
                    disc(j, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll'),
                    disc(j, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:CvsB'),
                    disc(j, 'pfUnifiedParticleTransformerAK4V1DiscriminatorsJetTags:BvsAll'),
                    disc(j, 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags:probq'),
                    disc(j, 'pfParticleNetFromMiniAODAK4PuppiForwardJetTags:probg')))
    L.append('## ledger b_uparT_bvsall=%.4f b_deepjet=%.4f sv_mass=%.3f sv_flight_mm=%.3f'
             % (disc(bj, 'pfUnifiedParticleTransformerAK4DiscriminatorsJetTags:BvsAll'),
                sum(disc(bj, 'pfDeepFlavourJetTags:%s' % c) for c in ('probb', 'probbb', 'problepb')), sv_m, sv_f3 * 10))
    with open(ledger_path, 'w') as F:
        F.write('\n'.join(L) + '\n')

    # ------------------------------------------------------------------ table for the pages
    with open(table_path, 'w') as F:
        F.write('# tracks_25_BTag: the table of btagPages_25_BTag.py (cm, GeV)\n')
        F.write('PV %.5f %.5f %.5f\n' % (pv.x(), pv.y(), pv.z()))
        F.write('GPV %.5f %.5f %.5f\n' % (gen_pv.x(), gen_pv.y(), gen_pv.z()))
        F.write('BDEC %.5f %.5f %.5f\n' % (bdecay.x(), bdecay.y(), bdecay.z()))
        F.write('DDEC %.5f %.5f %.5f\n' % (d0decay.x(), d0decay.y(), d0decay.z()))
        F.write('SV %.5f %.5f %.5f %.3f %.3f %.3f %d\n' % (sv_x, sv_y, sv_z, sv_m, sv_pt, sv_f3, sv_n))
        insv = set(k for _, k in svrows)
        for r in rows:
            F.write('T %d %.4f %.4f %.4f %d %d %.6f %.3f %.6f %.3f %.6f %.4f %.6f %.6f %.6f %.5f %.5f %.5f %d %d %s\n' % (
                r['k'], r['pt'], r['eta'], r['phi'], r['q'], r['pdg'], r['ip2'], r['s2'], r['ip3'], r['s3'], r['dist'],
                r['dl'], r['vx'], r['vy'], r['vz'], r['px'], r['py'], r['pz'], r['vtx'], 1 if r['k'] in insv else 0,
                r['o']))
        for (i, pt, eta, phi, hf, dj, up, pn, tag) in jrows:
            F.write('J %d %.3f %.4f %.4f %d %.4f %.4f %.4f %s\n' % (i, pt, eta, phi, hf, dj, up, pn, tag or '-'))
        for s in slim:
            F.write('S %.5f %.5f %.5f %.4f %.4f %.3f %.3f %d\n' % (s.vx(), s.vy(), s.vz(), s.eta(), s.phi(), s.pt(), s.mass(),
                                                                s.numberOfSourceCandidatePtrs()))
        for k in range(bj.numberOfDaughters()):
            c = bj.daughter(k)
            F.write('C %.3f %.4f %.4f %d %d\n' % (c.pt(), c.eta(), c.phi(), c.charge(), c.pdgId()))
        for name, j in (('b', bj), ('bbar', bbj)):
            F.write('SC %s %s\n' % (name, ' '.join('%.4f' % disc(j, '%s:%s' % (pre, c)) for _, pre, bcl, ccl, lcl in TAGGERS
                                                   for c in bcl + ccl + lcl)))
        F.write('SCN %s\n' % ' '.join('%s:%s' % (tag, c) for tag, _, bcl, ccl, lcl in TAGGERS for c in bcl + ccl + lcl))
        F.write('GJ b %.3f %.4f %.4f\nGJ bbar %.3f %.4f %.4f\n' % (sig['b'].pt(), sig['b'].eta(), sig['b'].phi(),
                                                              sig['bbar'].pt(), sig['bbar'].eta(), sig['bbar'].phi()))
    print('\n'.join(out))


if __name__ == '__main__':
    main()
