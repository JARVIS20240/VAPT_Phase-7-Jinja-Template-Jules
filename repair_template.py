import zipfile
import os
import shutil
import re
from docx import Document

def repair_template():
    docx_path = 'VAPT_Template.docx'
    out_path = 'VAPT_Template.docx'
    temp_dir = "temp_docx"

    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)

    with zipfile.ZipFile(docx_path, 'r') as z:
        z.extractall(temp_dir)

    # Task 1: TOC formatting
    styles_path = os.path.join(temp_dir, 'word', 'styles.xml')
    with open(styles_path, 'r', encoding='utf-8') as f:
        styles_xml = f.read()

    tab_def = '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9350"/></w:tabs>'

    for level in range(1, 5):
        style_id = f'TOC{level}'
        if f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{style_id}">' in styles_xml or \
           f'<w:style w:type="paragraph" w:styleId="{style_id}">' in styles_xml:

            pattern = re.compile(f'(<w:style[^>]+w:styleId="{style_id}"[^>]*>.*?)(</w:style>)', re.DOTALL)
            match = pattern.search(styles_xml)
            if match:
                style_block = match.group(1)
                if '<w:pPr>' in style_block:
                    if '<w:tabs>' not in style_block:
                        style_block = style_block.replace('<w:pPr>', f'<w:pPr>{tab_def}')
                else:
                    name_pattern = re.compile(r'(<w:name[^>]+/>)')
                    name_match = name_pattern.search(style_block)
                    if name_match:
                        style_block = style_block.replace(name_match.group(1), f'{name_match.group(1)}<w:pPr>{tab_def}</w:pPr>')

                styles_xml = styles_xml[:match.start()] + style_block + match.group(2) + styles_xml[match.end():]

    with open(styles_path, 'w', encoding='utf-8') as f:
        f.write(styles_xml)

    settings_path = os.path.join(temp_dir, 'word', 'settings.xml')
    with open(settings_path, 'r', encoding='utf-8') as f:
        settings_xml = f.read()

    if '<w:updateFields w:val="true"/>' not in settings_xml:
        settings_xml = settings_xml.replace('</w:settings>', '<w:updateFields w:val="true"/></w:settings>')
        with open(settings_path, 'w', encoding='utf-8') as f:
            f.write(settings_xml)

    with zipfile.ZipFile('VAPT_Template_temp.docx', 'w', zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, temp_dir)
                z.write(file_path, arcname)

    shutil.rmtree(temp_dir)

    # Rebuild paragraphs safely using python-docx
    doc = Document('VAPT_Template_temp.docx')

    # Task 2: Email Client
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if 'Email:' in p.text and 'lead_tester_email' not in p.text and 'client_contact_email' not in p.text:
                        p.clear()
                        p.add_run('Email: {{ client_contact_email }}')

    # Task 3: Assessment Components Loop Move
    loop_p = None
    first_ptt_p = None
    for p in doc.paragraphs:
        if '{% for pt in penetration_tests %}' in p.text:
            loop_p = p
        if 'Penetration Test Type' in p.text and p.style.name != 'TOC 2' and first_ptt_p is None:
            first_ptt_p = p

    if loop_p and first_ptt_p:
        loop_p.clear()
        # insert new loop right before the target heading natively
        first_ptt_p.insert_paragraph_before('{% for pt in penetration_tests %}')

    # Replace "Penetration Test Type" with "{{ pt.type }}"
    for p in doc.paragraphs:
        if 'Penetration Test Type' in p.text and p.style.name != 'TOC 2':
            text = p.text.replace('Penetration Test Type', '{{ pt.type }}')
            p.clear()
            p.add_run(text)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if 'Penetration Test Type' in p.text:
                        text = p.text.replace('Penetration Test Type', '{{ pt.type }}')
                        p.clear()
                        p.add_run(text)

    # Task 4: Scope Table Details
    for table in doc.tables:
        if table.rows and table.rows[0].cells and 'Assessment' in table.rows[0].cells[0].text:
            if len(table.rows) > 1:
                for p in table.rows[1].cells[1].paragraphs:
                    if '{{ pt.type }}' in p.text:
                        p.clear()
                        p.add_run('{{ pt.scope_details }}')
            break

    # Task 5/6: Fix list slicing and placeholder bullets
    for p in doc.paragraphs:
        if '{% for excl in pt.scope_exclusions[2:] %}' in p.text:
            text = p.text.replace('pt.scope_exclusions[2:]', 'pt.scope_exclusions')
            text = text.replace('{{ excl }}', '{{ exclusion }}')
            text = text.replace('{% if not loop.last %} ', '')
            text = text.replace('{% endif %}', '')
            p.clear()
            p.add_run(text)

        if '{% for allow in pt.client_allowances[2:] %}' in p.text:
            text = p.text.replace('pt.client_allowances[2:]', 'pt.client_allowances')
            text = text.replace('{{ allow }}', '{{ allowance }}')
            text = text.replace('{% if not loop.last %} ', '')
            text = text.replace('{% endif %}', '')
            p.clear()
            p.add_run(text)

        if '{% for act in pt.testing_activities[3:] %}' in p.text:
            text = p.text.replace('pt.testing_activities[3:]', 'pt.testing_activities')
            text = text.replace('{{ act }}', '{{ activity }}')
            text = text.replace('{% if not loop.last %} ', '')
            text = text.replace('{% endif %}', '')
            p.clear()
            p.add_run(text)

        if '{% for cat in pt.finding_categories[3:] %}' in p.text:
            text = p.text.replace('pt.finding_categories[3:]', 'pt.finding_categories')
            text = text.replace('{{ cat }}', '{{ category }}')
            text = text.replace('{% if not loop.last %} ', '')
            text = text.replace('{% endif %}', '')
            p.clear()
            p.add_run(text)

    # Remove dummy bullets
    for p in doc.paragraphs:
        if p.style.name == 'List Paragraph' and p.text.strip() == '{{ pt.type }}':
            p.clear()

    doc.save(out_path)
    os.remove('VAPT_Template_temp.docx')

if __name__ == "__main__":
    repair_template()
