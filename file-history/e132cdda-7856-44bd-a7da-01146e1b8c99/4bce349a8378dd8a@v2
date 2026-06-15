#!/usr/bin/env python3
"""
Generate HTML preview from Markdown file.
Outputs HTML fragment suitable for show_widget tool.
"""

import markdown
import sys
import os
from pathlib import Path

def generate_html_fragment(md_file, css_file=None):
    """
    Convert Markdown to HTML fragment with CSS styling.
    Returns HTML fragment (no <html>, <head>, or <body> tags).
    """
    # Read Markdown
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
            body { 
                font-family: "Microsoft YaHei", "SimSun", sans-serif; 
                line-height: 1.6; 
                max-width: 800px; 
                margin: 0 auto; 
                padding: 20px;
                color: #333;
            }
            h1 { 
                border-bottom: 2px solid #333; 
                padding-bottom: 0.3em; 
                font-size: 2em;
                margin-top: 1.5em;
            }
            h2 { 
                border-bottom: 1px solid #ccc; 
                padding-bottom: 0.3em; 
                font-size: 1.5em;
                margin-top: 1.2em;
            }
            h3 { 
                font-size: 1.25em;
                margin-top: 1em;
            }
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
                border-left: 3px solid #0366d6;
                overflow-x: auto;
            }
            pre code { 
                background-color: transparent; 
                padding: 0; 
            }
            table { 
                border-collapse: collapse; 
                width: 100%; 
                margin: 1em 0;
            }
            th, td { 
                border: 1px solid #ddd; 
                padding: 8px 12px; 
                text-align: left; 
            }
            th { 
                background-color: #f4f4f4; 
                font-weight: 600;
            }
            blockquote { 
                border-left: 4px solid #ccc; 
                margin: 1em 0; 
                padding-left: 1em; 
                color: #666; 
                font-style: italic;
            }
            ul, ol { 
                padding-left: 2em; 
                margin: 0.5em 0;
            }
            li { 
                margin: 0.3em 0; 
            }
            hr { 
                border: none; 
                border-top: 2px solid #ddd; 
                margin: 2em 0;
            }
            a { 
                color: #0366d6; 
                text-decoration: none; 
            }
            a:hover { 
                text-decoration: underline; 
            }
            img { 
                max-width: 100%; 
                height: auto; 
                display: block; 
                margin: 1em auto; 
            }
        """
    
    # Wrap in a styled div (HTML fragment for show_widget)
    fragment = f"""<div style="font-family: 'Microsoft YaHei', 'SimSun', sans-serif; line-height: 1.6; color: #333; padding: 20px; max-width: 800px; margin: 0 auto;">
<style>
{css}
</style>
{html_content}
</div>"""
    
    return fragment

def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_preview.py <input.md> [style.css]")
        sys.exit(1)
    
    md_file = sys.argv[1]
    css_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(md_file):
        print(f"❌ Input file not found: {md_file}")
        sys.exit(1)
    
    print("🔄 Generating HTML preview...")
    html_fragment = generate_html_fragment(md_file, css_file)
    
    # Output to stdout (for capture by WorkBuddy)
    print(html_fragment)
    
    # Also save to temp file for reference
    output_file = md_file + '.preview.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Preview: {os.path.basename(md_file)}</title>
</head>
<body>
{html_fragment}
</body>
</html>""")
    
    print(f"\n✅ Preview HTML saved to: {output_file}", file=sys.stderr)
    print(f"   Use show_widget tool to display the preview in dialog.", file=sys.stderr)

if __name__ == '__main__':
    main()
