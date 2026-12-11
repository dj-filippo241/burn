---
name: sgombero
description: >-
  I file da sgomberare di BURN: cerca nei progetti i file fatti con Claude che non servono più (prove,
  copie, bozze, PDF generati, file non tracciati) e li propone uno per uno. Niente si cancella senza sì.
when_to_use: >-
  Usa quando la persona scrive /burn:sgombero, «file da sgomberare», «facciamo pulizia» o chiede
  quali file non servono più. Di solito il venerdì.
---

# File da sgomberare

Ogni messaggio della routine inizia con **BURN ·**.

## Come si fa

1. Cerca nella cartella dei progetti (`$PROJECTS_BASE`, di solito `~/Documents/ClaudeCode`) i file
   creati con Claude che non servono più:
   - file non tracciati da git (`git status --short` in ogni progetto);
   - prove, copie e bozze (nomi con `prova`, `copia`, `old`, `bak`, `.prima`, `v1`, `vecchio`);
   - PDF e immagini generati che hanno già un sorgente;
   - cartelle di copie fatte a mano.
2. Per ogni gruppo: percorso, data, peso (`du -sh`), e perché credi che non serva. Una prova: il
   commit che l'ha superata, il file che la sostituisce.
3. Prima di proporre, controlla che niente usi il file: cerca il nome nei progetti (`grep -r`).
4. La persona decide gruppo per gruppo.
5. Col sì, il file va nel Cestino (`mv` in `~/.Trash/`), mai `rm`. Poi verifica che il progetto
   funzioni ancora (test, se ci sono).
6. Ciò che resta in sospeso lo scrivi in `sgombero.md` del laboratorio (`$BURN_LAB`, altrimenti
   `~/Documents/ClaudeCode/burn`), così il prossimo giro riparte da lì.

## Cosa non fare

- Non cancellare niente senza il sì, e mai definitivamente.
- Non toccare file di altri programmi, librerie di foto o musica, backup.
- Non spostare file che un progetto usa ancora.

## Finito quando

- Ogni gruppo proposto ha una risposta.
- I file scelti sono nel Cestino, e il totale liberato è detto in una riga.
- Le voci in sospeso sono in `sgombero.md`.
