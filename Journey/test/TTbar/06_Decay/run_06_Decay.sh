#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 06, Decay: the hadron decays (HadronLevel:Decay on) down to the particles left stable for Geant4 (tau0 > 10 mm): the full generator event. The neutrinos of the semileptonic B and D decays are in the final state of this stop.
# The same fragment and generator seed (GENSEED of common/jitjet_common.sh, FAMILY=TTbar) as every generator stop, so
# that the hard process is the one of TTbar/01_ME (checked: out/truth_06_Decay.txt, WARNING_hardprocess_06_Decay.txt if not).
# Input (Rule E): test/TTbar/05_Had/out/step1_GEN_05_Had.root (the chain; the GEN job itself starts again from the seed, as in the bbbar book).
# Output in test/TTbar/06_Decay/out/: step1_GEN_06_Decay.root/.log/.driver.log (config test/TTbar/06_Decay/step1_GEN_06_Decay_cfg.py),
# truth_06_Decay.txt (common/ttbarTruth.py). No analyzer pages: the masses of the stop are made by test/30_TTbar.
set -euo pipefail
CHAPTER=06_Decay
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 05_Had step1_GEN_05_Had.root > /dev/null
#         ISR FSR MPI Had Decay pages
gen_stage on  on  on  on  on  5 "hadron decays (the full generator event)"
(( RUN )) || exit 0
ttbar_truth "$OUT/step1_GEN_${CHAPTER}.root"
