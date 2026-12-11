from pathlib import Path
from datetime import date, timedelta
import json, re
from PIL import Image

root=Path(__file__).resolve().parent
posts=json.loads((root/'posts.json').read_text(encoding='utf-8'))
pins=json.loads((root/'pins.json').read_text(encoding='utf-8'))
expected=[]
d=date(2026,12,21)
while d<=date(2027,1,31):
    if d.weekday()<5:expected.append(d.isoformat())
    d+=timedelta(days=1)
assert [p['date'] for p in posts]==expected
assert len(posts)==30 and len(pins)==18
assert len({p['slug'] for p in posts})==30
assert len({p['text'] for p in posts})==30
assert sum(p['image'] for p in posts)==19
for p in posts:
    assert not re.search('Reels|Инстаграм|потыкать|[\u2013\u2014]',p['text']+' '+p['title'],re.I),p['slug']
    if p['image']:
        path=root/'posts'/(p['slug']+('.png' if p['slug']=='novyy-god' else '.jpg'))
        with Image.open(path) as im:
            assert im.size==((1536,1024) if p['slug']=='novyy-god' else (1200,1000)),path
            im.verify()
for p in pins:
    with Image.open(root/p['image']) as im:
        assert im.size==(1000,1500)
        im.verify()
    assert 'https://t.me/luminoso89' in p['description']
page=(root/'preview.html').read_text(encoding='utf-8')
assert page.count('<article data-week=')==30
for asset in re.findall(r'(?:src|href)="((?:posts|pins)/[^"]+)"',page):
    assert (root/asset).is_file(),asset
for filename in ['texts.md','pinterest.md','audit.md','README.md','image-prompt.md']:
    assert (root/filename).stat().st_size>100
print('OK: 30 weekday posts; 19 post images; 18 vertical pins; no missing preview assets; dates 21.12.2026-29.01.2027; 30-31 January empty.')
