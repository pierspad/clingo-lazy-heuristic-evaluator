# Copione della discussione

14 slide principali + 3 di riserva (allineate 1-a-1 con `discussione.tex` / `discussione.pdf`).  
**Lunghezza reale del testo parlato:** ~2.150 parole.  
**Durata stimata:** ~14 min 30 s a ritmo scorrevole (~145 parole/min), ~16 min a ritmo calmo e ben scandito (~135 parole/min). *(Vedi tabella a fine file per i tagli rapidi se devi stare in 10–12 minuti.)*

Per ogni slide: **cosa c'è**, **da dire** (testo parlato basato sulla tua prova, sistemato nei dettagli tecnici), **perché / note** (per ricordare il ragionamento e rispondere alle domande).

Palette fissa in tutti i grafici e nelle tabelle: `gc_noheur` arancione, `gc` **rosso**, `ga` marrone, `lc` viola, `la` **verde**, Alpha **blu**. Alpha è blu apposta, così "linea rossa" vuol dire sempre e solo `gc`.

---

## 1. Titolo (~15 s)

**Da dire.**
Buongiorno a tutti, sono Pierpaolo Spadafora e oggi vi parlerò del mio lavoro di tesi sulla progettazione e valutazione di un propagatore custom in **clingo** per la valutazione *lazy* delle euristiche dichiarative di dominio in Answer Set Programming.

---

## 2. ASP, euristiche di dominio e architetture dei solver (~1 min 45 s)

**Cosa c'è.** Definizione di ASP ed euristiche di dominio; confronto tra motori ground-and-solve (clingo) e lazy-grounding (Alpha); obiettivo della tesi.

**Da dire.**
Per contesto, l'Answer Set Programming, o ASP, è un paradigma di programmazione dichiarativa per la modellazione e risoluzione di problemi combinatoriamente difficili.
Per risolvere un programma ASP abbiamo bisogno di engine specializzati e, a volte, conosciamo già per un dato problema un modo efficiente per affrontarlo che vogliamo suggerire all'engine. Per farlo utilizziamo le **euristiche di dominio**, che ci permettono di dire al solver in che ordine esplorare i nodi dell'albero di ricerca.

Queste euristiche devono però essere interpretate dal motore, ed esistono due famiglie principali di motori ASP: i motori **ground-and-solve**, come clingo, e i motori **lazy-grounding**, come Alpha.
I motori ground-and-solve si dividono in due componenti: il **grounder** prende in input il programma non-ground con variabili e lo trasforma in un programma proposizionale; il **solver** riceve il programma proposizionale e applica in maniera molto efficiente tecniche di pruning ed esplorazione per arrivare il più velocemente possibile alla soluzione. Il loro limite più grande è il collo di bottiglia del grounding: se un'euristica dipende dallo stato di ricerca corrente, il grounder deve enumerare tutte le possibili casistiche in anticipo, facendo esplodere memoria e tempi.
D'altro canto, i solver **lazy-grounding** istanziano le regole solo al bisogno durante la ricerca evitando questa esplosione, ma pagano un overhead maggiore nella ricerca rispetto a un solver maturo come clasp.

L'obiettivo di questa tesi è portare la valutazione *lazy* delle euristiche dinamiche **dentro clingo**, combinando la velocità di ricerca di clasp con la valutazione al volo delle euristiche.

---

## 3. Una regola euristica, due modi di usarla (~40 s)

**Cosa c'è.** La stessa regola semplice (`#heuristic b(X) : item(X). [X,true]`): a sinistra groundata prima della ricerca (4 direttive), a destra valutata durante la ricerca (0 direttive ground).

**Da dire.**
Per vedere l'idea in concreto, prendiamo una regola euristica molto semplice: ogni item può essere scelto, e i numeri più grandi hanno priorità più alta.
L'approccio tradizionale grounda questa regola *prima* della ricerca in quattro direttive fisse. Con l'approccio lazy, invece, la regola resta un **unico template** non-ground: ogni volta che clingo deve fare una scelta, il template viene valutato al volo sull'assegnamento parziale corrente e il miglior candidato ancora libero diventa la prossima decisione. Il programma base continua a essere groundato normalmente: quello che eliminiamo è il grounding dell'euristica.

**Note.** "On the fly" = la regola viene valutata nel momento in cui serve, sui valori che il solver conosce in quel punto della ricerca.

---

## 4. Perché le euristiche dinamiche esplodono: BSP (~1 min 40 s)

**Cosa c'è.** A sinistra le 11 direttive ground per il solo target `b(1)`, con la riga 5 evidenziata in verde; a destra il problema, la regola e la sequenza di decisioni.

**Da dire.**
Il problema esplode davvero quando l'euristica dipende dallo **stato di ricerca corrente**, per esempio da un aggregato su atomi che il solver sta ancora indovinando.
Guardate a destra il *Balanced Sum Problem*: dobbiamo dividere i numeri da 1 a 4 in due insiemi $B$ e $C$ con somma uguale. L'euristica pesa `b(X)` con $5\cdot\Sigma C + X$, e simmetricamente `c(X)` con $5\cdot\Sigma B + X$: in pratica, assegna sempre il numero libero più grande all'insieme più leggero. Seguendo la tabella, piazziamo 4 in $B$, poi 3 e 2 in $C$, e al passo 4 `b(1)` pesa 26 contro 21 di `c(1)`, chiudendo con $5=5$ senza alcun conflitto.

Ora guardate a sinistra cosa deve fare clingo ground per il solo target `b(1)`: non conoscendo a priori la somma corrente di $C$, il grounder deve immaginare **tutti i possibili valori** da 0 a 10 e scrivere una direttiva per ciascuno. Quando $\Sigma C = 5$, le guardie da 0 a 5 sono soddisfatte e l'ultima attiva dà peso 26. Sono 11 direttive per target, cioè 88 già a $n=4$, e la crescita è cubica: **oltre un milione di direttive** a $n=100$, contro appena **due template** nel nostro approccio lazy.
Questo rallenta pesantemente il solver e spesso fa eccedere il limite di memoria, rendendo l'istanza intrattabile: proprio una misura introdotta per velocizzare la ricerca finisce per bloccarla.

**Perché / note.**
- I numeri non sono inseriti a caso: è l'ordine prodotto dall'euristica (il più grande libero all'insieme più leggero).
- Le righe 6–10 sono grigie perché la loro condizione ($\Sigma C \ge 6, \dots$) non è ancora vera a $\Sigma C = 5$.
- Perché vince la riga 5: clasp, a pari priorità, tiene l'ultima direttiva attivata; con guardie $S \le \Sigma C$ e pesi crescenti in $S$, l'ultima attivata è anche quella di peso massimo (tesi §3.1.1).
- Conteggio: (somma max = 10) → 11 valori × 2 predicati × 4 numeri = 88; a $n=100$: $2 \times 100 \times 5051 = 1.010.200$.

---

## 5. Leggere un assegnamento parziale: due semantiche (~1 min 20 s)

**Cosa c'è.** Tabella con le tre differenze (`not a`, `#sum`, `#max` vuoto) tra lettura clingo-like e Alpha-like; box con la causa comune.

**Da dire.**
C'è però un'altra differenza fondamentale tra clingo e Alpha, che è l'altro solver da cui prende spunto questo lavoro, e riguarda come l'euristica legge un **assegnamento parziale** durante la ricerca. Sottolineo che riguarda solo le condizioni dell'euristica: gli answer set del programma non cambiano.

In clingo, quando una direttiva euristica contiene un letterale negativo `not a`, il solver attende che `a` sia dimostrato esplicitamente falso; allo stesso modo, un aggregato come `#sum` ha un valore solo quando tutti gli atomi coinvolti sono già stati assegnati, e un `#max` vuoto a inizio ricerca vale $-\infty$.
Al contrario, la semantica di Alpha applica una lettura a mondo chiuso sullo stato corrente: finché `a` non è vero, `not a` è considerato valido; `#sum` somma gli elementi veri *finora*; e il `#max` vuoto vale 0.

Il problema ha quindi un'unica radice: la semantica clingo-like **aspetta informazione stabile**. Ma su BSP, quando `b(X)` è ancora libero e vogliamo deciderlo, anche `c(X)` è libero e la somma non è definitiva: con la lettura clingo-like l'euristica scatterebbe solo *dopo* la scelta che avrebbe dovuto guidare.

**Perché / note.**
- La differenza vale solo per le condizioni delle euristiche: in clasp le regole del programma restano invariate (tesi §3.1: `DomainHeuristic::propagate` applica la direttiva solo se il target è `value_free`).
- **#max vuoto**: a inizio ricerca nessun atomo è vero, quindi ogni `#max` sull'assegnamento parziale è vuoto. In clingo vale `#inf` ($-\infty$), invalidando pesi o confronti (es. capacità residua in PUP); Alpha usa 0 (tesi §3.1.1).

---

## 6. Il propagatore lazy in clingo (~2 min)

**Cosa c'è.** Diagramma delle callback dell'interfaccia `Heuristic` di clingo (`init`, `propagate`, `decide`, `undo`) e confronto tra i due backend (C++ nativo vs SWI-Prolog embedded).

**Da dire.**
Per affrontare entrambi i problemi ho introdotto un propagatore custom sfruttando l'interfaccia pubblica **`Heuristic`** di clingo, che permette di agganciarsi alle quattro callback del solver clasp: `init`, `propagate`, `decide` e `undo`.

Innanzitutto, il programma ASP originale viene riscritto sostituendo la direttiva `#heuristic` con un **fatto** che la rappresenta: in questo modo il grounder non la interpreta e non la istanzia. Durante **`init`**, il nostro propagatore legge questi fatti, ne estrae la struttura originale e costruisce le strutture dati interne: mappe hash efficienti per atomi positivi e negativi, e *abstract syntax tree* per aggregati e formule di peso.

Poi, durante la ricerca, clasp esegue la sua propagazione e ci notifica tramite `propagate` quando viene assegnato un letterale osservato, tramite `decide` quando ha bisogno di una scelta, e tramite `undo` durante il backtracking. Abbiamo implementato **due backend** con approcci opposti:
- Nel **backend nativo C++**, il lavoro si fa **durante la propagazione**: `propagate` aggiorna incrementalmente somme, conteggi e massimi e mantiene i candidati liberi già ordinati per peso, mentre `undo` sottrae i valori e ripristina la classifica. Così, quando clasp chiama `decide`, dobbiamo solo prendere il miglior candidato libero in cima all'insieme, in circa un decimillesimo di millisecondo ($\sim 10^{-4}\text{ ms}$).
- Il secondo è un **backend con SWI-Prolog embedded**, che riprende direttamente l'idea delle euristiche *query-based* (`qh`) di **Comploi-Taupe** et al. su Alpha: qui `propagate` e `undo` si limitano a registrare quali atomi sono veri, falsi o liberi, letti direttamente in memoria da Prolog tramite predicati *foreign* (`true_atom/1`, `false_atom/1`); il lavoro vero si fa in `decide`, eseguendo la query Prolog dell'euristica da zero per trovare il candidato migliore. È molto più espressivo, ma costa tra 0,5 e 70 millisecondi a decisione.

**Note (verificato nel codice).**
- `clingo-native`: `propagate` aggiorna gli aggregati con `state->add(...)` e aggiorna `active_decision_ranks_` (`std::set` ordinato); `decide` legge il top.
- `clingo-prolog`: `propagate`/`undo` chiamano solo `synchronize_query_backend_literal`; le regole euristiche sono passate come stringhe `heuristic("...")` valutate come query Prolog con `holds/1`, `alpha_not/1`, `clingo_not/1`, `target_available/1`.

---

## 7. Disegno sperimentale (~50 s)

**Cosa c'è.** Matrice $2 \times 2$ (`gc`, `ga`, `lc`, `la`), baseline `gc_noheur`, riferimento esterno Alpha (`qh`), budget (600 s, 30 GB, clingo 5.8.0), e le tre famiglie di benchmark (BSP, PUP, HRP).

**Da dire.**
Per separare in modo pulito l'effetto della valutazione lazy da quello della semantica, abbiamo costruito questa matrice $2\times 2$: **ground contro lazy** incrociato con **semantica clingo-like contro Alpha-like**, ottenendo le quattro varianti `gc`, `ga`, `lc` e `la`.
`gc` è clingo standard; `ga` è la miglior simulazione possibile della semantica Alpha *dentro* clingo ground. Aggiungiamo la baseline senza euristica (`gc_noheur`) e il solver **Alpha** (`qh`) come riferimento esterno, con un budget di 600 secondi e 30 GB di RAM su clingo 5.8.0.
I test coprono tre famiglie complementari: **BSP** (somme dinamiche e grounding base pesante), **PUP** (conteggi e massimi dinamici, ricerca difficile) e **HRP** (programma piccolo, senza aggregati dinamici, ma con cinque livelli di priorità protetti da `not`).

**Note.** Cluster HPC `kr-node`, 4 core, `runlim`, clingo 5.8.0, SWI-Prolog 10.0.2, Alpha build Qh (`domspec_heuristics_extended_prolog`, `-Xmx28g`). Una run per configurazione.

---

## 8. BSP: 120 scelte, 0 conflitti, 0,04 s (~1 min 30 s)

**Cosa c'è.** Grafico del tempo di solving (`gc` rosso, `gc_noheur` arancione, `ga` marrone, `lc` viola, `la` verde) e tabella a $n=120$ (backend C++).

**Da dire.**
Partiamo da **BSP**. Il riferimento onesto è clingo standard, `gc`, la linea rossa: le sue oltre un milione di direttive non si attivano mai per il problema di semantica che abbiamo visto, ma appesantiscono enormemente il solver. A $n=120$ impiega quasi **300 secondi** di solving contro i 45 della baseline senza euristica (`gc_noheur`, in arancione), e da $n=140$ va in timeout: fa quindi *peggio* che non avere l'euristica.
Se in clingo ground simuliamo la semantica di Alpha (`ga`, linea marrone), la guida è perfetta fino a $n=50$, ma i pesi crescono cubicamente e saturano il campo a 16 bit con segno di clasp: da $n=60$ la classifica si rompe e da $n=70$ va in timeout.

La variante lazy con semantica clingo (`lc`, viola) non scatta mai e ripercorre esattamente la ricerca della baseline.
Invece la nostra variante lazy con semantica Alpha, **`la`**, la linea verde piatta in basso, guida fin dalla prima decisione: a $n=120$ risolve il problema in **120 scelte, zero conflitti e appena 0,04 secondi di solving**.
L'impronta dell'euristica crolla da un milione di direttive a due. Il tempo residuo (154 s) è interamente grounding del programma base (52,8 milioni di regole): riscrivendo il vincolo di bilanciamento in forma compatta (`la_co`), $n=120$ si risolve in **6 millisecondi**.

**Perché / note — i tre modi di fallire.**
1. **`gc`** (semantica clingo): euristica inerte + costo di rappresentazione → peggio della baseline (frontiera 130 vs 150).
2. **`ga`** (Alpha simulata in ground): guida ottima, ma esplosione del grounding e saturazione pesi `int16` (max 32.767; vedi Backup 1).
3. **`la`**: stessa guida di `ga`, senza groundare l'euristica e con ranking interno a 32 bit.

---

## 9. PUP: metà tempo e metà memoria rispetto alle euristiche ground (~1 min 10 s)

**Cosa c'è.** Tempo totale (sinistra) e memoria di picco RSS (destra); Alpha in blu.

**Da dire.**
Su **PUP**, la guida euristica diventa indispensabile per scalare. Senza euristica clingo si ferma a $N=80$, e con le euristiche standard (`gc` in rosso) addirittura a $N=60$. Solo le varianti con lettura Alpha-like arrivano fino a $N=200$.
Qui il vantaggio della valutazione lazy emerge in modo molto chiaro: rispetto alla simulazione ground `ga` (marrone), a $N=200$ la nostra variante **`la`** (verde) ottiene la stessa qualità di guida ma **dimezza sia il tempo totale** — da 445 a 227 secondi — **sia la memoria di picco**, da 24,4 a 12,7 GB, lontano dal limite di 30 GB.

Rispetto ad **Alpha** (in blu), la memoria di picco è praticamente identica (12,7 contro 12,8 GB), ma Alpha è 4,5 volte più veloce e cresce più piatto. Il motivo è che il **97,6% del tempo di `la`** è speso nel groundare il *programma base* prima della ricerca, mentre Alpha grounda le regole solo lungo il cammino che sta esplorando.

**Perché / note.**
- La curva di `la` sembra ripida ma riflette il grounding del base program (la ricerca a $N=200$ fa solo 272 scelte in pochi secondi).
- Memoria di Alpha include la JVM; 12,7 vs 12,8 GB è parità.
- Attenzione: Alpha è **blu** (non dire mai "linea rossa" per Alpha).

---

## 10. HRP: la semantica decide la ricerca (~1 min 05 s)

**Cosa c'è.** Numero di scelte fino alla prima soluzione in scala logaritmica (`lc` viola esplode; `la` e `ga` in basso piatte).

**Da dire.**
**HRP** isola completamente il ruolo della **semantica**. Qui il programma è piccolo e non ci sono aggregati dinamici: l'euristica definisce cinque livelli di priorità — dal riuso della vecchia configurazione agli oggetti lunghi, corti, armadi e resto a falso — con condizioni protette da `not`, come "l'armadio non è pieno".
Con la lettura Alpha-like, `la` trova la soluzione in circa 6 scelte per persona e zero conflitti: **122 scelte** a $N=20$, contro 3.105 senza euristica e 2.397 di `gc` (dove scattano solo le regole senza condizioni).
Guardate invece la curva viola di **`lc`**: in modalità lazy con semantica clingo-like, le regole protette da `not` aspettano, mentre quelle senza guardia scattano subito, **invertendo l'ordine di priorità**. L'euristica diventa attivamente fuorviante: 66.717 scelte a $N=14$, 14 milioni a $N=16$, poi timeout.
Essendo un programma piccolo, tutte le altre varianti chiudono sotto il secondo: qui il guadagno è pura qualità della ricerca.

**Perché / note.**
- HRP è il caso di studio 1 di Comploi-Taupe et al.
- In HRP `ga` è solo un'approssimazione (rimuove le guardie `not fullCabinet(C)`), mentre `la` valuta effettivamente le guardie sul trail; il riferimento vero è Alpha.

---

## 11. Compromesso tra backend: C++ nativo vs SWI-Prolog embedded (~1 min 20 s)

**Cosa c'è.** Tabella con costo per decisione (`ms/dec`), tempo di esecuzione e quota nel propagatore per C++ e SWI-Prolog su BSP, PUP e HRP.

**Da dire.**
Vediamo ora i risultati del confronto tra i nostri due backend, **C++ nativo** e **SWI-Prolog embedded**, così da capire il costo reale dell'approccio basato su query Prolog.
In termini di latenza per decisione, C++ resta sempre sull'ordine di $10^{-4}$ millisecondi, mentre Prolog va da 0,45 millisecondi su BSP fino a 72 millisecondi su HRP.
Tuttavia, su **BSP** e **PUP**, dove servono pochissime decisioni e il tempo è dominato dal grounding del programma base, Prolog resta molto vicino al C++: 0,10 secondi contro 0,04 di solving su BSP, e 235 secondi contro 227 su PUP — anche grazie ai predicati *foreign* che leggono il trail C++ sul posto e hanno ridotto la sincronizzazione di 27 volte.
Il divario esplode invece su **HRP**: il programma base è minuscolo, ma i join non-ground in Prolog generano in media 1.248 candidati per ogni chiamata. Qui **C++ impiega 0,51 secondi**, mentre **Prolog sale a 8,08 secondi**, passando il 94,5% del tempo dentro il propagatore: è 16 volte più lento, in cambio però di una piena espressività relazionale senza i vincoli di un DSL fisso.

**Note.** Per domande sui dettagli (`lc` con 78.565 chiamate e sincronizzazione PUP 17,5 s → 0,63 s), vedi Backup 2.

---

## 12. Confronto con il solver lazy-grounding Alpha (~1 min 05 s)

**Cosa c'è.** Tabella comparativa `clingo + lazy heur. (la)` contro `Alpha (qh)` su BSP (standard e compatto), PUP e HRP, con box riassuntivo.

**Da dire.**
Infine, il confronto diretto con **Alpha** (`qh`) riassume bene dove si colloca il nostro approccio rispetto a un solver interamente lazy-grounding.
Su **BSP standard** e su **PUP**, Alpha resta più veloce perché il collo di bottiglia rimasto è il grounding del programma base: 52,8 milioni di regole in BSP, e quasi il 98% del tempo in PUP.
Appena però il programma base è compatto — come in **BSP compatto**, dove risolviamo $n=200$ in **0,15 secondi** contro i 4,2 di Alpha, oppure in **HRP**, dove chiudiamo in **0,51 secondi e 50 MB** contro i 15,3 secondi e 1,7 GB di Alpha (`qh`) — **clingo con il nostro propagatore vince nettamente**, grazie alla velocità di clasp.

In sintesi: le euristiche lazy rimuovono completamente la componente *euristica* del collo di bottiglia e raggiungono la stessa qualità di guida di Alpha; quello che decide il vincitore finale è solo la dimensione del programma base.

---

## 13. Risultati principali e contributo (~55 s)

**Cosa c'è.** Due box con i takeaway principali (1. Ground vs lazy; 2. Semantica su assegnamento parziale) + box Contribution.

**Da dire.**
Per concludere, questo lavoro porta a due risultati principali.
Primo, **valutazione ground contro lazy**: valutare l'euristica in modo lazy paga enormemente quando dipende dallo stato dinamico della ricerca, evitando l'esplosione del grounding — da oltre un milione a due direttive su BSP e metà tempo e metà memoria su PUP.
Secondo, **la semantica sull'assegnamento parziale**: poiché un'euristica decide atomi non ancora fissati, attendere informazione stabile la rende inerte, come su BSP e PUP, o addirittura fuorviante, come su HRP. La lettura Alpha-like è quindi una scelta progettuale essenziale.

Il contributo della tesi è un propagatore modulare costruito sull'interfaccia pubblica `Heuristic` di clingo, che abilita euristiche dichiarative dinamiche sullo stato vivo della ricerca, offrendo sia un backend C++ ad alte prestazioni sia un backend SWI-Prolog altamente espressivo.

---

## 14. Ringraziamenti (~5 s)

**Da dire.**
Grazie a tutti per l'attenzione, sono a disposizione per eventuali domande.

---

## Riepilogo stima dei tempi (~2.150 parole totali)

| Blocco | Slide | Parole | Durata (~135 p/min) | Durata (~150 p/min) |
| :--- | :---: | :---: | :---: | :---: |
| Titolo, contesto ASP, ground vs lazy | 1–3 | 372 | ~2 min 45 s | ~2 min 30 s |
| I due ostacoli: BSP + Semantica parziale | 4–5 | 402 | ~3 min 00 s | ~2 min 40 s |
| Soluzione: propagatore + C++ vs Prolog | 6 | 280 | ~2 min 05 s | ~1 min 50 s |
| Esperimenti: Setup, BSP, PUP, HRP | 7–10 | 630 | ~4 min 40 s | ~4 min 10 s |
| Confronto C++ vs Prolog + Alpha | 11–12 | 329 | ~2 min 25 s | ~2 min 10 s |
| Conclusioni e saluti | 13–14 | 137 | ~1 min 00 s | ~0 min 55 s |
| **Totale** | **14** | **2.150** | **~15 min 55 s** | **~14 min 15 s** |

- **Ritmo sostenuto (~150 parole/min, tipico di chi conosce bene il discorso):** ~14 min 15 s
- **Ritmo medio (~135 parole/min, ideale con pause sui grafici):** ~15 min 55 s
- **Se lo slot della discussione è di 10–12 minuti:**
  - Salta la lettura dettagliata della Slide 3 (fondila in 2 frasi mentre passi alla Slide 4): **-30 s**
  - Nella Slide 4 racconta solo il risultato (88 → 1.010.200 vs 2 template) senza elencare ogni singolo passo della tabella: **-45 s**
  - Nella Slide 11 vai dritto al punto (*"su BSP/PUP quasi pari, su HRP 0,51 s vs 8,08 s perché genera 1.248 candidati/chiamata"*): **-45 s**
  - Nella Slide 13 riassumi in 30 s senza ripetere tutti i numeri già detti: **-30 s**
  - Risultato: scendi facilmente intorno agli **11–12 minuti** senza perdere alcun concetto chiave.

---

## Slide di riserva

**Backup 1 – Saturazione dei pesi (`int16`).** `clasp` memorizza i pesi `#heuristic` in un intero a 16 bit con segno (`int16`, max 32.767). In BSP crescono come $\Theta(n^3)$: somme diverse collassano sullo stesso peso, `ga` degrada a $n=60$ e va in timeout da $n=70$. Il propagatore C++ ordina internamente a 32 bit e restituisce direttamente il letterale. BSP compatto a $n=200$: baseline 604 regole, `la_co` 606, `ga_co` 8.101.503.

**Backup 2 – Costo per decisione, C++ vs SWI-Prolog.** C++ $\sim 10^{-4}\text{ ms}$ sempre; Prolog 0,07–0,45 ms (BSP), 13,09 ms (PUP 200), 71,93 ms (HRP 20, 1.248 candidati/chiamata, 94,5% del tempo nel propagatore). I predicati *foreign* (`true_atom/1`, `false_atom/1`) leggono il trail C++ sul posto e hanno tagliato la sincronizzazione su PUP da 17,5 s a 0,63 s ($27\times$).

**Backup 3 – C++ vs Prolog vs Alpha.** Tabella riassuntiva a tre colonne per famiglia.

### Note rapide per le domande
- **Protocollo:** cluster HPC `kr-node`, 4 core, 600 s / 30 GB (`runlim`), clingo 5.8.0, SWI-Prolog 10.0.2, Alpha build Qh (`domspec_heuristics_extended_prolog`, `-Xmx28g`); una run per configurazione.
- **Perché `gc` è peggio di nessuna euristica:** direttive inerti aggiungono variabili ($\times 50$ a $n=100$) e possono alterare VSIDS.
- **`alpha_dom` vs `alpha_qh` su HRP:** stesse direttive, valutazione nativa vs via query Prolog; `dom` 1,79 s senza backtrack, `qh` 15,33 s con 2.142 backtrack (non diagnosticato nella tesi).
