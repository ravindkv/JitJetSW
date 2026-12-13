#!/usr/bin/env bash
# TTbar journey (chapter 30_TTbar), stop 04, MPI: the multiparton interactions and the beam remnants (PartonLevel:MPI on); hadronisation and decays off. From here on the parton level is, emission by emission, the one of the full event (Pythia8 interleaves ISR, FSR and MPI).
# The same fragment and generator seed (GENSEED of common/jitjet_common.sh, FAMILY=TTbar) as every generator stop, so
# that the hard process is the one of TTbar/01_ME (checked: out/truth_04_MPI.txt, WARNING_hardprocess_04_MPI.txt if not).
# Input (Rule E): test/TTbar/03_MnM/out/step1_GEN_03_MnM.root (the chain; the GEN job itself starts again from the seed, as in the bbbar book).
# Output in test/TTbar/04_MPI/out/: step1_GEN_04_MPI.root/.log/.driver.log (config test/TTbar/04_MPI/step1_GEN_04_MPI_cfg.py),
# truth_04_MPI.txt (common/ttbarTruth.py). No analyzer pages: the masses of the stop are made by test/30_TTbar.
set -euo pipefail
CHAPTER=04_MPI
FAMILY=TTbar
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../../common/jitjet_common.sh"
jitjet_init
jitjet_prev 03_MnM step1_GEN_03_MnM.root > /dev/null
#         ISR FSR MPI Had Decay pages
gen_stage on  on  on  off off 3 "multiparton interactions and beam remnants"
(( RUN )) || exit 0
ttbar_truth "$OUT/step1_GEN_${CHAPTER}.root"
