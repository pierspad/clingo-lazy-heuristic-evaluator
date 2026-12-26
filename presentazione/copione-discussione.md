# Copione della discussione

8 slide principali, inclusi titolo e ringraziamenti, + 10 riserve. Il confronto principale distingue costo della rappresentazione, guida della ricerca e costo del backend; LC è un controllo secondario.

**Parole del parlato:** 766. **Stima senza pause:** 5 min 17 s a 145 parole/min; 5 min 40 s a 135 parole/min. Con 20–30 secondi complessivi di pause e cambi slide: **circa 5 min 37 s–6 min 10 s**. Obiettivo: circa 6 minuti, senza accelerare sui passaggi tecnici. Le riserve e le note non rientrano nella durata.

Il testo da leggere è soltanto nei blocchi **Da dire**. Le note tecniche e gli approfondimenti restano disponibili per prepararsi alle domande. La stima è indicativa: sigle, numeri e termini tecnici possono richiedere più tempo del semplice conteggio delle parole.

## 1. Titolo

**Da dire.**
Buongiorno, sono Pierpaolo Spadafora e vi presento il mio lavoro sul design di un propagatore custom in clingo per la valutazione lazy delle euristiche di dominio.

**Nota.** Il componente usa l’interfaccia pubblica Heuristic già esistente.

---

## 2. Architetture dei solver e semantica delle euristiche

**Da dire.**
ASP permette di descrivere dichiarativamente le soluzioni di un problema combinatorio. Le euristiche di dominio suggeriscono quali rami della ricerca esplorare prima.
Clingo istanzia le regole con gringo e cerca gli answer set con clasp. Il grounding produce istanze delle regole senza variabili. Quando i pesi euristici dipendono da aggregati, può produrre molte direttive per i possibili valori.
Alpha istanzia invece le regole durante la ricerca, riducendo la materializzazione iniziale e aggiungendo lavoro nei passi di ricerca.
L’obiettivo della tesi è portare la valutazione dinamica delle euristiche dentro clingo, conservando il grounding ordinario del problema.
Cambia anche come leggiamo un assegnamento parziale. Con la semantica clingo, not c richiede c assegnato falso; con quella Alpha-like vale anche quando è libero, cioè non ancora assegnato.
Per i binding aggregati, clingo richiede un valore determinato. La lettura Alpha-like calcola invece somma, conteggio, minimo e massimo dagli atomi attualmente veri, rendendo la guida disponibile durante la ricerca.

**Nota.** Grounding significa produrre istanze delle regole senza variabili.

**Nota.** Per i binding aggregati, clingo aspetta che sia determinato il valore esatto, non necessariamente ogni atomo del programma. LC aggiunge un controllo più restrittivo sulle sorgenti; non usarlo come definizione generale di clingo.

**Approfondimento da conservare per le domande.** BSP e PUP condividono un ostacolo: quando la guardia negativa nativa è soddisfatta, le regole del problema hanno già fissato il target. Alpha-like permette di guidarlo prima. In HRP alcune regole di riuso sono già utilizzabili; il vantaggio riguarda le guardie dei collocamenti. Qui le euristiche non hanno aggregati dinamici.

---

## 3. Il propagatore e i due backend

**Da dire.**
Il propagatore usa l’interfaccia pubblica Heuristic. Le descrizioni sono termini strutturati nel C++ e stringhe contenenti clausole nel Prolog, memorizzati in fatti che gringo tratta come dati. Init le legge e collega gli atomi ai letterali del solver.
Nel C++, propagate aggiorna aggregati e classifica, decide sceglie il miglior target libero e undo ripristina lo stato dopo il backtracking.
Nel Prolog, propagate e undo aggiornano uno store C++ dei valori di verità, senza assert e retract per ogni cambiamento. Decide interroga le regole su quello stato e seleziona la proposta migliore.
Il C++ mantiene i risultati incrementalmente; Prolog offre maggiore espressività, ma rivaluta le query. Senza proposte applicabili, decide lascia scegliere il solver.
Nelle sigle, G e L indicano ground e lazy; C e A le due semantiche.

**Note tecniche — meccanismi delle callback.**

**C++ nativo**

- In `init` sono costruiti vettori di template e candidati, mappe hash dai letterali alle dipendenze e dagli aggregati ai candidati interessati. I valori sono memorizzati per `RuntimeAggregateKey` in `runtime_aggregate_states_`.
- `propagate` riceve soltanto i letterali watched appena resi veri. Cerca i loro contributi in `aggregate_contributions_by_lit_`: `SumState` mantiene un intero con la somma, `CountState` un contatore; `MinState` e `MaxState` usano `std::map<int,int>` con valore e molteplicità. Per esempio, una sorgente di valore 2 aggiunge 2 alla somma corrispondente.
- Tramite gli indici di dipendenza aggiorna soltanto i candidati interessati: verifica target libero e condizioni, legge i binding, ricalcola il peso nell’AST e sostituisce l’effetto precedente. `candidate_effects_` è un vettore; `target_states_` è una mappa hash. `active_decision_ranks_` è uno `std::set` ordinato per peso decrescente: il vecchio ranking del target viene rimosso e, se ancora applicabile, reinserito aggiornato.
- `decide` legge il miglior candidato libero. `undo` rimuove i contributi degli assegnamenti annullati e ripristina effetti e ranking con gli stessi indici. Le verità degli atomi sono lette dall’`Assignment` di clingo: non viene creato un database Prolog.

**SWI-Prolog attuale**

- `propagate` e `undo` chiamano `synchronize_query_backend_literal` per i simboli associati al letterale e alla sua polarità opposta. Leggono dall’`Assignment` lo stato true/false/free e invocano `set_atom_state`.
- `AtomStore`, che vive in C++, contiene due mappe hash indicizzate per firma `(nome, arità)`. Ogni bucket è un `unordered_set` di simboli veri o falsi. Un aggiornamento rimuove il simbolo da entrambi i bucket, poi lo inserisce in quello corretto; se è free resta assente da entrambi. Una mappa di sequenza conserva l’ordine di enumerazione necessario ai pareggi.
- I predicati foreign `true_atom/1` e `false_atom/1` leggono queste strutture. Per termini già ground eseguono un test di appartenenza; per enumerare variabili producono una copia del bucket e la ordinano per sequenza.
- In `decide`, una nuova query `heuristic(T,W,P,M)` interroga quello stato. `aggregate_all` e i wrapper calcolano gli aggregati, vengono raccolte le risposte e C++ sceglie il miglior target libero. Qui non si mantiene incrementalmente la classifica come nel nativo.
- **Assert/retract era il disegno precedente della sincronizzazione.** La versione SWI attuale non esegue `assertz/retractall` per ogni cambiamento del trail. In inizializzazione ripulisce le vecchie definizioni e carica con `consult` regole, wrapper e fatti statici; durante la ricerca aggiorna lo store C++.

---

## 4. HRP: meno scelte, senza vantaggio nel tempo totale

**Da dire.**
Partiamo da HRP, dove il grounding costa poco. Il problema consiste nel riconfigurare oggetti, armadi e stanze, privilegiando il riuso. Le euristiche provengono dall’encoding Alpha di riferimento: GC e LA ne sono due porting.
Non hanno aggregati dinamici; qui osserviamo soprattutto le guardie negative.
A venti persone, GC richiede duemilatrecentonovantasette scelte; LA C++ ne richiede centoventidue, senza conflitti.
Non otteniamo però un risparmio nella preparazione: gli ausiliari aggiunti dal formato C++ compensano le direttive native eliminate.
I tempi totali sono quasi mezzo secondo per entrambi, mentre la baseline impiega un quarto di secondo. Ridurre le scelte non basta a migliorare il tempo totale.

**Nota.** GC ha 13.808 direttive euristiche ground; LA C++ le sostituisce con 19.972 ausiliari e 13 fatti: saldo +6.177. LA Prolog evita quegli ausiliari: 340.394 regole. In LA C++, ground + init occupano 0,396 dei 0,406 s interni, circa il 98%; nel Prolog dominano invece le query.

---

## 5. PUP: guida fino alla maggiore istanza testata

**Da dire.**
Sul PUP il costo del grounding cresce. Nel Partner Units Problem assegniamo zone e sensori alle unità di controllo, rispettando capacità e collegamenti.
LA C++ e Alpha risolvono tutte e dieci le istanze, fino a duecento. GC si ferma a sessanta. A duecento LA C++ impiega circa duecentoventisette secondi e dodici virgola sette gigabyte.
Sono circa la metà del tempo e della memoria che richiede GA.
Alpha risolve tutte le istanze in meno tempo: circa cinquantuno secondi alla dimensione duecento. Anche qui in clingo pesa soprattutto la preparazione.

**Nota.** Il grafico riporta tempi totali, la serie Alpha Qh completa e LA Prolog. Le frecce indicano il primo timeout di ogni sequenza. LC risolve N=20,40,60,100, ma va in timeout a N=80 e da N=120: i segmenti guidano soltanto l’occhio e il valore al limite non è un tempo di completamento. Nei quattro casi LC completati non registra proposte euristiche. Il set finisce a N=200; GA e LA hanno ranking diversi per la saturazione dei bias ground.

---

## 6. BSP: ricerca rapida e grounding costoso

**Da dire.**
Infine, nel Balanced Sum Problem dividiamo i numeri fra due insiemi, con differenza delle somme al massimo uno. L’euristica preferisce il numero libero più grande nell’insieme più leggero.
A n uguale a centosessanta, LA C++ completa il run con centosessanta scelte e zero conflitti. Le altre varianti clingo arrivano al limite di tempo.
La guida è disponibile da subito grazie alle guardie Alpha-like e alle somme correnti.
Il tempo totale è però circa cinquecentottanta secondi, dominato dalla preparazione del programma base. Alpha, che usa lazy grounding anche per il problema, impiega due secondi e ventotto.

**Nota — perché LA parte subito e LC no.** All’inizio i target e i loro complementi sono liberi. LA considera soddisfatto `not c(X)` e legge la somma corrente di C, inizialmente zero: il peso di `b(X)` è quindi X e propone subito il massimo. LC richiede `c(X)` falso; ma allora la regola del problema ha già determinato `b(X)` vero, che non è più un target libero. LC controlla inoltre che le sorgenti aggregate siano assegnate. Nei casi BSP verificati, togliere quest’ultimo controllo lascia comunque zero proposte: il blocco della guardia negativa basta. GC subisce lo stesso blocco dei target, ma le direttive native aggiungono overhead; perciò GC non ha necessariamente la stessa ricerca della Baseline. Nei casi BSP completati verificati, LC ha le stesse scelte e gli stessi conflitti della Baseline. Nei timeout i contatori sono parziali e possono differire, anche perché i sistemi entrano nella ricerca in momenti diversi.

**Nota sui tempi.** Tutti e tre i grafici misurano il tempo totale con ordinate logaritmiche. A n=120 LA C++ richiede 154,48 s totali, di cui 154,171 fuori dal solving e 0,04 di ricerca: questo esempio spiega il collo di bottiglia. A n=160 il grounding resta dominante. Gli zeri di scelte e conflitti registrati per alcuni timeout non indicano una soluzione senza ricerca: il run non ha completato il lavoro preliminare.

---

## 7. Conclusioni

La slide unisce il confronto con Alpha e le conclusioni: la vecchia tabella riepilogativa è stata rimossa perché ripeteva i dati delle tre slide di risultati, dove Alpha Qh compare già come ultima riga.

**Da dire.**
In conclusione, abbiamo realizzato un propagatore che valuta euristiche dichiarative durante la ricerca in clingo, con un backend C++ e uno Prolog.
Sul PUP, LA raggiunge la stessa dimensione massima di Alpha, duecento, mentre GC si ferma a sessanta. A duecento, LA usa circa metà del tempo e della memoria di GA.
La semantica Alpha-like permette di guidare la scelta quando l’atomo è ancora libero. Una condizione negativa può valere anche se il suo atomo è ancora indefinito. Per calcolare gli aggregati usiamo gli atomi veri in quel momento.
Meno scelte non significano sempre una risoluzione più veloce: su HRP preparare e valutare le euristiche costa più della ricerca risparmiata.
Il C++ è più veloce, ma usa un linguaggio dedicato e meno espressivo; Prolog esprime le euristiche come regole, pagando query ripetute.
Infine, il programma base viene ancora istanziato prima della ricerca. Per questo Alpha è più veloce su BSP e PUP, mentre clingo lo è su HRP, dove il grounding costa poco.

**Nota — numeri citati.** BSP: oltre un milione di direttive ground (GA, n=100) contro due fatti template; a n=160 LA C++ 160 scelte, 0 conflitti, 579,7 s totali; Alpha Qh 2,28 s. PUP N=200: LA C++ 227,1 s e 12,7 GB contro GA 444,8 s e 24,4 GB; Alpha Qh 50,9 s e 12,8 GB (memoria simile). HRP N=20: Baseline 0,25 s e 3.105 scelte; LA C++ 0,51 s e 122 scelte; LA Prolog 8,11 s; Alpha Qh 15,33 s (Alpha dom 1,79 s secondo la tesi).

**Nota.** Due template non significano memoria costante: rimangono gli atomi del problema e le strutture del propagatore. Il confronto PUP è fra le implementazioni misurate: GA ha pesi saturati, quindi non isola una differenza di rappresentazione a ranking identico. Alpha è un riferimento esterno, non un backend del propagatore; la RSS include i runtime Prolog e JVM. I piccoli divari temporali non dimostrano una superiorità stabile con una sola esecuzione. GA su HRP omette alcune guardie: non è una politica dimostrata equivalente a LA. I timeout indicati sono il limite di 600 s, non esaurimenti di memoria. Future work è la prima riserva, dopo i ringraziamenti.

---

## 8. Ringraziamenti

**Da dire.**
Grazie per l’attenzione, sono a disposizione per le domande.

---

## Riserve: quando usarle

| Riserva | Scopo e punto da spiegare |
| --- | --- |
| B1 — Future work | Automatizzare i porting, ripetere le misure e ottimizzare le query Prolog. Lo store è già indicizzato per firma; migliorare soprattutto join e copie. |
| B2 — Esempio BSP | La sequenza b(3), c(2), c(1) mostra come la somma corrente cambia il peso della scelta successiva. Il conteggio di oltre un milione di direttive riguarda la simulazione ground GA a n=100. |
| B3 — Disegno sperimentale | Esplicitare le varianti e i budget. GA è una simulazione specifica; LC usa guardie conservative e non replica tutta la valutazione nativa. |
| B4 — Sintassi | Partire dalla direttiva clingo mostrata in alto e leggere i due porting sotto: template C++ e regola Prolog. Entrambi adottano la lettura Alpha-like, quindi cambia quando le condizioni si applicano. La traduzione è manuale. Due template generano 2n candidati, oltre agli atomi del problema. |
| B5 — Ranking e saturazione | Alpha ordina per livello globale e poi peso. Il porting HRP li appiattisce nel peso; la priorità nativa di una direttiva non sostituisce quel livello globale. Il limite di 32.767 è del bias ground. |
| B6 — Risorse PUP | Approfondimento GA/LA: tempo e RSS, con Alpha come sistema esterno. Circa metà memoria a N=200; non dedurre una frontiera oltre la maggiore istanza disponibile. |
| B7 — Costi dei backend | Il timer decide esclude la manutenzione nativa in propagate/undo. I valori sono per chiamata, espressi in microsecondi per evitare molti zeri decimali. La tabella non misura il costo totale dei backend. |
| B8 — Alpha | Separare Alpha senza euristiche, Qh e dom. I conteggi mostrano che anche con lazy grounding la guida cambia molto le istanze risolte. |
| B9 — Guardie HRP | Mostrare quali guardie GA elimina e perché questo limita il confronto con LA. |
| B10 — BSP compatto | Separare qualità della codifica e costo della rappresentazione euristica. Con la codifica compatta la Baseline risolve n=200 in 0,004 s interni; le direttive GC aggiungono oltre otto milioni di regole, LA solo due. Non mescolare questi timer interni con quelli esterni delle slide principali. |

## Risposte tecniche brevi

- **lc replica perfettamente clingo?** No: il controllo su tutte le sorgenti è più restrittivo in generale. Per una somma basta che il valore sia determinato, non necessariamente ogni sorgente. In BSP/PUP la guardia complementare blocca comunque il target: l’ablazione su sei casi lascia zero candidati e gli stessi contatori.
- **Il minore-uguale?** È nella simulazione ground ga; la nativa usa binding del DSL e la Prolog usa query. Non va sostituito automaticamente all’uguale del programma base.
- **La somma parziale serve davvero?** Sì. A BSP n=50, ga_weak rimuove le guardie negative ma conserva l’uguaglianza: 10.885 scelte. ga simula anche il valore parziale e ne fa 50, come la. Questa verifica è distinta dal limite implementativo di lc.
- **Massimo vuoto?** Il #max ASP nativo vuoto vale #inf; il DSL e il wrapper Prolog usano 0 nel caso vuoto, anche in lc. Non è una differenza universale fra i due motori.

## Fonti essenziali

- Dati: `clingo_hpc_graphs/results.xml`; encoding correnti in `test_folder/encodings-native` e `encodings-prolog`.
- HRP originale: `ALPHA/src/test/resources/DomainHeuristics/House/house_alpha_2021-02-04.asp`, 13 direttive euristiche. Conteggio GC/LA verificato in `tmp/audit-hrp-gc-la-2026-12-07/ground-records.json`.
- Originali Alpha: `ALPHA/Evaluation/Motivating_Example/Balanced_Sum_Alpha.asp` e `ALPHA/Evaluation/PUP/encoding-alpha-prologheu-double.asp`.
- Tesi: metodologia, implementazione e risultati; audit locale in `tmp/audit-semantica-2026-12-07/`.
- Implementazione: `heuristic_propagator.cc`, `heuristic_aggregate.hh` e `swi_prolog_heuristic_backend.cc`.

## Conteggio del parlato

| Slide | Parole |
| --- | ---: |
| 1 — Titolo | 26 |
| 2 — Architetture dei solver e semantica delle euristiche | 154 |
| 3 — Il propagatore e i due backend | 128 |
| 4 — HRP: meno scelte, senza vantaggio nel tempo totale | 103 |
| 5 — PUP: guida fino alla maggiore istanza testata | 88 |
| 6 — BSP: ricerca rapida e grounding costoso | 95 |
| 7 — Conclusioni (incluso il confronto con Alpha) | 163 |
| 8 — Ringraziamenti | 9 |
| **Totale** | **766** |

**Contatori nelle tabelle aggiornate.** Choices e Conflicts sono statistiche clasp anche per il backend Prolog. Per i run in timeout sono conteggi parziali a 600 s. Alpha riporta guesses, backtrack e backjump; non dispone qui di un contatore direttamente equivalente ai conflitti clasp. La RSS è memoria residente del processo, inclusa la JVM per Alpha. Le misure provengono da un run per configurazione.
