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
        atteso('inv-a.fmi' in G[gid] and G[gid]['inv-a.fmi']['content'].startswith('FMI.') and chiave not in G[gid]['inv-a.fmi']['content'], 'l\'invito sta nello spazio, cifrato')
        await R.click('[data-copia=a]'); await R.wait_for_timeout(300)
        # A si collega con il link
        A,eA=await entra(b,R,'a')
        atteso(await A.evaluate("FM.io()")=='a' and await A.evaluate("FM.stato.fase")=='ok', 'con il link l\'ingresso si collega: '+str(await A.evaluate("FM.stato.err")))
        atteso(not any(k.startswith('inv-a') for k in G[gid]), 'invito usato: cancellato dallo spazio')
        # lo stesso link una seconda volta (cronologia di Safari, icona vecchia): non apre più niente
        l1=await R.evaluate("FM.linkInstallazione('b')")
        X,eX=await ctx3(b); await X.goto('http://localhost:8766/family/b/'); await X.wait_for_timeout(800)
        await X.evaluate("c=>FM.collega(c,'b')", l1); await X.wait_for_timeout(800)
        X2,eX2=await ctx3(b); await X2.goto('http://localhost:8766/family/b/'); await X2.wait_for_timeout(800)
        err=await X2.evaluate("c=>FM.collega(c,'b').then(()=>'collegato',e=>e.message)", l1)
        atteso('già stato usato' in err and not await X2.evaluate("FM.cfg()"), 'link già usato: rifiutato con un messaggio chiaro ('+err+')')
        # un link nuovo sostituisce quello di prima
        v1=await R.evaluate("FM.linkInstallazione('c')"); v2=await R.evaluate("FM.linkInstallazione('c')")
        Y,eY=await ctx3(b); await Y.goto('http://localhost:8766/family/c/'); await Y.wait_for_timeout(800)
        err=await Y.evaluate("c=>FM.collega(c,'c').then(()=>'collegato',e=>e.message)", v1)
        atteso('già stato usato' in err, 'link sostituito da uno nuovo: il vecchio non vale ('+err+')')
        ok=await Y.evaluate("c=>FM.collega(c,'c').then(()=>'collegato',e=>e.message)", v2)
        atteso(ok=='collegato' and await Y.evaluate("FM.io()")=='c', 'il link nuovo funziona')
        # invito per un altro ingresso
        w=await R.evaluate("FM.linkInstallazione('d')")
        err=await A.evaluate("c=>FM.collega(c,'a').then(()=>'collegato',e=>e.message)", w)
        atteso('altro ingresso' in err and await A.evaluate("FM.io()")=='a', 'invito di un altro ingresso: rifiutato, il collegamento resta')
        # scaduto: tolto dallo spazio alla sincronizzazione successiva e rifiutato
        G[gid]['inv-e.fmi']={'content':'FMI.1000000000000.FM1.n.x.y'}
        await A.evaluate("FM.sync()"); await A.wait_for_timeout(800)
        atteso('inv-e.fmi' not in G[gid] and 'inv-d.fmi' in G[gid], 'invito scaduto: tolto dallo spazio; quello valido resta')
        # i codici completi delle versioni precedenti funzionano ancora
        Z,eZ=await ctx3(b); await Z.goto('http://localhost:8766/family/e/'); await Z.wait_for_timeout(800)
        vecchio=await R.evaluate("(()=>{const c=FM.cfg();return 'FM1:'+btoa(JSON.stringify({t:c.token,g:c.gist,k:c.key,c:'e'})).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'')})()")
        ok=await Z.evaluate("c=>FM.collega(c,'e').then(()=>'collegato',e=>e.message)", vecchio)
        atteso(ok=='collegato', 'codice FM1 di prima: funziona ancora ('+ok+')')
        print('errori', eR+eA+eX+eX2+eY+eZ)
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
