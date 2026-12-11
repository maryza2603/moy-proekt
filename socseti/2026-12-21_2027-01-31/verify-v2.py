from pathlib import Path
from datetime import date,timedelta
from PIL import Image
import json,re,hashlib

r=Path(__file__).resolve().parent
p=json.loads((r/'posts.json').read_text(encoding='utf-8'))
old=json.loads((r/'v1-schemes/posts.json').read_text(encoding='utf-8'))
assert [(x['date'],x['title'],x['text']) for x in p]==[(x['date'],x['title'],x['text']) for x in old], 'Post text changed'
dates=[];d=date(2026,12,21)
while d<=date(2027,1,31):
    if d.weekday()<5:dates.append(d.isoformat())
    d+=timedelta(days=1)
assert [x['date'] for x in p]==dates
assert sum(x['image'] for x in p)==19
for x in p:
    if not x['image']:continue
    with Image.open(r/x['asset']) as im:
        assert im.size==((1536,1024) if x['slug']=='novyy-god' else (1024,1536)),(x['slug'],im.size)
        im.verify()
pins=json.loads((r/'pins.json').read_text(encoding='utf-8'))
assert len(pins)==18
for x in pins:
    path=r/x['image'];post=r/('posts/'+x['slug']+'-v2.png')
    assert hashlib.sha256(path.read_bytes()).digest()==hashlib.sha256(post.read_bytes()).digest()
    with Image.open(path) as im:assert im.size==(1024,1536)
for name in ['preview.html','preview-v2.html']:
    page=(r/name).read_text(encoding='utf-8')
    assert page.count('<article data-week=')==30
    for path in re.findall(r'(?:src|href)="((?:posts|pins)/[^"]+)"',page):
        assert '-v2.png' in path,path
        assert (r/path).is_file(),path
assert (r/'signatures-review.jpg').is_file()
print('OK: 30 texts unchanged; 19 generated final images; 18 identical pin copies; date coverage and preview assets valid. Footer appearance needs separate visual review.')
