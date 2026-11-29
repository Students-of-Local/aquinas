# LaTeX, Typst, Pandoc, and Quarto Guide

Practical build commands, package choices, and pre-submission checks for academic manuscripts.

## 1. Choosing a Toolchain

| Tool | Best for | Build command |
| --- | --- | --- |
| **LaTeX (`latexmk`)** | Journal templates (IEEE, ACM, Springer, Elsevier, AMS), heavy math, university dissertation classes | `latexmk -pdf -interaction=nonstopmode main.tex` (or `-xelatex` / `-lualatex` for Unicode fonts) |
| **Typst** | Fast modern academic papers, clean lab reports, notes, and custom templates with instant incremental compiles | `typst compile main.typ main.pdf` |
| **Quarto** | Reproducible research papers, notebooks, and Reveal.js/Beamer decks mixing prose with R, Python, or Julia code | `quarto render paper.qmd --to pdf` |
| **Pandoc** | Converting Markdown manuscripts into DOCX, PDF, LaTeX, or JATS with CSL bibliography formatting | `pandoc paper.md --citeproc --bibliography=refs.bib --csl=apa.csl -o paper.pdf` |

## 2. LaTeX Best Practices

### Minimal Modern Preamble
- **Engine choice:** use `pdflatex` for strict journal submission systems (arXiv, IEEE, ACM); use `lualatex` or `xelatex` when you need system Unicode fonts (`fontspec`) or non-Latin scripts.
- **Bibliography:** use `biblatex` + `biber` for new projects (`\usepackage[style=apa,backend=biber]{biblatex}` + `\addbibresource{refs.bib}`), or `natbib` + `bibtex` when required by a journal class.
- **Tables:** load `booktabs` and use `\toprule`, `\midrule`, `\bottomrule` with **no vertical rules**. Align numbers at decimal points with `siunitx` (`S` column type).
- **Units and numbers:** use `\usepackage{siunitx}` (`\qty{9.81}{\meter\per\second\squared}`, `\num{1.23e-4}`) so spacing and upright units stay consistent.
- **Cross-references:** load `hyperref` near the end of the preamble and `cleveref` immediately after `hyperref`, then use `\cref{fig:curve}` and `\Cref{tab:results}` so labels never mismatch ("Figure" vs "Table").
- **Figures:** prefer vector PDF or EPS for plots and schematics, and >= 300 DPI PNG for micrographs/photographs (never JPEG for line art or text).

### Pre-Submission LaTeX Audit
1. Run `python3 scripts/cite_check.py --bib refs.bib --manuscript main.tex` to catch missing keys, duplicate entries, bad DOIs, and placeholders.
2. Compile cleanly with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`.
3. Grep the `.log` file for warnings:
   - `Undefined control sequence`
   - `Citation .* undefined`
   - `Reference .* undefined`
   - `Overfull \hbox` (lines poking into the margin)
   - `Multiply defined labels`
4. Inspect every page of the rendered PDF visually (especially tables, equations, and figure placement).
5. Before uploading to arXiv or a journal portal: flatten relative paths, check `.bbl` inclusion if required, and remove commented-out private notes (`% TODO`, reviewer rants, draft text).

## 3. Typst Essentials

- **Citations:** reference a `.bib` or Hayagriva `.yml` file directly with `#bibliography("refs.bib", style: "ieee")` and cite inline as `@roediger2006test` or `#cite(<roediger2006test>, supplement: [p. 251])`.
- **Cross-references:** label headings, figures, and equations with `<fig-curve>` and reference them as `@fig-curve`.
- **Clean compilation:** run `typst compile main.typ main.pdf` and verify zero warnings or unresolved labels.

## 4. Pandoc and Quarto Reproducibility

- Keep YAML front matter minimal and explicit (`title`, `author`, `date`, `bibliography: refs.bib`, `csl: apa.csl`).
- Pin software environments (`requirements.txt`, `pyproject.toml`, or `renv.lock`) and set random seeds inside executable Quarto code chunks so figures regenerate identically.
- Audit Markdown citations with `python3 scripts/cite_check.py --bib refs.bib --manuscript paper.qmd` before rendering.
