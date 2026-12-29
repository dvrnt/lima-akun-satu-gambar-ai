"""Make the five-handle snapshot from the adjacent, read-only editorial archive."""
import csv
import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations, product
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT.parent
HANDLES = ('mumaistiyah', 'diancahya583', 'fadzillacandrasari', 'jalanbersama889', 'kadepanadia')
OUTPUT = ROOT / 'data'
DAY = 86_400


def rows(book, sheet, column, images=False):
    wb = load_workbook(ARCHIVE / book, read_only=True, data_only=True)
    found = {}
    for number, row in enumerate(wb[sheet].values, 1):
        if len(row) <= column:
            continue
        name = str(row[column]).removesuffix('.jpg') if images else row[column]
        if name in HANDLES:
            assert name not in found, (sheet, name)
            found[name] = (number, row)
    wb.close()
    assert set(found) == set(HANDLES), sheet
    return found


def portrait():
    files = [ARCHIVE / 'threads_images_1026' / f'{name}.jpg' for name in HANDLES]
    photo = files[0].read_bytes()
    assert all(f.read_bytes() == photo for f in files)
    with Image.open(files[0]) as image:
        assert image.format == 'JPEG' and image.size == (640, 640)
        image.verify()
    digest = hashlib.sha256(photo).hexdigest()
    # The older image inventory is NOT a receipt for the file the detector saw.
    previous = rows('Penelusuran_Sumber_Foto_Profil.xlsx', 'Metadata Berkas', 3, images=True)
    old_hashes = {row[7] for _, row in previous.values()}
    assert len(old_hashes) == 1 and digest not in old_hashes
    assert previous[HANDLES[0]][1][1] == 'F048'
    analysis = rows('20261226 - Account Analysis.xlsx', 'Threads_Target', 1)
    labels = {row[5:8] for _, row in analysis.values()}
    assert labels == {('DETECTED', 'gemini3', 0.999)}
    flag, model, score = labels.pop()
    info = dict(sha256=digest, bytes=len(photo), previousHash=old_hashes.pop(),
                flag=flag, model=model, hive=score, rows=[analysis[h][0] for h in HANDLES])
    return info, photo


def histories():
    joined = rows('threads_joined_dates_2026.xlsx', 'joined_dates', 2)
    accounts, pool, ids, dates = [], defaultdict(lambda: defaultdict(list)), set(), []
    for i, handle in enumerate(HANDLES):
        src = ARCHIVE / 'profil_threads_json' / f'{handle}.json'
        history = json.loads(src.read_text(encoding='utf-8-sig'))
        profile = history['profile']
        assert profile['username'] == handle
        assert profile['account_created_at'] == joined[handle][1][4] == 'April 2026'
        accounts.append(dict(handle=handle, joined='2026-04', posts=len(history['posts'])))
        for p in history['posts']:
            stamp = datetime.fromisoformat(p['timestamp_local_wib'])
            assert stamp.utcoffset() == timedelta(hours=7) and stamp.timestamp() == p['timestamp_unix']
            assert p['post_id'] not in ids
            ids.add(p['post_id'])
            dates.append(stamp.date().isoformat())
            # Test full captions verbatim, including hashtag order and punctuation.
            # Removing tags is ONLY the minimum-length screen, not the match key.
            text = p['content']
            if len(re.sub(r'#\S+', '', text).strip()) >= 40:
                pool[text][i].append(p)
    return accounts, pool, [min(dates), max(dates)]


def network():
    """The separate one-second, multi-account event measure needs the larger archive."""
    source = (ARCHIVE / 'viz_network/index.html').read_text(encoding='utf-8')
    data = json.loads(source.split('<script type="application/json" id="data">', 1)[1].split('</script>', 1)[0])
    index = {a['account']: k for k, a in enumerate(data['accounts']) if a['platform'] == 'Threads'}
    counts = {(a, b): n for a, b, n, *_ in data['pairs']}
    results = {}
    for i, j in combinations(range(len(HANDLES)), 2):
        a, b = sorted([index[HANDLES[i]], index[HANDLES[j]]])
        events = sum(a in e['people'] and b in e['people'] for e in data['events'])
        results[i, j] = counts[a, b], events
    with (ARCHIVE / 'viz_network/mumaistiyah_similarity.csv').open(encoding='utf-8-sig', newline='') as f:
        table = {r['Handle']: r for r in csv.DictReader(f) if r['Platform'] == 'Threads'}
    for j, name in enumerate(HANDLES[1:], 1):
        row = table[name]
        assert results[0, j] == (int(row['Identical text post pairs within 48h']),
                                 int(row['Shared synchronous events']))
    return results


def example(text, group):
    # In this snapshot, each of the 32 common texts occurs once per account.
    assert all(len(posts) == 1 for posts in group.values())
    items = []
    for i, (post,) in group.items():
        code = post['code']
        assert re.fullmatch(r'[\w-]+', code, re.ASCII)
        assert post['url'] == f'https://www.threads.com/@{HANDLES[i]}/post/{code}'
        stamp = datetime.fromisoformat(post['timestamp_local_wib'])
        items.append(dict(account=i, time=stamp.strftime('%H:%M:%S'), code=code))
    assert len({ps[0]['date_upload'] for ps in group.values()}) == 1
    items.sort(key=lambda x: x['time'])
    base = datetime.strptime(items[0]['time'], '%H:%M:%S')
    for item in items:
        item['delay'] = (datetime.strptime(item['time'], '%H:%M:%S') - base).seconds
    return dict(date=stamp.date().isoformat(), text=text, items=items)


def snapshot():
    photo, image = portrait()
    accounts, pool, extent = histories()
    totals = network()
    matched = [set() for _ in accounts]
    pairs = {(a, b): dict(a=a, b=b, pairs=0, texts=0, events=n) for (a, b), (_, n) in totals.items()}
    common = []
    for text, by_author in pool.items():
        if len(by_author) == len(accounts):
            common.append(example(text, by_author))
        for i, j in combinations(sorted(by_author), 2):
            count = 0
            for left, right in product(by_author[i], by_author[j]):
                if abs(left['timestamp_unix'] - right['timestamp_unix']) <= 2 * DAY:
                    matched[i].add(left['post_id'])
                    matched[j].add(right['post_id'])
                    count += 1
            pairs[i, j]['pairs'] += count
            pairs[i, j]['texts'] += int(count > 0)
    for key, row in pairs.items():
        assert row['pairs'] == totals[key][0], (key, row, totals[key])
    for account, ids in zip(accounts, matched):
        account['matched'] = len(ids)
    common.sort(key=lambda e: (e['date'], e['items'][0]['time']))
    assert len(common) == 32 and sum(e['items'][-1]['delay'] <= 300 for e in common) == 31
    return dict(accounts=accounts, extent=extent, photo=photo, pairs=list(pairs.values()), common=common), image


if __name__ == '__main__':
    data, jpg = snapshot()
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / 'comparison.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n',
                                            encoding='utf-8', newline='\n')
    (OUTPUT / 'profil.jpg').write_bytes(jpg)
    print(data['accounts'], data['extent'])
    print(f"{len(data['common'])} shared texts, {len(data['pairs'])} comparisons, 1 unique JPEG.")
