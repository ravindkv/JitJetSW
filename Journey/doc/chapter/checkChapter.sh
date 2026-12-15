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
# A chapter already written under ConstitutionV2.txt (recognised by its \begin{takeaway} boxes) is checked against V2
# (function check_v2 below): B1 "What this chapter is about", B2 "From the previous chapter", the "Step N: ..." sections
# with exactly one blue takeaway box each and any number of yellow pitfall / red phasetwo boxes, every box one paragraph,
# B4 "Ledger and display" if and only if the energy tag is not [E0], the page target of Rule F, the figures by format
# (Rule E), and the sections of the companion .md (Overview, the same steps, The output file, The numbers, mermaid).
# The other chapters keep the V1 checks until they are migrated.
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
# the end of every report: overfull lines, missing files, the pages as PNG
report_tail() {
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
}
# ConstitutionV2: the sections, the boxes of every step, B4, the target of Rule F, the figures, the companion
check_v2() {
  local n=$((10#${ch%%_*})) target rule
  if (( n <= 7 )); then target=10; rule=F1
  elif (( n <= 11 || n == 13 )); then target=15; rule=F2
  elif (( n <= 23 )); then target=20; rule=F3
  else target=15; rule=F4; fi
  local over=""; (( pages > target )) && over="; $((pages - target)) over it: fine if the physics needs the pages"
  echo "== chapter $ch: $pages pages (ConstitutionV2; target =< $target, Rule $rule$over)"
  python3 - "$doc/chapter/chapter_$ch.tex" "$doc/chapter/chapter_$ch.md" "$ch" <<'PYEOF'
import re, sys, os
tex_file, md_file, ch = sys.argv[1:4]
tex = open(tex_file).read()
tex_nc = re.sub(r'(?<!\\)%.*', '', tex)                      # without the comments
warn = []
m = re.search(r'\\chapter\{\\E(plus|minus|zero|pm|pp|mm)\{\}', tex_nc)
tag = {'plus': 'E+', 'minus': 'E-', 'zero': 'E0', 'pm': 'E+-', 'pp': 'E++', 'mm': 'E--'}.get(m.group(1)) if m else None
if not tag: warn.append('no energy tag macro (\\Eplus ...) at the start of the \\chapter title (Rule B0)')
print('-- energy tag: [%s]%s' % (tag, ', so no B4 (Rule B4)' if tag == 'E0' else ', so B4 "Ledger and display" (Rule B4)'))
# split the chapter at its \section's
heads = [(mm.start(), mm.group(1)) for mm in re.finditer(r'^\\section\{(.*)\}\s*$', tex_nc, re.M)]
parts = [(t, tex_nc[s:(heads[i + 1][0] if i + 1 < len(heads) else len(tex_nc))]) for i, (s, t) in enumerate(heads)]
def boxes(body):
    out = {}
    for env in ('takeaway', 'pitfall', 'phasetwo', 'plainwords'):
        found = re.findall(r'\\begin\{%s\}(.*?)\\end\{%s\}' % (env, env), body, re.S)
        out[env] = len(found)
        for b in found:
            if re.search(r'\n[ \t]*\n', b.strip()) or '\\par' in b:
                warn.append('a %s box has more than one paragraph (Rule B3: one paragraph)' % env)
    out['figures'] = len(re.findall(r'\\includegraphics|\\begin\{tikzpicture\}', body))
    return out
print('-- sections (Rule B: B1, B2, "Step N: ..." sections, B4 only for a chapter that changes the energy):')
expect_step = 1
kinds = []
for title, body in parts:
    b = boxes(body)
    if title == 'What this chapter is about': kind = 'B1'
    elif title == 'From the previous chapter': kind = 'B2'
    elif title == 'Ledger and display': kind = 'B4'
    elif re.match(r'Step (\d+): ', title):
        kind = 'step'
        k = int(re.match(r'Step (\d+): ', title).group(1))
        if k != expect_step: warn.append('"%s": expected Step %d' % (title, expect_step))
        expect_step = k + 1
        if b['takeaway'] != 1: warn.append('"%s": %d takeaway boxes, Rule B3-4 asks for exactly one' % (title, b['takeaway']))
    else:
        kind = '??'; warn.append('section "%s" is not one of B1, B2, "Step N: ...", B4' % title)
    kinds.append(kind)
    detail = '' if kind in ('B1', 'B2') and not (b['takeaway'] or b['pitfall'] or b['phasetwo']) else \
        '  [blue %d, yellow %d, red %d, grey %d, figures %d]' % (b['takeaway'], b['pitfall'], b['phasetwo'], b['plainwords'], b['figures'])
    if kind in ('B1', 'B2', 'B4') and (b['takeaway'] or b['pitfall'] or b['phasetwo']):
        warn.append('"%s": blue/yellow/red boxes belong to the steps' % title)
    print('   %-4s %s%s' % (kind, title, detail))
nsteps = kinds.count('step')
order = [k for k in kinds if k != 'step']
want = ['B1', 'B2'] + (['B4'] if tag != 'E0' else [])
if order != want: warn.append('sections %s, expected %s around the steps' % (order, want))
if kinds[:2] != ['B1', 'B2'] or (tag != 'E0' and kinds[-1:] != ['B4']):
    warn.append('order: B1, B2, the steps, then B4')
if nsteps == 0 and ch != '03_MnM': warn.append('no "Step N: ..." section')
tot = boxes(tex_nc)
print('-- boxes in the chapter: blue %d, yellow %d, red %d, grey %d' % (tot['takeaway'], tot['pitfall'], tot['phasetwo'], tot['plainwords']))
# figures by format (Rule E: PDF for simple plots, PNG for dense ones)
figs = re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', tex_nc)
pdf = [f for f in figs if f.endswith('.pdf')]; png = [f for f in figs if f.endswith('.png')]
print('-- figures (Rule E): %d PDF, %d PNG, %d TikZ' % (len(pdf), len(png), len(re.findall(r'\\begin\{tikzpicture\}', tex_nc))))
for f in png: print('   PNG (dense plots only, Rule E2): ' + f)
# the companion (Rule C)
if not os.path.exists(md_file):
    warn.append('no companion ' + md_file)
else:
    md = open(md_file).read()
    md_nc = re.sub(r'```.*?```', '', md, flags=re.S)
    h2 = re.findall(r'^## (.*)$', md_nc, re.M)
    print('-- companion (Rule C): ' + ' | '.join(h2))
    md_steps = [int(x) for x in re.findall(r'^## Step (\d+): ', md_nc, re.M)]
    if md_steps != list(range(1, nsteps + 1)): warn.append('companion steps %s, the .tex has %d steps (Rule C2)' % (md_steps, nsteps))
    for need in ('Overview', 'The output file', 'The numbers'):
        if need not in h2: warn.append('companion: no "## %s" section (Rule C)' % need)
    nmer = len(re.findall(r'^```mermaid', md, re.M))
    print('   mermaid flowcharts: %d (Rule C1, C2-1: the overview and one per step)' % nmer)
    if nmer < 1 + nsteps: warn.append('companion: %d mermaid flowcharts, expected %d' % (nmer, 1 + nsteps))
    if not re.match(r'# \[E[-+0]{1,2}\] Chapter ', md): warn.append('companion: first line "# [E..] Chapter ..." (Rule B0)')
for w in dict.fromkeys(warn): print('   WARNING: ' + w)
PYEOF
  report_tail
}
if grep -q '\\begin{takeaway}' "$doc/chapter/chapter_$ch.tex"; then check_v2; exit 0; fi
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
