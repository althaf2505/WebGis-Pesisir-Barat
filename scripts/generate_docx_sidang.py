import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_page_number(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def add_total_pages(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def parse_formatted_text(paragraph, text, base_font_size=Pt(12), base_italic=False, base_bold=False, base_color=RGBColor(0,0,0), font_name='Times New Roman'):
    """
    Parses **bold**, *italic*, ***bold-italic***, and `code` within text and adds runs to paragraph.
    """
    # Regex to tokenize markdown inline styles
    pattern = re.compile(r'(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*.*?\*|`.*?`)')
    tokens = pattern.split(text)
    
    for token in tokens:
        if not token:
            continue
        
        bold = base_bold
        italic = base_italic
        run_text = token
        is_code = False
        
        if token.startswith('***') and token.endswith('***') and len(token) >= 6:
            bold = True
            italic = True
            run_text = token[3:-3]
        elif token.startswith('**') and token.endswith('**') and len(token) >= 4:
            bold = True
            run_text = token[2:-2]
        elif token.startswith('*') and token.endswith('*') and len(token) >= 2:
            italic = True
            run_text = token[1:-1]
        elif token.startswith('`') and token.endswith('`') and len(token) >= 2:
            is_code = True
            run_text = token[1:-1]
            
        run = paragraph.add_run(run_text)
        run.font.name = 'Courier New' if is_code else font_name
        run.font.size = Pt(10) if is_code else base_font_size
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = base_color

def build_docx(md_path, docx_path):
    doc = Document()
    
    # 1. Page Setup & Margins (Left 3.0 cm, Right 2.5 cm, Top 2.5 cm, Bottom 2.5 cm)
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.5)
        section.different_first_page_header_footer = False
        
        # Header setup
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("Simulasi Sidang Akademik — WebGIS Mangrove Pasir Sakti")
        hrun.font.name = "Times New Roman"
        hrun.font.size = Pt(8.5)
        hrun.font.italic = True
        hrun.font.color.rgb = RGBColor(128, 128, 128)
        
        # Footer setup
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        frun1 = fp.add_run("Halaman ")
        frun1.font.name = "Times New Roman"
        frun1.font.size = Pt(9)
        frun1.font.color.rgb = RGBColor(100, 100, 100)
        
        prun = fp.add_run()
        add_page_number(prun)
        prun.font.name = "Times New Roman"
        prun.font.size = Pt(9)
        prun.font.color.rgb = RGBColor(100, 100, 100)
        
        frun2 = fp.add_run(" dari ")
        frun2.font.name = "Times New Roman"
        frun2.font.size = Pt(9)
        frun2.font.color.rgb = RGBColor(100, 100, 100)
        
        nrun = fp.add_run()
        add_total_pages(nrun)
        nrun.font.name = "Times New Roman"
        nrun.font.size = Pt(9)
        nrun.font.color.rgb = RGBColor(100, 100, 100)

    # 2. Configure Default Styles
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = RGBColor(0, 0, 0)
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.space_after = Pt(4)
    style_normal.paragraph_format.space_before = Pt(0)
    
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_code_block = False
    code_lines = []
    
    i = 0
    total_lines = len(lines)
    
    while i < total_lines:
        line = lines[i].rstrip('\r\n')
        
        # Handle code block toggle
        if line.strip().startswith('```'):
            if in_code_block:
                # End of code block
                table = doc.add_table(rows=1, cols=1)
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                table.autofit = False
                
                cell = table.cell(0, 0)
                cell.width = Inches(6.1)
                set_cell_background(cell, "F4F5F7")
                set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
                
                cp = cell.paragraphs[0]
                cp.paragraph_format.line_spacing = 1.05
                cp.paragraph_format.space_after = Pt(2)
                cp.paragraph_format.space_before = Pt(2)
                
                c_run = cp.add_run('\n'.join(code_lines))
                c_run.font.name = 'Consolas'
                c_run.font.size = Pt(8.5)
                c_run.font.color.rgb = RGBColor(30, 41, 59)
                
                p_spacer = doc.add_paragraph()
                p_spacer.paragraph_format.space_after = Pt(4)
                p_spacer.paragraph_format.space_before = Pt(0)
                
                in_code_block = False
                code_lines = []
            else:
                in_code_block = True
                code_lines = []
            i += 1
            continue
            
        if in_code_block:
            code_lines.append(line)
            i += 1
            continue
            
        stripped = line.strip()
        
        # Blank line
        if not stripped:
            i += 1
            continue
            
        # Horizontal rule
        if stripped in ['---', '***', '___']:
            # Subtle divider
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p_border = parse_xml(r'<w:pBdr %s><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/></w:pBdr>' % nsdecls('w'))
            p._p.get_or_add_pPr().append(p_border)
            i += 1
            continue
            
        # Heading 1: #
        if stripped.startswith('# '):
            text = stripped[2:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            parse_formatted_text(p, text, base_font_size=Pt(16), base_bold=True, base_color=RGBColor(15, 23, 42))
            i += 1
            continue

        # Heading 2: ##
        if stripped.startswith('## '):
            text = stripped[3:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(11)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            parse_formatted_text(p, text, base_font_size=Pt(14), base_bold=True, base_color=RGBColor(30, 41, 59))
            i += 1
            continue

        # Heading 3: ###
        if stripped.startswith('### '):
            text = stripped[4:].strip()
            
            # Check if this is a Question or Trap Question header
            if text.startswith('PERTANYAAN') or text.startswith('JEBAKAN'):
                # Render as a distinct card header
                table = doc.add_table(rows=1, cols=1)
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                table.autofit = False
                
                cell = table.cell(0, 0)
                cell.width = Inches(6.1)
                
                # Darker / distinguished header band
                bg_color = "1E293B" if text.startswith('JEBAKAN') else "0F3E5D"
                set_cell_background(cell, bg_color)
                set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
                
                hp = cell.paragraphs[0]
                hp.paragraph_format.space_before = Pt(2)
                hp.paragraph_format.space_after = Pt(2)
                
                label_prefix = "[PERTANYAAN MENJEBAK] " if text.startswith('JEBAKAN') else "[PANDUAN SIDANG] "
                run1 = hp.add_run(label_prefix)
                run1.font.name = "Times New Roman"
                run1.font.size = Pt(10)
                run1.font.bold = True
                run1.font.color.rgb = RGBColor(255, 215, 0) if text.startswith('JEBAKAN') else RGBColor(186, 230, 253)
                
                run2 = hp.add_run(text)
                run2.font.name = "Times New Roman"
                run2.font.size = Pt(12)
                run2.font.bold = True
                run2.font.color.rgb = RGBColor(255, 255, 255)
            else:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = True
                parse_formatted_text(p, text, base_font_size=Pt(12), base_bold=True, base_color=RGBColor(15, 23, 42))
            i += 1
            continue

        # Blockquote: >
        if stripped.startswith('>'):
            quote_text = stripped.lstrip('>').strip()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.right_indent = Inches(0.2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.3
            
            # Left border for blockquote
            p_border = parse_xml(r'<w:pBdr %s><w:left w:val="single" w:sz="18" w:space="8" w:color="0284C7"/></w:pBdr>' % nsdecls('w'))
            p._p.get_or_add_pPr().append(p_border)
            
            parse_formatted_text(p, quote_text, base_font_size=Pt(11), base_italic=True, base_color=RGBColor(30, 41, 59))
            i += 1
            continue

        # Bullet list: - or *
        if stripped.startswith('- ') or stripped.startswith('* '):
            list_text = stripped[2:].strip()
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.35
            parse_formatted_text(p, list_text, base_font_size=Pt(11.5))
            i += 1
            continue

        # Numbered list: digits.
        num_match = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if num_match:
            num = num_match.group(1)
            list_text = num_match.group(2).strip()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.4
            
            num_run = p.add_run(f"{num}. ")
            num_run.font.name = "Times New Roman"
            num_run.font.size = Pt(12)
            num_run.font.bold = True
            
            parse_formatted_text(p, list_text, base_font_size=Pt(12))
            i += 1
            continue

        # Normal Paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.5
        
        # Check specific Q&A labels to format nicely
        if stripped.startswith('**PERTANYAAN DOSEN:**') or stripped.startswith('**PERTANYAAN LANJUTAN:**'):
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
        elif stripped.startswith('**JAWABAN YANG DISARANKAN:**') or stripped.startswith('**JAWABAN LANJUTAN:**') or stripped.startswith('**JAWABAN CERDAS MAHASISWA:**'):
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(3)
        elif stripped.startswith('**POIN PENTING:**') or stripped.startswith('**POIN KUNCI:**') or stripped.startswith('**INTI JEBAKAN:**'):
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(2)
            
        parse_formatted_text(p, stripped, base_font_size=Pt(12))
        i += 1

    doc.save(docx_path)
    print(f"Successfully generated DOCX at: {docx_path}")

if __name__ == '__main__':
    md_file = r'SIMULASI_PERTANYAAN_SIDANG_WEBGIS_MANGROVE.md'
    docx_file = r'SIMULASI_PERTANYAAN_SIDANG_WEBGIS_MANGROVE.docx'
    build_docx(md_file, docx_file)
