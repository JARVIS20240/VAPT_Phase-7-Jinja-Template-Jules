# VAPT Phase 7 Reporting Template

This repository contains the production-ready DOCX template, HTML preview, and data structures for the VAPT Phase 7 reporting pipeline.

## Deliverables
- `VAPT_Template.docx`: The core docxtpl Jinja template mimicking the Microsoft Word reference document exactly. Do not regenerate this using automated scripts. Manual edits to this file via Microsoft Word are the supported method for design changes.
- `report_preview.html`: The HTML Jinja equivalent to render in browsers perfectly mimicking the A4 print layout of the DOCX.
- `preview.css`: Stylesheet to render the HTML preview.
- `context_schema.json`: The JSON schema enforcing a single `report` root object for passing data to templates without business logic inside templates.
- `validate_template.py`: Validates the `VAPT_Template.docx` file for mismatched Jinja loops and ensures no unhandled static placeholders exist.
- `build_context.py`: Generates the sample JSON context representing the backend business logic separating responsibilities from the template layer.
- `render_sample.py`: Renders the HTML preview and DOCX files using the exact same context object.

## Workflow
1. The backend builds context using the structure defined in `context_schema.json`. This context handles all sorting and business logic.
2. `VAPT_Template.docx` takes the context and renders utilizing Word-native loops using `docxtpl`.
3. `report_preview.html` maps to the exact same context to display pixel-accurate representations before downloading the PDF/DOCX.
