import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi, «? Come si usa»: un telefono disegnato che risponde ai tocchi spiega la chat in sei argomenti; l'ultimo, «Limiti», dice che cosa la chat non fa (26/12/2026: solo testo, 300 messaggi a testa, nessun avviso, pallino sull'icona). Seguendo la manina si arriva sempre in fondo, le parole
sono quelle della chat vera, e non parte e non si salva niente. Si apre solo toccando «?» nella chat (mai da solo), e c'è in Regia → Moduli anche col modulo spento."""
ARG = ['scrivi', 'spunte', 'tocca', 'decidi', 'nuovi', 'limiti']
ORA = """() => { const g = document.querySelector('.gd'); if (!g || !g.offsetHeight) return null; const p = x => x.replace(/\\s+/g, ' ').trim(), q = g.querySelectorAll('.gd-qui'), t = g.querySelector('.gd-tel');
  return { arg: g.querySelector('[data-gt][aria-selected=true]').dataset.gt, dice: p(g.querySelector('.gd-di').innerText), qui: q.length ? p(q[0].innerText || q[0].getAttribute('aria-label')) : '', quanti: q.length, alto: Math.round(t.getBoundingClientRect().height * 10) / 10,
    tel: p(t.innerText), mio: [...t.querySelectorAll('.gd-b.mio')].map(b => p(b.innerText)).join(' | '), tasti: [...t.querySelectorAll('button')].map(b => p(b.innerText)) }; }"""
CAMBIA = "d => { const g = document.querySelector('.gd'); return !!g.querySelector('.gd-qui') || g.querySelector('.gd-di').innerText.replace(/\\s+/g, ' ').trim() !== d; }"
TASTI = "s => [...document.querySelectorAll(s)].filter(b => b.offsetWidth).map(b => b.innerText.replace(/\\s+/g, ' ').trim())"
async def segui(P, k):
    """un argomento dall'inizio alla fine toccando sempre dove sta la manina; quando non c'è, si aspetta il passo che va avanti da solo (🕓 → ✓)"""
    await P.click(f'.gd [data-gt={k}]'); v = [await P.evaluate(ORA)]
    for _ in range(14):
        if v[-1]['qui']: await P.click('.gd .gd-qui')
        elif not await finche(P, CAMBIA, v[-1]['dice'], 2200): break
        await P.wait_for_timeout(40); v.append(await P.evaluate(ORA))
    return v
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        # 1. Regia → Moduli: col modulo ancora spento per tutti il disegno c'è già, si prova e non assegna niente; resta aperto se nel frattempo si dà un modulo
        global CON_MESSAGGI; CON_MESSAGGI = False
        R, eR = await regia(b, nomi={'b': 'Bice', 'c': 'Carlo'}); B, eB = await persona(b, R, 'b'); await allinea(B, R)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(700)
        atteso(await R.locator('.gd').count() == 0 and await R.locator('#fmCorpo [data-usa]').count() == 1, 'in Moduli c\'è un solo tasto «Come si usa», e il disegno parte chiuso')
        await R.click('#fmCorpo [data-usa]'); await R.wait_for_timeout(200); s = await R.evaluate(ORA); atteso(s and s['arg'] == 'scrivi' and s['qui'], f'toccato, il disegno si apre dal primo argomento: {s}')
        v = await segui(R, 'spunte'); atteso(not v[-1]['qui'] and len(v) > 3, 'il disegno funziona anche in Regia')
        atteso(await R.evaluate("FM.CODICI.filter(k => k !== 'r' && FM.moduliAttivi(k).includes('messaggi')).length") == 0, 'provandolo non si assegna niente')
        await R.click('#fmCorpo [data-mod=messaggi][data-per=b]'); await R.wait_for_timeout(300); s2 = await R.evaluate(ORA)
        atteso(s2 and s2['arg'] == 'spunte' and s2['dice'] == v[-1]['dice'], f'dato il modulo, la pagina si riscrive e il disegno resta dov\'era: {s2 and s2["dice"]}')
        await R.click('#fmCorpo [data-usa]'); await R.wait_for_timeout(150); atteso(await R.evaluate(ORA) is None, 'un altro tocco lo richiude')

        # 2. la chat ancora vuota: il disegno non compare da solo, la casella è pronta; si apre col «?»
        await allinea(R, B); await chat(B); atteso(await B.evaluate(ORA) is None, 'chat vuota: il disegno non compare da solo')
        atteso(await B.locator('#fmTxt').is_visible() and 'Ancora nessun messaggio' in await B.inner_text('.thread') and await B.get_by_role('button', name='Come si usa').count() == 1, 'chat vuota: la casella è pronta, e c\'è il tasto «?»')
        await B.click('[data-a=usa]'); await B.wait_for_timeout(200); s = await B.evaluate(ORA); atteso(s and s['arg'] == 'scrivi', f'toccato «?», il disegno parte dal primo argomento: {s and s["arg"]}')
        await allinea(B); PARTITI = []; B.on('request', lambda r: PARTITI.append(r.method) if 'api.github.com' in r.url and r.method != 'GET' else None); prima = await B.evaluate("() => JSON.stringify(FM.mio())")
        storia = {k: await segui(B, k) for k in ARG}

        # 3. ogni argomento: seguendo la manina si arriva in fondo; a ogni tocco la frase cambia, e il telefono non cambia mai altezza (la pagina non salta)
        for k, v in storia.items():
            print(f'{k}: ' + ' → '.join(x['dice'] for x in v)); fr = [x['dice'] for x in v]
            atteso(3 <= len(v) <= 12 and not v[-1]['qui'] and all(x['arg'] == k for x in v), f'{k}: si arriva in fondo in {len(v) - 1} passi'); atteso(all(p != q for p, q in zip(fr, fr[1:])) and all(20 < len(x) < 88 for x in fr), f'{k}: a ogni passo una frase nuova e corta')
            atteso(all(x['quanti'] <= 1 for x in v), f'{k}: la manina è una sola'); atteso(all(x['qui'] in x['tasti'] for x in v if x['qui']), f'{k}: la manina sta su un tasto del telefono')
        alti = {x['alto'] for v in storia.values() for x in v}; atteso(len(alti) == 1, f'il telefono disegnato è sempre alto uguale: {sorted(alti)}')
        tel = {k: [x['tel'] for x in v] for k, v in storia.items()}
        atteso(tel['scrivi'][-1].count('👍 Ok') >= 2 and tel['scrivi'][-1].count('✓') == 1 and any('🕓' in x for x in tel['scrivi']), f'scrivi: il messaggio parte (🕓) e arriva (✓): {tel["scrivi"][-1]}')
        sp = [next(z for z in ('🕓 in attesa della rete', '✓✓ 1/3', '✓✓ 2/3', '✓✓', '✓', '') if z in x['mio']) for x in storia['spunte']]; atteso([x for i, x in enumerate(sp) if not i or x != sp[i - 1]] == ['🕓 in attesa della rete', '✓', '✓✓ 1/3', '✓✓ 2/3', '✓✓'], f'spunte: una dopo l\'altra: {sp}')
        az = [x for x in tel['tocca'] if 'Rispondi' in x]; atteso(any('Modifica' not in x and 'Elimina' not in x for x in az) and any('Modifica' in x and 'Elimina' in x for x in az) and 'modificato' in tel['tocca'][-1], 'tocca: su quello di un altro si risponde, il proprio si corregge anche')
        atteso('Manca' in tel['decidi'][0] and any('Hanno risposto tutti' in x for x in tel['decidi']) and tel['decidi'][-1].startswith('📌 Deciso:'), f'decidi: chi manca, poi deciso e in alto: {tel["decidi"][-1]}')
        atteso('Nuovi messaggi' not in tel['nuovi'][0] and any('Nuovi messaggi' in x and '↓ 2 nuovi' in x for x in tel['nuovi']) and storia['nuovi'][0]['qui'].endswith('3') and '↓' not in tel['nuovi'][-1], f'nuovi: dal numero al primo non letto, poi in fondo: {tel["nuovi"][-1]}')
        fl = ' | '.join(x['dice'] for x in storia['limiti'][1:]); atteso(all(p in fl for p in ('niente foto, video o vocali', 'restano gli ultimi 300', 'spariscono per tutti', 'app chiusa non arriva niente', 'Impostazioni', 'non cambia da solo')), f'limiti: le quattro cose sono dette chiare: {fl}')
        atteso(all(p in tel['limiti'][0] for p in ('Solo testo', '300 messaggi a testa', 'Nessun avviso', "Pallino sull'icona")) and len(storia['limiti']) == 5, f'limiti: quattro riquadri da toccare uno dopo l\'altro: {tel["limiti"][0]}')
        voce = await B.evaluate("() => [...document.querySelectorAll('.gd .gd-tel .gd-li button')].map(b => (b.getAttribute('aria-label') || [...b.childNodes].filter(n => !(n.nodeType === 1 && n.getAttribute('aria-hidden') === 'true')).map(n => n.textContent).join(' ')).replace(/\\s+/g, ' ').trim())")
        atteso(voce == ['Solo testo', '300 messaggi a testa', 'Nessun avviso', "Pallino sull'icona"], f'limiti: a chi ascolta lo schermo ogni riquadro dice quello che si legge, il 300 compreso: {voce}')
        await B.click('.gd [data-gt=scrivi]'); await B.click('.gd .gd-qui'); await B.click('.gd [data-ga=capo]'); s = await B.evaluate(ORA); atteso(s['dice'] == storia['scrivi'][0]['dice'], '«Da capo» ricomincia l\'argomento')

        # «Avanti ›» accompagna da un argomento al seguente, nell'ordine dei tasti in alto; dopo l'ultimo non c'è più
        await B.click('.gd [data-gt=scrivi]'); passati = ['scrivi']
        for _ in range(8):
            if not await B.locator('.gd [data-ga=avanti]').is_visible(): break
            await B.click('.gd [data-ga=avanti]'); passati.append((await B.evaluate(ORA))['arg'])
        atteso(passati == ARG, f'«Avanti» passa per tutti gli argomenti: {passati}')

        # 4. si può toccare anche altro, in qualunque ordine: niente si blocca e la frase c'è sempre
        for k in ARG:
            await B.click(f'.gd [data-gt={k}]'); n = 0
            for giro in range(26):
                q = await B.evaluate("i => { const t = [...document.querySelectorAll('.gd-tel button:not(:disabled)')]; if (!t.length) return 0; t[(i * 7 + 3) % t.length].click(); return t.length; }", giro); s = await B.evaluate(ORA); n += bool(s and s['dice'] and s['quanti'] <= 1 and s['alto'] in alti)
            atteso(n == 26, f'{k}: 26 tocchi a caso, sempre tutto in ordine: {n}')

        # 5. è un esempio: niente mandato, niente salvato, la casella vera resta com'era
        await B.wait_for_timeout(1200); atteso(await B.evaluate("() => JSON.stringify(FM.mio())") == prima and not PARTITI and await B.evaluate("FM.messaggi().length") == 0 and await B.evaluate("document.querySelector('#fmTxt').value") == '', f'il disegno non manda e non salva niente: {PARTITI}')
        # con la tastiera (o VoiceOver) si resta sul disegno, sul prossimo tasto da toccare
        await B.click('.gd [data-gt=scrivi]'); await B.click('.gd [data-ga=capo]'); await B.focus('.gd .gd-qui'); await B.keyboard.press('Enter'); await B.wait_for_timeout(60); atteso(await B.evaluate("document.activeElement.classList.contains('gd-qui')") and (await B.evaluate(ORA))['qui'] == '➤', 'dopo un tocco dalla tastiera si è già sul tasto seguente')
        await B.click('[data-a=usa]'); await B.fill('#fmTxt', 'Primo messaggio!'); await B.click('[data-a=invia]'); await B.wait_for_timeout(500); atteso(await B.evaluate(ORA) is None and 'Primo messaggio!' in await B.inner_text('.thread') and await B.locator('[data-a=usa]').is_visible(), 'mandato il primo messaggio c\'è la chat, col tasto «Come si usa»')

        # 6. dalla chat: «? Come si usa» apre il disegno al posto dei messaggi e della casella; tornando la bozza c'è ancora
        await R.evaluate("() => { FM.assegnaModuli('c', ['messaggi']); FM.invia('Ciao Bice'); return FM.sync(); }"); await allinea(B); await B.fill('#fmTxt', 'sto scriv'); await B.click('[data-a=usa]'); await B.wait_for_timeout(250)
        atteso((await B.evaluate(ORA) or {}).get('arg') and not await B.locator('.thread').is_visible() and not await B.locator('#fmTxt').is_visible() and 'Torna ai messaggi' in await B.inner_text('[data-a=usa]'), 'il disegno prende il posto della chat, col tasto per tornare')
        atteso('Marco' in (await B.get_attribute('.ch-chi', 'aria-label') or '') and await B.locator('.ch-chi').is_visible(), 'in alto resta chi legge la chat')
        await B.click('[data-a=usa]'); await B.wait_for_timeout(300); s = [await B.evaluate(ORA), await B.input_value('#fmTxt'), await B.evaluate(DOVE, 'Ciao Bice')]; atteso(s[0] is None and s[1] == 'sto scriv' and bene(s[2], 2), f'tornando ci sono i messaggi e quello che si stava scrivendo: {s}')
        await B.click('[data-a=usa]'); await B.wait_for_timeout(150); await R.evaluate("() => { FM.invia('Arrivato mentre leggi le istruzioni'); return FM.sync(); }"); await allinea(B); atteso(await B.evaluate("FM.nonLetti()") == 1, 'con le istruzioni aperte un messaggio nuovo resta da leggere')
        await chat(B); atteso(await B.evaluate(ORA) is None and await B.evaluate("FM.nonLetti()") == 0, 'riaprendo «Messaggi» si torna alla chat')

        # con un messaggio fissato in alto il tasto è solo «?» (ma VoiceOver lo legge); aperto il disegno, il fissato lascia il posto a chi legge e al tasto per tornare
        await B.evaluate("() => { FM.fissa(FM.messaggi().find(m => m.x === 'Ciao Bice').id); return FM.sync(); }"); await chat(B); atteso(await B.locator('.ch-fis').is_visible() and await B.get_by_role('button', name='Come si usa').count() == 1, 'col messaggio fissato il tasto «?» ha ancora un nome')
        await B.click('[data-a=usa]'); await B.wait_for_timeout(250); atteso(await B.evaluate("() => { const t = document.querySelector('.ch-usa span'); return t.innerText + ' ' + (t.offsetWidth > 60); }") == 'Torna ai messaggi true' and await B.locator('.chat-h').is_visible() and not await B.locator('.ch-fis').is_visible(), 'e nel disegno si legge «Torna ai messaggi», coi tondi di chi legge')
        await B.click('[data-a=usa]'); await B.wait_for_timeout(250); atteso(await B.locator('.ch-fis').is_visible(), 'tornando c\'è di nuovo il fissato')

        # 7. le parole dei tasti sono quelle della chat vera: se di là cambiano, il disegno va cambiato
        await B.fill('#fmTxt', ''); await stacca(B); await manda(B, 'senza rete'); vero = await B.evaluate(SEGNO, 'senza rete'); await riattacca(B); atteso(vero in tel['spunte'][0], f'l\'attesa della rete si legge uguale: {vero}')
        veri = set(await B.evaluate(TASTI, '.rapidi button, .compose button')); await B.evaluate(TOCCA, 'senza rete'); await B.wait_for_timeout(150); veri |= set(await B.evaluate(TASTI, '.azz button')); await B.evaluate("() => { FM.proponi({ k: 'cena', q: FM.iso(new Date(Date.now() + 1728e5)) + 'T20:00' }); }"); await B.wait_for_timeout(500); veri |= set(await B.evaluate(TASTI, '.carta button'))
        finti = {t for v in storia.values() for x in v for t in x['tasti']}; uguali = {'👍 Ok', '✅ Ci sono', '⏰ Faccio tardi', '➤', '❤️', '👍', '😂', '😮', '🙏', '↩︎ Rispondi', '📌 In alto', '✏️ Modifica', '🗑 Elimina', '✓ Ci sono', '? Forse', '✗ No', '📌 Deciso: metti in alto', '🍝 Proponi', '📊 Sondaggio'}
        atteso(uguali <= veri, f'tasti della chat vera cambiati: {uguali - veri}'); atteso(uguali <= finti, f'nel disegno mancano: {uguali - finti}')

        # 8. le promesse del disegno e della chat sono vere: un messaggio in attesa parte da solo, ma con l'app aperta; un messaggio in alto lascia il posto a quello seguente
        await B.click('[data-a=usa]'); await B.click('.gd [data-gt=spunte]'); n = (await B.evaluate(ORA))['dice']; await B.click('[data-a=usa]'); atteso('app aperta' in n, f'il disegno dice che l\'app deve essere aperta: {n!r}')
        await stacca(B); await manda(B, 'un altro senza rete')
        try: await B.wait_for_function("() => document.querySelector('.ch-rete').innerText.trim()", timeout=5000) # la riga si ridisegna subito dopo l'invio: su un computer carico può arrivare un attimo dopo
        except Exception: pass
        t = [await B.evaluate("() => [...document.querySelectorAll('.sp.att')].pop().title"), await B.inner_text('.ch-rete')]; await riattacca(B); await allinea(B); atteso('app aperta' in t[0] and "apri l'app" in t[1], f'lo dice anche la chat: {t}')
        await B.click('[data-a=usa]'); await B.click('.gd [data-gt=tocca]'); await B.click('.gd [data-ga=capo]'); await B.click('.gd .gd-tel [data-ga=anna]'); await B.click('.gd .gd-tel [data-ga=fissa]'); n = (await B.evaluate(ORA))['dice']; await B.click('[data-a=usa]'); atteso('un altro' in n and '✕' in n, f'in alto ce n\'è uno solo: {n!r}')

        # i limiti detti nel disegno sono veri: di ognuno restano gli ultimi 300 messaggi (i più vecchi non li ha più nessuno), e nella chat non si allega niente
        await B.evaluate("() => { for (let i = 0; i < 303; i++) FM.invia('riga ' + i); return FM.sync(); }"); await B.wait_for_timeout(300); await allinea(R)
        n = [await B.evaluate("() => FM.mio().msgs.length"), await R.evaluate("() => { const m = FM.messaggi().filter(x => x.da === 'b'); return [m.length, m.some(x => x.x === 'riga 2'), m.some(x => x.x === 'riga 302')]; }")]
        atteso(n == [300, [300, False, True]], f'300 a testa: scritti 303 di fila ne restano 300, e i più vecchi non li ha più nessuno: {n}')
        atteso(await B.evaluate("() => !document.querySelector('.chat input[type=file], .chat [accept]')"), 'solo testo: nella chat non c\'è modo di allegare')

        # 9. con un disegni.js vecchio o mancante la chat e la pagina «Moduli» funzionano lo stesso, senza il tasto
        await B.evaluate("() => { delete FM_DISEGNI.guidaChat; }"); await chat(B); atteso(await B.locator('.thread .msg').count() > 3 and not await B.locator('[data-a=usa]').is_visible(), 'senza il disegno la chat c\'è, e il tasto «?» no')
        await B.evaluate("() => FM.messaggi().filter(m => m.da === 'b').forEach(m => FM.eliminaMsg(m.id))"); await R.evaluate("() => { FM.messaggi().filter(m => m.da === 'r').forEach(m => FM.eliminaMsg(m.id)); return FM.sync(); }"); await allinea(B); await chat(B); atteso(await B.evaluate("FM.messaggi().length") == 0 and 'Ancora nessun messaggio' in await B.evaluate("() => (document.querySelector('.thread') || {}).innerText || ''") and await B.locator('#fmTxt').is_visible(), 'anche da vuota')
        await R.evaluate("() => { delete FM_DISEGNI.guidaChat; }"); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(300); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(700)
        atteso(await R.locator('#fmCorpo [data-mod=messaggi]').count() > 1 and await R.locator('#fmCorpo [data-usa]').count() == 0, 'e nella pagina «Moduli» i tasti ci sono tutti, senza «Come si usa»')
        print('errori', eR, eB); await b.close()
asyncio.run(main())
