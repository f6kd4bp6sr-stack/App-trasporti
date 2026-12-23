import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Regia › Collegamenti › «🧹 Riparti da zero» (23/12/2026): una lettera già usata torna «non collegato» e la consegna riparte pulita. Spariscono i suoi dati, anche
dagli altri telefoni; il telefono di prima si svuota e non li rimanda; restano nome, moduli e lettera scelti da Regia. Le altre app non cambiano."""
ST = "k=>document.querySelector('#fmCorpo [data-qr='+k+']').closest('.card').querySelector('small').innerText"
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.set_viewport_size({'width': 402, 'height': 874})
        VIA = "document.querySelectorAll('#pop').forEach(x=>x.hidden=true);document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove())"
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('a','Anna'); FM.impostaNome('b','Bice'); FM.impostaNome('c','Carlo'); FM.salvaLettera('a','Cara Anna'); FM.sync()"); await R.wait_for_timeout(1200)
        A, eA = await entra(b, R, 'a', linee=[{'lin': '4', 'pal': paline_di('4')}]); C, eC = await entra(b, R, 'c')
        await A.evaluate("FM.profilo({nome:'Annina'}); FM.nuovoEvento({id:'evA',k:'cena',n:'Cena vecchia',q:'2027-01-14T20:00',d:'da noi',per:'tutti'}); FM.sync()"); await A.wait_for_timeout(1200)
        await C.evaluate("FM.nuovoEvento({id:'evC',k:'cena',n:'Cena di Carlo',q:'2027-01-15T20:00',d:'da noi',per:'tutti'}); FM.sync()"); await C.wait_for_timeout(1200)
        for X in (R, C, A): await X.evaluate("FM.sync()"); await X.wait_for_timeout(900)
        gid = await R.evaluate("FM.cfg().gist"); mod0 = await R.evaluate("FM.mio().moduli.a"); vecchi = {k: dict(v) for k, v in G[gid].items() if k.startswith('a.')}
        atteso(len(vecchi) == 3 and 'Cena vecchia' in await C.evaluate("JSON.stringify(FM.tutti().a||{})"), 'prima: l\'app di a è collegata e gli altri vedono la sua cena')
        await R.evaluate(VIA); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(700)
        atteso(await R.locator('[data-azzera=a]').count() == 1 and await R.locator('[data-azzera=b]').count() == 0, 'il tasto c\'è solo per chi è già stato collegato')
        # ---- 1. si azzera ----
        await R.click('[data-azzera=a]'); await R.wait_for_timeout(2200)
        atteso((await R.evaluate(ST, 'a')) == 'non collegato' and 'collegato ·' in await R.evaluate(ST, 'c') and 'Fatto' in await R.inner_text('[data-azz=a]'), 'dopo: a «non collegato», c resta collegato: ' + await R.evaluate(ST, 'a'))
        await R.locator('[data-qr=a]').scroll_into_view_if_needed(); await R.screenshot(path=os.path.join(TMP, 'riparti.png'))
        atteso(not any(k.startswith('a.') for k in G[gid]) and {'c.fm', 'r.fm'} <= set(G[gid]), 'dallo spazio spariscono solo i file di a')
        atteso(await R.evaluate("FM.nome('a')") == 'Anna' and await R.evaluate("FM.mio().moduli.a") == mod0 and await R.evaluate("FM.lettera('a')") is not None, 'restano nome, moduli e lettera scelti da Regia')
        # ---- 2. un telefono con la versione di prima rimanda i suoi file: non valgono per nessuno ----
        G[gid].update({k: dict(v) for k, v in vecchi.items()})
        for X in (C, R): await X.evaluate("FM.sync()"); await X.wait_for_timeout(1100)
        atteso(await R.evaluate("!FM.tutti().a && !FM.mio().chiavi.a && !FM.stato.nuoveChiavi.a") and await C.evaluate("!FM.tutti().a"), 'i file vecchi rimessi nello spazio sono ignorati, da Regia e dagli altri')
        # ---- 3. link nuovo su un telefono nuovo: riparte vuoto, e si collega da solo senza chiavi da accettare ----
        N, eN = await entra(b, R, 'a'); await N.evaluate("FM.sync()"); await N.wait_for_timeout(900)
        for X in (R, C, N): await X.evaluate("FM.sync()"); await X.wait_for_timeout(1000)
        m = await N.evaluate("[FM.io(),FM.stato.fase,FM.stato.altroTelefono,FM.mio().cene.length,FM.mio().prof.nome||'',(FM.mio().prof.linee||[]).length,FM.nome('a')]")
        atteso(m == ['a', 'ok', False, 0, '', 0, 'Anna'], 'il telefono nuovo è collegato e vuoto: ' + str(m))
        atteso('collegato ·' in await R.evaluate(ST, 'a') and await R.locator('[data-accchiave=a]').count() == 0, 'Regia lo vede collegato, senza chiavi da accettare')
        atteso(await C.evaluate("!!FM.tutti().a && !JSON.stringify(FM.tutti().a).includes('Cena vecchia')") and 'Cena di Carlo' in await C.evaluate("JSON.stringify(FM.mio().cene)"), 'per gli altri c\'è l\'app nuova di a; i dati di c sono intatti')
        # ---- 4. il telefono di prima si apre: si svuota, torna al benvenuto e non tocca lo spazio ----
        dopo = G[gid]['a.fm']['content']; await A.evaluate("FM.sync()"); await A.wait_for_timeout(2600)
        atteso(await A.evaluate("!FM.cfg() && !FM.mio().cene.length && !(FM.mio().prof||{}).nome") and G[gid]['a.fm']['content'] == dopo, 'il telefono di prima si è svuotato e non ha riscritto niente')
        await A.reload(); await A.wait_for_timeout(1200); atteso(not await A.evaluate("FM.cfg()") and await A.evaluate("pagina!==undefined && !document.querySelector('#nav [data-k=casa]')?.offsetWidth"), 'riaperto resta al benvenuto (nemmeno la seconda copia lo ricollega): ' + (await A.inner_text('body'))[:80].replace('\n', ' '))
        # ---- 5. si può azzerare ancora, e lo stesso telefono con un link nuovo riparte vuoto ----
        await N.evaluate("FM.nuovoEvento({id:'evN',k:'cena',n:'Nuova',q:'2027-01-16T20:00',d:'x',per:'tutti'}); FM.sync()"); await N.wait_for_timeout(900); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        await R.evaluate("FM.azzeraIngresso('a')"); await R.wait_for_timeout(1200); l2 = await R.evaluate("FM.linkInstallazione('a')")
        await N.evaluate("c=>FM.collega(c,'a')", l2); await N.wait_for_timeout(1200); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        atteso(await N.evaluate("FM.mio().cene.length") == 0 and await N.evaluate("FM.stato.fase") == 'ok' and await R.evaluate("!!FM.tutti().a && FM.tutti().a.cene.length===0 && !FM.stato.nuoveChiavi.a"), 'azzerata due volte: lo stesso telefono col link nuovo riparte vuoto')
        print('errori', eR + eA + eC + eN); await b.close()
asyncio.run(main())
