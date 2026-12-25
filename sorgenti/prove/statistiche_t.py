import os
QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
"""Statistiche, la pagina di Regia (25/12/2026). Famiglia finta e numeri di prova messi a mano, così ogni numero atteso si può ricontare:
1. la scheda della famiglia: chi ha aperto oggi, aperture in 7 giorni e nei 7 prima, una riga per persona con stato e 14 quadretti;
2. gli stati: collegato, app da aggiornare, nessun segnale da giorni (con ⚠️ da una settimana), non collegato; tratteggio dove il telefono tace;
3. una persona aperta: tre numeri, cinque settimane, che cosa apre, modulo acceso senza aperture contate, telefono, idee, i due tasti;
4. «Che cosa si usa» per settimana, 4 settimane e 3 mesi, con chi la usa; moduli accesi senza aperture contate nelle tredici settimane che si vedono;
5. la pagina si ridisegna a ogni sincronizzazione: persona aperta e periodo scelto restano;
6. senza la versione pubblicata non si dice «da aggiornare», e dopo una pubblicazione nuova la versione si rilegge; con nomi e numeri scritti apposta non entra codice nella pagina;
7. telefono stretto e largo, iPad, chiaro e scuro: niente esce di lato, scritte da 13 punti in su, tasti alti almeno 44, contrasto sufficiente;
   i numeri di due cifre stanno nei quadretti anche sul telefono più stretto."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,#pop').forEach(x=>x.hidden=true)"
NOMI = {'a': 'Anna', 'b': 'Bice', 'c': 'Carlo', 'd': 'Dario', 'e': 'Elena', 'f': '<i id="xssN">Franco</i>'}
MODULI = {'a': ['lista', 'regali'], 'b': ['barzellette'], 'c': ['carte'], 'd': ['turni', 'calcio'], 'e': ['turni'], 'f': ['carte']}
MESI = 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
# i numeri di prova: a apre tutti i giorni, b ha la versione di prima, due idee aperte e una già risposta da Regia, c tace da 3 giorni
# (e ha scritto messaggi: contano solo quando ha la chat), d da 9, e non ha ancora contato pagine e moduli, f non è collegato
DATI = """(pub)=>{ const T=FM.tutti(), oggi=new Date(), iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  const gg=n=>{const d=new Date(oggi);d.setDate(d.getDate()-n);return iso(d)}, lun=n=>{const d=new Date(oggi);d.setHours(12,0,0,0);d.setDate(d.getDate()-((d.getDay()+6)%7)-7*n);return iso(d)};
  const base=k=>({c:k,msgs:[],rq:[],prof:{},ris:{},nomi:{},cene:[],rsvp:{},comp:{},lett:{},reaz:{},fiss:{},mod:{},moduli:{},moduliT:{},scelte:{},modT:{},fotoIniz:{},via:[],chiavi:{},lettere:{},voti:{},decisi:{},tk:{}});
  const ga={}; for(let i=0;i<40;i++)ga[gg(i)]=2; ga[gg(0)]=7; ga[gg(1)]=4;
  T.a=Object.assign(base('a'),{at:Date.now()-1000,ver:pub,uso:{g:ga,s:{casa:210,mio:88},sett:{[lun(0)]:{trasporti:6,calendario:5,lista:7,sconosciuta:50,casa:9},[lun(1)]:{trasporti:5,lista:6,barzellette:1,guida:1,imp:1},[lun(4)]:{trasporti:10},[lun(11)]:{agenda:1,note:1},[lun(12)]:{lista:20},[lun(13)]:{lista:100,regali:3}}}});
  T.b=Object.assign(base('b'),{at:Date.now()-1000,ver:'vecchia123',rq:[{id:'x1',t:Date.now()-3*864e5,x:'prova'},{id:'x2',t:Date.now()-9*864e5,x:'prova'},{id:'x3',t:Date.now()-2*864e5,x:'prova'}],uso:{g:{[gg(0)]:1,[gg(2)]:3,[gg(8)]:2,[gg(20)]:150},s:{},sett:{[lun(0)]:{barzellette:9,calendario:3,'<b id="xssK">k</b>':99},[lun(2)]:{barzellette:10}}}});
  T.c=Object.assign(base('c'),{at:Date.now()-3*864e5,ver:pub,msgs:[4,5,10].map(n=>({id:'m'+n,a:'tutti',t:Date.now()-n*864e5,x:'ciao'})),uso:{g:{[gg(3)]:2,[gg(5)]:1},s:{},sett:{[lun(0)]:{carte:2}}}});
  T.d=Object.assign(base('d'),{at:Date.now()-9*864e5,ver:'<img src=x onerror="window._xssV=1">',uso:{g:{[gg(9)]:6,[gg(10)]:1},s:{},sett:{[lun(1)]:{calcio:11}}}});
  T.e=Object.assign(base('e'),{at:Date.now()-1000,ver:pub,uso:{g:{},s:{mio:7}}});
  const M=FM.mio(); M.ris=Object.assign(M.ris||{},{x3:{s:'fatto',r:'ok',t:Date.now()}}); M.msgs=(M.msgs||[]).filter(m=>m.id!=='r1').concat([{id:'r1',a:'tutti',t:Date.now()-2*864e5,x:'ciao'}]);
  delete T.f; return Object.keys(T).sort().join('') }"""
RIGA = "k=>{const p=document.querySelector('#fmCorpo .st-p[data-st=\"'+k+'\"]'); if(!p)return null; return {stato:p.querySelector('.st-stato').innerText.replace(/\\s+/g,' ').trim(), nome:p.querySelector('.st-nome').textContent, aperta:p.querySelector('.st-r').getAttribute('aria-expanded'), celle:[...p.querySelectorAll('.st-r .st-c i')].map(i=>(i.className||'-')+':'+i.textContent.trim())}}"
VOCI = "sel=>[...document.querySelectorAll(sel+' .st-b')].map(b=>[b.dataset.voce, b.querySelector('.st-v').textContent.trim(), [...b.querySelectorAll('.ch .chi')].map(s=>s.textContent).join(''), +b.querySelector('.ch b').textContent])"
# contrasto del numero dentro i quadretti (una cifra sola: la misura generale delle scritte parte da due caratteri)
CELLE = """(()=>{const col=s=>{let m=/rgba?\\(([^)]+)\\)/.exec(s);if(m){const p=m[1].split(/[ ,\\/]+/).filter(Boolean).map(parseFloat);return [p[0],p[1],p[2],p.length>3?p[3]:1]}m=/color\\(srgb ([^)]+)\\)/.exec(s);if(m){const p=m[1].split(/[ \\/]+/).filter(Boolean).map(parseFloat);return [p[0]*255,p[1]*255,p[2]*255,p.length>3?p[3]:1]}return null};
 const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])}, sopra=(sotto,su)=>[0,1,2].map(i=>su[i]*su[3]+sotto[i]*(1-su[3]));
 const out={};document.querySelectorAll('#fmCorpo .st-c i, #fmCorpo .st-k i').forEach(i=>{const t=i.textContent.trim();if(!t)return;const s=getComputedStyle(i);let f=null;const pila=[];for(let a=i;a;a=a.parentElement){const c=col(getComputedStyle(a).backgroundColor);if(c&&c[3]>0){pila.unshift(c);if(c[3]>=.999)break}}
  f=pila.length?pila[0].slice(0,3):[255,255,255];pila.slice(1).forEach(c=>{f=sopra(f,c)});const tx=sopra(f,col(s.color)),a=lum(tx),b=lum(f),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);const n=(i.className.split(' ')[0]||'vuoto');if(!(n in out)||k<out[n])out[n]=Math.round(k*100)/100});return out})()"""
FUORI = """(()=>{const C=document.querySelector('#fmCorpo'),R=C.getBoundingClientRect(),out=[];if(document.documentElement.scrollWidth>innerWidth+1)out.push('pagina larga '+document.documentElement.scrollWidth);
 C.querySelectorAll('.st *').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height)return;if(r.right>R.right+1.5||r.left<R.left-1.5)out.push((e.className||e.tagName)+' '+Math.round(r.left)+'→'+Math.round(r.right))});
 C.querySelectorAll('.st-r .nm, .st-b, .st-3 div, .st-sc button, .st-az button').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)out.push('testo tagliato: '+e.textContent.trim().slice(0,30))});return [...new Set(out)].slice(0,8)})()"""
PICCOLE = """(()=>{const out=[],w=document.createTreeWalker(document.querySelector('#fmCorpo .st'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.nodeValue.trim();if(!t)continue;const e=n.parentElement,r=e.getBoundingClientRect();if(!r.width)continue;const px=parseFloat(getComputedStyle(e).fontSize);if(px<13)out.push(t.slice(0,20)+' '+px)}return [...new Set(out)].slice(0,8)})()"""
BASSI = "[...document.querySelectorAll('#fmCorpo .st-r, #fmCorpo .st-sc button, #fmCorpo .st-az button')].filter(b=>b.getBoundingClientRect().height<44).map(b=>b.textContent.trim().slice(0,20)+' '+Math.round(b.getBoundingClientRect().height))"
async def apri_stat(R):
    await R.click('#fmMenuBtn'); await R.wait_for_timeout(250); await R.click('#fmMenuV [data-k=stat]'); await R.wait_for_timeout(900)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b); await R.set_viewport_size({'width': 393, 'height': 852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA); await R.evaluate("mvTema.imposta('chiaro')")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k, n in NOMI.items(): await R.evaluate("([k,n])=>FM.impostaNome(k,n)", [k, n])
        for k, m in MODULI.items(): await R.evaluate("([k,m])=>FM.assegnaModuli(k,m)", [k, m])
        pub = await R.evaluate("fetch('/family/a/version.json',{cache:'no-store'}).then(r=>r.json()).then(j=>j.v)"); atteso(isinstance(pub, str) and len(pub) >= 6, 'la versione pubblicata degli ingressi si legge: ' + str(pub))
        oggi = datetime.date.fromisoformat(await R.evaluate("(()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()"))
        lun = lambda n: oggi - datetime.timedelta(days=oggi.weekday() + 7 * n)
        riga = lambda k: R.evaluate(RIGA, k)

        # ---- 6a. senza la versione pubblicata (rete assente in quel momento) non si dice «da aggiornare» ----
        await R.route('**/family/a/version.json*', lambda r: r.abort())
        atteso(await R.evaluate(DATI, pub) == 'abcde', 'famiglia di prova in memoria')
        await apri_stat(R); t = await R.inner_text('#fmCorpo'); print(t[:700].replace('\n', ' | '))
        atteso('La famiglia' in t and 'da aggiornare' not in t and (await riga('b') or {}).get('stato') == '4 in 7 giorni', 'senza la versione pubblicata nessuno risulta «da aggiornare»: ' + str(await riga('b')))
        await R.unroute('**/family/a/version.json*'); await R.reload(); await R.wait_for_timeout(1200); await R.evaluate(VIA); await R.evaluate(DATI, pub); await apri_stat(R)

        # ---- 1. la scheda della famiglia ----
        fam = (await R.inner_text('#fmCorpo .st-fam')).replace('\n', ' '); print('famiglia:', fam[:200])
        atteso(await R.inner_text('#fmCorpo .st-n .g') == '2' and "su 6 hanno aperto l'app oggi" in fam, 'in grande quanti hanno aperto l\'app oggi (2 su 6): ' + fam[:120])
        atteso('28 aperture in 7 giorni, 23 nei 7 prima' in fam, 'aperture della famiglia: 28 in 7 giorni, 23 nei 7 prima: ' + fam[:160])
        atteso('messagg' not in fam, 'finché nessuno ha la chat, dei messaggi non si parla: ' + fam[:160])
        gg = await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-gg em')].map(e=>e.textContent+(e.classList.contains('og')?'*':''))")
        attese = ['LMMGVSD'[(oggi - datetime.timedelta(days=13 - i)).weekday()] for i in range(14)]; attese[-1] += '*'
        atteso(gg == attese, 'sopra i quadretti le iniziali dei 14 giorni, oggi in evidenza: ' + ''.join(gg))
        atteso(await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-p')].map(p=>p.dataset.st).join('')") == 'abcdef', 'una riga per persona, da A a F')
        atteso('nessun segnale dal telefono' in await R.inner_text('#fmCorpo .st-lg'), 'la legenda spiega il tratteggio')
        nota = (await R.inner_text('#fmCorpo .st-nota')).replace('\n', ' ')
        atteso('non dicono a che ora' in nota and 'quando si aprono con un tocco' in nota and "all'avvio non conta" in nota and 'ultime tredici settimane' in nota and '25/12/2026' in nota, 'la nota in fondo dice che cosa conta come apertura, da quando, e quante settimane si vedono: ' + nota)

        # ---- 2. gli stati e i quadretti ----
        ra = await riga('a'); print('a:', ra)
        atteso(ra['nome'] == 'Anna' and ra['stato'] == '21 in 7 giorni' and ra['celle'] == ['q1:2'] * 12 + ['q2:4', 'q3:7'], 'chi apre tutti i giorni: 21 in 7 giorni, numeri nei quadretti con tre gradi di colore: ' + str(ra))
        rb = await riga('b'); atteso(rb['stato'] == '4 in 7 giorni · app da aggiornare' and rb['celle'][-1] == 'q1:1' and rb['celle'][-3] == 'q2:3' and rb['celle'][-9] == 'q1:2' and rb['celle'].count('-:·') == 11, 'telefono con la versione di prima: «app da aggiornare»; i giorni senza aperture hanno il puntino: ' + str(rb))
        rc = await riga('c'); atteso(rc['stato'] == 'nessun segnale da 3 giorni' and rc['celle'][-3:] == ['nn:'] * 3 and rc['celle'][-4] == 'q1:2' and rc['celle'][-6] == 'q1:1', 'telefono che tace da 3 giorni: lo dice, e i tre giorni dopo l\'ultimo segnale sono tratteggiati: ' + str(rc))
        rd = await riga('d'); atteso(rd['stato'] == '⚠️ nessun segnale da 9 giorni' and rd['celle'][-9:] == ['nn:'] * 9 and rd['celle'][-10] == 'q3:6' and rd['celle'][-11] == 'q1:1', 'da una settimana in su c\'è anche il segnale di attenzione: ' + str(rd))
        re_ = await riga('e'); atteso(re_['stato'] == '0 in 7 giorni' and re_['celle'] == ['-:·'] * 14, 'collegato ma mai aperto: zero, tutti puntini: ' + str(re_))
        rf = await riga('f'); atteso(rf['stato'] == 'non collegato' and rf['celle'] == ['nn:'] * 14, 'chi non è collegato: tutto tratteggiato: ' + str(rf))
        atteso(await R.evaluate("!document.querySelector('#xssN,#xssK') && !window._xssV") and 'Franco' in rf['nome'], 'nomi e numeri scritti apposta restano testo: ' + rf['nome'])

        # ---- 4. che cosa si usa ----
        v1 = await R.evaluate(VOCI, '#fmCorpo .st-uso'); print('4 settimane:', v1)
        atteso(await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-sc button')].map(b=>b.textContent.trim()+':'+b.getAttribute('aria-pressed')).join()") == 'Settimana:false,4 settimane:true,3 mesi:false', 'tre periodi, all\'inizio «4 settimane»')
        atteso(v1 == [['barzellette', '😂 Libro delle barzellette', 'AB', 20], ['lista', '🛒 Lista condivisa', 'A', 13], ['calcio', '⚽ Calcio', 'D', 11], ['trasporti', '🚋 Muoviti', 'A', 11], ['calendario', '🗓️ Calendario', 'AB', 8], ['carte', '🃏 Carte', 'C', 2], ['guida', '📖 Come funziona', 'A', 1], ['imp', '⚙️ Impostazioni', 'A', 1]], 'in 4 settimane: pagine e moduli col nome, chi li usa e il totale, dal più usato (voci sconosciute e «Oggi» non compaiono): ' + str(v1))
        atteso(f'Da lunedì {lun(3).day} {MESI[lun(3).month - 1]}' in await R.inner_text('#fmCorpo .st-uso'), 'si dice da che giorno si conta: ' + (await R.inner_text('#fmCorpo .st-da')))
        mai = (await R.inner_text('#fmCorpo .st-uso .st-mai')).replace('\n', ' '); atteso(mai == 'Accesi, nessuna apertura contata: 🎁 Regali (Anna), 🗓️ Calendario e turni (Dario)', 'moduli accesi senza aperture contate nelle tredici settimane che si vedono (un\'apertura di quattordici settimane fa non basta), solo per chi ha già cominciato a contare: ' + mai)
        larg = await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-uso .st-b .tr u')].map(u=>Math.round(u.getBoundingClientRect().width/u.parentElement.getBoundingClientRect().width*100))")
        atteso(larg[0] == 100 and larg[1] == 65 and larg[5] == 10 and larg[-1] == 5, 'le barre sono in proporzione al più usato: ' + str(larg))
        await R.click('#fmCorpo [data-st-per="0"]'); await R.wait_for_timeout(300); v0 = await R.evaluate(VOCI, '#fmCorpo .st-uso')
        atteso(await R.evaluate("(document.activeElement||{dataset:{}}).dataset.stPer") == '0', 'il tasto del periodo appena toccato resta quello attivo (la pagina si ridisegna)')
        atteso(v0 == [['barzellette', '😂 Libro delle barzellette', 'B', 9], ['calendario', '🗓️ Calendario', 'AB', 8], ['lista', '🛒 Lista condivisa', 'A', 7], ['trasporti', '🚋 Muoviti', 'A', 6], ['carte', '🃏 Carte', 'C', 2]] and f'Da lunedì {lun(0).day} {MESI[lun(0).month - 1]}' in await R.inner_text('#fmCorpo .st-uso'), 'questa settimana: ' + str(v0))
        await R.click('#fmCorpo [data-st-per="2"]'); await R.wait_for_timeout(300); v2 = await R.evaluate(VOCI, '#fmCorpo .st-uso')
        atteso(v2 == [['lista', '🛒 Lista condivisa', 'A', 33], ['trasporti', '🚋 Muoviti', 'A', 21], ['barzellette', '😂 Libro delle barzellette', 'AB', 20], ['calcio', '⚽ Calcio', 'D', 11], ['calendario', '🗓️ Calendario', 'AB', 8], ['carte', '🃏 Carte', 'C', 2], ['agenda', '📅 Agenda di coppia', 'A', 1], ['guida', '📖 Come funziona', 'A', 1], ['imp', '⚙️ Impostazioni', 'A', 1], ['note', '📝 Note e promemoria', 'A', 1]] and f'Da lunedì {lun(12).day} {MESI[lun(12).month - 1]}' in await R.inner_text('#fmCorpo .st-uso'), 'tre mesi sono tredici settimane (la quattordicesima non conta); si vedono tutte le voci, anche le meno usate: ' + str(v2))

        # ---- 3. una persona aperta ----
        await R.click('#fmCorpo [data-st-apri="a"]'); await R.wait_for_timeout(300)
        da = (await R.inner_text('#fmCorpo .st-p[data-st="a"] .st-d')).replace('\n', ' '); print('a aperta:', da[:500])
        atteso(await R.evaluate("[(document.activeElement||{dataset:{}}).dataset.stApri||'', !!document.querySelector('#fmCorpo .st-p[data-st=\"a\"] .st-d.ent')]") == ['a', True], 'la riga toccata resta quella attiva, e il riquadro entra con la sua breve comparsa')
        atteso((await riga('a'))['aperta'] == 'true' and '21 aperture in 7 giorni' in da and '14 nei 7 giorni prima' in da and "30 su 30 giorni in cui l'ha aperta" in da, 'aperta la riga: i tre numeri della persona: ' + da[:160])
        sett = await R.evaluate("(()=>{const k=document.querySelector('#fmCorpo .st-p[data-st=\"a\"] .st-k');return {date:[...k.querySelectorAll('em.d')].map(e=>e.textContent.trim()),celle:[...k.querySelectorAll('i')].map(i=>(i.className||'-')+':'+i.textContent.trim())}})()")
        atteso(sett['date'] == [f'{lun(n).day} {MESI[lun(n).month - 1][:3]}' for n in (4, 3, 2, 1, 0)] and len(sett['celle']) == 35 and sett['celle'][28 + oggi.weekday()] == 'q3 og:7' and sett['celle'].count('fu:') == 6 - oggi.weekday() and sett['celle'][0] == 'q1:2', 'cinque settimane da lunedì a domenica, oggi contornato, i giorni che devono venire vuoti: ' + str(sett))
        va = await R.evaluate(VOCI, '#fmCorpo .st-p[data-st="a"] .st-d'); atteso(va == [['lista', '🛒 Lista condivisa', '', 13], ['trasporti', '🚋 Muoviti', '', 11], ['calendario', '🗓️ Calendario', '', 5], ['barzellette', '😂 Libro delle barzellette', '', 1], ['guida', '📖 Come funziona', '', 1], ['imp', '⚙️ Impostazioni', '', 1]] and 'Che cosa apre, in 4 settimane' in da, 'che cosa apre lei in 4 settimane: ' + str(va))
        atteso('Acceso, nessuna apertura contata: 🎁 Regali' in da and 'App aggiornata' in da and 'ultimo segnale oggi' in da and 'idee' not in da and 'idea' not in da and 'messagg' not in da, 'modulo acceso senza aperture contate, app aggiornata, ultimo segnale (niente idee né messaggi da dire): ' + da[-200:])
        await R.click('#fmCorpo [data-st-apri="b"]'); await R.wait_for_timeout(300); db = (await R.inner_text('#fmCorpo .st-p[data-st="b"] .st-d')).replace('\n', ' ')
        atteso((await riga('a'))['aperta'] == 'true' and (await riga('b'))['aperta'] == 'true', 'aprirne una seconda non chiude la prima (la pagina non salta)')
        atteso('App da aggiornare' in db and 'si aggiorna da sola' in db and '2 idee ancora aperte' in db and 'nessuna apertura contata' not in db, 'versione di prima e idee senza risposta (quella già risposta non conta): ' + db[-220:])
        cb = await R.evaluate("[...document.querySelectorAll('#fmCorpo .st-p[data-st=\"b\"] .st-k i')].map(i=>(i.className||'-')+':'+i.textContent.trim())")
        atteso('q3:99' in cb and all(len(x.split(':')[1]) <= 2 for x in cb), 'un giorno con 150 aperture: nel quadretto sta scritto 99, mai tre cifre: ' + str([x for x in cb if x.startswith('q3')]))
        await R.click('#fmCorpo [data-st-apri="a"]'); await R.wait_for_timeout(300)
        atteso((await riga('a'))['aperta'] == 'false' and await R.locator('#fmCorpo .st-p[data-st="a"] .st-d').count() == 0, 'un altro tocco la richiude')
        for k, frase in (('d', 'ultimo segnale 9 giorni fa'), ('e', 'Ancora nessuna apertura contata: pagine e moduli si contano dal 25/12/2026, sui telefoni aggiornati.'), ('f', 'Non è ancora collegato')):
            await R.click(f'#fmCorpo [data-st-apri="{k}"]'); await R.wait_for_timeout(250); dk = (await R.inner_text(f'#fmCorpo .st-p[data-st="{k}"] .st-d')).replace('\n', ' ')
            atteso(frase in dk, f'{k} aperta: «{frase}»: ' + dk[-240:])
        dd = (await R.inner_text('#fmCorpo .st-p[data-st="d"] .st-d')).replace('\n', ' '); atteso('Acceso, nessuna apertura contata: 🗓️ Calendario e turni' in dd and await R.evaluate(VOCI, '#fmCorpo .st-p[data-st="d"] .st-d') == [['calcio', '⚽ Calcio', '', 11]], 'd: il Calcio sì, i turni senza aperture contate: ' + dd[-200:])
        de = (await R.inner_text('#fmCorpo .st-p[data-st="e"] .st-d')).replace('\n', ' '); atteso('Acceso' not in de and 'App aggiornata' in de and 'riceve' not in de, 'chi ha il telefono aggiornato ma non ha ancora aperto pagine o moduli: nessun elenco di moduli, e la frase non contraddice «App aggiornata»: ' + de[-200:])

        # ---- 5. la sincronizzazione ridisegna la pagina: aperture e periodo restano ----
        nodo = await R.evaluate("window._st=document.querySelector('#fmCorpo .st')"); await R.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await R.wait_for_timeout(500)
        atteso(await R.evaluate("document.querySelector('#fmCorpo .st')!==window._st"), 'la sincronizzazione ridisegna la pagina')
        atteso((await riga('b'))['aperta'] == 'true' and (await riga('a'))['aperta'] == 'false' and await R.get_attribute('#fmCorpo [data-st-per="2"]', 'aria-pressed') == 'true', 'dopo il ridisegno restano la persona aperta e il periodo scelto')
        atteso(await R.locator('#fmCorpo .st-d.ent').count() == 0 and await R.locator('#fmCorpo .st-d').count() >= 1, 'la sincronizzazione non fa ricomparire i riquadri aperti con il movimento')

        # ---- 7. larghezze, temi, contrasto ----
        await R.click('#fmCorpo [data-st-apri="a"]'); await R.wait_for_timeout(250); await R.click('#fmCorpo [data-st-per="1"]'); await R.wait_for_timeout(250)
        for tema in ('chiaro', 'scuro'):
            await R.evaluate("t=>mvTema.imposta(t)", tema); await R.wait_for_timeout(300)
            for W, H in ((320, 568), (393, 852), (402, 874), (834, 1210)):
                await R.set_viewport_size({'width': W, 'height': H}); await R.wait_for_timeout(300)
                f, p, bs = await R.evaluate(FUORI), await R.evaluate(PICCOLE), await R.evaluate(BASSI)
                atteso(not f and not p and not bs, f'{tema} {W}×{H}: niente esce di lato {f}, nessuna scritta sotto i 13 punti {p}, tasti alti almeno 44 {bs}')
            await R.set_viewport_size({'width': 393, 'height': 852}); await R.wait_for_timeout(300)
            ce = await R.evaluate(CELLE); print(tema, 'contrasto dei numeri nei quadretti:', ce)
            atteso({'q1', 'q2', 'q3'} <= set(ce) and all(v >= 4.5 for v in ce.values()), f'{tema}: il numero si legge in ogni grado di colore (almeno 4,5): {ce}')
            H = await R.evaluate("document.getElementById('fmRegia').scrollHeight"); mis = 0; male = []; y = 0
            while y < min(H, 6000):
                await R.evaluate("y=>document.getElementById('fmRegia').scrollTo(0,y)", y); await R.wait_for_timeout(120); n, m = await leggibile(R, radici=('#fmCorpo',)); mis += n; male += m; y += 600
            await R.evaluate("document.getElementById('fmRegia').scrollTo(0,0)"); male = [x for i, x in enumerate(male) if x[1:3] not in [z[1:3] for z in male[:i]]]
            print(f'{tema}: {mis} scritte misurate, sotto la soglia {len(male)}', male[:6]); atteso(mis >= 60 and not male, f'{tema}: ogni scritta ha contrasto sufficiente (misurate {mis}): {male[:6]}')
            await R.screenshot(path=os.path.join(TMP, f'statistiche_{tema}.png'))

        # ---- 3b. i due tasti portano a Moduli e a Collegamenti ----
        await R.evaluate("mvTema.imposta('chiaro')"); await R.click('#fmCorpo .st-p[data-st="a"] [data-st-vai="ampliamenti"]'); await R.wait_for_timeout(700)
        atteso(await R.evaluate("(document.querySelector('#fmChips .on')||{dataset:{}}).dataset.k") == 'ampliamenti' and 'Chi ha cosa' in await R.inner_text('#fmCorpo'), '«I suoi moduli» porta alla pagina Moduli')
        await apri_stat(R); await R.click('#fmCorpo .st-p[data-st="a"] [data-st-vai="collega"]'); await R.wait_for_timeout(700)
        atteso(await R.evaluate("(document.querySelector('#fmChips .on')||{dataset:{}}).dataset.k") == 'collega', '«Il collegamento» porta a Collegamenti')

        # ---- 8. messaggi (solo con la chat accesa), dati scartati, telefono senza data, ieri, movimento ridotto ----
        det = lambda k: R.evaluate("k=>{const d=document.querySelector('#fmCorpo .st-p[data-st=\"'+k+'\"] .st-d');return d?d.innerText.replace(/\\s+/g,' '):''}", k)
        rifai = "window.dispatchEvent(new Event('fm-sync'))"
        await apri_stat(R); await R.evaluate("FM.assegnaModuli('c',['carte','messaggi'])"); await R.wait_for_timeout(1500); await R.evaluate(rifai); await R.wait_for_timeout(400)
        fam = (await R.inner_text('#fmCorpo .st-fam .st-n')).replace('\n', ' ')
        atteso('3 messaggi in 7 giorni' in fam, 'con la chat accesa per qualcuno: i messaggi della famiglia in 7 giorni (2 suoi, 1 di Regia; quello di 10 giorni fa no): ' + fam)
        if (await riga('c'))['aperta'] != 'true': await R.click('#fmCorpo [data-st-apri="c"]'); await R.wait_for_timeout(300)
        dc = await det('c'); atteso('2 messaggi in 7 giorni' in dc and 'Acceso, nessuna apertura contata: 💬 Messaggi' in dc and 'messagg' not in await det('b'), 'i messaggi di chi ha la chat, e solo i suoi: ' + dc[-200:])
        mai = (await R.inner_text('#fmCorpo .st-uso .st-mai')).replace('\n', ' '); atteso(mai == 'Accesi, nessuna apertura contata: 🎁 Regali (Anna), 🗓️ Calendario e turni (Dario), 💬 Messaggi (Carlo)', 'la chat accesa e non ancora aperta compare tra i moduli senza aperture contate: ' + mai)
        an = "getComputedStyle(document.querySelector('#fmCorpo .st-p[data-st=\"c\"] .st-d')).animationName"
        await R.click('#fmCorpo [data-st-apri="c"]'); await R.wait_for_timeout(200); await R.click('#fmCorpo [data-st-apri="c"]'); await R.wait_for_timeout(50); a1 = await R.evaluate(an)
        await R.emulate_media(reduced_motion='reduce'); await R.wait_for_timeout(100); a2 = await R.evaluate(an); await R.emulate_media(reduced_motion='no-preference')
        atteso(a1 == 'stEntra' and a2 == 'none', f'il riquadro compare con un movimento breve; con «riduci movimento» senza: {a1} / {a2}')
        await R.evaluate("FM.stato.scartati.e=Date.now();" + rifai); await R.wait_for_timeout(400); re_ = await riga('e'); de = await det('e')
        atteso(re_['stato'] == '⚠️ dati scartati' and 'Ultimi dati scartati' in de, 'dati scartati (firma non valida): si vede nella riga e nel riquadro: ' + str(re_['stato']) + ' / ' + de[-160:])
        await R.evaluate("delete FM.stato.scartati.e; FM.tutti().e.at=0;" + rifai); await R.wait_for_timeout(400); re_ = await riga('e'); de = await det('e')
        atteso(re_['stato'] == 'nessun segnale' and re_['celle'] == ['nn:'] * 14 and 'ultimo segnale mai arrivato' in de, 'file senza data: nessun segnale, tutto tratteggiato, niente date inventate: ' + str(re_['stato']) + ' / ' + de[-160:])
        await R.evaluate("FM.tutti().e.at=Date.now()-864e5;" + rifai); await R.wait_for_timeout(400); re_ = await riga('e'); de = await det('e')
        atteso(re_['stato'] == '0 in 7 giorni' and re_['celle'][-2:] == ['-:·', 'nn:'] and 'ultimo segnale ieri' in de, 'ultimo segnale ieri: oggi è ancora tratteggiato: ' + str(re_['celle'][-3:]) + ' / ' + de[-120:])

        # ---- 6b. una pubblicazione nuova mentre l'app di Regia resta aperta: la versione pubblicata si rilegge (non a ogni ridisegno) ----
        letture = []
        async def nuova(route): letture.append(1); await route.fulfill(status=200, content_type='application/json', body='{"v":"nuova999"}')
        await R.route('**/family/a/version.json*', nuova)
        await R.evaluate("FM.tutti().e.ver='nuova999'; window._ora=Date.now; Date.now=()=>window._ora()+6*60e3;" + rifai); await R.wait_for_timeout(900)
        dopo = [(await riga('a'))['stato'], (await riga('e'))['stato']]
        atteso(dopo == ['21 in 7 giorni · app da aggiornare', '0 in 7 giorni'], 'pubblicata una versione nuova, dopo qualche minuto Regia la rilegge: chi è rimasto a quella di prima risulta «da aggiornare», chi ha già la nuova no: ' + str(dopo))
        for _ in range(3): await R.evaluate(rifai); await R.wait_for_timeout(250)
        atteso(len(letture) == 1, 'la versione pubblicata non si richiede a ogni ridisegno della pagina: letture ' + str(len(letture)))
        await R.evaluate("Date.now=window._ora"); await R.unroute('**/family/a/version.json*')

        # ---- 7b. numeri di due cifre in tutti i quadretti, sul telefono più stretto: stanno dentro ----
        await R.evaluate("(()=>{const g=FM.tutti().a.uso.g;Object.keys(g).forEach(k=>{g[k]=88})})();" + rifai); await R.set_viewport_size({'width': 320, 'height': 568}); await R.wait_for_timeout(400)
        stretti = await R.evaluate("""[...document.querySelectorAll('#fmCorpo .st-p[data-st="a"] .st-c i')].map(i=>{const r=document.createRange();r.selectNodeContents(i);return [i.textContent.trim(), Math.round(r.getBoundingClientRect().width*10)/10, Math.round(i.getBoundingClientRect().width*10)/10]})""")
        f = await R.evaluate(FUORI); print('320 punti, due cifre:', stretti[:3], f)
        atteso(len(stretti) == 14 and all(t == '88' and w <= c + 1 for t, w, c in stretti) and not f, 'a 320 punti i numeri di due cifre stanno nei quadretti e niente esce di lato: ' + str(stretti[:4]) + ' ' + str(f))
        await R.set_viewport_size({'width': 393, 'height': 852}); await R.wait_for_timeout(300)

        # ---- 9. tema scuro: nelle pagine di Regia anche i tasti secondari sono oro (prendevano il colore personale di Marco) ----
        await R.evaluate("mvTema.imposta('scuro')"); await R.click('#fmMenuBtn'); await R.wait_for_timeout(250); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(700)
        col = await R.evaluate("(()=>{const b=document.querySelector('#fmCorpo button.alt[data-qr]');return [b?getComputedStyle(b).color:'manca', document.getElementById('fmRegia').classList.contains('regia')]})()")
        atteso(col == ['rgb(245, 197, 66)', True], 'scuro, Collegamenti di Regia: il tasto secondario ha la scritta oro: ' + str(col))
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(600)
        marco = await R.evaluate("(()=>{const r=document.getElementById('fmRegia');return [getComputedStyle(r.querySelector('.fm')||r).getPropertyValue('--at').trim().toLowerCase(), r.classList.contains('regia')]})()")
        atteso(marco[1] is False and marco[0] not in ('', '#f5c542'), 'la pagina di Marco tiene il suo colore personale: ' + str(marco))
        await R.evaluate("mvTema.imposta('chiaro')")
        print('errori', eR); atteso(not eR, 'nessun errore nella pagina')
        await b.close()
asyncio.run(main())
