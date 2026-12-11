---
name: ripasso
description: >-
  Il ripasso dei todo di BURN: Claude controlla prima tutti i todo aperti di tutti i progetti, poi
  li presenta in un messaggio, ognuno spiegato, con la proposta: chiudi, scarta, sposta o tieni.
when_to_use: >-
  Usa quando la persona scrive /burn:ripasso, «ripasso dei todo», «rivediamo i todo» o vuole fare
  pulizia nella lista. Non per aggiungere o chiudere un todo singolo (skill todo di Arturo).
---

# Ripasso dei todo

Ogni messaggio della routine inizia con **BURN ·**.

## Come si fa

1. Leggi i todo aperti di tutti i progetti con `python3 "$ARTURO_CODICE/bin/arturo" todo`.
   Ripassa quelli della persona e quelli da decidere. Quelli di Claude e quelli fermi si ripassano
   solo se lei lo chiede.
2. **Prima controlla tutti i todo, da solo.** Per ognuno guarda file, git e date: può essere già
   fatto o superato. Leggi le note con `arturo todo mostra ID`. Non chiedere niente finché non hai
   finito il controllo.
3. **Poi presentali tutti in un messaggio solo**: prima gli scaduti, poi gli altri. Ogni todo ha il
   suo paragrafo: titolo e numero, cosa hai trovato e dove, perché conta, la proposta. Le proposte
   sono quattro: **chiudi**, **scarta**, **sposta** (a un'altra data o a un'altra persona), **tieni**.
   Metti per primi quelli già fatti, che chiedono solo di chiudere.
4. La persona risponde una volta sola e nomina solo i numeri che cambiano. Gli altri seguono la
   proposta.
5. Scrivi nell'archivio solo dopo la risposta (`arturo todo fatto`, `scarta`, `modifica --scadenza`,
   `ferma`). Poi controlla lo stato di ogni todo toccato.

## Cosa non fare

- Non chiudere né scartare niente da solo.
- Non presentare un todo senza aver controllato il bersaglio: metà dei todo vecchi di solito è già
  fatta o cambiata.
- Non presentare un todo per messaggio, e non dare una tabella secca: ogni todo va spiegato, e tutti
  stanno nello stesso messaggio.

## Finito quando

- Ogni todo visto ha una risposta della persona, scritta nell'archivio.
- A fine giro: quanti chiusi, scartati, spostati, tenuti.
