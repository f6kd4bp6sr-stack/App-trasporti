/* «Carte» da sola: monta la pagina del gioco e le poche impostazioni. Il motore c'è solo per stile, suoni, sfondi e salvataggio sul telefono:
   senza collegamento non parla con nessuno (nessuna chiave, nessuna rete). */
(() => {
  "use strict";
  const $ = id => document.getElementById(id), NOME = "carte-app-nome";
  const leggi = k => { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } };
  if (!window.FM || !FM.moduli || !FM.moduli.carte) { $("guasto").textContent = "Le carte non si sono caricate: chiudi e riapri l'app."; return; }
  try { FM.ui.stile(); FM.accento(document.documentElement, "#b8860b"); } catch (e) {} /* lo stile comune di schede e tasti, lo stesso di Family; l'oro delle scritte nella versione che si legge */
  const gioco = $("gioco"), corpo = $("impCorpo");
  const disegna = () => { try { FM.apriModulo && FM.apriModulo("carte"); FM.moduli.carte.pagina(gioco); } catch (e) { gioco.innerHTML = '<p id="guasto">Qualcosa non va: chiudi e riapri l\'app.</p>'; } };
  function impostazioni() { const sf = FM.sfondi.di("carte") || "no";
    corpo.innerHTML = `<div class="card"><h3>Il tuo nome</h3><p>Compare sulla tua scheda dei punti.</p><input id="impNome" maxlength="14" autocomplete="off" placeholder="Io" value="${FM.esc(leggi(NOME))}"></div>
      <div class="card"><h3>Sfondo</h3><div class="riga">${[["pergamena", "📜 Pergamena"], ["tappeto", "🟢 Tappeto verde"], ["no", "Nessuno"]].map(x => `<button type="button" class="mini${sf === x[0] ? "" : " alt"}" data-sf="${x[0]}" aria-pressed="${sf === x[0]}">${x[1]}</button>`).join("")}</div></div>
      ${FM.suoni.scheda()}`;
    const ps = corpo.querySelector(".card:last-child p"); if (ps) ps.textContent = "Dadi, punti e mosse con il loro suono. Per sentirli il telefono non deve essere in silenzioso."; /* la scheda è quella di Family: qui si parla solo delle carte */
    $("impNome").onchange = e => { try { localStorage.setItem(NOME, e.target.value.trim().slice(0, 14)); } catch (x) {} location.reload(); }; /* il nome entra nella prossima partita: si riparte dalla pagina */ }
  corpo.onclick = e => { const b = e.target.closest("[data-sf],[data-a]"); if (!b) return;
    if (b.dataset.sf) { FM.sfondi.scegli("carte", b.dataset.sf); impostazioni(); disegna(); return; }
    if (FM.suoni.azione(b.dataset.a)) impostazioni(); };
  $("ver").textContent = "versione " + String(window.FM_VER || "").slice(0, 6);
  disegna(); impostazioni();
  if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
})();
