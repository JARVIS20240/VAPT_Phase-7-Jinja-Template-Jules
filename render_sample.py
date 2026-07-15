import json
import os
import subprocess
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm
from jinja2 import Environment, FileSystemLoader

from build_context import get_sample_context

def convert_context_images_for_docx(tpl, context):
    def _convert(obj):
        if isinstance(obj, dict):
            new_obj = {}
            for k, v in obj.items():
                if k in ['image'] and isinstance(v, str) and v.endswith(('.png', '.jpg', '.svg')):
                    path = v if os.path.exists(v) else "/app/image1.png"
                    if os.path.exists(path):
                        width = Mm(150)
                        new_obj[k] = InlineImage(tpl, path, width=width)
                    else:
                        new_obj[k] = v
                else:
                    new_obj[k] = _convert(v)
            return new_obj
        elif isinstance(obj, list):
            return [_convert(item) for item in obj]
        else:
            return obj
    return _convert(context)

def render_docx(context):
    print("Rendering DOCX template...")
    try:
        tpl = DocxTemplate("/app/VAPT_Template.docx")

        # We unwrap the 'report' object for the template so flat variables resolve correctly
        docx_context = convert_context_images_for_docx(tpl, context['report'])

        tpl.render(docx_context)
        output_path = "/app/rendered_report.docx"
        tpl.save(output_path)
        print(f"DOCX saved to {output_path}")
        return output_path
    except Exception as e:
        print(f"Error rendering DOCX: {e}")
        return None

def render_pdf(docx_path):
    if not docx_path or not os.path.exists(docx_path):
        return
    print("Converting DOCX to PDF using LibreOffice...")
    try:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", docx_path, "--outdir", "/app/"], check=True)
        print("PDF saved to /app/rendered_report.pdf")
    except FileNotFoundError:
        print("LibreOffice not found. Skipping PDF generation.")
    except subprocess.CalledProcessError as e:
        print(f"Error converting to PDF: {e}")

def render_html(context):
    print("Rendering HTML preview...")
    env = Environment(loader=FileSystemLoader('/app/'))
    template = env.get_template('report_preview.html')

    html_output = template.render(**context['report'])

    with open("/app/rendered_report.html", "w") as f:
        f.write(html_output)
    print("HTML preview saved to /app/rendered_report.html")

if __name__ == "__main__":
    context = get_sample_context()
    docx_path = render_docx(context)
    render_pdf(docx_path)
    render_html(context)
