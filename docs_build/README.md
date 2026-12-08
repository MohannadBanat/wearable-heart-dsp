# Report and slide builders

Builds the technical report (APA 7 layout from the course template) and the defence deck from `figures/clean/` and `figures/clean_slides/`.

```bash
python src/generate_clean_figures.py                                   # report figures
FIG_FONT_SCALE=1.4 FIG_OUT=clean_slides python src/generate_clean_figures.py   # slide figures
cd docs_build
node build.js ../figures/clean ../figures/aau_logo.png pass1.docx      # pass 1
soffice --headless --convert-to pdf pass1.docx && python pages.py pass1.pdf   # find page numbers
node build.js ../figures/clean ../figures/aau_logo.png report.docx pages.json  # final, with TOC page numbers
node deck.js deck.pptx
```
Requires Node packages `docx` and `pptxgenjs`. Report text and numbers live in `content.js`.
