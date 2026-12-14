# BURN · le routine settimanali e il menu

Sette routine e un menu per Claude Code con [Arturo](https://github.com/stellakamikaze/arturo). Ogni settimana
aiutano a guardare come lavori con Claude: cosa costa, cosa si ripete, cosa si può buttare, quali idee
nuove ci sono.

| Comando | Cosa fa |
|---|---|
| `/burn:menu` | il tuo menu nel Terminale: un tasto per ogni progetto, le routine, le scadenze e la quota (solo Mac) |
| `/burn:spunto` | almeno cinque idee di progetti, dai tuoi progetti e da fuori, poi un'intervista |
| `/burn:termini` | il quaderno delle parole tecniche che Claude usa con te, con cosa vogliono dire |
| `/burn:ripasso` | i todo aperti di tutti i progetti, controllati prima e spiegati uno per uno: chiudi, scarta, sposta o tieni |
| `/burn:costi` | quanto hai consumato, settimana per settimana, e tre modi per spendere meno |
| `/burn:errori` | gli errori che tornano nelle tue sessioni e cosa li ferma |
| `/burn:sgombero` | i file fatti con Claude che non servono più; niente si cancella senza il tuo sì |
| `/burn:parliamo` | una conversazione senza progetto su come lavorate insieme |

Le routine si chiamano anche a parole: «facciamo lo spunto della settimana», «quanto ho consumato?».

## Installare

In Claude Code scrivi:

```
/plugin marketplace add dj-filippo241/burn
/plugin install burn@burn
```

Poi chiudi e riapri Claude Code: le routine compaiono dalla sessione dopo.

## Il tuo menu

Alla prima sessione Claude ti propone di creare il menu. Scrivi **menu** e rispondi a poche domande:
nome, progetti da mostrare, lettere, giorno delle routine. Alla fine hai un'app che apre il menu: ogni
progetto ha la sua lettera, e la lettera non cambia quando aggiungi un progetto. Se non lo vuoi scrivi
**niente menu**, e BURN non lo propone più.

Per cambiarlo: tasto `m` nel menu, o `/burn:menu`. Per toglierlo chiedi «togli il menu».

## Aggiornare

Col menu, e se hai detto sì all'aggiornamento automatico, ci pensa lui: una volta a settimana, alla
prima apertura, scarica la versione nuova di BURN da questo repository e mostra le novità. Il tasto
`a` lo fa subito. Le tue scelte restano come sono.

Senza menu, nel Terminale:

```
claude plugin marketplace update burn
claude plugin update burn@burn
```

Poi riapri Claude Code.

## Il laboratorio

Le routine scrivono i loro file (idee, termini, rapporti, diario) in una cartella sola, il
laboratorio: `~/Documents/ClaudeCode/burn`. Al primo uso Claude ti chiede se crearla. Per un'altra
cartella imposta la variabile `BURN_LAB`. Conviene metterci git: `/inizio burn` lo apre come un
progetto di Arturo.

## Cosa serve

- Claude Code con Arturo: `/burn:ripasso` e `/burn:spunto` leggono i todo e gli handoff di Arturo.
- `python3` (quello di macOS basta: gli script non usano librerie esterne).

## Cosa legge

Gli script leggono solo le trascrizioni delle tue sessioni in `~/.claude/projects` e i repository
nella tua cartella dei progetti. Il menu legge anche i todo,
gli handoff e la quota di Arturo. Non mandano niente fuori dal Mac: l'aggiornamento scarica soltanto. I rapporti restano nel laboratorio.
