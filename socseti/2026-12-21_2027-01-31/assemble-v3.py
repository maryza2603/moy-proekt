from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,re,html

r=Path(__file__).resolve().parent
old=json.loads((r/'v2-archive-docs/posts.json').read_text(encoding='utf-8'))
posts=json.loads((r/'posts.json').read_text(encoding='utf-8'))
assert [(p['date'],p['title'],p['text']) for p in posts]==[(p['date'],p['title'],p['text']) for p in old]
assert len(posts)==30 and sum(p['image'] for p in posts)==19
for p in posts:
    if p['image']:
        asset='v3-final/'+p['slug']+'.png'
        with Image.open(r/asset) as im:
            assert im.width>im.height,(p['slug'],im.size)
            im.verify()
        p['asset']=asset
(r/'posts.json').write_text(json.dumps(posts,ensure_ascii=False,indent=2),encoding='utf-8')

text=(r/'v2-archive-docs/texts.md').read_text(encoding='utf-8')
for p in posts:
    if p['image']:text=text.replace('posts/'+p['slug']+'-v2.png',p['asset'])
(r/'texts.md').write_text(text,encoding='utf-8')

base=(r/'v2-archive-docs/preview.html').read_text(encoding='utf-8')
css=re.search(r'<style>(.*?)</style>',base,re.S).group(1)
css+=' .postbody{grid-template-columns: minmax(0,1.15fr) minmax(0,1fr)} @media(max-width:760px){.postbody{grid-template-columns:1fr}}'
days=['Пн','Вт','Ср','Чт','Пт','Сб','Вс']
from datetime import date
cards=[]
for i,p in enumerate(posts):
    dt=date.fromisoformat(p['date'])
    img=f'<a href="{p["asset"]}" target="_blank"><img src="{p["asset"]}" alt="{html.escape(p["title"])}" loading="lazy"></a>' if p['image'] else '<div class="textonly">Текстовый пост</div>'
    paras=''.join('<p>'+html.escape(t).replace('\n','<br>')+'</p>' for t in p['text'].split('\n\n'))
    cards.append(f'<article data-week="{i//5+1}"><header>{days[dt.weekday()]} {dt:%d.%m.%Y} · 10:00</header><div class="postbody">{img}<div><h2>{html.escape(p["title"])}</h2>{paras}</div></div></article>')
page='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Обложки в стиле Марии</title><style>'+css+'</style><main class="wrap"><section class="hero"><p>Мария | Дизайн с характером</p><h1>Посты с 21 декабря<br>Обложки в Вашем стиле</h1><p>До 31 января. Все 19 обложек с молочным фоном, графитовыми заголовками, терракотовыми акцентами и рукописной «Мария». Ещё 11 постов идут без картинки.</p><div class="notice">Обновлены файлы обложек и просмотр. Тексты и даты прежние. В отложенных постах соцсетей картинки автоматически не заменились.</div><p><a href="all-covers-v3.jpg">Все обложки одним листом</a> · <a href="texts.md">Все тексты</a></p></section><nav class="nav"><button data-filter="all" aria-pressed="true">Все посты</button>'
for i,label in enumerate(['21-25 декабря','28 декабря - 1 января','4-8 января','11-15 января','18-22 января','25-29 января'],1):page+=f'<button data-filter="{i}" aria-pressed="false">{label}</button>'
page+='</nav>'+''.join(cards)+'<footer>Референсы - обложки услуг ВК и Kwork, а также три образца с рукописной подписью. Предыдущие варианты сохранены. Эта страница показывает обложки постов ВК и Telegram; отдельные пины Pinterest здесь не включены.</footer></main><script>document.querySelectorAll("button[data-filter]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("button[data-filter]").forEach(x=>x.setAttribute("aria-pressed",x===b?"true":"false"));document.querySelectorAll("article[data-week]").forEach(x=>x.hidden=b.dataset.filter!=="all"&&x.dataset.week!==b.dataset.filter)}));</script></html>'
for name in ['preview-v3.html','preview.html']:(r/name).write_text(page,encoding='utf-8')

visuals=[p for p in posts if p['image']]
f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
thumbw,thumbh=480,320
sheet=Image.new('RGB',(3*(thumbw+24)+24,((len(visuals)+2)//3)*(thumbh+58)+24),'#FAF6F1');d=ImageDraw.Draw(sheet)
foot=Image.new('RGB',(1300,len(visuals)*140+20),'#FAF6F1');fd=ImageDraw.Draw(foot)
for i,p in enumerate(visuals):
    im=Image.open(r/p['asset']).convert('RGB');thumb=im.copy();thumb.thumbnail((thumbw,thumbh))
    x=24+(i%3)*(thumbw+24);y=24+(i//3)*(thumbh+58)
    sheet.paste(thumb,(x+(thumbw-thumb.width)//2,y));d.text((x,y+thumbh+10),p['date'][8:10]+'.'+p['date'][5:7],font=f,fill='#1E1D1B')
    strip=im.crop((0,int(im.height*.82),im.width,im.height));strip.thumbnail((1080,120));fy=20+i*140
    fd.text((12,fy+38),p['date'][5:],font=f,fill='#1E1D1B');foot.paste(strip,(190,fy))
sheet.save(r/'all-covers-v3.jpg',quality=95)
foot.save(r/'signatures-v3-review.jpg',quality=97)
assert len(list((r/'v3-final').glob('*.png')))==19
assert page.count('<article data-week=')==30
for path in re.findall(r'(?:src|href)="(v3-final/[^"]+)"',page):assert (r/path).is_file()
(r/'v3-final/README.md').write_text('''# Актуальные обложки постов

19 файлов PNG для постов ВК и Telegram с 21.12.2026 по 31.01.2027. Имена совпадают со slug в posts.json. 11 текстовых постов не требуют обложек.

Светлый молочный фон, графитовые заголовки, терракотовый акцент, рукописная терракотовая «Мария» и прямое «Дизайн с характером» внизу. Референсы - обложки услуг ВК/Kwork и v3-style-samples/*-script.png.

Изображения созданы встроенным image_gen по прямым стилевым референсам. Прежние варианты не удалены. Новые обложки в соцсетях ещё не заменены. Пины Pinterest - отдельные файлы предыдущего пакета, в эту замену обложек постов не входят.

Открыть все картинки с текстами: ../preview-v3.html. Общий лист: ../all-covers-v3.jpg.
''',encoding='utf-8')
print('OK: 19 landscape covers; 30 original texts and dates unchanged; all preview links valid; previous images retained.')
