---
name: menu
description: >-
  Il menu di BURN: una breve intervista e la persona ha il suo menu nel Terminale, con un'app da
  aprire, una lettera fissa per ogni progetto, le routine, le scadenze e la quota. Si aggiorna una
  volta a settimana. Rilanciata, cambia il menu che c'è. Solo Mac.
when_to_use: >-
  Usa quando la persona scrive /burn:menu, risponde «menu» o «niente menu» all'invito di BURN, o
  chiede «voglio il mio menu», «cambia una lettera», «nascondi un progetto», «togli il menu».
---

# Il menu di BURN

Ogni messaggio della routine inizia con **BURN ·**. Parla semplice: chi risponde può non essere un
programmatore.

Gli script stanno nella cartella di questa skill (la «Base directory» che compare all'avvio): qui
sotto `<skill>`. Le scelte stanno in `~/.local/share/burn/menu.json` (o in `$BURN_MENU`).

## Prima volta: la sessione iniziale

1. Se il computer non è un Mac, dillo e fermati: il menu non funziona altrove, le altre routine sì.
2. Lancia `python3 "<skill>/menu.py" --scopri`. Elenca i progetti, l'ultimo lavoro e una lettera
   proposta per ognuno. Non scrive niente.
3. Spiega in due righe cosa avrà: un'app che apre il menu, e un tasto per entrare in ogni progetto.
4. Fai l'intervista **in un messaggio solo**. Mostra la tabella lettera → progetto, poi chiedi:
   - **Il nome** del menu e dell'app. Proposta: BURN.
   - **I progetti**: quali nascondere, quali chiamare con un altro nome, quali lettere cambiare. Se
     un progetto sta in un'altra cartella, chiedi quale.
   - **I giorni**: un progetto da mettere in cima in un giorno fisso. Proposta: nessuno.
   - **Le routine settimanali** (spunto, costi, errori, sgombero): in che giorno mostrarle. Proposta:
     venerdì.
   - **L'aggiornamento**: una volta a settimana il menu scarica da GitHub la versione nuova di BURN e
     la installa. È codice scritto da altri che gira sul suo Mac: serve un sì chiaro. Senza, aggiorna
     a mano col tasto `a`.
   - **Il Dock**: se vuole l'icona lì. Il Dock sparisce e torna per un secondo.
   Chiudi con: «Scrivi **va bene** per le proposte, oppure dimmi cosa cambi. Per l'aggiornamento
   automatico e il Dock dimmi **sì** o **no**».
5. Scrivi `menu.json` (sotto). Poi `python3 "<skill>/menu.py" --controlla`: correggi finché è a posto.
6. Installa: `python3 "<skill>/installa.py"`, con `--dock` solo se ha detto sì.
7. Lancia `python3 "<skill>/menu.py" --mostra` e mostra la schermata. Chiedi se va bene.
8. Di' come si apre: l'app in `~/Applications`, o l'icona nel Dock. Alla prima apertura il Mac chiede
   se l'app può controllare il Terminale: deve premere **OK**, altrimenti il menu non parte.

## menu.json

```json
{
  "nome": "BURN",
  "base": "~/Documents/ClaudeCode",
  "progetti": {
    "sito-nuovo": {"lettera": "n", "etichetta": "Sito del negozio"},
    "tesi": {"lettera": "i", "percorso": "~/Documents/tesi"}
  },
  "nascosti": ["prove"],
  "in_cima": {"lunedì": "sito-nuovo"},
  "giorno_routine": "venerdì",
  "aggiorna": false
}
```

- La chiave di un progetto è il nome della cartella. `etichetta` è il nome mostrato, `percorso` serve
  solo se la cartella sta fuori da `base`.
- Una lettera sola per progetto. Le lettere `s t d k e f p c m a q` sono dei comandi fissi. Finite le
  minuscole si usano le maiuscole.
- `base` è quella stampata da `--scopri`. Un progetto in `nascosti` non occupa una lettera.
- `giorno_routine`: un giorno in minuscolo, oppure `null` per vedere le routine sempre.
- Un progetto nuovo riceve da solo una lettera libera alla prima apertura. Le altre non si spostano.

## Quando il menu c'è già

Leggi `menu.json`, chiedi cosa cambiare e modifica solo quello. Poi `--controlla` e `--mostra`.
Rilancia `installa.py` solo se cambia il nome. Il menu legge le scelte a ogni tasto: se è aperto, basta
premerne uno.

## L'aggiornamento settimanale

Con `"aggiorna": true`, alla prima apertura dopo sette giorni il menu aggiorna il plugin e sé stesso,
e mostra le novità. `menu.json` non cambia. Se manca la rete riprova il giorno dopo. Le routine nuove
valgono dalle sessioni aperte dopo. Per spegnerlo: `"aggiorna": false`.

## Se la persona non lo vuole

- Dice no all'invito: `python3 "<skill>/installa.py" --no-grazie`. BURN non lo propone più.
- Vuole toglierlo: `python3 "<skill>/installa.py" --togli`. App e menu vanno nel Cestino.

## Cosa non fare

- Non mettere l'aggiornamento automatico o l'icona nel Dock senza un sì esplicito: «va bene» da solo
  non basta per questi due.
- Non cambiare le lettere che la persona usa già, se non lo chiede.
- Non toccare il suo `.zshrc`.

## Finito quando

- `--controlla` dice «a posto» e la persona ha visto la sua schermata.
- L'app esiste, e la persona ha detto che si apre.
