#!/usr/bin/env bash
# checkChapter.sh: compile one chapter of the book on its own (with the preamble of doc/JitJetSW.tex) and report what
# the Constitution asks for: the page count against its target ("Length of each chapter": 8 +- 2 for 01_ME .. 08_PU, plus
# 2-3 for a hand-over section; 8-10, 14-17, 14-17, 10-13, 10-13 for the detector chapters 09_G4, 10_SIM, 11_DIGI,
# 13_FED, 15_CaloHit of Rule J, and 10-13 for 19_PFCluster, 21_PFCand, 22_PUMit, 24_JEC, 27_MET, 8-10 for 26_BReg,
# 28_MiniAOD, 29_NanoAOD (Rule L2), written in their layout (B3 in subsections); 20-25 for the
# checkpoint chapters 12_L1T and 14_HLT of Rule G; the physics comes first,
# so more pages are not an error),
# the subsections of B3 in a detector chapter, the sections (the five of Rule B, plus at most one hand-over section "Made
# here for the next stage: ..." of Rule B6; for a checkpoint chapter B1, B2, one section per step, B4, B5), the
# overfull lines, the missing figures; render the pages as PNG to look at them.
#   doc/chapter/checkChapter.sh 01_ME            # -> doc/build/chapter_01_ME.pdf, chapter_01_ME_page-N.png, the report
#   doc/chapter/checkChapter.sh 01_ME nopng      # without the PNG rendering
set -euo pipefail
ch=$1
png=${2:-png}
doc=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/..
build=$doc/build
mkdir -p "$build"
tex=$build/chapter_$ch.tex
# the preamble of the book up to \begin{document}, then the chapter alone
sed -n '1,/^\\begin{document}/p' "$doc/JitJetSW.tex" | sed 's#\\graphicspath{{../test/}}#\\graphicspath{{../../test/}}#' > "$tex"
cat >> "$tex" <<EOF
\setcounter{chapter}{$((10#${ch%%_*} - 1))}
\input{../chapter/chapter_$ch}
\end{document}
EOF
cd "$build"
for i in 1 2; do pdflatex -interaction=nonstopmode -halt-on-error "chapter_$ch.tex" > "chapter_$ch.build.log" 2>&1 || { grep -A3 '^!' "chapter_$ch.log" | head -40; exit 1; }; done
pages=$(pdfinfo "chapter_$ch.pdf" 2>/dev/null | awk '/^Pages:/ {print $2}')
checkpoint=0; [[ $ch == 12_L1T || $ch == 14_HLT ]] && checkpoint=1
if [[ $ch == 30_TTbar ]]; then   # the Constitution does not fully apply: one chapter for the 29 stops of a second event
  echo "== chapter $ch: $pages pages (the TTbar chapter: one chapter and one figure for the 29 stops; no length target)"
  { grep -oE '^\\(sub)?section\{[^}]*\}' "$doc/chapter/chapter_$ch.tex" || true; } | sed -e 's/^\\subsection/   \\subsection/' -e 's/^/   /'
  echo "-- overfull / underfull lines:"
  { grep -cE '^(Overfull|Underfull)' "chapter_$ch.log" || true; } | sed 's/^/   /'
  { grep -E '^Overfull' "chapter_$ch.log" || true; } | head -5 | sed 's/^/   /'
  echo "-- missing figures or files:"
  { grep -E 'File .* not found|LaTeX Warning: Reference|Citation' "chapter_$ch.log" || true; } | head -10 | sed 's/^/   /'
  if [[ $png == png ]] && command -v pdftoppm > /dev/null; then
    rm -f "chapter_${ch}_page-"*.png
    pdftoppm -r 60 -png "chapter_$ch.pdf" "chapter_${ch}_page" 2> /dev/null
    echo "-- pages rendered: $(ls "chapter_${ch}_page-"*.png | tr '\n' ' ')"
  fi
  exit 0
fi
# a reconstruction-step chapter (Rule L1: 16_Track, 17_Vertex, 18_Lepton, 20_PFBlock, 23_RecoJet, 25_BTag): a stage that
# neither changes the energy nor decides whether the event is kept, written in the layout of a checkpoint chapter (B1,
# B2, one section per step, B4, B5); recognised by its "Step N:" sections. A reconstruction chapter that changes the
# energy (Rule L2: 19_PFCluster, 21_PFCand, 22_PUMit, 24_JEC, 26_BReg, 27_MET; and the data-format chapters 28_MiniAOD,
# 29_NanoAOD) is written as a detector chapter (B3 in subsections) and checked as one
steps=$(grep -cE '^\\section\{Step [0-9]' "$doc/chapter/chapter_$ch.tex" || true)
recostep=0; (( !checkpoint && steps > 0 )) && recostep=1
# over <max or range>: a note when the chapter is longer than its target (allowed when the physics needs the pages)
over() { local max=${1##*-}; (( pages > max )) && echo "; $((pages - max)) over it: fine if the physics needs the pages"; return 0; }
case $ch in 09_G4) detector="8-10";; 10_SIM) detector="14-17";; 11_DIGI) detector="14-17";; 13_FED) detector="10-13";; 15_CaloHit) detector="10-13";; 19_PFCluster|21_PFCand|22_PUMit|24_JEC|27_MET) detector="10-13";; 26_BReg|28_MiniAOD|29_NanoAOD) detector="8-10";; *) detector="";; esac
if (( checkpoint )); then
  echo "== chapter $ch: $pages pages (a checkpoint chapter, Rule G: target 20-25$(over 25))"
  echo "-- sections (Rule G: B1, B2, one section per step, B4, B5):"
elif (( recostep )); then
  echo "== chapter $ch: $pages pages (a reconstruction-step chapter, Rule L1: target 2-3 pages per step plus B1, B2, B4, B5, here $((2 * steps + 4))-$((3 * steps + 6))$(over $((3 * steps + 6))))"
  echo "-- sections (Rule L1: B1, B2, one section per step, B4, B5):"
else
  handover=$(grep -cE '^\\section\{Made here for the next stage' "$doc/chapter/chapter_$ch.tex" || true)
  if [[ -n $detector ]]; then
    kind="a detector chapter, Rule J"; [[ $ch == 19_PFCluster || $ch == 21_PFCand || $ch == 22_PUMit || $ch == 24_JEC || $ch == 2[6-9]_* ]] \
      && kind="a reconstruction chapter in subsections, Rule L2"
    echo "== chapter $ch: $pages pages ($kind: target $detector$(over "${detector%%[!0-9-]*}"))"
    echo "-- sections (Rule B: five$( (( handover )) && echo ', plus the hand-over section'); Rule J: B3 in subsections):"
  elif (( handover )); then
    echo "== chapter $ch: $pages pages (target 8 +- 2, plus 2-3 for the hand-over section of Rule B6$(over 13))"
    echo "-- sections (Rule B: five, plus the hand-over section):"
  else
    echo "== chapter $ch: $pages pages (target 8 +- 2$(over 10))"
    echo "-- sections (Rule B asks for exactly five):"
  fi
fi
{ grep -oE '^\\(sub)?section\{[^}]*\}' "$doc/chapter/chapter_$ch.tex" || true; } | sed -e 's/^\\subsection/   \\subsection/' -e 's/^/   /'
if [[ -n $detector ]]; then
  nsub=$(grep -cE '^\\subsection\{' "$doc/chapter/chapter_$ch.tex" || true)
  (( nsub > 0 )) || echo "   WARNING: no subsection in B3 (Rule J2)"
fi
n=$(grep -cE '^\\section\{' "$doc/chapter/chapter_$ch.tex" || true)
if (( checkpoint || recostep )); then
  (( n == steps + 4 )) || echo "   WARNING: $n sections, of which $steps step sections (expected B1, B2, the steps, B4, B5)"
else
  (( n == 5 + handover && handover <= 1 )) || echo "   WARNING: $n sections"
fi
echo "-- overfull / underfull lines:"
{ grep -cE '^(Overfull|Underfull)' "chapter_$ch.log" || true; } | sed 's/^/   /'
{ grep -E '^Overfull' "chapter_$ch.log" || true; } | head -5 | sed 's/^/   /'
echo "-- missing figures or files:"
{ grep -E 'File .* not found|LaTeX Warning: Reference|Citation' "chapter_$ch.log" || true; } | head -10 | sed 's/^/   /'
if [[ $png == png ]] && command -v pdftoppm > /dev/null; then
  rm -f "chapter_${ch}_page-"*.png
  pdftoppm -r 60 -png "chapter_$ch.pdf" "chapter_${ch}_page" 2> /dev/null
  echo "-- pages rendered: $(ls "chapter_${ch}_page-"*.png | tr '\n' ' ')"
fi
