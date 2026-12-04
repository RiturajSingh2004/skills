import re
import html
import subprocess
import time
import os
import sys

import argparse
ap = argparse.ArgumentParser()
ap.add_argument('md_path', nargs='?', default=r'd:\skills\indo_gangetic_brahmaputra_plains_geography.md')
ap.add_argument('pdf_path', nargs='?', default=r'd:\skills\indo_gangetic_brahmaputra_plains_geography.pdf')
ap.add_argument('--title', default='Regional Geography Mastery — Graduate Dossier')
ap.add_argument('--header', default='GRADUATE REGIONAL GEOGRAPHY DOSSIER')
args = ap.parse_args()

md_path = args.md_path
html_path = os.path.splitext(os.path.abspath(pdf_path))[0] + '_tmp.html'
pdf_path = args.pdf_path
doc_title = args.title
hdr_text = args.header

with open(md_path, 'r', encoding='utf-8') as f:
    raw = f.read()

# Pre-Export PDF Sanitization Check
latex_hits = re.findall(r'\$[^$\n]+\$', raw)
currency_hits = re.findall(r'[₹¥€£]', raw)
print('Raw LaTeX delimiter count:', len(latex_hits))
print('Fragile currency glyph count:', len(currency_hits))
if latex_hits:
    print('WARNING LaTeX found:', latex_hits[:10])
if currency_hits:
    print('WARNING currency glyph found:', currency_hits[:10])

lines = raw.splitlines()

def inline_fmt(s):
    s = html.escape(s)
    # Protect inline code spans first so asterisks inside backticks are untouched
    code_spans = []
    def _save_code(m):
        code_spans.append(f'<code>{m.group(1)}</code>')
        return f'\x00CODE{len(code_spans)-1}\x00'
    s = re.sub(r'`([^`]+)`', _save_code, s)
    s = re.sub(r'\*\*\*([^\n]+?)\*\*\*', r'<strong><em>\1</em></strong>', s)
    s = re.sub(r'\*\*((?:[^*\n]|\*(?!\*))+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*\n]+?)\*(?!\*)', r'<em>\1</em>', s)
    for idx_c, span in enumerate(code_spans):
        s = s.replace(f'\x00CODE{idx_c}\x00', span)
    return s

# First parse into structural blocks, then group Map Plates cleanly outside two-column flow
blocks = []
i = 0
in_code = False
while i < len(lines):
    line = lines[i]
    if line.strip().startswith('```'):
        code_lines = []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith('```'):
            code_lines.append(html.escape(lines[i]))
            i += 1
        i += 1
        blocks.append(('code', '<pre class="diagram"><code>' + '\n'.join(code_lines) + '</code></pre>'))
        continue

    if not line.strip():
        i += 1
        continue
    if line.strip() == '---':
        blocks.append(('hr', '<hr class="sec-rule"/>'))
        i += 1
        continue
    if line.startswith('# '):
        blocks.append(('h1', f'<h1>{inline_fmt(line[2:])}</h1>'))
        i += 1
        continue
    if line.startswith('## '):
        txt = line[3:]
        blocks.append(('h2', f'<h2 class="part-banner">{inline_fmt(txt)}</h2>'))
        i += 1
        continue
    if line.startswith('### '):
        txt = line[4:]
        if txt.upper().startswith('PLATE '):
            blocks.append(('plate_title', txt))
        else:
            blocks.append(('h3', f'<h3 class="sec-head">{inline_fmt(txt)}</h3>'))
        i += 1
        continue
    if line.startswith('#### '):
        blocks.append(('h4', f'<h4 class="sub-head">{inline_fmt(line[5:])}</h4>'))
        i += 1
        continue

    if line.startswith('> '):
        bq = []
        while i < len(lines) and lines[i].startswith('>'):
            txt = lines[i][1:].lstrip()
            bq.append(inline_fmt(txt) if txt else '')
            i += 1
        raw_bq = '<br/>'.join(bq)
        blocks.append(('bq', raw_bq))
        continue

    if line.strip().startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|[-:| ]+\|\s*$', lines[i + 1]):
        headers = [c.strip() for c in line.strip().strip('|').split('|')]
        aligns = []
        for c in lines[i + 1].strip().strip('|').split('|'):
            c = c.strip()
            if c.startswith(':') and c.endswith(':'):
                aligns.append('center')
            elif c.endswith(':'):
                aligns.append('right')
            else:
                aligns.append('left')
        i += 2
        tbl = [
            '<div class="table-wrap"><table><thead><tr>'
            + ''.join(
                f'<th style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{inline_fmt(h)}</th>'
                for idx, h in enumerate(headers)
            )
            + '</tr></thead><tbody>'
        ]
        while i < len(lines) and lines[i].strip().startswith('|'):
            cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
            tbl.append(
                '<tr>'
                + ''.join(
                    f'<td style="text-align:{aligns[idx] if idx < len(aligns) else "left"}">{inline_fmt(c)}</td>'
                    for idx, c in enumerate(cells)
                )
                + '</tr>'
            )
            i += 1
        tbl.append('</tbody></table></div>')
        blocks.append(('table', '\n'.join(tbl)))
        continue

    if re.match(r'^(\* |- |\d+\. )', line):
        is_ol = bool(re.match(r'^\d+\. ', line))
        tag = 'ol' if is_ol else 'ul'
        lst = [f'<{tag}>']
        while i < len(lines) and (
            re.match(r'^(\* |- |\d+\. )', lines[i]) or re.match(r'^  +(\* |- |\d+\. )', lines[i])
        ):
            if re.match(r'^  +(\* |- |\d+\. )', lines[i]):
                sub_is_ol = bool(re.match(r'^  +\d+\. ', lines[i]))
                stag = 'ol' if sub_is_ol else 'ul'
                lst.append(f'<{stag}>')
                while i < len(lines) and re.match(r'^  +(\* |- |\d+\. )', lines[i]):
                    txt = re.sub(r'^  +(\* |- |\d+\. )', '', lines[i])
                    lst.append(f'<li>{inline_fmt(txt)}</li>')
                    i += 1
                lst.append(f'</{stag}>')
            else:
                txt = re.sub(r'^(\* |- |\d+\. )', '', lines[i])
                lst.append(f'<li>{inline_fmt(txt)}</li>')
                i += 1
        lst.append(f'</{tag}>')
        blocks.append(('list', '\n'.join(lst)))
        continue

    m_img = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)\s*$', line.strip())
    if m_img:
        blocks.append(('img', (m_img.group(1), m_img.group(2))))
        i += 1
        continue

    para = [line]
    i += 1
    while (
        i < len(lines)
        and lines[i].strip()
        and not lines[i].startswith(('#', '>', '|', '---', '```', '![', '* ', '- '))
        and not re.match(r'^\d+\. ', lines[i])
    ):
        para.append(lines[i])
        i += 1
    raw_p = ' '.join(para)
    if raw_p.strip().startswith('*Source:') and raw_p.strip().endswith('*'):
        blocks.append(('source', inline_fmt(raw_p.strip())))
    else:
        blocks.append(('p', f'<p>{inline_fmt(raw_p)}</p>'))

# Pass 2: Prevent orphan section headers immediately preceding a full-page Plate.
# Move consecutive plate(s) right before an immediately-preceding orphan <h3 class="sec-head">
# so every Section opens cleanly at the top of a two-column page WITH its text and tables!
reordered = []
p_idx = 0
while p_idx < len(blocks):
    if (
        blocks[p_idx][0] == 'h3'
        and p_idx + 1 < len(blocks)
        and (
            (blocks[p_idx + 1][0] == 'plate_title' and p_idx + 2 < len(blocks) and blocks[p_idx + 2][0] == 'img')
            or blocks[p_idx + 1][0] == 'img'
        )
    ):
        sec_hdr = blocks[p_idx]
        p_idx += 1
        while p_idx < len(blocks) and (
            (blocks[p_idx][0] == 'plate_title' and p_idx + 1 < len(blocks) and blocks[p_idx + 1][0] == 'img')
            or blocks[p_idx][0] == 'img'
        ):
            if blocks[p_idx][0] == 'plate_title':
                reordered.append(blocks[p_idx])
                p_idx += 1
            reordered.append(blocks[p_idx])  # img
            p_idx += 1
            if p_idx < len(blocks) and blocks[p_idx][0] == 'source':
                reordered.append(blocks[p_idx])
                p_idx += 1
            if p_idx < len(blocks) and blocks[p_idx][0] == 'bq':
                reordered.append(blocks[p_idx])
                p_idx += 1
        reordered.append(sec_hdr)
        continue
    # Drop trailing <hr> immediately before a full-page map plate to prevent phantom blank pages
    if (
        blocks[p_idx][0] == 'hr'
        and p_idx + 1 < len(blocks)
        and (
            blocks[p_idx + 1][0] in ('plate_title', 'img')
            or (
                blocks[p_idx + 1][0] == 'h3'
                and p_idx + 2 < len(blocks)
                and blocks[p_idx + 2][0] in ('plate_title', 'img')
            )
        )
    ):
        p_idx += 1
        continue
    reordered.append(blocks[p_idx])
    p_idx += 1
blocks = reordered

# Build HTML switching between .ncert-flow (two-column) and .map-plate (dedicated full page)
html_chunks = []
in_flow = False
plate_num = 0

def open_flow():
    global in_flow
    if not in_flow:
        html_chunks.append('<div class="ncert-flow">')
        in_flow = True

def close_flow():
    global in_flow
    if in_flow:
        html_chunks.append('</div>')
        in_flow = False

idx = 0
def _to_file_uri(p):
    from pathlib import Path
    if re.match(r'^[A-Za-z]:[/\\]', p) or p.startswith('/'):
        return Path(p.lstrip('/') if p.startswith('/') and re.match(r'^/[A-Za-z]:', p) else p).resolve().as_uri()
    base = os.path.dirname(os.path.abspath(md_path))
    cand = os.path.join(base, p)
    if not os.path.exists(cand):
        cand = os.path.join(r'd:\skills', p)
    return Path(cand).resolve().as_uri()

while idx < len(blocks):
    btype, bval = blocks[idx]

    # Case A: plate_title followed by img
    if btype == 'plate_title' and idx + 1 < len(blocks) and blocks[idx + 1][0] == 'img':
        close_flow()
        plate_num += 1
        alt, path = blocks[idx + 1][1]
        idx += 2
        src_html = ''
        note_html = ''
        if idx < len(blocks) and blocks[idx][0] == 'source':
            src_html = f'<div class="plate-source">{blocks[idx][1]}</div>'
            idx += 1
        if idx < len(blocks) and blocks[idx][0] == 'bq':
            note_html = f'<div class="plate-note">{blocks[idx][1]}</div>'
            idx += 1
        img_uri = _to_file_uri(path)
        html_chunks.append(f'''
<section class="map-plate">
  <div class="plate-header">{inline_fmt(bval)}</div>
  <div class="plate-img-wrap">
    <img src="{img_uri}" alt="{html.escape(alt)}"/>
  </div>
  {src_html}
  {note_html}
</section>''')
        continue

    # Case B: standalone img (without explicit plate_title)
    if btype == 'img':
        close_flow()
        plate_num += 1
        alt, path = bval
        idx += 1
        src_html = ''
        note_html = ''
        if idx < len(blocks) and blocks[idx][0] == 'source':
            src_html = f'<div class="plate-source">{blocks[idx][1]}</div>'
            idx += 1
        if idx < len(blocks) and blocks[idx][0] == 'bq':
            note_html = f'<div class="plate-note">{blocks[idx][1]}</div>'
            idx += 1
        img_uri = _to_file_uri(path)
        html_chunks.append(f'''
<section class="map-plate">
  <div class="plate-header">PLATE {plate_num}: {html.escape(alt)}</div>
  <div class="plate-img-wrap">
    <img src="{img_uri}" alt="{html.escape(alt)}"/>
  </div>
  {src_html}
  {note_html}
</section>''')
        continue

    open_flow()
    if btype == 'plate_title':
        html_chunks.append(f'<h4 class="sub-head">{inline_fmt(bval)}</h4>')
    elif btype == 'bq':
        html_chunks.append(f'<blockquote class="ncert-box">{bval}</blockquote>')
    elif btype == 'source':
        html_chunks.append(f'<p class="src-line">{bval}</p>')
    else:
        html_chunks.append(bval)
    idx += 1

close_flow()
body = '\n'.join(html_chunks)

doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(doc_title)}</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 12mm 14mm 12mm;
    @top-left {{
      content: "{hdr_text.replace('"', '')}";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.2pt;
      font-weight: 700;
      color: #1e3a8a;
      letter-spacing: 0.4px;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2px;
      margin-bottom: 4px;
    }}
    @top-right {{
      content: "GRADUATE REGIONAL GEOGRAPHY DOSSIER";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.2pt;
      font-style: italic;
      color: #475569;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2px;
      margin-bottom: 4px;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748b;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
  }}
  @page plate {{
    size: A4 portrait;
    margin: 10mm 11mm 11mm 11mm;
    @top-left {{
      content: "CARTOGRAPHIC ATLAS PLATE — BOUNDARY VERIFIED";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7pt;
      font-weight: 700;
      color: #1e3a8a;
    }}
    @top-right {{
      content: "{hdr_text.replace('"', '')}";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7pt;
      color: #475569;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748b;
    }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Georgia", "Cambria", "Times New Roman", serif;
    color: #1e293b;
    font-size: 9.2pt;
    line-height: 1.40;
    margin: 0;
  }}

  /* NCERT Two-Column Textbook Flow */
  .ncert-flow {{
    column-count: 2;
    column-gap: 7mm;
    column-rule: 0.4pt solid #cbd5e1;
    text-align: justify;
    hyphens: auto;
  }}

  h1 {{
    column-span: all;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 17.5pt;
    line-height: 1.18;
    color: #0f172a;
    background: linear-gradient(90deg, #eff6ff 0%, #f8fafc 100%);
    border-top: 3px solid #1d4ed8;
    border-bottom: 2px solid #1d4ed8;
    padding: 9px 12px;
    margin: 0 0 8px 0;
    text-align: left;
  }}

  h2.part-banner {{
    column-span: all;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 12pt;
    font-weight: 700;
    letter-spacing: 0.3px;
    text-transform: uppercase;
    color: #ffffff;
    background: #1e3a8a;
    border-left: 6px solid #f59e0b;
    padding: 5px 10px;
    margin: 12px 0 7px 0;
    break-after: avoid;
    text-align: left;
  }}

  h3.sec-head {{
    column-span: all;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10.6pt;
    font-weight: 700;
    color: #0f172a;
    background: #f1f5f9;
    border-left: 4.5px solid #2563eb;
    border-bottom: 1px solid #cbd5e1;
    padding: 4px 8px;
    margin: 10px 0 5px 0;
    break-after: avoid;
    text-align: left;
  }}

  h4.sub-head {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 9.4pt;
    font-weight: 700;
    color: #1e3a8a;
    margin: 7px 0 3px 0;
    break-after: avoid;
    text-align: left;
  }}

  p {{ margin: 0 0 4.5px 0; }}
  ul, ol {{ margin: 2px 0 6px 0; padding-left: 15px; }}
  li {{ margin: 2.5px 0; }}
  li strong {{ color: #0f172a; }}

  blockquote.ncert-box {{
    background: #f0f7ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #2563eb;
    border-radius: 0 5px 5px 0;
    padding: 6px 8px;
    margin: 5px 0 7px 0;
    font-size: 8.6pt;
    line-height: 1.35;
    color: #1e293b;
    break-inside: avoid;
    text-align: justify;
  }}
  /* Lead-in framing box spans both columns cleanly */
  h1 + blockquote.ncert-box {{
    column-span: all;
    background: #fffbeb;
    border-color: #fde68a;
    border-left-color: #d97706;
    font-size: 8.8pt;
  }}

  code {{
    background: #f1f5f9;
    padding: 0.5px 3px;
    border-radius: 2.5px;
    font-family: "Consolas", monospace;
    font-size: 8.2pt;
    color: #0f172a;
  }}
  h2.part-banner code, .plate-header code, th code {{
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
  }}

  pre.diagram {{
    column-span: all;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0284c7;
    border-radius: 4px;
    padding: 7px 10px;
    margin: 6px 0 8px 0;
    font-size: 7.9pt;
    line-height: 1.28;
    white-space: pre-wrap;
    break-inside: avoid;
    text-align: left;
  }}
  pre.diagram code {{ background: transparent; padding: 0; }}

  .table-wrap {{
    column-span: all;
    margin: 5px 0 9px 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 7.8pt;
    line-height: 1.28;
    text-align: left;
  }}
  thead {{ display: table-header-group; }}
  tr {{ break-inside: avoid; }}
  th, td {{
    border: 0.7pt solid #cbd5e1;
    padding: 3.5px 5px;
    vertical-align: top;
  }}
  th {{
    background: #1e3a8a;
    color: #ffffff;
    font-weight: 700;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}

  hr.sec-rule {{
    column-span: all;
    border: none;
    border-top: 0.8pt solid #e2e8f0;
    margin: 7px 0;
  }}

  /* Dedicated Full-Page Cartographic Plates */
  section.map-plate {{
    page: plate;
    break-inside: avoid;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    height: 252mm;
    max-height: 252mm;
    overflow: hidden;
    width: 100%;
    padding: 1mm 0;
  }}
  section.map-plate + section.map-plate {{
    break-before: page;
  }}
  .plate-header {{
    width: 100%;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10.2pt;
    font-weight: 700;
    color: #ffffff;
    background: #0f172a;
    border-left: 5px solid #2563eb;
    padding: 4px 10px;
    text-align: left;
  }}
  .plate-img-wrap {{
    flex: 1 1 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 0;
    margin: 2.5mm 0 2mm 0;
  }}
  .plate-img-wrap img {{
    max-width: 100%;
    max-height: 188mm;
    width: auto;
    height: auto;
    object-fit: contain;
    border: 0.8pt solid #94a3b8;
    border-radius: 3px;
  }}
  .plate-source {{
    width: 100%;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 8pt;
    color: #475569;
    text-align: center;
    margin-bottom: 2mm;
  }}
  .plate-note {{
    width: 100%;
    font-family: "Georgia", serif;
    font-size: 8.5pt;
    line-height: 1.35;
    color: #1e293b;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #1d4ed8;
    border-radius: 0 4px 4px 0;
    padding: 6px 9px;
    text-align: justify;
  }}
</style>
</head>
<body>
{body}
</body>
</html>'''

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(doc)
print('HTML written:', len(doc), 'Plates:', plate_num)

edge = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
uri = 'file:///' + html_path.replace('\\', '/').replace(' ', '%20')
subprocess.run([edge, '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf_path}', uri], check=True)
time.sleep(1)
print('PDF size:', os.path.getsize(pdf_path))
