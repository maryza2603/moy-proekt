from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,html,re

r=Path(__file__).resolve().parent
original=json.loads((r/'pins-v2-docs/pins.json').read_text(encoding='utf-8'))
assert len(original)==18 and len({p['slug'] for p in original})==18
current=json.loads((r/'pins.json').read_text(encoding='utf-8'))
assert len(current)==18 and {p['slug'] for p in current}=={p['slug'] for p in original}, 'Pin list changed; reconcile before replacing paths'
pins=[]
for p in current:
    p=p.copy();p['image']='pins-v3/'+p['slug']+'.png'
    with Image.open(r/p['image']) as im:
        assert im.width*3==im.height*2,(p['slug'],im.size)
        assert im.width>=1000,(p['slug'],im.size)
        im.verify()
    p['image_status']='Обложка обновлена локально; замена на Pinterest не проверена'
    p['image_version']='v3'
    pins.append(p)
assert [(p['slug'],p['title'],p['description'],p['url'],p['board']) for p in pins]==[(p['slug'],p['title'],p['description'],p['url'],p['board']) for p in current]
(r/'pins.json').write_text(json.dumps(pins,ensure_ascii=False,indent=2),encoding='utf-8')

md=['# Pinterest: 18 обложек в стиле Марии','Молочный фон, графитовые заголовки, терракотовый акцент и рукописная «Мария». Вертикальный формат 2:3. Старые картинки сохранены. Файлы подготовлены; замена на сайте Pinterest не выполнялась.']
for p in pins:md += [f"## {p['number']}. {p['title']}",f"![{p['title']}]({p['image']})",p['description'],f"Доска: {p['board']}",f"Ссылка: {p['url']}"]
(r/'pinterest.md').write_text('\n\n'.join(md),encoding='utf-8')

cards=[]
for p in pins:
    cards.append(f'''<article><a href="{p['image']}" target="_blank"><img src="{p['image']}" alt="{html.escape(p['title'])}" loading="lazy"></a><h2>{p['number']}. {html.escape(p['title'])}</h2><details><summary>Описание и ссылка</summary><p>{html.escape(p['description'])}</p><p>{html.escape(p['board'])}</p><a href="{html.escape(p['url'])}">{html.escape(p['url'])}</a></details></article>''')
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Pinterest в стиле Марии</title><style>
*{box-sizing:border-box}body{margin:0;background:#FAF6F1;color:#1E1D1B;font:17px/1.6 Arial,sans-serif}main{max-width:1400px;margin:auto;padding:35px 24px}header{max-width:850px;margin-bottom:38px}h1{font:700 clamp(38px,5vw,62px)/1.12 Georgia,serif;margin:14px 0 25px}h2{font:700 23px/1.3 Georgia,serif}a{color:#A74828}a:focus-visible,summary:focus-visible{outline:3px solid #CF6640;outline-offset:4px}.notice{border-left:5px solid #CF6640;background:#EFE4D8;padding:12px 20px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px}article{min-width:0;padding:14px;background:#FFFDFA;border:1px solid #E4D9CD}img{display:block;width:100%;height:auto}summary{cursor:pointer}details{font-size:15px;overflow-wrap:anywhere}footer{margin:40px 0;color:#6E655D}@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}@media(max-width:520px){.grid{grid-template-columns:1fr}main{padding:24px 16px}}@media print{article{break-inside:avoid}}
</style><main><header><p>Мария | Дизайн с характером</p><h1>Пины в Вашем стиле</h1><p>18 вертикальных обложек 2:3, в той же подаче, что и посты ВК и Telegram. Каждую картинку можно открыть в полном размере.</p><div class="notice">Обновлены файлы. На самом Pinterest изображения пока не заменялись.</div><p><a href="preview-v3.html">Посты ВК и Telegram</a> · <a href="pins-overview-v3.jpg">Все пины одним листом</a> · <a href="pinterest.md">Описания пинов</a></p></header><section class="grid">'''+''.join(cards)+'''</section><footer>Изображения переработаны встроенным image_gen по утверждённым обложкам и фирменным референсам. Ссылку назначения проверить перед размещением.</footer></main></html>'''
(r/'pinterest-preview-v3.html').write_text(page,encoding='utf-8')

for name in ['preview.html','preview-v3.html']:
    text=(r/name).read_text(encoding='utf-8')
    if 'pinterest-preview-v3.html' not in text:
        text=text.replace('<nav class="nav">','<nav class="nav"><a class="pinlink" href="pinterest-preview-v3.html">Pinterest: 18 новых обложек</a>')
    text=text.replace('Эта страница показывает обложки постов ВК и Telegram; отдельные пины Pinterest здесь не включены.','Пины Pinterest в том же стиле доступны по ссылке в меню.')
    (r/name).write_text(text,encoding='utf-8')

f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
tw,th=240,360
sheet=Image.new('RGB',(6*(tw+20)+20,3*(th+55)+20),'#FAF6F1');d=ImageDraw.Draw(sheet)
foot=Image.new('RGB',(1100,len(pins)*150+20),'#FAF6F1');fd=ImageDraw.Draw(foot)
sizes=[]
for i,p in enumerate(pins):
    pic=Image.open(r/p['image']).convert('RGB');sizes.append(pic.size)
    thumb=pic.copy();thumb.thumbnail((tw,th));x=20+(i%6)*(tw+20);y=20+(i//6)*(th+55)
    sheet.paste(thumb,(x,y));d.text((x,y+th+8),str(p['number'])+'. '+p['slug'],font=f,fill='#1E1D1B')
    strip=pic.crop((0,int(pic.height*.81),pic.width,pic.height));strip.thumbnail((900,125));fy=20+i*150
    fd.text((10,fy+35),str(p['number'])+'. '+p['slug'][:16],font=f,fill='#1E1D1B');foot.paste(strip,(190,fy))
for name in ['pins-overview-v3.jpg','pins-overview.jpg']:sheet.save(r/name,quality=95)
foot.save(r/'pin-signatures-v3-review.jpg',quality=97)

readme=(r/'README.md').read_text(encoding='utf-8-sig')
readme=readme.replace('Пины Pinterest находятся в pins/, pinterest.md, pins.json и относятся к предыдущей подготовке; эта переделка касается обложек постов ВК и Telegram. Портретные пины этой серией не заменены.','Пины Pinterest тоже обновлены: 18 вертикальных файлов в pins-v3/, текущие пути в pins.json, описания в pinterest.md, просмотр в pinterest-preview-v3.html, общий лист pins-overview-v3.jpg. Старые яркие пины сохранены в pins/ и не являются актуальными. На самом Pinterest изображения не заменялись.')
(r/'README.md').write_text(readme,encoding='utf-8')
(r/'pins-v3/README.md').write_text('''# Актуальные обложки пинов

18 PNG в молочно-терракотовом стиле Марии. Вертикальная композиция 2:3 с рукописной терракотовой «Мария» и прямым «Дизайн с характером» внизу.

Тексты описаний, доска и адреса назначения сохранены из подготовленного пакета. Актуальный список - ../pins.json, просмотр - ../pinterest-preview-v3.html.

Созданы встроенным image_gen путём адаптации обложек v3-final к вертикальному формату. Старые файлы не удалены. Замена в опубликованных пинах Pinterest не выполнялась.
''',encoding='utf-8')
for x in re.findall(r'(?:href|src)="(pins-v3/[^"]+)"',page):assert (r/x).is_file()
assert len(list((r/'pins-v3').glob('*.png')))==18
print('OK: 18 portrait pins; original titles/descriptions/destinations preserved; all preview links valid; sizes '+str(sorted(set(sizes))))
