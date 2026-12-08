import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio,re
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'b'); await E.set_viewport_size({'width':393,'height':852})
        await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); FM.invia('r','Ciao papà, arrivo alle 8'); FM.invia('tutti','Stasera pizza?'); FM.sync()"); await E.wait_for_timeout(1500)
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(700)
        await R.screenshot(path=os.path.join(TMP, 'm2_lista.png'))
        print('dbg rapidi:', await R.evaluate("(FM_RAPIDI(), window.FM_RAPIDI_ERR||'noerr')"))
        print('rapidi Regia:', await R.evaluate("JSON.stringify(window.FM_RAPIDI&&FM_RAPIDI())"))
        # cerca
        await R.fill('#fmCerca','pizza'); await R.wait_for_timeout(300)
        print('cerca:', await R.evaluate("document.querySelector('#fmLista').innerText.replace(/\\n/g,' | ')"))
        await R.click('#fmLista [data-trova]'); await R.wait_for_timeout(700)
        print('chat da ricerca:', await R.evaluate("document.querySelector('.chat-h').innerText+' / '+[...document.querySelectorAll('.thread .giorno,.thread .msg')].map(m=>m.innerText.replace(/\\n/g,' ')).join(' || ')"))
        # reazione + risposta + fissa
        print('debug:', await R.evaluate("JSON.stringify({ta:!!document.querySelector('#fmTxt'),n:document.querySelectorAll('.thread .msg').length,io:FM.io()})"))
        await R.locator('.thread .msg').first.click(); await R.wait_for_timeout(200)
        print('js:', await R.evaluate("(()=>{const m=document.querySelector('.thread .msg');const el=m.closest('.fm');return JSON.stringify({el:el&&(el.id+'.'+el.className),oc:!!(el&&el.onclick),cont:document.querySelector('.thread').parentElement.id, ocp:!!document.querySelector('.thread').parentElement.onclick, ta: document.querySelector('.thread').parentElement.innerHTML.length})})()"))
        print('anc:', await R.evaluate("(()=>{let x=document.querySelector('.thread .msg'),o=[];while(x){if(x.dataset&&x.dataset.a)o.push(x.tagName+'#'+x.id+'.'+x.className+'='+x.dataset.a);x=x.parentElement}return o.join(' ; ')})()"))
        print('debug2:', await R.evaluate("JSON.stringify({azz:!!document.querySelector('.azz'),sel:document.querySelectorAll('.msg.sel').length})"))
        await R.screenshot(path=os.path.join(TMP, 'm2_azioni.png'))
        await R.click('.azz [data-rz="❤️"]'); await R.wait_for_timeout(200)
        await R.locator('.thread .msg').first.click(); await R.click('.azz [data-a=fissa]'); await R.wait_for_timeout(200)
        await R.locator('.thread .msg').first.click(); await R.click('.azz [data-a=rispondi]'); await R.wait_for_timeout(200)
        await R.click('.rapidi button >> nth=0'); await R.wait_for_timeout(100)
        print('testo dopo rapido:', await R.evaluate("document.querySelector('#fmTxt').value"))
        await R.click('[data-a=invia]'); await R.wait_for_timeout(300)
        # modifica il proprio
        await R.locator('.thread .msg.me').last.click(); await R.click('.azz [data-a=modifica]'); await R.wait_for_timeout(200)
        await R.fill('#fmTxt','Sì, pizza alle 20!'); await R.click('[data-a=invia]'); await R.wait_for_timeout(300)
        # bozza
        await R.fill('#fmTxt','bozza da finire'); await R.dispatch_event('#fmTxt','input'); await R.wait_for_timeout(100)
        await R.screenshot(path=os.path.join(TMP, 'm2_chat.png'), full_page=False)
        print('chat Regia:', await R.evaluate("document.querySelector('.fisso')?.innerText+' // '+[...document.querySelectorAll('.thread .msg')].map(m=>m.innerText.replace(/\\n/g,' ')).join(' || ')"))
        await R.click('[data-a=indietro]'); await R.wait_for_timeout(300); await R.fill('#fmCerca',''); await R.wait_for_timeout(200)
        print('lista con bozza:', await R.evaluate("document.querySelector('#fmLista').innerText.replace(/\\n/g,' | ').slice(0,300)"))
        print('chiavi:', await R.evaluate("JSON.stringify({conv:FM.ui&&0, m:Object.entries(FM.tutti()).map(([k,v])=>k+':'+(v.msgs||[]).map(m=>m.chat+'>'+m.x.slice(0,12)).join('|')), mio:FM.mio().msgs.map(m=>m.chat+'>'+m.x.slice(0,12)), bz:localStorage.getItem(Object.keys(localStorage).find(k=>k.endsWith('bozze'))||'x')})"))
        print('righe:', await R.evaluate("[...document.querySelectorAll('#fmLista .conv')].map(x=>x.dataset.k).join(',')"))
        # silenzia + archivia
        await R.click('#fmLista [data-piu="b-r"]'); await R.click('[data-muta="b-r"]'); await R.wait_for_timeout(200)
        await R.click('#fmLista [data-piu="b-r"]'); await R.click('[data-arch="b-r"]'); await R.wait_for_timeout(200)
        print('lista dopo muta+arch:', await R.evaluate("document.querySelector('#fmLista').innerText.replace(/\\n/g,' | ').slice(0,300)"))
        await R.screenshot(path=os.path.join(TMP, 'm2_lista2.png'))
        # B vede reazione, risposta, fissato
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500)
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(400)
        await E.click('.conv[data-k="tutti"]'); await E.wait_for_timeout(500)
        print('B tutti:', await E.evaluate("(document.querySelector('.fisso')?.innerText||'-')+' // '+[...document.querySelectorAll('.thread .msg')].map(m=>m.innerText.replace(/\\n/g,' ')).join(' || ')"))
        await E.screenshot(path=os.path.join(TMP, 'm2_B.png'))
        # geometria compose vs barra
        print('geom B:', await E.evaluate("JSON.stringify({c:document.querySelector('.compose2').getBoundingClientRect().bottom,nav:document.querySelector('nav').getBoundingClientRect().top,h:innerHeight})"))
        print('errori',eE,eR); await b.close()
asyncio.run(main())
