#!/usr/bin/env python3
"""
Markdown to PDF Converter using reportlab
Supports Chinese text, basic Markdown syntax, tables, and code blocks.
"""

import re
import sys
import os
import argparse
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO

# Register Chinese font
def register_chinese_font():
    """Register Chinese font for PDF output."""
    font_paths = [
        'C:/Windows/Fonts/msyh.ttc',   # Microsoft YaHei
        'C:/Windows/Fonts/simsun.ttc',    # SimSun
        'C:/Windows/Fonts/simhei.ttf',    # SimHei
        'C:/Windows/Fonts/kaiti.ttf',      # KaiTi
        'C:/Windows/Fonts/simkai.ttf',    # SimKai
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                font_name = os.path.splitext(os.path.basename(font_path))[0]
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                return 'ChineseFont'
            except Exception as e:
                continue
    
    # Fallback: use Helvetica (won't display Chinese properly)
    print("⚠️ Warning: Chinese font not found, using default font (Chinese may not display)")
    return 'Helvetica'

def parse_markdown(md_text, font_name):
    """Parse Markdown text and convert to reportlab flowables."""
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
    from reportlab.lib import colors
    
    styles = getSampleStyleSheet()
    
    # Custom styles for Chinese
    title_style = ParagraphStyle(
        'ChineseTitle',
        parent=styles['Heading1'],
        fontName=font_name,
        fontSize=18,
        leading=24,
        spaceAfter=12,
        alignment=TA_CENTER,
    )
    
    h1_style = ParagraphStyle(
        'ChineseH1',
        parent=styles['Heading1'],
        fontName=font_name,
        fontSize=16,
        leading=20,
        spaceAfter=10,
        spaceBefore=15,
    )
    
    h2_style = ParagraphStyle(
        'ChineseH2',
        parent=styles['Heading2'],
        fontName=font_name,
        fontSize=14,
        leading=18,
        spaceAfter=8,
        spaceBefore=12,
    )
    
    h3_style = ParagraphStyle(
        'ChineseH3',
        parent=styles['Heading3'],
        fontName=font_name,
        fontSize=12,
        leading=16,
        spaceAfter=6,
        spaceBefore=10,
    )
    
    body_style = ParagraphStyle(
        'ChineseBody',
        parent=styles['BodyText'],
        fontName=font_name,
        fontSize=10,
        leading=14,
        spaceAfter=6,
    )
    
    code_style = ParagraphStyle(
        'ChineseCode',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8,
        leading=10,
        leftIndent=10,
        rightIndent=10,
    )
    
    flowables = []
    lines = md_text.split('\n')
    i = 0
    in_code_block = False
    in_table = False
    table_rows = []
    code_lines = []
    
    while i < len(lines):
        line = lines[i]
        
        # Code block
        if line.strip().startswith('``'):
            if in_code_block:
                # End code block
                code_text = '\n'.join(code_lines)
                flowables.append(Preformatted(code_text, code_style))
                flowables.append(Spacer(1, 0.2*cm))
                code_lines = []
                in_code_block = False
            else:
                # Start code block
                in_code_block = True
            i += 1
            continue
        
        if in_code_block:
            code_lines.append(line)
            i += 1
            continue
        
        # Table
        if '|' in line and not line.strip().startswith('#'):
            if not in_table:
                in_table = True
                table_rows = []
            # Parse table row
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if cells and not all(c.strip('-').strip() == '' for c in cells):
                table_rows.append(cells)
            i += 1
            continue
        elif in_table:
            # End of table
            if table_rows:
                table = Table(table_rows)
                table_style = TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, -1), font_name),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ])
                table.setStyle(table_style)
                flowables.append(table)
                flowables.append(Spacer(1, 0.3*cm))
            in_table = False
            table_rows = []
        
        # Horizontal rule
        if re.match(r'^[-*_]{3,}$', line.strip()):
            flowables.append(Spacer(1, 0.2*cm))
            i += 1
            continue
        
        # Headers
        if line.strip().startswith('#'):
            level = len(line.strip()) - len(line.strip().lstrip('#'))
            text = line.strip().lstrip('#').strip()
            
            if level == 1:
                flowables.append(Paragraph(text, h1_style))
            elif level == 2:
                flowables.append(Paragraph(text, h2_style))
            elif level >= 3:
                flowables.append(Paragraph(text, h3_style))
            i += 1
            continue
        
        # List items
        if re.match(r'^[\s]*[-*+]\s+', line) or re.match(r'^\s*\d+\.\s+', line):
            text = re.sub(r'^[\s]*[-*+\d.]+\s+', '', line.strip())
            # Simple bullet point
            flowables.append(Paragraph(f"• {text}", body_style))
            i += 1
            continue
        
        # Empty line
        if not line.strip():
            flowables.append(Spacer(1, 0.2*cm))
            i += 1
            continue
        
        # Regular paragraph
        # Remove Markdown formatting (basic)
        text = line.strip()
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)  # Bold
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)   # Italic
        text = re.sub(r'`(.+?)`', r'<font name="Courier">\1</font>', text)  # Inline code
        
        if text:
            flowables.append(Paragraph(text, body_style))
        
        i += 1
    
    # Handle code block at end of file
    if in_code_block and code_lines:
        code_text = '\n'.join(code_lines)
        flowables.append(Preformatted(code_text, code_style))
    
    return flowables

def convert_md_to_pdf(md_file, output_file, font_name='ChineseFont'):
    """Convert Markdown file to PDF."""
    # Read Markdown file
    try:
        with open(md_file, 'r', encoding='utf-8') as f:
            md_text = f.read()
    except Exception as e:
        return False, f"❌ Error reading file: {e}"
    
    # Create PDF
    try:
        doc = SimpleDocTemplate(
            output_file,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm,
        )
        
        # Build PDF
        flowables = parse_markdown(md_text, font_name)
        doc.build(flowables)
        
        return True, f"✅ PDF created: {output_file}"
        
    except Exception as e:
        return False, f"❌ Error creating PDF: {e}"

def main():
    parser = argparse.ArgumentParser(description='Convert Markdown to PDF using reportlab')
    parser.add_argument('input', help='Input Markdown file')
    parser.add_argument('output', nargs='?', help='Output PDF file (optional)')
    parser.add_argument('--font', help='Specify Chinese font path')
    
    args = parser.parse_args()
    
    # Validate input
    if not os.path.exists(args.input):
        print(f"❌ Input file not found: {args.input}")
        sys.exit(1)
    
    # Default output
    if args.output is None:
        args.output = os.path.splitext(args.input)[0] + '.pdf'
    
    # Register font
    print("🔄 Registering Chinese font...")
    font_name = register_chinese_font()
    print(f"   Using font: {font_name}")
    
    # Convert
    print(f"🔄 Converting {args.input} to {args.output}...")
    success, message = convert_md_to_pdf(args.input, args.output, font_name)
    print(message)
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
