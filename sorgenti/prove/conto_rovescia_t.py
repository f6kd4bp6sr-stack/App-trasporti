import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Il conto alla rovescia in Oggi (festa.js, lo stesso in tutte le app). Regole (25/12/2026):
- i compleanni compaiono da 30 giorni prima: da 30 a 11 una riga sottile (senza gli anni), da 10 a 1 il riquadro blu con gli anni;
- Natale compare solo negli ultimi 10 giorni; vince sempre la festa più vicina; il giorno stesso niente conto (c'è «Rivedi la festa»).
Prima le regole, chieste a FM_FESTA con date finte e nomi inventati; poi le pagine vere: Oggi di Marco e due app di famiglia, chiaro e scuro."""
# una famiglia finta per le regole: chi nasce quando (MM-GG, anno) e come si chiama; chi non ha nome resta «Ingresso X» e non viene mostrato
FINTA = """(nas, nomi) => ({ nascite: () => nas, nome: k => nomi[k] || ('Ingresso ' + k.toUpperCase()) })"""
CONTO = "([nas, nomi, io, a, m, g]) => FM_FESTA.conto((" + FINTA + ")(nas, nomi), io, new Date(a, m - 1, g, 12))"
# contrasto vero (WCAG) fra le scritte della riga e il suo fondo, letto dalla pagina: serve a vedere che i colori del tema ci sono davvero
CONTRASTO = """() => { const el = document.querySelector('.fm-conto'); if (!el) return null;
  const lum = c => { const m = c.match(/[\\d.]+/g).map(Number), f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(m[0]) + .7152 * f(m[1]) + .0722 * f(m[2]); };
  const st = getComputedStyle(el), colori = st.backgroundImage.match(/rgba?\\([^)]+\\)/g) || [st.backgroundColor]; // una sfumatura: vale il punto dove si legge peggio
  const cr = (dei, b) => Math.min(...dei.map(a => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }));
  const fondo = colori.join(' '), col = s => getComputedStyle(el.querySelector(s)).color, r = el.getBoundingClientRect();
  return { fondo, lieve: el.classList.contains('lieve'), alto: Math.round(r.height), fuori: r.right > innerWidth + 1 || r.left < -1,
    titolo: cr(colori, col('.t b')), numero: cr(colori, col('.n b')), piccolo: cr(colori, col('.n small')), testo: el.innerText.replace(/\\s+/g, ' ').trim() }; }"""
def piatto(h):
    """il testo della riga senza i tag, con gli spazi rimessi in ordine"""
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h)).strip()
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        NOMI={'a':'Anna','b':'Bice','c':'Carlo','d':'Dario','e':'Elena'}
        conto=lambda nas,io,a,m,g: R.evaluate(CONTO,[nas,NOMI,io,a,m,g])
        C={'c':{'md':'04-02','anno':2015}}  # Carlo: 2 aprile 2015, nel 2027 compie 12 anni
        # ---- 1. compleanni: da 30 giorni prima; riga sottile fino a 11, riquadro grande da 10 ----
        h=await conto(C,'a',2027,3,2); atteso(h=='', '31 giorni prima non c\'è ancora niente: '+piatto(h))
        h=await conto(C,'a',2027,3,3); t=piatto(h)
        atteso('fm-conto lieve' in h and 'Compleanno di Carlo' in t and 'tra 30 giorni' in t, '30 giorni prima: riga sottile col nome e i giorni: '+t)
        atteso('compie' not in t and 'anni' not in t, 'la riga sottile non dice gli anni: '+t)
        h=await conto(C,'a',2027,3,22); t=piatto(h); atteso('fm-conto lieve' in h and 'tra 11 giorni' in t, '11 giorni prima: ancora la riga sottile: '+t)
        h=await conto(C,'a',2027,3,23); t=piatto(h)
        atteso('class="fm-conto"' in h and 'Compleanno di Carlo' in t and 'compie 12 anni' in t and 'tra 10 giorni' in t, '10 giorni prima: il riquadro grande con gli anni: '+t)
        h=await conto(C,'a',2027,4,1); t=piatto(h); atteso('class="fm-conto"' in h and 'domani' in t and 'compie 12 anni' in t, 'il giorno prima: «domani» nel riquadro grande: '+t)
        h=await conto(C,'a',2027,4,2); atteso(h=='', 'il giorno del compleanno niente conto (c\'è «Rivedi la festa»): '+piatto(h))
        # chi festeggia vede «Il tuo compleanno»
        h=await conto(C,'c',2027,3,8); t=piatto(h); atteso('fm-conto lieve' in h and 'Il tuo compleanno' in t and 'tra 25 giorni' in t and 'compirai' not in t, 'chi festeggia, 25 giorni prima: riga sottile «Il tuo compleanno»: '+t)
        h=await conto(C,'c',2027,3,30); t=piatto(h); atteso('class="fm-conto"' in h and 'Il tuo compleanno' in t and 'compirai 12 anni' in t and 'tra 3 giorni' in t, 'chi festeggia, 3 giorni prima: riquadro grande «compirai»: '+t)
        # due lo stesso giorno, visti da un terzo; chi non ha un nome non viene mostrato; un nome con dei segni resta testo
        h=await conto({'a':{'md':'04-02','anno':2000},'c':{'md':'04-02','anno':2015}},'b',2027,3,18); t=piatto(h)
        atteso('fm-conto lieve' in h and 'Compleanno di Anna e Carlo' in t and 'tra 15 giorni' in t, 'due compleanni lo stesso giorno: una riga sola con i due nomi: '+t)
        h=await conto({'f':{'md':'04-02','anno':2010}},'a',2027,3,28); atteso(h=='', 'chi non ha ancora un nome non compare: '+piatto(h))
        h=await R.evaluate(CONTO,[C,{'c':'<b>Zed'},'a',2027,3,10]); atteso('&lt;b&gt;Zed' in h and '<b>Zed' not in h, 'il nome resta testo, non diventa codice')
        # nato il 29 febbraio: negli anni normali si festeggia il 1° marzo, e il conto arriva lì
        h=await conto({'e':{'md':'02-29','anno':2004}},'a',2027,2,1); t=piatto(h); atteso('fm-conto lieve' in h and 'Compleanno di Elena' in t and 'tra 28 giorni' in t, '29 febbraio in un anno normale: si conta fino al 1° marzo: '+t)
        # ---- 2. Natale: solo negli ultimi 10 giorni ----
        h=await conto({},'a',2026,11,24); atteso(h=='', 'Natale a 30 giorni non compare: '+piatto(h))
        h=await conto({},'a',2026,12,13); atteso(h=='', 'Natale a 11 giorni non compare: '+piatto(h))
        h=await conto({},'a',2026,12,14); t=piatto(h); atteso('class="fm-conto"' in h and 'Natale' in t and 'tra 10 giorni' in t, 'Natale a 10 giorni: riquadro grande: '+t)
        h=await conto({},'a',2026,12,23); t=piatto(h); atteso('Natale' in t and 'domani' in t, 'il 23 dicembre: Natale domani: '+t)
        # ---- 3. vince la festa più vicina ----
        B={'b':{'md':'01-05','anno':2001}}  # Bice: 5 gennaio
        h=await conto(B,'a',2026,12,16); t=piatto(h); atteso('class="fm-conto"' in h and 'Natale' in t and 'tra 8 giorni' in t, 'Natale a 8 giorni e un compleanno a 20: si vede Natale: '+t)
        h=await conto(B,'a',2026,12,25); t=piatto(h); atteso('fm-conto lieve' in h and 'Compleanno di Bice' in t and 'tra 11 giorni' in t, 'il 25 dicembre: il compleanno a 11 giorni, riga sottile: '+t)
        h=await conto(B,'a',2026,12,26); t=piatto(h); atteso('class="fm-conto"' in h and 'compie 26 anni' in t and 'tra 10 giorni' in t, 'il 26 dicembre: lo stesso compleanno a 10 giorni, riquadro grande: '+t)
        h=await conto({'d':{'md':'12-20','anno':1999}},'a',2026,12,15); t=piatto(h); atteso('Compleanno di Dario' in t and 'tra 5 giorni' in t, 'compleanno a 5 giorni e Natale a 9: si vede il compleanno: '+t)
        # ---- 4. le pagine vere: un compleanno scritto da Regia, poi il calendario finto nelle pagine (10 marzo, 26 marzo, 2 aprile 2027) ----
        await R.evaluate("FM.impostaNome('a','Anna'); FM.impostaNome('c','Carlo'); FM.impostaCompleanno('c','2015-04-02'); FM.sync()"); await R.wait_for_timeout(1000)
        A,eA=await entra(b,R,'a'); await A.set_viewport_size({'width':393,'height':852})
        K,eK=await entra(b,R,'c'); await K.set_viewport_size({'width':393,'height':852})
        VIA= "document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"  # il riquadro #pop di Muoviti si nasconde, non si toglie: l'app lo usa
        async def oggi_di(p, marco):
            await p.evaluate(VIA)
            if marco: await p.click('#fmTab [data-t=oggi]')
            else: await p.evaluate("apri('casa')")
            await p.wait_for_timeout(600); return await p.evaluate(CONTRASTO)
        for nome,p,marco,mio in (('Marco',R,True,False),('app di Anna',A,False,False),('app di Carlo',K,False,True)):
            titolo='Il tuo compleanno' if mio else 'Compleanno di Carlo'
            await p.clock.set_fixed_time(datetime.datetime(2027,3,10,10,0)); await p.emulate_media(color_scheme='light'); c=await oggi_di(p,marco)
            atteso(bool(c) and c['lieve'] and titolo in c['testo'] and 'tra 23 giorni' in c['testo'] and 'anni' not in c['testo'], f'{nome}, 23 giorni prima: riga sottile in Oggi: '+str(c and c['testo']))
            atteso(bool(c) and not c['fuori'] and min(c['titolo'],c['numero'],c['piccolo'])>=4.5, f'{nome}, tema chiaro: la riga sottile si legge (contrasto almeno 4,5): '+str(c))
            chiaro=c and c['fondo']; alto_lieve=c and c['alto']
            await p.emulate_media(color_scheme='dark'); await p.wait_for_timeout(300); c=await oggi_di(p,marco)
            atteso(bool(c) and c['lieve'] and c['fondo']!=chiaro and min(c['titolo'],c['numero'],c['piccolo'])>=4.5, f'{nome}, tema scuro: la riga sottile cambia fondo e si legge: '+str(c))
            if nome=='app di Anna': await p.screenshot(path=os.path.join(TMP,'conto_lieve_scuro.png'))
            await p.emulate_media(color_scheme='light'); await p.wait_for_timeout(300)
            if nome=='app di Anna': await oggi_di(p,marco); await p.screenshot(path=os.path.join(TMP,'conto_lieve.png'))
            await p.clock.set_fixed_time(datetime.datetime(2027,3,26,10,0)); c=await oggi_di(p,marco)
            atteso(bool(c) and not c['lieve'] and titolo in c['testo'] and ('compirai 12 anni' if mio else 'compie 12 anni') in c['testo'] and 'tra 7 giorni' in c['testo'], f'{nome}, 7 giorni prima: il riquadro grande con gli anni: '+str(c and c['testo']))
            atteso(bool(c) and bool(alto_lieve) and alto_lieve<c['alto'] and min(c['titolo'],c['numero'],c['piccolo'])>=4.5, f'{nome}: la riga sottile è più bassa del riquadro grande ({alto_lieve} e {c and c["alto"]} px) e il riquadro si legge')
            if nome=='app di Anna': await p.screenshot(path=os.path.join(TMP,'conto_grande.png'))
            await p.clock.set_fixed_time(datetime.datetime(2027,4,2,10,0)); c=await oggi_di(p,marco)
            rivedi=await p.locator('[data-rivedi]' if marco else '[data-festa]').count()
            atteso(c is None and rivedi==1, f'{nome}, il giorno del compleanno: niente conto, c\'è «Rivedi la festa» ({rivedi})')
            await p.evaluate(VIA)
        print('errori',eR,eA,eK); await b.close()
asyncio.run(main())
