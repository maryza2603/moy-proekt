from pathlib import Path
from datetime import date,timedelta
from PIL import Image
import json,re
r=Path(__file__).resolve().parent
p=json.loads((r/'posts.json').read_text(encoding='utf-8'))
old=json.loads((r/'v2-archive-docs/posts.json').read_text(encoding='utf-8'))
assert [(x['date'],x['title'],x['text']) for x in p]==[(x['date'],x['title'],x['text']) for x in old]
dates=[];day=date(2026,12,21)
while day<=date(2027,1,31):
    if day.weekday()<5:dates.append(day.isoformat())
    day+=timedelta(days=1)
assert [x['date'] for x in p]==dates
assert sum(x['image'] for x in p)==19
assert len(list((r/'v3-final').glob('*.png')))==19
for x in p:
    if x['image']:
        assert x['asset']=='v3-final/'+x['slug']+'.png'
        with Image.open(r/x['asset']) as im:
            assert im.width>im.height
            im.verify()
for name in ['preview.html','preview-v3.html']:
    s=(r/name).read_text(encoding='utf-8')
    assert s.count('<article data-week=')==30
    links=re.findall(r'(?:src|href)="(v3-final/[^"]+)"',s)
    assert len(links)==38
    assert all((r/x).is_file() for x in links)
assert (r/'v3-final/revisions/data-zakaza-2027.png').read_bytes()==(r/'v3-final/data-zakaza.png').read_bytes()
print('OK: 19 current covers, 30 unchanged texts and dates, valid preview paths, selected calendar revision saved.')
