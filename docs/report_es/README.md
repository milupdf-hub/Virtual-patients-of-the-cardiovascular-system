# Technical report in Spanish (LaTeX)

LaTeX project of the final technical report, in Spanish (*Pacientes virtuales del sistema cardiovascular*).
It is the reference version; the working copy is edited in **Overleaf** and this folder is a copy.
`report_es.pdf` is the compiled document.

`main.tex` is the main document; each section is in `sections/`, the bibliography in
`references.bib` and the figures in `figures/`. To compile outside Overleaf: pdfLaTeX + BibTeX
(`pdflatex main`, `bibtex main` and `pdflatex main` twice).

The English translation is in `docs/report_en/` (`report_en.pdf`). Any change to this version
should be carried over to the English one.
