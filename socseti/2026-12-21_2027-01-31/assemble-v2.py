"""Assemble the generated second edition; never paint or retouch illustrations."""
from pathlib import Path
from datetime import date
from PIL import Image, ImageDraw, ImageFont
import json, re, hashlib, shutil

root=Path(__file__).resolve().parent
posts=json.loads((root/'posts.json').read_text(encoding='utf-8'))
old=root/'v1-schemes'
if not (old/'posts.json').exists():shutil.copy2(root/'posts.json',old/'posts.json')
original=json.loads((old/'posts.json').read_text(encoding='utf-8')) if (old/'posts.json').exists() else posts
assert [(p['date'],p['title'],p['text']) for p in posts]==[(p['date'],p['title'],p['text']) for p in original]

# Only file/layout references change; generated PNG files are copied verbatim.
replacements={}
for p in posts:
    if not p['image']:
        p.pop('asset',None)
        continue
    oldext='png' if p['slug']=='novyy-god' else 'jpg'
    asset='posts/'+p['slug']+'-v2.png'
    assert (root/asset).is_file(),asset
    replacements['posts/'+p['slug']+'.'+oldext]=asset
    p['asset']=asset
    if p['image'] and p['slug']!='novyy-god':
        replacements['pins/'+p['slug']+'.jpg']='pins/'+p['slug']+'-v2.png'
        assert (root/('pins/'+p['slug']+'-v2.png')).is_file()
    if not p['image']:p.pop('asset',None)

for name in ['texts.md','pinterest.md','preview.html']:
    # Rebuild from the untouched first-edition document, so repeat runs are safe.
    text=(old/name).read_text(encoding='utf-8')
    for a,b in replacements.items():text=text.replace(a,b)
    text=text.replace('Отдельные вертикальные версии 1000 × 1500. Картинки содержат схемы, а не скриншоты реальных сайтов.', '18 ярких вертикальных иллюстраций. Для постов и Pinterest используются те же готовые изображения 1024 × 1536. Это авторские визуальные метафоры, не фотографии работ клиентов.')
    text=text.replace('Схемы условные, QR-код на иллюстрации не создавался.', 'Картинки созданы встроенным генератором, подписи приведены к единому оформлению. Декоративный знак в иллюстрации QR не предназначен для сканирования.')
    text=text.replace('Формат 1000 x 1500 px.', 'Формат 1024 x 1536 px (2:3).')
    if name=='preview.html':
        text=text.replace('30 постов для ВК и Telegram.', 'Вторая версия картинок: яркие объёмные иллюстрации. 30 постов для ВК и Telegram.')
        text=text.replace('<title>Посты на согласование | Мария</title>','<title>Яркие картинки и посты | Мария</title>')
    (root/name).write_text(text,encoding='utf-8')
    if name=='preview.html':(root/'preview-v2.html').write_text(text,encoding='utf-8')

pins=json.loads((old/'pins.json').read_text(encoding='utf-8'))
for p in pins:p['image']='pins/'+p['slug']+'-v2.png'
(root/'pins.json').write_text(json.dumps(pins,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'posts.json').write_text(json.dumps(posts,ensure_ascii=False,indent=2),encoding='utf-8')

f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
def contact(entries,name,cols=4,tw=230,th=345):
    rows=(len(entries)+cols-1)//cols
    sheet=Image.new('RGB',(cols*(tw+18)+18,rows*(th+42)+18),'#FAF6F1')
    d=ImageDraw.Draw(sheet)
    for i,(path,caption) in enumerate(entries):
        pic=Image.open(path).convert('RGB');pic.thumbnail((tw,th))
        x=18+(i%cols)*(tw+18);y=18+(i//cols)*(th+42)
        sheet.paste(pic,(x+(tw-pic.width)//2,y))
        d.text((x,y+th+8),caption,font=f,fill='#142B63')
    sheet.save(root/name,quality=95)

for week in range(6):
    entries=[(root/p['asset'],p['date'][8:10]+'.'+p['date'][5:7]) for p in posts[week*5:week*5+5] if p['image']]
    if entries:contact(entries,f'week-{week+1}.jpg',min(3,len(entries)),300,450)
contact([(root/p['image'],str(p['number'])+'. '+p['slug']) for p in pins],'pins-overview.jpg',6,190,285)
contact([(root/p['asset'],p['date'][8:10]+'.'+p['date'][5:7]) for p in posts if p['image']],'all-images-v2.jpg',5,240,360)

# Footer-only contact sheet is a review artifact, not a modified deliverable.
entries=[p for p in posts if p['image']]
sheet=Image.new('RGB',(1060,len(entries)*134+20),'#FAF6F1')
d=ImageDraw.Draw(sheet)
for i,p in enumerate(entries):
    pic=Image.open(root/p['asset']).convert('RGB')
    strip=pic.crop((0,pic.height-(120 if pic.width==1024 else 100),pic.width,pic.height))
    strip.thumbnail((860,112))
    y=20+i*134
    d.text((12,y+42),p['date'][5:],font=f,fill='#142B63')
    sheet.paste(strip,(180,y))
sheet.save(root/'signatures-review.jpg',quality=98)

readme='''# Вторая версия: яркие иллюстрации

Период: 21.12.2026 - 31.01.2027. Черновики для согласования, ничего не опубликовано.

- preview.html или preview-v2.html: все тексты и новые картинки рядом, по неделям.
- texts.md: 30 текстов, без изменений относительно первой версии.
- posts/: готовые файлы *-v2.png для 19 постов. Старые JPG относятся к первой версии и в просмотре не используются.
- pins/: 18 файлов *-v2.png для Pinterest, портретный формат 1024 x 1536 (2:3).
- pinterest.md и pins.json: подписи и адреса назначения пинов.
- all-images-v2.jpg: общий обзор.
- signatures-review.jpg: отдельная сверка подписей.
- generated-v2/: первоначальные результаты генерации до выравнивания подписи.
- v1-schemes/: сохранённая первая версия со схемами.

Все новые иллюстрации созданы и отредактированы встроенным image_gen. Подпись: «Мария | Дизайн с характером», прямой шрифт с засечками, тёмно-синяя строка по центру светлой нижней полосы. Новогодняя открытка приведена к тому же оформлению.

assemble-v2.py только собирает документы, копирует уже готовые PNG и делает контактные листы для проверки. Художественные изображения им не ретушируются.

Режим: по будням, предполагаемое время 10:00. На 30-31 января постов нет. Живые ленты целиком не проверены. Перед публикацией сверить очереди, часовой пояс и ссылку портфолио.
'''
(root/'README.md').write_text(readme,encoding='utf-8')
audit=(old/'audit.md').read_text(encoding='utf-8').split('## Картинки')[0]
audit+='''## Картинки, вторая версия

По замечанию Марии все 18 сухих программных схем заменены яркими иллюстрациями через встроенный image_gen. Использованы объёмные бумажные и предметные метафоры, кобальтовый, коралловый и жёлтый цвета. Открытка сохранена и унифицирована по подписи.

Подпись проверяется отдельно на листе signatures-review.jpg: одна строка «Мария | Дизайн с характером», прямое начертание с засечками, тёмно-синий текст по центру светлой полосы. Исходные варианты до исправления подписи находятся только в generated-v2, первая версия целиком в v1-schemes.

Изображения условные, не выдаются за фото клиентов или готовые скриншоты сайтов. Декоративный знак в иллюстрации про QR не сканируется. Портретные готовые картинки 1024 x 1536 используются и в постах, и в Pinterest без растяжения и обрезки. Тексты 30 постов не менялись.
'''
(root/'audit.md').write_text(audit,encoding='utf-8')
print('V2 assembled: 30 unchanged texts, 19 generated post images, 18 pins; preview and contact sheets updated.')
