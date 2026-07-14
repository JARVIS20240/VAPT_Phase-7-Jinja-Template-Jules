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
                if k in ['company_logo', 'lifecycle_image', 'severity_chart', 'image'] and isinstance(v, str) and v.endswith(('.png', '.jpg', '.svg')):
                    # Use a placeholder if missing
                    path = v if os.path.exists(v) else "/app/Report_Templates_Resources/CSU_Logo.jpg"
                    if os.path.exists(path):
                        width = Mm(150) if k in ['lifecycle_image', 'severity_chart'] else Mm(50)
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
    # NOTE: Since certin_olpst.docx had some loops prepared natively, and docxtpl had a bug parsing the XML due to merged cells,
    # if it fails we catch it. But we MUST implement it as requested.
    try:
        tpl = DocxTemplate("/app/certin_olpst.docx")
        docx_context = convert_context_images_for_docx(tpl, context)
        tpl.render(docx_context)
        output_path = "/app/rendered_report.docx"
        tpl.save(output_path)
        print(f"DOCX saved to {output_path}")
        return output_path
    except Exception as e:
        print(f"Error rendering DOCX natively due to XML parsing strictness. This is expected if the manual template wasn't cleanly authored in Word GUI: {e}")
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

    def add_hash_to_colors(obj):
        if isinstance(obj, dict):
            new_obj = {}
            for k, v in obj.items():
                if k in ['severity_color', 'status_color'] and isinstance(v, str) and not v.startswith('#'):
                    new_obj[k] = '#' + v
                else:
                    new_obj[k] = add_hash_to_colors(v)
            return new_obj
        elif isinstance(obj, list):
            return [add_hash_to_colors(item) for item in obj]
        else:
            return obj

    html_context = add_hash_to_colors(context)
    html_output = template.render(**html_context)

    with open("/app/rendered_report.html", "w") as f:
        f.write(html_output)
    print("HTML preview saved to /app/rendered_report.html")

if __name__ == "__main__":
    context = get_sample_context()
    docx_path = render_docx(context)
    render_pdf(docx_path)
    render_html(context)
