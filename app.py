import itertools

import streamlit as st

from automata import (
    DEFAULT_W,
    EXAMPLES,
    ParseError,
    dfa_dot,
    dfa_names,
    fmt,
    nfa_dot,
    parse,
    subset_construction,
)
from ui import (
    CSS,
    chips,
    delta_data,
    dfa_data,
    field,
    head,
    log_data,
    note,
    rule,
    sub,
    table_html,
    verdict,
)

st.set_page_config(page_title="Automata Lab", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

CUSTOM_OPTION = "Custom (Kosong)"
INPUT_FIELDS = ("sigma", "Q", "q0", "F", "delta")


def load_template() -> None:
    selected = st.session_state.ex
    values = ("",) * 5 if selected == CUSTOM_OPTION else EXAMPLES[selected]
    for key, val in zip(INPUT_FIELDS, values):
        st.session_state[key] = val
    st.session_state.w = "" if selected == CUSTOM_OPTION else DEFAULT_W.get(selected, "")
    st.session_state.step = 0


def move_step(delta: int) -> None:
    current = st.session_state.get("step", 0)
    st.session_state.step = max(0, current + delta)


def reset_step() -> None:
    st.session_state.step = 0


def render_graphviz(dot_source: str) -> None:
    try:
        st.graphviz_chart(dot_source, width="stretch")
    except TypeError:
        st.graphviz_chart(dot_source)


def format_acceptance(is_accepted: bool) -> str:
    return "terima" if is_accepted else "tolak"


if "sigma" not in st.session_state:
    st.session_state.ex = CUSTOM_OPTION
    load_template()

st.markdown('<div class="logo">AUTOMATA LAB</div>', unsafe_allow_html=True)
left_col, right_col = st.columns([1.2, 3.4], gap="large")

with left_col:
    with st.container(key="pn_in"):
        header_col, select_col = st.columns([1, 2.1], vertical_alignment="bottom")
        with header_col:
            head("Input", rule=False)
        with select_col:
            st.selectbox(
                "Template Bahasa",
                [CUSTOM_OPTION] + list(EXAMPLES),
                key="ex",
                on_change=load_template,
            )

        rule()
        notice_slot = st.empty()

        field("Alfabet (Σ)", "Huruf/angka yang boleh dipakai, pisahkan dengan koma.")
        st.text_input(
            "Alfabet (Σ)",
            key="sigma",
            placeholder="a, b",
            label_visibility="collapsed",
        )

        field("State Awal (q₀)", "Titik mulai.")
        st.text_input(
            "State Awal (q₀)",
            key="q0",
            placeholder="q0",
            label_visibility="collapsed",
        )

        field("Himpunan State (Q)", "Semua daftar state yang tersedia.")
        st.text_input(
            "Himpunan State (Q)",
            key="Q",
            placeholder="q0, q1, q2",
            label_visibility="collapsed",
        )

        field("State Akhir (F)", "Tujuan akhir agar string diterima (bisa lebih dari satu).")
        st.text_input(
            "State Akhir (F)",
            key="F",
            placeholder="q2",
            label_visibility="collapsed",
        )

        field(
            "Aturan Transisi (δ)",
            "Aturan pindah state: asal,huruf -> tujuan (gunakan eps untuk ε).",
        )
        st.text_area(
            "Aturan Transisi (δ)",
            key="delta",
            height=150,
            placeholder="q0,a -> q0,q1\nq1,b -> q2",
            label_visibility="collapsed",
        )

        field("String Uji (w)", "Teks yang akan diuji (kosongkan untuk menguji ε).")
        st.text_input(
            "String Uji (w)",
            key="w",
            on_change=reset_step,
            label_visibility="collapsed",
        )

        st.toggle("Graf dirapikan bertumpuk", key="stack")

has_any_input = any(st.session_state[key].strip() for key in INPUT_FIELDS)
if not has_any_input:
    with right_col:
        with st.container(key="pn_empty"):
            head("Workspace kosong")
            note(
                "Isi definisi otomata di panel Input, atau pilih template di pojok kanan atas panel itu.",
                title="Mulai dari nol",
            )
    st.stop()

try:
    raw_inputs = [st.session_state[key] for key in INPUT_FIELDS]
    nfa = parse(*raw_inputs)
except ParseError as err:
    with right_col:
        with st.container(key="pn_err"):
            verdict([("INPUT TIDAK VALID", False)])
            st.code("\n".join(err.errors), language=None)
    st.stop()

dfa, conversion_log = subset_construction(nfa)
state_names = dfa_names(dfa)
test_word = st.session_state.w
nfa_steps = nfa.trace(test_word)
dfa_steps = dfa.trace(test_word)

step = min(max(st.session_state.get("step", 0), 0), len(test_word))
st.session_state.step = step
nfa_state_count = len(nfa.Q)

if frozenset() in dfa.Q:
    with notice_slot.container():
        note(
            "Ada pasangan state dan simbol yang tidak punya transisi di NFA, jadi DFA butuh "
            "state jebakan ∅. Dari ∅ semua simbol kembali ke ∅, sehingga string yang sampai "
            "ke sini pasti ditolak.",
            title="State ∅ (dead state)",
        )


def render_nfa_panel() -> None:
    with st.container(key="pn_nfa"):
        head("NFA")
        render_graphviz(nfa_dot(nfa, nfa_steps[step][0]))


def render_dfa_panel() -> None:
    with st.container(key="pn_dfa"):
        head("DFA")
        render_graphviz(dfa_dot(dfa, state_names, [dfa_steps[step][0]]))


with right_col:
    if st.session_state.get("stack"):
        render_nfa_panel()
        render_dfa_panel()
    else:
        nfa_col, dfa_col = st.columns(2, gap="large")
        with nfa_col:
            render_nfa_panel()
        with dfa_col:
            render_dfa_panel()

    with st.container(key="pn_tab"):
        head("Analisis")
        tab_def, tab_conv, tab_sim, tab_test = st.tabs(
            ["Definisi", "Konversi", "Simulasi", "Uji"]
        )

        with tab_def:
            sub("Definisi formal")
            chips(
                [
                    f"<b>Q</b> = {fmt(nfa.Q)}",
                    f"<b>Σ</b> = {fmt(nfa.sigma)}",
                    f"<b>q₀</b> = {nfa.q0}",
                    f"<b>F</b> = {fmt(nfa.F)}",
                ]
            )
            sub("Fungsi transisi δ")
            delta_header, delta_rows = delta_data(nfa)
            table_html(delta_header, delta_rows)

        with tab_conv:
            sub("Langkah subset construction")
            log_header, log_rows = log_data(conversion_log, state_names, dfa)
            table_html(log_header, log_rows)

            sub("Tabel transisi DFA")
            dfa_header, dfa_rows = dfa_data(dfa, state_names)
            table_html(dfa_header, dfa_rows)

            final_dfa_states = ", ".join(
                state_names[state_set] for state_set in dfa.order if state_set in dfa.F
            ) or "∅"
            chips(
                [
                    f"|Q<sub>N</sub>| = <b>{nfa_state_count}</b>",
                    f"|Q<sub>D</sub>| = <b>{len(dfa.Q)}</b>",
                    f"batas atas 2<sup>n</sup> = <b>{2 ** nfa_state_count}</b>",
                    f"F<sub>D</sub> = <b>{{{final_dfa_states}}}</b>",
                ]
            )

        with tab_sim:
            invalid_symbols = sorted(set(test_word) - set(nfa.sigma))
            if invalid_symbols:
                st.warning(f"Simbol di luar Σ: {fmt(invalid_symbols)}")

            btn_prev, btn_next, btn_reset, _ = st.columns([1, 1, 1, 3])
            btn_prev.button(
                "Mundur",
                on_click=move_step,
                args=(-1,),
                disabled=step == 0,
                icon=":material/skip_previous:",
            )
            btn_next.button(
                "Maju",
                on_click=move_step,
                args=(1,),
                disabled=step >= len(test_word),
                icon=":material/skip_next:",
            )
            btn_reset.button(
                "Ulang",
                on_click=reset_step,
                icon=":material/restart_alt:",
            )

            chips([f"w = <b>{test_word or 'ε'}</b>", f"langkah <b>{step}</b> / {len(test_word)}"])

            sub("NFA")
            nfa_sim_rows = [
                [t, fmt(active_states), remaining or "ε", read_symbol or "—"]
                for t, (active_states, remaining, read_symbol) in enumerate(nfa_steps[: step + 1])
            ]
            table_html(
                ["t", "Himpunan aktif", "Sisa input", "Dibaca"],
                nfa_sim_rows,
                cur={step},
            )

            sub("DFA")
            dfa_trace_items = []
            visible_dfa_steps = dfa_steps[: step + 1]
            for idx, (state_set, remaining) in enumerate(visible_dfa_steps):
                label = state_names.get(state_set, "✗") if state_set is not None else "✗"
                item = f"({label}, {remaining or 'ε'})"
                if idx < len(visible_dfa_steps) - 1:
                    item += ' <span class="ar">⊢</span>'
                dfa_trace_items.append(item)
            chips(dfa_trace_items, cur=step)

            if step == len(test_word):
                nfa_accepted = nfa.accepts(test_word)
                dfa_accepted = dfa.accepts(test_word)
                verdict(
                    [
                        (f"NFA: {'DITERIMA' if nfa_accepted else 'DITOLAK'}", nfa_accepted),
                        (f"DFA: {'DITERIMA' if dfa_accepted else 'DITOLAK'}", dfa_accepted),
                    ]
                )

        with tab_test:
            max_length = st.slider("Panjang maksimum n", 0, 10, 6)
            generated_words = [""]
            for length in range(1, max_length + 1):
                for chars in itertools.product(nfa.sigma, repeat=length):
                    generated_words.append("".join(chars))

            results = [
                (word or "ε", nfa.accepts(word), dfa.accepts(word))
                for word in generated_words
            ]
            mismatch_indices = [
                idx for idx, (_, nfa_res, dfa_res) in enumerate(results) if nfa_res != dfa_res
            ]

            matched_count = len(results) - len(mismatch_indices)
            verdict([(f"{matched_count}/{len(results)} COCOK", not mismatch_indices)])

            if mismatch_indices:
                first_mismatch = results[mismatch_indices[0]][0]
                st.code(f"COUNTEREXAMPLE: '{first_mismatch}'", language=None)

            displayed_results = (
                results[:40]
                if not mismatch_indices
                else [results[idx] for idx in mismatch_indices[:40]]
            )
            test_rows = [
                [
                    word_label,
                    format_acceptance(nfa_res),
                    format_acceptance(dfa_res),
                    "✓" if nfa_res == dfa_res else "✗",
                ]
                for word_label, nfa_res, dfa_res in displayed_results
            ]
            error_row_indices = set() if not mismatch_indices else set(range(len(displayed_results)))

            table_html(
                ["String", "NFA", "DFA", "Cocok"],
                test_rows,
                err=error_row_indices,
            )

            if len(results) > 40 and not mismatch_indices:
                st.caption(f"menampilkan 40 dari {len(results)} string")