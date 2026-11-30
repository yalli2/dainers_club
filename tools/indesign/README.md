# InDesign layout (A4 PDF)

`layout.py` turns one day's `tools/content.py` into an InDesign IDML file.
InDesign (Adobe connector, `document_render_layout`) renders the IDML to PDF.

    python3 tools/indesign/layout.py tools <YYYY-MM-DD> en out_en.idml
    python3 tools/indesign/layout.py tools <YYYY-MM-DD> es out_es.idml

Fonts used (available on the InDesign render server): Georgia, Segoe UI, Malgun Gothic.
