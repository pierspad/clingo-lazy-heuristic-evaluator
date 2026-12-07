# Copione della discussione

9 slide principali + 10 riserve. Il confronto principale è gc / la; lc è un controllo secondario.

**Parole del parlato:** 719. **Stima:** 5 min 20 s a 135 parole/min, 4 min 58 s a 145 parole/min, escluse le pause. Limite previsto: 7 minuti.

Il testo da leggere è soltanto nei blocchi **Da dire**. Le note sono promemoria brevi.

## 1. Titolo

**Da dire.**
Buongiorno, sono Pierpaolo Spadafora e vi presento il mio lavoro sul design di un propagatore custom in clingo per la valutazione lazy delle euristiche di dominio.

**Nota.** Il componente usa l’interfaccia pubblica Heuristic già esistente.

---

## 2. ASP, euristiche e architetture

**Da dire.**
ASP permette di descrivere dichiarativamente le soluzioni di un problema combinatorio. Le euristiche di dominio suggeriscono quali rami della ricerca esplorare prima.
Clingo prima istanzia le regole con il grounder e poi cerca le soluzioni con il solver. Quando i pesi euristici dipendono da aggregati, può essere necessario enumerare moltissime istanze.
Alpha istanzia invece le regole durante la ricerca, riducendo la materializzazione iniziale e aggiungendo lavoro nei passi di ricerca.
L’obiettivo della tesi è portare la valutazione dinamica delle euristiche dentro clingo, conservando il grounding ordinario del problema.

**Nota.** Grounding significa produrre istanze delle regole senza variabili.

---

## 3. Perché la negazione Alpha-like aiuta BSP e PUP

**Da dire.**
Il confronto principale è fra gc, con direttive native di clingo, e la, con valutazione lazy e lettura Alpha-like.
In gc, not a è soddisfatto quando a è assegnato falso. In la basta che a non sia vero: quindi la guardia vale anche se è libero.
Nel BSP, quando c di X diventa falso, le regole del problema fissano già b di X. L’euristica arriva quindi troppo tardi per scegliere quel target.
Nel PUP, l’euristica ripete la guardia negativa della regola che deriva il collocamento: soddisfarla determina già il target.
La lettura Alpha-like permette invece di guidare queste scelte mentre sono ancora libere. Cambia la guida, non i vincoli del problema.

**Nota.** La politica più restrittiva di lc non è il motivo di questo blocco: lo conferma l’ablazione locale.

---

## 4. Il propagatore e i due backend

**Da dire.**
Il propagatore usa l’interfaccia pubblica Heuristic. Le descrizioni sono termini strutturati nel C++ e stringhe contenenti clausole nel Prolog. Init le legge e collega gli atomi ai letterali del solver.
Nel C++, propagate aggiorna aggregati e classifica, decide sceglie il miglior target libero e undo ripristina lo stato dopo il backtracking.
Nel Prolog, propagate e undo sincronizzano i valori di verità. Decide interroga le regole sullo stato corrente e seleziona la proposta migliore.
Il C++ mantiene i risultati incrementalmente; Prolog offre maggiore espressività, ma rivaluta le query. Senza proposte applicabili, decide lascia scegliere il solver.

**Nota.** Propagate mantiene la guida: questo componente non aggiunge clausole al problema.

---

## 5. Risultati BSP

**Da dire.**
Nel Balanced Sum Problem dividiamo i numeri fra due insiemi, con differenza delle somme al massimo uno. L’euristica preferisce il numero libero più grande nell’insieme più leggero.
A n uguale a centoventi, gc richiede oltre duecentotrentamila scelte; la ne richiede centoventi, senza conflitti, e impiega quattro centesimi di secondo nella ricerca.
La valuta e aggiorna i pesi usando le somme parziali. La simulazione ground ga ricostruisce questa guida fino a n uguale a cinquanta; poi i pesi saturano il campo a sedici bit di clasp.
Resta però il grounding del programma base: in la costa ancora circa centocinquantaquattro secondi. Una formulazione più compatta del vincolo riduce anche questo costo.

**Nota.** 0,04 s è il solving; circa 154 s è il costo fuori dal solving, dominato dal grounding.

---

## 6. HRP: guida con grounding piccolo

**Da dire.**
Nel House Reconfiguration Problem riconfiguriamo oggetti, armadi e stanze, con una preferenza euristica per il riuso della configurazione precedente.
L’euristica non contiene aggregati dinamici: qui osserviamo soprattutto l’effetto delle guardie negative.
A venti persone, gc richiede duemilatrecentonovantasette scelte; la ne richiede centoventidue, senza conflitti.
In gc, le guardie bloccano le regole preferite di collocamento mentre altre direttive restano attive. La lettura Alpha-like rende disponibili prima quelle regole.
Il grounding è piccolo. La ricerca migliora, ma su questa istanza la baseline senza euristica resta più veloce nel tempo totale.

**Nota.** lc resta un controllo secondario; il grafico principale confronta gc, la e baseline.

---

## 7. Confronto fra sistemi

**Da dire.**
La tabella confronta le stesse istanze e include clingo senza euristiche.
Nel BSP gc impiega quattrocentosettantatré secondi, la circa centocinquantaquattro e Alpha un secondo e sessantatré. Il grounding base continua a pesare anche in la.
Nel PUP, che assegna zone e sensori alle unità di controllo, la baseline arriva a ottanta e gc a sessanta; la e Alpha arrivano a duecento. Alpha è più veloce e la memoria osservata a duecento è simile.
Su HRP, la baseline impiega un quarto di secondo e la circa mezzo secondo. Il C++ supera entrambe le configurazioni Alpha mostrate. Meno scelte non garantiscono quindi meno tempo totale.

**Nota.** Verde = minimo per riga; grassetto = tempi la C++; timeout = limite raggiunto.

---

## 8. Conclusioni

**Da dire.**
Il contributo è valutare euristiche dichiarative durante la ricerca dentro clingo, con un backend incrementale C++ e uno relazionale Prolog.
Nel BSP riduciamo oltre un milione di direttive a due template. Nel PUP raggiungiamo istanze che la baseline non risolve nel budget.
Per queste euristiche, progettate per Alpha, leggere le condizioni mentre i target sono ancora liberi rende utile la guida.
Il risultato complessivo dipende però dal programma base e dal costo di valutazione: le euristiche lazy eliminano un collo di bottiglia, non l’intero costo del grounding.

**Nota.** Future work è la prima riserva, dopo i ringraziamenti.

---

## 9. Ringraziamenti

**Da dire.**
Grazie per l’attenzione, sono a disposizione per le domande.

---

## Riserve: quando usarle

| Riserva | Scopo |
| --- | --- |
| B1 — Future work | Traduzione automatica, misure ripetute, istanze più ampie e query Prolog più efficienti. |
| B2 — Esempio BSP | Traccia b(3), c(2), c(1); il pareggio iniziale può scegliere la partizione simmetrica. |
| B3 — Disegno sperimentale | gc/ga/lc/la, una run per configurazione, budget 600 s e 30.000 MB. |
| B4 — Sintassi | Template nativo e clausola Prolog; due template non significano due soli candidati. |
| B5 — Peso 15 contro 14 | c(3) è già falso, quindi è escluso; vince il target ancora libero c(2). |
| B6 — Ranking e saturazione | Massimo bias ground 32.767; priorità locale di clingo diversa dai livelli globali Alpha. |
| B7 — PUP | A N=200, la usa circa metà tempo e memoria di ga; non sono ranking perfettamente identici. |
| B8 — Costi dei backend | Il tempo nativo di decide esclude la manutenzione in propagate/undo; a HRP N=20, Prolog impiega 8,11 s contro 0,51 s del C++. |
| B9 — Alpha | Separare Qh, dom e modalità senza euristiche; contatori non direttamente equivalenti a clasp. |
| B10 — Limiti | Casi piccoli di verifica, una run per configurazione, provenienza e dimensione delle istanze. |

## Tre risposte tecniche brevi

- **lc replica perfettamente clingo?** No: il controllo su tutte le sorgenti è più restrittivo in generale. Per una somma basta che il valore sia determinato, non necessariamente ogni sorgente. In BSP/PUP la guardia complementare blocca comunque il target: l’ablazione su sei casi lascia zero candidati e gli stessi contatori.
- **La somma parziale serve davvero?** Sì. A BSP n=50, ga_weak rimuove le guardie negative ma conserva l’uguaglianza: 10.885 scelte. ga simula anche il valore parziale e ne fa 50, come la. Questa verifica è distinta dal limite implementativo di lc.
- **Massimo vuoto?** Il #max ASP nativo vuoto vale #inf; il DSL e il wrapper Prolog usano 0 nel caso vuoto, anche in lc. Non è una differenza universale fra i due motori.

## Fonti essenziali

- Dati: `clingo_hpc_graphs/results.xml`; encoding correnti in `test_folder/encodings-native` e `encodings-prolog`.
- Tesi: metodologia, implementazione e risultati; audit locale in `/home/ribben/Desktop/Thesis/tmp/audit-semantica-2026-12-07/`.
- Implementazione: `heuristic_propagator.cc`, `heuristic_aggregate.hh` e `swi_prolog_heuristic_backend.cc`.

## Conteggio del parlato

| Slide | Parole |
| --- | ---: |
| 1 | 26 |
| 2 | 88 |
| 3 | 113 |
| 4 | 95 |
| 5 | 109 |
| 6 | 89 |
| 7 | 103 |
| 8 | 87 |
| 9 | 9 |
| **Totale** | **719** |
