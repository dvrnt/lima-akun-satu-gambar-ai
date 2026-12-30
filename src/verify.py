"""Verify the local snapshot, print files and the actual standalone reader offline."""
import base64
import hashlib
import json
import re
import sys
from datetime import datetime
from xml.etree import ElementTree as ET

from PIL import Image
from playwright.sync_api import sync_playwright

from build import ROOT, build, read

DATA = json.loads(read('data/comparison.json'))
WIDTHS = (320, 352, 360, 390, 480, 481, 540, 600, 601, 768, 800, 801, 1024, 1025, 1280, 1440, 1920)


def check_data():
    assert build() == read('index.html'), 'Rebuild the standalone file with src/build.py'
    assert [(r['handle'], r['posts'], r['matched']) for r in DATA['accounts']] == [
        ('mumaistiyah', 600, 589), ('diancahya583', 730, 722), ('fadzillacandrasari', 570, 565),
        ('jalanbersama889', 318, 313), ('kadepanadia', 74, 73)]
    assert all(a['joined'] == '2026-04' for a in DATA['accounts'])
    assert [(p['pairs'], p['events']) for p in DATA['pairs'] if p['a'] == 0] == [
        (21484, 3), (13445, 0), (5751, 10), (58, 3)]
    assert (DATA['photo']['model'], DATA['photo']['hive']) == ('gemini3', 0.999)
    assert DATA['photo']['sha256'] != DATA['photo']['previousHash']
    common = DATA['common']
    assert len({r['text'] for r in common}) == len(common) == 32
    assert len({p['code'] for r in common for p in r['items']}) == 160
    for event in common:
        times = [datetime.strptime(p['time'], '%H:%M:%S') for p in event['items']]
        assert times == sorted(times)
        assert sorted(p['account'] for p in event['items']) == list(range(5))
        assert [p['delay'] for p in event['items']] == [(t-times[0]).seconds for t in times]
    assert [r['items'][-1]['delay'] for r in common if r['items'][-1]['delay'] > 300] == [332]
    if '--archive' in sys.argv:
        from extract import snapshot
        data, jpg = snapshot()
        assert data == DATA and jpg == (ROOT / 'data/profil.jpg').read_bytes()
        print('Reproduced from the neighboring workbooks, JPEGs, network and Threads histories.')


def check_print():
    svg = ET.parse(ROOT / 'infografik.svg').getroot()
    assert svg.get('viewBox') == '0 0 1080 1350'
    labels = [t.text for t in svg.findall('.//{*}text')]
    for a in DATA['accounts']:
        assert '@' + a['handle'] in labels and f"{a['matched']} / {a['posts']}" in labels
    for word in ('April 2026', '98,7%', 'Gemini 3', 'Satu Gambar AI, Lima Akun', 'Hive AI 0,999', '34 detik'):
        assert word in ' '.join(labels), word
    image = svg.find('.//{*}image').get('{http://www.w3.org/1999/xlink}href')
    assert hashlib.sha256(base64.b64decode(image.split(',')[1])).hexdigest() == DATA['photo']['sha256']
    with Image.open(ROOT / 'infografik.png') as png:
        assert png.size == (2160, 2700)
        png.verify()
    pdf = (ROOT / 'infografik.pdf').read_bytes()
    assert pdf.startswith(b'%PDF') and len(re.findall(rb'/Type\s*/Page\b', pdf)) == 1


def check_kit():
    tokens = dict(re.findall(r'--([\w-]+):\s*([^;]+);', read('design/tokens.css')))
    css = read('design/kit.css')
    assert not re.search(r'#[A-Fa-f0-9]{3,8}\b|\b(?:rgb|hsl)a?\(', css)
    assert set(re.findall(r'var\(--([\w-]+)', css)) <= tokens.keys()
    assert set('ink white track accent secondary title body bold reading l s corner soft shadow raised near above duration ease touch icon icon-weight'.split()) <= tokens.keys()

    def luminance(token):
        values = [int(tokens[token][n:n+2], 16) / 255 for n in (1, 3, 5)]
        linear = [c / 12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in values]
        return sum(c*k for c, k in zip(linear, (.2126, .7152, .0722)))

    for fg, bg, floor in [('ink', 'track', 4.5), ('muted', 'track', 4.5), ('accent', 'white', 4.5),
                          ('action', 'pale', 4.5), ('focus', 'white', 3), ('edge', 'white', 3),
                          ('edge', 'track', 3), ('accent', 'track', 3)]:
        ratio = (luminance(bg)+.05) / (luminance(fg)+.05)
        assert ratio >= floor, (fg, bg, ratio)


GEOMETRY = '''() => {
  const select = q => Array.from(document.querySelectorAll(q));
  const box = el => el.getBoundingClientRect();
  const errors = [];
  if (document.documentElement.scrollWidth > innerWidth) errors.push('overflow');
  if (getComputedStyle(document.querySelector('h1')).fontVariantNumeric.includes('tabular')) errors.push('heading spacing');
  const sheet = box(document.querySelector('main'));
  const phone = innerWidth <= 600;
  const expected = Math.min(800, innerWidth) - (phone ? 36 : 96);
  if (Math.abs(sheet.width - expected) > .25 || Math.abs(sheet.left + sheet.right - innerWidth) > 1) errors.push('sheet width');
  if (getComputedStyle(document.querySelector('h1')).fontSize !== (phone ? '29px' : '39px')) errors.push('title size');
  const order = select('#roster .matched').map(e => Number(e.firstChild.nodeValue));
  if (!order.every((count,i) => !i || count <= order[i-1])) errors.push('not sorted');
  for (const [i,el] of select('#roster .bar').entries()) {
    const expectedFill = box(el).width * order[i] / 730;
    if (box(el).height !== 30 || Math.abs(box(el.firstElementChild).width - expectedFill) > .25) errors.push('bar geometry');
  }
  const bars = select('#roster .bar').map(e => box(e).width);
  if (Math.max(...bars)-Math.min(...bars) > .25) errors.push('unequal posting scales: ' + bars);
  const lines = select('#times .line').map(e => box(e).x);
  if (Math.max(...lines)-Math.min(...lines) > .25) errors.push('unaligned time axis');
  for (const el of select('button, select, summary, a')) {
    const r = box(el);
    if (r.width && (r.left < 0 || r.right > innerWidth+.25 || r.width < 43.9 || r.height < 43.9)) errors.push(el.outerHTML.slice(0,65));
  }
  for (const el of select('.person .handle, .time-row .handle, #roster .joined, .matched, #pairs .handle')) {
    const b = box(el);
    if (b.right > innerWidth || b.left < 0 || el.scrollWidth > el.clientWidth+1) errors.push(el.innerText);
  }
  for (const el of select('#roster li, #roster .person, #roster .details, .time-row')) {
    const rects = Array.from(el.children, box);
    for (const [i, r] of rects.entries()) for (const s of rects.slice(i+1)) {
      if (Math.min(r.right,s.right) - Math.max(r.left,s.left) > .25 && Math.min(r.bottom,s.bottom) - Math.max(r.top,s.top) > .25) errors.push('row overlap');
    }
  }
  return errors;
}'''


def check_examples(page):
    assert page.locator('#example option').count() == 32
    for i, event in enumerate(DATA['common']):
        page.select_option('#example', str(i))
        assert page.text_content('#quote') == event['text']
        assert str(event['items'][-1]['delay']) in page.inner_text('#when strong')
        links = page.locator('#times a').evaluate_all('els => els.map(e=>[e.innerText, e.href])')
        assert links == [[p['time'], 'https://www.threads.com/@' + DATA['accounts'][p['account']]['handle'] + '/post/' + p['code']]
                         for p in event['items']]
        assert page.is_disabled('#prev') == (i == 0)
        assert page.is_disabled('#next') == (i == 31)
    page.click('#prev')
    assert page.input_value('#example') == '30'
    page.click('#next')
    assert page.input_value('#example') == '31'


def check_pairs(page):
    for i in range(5):
        page.select_option('#reference', str(i))
        actual = page.locator('#pairs tr').evaluate_all('''rows => rows.map(tr=>[
            tr.querySelector('th').innerText, ...Array.from(tr.querySelectorAll('.numeric'), e=>Number(e.innerText.replace(/[,.]/g,'')))])''')
        expected = []
        for p in DATA['pairs']:
            if i in (p['a'], p['b']):
                other = DATA['accounts'][p['a'] + p['b'] - i]
                expected.append(['@' + other['handle'], other['posts'], p['texts'], p['pairs'], p['events']])
        assert actual == expected and len(actual) == 4, (actual, expected)


def check_browser():
    failures, requests = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # The reader and its print edition use the same fixed light palette.
        page = browser.new_page(offline=True, color_scheme='light')
        page.on('pageerror', lambda err: failures.append(str(err)))
        page.on('request', lambda r: requests.append(r.url) if r.url.startswith('http') else None)
        page.goto((ROOT / 'index.html').as_uri())
        page.evaluate('document.fonts.ready')
        assert page.locator('main img').count() == 1 and not page.locator('#roster img').count()
        assert page.inner_text('h1') == 'Satu Gambar AI, Lima Akun'
        assert page.input_value('#reference') == '0' and page.input_value('#example') == '16'
        assert page.evaluate('Array.from(document.images).every(im=>im.naturalWidth===640 && im.src===document.querySelector("#original").src)')
        for language, score, share in [('id', '0,999', '98,7%'), ('en', '0.999', '98.7%')]:
            page.wait_for_selector(f'html[lang={language}]')
            assert score in page.inner_text('#attribution') and 'Gemini 3' in page.inner_text('.evidence')
            assert share in page.inner_text('#summary')
            assert page.locator('#roster li').count() == 5
            assert all('April 2026' in s for s in page.locator('.joined').all_inner_texts())
            roster = sorted(DATA['accounts'], key=lambda a: -a['matched'])
            assert page.locator('#roster .handle').all_inner_texts() == ['@' + r['handle'] for r in roster]
            counts = page.locator('#roster li').evaluate_all('''els => els.map(e=>[
                e.querySelector('.matched').firstChild.nodeValue, e.querySelector('.total .numeric').innerText])''')
            assert counts == [[str(r['matched']), str(r['posts'])] for r in roster]
            page.click('summary')
            assert page.inner_text('footer') == 'Sumber: Threads, Tim Investigasi Kompas, Diolah (DIV/SPW).'
            assert page.locator('.methods h3').count() == 1 and page.locator('.methods p').count() == 2
            for w in WIDTHS:
                page.set_viewport_size({'width': w, 'height': 824})
                errors = page.evaluate(GEOMETRY)
                if errors:
                    failures.append((language, w, errors))
                if w in (320, 390, 768, 1280):
                    page.click('#inspect')
                    assert page.is_visible('dialog')
                    notes = page.inner_text('#photo .notes').lower()
                    for term in (('rambut', 'buram', 'dilaporkan') if language == 'id' else ('hair', 'blurred', 'reportedly')):
                        assert term in notes
                    assert 'synthid' in notes and not re.search('sha-256|terverifikasi|verified', notes)
                    assert page.locator('#photo .notes h3').count() == 3
                    assert page.eval_on_selector('dialog', 'e=>e.scrollWidth===e.clientWidth')
                    if w == 320:
                        page.click('dialog button')
                    else:
                        page.keyboard.press('Escape')
                    assert page.evaluate('document.activeElement.id') == 'inspect'
            page.click('summary')
            page.set_viewport_size({'width': 1280 if language == 'id' else 390, 'height': 860})
            check_examples(page)
            check_pairs(page)
            page.click('#language')
            page.wait_for_selector('html[lang=en]' if language == 'id' else 'html[lang=id]')
            assert page.input_value('#reference') == '4' and page.input_value('#example') == '31'
        page.emulate_media(forced_colors='active', reduced_motion='reduce')
        page.focus('#inspect')
        page.keyboard.press('Enter')
        assert page.is_visible('dialog')
        page.keyboard.press('Escape')
        browser.close()
    assert not requests, requests
    assert not failures, failures[:6]
    print(f'Offline Chromium: {len(WIDTHS)} widths, two languages, 32 texts, 160 links, five references, photo dialog, no remote requests.')


if __name__ == '__main__':
    check_data()
    check_kit()
    check_print()
    check_browser()
    print('Snapshot, standalone page, SVG, PNG and PDF verified.')
