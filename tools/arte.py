"""Gera a arte padrão da TSW Info (1080x1350).
Uso: python3 tools/arte.py config.json saida.png
config.json: {"tag": "ASSISTÊNCIA TÉCNICA", "titulo": ["linha1","linha2"], "subtitulo": "...",
              "itens": ["...","..."], "selo": "DIAGNÓSTICO GRÁTIS"}
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
G='/usr/share/fonts/truetype/google-fonts/'
def F(n,s): return ImageFont.truetype(G+n,s)
BLUE=(59,62,155); GREEN=(151,207,51); INK=(30,32,60); GREY=(100,104,130); BG=(255,255,255); SOFT=(240,241,250)
HERE=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(sys.argv[1],encoding='utf-8'))
W,H=1080,1350
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.ellipse([720,-260,1340,360],fill=SOFT)
logo=Image.open(os.path.join(HERE,'..','assets','logo.png')); lw=330; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
im.paste(logo,(80,70),logo)
y=70+logo.height+50
d.rectangle([80,y,170,y+8],fill=GREEN); y+=24
d.text((80,y),cfg.get('tag','ASSISTÊNCIA TÉCNICA').upper(),font=F('Poppins-Bold.ttf',30),fill=GREEN); y+=70
# título: reduz fonte até caber
lines=cfg['titulo']; size=108
while size>60 and max(d.textlength(l,font=F('Poppins-Bold.ttf',size)) for l in lines)>920: size-=4
for l in lines:
    d.text((76,y),l,font=F('Poppins-Bold.ttf',size),fill=BLUE); y+=int(size*1.14)
y+=20
if cfg.get('subtitulo'):
    d.text((80,y),cfg['subtitulo'],font=F('Poppins-Medium.ttf',42),fill=GREY); y+=95
for it in cfg.get('itens',[]):
    fs=38
    while d.textlength(it,font=F('Poppins-Medium.ttf',fs))>860: fs-=2
    d.ellipse([80,y+14,104,y+38],fill=GREEN)
    d.text((126,y),it,font=F('Poppins-Medium.ttf',fs),fill=INK); y+=70
selo=cfg.get('selo','DIAGNÓSTICO GRÁTIS')
by=max(y+30,1010)
d.rounded_rectangle([80,by,1000,by+124],radius=28,fill=GREEN)
fs=62
while d.textlength(selo,font=F('Poppins-Bold.ttf',fs))>860: fs-=2
f=F('Poppins-Bold.ttf',fs); tw=d.textlength(selo,font=f)
d.text(((1080-tw)/2,by+62),selo,font=f,fill=BLUE,anchor='lm')
d.rectangle([0,1180,W,H],fill=BLUE)
d.text((80,1205),"WhatsApp (11) 94731-0730",font=F('Poppins-Bold.ttf',40),fill=(255,255,255))
d.text((80,1262),"Rua Salem Bechara, 185 · Centro de Osasco",font=F('Poppins-Regular.ttf',32),fill=(210,212,240))
im.save(sys.argv[2])
