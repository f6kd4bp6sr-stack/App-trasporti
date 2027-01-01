// Campanello di famiglia. Riceve buste già chiuse e le consegna ad Apple, che le porta agli iPhone di casa.
// Non può aprirle, e non salva né annota niente.
const CHIAVE = "__CHIAVE__"; // pubblica: serve a riconoscere la famiglia, non apre le buste

export default {
  async fetch(richiesta) {
    const rispondi = (stato, testo) => new Response(testo, { status: stato, headers: { "Access-Control-Allow-Origin": "*", "Cache-Control": "no-store" } });
    if (richiesta.method !== "POST") return rispondi(405, "Campanello pronto");
    let dati;
    try { dati = JSON.parse((await richiesta.text()).slice(0, 100000)); } catch { return rispondi(400, "richiesta non valida"); }
    if (!dati || dati.k !== CHIAVE || !Array.isArray(dati.b) || dati.b.length > 20) return rispondi(403, "non riconosciuto");
    return rispondi(200, JSON.stringify(await Promise.all(dati.b.map(consegna))));
  }
};

async function consegna(busta) {
  try {
    const [indirizzo, firma, corpo] = busta, u = new URL(indirizzo);
    if (u.protocol !== "https:" || !u.hostname.endsWith(".push.apple.com")) return 0;
    const risposta = await fetch(u, {
      method: "POST", redirect: "manual", body: Uint8Array.from(atob(corpo), c => c.charCodeAt(0)),
      headers: {
        "Authorization": "vapid t=" + firma + ", k=" + CHIAVE, "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream",
        "TTL": "604800", "Urgency": "high", "Topic": "messaggi"
      }
    });
    return risposta.status;
  } catch { return 0; }
}
