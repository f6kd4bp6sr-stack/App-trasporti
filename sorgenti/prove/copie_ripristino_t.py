import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio, json
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'b'); await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); FM.invia('Messaggio prima della copia'); FM.sync()"); await E.wait_for_timeout(1500)
        await R.evaluate("localStorage.removeItem(Object.keys(localStorage).find(k=>k.endsWith('copiaG'))||'x'); FM.sync()"); await R.wait_for_timeout(1500)
        async def apri():
            await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=bacheca]'); await R.wait_for_timeout(200); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(500)
            if not await R.locator('#fmCopie').is_visible(): await R.locator('#fmCorpo h2', has_text='Sicurezza').click()
        await apri(); await R.wait_for_timeout(900)
        print('1. copia automatica:', await R.evaluate("document.querySelector('#fmCopie').innerText.replace(/\\n/g,' | ')"))
        await R.evaluate("document.querySelector('#fmCopie').scrollIntoView({block:'center'})"); await R.screenshot(path=os.path.join(TMP, 'copie_1.png')); print('   n:', await R.evaluate("[...document.querySelectorAll('[data-crip]')].map(x=>{let p=x,o=[];while(p&&p.id!=='fmRegia'){if(p.id||p.hidden)o.push((p.id||p.tagName)+(p.hidden?'[hidden]':'')+(getComputedStyle(p).display==='none'?'[none]':''));p=p.parentElement}return o.join('<')}).join(' ;; ')")); print('   vis:', await R.evaluate("JSON.stringify((r=>({w:r.width,h:r.height,top:r.top}))(document.querySelector('[data-crip]').getBoundingClientRect()))+' menu:'+document.getElementById('fmMenu').className+' regia:'+document.getElementById('fmRegia').hidden"))
        gid=list(G.keys())[-1]; print('   file nello spazio:', sorted(G[gid].keys()))
        # disastro 1: sparisce il file di b e quello di Regia viene rovinato
        G[gid].pop('b.fm'); G[gid].pop('b.sig'); G[gid]['r.fm']={'content':'rovinato'}
        await R.click('[data-crip]'); await R.wait_for_timeout(2500)
        print('2. dopo il ripristino nello stesso spazio:', sorted(G[gid].keys()), '| r.fm rovinato?', G[gid]['r.fm']['content']=='rovinato', '| stato:', await R.evaluate("FM.stato.fase+' '+FM.stato.err"))
        atteso('b.fm' in G[gid] and G[gid]['r.fm']['content']!='rovinato', 'ripristino nello stesso spazio: i file tornano')
        print('   Regia vede ancora il messaggio di b:', await R.evaluate("JSON.stringify((FM.tutti().b||{msgs:[]}).msgs.map(m=>m.x))"))
        await apri(); await R.wait_for_timeout(900)
        print('   copie ora:', await R.evaluate("[...document.querySelectorAll('#fmCopie .row')].map(r=>r.innerText.replace(/\\n/g,' ')).join(' || ')"))
        # copia a mano + esportazione su file (qui: scaricamento)
        await R.click('[data-a=copiaOra]'); await R.wait_for_timeout(1200); print('3. a mano:', await R.inner_text('#fmCopieErr'))
        async with R.expect_download() as dl: await R.locator('[data-cexp]').first.click()
        d=await dl.value; path=os.path.join(TMP, 'copia_prova.json'); await d.save_as(path); x=json.load(open(path)); print('   file esportato:', d.suggested_filename, '| file dentro:', sorted(x['files'].keys()), '| contiene la chiave?', 'key' in json.dumps(x) and False)
        chiave=await R.evaluate("FM.cfg().key"); print('   chiave di famiglia nel file esportato:', chiave in open(path).read())
        atteso(chiave not in open(path).read() and 'ghp_test' not in open(path).read(), 'il file esportato non contiene chiave né token')
        # disastro 2: lo spazio viene cancellato del tutto → ripristino da file
        del G[gid]; await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200); print('4. spazio cancellato → stato:', await R.evaluate("FM.stato.fase+' · '+FM.stato.err"))
        await apri(); await R.wait_for_timeout(700); await R.set_input_files('#fmCopiaFile', path); await R.wait_for_timeout(3000)
        g2=list(G.keys())[-1]; print('   spazio nuovo:', g2!=gid, sorted(G[g2].keys()), '| cfg aggiornata:', (await R.evaluate("FM.cfg().gist"))==g2, '| stato:', await R.evaluate("FM.stato.fase+' '+FM.stato.err"))
        atteso(g2!=gid and 'b.fm' in G[g2] and (await R.evaluate('FM.cfg().gist'))==g2 and (await R.evaluate('FM.stato.fase'))=='ok', 'spazio cancellato: ripristino in uno spazio nuovo')
        # file sbagliato e copia con un'altra chiave
        open(os.path.join(TMP,'copia_falsa.json'),'w').write(json.dumps({'v':1,'files':{'r.fm':'abc','../x':'y'}}))
        await apri(); await R.wait_for_timeout(700); await R.set_input_files('#fmCopiaFile',os.path.join(TMP,'copia_falsa.json')); await R.wait_for_timeout(800); print('5. file non valido:', await R.inner_text('#fmCopieErr'))
        open(os.path.join(TMP,'copia_altra.json'),'w').write(json.dumps({'v':1,'k':'x','t':1,'files':{'r.fm':'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'}}))
        await R.set_input_files('#fmCopiaFile',os.path.join(TMP,'copia_altra.json')); await R.wait_for_timeout(1200); print('   altra chiave:', await R.inner_text('#fmCopieErr'), '| spazio intatto:', sorted(G[g2].keys()))
        atteso('altra chiave' in await R.inner_text('#fmCopieErr'), 'una copia con un\'altra chiave viene rifiutata')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
