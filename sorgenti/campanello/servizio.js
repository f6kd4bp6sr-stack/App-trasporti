// Campanello di famiglia. Riceve buste già chiuse e le consegna ad Apple, che le porta agli iPhone di casa.
// Non può aprirle, e non salva né annota niente.
export default {
  async fetch(richiesta) {
    const rispondi = (stato, testo) => new Response(testo, { status: stato, headers: { "Access-Control-Allow-Origin": "*", "Cache-Control": "no-store" } });
    if (richiesta.method !== "POST") return rispondi(405, "Campanello pronto");
    let dati;
    try { dati = JSON.parse((await richiesta.text()).slice(0, 100000)); } catch { return rispondi(400, "richiesta non valida"); }
    if (!dati || !/^[\w-]{87}$/.test(dati.k) || !Array.isArray(dati.b) || dati.b.length > 20) return rispondi(400, "richiesta non valida");
    return rispondi(200, JSON.stringify(await Promise.all(dati.b.map(b => consegna(dati.k, b)))));
  }
};

// chiave: quella pubblica di chi manda. Apple consegna solo le buste firmate con la chiave a cui il telefono si è iscritto
async function consegna(chiave, busta) {
  try {
    const [indirizzo, firma, corpo] = busta, u = new URL(indirizzo);
    if (u.protocol !== "https:" || !u.hostname.endsWith(".push.apple.com")) return 0;
    const risposta = await fetch(u, {
      method: "POST", redirect: "manual", body: Uint8Array.from(atob(corpo), c => c.charCodeAt(0)),
      headers: {
        "Authorization": "vapid t=" + firma + ", k=" + chiave, "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream",
        "TTL": "604800", "Urgency": "high", "Topic": "messaggi"
      }
    });
    return risposta.status;
  } catch { return 0; }
}
