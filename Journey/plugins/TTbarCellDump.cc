// TTbarCellDump: the calorimeter cells of the TTbar journey (chapter 30_TTbar) at the stops where the event is made of
// cells and not of particles or jets, as a flat tree of (cell, eta, phi, energy in GeV) that test/30_TTbar clusters into
// anti-kT jets with fastjet. One job per stop and file, the kind of cells chosen by the collections configured:
//   sim       10_SIM   the Geant4 PCaloHits (EB, EE, HCAL), summed per cell, in the energy the detector is calibrated to:
//                      ECAL as deposited (the crystals are the whole calorimeter), HB/HE x samplingFactor, HF / samplingFactor
//                      (the factors of the HCAL digitiser, hcalSimParameters of the era: HcalSimParameters, HFSimParameters);
//                      the HCAL ids of the simulation relabelled to HcalDetId (HcalHitRelabeller, as SimAnalyzer)
//   digi      11_DIGI  the front-end frames (simEcalUnsuppressedDigis, simHcalUnsuppressedDigis), and
//   readout   13_FED   the frames written after the selective readout and the zero suppression (simEcalDigis, simHcalDigis),
//                      both with the simplest amplitude ("method 0"): ECAL the sample at the nominal peak (PEAKSAMPLE) minus
//                      the pedestal of its gain, times the gain ratio, EcalADCToGeVConstant, the intercalibration and the
//                      laser correction at the time of the event (the constants of the RECO rec-hits); HCAL the charge of the
//                      time slice of the crossing and the next one (QIE11, HB/HE) or of the crossing alone (QIE10, HF), in
//                      fC (HcalCoderDb) minus the pedestal of its capacitor (HB/HE: the effective pedestal of MAHI),
//                      times respcorrgain (HcalDbService)
//   rechit    15_CaloHit the offline rec-hits (ecalRecHit, hbhereco, hfreco): multifit and MAHI, as reconstructed
// Every row also carries the particle-flow rec-hit threshold of the cell (EcalPFRecHitThresholds, HcalPFCuts noise), the
// cut that 30_TTbar applies to the noisy stops (digi, readout, rechit). HO and the preshower are left out: neither enters a
// particle-flow jet of 2025 (HO is not in the PF jets, the preshower energy is part of the ECAL cluster calibration).
// Tree "cells": event, kind (0 sim, 1 digi, 2 readout, 3 rechit), sub (1 EB, 2 EE, 3 HB, 4 HE, 5 HF), detid, ieta, iphi,
// depth, eta, phi (of the cell centre, CaloGeometry), e (GeV), raw (summed hit energy / amplitude in ADC or fC), thr (GeV).
#include <cmath>
#include <map>
#include <string>
#include <vector>

#include "CalibCalorimetry/EcalLaserCorrection/interface/EcalLaserDbRecord.h"
#include "CalibCalorimetry/EcalLaserCorrection/interface/EcalLaserDbService.h"
#include "CalibFormats/CaloObjects/interface/CaloSamples.h"
#include "CalibFormats/HcalObjects/interface/HcalCoderDb.h"
#include "CalibFormats/HcalObjects/interface/HcalDbRecord.h"
#include "CalibFormats/HcalObjects/interface/HcalDbService.h"
#include "CommonTools/UtilAlgos/interface/TFileService.h"
#include "CondFormats/DataRecord/interface/EcalADCToGeVConstantRcd.h"
#include "CondFormats/DataRecord/interface/EcalGainRatiosRcd.h"
#include "CondFormats/DataRecord/interface/EcalIntercalibConstantsRcd.h"
#include "CondFormats/DataRecord/interface/EcalPFRecHitThresholdsRcd.h"
#include "CondFormats/DataRecord/interface/EcalPedestalsRcd.h"
#include "CondFormats/DataRecord/interface/HcalPFCutsRcd.h"
#include "CondFormats/EcalObjects/interface/EcalADCToGeVConstant.h"
#include "CondFormats/EcalObjects/interface/EcalGainRatios.h"
#include "CondFormats/EcalObjects/interface/EcalIntercalibConstants.h"
#include "CondFormats/EcalObjects/interface/EcalPFRecHitThresholds.h"
#include "CondFormats/EcalObjects/interface/EcalPedestals.h"
#include "CondFormats/HcalObjects/interface/HcalPFCuts.h"
#include "DataFormats/EcalDetId/interface/EBDetId.h"
#include "DataFormats/EcalDetId/interface/EEDetId.h"
#include "DataFormats/EcalDigi/interface/EcalDigiCollections.h"
#include "DataFormats/EcalRecHit/interface/EcalRecHitCollections.h"
#include "DataFormats/HcalDetId/interface/HcalDetId.h"
#include "DataFormats/HcalDigi/interface/HcalDigiCollections.h"
#include "DataFormats/HcalRecHit/interface/HcalRecHitCollections.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ServiceRegistry/interface/Service.h"
#include "FWCore/Utilities/interface/ESGetToken.h"
#include "FWCore/Utilities/interface/InputTag.h"
#include "Geometry/CaloGeometry/interface/CaloCellGeometry.h"
#include "Geometry/CaloGeometry/interface/CaloGeometry.h"
#include "Geometry/CaloGeometry/interface/CaloSubdetectorGeometry.h"
#include "Geometry/HcalCommonData/interface/HcalDDDRecConstants.h"
#include "Geometry/HcalCommonData/interface/HcalHitRelabeller.h"
#include "Geometry/Records/interface/CaloGeometryRecord.h"
#include "Geometry/Records/interface/HcalRecNumberingRecord.h"
#include "SimDataFormats/CaloHit/interface/PCaloHit.h"
#include "SimDataFormats/CaloHit/interface/PCaloHitContainer.h"
#include "TTree.h"

namespace {
  enum Sub { kEB = 1, kEE = 2, kHB = 3, kHE = 4, kHF = 5 };
  enum Kind { kSim = 0, kDigi = 1, kReadout = 2, kRecHit = 3 };
  edm::InputTag tag(const edm::ParameterSet& ps, const char* name) {
    return ps.getUntrackedParameter<edm::InputTag>(name, edm::InputTag());
  }
}  // namespace

class TTbarCellDump : public edm::one::EDAnalyzer<edm::one::SharedResources> {
public:
  explicit TTbarCellDump(const edm::ParameterSet&);
  void analyze(const edm::Event&, const edm::EventSetup&) override;

private:
  struct Cell {
    double e = 0., raw = 0.;
  };
  void fill(const edm::Event& ev, const edm::EventSetup& es, int kind, const std::map<uint32_t, Cell>& cells);
  void ecalDigis(const edm::Event& ev, const edm::EventSetup& es, std::map<uint32_t, Cell>& cells);
  void hcalDigis(const edm::Event& ev, const edm::EventSetup& es, std::map<uint32_t, Cell>& cells);

  int kind_;
  int peakSample_;
  edm::EDGetTokenT<edm::PCaloHitContainer> ebHits_, eeHits_, hcalHits_;
  edm::EDGetTokenT<EBDigiCollection> ebDigis_;
  edm::EDGetTokenT<EEDigiCollection> eeDigis_;
  edm::EDGetTokenT<QIE11DigiCollection> hbheDigis_;
  edm::EDGetTokenT<QIE10DigiCollection> hfDigis_;
  edm::EDGetTokenT<EcalRecHitCollection> ebRecHits_, eeRecHits_;
  edm::EDGetTokenT<HBHERecHitCollection> hbheRecHits_;
  edm::EDGetTokenT<HFRecHitCollection> hfRecHits_;
  // the HCAL sampling factors of the digitiser (hcalSimParameters of the era)
  int hbFirstRing_, heFirstRing_;
  std::vector<double> hbSampling_, heSampling_;
  double hf1Sampling_, hf2Sampling_;

  edm::ESGetToken<CaloGeometry, CaloGeometryRecord> geomTok_;
  edm::ESGetToken<HcalDDDRecConstants, HcalRecNumberingRecord> hconsTok_;
  edm::ESGetToken<EcalADCToGeVConstant, EcalADCToGeVConstantRcd> adcTok_;
  edm::ESGetToken<EcalIntercalibConstants, EcalIntercalibConstantsRcd> icTok_;
  edm::ESGetToken<EcalLaserDbService, EcalLaserDbRecord> laserTok_;
  edm::ESGetToken<EcalPedestals, EcalPedestalsRcd> pedTok_;
  edm::ESGetToken<EcalGainRatios, EcalGainRatiosRcd> gainTok_;
  edm::ESGetToken<EcalPFRecHitThresholds, EcalPFRecHitThresholdsRcd> ecalPFTok_;
  edm::ESGetToken<HcalDbService, HcalDbRecord> hcalDbTok_;
  edm::ESGetToken<HcalPFCuts, HcalPFCutsRcd> hcalPFTok_;

  TTree* tree_ = nullptr;
  unsigned event_ = 0, detid_ = 0;
  int kindRow_ = 0, sub_ = 0, ieta_ = 0, iphi_ = 0, depth_ = 0;
  float eta_ = 0, phi_ = 0, e_ = 0, raw_ = 0, thr_ = 0;
};

TTbarCellDump::TTbarCellDump(const edm::ParameterSet& ps)
    : peakSample_(ps.getUntrackedParameter<int>("ecalPeakSample", 5)),
      geomTok_(esConsumes()),
      hconsTok_(esConsumes()),
      adcTok_(esConsumes()),
      icTok_(esConsumes()),
      laserTok_(esConsumes()),
      pedTok_(esConsumes()),
      gainTok_(esConsumes()),
      ecalPFTok_(esConsumes()),
      hcalDbTok_(esConsumes()),
      hcalPFTok_(esConsumes(edm::ESInputTag("", "withTopo"))) {  // the label the particle-flow producers read
  usesResource("TFileService");
  const std::string kind = ps.getUntrackedParameter<std::string>("kind");
  kind_ = kind == "sim" ? kSim : kind == "digi" ? kDigi : kind == "readout" ? kReadout : kind == "rechit" ? kRecHit : -1;
  if (kind_ < 0)
    throw cms::Exception("TTbarCellDump") << "kind must be sim, digi, readout or rechit, not '" << kind << "'";
  if (kind_ == kSim) {
    ebHits_ = consumes(tag(ps, "ebHits"));
    eeHits_ = consumes(tag(ps, "eeHits"));
    hcalHits_ = consumes(tag(ps, "hcalHits"));
    auto const& p = ps.getParameter<edm::ParameterSet>("hcalSimParameters");
    hbFirstRing_ = p.getParameter<edm::ParameterSet>("hb").getParameter<int>("firstRing");
    heFirstRing_ = p.getParameter<edm::ParameterSet>("he").getParameter<int>("firstRing");
    hbSampling_ = p.getParameter<edm::ParameterSet>("hb").getParameter<std::vector<double>>("samplingFactors");
    heSampling_ = p.getParameter<edm::ParameterSet>("he").getParameter<std::vector<double>>("samplingFactors");
    hf1Sampling_ = p.getParameter<edm::ParameterSet>("hf1").getParameter<double>("samplingFactor");
    hf2Sampling_ = p.getParameter<edm::ParameterSet>("hf2").getParameter<double>("samplingFactor");
  } else if (kind_ == kDigi || kind_ == kReadout) {
    ebDigis_ = consumes(tag(ps, "ebDigis"));
    eeDigis_ = consumes(tag(ps, "eeDigis"));
    hbheDigis_ = consumes(tag(ps, "hbheDigis"));
    hfDigis_ = consumes(tag(ps, "hfDigis"));
  } else {
    ebRecHits_ = consumes(tag(ps, "ebRecHits"));
    eeRecHits_ = consumes(tag(ps, "eeRecHits"));
    hbheRecHits_ = consumes(tag(ps, "hbheRecHits"));
    hfRecHits_ = consumes(tag(ps, "hfRecHits"));
  }
  edm::Service<TFileService> fs;
  tree_ = fs->make<TTree>("cells", "calorimeter cells of one stop of the TTbar journey");
  tree_->Branch("event", &event_, "event/i");
  tree_->Branch("kind", &kindRow_, "kind/I");
  tree_->Branch("sub", &sub_, "sub/I");
  tree_->Branch("detid", &detid_, "detid/i");
  tree_->Branch("ieta", &ieta_, "ieta/I");
  tree_->Branch("iphi", &iphi_, "iphi/I");
  tree_->Branch("depth", &depth_, "depth/I");
  tree_->Branch("eta", &eta_, "eta/F");
  tree_->Branch("phi", &phi_, "phi/F");
  tree_->Branch("e", &e_, "e/F");
  tree_->Branch("raw", &raw_, "raw/F");
  tree_->Branch("thr", &thr_, "thr/F");
}

void TTbarCellDump::analyze(const edm::Event& ev, const edm::EventSetup& es) {
  std::map<uint32_t, Cell> cells;
  if (kind_ == kSim) {
    const auto& hcons = es.getData(hconsTok_);
    for (auto const* t : {&ebHits_, &eeHits_})
      for (auto const& hit : ev.get(*t)) {
        auto& c = cells[hit.id()];
        c.e += hit.energy();
        c.raw += hit.energy();
      }
    for (auto const& hit : ev.get(hcalHits_)) {
      HcalDetId id = HcalHitRelabeller::relabel(hit.id(), &hcons);
      double f = 0.;
      if (id.subdet() == HcalBarrel)
        f = hbSampling_.at(id.ietaAbs() - hbFirstRing_);
      else if (id.subdet() == HcalEndcap)
        f = heSampling_.at(id.ietaAbs() - heFirstRing_);
      else if (id.subdet() == HcalForward)
        f = 1. / (id.depth() == 1 ? hf1Sampling_ : hf2Sampling_);
      else
        continue;  // HO, ZDC
      auto& c = cells[id.rawId()];
      c.e += hit.energy() * f;
      c.raw += hit.energy();
    }
  } else if (kind_ == kDigi || kind_ == kReadout) {
    ecalDigis(ev, es, cells);
    hcalDigis(ev, es, cells);
  } else {
    for (auto const* t : {&ebRecHits_, &eeRecHits_})
      for (auto const& h : ev.get(*t))
        cells[h.id().rawId()].e = h.energy();
    for (auto const& h : ev.get(hbheRecHits_))
      cells[h.id().rawId()].e = h.energy();
    for (auto const& h : ev.get(hfRecHits_))
      cells[h.id().rawId()].e = h.energy();
    for (auto& [id, c] : cells)
      c.raw = c.e;
  }
  fill(ev, es, kind_, cells);
}

// ECAL: the sample at the nominal peak (the 6th of 10, index 5) minus the pedestal of its gain, times the gain ratio to
// gain 12, the ADC-to-GeV constant, the intercalibration and the laser correction
void TTbarCellDump::ecalDigis(const edm::Event& ev, const edm::EventSetup& es, std::map<uint32_t, Cell>& cells) {
  const auto& adc = es.getData(adcTok_);
  const auto& ics = es.getData(icTok_).getMap();
  const auto& laser = es.getData(laserTok_);
  const auto& peds = es.getData(pedTok_);
  const auto& gains = es.getData(gainTok_);
  auto amplitude = [&](const EcalDataFrame& df) -> double {
    const uint32_t raw = df.id().rawId();
    auto ped = peds.find(raw);
    auto gr = gains.find(raw);
    if (ped == peds.end() || gr == gains.end() || peakSample_ >= df.size())
      return 0.;
    const EcalMGPASample s = df.sample(peakSample_);
    switch (s.gainId()) {
      case 1:
        return s.adc() - ped->mean_x12;
      case 2:
        return (s.adc() - ped->mean_x6) * gr->gain12Over6();
      case 3:
        return (s.adc() - ped->mean_x1) * gr->gain12Over6() * gr->gain6Over1();
      default:
        return 0.;
    }
  };
  auto one = [&](const EcalDataFrame& df, double adc2gev) {
    const uint32_t raw = df.id().rawId();
    const double a = amplitude(df);
    auto ic = ics.find(raw);
    const double e = a * adc2gev * (ic != ics.end() ? *ic : 1.) * laser.getLaserCorrection(df.id(), ev.time());
    cells[raw] = Cell{e, a};
  };
  for (auto const& d : ev.get(ebDigis_))
    one(EBDataFrame(d), adc.getEBValue());
  for (auto const& d : ev.get(eeDigis_))
    one(EEDataFrame(d), adc.getEEValue());
}

// HCAL: the charge in fC (HcalCoderDb) of the time slice of the crossing (presamples) and of the next one (HB/HE) or of the
// crossing alone (HF), minus the pedestal of the capacitor, times respcorrgain. HB/HE subtract the effective pedestal (the
// one MAHI uses in Run 3, HBHEChannelInfo: about 420 fC a time slice in HB, some 70 fC above the plain pedestal); HF the
// pedestal, as HFPhase1Reconstructor (our HF energies equal its rec-hits)
void TTbarCellDump::hcalDigis(const edm::Event& ev, const edm::EventSetup& es, std::map<uint32_t, Cell>& cells) {
  const auto& db = es.getData(hcalDbTok_);
  auto one = [&](const HcalDetId& id, const CaloSamples& cs, const std::vector<int>& capid, int soi, int n, bool eff) {
    const HcalCalibrations& cal = db.getHcalCalibrations(id);
    double q = 0., e = 0.;
    for (int i = soi; i < soi + n && i < cs.size(); ++i) {
      const double qi = cs[i] - (eff ? cal.effpedestal(capid[i]) : cal.pedestal(capid[i]));
      q += qi;
      e += qi * cal.respcorrgain(capid[i]);
    }
    // HF of Run 3 reads every cell with two anodes (depth 3 and 4 the second ones of depth 1 and 2): the rec-hit sums
    // them, so do we, in the cell of depth 1 or 2
    HcalDetId cell = id.subdet() == HcalForward && id.depth() > 2 ? HcalDetId(HcalForward, id.ieta(), id.iphi(), id.depth() - 2) : id;
    auto& c = cells[cell.rawId()];
    c.e += e;
    c.raw += q;
  };
  for (auto const& d : ev.get(hbheDigis_)) {
    QIE11DataFrame df(d);
    HcalDetId id(df.id());
    const HcalQIECoder* coder = db.getHcalCoder(id);
    const HcalQIEShape* shape = db.getHcalShape(coder);
    HcalCoderDb codr(*coder, *shape);
    CaloSamples cs;
    codr.adc2fC(df, cs);
    std::vector<int> capid(df.samples());
    for (int i = 0; i < df.samples(); ++i)
      capid[i] = df[i].capid();
    one(id, cs, capid, df.presamples(), 2, true);
  }
  for (auto const& d : ev.get(hfDigis_)) {
    QIE10DataFrame df(d);
    HcalDetId id(df.id());
    const HcalQIECoder* coder = db.getHcalCoder(id);
    const HcalQIEShape* shape = db.getHcalShape(coder);
    HcalCoderDb codr(*coder, *shape);
    CaloSamples cs;
    codr.adc2fC(df, cs);
    std::vector<int> capid(df.samples());
    for (int i = 0; i < df.samples(); ++i)
      capid[i] = df[i].capid();
    one(id, cs, capid, df.presamples(), 1, false);
  }
}

void TTbarCellDump::fill(const edm::Event& ev, const edm::EventSetup& es, int kind, const std::map<uint32_t, Cell>& cells) {
  const auto& geom = es.getData(geomTok_);
  const auto& ecalPF = es.getData(ecalPFTok_);
  const auto& hcalPF = es.getData(hcalPFTok_);
  event_ = ev.id().event();
  kindRow_ = kind;
  for (auto const& [raw, c] : cells) {
    DetId id(raw);
    detid_ = raw;
    ieta_ = iphi_ = depth_ = 0;
    thr_ = 0.;
    if (id.det() == DetId::Ecal && id.subdetId() == EcalBarrel) {
      sub_ = kEB;
      ieta_ = EBDetId(id).ieta();
      iphi_ = EBDetId(id).iphi();
    } else if (id.det() == DetId::Ecal && id.subdetId() == EcalEndcap) {
      sub_ = kEE;
      ieta_ = EEDetId(id).ix();
      iphi_ = EEDetId(id).iy();
      depth_ = EEDetId(id).zside();
    } else if (id.det() == DetId::Hcal) {
      HcalDetId h(id);
      if (h.subdet() != HcalBarrel && h.subdet() != HcalEndcap && h.subdet() != HcalForward)
        continue;
      sub_ = h.subdet() == HcalBarrel ? kHB : h.subdet() == HcalEndcap ? kHE : kHF;
      ieta_ = h.ieta();
      iphi_ = h.iphi();
      depth_ = h.depth();
      if (auto const* cut = hcalPF.getValues(h, false))
        thr_ = cut->noiseThreshold();
    } else {
      continue;
    }
    if (sub_ == kEB || sub_ == kEE)
      if (auto it = ecalPF.find(raw); it != ecalPF.end())
        thr_ = *it;
    auto const* sg = geom.getSubdetectorGeometry(id);
    auto cell = sg ? sg->getGeometry(id) : CaloSubdetectorGeometry::CellMayOwnPtr();
    if (!cell.get())
      continue;
    const GlobalPoint& gp = cell->getPosition();
    eta_ = gp.eta();
    phi_ = gp.phi();
    e_ = c.e;
    raw_ = c.raw;
    tree_->Fill();
  }
}

DEFINE_FWK_MODULE(TTbarCellDump);
