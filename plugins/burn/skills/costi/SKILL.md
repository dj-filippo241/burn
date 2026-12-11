---
name: costi
description: >-
  I costi della settimana di BURN: estrae dalle trascrizioni quanto ha consumato Claude, settimana per
  settimana, lo confronta coi commit e i todo chiusi, trova dove si spende senza risultato e propone al
  massimo tre modi per spendere meno. Rapporto nel laboratorio.
when_to_use: >-
  Usa quando la persona scrive /burn:costi, «costi della settimana», «quanto ho consumato», «perché
  arrivo al limite» o chiede come spendere meno quota. Di solito il venerdì.
---

# Costi della settimana

Ogni messaggio della routine inizia con **BURN ·**.

## Il laboratorio

`$BURN_LAB` se la variabile esiste, altrimenti `~/Documents/ClaudeCode/burn`. Se non c'è, chiedi
dove crearlo. Qui i rapporti sono `consumo-AAAA-MM-GG.md`.

## Attrezzi

Gli script stanno nella cartella di questa skill (la «Base directory» che compare all'avvio).
I dati intermedi vanno nello scratchpad della sessione, non nel laboratorio.

- `consumo.py dati.json [giorni]`: estrae i token, una riga per messaggio. Default 90 giorni.
- `settimana.py dati.json [dal]`: la tabella per settimana, coi commit di tutti i progetti e i todo
  chiusi di Arturo.
- `spreco.py dati.json [dal]`: sessioni senza commit, letture ripetute, agenti, ripartenze a freddo.
- `immagini.py dati.json [dal]`: quanto pesano le sessioni piene di immagini e screenshot.

Il **peso** è una stima della quota: i token pesati coi prezzi relativi delle API (input 1, scrittura
in cache 1,25-2, lettura dalla cache 0,1, output 5). Serve a confrontare, non è un conto in euro.

## Come si fa

1. Lancia `consumo.py`, poi `settimana.py`, `spreco.py` e `immagini.py` sullo stesso `dati.json`.
2. Leggi i rapporti passati `consumo-*.md` del laboratorio, se ci sono: confronta con l'ultima settimana.
3. Cerca dove si spende senza risultato:
   - sessioni pesanti senza commit;
   - file di testo riletti più volte nella stessa sessione;
   - agenti (subagenti) che pesano più del lavoro che portano;
   - ripartenze a freddo: una sessione lasciata ferma che ricarica tutto il contesto.
4. Proponi **al massimo tre** modi per spendere meno, ognuno col caso vero che lo motiva (sessione,
   data, numero).
5. Scrivi il rapporto `consumo-AAAA-MM-GG.md`: la tabella, cosa è cambiato, le tre proposte.

## Cosa non fare

- Non contare come letture ripetute le immagini con lo stesso nome: sono anteprime rifatte, contenuto
  nuovo.
- Non dare una causa senza la prova: il numero e la sessione, oppure «deduzione mia».
- Non cambiare impostazioni o abitudini da solo: le proposte le sceglie la persona.

## Finito quando

- Il rapporto è nel laboratorio, con la tabella e al massimo tre proposte motivate.
- La persona ha detto quali proposte provare.
