"""Build a single local HTML file. This step only needs Python and the snapshot."""
import base64
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def fonts():
    for family, slug, weights in [('Lora', 'lora', [700]), ('PT Sans', 'pt-sans', [400, 700])]:
        license_text = read(f'design/fonts/{slug}-LICENSE.txt')
        yield f'/* {license_text} */'
        for weight in weights:
            src = ROOT / f'design/fonts/{slug}-{weight}.woff2'
            data = base64.b64encode(src.read_bytes()).decode('ascii')
            yield (f"@font-face{{font-family:'{family}';font-weight:{weight};"
                   f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")


def build():
    data = json.loads(read('data/comparison.json'))
    jpg = (ROOT / 'data/profil.jpg').read_bytes()
    assert hashlib.sha256(jpg).hexdigest() == data['photo']['sha256']
    assert data['photo']['model'] == 'gemini3' and data['photo']['flag'] == 'DETECTED'
    assert len(data['accounts']) == 5 and len(data['common']) == 32 and len(data['pairs']) == 10
    styles = '\n'.join([*fonts(), read('design/tokens.css'), read('design/kit.css')])
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    template = read('src/story.html')
    for name, content in [('STYLE', styles), ('JPEG', base64.b64encode(jpg).decode('ascii')),
                          ('DATA', payload), ('SCRIPT', read('src/story.js'))]:
        slot = f'<!--{name}-->'
        assert template.count(slot) == 1
        template = template.replace(slot, content)
    return template


if __name__ == '__main__':
    target = ROOT / 'index.html'
    target.write_text(build(), encoding='utf-8', newline='\n')
    print(f'{target.name}: {target.stat().st_size:,} bytes')
