---
name: errori
description: >-
  Gli errori della settimana di BURN: legge le trascrizioni degli ultimi 7 giorni di tutti i progetti,
  trova le correzioni della persona, i comandi rifiutati, i permessi che bloccano e il lavoro rifatto,
  e per un errore che torna propone una regola. Rapporto nel laboratorio.
when_to_use: >-
  Usa quando la persona scrive /burn:errori, «errori della settimana», «cosa sbagli sempre», «cosa
  si ripete» o chiede quali errori tornano. Di solito il venerdì.
---

# Errori della settimana

Ogni messaggio della routine inizia con **BURN ·**.

## Il laboratorio

`$BURN_LAB` se la variabile esiste, altrimenti `~/Documents/ClaudeCode/burn`. Se non c'è, chiedi
dove crearlo. Qui i rapporti sono `errori-ricorrenti-AAAA-MM-GG.md`.

## Attrezzi

`errori.py <cartella-uscita> [dal]` sta nella cartella di questa skill (la «Base directory» che
compare all'avvio). Scrive `utente.txt` (i messaggi della persona) ed `errori.txt` (gli errori degli
strumenti, col comando che li ha causati). Usa come uscita lo scratchpad della sessione. Con un
secondo account di Claude Code: `BURN_ALTRE_CONFIG=~/.claude-lavoro python3 errori.py ...`.

## Come si fa

1. Lancia `errori.py` e leggi i due file. Sono lunghi: leggili a pezzi, con Python per cercare.
2. Cerca quattro segnali:
   - **correzioni** della persona: «no», «non così», «te l'avevo detto», «di nuovo», una domanda
     rifatta;
   - **comandi rifiutati**: errori con «denied», «blocked», «rifiutato»;
   - **permessi che bloccano**: lo stesso tipo di comando fermato più volte;
   - **lavoro rifatto**: lo stesso file scritto e riscritto, la stessa richiesta in più sessioni.
3. Raggruppa: un errore conta se torna almeno due volte, in due sessioni o due progetti.
4. Leggi i rapporti passati `errori-ricorrenti-*.md`: un errore già visto che torna vale di più, e
   la regola di allora non ha funzionato.
5. Per ogni errore che torna proponi un rimedio: una riga nel `CLAUDE.md` del progetto o in quello
   personale, una memoria, oppure una segnalazione ad Arturo con `/segnala`. Ogni proposta porta i
   casi veri: data, progetto, cosa è successo.
6. Scrivi il rapporto e chiedi alla persona quali rimedi applicare. Applica solo quelli col sì.

## Cosa non fare

- Non contare le correzioni con un grep di parole chiave sulle trascrizioni intere: prende anche il
  testo delle skill e dei comandi. Leggi solo `utente.txt`.
- Non scrivere regole senza il sì, e non mandare segnalazioni senza il sì.
- Non dare una causa senza la prova: il messaggio, l'errore, la data; oppure «deduzione mia».

## Finito quando

- Il rapporto è nel laboratorio: ogni errore coi casi, il rimedio proposto e la risposta.
- I rimedi scelti sono applicati e verificati.
