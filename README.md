# BURN · le routine settimanali

Sette routine per Claude Code con [Arturo](https://github.com/stellakamikaze/arturo). Ogni settimana
aiutano a guardare come lavori con Claude: cosa costa, cosa si ripete, cosa si può buttare, quali idee
nuove ci sono.

| Comando | Cosa fa |
|---|---|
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

## Aggiornare

```
/plugin marketplace update burn
```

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
nella tua cartella dei progetti. Non mandano niente fuori dal Mac. I rapporti restano nel laboratorio.
