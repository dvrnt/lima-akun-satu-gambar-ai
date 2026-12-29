"""Build the standalone print graphic offline with python src/poster.py."""
import base64
import hashlib
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'data/comparison.json').read_text('utf8'))
accounts, common, photo = (data[k] for k in ('accounts', 'common', 'photo'))
jpeg = (ROOT / 'data/profil.jpg').read_bytes()
assert hashlib.sha256(jpeg).hexdigest() == photo['sha256']
assert len(accounts) == 5 and all(a['joined'] == '2026-04' for a in accounts)
assert data['extent'] == ['2026-04-22', '2026-09-04'] and photo['model'] == 'gemini3'
style = (ROOT / 'design/tokens.css').read_text('utf8')
t = dict(re.findall(r'--([\w-]+):\s*([^;]+);', style))
matched = sum(a['matched'] for a in accounts)
total = sum(a['posts'] for a in accounts)
fast = sum(max(i['delay'] for i in c['items']) <= 300 for c in common)
event = next(c['items'] for c in common if c['date'] == '2026-08-01')
assert [i['delay'] for i in event] == [0, 4, 27, 34, 34]

svg = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="1350" viewBox="0 0 1080 1350" lang="id">']
add = svg.append


def text(x, y, value, size=24, color='ink', weight=400, anchor='start', display=False):
    face = t['print-display' if display else 'print-sans']
    add(f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{t[color]}">{escape(value)}</text>')


def rect(x, y, w, h, color):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t[color]}"/>')


def dot(x, y, r, color='teal'):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t[color]}"/>')


rect(0, 0, 1080, 1350, 'paper')
text(54, 57, 'Threads   /   Analisis akun', 22, 'teal', 700)
text(1026, 57, 'Untuk telaah redaksi', 22, 'muted', 700, 'end')
rect(54, 78, 972, 3, 'ink')
text(51, 167, 'Lima akun, satu foto profil', 69, weight=700, display=True)
text(54, 221, 'Kelima akun bergabung pada April 2026. Berkas foto profilnya identik.', 28)
text(54, 260, 'Catatan menyebut Gemini 3, tetapi asal foto belum terverifikasi.', 28)

add('<g id="akun">')
text(396, 326, 'Akun', 21, 'muted', 700)
text(1026, 326, 'Unggahan cocok / total', 21, 'muted', 700, 'end')
scale = 240 / max(a['posts'] for a in accounts)
for row, a in enumerate(sorted(accounts, key=lambda a: -a['posts'])):
    y = 378 + row * 66
    add(f'<path d="M188 510 C322 510 302 {y} 374 {y}" fill="none" stroke="{t["thread"]}" stroke-width="2.5"/>')
    dot(374, y, 6)
    text(396, y+8, '@'+a['handle'], 23, weight=600)
    rect(660, y-10, round(a['posts']*scale, 2), 20, 'rule')
    rect(660, y-10, round(a['matched']*scale, 2), 20, 'teal')
    text(1026, y+8, f'{a["matched"]} / {a["posts"]}', 23, weight=700, anchor='end')
add('<defs><clipPath id="crop"><circle cx="188" cy="510" r="125"/></clipPath></defs>')
dot(188, 510, 134)
dot(188, 510, 131, 'paper')
add(f'<image x="63" y="385" width="250" height="250" clip-path="url(#crop)" xlink:href="data:image/jpeg;base64,{base64.b64encode(jpeg).decode()}"/>')
add('</g>')

rect(0, 698, 1080, 192, 'tint')
text(52, 807, f'{matched/total:.1%}'.replace('.', ','), 82, 'teal', 700, display=True)
text(354, 750, f'{matched:,} dari {total:,} unggahan memuat teks yang sama'.replace(',', '.'), 26, weight=700)
text(354, 786, 'persis dengan unggahan akun lain dalam kelompok', 26)
text(354, 822, 'ini dengan selisih waktu paling lama 48 jam.', 26)
text(354, 862, 'Syarat: sedikitnya 40 karakter di luar tagar.', 22, 'muted')

text(54, 953, f'{len(common)} teks dipakai kelima akun', 40, weight=700, display=True)
text(54, 998, f'Untuk {fast} teks, selisih unggahan pertama dan terakhir tak lebih dari lima menit.', 25)
text(54, 1045, '1 Agustus 2026    /    Satu teks, lima unggahan dalam 34 detik (WIB)', 22, 'teal', 700)
rect(65, 1122, 950, 3, 'thread')
for n, item in enumerate(event):
    x = round(65 + item['delay'] * 950 / 34)
    anchor = 'start' if n < 2 else 'end'
    if n not in (2, 4):
        dot(x, 1123, 8)
    label = item['time'] + '   @' + accounts[item['account']]['handle']
    if n == 2:
        add(f'<path d="M{x} 1123 l-95 29" stroke="{t["thread"]}" stroke-width="2"/>')
        dot(x, 1123, 8)
        x -= 105
    else:
        rect(x-1, 1107 if n in (0, 3) else 1123, 2, 16 if n in (0, 3) else 22, 'teal')
    text(x, 1100 if n in (0, 3) else 1165, label, 21, weight=600, anchor=anchor)

rect(54, 1197, 972, 2, 'ink')
text(54, 1236, 'Kesamaan foto dan teks tidak membuktikan kelima akun dikendalikan pihak yang sama.', 22, weight=700)
score = str(photo['hive']).replace('.', ',')
text(54, 1271, f'Account Analysis mencatat model “{photo["model"]}” dan skor Hive AI {score} untuk foto profil.', 21, 'muted')
text(54, 1302, 'Sumber: arsip Threads, 22 April hingga 4 September 2026, dan Account Analysis, 26 Desember 2026.', 20, 'muted')
add('</svg>')

output = ROOT / 'infografik.svg'
output.write_text('\n'.join(svg)+'\n', encoding='utf8', newline='\n')
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2, offline=True)
    page.goto(output.as_uri())
    boxes = page.locator('text').evaluate_all('els => els.map(e => [e.textContent, e.getBoundingClientRect().toJSON()])')
    for n, (value, b) in enumerate(boxes):
        assert 45 <= b['left'] < b['right'] <= 1035 and 0 < b['top'] < b['bottom'] < 1350, (value, b)
        for other, c in boxes[:n]:
            assert (b['left'] >= c['right'] or b['right'] <= c['left'] or
                    b['top'] >= c['bottom'] or b['bottom'] <= c['top']), (value, other)
    png = page.screenshot(path=output.with_suffix('.png'))
    pdf = page.pdf(path=output.with_suffix('.pdf'), width='1080px', height='1350px', print_background=True)
    browser.close()
    assert len(re.findall(rb'/Type\s*/Page\b', pdf)) == 1
    assert [int.from_bytes(png[i:i+4], 'big') for i in (16, 20)] == [2160, 2700]
    print(matched, total, len(common), fast, len(boxes))
