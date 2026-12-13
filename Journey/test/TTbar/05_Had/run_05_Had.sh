#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 05, Had: the hadronisation (HadronLevel:Hadronize on), hadron decays off: the final state is made of primary hadrons, the b hadrons among them. The colour strings of an all-hadronic t tbar event join the quarks of the two W and the b quarks to the beam remnants.
# The same fragment and generator seed (GENSEED of common/jitjet_common.sh, FAMILY=TTbar) as every generator stop, so
# that the hard process is the one of TTbar/01_ME (checked: out/truth_05_Had.txt, WARNING_hardprocess_05_Had.txt if not).
# Input (Rule E): test/TTbar/04_MPI/out/step1_GEN_04_MPI.root (the chain; the GEN job itself starts again from the seed, as in the bbbar book).
# Output in test/TTbar/05_Had/out/: step1_GEN_05_Had.root/.log/.driver.log (config test/TTbar/05_Had/step1_GEN_05_Had_cfg.py),
# truth_05_Had.txt (common/ttbarTruth.py). No analyzer pages: the masses of the stop are made by test/30_TTbar.
set -euo pipefail
CHAPTER=05_Had
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 04_MPI step1_GEN_04_MPI.root > /dev/null
#         ISR FSR MPI Had Decay pages
gen_stage on  on  on  on  off 4 "hadronisation (Lund strings)"
(( RUN )) || exit 0
ttbar_truth "$OUT/step1_GEN_${CHAPTER}.root"
