import itertools
from collections.abc import Iterator, Sequence

import pytest

from automata import (
    EPS,
    EXAMPLES,
    ParseError,
    build,
    dfa_names,
    fmt,
    parse,
    subset_construction,
)


def generate_strings(sigma: Sequence[str], max_length: int) -> Iterator[str]:
    yield ""
    for length in range(1, max_length + 1):
        for chars in itertools.product(sigma, repeat=length):
            yield "".join(chars)


def test_closure() -> None:
    nfa = build(EXAMPLES["Semua a lalu semua b"])
    assert nfa.closure({"q0"}) == frozenset({"q0", "q1"})


def test_berakhiran_ab_tabel() -> None:
    nfa = build(EXAMPLES['Teks berakhiran "ab"'])
    dfa, _ = subset_construction(nfa)

    state_q0 = frozenset({"q0"})
    state_q01 = frozenset({"q0", "q1"})
    state_q02 = frozenset({"q0", "q2"})

    assert dfa.order == [state_q0, state_q01, state_q02]
    assert dfa.delta[(state_q0, "a")] == state_q01
    assert dfa.delta[(state_q0, "b")] == state_q0
    assert dfa.delta[(state_q01, "a")] == state_q01
    assert dfa.delta[(state_q01, "b")] == state_q02
    assert dfa.delta[(state_q02, "a")] == state_q01
    assert dfa.delta[(state_q02, "b")] == state_q0
    assert dfa.F == {state_q02}


def test_dead_state() -> None:
    nfa = build(EXAMPLES['Teks persis "ab"'])
    dfa, _ = subset_construction(nfa)
    dead_state = frozenset()

    assert dead_state in dfa.Q
    for symbol in dfa.sigma:
        assert dfa.delta[(dead_state, symbol)] == dead_state
    assert dfa_names(dfa)[dead_state] == "∅"
    assert fmt(dead_state) == "∅"


@pytest.mark.parametrize("example_name", list(EXAMPLES))
def test_ekuivalensi(example_name: str) -> None:
    nfa = build(EXAMPLES[example_name])
    dfa, _ = subset_construction(nfa)

    for word in generate_strings(nfa.sigma, 8):
        assert nfa.accepts(word) == dfa.accepts(word), repr(word)


def test_bahasa_contoh() -> None:
    nfa_contains = build(EXAMPLES['Teks mengandung "101"'])
    assert nfa_contains.accepts("0101")
    assert nfa_contains.accepts("101")
    assert not nfa_contains.accepts("1100")

    nfa_exact = build(EXAMPLES['Teks persis "ab"'])
    assert nfa_exact.accepts("ab")
    assert not nfa_exact.accepts("aab")
    assert not nfa_exact.accepts("")


def test_parser_error() -> None:
    invalid_transitions = "q0,c -> q0\nq0,a -> q5\nngawur"
    with pytest.raises(ParseError) as exc_info:
        parse("a, b", "q0, q1", "q9", "q7", invalid_transitions)

    error_output = "\n".join(exc_info.value.errors)
    expected_fragments = ("q₀ = 'q9'", "F ⊄ Q", "baris 1", "baris 2", "baris 3")
    for fragment in expected_fragments:
        assert fragment in error_output


def test_alias_epsilon() -> None:
    nfa = parse("a", "q0, q1", "q0", "q1", "q0,eps -> q1")
    assert ("q0", EPS) in nfa.delta
    assert nfa.accepts("")