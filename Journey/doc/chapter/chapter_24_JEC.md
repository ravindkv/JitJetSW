# [E+-] Chapter 24, JEC: technical companion

The factorised jet energy corrections of the global tag applied to the jets by PAT: L1FastJet (the pileup offset, CHS
jets), L2Relative and L3Absolute (the response), for the CHS and the PUPPI jets. ONE sample, the mixed event (Rule H of
the Constitution). A step that adds and removes energy (Rule L2): the five sections of Rule B, B3 in one subsection per
ingredient. Script: `test/24_JEC/run_24_JEC.sh`; everything it produces goes to `test/24_JEC/out/`. Every number of
`doc/chapter/chapter_24_JEC.tex` is listed in section 4. All commands are run from `test/` of an initialized
CMSSW_15_0_5 (`cmsenv`), with `J=$CMSSW_BASE/src/JitJetSW/Journey`. Input (Rule E):
`test/15_CaloHit/out/step7_RECO_15_CaloHit.root`. The MiniAOD file of this chapter is the input of chapters 25 to 29.

## 1. The cmsDriver.py commands

The PAT job (the PAT part of step 3 of the 2025 RelVals, `upgradeStepDict['RecoNano']` in
`Configuration/PyReleaseValidation/python/relval_steps.py`), on the RECO file of chapter 15 (REUSE=1 keeps an existing
output):

```
cd $J/test/24_JEC/out
cmsDriver.py step8 --filein file:../../15_CaloHit/out/step7_RECO_15_CaloHit.root \
  --conditions auto:phase1_2025_realistic --era Run3_2025 --geometry DB:Extended -n -1 -s PAT \
  --datatier MINIAODSIM --eventcontent MINIAODSIM --fileout file:step8_MINIAOD_24_JEC.root \
  --customise_commands "process.MINIAODSIMoutput.outputCommands.extend(['keep *_patJets_*_PAT', 'keep *_patJetsPuppi_*_PAT'])" \
  --python_filename ../step8_MINIAOD_24_JEC_cfg.py --no_exec
cmsRun ../step8_MINIAOD_24_JEC_cfg.py > step8_MINIAOD_24_JEC.log 2>&1
```

The customisation keeps the PAT jets before the selection of MiniAOD (`patJets`: all 127 CHS jets, `patJetsPuppi`: all
11 PUPPI jets, with their factors), besides `slimmedJets` (corrected pT > 15 GeV) and `slimmedJetsPuppi` (> 10 GeV).
The job takes about one minute.

## 2. The cmsRun on the python config

`test/24_JEC/jecPayloads_24_JEC_cfg.py` writes the payloads of the global tag to text with the release's
`JetCorrectorDBReader` (`CondTools/JetMET/plugins/JetCorrectorDBReader.cc`), one file per level, the files that
`FactorizedJetCorrector` reads:

```
cd $J/test/24_JEC/out
cmsRun ../jecPayloads_24_JEC_cfg.py gt=auto:phase1_2025_realistic prefix=jec_24_JEC labels=AK4PFchs,AK4PFPuppi \
  > jecPayloads_24_JEC.log 2>&1
```

Output: `jec_24_JEC_<level>_<label>.txt` for the levels L1FastJet, L1RC (AK4PFchs only), L2Relative, L3Absolute,
L2L3Residual and Uncertainty. The tags behind the labels (`gt_24_JEC.txt`): `conddb list 150X_mcRun3_2025_realistic_v1`
and `conddb list <tag>` (needs the conditions database; the script writes a note if it is not reachable).

## 3. The analyzer configs

```
cd $J/test/24_JEC/out
python3 ../../common/recoParams.py ../step8_MINIAOD_24_JEC_cfg.py patJetCorrFactors patJetCorrFactorsPuppi patJets \
  patJetsPuppi selectedPatJets selectedPatJetsPuppi slimmedJets slimmedJetsPuppi \
  updatedPatJetCorrFactorsTransientCorrectedSlimmedDeepFlavour > params_24_JEC.txt
python3 ../jec_24_JEC.py step8_MINIAOD_24_JEC.root ../../15_CaloHit/out/step7_RECO_15_CaloHit.root $PWD/jec_24_JEC \
  ledger_24_JEC.txt > jec_24_JEC.txt
python3 ../jecPages_24_JEC.py jets_24_JEC.txt $PWD/jec_24_JEC jec_24_JEC.pdf "<label>" > jecpages_24_JEC.log
```

- `jec_24_JEC.py` (FWLite):
  - section 1: the PAT jets and their levels; the raw PAT jets against the RECO jets; the slimmed jets; every payload
    file (formula, bins, variables and their ranges); the closure: the cumulative factors of PAT against
    `FactorizedJetCorrector` on the text payloads, for every jet (setJetEta, setJetPt, setJetA, setRho, as
    `JetCorrFactorsProducer` sets them).
  - section 2: L1FastJet of our two CHS jets by hand: the bin, p0, p1, p2, the offset and the factor, and the offset as a
    function of rho; all CHS jets: the offset in pT and energy, the jets at the floor 0.0001, the jets above 10, 15, 20,
    30 GeV after each level.
  - section 3: L2Relative of our two CHS jets: the bin, its pT range and low-pT constant, the pT after L1 at which it is
    evaluated, the factors, the response to `ak4GenJetsNoNu`; the range over the jets above 20 GeV.
  - section 4: the PUPPI jets: L2Relative, the response; the PUPPI L2 at the CHS raw pT and the other way round; all
    11 PUPPI jets.
  - section 5: the leading corrected jets with their generator jets; the Uncertainty payload for our jets
    (`JetCorrectionUncertainty`); the HLT jets of chapter 14 (`hltAK4PFJets`, `hltAK4PFJetsCorrected`).
  - writes `ledger_24_JEC.txt` and `jets_24_JEC.txt` (rho; every PAT jet with raw pT, eta, phi, area, the cumulative
    factors, the corrected pT and its generator jet; the generator jets; the HLT jets).
- `jecPages_24_JEC.py` (`test/common/recoDisplay.py`; the curves with `FactorizedJetCorrector` on the text payloads)
  draws `jec_24_JEC.pdf` and the PNGs `jec_24_JEC_<page>_run1_event1.png`, pages `l1`, `l2pt`, `l2eta`, `steps`,
  `jets`.

## 4. The tables

### 4.1 The ledger (`ledger_24_JEC.txt`, in full)

```
== ledger_24_JEC: the jet energy corrections of the event 1:1:1 (PAT, global tag payloads)

-- 1. Energy: what the corrections remove and add, all jets of patJets / patJetsPuppi [GeV]
   jets       n |      E raw       E L1   E L1L2L3 |         L1       L2L3
   CHS      127 |    40058.6    10455.4    12908.0 |   -29603.2    +2452.5
   PUPPI     11 |     3484.1          -     3999.0 |          -     +514.9

-- 2. Found: our two jets, raw -> L1 -> L2 -> L3 [GeV pT] and the response to ak4GenJetsNoNu
   b    gen 79.82 | CHS 73.62 -> 69.99 -> 79.03 -> 79.03 (0.922 -> 0.990) | PUPPI 69.65 -> 78.79 -> 78.79 (0.873 -> 0.987)
   bbar gen 115.94 | CHS 146.56 -> 124.36 -> 121.94 -> 121.94 (1.264 -> 1.052) | PUPPI 124.47 -> 126.74 -> 126.74 (1.074 -> 1.093)
## ledger rho=39.565 chs_b=79.03 chs_bbar=121.94 puppi_b=78.79 puppi_bbar=126.74
```

### 4.2 The numbers of the subsections (`jec_24_JEC.txt`, in full, and `jecpages_24_JEC.log`)

```
== jec_24_JEC: the jet energy corrections of the event 1:1:1, the mixed event
rho (fixedGridRhoFastjetAll) 39.565 GeV; 50 offline vertices (offlinePrimaryVertices)
b    generator jet: ak4GenJetsNoNu pT 79.82 eta -1.586 (the reference of the response)
bbar generator jet: ak4GenJetsNoNu pT 115.94 eta -3.746 (the reference of the response)

-- 1. The PAT job and the payloads
   AK4PFchs   patJets: 127 jets (all ak4PFJetsCHS jets of the RECO file, 127), levels Uncorrected, L1FastJet, L2Relative, L3Absolute, set patJetCorrFactors
      raw jets of PAT = the RECO jets, in the same order of raw pT: True
      slimmedJets: 9 jets, corrected pT 15.05 to 121.94 GeV (selectedPatJets: pt > 15); levels Uncorrected, L1FastJet, L2Relative, L3Absolute, set patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour
   AK4PFPuppi patJetsPuppi: 11 jets (all ak4PFJetsPuppi jets of the RECO file, 11), levels Uncorrected, L2Relative, L3Absolute, set patJetCorrFactorsPuppi
      raw jets of PAT = the RECO jets, in the same order of raw pT: True
      slimmedJetsPuppi: 9 jets, corrected pT 10.03 to 126.74 GeV (selectedPatJetsPuppi: pt > 10); levels Uncorrected, L2Relative, L3Absolute, set patJetCorrFactorsTransientCorrectedSlimmedPuppiWithDeepTags
   the payloads of AK4PFchs in the global tag (jec_24_JEC_<level>_AK4PFchs.txt):
     L1FastJet: bins in JetEta: 82 (-5.191 to 5.191); variables Rho, JetPt, JetA; formula max(0.0001,1-(z/y)*([1]*(x-[0])*(1.+[2]*log(y/15.))))
           range of Rho: lower edge 0 to 0, upper edge 120 to 120 over the bins
           range of JetPt: lower edge 8 to 8, upper edge 6800 to 6800 over the bins
           range of JetA: lower edge 0 to 0, upper edge 10 to 10 over the bins
     L1RC: bins in JetEta: 82 (-5.191 to 5.191); variables JetPt, JetA, Rho; formula max(0.0001,1-(y/x)*([0]+[1]*(z-2.00)+[2]*pow(z-2.00,2)))
           range of JetPt: lower edge 1 to 1, upper edge 3500 to 3500 over the bins
           range of JetA: lower edge 0 to 0, upper edge 10 to 10 over the bins
           range of Rho: lower edge 0 to 0, upper edge 200 to 200 over the bins
     L2Relative: bins in JetEta: 82 (-5.191 to 5.191); variables JetPt; formula max(0.0001,((x<[10])*([9]))+((x>=[10])*([0]+([1]/(pow(log10(x),2)+[2]))+([3]*exp(-([4]*((log10(x)-[5])*(log10(x)-[5])))))+([6]*exp(-([7]*((log10(x)-[8])*(log10(x)-[8]))))))))
           range of JetPt: lower edge 3.21282 to 4.76853, upper edge 47.0675 to 3670.53 over the bins
     L3Absolute: bins in JetEta: 1 (-5.191 to 5.191); variables JetPt; formula 1
           range of JetPt: lower edge 1 to 1, upper edge 10000 to 10000 over the bins
     L2L3Residual: bins in JetEta: 1 (-5.191 to 5.191); variables JetPt; formula 1
           range of JetPt: lower edge 4 to 4, upper edge 5000 to 5000 over the bins
     Uncertainty: bins in JetEta: 40; per bin a table in JetPt
   the payloads of AK4PFPuppi in the global tag (jec_24_JEC_<level>_AK4PFPuppi.txt):
     L1FastJet: bins in JetEta: 1 (-5.191 to 5.191); variables Rho, JetPt, JetA; formula 1
           range of Rho: lower edge 0 to 0, upper edge 200 to 200 over the bins
           range of JetPt: lower edge 10 to 10, upper edge 3000 to 3000 over the bins
           range of JetA: lower edge 0 to 0, upper edge 10 to 10 over the bins
     L1RC: not in the collection
     L2Relative: bins in JetEta: 82 (-5.191 to 5.191); variables JetPt; formula max(0.0001,((x<[10])*([9]))+((x>=[10])*([0]+([1]/(pow(log10(x),2)+[2]))+([3]*exp(-([4]*((log10(x)-[5])*(log10(x)-[5])))))+([6]*exp(-([7]*((log10(x)-[8])*(log10(x)-[8]))))))))
           range of JetPt: lower edge 1.73781 to 12.1215, upper edge 45.0962 to 5532.27 over the bins
     L3Absolute: bins in JetEta: 1 (-5.191 to 5.191); variables JetPt; formula 1
           range of JetPt: lower edge 1 to 1, upper edge 10000 to 10000 over the bins
     L2L3Residual: bins in JetEta: 1 (-5.191 to 5.191); variables JetPt; formula 1
           range of JetPt: lower edge 4 to 4, upper edge 5000 to 5000 over the bins
     Uncertainty: bins in JetEta: 40; per bin a table in JetPt
   PAT against FactorizedJetCorrector on the text payloads (rho 39.565, the area of each jet):
     AK4PFchs   127 jets, largest difference of a cumulative factor 5.2e-06
     AK4PFPuppi 11 jets, largest difference of a cumulative factor 6.6e-06

-- 2. L1FastJet: the pileup offset (AK4PFchs)
   formula max(0.0001,1-(z/y)*([1]*(x-[0])*(1.+[2]*log(y/15.)))); x = Rho, y = JetPt (raw), z = JetA; each clamped to its range
   b    CHS jet: raw pT 73.62 eta -1.575 area 0.4987; bin 22 (-1.653 to -1.566): p0 4.0456 p1 0.3935 p2 -0.3006; ranges Rho 0-120, JetPt 8-6800, JetA 0-10
        offset = A p1 (rho - p0) (1 + p2 ln(pT/15)) = 0.4987 x 0.3935 x (39.565 - 4.0456) x (1 + -0.3006 x 1.5909) = 3.64 GeV; rho A = 19.73 GeV; factor 1 - offset/pT = 0.9506 (by hand) 0.9506 (PAT); pT after L1 69.99
        at rho   0.00: offset -0.41 GeV
        at rho  20.00: offset 1.63 GeV
        at rho  39.56: offset 3.64 GeV
        at rho  70.00: offset 6.75 GeV
        at rho 120.00: offset 11.87 GeV
        at rho 150.00: offset 11.87 GeV
   bbar CHS jet: raw pT 146.56 eta -3.762 area 0.4987; bin 7 (-3.839 to -3.664): p0 1.3964 p1 1.1022 p2 0.0256; ranges Rho 0-120, JetPt 8-6800, JetA 0-10
        offset = A p1 (rho - p0) (1 + p2 ln(pT/15)) = 0.4987 x 1.1022 x (39.565 - 1.3964) x (1 + 0.0256 x 2.2794) = 22.20 GeV; rho A = 19.73 GeV; factor 1 - offset/pT = 0.8485 (by hand) 0.8485 (PAT); pT after L1 124.36
        at rho   0.00: offset -0.81 GeV
        at rho  20.00: offset 10.82 GeV
        at rho  39.56: offset 22.20 GeV
        at rho  70.00: offset 39.90 GeV
        at rho 120.00: offset 68.99 GeV
        at rho 150.00: offset 68.99 GeV
   all 127 CHS jets: raw sum pT 1963.5, after L1 635.9 (offset 1327.6 GeV); energy 40058.6 -> 10455.4 (29603.2 GeV removed)
      of the energy removed, 27380.0 GeV in the 64 jets beyond abs(eta) = 3 (16667.5 GeV in those below 20 GeV raw)
      sum of rho A over the jets 2013.2 GeV; 22 jets at the floor 0.0001 (offset larger than the jet), 312.3 GeV raw
      jets above 10 GeV: raw  78, after L1  11, after L1L2L3  19
      jets above 15 GeV: raw  50, after L1   6, after L1L2L3   9
      jets above 20 GeV: raw  29, after L1   3, after L1L2L3   5
      jets above 30 GeV: raw   6, after L1   2, after L1L2L3   2
      L1 factor of the 29 jets above 20 GeV raw: 0.000 to 0.951
   L1FastJet of AK4PFPuppi in the global tag: formula "1", 1 bin; not asked by patJetCorrFactorsPuppi
   L1RC of AK4PFchs (random cones): formula max(0.0001,1-(y/x)*([0]+[1]*(z-2.00)+[2]*pow(z-2.00,2))); not asked by PAT

-- 3. L2Relative and L3Absolute: the response (AK4PFchs)
   formula max(0.0001,((x<[10])*([9]))+((x>=[10])*([0]+([1]/(pow(log10(x),2)+[2]))+([3]*exp(-([4]*((log10(x)-[5])*(log10(x)-[5])))))+([6]*exp(-([7]*((log10(x)-[8])*(log10(x)-[8])))))))); x = JetPt after the previous levels, clamped to its range
   L3Absolute: formula "1" (= 1), L2L3Residual: formula "1" (data only; not asked by PAT for simulation)
   b    CHS jet: bin 22 (-1.653 to -1.566), JetPt range 4.54 to 1624.44, constant 1.2665 below 8.0 GeV; evaluated at 69.99 GeV (after L1): L2 alone 1.1292, L3 alone 1.0000
        raw 73.62 -> L1 69.99 -> L2 79.03 -> L3 79.03 GeV; total factor 1.0734; response to ak4GenJetsNoNu (79.82): raw 0.922, after L1 0.877, corrected 0.990
   bbar CHS jet: bin 7 (-3.839 to -3.664), JetPt range 4.11 to 235.06, constant 1.1985 below 12.0 GeV; evaluated at 124.36 GeV (after L1): L2 alone 0.9805, L3 alone 1.0000
        raw 146.56 -> L1 124.36 -> L2 121.94 -> L3 121.94 GeV; total factor 0.8320; response to ak4GenJetsNoNu (115.94): raw 1.264, after L1 1.073, corrected 1.052
   L2 alone of the 29 CHS jets above 20 GeV raw: 0.980 to 1.835
      the largest: raw 21.90 eta 2.686, 2.73 GeV after L1 (the constant of its bin below its threshold), corrected 5.00
   all CHS jets: energy after L1 10455.4 -> after L2L3 12908.0 (2452.5 GeV added); sum pT 635.9 -> 773.3

-- 4. PUPPI jets (AK4PFPuppi): L2Relative and L3Absolute only
   b    PUPPI jet: raw pT 69.65 eta -1.575 area 0.5086; bin 22 (-1.653 to -1.566), JetPt range 3.66 to 2039.70: L2 1.1312, L3 1.0000 -> 78.79 GeV; response raw 0.873, corrected 0.987
        the PUPPI L2 at the raw pT of the CHS jet (73.62 GeV): 1.1305; the CHS L2 alone at the PUPPI raw pT: 1.1293
   bbar PUPPI jet: raw pT 124.47 eta -3.753 area 0.5086; bin 7 (-3.839 to -3.664), JetPt range 11.02 to 223.13: L2 1.0182, L3 1.0000 -> 126.74 GeV; response raw 1.074, corrected 1.093
        the PUPPI L2 at the raw pT of the CHS jet (146.56 GeV): 1.0012; the CHS L2 alone at the PUPPI raw pT: 0.9804
   all 11 PUPPI jets: raw sum pT 278.2 -> 324.6; energy 3484.1 -> 3999.0 (514.9 GeV added)
      PUPPI jet raw 124.47 eta -3.753 -> 126.74 (L2 1.018)  ak4GenJetsNoNu 115.94
      PUPPI jet raw  69.65 eta -1.575 ->  78.79 (L2 1.131)  ak4GenJetsNoNu 79.82
      PUPPI jet raw  20.88 eta  1.165 ->  23.38 (L2 1.120)  ak4GenJetsNoNu 13.76
      PUPPI jet raw   7.45 eta -2.664 ->  17.19 (L2 2.308)  no generator jet
      PUPPI jet raw   7.23 eta -2.711 ->  16.68 (L2 2.308)  ak4GenJetsNoNu 3.70
      PUPPI jet raw  11.01 eta -2.025 ->  13.76 (L2 1.250)  ak4GenJetsNoNu 12.40
      PUPPI jet raw   9.50 eta  0.644 ->  10.28 (L2 1.081)  no generator jet
      PUPPI jet raw   8.73 eta  1.829 ->  10.27 (L2 1.176)  ak4GenJetsNoNu 13.33
      PUPPI jet raw   5.95 eta  4.835 ->  10.03 (L2 1.685)  no generator jet
      PUPPI jet raw   5.42 eta  2.510 ->   9.21 (L2 1.700)  no generator jet
      PUPPI jet raw   7.96 eta -1.306 ->   8.28 (L2 1.040)  ak4GenJetsNoNu 6.18

-- 5. The jets after the corrections; the uncertainty; the HLT corrections of chapter 14
   CHS jets above 30 GeV: raw 6, corrected 2; of the corrected, without a generator jet within 0.4: 0
      CHS   raw 146.56 eta -3.762 area 0.499  L1 0.849  L2L3 0.980  -> 121.94   ak4GenJetsNoNu 115.94 (corrected/gen 1.052)
      CHS   raw  73.62 eta -1.575 area 0.499  L1 0.951  L2L3 1.129  ->  79.03   ak4GenJetsNoNu 79.82 (corrected/gen 0.990)
      CHS   raw  32.08 eta  0.417 area 0.519  L1 0.793  L2L3 1.121  ->  28.51   no generator jet
      CHS   raw  36.69 eta -2.633 area 0.658  L1 0.487  L2L3 1.425  ->  25.45   ak4GenJetsNoNu 3.70 (corrected/gen 6.885)
      CHS   raw  38.26 eta -3.569 area 0.479  L1 0.476  L2L3 1.220  ->  22.23   ak4GenJetsNoNu 4.59 (corrected/gen 4.842)
      CHS   raw  28.20 eta -2.620 area 0.519  L1 0.485  L2L3 1.436  ->  19.64   no generator jet
      CHS   raw  23.06 eta  0.698 area 0.489  L1 0.716  L2L3 1.156  ->  19.09   no generator jet
      CHS   raw  19.70 eta  1.200 area 0.449  L1 0.661  L2L3 1.234  ->  16.07   ak4GenJetsNoNu 13.76 (corrected/gen 1.168)
   PUPPI jets above 30 GeV: raw 2, corrected 2; of the corrected, without a generator jet within 0.4: 0
      PUPPI raw 124.47 eta -3.753 area 0.509  L1 1.000  L2L3 1.018  -> 126.74   ak4GenJetsNoNu 115.94 (corrected/gen 1.093)
      PUPPI raw  69.65 eta -1.575 area 0.509  L1 1.000  L2L3 1.131  ->  78.79   ak4GenJetsNoNu 79.82 (corrected/gen 0.987)
      PUPPI raw  20.88 eta  1.165 area 0.539  L1 1.000  L2L3 1.120  ->  23.38   ak4GenJetsNoNu 13.76 (corrected/gen 1.699)
      PUPPI raw   7.45 eta -2.664 area 0.489  L1 1.000  L2L3 2.308  ->  17.19   no generator jet
      PUPPI raw   7.23 eta -2.711 area 0.519  L1 1.000  L2L3 2.308  ->  16.68   ak4GenJetsNoNu 3.70 (corrected/gen 4.512)
      PUPPI raw  11.01 eta -2.025 area 0.409  L1 1.000  L2L3 1.250  ->  13.76   ak4GenJetsNoNu 12.40 (corrected/gen 1.110)
      PUPPI raw   9.50 eta  0.644 area 0.499  L1 1.000  L2L3 1.081  ->  10.28   no generator jet
      PUPPI raw   8.73 eta  1.829 area 0.499  L1 1.000  L2L3 1.176  ->  10.27   ak4GenJetsNoNu 13.33 (corrected/gen 0.770)
   uncertainty of the CHS   b    jet (Uncertainty payload, at the corrected pT 79.03, eta -1.575): +-0.0270 (2.13 GeV)
   uncertainty of the CHS   bbar jet (Uncertainty payload, at the corrected pT 121.94, eta -3.762): +-0.0288 (3.51 GeV)
   uncertainty of the PUPPI b    jet (Uncertainty payload, at the corrected pT 78.79, eta -1.575): +-0.0270 (2.13 GeV)
   uncertainty of the PUPPI bbar jet (Uncertainty payload, at the corrected pT 126.74, eta -3.753): +-0.0286 (3.63 GeV)
   HLT (chapter 14) b    jet: raw 79.52 -> corrected 83.76 (factor 1.0533; AK4PFHLT); offline CHS 73.62 -> 79.03, PUPPI 69.65 -> 78.79
   HLT (chapter 14) bbar jet: raw 146.52 -> corrected 120.94 (factor 0.8254; AK4PFHLT); offline CHS 146.56 -> 121.94, PUPPI 124.47 -> 126.74
   slimmedGenJets (ak4GenJetsNoNu above 8 GeV): 27 jets; b 79.82, bbar 115.94
```

```
l1 page: offset at rho 39.565 / at rho >= 120: b 3.64 / 11.87, bbar 22.20 / 68.99
steps page: CHS b 73.62 -> 69.99 -> 79.03 -> 79.03; CHS bbar 146.56 -> 124.36 -> 121.94 -> 121.94; PUPPI b 69.65 -> 69.65 -> 78.79 -> 78.79; PUPPI bbar 124.47 -> 124.47 -> 126.74 -> 126.74
  page jec_24_JEC_l1_run1_event1.png
  page jec_24_JEC_l2pt_run1_event1.png
  page jec_24_JEC_l2eta_run1_event1.png
  page jec_24_JEC_steps_run1_event1.png
  page jec_24_JEC_jets_run1_event1.png
```

The tags of the global tag (`gt_24_JEC.txt`):

```
== global tag auto:phase1_2025_realistic = 150X_mcRun3_2025_realistic_v1: the jet corrections of the offline jets (conddb list; record, label, tag)
JetCorrectionsRecord AK4Calo JetCorrectorParametersCollection_Autumn18_V8_MC_AK4Calo
JetCorrectionsRecord AK4PF JetCorrectorParametersCollection_Summer19UL17_V5_MC_AK4PF
JetCorrectionsRecord AK4PFPuppi JetCorrectorParametersCollection_Winter23_AK4PFPuppi_offline_v1
JetCorrectionsRecord AK4PFchs JetCorrectorParametersCollection_Winter23_AK4PFchs_offline_v1
JetCorrectionsRecord AK8PFPuppi JetCorrectorParametersCollection_Winter23_AK8PFPuppi_offline_v1
== JetCorrectorParametersCollection_Winter23_AK4PFPuppi_offline_v1
Since: Run   Insertion Time       Payload                                   Object Type                        
-----------  -------------------  ----------------------------------------  --------------------------------   
1            2023-07-07 17:10:54  699efe7f82844068125844dc066a2aee2a275de4  JetCorrectorParametersCollection   
 
== JetCorrectorParametersCollection_Winter23_AK4PFchs_offline_v1
Since: Run   Insertion Time       Payload                                   Object Type                        
-----------  -------------------  ----------------------------------------  --------------------------------   
1            2023-07-07 17:10:50  41d607201f07338a06b5c5a76edc13bd991cabb3  JetCorrectorParametersCollection   
 
```

### 4.3 The parameters (`params_24_JEC.txt`)

| module | parameter | value |
|---|---|---|
| `patJetCorrFactors` | `src`, `payload`, `levels` | `ak4PFJetsCHS`, `AK4PFchs`, L1FastJet L2Relative L3Absolute |
| | `rho`, `useRho`, `primaryVertices`, `useNPV`, `flavorType`, `emf` | `fixedGridRhoFastjetAll`, True, `offlinePrimaryVertices`, True, J, False |
| `patJetCorrFactorsPuppi` | `src`, `payload`, `levels` | `ak4PFJetsPuppi`, `AK4PFPuppi`, L2Relative L3Absolute |
| `selectedPatJets`, `selectedPatJetsPuppi` | `cut` | `pt > 15`, `pt > 10` (corrected pT) |
| `slimmedJets`, `slimmedJetsPuppi` | `src` | `updatedPatJetsTransientCorrectedSlimmedDeepFlavour`, `...SlimmedPuppiWithDeepTags` (the jets corrected a second time with the same levels, `applyDeepBtagging_cff.py`) |
| payloads | `AK4PFchs`, `AK4PFPuppi` of `150X_mcRun3_2025_realistic_v1` | `JetCorrectorParametersCollection_Winter23_AK4PFchs_offline_v1`, `..._AK4PFPuppi_offline_v1` (inserted 2023-07-07) |

The full effective configuration of the modules, as the job ran them, is in `test/24_JEC/out/params_24_JEC.txt`.
The C++ behind the parameters (`R` = `$CMSSW_RELEASE_BASE/src`): `R/PhysicsTools/PatAlgos/plugins/JetCorrFactorsProducer.cc`
(the levels evaluated on the raw jet, `correctedP4(0)` for PAT jets, lines 260-266; rho, area and NPV set, lines
349-353); `R/CondFormats/JetMETObjects/src/FactorizedJetCorrector.cc` (the levels one after the other, each on the jet
corrected by the previous ones); `R/CondFormats/JetMETObjects/src/SimpleJetCorrector.cc` (the variables clamped to
their range, line 92).

### 4.4 The pages

| figure | file | what |
|---|---|---|
| 24.2 | `jec_24_JEC_l1_run1_event1.png` | L1FastJet: the offset of our two CHS jets against rho, and rho A |
| 24.3 | `jec_24_JEC_l2pt_run1_event1.png` | L2Relative against pT in the eta bins of our jets, CHS and PUPPI |
| 24.4 | `jec_24_JEC_l2eta_run1_event1.png` | L2Relative against eta at 30 and 100 GeV, CHS and PUPPI |
| 24.5 | `jec_24_JEC_steps_run1_event1.png` | our two jets level by level against the generator jets |
| 24.6 | `jec_24_JEC_jets_run1_event1.png` | all CHS and PUPPI jets: corrected against raw pT |

### 4.5 The open problems (relative to `$CMSSW_RELEASE_BASE/src`)

The numbers of the event in section 24.5 come from `jec_24_JEC.txt` (sections 2-4: the factors and corrected pT of our
CHS and PUPPI jets, the offsets at rho 39.565, 70 and 120 GeV, rho A) and from the Phase-2 payloads evaluated as
described below.

The configurations compared (no cmsRun job on the event; `process.dumpPython()` of every module of each, 2918 in
Phase-2, 2894 in 2025, compared module by module; the scheduled part checked with the dependency closure of
`slimmedJets` and `slimmedJetsPuppi`, the PAT modules run unscheduled from `patTask`):

```
cmsDriver.py step3 -s RAW2DIGI,RECO,RECOSIM,PAT --conditions auto:phase2_realistic_T33 --era Phase2C17I13M9 \
  --geometry ExtendedRun4D110 --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename p2_recopat_cfg.py --no_exec
cmsDriver.py step3 -s RAW2DIGI,L1Reco,RECO,RECOSIM,PAT --conditions auto:phase1_2025_realistic --era Run3_2025 \
  --geometry DB:Extended --datatier GEN-SIM-RECO,MINIAODSIM --eventcontent FEVTDEBUGHLT,MINIAODSIM -n 1 \
  --filein file:dummy.root --python_filename r3_recopat_cfg.py --no_exec
python3 dumpmods.py p2_recopat_cfg.py p2mods ; python3 dumpmods.py r3_recopat_cfg.py r3mods
python3 closure.py p2_recopat_cfg.py slimmedJets,slimmedJetsPuppi   # 598 modules (Phase-2), 679 (2025)
conddb list 150X_mcRun4_realistic_v1 ; conddb list 150X_mcRun3_2025_realistic_v1      # grep JetCorrectionsRecord
conddb list JetCorrectorParametersCollection_<tag>                                     # IOVs, insertion, hashes below
cmsRun jecDump_cfg.py gt=auto:phase2_realistic_T33 tag=p2      # JetCorrectorDBReader, createTextFile=True,
cmsRun jecDump_cfg.py gt=auto:phase1_2025_realistic tag=r3     #   labels AK4PFchs AK4PFPuppi AK8PFPuppi AK4PFPuppiHLT AK4PF
python3 parsePayload.py payloads/*.txt                         # bins, formula, variable ranges
python3 evalJEC.py                                             # FactorizedJetCorrector on the raw jets of our event
```

`jecDump_cfg.py` is an `EmptySource` (run 1, one event) with the `GlobalTag` of the key and one
`JetCorrectorDBReader` per label (`payloadName`, `globalTag` = file prefix, `printScreen=False`, `createTextFile=True`);
the reader writes `<prefix>_<level>_<label>.txt` (`R/CondTools/JetMET/plugins/JetCorrectorDBReader.cc`, lines 77-81).
The release has no `CondTools/JetMET/test/` directory, so the config was written for this section. `evalJEC.py` loads
`libCondFormatsJetMETObjects`, builds a `FactorizedJetCorrector` from the text files and calls `setJetEta`, `setJetPt`,
`setJetA`, `setRho`, `getSubCorrections()` (cumulative factors), as `JetCorrFactorsProducer` does
(`R/PhysicsTools/PatAlgos/plugins/JetCorrFactorsProducer.cc`, lines 260-276 and 349-360). Scripts, logs and payload
texts: `` (`jecDump_cfg.py`, `jecDump_p2.log`, `jecDump_r3.log`, `payloads/`, `parsePayload.py`,
`evalJEC.py`, `evalJEC.txt`, `closure.py`, `p2_closure.txt`, `r3_closure.txt`, `gt_p2.txt`, `gt_r3.txt`, `tags_iov.txt`).

The result of the comparison:

```
200 modules whose label matches CorrFactor|updatedPat|fixedGridRho|slimmedJet|patJet|Corrector|selectedPatJet: 200 SAME, 0 DIFF
  among them (run, in the closure of slimmedJets/slimmedJetsPuppi):
  patJetCorrFactors SAME (L1FastJet L2Relative L3Absolute, AK4PFchs, src ak4PFJetsCHS, rho fixedGridRhoFastjetAll,
                          primaryVertices offlinePrimaryVertices, useNPV True, useRho True)
  patJetCorrFactorsPuppi SAME (L2Relative L3Absolute, AK4PFPuppi, src ak4PFJetsPuppi, same rho / vertices)
  patJets SAME; patJetsPuppi SAME; selectedPatJets SAME (pt > 15); selectedPatJetsPuppi SAME (pt > 10)
  slimmedJetsNoDeepFlavour SAME; slimmedJetsPuppiNoDeepTags SAME
  patJetCorrFactorsSlimmedDeepFlavour SAME, patJetCorrFactorsSlimmedPuppiWithDeepTags SAME (levels empty: uncorrect)
  patJetCorrFactorsTransientCorrectedSlimmedDeepFlavour SAME (L1FastJet L2Relative L3Absolute, AK4PFchs,
                          offlineSlimmedPrimaryVertices); patJetCorrFactorsTransientCorrectedSlimmedPuppiWithDeepTags SAME
                          (L2Relative L3Absolute, AK4PFPuppi)
  updatedPatJetsSlimmedDeepFlavour, updatedPatJetsTransientCorrectedSlimmedDeepFlavour,
  updatedPatJetsSlimmedPuppiWithDeepTags, updatedPatJetsTransientCorrectedSlimmedPuppiWithDeepTags SAME
  slimmedJets SAME; slimmedJetsPuppi SAME; fixedGridRhoFastjetAll SAME (gridSpacing 0.55, maxRapidity 5, particleFlow)
  ak4PFCHSL1FastjetCorrector, ak4PFCHSL2RelativeCorrector, ak4PFCHSL3AbsoluteCorrector, ak4PFCHSL1FastL2L3Corrector SAME
                          (read by patMuons)
  also SAME: patJetCorrFactorsAK8Puppi, patJetCorrFactorsAK8PFPuppiSoftDrop(Subjets), patJetsAK8Puppi, slimmedJetsAK8
inputs: ak4PFJetsCHS SAME (src pfNoPileUpJME); ak4PFJetsPuppi SAME (srcWeights puppi); ak8PFJetsPuppi SAME;
  pfPileUpJME SAME; pfNoPileUpJME SAME; goodOfflinePrimaryVertices SAME; offlinePrimaryVertices SAME
DIFF that matter here:
  puppi DIFF (DeltaZCut 0.1 vs 0.3; EtaMinUseDeltaZ 4.0 vs 2.4; algos: Phase-2 {0-2.5, 2.5-3.5 central; 3.5-10 forward
       MinNeutralPt 2.0, slope 0.08, RMSEtaSF 1.0, MedEtaSF 0.75} vs 2025 {0-2.5 central; 2.5-3.0, 3.0-10 forward,
       MinNeutralPt 1.7/2.0, slope 0.08/0.08, RMSEtaSF 1.2/0.95, MedEtaSF 0.9/0.75}); packedpuppi DIFF likewise
  primaryVertexAssociationJME DIFF (maxDzForPrimaryAssignment 0.1 vs 0.3, EtaMinUseDz 4.0 vs 2.4; not in the closure:
       "not run by default", its parameters copied into puppi)
  unsortedOfflinePrimaryVertices DIFF (TkFilterParameters.maxEta 4.0 vs 2.4, plus the vertex time)
  particleFlowBlock DIFF (Phase-2 has the links TRACK:HFEM and TRACK:HFHAD, lines 200 and 208 of the dump)
GlobalTag toGet: no JetCorrectionsRecord override in either config; es_prefer: none for jets
```

The jet energy correction tags (`JetCorrectionsRecord`, `conddb list` of the two global tags, then of each tag; one
IOV from run 1 in every tag):

```
label        150X_mcRun4_realistic_v1 (Phase-2)                         150X_mcRun3_2025_realistic_v1 (2025)
AK4PFchs     ..._Winter22Run3_V1_MC_AK4PFchs   2022-06-30 09:18:59 a8c084ec..  ..._Winter23_AK4PFchs_offline_v1   2023-07-07 17:10:50 41d60720..
AK4PFPuppi   ..._Winter22Run3_V1_MC_AK4PFPuppi 2022-06-30 09:19:02 e03e9aba..  ..._Winter23_AK4PFPuppi_offline_v1 2023-07-07 17:10:54 699efe7f..
AK8PFPuppi   ..._Winter22Run3_V1_MC_AK8PFPuppi 2022-06-30 09:19:17 28c2e487..  ..._Winter23_AK8PFPuppi_offline_v1 2023-07-07 17:10:58 a5944470..
AK4PF        ..._PhaseIIFall17_V5_MC_AK4PF     2017-11-23 19:51:51 376d0033..  ..._Summer19UL17_V5_MC_AK4PF       2020-06-25 08:07:45 3f670015..
AK8PF        ..._PhaseIIFall17_V5_MC_AK8PF     2017-11-23 19:52:20 06510536..  ..._Summer19UL17_V5_MC_AK8PF
AK8PFchs     ..._PhaseIIFall17_V5_MC_AK8PFchs  2017-11-23 19:52:30 e7535437..  ..._Summer19UL18_V5_MC_AK8PFchs
AK4PFPuppiHLT ..._Phase2Spring23ticlv4_MC_AK4PFPuppiHLT_v1 2023-09-21 08:50:47 15810217..  ..._Run3Summer21_MC_AK4PFPuppiHLT
(full hashes in tags_iov.txt; 48 labels in the record of each tag; the other labels carry older Run-1/Run-2 or Run-3 HLT
 names: CSA14, Fall12, Jec11, Summer16, Autumn18, Run3Summer21, Run3Winter24Digi, ...)
The only names with Phase2/PhaseII in the record of the Phase-2 tag: PhaseIIFall17_V5_MC (AK4PF, AK8PF, AK8PFchs) and
Phase2Spring23ticlv4 (AK4PFPuppiHLT).
```

What the payloads contain (`jecDump_*.log`, `parsePayload.py`):

```
levels stored: AK4PFchs, AK4PF: L2Relative L3Absolute L2L3Residual Uncertainty L1FastJet (+ L1RC in 2025 only);
               AK4PFPuppi, AK8PFPuppi: L2Relative L3Absolute L2L3Residual Uncertainty L1FastJet
text identical in the two tags: L1FastJet AK4PFPuppi and AK8PFPuppi (formula "1", one bin, Rho 0-200, JetPt 10-3000,
               JetA 0-10, no parameter); L3Absolute of all labels (formula "1", JetPt 1-10000, no parameter);
               L2L3Residual of all labels (formula "1", JetPt 4-5000, no parameter); L2Relative AK8PFPuppi (82 bins)
different: L1FastJet AK4PFchs, L2Relative AK4PFchs, L2Relative AK4PFPuppi, Uncertainty of every label
L1FastJet AK4PFchs: formula max(0.0001,1-(z/y)*([1]*(x-[0])*(1.+[2]*log(y/15.)))), x=Rho, y=JetPt, z=JetA, 82 bins
               -5.191..5.191; Phase-2: Rho 0-70, JetPt 8-6500 in every bin; 2025: Rho 0-120, JetPt 8-6800 in every bin
  bin -3.839..-3.664: Phase-2 p0 1.54596 p1 1.08343 p2 0.0382203; 2025 p0 1.39641 p1 1.10217 p2 0.0255809
  bin -1.653..-1.566: Phase-2 p0 3.24145 p1 0.319957 p2 -0.395708; 2025 p0 4.04557 p1 0.393515 p2 -0.300594
L2Relative AK4PFchs/AK4PFPuppi: 82 bins, same edges in both tags (-5.191 -4.889 ... -1.653 -1.566 -1.479 ... 5.191);
  formula of the same form: Phase-2 constant [9] below a fixed 10 GeV (CHS) / 14 GeV (PUPPI), 2025 below [10] per bin
  JetPt range of the bin -3.839..-3.664: CHS 4.84-231.1 (Phase-2), 4.11-235.1 (2025); bin -1.653..-1.566: 5.35-2081.6,
  4.54-1624.4; most forward bin -5.191..-4.889: 4.53-47.4, 3.65-48.0
AK4PFPuppiHLT (Phase-2): 19 bins -5.2..5.2, L1FastJet and L3Absolute formula "1" (chapter 14)
```

The evaluation on the raw jets of our 2025 event (`evalJEC.txt`; inputs from the brief: rho 39.6 GeV; b jet eta
-1.59, raw CHS 73.6 GeV area 0.499, raw PUPPI 69.7 GeV area 0.509; bbar jet eta -3.75, raw CHS 146.6 GeV area 0.499,
raw PUPPI 124.5 GeV):

```
rho 39.6       cumulative factors (L1, L1L2, L1L2L3)        corrected
b CHS      2025 0.9505 1.0733 1.0733   79.0 GeV   Phase-2 0.9708 1.0773 1.0773   79.3 GeV
bbar CHS   2025 0.8483 0.8318 0.8318  121.9 GeV   Phase-2 0.8474 0.8283 0.8283  121.4 GeV
b PUPPI    2025 1.1312 1.1312          78.8 GeV   Phase-2 1.1316 1.1316          78.9 GeV
bbar PUPPI 2025 1.0182 1.0182         126.8 GeV   Phase-2 1.0154 1.0154         126.4 GeV
L2Relative alone: b CHS 1.1292 (2025), 1.1097 (Phase-2); bbar CHS 0.9805, 0.9774
offset pT_raw*(1-L1) [GeV] at rho = 39.6 / 70 / 100 / 120 / 123.75:
  b CHS    2025  3.64  6.76  9.83 11.88 11.88     Phase-2 2.15 3.95 3.95 3.95 3.95
  bbar CHS 2025 22.24 39.93 57.39 69.03 69.03     Phase-2 22.37 40.23 40.23 40.23 40.23
rho*A = 39.6*0.499 = 19.76 GeV; 200/64*39.6 = 123.75 GeV
PUPPI factors identical at rho 39.6, 70, 120 (no rho in L2Relative)
```

The 2025 numbers were computed from the payload text before the PAT job of this chapter ran; the PAT job reproduces
them (`jec_24_JEC.txt`, sections 3-4): total factors 1.0734, 0.8320, 1.1312, 1.0182 and corrected pT 79.03, 121.94,
78.79 and 126.74 GeV for the CHS b, CHS bbar, PUPPI b and PUPPI bbar jets, the same in `slimmedJets` /
`slimmedJetsPuppi` as in `patJets` / `patJetsPuppi` (for `slimmedJets` the correction is redone from `correctedP4(0)`,
the raw jet, `JetCorrFactorsProducer.cc` lines 260-266). With the exact raw pT, eta and area of the jets the 2025 offsets
are 3.64 and 22.20 GeV at rho 39.565 (the table above used the rounded 73.6 / 146.6 GeV, eta -1.59 / -3.75, area 0.499);
rho A = 19.73 GeV.

The claims of section 24.5 and where they were checked (`R` = `$CMSSW_RELEASE_BASE/src`):
- The default Phase-2 version and its global tag: as in chapter 15 (`doc/chapter/chapter_15_CaloHit.md`, section 4.5).
- The modules the same: the comparison above; `R/PhysicsTools/PatAlgos/python/recoLayer0/jetCorrFactors_cfi.py`
  lines 9-17 (src, payload, levels), 34-35 (useNPV, primaryVertices), 41-42 (useRho, rho);
  `R/PhysicsTools/PatAlgos/python/slimming/miniAOD_tools.py` lines 410-411 (`addJetCollection ... jetCorrections =
  ('AK4PFPuppi', ['L2Relative', 'L3Absolute'], '')`); `R/PhysicsTools/PatAlgos/python/slimming/applyDeepBtagging_cff.py`
  lines 34 (AK4PFchs L1FastJet L2Relative L3Absolute), 71 (AK4PFPuppi L2Relative L3Absolute), 102 (AK8PFPuppi);
  no `phase2` modifier on jets in `miniAOD_tools.py` (its phase2 lines: 107-108 muons, 353-355 taus, 491-493 HGCAL e/gamma)
  nor any file of `R/JetMETCorrections/Configuration/python` naming phase2 (grep of that package); the effective check is
  the dump comparison.
- The tags, campaigns and dates: the tables above (`conddb list`). "A year older": insertion 2022-06-30 vs 2023-07-07.
- AK4PF, AK8PF, AK8PFchs not read by the MiniAOD jets: in the closure of `slimmedJets`, `slimmedJetsPuppi` and
  `slimmedJetsAK8` in the Phase-2 config (672 modules, `p2_closure_all3.txt`) the payload labels are only AK4PFchs (9
  modules), AK4PFPuppi (4) and AK8PFPuppi (3); the only corrector producers there are the `ak4PFCHS*` ones, read by
  `patMuons`. The Phase-2 HLT payloads: chapter 14, section "Open problems" (no label in that chapter).
- 82 bins, formulas of the same form, L3Absolute = 1, AK8 L2Relative identical: `parsePayload.py` and `cmp` of the text
  files; `R/CondFormats/JetMETObjects/src/SimpleJetCorrector.cc` lines 84-99 (`nParams = par.size() - 2 * N`; no
  parameter -> `return 1.0`).
- The factors of our jets with both payloads and "less than half a per cent" (largest: bbar CHS 0.8283/0.8318 = -0.42 %):
  `evalJEC.txt`.
- The b jet on the border of the barrel: chapter 15, line 250 of `chapter_15_CaloHit.tex` (`|eta|<1.479`); HGCAL and
  TICL: chapter 19, section 19.5 (`pfTICL`, `RecoParticleFlow/Configuration/python/RecoParticleFlow_cff.py` lines 47-56).
  Relative correction 1.110 = L2Relative alone in the Phase-2 tag (1.0773/0.9708).
- The L1FastJet formula and ranges: the payload texts; the clamping: `SimpleJetCorrector.cc` line 92 (quoted verbatim);
  a bin outside the eta range returns 1 (lines 38-40, not used in the text). rho: `fixedGridRhoFastjetAll` SAME;
  `R/RecoJets/JetProducers/python/fixedGridRhoProducerFastjet_cfi.py` lines 4-6 (`pfCandidatesTag = "particleFlow"`);
  `R/RecoJets/JetProducers/plugins/FixedGridRhoProducerFastjet.cc` lines 22 (`fastjet::GridMedianBackgroundEstimator`),
  48-54 (`maxRapidity` 5.0, `gridSpacing` 0.55). The offsets 22.4, 40.2, 69.0, 2.1, 4.0, 3.6, 6.8, 11.9 GeV:
  `evalJEC.txt`. The NPV: `JetCorrFactorsProducer.cc` lines 349-353 (`setNPV`), 354-359 (`setRho`, `setJetA`); the
  variables of the L1FastJet payloads (header: `Rho JetPt JetA`), L2Relative/L3Absolute (`JetPt`).
- CHS: `R/CommonTools/ParticleFlow/src/PFPileUpAlgo.cc` lines 23-36 (no vertex or vertex 0 -> kept; else pileup),
  40-61 (vertex with the highest track weight), 62-83 (closest-z fallback only if `checkClosestZVertex`, else -1);
  `R/CommonTools/ParticleFlow/python/pfNoPileUpJME_cff.py` lines 8-10 (comment), 20-25 (the phase2_common change of
  `primaryVertexAssociationJME`), 27-32 (`pfPileUpJME`: `checkClosestZVertex = False`, line 29, takes only
  `NumOfPUVtxsForCharged` and `DzCutForChargedFromPUVtxs`, unchanged); `pfPileUpJME` SAME in the dumps. The vertices:
  `R/RecoVertex/PrimaryVertexProducer/python/OfflinePrimaryVertices_cfi.py` line 19 (`maxEta = cms.double(2.4)`),
  lines 137-140 (`# higher eta cut for the phase 2 tracker`, `phase2_tracker`, `maxEta = 4.0`); effective:
  `unsortedOfflinePrimaryVertices` maxEta 4.0 vs 2.4 in the dumps; chapter 17, section 17.5. The track-HF links:
  `R/RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py` lines 41-64 (`TRACK:HFEM`, `TRACK:HFHAD`,
  `phase2_tracker`); effective: present only in the Phase-2 dump of `particleFlowBlock`. The bin parameters and the
  offsets: the payload texts and `evalJEC.txt`; "about a ninth": 2.15/19.76 = 0.109.
- PUPPI: levels as above plus `R/PhysicsTools/PatAlgos/python/slimming/applySubstructure_cff.py` lines 54
  (AK8PFPuppiSoftDrop), 65 (its subjets, AK4PFPuppi), 105 (AK8PFPuppi); the L1FastJet "1" of AK4PFPuppi/AK8PFPuppi:
  payload texts; `R/CommonTools/PileupAlgos/python/Puppi_cff.py` lines 27-39 (DeltaZCut, EtaMinUseDeltaZ taken from
  `primaryVertexAssociationJME`), 48-59 (the 2025 forward regions 2.5-3.0 and 3.0-10), 74-100 (`phase2_common`:
  EtaMinUseDeltaZ 4.0, DeltaZCut 0.1, regions 0-2.5/2.5-3.5 central and 3.5-10 forward); `puppi` DIFF in the dumps.
  L2L3Residual "1" in every label dumped, in no levels list of any `JetCorrFactorsProducer` of either dump (grep of
  `patJetCorrFactors*.py` in both dump directories).

Not verified, and not claimed: how and on which samples or pileup the Winter22Run3, Winter23 and PhaseIIFall17
corrections were derived (only their names and insertion dates are read; the text says "the name says"); that rho
grows in proportion to the number of collisions (stated in the text as an assumption, for the 200-collision estimate of
about 124 GeV); what the Phase-2 CHS and PUPPI would make of our jets, and how much charged pileup a Phase-2 CHS would
remove at eta -3.75 (no Phase-2 job was run: the text says "would"/"could"); the Uncertainty level, which differs between the tags and is not
used by the correction factors; the jet resolutions of the two tags (`JetResolutionRcd` / `JetResolutionScaleFactorRcd`:
`JR_Spring16_25nsV6_MC_*` inserted 2016-07-05 in Phase-2, `JR_Summer19UL18_JRV2_MC_*` inserted 2020-11-05 in 2025, the
PtResolution of AK4PFchs and AK4PFPuppi with the same payload hash 4256c808... in 2025; read by `patMETs`/`patMETsPuppi`,
`computeMETSignificance = True`), left to 27_MET; the Phase-2 HLT corrections, chapter 14.

The per-module dumps (`p2mods/`, `r3mods/`: one file per module label) and the helper scripts named above were made in a scratch directory and are not kept: `python3 test/common/recoParams.py <cfg> <module>...` on the two configurations of the cmsDriver.py commands gives the same dumps.
