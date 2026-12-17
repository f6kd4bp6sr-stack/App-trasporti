import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Uso reale della Regia (17/12/2026): le correzioni nate dalla prova d'uso con tre collaudatori.
1. idee: la risposta di Marco si legge intera; il membro sa che Marco ha risposto (riquadro e pallino) finché non apre «Le mie idee»;
   il numero sulla linguetta «Richieste» si spegne subito; la risposta scritta si salva uscendo dal campo; il numero c'è anche nel menu ☰;
2. 🆘 «Chiamami» in cima alla Bacheca, con la nota; Oggi di Regia mette gli avvisi prima del conto di Natale;
3. un appuntamento di Bice solo per Carlo: Marco non è tra gli invitati e la Regia lo dice;
4. Turni in Regia: il disegno in alto è la settimana della persona scelta, non quella di Marco;
5. Collegamenti: un nome già usato da un altro non si salva; Moduli: i moduli nascosti non compaiono;
6. dopo «Rinnova lo spazio» il membro rimasto fuori lo legge in Oggi; plurali («1 idea», «1 presente»)."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,#pop').forEach(x=>x.hidden=true)"
async def menu(R, t, k):
    if await R.evaluate("document.getElementById('fmRegia').hidden"): await R.evaluate("document.querySelector('#fmTab button[data-t=oggi]').click()"); await R.wait_for_timeout(400)
    await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300)
    await R.evaluate("(s)=>document.querySelector(s).click()", f'#fmMenuV button[data-t="{t}"][data-k="{k}"]'); await R.wait_for_timeout(900); await R.evaluate(VIA)
async def giro(*pp):
    for p in pp: await p.evaluate("FM.sync()"); await p.wait_for_timeout(900)
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k, n in {'a': 'Anna', 'b': 'Bice', 'c': 'Carlo', 'd': 'Dario'}.items(): await R.fill(f'[data-nome={k}]', n)
        await R.wait_for_timeout(1200); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        # ---- 5. nomi doppi e moduli nascosti ----
        await R.fill('[data-nome=c]', 'bice'); await R.wait_for_timeout(500)
        avv = await R.evaluate("(document.querySelector('.fm-doppio')||{}).textContent||''")
        atteso('già il nome' in avv and await R.evaluate("FM.nome('c')") == 'Carlo', 'Collegamenti: «bice» per Carlo è già il nome di B: avviso e niente salvataggio: ' + avv)
        await R.fill('[data-nome=c]', 'Carlo'); await R.wait_for_timeout(500)
        atteso(await R.evaluate("document.querySelectorAll('.fm-doppio').length") == 0, 'tornato a un nome libero, l\'avviso sparisce')
        await menu(R, 'regia', 'ampliamenti'); await R.wait_for_timeout(1200)
        cat = await R.evaluate("(async()=>{try{return (await (await fetch('../family/moduli/catalogo.json')).json())}catch(e){return []}})()")
        nascosti = [m['nome'] for m in (cat if isinstance(cat, list) else cat.get('moduli', [])) if isinstance(m, dict) and m.get('nascosto')]
        testo = await R.inner_text('#fmCorpo')
        atteso(nascosti and not any(n in testo for n in nascosti), f'Moduli: i moduli nascosti ({nascosti}) non compaiono')
        atteso('☰ → Moduli' not in testo, 'Moduli: niente più rimando a una pagina che i membri non hanno')
        # ---- membri ----
        A, eA = await entra(b, R, 'a'); B, eB = await entra(b, R, 'b'); C, eC = await entra(b, R, 'c'); D, eD = await entra(b, R, 'd')
        # ---- 1. idee ----
        lunga = 'Sì, la facciamo: prima le ricette con le foto, poi la lista della spesa che si riempie da sola. Ci vorrà qualche settimana, ti aggiorno io quando è pronta.'
        await A.evaluate("FM.richiesta('Vorrei le ricette della nonna con le foto')"); await giro(A, R)
        await menu(R, 'regia', 'richieste')
        atteso(await R.evaluate("(document.querySelector('#fmChips [data-k=richieste] em')||{}).textContent") == '1', 'Regia: 1 sulla linguetta «Richieste»')
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300)
        atteso(await R.evaluate("(document.querySelector('#fmMenuV [data-k=richieste] .mnum')||{}).textContent") == '1', 'menu ☰: la voce «Richieste» porta il numero')
        await R.evaluate("document.querySelector('#fmMenu .mchiudi').click()"); await R.wait_for_timeout(300)
        await R.fill('[data-rr]', lunga); await R.click('[data-s=approvata]'); await R.wait_for_timeout(600)
        atteso(await R.evaluate("document.querySelectorAll('#fmChips [data-k=richieste] em').length") == 0, 'risposto: il numero sulla linguetta si spegne subito')
        await giro(R, A); await A.evaluate("apri('casa')"); await A.wait_for_timeout(700); await A.evaluate(VIA)
        atteso(await A.evaluate("FM.risposteNuove()") == 1 and 'Marco ti ha risposto' in await A.inner_text('#main'), 'Anna: in Oggi «Marco ti ha risposto»')
        atteso(await A.evaluate("novita()") >= 1, 'Anna: la risposta conta nel pallino dell\'icona')
        await A.evaluate("document.querySelector('[data-go=idee]').click()"); await A.wait_for_timeout(800)
        p = await A.evaluate("[...document.querySelectorAll('#main p')].map(x=>x.innerText).filter(t=>t.includes('Marco:'))")
        atteso(p and lunga in p[0] and await A.evaluate("(()=>{const x=[...document.querySelectorAll('#main p')].find(x=>x.innerText.includes('Marco:'));return x.scrollWidth<=x.clientWidth+1})()"), 'Anna: la risposta si legge intera, va a capo: ' + str(p)[:120])
        atteso(await A.evaluate("FM.risposteNuove()") == 0, 'aperte «Le mie idee», la risposta è letta')
        await A.evaluate("FM.richiesta('Un tasto per chiamare la nonna')"); await giro(A, R)
        await menu(R, 'regia', 'richieste')
        await R.fill('[data-rr]', 'Buona idea, ci penso'); await R.press('[data-rr]', 'Tab'); await R.wait_for_timeout(600)
        rr = await R.evaluate("FM.richieste().filter(x=>x.x.includes('nonna')&&x.x.includes('chiamare')).map(x=>x.ris&&x.ris.r)")
        atteso(rr == ['Buona idea, ci penso'], 'la risposta scritta si salva uscendo dal campo, senza toccare uno stato: ' + str(rr))
        # ---- 2. aiuto ----
        await B.evaluate("FM.checkin('aiuto','bus guasto a Moncalieri')"); await giro(B, R)
        await menu(R, 'regia', 'bacheca')
        primo = await R.evaluate("(()=>{const c=document.querySelector('#fmCorpo').firstElementChild;return [c.getAttribute('role'),c.innerText]})()")
        atteso(primo[0] == 'alert' and 'Bice chiede una chiamata' in primo[1] and 'bus guasto' in primo[1], 'Bacheca: l\'aiuto di Bice in cima, con la nota: ' + str(primo))
        atteso(await R.evaluate("FM.sosAttivi()") == 1, 'l\'aiuto conta nel pallino dell\'icona')
        await menu(R, 'oggi', 'oggi')
        ordine = await R.evaluate("(()=>{const t=document.querySelector('#fmCorpo').innerText;return [t.indexOf('chiede una chiamata'),t.search(/Natale|giorni/)]})()")
        atteso(ordine[0] >= 0 and (ordine[1] < 0 or ordine[0] < ordine[1]), 'Oggi di Regia: l\'aiuto prima del conto di Natale: ' + str(ordine))
        await B.evaluate("FM.checkin('arrivato','')"); await giro(B, R)
        # ---- 3. appuntamento di Bice solo per Carlo ----
        dom = await B.evaluate("(()=>{const d=new Date(Date.now()+3*864e5);d.setHours(18,0,0,0);return FM.iso(d)+'T18:00'})()")
        await B.evaluate(f"FM.nuovoEvento({{q:'{dom}',k:'festa',n:'Festa a sorpresa',per:['c']}})"); await giro(B, C, R)
        await menu(R, 'regia', 'calendario'); await R.wait_for_timeout(500)
        sch = await R.evaluate("(()=>{const e=[...document.querySelectorAll('#fmCorpo .ev')].find(x=>x.innerText.includes('Festa a sorpresa'));return e?e.innerText:''})()")
        atteso('non sei tra gli invitati' in sch and 'Marco' not in sch.split('da Bice')[-1], 'Calendario di tutti: la festa di Bice per Carlo dice che Marco non è invitato e non lo mette tra le risposte: ' + sch.replace('\n', ' | ')[:200])
        # ---- 3b. modificare un appuntamento: stesso id, le risposte restano ----
        q0 = await R.evaluate("(()=>{const d=new Date(Date.now()+5*864e5);return FM.iso(d)+'T20:00'})()")
        cid = await R.evaluate(f"FM.nuovoEvento({{q:'{q0}',k:'cena',n:'Pizza tutti insieme'}}).id"); await giro(R, A)
        await A.evaluate(f"FM.rispondiCena('{cid}','si','le birre')"); await giro(A, R)
        await menu(R, 'calendario', 'calendario'); await R.wait_for_timeout(500)
        await R.evaluate("(c)=>document.querySelector('[data-modev=\"'+c+'\"]').click()", cid); await R.wait_for_timeout(500)
        atteso(await R.input_value('#fmEn') == 'Pizza tutti insieme' and await R.input_value('#fmCq') == q0, 'Modifica: il modulo si apre già compilato')
        q1 = q0[:11] + '21:30'
        await R.fill('#fmCq', q1); await R.evaluate("document.querySelector('[data-a=nuovo]').click()"); await R.wait_for_timeout(600)
        evs = await R.evaluate(f"FM.eventi().filter(x=>x.n==='Pizza tutti insieme').map(x=>[x.id,x.q,!!x.m])")
        atteso(evs == [[cid, q1, True]], 'Modifica: stesso appuntamento con l\'ora nuova, niente doppioni: ' + str(evs))
        await giro(R, A); await A.evaluate("apri('calendario')"); await A.wait_for_timeout(700)
        sch = await A.evaluate("(()=>{const e=[...document.querySelectorAll('.ev')].find(x=>x.innerText.includes('Pizza tutti insieme'));return e?e.innerText:''})()")
        atteso('21:30' in sch and 'Cambiato' in sch and 'le birre' in sch, 'Anna: vede l\'ora nuova, «Cambiato», e la sua risposta è rimasta: ' + sch.replace('\n', ' | ')[:200])
        atteso(await A.evaluate("novita()") >= 1, 'Anna: l\'invito cambiato dopo la sua risposta conta come novità')
        # ---- 4. Turni: il disegno segue la persona scelta ----
        oggi = await D.evaluate("FM.iso(new Date())")
        await D.evaluate(f"FM.salvaModulo('turni',{{turni:{{'{oggi}':{{tipo:'lavoro',da:'22:00',a:'06:00'}}}},eventi:[]}})"); await giro(D, R)
        await menu(R, 'regia', 'turni'); await R.wait_for_timeout(1500)
        if await R.locator('[data-chi=d]').count(): await R.click('[data-chi=d]'); await R.wait_for_timeout(700)
        dis = await R.evaluate("(document.querySelector('#fmDis svg')||{}).outerHTML||''")
        atteso('la settimana di Dario' in dis and '>N<' in dis, 'Turni in Regia: in alto la settimana di Dario con la sua notte')
        # ---- 6. plurali e prossima cena ----
        await menu(R, 'regia', 'bacheca'); t = await R.inner_text('#fmCorpo')
        atteso(' 1 idee' not in t and ' 1 presenti' not in t, 'Bacheca: niente «1 idee» o «1 presenti»')
        # ---- 6. dopo il rinnovo dello spazio il membro rimasto fuori lo legge ----
        await C.evaluate("FM.stato.err='spazio di famiglia non trovato'; apri('casa')"); await C.wait_for_timeout(600)
        atteso('Family non è più collegata' in await C.inner_text('#main'), 'Carlo: «spazio non trovato» diventa un avviso in Oggi con cosa fare')
        for nome, e in (('Regia', eR), ('Anna', eA), ('Bice', eB), ('Carlo', eC), ('Dario', eD)): atteso(not e, f'{nome}: nessun errore in pagina: {e[:2]}')
        await b.close()
    print('FALLITI:', len(FALLITI))
asyncio.run(main())
