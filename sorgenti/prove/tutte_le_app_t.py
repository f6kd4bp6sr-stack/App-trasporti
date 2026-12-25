import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
NOMI={'a':'Anna','b':'Bice','c':'Carlo','d':'Dario','e':'Elena','f':'Franco'}
# (20/12/2026) tutte le app personali partono senza linee né fermate: ognuno sceglie le sue dopo la consegna
ATTESI={'a':{'tile':['Lista della spesa','Noi due'],'no':['Il mio angolo','Per me'],'linee':[],'percorso':True},
        'b':{'tile':['Il mio angolo'],'no':['Lista della spesa','Noi due','Per me'],'linee':[]},
        'c':{'tile':[],'no':['Lista della spesa','Noi due','angolo','Per me'],'linee':[],'posto':''},
        'd':{'tile':['Calendario e turni','Calcio'],'no':['Lista della spesa','Noi due','Per me'],'linee':[],'percorso':True},
        'e':{'tile':['Calendario e turni','Calcio'],'no':['Lista della spesa','Noi due','Per me'],'linee':[]},
        'f':{'tile':['Calcio','Carte'],'no':['Lista della spesa','Noi due','Per me','Il mio angolo','Calendario e turni'],'linee':[],'percorso':True}}  # sesto ingresso: trasporti, carte, calendario e calcio, tutto standard
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]')
        await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k,n in NOMI.items(): await R.fill(f'[data-nome={k}]',n)
        await R.wait_for_timeout(1200); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        # un appuntamento sempre «di domani»: con la cena del 24 dicembre la prova falliva dal giorno dopo
        await R.evaluate("(()=>{const d=new Date();d.setDate(d.getDate()+1);const v=FM.vista();FM.setVista('regia');FM.nuovoEvento({id:'provacena',k:'cena',n:'Cena di domani',q:FM.iso(d)+'T19:00',d:'a casa',x:'',per:'tutti'});FM.setVista(v)})()")
        app={}; err={}
        for k in 'abcdef':
            app[k],err[k]=await entra(b,R,k)
        for _ in range(2):
            for X in list(app.values())+[R]: await X.evaluate("FM.sync()"); await X.wait_for_timeout(500)
        problemi=[]
        # c aveva acceso da sé la lista quando c'era la pagina Moduli: dal 16/12/2026 decide solo Regia, quella scelta non conta più
        await app['c'].evaluate("(()=>{const d=document.createElement('div');d.id='provaMod';d.hidden=true;document.body.appendChild(d);FM.ui.mieiModuli(d)})()"); await app['c'].wait_for_timeout(500)
        await app['c'].evaluate("(document.querySelector('#provaMod [data-on=lista]')||{click(){}}).click()"); await app['c'].wait_for_timeout(500); await app['c'].evaluate("document.getElementById('provaMod').remove()")
        if 'lista' in await app['c'].evaluate("FM.moduliAttivi('c').join(',')"): problemi.append(('c','la lista accesa da sé da c non deve contare: decide solo Regia',''))
        for k,X in app.items():
            await X.evaluate("apri('casa')"); await X.wait_for_timeout(1500)
            t=await X.inner_text('#main'); nav=(await X.inner_text('#nav')).replace('\n',' ')
            if nav.split()!=['🏠','Oggi','🚋','Muoviti','💬','Messaggi','🗓️','Calendario'] and 'Oggi' not in nav: problemi.append((k,'barra',nav))
            for w in ATTESI[k]['tile']:
                if w not in t and not (w=='Noi due' and ' e ' in t): problemi.append((k,'manca riquadro',w))
            for w in ATTESI[k]['no']:
                if w in t: problemi.append((k,'riquadro di troppo',w))
            if 'Cena di domani' not in t: problemi.append((k,'cena di domani non in Oggi',t[:200]))
            await X.click('#menuBtn'); await X.wait_for_timeout(300); menu=(await X.inner_text('#menuV')).replace('\n',' '); await X.click('#menu .velo',position={'x':20,'y':300})
            if 'Condivisi' in menu or 'Condivisi' in t: problemi.append((k,'la sezione Condivisi non deve esserci',menu))
            if ('Calcio' in nav)!=(k in 'def') or ('Barzellette' in nav)!=(k=='b'): problemi.append((k,'barra in basso: Calcio per d, e ed f, Barzellette per b',nav))
            if ('💼 Turni' in menu or '🗓️ Turni' in menu or ' Turni' in menu)!=(k in 'de') or 'Per me' in menu: problemi.append((k,'menu: Turni per d ed e, senza la voce «Per me»',menu))
            ck=await X.evaluate("!!document.querySelector('.ckveloce')")
            if 'Check-in' in menu or 'Check-in' in t or ck: problemi.append((k,'il check-in non c\'è più in nessuna app (menu, riquadro in Oggi, tasti Parto/Arrivato)',menu))
            if 'Moduli' in menu: problemi.append((k,'la pagina Moduli non deve esserci nelle app personali',menu))
            await X.evaluate("apri('moduli')"); await X.wait_for_timeout(400)
            if await X.evaluate("pagina")!='casa' or await X.locator('[data-on]').count(): problemi.append((k,'la pagina Moduli si apre ancora',''))
            mods=await X.evaluate("FM.moduliAttivi(FM.io()).join(',')")
            if ('turni' in mods)!=(k in 'de'): problemi.append((k,'turni tra gli ampliamenti',mods))
            if ('calcio' in mods)!=(k in 'def') or (('⚽ Calcio' in menu)!=(k in 'def')) or (('⚽ Calcio' in t)!=(k in 'def')): problemi.append((k,'calcio in evidenza solo per d, e ed f',mods+' | '+menu))
            if ('carte' in mods)!=(k in 'cf') or (('Carte' in menu)!=(k in 'cf')): problemi.append((k,'carte solo per c ed f',mods+' | '+menu))
            await X.evaluate("apri('trasporti')"); await X.wait_for_timeout(1500); tr=await X.inner_text('#main')
            # (12/12/2026) le proprie linee sono gettoni con il solo numero (la voce per chi non vede dice «Linea N»), ognuna con la sua pagina
            gettoni=await X.evaluate("[...document.querySelectorAll('.pgt [data-g=l]')].map(b=>b.getAttribute('aria-label')+'|'+b.innerText.replace(/\\s+/g,' ').trim().split(' ').pop())")
            for l in ATTESI[k]['linee']:
                if 'Linea '+l+'|'+l not in gettoni or await X.locator('#pager .pg [data-gtt]').count()!=len(ATTESI[k]['linee']): problemi.append((k,'manca linea',l,gettoni))
            # a e d non hanno più una linea fissa (niente 3 e niente 13): scelgono partenza e arrivo nella pagina «Percorso»
            schede=await X.evaluate("[...document.querySelectorAll('.pgt button')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())")
            if (any('Percorso' in x for x in schede))!=bool(ATTESI[k].get('percorso')) or (ATTESI[k].get('percorso') and (any(x.split()[-1] in ('3','13') for x in schede) or 'Da dove a dove' not in tr)): problemi.append((k,'pagina Percorso solo per a, d ed f, senza le linee 3 e 13',schede))
            if 'I miei posti' in tr or 'maps.apple' in await X.content(): problemi.append((k,'Mappe ancora presente'))
            await X.evaluate("apri('calendario')"); await X.wait_for_timeout(500)
            if 'Cena di domani' not in await X.inner_text('#main'): problemi.append((k,'cena di domani non in calendario'))
            # (23/12/2026) i Messaggi sono un modulo spento per tutti: né barra, né menu, né Oggi, né guida; la pagina non si apre (acceso: messaggi_modulo_t)
            await X.evaluate("apri('messaggi')"); await X.wait_for_timeout(300)
            if await X.evaluate("pagina")!='casa' or await X.locator('#fmTxt').count() or 'essagg' in nav+menu+t: problemi.append((k,'i Messaggi non devono esserci finché Regia non li assegna',nav+' | '+menu))
            await X.evaluate("apri('checkin')"); await X.wait_for_timeout(300)
            if await X.evaluate("pagina")=='checkin': problemi.append((k,'la pagina Check-in non deve aprirsi',await X.evaluate("pagina")))
            await X.evaluate("apri('guida')"); await X.wait_for_timeout(300)
            if 'essagg' in await X.inner_text('#main') or 'chat' in await X.inner_text('#main'): problemi.append((k,'la guida parla ancora dei messaggi',''))
            if 'Check-in' in await X.inner_text('#main'): problemi.append((k,'guida: Check-in non deve esserci',''))
            await X.evaluate("apri('checkin')"); await X.wait_for_timeout(300)
            if await X.evaluate("!!document.getElementById('fmPos')"): problemi.append((k,'posizione ancora presente'))
            await X.evaluate("apri('imp')"); await X.wait_for_timeout(300)
            imp=await X.inner_text('#main')
            print(k,'| menu:',menu,'| moduli:',mods)
        # senza rete: A riapre l'app, Oggi risponde e la lista si apre dalla copia salvata
        A=app['a']; await A.evaluate("apri('noi')"); await A.wait_for_timeout(1200)
        await A.context.set_offline(True); await A.reload(); await A.wait_for_timeout(3000)
        ok1=await A.evaluate("document.querySelector('#nav')&&!document.querySelector('#nav').hidden")
        await A.evaluate("document.querySelectorAll('.benv').forEach(x=>x.remove()); apri('noi')"); await A.wait_for_timeout(1500)
        t=await A.inner_text('#main'); print('A senza rete: barra',ok1,'| Noi due:',t[:150].replace('\n',' | '))
        if 'Lista condivisa' not in t: problemi.append(('a','lista non disponibile senza rete'))
        await A.context.set_offline(False)
        # Regia
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(1200); rt=await R.inner_text('#fmCorpo')
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); rm=(await R.inner_text('#fmMenuV')).replace('\n',' '); await R.click('#fmMenu .velo',position={'x':20,'y':300})
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(1000)
        noi=await R.evaluate("[...document.querySelectorAll('[data-mod=lista]')].map(b=>b.textContent).join(',')"); tu=await R.evaluate("[...document.querySelectorAll('[data-mod=turni]')].map(b=>b.textContent).join(',')")
        print('Regia Oggi:',rt[:160].replace('\n',' | ')); print('Regia menu:',rm); print('Regia moduli lista:',noi,'| turni:',tu)
        TUTTI='Anna,Bice,Carlo,Dario,Elena,Franco,tutti'
        if noi!=TUTTI: problemi.append(('r','lista: si può dare a tutti',noi))
        if tu!=TUTTI: problemi.append(('r','turni: si può dare a tutti',tu))
        cc=(await R.inner_text('#fmCorpo')).replace('\n',' ')
        if 'Chi ha cosa' not in cc or 'Copia per Claude' in cc or 'Zaino' in cc or '☰ → Moduli' in cc: problemi.append(('r','pagina Moduli: riepilogo in cima, niente frasi vecchie né moduli tolti',cc[:200]))
        # Regia dà la lista a c: c la trova nella sezione «Condivisi»; e l'avviso sotto la lista
        await R.click('[data-mod=lista][data-per=c]'); await R.wait_for_timeout(600)
        if '⚠️' not in await R.inner_text('#fmCorpo'): problemi.append(('r','avviso sotto la lista data a qualcun altro',''))
        for _ in range(2):
            for X in [R,app['c']]: await X.evaluate("FM.sync()"); await X.wait_for_timeout(600)
        sc=await app['c'].evaluate("sezioniAttive().map(s=>FM.nomeSezione(s)+':'+FM.idsSezione(s).join('+')).join(' | ')")
        print('c dopo la lista da Regia:', sc)
        if 'Condivisi:lista' not in sc: problemi.append(('c','la lista data da Regia compare in «Condivisi»',sc))
        await R.click('[data-mod=lista][data-per=c]'); await R.wait_for_timeout(600)
        print('PROBLEMI:',problemi)
        print('errori', eR, err); await b.close()
asyncio.run(main())
