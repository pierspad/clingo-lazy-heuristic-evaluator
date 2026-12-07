# Copione della discussione

9 slide principali + 10 riserve. Il confronto principale è gc / la; lc è un controllo secondario.

**Parole del parlato:** 765. **Stima:** 5 min 40 s a 135 parole/min, 5 min 17 s a 145 parole/min, escluse le pause. Limite previsto: 7 minuti.

Il testo da leggere è soltanto nei blocchi **Da dire**. Le note sono promemoria brevi.

## 1. Titolo

**Da dire.**
Buongiorno, sono Pierpaolo Spadafora e vi presento il mio lavoro sul design di un propagatore custom in clingo per la valutazione lazy delle euristiche di dominio.

**Nota.** Il componente usa l’interfaccia pubblica Heuristic già esistente.

---

## 2. ASP, euristiche e architetture

**Da dire.**
Per contesto, ASP permette di descrivere dichiarativamente le soluzioni di un problema combinatorio, ma ha bisogno di motori specializzati per essere eseguito. 
A volte conosciamo già come risolvere un problema e vogliamo suggerire al motore l'ordine ottimale di esplorazione del search tree e lo facciamo usando le euristiche di dominio.
Nei motori Ground and solve, come clingo, il grounder trasforma le regole in fatti proposizionali che vengono, poi, passati al solver. 

Quando i pesi euristici dipendono da aggregati, può essere necessario enumerare moltissime istanze. Alpha istanzia invece le regole durante la ricerca, riducendo la materializzazione iniziale e aggiungendo lavoro nei passi di ricerca.
L’obiettivo della tesi è portare la valutazione dinamica delle euristiche dentro clingo, conservando il grounding ordinario del problema.

**Nota.** Grounding significa produrre istanze delle regole senza variabili.

---

## 3. Guardie e valori aggregati dinamici

**Da dire.**
In gc, not a richiede che a sia assegnato falso; in la vale anche quando è libero.
Gli encoding Alpha originali usano uguale anche per gli aggregati, ma con un significato dinamico. In gc, invece, il grounder prepara direttive per valori candidati fissi.
Se una somma ha contributi due e cinque, il primo vero e il secondo libero, il risultato definitivo può essere due oppure sette. La direttiva gc che richiede somma uguale a due non è ancora applicabile. La usa subito due come valore parziale e aggiorna il peso durante la ricerca.
Nel BSP, soddisfare la guardia negativa di gc determina già il target. Nel PUP, l’euristica ripete la guardia della regola di collocamento. La lettura Alpha-like permette di intervenire prima e aggiornare poi i pesi.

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

## 5. BSP: ricerca rapida e grounding costoso

**Da dire.**
Nel Balanced Sum Problem dividiamo i numeri fra due insiemi, con differenza delle somme al massimo uno. L’euristica preferisce il numero libero più grande nell’insieme più leggero.
A n uguale a centoventi, gc richiede oltre duecentotrentamila scelte; la ne richiede centoventi, senza conflitti, e impiega quattro centesimi di secondo nella ricerca.
La valuta e aggiorna i pesi usando le somme parziali. La simulazione ground ga ricostruisce questa guida con molte direttive e guardie minore-uguale, fino a n uguale a cinquanta. Poi i pesi saturano il campo a sedici bit di clasp. La calcola invece il valore direttamente.
Resta però il grounding del programma base: in la costa ancora circa centocinquantaquattro secondi. Una formulazione più compatta del vincolo riduce anche questo costo.

**Nota.** 0,04 s è il solving; circa 154 s è il costo fuori dal solving, dominato dal grounding.

---

## 6. HRP: meno scelte e costi di preparazione

**Da dire.**
Nel House Reconfiguration Problem riconfiguriamo oggetti, armadi e stanze, preferendo il riuso della configurazione precedente.
L’euristica non contiene aggregati dinamici: qui osserviamo soprattutto le guardie negative.
A venti persone, gc richiede duemilatrecentonovantasette scelte; la ne richiede centoventidue, senza conflitti. Le regole preferite di collocamento diventano disponibili prima con la lettura Alpha-like.
Perché allora la baseline è più veloce? La ricerca scende da quattro a un centesimo di secondo, ma l’encoding la richiede più regole di supporto e preparazione: circa trecentosessantamila regole contro centoquarantaquattromila. Il risparmio nella ricerca non compensa quel costo aggiuntivo. Meno scelte non implica necessariamente meno tempo totale.

**Nota.** lc resta un controllo secondario; il grafico principale confronta gc, la e baseline.

---

## 7. Confronto fra sistemi

**Da dire.**
La tabella confronta le stesse istanze e include entrambi i backend la.
Nel BSP gc impiega quattrocentosettantatré secondi, la C++ circa centocinquantaquattro e Alpha un secondo e sessantatré. Il grounding base continua a pesare anche in la.
Nel PUP, che assegna zone e sensori alle unità di controllo, la baseline arriva a ottanta e gc a sessanta; entrambi i backend la e Alpha arrivano a duecento. Alpha è più veloce.
Su HRP, la baseline impiega un quarto di secondo, la C++ circa mezzo secondo e Prolog otto secondi. Nel Prolog dominano le query ripetute; nel C++ è la preparazione a superare il piccolo risparmio nella ricerca.

**Nota.** I tempi totali sono esterni; preparazione è il costo interno fuori dal solving, non una misura esclusiva di gringo.

---

## 8. Conclusioni

**Da dire.**
Il lavoro dimostra che possiamo valutare euristiche dichiarative durante la ricerca dentro clingo, con descrizioni compatte e due backend.
Nel BSP oltre un milione di direttive diventano due template. Nel PUP passiamo dalla dimensione sessanta raggiunta da gc a duecento con la. Su HRP riduciamo fortemente le scelte.
Questi benefici non eliminano tutti i costi: in BSP e PUP resta il grounding base; su HRP la preparazione può superare il risparmio nella ricerca. Prolog offre maggiore espressività relazionale, pagando la rivalutazione delle query. Questo è il compromesso misurato dal lavoro.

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
- **Il minore-uguale?** È nella simulazione ground ga; la nativa usa binding del DSL e la Prolog usa query. Non va sostituito automaticamente all’uguale del programma base.
- **La somma parziale serve davvero?** Sì. A BSP n=50, ga_weak rimuove le guardie negative ma conserva l’uguaglianza: 10.885 scelte. ga simula anche il valore parziale e ne fa 50, come la. Questa verifica è distinta dal limite implementativo di lc.
- **Massimo vuoto?** Il #max ASP nativo vuoto vale #inf; il DSL e il wrapper Prolog usano 0 nel caso vuoto, anche in lc. Non è una differenza universale fra i due motori.

## Fonti essenziali

- Dati: `clingo_hpc_graphs/results.xml`; encoding correnti in `test_folder/encodings-native` e `encodings-prolog`.
- Originali Alpha: `ALPHA/Evaluation/Motivating_Example/Balanced_Sum_Alpha.asp` e `ALPHA/Evaluation/PUP/encoding-alpha-prologheu-double.asp`.
- Tesi: metodologia, implementazione e risultati; audit locale in `/home/ribben/Desktop/Thesis/tmp/audit-semantica-2026-12-07/`.
- Implementazione: `heuristic_propagator.cc`, `heuristic_aggregate.hh` e `swi_prolog_heuristic_backend.cc`.

## Conteggio del parlato

| Slide | Parole |
| --- | ---: |
| 1 | 26 |
| 2 | 88 |
| 3 | 128 |
| 4 | 95 |
| 5 | 122 |
| 6 | 101 |
| 7 | 106 |
| 8 | 90 |
| 9 | 9 |
| **Totale** | **765** |
