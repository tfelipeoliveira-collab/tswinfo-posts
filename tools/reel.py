"""Reel animado padrão da TSW Info (1080x1920, 30fps).
Uso: python3 tools/reel.py config.json saida.mp4 [--frames t1,t2,...]  (mesmo json do arte.py)
"""
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
G='/usr/share/fonts/truetype/google-fonts/'
def F(n,s): return ImageFont.truetype(G+n,s)
BLUE=(59,62,155); GREEN=(151,207,51); INK=(30,32,60); GREY=(100,104,130); SOFT=(240,241,250)
HERE=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
W,H,FPS,DUR=1080,1920,30,12.0
def ease(p): p=max(0,min(1,p)); return 1-(1-p)**3
logo=Image.open(os.path.join(HERE,'..','assets','logo.png')); lw=400
logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
fT='Poppins-Bold.ttf'
title=cfg['titulo']; ts=124
tmp=ImageDraw.Draw(Image.new('RGB',(10,10)))
while ts>70 and max(tmp.textlength(l,font=F(fT,ts)) for l in title)>930: ts-=4
FT=F(fT,ts); FTAG=F(fT,34); FSUB=F('Poppins-Medium.ttf',46); FW=F(fT,46); FA=F('Poppins-Regular.ttf',34)
items=cfg.get('itens',[])[:3]; FI=[]
for it in items:
    s=42
    while tmp.textlength(it,font=F('Poppins-Medium.ttf',s))>860: s-=2
    FI.append(F('Poppins-Medium.ttf',s))
selo=cfg.get('selo','DIAGNÓSTICO GRÁTIS'); ss=66
while tmp.textlength(selo,font=F(fT,ss))>820: ss-=2
FS=F(fT,ss)
def layer_text(base,xy,text,font,fill,t,t0,dur=0.5,dy=40):
    p=ease((t-t0)/dur)
    if p<=0: return
    L=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    d.text((xy[0],xy[1]+(1-p)*dy),text,font=font,fill=fill+(int(255*p),))
    base.alpha_composite(L)
def frame(t):
    im=Image.new('RGBA',(W,H),(255,255,255,255)); d=ImageDraw.Draw(im)
    r=330+20*math.sin(t*1.2); d.ellipse([900-r,180-r,900+r,180+r],fill=SOFT+(255,))
    d.ellipse([-160,1700,260,2120],fill=SOFT+(255,))
    p=ease(t/0.6)
    if p>0:
        lg=logo.copy(); a=lg.getchannel('A').point(lambda v:int(v*p)); lg.putalpha(a)
        im.alpha_composite(lg,(80,int(240+(1-p)*-30)))
    y=490
    pw=ease((t-0.5)/0.5); d.rectangle([80,y,80+int(100*pw),y+8],fill=GREEN)
    layer_text(im,(80,y+22),cfg.get('tag','Assistência técnica').upper(),FTAG,GREEN,t,0.6)
    y=570
    for i,l in enumerate(title):
        layer_text(im,(76,y),l,FT,BLUE,t,0.8+0.2*i,0.55,60); y+=int(ts*1.15)
    y+=30
    if cfg.get('subtitulo'): layer_text(im,(80,y),cfg['subtitulo'],FSUB,GREY,t,2.2); y+=100
    for i,it in enumerate(items):
        t0=3.3+0.7*i; p=ease((t-t0)/0.4)
        if p>0:
            rr=12*p; d.ellipse([92-rr,y+26-rr,92+rr,y+26+rr],fill=GREEN)
        layer_text(im,(126,y),it,FI[i],INK,t,t0,0.5,0); y+=76
    # selo
    by=y+50; p=ease((t-5.8)/0.5)
    if p>0:
        pulse=1+0.025*math.sin((t-6.3)*4) if t>6.3 else 1
        s=(0.85+0.15*p)*pulse; cx,cy=540,by+68; w2,h2=460*s,68*s
        L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.rounded_rectangle([cx-w2,cy-h2,cx+w2,cy+h2],radius=int(30*s),fill=GREEN+(int(255*p),))
        im.alpha_composite(L)
        layer_text(im,(cx-tmp.textlength(selo,font=FS)/2,cy-ss*0.72),selo,FS,BLUE,t,5.8,0.5,0)
    # rodapé
    p=ease((t-7.2)/0.6)
    if p>0:
        fy=by+190; off=int((1-p)*120)
        L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.rounded_rectangle([60,fy+off,1020,fy+170+off],radius=30,fill=BLUE+(int(255*p),))
        dl.text((100,fy+28+off),"WhatsApp (11) 94731-0730",font=FW,fill=(255,255,255,int(255*p)))
        dl.text((100,fy+96+off),"Rua Salem Bechara, 185 · Centro de Osasco",font=FA,fill=(210,212,240,int(255*p)))
        im.alpha_composite(L)
    return im.convert('RGB')
if '--frames' in sys.argv:
    for s in sys.argv[sys.argv.index('--frames')+1].split(','):
        frame(float(s)).save(f"{out}_{s}.png")
    sys.exit()
tmpout=out+'.tmp.mp4'
pr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
  '-c:a','aac','-b:a','128k','-movflags','+faststart',tmpout],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): pr.stdin.write(frame(i/FPS).tobytes())
pr.stdin.close()
if pr.wait()==0: os.replace(tmpout,out)
