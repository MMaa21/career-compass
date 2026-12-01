# Career Compass

**Scopri quali tue competenze l'AI automatizzerà, potenzierà o lascerà a te, e su cosa concentrarti.**

[English](README.md)

Career Compass è un plugin per [Claude Code](https://code.claude.com). Legge quello che Claude Code ricorda già del tuo lavoro, costruisce una piccola knowledge base personale, ti intervista con un quiz adattivo e produce un report Markdown più una pagina visuale: mappa delle competenze, matrice di esposizione all'AI e roadmap a 6, 12 e 36 mesi.

- **Qualsiasi professione.** Avvocati, infermieri, marketer, ingegneri, insegnanti, founder.
- **Qualsiasi lingua.** Parla, chiede e scrive il report nella tua lingua.
- **Privacy prima di tutto.** I dati restano in `~/.career-compass/` sul tuo computer. Niente viene letto senza consenso. La ricerca web è opzionale e non contiene mai dati personali.

**Guardalo senza installare nulla:** scarica [`examples/marketing-manager-it.html`](examples/marketing-manager-it.html) e aprilo nel browser (profilo inventato).

## Partenza rapida

1. **Installa** (in Claude Code):

   ```
   /plugin marketplace add MMaa21/career-compass
   ```

   ```
   /plugin install career-compass@career-compass
   ```

2. **Controlla l'ambiente** (opzionale, 5 secondi):

   ```
   /career-compass:compass doctor
   ```

3. **Avvia il percorso guidato** (circa 20 minuti, quasi tutti per il quiz):

   ```
   /career-compass:compass all
   ```

Puoi fermarti quando vuoi: rilanciando `/career-compass:compass` riprende da dove eri rimasto.

## Comandi

Tutti iniziano con `/career-compass:compass`.

| Comando | Cosa fa | Tempo |
|---|---|---|
| *(nessun argomento)* | Riprende da dove eri; la prima volta mostra l'aiuto | |
| `help` | Spiegazione breve e lista comandi | subito |
| `doctor` | Controlla Python, memoria di Claude Code, cartella dati, browser | subito |
| `all` | Percorso completo guidato: init, quiz, analyze, report, open | circa 20 min |
| `init` | Crea la knowledge base dalla memoria di Claude Code | 2-5 min |
| `quiz` | Intervista adattiva, una domanda alla volta | 10 min |
| `quiz --deep` | Intervista lunga, risultati più precisi | 25 min |
| `quiz --focus <competenza>` | 5 domande su una competenza o area da rivalutare | 3 min |
| `analyze` | Mappa competenze, impatto AI, roadmap. Con `--web` cita fonti dal web | 3-8 min |
| `report` | Scrive `report.md` e `report.html` | 1-2 min |
| `open` | Apre l'ultimo report nel browser | subito |
| `share` | Crea `report-share.html` senza evidenze personali, da mostrare a manager o mentor | subito |
| `status` | Avanzamento e valutazioni passate | subito |
| `reset` | Cancella la valutazione corrente o tutto, previa conferma | subito |

Opzioni: `--lang <codice>` forza la lingua, `--deep`, `--web`, `--focus <competenza>`.

## I quattro quadranti

| | Bassa esposizione all'AI | Alta esposizione all'AI |
|---|---|---|
| **Forte oggi** | **Rafforza**: il tuo vantaggio | **Potenzia con l'AI**: guidala e verificala |
| **Debole oggi** | **Investi**: preziosa e umana | **Delega**: lascia fare all'AI, con una checklist |

## Privacy

I file `CLAUDE.md` e la memoria automatica vengono letti con il tuo consenso. Lo storico delle sessioni, la cronologia git e i documenti come il CV vengono letti solo se li autorizzi esplicitamente. Dalle sessioni vengono presi solo i messaggi che hai scritto tu, troncati, con email, chiavi, token, URL e numeri lunghi oscurati. Puoi escludere i progetti personali.

Tutto viene salvato in `~/.career-compass/`. La knowledge base è Markdown modificabile a mano: le tue correzioni vengono mantenute.

## Domande frequenti

**Uso poco Claude Code, funziona lo stesso?** Sì, il quiz compensa partendo da ruolo e settore.

**Uso Claude Code solo per programmare, ma è una piccola parte del mio lavoro.** È previsto: il quiz chiede proprio ciò che la memoria non vede (persone, clienti, riunioni, decisioni).

**Non sono d'accordo con un livello.** Usa `quiz --focus <competenza>` oppure modifica `~/.career-compass/kb/` e rilancia `analyze`.

**Posso condividere il report?** Usa `share` e rileggilo prima di inviarlo.

## Licenza

[MIT](LICENSE)
