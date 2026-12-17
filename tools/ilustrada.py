"""Arte ilustrada padrão da TSW Info: post (1080x1350 .png) ou reel (1080x1920, 12 s .mp4).
Uso: python3 tools/ilustrada.py posts/X.json posts/X.svg posts/X.png
     python3 tools/ilustrada.py posts/X.json posts/X.svg posts/X.mp4
     python3 tools/ilustrada.py posts/X.json posts/X.svg /tmp/prev --frames 1.5,4,11.5   (prévia do reel)
json: {"tag","titulo":[2 linhas curtas],"subtitulo","itens":[até 2, curtos],"selo"}
svg: desenho do tema, fundo transparente, <svg viewBox="0 0 1080 700">. Vai sobre o painel azul.
  - Deixe livre x<450 entre y=100 e y=490 (é onde entra o texto). Desenho principal em x 480..1070.
  - Estilo: contorno escuro #1E203C, círculo verde #97CF33 atrás, objeto grande e com emoção. Exemplo: posts/2026-12-17.svg
  - Sem logotipo da Apple, personagens conhecidos ou arte de terceiros.
Precisa de playwright/chromium, ffmpeg e fonte Poppins.
"""
import base64, html, json, os, subprocess, sys
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(sys.argv[1],encoding='utf-8')); scene=open(sys.argv[2],encoding='utf-8').read(); out=sys.argv[3]
frames=sys.argv[sys.argv.index('--frames')+1].split(',') if '--frames' in sys.argv else None
reel=bool(frames) or out.endswith('.mp4')
H=1920 if reel else 1350
# posições: logo, título, painel, cena, selo, contato
L,T,P,S,B,C=(150,360,660,690,1410,1535) if reel else (50,212,495,470,1170,1280)
logo=base64.b64encode(open(os.path.join(HERE,'..','assets','logo.png'),'rb').read()).decode()
e=html.escape
tit=''.join(f'<div class="l a" data-t="{.5+.2*i}"><span>{e(l)}</span></div>' for i,l in enumerate(cfg['titulo']))
its=''.join(f'<p class="i a" data-t="{3.2+.8*i}">{e(x)}</p>' for i,x in enumerate(cfg.get('itens',[])[:2]))
page=f'''<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:{H}px;position:relative;overflow:hidden;background:#fff;font-family:Poppins}}
body>*{{position:absolute}}.l{{font-weight:700;color:#3B3E9B;line-height:1.09;white-space:nowrap}}
#x{{left:70px;top:{S+165}px;width:385px;color:#fff}}#x .s{{font-size:37px;font-weight:600;line-height:1.35;margin-bottom:26px}}.i{{font-size:30px;font-weight:500;line-height:1.35;color:#DFE1FA;margin-bottom:14px}}
#b{{left:70px;top:{B}px;width:940px;height:92px;border-radius:24px;background:#97CF33;color:#2C2F80;font-weight:700;font-size:52px;text-align:center;line-height:94px}}
#c{{left:0;width:1080px;top:{C}px;text-align:center;color:#fff;font-weight:600;font-size:28px}}</style>
<img class="a" data-t="0" src="data:image/png;base64,{logo}" style="left:70px;top:{L}px;width:270px">
<div id="t" style="left:66px;top:{T}px;font-size:104px">{tit}</div>
<svg style="left:0;top:0" width="1080" height="{H}"><defs><linearGradient id="pnl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4C50C4"/><stop offset="1" stop-color="#2C2F80"/></linearGradient></defs>
<path d="M0 {P+65} Q540 {P-55} 1080 {P+45} V{H} H0Z" fill="url(#pnl)"/></svg>
<div id="sc" style="left:0;top:{S}px;width:1080px;height:700px">{scene}</div>
<div id="x"><p class="s a" data-t="2.4">{e(cfg.get('subtitulo',''))}</p>{its}</div>
<div id="b">{e(cfg.get('selo','DIAGNÓSTICO GRÁTIS'))}</div>
<div id="c">WhatsApp (11) 94731-0730 · Rua Salem Bechara, 185 · Osasco</div>
<script>
const $=q=>document.querySelector(q), E=p=>1-Math.pow(1-Math.max(0,Math.min(1,p)),3);
let f=104; while(f>60&&Math.max(...[...document.querySelectorAll('.l span')].map(x=>x.offsetWidth))>940){{f-=2;$('#t').style.fontSize=f+'px'}}
const v=$('#sc svg'); v.setAttribute('width',1080); v.setAttribute('height',700); v.style.overflow='visible';
function seek(t){{
 document.querySelectorAll('.a').forEach(x=>{{const p=E((t-x.dataset.t)/.5);x.style.opacity=p;x.style.transform=`translateY(${{(1-p)*40}}px)`}});
 let p=E((t-1.1)/.8); $('#sc').style.opacity=p; $('#sc').style.transform=`translateY(${{(1-p)*160+Math.sin(t*2.6)*9*p}}px)`;
 p=E((t-5.2)/.5); $('#b').style.opacity=p; $('#b').style.transform=`scale(${{(.85+.15*p)*(1+(t>5.8?.022*Math.sin((t-5.8)*4):0))}})`;
 $('#c').style.opacity=E((t-6.2)/.6);
}}</script>'''
with sync_playwright() as pw:
    br=pw.chromium.launch(); g=br.new_page(viewport={'width':1080,'height':H}); g.set_content(page); g.evaluate('document.fonts.ready')
    if not reel: g.screenshot(path=out)
    elif frames:
        for s in frames: g.evaluate(f'seek({float(s)})'); g.screenshot(path=f'{out}_{s}.png')
    else:
        tmp=out+'.tmp.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-vf','scale=out_range=tv,format=yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
        for i in range(360): g.evaluate(f'seek({i/30})'); ff.stdin.write(g.screenshot(type='jpeg',quality=95))
        ff.stdin.close()
        if ff.wait(): sys.exit('ffmpeg falhou')
        os.replace(tmp,out)
    br.close()
