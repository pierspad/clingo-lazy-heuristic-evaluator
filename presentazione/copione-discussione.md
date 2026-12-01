# Copione della discussione (italiano, da tradurre)

12 slide principali + 3 di riserva. Obiettivo ~5 minuti. Per ogni slide: **cosa c'è**, **cosa dire** (testo parlato), **perché / note** (per ricordare il ragionamento e rispondere alle domande).

Palette fissa in tutti i grafici e nelle tabelle: `gc_noheur` arancione, `gc` **rosso**, `ga` marrone, `lc` viola, `la` **verde**, Alpha **blu**. Alpha è blu apposta, così "linea rossa" vuol dire sempre e solo `gc`.

---

## 1. Titolo (~15 s)

**Da dire.**
In Answer Set Programming descriviamo cosa rende valida una soluzione, e le euristiche di dominio dicono al solver quale scelta provare per prima. In clingo, però, le direttive `#heuristic` vengono groundate prima della ricerca: questo si rompe quando l'euristica dipende dallo stato corrente della ricerca. In questa tesi ho costruito un propagatore che valuta le euristiche dichiarative in modo lazy, durante la ricerca, dentro clingo.

---

## 2. Una regola euristica, due modi di usarla (~25 s)

**Cosa c'è.** La stessa regola: a sinistra groundata prima della ricerca (4 direttive), a destra valutata durante la ricerca (0 direttive).

**Da dire.**
Prendiamo una regola semplice: ogni item può essere scelto, e i numeri più grandi hanno priorità più alta. L'approccio ground-and-solve la espande in quattro direttive *prima* che il solver parta, e queste restano fisse. L'approccio lazy invece la tiene come un unico template: ogni volta che clingo deve fare una scelta, il template viene valutato *al volo* sull'assegnamento parziale corrente, e il miglior candidato ancora libero diventa la prossima decisione. Il programma base viene comunque groundato: quello che evitiamo è il grounding dell'euristica.

**Note.** "On the fly" = la regola viene calcolata nel momento in cui serve, con i valori che il solver conosce in quel momento.

---

## 3. Perché le euristiche dinamiche esplodono: BSP (~40 s)

**Cosa c'è.** A sinistra le 11 direttive ground per il solo target `b(1)`, con la riga 5 evidenziata in verde; a destra il problema, la regola e la sequenza di decisioni.

**Da dire.**
Il problema vero nasce quando l'euristica dipende da un aggregato su atomi che il solver sta ancora indovinando. Nel Balanced Sum Problem dobbiamo dividere i numeri da 1 a 4 in due insiemi B e C con la stessa somma. L'euristica dice: metti X in B con peso cinque volte la somma attuale di C più X, e simmetricamente per C. In pratica il prossimo numero, il più grande libero, va all'insieme più leggero.
Seguiamo la ricerca nella tabella: all'inizio le somme sono zero, quindi si piazza il 4 in B. Ora C è più leggero e riceve il 3, poi il 2: C vale 5, B vale 4. All'ultimo passo `b(1)` pesa 26 e batte `c(1)` che pesa 21, e otteniamo 5 = 5 senza un solo conflitto.
Il punto è che clingo ground non può calcolare la somma di C durante la ricerca. Deve scrivere una direttiva per ogni valore possibile della somma, da 0 a 10, ciascuna con la condizione "la somma è almeno S". Quando la somma vale 5, le direttive da 0 a 5 sono soddisfatte, quelle da 6 a 10 no, e la più alta attiva dà proprio il peso 26. Sono 11 direttive per ogni target, 88 per n uguale a 4, e la crescita è cubica: oltre un milione a n = 100. Con il propagatore lazy restano due template.

**Perché / note.**
- I numeri non sono "inseriti" a caso nell'ordine 4, 2, 3, 1: è l'ordine prodotto dall'euristica stessa (il più grande libero, all'insieme più leggero). Nel vecchio slide c'era solo lo stato finale; ora c'è la sequenza.
- Le righe 6–10 sono grigie perché la loro condizione (somma ≥ 6, …) **non è ancora vera**: a ΣC = 5 non sono attive.
- Perché vince la riga 5: clasp, a pari priorità, tiene l'ultima direttiva attivata; con guardie "S ≤ somma" e pesi crescenti in S l'ultima attivata è anche quella di peso massimo (tesi §3.1.1).
- Conteggio: (somma max = 10) → 11 valori × 2 predicati × 4 numeri = 88; a n=100: 2 × 100 × 5051 = 1.010.200.

---

## 4. Il propagatore lazy in clingo (~35 s)

**Cosa c'è.** I callback dell'interfaccia `Heuristic` di clingo e i due backend.

**Da dire.**
Ci integriamo in clingo tramite la sua interfaccia pubblica per propagatori euristici. In `init` leggiamo i template dell'euristica e costruiamo la nostra rappresentazione: indicizziamo i candidati e registriamo i letterali da osservare. Poi, durante la ricerca, clingo chiama tre metodi: `propagate` quando un letterale osservato viene assegnato, `decide` quando deve fare una scelta, `undo` quando fa backtracking.
I due backend implementano gli stessi tre metodi, ma la differenza è *dove* fanno il lavoro.
Il backend C++ lavora durante la propagazione: `propagate` aggiorna in modo incrementale somme, conteggi e massimi, e mantiene i candidati liberi ordinati per peso; `decide` deve solo prendere il primo dell'insieme ordinato, circa un decimillesimo di millisecondo; `undo` sottrae i valori e ripristina l'ordine.
Il backend Prolog lavora al momento della decisione: `propagate` e `undo` si limitano a registrare quali atomi sono veri, falsi o liberi, in una struttura che Prolog legge con `true_atom` e `false_atom`. È `decide` che esegue la query Prolog dell'euristica da zero e sceglie la risposta migliore: da mezzo millisecondo fino a settanta. In cambio, si possono scrivere euristiche relazionali molto più ricche.

**Note (verificato nel codice).** `clingo-prolog/.../heuristic_propagator.cc`: `propagate`/`undo` chiamano solo `synchronize_query_backend_literal`. `clingo-native/.../heuristic_propagator.cc`: `propagate` fa `state->add(...)` sugli aggregati e `refresh_candidates_*`; `decide` scorre `active_decision_ranks_` (std::set ordinato).

---

## 5. Leggere un assegnamento parziale: due semantiche (~35 s)

**Cosa c'è.** Tabella con le tre differenze; box con la causa comune.

**Da dire.**
Un'euristica agisce *prima* che i suoi atomi siano decisi, quindi deve leggere informazione incompleta. E qui c'è una scelta di semantica. Sottolineo: riguarda solo le condizioni dell'euristica; gli answer set del programma non cambiano.
Con la lettura alla clingo, `not a` vale solo quando `a` è stato assegnato falso; un `#sum` ha un valore solo quando tutti i suoi elementi sono assegnati; un `#max` vuoto vale meno infinito. Con la lettura alla Alpha, `not a` vale finché `a` non è vero, la somma è quella degli atomi veri finora, e il max vuoto vale zero.
Il motivo dei problemi è uno solo: la lettura clingo aspetta informazione stabile. Ma in BSP, quando `b(X)` è ancora libero, anche `c(X)` è libero, quindi `not c(X)` non è ancora vero, e la somma non è definitiva. L'euristica scatterebbe solo dopo la scelta che dovrebbe guidare.

**Perché / note.**
- Sì, la differenza vale solo per le euristiche: in clasp le regole del programma restano quelle (tesi §3.1: `DomainHeuristic::propagate` applica la direttiva solo se il target è `value_free`; se la condizione implica il valore del target, la direttiva non scatta mai).
- Negazione e aggregati sono due problemi diversi con la stessa causa (aspettare valori stabili); se l'euristica li ha entrambi, il problema si somma.
- **#max vuoto**: a inizio ricerca nessun atomo è vero, quindi ogni `#max` letto sull'assegnamento parziale è vuoto. In clingo vale `#inf` (−∞): qualunque peso calcolato con quel valore (es. capacità residua in PUP) diventa senza senso o la condizione di confronto fallisce, proprio quando l'euristica serve di più. Alpha usa 0. Per questo tutti gli encoding scrivono `#max{0; ...}` e entrambi i backend restituiscono 0 sul vuoto (tesi §3.1.1 "Empty aggregates").

---

## 6. Disegno sperimentale (~20 s)

**Da dire.**
Incrociando dove valutiamo l'euristica, ground o lazy, e come la leggiamo, clingo o Alpha, otteniamo quattro varianti: `gc`, `ga`, `lc`, `la`. `gc` è clingo standard, cioè le euristiche come si scrivono oggi. `ga` è il meglio che si può fare *senza* il mio propagatore: simula la semantica di Alpha dentro clingo ground. In più c'è la baseline senza euristica e il solver Alpha come riferimento esterno. Budget di 600 secondi e 30 GB, clingo 5.8.0. Tre benchmark: BSP con somme dinamiche, PUP con conteggi e massimi dinamici, e HRP, che non ha aggregati dinamici ma cinque livelli di priorità protetti da negazioni.

**Note.** clingo 5.8.0 verificato: `CLINGO_VERSION "5.8.0"` in `clingo-native/libclingo/clingo.h` e `clingo-prolog/libclingo/clingo.h`, CHANGES.md e tesi §5.1. SWI-Prolog 10.0.2. Una sola esecuzione per configurazione.

---

## 7. BSP: 120 scelte, 0 conflitti, 0,04 s (~45 s)

**Cosa c'è.** Grafico del tempo di solving (gc rosso, gc_noheur arancione, ga marrone, lc viola, la verde) e tabella a n = 120.

**Da dire.**
Partiamo dal riferimento corretto, che è clingo standard, `gc`, la linea rossa. Le sue direttive, oltre un milione, non scattano mai per il problema di semantica appena visto, ma il solver se le deve portare dietro: la formula diventa cinquanta volte più grande e a n = 120 servono 300 secondi di solving contro i 45 della baseline senza euristica, la linea arancione. Quindi l'euristica standard fa *peggio* che non averla.
Se in clingo ground simuliamo la semantica di Alpha, `ga`, la linea marrone, la guida diventa perfetta: n scelte e zero conflitti fino a n = 50. Ma il prezzo è groundare ancora più direttive, e i pesi superano il campo a 16 bit di clasp: da n = 60 la classifica si rompe e da n = 70 va in timeout.
La variante lazy con semantica clingo, `lc`, non scatta mai e rifà esattamente la ricerca della baseline. La variante lazy con semantica Alpha, `la`, la linea verde, risolve n = 120 con 120 scelte, zero conflitti e 4 centesimi di secondo di ricerca.
L'impronta dell'euristica passa da un milione di direttive a due. Il tempo che resta è il grounding del programma base, 52 milioni di regole; se riscriviamo anche il vincolo in forma compatta, tutto si risolve in sei millisecondi.

**Perché / note — i tre modi di fallire.**
1. **gc** (vera semantica clingo): euristica inerte + costo di rappresentazione → peggio della baseline (BSP frontiera 130 vs 150).
2. **ga** (Alpha simulata in ground): guida ottima, ma più direttive → più grounding/memoria, e saturazione dei pesi (16 bit, max 32.767). Su PUP lo stesso approccio arriva a 24,4 GB su 30: più memoria = meno istanze risolvibili.
3. **la**: stessa guida di ga, senza groundare l'euristica.
Ricorda: ga non è "la semantica di clingo", è clingo modificato per imitare Alpha; il confronto onesto con lo stato dell'arte è contro **gc**.

---

## 8. PUP: metà tempo e metà memoria rispetto alle euristiche ground (~40 s)

**Cosa c'è.** Tempo totale e memoria di picco; Alpha in blu.

**Da dire.**
Su PUP la guida diventa necessaria per arrivare in fondo. Senza euristica clingo si ferma a N = 80, e con le euristiche standard, `gc` in rosso, addirittura a 60. Solo le varianti con lettura Alpha arrivano fino a 200. Tra queste, `ga` deve srotolare tutti i valori possibili di conteggi e massimi nel programma ground: a N = 200 servono 445 secondi e 24 GB, vicino al limite di 30. `la` ottiene la stessa guida con 227 secondi e 12,7 GB: circa la metà in tempo e in memoria.
Rispetto ad Alpha, in blu, la memoria è la stessa, ma Alpha è 4,5 volte più veloce e la sua curva cresce più piatta. Il motivo è che il 97,6% del tempo di `la` è grounding del *programma base*, che clingo fa per intero prima di cercare, mentre Alpha grounda le regole solo lungo il cammino di ricerca che segue. Il mio lavoro elimina il grounding dell'euristica, non quello del problema.

**Perché / note.**
- La curva di `la` sembra esponenziale ma è la curva del grounding del base program (stessa forma di ga, metà altezza). Non è un problema del propagatore: la ricerca dura pochi secondi (272 scelte a N=200).
- Alpha è "più efficiente" perché è un solver interamente lazy-grounding: con guida perfetta non esplora rami inutili e quindi grounda poco. Non abbiamo istanze oltre 200 (ultima pubblicata), quindi non si può dire come evolverebbe.
- Memoria Alpha include JVM; 12,7 vs 12,8 non è una vittoria, è parità.
- La frase da dire: "la linea verde va confrontata con la marrone (stessa guida, ground) e con quella rossa (clingo standard, che si ferma subito)". Non dire "linea rossa" per Alpha: Alpha ora è blu.

---

## 9. HRP: la semantica decide la ricerca (~35 s)

**Cosa c'è.** Numero di scelte in scala logaritmica.

**Da dire.**
HRP risponde a un'altra domanda. Qui non ci sono aggregati dinamici: l'euristica ha cinque livelli di priorità, prima riusare la vecchia configurazione, poi oggetti lunghi, oggetti corti, armadi nelle stanze e infine tutto il resto a falso, e le condizioni sono protette da negazioni come "l'armadio non è pieno".
Con la lettura Alpha, `la` trova la soluzione con circa sei scelte per persona e zero conflitti, 122 a N = 20. La baseline senza euristica ne fa 3.100, e `gc` 2.400, perché da clingo scattano solo le regole senza condizioni. Il caso peggiore è `lc`: le regole protette da negazioni aspettano, quelle senza guardia scattano subito, e quindi l'euristica guida attivamente nell'ordine sbagliato: 66.717 scelte a N = 14, 14 milioni a 16, poi timeout.
Essendo un programma piccolo, tutte le altre varianti finiscono sotto il secondo: qui il guadagno è la qualità della ricerca, non il tempo.

**Perché / note.**
- Sì, HRP usa euristiche (caso di studio 1 di Comploi-Taupe et al.), ma senza aggregati dinamici. Quindi `gc` ≠ `gc_noheur`: in `gc` le direttive incondizionate scattano all'inizio e qualcosa guidano; quelle condizionate da `not` restano inerti.
- Perché `gc_noheur` è veloce: istanze piccole, clasp esplora migliaia di scelte in millisecondi. Il vantaggio reale della lettura Alpha qui è 25× meno scelte e 0 conflitti, non i secondi.
- `ga` in HRP è un'approssimazione (rimuove le guardie `not fullCabinet(C)`), per questo il riferimento vero è Alpha.

---

## 10. Risultati principali (~35 s)

**Da dire.**
Riassumo su due assi. Primo, ground contro lazy: valutare lazy conviene quando l'euristica dipende dallo stato corrente del solver, per esempio da aggregati su atomi ancora da indovinare. Lì il ground-and-solve deve scrivere una direttiva per ogni valore raggiungibile, un'esplosione combinatoria, mentre lazy calcola il valore al volo: in BSP da un milione di direttive a due, e in PUP la stessa guida della simulazione ground con metà tempo e metà memoria.
Secondo, la semantica: un'euristica deve decidere atomi non ancora stabiliti. Se aspetta informazione stabile diventa inerte, come in BSP e PUP, oppure fuorviante, come in HRP. La semantica quindi non è un dettaglio: queste euristiche richiedono la lettura alla Alpha.
Il contributo è questo: euristiche dinamiche dichiarative valutate sullo stato vivo della ricerca attraverso l'interfaccia pubblica di clingo, con un backend C++ veloce e uno Prolog espressivo.

---

## 11. Confronto con Alpha (~30 s)

**Da dire.**
Infine il confronto con Alpha, che è un solver interamente lazy-grounding. Su BSP e PUP Alpha è più veloce, perché il collo di bottiglia che resta è groundare il programma base: in BSP 52 milioni di regole. Se il programma base si scrive in modo compatto, clingo con euristiche lazy risolve n = 200 in 15 centesimi, contro i 4 secondi di Alpha. Su PUP la memoria è la stessa, e su HRP, dove il programma è piccolo, clingo vince nettamente: mezzo secondo contro 15.
In sintesi: le euristiche lazy tolgono la parte *euristica* del collo di bottiglia e raggiungono la stessa qualità di guida di Alpha. Quello che resta è il programma base: Alpha vince quando è enorme da groundare, clingo vince quando è piccolo.

---

## 12. Grazie (~5 s)

**Da dire.** Grazie per l'attenzione.

---

## Slide di riserva

**A1 – Saturazione dei pesi.** clasp memorizza i pesi `#heuristic` in un `int16` (max 32.767). In BSP crescono come Θ(n³): somme diverse collassano sullo stesso peso, `ga` degrada a n=60 e va in timeout da 70. Il propagatore C++ ordina internamente a 32 bit e restituisce direttamente il letterale. BSP compatto a n=200: baseline 604 regole, `la_co` 606, `ga_co` 8.101.503.

**A2 – Costo per decisione.** C++ ~10⁻⁴ ms sempre; Prolog 0,07–0,45 ms (BSP), 13 ms (PUP 200), 72 ms (HRP 20, 1.248 candidati per chiamata, 94,5% del tempo nel propagatore). I predicati foreign hanno ridotto la sincronizzazione su PUP da 17,5 s a 0,63 s (27×).

**A3 – C++ vs Prolog vs Alpha.** Tabella riassuntiva per famiglia (ex slide 9).

### Note rapide per le domande
- **Protocollo:** cluster HPC `kr-node`, 4 core, 600 s / 30 GB (`runlim`), clingo 5.8.0, SWI-Prolog 10.0.2, Alpha build Qh (`domspec_heuristics_extended_prolog`, `-Xmx28g`); una run per configurazione.
- **Perché gc è peggio di nessuna euristica:** direttive inerti aggiungono variabili (×50 a n=100) e possono alterare VSIDS.
- **Alpha_dom vs alpha_qh su HRP:** stesse direttive, valutazione nativa vs via Prolog; dom 1,8 s senza backtrack, qh 15,3 s con 2.142 backtrack. Non diagnosticato nella tesi.
