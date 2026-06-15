---
name: md-to-pdf
description: Convert Markdown documents to PDF format. Use this skill when the user wants to convert .md files to .pdf, export Markdown as PDF, or create PDF from Markdown content. Supports Chinese text, code syntax highlighting, and custom styling. Includes preview feature to review styling before conversion.
---

# Md To Pdf

## Overview

This skill enables conversion of Markdown documents to PDF format with support for Chinese characters, code blocks, tables, and custom CSS styling. **Includes a preview feature** that shows the converted styling in the dialog before generating the actual PDF.

## Workflow

### Step 1: Identify Input and Output

Determine the source Markdown file and desired output location:
- **Input**: Path to `.md` file or Markdown content
- **Output**: Desired PDF file path (default: same directory as input, with `.pdf` extension)
- **Styling**: Any custom CSS requirements (optional)

### Step 2: Preview Conversion Result (Required)

**CRITICAL: Always preview before actual conversion!**

Before generating the PDF, MUST show the user a preview of how the Markdown will look when converted:

1. **Convert MD to HTML**: Use Python to convert the Markdown file to HTML with CSS styling
2. **Display preview**: Use `show_widget` tool to render the HTML in the dialog
3. **Wait for confirmation**: Ask the user if the styling looks correct
4. **Proceed only after confirmation**: Do NOT generate PDF until user confirms

**Implementation:**

```python
# Convert MD to HTML for preview
import markdown
from pathlib import Path

def generate_html_preview(md_file, css_file=None):
    """Generate HTML preview from Markdown file."""
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Convert to HTML
    extensions = ['extra', 'codehilite', 'fenced_code', 'tables', 'toc']
    html_content = markdown.markdown(md_content, extensions=extensions)
    
    # Read CSS
    css = ""
    if css_file and Path(css_file).exists():
        with open(css_file, 'r', encoding='utf-8') as f:
            css = f.read()
    else:
        # Default CSS for preview
        css = """
            body { font-family: "Microsoft YaHei", "SimSun", sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }
            h1 { border-bottom: 2px solid #333; padding-bottom: 0.3em; }
            h2 { border-bottom: 1px solid #ccc; padding-bottom: 0.3em; }
            code { background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }
            pre { background-color: #f4f4f4; padding: 10px; border-radius: 5px; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f4f4f4; }
            blockquote { border-left: 4px solid #ccc; margin: 1em 0; padding-left: 1em; color: #666; }
        """
    
    # Wrap in full HTML
    full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>{css}</style>
</head>
<body>
{html_content}
</body>
</html>"""
    
    return full_html

# Generate and display preview
html = generate_html_preview(md_file, css_file)
# Use show_widget to display the HTML preview
```

**Ask user for confirmation:**
```
"请查看上方预览，确认样式是否符合预期？如果满意，我将开始生成 PDF 文件。"
```

**Only proceed to Step 3 after user confirms!**

### Step 3: Choose Conversion Method

Based on available tools and user environment, select the appropriate method:

**Method A: Python (reportlab) - Recommended for Windows**

Use when Python environment is available and you need reliable Chinese text support.

```bash
# Use the skill's script
python scripts/md_to_pdf_reportlab.py input.md output.pdf
```

**Method B: Python (weasyprint or markdown2pdf)**

Use when weasyprint is installed and custom styling is needed.

```python
# scripts/md_to_pdf.py
import subprocess
import sys
import os

def convert_md_to_pdf(md_file, output_file=None, css_file=None):
    """
    Convert Markdown to PDF using pandoc or weasyprint.
    
    Args:
        md_file: Path to input Markdown file
        output_file: Path to output PDF (optional, defaults to md_file.pdf)
        css_file: Path to custom CSS file (optional)
    """
    if output_file is None:
        output_file = os.path.splitext(md_file)[0] + '.pdf'
    
    # Try pandoc first (best quality)
    try:
        cmd = ['pandoc', md_file, '-o', output_file]
        if css_file:
            cmd.extend(['--css', css_file])
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✅ PDF created: {output_file}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    # Fallback: Use Python markdown + weasyprint
    try:
        import markdown
        from weasyprint import HTML, CSS
        
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        html_content = markdown.markdown(md_content, extensions=['extra', 'codehilite'])
        
        # Add basic styling
        css = CSS(string='''
            @page { margin: 2cm; }
            body { font-family: "Microsoft YaHei", "SimSun", sans-serif; }
            code { background-color: #f4f4f4; padding: 2px 4px; }
            pre { background-color: #f4f4f4; padding: 10px; overflow-x: auto; }
        ''')
        
        if css_file:
            css = CSS(filename=css_file)
        
        HTML(string=html_content).write_pdf(output_file, stylesheets=[css])
        print(f"✅ PDF created: {output_file}")
        return True
        
    except ImportError:
        print("❌ Required packages not found. Install with: pip install markdown weasyprint")
        return False
```

**Method C: Pandoc (Command Line)**

Use when pandoc is installed on the system.

```bash
# Basic conversion
pandoc input.md -o output.pdf

# With custom styling
pandoc input.md -o output.pdf --css=style.css

# With table of contents
pandoc input.md -o output.pdf --toc

# Chinese support (XeLaTeX)
pandoc input.md -o output.pdf --pdf-engine=xelatex -V CJKmainfont="Microsoft YaHei"
```

**Method D: Online Converters (Fallback)**

When local tools are unavailable, suggest online tools:
- Markdown to PDF converters (search via WebSearch)
- Export from editors like Typora, VS Code with Markdown PDF extension

### Step 4: Execute Conversion

Run the selected method and verify the output PDF is created successfully.

### Step 5: Verify Output

Check that the PDF:
- Opens correctly
- Displays Chinese characters properly
- Preserves formatting (headers, lists, code blocks, tables)
- Maintains image references (if any)

## Quick Start Examples

**Example 1: Basic conversion with preview**
```
User: "Convert this Markdown file to PDF"
→ Step 1: Identify input/output
→ Step 2: Generate HTML preview and show in dialog
→ Step 3: Wait for user confirmation
→ Step 4: Convert to PDF after confirmation
```

**Example 2: With custom styling**
```
User: "Convert README.md to PDF with a professional style"
→ Apply custom CSS for professional formatting
→ Preview with custom styling
→ Convert after confirmation
```

**Example 3: Batch conversion**
```
User: "Convert all Markdown files in this folder to PDF"
→ Loop through all .md files
→ Preview each (or preview first as sample)
→ Convert each to .pdf
```

## Dependencies

### Python Method (reportlab - Recommended)
```bash
pip install reportlab markdown
```

### Python Method (weasyprint)
```bash
pip install markdown weasyprint
# Or with pandoc support
pip install pypandoc
```

### Pandoc Method
Download and install pandoc from: https://pandoc.org/installing.html

For Chinese PDF support with LaTeX:
- Install TeX Live or MiKTeX
- Use XeLaTeX engine with CJK font support

## Resources

### scripts/

The `scripts/md_to_pdf.py` file provides a reusable Python script for conversion.

**Usage:**
```bash
python scripts/md_to_pdf.py input.md output.pdf [style.css]
```

The `scripts/md_to_pdf_reportlab.py` file provides a pure Python solution using reportlab (recommended for Windows).

**Usage:**
```bash
python scripts/md_to_pdf_reportlab.py input.md output.pdf
```

### references/

Store any reference materials about Markdown syntax, CSS styling for PDF, or pandoc documentation.

### assets/

Place any default CSS templates or sample PDF outputs here.

**Included CSS templates:**
- `assets/professional.css`: Professional PDF style with Chinese font support

---

**Note:** Delete any unused example files (`scripts/example.py`, `references/api_reference.md`, `assets/example_asset.txt`) if not needed.
