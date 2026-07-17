import re
import sys
import zipfile

def validate_docx(docx_path):
    print(f"Validating template: {docx_path}")

    try:
        with zipfile.ZipFile(docx_path, 'r') as z:
            xml_content = z.read('word/document.xml').decode('utf-8')
    except Exception:
        print("ERROR: Not a valid DOCX file.")
        return False

    text_content = re.sub(r'<[^>]+>', '', xml_content)

    static_placeholders = [
        "[Client Name]", "[Assessment Start Date]", "DEMO CORP"
    ]

    for p in static_placeholders:
        if p in text_content:
            print(f"WARNING: Found possible leftover static placeholder: '{p}'")

    clean_jinja = re.sub(r'\{%\s*(p|tr|tc)\s+', '{% ', text_content)
    clean_jinja = re.sub(r'\{%\s*(p|tr|tc)\s+endfor', '{% endfor', clean_jinja)

    for_count = len(re.findall(r'\{%\s*for\b', clean_jinja))
    endfor_count = len(re.findall(r'\{%\s*endfor\b', clean_jinja))

    if for_count != endfor_count:
        print(f"ERROR: Mismatched loop tags in raw XML! Found {for_count} 'for' tags and {endfor_count} 'endfor' tags.")
        return False
    else:
        print("SUCCESS: Found matching number of 'for' and 'endfor' tags.")

    vars = set(re.findall(r'\{\{\s*([a-zA-Z0-9_\.]+)\s*\}\}', clean_jinja))
    vars.update(re.findall(r'\{%\s*for\s+[a-zA-Z0-9_]+\s+in\s+([a-zA-Z0-9_\.]+)\s*%\}', clean_jinja))

    locals = ['pt', 'finding', 'exclusion', 'allowance', 'activity', 'category', 'obs', 'ref', 'img', 'appendix', 'excl', 'allow', 'act', 'cat']
    report_vars = [
        'company_name', 'report_title', 'report_date_month', 'report_date_year', 'report_date_day',
        'client_contact_name', 'client_contact_title', 'client_contact_email',
        'project_code', 'report_version', 'client_name', 'lead_tester_name',
        'lead_tester_title', 'lead_tester_email', 'assessment_start_date',
        'assessment_end_date', 'testing_duration', 'penetration_tests', 'appendices'
    ]

    non_report_vars = []
    for v in vars:
        # handle filters / logic that might remain attached to var names
        v_clean = re.sub(r'\[.*\]', '', v).split('|')[0]
        root = v_clean.split('.')[0]

        if root not in locals and root not in report_vars:
            if not root.startswith('loop'):
                non_report_vars.append(v)

    if non_report_vars:
        print(f"WARNING: Found unexpected variables not mapped in schema or local loops: {non_report_vars}")
    else:
        print("SUCCESS: All template variables properly map to schema keys and loop instances.")

    print("Validation completed.")
    return True

if __name__ == "__main__":
    if not validate_docx("/app/VAPT_Template.docx"):
        sys.exit(1)
