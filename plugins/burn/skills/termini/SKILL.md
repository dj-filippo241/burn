---
name: termini
description: >-
  Il quaderno dei termini di BURN: raccoglie i termini tecnici che Claude usa nei campi dove lavora
  per la persona (terminale, codice, servizi, e i campi dei suoi progetti), con cosa vogliono dire in
  una riga e dove li ha incontrati. Poi chiede quali approfondire.
when_to_use: >-
  Usa quando la persona scrive /burn:termini, «quaderno dei termini», «le parole che non capisco» o
  chiede di raccogliere i termini tecnici visti nelle sessioni.
---

# Quaderno dei termini

Ogni messaggio della routine inizia con **BURN ·**.

## Il laboratorio

`$BURN_LAB` se la variabile esiste, altrimenti `~/Documents/ClaudeCode/burn`. Se non c'è, chiedi
dove crearlo. Qui il file è `termini.md`.

## Attrezzi

`estrai.py <cartella-uscita> [dal]` sta nella cartella di questa skill (la «Base directory» che
compare all'avvio). Usa come uscita lo scratchpad. Scrive `corpus/<progetto>.txt`, i testi di Claude
progetto per progetto, e `domande.txt`, le domande della persona («cos'è», «cosa vuol dire»…).

## Come si fa

1. **Il primo giro** (manca `termini.md`): chiedi alla persona quali sono i suoi mestieri. I termini
   dei suoi mestieri li conosce meglio di Claude: restano fuori dal quaderno.
2. Lancia `estrai.py`. Leggi prima `domande.txt`: un termine che la persona ha già chiesto entra di
   sicuro.
3. Nel corpus cerca i termini tecnici dei campi dove Claude lavora per lei: terminale e sistema, codice
   e git, servizi e account, e i campi tecnici dei suoi progetti. Cerca con Python: su testo con
   accenti `grep -o` con limiti di lunghezza può fallire.
4. Per ogni termine: **cosa vuol dire in una riga**, senza altro gergo, e dove l'ha incontrato
   (progetto e data della prima volta). Conta quante volte compare: i più frequenti prima.
5. Scrivi `termini.md` diviso per campo. Al giro dopo aggiungi solo i termini nuovi, con la data.
6. Proponi tre o quattro **pacchetti** da approfondire (per esempio «git in dieci parole») e chiedi
   quale. Un pacchetto scelto si spiega con esempi presi dalle sue sessioni.

## Cosa non fare

- Non mettere nel quaderno i termini dei mestieri della persona.
- Non spiegare un termine con un altro termine non spiegato.
- Non riscrivere le voci che ci sono: si aggiunge.

## Finito quando

- `termini.md` esiste, diviso per campo, con definizione e luogo per ogni termine.
- La persona ha scelto un pacchetto da approfondire, o ha detto di no.
