# Pubblicare una news

Le news sono file Markdown nella cartella `content/`. Il generatore crea le pagine
HTML e aggiorna le anteprime in `index.html`; non serve alcun programma sul
server di produzione.

## Preparazione

Occorrono Python 3.11 o successivo e la dipendenza Markdown, da installare una
sola volta dalla cartella principale del repository:

```sh
python -m pip install -r scripts/requirements.txt
```

## Scrivere e generare

Copiare `content/2026/!_template.md` in un nuovo file, ad esempio
`content/2026/dicembre.md`, e sostituire i testi di esempio. Il generatore
ignora i file chiamati `!_template.md`.

La struttura di una news è:

```markdown
+++
titolo = "Dicembre 2026: le nostre novità"
data = 2026-12-01
percorso = "articoli/2026/dicembre.html"
+++

Il primo paragrafo è l'anteprima, pubblicata anche nella home.

Qui continua la news. [Scopri il progetto](https://esempio.it).
```

Usare una riga vuota tra i paragrafi. Il primo deve essere un paragrafo
Markdown, senza HTML: viene riportato automaticamente anche nell'articolo.
Per i collegamenti usare `[testo](indirizzo)`; i collegamenti relativi si
scrivono rispetto alla pagina articolo e vengono adattati per la home.
Scegliere un percorso unico nella forma `articoli/anno/nome.html`, con anno
uguale a quello della data e nome composto da lettere minuscole, numeri e
trattini. La data serve per ordinare le news, dalla più recente, e verificare
l'anno del percorso: non viene inserita né visualizzata nell'HTML. Per mostrarla,
scriverla anche nel titolo o nel testo.

Sono facoltativi `etichetta` (testo del link nella home), `titolo_pagina`
(titolo nella scheda del browser) e `descrizione` (meta description).
Il generatore aggiunge automaticamente ` | Giochiamoci!` al titolo della scheda:
se si usa `titolo_pagina`, scriverlo senza il nome del sito. Altrimenti viene
usato il campo `titolo`.
Il generatore non inserisce un link canonical nelle news, perché la versione di
test può essere diversa da quella in produzione o non ancora pubblicata.
I valori testuali TOML vanno tra virgolette doppie; eventuali virgolette doppie
nel testo si scrivono `\"`.

Eseguire:

```sh
python scripts/generate_news.py
```

Controllare le pagine generate e non modificare direttamente la porzione di
`index.html` tra `NEWS:INIZIO` e `NEWS:FINE`, né le pagine articolo generate:
le modifiche vanno fatte nei file Markdown. Per controllare se gli HTML sono
aggiornati senza modificarli usare `python scripts/generate_news.py --check`.
I link HTML presenti in alcune vecchie news mantengono la loro impaginazione.

## Pubblicazione

1. Aggiungere a Git il Markdown, `index.html` e le pagine articolo create o
   modificate. I nuovi HTML devono essere già aggiunti a Git prima del passo
   successivo.
2. Eseguire `python scripts/generate_sitemap.py` e aggiungere `sitemap.xml` a
   Git. L'hook pre-commit configurato in questo repository aggiorna anch'esso la
   sitemap, ma non genera le news.
3. Eseguire commit e push secondo la normale procedura di GitHub Pages.
   Verificare la home e l'articolo nell'ambiente di test.
4. Per la produzione, caricare via FTP `index.html`, gli HTML degli articoli
   interessati e `sitemap.xml`, mantenendo le stesse cartelle del repository.
   Il server non deve installare Python né elaborare Markdown.

Il generatore non elimina vecchi HTML: se una news viene rimossa o rinominata,
occorre gestire esplicitamente la vecchia pagina e la relativa URL.
