"""
Command Line Interface (CLI) for NFA to DFA Converter.
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
import random
import sys

from automata import NFA, DFA, NFAtoDFAConverter, EPSILON, LectureSimulator
from automata.nfa import InvalidSymbolError
from automata.nlp_parser import parse_question_to_nfa
from automata.converter import StateNamingScheme
from automata.serializer import (
    load_automaton_from_json,
    save_automaton_to_json,
    nfa_to_dict,
    dfa_to_dict,
)
from automata.visualizer import (
    format_nfa_table,
    format_dfa_table,
    format_conversion_steps,
    format_state_mapping,
    to_graphviz_dot,
)


def interactive_nfa_builder() -> NFA:
    """Prompt user interactively to construct an NFA."""
    print("\n--- Interactive NFA Builder ---")
    states_str = input("Enter all states separated by space (e.g. q0 q1 q2): ").strip()
    states = set(states_str.split()) if states_str else {"q0"}

    alphabet_str = input("Enter alphabet symbols separated by space (e.g. a b): ").strip()
    alphabet = set(alphabet_str.split()) if alphabet_str else {"a", "b"}

    start_str = input("Enter start state(s) separated by space (e.g. q0): ").strip()
    start_states = set(start_str.split()) if start_str else {next(iter(states))}

    accept_str = input("Enter accept state(s) separated by space (e.g. q2): ").strip()
    accept_states = set(accept_str.split()) if accept_str else set()

    nfa = NFA(
        states=states,
        alphabet=alphabet,
        start_states=start_states,
        accept_states=accept_states,
        epsilon_symbol=EPSILON,
    )

    print("\nEnter transitions one by one in the format: <from_state> <symbol> <to_state>")
    print(f"For epsilon transitions, use '{EPSILON}', 'eps', or 'lambda'.")
    print("Press Enter on an empty line when finished.")

    while True:
        line = input("Transition > ").strip()
        if not line:
            break
        parts = line.split()
        if len(parts) != 3:
            print("Invalid format! Expected: <from_state> <symbol> <to_state>")
            continue
        u, sym, v = parts
        try:
            nfa.add_transition(u, sym, v)
            print(f"  Added: ({u}, '{sym}') -> {v}")
        except Exception as e:
            print(f"  Error adding transition: {e}")

    try:
        nfa.validate()
        print("\nNFA successfully validated!")
    except Exception as e:
        print(f"\nWarning: NFA validation encountered an issue: {e}")

    return nfa


def process_nfa(
    nfa: NFA,
    naming: StateNamingScheme = StateNamingScheme.INDEXED,
    include_trap: bool = True,
    show_trace: bool = True,
    minimize: bool = False,
    test_strings: list[str] | None = None,
    simulate_string: str | None = None,
    auto_advance: bool = False,
    random_tests_count: int = 0,
    export_dot: str | None = None,
    export_json: str | None = None,
):
    print("\n" + "=" * 60)
    print("                INPUT NFA")
    print("=" * 60)
    print(format_nfa_table(nfa))

    converter = NFAtoDFAConverter(
        naming_scheme=naming,
        include_trap_state=include_trap,
    )
    result = converter.convert(nfa)
    dfa = result.dfa

    if show_trace:
        print("\n" + "=" * 60)
        print("      SUBSET CONSTRUCTION STEP-BY-STEP TRACE")
        print("=" * 60)
        print(format_conversion_steps(result))

    print("\n" + "=" * 60)
    print("           DFA STATE TO NFA SUBSETS MAPPING")
    print("=" * 60)
    print(format_state_mapping(result))

    print("\n" + "=" * 60)
    print("               CONVERTED DFA")
    print("=" * 60)
    print(format_dfa_table(dfa, result.name_to_subset))

    target_dfa = dfa
    if minimize:
        min_dfa = dfa.minimize()
        print("\n" + "=" * 60)
        print("               MINIMIZED DFA")
        print("=" * 60)
        print(format_dfa_table(min_dfa, title="Minimized DFA Transition Table"))
        print(f"Original DFA States: {len(dfa.states)} | Minimized DFA States: {len(min_dfa.states)}")
        target_dfa = min_dfa

    tests_ok = True

    # Test specified strings
    if test_strings:
        print("\n" + "=" * 60)
        print("             STRING SIMULATION RESULTS")
        print("=" * 60)
        for s in test_strings:
            try:
                n_res = nfa.accepts(s)
                d_res = dfa.accepts(s)
            except InvalidSymbolError as exc:
                print(f" String: '{s}' => SKIPPED: {exc}")
                continue
            print(
                f" String: '{s}' => NFA: {'ACCEPT' if n_res else 'REJECT'} | "
                f"DFA: {'ACCEPT' if d_res else 'REJECT'}"
            )
            if n_res != d_res:
                print(f"   ERROR: NFA and DFA disagree on '{s}'!")
                tests_ok = False

    # Step-by-step lecture simulation
    if simulate_string is not None:
        sim = LectureSimulator(result)
        sim.run_interactive(simulate_string, pause_mode=not auto_advance, delay=0.4)

    # Randomized equivalence testing
    if random_tests_count > 0:
        print("\n" + "=" * 60)
        print(f"   MONTE-CARLO EQUIVALENCE CHECK ({random_tests_count} strings)")
        print("=" * 60)
        alph_list = sorted(nfa.alphabet)
        all_passed = bool(alph_list)
        if not alph_list:
            print("Alphabet is empty - no random strings to generate.")
        rnd = random.Random(42)
        for _ in range(random_tests_count):
            if not alph_list:
                break
            str_len = rnd.randint(0, 10)
            rand_str = "".join(rnd.choice(alph_list) for _ in range(str_len))
            n_res = nfa.accepts(rand_str)
            d_res = dfa.accepts(rand_str)
            if n_res != d_res:
                print(f"FAILED on '{rand_str}': NFA={n_res}, DFA={d_res}")
                all_passed = False
                break
        if all_passed:
            print(f"All {random_tests_count} random test strings matched identically between NFA and DFA!")

    # Export outputs
    if export_dot:
        dot_str = to_graphviz_dot(target_dfa, name="Converted_DFA")
        Path(export_dot).write_text(dot_str, encoding="utf-8")
        print(f"\nSaved Graphviz DOT to: {export_dot}")

    if export_json:
        save_automaton_to_json(target_dfa, export_json)
        print(f"Saved DFA JSON to: {export_json}")

    if tests_ok:
        print("\nConversion successfully completed.")
    else:
        print("\nConversion completed, but string simulation reported a mismatch.")


def main():
    parser = argparse.ArgumentParser(
        description="NFA to DFA Converter with Powerset Construction, Minimization, and Simulation."
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="Path to NFA JSON file OR a natural language question / regex / problem text.",
    )
    parser.add_argument(
        "--naming",
        choices=["indexed", "subset_set", "letters"],
        default="indexed",
        help="State naming scheme: indexed (D0, D1), subset_set ({q0, q1}), or letters (A, B). Default: indexed.",
    )
    parser.add_argument(
        "--no-trap",
        action="store_true",
        help="Exclude the empty-set trap / dead state from the DFA (produces partial DFA).",
    )
    parser.add_argument(
        "--no-trace",
        action="store_true",
        help="Hide the step-by-step subset construction trace table.",
    )
    parser.add_argument(
        "--minimize",
        action="store_true",
        help="Run Hopcroft's minimization on the converted DFA.",
    )
    parser.add_argument(
        "--simulate",
        help="Run interactive step-by-step lecture simulation on this string.",
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Auto-advance steps in lecture simulator without pressing Enter.",
    )
    parser.add_argument(
        "--test",
        nargs="+",
        help="Simulate and test one or more input strings on both NFA and DFA.",
    )
    parser.add_argument(
        "--random-tests",
        type=int,
        default=50,
        help="Number of random strings to generate for equivalence checking (default: 50).",
    )
    parser.add_argument(
        "--export-dot",
        help="File path to save Graphviz DOT visualization.",
    )
    parser.add_argument(
        "--export-json",
        help="File path to save DFA JSON.",
    )

    args = parser.parse_args()

    scheme_map = {
        "indexed": StateNamingScheme.INDEXED,
        "subset_set": StateNamingScheme.SUBSET_SET,
        "letters": StateNamingScheme.LETTERS,
    }
    naming_scheme = scheme_map[args.naming]

    test_strings = args.test

    if args.query:
        query_path = Path(args.query)
        if query_path.exists() and query_path.suffix.lower() == ".json":
            automaton = load_automaton_from_json(query_path)
            if not isinstance(automaton, NFA):
                print(f"Error: File '{args.query}' does not contain an NFA.")
                sys.exit(1)
            nfa = automaton
        else:
            # Parse natural language question or regex or textbook specification
            print(f"\n[Question Received]: \"{args.query}\"")
            try:
                parsed = parse_question_to_nfa(args.query)
                print(f"[Problem Recognized]: {parsed.explanation}")
                nfa = parsed.nfa
                if not test_strings and parsed.test_strings:
                    test_strings = parsed.test_strings
            except Exception as e:
                print(f"Error parsing question: {e}")
                sys.exit(1)
    else:
        print("Select Mode:")
        print("  [1] Type / Paste a question or regex (e.g., 'ends with abb' or '(0|1)*01')")
        print("  [2] Step-by-step interactive NFA builder")
        choice = input("Enter choice (1/2) [default: 1]: ").strip()
        if choice == "2":
            nfa = interactive_nfa_builder()
        else:
            q_text = input("\nType or paste your question > ").strip()
            if not q_text:
                q_text = "ends with abb over {a, b}"
            parsed = parse_question_to_nfa(q_text)
            print(f"\n[Problem Recognized]: {parsed.explanation}")
            nfa = parsed.nfa
            if not test_strings and parsed.test_strings:
                test_strings = parsed.test_strings

    process_nfa(
        nfa=nfa,
        naming=naming_scheme,
        include_trap=not args.no_trap,
        show_trace=not args.no_trace,
        minimize=args.minimize,
        test_strings=test_strings,
        simulate_string=args.simulate,
        auto_advance=args.auto,
        random_tests_count=args.random_tests,
        export_dot=args.export_dot,
        export_json=args.export_json,
    )


if __name__ == "__main__":
    main()
