# Copione della discussione

9 slide principali + 10 di riserva, nello stesso ordine di `discussione.tex` e del PDF.

**Parole del parlato:** 883. **Stima:** 6 min 32 s a 135 parole/min, 6 min 05 s a 145 parole/min. Il limite previsto resta di 7 minuti.

Il conteggio riguarda soltanto i blocchi **Da dire**, escludendo note, fonti e riserve. La durata è una stima del parlato continuo: lasciare spazio alle pause e al puntamento delle figure durante la prova.

Palette delle varianti: `gc_noheur` arancione, `gc` rosso, `ga` marrone, `lc` viola, `la` verde, Alpha blu. Nella tabella di confronto, l’intestazione è grigia, i timeout sono rosso scuro, il tempo minimo per riga è verde e i tempi la C++ sono in grassetto. Il confronto include Alpha dom dove riportato; in HRP il minimo resta quello della baseline. Nell’esempio BSP i colori blu, giallo e verde seguono le tre fasi della traccia.

---

## 1. Titolo

**Da dire.**
Buongiorno, sono Pierpaolo Spadafora e vi presento il mio lavoro di tesi sul design di un propagatore custom in clingo per la valutazione lazy delle euristiche di dominio.

**Note.**
La tesi mantiene il titolo originale. Il componente usa un'interfaccia pubblica già esistente: il contributo è l'implementazione e la valutazione, non l'invenzione dell'interfaccia `Heuristic`.

---

## 2. ASP, euristiche e architetture dei solver

**Da dire.**
Per contesto, ASP è un linguaggio di modellazione che usa engine specializzati e che permette di descrivere dichiarativamente le soluzioni di un problema combinatorio. 
Se conosciamo già un ordine più efficace di esplorazione del search tree possiamo suggerirlo al motore mediante le euristiche di dominio.
Qui confrontiamo due architetture: Ground and Solve, come clingo, e Lazy Grounding, come Alpha, da cui prende spunto questo lavoro.
In clingo, il grounder istanzia il programma, poi il solver cerca gli answer set. 
Questo rende la ricerca efficiente, ma se l'euristica dipende dallo stato di ricerca del solver, il grounder deve istanziare moltissime regole ground per prevedere tutte le casistiche, arrivando finanche a rallentare il problema rispetto a quello privo di euristiche.
Alpha istanzia invece le regole necessarie man mano durante la ricerca, riducendo il costo iniziale e pagando un costo aggiuntivo nei passi di ricerca.
L'obiettivo della tesi è valutare le euristiche dinamicamente durante la ricerca dentro clingo, conservando il grounding ordinario del problema.

**Note.**
- Le condizioni delle direttive ground di clingo cambiano già durante la ricerca. Il lavoro evita l'espansione preventiva del dominio dei valori euristici, non introduce per la prima volta condizioni dipendenti dallo stato.
- Evitare la frase «clingo ignora i fatti»: gringo li conserva come dati, senza interpretare i termini del DSL come aggregati ASP da espandere.

**Fonti.**
Tesi, capitoli 2-4. Registrazione in `clingo-native/libclingo/src/clingo_app.cc`; interfaccia preesistente in `libclingo/clingo.hh`.

---

## 3. Leggere un assegnamento parziale

**Da dire.**
Nelle euristiche di clingo, not a è soddisfatto quando a è assegnato falso. Nella lettura Alpha-like basta che a non sia vero: quindi vale anche se è libero.
Per gli aggregati, clingo istanzia i valori candidati del peso: la direttiva corrispondente si attiva quando l'uguaglianza della somma a quel valore è verificata. Alpha usa invece la somma degli atomi veri finora, aggiornandola durante la ricerca.
Nel BSP la differenza è già evidente nella negazione: quando c di X diventa falso, le regole del problema fissano b di X. La lettura Alpha-like permette di guidare la scelta mentre è ancora libera.




**Note.**
- La riga della somma descrive la politica conservativa del binding nel valutatore `lc`. Clingo può stabilire alcuni limiti monotoni sugli aggregati anche prima di assegnare tutte le sorgenti. Non dire «clingo non può leggere nessun aggregato prima dell'assegnamento totale».
- **Negazione: comportamento originale verificato.** `HeuristicStatement::output` passa al backend i letterali firmati della condizione; `DomainHeuristic::addDomAction` installa una watch sul letterale condizione e la modifica entra quando questo è vero. Per `not a`, è `a` a dover essere falso. Non serve che tutto il programma sia assegnato. Il predicato nativo `negative_literal_is_satisfied` implementa la stessa distinzione per la negazione.
- **Binding e condizione su un aggregato sono diversi.** Gringo istanzia i valori possibili del peso e compila le relative condizioni. Non rivaluta un peso aritmetico variabile nella callback decisionale. Una soglia come `1 <= #sum{1:a; 2:b}` è già certamente vera con `a=true, b=free`. L'uguaglianza a un valore preciso richiede invece che quel valore sia determinato: con `a=true, b=free` la somma può essere 1 oppure 3. Zero, elementi duplicati o sorgenti irrilevanti sono esempi per cui non è corretto imporre una legge universale «ogni sorgente deve essere assegnata» al clingo originale.
- **La tesi dichiara già il perimetro.** Il PDF/A, pagina stampata 8 (metodologia, §3.1), distingue la politica implementata per lc dal fatto che clingo può decidere prima alcune condizioni aggregate, come i bound monotoni. Il background (§2.4) contrappone l'uguaglianza ground ai valori parziali, senza sostenere che clingo non propaghi i bound. Nella discussione BSP (§5.10.1) la frase «all elements ... before the sum can be evaluated» va letta nel contesto dell'uguaglianza del benchmark, non come una legge su ogni aggregato di clingo. Per l'esposizione dire «valore esatto / somma dei veri finora», non «clingo aspetta sempre tutti gli atomi».
- **Audit del 7 dicembre: conseguenza sui risultati.** Un eseguibile di audit separato permette di disabilitare soltanto `aggregate_sources_are_determined`, mantenendo le guardie negative clingo-like e tutti gli altri controlli. Su BSP n=3,10,20,40 e PUP N=20,40, produzione, audit stretto e audit senza readiness danno gli stessi contatori di scelte, conflitti, chiamate e candidati: zero candidati e zero scelte guidate in tutti i 18 run. Togliere quel controllo non riattiva lc nei casi verificati. La ragione strutturale è valida per queste regole: in BSP il complemento falso determina già il target; in PUP il corpo euristico ripete la guardia della regola che deriva il target. Nei punti di decisione il target deve ancora essere libero. HRP non ha binding di aggregati dinamici nel DSL: quel controllo non partecipa al confronto lc/la.
- **Limite reale dell'implementazione.** Non c'è equivalenza generale fra il controllo di readiness e ogni uguaglianza ground. Controesempio verificato su clingo originale: con `v(1)` vero e `v(0)` libero, la somma è già certamente 1. Il nostro lc aspetta comunque v(0). Il probe originale mostra `exact(1)=T` con `v(0)=free`; l'audit nativo mostra zero candidati prima di assegnare v(0), contro un candidato se si rimuove quel controllo. Quindi un traduttore generale richiederebbe una gestione più precisa della determinazione del valore. Questo controesempio non è la causa dell'inattività nei benchmark con la guardia complementare, come verificato dall'ablazione. Disabilitare indiscriminatamente il controllo non è una correzione generale: farebbe accettare anche valori ancora provvisori.
- **Verifica indipendente dell'originale.** Clingo originale 5.8.0 è compilato dal sorgente separato `tmp/analisi-tesi/clingo-5.8.0`, usando il lexer pregenerato distribuito con la release. Nessuna modifica alle sue euristiche o agli aggregati. Il probe C++ di sola osservazione restituisce sempre 0 nella callback decide e lascia scegliere Domain. Osserva: `not a` disponibile dopo a falso; bound della somma vero con b libero; uguaglianza esatta ancora libera mentre b è libero; uguaglianza già determinata nel caso della sorgente di peso zero. Log, codice e risultati dell'ablazione sono in `/home/ribben/Desktop/Thesis/tmp/audit-semantica-2026-12-07/`.
- **Conclusione da difendere.** I dati non dimostrano che clingo originale sia incapace di valutare aggregati parziali. Dimostrano il vantaggio della guida progettata per il significato Alpha, della rappresentazione lazy e dei costi di implementazione sugli encoding studiati. gc usa direttive originali e resta un controllo indipendente; lc è una realizzazione dichiarata clingo-like, non un emulatore generale di tutte le ottimizzazioni del solver.
- **Massimo vuoto: correzione della vecchia slide.** Il `#max{}` ASP nativo vale `#inf`, elemento simbolico inferiore a ogni numero, non 0. `getNeutral(MAX)` nel sorgente originale restituisce `Symbol::createInf()`. Il `MaxState` del DSL restituisce invece 0 quando la mappa è vuota: questo vale anche per lc, perché la classe è condivisa e non legge la semantica. Il wrapper Prolog `dyn_max` usa analogamente 0 quando `aggregate_all(max(...))` non trova soluzioni. Non presentare quindi la coppia #inf/0 come una differenza universale fra lc e la.
- **Esempio concreto del massimo.** Con nessun valore attivo, `M = #max{}` dà `M=#inf`; se la stessa regola richiede `W=M+1`, l'operazione non è definita e non genera quella istanza. Con la convenzione del DSL, M vale 0 e W può valere 1. Se arriva un valore 4, il massimo diventa 4; dopo averlo annullato torna vuoto. Nel PUP ground si usa già `#max{0; N: ...}` per ottenere un numero anche nel caso vuoto. Aggiungere 0 preserva il massimo dei valori non negativi, ma lo modifica se tutti i valori reali sono negativi.
- **Inerte / fuorviante: termini sostituiti sulle slide.** In BSP e PUP, lc non ha proposte applicabili per target ancora liberi nei punti decisionali, e il solver prosegue con la propria euristica. In HRP alcune regole di livello inferiore sono applicabili quando quelle preferite, con guardie negative, non lo sono ancora: il propagatore può quindi guidare attivamente nella sequenza sbagliata per l'intento della guida. Nessuna regola logica diventa scorretta e nessuna soluzione viene esclusa per questo.
- `check` non è ridefinita nei propagatori: nessuna ulteriore verifica dei modelli viene delegata a questa callback.

**Fonti.**
Clingo 5.8.0 originale: `tmp/analisi-tesi/clingo-5.8.0/clasp/src/heuristics.cpp` (`addDomAction`, `propagate`), `libgringo/src/output/statements.cc` (`HeuristicStatement::output`), `libgringo/gringo/output/aggregates.hh` (`getNeutral`). I due file `.cpp/.cc` confrontati sono identici a quelli nel fork. DSL: `clingo-native/libclingo/clingo/heuristic_aggregate.hh` (`MaxState`). Tesi, metodologia e implementazione; `negative_literal_is_satisfied` e `aggregate_sources_are_determined` nel backend nativo; `alpha_not/1`, `clingo_not/1` e guardie degli encoding Prolog.

---

## 4. Il propagatore e i due backend

**Da dire.**
Il propagatore usa l'interfaccia pubblica Heuristic. 
Le euristiche arrivano come descrizioni dentro fatti ground: termini strutturati nel C++, stringhe contenenti clausole nel Prolog. Gringo li conserva come dati.
Init costruisce le strutture e collega gli atomi ai letterali del solver.

Nel backend C++:
Propagate aggiorna gli aggregati e la classifica dei candidati. 
Undo ripristina lo stato quando il solver torna indietro. 
Decide legge il miglior candidato ancora libero.

Nel backend SWI-Prolog:
Propagate e undo aggiornano uno store C++ dei valori di verità. 
Decide valuta regole relazionali su questo stato e sceglie la proposta migliore.

Prolog offre un linguaggio più espressivo, ma rivaluta le query a ogni decisione. 
Se nessuna proposta è applicabile, il solver usa la propria euristica.

**Note.**
- Il grounder conserva i fatti descrittivi. Non espande i loro aggregati perché nel DSL questi sono termini dati, e nella versione Prolog sono testo dentro una stringa.
- Il componente non aggiunge clausole e non deriva assegnamenti. `propagate` mantiene lo stato della guida.
- Non affermare che i due backend costruiscano entrambi AST per aggregati: il C++ compila l'AST del peso, Prolog carica clausole e usa le proprie operazioni.
- I predicati foreign `true_atom/1` e `false_atom/1` leggono lo store sincronizzato in C++. Non viene creato un processo Prolog per ogni query.
- Il tempo estremamente piccolo del solo `decide` nativo esclude il lavoro precedente in `propagate` e `undo`. Per i costi usare **B8**, per la sintassi **B4**.

**Fonti.**
`clingo-native/libclingo/src/heuristic_propagator.cc`; `clingo-prolog/libclingo/src/heuristic_propagator.cc` e `swi_prolog_heuristic_backend.cc`. Riferimento del percorso a query: Comploi-Taupe et al., euristiche dinamiche di Alpha.

---

## 5. Risultati BSP

**Da dire.**
Nel Balanced Sum Problem dividiamo i numeri fra due insiemi, con differenza delle somme al massimo uno. L’euristica preferisce il numero libero più grande nell’insieme più leggero.

Le varianti incrociano rappresentazione ground o lazy e lettura clingo-like o Alpha-like, più una baseline senza euristica.
A n uguale a 120, la baseline richiede quasi 79.000 scelte. 
La variante lazy Alpha-like ne richiede centoventi, senza conflitti, e risolve la ricerca in 4 centesimi di secondo.

Nel BSP dover avere tutti i letterali negativi assegnati corrisponde ad avere la controparte vera assegnata, dunque nessuna euristica è utile nella risoluzione.

La simulazione ground ga guida bene fino a n uguale a 50. Poi i pesi saturano il campo a 16 bit di clasp e la ricerca peggiora, fino al timeout evidenziato in grigio.

Il programma base rimane però enorme: nella variante lazy costa ancora circa 154 secondi di grounding. Riformulando il vincolo di bilanciamento, anche questo costo si riduce drasticamente.

**Note.**
- **120 è il numero di decisioni del solver**, non il numero dei fatti. Questo caso usa `n=120`, due template e 240 candidati nativi. La slide non lo mescola più con il conteggio a `n=100`.
- I **102 fatti**, se intesi come 100 fatti di dominio `x(X)` più due descrizioni euristiche, riguardano il BSP nativo a `n=100`. Questo conteggio non misura né i candidati di runtime né le decisioni. A `n=120`, gli stessi fatti di ingresso sono 122.
- `gc`: 231.260 scelte e 296,6 s di solving. Direttive inerti possono comunque aggiungere costo strutturale e cambiare la ricerca.
- `lc`: 78.565 scelte e 49.1 s, stessi contatori della baseline sul BSP standard. Il propagatore non trova candidati applicabili ai punti decisionali.
- I 154,2 s sono il tempo fuori dal solving stimato da `clingo_total - solving`: il programma base è il costo dominante, non una misura esclusiva e perfetta di gringo.
- La saturazione è un clamp a 32.767, non un wrap aritmetico. I dettagli sono in **B6**.
- Il dato compatto a `n=120`, 0,006 s, è il totale interno di clingo. Non calcolare uno speedup confrontandolo con tempi esterni.

**Fonti.**
`clingo_hpc_graphs/results.xml`, BSP n=120, backend nativo; tesi, capitolo 5. Grafico rigenerabile con `presentazione/figures/make_figures.py`.

---

## 6. HRP: il ruolo della negazione

**Da dire.**
HRP è privo di aggregati nelle euristiche che causano un'esplosione del grounding quindi mette in evidenza soprattutto la semantica di not. 
La guida ha 5 livelli, dal riuso della configurazione precedente alle scelte residue. 
Con la lettura Alpha-like troviamo 1 soluzione con 122 scelte e 0 conflitti a venti persone.
Con lc alcune guardie diventano disponibili troppo tardi e lasciano agire prima i livelli inferiori. A quattordici persone passiamo da 86 a oltre 66.000 scelte.
Il programma base è piccolo: il risultato mostra quindi la qualità delle decisioni e il costo di 1 lettura non adatta a questa euristica.

**Note.**
- Evitare «HRP non genera istanze ground»: ne genera comunque per target e sostituzioni. Manca l'espansione del dominio dei valori degli aggregati euristici, che era il fenomeno centrale nel BSP/PUP.
- Esempio del motivo del ritardo: le regole preferite di collocamento richiedono `not fullCabinet(C)` e `not assignedThing(T)` (precompilate nel DSL come guardie sulla tupla). Se questi atomi sono liberi, lc non accetta le guardie; la sì. Le regole residue con modificatore false e peso 1 non hanno queste guardie e possono intervenire prima. Il livello di riuso legacy, invece, è privo di tali guardie: non dire che tutti i livelli alti sono bloccati.
- `lc` arriva a circa 14,2 milioni di scelte a N=16 e va in timeout da N=18 sul C++.
- I numeri 3.105 e 2.397 del baseline e di `gc` sono a N=20. Il confronto 66.717 vs 86 è a N=14: non mescolare le dimensioni.
- La configurazione è ammissibile, senza una prova di ottimo di riconfigurazione: la preferenza di riuso è euristica.
- `ga` su HRP rimuove guardie rilevanti e resta un'approssimazione. I file `house-N` della suite sono generati nel progetto. `house-2` usa slack e quota legacy diversi dagli altri nove casi.

**Fonti.**
XML, HRP nativo, varianti `la/lc/gc/gc_noheur`; encoding `test_folder/encodings-native/3_HRP/`; tesi, sezioni HRP e lettura dell'informazione parziale.

---

## 7. Backend e confronto con Alpha

**Da dire.**
Qui confrontiamo anche clingo senza euristiche, sulle stesse istanze.
Nel BSP la ricerca diventa molto più economica, ma rimane il costo del grounding base: a centoventi passiamo da circa 206 a 154 secondi, mentre Alpha impiega 1,63 secondi.
Nel PUP il vantaggio rispetto alla baseline è la dimensione raggiunta: da ottanta a duecento. Anche Alpha arriva a duecento ed è più veloce.
Su HRP la guida riduce le scelte, ma la baseline è già molto rapida e resta più veloce nel totale. Il backend C++ supera invece entrambe le configurazioni Alpha mostrate. Il Prolog costa di più perché rivaluta le query a ogni decisione.

**Note.**
- Tutte le celle di tempo della slide usano ora il campo `time` dell'XML, da runlim. Eliminata la precedente nota che mescolava timer interni ed esterni.
- BSP n=120: baseline 206,31 s, C++ la 154,48 s, Prolog la 163,33 s, Alpha Qh 1,63 s. Massima dimensione risolta: baseline 150, gc 130, la C++ 160, la Prolog 150, Alpha Qh 200. La tabella usa tempi totali esterni omogenei, anche senza una didascalia visibile sul timer.
- La riga BSP compatto è rimossa dalla tabella: non ci sono misure di Alpha sul medesimo encoding compatto. I risultati compatti restano una verifica separata del costo della formulazione di clingo, non una vittoria controllata su Alpha.
- PUP N=200: Prolog 237,47 s esterni, non 235,073 s interni. Memoria simile a circa 12,7 GB per clingo nativo e 12,8 GB per Alpha: non una vittoria di memoria statisticamente provata.
- HRP N=20: baseline 0,25 s e 3.105 scelte; gc 0,45 s e 2.397 scelte; la C++ 0,51 s e 122 scelte; la Prolog 8,11 s e 106 scelte. Alpha Qh 15,33 s, Alpha dom 1,79 s. La riduzione delle scelte non migliora qui il tempo totale rispetto alla baseline: i costi fissi e della guida pesano su una ricerca già piccola. Sono singole misure, senza stima della variabilità.
- Le osservazioni riguardano famiglie e configurazioni provate. Non implicano che un'architettura vinca sempre appena il grounding è piccolo o grande.
- PUP: la baseline risolve N=20..80 (4/10), gc N=20..60 (3/10); entrambi vanno in timeout su ogni caso più grande della suite. la C++, la Prolog e Alpha Qh risolvono tutti i 10 casi fino a 200. A N=200 il timeout baseline osserva 9.736 MB e quello gc 21.104 MB, ma confrontare la memoria di run interrotte con una run completata non prova da solo un risparmio a parità di lavoro. Il confronto di memoria completato pertinente è ga vs la: 25.034 vs 12.955 MB.
- Per il ruolo delle euristiche dentro Alpha e i casi risolti usare **B9**.

**Fonti.**
XML, campi `time` e `mem`, righe `la`, `la_co`, `alpha` e `alpha_dom`. L'etichetta `alpha` nell'archivio corrisponde alla modalità Qh.

---

## 8. Conclusioni

**Da dire.**
Il contributo è valutare euristiche dichiarative durante la ricerca dentro clingo, mantenendo il grounding ordinario del problema. Il backend C++ aggiorna aggregati e classifica in modo incrementale; Prolog offre regole relazionali sullo stato corrente.
Nel BSP riduciamo oltre un milione di direttive a due template. Nel PUP raggiungiamo duecento, contro ottanta della baseline. La guida deve essere disponibile mentre i target sono ancora liberi.
Il vantaggio complessivo dipende però dal programma base e dal costo di valutazione: il grounding resta dominante in BSP e PUP, e su HRP meno scelte non bastano a migliorare il tempo della baseline.

**Note.**
- Dire «template», non «due direttive native», quando si parla del lato lazy.
- Dire «guida efficace», non «guida identica a ga» su PUP: la saturazione delle zone modifica il ranking ground.
- Il BSP compatto rende superflua la guida nelle istanze provate. La baseline ha 60 scelte a n=200 contro 197 di `la_co`, ma la rappresentazione lazy rimane molto più piccola di quella ground.
- Limiti e prossime verifiche sono in **B10**.

---

## 9. Ringraziamenti

**Da dire.**
Grazie per l'attenzione, sono a disposizione per le domande.

---

## Riserve dopo i ringraziamenti

### B1. Future work

Prima riserva dopo i ringraziamenti. Tre direzioni: traduzione automatica da un frammento di `#heuristic` ai template nativi e alle clausole Prolog, preservando guardie e ranking; misure ripetute e istanze più ampie e validate; riduzione dei costi Prolog tramite indicizzazione, meno copie delle relazioni e valutazione incrementale delle query. Presentare queste attività come sviluppi futuri, non come funzionalità già implementate. La parte di validazione resta distinta nella riserva B10.

### B2. BSP: esempio dettagliato

**Spiegazione su richiesta.**
Nel Balanced Sum Problem dividiamo i numeri fra due insiemi, con differenza delle somme al massimo uno. L'euristica preferisce il numero libero più grande nell'insieme più leggero.
Qui mostro la simulazione ground per n uguale a tre. Ogni cella è una direttiva già istanziata. All'inizio b di tre e c di tre hanno lo stesso peso: nella traccia scegliamo b di tre.
Le regole del problema rendono allora c di tre falso. La somma di B vale tre, quindi sono soddisfatte tutte le guardie da zero a tre. Il peso quindici appartiene però a c di tre, già assegnato: il migliore libero è c di due, con peso quattordici.
Il numero di direttive cresce cubicamente: oltre un milione a n uguale a cento, contro due template lazy.

**Note.**
- La figura ora usa le due direttive effettive di `BSP_ga.lp`, con `S <= #sum`, non le direttive `gc` con `S = #sum`. Mescolare il codice della prima variante con il comportamento della seconda era la principale ambiguità.
- I fatti di dominio sono `x(1..3)` e `sum_value(0..6)`. Le celle rappresentano direttive `#heuristic`, non nuovi fatti del problema.
- Il pareggio iniziale può risolversi in `b(3)` oppure `c(3)`. «Un possibile tie-break» non implica che il solver scelga necessariamente a caso.
- I colori seguono le tre fasi: blu iniziale, giallo per le guardie abilitate da `b(3)`, verde per quelle abilitate da `c(2)`. Le righe precedenti restano soddisfatte. La selezione esclude sempre i target già assegnati.
- Per la partizione il programma contiene `b(X) :- x(X), not c(X).` e la regola simmetrica. Nel contesto ASP queste regole danno scelte complementari. Assegnare `b(3)` forza il valore complementare di `c(3)` nella propagazione di clasp.
- Nella simulazione monotona i bound si attivano secondo la somma crescente. A priorità uguale clasp applica l'ultima modifica attivata, allineata qui al peso crescente. Non sceglie una guardia soddisfatta arbitrariamente e non usa in generale il massimo peso per risolvere direttive sullo stesso atomo.
- Dopo `c(2)`, anche `c(2)` e `b(2)` sono già assegnati. Restano `c(1)` con peso 13 e `b(1)` con peso 9. Questa spiegazione è nelle note, senza la frase aggiuntiva eliminata dalla slide.
- L'obiettivo generale è `|ΣB-ΣC| <= 1`. Nell'esempio la somma totale è 6, quindi il risultato bilanciato è precisamente 3 e 3. Per un totale dispari la differenza può essere 1.
- Conteggi: `2*n*(n*(n+1)/2+1)` direttive. A `n=3`: 42. A `n=100`: 1.010.200. Due template non significano due soli oggetti di runtime: il C++ materializza 200 candidati nel BSP diretto a `n=100`.
- Ricontrollo locale dell'esempio a `n=3`: `ga` e `la` trovano una soluzione con tre scelte e zero conflitti; le statistiche ground di `ga` riportano 42 direttive euristiche. Le due partizioni simmetriche sono entrambe valide.
- Per una domanda su peso 15 e target disponibili aprire la riserva **B5**.

**Fonti.**
`test_folder/encodings-native/1_BSP/BSP_ga.lp` e `BSP_la.lp`; tesi, sezioni sulla simulazione di Alpha e sulle decisioni del propagatore.

---



### B3. Disegno sperimentale e famiglie

Usare per chiarire `gc/ga/lc/la`, baseline, budget e provenienza dei casi. Una run per configurazione. Il limite configurato è 30.000 MB; i valori GB nei grafici derivano da MB/1024. I job richiedevano quattro core, senza che questo implichi quattro thread di ricerca del solver.

### B4. Rappresentazioni native e Prolog

Mostra un template nativo reale e la clausola Prolog corrispondente. Non esiste un traduttore completo automatico: questi encoding sono adattati manualmente. Il runtime C++ costruisce 2n candidati nel BSP diretto. Gringo continua a istanziare gli atomi target e il problema base.

### B5. Perché 15 non batte 14

Mostra le regole complementari e la tabella dello stato dopo `b(3)`: `b(3)` vero, `c(3)` falso, entrambi esclusi. Le guardie 0,1,2,3 sono tutte soddisfatte. Fra i soli target liberi il migliore è `c(2)` con peso 14. È il backup più utile per le domande sul diagramma.

### B6. Livelli globali e saturazione

Alpha ordina globalmente `(P,W)`. In clingo P arbitra modifiche sul medesimo target. Il flattening `W+P*M` richiede un moltiplicatore sufficientemente grande e risultati rappresentabili. Il limite positivo del bias ground è 32.767. Il lazy evita quel campo ma non ogni possibile overflow dei propri interi. Su PUP le zone restano sopra i sensori anche saturate, perdendo però l'ordine interno alle zone.

### B7. PUP

Usare per il risparmio principale di risorse: a N=200, 444,83 vs 227,11 s esterni e 25.034 vs 12.955 MB, circa 24,4 vs 12,7 GB. `ga` e `la` risolvono tutti i casi disponibili: non abbiamo misurato una nuova frontiera oltre N=200. Il 97,6% di grounding è calcolato sul timer interno di clingo. È un confronto fra le implementazioni con le rispettive limitazioni di ranking.

### B8. Dove costa il propagatore

La tabella misura il solo `decide`. Il C++ mantiene la classifica nelle altre callback, mentre Prolog rivaluta la query. Il costo nativo di manutenzione PUP è circa 0,68 s. I 1.248 candidati HRP sono risposte Prolog, non direttamente comparabili con le entry lette dal set ordinato del C++. Il miglioramento della sincronizzazione da 17,5 a 0,63 s deriva dal confronto con il precedente disegno, in campagne differenti. I generatori foreign attuali copiano e ordinano i bucket, operazione costosa nei join.

### B9. Alpha con e senza guida

I casi risolti Alpha Qh/noheur sono 20/4 nel BSP, 10/0 nel PUP e 10/3 in HRP. Il lazy grounding da solo non assicura una buona ricerca. Il confronto di tempo BSP a n=160 è omogeneo: 579,7 s clingo vs 2,28 s Alpha. Guesses/backtracks di Alpha e choices/conflicts di clasp non sono contatori confrontabili uno a uno. La differenza fra Qh e dom su HRP non è diagnosticata dalla tesi.

### B10. Verifica e limiti

Distinguere conservazione delle soluzioni, attivazione del backend e qualità della guida. I controlli piccoli non sono una prova generale di ogni encoding. Restano ripetizioni, famiglie più ampie, confronti ground senza perdita di ranking e miglioramento del piano di query Prolog.

Nella verifica locale del 6 dicembre, i test nativi e i controlli funzionali degli encoding attuali sono passati. La vecchia suite unitaria Prolog usa in parte il formato del valutatore ausiliario: forzare SWI fa fallire sei asserzioni. Questo richiede una suite SWI aggiornata, non autorizza a concludere che le query dei benchmark correnti non funzionino. Non presentare una suite ausiliaria passata come copertura completa di SWI.

---

## Fonti per le riserve

- B3, B7, B9: `clingo_hpc_graphs/results.xml`, tesi capitoli 4-6.
- B4, B5: encoding BSP e sorgenti dei propagatori; `clasp/src/heuristics.cpp` per l'applicazione delle modifiche a target liberi.
- B6: `clasp/src/logic_program.cpp`, clamp del bias in `LogicProgram::addDomHeuristic`; tesi, sezioni flattening e limite del peso.
- B8: summary dei propagatori nell'XML; `swi_prolog_heuristic_backend.cc` per lo store e gli snapshot.
- B10: harness `tools/check_equivalence.py`, verifiche locali conservate in `/home/ribben/Desktop/Thesis/output/analisi-tesi/` e limiti descritti nella tesi.

## Conteggio del parlato per slide

| Slide | Parole |
| --- | ---: |
| 1 | 28 |
| 2 | 161 |
| 3 | 102 |
| 4 | 119 |
| 5 | 160 |
| 6 | 101 |
| 7 | 105 |
| 8 | 98 |
| 9 | 9 |
| **Totale** | **883** |
