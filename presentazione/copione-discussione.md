# Copione della discussione (5 minuti)

Undici slide principali (~640 parole parlate, ~4m45s a 135 parole/min) più due slide di riserva per le domande. Struttura: contesto (1–2), problema (3), soluzione e semantica (4–5), setup e risultati comparativi (6–9), conclusioni (10–11).

---

## 1. Title Slide (~20 s)

**Da proiettare.** Titolo ufficiale, *Pierpaolo Spadafora*, matricola 263722, *Master's Degree in Artificial Intelligence and Computer Science*, relatori con titoli e atenei.

**Da dire.**
In Answer Set Programming, we state what makes a solution valid, and domain-specific heuristics tell the solver which choice to try next. In `clingo`, however, heuristic directives are grounded before search begins, which breaks down when a heuristic depends on the current partial assignment. I built a propagator that evaluates declarative heuristics lazily during search inside `clingo`.

---

## 2. One heuristic rule, two ways to use it (~25 s)

**Da proiettare.** Regola statica di esempio e confronto: 4 direttive ground a sinistra vs 0 direttive ground a destra.

**Da dire.**
Consider this simple rule: each item can be chosen, and larger numbers get higher priority. Standard `clingo` grounds it into four directives before search starts. Our lazy propagator keeps a single template and tracks which candidates are free on the trail. When `clingo` asks for a decision, it returns the highest-ranked free literal, without grounding heuristic rules. The base problem still goes through grounding.

---

## 3. Why dynamic heuristics blow up: BSP (~35 s)

**Da proiettare.** La regola dinamica BSP con `#sum` e l'esplosione dei bound per `b(1)` a `A = 5` (evidenziata la riga `[26,true]`).

**Da dire.**
The real bottleneck appears when a heuristic depends on a dynamic aggregate over guessed atoms, as in the Balanced Sum Problem. Here we want to place `1` in the lighter set `B`, because `C` already sums to five. To simulate that dynamic sum in ground `clingo`, we must unroll every reachable bound from zero to ten as a separate directive. At `A = 5`, bounds zero through five hold and give weight twenty-six for `b(1)`, beating twenty-one for `c(1)`. Across all targets, that grows cubically: over one million ground directives at `n = 100`, versus just two lazy templates.

---

## 4. Lazy heuristic propagator in clingo (~30 s)

**Da proiettare.** Diagramma dei callback `init`, `propagate`, `decide`, `undo` e schede dei due backend (C++ e SWI-Prolog).

**Da dire.**
We integrate this into `clingo` via its public `Heuristic` interface. `init` registers candidate literals and watches. During search, `propagate` and `undo` update the heuristic state on watched literals and backtracking, while `decide` returns the preferred literal. We implemented two backends: a compiled C++ backend with incremental aggregates—fast, around ten-to-the-minus-four milliseconds per decision—and an embedded SWI-Prolog backend that queries the live trail via foreign predicates, trading speed for a richer relational language.

---

## 5. Partial-assignment semantics matter (~25 s)

**Da proiettare.** Tabella delle tre differenze semantiche (`not a`, `#sum`, `#max` vuoto) ed esempio con `c(2)` vero e `c(3)` libero.

**Da dire.**
Keeping the representation compact is not enough; how conditions read a partial assignment also matters. Under `clingo`-like semantics, default negation waits until an atom is established false, a sum waits until all elements are fixed, and an empty max is minus infinity. Under Alpha-like semantics, `not a` holds when `a` is not true, aggregates sum currently true atoms, and an empty max is zero—so guidance fires immediately from the first decision.

---

## 6. Experimental design: 4 variants, 3 families (~20 s)

**Da proiettare.** Matrice `gc`, `ga`, `lc`, `la`, baseline `gc_noheur`, riferimento esterno Alpha e le tre famiglie BSP, PUP, HRP.

**Da dire.**
Crossing representation and semantics gives four `clingo` variants—`gc`, `ga`, `lc`, `la`—compared against an unguided baseline and the lazy-grounding solver Alpha as an external reference, with a 600-second and 30-gigabyte budget. We test three benchmarks: Balanced Sum (`BSP`), Partner Units (`PUP`), and House Reconfiguration (`HRP`), which has nested negations without dynamic aggregates.

---

## 7. BSP: 120 choices, 0 conflicts, 0.04 s solving (~30 s)

**Da proiettare.** Grafico `native_solving.png`, tabella a `n = 120` e nota sulla versione compatta `la_co`.

**Da dire.**
On `BSP` at `n = 120`, the unguided baseline and lazy `clingo`-like `lc` both make over seventy-eight thousand choices in about forty-five seconds of search, because `lc` finds zero applicable candidates. Ground Alpha simulation `ga` times out already at `n = 70` due to `clasp`'s 16-bit weight saturation. Lazy Alpha-like `la` solves `n = 120` in 120 choices, zero conflicts, and 0.04 seconds of search—though base grounding still takes 154 seconds. When we also make the base constraints compact, grounding drops 680 times, down to six milliseconds.

---

## 8. PUP: nearly half the memory and time (~30 s)

**Da proiettare.** Grafici affiancati `pup_mem.png` e `pup_time.png` (confronto `gc_noheur`, `ga`, `la`, `alpha_qh`).

**Da dire.**
On `PUP`, guidance becomes essential for reach: the unguided baseline stalls at `N = 80`, whereas `ga`, `la`, and Alpha all solve the full suite up to `N = 200`. Here grounding dominates runtime, and lazy evaluation pays off directly: `la` cuts peak memory nearly in half, from 24.4 to 12.7 gigabytes—matching Alpha's 12.8—and halves total time from 445 to 227 seconds, though Alpha remains faster at 51 seconds.

---

## 9. HRP and cross-system comparison (~30 s)

**Da proiettare.** Grafico `hrp_time.png` e tabella comparativa C++ vs Prolog vs Alpha sulle tre famiglie.

**Da dire.**
Finally, on `HRP`, semantics decides everything: at `N = 14`, wrong `clingo`-like semantics explodes to 66,717 choices versus 86 for `la`. Because `HRP`'s base program is small, lazy C++ `clingo` solves `house-20` in 0.51 seconds, outperforming both Alpha's native mode at 1.79 seconds and its query mode at 15.3 seconds. Meanwhile, SWI-Prolog takes 8.1 seconds there, spending 94.5% of its time inside the propagator due to relational joins.

---

## 10. Takeaways: where lazy heuristics pay off (~25 s)

**Da proiettare.** Tre punti chiave conclusivi e barra del contributo principale.

**Da dire.**
To conclude, this thesis shows that declarative dynamic heuristics can be evaluated lazily inside `clingo`'s ground-and-solve pipeline. Lazy evaluation eliminates combinatorial ground heuristic blow-up and halves time and memory on `PUP`, provided the partial-assignment semantics matches the encoding. Compared to Alpha, we match peak memory on `PUP` and beat Alpha when base grounding is small, while full lazy grounding retains an edge when base constraints dominate.

---

## 11. Thank you (~5 s)

**Da proiettare.** Ringraziamento e contatti/matricola.

**Da dire.**
Thank you for your attention. I would be happy to take your questions.

---

## A1. Backup: Why does the ground BSP ranking deteriorate?

- `clasp` memorizza i pesi di `#heuristic` in un intero con segno a 16 bit (`int16`, massimo **32,767**).
- Su BSP i pesi appiattiti crescono come $\Theta(n^3)$ e saturano a 32,767: somme parziali diverse collassano sullo stesso peso, `ga` perde il comportamento greedy da $n=60$ ($1.67\text{M}$ scelte) e va in timeout da $n=70$. Su PUP saturano anche i pesi delle zone ($>100{,}000$).
- Il propagatore lazy C++ ordina internamente i candidati e restituisce direttamente il letterale scelto tramite `decide`, evitando il limite a 16 bit.
- Su BSP compatto (`_co`) a $n=200$: baseline `604` regole, `la_co` `606`, `ga_co` `8,101,503` (risolvibile comunque perché la propagazione risolve la ricerca).

## A2. Backup: Per-decision overhead: C++ vs. SWI-Prolog

- Tabella `tab:per-decision`: costo C++ $\sim 10^{-4}$ ms/decide su tutte le famiglie; Prolog varia da $0.07$–$0.45$ ms (BSP) a $13.09$ ms (PUP $N=200$) fino a $71.93$ ms (HRP $N=20$, $1{,}248$ candidati/chiamata, $94.5\%$ del tempo nel propagatore).
- Con i predicati foreign (`true_atom/1`, `false_atom/1`), il tempo di sincronizzazione su PUP `double-200` scende da **17.5 s a 0.63 s** ($27\times$), eliminando il mirroring testuale del trail. Su HRP resta il costo di copia vettoriale nell'enumerazione non-ground.

---

### Note rapide per le domande

- **Protocollo sperimentale (§4, §5.1):** Cluster HPC (`kr-node`), 4 core, limiti **600 s** e **30 GB** (`runlim`), `clingo` 5.8.0, SWI-Prolog 10.0.2; 1 esecuzione per configurazione e istanza (nessun intervallo di confidenza sulla varianza tra run).
- **BSP compatto (`_co`, tab. 5.12):** A $n=200$, `gc_noheur_co` ha 604 regole (4 ms, 60 scelte), `la_co` 606 regole (30 ms), `ga_co` 8,101,503 regole (30 s, 1.18 GB). Dimostra che l'esplosione delle euristiche è indipendente dalla complessità del programma base.
- **HRP `ga` approssimazione (§3.1.1, §5.4):** Su HRP `ga` rimuove guardie di capacità (`not fullCabinet(C)`), quindi è un'approssimazione statica e non un equivalente semantico esatto di `la`; per questo il confronto con `alpha_dom` e `alpha_qh` è decisivo.
- **Impatto della semantica (§5.8):** `lc` è *inerte* su BSP/PUP (0 candidati applicabili) e *fuorviante* su HRP (le regole a priorità bassa senza `not` scattano mentre quelle alte restano bloccate: 66,717 scelte contro 86 a `house-14`).
