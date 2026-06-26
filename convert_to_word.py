"""
将 Markdown 文档转换为 Word (.docx) 格式
用于：软件开发项目流程梳理
"""

import re
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# 项目根目录
BASE_DIR = r"C:\Users\黄旭\Documents\软件开发项目流程梳理"

# 需要转换的文件列表
FILES = [
    "1-软件开发完整流程.md",
    "2-角色说明文档.md",
    "3-AI协作指南.md",
    "4-Skills清单.md",
    "5-补充建议.md",
    "6-项目实施模型与裁剪指南.md",
    "7-完整实施计划蓝图.md",
    "8-AI协作实操方案与多AI协同指南.md",
    "9-AI风险防护体系与自主执行架构.md",
    "10-AI间通信协议与自动接力方案.md",
    "11-AI协作解决方案全景探索.md",
    "12-AI协作深度对比与生态集成.md",
    "13-完整流程图体系.md",
]

# 颜色定义
ACCENT_BLUE = RGBColor(0x1A, 0x73, 0xE8)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MEDIUM_GRAY = RGBColor(0x66, 0x66, 0x66)
LIGHT_BG = RGBColor(0xF5, 0xF5, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEADER_BG = "1A73E8"


def add_styled_paragraph(doc, text, style_name=None, bold=False, 
                         font_size=None, color=None, alignment=None,
                         space_before=None, space_after=None):
    """添加带样式的段落"""
    p = doc.add_paragraph()
    if style_name:
        p.style = doc.styles[style_name]
    run = p.add_run(text)
    if bold:
        run.bold = True
    if font_size:
        run.font.size = Pt(font_size)
    if color:
        run.font.color.rgb = color
    if alignment is not None:
        p.alignment = alignment
    if space_before:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def add_code_block(doc, code_text):
    """添加代码块"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    # 设置灰色背景
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F0F0F0"/>')
    p.paragraph_format.element.get_or_add_pPr().append(shading_elm)
    run = p.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = DARK_GRAY
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    return p


def add_checklist(doc, text, checked=False):
    """添加复选框项"""
    p = doc.add_paragraph()
    prefix = "[x] " if checked else "[ ] "
    run = p.add_run(prefix)
    run.font.size = Pt(10)
    run = p.add_run(text)
    run.font.size = Pt(10)
    run.font.color.rgb = DARK_GRAY
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(1)
    return p


def add_table_from_data(doc, headers, rows, col_widths=None):
    """添加格式化表格"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    
    # 表头
    header_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        header_cells[i].text = header
        for paragraph in header_cells[i].paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)
                run.font.color.rgb = WHITE
        # 设置表头背景色
        shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{HEADER_BG}"/>')
        header_cells[i]._tc.get_or_add_tcPr().append(shading_elm)
    
    # 数据行
    for row_idx, row_data in enumerate(rows):
        row_cells = table.rows[row_idx + 1].cells
        for col_idx, cell_text in enumerate(row_data):
            row_cells[col_idx].text = str(cell_text)
            for paragraph in row_cells[col_idx].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)
                    run.font.color.rgb = DARK_GRAY
            # 交替行背景
            if row_idx % 2 == 1:
                shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
                row_cells[col_idx]._tc.get_or_add_tcPr().append(shading_elm)
    
    if col_widths:
        for i, width in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(width)
    
    doc.add_paragraph()  # 表后空行
    return table


def convert_md_to_docx(md_path, docx_path):
    """将 Markdown 文件转换为 Word 文档"""
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Microsoft YaHei'
    font.size = Pt(10.5)
    font.color.rgb = DARK_GRAY
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    
    # 设置页边距
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
    
    lines = content.split('\n')
    in_code_block = False
    code_buffer = []
    in_table = False
    table_buffer = []
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # 代码块处理
        if line.startswith('```'):
            if in_code_block:
                add_code_block(doc, '\n'.join(code_buffer))
                code_buffer = []
                in_code_block = False
            else:
                in_code_block = True
            i += 1
            continue
        
        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue
        
        # 空行
        if not line.strip():
            i += 1
            continue
        
        # 水平分割线
        if line.strip() in ['---', '___', '***']:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run('─' * 50)
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)
            i += 1
            continue
        
        # 标题
        if line.startswith('###### '):
            text = line[7:].strip()
            add_styled_paragraph(doc, text, bold=True, font_size=11, color=ACCENT_BLUE, space_before=8, space_after=4)
        elif line.startswith('##### '):
            text = line[6:].strip()
            add_styled_paragraph(doc, text, bold=True, font_size=11.5, color=ACCENT_BLUE, space_before=8, space_after=4)
        elif line.startswith('#### '):
            text = line[5:].strip()
            add_styled_paragraph(doc, text, bold=True, font_size=12, color=ACCENT_BLUE, space_before=10, space_after=4)
        elif line.startswith('### '):
            text = line[4:].strip()
            add_styled_paragraph(doc, text, bold=True, font_size=13, color=ACCENT_BLUE, space_before=12, space_after=6)
        elif line.startswith('## '):
            text = line[3:].strip()
            add_styled_paragraph(doc, text, bold=True, font_size=15, color=ACCENT_BLUE, space_before=16, space_after=8)
        elif line.startswith('# '):
            text = line[2:].strip()
            add_styled_paragraph(doc, text, bold=True, font_size=20, color=ACCENT_BLUE, 
                               alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before=20, space_after=12)
        
        # 表格
        elif '|' in line and line.strip().startswith('|'):
            table_buffer.append(line)
            # 检测表格结束
            if i + 1 >= len(lines) or '|' not in lines[i+1] or not lines[i+1].strip().startswith('|'):
                # 解析并添加表格
                if len(table_buffer) >= 2:  # 至少有表头和数据
                    # 过滤分隔行
                    data_rows = [r for r in table_buffer if not re.match(r'^\|[\s:-]+\|', r)]
                    if data_rows:
                        headers = [h.strip() for h in data_rows[0].split('|')[1:-1]]
                        rows_data = []
                        for data_line in data_rows[1:]:
                            cells = [c.strip() for c in data_line.split('|')[1:-1]]
                            if cells:
                                rows_data.append(cells)
                        if rows_data:
                            add_table_from_data(doc, headers, rows_data)
                table_buffer = []
        elif table_buffer:
            # 检查下一行是否是分隔行或新表格
            table_buffer.append(line)
            continue
        
        # 复选框
        elif re.match(r'^-\s*\[[\sxX]\]', line):
            checked = 'x' in line.lower() or 'x' in line
            text = re.sub(r'^-\s*\[[\sxX]\]\s*', '', line)
            add_checklist(doc, text, checked)
        
        # 有序列表
        elif re.match(r'^\d+[\.\)]\s', line):
            text = re.sub(r'^\d+[\.\)]\s*', '', line)
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # 去除加粗标记
            text = re.sub(r'`(.*?)`', r'\1', text)
            p = doc.add_paragraph()
            run = p.add_run(f"  {text}")
            run.font.size = Pt(10)
            run.font.color.rgb = DARK_GRAY
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.left_indent = Cm(0.5)
        
        # 无序列表
        elif line.strip().startswith('- ') or line.strip().startswith('* '):
            text = re.sub(r'^[\s]*[-*]\s*', '', line)
            # 处理加粗
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'`(.*?)`', r'\1', text)
            p = doc.add_paragraph()
            run = p.add_run(f"  • {text}")
            run.font.size = Pt(10)
            run.font.color.rgb = DARK_GRAY
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.left_indent = Cm(0.5)
        
        else:
            # 普通段落
            text = line.strip()
            if not text:
                i += 1
                continue
            
            # 处理加粗
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            # 处理行内代码
            text = re.sub(r'`(.*?)`', r'\1', text)
            
            p = doc.add_paragraph()
            run = p.add_run(text)
            run.font.size = Pt(10.5)
            run.font.color.rgb = DARK_GRAY
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
        
        i += 1
    
    # 添加页脚
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        run = p.add_run(f"Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d')} | Sisyphus AI")
        run.font.size = Pt(8)
        run.font.color.rgb = MEDIUM_GRAY
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.save(docx_path)
    return docx_path


def main():
    print("=" * 60)
    print("Markdown -> Word Document Converter")
    print("=" * 60)
    
    for md_file in FILES:
        md_path = os.path.join(BASE_DIR, md_file)
        docx_name = md_file.replace('.md', '.docx')
        docx_path = os.path.join(BASE_DIR, docx_name)
        
        if not os.path.exists(md_path):
            print(f"  [FAIL] Not found: {md_file}")
            continue
        
        try:
            convert_md_to_docx(md_path, docx_path)
            print(f"  [OK] {md_file} -> {docx_name}")
        except Exception as e:
            print(f"  [FAIL] {md_file} conversion error: {e}")
    
    print()
    print("=" * 60)
    print("Conversion complete!")
    print("Word files saved to project folder")
    print("=" * 60)


if __name__ == "__main__":
    main()
