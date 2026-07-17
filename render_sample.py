import json
import os
import subprocess
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm
from jinja2 import Environment, FileSystemLoader
import matplotlib.pyplot as plt

from build_context import get_sample_context

def generate_dynamic_chart(severity_counts, output_path):
    os.makedirs('/app/.matplotlib', exist_ok=True)
    os.environ['MPLCONFIGDIR'] = '/app/.matplotlib'
    labels = ['Critical', 'High', 'Medium', 'Low', 'Informational']
    counts = [
        severity_counts.get('critical', 0),
        severity_counts.get('high', 0),
        severity_counts.get('medium', 0),
        severity_counts.get('low', 0),
        severity_counts.get('info', 0)
    ]
    colors = ['#C00000', '#FF0000', '#FFC000', '#00B050', '#0070C0']

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(labels, counts, color=colors)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom')

    ax.set_title("Vulnerability Distribution Overview")
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.yaxis.grid(True, linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.savefig(output_path, format='png', dpi=300)
    plt.close()

def convert_context_images_for_docx(tpl, context):
    def _convert(obj):
        if isinstance(obj, dict):
            new_obj = {}
            for k, v in obj.items():
                if k in ['image', 'severity_chart'] and isinstance(v, str) and v.endswith(('.png', '.jpg', '.svg')):
                    if os.path.exists(v):
                        width = Mm(150)
                        new_obj[k] = InlineImage(tpl, v, width=width)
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

def process_context(context):
    # Sort findings by CVSS (Highest to Lowest)
    for i, pt in enumerate(context['report']['penetration_tests']):
        # Business logic: sort findings
        if 'findings' in pt:
            pt['findings'] = sorted(
                pt['findings'],
                key=lambda f: float(f.get('cvss_score', 0)) if str(f.get('cvss_score', 0)).replace('.','',1).isdigit() else 0.0,
                reverse=True
            )

        # Generate chart
        chart_path = f"/app/severity_chart_{i}.png"
        generate_dynamic_chart(pt['severity_counts'], chart_path)
        pt['severity_chart'] = chart_path

    return context

def render_docx(context):
    print("Rendering DOCX template...")
    try:
        tpl = DocxTemplate("/app/VAPT_Template.docx")
        context = process_context(context)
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
