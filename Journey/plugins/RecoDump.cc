// RecoDump: what the reconstruction chapters of the JitJet book (15_CaloHit .. 19_PFCluster) need from the event setup,
// written as flat trees for the FWLite scripts of the chapters, which do the counting, the ledgers and the pages.
//
// The RECO file of chapter 15 (test/15_CaloHit/out/step7_RECO_15_CaloHit.root) holds the products of the offline
// reconstruction, but not what the event setup knows: where a crystal, an HCAL cell, a pixel or a muon chamber is (the
// geometry), the calibration constants of a channel (the global tag), and which simulated particle made a cluster or a
// track (the association by hits, which needs the tracker geometry). This module reads them once and writes, into the
// TFileService file:
//   cells   one row per calorimeter channel that has a rec-hit or a digi in the configured collections (ECAL barrel,
//           endcap, preshower, HCAL barrel/endcap, HF, HO): its position (CaloGeometry) and, for the ECAL, the
//           constants that turn an amplitude into GeV (EcalADCToGeVConstant, EcalIntercalibConstants, the laser
//           correction of EcalLaserDbService at the time of the event, EcalChannelStatus, the pedestal and its noise
//           at gain 12, the gain ratios, the pulse-shape template EcalPulseShapes, the particle-flow threshold
//           EcalPFRecHitThresholds); for the HCAL the response correction, gain and pedestal of capacitor 0
//           (HcalDbService) and the particle-flow thresholds (HcalPFCuts: noise and seed)
//   tkcl    one row per pixel and strip cluster: subdetector, layer, global position, charge, size, the simulated
//           particle that made most of it (ClusterTPAssociation of tpClusterProducer: index into the TrackingParticles,
//           its bunch crossing and collision), and a bit mask of the tracking iterations whose cluster masks hide it
//           (bit k: masked when iteration k+1 of trackMasks runs, i.e. used by an earlier iteration)
//   trk     one row per track of the configured collection (generalTracks): the TrackingParticle it is associated to
//           by hits (quickTrackAssociatorByHits: index, the fraction of shared hits, bunch crossing, collision, pdgId)
//   trkhit  the valid hits of these tracks: global position (that of the cluster: the RECO file keeps no hit position;
//           a strip hit sits at the middle of its strip, striplen long), subdetector, layer, dimension, cluster index
//   tp      one row per charged TrackingParticle of the in-time crossing with tracker hits: its kinematics, production
//           vertex, collision, number of hits and layers, and the track it is associated to (index, fraction)
//   mu      the muon chambers: DT and CSC segments, GEM and RPC rec-hits, global positions
// The names of the collections are written next to the trees (TNamed "sources"), so that a script knows which index
// is which input. The module draws nothing: the pages are made by the scripts (test/common/recoDisplay.py).
#include <algorithm>
#include <cmath>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include "CalibCalorimetry/EcalLaserCorrection/interface/EcalLaserDbRecord.h"
#include "CalibCalorimetry/EcalLaserCorrection/interface/EcalLaserDbService.h"
#include "CalibFormats/HcalObjects/interface/HcalDbRecord.h"
#include "CalibFormats/HcalObjects/interface/HcalDbService.h"
#include "CommonTools/UtilAlgos/interface/TFileService.h"
#include "CondFormats/DataRecord/interface/EcalADCToGeVConstantRcd.h"
#include "CondFormats/DataRecord/interface/EcalChannelStatusRcd.h"
#include "CondFormats/DataRecord/interface/EcalGainRatiosRcd.h"
#include "CondFormats/DataRecord/interface/EcalIntercalibConstantsRcd.h"
#include "CondFormats/DataRecord/interface/EcalPFRecHitThresholdsRcd.h"
#include "CondFormats/DataRecord/interface/EcalPedestalsRcd.h"
#include "CondFormats/DataRecord/interface/EcalPulseShapesRcd.h"
#include "CondFormats/DataRecord/interface/HcalPFCutsRcd.h"
#include "CondFormats/EcalObjects/interface/EcalADCToGeVConstant.h"
#include "CondFormats/EcalObjects/interface/EcalChannelStatus.h"
#include "CondFormats/EcalObjects/interface/EcalGainRatios.h"
#include "CondFormats/EcalObjects/interface/EcalIntercalibConstants.h"
#include "CondFormats/EcalObjects/interface/EcalPFRecHitThresholds.h"
#include "CondFormats/EcalObjects/interface/EcalPedestals.h"
#include "CondFormats/EcalObjects/interface/EcalPulseShapes.h"
#include "CondFormats/HcalObjects/interface/HcalPFCuts.h"
#include "CondFormats/HcalObjects/interface/HcalChannelQuality.h"
#include "CondFormats/DataRecord/interface/HcalChannelQualityRcd.h"
#include "DataFormats/HcalDigi/interface/HcalDigiCollections.h"
#include "DataFormats/CSCRecHit/interface/CSCSegmentCollection.h"
#include "DataFormats/Common/interface/ContainerMask.h"
#include "DataFormats/Common/interface/DetSetVectorNew.h"
#include "DataFormats/DTRecHit/interface/DTRecSegment4DCollection.h"
#include "DataFormats/EcalDetId/interface/EBDetId.h"
#include "DataFormats/EcalDetId/interface/EEDetId.h"
#include "DataFormats/EcalDetId/interface/ESDetId.h"
#include "DataFormats/EcalDigi/interface/EcalDigiCollections.h"
#include "DataFormats/EcalRecHit/interface/EcalRecHitCollections.h"
#include "DataFormats/GEMRecHit/interface/GEMRecHitCollection.h"
#include "DataFormats/HcalDetId/interface/HcalDetId.h"
#include "DataFormats/HcalRecHit/interface/HcalRecHitCollections.h"
#include "DataFormats/RPCRecHit/interface/RPCRecHitCollection.h"
#include "DataFormats/SiPixelCluster/interface/SiPixelCluster.h"
#include "DataFormats/SiStripCluster/interface/SiStripCluster.h"
#include "DataFormats/SiStripDetId/interface/StripSubdetector.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackerCommon/interface/TrackerTopology.h"
#include "DataFormats/TrackerRecHit2D/interface/BaseTrackerRecHit.h"
#include "DataFormats/TrackerRecHit2D/interface/OmniClusterRef.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ServiceRegistry/interface/Service.h"
#include "FWCore/Utilities/interface/ESGetToken.h"
#include "FWCore/Utilities/interface/InputTag.h"
#include "Geometry/CSCGeometry/interface/CSCGeometry.h"
#include "Geometry/CaloGeometry/interface/CaloGeometry.h"
#include "Geometry/CommonDetUnit/interface/GeomDet.h"
#include "Geometry/DTGeometry/interface/DTGeometry.h"
#include "Geometry/GEMGeometry/interface/GEMGeometry.h"
#include "Geometry/RPCGeometry/interface/RPCGeometry.h"
#include "Geometry/Records/interface/CaloGeometryRecord.h"
#include "Geometry/Records/interface/MuonGeometryRecord.h"
#include "Geometry/Records/interface/TrackerDigiGeometryRecord.h"
#include "Geometry/Records/interface/TrackerTopologyRcd.h"
#include "Geometry/CommonTopologies/interface/PixelGeomDetUnit.h"
#include "Geometry/TrackerGeometryBuilder/interface/StripGeomDetUnit.h"
#include "Geometry/TrackerGeometryBuilder/interface/TrackerGeometry.h"
#include "SimDataFormats/Associations/interface/TrackToTrackingParticleAssociator.h"
#include "SimDataFormats/TrackingAnalysis/interface/TrackingParticle.h"
#include "SimDataFormats/TrackingAnalysis/interface/TrackingVertex.h"
#include "SimTracker/TrackerHitAssociation/interface/ClusterTPAssociation.h"
#include "TNamed.h"
#include "TTree.h"

namespace {
  // subdetector codes of the trees
  enum Calo { kEB = 1, kEE = 2, kES = 3, kHB = 4, kHE = 5, kHF = 6, kHO = 7 };
  using PixelDSV = edmNew::DetSetVector<SiPixelCluster>;
  using StripDSV = edmNew::DetSetVector<SiStripCluster>;

  struct CellRow {
    unsigned detid = 0;
    int subdet = 0, ieta = 0, iphi = 0, depth = 0;
    float eta = 0, phi = 0, x = 0, y = 0, z = 0;
    // ECAL
    float adc2gev = 0, ic = 0, lc = 0, ped12 = 0, pedrms12 = 0, g12o6 = 0, g6o1 = 0, pfthr = 0;
    int status = -1;
    float shape[EcalPulseShape::TEMPLATESAMPLES] = {};
    // HCAL
    float respcorr = 0, gain0 = 0, ped0 = 0, pfnoise = 0, pfseed = 0;
    unsigned hstatus = 0;  // HcalChannelQuality status word (HcalChannelStatus bits)
  };
}  // namespace

class RecoDump : public edm::one::EDAnalyzer<edm::one::SharedResources> {
public:
  explicit RecoDump(const edm::ParameterSet&);
  void analyze(const edm::Event&, const edm::EventSetup&) override;

private:
  void dumpCells(const edm::Event&, const edm::EventSetup&);
  void dumpTracker(const edm::Event&, const edm::EventSetup&);
  void dumpTracks(const edm::Event&, const edm::EventSetup&);
  void dumpMuons(const edm::Event&, const edm::EventSetup&);

  std::vector<edm::InputTag> ecalTags_, hbheTags_, hfTags_, hoTags_, maskTags_;
  std::vector<edm::EDGetTokenT<EcalRecHitCollection>> ecalHits_;
  std::vector<edm::EDGetTokenT<HBHERecHitCollection>> hbheHits_;
  std::vector<edm::EDGetTokenT<HFRecHitCollection>> hfHits_;
  std::vector<edm::EDGetTokenT<HORecHitCollection>> hoHits_;
  edm::EDGetTokenT<EBDigiCollection> ebDigis_;
  edm::EDGetTokenT<EEDigiCollection> eeDigis_;
  edm::EDGetTokenT<QIE11DigiCollection> hbheDigis_;
  edm::EDGetTokenT<PixelDSV> pixelClusters_;
  edm::EDGetTokenT<StripDSV> stripClusters_;
  std::vector<edm::EDGetTokenT<edm::ContainerMask<PixelDSV>>> pixelMasks_;
  std::vector<edm::EDGetTokenT<edm::ContainerMask<StripDSV>>> stripMasks_;
  edm::EDGetTokenT<ClusterTPAssociation> clusterTP_;
  edm::EDGetTokenT<edm::View<reco::Track>> tracks_;
  edm::EDGetTokenT<TrackingParticleCollection> tps_;
  edm::EDGetTokenT<reco::TrackToTrackingParticleAssociator> associator_;
  edm::EDGetTokenT<DTRecSegment4DCollection> dtSegments_;
  edm::EDGetTokenT<CSCSegmentCollection> cscSegments_;
  edm::EDGetTokenT<GEMRecHitCollection> gemHits_;
  edm::EDGetTokenT<RPCRecHitCollection> rpcHits_;

  edm::ESGetToken<CaloGeometry, CaloGeometryRecord> caloGeom_;
  edm::ESGetToken<EcalADCToGeVConstant, EcalADCToGeVConstantRcd> adc2gev_;
  edm::ESGetToken<EcalIntercalibConstants, EcalIntercalibConstantsRcd> ic_;
  edm::ESGetToken<EcalLaserDbService, EcalLaserDbRecord> laser_;
  edm::ESGetToken<EcalChannelStatus, EcalChannelStatusRcd> status_;
  edm::ESGetToken<EcalPedestals, EcalPedestalsRcd> peds_;
  edm::ESGetToken<EcalGainRatios, EcalGainRatiosRcd> gains_;
  edm::ESGetToken<EcalPulseShapes, EcalPulseShapesRcd> shapes_;
  edm::ESGetToken<EcalPFRecHitThresholds, EcalPFRecHitThresholdsRcd> ecalPF_;
  edm::ESGetToken<HcalDbService, HcalDbRecord> hcalDb_;
  edm::ESGetToken<HcalPFCuts, HcalPFCutsRcd> hcalPF_;
  edm::ESGetToken<HcalChannelQuality, HcalChannelQualityRcd> hcalQual_;
  edm::ESGetToken<TrackerGeometry, TrackerDigiGeometryRecord> tkGeom_;
  edm::ESGetToken<TrackerTopology, TrackerTopologyRcd> tkTopo_;
  edm::ESGetToken<DTGeometry, MuonGeometryRecord> dtGeom_;
  edm::ESGetToken<CSCGeometry, MuonGeometryRecord> cscGeom_;
  edm::ESGetToken<GEMGeometry, MuonGeometryRecord> gemGeom_;
  edm::ESGetToken<RPCGeometry, MuonGeometryRecord> rpcGeom_;
  bool doCalo_, doTracker_, doTracks_, doMuons_;

  TTree *cells_ = nullptr, *tkcl_ = nullptr, *trk_ = nullptr, *trkhit_ = nullptr, *tp_ = nullptr, *mu_ = nullptr;
  CellRow c_;
  // tkcl
  int kSub_, kLayer_, kSize_, kTp_, kTpBx_, kTpEv_, kTpPdg_, kMask_, kIndex_;
  float kX_, kY_, kZ_, kCharge_;
  unsigned kDetid_;
  // trk, trkhit
  int tIdx_, tTp_, tTpBx_, tTpEv_, tTpPdg_, hTrk_, hSub_, hLayer_, hDim_, hCl_;
  float tFrac_, tTpPt_, hX_, hY_, hZ_, hLen_;
  unsigned hDetid_;
  // tp
  int pIdx_, pBx_, pEv_, pPdg_, pQ_, pHits_, pLayers_, pPixLayers_, pTrk_, pGen_;
  float pPt_, pEta_, pPhi_, pVx_, pVy_, pVz_, pFrac_;
  // mu
  int mKind_, mStation_, mDim_;
  unsigned mDetid_;
  float mX_, mY_, mZ_;
};

RecoDump::RecoDump(const edm::ParameterSet& ps)
    : ecalTags_(ps.getParameter<std::vector<edm::InputTag>>("ecalRecHits")),
      hbheTags_(ps.getParameter<std::vector<edm::InputTag>>("hbheRecHits")),
      hfTags_(ps.getParameter<std::vector<edm::InputTag>>("hfRecHits")),
      hoTags_(ps.getParameter<std::vector<edm::InputTag>>("hoRecHits")),
      maskTags_(ps.getParameter<std::vector<edm::InputTag>>("trackMasks")),
      doCalo_(ps.getParameter<bool>("doCalo")),
      doTracker_(ps.getParameter<bool>("doTracker")),
      doTracks_(ps.getParameter<bool>("doTracks")),
      doMuons_(ps.getParameter<bool>("doMuons")) {
  usesResource(TFileService::kSharedResource);
  for (auto const& t : ecalTags_)
    ecalHits_.push_back(consumes<EcalRecHitCollection>(t));
  for (auto const& t : hbheTags_)
    hbheHits_.push_back(consumes<HBHERecHitCollection>(t));
  for (auto const& t : hfTags_)
    hfHits_.push_back(consumes<HFRecHitCollection>(t));
  for (auto const& t : hoTags_)
    hoHits_.push_back(consumes<HORecHitCollection>(t));
  ebDigis_ = consumes(ps.getParameter<edm::InputTag>("ebDigis"));
  eeDigis_ = consumes(ps.getParameter<edm::InputTag>("eeDigis"));
  hbheDigis_ = consumes(ps.getParameter<edm::InputTag>("hbheDigis"));
  if (doCalo_) {
    caloGeom_ = esConsumes();
    adc2gev_ = esConsumes();
    ic_ = esConsumes();
    laser_ = esConsumes();
    status_ = esConsumes();
    peds_ = esConsumes();
    gains_ = esConsumes();
    shapes_ = esConsumes();
    ecalPF_ = esConsumes();
    hcalDb_ = esConsumes();
    hcalPF_ = esConsumes(edm::ESInputTag("", "withTopo"));  // the label the particle-flow producers read
    hcalQual_ = esConsumes(edm::ESInputTag("", "withTopo"));  // the label of HcalChannelPropertiesEP (taggedBadByDb)
  }
  if (doTracker_ || doTracks_) {
    tkGeom_ = esConsumes();
    tkTopo_ = esConsumes();
  }
  if (doTracker_) {
    pixelClusters_ = consumes(ps.getParameter<edm::InputTag>("pixelClusters"));
    stripClusters_ = consumes(ps.getParameter<edm::InputTag>("stripClusters"));
    for (auto const& t : maskTags_) {
      pixelMasks_.push_back(consumes<edm::ContainerMask<PixelDSV>>(t));
      stripMasks_.push_back(consumes<edm::ContainerMask<StripDSV>>(t));
    }
    clusterTP_ = consumes(ps.getParameter<edm::InputTag>("clusterTP"));
  }
  if (doTracks_) {
    tracks_ = consumes(ps.getParameter<edm::InputTag>("tracks"));
    tps_ = consumes(ps.getParameter<edm::InputTag>("trackingParticles"));
    associator_ = consumes(ps.getParameter<edm::InputTag>("associator"));
  }
  if (doMuons_) {
    dtSegments_ = consumes(ps.getParameter<edm::InputTag>("dtSegments"));
    cscSegments_ = consumes(ps.getParameter<edm::InputTag>("cscSegments"));
    gemHits_ = consumes(ps.getParameter<edm::InputTag>("gemRecHits"));
    rpcHits_ = consumes(ps.getParameter<edm::InputTag>("rpcRecHits"));
    dtGeom_ = esConsumes();
    cscGeom_ = esConsumes();
    gemGeom_ = esConsumes();
    rpcGeom_ = esConsumes();
  }

  edm::Service<TFileService> fs;
  std::ostringstream src;
  auto list = [&src](const char* what, const std::vector<edm::InputTag>& tags) {
    src << what << ":";
    for (auto const& t : tags)
      src << " " << t.encode();
    src << "\n";
  };
  list("ecalRecHits", ecalTags_);
  list("hbheRecHits", hbheTags_);
  list("hfRecHits", hfTags_);
  list("hoRecHits", hoTags_);
  list("trackMasks", maskTags_);
  fs->make<TNamed>("sources", src.str().c_str());

  if (doCalo_) {
    cells_ = fs->make<TTree>("cells", "calorimeter channels: position and conditions");
    cells_->Branch("detid", &c_.detid, "detid/i");
    cells_->Branch("subdet", &c_.subdet, "subdet/I");
    cells_->Branch("ieta", &c_.ieta, "ieta/I");
    cells_->Branch("iphi", &c_.iphi, "iphi/I");
    cells_->Branch("depth", &c_.depth, "depth/I");
    for (auto [n, p] : std::vector<std::pair<const char*, float*>>{{"eta", &c_.eta},
                                                                   {"phi", &c_.phi},
                                                                   {"x", &c_.x},
                                                                   {"y", &c_.y},
                                                                   {"z", &c_.z},
                                                                   {"adc2gev", &c_.adc2gev},
                                                                   {"ic", &c_.ic},
                                                                   {"lc", &c_.lc},
                                                                   {"ped12", &c_.ped12},
                                                                   {"pedrms12", &c_.pedrms12},
                                                                   {"g12o6", &c_.g12o6},
                                                                   {"g6o1", &c_.g6o1},
                                                                   {"pfthr", &c_.pfthr},
                                                                   {"respcorr", &c_.respcorr},
                                                                   {"gain0", &c_.gain0},
                                                                   {"ped0", &c_.ped0},
                                                                   {"pfnoise", &c_.pfnoise},
                                                                   {"pfseed", &c_.pfseed}})
      cells_->Branch(n, p, (std::string(n) + "/F").c_str());
    cells_->Branch("status", &c_.status, "status/I");
    cells_->Branch("hstatus", &c_.hstatus, "hstatus/i");
    cells_->Branch("shape", c_.shape, Form("shape[%d]/F", EcalPulseShape::TEMPLATESAMPLES));
  }
  if (doTracker_) {
    tkcl_ = fs->make<TTree>("tkcl", "pixel and strip clusters");
    tkcl_->Branch("detid", &kDetid_, "detid/i");
    tkcl_->Branch("index", &kIndex_, "index/I");
    tkcl_->Branch("subdet", &kSub_, "subdet/I");
    tkcl_->Branch("layer", &kLayer_, "layer/I");
    tkcl_->Branch("size", &kSize_, "size/I");
    tkcl_->Branch("x", &kX_, "x/F");
    tkcl_->Branch("y", &kY_, "y/F");
    tkcl_->Branch("z", &kZ_, "z/F");
    tkcl_->Branch("charge", &kCharge_, "charge/F");
    tkcl_->Branch("tp", &kTp_, "tp/I");
    tkcl_->Branch("tpbx", &kTpBx_, "tpbx/I");
    tkcl_->Branch("tpev", &kTpEv_, "tpev/I");
    tkcl_->Branch("tppdg", &kTpPdg_, "tppdg/I");
    tkcl_->Branch("mask", &kMask_, "mask/I");
  }
  if (doTracks_) {
    trk_ = fs->make<TTree>("trk", "tracks and their TrackingParticle");
    trk_->Branch("idx", &tIdx_, "idx/I");
    trk_->Branch("tp", &tTp_, "tp/I");
    trk_->Branch("frac", &tFrac_, "frac/F");
    trk_->Branch("tpbx", &tTpBx_, "tpbx/I");
    trk_->Branch("tpev", &tTpEv_, "tpev/I");
    trk_->Branch("tppdg", &tTpPdg_, "tppdg/I");
    trk_->Branch("tppt", &tTpPt_, "tppt/F");
    trkhit_ = fs->make<TTree>("trkhit", "the valid hits of the tracks");
    trkhit_->Branch("trk", &hTrk_, "trk/I");
    trkhit_->Branch("detid", &hDetid_, "detid/i");
    trkhit_->Branch("subdet", &hSub_, "subdet/I");
    trkhit_->Branch("layer", &hLayer_, "layer/I");
    trkhit_->Branch("x", &hX_, "x/F");
    trkhit_->Branch("y", &hY_, "y/F");
    trkhit_->Branch("z", &hZ_, "z/F");
    trkhit_->Branch("dim", &hDim_, "dim/I");
    trkhit_->Branch("cluster", &hCl_, "cluster/I");
    trkhit_->Branch("striplen", &hLen_, "striplen/F");
    tp_ = fs->make<TTree>("tp", "charged in-time TrackingParticles with tracker hits");
    tp_->Branch("idx", &pIdx_, "idx/I");
    tp_->Branch("bx", &pBx_, "bx/I");
    tp_->Branch("ev", &pEv_, "ev/I");
    tp_->Branch("pdg", &pPdg_, "pdg/I");
    tp_->Branch("q", &pQ_, "q/I");
    tp_->Branch("gen", &pGen_, "gen/I");
    tp_->Branch("pt", &pPt_, "pt/F");
    tp_->Branch("eta", &pEta_, "eta/F");
    tp_->Branch("phi", &pPhi_, "phi/F");
    tp_->Branch("vx", &pVx_, "vx/F");
    tp_->Branch("vy", &pVy_, "vy/F");
    tp_->Branch("vz", &pVz_, "vz/F");
    tp_->Branch("hits", &pHits_, "hits/I");
    tp_->Branch("layers", &pLayers_, "layers/I");
    tp_->Branch("pixlayers", &pPixLayers_, "pixlayers/I");
    tp_->Branch("trk", &pTrk_, "trk/I");
    tp_->Branch("frac", &pFrac_, "frac/F");
  }
  if (doMuons_) {
    mu_ = fs->make<TTree>("mu", "muon segments and hits");
    mu_->Branch("kind", &mKind_, "kind/I");  // 1 DT segment, 2 CSC segment, 3 GEM rec-hit, 4 RPC rec-hit
    mu_->Branch("detid", &mDetid_, "detid/i");
    mu_->Branch("station", &mStation_, "station/I");
    mu_->Branch("dim", &mDim_, "dim/I");  // segments: the number of hits
    mu_->Branch("x", &mX_, "x/F");
    mu_->Branch("y", &mY_, "y/F");
    mu_->Branch("z", &mZ_, "z/F");
  }
}

void RecoDump::analyze(const edm::Event& ev, const edm::EventSetup& es) {
  if (doCalo_)
    dumpCells(ev, es);
  if (doTracker_)
    dumpTracker(ev, es);
  if (doTracks_)
    dumpTracks(ev, es);
  if (doMuons_)
    dumpMuons(ev, es);
}

void RecoDump::dumpCells(const edm::Event& ev, const edm::EventSetup& es) {
  const auto& geom = es.getData(caloGeom_);
  const auto& adc = es.getData(adc2gev_);
  const auto& ics = es.getData(ic_);
  const auto& laser = es.getData(laser_);
  const auto& stat = es.getData(status_);
  const auto& peds = es.getData(peds_);
  const auto& gains = es.getData(gains_);
  const auto& shapes = es.getData(shapes_);
  const auto& ecalPF = es.getData(ecalPF_);
  const auto& hcalDb = es.getData(hcalDb_);
  const auto& hcalPF = es.getData(hcalPF_);
  const auto& hcalQual = es.getData(hcalQual_);

  std::set<uint32_t> ids;
  for (auto const& t : ecalHits_)
    if (auto h = ev.getHandle(t); h.isValid())
      for (auto const& r : *h)
        ids.insert(r.id().rawId());
  if (auto h = ev.getHandle(ebDigis_); h.isValid())
    for (auto const& d : *h)
      ids.insert(d.id());
  if (auto h = ev.getHandle(eeDigis_); h.isValid())
    for (auto const& d : *h)
      ids.insert(d.id());
  for (auto const& t : hbheHits_)
    if (auto h = ev.getHandle(t); h.isValid())
      for (auto const& r : *h)
        ids.insert(r.id().rawId());
  if (auto h = ev.getHandle(hbheDigis_); h.isValid())
    for (auto const& d : *h)
      ids.insert(d.id());
  for (auto const& t : hfHits_)
    if (auto h = ev.getHandle(t); h.isValid())
      for (auto const& r : *h)
        ids.insert(r.id().rawId());
  for (auto const& t : hoHits_)
    if (auto h = ev.getHandle(t); h.isValid())
      for (auto const& r : *h)
        ids.insert(r.id().rawId());

  for (uint32_t raw : ids) {
    c_ = CellRow();
    DetId id(raw);
    c_.detid = raw;
    auto gp = geom.getPosition(id);
    c_.eta = gp.eta();
    c_.phi = gp.phi();
    c_.x = gp.x();
    c_.y = gp.y();
    c_.z = gp.z();
    if (id.det() == DetId::Ecal) {
      if (id.subdetId() == EcalBarrel) {
        EBDetId eb(id);
        c_.subdet = kEB;
        c_.ieta = eb.ieta();
        c_.iphi = eb.iphi();
        c_.adc2gev = adc.getEBValue();
      } else if (id.subdetId() == EcalEndcap) {
        EEDetId ee(id);
        c_.subdet = kEE;
        c_.ieta = ee.ix();
        c_.iphi = ee.iy();
        c_.depth = ee.zside();
        c_.adc2gev = adc.getEEValue();
      } else if (id.subdetId() == EcalPreshower) {
        ESDetId es(id);
        c_.subdet = kES;
        c_.ieta = es.strip();
        c_.iphi = es.six() * 100 + es.siy();
        c_.depth = es.zside() * es.plane();
      }
      if (c_.subdet == kEB || c_.subdet == kEE) {
        if (auto it = ics.getMap().find(raw); it != ics.getMap().end())
          c_.ic = *it;
        c_.lc = laser.getLaserCorrection(id, ev.time());
        if (auto it = stat.find(raw); it != stat.end())
          c_.status = it->getStatusCode();
        if (auto it = peds.find(raw); it != peds.end()) {
          c_.ped12 = it->mean_x12;
          c_.pedrms12 = it->rms_x12;
        }
        if (auto it = gains.find(raw); it != gains.end()) {
          c_.g12o6 = it->gain12Over6();
          c_.g6o1 = it->gain6Over1();
        }
        if (auto it = shapes.find(raw); it != shapes.end())
          for (int i = 0; i < EcalPulseShape::TEMPLATESAMPLES; ++i)
            c_.shape[i] = it->pdfval[i];
        if (auto it = ecalPF.find(raw); it != ecalPF.end())
          c_.pfthr = *it;
      }
    } else if (id.det() == DetId::Hcal) {
      HcalDetId h(id);
      c_.subdet = h.subdet() == HcalBarrel ? kHB : h.subdet() == HcalEndcap ? kHE : h.subdet() == HcalForward ? kHF : kHO;
      c_.ieta = h.ieta();
      c_.iphi = h.iphi();
      c_.depth = h.depth();
      const auto& cal = hcalDb.getHcalCalibrations(h);
      c_.respcorr = cal.respcorr();
      c_.gain0 = cal.respcorrgain(0);
      c_.ped0 = cal.pedestal(0);
      if (auto const* cut = hcalPF.getValues(h)) {
        c_.pfnoise = cut->noiseThreshold();
        c_.pfseed = cut->seedThreshold();
      }
      if (auto const* q = hcalQual.getValues(h))
        c_.hstatus = q->getValue();
    }
    cells_->Fill();
  }
}

void RecoDump::dumpTracker(const edm::Event& ev, const edm::EventSetup& es) {
  const auto& geom = es.getData(tkGeom_);
  const auto& topo = es.getData(tkTopo_);
  auto pix = ev.getHandle(pixelClusters_);
  auto str = ev.getHandle(stripClusters_);
  auto ctp = ev.getHandle(clusterTP_);
  std::vector<edm::Handle<edm::ContainerMask<PixelDSV>>> pm;
  std::vector<edm::Handle<edm::ContainerMask<StripDSV>>> sm;
  for (auto const& t : pixelMasks_)
    pm.push_back(ev.getHandle(t));
  for (auto const& t : stripMasks_)
    sm.push_back(ev.getHandle(t));

  // the simulated particle that gave the most charge to a cluster (ClusterTPAssociation lists every one that gave some)
  auto truth = [&](const OmniClusterRef& ref) {
    kTp_ = -1;
    kTpBx_ = kTpEv_ = kTpPdg_ = 0;
    if (!ctp.isValid())
      return;
    auto range = ctp->equal_range(ref);
    if (range.first == range.second)
      return;
    const auto& tp = range.first->second;
    kTp_ = tp.key();
    kTpBx_ = tp->eventId().bunchCrossing();
    kTpEv_ = tp->eventId().event();
    kTpPdg_ = tp->pdgId();
  };
  auto subOf = [](DetId id) { return int(id.subdetId()); };  // 1 PXB, 2 PXF, 3 TIB, 4 TID, 5 TOB, 6 TEC

  if (pix.isValid())
    for (auto const& ds : *pix) {
      DetId id(ds.detId());
      auto const* det = dynamic_cast<const PixelGeomDetUnit*>(geom.idToDetUnit(id));
      for (auto const& cl : ds) {
        auto ref = edmNew::makeRefTo(pix, &cl);
        kDetid_ = id.rawId();
        kIndex_ = ref.key();
        kSub_ = subOf(id);
        kLayer_ = topo.layer(id);
        kSize_ = cl.size();
        kCharge_ = cl.charge();
        auto gp = det->surface().toGlobal(det->specificTopology().localPosition(MeasurementPoint(cl.x(), cl.y())));
        kX_ = gp.x();
        kY_ = gp.y();
        kZ_ = gp.z();
        kMask_ = 0;
        for (size_t k = 0; k < pm.size(); ++k)
          if (pm[k].isValid() && pm[k]->mask(ref.key()))
            kMask_ |= 1 << k;
        truth(OmniClusterRef(ref));
        tkcl_->Fill();
      }
    }
  if (str.isValid())
    for (auto const& ds : *str) {
      DetId id(ds.detId());
      auto const* det = dynamic_cast<const StripGeomDetUnit*>(geom.idToDetUnit(id));
      for (auto const& cl : ds) {
        auto ref = edmNew::makeRefTo(str, &cl);
        kDetid_ = id.rawId();
        kIndex_ = ref.key();
        kSub_ = subOf(id);
        kLayer_ = topo.layer(id);
        kSize_ = cl.size();
        kCharge_ = cl.charge();
        auto gp = det->surface().toGlobal(det->specificTopology().localPosition(cl.barycenter()));
        kX_ = gp.x();
        kY_ = gp.y();
        kZ_ = gp.z();
        kMask_ = 0;
        for (size_t k = 0; k < sm.size(); ++k)
          if (sm[k].isValid() && sm[k]->mask(ref.key()))
            kMask_ |= 1 << k;
        truth(OmniClusterRef(ref));
        tkcl_->Fill();
      }
    }
}

void RecoDump::dumpTracks(const edm::Event& ev, const edm::EventSetup& es) {
  const auto& geom = es.getData(tkGeom_);
  const auto& topo = es.getData(tkTopo_);
  auto tracks = ev.getHandle(tracks_);
  auto tps = ev.getHandle(tps_);
  auto const& assoc = ev.get(associator_);
  reco::RecoToSimCollection r2s = assoc.associateRecoToSim(tracks, tps);
  reco::SimToRecoCollection s2r = assoc.associateSimToReco(tracks, tps);

  for (size_t i = 0; i < tracks->size(); ++i) {
    edm::RefToBase<reco::Track> ref(tracks, i);
    tIdx_ = i;
    tTp_ = -1;
    tFrac_ = 0;
    tTpBx_ = tTpEv_ = tTpPdg_ = 0;
    tTpPt_ = 0;
    if (auto f = r2s.find(ref); f != r2s.end() && !f->val.empty()) {
      const auto& best = f->val.front();
      tTp_ = best.first.key();
      tFrac_ = best.second;
      tTpBx_ = best.first->eventId().bunchCrossing();
      tTpEv_ = best.first->eventId().event();
      tTpPdg_ = best.first->pdgId();
      tTpPt_ = best.first->pt();
    }
    trk_->Fill();
    const auto& t = (*tracks)[i];
    for (auto it = t.recHitsBegin(); it != t.recHitsEnd(); ++it) {
      const TrackingRecHit* h = *it;
      if (!h->isValid())
        continue;
      DetId id = h->geographicalId();
      // the hits kept in the RECO file carry no position (it is transient, recomputed by the CPE when a track is
      // refitted): place the hit at the position of its cluster, as the tkcl tree does (strip: the middle of the strip)
      LocalPoint lp = h->localPosition();
      hDim_ = h->dimension();
      hCl_ = -1;
      hLen_ = 0;
      auto const* unit = geom.idToDetUnit(id);
      if (auto const* bh = dynamic_cast<const BaseTrackerRecHit*>(h); bh && unit && !bh->isMatched()) {
        auto const& omni = bh->firstClusterRef();
        hCl_ = omni.key();
        if (omni.isStrip()) {
          auto const* sdet = dynamic_cast<const StripGeomDetUnit*>(unit);
          lp = sdet->specificTopology().localPosition(omni.stripCluster().barycenter());
          hLen_ = sdet->specificTopology().localStripLength(lp);
        } else if (omni.isPixel()) {
          auto const* pdet = dynamic_cast<const PixelGeomDetUnit*>(unit);
          auto const& c = omni.pixelCluster();
          lp = pdet->specificTopology().localPosition(MeasurementPoint(c.x(), c.y()));
        }
      }
      auto gp = geom.idToDet(id)->surface().toGlobal(lp);
      hTrk_ = i;
      hDetid_ = id.rawId();
      hSub_ = id.subdetId();
      hLayer_ = topo.layer(id);
      hX_ = gp.x();
      hY_ = gp.y();
      hZ_ = gp.z();
      trkhit_->Fill();
    }
  }
  for (size_t j = 0; j < tps->size(); ++j) {
    const auto& tp = (*tps)[j];
    if (tp.eventId().bunchCrossing() != 0 || tp.charge() == 0 || tp.numberOfTrackerHits() == 0)
      continue;
    TrackingParticleRef ref(tps, j);
    pIdx_ = j;
    pBx_ = tp.eventId().bunchCrossing();
    pEv_ = tp.eventId().event();
    pPdg_ = tp.pdgId();
    pQ_ = tp.charge();
    pGen_ = tp.genParticles().empty() ? 0 : 1;
    pPt_ = tp.pt();
    pEta_ = tp.eta();
    pPhi_ = tp.phi();
    pVx_ = tp.vx();
    pVy_ = tp.vy();
    pVz_ = tp.vz();
    pHits_ = tp.numberOfTrackerHits();
    pLayers_ = tp.numberOfTrackerLayers();
    pPixLayers_ = 0;  // not stored by the TrackingParticle; counted by the scripts from the clusters if needed
    pTrk_ = -1;
    pFrac_ = 0;
    if (auto f = s2r.find(ref); f != s2r.end() && !f->val.empty()) {
      pTrk_ = f->val.front().first.key();
      pFrac_ = f->val.front().second;
    }
    tp_->Fill();
  }
}

void RecoDump::dumpMuons(const edm::Event& ev, const edm::EventSetup& es) {
  const auto& dt = es.getData(dtGeom_);
  const auto& csc = es.getData(cscGeom_);
  const auto& gem = es.getData(gemGeom_);
  const auto& rpc = es.getData(rpcGeom_);
  auto fill = [this](int kind, unsigned detid, int station, int dim, GlobalPoint gp) {
    mKind_ = kind;
    mDetid_ = detid;
    mStation_ = station;
    mDim_ = dim;
    mX_ = gp.x();
    mY_ = gp.y();
    mZ_ = gp.z();
    mu_->Fill();
  };
  if (auto h = ev.getHandle(dtSegments_); h.isValid())
    for (auto const& s : *h)
      fill(1, s.chamberId().rawId(), s.chamberId().station(), s.recHits().size(),
           dt.chamber(s.chamberId())->toGlobal(s.localPosition()));
  if (auto h = ev.getHandle(cscSegments_); h.isValid())
    for (auto const& s : *h)
      fill(2, s.cscDetId().rawId(), s.cscDetId().station(), s.nRecHits(), csc.chamber(s.cscDetId())->toGlobal(s.localPosition()));
  if (auto h = ev.getHandle(gemHits_); h.isValid())
    for (auto const& r : *h)
      fill(3, r.gemId().rawId(), r.gemId().station(), 1, gem.etaPartition(r.gemId())->toGlobal(r.localPosition()));
  if (auto h = ev.getHandle(rpcHits_); h.isValid())
    for (auto const& r : *h)
      fill(4, r.rpcId().rawId(), r.rpcId().station(), 1, rpc.roll(r.rpcId())->toGlobal(r.localPosition()));
}

DEFINE_FWK_MODULE(RecoDump);
