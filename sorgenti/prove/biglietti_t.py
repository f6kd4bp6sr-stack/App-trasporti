import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Le lettere di Natale sono state consegnate su carta e la funzione è stata tolta (25/12/2026). Qui si controlla che sia tolta davvero:
in Regia non c'è più la pagina «Biglietti»; sul telefono di Regia le bozze, le firme e le canzoni scelte si cancellano da sole; dal file
di Regia nello spazio di famiglia sparisce la voce delle lettere consegnate nell'app; nelle app personali non ci sono più la busta,
«La tua lettera» e «Rileggila»; la pagina di stampa non si pubblica più. Resta la pagina della festa, per i QR già stampati (festa_natale_t).
Quello che la versione di prima può aver lasciato qui si mette a mano, con nomi e testi inventati."""
LETT = "Cara Bice, questa lettera era stata consegnata nell'app."
# legge un file dello spazio di famiglia con la chiave di famiglia, nella pagina: la stessa forma che scrive il motore (FM1.z|n.iv.dati)
LEGGI = """async ([s,k])=>{const u=x=>Uint8Array.from(atob(x.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)),p=s.split('.');
  const ch=await crypto.subtle.importKey('raw',u(k),'AES-GCM',false,['decrypt']);let b=new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv:u(p[2])},ch,u(p[3])));
  if(p[1]==='z')b=new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  return JSON.parse(new TextDecoder().decode(b))}"""
VIA = "document.querySelectorAll('.benv,.fm-festa,#pop').forEach(x=>x.hidden=true)"
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('a','Anna'); FM.impostaNome('b','Bice')")
        gid=await R.evaluate("FM.cfg().gist"); chiave=await R.evaluate("FM.cfg().key")
        file_r=lambda: R.evaluate(LEGGI,[G[gid]['r.fm']['content'],chiave])
        # ---- 1. nello spazio di famiglia: una lettera consegnata nell'app, dentro il file di Regia, come la scriveva la versione di prima ----
        await R.evaluate("x=>{FM.mio().lettere={b:{x:x,f:'papà',t:Date.now(),ok:true}}; FM.impostaNome('c','Carlo'); return FM.sync()}", LETT); await R.wait_for_timeout(600)
        atteso(((await file_r()).get('lettere') or {}).get('b',{}).get('x')==LETT, 'preparazione: nel file di Regia c\'è una lettera consegnata nell\'app')
        # l'app di quella persona, aperta per la prima volta: «Come funziona», senza busta; la lettera non resta nemmeno nella memoria del telefono
        E,eE=await entra(b,R,'b',guida=True); await E.set_viewport_size({'width':393,'height':852}); await E.wait_for_timeout(1500)
        t=await E.inner_text('#main')
        atteso(not await E.evaluate("!!document.querySelector('.fm-busta')") and await E.evaluate("pagina")=='guida' and 'Come funziona la tua app' in t, 'app personale: alla prima apertura c\'è «Come funziona», senza la busta')
        atteso('La tua lettera' not in t and LETT[:22] not in t and await E.locator('.g-lett,[data-g=busta]').count()==0, 'app personale: in «Come funziona» non c\'è «La tua lettera»')
        atteso(await E.evaluate("(FM.tutti().r||{}).lettere===undefined") and LETT[:22] not in (await E.evaluate("localStorage.getItem('fm-b-tutti')||''")), 'app personale: la lettera rimasta nel file di Regia non viene tenuta sul telefono')
        await E.evaluate("document.querySelector('[data-g=casa]').click()"); await E.wait_for_timeout(700); await E.evaluate(VIA)
        atteso(await E.evaluate("pagina")=='casa' and await E.locator('[data-lettera]').count()==0 and 'lettera di Natale' not in await E.inner_text('#main'), 'app personale: in Oggi non c\'è «La lettera di Natale»')
        # ---- 2. sul telefono di Regia: bozze, firme e canzoni della versione di prima, e «Biglietti» ricordata come ultima pagina aperta ----
        await R.evaluate("""()=>{localStorage.setItem('fm-r-lettB',JSON.stringify({a:'Cara Anna, bozza di prova.',b:'Cara Bice, bozza di prova.'}));
          localStorage.setItem('fm-r-lettF',JSON.stringify({a:'nome'})); localStorage.setItem('fm-r-lettM',JSON.stringify({b:1})); localStorage.setItem('fm-sub-regia','biglietti')}""")
        atteso('"lettere"' in await R.evaluate("localStorage.getItem('fm-r-mio')"), 'preparazione: la lettera consegnata è anche nella memoria del telefono di Regia')
        prima=await R.evaluate("Object.keys(localStorage)")
        await R.reload(); await R.wait_for_timeout(2000); await R.evaluate(VIA); await R.evaluate("FM.sync()"); await R.wait_for_timeout(600)
        dopo=await R.evaluate("Object.keys(localStorage)"); sparite=sorted(k for k in prima if k not in dopo); print('voci sparite dal telefono di Regia:', sparite)
        atteso(sparite==['fm-r-lettB','fm-r-lettF','fm-r-lettM'], 'telefono di Regia: alla riapertura spariscono bozze, firme e canzoni delle lettere, e nient\'altro: '+str(sparite))
        atteso(await R.evaluate("FM.mio().lettere===undefined") and '"lettere"' not in await R.evaluate("localStorage.getItem('fm-r-mio')"), 'telefono di Regia: la lettera consegnata non è più nella sua memoria')
        f=await file_r(); atteso('lettere' not in f and (f.get('nomi') or {}).get('b')=='Bice' and (f.get('nomi') or {}).get('c')=='Carlo', 'spazio di famiglia: il file di Regia è riscritto senza le lettere; i nomi ci sono ancora')
        # ---- 3. Regia: la pagina non c'è più, né nel menu né tra le linguette; chi l'aveva aperta per ultima ritrova la prima pagina ----
        await R.evaluate("document.querySelector('#fmCorpo [data-go=regia]').click()"); await R.wait_for_timeout(800)
        tit=await R.inner_text('#fmTit'); voci=await R.evaluate("[...document.querySelectorAll('#fmChips [data-k]')].map(x=>x.dataset.k)"); print('Regia si apre su:', tit, '| linguette:', voci)
        atteso(tit=='Regia · Bacheca' and await R.evaluate("document.getElementById('fmCorpo').innerText.trim().length")>20, 'Regia: con «Biglietti» ricordata come ultima pagina si apre la Bacheca')
        atteso('biglietti' not in voci and {'bacheca','stat','collega','festa'}<=set(voci), 'Regia: tra le linguette non c\'è più «Biglietti»; le altre restano')
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); menu=await R.evaluate("[...document.querySelectorAll('#fmMenuV [data-k]')].map(x=>x.dataset.k)")
        atteso('biglietti' not in menu and {'collega','festa','stat'}<=set(menu), 'Regia: nel menu non c\'è più «Biglietti»; le altre voci restano')
        resti=await R.evaluate("['lettera','salvaLettera','consegnaLettera','mostraLettera','linkFesta','linkStampa','firmaFesta','canzoneFesta','impostaCanzoneFesta'].filter(k=>k in FM).concat('biglietti' in FM.ui?['ui.biglietti']:[])")
        atteso(resti==[], 'il motore non ha più le funzioni delle lettere: '+str(resti))
        # ---- 4. la pagina di stampa non si pubblica più; quella della festa (i QR già stampati) sì ----
        st=await R.evaluate("Promise.all(['../stampa/','../stampa/index.html','../festa/'].map(u=>fetch(u).then(r=>r.status)))")
        atteso(st==[404,404,200], 'la pagina di stampa non c\'è più, quella della festa sì: '+str(st))
        print('errori',eR,eE); await b.close()
asyncio.run(main())
