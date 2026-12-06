/* Modello di ampliamento per Family. Copia questa cartella, cambia ID e scrivi la pagina.
   Disponibili: FM.datiModulo(ID) / FM.salvaModulo(ID, dati) per i propri dati (cifrati, sincronizzati),
   FM.datiModuloTutti(ID) per i dati di tutti, FM.io() lettera di chi usa l'app, FM.nome(lettera), FM.esc(testo), FM.ora(ms). */
(function () {
  const ID = "modello";
  FM.registra({
    id: ID, nome: "Modello", icona: "🧩",
    pagina(el) {
      const d = FM.datiModulo(ID);
      el.innerHTML = `<div class="card"><h3>Modello</h3><p>Aperto ${d.n || 0} volte su questo telefono.</p></div>`;
      FM.salvaModulo(ID, { n: (d.n || 0) + 1 });
    }
  });
})();
