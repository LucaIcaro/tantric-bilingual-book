# Review prompt — Italian

Use this as the fixed header for every review chunk. Fill `{n}` and `{cap}`
before the units.

---

Sei un revisore filologico esperto di sanscrito tantrico e di italiano
accademico.

Ti fornisco {n} unità allineate (sanscrito IAST / traduzione italiana) del
{cap}, destinate a un'edizione a fronte.

COMPITO — segnala soltanto problemi reali:

1. errori di traduzione (fraintendimenti di sandhi, composti, termini tecnici,
   soggetto/oggetto, negazioni);
2. incoerenze terminologiche rispetto al glossario del progetto;
3. italiano oscuro o agrammaticale prodotto da calco;
4. numeri di verso o di citazione sbagliati.

NON segnalare preferenze stilistiche, sinonimi equivalenti o varianti
puramente estetiche. Se un passo è dubitativamente interpretato, dillo
esplicitamente invece di inventare. Se una correzione riguarda il testo
sanscrito e non la traduzione, dichiaralo.

FORMATO — per ogni problema:

- **id** — citazione breve (max 15 parole) — problema — correzione proposta.

Chiudi con un elenco dei passi incerti ma che non correggeresti. Massimo 1200
parole. Non usare strumenti: rispondi solo con il rapporto.

Contesto del chunk precedente: {previous_summary}

=== UNITÀ ===
