import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, base64
"""Link di installazione con invito monouso: nel link niente chiave GitHub né chiave di famiglia; usato una volta non apre più niente;
un link nuovo per la stessa lettera sostituisce il vecchio; scaduto si toglie dallo spazio; i vecchi codici FM1 valgono ancora."""
def dentro(link):
    s=link.split('FM2:')[1]; s+='='*(-len(s)%4); return base64.urlsafe_b64decode(s).decode()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        token=await R.evaluate("FM.cfg().token"); chiave=await R.evaluate("FM.cfg().key"); gid=await R.evaluate("FM.cfg().gist")
        # il link dalla pagina Collegamenti (QR, copia, codice a mano: lo stesso invito)
        await R.click('[data-qr=a]'); await R.wait_for_timeout(1200)
        link=await R.evaluate("document.querySelector('[data-out=a] .code').textContent")
        atteso(link.startswith('FM2:') and 'FM1:' not in link and token not in link and chiave not in link and token not in dentro(link) and chiave not in dentro(link), 'nel link solo l\'invito, senza chiave GitHub né chiave di famiglia')
        ga=json.loads(dentro(link))['g']; atteso(ga!=gid and list(G[ga])==['inv-a.fmi'] and G[ga]['inv-a.fmi']['content'].startswith('FMI.') and chiave not in G[ga]['inv-a.fmi']['content'], 'l\'invito sta in un gist tutto suo, cifrato')
        atteso(not any(k.startswith('inv-') for k in G[gid]), 'nello spazio di famiglia nessun invito')
        await R.click('[data-copia=a]'); await R.wait_for_timeout(300)
        # A si collega con il link
        A,eA=await entra(b,R,'a')
        atteso(await A.evaluate("FM.io()")=='a' and await A.evaluate("FM.stato.fase")=='ok', 'con il link l\'ingresso si collega: '+str(await A.evaluate("FM.stato.err")))
        atteso(ga not in G and gid in G, 'invito usato: il suo gist è cancellato per intero')
        # lo stesso link una seconda volta (cronologia di Safari, icona vecchia): non apre più niente
        l1=await R.evaluate("FM.linkInstallazione('b')")
        X,eX=await ctx3(b); await X.goto('http://localhost:8766/family/b/'); await X.wait_for_timeout(800)
        await X.evaluate("c=>FM.collega(c,'b')", l1); await X.wait_for_timeout(800)
        X2,eX2=await ctx3(b); await X2.goto('http://localhost:8766/family/b/'); await X2.wait_for_timeout(800)
        err=await X2.evaluate("c=>FM.collega(c,'b').then(()=>'collegato',e=>e.message)", l1)
        atteso('già stato usato' in err and not await X2.evaluate("FM.cfg()"), 'link già usato: rifiutato con un messaggio chiaro ('+err+')')
        # un link nuovo sostituisce quello di prima
        v1=await R.evaluate("FM.linkInstallazione('c')"); v2=await R.evaluate("FM.linkInstallazione('c')"); atteso(json.loads(dentro(v1))['g'] not in G and json.loads(dentro(v2))['g'] in G, 'il link nuovo cancella il gist di quello prima')
        Y,eY=await ctx3(b); await Y.goto('http://localhost:8766/family/c/'); await Y.wait_for_timeout(800)
        err=await Y.evaluate("c=>FM.collega(c,'c').then(()=>'collegato',e=>e.message)", v1)
        atteso('già stato usato' in err, 'link sostituito da uno nuovo: il vecchio non vale ('+err+')')
        ok=await Y.evaluate("c=>FM.collega(c,'c').then(()=>'collegato',e=>e.message)", v2)
        atteso(ok=='collegato' and await Y.evaluate("FM.io()")=='c', 'il link nuovo funziona')
        # invito per un altro ingresso
        w=await R.evaluate("FM.linkInstallazione('d')")
        err=await A.evaluate("c=>FM.collega(c,'a').then(()=>'collegato',e=>e.message)", w)
        atteso('altro ingresso' in err and await A.evaluate("FM.io()")=='a', 'invito di un altro ingresso: rifiutato, il collegamento resta')
        # scaduto: un link vero, ancora su GitHub, aperto quando i suoi 14 giorni sono quasi finiti e quando sono finiti
        for minuti,buono in ((14*1440-5,True),(14*1440+1,False)):
            s1=await R.evaluate("FM.linkInstallazione('f')"); T,eT=await ctx3(b); await T.context.add_init_script("(()=>{const d=Date.now.bind(Date);Date.now=()=>d()+%d})()"%(minuti*60000)); await T.goto('http://localhost:8766/family/f/'); await T.wait_for_timeout(800)
            err=await T.evaluate("c=>FM.collega(c,'f').then(()=>'collegato',e=>e.message)", s1); atteso((err=='collegato')==buono and bool(await T.evaluate("FM.cfg()"))==buono and ('scaduto' in err)!=buono, f'link aperto dopo {minuti} minuti: '+err)
        # tolto dallo spazio alla sincronizzazione successiva
        gd=json.loads(dentro(w))['g']; G['vecchio']={'inv-e.fmi':{'content':'FMI.1000000000000.FM1.n.x.y'}}; NOTE_G['vecchio']='fm inv e 1000000000000'; G['altro']={'x.txt':{'content':'non è un invito'}}; NOTE_G['altro']='appunti'
        await R.evaluate("Object.keys(localStorage).filter(k=>k.endsWith('invitiG')).forEach(k=>localStorage.removeItem(k))"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(800)
        atteso('vecchio' not in G and gd in G and 'altro' in G and gid in G, 'Regia toglie una volta al giorno gli inviti scaduti, e solo quelli')
        # inviti fatti con la versione di prima, dentro lo spazio: quelli scaduti si tolgono, quelli buoni funzionano ancora
        G[gid]['inv-d.fmi']=dict(G[gd]['inv-d.fmi']); G[gid]['inv-e.fmi']={'content':'FMI.1000000000000.FM1.n.x.y'}
        await A.evaluate("FM.sync()"); await A.wait_for_timeout(800)
        atteso('inv-e.fmi' not in G[gid] and 'inv-d.fmi' in G[gid], 'invito scaduto: tolto dallo spazio; quello valido resta')
        o=json.loads(dentro(w)); o['g']=gid; V,eV=await ctx3(b); await V.goto('http://localhost:8766/family/d/'); await V.wait_for_timeout(800)
        ok=await V.evaluate("c=>FM.collega(c,'d').then(()=>'collegato',e=>e.message)", 'FM2:'+base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('='))
        atteso(ok=='collegato' and 'inv-d.fmi' not in G[gid] and gid in G, 'un link della versione di prima funziona ancora, e lo spazio resta al suo posto ('+ok+')')
        # i codici completi delle versioni precedenti funzionano ancora
        Z,eZ=await ctx3(b); await Z.goto('http://localhost:8766/family/e/'); await Z.wait_for_timeout(800)
        vecchio=await R.evaluate("(()=>{const c=FM.cfg();return 'FM1:'+btoa(JSON.stringify({t:c.token,g:c.gist,k:c.key,c:'e'})).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'')})()")
        ok=await Z.evaluate("c=>FM.collega(c,'e').then(()=>'collegato',e=>e.message)", vecchio)
        atteso(ok=='collegato', 'codice FM1 di prima: funziona ancora ('+ok+')')
        print('errori', eR+eA+eX+eX2+eY+eZ)
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
