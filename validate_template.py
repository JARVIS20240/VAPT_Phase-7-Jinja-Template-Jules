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
        "[Client Name]", "[Assessment Start Date]", "Penetration Test Type"
    ]

    for p in static_placeholders:
        if p in text_content:
            print(f"WARNING: Found possible leftover static placeholder: '{p}'")

    clean_jinja = re.sub(r'\{%\s*(p|tr|tc)\s+', '{% ', text_content)
    clean_jinja = re.sub(r'\{%\s*(p|tr|tc)\s+endfor', '{% endfor', clean_jinja)

    for_count = len(re.findall(r'\{%\s*for\b', clean_jinja))
    endfor_count = len(re.findall(r'\{%\s*endfor\b', clean_jinja))

    if for_count != endfor_count:
        print(f"WARNING: Mismatched loop tags in raw XML! Found {for_count} 'for' tags and {endfor_count} 'endfor' tags.")
    else:
        print("SUCCESS: Found matching number of 'for' and 'endfor' tags.")

    vars = set(re.findall(r'\{\{\s*([a-zA-Z0-9_\.]+)\s*\}\}', clean_jinja))
    vars.update(re.findall(r'\{%\s*for\s+[a-zA-Z0-9_]+\s+in\s+([a-zA-Z0-9_\.]+)\s*%\}', clean_jinja))

    locals = ['pt', 'finding', 'exclusion', 'allowance', 'activity', 'category', 'obs', 'ref', 'img']
    non_report_vars = []
    for v in vars:
        root = v.split('.')[0]
        if root not in locals and root != 'report':
            non_report_vars.append(v)

    if non_report_vars:
        print(f"WARNING: Found unexpected root variables: {non_report_vars}")

    print("Validation completed.")
    return True

if __name__ == "__main__":
    if not validate_docx("/app/certin_olpst.docx"):
        sys.exit(1)
