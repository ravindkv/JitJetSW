"""recoCommon.py: what the FWLite scripts of the reconstruction chapters (15_CaloHit .. 19_PFCluster) share.

- the event of the book in the RECO file of chapter 15 (FWLite), and its products by label
- the trees of plugins/RecoDump.cc (test/common/recoDump_cfg.py), as lists of rows
- the two jets of the signal: the ak4GenJets nearest to the b and the bbar quark of the hard process (chapter 07)
- delta phi, delta R, transverse energy from a cell position
Run under cmsenv; the scripts are started by the run_<chapter>.sh of their chapter.
"""
import math
import os
import sys

import ROOT

ROOT.gROOT.SetBatch(True)
ROOT.gErrorIgnoreLevel = ROOT.kError
from DataFormats.FWLite import Events, Handle  # noqa: E402

JOURNEY = os.path.join(os.environ.get('CMSSW_BASE', ''), 'src', 'JitJetSW', 'Journey')
RECO_FILE = os.path.join(JOURNEY, 'test', '15_CaloHit', 'out', 'step7_RECO_15_CaloHit.root')

# subdetector codes of the tree 'cells' (RecoDump.cc)
CALO = {1: 'EB', 2: 'EE', 3: 'ES', 4: 'HB', 5: 'HE', 6: 'HF', 7: 'HO'}
# subdetector codes of the trees 'tkcl', 'trkhit' (DetId::subdetId of the tracker)
TRACKER = {1: 'PXB', 2: 'PXF', 3: 'TIB', 4: 'TID', 5: 'TOB', 6: 'TEC'}


def dphi(a, b):
    d = a - b
    while d > math.pi:
        d -= 2 * math.pi
    while d <= -math.pi:
        d += 2 * math.pi
    return d


def dr(eta1, phi1, eta2, phi2):
    return math.hypot(eta1 - eta2, dphi(phi1, phi2))


def et(energy, eta):
    return energy / math.cosh(eta)


class Event:
    """The one event of the book (run:lumi:event) of a FWLite file; get(type, label) returns the product or None."""

    def __init__(self, path=RECO_FILE, event='1:1:1'):
        run, lumi, evt = (int(x) for x in event.split(':'))
        self.events = Events(path)
        self.ev = None
        for e in self.events:
            a = e.eventAuxiliary()
            if (a.run(), a.luminosityBlock(), a.event()) == (run, lumi, evt):
                self.ev = e
                break
        if self.ev is None:
            sys.exit('event %s not found in %s' % (event, path))
        self._handles = {}

    def get(self, type_, label):
        key = (type_, label)
        if key not in self._handles:
            self._handles[key] = Handle(type_)
        h = self._handles[key]
        self.ev.getByLabel(label, h)
        return h.product() if h.isValid() else None


def signal_jets(ev):
    """The generator jets of the b and the bbar of the hard process: {'b': jet, 'bbar': jet} (ak4GenJets, chapter 07)."""
    gps = ev.get('vector<reco::GenParticle>', 'genParticles')
    jets = ev.get('vector<reco::GenJet>', 'ak4GenJets')
    quarks = {}
    for p in gps:
        if abs(p.pdgId()) == 5 and p.status() == 23:  # the outgoing b and bbar of the hard process (Pythia 8 status 23)
            quarks['b' if p.pdgId() == 5 else 'bbar'] = p
    out = {}
    for name, q in quarks.items():
        best = min(jets, key=lambda j: dr(j.eta(), j.phi(), q.eta(), q.phi()))
        out[name] = best
    return out


def visible_pt(jet):
    """The pT of a generator jet without its neutrinos (the 'visible' pT of the earlier chapters)."""
    px = py = 0.0
    for i in range(jet.numberOfDaughters()):
        d = jet.daughter(i)
        if abs(d.pdgId()) in (12, 14, 16):
            continue
        px += d.px()
        py += d.py()
    return math.hypot(px, py)


def tree_rows(path, name, folder='recoDump'):
    """All rows of a tree of the dump file, as a list of dicts (arrays as lists)."""
    f = ROOT.TFile.Open(path)
    t = f.Get('%s/%s' % (folder, name))
    if not t:
        f.Close()
        return []
    branches = [b.GetName() for b in t.GetListOfBranches()]
    rows = []
    for entry in t:
        row = {}
        for b in branches:
            v = getattr(entry, b)
            if hasattr(v, '__len__') and not isinstance(v, str):
                row[b] = [float(x) for x in v]
            else:
                row[b] = v
        rows.append(row)
    f.Close()
    return rows


def sources(path, folder='recoDump'):
    f = ROOT.TFile.Open(path)
    s = f.Get('%s/sources' % folder).GetTitle()
    f.Close()
    return s
