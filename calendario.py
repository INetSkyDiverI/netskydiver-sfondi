"""Calendario italiano con le festivita', disegnato su un riquadro trasparente."""
from datetime import date, timedelta
from pathlib import Path
from functools import lru_cache
from math import sin, cos, radians
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parent


def find_font(*names):
    """I percorsi dei caratteri cambiano da una distribuzione all'altra: li cerca."""
    roots = [Path('/usr/share/fonts'), Path('/usr/local/share/fonts'), Path.home() / '.local/share/fonts']
    for name in names:
        for root in roots:
            for path in root.rglob(name):
                return str(path)
    raise SystemExit('Installa i font DejaVu o Noto.')


FONT = find_font('NotoSansDisplay-CondensedMedium.ttf', 'DejaVuSansCondensed.ttf', 'DejaVuSans.ttf', 'NotoSans-Regular.ttf')
BOLD = find_font('NotoSansDisplay-SemiCondensedBold.ttf', 'DejaVuSansCondensed-Bold.ttf', 'DejaVuSans-Bold.ttf', 'NotoSans-Bold.ttf')


DAYS=['LUNEDÌ','MARTEDÌ','MERCOLEDÌ','GIOVEDÌ','VENERDÌ','SABATO','DOMENICA']


MONTHS=['GENNAIO','FEBBRAIO','MARZO','APRILE','MAGGIO','GIUGNO','LUGLIO','AGOSTO','SETTEMBRE','OTTOBRE','NOVEMBRE','DICEMBRE']


def holiday(day):
    y=day.year
    a=y%19; b,c=divmod(y,100); d,e=divmod(b,4); f=(b+8)//25; g=(b-f+1)//3
    h=(19*a+b-d-g+15)%30; i,k=divmod(c,4); l=(32+2*e+2*i-h-k)%7
    m=(a+11*h+22*l)//451; month, rest=divmod(h+l-7*m+114,31)
    easter=date(y,month,rest+1)
    fixed={(1,1):'BUON ANNO', (1,6):'BUONA EPIFANIA', (2,14):'SAN VALENTINO', (4,25):'FESTA DELLA LIBERAZIONE', (5,1):'FESTA DEI LAVORATORI', (6,2):'FESTA DELLA REPUBBLICA', (8,15):'BUON FERRAGOSTO', (10,31):'HALLOWEEN', (11,1):'OGNISSANTI', (12,8):'IMMACOLATA', (12,24):'VIGILIA DI NATALE', (12,25):'BUON NATALE', (12,26):'SANTO STEFANO', (12,31):'SAN SILVESTRO'}
    if day==easter: return 'BUONA PASQUA'
    if day==easter+timedelta(days=1): return 'BUONA PASQUETTA'
    if (day.month,day.day) in fixed: return fixed[day.month,day.day]
    if day.month==12 and 15<=day.day<=23: return 'BUONE FESTE · NATALE IN ARRIVO'
    return ''


def font(size,bold=False):
    return ImageFont.truetype(BOLD if bold else FONT,size)


def fit_text(draw,xy,text,size,max_width,fill,bold=False,anchor=None):
    while size>12 and draw.textlength(text,font=font(size,bold))>max_width:
        size-=1
    draw.text(xy,text,font=font(size,bold),fill=fill,anchor=anchor)


@lru_cache(maxsize=12)
def festive_asset(label):
    if 'VIGILIA DI NATALE' in label:
        filename,columns,rows,index='festivita-speciali.png',2,2,3
    elif 'OGNISSANTI' in label:
        filename,columns,rows,index='festivita-speciali.png',2,2,0
    elif 'IMMACOLATA' in label:
        filename,columns,rows,index='festivita-speciali.png',2,2,1
    elif 'LAVORATORI' in label:
        filename,columns,rows,index='festivita-speciali.png',2,2,2
    else:
        filename,columns,rows='festivita.png',4,2
        if 'NATAL' in label or 'FESTE' in label or 'STEFANO' in label: index=0
        elif 'PASQU' in label: index=1
        elif 'VALENTINO' in label: index=4
        elif 'HALLOWEEN' in label: index=3
        elif 'LIBERAZIONE' in label or 'REPUBBLICA' in label: index=5
        elif 'EPIFANIA' in label: index=6
        elif 'FERRAGOSTO' in label: index=7
        else: index=2
    with Image.open(ROOT/filename) as img:
        w,h=img.size; col,row=index%columns,index//columns
        sprite=img.crop((w*col//columns,h*row//rows,w*(col+1)//columns,h*(row+1)//rows)).convert('RGB')
    red,green,blue=sprite.split()
    brightness=ImageChops.lighter(ImageChops.lighter(red,green),blue)
    box=brightness.point(lambda p:255 if p>25 else 0).getbbox()
    if box:
        sprite=sprite.crop(box);brightness=brightness.crop(box)
    sprite.putalpha(brightness.point(lambda p:min(255,max(0,(p-5)*10))))
    return sprite


def place_festive_art(panel,label,area):
    if not label: return
    left,top,right,bottom=area
    art=festive_asset(label).copy()
    art.thumbnail((right-left,bottom-top),Image.Resampling.LANCZOS)
    panel.alpha_composite(art,(left+(right-left-art.width)//2,top+(bottom-top-art.height)//2))


def holiday_message(day,label):
    if 'NATALE IN ARRIVO' in label:
        days=(date(day.year,12,25)-day).days
        return f'NATALE TRA {days} GIORNI' if days!=1 else 'NATALE DOMANI'
    return label


def calendar_panel(day,label,rgb=(125,213,247)):
    width,height=820,294
    accent=(*rgb,255); ink=(246,249,250,255)
    panel=Image.new('RGBA',(width,height))
    # Vetro scuro sfumato e cornice sfaccettata, con una luce coordinata
    # alla fotografia. La decorazione festiva ha una propria area luminosa.
    shape=[(2,34),(34,2),(width-23,2),(width-2,23),(width-2,height-34),(width-34,height-2),(22,height-2),(2,height-22)]
    mask=Image.new('L',(width,height)); ImageDraw.Draw(mask).polygon(shape,fill=255)
    gradient=Image.new('RGBA',(width,height)); gd=ImageDraw.Draw(gradient)
    for x in range(width):
        ratio=x/(width-1)
        tint=0.07+0.07*ratio
        color=tuple(round(5*(1-tint)+channel*tint) for channel in rgb)
        gd.line((x,0,x,height),fill=(*color,round(227-39*ratio)))
    gradient.putalpha(ImageChops.multiply(gradient.getchannel('A'),mask))
    panel.alpha_composite(gradient)
    glow=Image.new('RGBA',(width,height)); gl=ImageDraw.Draw(glow)
    gl.ellipse((557,43,788,272),fill=(*rgb,65))
    glow=glow.filter(ImageFilter.GaussianBlur(38));glow.putalpha(ImageChops.multiply(glow.getchannel('A'),mask));panel.alpha_composite(glow)
    d=ImageDraw.Draw(panel)
    d.line(shape+[shape[0]],fill=(*rgb,160),width=2)
    d.line([(3,79),(3,34),(34,3),(225,3)],fill=accent,width=5)
    d.line([(width-205,height-3),(width-34,height-3),(width-3,height-34),(width-3,height-81)],fill=accent,width=5)
    d.line([(25,height-13),(465,height-13)],fill=(*rgb,100),width=1)
    d.line([(34,16),(228,16)],fill=(*rgb,75),width=1)
    # Titolo, giorno grande e mese/anno su una stessa griglia.
    d.text((29,27),'CALENDARIO TERRESTRE',font=font(23,True),fill=accent,anchor='lt')
    d.line((294,39,516,39),fill=(*rgb,110),width=2)
    fit_text(d,(26,60),f'{day.day:02d}',113,135,ink,True,anchor='lt')
    fit_text(d,(174,67),DAYS[day.weekday()],38,341,accent,True,anchor='lt')
    fit_text(d,(174,113),f'{MONTHS[day.month-1]} {day.year}',39,341,ink,True,anchor='lt')
    since=day.timetuple().tm_yday; total=(date(day.year+1,1,1)-date(day.year,1,1)).days
    d.line((30,177,518,177),fill=(*rgb,150),width=2)
    d.text((29,190),f'SETT. {day.isocalendar().week:02d}   /   GIORNO {since:03d} DI {total}',font=font(26),fill=accent,anchor='lt')
    if label:
        message=holiday_message(day,label)
        fit_text(d,(27,228),message,43,525,ink,True,anchor='lt')
    else:
        fit_text(d,(27,228),f'{total-since} GIORNI ALLA FINE DELL’ANNO',34,527,ink,True,anchor='lt')
    # Circonferenza orbitale calibrata sul progresso dell'anno, e immagine
    # illustrata della ricorrenza. I segmenti fanno da indicatore del calendario.
    cx,cy,r=680,145,116
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(*rgb,65),width=2)
    for angle in range(0,360,15):
        a=radians(angle-90); inner=r-6 if angle%45 else r-12
        d.line([(cx+inner*cos(a),cy+inner*sin(a)),(cx+r*cos(a),cy+r*sin(a))],fill=(*rgb,125),width=2)
    d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*since/total,fill=accent,width=3)
    if label:
        place_festive_art(panel,label,(558,21,802,267))
    else:
        percent=round(100*since/total)
        d.text((cx,116),f'{percent}%',font=font(56,True),fill=ink,anchor='mm')
        d.text((cx,170),'ANNO TRASCORSO',font=font(24,True),fill=accent,anchor='mm')
    return panel
