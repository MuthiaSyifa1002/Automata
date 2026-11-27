import re
from collections import deque
from typing import Any, Iterable, Sequence

EPS = "ε"
EPS_ALIASES = {"ε", "eps", "epsilon"}

EXAMPLES = {
    'Teks berakhiran "ab"': (
        "a, b",
        "q0, q1, q2",
        "q0",
        "q2",
        "q0,a -> q0,q1\nq0,b -> q0\nq1,b -> q2",
    ),
    'Teks persis "ab"': (
        "a, b",
        "q0, q1, q2",
        "q0",
        "q2",
        "q0,a -> q1\nq1,b -> q2",
    ),
    'Teks mengandung "101"': (
        "0, 1",
        "q0, q1, q2, q3",
        "q0",
        "q3",
        "q0,0 -> q0\nq0,1 -> q0,q1\nq1,0 -> q2\nq2,1 -> q3\nq3,0 -> q3\nq3,1 -> q3",
    ),
    "Semua a lalu semua b": (
        "a, b",
        "q0, q1",
        "q0",
        "q1",
        "q0,a -> q0\nq0,ε -> q1\nq1,b -> q1",
    ),
}

DEFAULT_W = {
    'Teks berakhiran "ab"': "aab",
    'Teks persis "ab"': "ab",
    'Teks mengandung "101"': "1010",
    "Semua a lalu semua b": "aabb",
}


def nk(text: str) -> list[int | str]:
    tokens = re.split(r"(\d+)", text)
    return [int(token) if token.isdigit() else token for token in tokens]


def fmt(states: Iterable[str]) -> str:
    if not states:
        return "∅"
    sorted_states = sorted(states, key=nk)
    return "{" + ",".join(sorted_states) + "}"


def table(header: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    str_rows = [[str(cell) for cell in row] for row in rows]
    col_widths = [
        max([len(col_name)] + [len(row[idx]) for row in str_rows])
        for idx, col_name in enumerate(header)
    ]

    def format_row(row_items: Sequence[str]) -> str:
        padded = [cell.ljust(col_widths[idx]) for idx, cell in enumerate(row_items)]
        return " │ ".join(padded).rstrip()

    separator = "─┼─".join("─" * width for width in col_widths)
    output_lines = [format_row(header), separator]
    output_lines.extend(format_row(row) for row in str_rows)
    return "\n".join(output_lines)


class NFA:
    def __init__(
        self,
        states: Iterable[str],
        sigma: Iterable[str],
        delta: dict[tuple[str, str], set[str]],
        initial_state: str,
        final_states: Iterable[str],
    ) -> None:
        self.Q = set(states)
        self.sigma = list(sigma)
        self.delta = delta
        self.q0 = initial_state
        self.F = set(final_states)

    def move(self, states: Iterable[str], symbol: str) -> set[str]:
        reachable: set[str] = set()
        for state in states:
            reachable |= self.delta.get((state, symbol), set())
        return reachable

    def closure(self, states: Iterable[str]) -> frozenset[str]:
        visited = set(states)
        stack = list(states)
        while stack:
            current = stack.pop()
            for target in self.delta.get((current, EPS), ()):
                if target not in visited:
                    visited.add(target)
                    stack.append(target)
        return frozenset(visited)

    def has_eps(self) -> bool:
        return any(symbol == EPS for _, symbol in self.delta)

    def trace(self, word: str) -> list[tuple[frozenset[str], str, str | None]]:
        current = self.closure({self.q0})
        steps: list[tuple[frozenset[str], str, str | None]] = [(current, word, None)]
        for idx, symbol in enumerate(word):
            current = self.closure(self.move(current, symbol))
            steps.append((current, word[idx + 1 :], symbol))
        return steps

    def accepts(self, word: str) -> bool:
        final_active_states = self.trace(word)[-1][0]
        return bool(final_active_states & self.F)


class DFA:
    def __init__(
        self,
        order: list[frozenset[str]],
        sigma: Iterable[str],
        delta: dict[tuple[frozenset[str], str], frozenset[str]],
        initial_state: frozenset[str],
        final_states: Iterable[frozenset[str]],
    ) -> None:
        self.order = order
        self.Q = set(order)
        self.sigma = list(sigma)
        self.delta = delta
        self.q0 = initial_state
        self.F = set(final_states)

    def trace(self, word: str) -> list[tuple[frozenset[str] | None, str]]:
        current: frozenset[str] | None = self.q0
        configurations: list[tuple[frozenset[str] | None, str]] = [(self.q0, word)]
        for idx, symbol in enumerate(word):
            if current is not None:
                current = self.delta.get((current, symbol))
            else:
                current = None
            configurations.append((current, word[idx + 1 :]))
        return configurations

    def accepts(self, word: str) -> bool:
        last_state = self.trace(word)[-1][0]
        return last_state is not None and last_state in self.F


def subset_construction(nfa: NFA) -> tuple[DFA, list[tuple[Any, ...]]]:
    start_set = nfa.closure({nfa.q0})
    order = [start_set]
    dfa_delta: dict[tuple[frozenset[str], str], frozenset[str]] = {}
    logs: list[tuple[Any, ...]] = []
    queue = deque([start_set])
    iteration = 0

    while queue:
        current_set = queue.popleft()
        iteration += 1
        for symbol in nfa.sigma:
            move_parts = [
                nfa.delta.get((state, symbol), set())
                for state in sorted(current_set, key=nk)
            ]
            moved_states = set().union(*move_parts) if move_parts else set()
            target_set = nfa.closure(moved_states)
            is_new = target_set not in order
            if is_new:
                order.append(target_set)
                queue.append(target_set)
            dfa_delta[(current_set, symbol)] = target_set
            logs.append(
                (
                    iteration,
                    current_set,
                    symbol,
                    move_parts,
                    frozenset(moved_states),
                    target_set,
                    is_new,
                )
            )

    final_sets = [state_set for state_set in order if state_set & nfa.F]
    dfa = DFA(order, nfa.sigma, dfa_delta, start_set, final_sets)
    return dfa, logs


def dfa_names(dfa: DFA) -> dict[frozenset[str], str]:
    names: dict[frozenset[str], str] = {}
    for idx, state_set in enumerate(dfa.order):
        if not state_set:
            names[state_set] = "∅"
        elif idx < 26:
            names[state_set] = chr(65 + idx)
        else:
            names[state_set] = f"S{idx}"
    return names


class ParseError(Exception):
    def __init__(self, errors: list[str]) -> None:
        super().__init__("\n".join(errors))
        self.errors = errors


def _split_tokens(raw_text: str) -> list[str]:
    return [token for token in re.split(r"[,\s]+", raw_text.strip()) if token]


def parse(
    sigma_raw: str,
    states_raw: str,
    q0_raw: str,
    finals_raw: str,
    delta_raw: str,
) -> NFA:
    errors: list[str] = []
    sigma = _split_tokens(sigma_raw)
    states = _split_tokens(states_raw)
    finals = _split_tokens(finals_raw)
    initial_state = q0_raw.strip()

    for symbol in sigma:
        if len(symbol) != 1 or symbol == EPS:
            errors.append(f"Σ: simbol '{symbol}' harus satu karakter dan bukan ε")

    if not sigma:
        errors.append("Σ kosong")
    if not states:
        errors.append("Q kosong")

    state_set = set(states)
    if initial_state not in state_set:
        errors.append(f"q₀ = '{initial_state}' tidak ada di Q")

    for final_state in finals:
        if final_state not in state_set:
            errors.append(f"F ⊄ Q: '{final_state}' tidak ada di Q")

    delta: dict[tuple[str, str], set[str]] = {}
    for line_num, raw_line in enumerate(delta_raw.splitlines(), 1):
        clean_line = raw_line.split("#")[0].strip()
        if not clean_line:
            continue

        match = re.fullmatch(r"(\S+?)\s*,\s*(\S+)\s*->\s*(.*)", clean_line)
        if not match:
            errors.append(f"δ baris {line_num}: format harus 'q,a -> p1,p2'")
            continue

        source_state, raw_symbol, targets_raw = match.groups()
        symbol = EPS if raw_symbol in EPS_ALIASES else raw_symbol
        targets = [target for target in _split_tokens(targets_raw) if target != "∅"]

        if source_state not in state_set:
            errors.append(f"δ baris {line_num}: state '{source_state}' tidak ada di Q")
        if symbol != EPS and symbol not in sigma:
            errors.append(f"δ baris {line_num}: simbol '{symbol}' tidak ada di Σ = {fmt(sigma)}")
        for target in targets:
            if target not in state_set:
                errors.append(f"δ baris {line_num}: state tujuan '{target}' tidak ada di Q")

        delta.setdefault((source_state, symbol), set()).update(targets)

    if errors:
        raise ParseError(errors)

    return NFA(state_set, sigma, delta, initial_state, finals)


def build(example: tuple[str, str, str, str, str]) -> NFA:
    return parse(*example)


def _format_state_marker(state: Any, start: Any, finals: set[Any], label: str) -> str:
    start_prefix = "→" if state == start else " "
    final_prefix = "*" if state in finals else " "
    return f"{start_prefix}{final_prefix} {label}"


def delta_table(nfa: NFA) -> str:
    symbols = list(nfa.sigma)
    if nfa.has_eps():
        symbols.append(EPS)

    rows = []
    for state in sorted(nfa.Q, key=nk):
        marked_state = _format_state_marker(state, nfa.q0, nfa.F, state)
        transitions = [fmt(nfa.delta.get((state, sym), set())) for sym in symbols]
        rows.append([marked_state] + transitions)

    return table(["δ"] + symbols, rows)


def definition_text(nfa: NFA) -> str:
    return (
        f"M = (Q, Σ, δ, q₀, F)\n"
        f"Q  = {fmt(nfa.Q)}\n"
        f"Σ  = {fmt(nfa.sigma)}\n"
        f"q₀ = {nfa.q0}\n"
        f"F  = {fmt(nfa.F)}\n\n"
        f"{delta_table(nfa)}"
    )


def log_table(log: Sequence[tuple[Any, ...]], names: dict[frozenset[str], str]) -> str:
    rows = []
    for iteration, state_set, symbol, parts, _move, target_set, is_new in log:
        move_text = " ∪ ".join(fmt(part) for part in parts) or "∅"
        status_text = "baru" if is_new else "sudah ada"
        rows.append(
            (
                iteration,
                f"{names[state_set]}={fmt(state_set)}",
                symbol,
                move_text,
                fmt(target_set),
                names[target_set],
                status_text,
            )
        )
    header = ["Iter", "S", "a", "move(S,a)", "ε-closure", "T", "Status"]
    return table(header, rows)


def dfa_table(dfa: DFA, names: dict[frozenset[str], str]) -> str:
    rows = []
    for state_set in dfa.order:
        label = f"{names[state_set]}={fmt(state_set)}"
        marked_state = _format_state_marker(state_set, dfa.q0, dfa.F, label)
        transitions = [names[dfa.delta[(state_set, sym)]] for sym in dfa.sigma]
        rows.append([marked_state] + transitions)
    return table(["δ_D"] + list(dfa.sigma), rows)


def nfa_trace_text(
    steps: Sequence[tuple[frozenset[str], str, str | None]],
    upto: int,
) -> str:
    lines = []
    for step_idx, (active_states, remaining, read_symbol) in enumerate(steps[: upto + 1]):
        read_note = f"   (baca {read_symbol})" if read_symbol else ""
        lines.append(f"t={step_idx}  {fmt(active_states):<16} sisa: {remaining or 'ε'}{read_note}")
    return "\n".join(lines)


def dfa_trace_text(
    configurations: Sequence[tuple[frozenset[str] | None, str]],
    names: dict[frozenset[str], str],
    upto: int,
) -> str:
    formatted_steps = []
    for state_set, remaining in configurations[: upto + 1]:
        state_label = names.get(state_set, "✗") if state_set is not None else "✗"
        formatted_steps.append(f"({state_label}, {remaining or 'ε'})")
    return " ⊢ ".join(formatted_steps)


def _render_dot(
    nodes: Sequence[tuple[Any, ...]],
    edges: dict[tuple[str, str], set[str]],
    start_node: str,
    active_nodes: set[str],
) -> str:
    dot_lines = [
        "digraph G {",
        "rankdir=LR;",
        'bgcolor="transparent";',
        'node [fontname="Courier" fontsize=12 color="#111111" fontcolor="#111111" '
        'penwidth=1.8 style=filled fillcolor="#FFFFFF" fixedsize=true width=0.7 height=0.7];',
        'edge [fontname="Courier" fontsize=11 color="#111111" fontcolor="#111111" '
        "arrowsize=0.8 penwidth=1.6];",
        '__s [shape=point width=0.14 label="" color="#111111"];',
    ]

    for node in nodes:
        node_id, label, is_final, is_dead = node[:4]
        attrs = [
            f'label="{label}"',
            "shape=doublecircle" if is_final else "shape=circle",
        ]
        if len(node) > 4:
            attrs.append(f'tooltip="{node[4]}"')
        if is_dead:
            attrs.append('style="dashed,filled" color="#6B6B6B" fontcolor="#6B6B6B"')
        if node_id in active_nodes:
            attrs.append(
                'style=filled fillcolor="#E63946" color="#111111" penwidth=3 fontcolor=white'
            )
        dot_lines.append(f'"{node_id}" [{" ".join(attrs)}];')

    dot_lines.append(f'__s -> "{start_node}";')

    for (src, dst), symbols in edges.items():
        edge_label = ",".join(sorted(symbols))
        dot_lines.append(f'"{src}" -> "{dst}" [label="{edge_label}"];')

    dot_lines.append("}")
    return "\n".join(dot_lines)


def nfa_dot(nfa: NFA, active: Iterable[str] = ()) -> str:
    nodes = [(state, state, state in nfa.F, False) for state in sorted(nfa.Q, key=nk)]
    edges: dict[tuple[str, str], set[str]] = {}
    for (src, symbol), targets in nfa.delta.items():
        for dst in targets:
            edges.setdefault((src, dst), set()).add(symbol)
    return _render_dot(nodes, edges, nfa.q0, set(active))


def dfa_dot(
    dfa: DFA,
    names: dict[frozenset[str], str],
    active: Iterable[frozenset[str] | None] = (),
) -> str:
    nodes = [
        (names[state_set], names[state_set], state_set in dfa.F, not state_set, fmt(state_set))
        for state_set in dfa.order
    ]
    edges: dict[tuple[str, str], set[str]] = {}
    for (src_set, symbol), dst_set in dfa.delta.items():
        edges.setdefault((names[src_set], names[dst_set]), set()).add(symbol)

    active_names = {names[state_set] for state_set in active if state_set is not None}
    return _render_dot(nodes, edges, names[dfa.q0], active_names)