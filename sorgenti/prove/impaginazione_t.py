import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]')
        await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k in sys.argv[1:] or ['a','b','c','d','e']:
            E,eE=await entra(b,R,k)
            for W in (390,375):
                r=await giro(E,k,W); bad={p:v for p,v in r.items() if v[1]}
                print(k,W,'| disegni:',{p:v[0] for p,v in r.items() if v[0]}, '\n   PROBLEMI:',bad or 'nessuno')
            await E.set_viewport_size({'width':390,'height':844})
            for pg in ['casa','trasporti']:
                await E.evaluate(f"apri('{pg}')"); await E.wait_for_timeout(900); await E.screenshot(path=os.path.join(TMP, f'im_{k}_{pg}.png'))
            print('  errori',eE)
        print('errori Regia',eR); await b.close()
asyncio.run(main())
