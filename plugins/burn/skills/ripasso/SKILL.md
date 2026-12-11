---
name: ripasso
description: >-
  Il ripasso dei todo di BURN: i todo aperti di tutti i progetti, uno per volta. Per ognuno Claude
  controlla prima se è già fatto, poi propone chiudi, scarta, sposta o tieni.
when_to_use: >-
  Usa quando la persona scrive /burn:ripasso, «ripasso dei todo», «rivediamo i todo» o vuole fare
  pulizia nella lista. Non per aggiungere o chiudere un todo singolo (skill todo di Arturo).
---

# Ripasso dei todo

Ogni messaggio della routine inizia con **BURN ·**.

## Come si fa

1. Leggi i todo aperti di tutti i progetti: `python3 "$ARTURO_CODICE/bin/arturo" todo progetti`
   elenca i progetti coi conteggi, poi `arturo todo --progetto NOME` per ognuno.
2. Parti dai più vecchi e da quelli scaduti.
3. **Prima di presentarne uno, controlla il bersaglio.** Guarda file, git e date: il todo può essere
   già fatto o superato. Presenta l'esito: «già fatto il 3/12, commit abc123», oppure cosa manca.
4. Un todo alla volta: titolo, progetto, da quanti giorni è fermo, cosa hai visto. Proponi una delle
   quattro strade: **chiudi**, **scarta**, **sposta** (a un'altra data o a un'altra persona), **tieni**.
5. Scrivi nell'archivio solo dopo la risposta: `arturo todo fatto`, `arturo todo scarta`, ecc.
6. Ogni cinque todo chiedi se continuare.

## Cosa non fare

- Non chiudere né scartare niente da solo.
- Non presentare un todo senza aver controllato il bersaglio: metà dei todo vecchi di solito è già
  fatta o cambiata.

## Finito quando

- Ogni todo visto ha una risposta della persona, scritta nell'archivio.
- A fine giro: quanti chiusi, scartati, spostati, tenuti.
