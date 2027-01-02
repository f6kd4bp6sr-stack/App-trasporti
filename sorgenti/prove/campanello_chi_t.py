"""Campanello · chi scrive (deciso da Marco l'1/1/2027): l'avviso dice il nome di chi ha scritto, anche a telefono bloccato. Il nome viaggia dentro la busta chiusa, come le ore:
il servizio e Apple non lo vedono, e le buste restano tutte lunghe uguali. Il testo del messaggio non c'è mai. Chi ha ancora la versione di prima manda buste senza nome:
per quelle l'avviso resta quello di prima. Gli avvisi qui sono quelli veri del browser."""
import os, base64
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(C); await allinea(R, B, C); T = await Telefono().prepara(B, 'family/b/')

        # 1. nella busta, oltre alle ore, c'è il nome di chi ha scritto, come lo vedono gli altri nella chat. Il testo no
        await T.chiudi(); CF['viste'].clear(); await manda(R, 'Stasera pizza da Bice?'); await R.wait_for_timeout(400); sb, sc = await suonate(T.Q, C)
        atteso(len(sb) == 1 and len(sc) == 1 and sb[0].get('da') == 'Marco' and set(sb[0]) == {'f', 'm', 'n', 'da', 'w'} and sb[0]['w'] == ['r', await R.evaluate("() => FM.mio().at")], f'nella busta: ore e nome di chi scrive, nient\'altro: {sb}')
        corpo = CF['viste'][0]['corpo']; atteso(not re.search(r'pizza|Marco|Bice|Carlo', corpo), 'al servizio non arrivano né il nome né il testo: la busta è chiusa')
        lunghe = {len(x[2]) for x in json.loads(corpo)['b']}; atteso(len(lunghe) == 1, f'le buste sono lunghe uguali: {lunghe}')

        # 2. il telefono che la riceve, ad app chiusa: «Marco ha scritto» e quanti sono da leggere. Poi scrive un'altra persona: un avviso solo, col nome dell'ultima
        await T.consegna(*sb); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere']] and await T.numero() == 1, f'avviso col nome: {await T.avvisi()} {await T.numero()}')
        await manda(C, 'Io porto il dolce'); await C.wait_for_timeout(400); sb2, = await suonate(T.Q); atteso(len(sb2) == 1 and sb2[0].get('da') == 'Carlo', f'la busta di Carlo porta il suo nome: {sb2}'); await T.consegna(*sb2)
        atteso(await T.avvisi() == [['Carlo ha scritto', '2 messaggi da leggere']] and await T.numero() == 2, f'il secondo prende il posto del primo: {await T.avvisi()} {await T.numero()}')

        # 3. chi ha ancora la versione di prima manda buste senza nome: l'avviso è quello di prima
        f = (await T.stato())['f']; t0 = max(sb2[0]['m'])
        await T.consegna({'f': f, 'm': [t0 + 1000], 'n': 1}); atteso((await T.avvisi())[0][0] == 'Nuovi messaggi in famiglia', f'busta senza nome: {await T.avvisi()}')

        # 4. un nome strano non può fermare l'avviso né allungarlo: una riga sola, al più 30 caratteri; se non è un testo, come se non ci fosse
        for da, titolo in (('  Anna\n\tMaria  ', 'Anna Maria ha scritto'), ('x' * 80, 'x' * 30 + ' ha scritto'), (7, 'Nuovi messaggi in famiglia'), ({'a': 1}, 'Nuovi messaggi in famiglia'), ('', 'Nuovi messaggi in famiglia'), ('   ', 'Nuovi messaggi in famiglia')):
            await T.consegna({'f': f, 'm': [t0 + 1000], 'n': 1, 'da': da}); atteso((await T.avvisi())[0][0] == titolo, f'nome {da!r}: {await T.avvisi()}')
        atteso(len(await T.avvisi()) == 1, f'sempre un avviso solo: {await T.avvisi()}')

        # 5. tutto già letto: la busta arriva lo stesso (l'iPhone vuole il suo avviso) ma non resta niente, nemmeno col nome
        await T.apri(); await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letti'); await B.wait_for_timeout(400); await altrove(B); await T.chiudi()
        await T.consegna(*sb2); atteso(await T.avvisi() == [] and await T.numero() == 0, f'già letti: {await T.avvisi()} {await T.numero()}')

        # 6. la prova di Regia dice di chi è, se lo sa
        await T.consegna({'p': 1, 'da': 'Marco'}); atteso(await T.avvisi() == [['🔔 Il campanello funziona', 'È solo una prova di Marco']], f'prova col nome: {await T.avvisi()}')
        await T.consegna({'p': 1}); atteso(await T.avvisi() == [['🔔 Il campanello funziona', 'È solo una prova']], f'prova senza nome: {await T.avvisi()}')

        # 7. il caso più pesante: più di sessanta messaggi da leggere, un nome lungo con lettere che pesano, una chiamata ancora da leggere e tanti inviti. La busta parte lo stesso, intera e lunga come le altre
        await T.apri(); await B.evaluate("() => { FM.profilo({ nome: 'Elisabétta Mariàngela €€€€€€€€€€' }); return FM.sync(); }"); await allinea(R, C); nomeB = await C.evaluate("() => FM.nome('b')"); atteso(len(nomeB) == 30, f'nome di trenta caratteri: {nomeB!r}')
        await scrive(B, [[f'k{i:03d}', (70 - i) / 60000, f'riga {i}'] for i in range(70)]); await allinea(C, R); await suonate(); CF['viste'].clear()
        await manda(B, 'E questo fa settantuno'); await B.wait_for_timeout(500); sc, sr = await suonate(C, R); atteso(len(sc) == 1 and sc[0]['da'] == nomeB and len(sc[0]['m']) == 60 and sc[0]['n'] > 70, f'busta piena: {[(x.get("da"), len(x["m"]), x["n"]) for x in sc]}')
        await B.evaluate("async () => { FM.chiamaTutti(5); for (let i = 1; i < 13; i++) FM.nuovoEvento({ k: 'cena', n: 'Cena ' + i, q: FM.iso(new Date(Date.now() + i * 864e5)) + 'T20:00' }); await FM.sync(); }"); await B.wait_for_timeout(700); sc, sr = await suonate(C, R)
        atteso(len(sc) == 1 and sc[0]['c'][1] == nomeB and sc[0]['e'] == 'nc' and len(sc[0]['i']) == 10 and len(sc[0]['m']) == 60 and sc[0]['da'] == nomeB, f'busta pienissima, con tutto dentro: {[(x.get("c"), x.get("e"), len(x.get("i", [])), len(x["m"])) for x in sc]}')
        atteso({len(x[2]) for v in CF['viste'] for x in json.loads(v['corpo'])['b']} == lunghe, f'lunga come le altre: {[len(x[2]) for v in CF["viste"] for x in json.loads(v["corpo"])["b"]]} {lunghe}')
        atteso(all(len(base64.b64decode(x[2])) <= 4096 for v in CF['viste'] for x in json.loads(v['corpo'])['b']), 'e dentro il limite di Apple (4096)')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
