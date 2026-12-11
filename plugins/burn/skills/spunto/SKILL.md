---
name: spunto
description: >-
  Lo spunto della settimana di BURN: almeno cinque idee, prese da tutti i progetti e anche fuori,
  poi un'intervista sulle idee che interessano. Le idee e il loro esito vanno nel quaderno delle idee.
when_to_use: >-
  Usa quando la persona scrive /burn:spunto, «spunto della settimana» o chiede idee di progetti nuovi
  o di miglioramenti. Di solito il venerdì. Non per il lavoro normale di un progetto.
---

# Spunto della settimana

Ogni messaggio della routine inizia con **BURN ·**.

## Il laboratorio

Le routine di BURN scrivono in una cartella sola, il laboratorio: `$BURN_LAB` se la variabile
esiste, altrimenti `~/Documents/ClaudeCode/burn`. Se la cartella non c'è, chiedi alla persona dove
crearla e creala solo dopo il sì. Qui il file è `idee.md`.

## Come si fa

1. **Leggi prima.** Leggi `idee.md` del laboratorio, se c'è: le idee già proposte e i motivi dei no.
   I no sono i criteri della persona: un'idea nuova non li ripete.
2. **Guarda i progetti.** Leggi `~/.claude/data/handoffs/INDEX.md` (tutti i progetti e il prossimo
   passo) e i todo aperti con `python3 "$ARTURO_CODICE/bin/arturo" todo`.
3. **Proponi almeno cinque idee.** Mescola i miglioramenti dei progetti in corso con idee nuove, fuori
   da quello che c'è. Per ogni idea: cosa è in due righe, cosa le dà vita (un caso vero, con la fonte),
   cosa costa, chi la fa.
4. **Cerca se c'è già.** Prima di proporre un'idea, cerca nei progetti e nei todo se esiste già o se
   qualcuno la copre. Un'idea che c'è già non si propone come nuova.
5. **Intervista.** Chiedi quali idee interessano. Sulle interessanti fai domande per capirle meglio;
   sulle altre chiedi perché non vanno. Il perché di un no diventa un criterio.
6. **Scrivi.** In `idee.md` aggiungi una sezione con la data: le idee, un numero progressivo per
   ognuna, e lo stato (scelta, scartata col motivo, da pensare). Un'idea scelta diventa un todo con
   `arturo todo aggiungi`, solo dopo il sì della persona.

## Cosa non fare

- Non fermarti ai miglioramenti dei progetti in corso: porta anche idee nuove.
- Non proporre un'idea il cui valore sta nel gusto o nell'esperienza della persona, se lei la
  farebbe meglio e prima da sola. Dillo, e offri al massimo un pezzo di supporto.
- Non costruire niente durante lo spunto: si raccolgono idee, non si apre lavoro.

## Finito quando

- Almeno cinque idee proposte, ognuna controllata contro progetti e todo.
- `idee.md` ha la sezione del giorno con lo stato di ogni idea.
- I todo nuovi esistono solo per le idee scelte, dopo il sì.
