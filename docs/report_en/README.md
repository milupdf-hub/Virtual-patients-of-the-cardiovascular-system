# Technical report in English (LaTeX)

English translation of the technical report (*Virtual patients of the cardiovascular system*).
The Spanish original in `docs/report_es/` is the reference version: any change there should be carried
over here. `report_en.pdf` is the compiled document.

`main.tex` is the main document; each section is in `sections/`, the bibliography in
`references.bib` and the figures in `figures/`. To compile outside Overleaf: pdfLaTeX + BibTeX
(`pdflatex main`, `bibtex main` and `pdflatex main` twice).

- Folder and file names are in English; the database column names and their values are kept in Spanish,
  as in the CSV files, and are described in English in Appendix A.
- `figures/validation_v6.png` is the external validation figure of notebook 10 with English labels.
  To regenerate it, from the `notebooks/` folder:
  `python ../docs/report_en/make_validation_figure.py ../docs/report_en/figures/validation_v6.png`
- `figures/simulator.png` and `figures/app.png` are screenshots of the web simulator and of the
  exploration website in English (dark mode).
