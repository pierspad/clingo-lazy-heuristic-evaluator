# Selezionare le pagine del PDF

Dalla radice del repository, con Python 3 e `poppler-utils`:

```sh
python3 presentazione/tools/select_pdf_pages.py presentazione/discussione.pdf presentazione/discussione-solo-principali.pdf --index presentazione/pagine-principali.txt
```

L'indice usa le **pagine fisiche**, a partire da 1, e ammette commenti `#`, righe multiple e intervalli. Attualmente le pagine 1–10 includono i ringraziamenti; le riserve iniziano a pagina 11.

Per una selezione personalizzata, anche in ordine diverso:

```sh
python3 presentazione/tools/select_pdf_pages.py presentazione/discussione.pdf /tmp/selezione.pdf --pages '1-10,12,15-end'
```

`end` indica l'ultima pagina. Input e output devono essere diversi. Il contenuto rimane vettoriale; lo script ricompone le pagine senza rasterizzarle. La numerazione stampata nelle slide non viene modificata. Dopo aver riordinato o aggiunto slide, aggiornare l'indice.
