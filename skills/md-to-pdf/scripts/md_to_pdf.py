#!/usr/bin/env python3
"""
Markdown to PDF Converter
Converts Markdown files to PDF with support for Chinese text and code highlighting.
"""

import subprocess
import sys
import os
import argparse

def check_dependencies():
    """Check available conversion methods."""
    methods = []
    
    # Check pandoc
    try:
        subprocess.run(['pandoc', '--version'], capture_output=True, check=True)
        methods.append('pandoc')
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    # Check Python packages
    try:
        import markdown
        from weasyprint import HTML
        methods.append('weasyprint')
    except ImportError:
        pass
    
    # Check wkhtmltopdf
    try:
        subprocess.run(['wkhtmltopdf', '--version'], capture_output=True, check=True)
        methods.append('wkhtmltopdf')
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    return methods

def convert_with_pandoc(md_file, output_file, css_file=None, toc=False):
    """Convert using pandoc (best quality, supports LaTeX)."""
    cmd = ['pandoc', md_file, '-o', output_file]
    
    if css_file and os.path.exists(css_file):
        cmd.extend(['--css', css_file])
    
    if toc:
        cmd.append('--toc')
    
    # Try to use xelatex for better Chinese support
    try:
        subprocess.run(['xelatex', '--version'], capture_output=True, check=True)
        cmd.extend(['--pdf-engine', 'xelatex'])
        cmd.extend(['-V', 'CJKmainfont=Microsoft YaHei'])
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        return True, f"✅ PDF created: {output_file}"
    else:
        return False, result.stderr

def convert_with_weasyprint(md_file, output_file, css_file=None):
    """Convert using Python markdown + weasyprint."""
    try:
        import markdown
        from weasyprint import HTML, CSS
        
        # Read Markdown
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Convert to HTML
        extensions = ['extra', 'codehilite', 'fenced_code', 'tables', 'toc']
        html_content = markdown.markdown(md_content, extensions=extensions)
        
        # Add HTML wrapper
        full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{os.path.splitext(os.path.basename(md_file))[0]}</title>
</head>
<body>
{html_content}
</body>
</html>"""
        
        # Apply CSS
        stylesheets = []
        default_css = CSS(string='''
            @page { margin: 2cm; size: A4; }
            body { 
                font-family: "Microsoft YaHei", "SimSun", "Arial Unicode MS", sans-serif;
                font-size: 11pt;
                line-height: 1.6;
            }
            h1, h2, h3, h4, h5, h6 { 
                color: #333;
                margin-top: 1.5em;
                margin-bottom: 0.5em;
            }
            h1 { font-size: 2em; border-bottom: 2px solid #333; padding-bottom: 0.3em; }
            h2 { font-size: 1.5em; border-bottom: 1px solid #ccc; padding-bottom: 0.3em; }
            code { 
                background-color: #f4f4f4; 
                padding: 2px 4px; 
                border-radius: 3px;
                font-family: "Consolas", "Courier New", monospace;
            }
            pre { 
                background-color: #f4f4f4; 
                padding: 10px; 
                border-radius: 5px;
                overflow-x: auto;
            }
            pre code { background-color: transparent; padding: 0; }
            table { border-collapse: collapse; width: 100%; margin: 1em 0; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f4f4f4; font-weight: bold; }
            blockquote { 
                border-left: 4px solid #ccc; 
                margin: 1em 0;
                padding-left: 1em;
                color: #666;
            }
            img { max-width: 100%; height: auto; }
            a { color: #0366d6; text-decoration: none; }
            a:hover { text-decoration: underline; }
        ''')
        stylesheets.append(default_css)
        
        if css_file and os.path.exists(css_file):
            stylesheets.append(CSS(filename=css_file))
        
        # Generate PDF
        HTML(string=full_html).write_pdf(output_file, stylesheets=stylesheets)
        return True, f"✅ PDF created: {output_file}"
        
    except ImportError as e:
        return False, f"❌ Missing dependency: {e}"
    except Exception as e:
        return False, f"❌ Conversion failed: {e}"

def convert_with_wkhtmltopdf(md_file, output_file, css_file=None):
    """Convert using wkhtmltopdf (requires markdown to HTML conversion first)."""
    try:
        import markdown
        
        # Convert MD to HTML first
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        html_content = markdown.markdown(md_content, extensions=['extra', 'codehilite'])
        
        # Create temp HTML file
        temp_html = md_file + '.temp.html'
        with open(temp_html, 'w', encoding='utf-8') as f:
            f.write(f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Document</title>
</head>
<body>
{html_content}
</body>
</html>""")
        
        # Convert HTML to PDF
        cmd = ['wkhtmltopdf', temp_html, output_file]
        if css_file and os.path.exists(css_file):
            cmd.extend(['--user-style-sheet', css_file])
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Clean up temp file
        if os.path.exists(temp_html):
            os.remove(temp_html)
        
        if result.returncode == 0:
            return True, f"✅ PDF created: {output_file}"
        else:
            return False, result.stderr
            
    except Exception as e:
        return False, f"❌ Conversion failed: {e}"

def convert_md_to_pdf(md_file, output_file=None, css_file=None, toc=False, method=None):
    """
    Convert Markdown file to PDF.
    
    Args:
        md_file: Path to input Markdown file
        output_file: Path to output PDF (optional, defaults to md_file.pdf)
        css_file: Path to custom CSS file (optional)
        toc: Whether to include table of contents (default: False)
        method: Conversion method to use (pandoc, weasyprint, wkhtmltopdf, or None for auto)
    
    Returns:
        tuple: (success, message)
    """
    # Validate input
    if not os.path.exists(md_file):
        return False, f"❌ Input file not found: {md_file}"
    
    if not md_file.lower().endswith('.md'):
        return False, f"❌ Input file must be a .md file: {md_file}"
    
    # Default output file
    if output_file is None:
        output_file = os.path.splitext(md_file)[0] + '.pdf'
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Auto-detect method if not specified
    if method is None:
        available = check_dependencies()
        if not available:
            return False, "❌ No conversion method available. Install pandoc, weasyprint, or wkhtmltopdf."
        
        # Prefer pandoc > weasyprint > wkhtmltopdf
        if 'pandoc' in available:
            method = 'pandoc'
        elif 'weasyprint' in available:
            method = 'weasyprint'
        elif 'wkhtmltopdf' in available:
            method = 'wkhtmltopdf'
    
    # Execute conversion
    print(f"🔄 Converting {md_file} to {output_file} using {method}...")
    
    if method == 'pandoc':
        success, msg = convert_with_pandoc(md_file, output_file, css_file, toc)
    elif method == 'weasyprint':
        success, msg = convert_with_weasyprint(md_file, output_file, css_file)
    elif method == 'wkhtmltopdf':
        success, msg = convert_with_wkhtmltopdf(md_file, output_file, css_file)
    else:
        return False, f"❌ Unknown method: {method}"
    
    return success, msg

def main():
    parser = argparse.ArgumentParser(
        description='Convert Markdown files to PDF',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python md_to_pdf.py input.md
  python md_to_pdf.py input.md output.pdf
  python md_to_pdf.py input.md output.pdf --css style.css
  python md_to_pdf.py input.md --toc
  python md_to_pdf.py input.md --method weasyprint
        '''
    )
    
    parser.add_argument('input', help='Input Markdown file (.md)')
    parser.add_argument('output', nargs='?', help='Output PDF file (optional)')
    parser.add_argument('--css', help='Custom CSS file for styling')
    parser.add_argument('--toc', action='store_true', help='Include table of contents')
    parser.add_argument('--method', choices=['pandoc', 'weasyprint', 'wkhtmltopdf'],
                        help='Conversion method (default: auto-detect)')
    parser.add_argument('--check', action='store_true', help='Check available conversion methods')
    
    args = parser.parse_args()
    
    # Check dependencies
    if args.check:
        print("Checking available conversion methods...")
        methods = check_dependencies()
        if methods:
            print(f"✅ Available methods: {', '.join(methods)}")
        else:
            print("❌ No conversion methods found.")
            print("\nTo install:")
            print("  - pandoc: https://pandoc.org/installing.html")
            print("  - weasyprint: pip install weasyprint markdown")
            print("  - wkhtmltopdf: https://wkhtmltopdf.org/downloads.html")
        return
    
    # Convert
    success, message = convert_md_to_pdf(
        md_file=args.input,
        output_file=args.output,
        css_file=args.css,
        toc=args.toc,
        method=args.method
    )
    
    print(message)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
