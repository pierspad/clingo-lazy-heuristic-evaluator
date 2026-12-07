# Copione della discussione

9 slide principali + 9 di riserva, nello stesso ordine di `discussione.tex` e del PDF.

**Parole del parlato:** 734. **Stima:** 5 min 26 s a 135 parole/min, 5 min 04 s a 145 parole/min. Il limite previsto resta di 7 minuti.

Il conteggio riguarda soltanto i blocchi **Da dire**, escludendo note, fonti e riserve. La durata è una stima del parlato continuo: lasciare spazio alle pause e al puntamento delle figure durante la prova.

Palette delle varianti: `gc_noheur` arancione, `gc` rosso, `ga` marrone, `lc` viola, `la` verde, Alpha blu. Il grigio evidenzia i timeout. Nell’esempio BSP i colori blu, giallo e verde seguono le tre fasi della traccia.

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
Se conosciamo già un ordine più efficace di esplorazione del search tree per possiamo suggerirlo al motore mediante le euristiche di dominio.
Esistono 2 tipi di motori, Ground and Solve, come clingo, e Lazy Ground, come alpha, l'engine da cui prende spunto questo lavoro.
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
I due motori si comportano diversamente quando interpretano le euristiche, in generale clingo richiede che tutti i letterali negativi in un euristica siano falsi, al contrario la semantica di alpha si aspetta soltanto che quei letterali non siano assegnati a vero quindi la condizione vale anche quando un letterale è libero.
Allo stesso modo in alpha la somma legge gli atomi veri finora e può attivarsi anche prima di averli assegnati tutti se, per esempio, si supera una soglia richiesta, mentre il binding clingo-like attende prima che tutti i letterali abbiano un valore vero o falso prima di valutare l'aggregato.

La lettura Alpha-like rende invece disponibile la guida mentre la scelta è ancora aperta. 
Questo cambia l'euristica, lasciando invariati i vincoli del problema.

**Note.**
- La riga della somma descrive la politica conservativa del binding nel valutatore `lc`. Clingo può stabilire alcuni limiti monotoni sugli aggregati anche prima di assegnare tutte le sorgenti. Non dire «clingo non può leggere nessun aggregato prima dell'assegnamento totale».
- Il massimo vuoto è `#inf` in clingo e 0 nel riferimento e nei wrapper adottati per la suite. Gli encoding usano dove necessario un elemento 0 esplicito, su domini non negativi.
- `check` non è ridefinita nei propagatori: nessuna ulteriore verifica dei modelli viene delegata a questa callback.

**Fonti.**
Tesi, metodologia e implementazione; `negative_literal_is_satisfied` e `aggregate_sources_are_determined` nel backend nativo; `alpha_not/1`, `clingo_not/1` e guardie degli encoding Prolog.

---

## 4. Il propagatore e i due backend

**Da dire.**
Il propagatore usa l'interfaccia pubblica Heuristic. 
Le euristiche per il propagatore arrivano come stringhe dentro fatti ground per non essere interpretate da gringo. 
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
- Il tempo estremamente piccolo del solo `decide` nativo esclude il lavoro precedente in `propagate` e `undo`. Per i costi usare **B7**, per la sintassi **B3**.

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
- La saturazione è un clamp a 32.767, non un wrap aritmetico. I dettagli sono in **B5**.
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
- `lc` arriva a circa 14,2 milioni di scelte a N=16 e va in timeout da N=18 sul C++.
- I numeri 3.105 e 2.397 del baseline e di `gc` sono a N=20. Il confronto 66.717 vs 86 è a N=14: non mescolare le dimensioni.
- La configurazione è ammissibile, senza una prova di ottimo di riconfigurazione: la preferenza di riuso è euristica.
- `ga` su HRP rimuove guardie rilevanti e resta un'approssimazione. I file `house-N` della suite sono generati nel progetto. `house-2` usa slack e quota legacy diversi dagli altri nove casi.

**Fonti.**
XML, HRP nativo, varianti `la/lc/gc/gc_noheur`; encoding `test_folder/encodings-native/3_HRP/`; tesi, sezioni HRP e lettura dell'informazione parziale.

---

## 7. Backend e confronto con Alpha

**Da dire.**
Su BSP e PUP, C++ e Prolog hanno tempi totali vicini perché domina il grounding. Su HRP emerge il costo delle query: il C++ impiega circa mezzo secondo contro otto secondi di Prolog.
Alpha rimane più veloce su BSP standard e PUP. Le euristiche lazy eliminano l'espansione euristica, mentre il programma base continua a pesare in clingo.
Il BSP compatto mostra quanto conti la formulazione dei vincoli. Su HRP, dove il grounding è piccolo, clingo è più veloce delle configurazioni Alpha provate.

**Note.**
- Tutte le celle di tempo della slide usano ora il campo `time` dell'XML, da runlim. Eliminata la precedente nota che mescolava timer interni ed esterni.
- BSP n=120: C++ 154,48 s, Prolog 163,33 s, Alpha Qh 1,63 s.
- BSP compatto n=200: C++ 0,15 s, Prolog 0,25 s. Alpha 4,21 s usa il proprio encoding originale: la riformulazione compatta riguarda clingo, non entrambi i sistemi.
- PUP N=200: Prolog 237,47 s esterni, non 235,073 s interni. Memoria simile a circa 12,7 GB per clingo nativo e 12,8 GB per Alpha: non una vittoria di memoria statisticamente provata.
- HRP N=20: C++ 0,51 s, Prolog 8,11 s. Rapporto circa 15,9 sui due timer esterni. Alpha Qh 15,33 s e Alpha dom 1,79 s.
- Le osservazioni riguardano famiglie e configurazioni provate. Non implicano che un'architettura vinca sempre appena il grounding è piccolo o grande.
- Per il ruolo delle euristiche dentro Alpha e i casi risolti usare **B8**.

**Fonti.**
XML, campi `time` e `mem`, righe `la`, `la_co`, `alpha` e `alpha_dom`. L'etichetta `alpha` nell'archivio corrisponde alla modalità Qh.

---

## 8. Risultati principali

**Da dire.**
Il lavoro separa due aspetti. La rappresentazione lazy evita di materializzare le euristiche sui possibili valori dinamici e riduce sensibilmente il costo nei casi studiati.
La lettura dell'assegnamento parziale determina invece se quella guida sia disponibile al momento giusto. Per queste euristiche, progettate per Alpha, la lettura Alpha-like è essenziale.
Il contributo è un propagatore sull'interfaccia pubblica di clingo, con un backend incrementale nativo e un backend Prolog più espressivo.

**Note.**
- Dire «template», non «due direttive native», quando si parla del lato lazy.
- Dire «guida efficace», non «guida identica a ga» su PUP: la saturazione delle zone modifica il ranking ground.
- Il BSP compatto rende superflua la guida nelle istanze provate. La baseline ha 60 scelte a n=200 contro 197 di `la_co`, ma la rappresentazione lazy rimane molto più piccola di quella ground.
- Limiti e prossime verifiche sono in **B9**.

---

## 9. Ringraziamenti

**Da dire.**
Grazie per l'attenzione, sono a disposizione per le domande.

---

## Riserve dopo i ringraziamenti

### B1. BSP: esempio dettagliato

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
- Per una domanda su peso 15 e target disponibili aprire la riserva **B4**.

**Fonti.**
`test_folder/encodings-native/1_BSP/BSP_ga.lp` e `BSP_la.lp`; tesi, sezioni sulla simulazione di Alpha e sulle decisioni del propagatore.

---



### B2. Disegno sperimentale e famiglie

Usare per chiarire `gc/ga/lc/la`, baseline, budget e provenienza dei casi. Una run per configurazione. Il limite configurato è 30.000 MB; i valori GB nei grafici derivano da MB/1024. I job richiedevano quattro core, senza che questo implichi quattro thread di ricerca del solver.

### B3. Rappresentazioni native e Prolog

Mostra un template nativo reale e la clausola Prolog corrispondente. Non esiste un traduttore completo automatico: questi encoding sono adattati manualmente. Il runtime C++ costruisce 2n candidati nel BSP diretto. Gringo continua a istanziare gli atomi target e il problema base.

### B4. Perché 15 non batte 14

Mostra le regole complementari e la tabella dello stato dopo `b(3)`: `b(3)` vero, `c(3)` falso, entrambi esclusi. Le guardie 0,1,2,3 sono tutte soddisfatte. Fra i soli target liberi il migliore è `c(2)` con peso 14. È il backup più utile per le domande sul diagramma.

### B5. Livelli globali e saturazione

Alpha ordina globalmente `(P,W)`. In clingo P arbitra modifiche sul medesimo target. Il flattening `W+P*M` richiede un moltiplicatore sufficientemente grande e risultati rappresentabili. Il limite positivo del bias ground è 32.767. Il lazy evita quel campo ma non ogni possibile overflow dei propri interi. Su PUP le zone restano sopra i sensori anche saturate, perdendo però l'ordine interno alle zone.

### B6. PUP

Usare per il risparmio principale di risorse: a N=200, 444,83 vs 227,11 s esterni e 25.034 vs 12.955 MB, circa 24,4 vs 12,7 GB. `ga` e `la` risolvono tutti i casi disponibili: non abbiamo misurato una nuova frontiera oltre N=200. Il 97,6% di grounding è calcolato sul timer interno di clingo. È un confronto fra le implementazioni con le rispettive limitazioni di ranking.

### B7. Dove costa il propagatore

La tabella misura il solo `decide`. Il C++ mantiene la classifica nelle altre callback, mentre Prolog rivaluta la query. Il costo nativo di manutenzione PUP è circa 0,68 s. I 1.248 candidati HRP sono risposte Prolog, non direttamente comparabili con le entry lette dal set ordinato del C++. Il miglioramento della sincronizzazione da 17,5 a 0,63 s deriva dal confronto con il precedente disegno, in campagne differenti. I generatori foreign attuali copiano e ordinano i bucket, operazione costosa nei join.

### B8. Alpha con e senza guida

I casi risolti Alpha Qh/noheur sono 20/4 nel BSP, 10/0 nel PUP e 10/3 in HRP. Il lazy grounding da solo non assicura una buona ricerca. Il confronto di tempo BSP a n=160 è omogeneo: 579,7 s clingo vs 2,28 s Alpha. Guesses/backtracks di Alpha e choices/conflicts di clasp non sono contatori confrontabili uno a uno. La differenza fra Qh e dom su HRP non è diagnosticata dalla tesi.

### B9. Verifica e limiti

Distinguere conservazione delle soluzioni, attivazione del backend e qualità della guida. I controlli piccoli non sono una prova generale di ogni encoding. Restano ripetizioni, famiglie più ampie, confronti ground senza perdita di ranking e miglioramento del piano di query Prolog.

Nella verifica locale del 6 dicembre, i test nativi e i controlli funzionali degli encoding attuali sono passati. La vecchia suite unitaria Prolog usa in parte il formato del valutatore ausiliario: forzare SWI fa fallire sei asserzioni. Questo richiede una suite SWI aggiornata, non autorizza a concludere che le query dei benchmark correnti non funzionino. Non presentare una suite ausiliaria passata come copertura completa di SWI.

---

## Fonti per le riserve

- B2, B6, B8: `clingo_hpc_graphs/results.xml`, tesi capitoli 4-6.
- B3, B4: encoding BSP e sorgenti dei propagatori; `clasp/src/heuristics.cpp` per l'applicazione delle modifiche a target liberi.
- B5: `clasp/src/logic_program.cpp`, clamp del bias in `LogicProgram::addDomHeuristic`; tesi, sezioni flattening e limite del peso.
- B7: summary dei propagatori nell'XML; `swi_prolog_heuristic_backend.cc` per lo store e gli snapshot.
- B9: harness `tools/check_equivalence.py`, verifiche locali conservate in `/home/ribben/Desktop/Thesis/output/analisi-tesi/` e limiti descritti nella tesi.

## Conteggio del parlato per slide

| Slide | Parole |
| --- | ---: |
| 1 | 26 |
| 2 | 94 |
| 3 | 94 |
| 4 | 106 |
| 5 | 136 |
| 6 | 103 |
| 7 | 95 |
| 8 | 71 |
| 9 | 9 |
| **Totale** | **734** |
