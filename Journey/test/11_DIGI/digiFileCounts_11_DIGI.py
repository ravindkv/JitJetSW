#!/usr/bin/env python3
# digiFileCounts_11_DIGI.py: the counts of the three DIGI files of chapter 11 that the analyzers do not print (companion,
# section 4.5; on test/11_DIGI/out2024/ the 2024 numbers of section 4.9): the PileupSummaryInfo per bunch crossing, the
# calorimeter frames the front-ends hold (every channel: simEcalUnsuppressedDigis, simHcalUnsuppressedDigis) with the
# pedestal and noise of their first samples, the TrackingParticles of mix:MergedTrackTruth split by origin (signal,
# in-time pileup, early, late). What the readout keeps of the frames after the Level-1 accept (the ECAL selective
# readout, the HCAL zero suppression) is counted in chapter 13 (test/13_FED/readout_13_FED.py).
#   python3 11_DIGI/digiFileCounts_11_DIGI.py <out dir> [pileup event run:lumi:event, default 1:1:747 = SKIP + 1]
import sys, os, ROOT
from collections import Counter
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True)
ROOT.gInterpreter.Declare(r'''
#include "DataFormats/EcalDigi/interface/EcalDigiCollections.h"
#include "DataFormats/HcalDigi/interface/HcalDigiCollections.h"
#include <cmath>
// n, mean and rms of the first nped samples of every frame (gain 12 counts; frames that switched gain are skipped)
std::vector<double> jjPed(const EcalDigiCollection& c, int nped) {
  double s = 0, s2 = 0; long n = 0;
  for (unsigned i = 0; i < c.size(); ++i) {
    EcalDataFrame f(c[i]);
    for (int j = 0; j < nped && j < f.size(); ++j) { if (f.sample(j).gainId() != 1) continue; double a = f.sample(j).adc(); s += a; s2 += a * a; ++n; } }
  double m = n ? s / n : 0;
  return {double(c.size()), m, n ? std::sqrt(s2 / n - m * m) : 0.};
}
std::vector<double> jjPedES(const ESDigiCollection& c) {
  double s = 0, s2 = 0; long n = 0;
  for (unsigned i = 0; i < c.size(); ++i) { ESDataFrame f(c[i]); double a = f.sample(0).adc(); s += a; s2 += a * a; ++n; }
  double m = n ? s / n : 0;
  return {double(c.size()), m, n ? std::sqrt(s2 / n - m * m) : 0.};
}
''')
out = sys.argv[1]
pu_event = tuple(int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '1:1:747').split(':'))
cases = [(c, ev) for c, ev in (('signal', (1, 1, 1)), ('pileup', pu_event), ('mixed', (1, 1, 1)))
         if os.path.exists(os.path.join(out, 'step3_DIGI_%s_11_DIGI.root' % c))]
H = lambda t: Handle(t)
hpu = H('std::vector<PileupSummaryInfo>')
hq11, hq10, hho = H('HcalDataFrameContainer<QIE11DataFrame>'), H('HcalDataFrameContainer<QIE10DataFrame>'), H('edm::SortedCollection<HODataFrame,edm::StrictWeakOrdering<HODataFrame> >')
hebd, heed, hes = H('EBDigiCollection'), H('EEDigiCollection'), H('ESDigiCollection')
htp = H('std::vector<TrackingParticle>')
for case, evid in cases:
    for e in Events(os.path.join(out, 'step3_DIGI_%s_11_DIGI.root' % case)):
        a = e.eventAuxiliary()
        if (a.run(), a.luminosityBlock(), a.event()) != evid:
            continue
        print('== %s run %d event %d' % (case, a.run(), a.event()))
        e.getByLabel('addPileupInfo', hpu)
        pus = [(p.getBunchCrossing(), p.getPU_NumInteractions(), p.getTrueNumInteractions()) for p in hpu.product()]
        print('  pileup per bx (bx:n): %s; sum %d' % (' '.join('%d:%d' % (b, n) for b, n, t in pus), sum(n for b, n, t in pus)))
        e.getByLabel(('simEcalUnsuppressedDigis', ''), hebd); e.getByLabel(('simEcalUnsuppressedDigis', ''), heed)
        e.getByLabel(('simEcalUnsuppressedDigis', ''), hes)
        row = []
        for name, h, f in (('EB', hebd, lambda c: ROOT.jjPed(c, 3)), ('EE', heed, lambda c: ROOT.jjPed(c, 3)), ('ES', hes, ROOT.jjPedES)):
            if h.isValid():
                n, m, r = list(f(h.product()))
                if name == 'ES':   # one sample per strip, and the pedestals differ from strip to strip: a spread, not a noise
                    row.append('%s %d (sample 1: mean %.1f, spread over the strips %.2f ADC)' % (name, n, m, r))
                else:
                    row.append('%s %d (pedestal %.1f, noise %.2f ADC)' % (name, n, m, r))
        print('  ECAL frames held by the front-ends (every crystal; ES: the strips with a hit and the noisy ones; first three samples at gain 12): %s' % ', '.join(row))
        lab = 'simHcalUnsuppressedDigis'
        e.getByLabel((lab, 'HBHEQIE11DigiCollection'), hq11); e.getByLabel((lab, 'HFQIE10DigiCollection'), hq10); e.getByLabel(lab, hho)
        print('  HCAL frames held by the front-ends (every channel): HBHE(QIE11) %d, HF(QIE10) %d, HO %d' % (
            hq11.product().size(), hq10.product().size(), hho.product().size() if hho.isValid() else -1))
        e.getByLabel(('mix', 'MergedTrackTruth'), htp)
        c = Counter()
        for tp in htp.product():
            ei = tp.eventId()
            c['signal' if (ei.bunchCrossing() == 0 and ei.event() == 0) else ('in-time pileup' if ei.bunchCrossing() == 0 else ('early' if ei.bunchCrossing() < 0 else 'late'))] += 1
        print('  TrackingParticles (mix:MergedTrackTruth): %d (signal %d, in-time pileup %d, out-of-time %d: early %d, late %d)' % (
            htp.product().size(), c['signal'], c['in-time pileup'], c['early'] + c['late'], c['early'], c['late']))
