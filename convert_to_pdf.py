#!/usr/bin/env python3
"""Convert PROJECT_REPORT.md to PDF"""

import sys
import subprocess

# Install required packages
try:
    import markdown
except ImportError:
    print('Installing markdown...')
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'markdown', '-q'])
    import markdown

try:
    from weasyprint import HTML
except ImportError:
    print('Installing weasyprint...')
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'weasyprint', '-q'])
    from weasyprint import HTML

# Read markdown file
print('Reading PROJECT_REPORT.md...')
with open('PROJECT_REPORT.md', 'r', encoding='utf-8') as f:
    md_content = f.read()

# Convert markdown to HTML with styling
html_template = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Banking Customer Support AI Agent - Project Report</title>
    <style>
        @page {
            size: A4;
            margin: 2cm;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            font-size: 11pt;
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            font-size: 24pt;
            margin-top: 0;
        }
        h2 {
            color: #2980b9;
            margin-top: 30px;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 5px;
            font-size: 18pt;
            page-break-after: avoid;
        }
        h3 {
            color: #34495e;
            margin-top: 20px;
            font-size: 14pt;
            page-break-after: avoid;
        }
        h4 {
            color: #555;
            font-size: 12pt;
            page-break-after: avoid;
        }
        code {
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", monospace;
            font-size: 9pt;
        }
        pre {
            background-color: #f8f8f8;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            overflow-x: auto;
            page-break-inside: avoid;
        }
        pre code {
            background-color: transparent;
            padding: 0;
        }
        ul, ol {
            margin-left: 20px;
        }
        li {
            margin-bottom: 5px;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
            page-break-inside: avoid;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 10px;
            text-align: left;
            font-size: 10pt;
        }
        th {
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        blockquote {
            border-left: 4px solid #3498db;
            padding-left: 20px;
            margin-left: 0;
            color: #555;
            font-style: italic;
        }
        .page-break {
            page-break-after: always;
        }
        strong {
            color: #2c3e50;
        }
        a {
            color: #3498db;
            text-decoration: none;
        }
    </style>
</head>
<body>
{content}
</body>
</html>
"""

print('Converting markdown to HTML...')
html_body = markdown.markdown(
    md_content, 
    extensions=['tables', 'fenced_code', 'nl2br', 'sane_lists']
)

html_content = html_template.format(content=html_body)

# Save HTML temporarily
with open('PROJECT_REPORT.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Generating PDF...')
try:
    HTML('PROJECT_REPORT.html').write_pdf('PROJECT_REPORT.pdf')
    print('✓ PDF created successfully: PROJECT_REPORT.pdf')
    
    # Check file size
    import os
    size = os.path.getsize('PROJECT_REPORT.pdf')
    print(f'  File size: {size / 1024:.1f} KB')
    
except Exception as e:
    print(f'Error creating PDF: {e}')
    sys.exit(1)
