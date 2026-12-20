"""Verifica della lettura (11/12/2026): per ogni scritta visibile calcola il contrasto col fondo che ha davvero sotto.
Non è una prova (non finisce per _t): la usano sfondi_t.py e le fotografie. Come funziona:
  1. raccoglie le scritte visibili (nodi di testo) con colore, corpo e i fondi colorati dei contenitori, dal più esterno al più vicino;
  2. fotografa la pagina tenendo solo lo sfondo (velo di pagina, foto o tinta), col contenuto nascosto;
  3. per ogni scritta prende i punti dello sfondo che ha sotto, ci stende sopra i fondi dei contenitori (senza contare la sfocatura
     del vetro, che aiuta: è il caso peggiore) e calcola il contrasto (regola WCAG: 4,5 per le scritte normali, 3 per le grandi)."""
import io
from PIL import Image as _I
_RACCOGLI = r"""(radici)=>{const out=[],vw=innerWidth,vh=innerHeight;
 const col=s=>{let m=/rgba?\(([^)]+)\)/.exec(s);if(m){const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(parseFloat);return [p[0],p[1],p[2],p.length>3?p[3]:1]}
   m=/color\(srgb ([^)]+)\)/.exec(s);if(m){const p=m[1].split(/[ \/]+/).filter(Boolean).map(parseFloat);return [p[0]*255,p[1]*255,p[2]*255,p.length>3?p[3]:1]}return null};
 const emoji=/^[\s\p{Extended_Pictographic}\p{Emoji_Presentation}️‍‹›·•–—\-+−✕×]*$/u;
 for(const sel of radici){const R=document.querySelector(sel);if(!R)continue;const w=document.createTreeWalker(R,NodeFilter.SHOW_TEXT);let n;
  while(n=w.nextNode()){const t=n.nodeValue.replace(/\s+/g,' ').trim();if(t.length<2||emoji.test(t))continue;const e=n.parentElement;if(!e)continue;const cs=getComputedStyle(e);
   if(cs.visibility==='hidden'||cs.display==='none'||+cs.opacity===0)continue;const r=document.createRange();r.selectNodeContents(n);const b=r.getBoundingClientRect();
   if(b.width<4||b.height<4||b.bottom<2||b.top>vh-2||b.right<2||b.left>vw-2)continue;
   let nasc=false,fondi=[],sfum=false,op=1;for(let a=e;a&&a!==document.documentElement;a=a.parentElement){const s=getComputedStyle(a);if(s.visibility==='hidden'||s.display==='none'){nasc=true;break}
     op*=+s.opacity;const c=col(s.backgroundColor);if(c&&c[3]>0)fondi.unshift(c);if(s.backgroundImage&&s.backgroundImage!=='none'&&/gradient/.test(s.backgroundImage)){sfum=true;
       const g=[...s.backgroundImage.matchAll(/rgba?\([^)]+\)|color\(srgb [^)]+\)/g)].map(x=>col(x[0])).filter(Boolean);if(g.length&&(!c||c[3]===0)){const o=g.filter(x=>x[3]>.5);if(o.length)fondi.unshift(o[0])}}
     if(a===R)break}
   if(nasc||op<.05)continue;const c=col(cs.webkitTextFillColor&&cs.webkitTextFillColor!=='currentcolor'?cs.webkitTextFillColor:cs.color)||col(cs.color);if(!c||c[3]<.05)continue;
   // coperto da qualcos'altro (barra in basso, testata)? si guarda il punto di mezzo
   const mx=Math.min(vw-1,Math.max(0,b.left+b.width/2)),my=Math.min(vh-1,Math.max(0,b.top+b.height/2)),top=document.elementFromPoint(mx,my);if(top&&!(top===e||e.contains(top)||top.contains(e)))continue;
   out.push({t:t.slice(0,40),x:b.left,y:b.top,w:b.width,h:b.height,c,fondi,px:parseFloat(cs.fontSize),peso:+cs.fontWeight||400,op,sfum,dove:(e.closest('[class]')||e).className.toString().slice(0,40)})}}
 return out}"""
def _lum(c):
    v=[]
    for x in c[:3]:
        x=x/255; v.append(x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4)
    return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]
def _sopra(sotto, sopra):
    a=sopra[3]; return [sopra[i]*a+sotto[i]*(1-a) for i in range(3)]
def contrasto(a,b):
    la,lb=_lum(a),_lum(b); return (max(la,lb)+0.05)/(min(la,lb)+0.05)
async def leggibile(page, radici=('#main','header'), fondo=('#fmSf','#caCampo','#sfondo','#mvSf'), minimo=4.5, grande=3.0, dettagli=False):
    """Restituisce (scritte misurate, elenco delle scritte sotto la soglia: [contrasto, testo, dove])."""
    voci=await page.evaluate(_RACCOGLI, list(radici))
    # solo lo sfondo: tutto il resto invisibile (resta al suo posto, la pagina non si muove)
    await page.add_style_tag(content="body>*"+"".join(f":not({f})" for f in fondo)+"{visibility:hidden!important}#fmRegia>*:not(#fmSf):not(#caCampo){visibility:hidden!important}#fmRegia{visibility:visible!important}")
    st=await page.query_selector('style:last-of-type'); png=await page.screenshot(); await page.evaluate("document.head.lastElementChild.remove()")
    im=_I.open(io.BytesIO(png)).convert('RGB'); W,H=im.size; vp=page.viewport_size; k=W/vp['width']
    male=[]
    for v in voci:
        punti=[]
        for fx in (0.08,0.3,0.5,0.7,0.92):
            for fy in (0.2,0.5,0.8):
                x=int(min(W-1,max(0,(v['x']+v['w']*fx)*k))); y=int(min(H-1,max(0,(v['y']+v['h']*fy)*k))); punti.append(im.getpixel((x,y)))
        peggio=99
        for p in set(punti):
            f=list(p)
            for c in v['fondi']: f=_sopra(f,c)
            t=_sopra(f,v['c']); peggio=min(peggio,contrasto(t,f))
        soglia=grande if (v['px']>=24 or (v['px']>=18.5 and v['peso']>=700)) else minimo
        if peggio<soglia: male.append([round(peggio,2),v['t'],v['dove'],round(v['px'])]+([[round(x) for x in v['c'][:3]]+[round(v['c'][3],2)],[[round(x) for x in f[:3]]+[round(f[3],2)] for f in v['fondi']]] if dettagli else []))
    return len(voci), sorted(male)
