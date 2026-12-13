#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 02, PS: the parton shower. ISR and FSR on (PartonLevel:ISR, FSR); MPI, hadronisation and decays off: the final state (status 1) is made of partons. The FSR of the top decay products is done inside the decay systems (the shower keeps the masses of t and W), the ISR recoils the t tbar system.
# The same fragment and generator seed (GENSEED of common/jitjet_common.sh, FAMILY=TTbar) as every generator stop, so
# that the hard process is the one of TTbar/01_ME (checked: out/truth_02_PS.txt, WARNING_hardprocess_02_PS.txt if not).
# Input (Rule E): test/TTbar/01_ME/out/step1_GEN_01_ME.root (the chain; the GEN job itself starts again from the seed, as in the bbbar book).
# Output in test/TTbar/02_PS/out/: step1_GEN_02_PS.root/.log/.driver.log (config test/TTbar/02_PS/step1_GEN_02_PS_cfg.py),
# truth_02_PS.txt (common/ttbarTruth.py). No analyzer pages: the masses of the stop are made by test/30_TTbar.
set -euo pipefail
CHAPTER=02_PS
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 01_ME step1_GEN_01_ME.root > /dev/null
#         ISR FSR MPI Had Decay pages
gen_stage on  on  off off off 2 "the parton shower (ISR + FSR)"
(( RUN )) || exit 0
ttbar_truth "$OUT/step1_GEN_${CHAPTER}.root"
