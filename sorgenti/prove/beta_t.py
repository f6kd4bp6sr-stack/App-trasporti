import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Correzioni del beta test (12/12/2026): la casella dei messaggi si svuota all'invio anche se il cursore resta dentro; le pagine
affiancate non scorrono in verticale; nell'Agenda di coppia il giro di «chi se ne occupa» passa da tutte le scelte e gli impegni
oltre i 30 giorni restano in vista; «Cambia» non cancella la palina; niente linee doppie; «🆘 Chiamami» in evidenza in Oggi."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        A, eA = await entra(b, R, 'a'); await A.evaluate(VIA)
        # ---- Messaggi: dopo l'invio la casella è vuota (il cursore resta nella casella, come su iPhone) ----
        await A.evaluate("apri('messaggi')"); await A.wait_for_timeout(600)
        await A.focus('#fmTxt'); await A.keyboard.type('Arrivo alle otto'); await A.wait_for_timeout(200)
        await A.evaluate("document.querySelector('[data-a=invia]').click()"); await A.wait_for_timeout(500)
        atteso(await A.evaluate("document.querySelector('#fmTxt').value") == '', 'la casella è vuota dopo l\'invio')
        atteso(await A.evaluate("FM.messaggi().filter(m=>m.x==='Arrivo alle otto').length") == 1, 'il messaggio è partito una volta sola')
        # ---- pagine affiancate: niente scorrimento verticale dentro ----
        await A.evaluate("apri('calendario')"); await A.wait_for_timeout(600)
        atteso(await A.evaluate("getComputedStyle(document.querySelector('.calp')).overflowY") == 'hidden', 'le pagine affiancate non scorrono in verticale')
        # ---- Agenda di coppia: il giro completo ----
        await A.evaluate("apriAmpliamento('noi','agenda')"); await A.wait_for_timeout(700)
        await A.evaluate("document.querySelector('#agX').value='Visita'; document.querySelector('#agC').value='a'; document.querySelector('[data-a=add]').click()"); await A.wait_for_timeout(300)
        giro = []
        for _ in range(4):
            await A.evaluate("document.querySelector('[data-chi]').click()"); await A.wait_for_timeout(150)
            giro.append(await A.evaluate("document.querySelector('[data-chi]').textContent"))
        atteso(len(set(giro)) == 4 and 'da decidere' in giro, 'chi se ne occupa: il giro tocca tutte e quattro le scelte ' + str(giro))
        await A.evaluate("document.querySelector('#agX').value='Vacanza'; document.querySelector('#agD').value='2027-03-10'; document.querySelector('[data-a=add]').click()"); await A.wait_for_timeout(300)
        atteso('Vacanza' in await A.evaluate("document.querySelector('main').textContent") and 'Più avanti' in await A.evaluate("document.querySelector('main').textContent"), 'un impegno oltre i 30 giorni resta in vista')
        # ---- B: Cambia non cancella la palina; niente linee doppie ----
        B, eB = await entra(b, R, 'b', linee=['4']); await B.evaluate(VIA); await B.evaluate("apri('trasporti')"); await B.wait_for_timeout(800)
        await B.evaluate("document.querySelector('[data-pal=\"0-0\"]').value='597'; document.querySelector('[data-salva=\"0-0\"]').click()"); await B.wait_for_timeout(600)
        await B.evaluate("document.querySelector('[data-cambia=\"0-0\"]').click()"); await B.wait_for_timeout(300)
        atteso(await B.evaluate("linee()[0].pal[0]") == '597', 'toccato Cambia, la palina di prima c\'è ancora')
        await B.evaluate("document.querySelector('[data-nocambia]').click()"); await B.wait_for_timeout(300)
        atteso(await B.evaluate("!!document.querySelector('[data-cambia=\"0-0\"]')") and await B.evaluate("linee()[0].pal[0]") == '597', 'Annulla tiene la palina')
        await B.evaluate("document.querySelector('#nuovaL').value='4'; document.querySelector('[data-a=linea]').click()"); await B.wait_for_timeout(400)
        atteso(await B.evaluate("linee().length") == 1, 'la linea già presente non si aggiunge due volte')
        # ---- Chiamami: in evidenza nell'Oggi di Regia ----
        await B.evaluate("FM.checkin('aiuto','')"); await B.wait_for_timeout(200)
        for X in (B, R): await X.evaluate("FM.sync()"); await X.wait_for_timeout(800)
        atteso('chiede una chiamata' in await R.evaluate("FM.promemoriaHtml()"), 'il Chiamami di Bice è in evidenza da Marco')
        atteso('chiede una chiamata' not in await B.evaluate("FM.promemoriaHtml()"), 'chi l\'ha mandato non lo vede come avviso')
        # ---- due telefoni sulla stessa lettera: il secondo è avvisato, Regia pure; accettato il nuovo, è avvisato il vecchio ----
        for X in (A, R): await X.evaluate("FM.sync()"); await X.wait_for_timeout(800)
        A2, eA2 = await entra(b, R, 'a'); await A2.evaluate(VIA)
        await A2.evaluate("FM.invia('dal secondo telefono')")
        for X in (A2, R, A2, R, A): await X.evaluate("FM.sync()"); await X.wait_for_timeout(900)
        atteso(await A2.evaluate("FM.stato.altroTelefono") is True, 'il secondo telefono sa di non essere riconosciuto')
        atteso('non è riconosciuto' in await A2.evaluate("FM.promemoriaHtml()"), 'e lo dice in Oggi')
        atteso(not await A.evaluate("FM.stato.altroTelefono"), 'il primo telefono resta quello buono')
        atteso('telefono nuovo da accettare' in await R.evaluate("FM.promemoriaHtml()"), 'Regia è avvisata in Oggi')
        atteso(await R.evaluate("FM.messaggi().filter(m=>m.x==='dal secondo telefono').length") == 0, 'il messaggio del telefono non riconosciuto non è accettato')
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(500)
        await R.evaluate("document.querySelector('[data-accchiave=a]').click()"); await R.wait_for_timeout(1500)
        for X in (A2, R, A, A2, R, A): await X.evaluate("FM.sync()"); await X.wait_for_timeout(900)
        atteso(not await A2.evaluate("FM.stato.altroTelefono"), 'accettato: il telefono nuovo è riconosciuto')
        atteso(await A.evaluate("FM.stato.altroTelefono") is True, 'e il vecchio sa di non valere più')
        atteso(await R.evaluate("FM.messaggi().filter(m=>m.x==='dal secondo telefono').length") == 1, 'il messaggio del telefono nuovo arriva')
        atteso('telefono nuovo da accettare' not in await R.evaluate("FM.promemoriaHtml()"), 'l\'avviso di Regia sparisce')
        print('errori', eR + eA + eB + eA2)
        atteso(not (eR + eA + eB + eA2), 'nessun errore di pagina')
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
