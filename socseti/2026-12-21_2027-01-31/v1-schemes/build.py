"""Render original explanatory diagrams and a local, unpublished review page."""
from pathlib import Path
from datetime import date
from PIL import Image, ImageDraw, ImageFont
import json, html, textwrap, shutil

ROOT = Path(__file__).resolve().parent
POSTS = json.loads((ROOT / 'posts.json').read_text(encoding='utf-8'))
CREAM = '#FAF6F1'
PAPER = '#FFFDFA'
INK = '#1E1D1B'
TERRA = '#CF6640'
MUTED = '#6E655D'
LINE = '#E4D9CD'
GREEN = '#355C4C'
FONTS = Path('C:/Windows/Fonts')

def font(size, serif=False, bold=False):
    return ImageFont.truetype(str(FONTS / ('georgiab.ttf' if serif else 'arialbd.ttf' if bold else 'arial.ttf')), size)

def wrap(draw, text, f, width):
    result, current = [], ''
    for word in text.split():
        candidate = (current + ' ' + word).strip()
        if draw.textlength(candidate, font=f) > width and current:
            result.append(current)
            current = word
        else:
            current = candidate
    if current:
        result.append(current)
    return result

def lines(draw, text, xy, f, width, fill=INK, gap=9):
    x, y = xy
    for line in wrap(draw, text, f, width):
        draw.text((x, y), line, font=f, fill=fill)
        y += f.size + gap
    return y

def rr(draw, box, fill=PAPER, outline=LINE, r=18, width=2):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def arrow(draw, a, b, color=TERRA, width=5):
    import math
    draw.line([a, b], fill=color, width=width)
    angle = math.atan2(b[1]-a[1], b[0]-a[0])
    p = [(b[0]-15*math.cos(angle-d), b[1]-15*math.sin(angle-d)) for d in (-0.55,0.55)]
    draw.polygon([b,*p], fill=color)

def label(draw, text, x, y, size=27, color=INK, bold=False, width=750):
    return lines(draw,text,(x,y),font(size,bold=bold),width,color,7)

def scene(draw, kind, box):
    x,y,x2,y2 = box
    w,h = x2-x,y2-y
    rr(draw,box,PAPER,LINE,24)
    X=lambda v:x+int(v*w)
    Y=lambda v:y+int(v*h)
    if kind == 'certificate':
        rr(draw,(X(.08),Y(.12),X(.92),Y(.88)),CREAM,TERRA,20)
        draw.line([(X(.12),Y(.28)),(X(.88),Y(.28))],fill=LINE,width=2)
        label(draw,'Подарочный сертификат',X(.14),Y(.16),32,bold=True,width=int(w*.72))
        for i,s in enumerate(['Услуга или сумма','Получение и запись','Условия использования']):
            label(draw,s,X(.14),Y(.37+i*.15),27,width=int(w*.72))
        draw.ellipse((X(.77),Y(.66),X(.88),Y(.84)),fill=TERRA)
    elif kind in ('timeline','flow','route'):
        texts={'timeline':['Дата заказа','Подтверждение','Получение'],'flow':['Отправка','Приём заявки','Доставка данных'],'route':['Улица','Нужный вход','Кабинет']}[kind]
        for i,s in enumerate(texts):
            cy=Y(.24+i*.25)
            draw.ellipse((X(.08),cy-22,X(.08)+44,cy+22),fill=TERRA)
            if i<2: draw.line([(X(.08)+22,cy+23),(X(.08)+22,Y(.24+(i+1)*.25)-23)],fill=LINE,width=4)
            label(draw,str(i+1),X(.08)+14,cy-15,24,color=PAPER,bold=True)
            label(draw,s,X(.19),cy-17,31,bold=True,width=int(w*.7))
    elif kind == 'branches':
        label(draw,'Отправить заявку',X(.08),Y(.07),31,bold=True,width=int(w*.84))
        for i,(a,b,c) in enumerate([('Получена','Что будет дальше',GREEN),('Не отправлена','Другой способ связи',TERRA)]):
            by=Y(.29+i*.32)
            rr(draw,(X(.08),by,X(.92),by+int(h*.25)),CREAM,c,12)
            label(draw,a,X(.12),by+14,29,color=c,bold=True,width=int(w*.76))
            label(draw,b,X(.12),by+58,25,width=int(w*.76))
    elif kind == 'gallery':
        for i,t in enumerate(['Кухни','Шкафы','Прихожие']):
            sx=X(.06+i*.30)
            rr(draw,(sx,Y(.12),sx+int(w*.27),Y(.26)),CREAM,LINE,10)
            label(draw,t,sx+12,Y(.15),23,bold=True,width=int(w*.25))
            rr(draw,(sx,Y(.35),sx+int(w*.27),Y(.77)), '#E9DED0',LINE,10)
            # Schematic cabinets, explicitly a diagram, not a portfolio image.
            draw.rectangle((sx+20,Y(.41),sx+int(w*.27)-20,Y(.70)),outline=MUTED,width=3)
            draw.line([(sx+int(w*.135),Y(.41)),(sx+int(w*.135),Y(.70))],fill=MUTED,width=2)
        label(draw,'Понятные разделы и крупный просмотр',X(.06),Y(.84),24,width=int(w*.90))
    elif kind == 'alternatives':
        label(draw,'Нет в наличии',X(.08),Y(.09),35,bold=True,width=int(w*.8))
        for i,t in enumerate(['Похожие товары','Уточнить поступление','Изготовить на заказ']):
            by=Y(.30+i*.20)
            rr(draw,(X(.08),by,X(.92),by+int(h*.15)),CREAM,LINE,9)
            label(draw,t,X(.12),by+10,27,width=int(w*.74))
    elif kind == 'receipt':
        label(draw,'Состав расчёта',X(.10),Y(.09),32,bold=True,width=int(w*.8))
        for i,t in enumerate(['Изделие / работы','Дополнительные опции','Доставка / монтаж']):
            yy=Y(.30+i*.16)
            label(draw,t,X(.10),yy,26,width=int(w*.75))
            draw.line([(X(.10),yy+40),(X(.90),yy+40)],fill=LINE,width=2)
        label(draw,'Предварительный итог',X(.10),Y(.81),29,color=TERRA,bold=True,width=int(w*.8))
    elif kind == 'qr':
        # Intentionally no fake scannable QR. Diagram of a printed piece.
        rr(draw,(X(.14),Y(.14),X(.86),Y(.83)),CREAM,LINE,12)
        label(draw,'Визитка',X(.20),Y(.20),31,bold=True,width=int(w*.6))
        rr(draw,(X(.20),Y(.38),X(.46),Y(.74)),PAPER,TERRA,0)
        label(draw,'Место',X(.23),Y(.44),24,width=int(w*.25))
        label(draw,'для QR',X(.23),Y(.54),24,width=int(w*.25))
        label(draw,'Проверить\nпосле печати'.replace('\n',' '),X(.52),Y(.40),28,width=int(w*.30))
    elif kind == 'scale':
        sx,sy=X(.32),Y(.22)
        ex,ey=X(.69),Y(.73)
        rr(draw,(sx,sy,ex,ey),'#E6D6C5',MUTED,8)
        draw.arc((sx+int(w*.08),sy-int(h*.12),ex-int(w*.08),sy+int(h*.16)),180,360,fill=MUTED,width=5)
        arrow(draw,(sx,Y(.84)),(ex,Y(.84)),MUTED,3)
        label(draw,'ширина',X(.38),Y(.87),24,color=MUTED,width=int(w*.45))
        arrow(draw,(X(.22),sy),(X(.22),ey),MUTED,3)
        label(draw,'Размеры указывают по товару',X(.07),Y(.04),25,width=int(w*.88))
    elif kind == 'faq':
        for i,t in enumerate(['Можно со своим материалом?','Как согласовать цвет?','Что взять на первую встречу?']):
            by=Y(.12+i*.26)
            rr(draw,(X(.06),by,X(.94),by+int(h*.19)),CREAM,LINE,14)
            label(draw,t,X(.10),by+16,27,width=int(w*.75))
    elif kind == '404':
        label(draw,'404',X(.07),Y(.03),90,color=TERRA,bold=True,width=int(w*.8))
        label(draw,'Этой страницы здесь нет',X(.08),Y(.39),30,bold=True,width=int(w*.84))
        label(draw,'Но можно продолжить путь',X(.08),Y(.54),26,width=int(w*.84))
        rr(draw,(X(.08),Y(.72),X(.75),Y(.88)),GREEN,GREEN,8)
        label(draw,'Перейти к услугам',X(.12),Y(.75),25,color=PAPER,width=int(w*.62))
    elif kind in ('back','filters'):
        label(draw,'Каталог',X(.07),Y(.08),35,bold=True,width=int(w*.85))
        for i,t in enumerate(['Размер','Цвет','Цена']):
            sx=X(.07+i*.29)
            rr(draw,(sx,Y(.29),sx+int(w*.26),Y(.44)),CREAM,TERRA,8)
            label(draw,t,sx+12,Y(.32),25,width=int(w*.23))
        if kind=='back':
            label(draw,'Открыли товар',X(.08),Y(.56),29,width=int(w*.8))
            arrow(draw,(X(.86),Y(.58)),(X(.86),Y(.78)))
            label(draw,'Вернулись к своему выбору',X(.08),Y(.79),28,color=GREEN,bold=True,width=int(w*.8))
        else:
            label(draw,'По этим условиям нет товаров',X(.08),Y(.57),28,width=int(w*.8))
            rr(draw,(X(.08),Y(.74),X(.75),Y(.90)),GREEN,GREEN,8)
            label(draw,'Сбросить фильтры',X(.12),Y(.77),25,color=PAPER,width=int(w*.6))
    elif kind == 'error':
        label(draw,'Удобная дата',X(.09),Y(.10),28,bold=True,width=int(w*.8))
        rr(draw,(X(.09),Y(.27),X(.91),Y(.44)),CREAM,TERRA,8)
        label(draw,'Выберите дату из календаря',X(.09),Y(.48),26,color=TERRA,width=int(w*.8))
        label(draw,'Ваше сообщение',X(.09),Y(.66),25,width=int(w*.8))
        rr(draw,(X(.09),Y(.76),X(.91),Y(.90)),CREAM,LINE,8)
        label(draw,'Введённый текст сохранён',X(.12),Y(.79),23,color=GREEN,width=int(w*.74))
    elif kind == 'responsive':
        # Schematic layout, never presented as a screenshot of a real site.
        rr(draw,(X(.06),Y(.18),X(.60),Y(.76)),CREAM,MUTED,8)
        draw.rectangle((X(.10),Y(.27),X(.30),Y(.60)),fill='#E6D6C5')
        for i in range(3):draw.line([(X(.35),Y(.29+i*.09)),(X(.54),Y(.29+i*.09))],fill=MUTED,width=5)
        rr(draw,(X(.70),Y(.09),X(.93),Y(.88)),INK,INK,20)
        rr(draw,(X(.72),Y(.13),X(.91),Y(.84)),PAPER,PAPER,12)
        draw.rectangle((X(.75),Y(.23),X(.88),Y(.44)),fill='#E6D6C5')
        for i in range(3):draw.line([(X(.75),Y(.52+i*.07)),(X(.88),Y(.52+i*.07))],fill=MUTED,width=4)
        draw.rectangle((X(.75),Y(.76),X(.88),Y(.80)),fill=TERRA)
    elif kind == 'compare':
        rows=[['Параметр','Товар А','Товар Б'],['Ширина','указана','указана'],['Материал','указан','указан'],['Срок','указан','указан']]
        for ri,row in enumerate(rows):
            yy=Y(.14+ri*.20)
            if ri==0:rr(draw,(X(.05),yy-8,X(.95),yy+int(h*.16)),CREAM,CREAM,0)
            for ci,t in enumerate(row):
                label(draw,t,X([.08,.44,.72][ci]),yy+5,23,bold=ri==0,width=int(w*([.34,.26,.23][ci])))
            draw.line([(X(.05),yy+int(h*.16)),(X(.95),yy+int(h*.16))],fill=LINE,width=2)
    elif kind == 'states':
        for i,(t,c) in enumerate([('Доступно',GREEN),('Занято',MUTED),('Выбрано',TERRA)]):
            by=Y(.14+i*.25)
            rr(draw,(X(.08),by,X(.92),by+int(h*.18)),CREAM,c,12)
            draw.ellipse((X(.13),by+14,X(.13)+30,by+44),fill=c)
            label(draw,t,X(.23),by+12,31,color=c,bold=True,width=int(w*.6))

def render(post, pin=False):
    v=post['visual']
    W,H=(1000,1500) if pin else (1200,1000)
    im=Image.new('RGB',(W,H),CREAM)
    d=ImageDraw.Draw(im)
    m=64 if pin else 70
    d.line([(m,58),(m+105,58)],fill=TERRA,width=7)
    label(d,'Дизайн с характером',m+124,41,23,color=MUTED,width=W-2*m-124)
    fs=67 if pin else 58
    title_end=lines(d,v['title'],(m,110 if pin else 105),font(fs,serif=True),W-2*m,INK,10)
    sub_end=lines(d,v['subtitle'],(m,title_end+16),font(28),W-2*m,MUTED,8)
    top=max(395 if pin else 300,sub_end+28)
    bottom=1010 if pin else 700
    assert bottom-top>=300,(post['slug'],top,bottom)
    scene(d,v['type'],(m,top,W-m,bottom))
    yy=bottom+40 if pin else bottom+28
    for item in v['items']:
        d.ellipse((m,yy+9,m+9,yy+18),fill=TERRA)
        yy=lines(d,item,(m+24,yy),font(28 if pin else 25),W-2*m-24,INK,7)+13
    assert yy < H-76,(post['slug'],pin,yy)
    d.line([(m,H-78),(W-m,H-78)],fill=LINE,width=2)
    label(d,'Мария | Дизайн с характером',m,H-56,22,color=MUTED,width=W-2*m)
    folder=ROOT/('pins' if pin else 'posts')
    folder.mkdir(exist_ok=True)
    path=folder/(post['slug']+'.jpg')
    im.save(path,quality=95,subsampling=0)
    return path

def contact(paths,name,cols=3,thumb=(360,300)):
    rows=(len(paths)+cols-1)//cols
    out=Image.new('RGB',(cols*(thumb[0]+22)+22,rows*(thumb[1]+50)+22), '#EFE4D8')
    d=ImageDraw.Draw(out)
    for i,(p,caption) in enumerate(paths):
        im=Image.open(p).convert('RGB');im.thumbnail(thumb)
        x=22+(i%cols)*(thumb[0]+22);y=22+(i//cols)*(thumb[1]+50)
        out.paste(im,(x+(thumb[0]-im.width)//2,y))
        d.text((x,y+thumb[1]+8),caption,font=font(18),fill=INK)
    out.save(ROOT/name,quality=92)

weekdays=['Пн','Вт','Ср','Чт','Пт','Сб','Вс']
pinposts=[]
for p in POSTS:
    if p['image'] and p['slug']!='novyy-god':
        render(p);render(p,True);pinposts.append(p)

holiday=ROOT/'posts/novyy-god.png'
shutil.copy2(ROOT/'novyy-god.png',holiday)

md=['# Посты: 21 декабря 2026 - 31 января 2027',
    'Черновик для согласования. Ничего не опубликовано и не поставлено в очередь.',
    '30 постов в ВК и Telegram по будням, плановое время 10:00. Последний пост 29 января, 30-31 января без публикаций.',
    '29 экспертных постов и одно поздравление. 19 постов с картинкой, 11 текстовых. 18 пинов Pinterest.',
    'Тексты одинаковые для ВК и Telegram. Обозначение картинки и тип поста - служебные, в публикацию не входят. Время при постановке сверить с выбранным часовым поясом аккаунта.','']
schedule=['| Дата | Тема | Картинка |','|---|---|---|']
for p in POSTS:
    dt=date.fromisoformat(p['date']);day=dt.strftime('%d.%m.%Y');wd=weekdays[dt.weekday()]
    schedule.append(f"| {wd} {day} | {p['title']} | {'Есть' if p['image'] else 'Без картинки'} |")
md+=schedule+['']
for p in POSTS:
    dt=date.fromisoformat(p['date']);ext='png' if p['slug']=='novyy-god' else 'jpg'
    md += [f"## {weekdays[dt.weekday()]} {dt:%d.%m.%Y} - {p['title']}",f"Тип: {p['kind']}. Время: 10:00."]
    if p['image']:md += [f"![{p['visual']['title']}](posts/{p['slug']}.{ext})"]
    else:md += ['Без картинки.']
    md += ['',p['title'],'',p['text'],'','---','']
(ROOT/'texts.md').write_text('\n\n'.join(md),encoding='utf-8')

pins=[]
for i,p in enumerate(pinposts,1):
    pins.append({'number':i,'slug':p['slug'],'title':p['visual']['title'],
        'description':p['visual']['subtitle']+'. '+'. '.join(p['visual']['items'])+'. Полезная памятка для владельца сайта. Дизайн и разработка: Мария | Дизайн с характером. Связаться: https://t.me/luminoso89',
        'url':'https://mariyadesign.ru/portfolio/','image':'pins/'+p['slug']+'.jpg',
        'board':'Сайты и конструкторы для бизнеса','status':'Черновик, не опубликован'})
(ROOT/'pins.json').write_text(json.dumps(pins,ensure_ascii=False,indent=2),encoding='utf-8')
pm=['# Pinterest: 18 новых пинов','Все пины - черновики для согласования. Формат 1000 x 1500 px. Публиковать только после одобрения.','Доска: Сайты и конструкторы для бизнеса. Ссылку на портфолио нужно проверить перед публикацией.']
for p in pins:pm += [f"## {p['number']}. {p['title']}",f"![{p['title']}]({p['image']})",p['description'],f"Ссылка: {p['url']}"]
(ROOT/'pinterest.md').write_text('\n\n'.join(pm),encoding='utf-8')

cards=[]
for n,p in enumerate(POSTS):
    dt=date.fromisoformat(p['date']);ext='png' if p['slug']=='novyy-god' else 'jpg'
    img=f'<a href="posts/{p["slug"]}.{ext}" target="_blank"><img src="posts/{p["slug"]}.{ext}" alt="{html.escape(p["visual"]["title"])}" loading="lazy"></a>' if p['image'] else '<div class="textonly">Текстовый пост</div>'
    body=''.join('<p>'+html.escape(t).replace('\n','<br>')+'</p>' for t in p['text'].split('\n\n'))
    cards.append(f'<article data-week="{n//5+1}" id="post-{p["date"]}"><header><span>{weekdays[dt.weekday()]} {dt:%d.%m.%Y} · 10:00</span><small>{html.escape(p["kind"])}</small></header><div class="postbody">{img}<div><h2>{html.escape(p["title"])}</h2>{body}</div></div></article>')
pincards=''.join(f'<figure><a href="{p["image"]}" target="_blank"><img src="{p["image"]}" alt="{html.escape(p["title"])}" loading="lazy"></a><figcaption>{p["number"]}. {html.escape(p["title"])}</figcaption><details><summary>Описание пина</summary><p>{html.escape(p["description"])}</p><p>{p["url"]}</p></details></figure>' for p in pins)
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Посты на согласование | Мария</title><style>
:root{--ink:#1E1D1B;--cream:#FAF6F1;--terra:#CF6640;--line:#E4D9CD}*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--cream);font:17px/1.65 Arial,sans-serif}.wrap{max-width:1320px;margin:auto;padding:36px 28px}.hero{max-width:850px;padding:20px 0 42px}h1{font:700 clamp(38px,6vw,72px)/1.08 Georgia,serif;margin:14px 0 22px}h2{font:700 29px/1.2 Georgia,serif;margin:0 0 24px}a{color:#A74828}a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #355C4C;outline-offset:4px}.notice{border-left:5px solid var(--terra);padding:10px 18px;background:#EFE4D8}.nav{position:sticky;top:0;background:#FAF6F1f5;z-index:2;display:flex;flex-wrap:wrap;gap:8px;padding:14px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}button,.pinlink{font:inherit;padding:8px 14px;background:transparent;color:var(--ink);border:1px solid var(--line);border-radius:8px;cursor:pointer;text-decoration:none}button[aria-pressed=true]{background:var(--ink);color:white}article{padding:32px 0 44px;border-bottom:1px solid var(--line)}article header{display:flex;justify-content:space-between;gap:16px;margin-bottom:22px;color:#6E655D}article small{font-size:14px}.postbody{display:grid;grid-template-columns: minmax(0,1.05fr) minmax(0,1fr);gap:38px;align-items:start}.postbody img{display:block;width:100%;height:auto}.postbody p{margin:0 0 18px;white-space:normal}.textonly{display:none}.postbody:has(.textonly){grid-template-columns:1fr;max-width:780px}.pin-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}.pin-grid figure{margin:0;padding:14px;background:#FFFDFA;border:1px solid var(--line)}.pin-grid img{display:block;width:100%}figcaption{font-weight:bold;margin:12px 0}details{font-size:15px}summary{cursor:pointer}footer{margin:44px 0;color:#6E655D}[hidden]{display:none!important}@media(max-width:760px){.wrap{padding:24px 18px}.postbody{grid-template-columns:1fr;gap:24px}.pin-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}article header{display:block}article header small{display:block}.nav{position:static}.pinlink{display:inline-block}h2{font-size:26px}}@media print{.nav{display:none}article{break-inside:avoid}.pin-grid{grid-template-columns:repeat(3,1fr)}.hero{padding-bottom:12px}}
</style><main class="wrap"><section class="hero"><p>Мария | Дизайн с характером</p><h1>С 21 декабря<br>до конца января</h1><p>30 постов для ВК и Telegram. 18 пинов для Pinterest. Читайте текст рядом с картинкой, открывайте изображения в полном размере.</p><div class="notice"><strong>На согласовании.</strong> Ничего не опубликовано и не поставлено в отложенные. По будням в 10:00; 30 и 31 января без постов.</div><p><a href="texts.md">Все тексты отдельным файлом</a> · <a href="pinterest.md">Описания пинов</a> · <a href="audit.md">Что проверено на повторы</a></p></section><nav class="nav" aria-label="Выбор недели"><button data-filter="all" aria-pressed="true">Все посты</button>'''
for i,lbl in enumerate(['21-25 декабря','28 декабря - 1 января','4-8 января','11-15 января','18-22 января','25-29 января'],1):page+=f'<button data-filter="{i}" aria-pressed="false">{lbl}</button>'
page+='<a href="#pinterest" class="pinlink">Pinterest</a></nav>'+''.join(cards)+'<section id="pinterest" style="padding-top:45px"><h2>Pinterest: 18 карточек</h2><p>Отдельные вертикальные версии 1000 × 1500. Картинки содержат схемы, а не скриншоты реальных сайтов.</p><div class="pin-grid">'+pincards+'</div></section><footer>Черновик подготовлен 11 декабря 2026. Сверка выполнена по сохранённым планам и старому документу на Google Диске. Полный просмотр живых лент и Pinterest не выполнен. Схемы условные, QR-код на иллюстрации не создавался.</footer></main><script>document.querySelectorAll("button[data-filter]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("button[data-filter]").forEach(x=>x.setAttribute("aria-pressed",x===b?"true":"false"));document.querySelectorAll("article[data-week]").forEach(x=>x.hidden=b.dataset.filter!=="all"&&x.dataset.week!==b.dataset.filter)}));</script></html>'
(ROOT/'preview.html').write_text(page,encoding='utf-8')

for week in range(6):
    paths=[]
    for p in POSTS[week*5:week*5+5]:
        if p['image']:
            ext='png' if p['slug']=='novyy-god' else 'jpg'
            paths.append((ROOT/'posts'/f"{p['slug']}.{ext}",p['date'][8:10]+'.'+p['date'][5:7]))
    if paths:contact(paths,f'week-{week+1}.jpg',min(3,len(paths)))
contact([(ROOT/p['image'],str(p['number'])+'. '+p['slug']) for p in pins],'pins-overview.jpg',6,(190,285))
print(json.dumps({'posts':len(POSTS),'with_images':sum(p['image'] for p in POSTS),'pins':len(pins),'preview':str(ROOT/'preview.html')},ensure_ascii=False))
