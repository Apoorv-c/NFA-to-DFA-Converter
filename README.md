# Formal NFA to DFA Converter & Automata Engine

A production-grade, mathematically rigorous implementation of the **Subset Construction (Powerset Construction)** algorithm to convert any **Nondeterministic Finite Automaton (NFA)** with $\epsilon$-transitions into an equivalent **Deterministic Finite Automaton (DFA)**.

Includes DFA minimization (Hopcroft's / Moore partition refinement), side-by-side string simulation, Monte-Carlo equivalence testing, ASCII transition tables, Graphviz DOT visualizer, and JSON serialization.

---

## Table of Contents

- [Core Features](#core-features)
- [Theoretical Foundation & Edge Cases Handled](#theoretical-foundation--edge-cases-handled)
- [Directory Layout](#directory-layout)
- [Quick Start](#quick-start)
  - [1. CLI Usage](#1-cli-usage)
  - [2. Interactive NFA Builder](#2-interactive-nfa-builder)
  - [3. Programmatic Python API](#3-programmatic-python-api)
- [Mathematical Formulation of Subset Construction](#mathematical-formulation-of-subset-construction)
- [Minimization & Equivalence](#minimization--equivalence)
- [Unit Tests](#unit-tests)

---

## Core Features

- **Natural Language Question Solver**:
  - Type or paste natural language questions, regexes, or textbook problems (e.g. `"ends with abb over {a, b}"`, `"regex (0|1)*01"`, or `"delta(q0, a) = {q0, q1}..."`).
  - Automatically identifies the language, builds the NFA, performs Subset Construction, and produces a complete textbook solution.
- **Lecture Simulator (Terminal + Web GUI)**:
  - **Terminal Mode**: Interactive tape head pointer `[a]`, step-by-step NFA vs DFA active state tracker with keyboard `[Enter]` stepping for live lecture demos.
  - **Web GUI Simulator**: Standalone, interactive HTML/JS simulator (`lecture_simulator.html`) runnable in any browser on a projector screen with auto-play, tape animation, state glowing pills, and presets.
- **Complete Epsilon ($\epsilon$) Support**: Handles standard `ε`, `eps`, `epsilon`, `lambda`, `λ`, or `""`.
- **Epsilon Cycles & Transitive Closures**: Fully cyclic $\epsilon$-paths ($q_0 \leftrightarrow q_1$) are resolved safely via BFS without infinite loops.
- **Generalized Start States**: Supports NFAs with a single initial state or multiple initial states $Q_0 \subseteq Q$.
- **Explicit Trap / Dead State $\emptyset$**: Complies with the formal definition of a complete DFA ($\delta_D : Q_D \times \Sigma \to Q_D$). Optionally supports partial DFAs with `--no-trap`.
- **DFA Minimization**: Minimizes the resulting DFA using partition refinement (Moore / Hopcroft), collapsing equivalent states.
- **Multiple State Naming Schemes**:
  - `indexed`: `D0`, `D1`, `D2`, ...
  - `subset_set`: `{q0, q1}`, `{q1, q2}`, `∅`
  - `letters`: `A`, `B`, `C`, ...
- **Detailed Step-by-Step Trace**: Prints every step of $\text{MOVE}(U, a)$ and $\epsilon\text{-CLOSE}$ during conversion.
- **Side-by-Side Simulation**: Run any input string through both NFA and DFA simultaneously to verify identical outcomes.
- **Monte-Carlo Verification**: Generates randomized test strings and verifies that $L(NFA) = L(DFA) = L(MinDFA)$.
- **Export Options**: Export automata to JSON or Graphviz DOT for visual rendering.

---

## Theoretical Foundation & Edge Cases Handled

| Edge Case | Description | How It Is Resolved |
| :--- | :--- | :--- |
| **$\epsilon$-Loops & Cycles** | States transitioning to each other via $\epsilon$ ($q_1 \xrightarrow{\epsilon} q_2 \xrightarrow{\epsilon} q_1$) | `epsilon_closure` uses a queue with `visited` set to compute the exact fixed point in $O(\|Q\| + \|E\|)$. |
| **Start State Accepts $\epsilon$** | Initial state reaches an accepting state solely via $\epsilon$-transitions | Initial DFA state is $\epsilon\text{-CLOSE}(Q_0)$. If $\epsilon\text{-CLOSE}(Q_0) \cap F_N \neq \emptyset$, DFA start state is marked accepting. |
| **Multiple Start States** | Generalized NFAs with multiple initial states $Q_0 = \{q_0, q_1\}$ | Conversion initializes with $S_0 = \epsilon\text{-CLOSE}(Q_0)$. |
| **Empty Set / Dead States** | A subset of NFA states has no transition on input symbol $a$ | Transitions to the formal dead state $\emptyset$. $\emptyset$ loops back to $\emptyset$ on all symbols in $\Sigma$. |
| **Empty Language ($L = \emptyset$)** | NFA has no accept states or all accept states are unreachable | Resulting DFA has 0 accept states, rejecting all strings $\forall w \in \Sigma^*$. |
| **Universal Language ($L = \Sigma^*$)** | NFA accepts all strings | Resulting DFA contains only accepting states or reaches an accepting sink. |
| **Already Deterministic** | Input NFA is already a DFA | Resulting DFA produces an isomorphic state transition graph. |
| **Unreachable States** | NFA contains disconnected or dead components | Subset construction naturally traverses only reachable subsets from $S_0$. |

---

## Directory Layout

```text
Automata_Project/
├── automata/
│   ├── __init__.py         # Package exports
│   ├── nfa.py              # Formal NFA definition, validation, epsilon closure, simulation
│   ├── dfa.py              # Formal DFA definition, validation, minimization, equivalence
│   ├── converter.py        # Subset construction algorithm, step tracking, naming schemes
│   ├── visualizer.py       # ASCII tables, trace formatting, Graphviz DOT generator
│   └── serializer.py       # JSON / dict import and export
├── examples/                     # 13 ready-to-run NFA examples (JSON + demo_strings)
│   ├── ends_with_abb.json             # Classic (a|b)*abb NFA
│   ├── epsilon_transitions.json       # a*b*c* with epsilon transitions
│   ├── epsilon_union.json             # a*b* | b*a* glued with epsilon transitions
│   ├── multiple_starts.json           # Generalized NFA with multiple start states
│   ├── divisible_by_3.json            # Binary values divisible by 3
│   ├── even_zeros_odd_ones.json       # Even 0s and odd 1s (4 state parity)
│   ├── odd_ones.json                  # Odd number of 1s
│   ├── contains_101.json              # Contains 101
│   ├── contains_010_or_101.json       # Contains 010 or 101 (two branches)
│   ├── ends_with_00_or_11.json        # Ends with 00 or 11
│   ├── starts_with_ab.json            # Starts with ab over {a, b, c}
│   ├── third_from_end_is_b.json       # Third symbol from the end is b
│   ├── even_length.json               # Even length strings
│   ├── keywords.json                  # Keyword trie for 'if' / 'then'
│   ├── show_examples.py               # Runs every example end to end
│   └── example_usage.py               # Python programmatic demonstration script
├── tests/
│   └── test_converter.py   # Comprehensive unit test suite (17 exhaustive test suites)
├── main.py                 # CLI interface with interactive wizard & conversion options
└── README.md               # Complete documentation
```

---

## Quick Start

### 1. CLI Usage

#### Run the Interactive Lecture Simulator in Terminal:
```bash
# Step through character-by-character (press Enter in lecture):
python main.py examples/ends_with_abb.json --simulate aabb

# Or open the visual Web GUI in your browser:
start lecture_simulator.html
```

#### Run every example at once (convert + minimize + verify):
```bash
python examples/show_examples.py           # all examples
python examples/show_examples.py odd_ones  # only matching files
```

#### Convert an existing NFA JSON file:
```bash
python main.py examples/ends_with_abb.json --minimize --test abb aabb babb ab "" --export-dot dfa.dot --export-json dfa.json
```

#### Convert with explicit subset set naming:
```bash
python main.py examples/epsilon_transitions.json --naming subset_set --test "" a b c abc ac ba
```

#### CLI Flags:
- `--naming {indexed, subset_set, letters}`: Choose DFA state naming format.
- `--minimize`: Automatically minimize the converted DFA.
- `--no-trap`: Generate a partial DFA omitting the empty trap state $\emptyset$.
- `--no-trace`: Suppress the step-by-step subset construction trace table.
- `--test <strings...>`: Test specific strings on both NFA and DFA side-by-side.
- `--random-tests <N>`: Run $N$ random strings through both automata to verify equivalence (default: 50).
- `--export-dot <file.dot>`: Save Graphviz DOT representation.
- `--export-json <file.json>`: Save the resulting DFA to JSON.

---

### 2. Interactive NFA Builder

Run without arguments to enter an interactive step-by-step wizard:
```bash
python main.py
```
```text
--- Interactive NFA Builder ---
Enter all states separated by space (e.g. q0 q1 q2): q0 q1 q2
Enter alphabet symbols separated by space (e.g. a b): 0 1
Enter start state(s) separated by space (e.g. q0): q0
Enter accept state(s) separated by space (e.g. q2): q2

Enter transitions one by one in the format: <from_state> <symbol> <to_state>
For epsilon transitions, use 'ε', 'eps', or 'lambda'.
Press Enter on an empty line when finished.
Transition > q0 0 q0
Transition > q0 0 q1
Transition > q0 1 q0
Transition > q1 1 q2
Transition > 
```

---

### 3. Programmatic Python API

```python
from automata import NFA, NFAtoDFAConverter, EPSILON
from automata.visualizer import format_nfa_table, format_dfa_table

# 1. Define NFA
nfa = NFA(
    states={"q0", "q1", "q2"},
    alphabet={"a", "b"},
    start_states={"q0"},
    accept_states={"q2"},
)
nfa.add_transition("q0", "a", "q0")
nfa.add_transition("q0", EPSILON, "q1")
nfa.add_transition("q1", "b", "q2")

# 2. Convert to DFA
converter = NFAtoDFAConverter(include_trap_state=True)
result = converter.convert(nfa)
dfa = result.dfa

# 3. Print transition tables
print(format_nfa_table(nfa))
print(format_dfa_table(dfa, result.name_to_subset))

# 4. Minimize DFA
min_dfa = dfa.minimize()

# 5. Simulate Strings
print("Accepts 'ab'?:", dfa.accepts("ab"))  # True
print("Accepts 'aab'?:", dfa.accepts("aab")) # True
print("Accepts 'ba'?:", dfa.accepts("ba"))  # False
```

---

## Mathematical Formulation of Subset Construction

Given an NFA $N = (Q_N, \Sigma, \delta_N, Q_{0,N}, F_N)$ with $\epsilon$-transitions:

1. **Epsilon Closure**:
   $$\epsilon\text{-CLOSE}(S) = \{ q \in Q_N \mid \exists p \in S, p \xrightarrow{\epsilon^*} q \}$$

2. **DFA Start State**:
   $$S_0 = \epsilon\text{-CLOSE}(Q_{0,N})$$

3. **DFA Transitions**:
   For any subset $U \subseteq Q_N$ and symbol $a \in \Sigma$:
   $$\delta_D(U, a) = \epsilon\text{-CLOSE}\left( \bigcup_{u \in U} \delta_N(u, a) \right)$$

4. **DFA Accepting States**:
   $$F_D = \{ U \subseteq Q_N \mid U \cap F_N \neq \emptyset \}$$

---

## Minimization & Equivalence

- **Hopcroft / Moore Partition Refinement**:
  1. Partitions states into $P_0 = \{ F_D, Q_D \setminus F_D \}$.
  2. Iteratively splits each partition $P_i$ based on whether transitions on $a \in \Sigma$ lead into different existing partitions.
  3. Reaches a fixed point when no partition can be split further.
  4. Collapses equivalent states into canonical quotient states $M_0, M_1, \dots$
- **Language Equivalence**:
  Tested by computing the product automaton and exploring reachable states via BFS to assert that symmetric difference $(L(M_1) \triangle L(M_2)) = \emptyset$.

---

## Unit Tests

Run the full automated test suite covering all theoretical edge cases:

```bash
python -m unittest discover tests
```

Output:
```text
.................
----------------------------------------------------------------------
Ran 17 tests in 0.007s

OK
```
