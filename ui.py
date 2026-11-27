import html
from typing import Any, Iterable, Sequence

import streamlit as st

from automata import EPS, fmt, nk

escape_html = html.escape

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bangers&family=JetBrains+Mono:wght@400;600;700&display=swap');

:root {
    --ink: #111111;
    --paper: #F4F1EA;
    --card: #FFFEFA;
    --ac: #E63946;
    --mut: #6B6B6B;
    --ln: #CFC9BA;
    --dsp: 'Bangers', 'Impact', 'Haettenschweiler', sans-serif;
    --mono: 'JetBrains Mono', 'Consolas', monospace;
}

.stApp {
    background: var(--paper);
    color: var(--ink);
    font-family: var(--mono);
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background: radial-gradient(var(--ink) 1.2px, transparent 1.7px) 0 0 / 8px 8px;
    -webkit-mask-image: radial-gradient(circle at 100% 0, rgba(0, 0, 0, .28), transparent 42%);
    mask-image: radial-gradient(circle at 100% 0, rgba(0, 0, 0, .28), transparent 42%);
}

[data-testid="stToolbar"],
[data-testid="stAppDeployButton"],
.stDeployButton,
#MainMenu,
footer {
    display: none !important;
}

header[data-testid="stHeader"] {
    background: transparent;
    height: 1rem;
}

.block-container {
    max-width: 1700px;
    padding: 1.2rem 2rem 2rem;
}

.logo {
    display: flex;
    align-items: baseline;
    gap: 1.1rem;
    font-family: var(--dsp);
    font-size: 2.7rem;
    line-height: 1;
    letter-spacing: .05em;
    margin: 0 0 1.2rem;
    padding-bottom: .4rem;
    border-bottom: 5px solid var(--ink);
}

.logo small {
    font: 700 .78rem var(--mono);
    letter-spacing: .12em;
    color: var(--mut);
}

[class*="st-key-pn_"] {
    background: var(--card);
    border: 3px solid var(--ink);
    box-shadow: 5px 5px 0 var(--ink);
    padding: .8rem 1rem 1rem;
    margin-bottom: 1.2rem;
}

.st-key-pn_nfa,
.st-key-pn_dfa {
    border-width: 4px;
    box-shadow: 7px 7px 0 var(--ink);
    background-image: radial-gradient(rgba(17, 17, 17, .14) 1px, transparent 1.4px);
    background-size: 7px 7px;
}

.st-key-pn_tab {
    border-width: 4px;
    box-shadow: 8px 8px 0 var(--ink);
}

.st-key-pn_in {
    gap: .25rem;
}

.ph {
    display: flex;
    align-items: center;
    gap: .6rem;
    border-bottom: 3px solid var(--ink);
    padding: 0 .2rem .4rem;
    margin-bottom: .8rem;
    background: var(--card);
}

.ph.nb {
    border-bottom: none;
    margin-bottom: 0;
    padding-bottom: .25rem;
}

.ph b {
    background: var(--ink);
    color: var(--card);
    font: 700 .78rem var(--mono);
    padding: .15rem .5rem;
    letter-spacing: .08em;
}

.ph span {
    font-family: var(--dsp);
    font-size: 1.6rem;
    letter-spacing: .07em;
}

.ph em {
    margin-left: auto;
    font: 400 .76rem var(--mono);
    font-style: normal;
    color: var(--mut);
}

.sub {
    font: 700 .76rem var(--mono);
    letter-spacing: .04em;
    margin: .9rem 0 .3rem;
    border-left: 5px solid var(--ink);
    padding-left: .5rem;
}

.rule {
    border-bottom: 3px solid var(--ink);
    margin: 0 0 .3rem;
}

label p {
    font: 700 .74rem var(--mono) !important;
    letter-spacing: .04em;
    color: var(--ink) !important;
}

.stTextInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {
    background: #fff !important;
    color: var(--ink) !important;
    border: 2px solid var(--ink) !important;
    border-radius: 0 !important;
    font-family: var(--mono) !important;
    font-size: .84rem !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    box-shadow: 3px 3px 0 var(--ink) !important;
}

.stButton > button {
    background: #fff;
    color: var(--ink);
    border: 2px solid var(--ink);
    border-radius: 0;
    padding: .2rem .8rem;
    box-shadow: 3px 3px 0 var(--ink);
    transition: transform .08s, box-shadow .08s;
}

.stButton > button p {
    font-family: var(--dsp) !important;
    font-size: 1.05rem;
    letter-spacing: .09em;
}

.stButton > button:hover {
    transform: translate(-1px, -1px);
    box-shadow: 5px 5px 0 var(--ink);
    background: var(--ink);
    color: #fff;
    border-color: var(--ink);
}

.stButton > button:active {
    transform: translate(3px, 3px);
    box-shadow: 0 0 0 var(--ink);
}

.stButton > button:disabled {
    opacity: .3;
    box-shadow: none;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 3px solid var(--ink);
}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none;
}

.stTabs [data-baseweb="tab"] {
    background: #fff;
    border: 2px solid var(--ink);
    border-bottom: none;
    border-radius: 0;
    padding: .3rem 1.1rem;
    color: var(--ink);
}

.stTabs [data-baseweb="tab"] p {
    font-family: var(--dsp);
    font-size: 1.1rem;
    letter-spacing: .08em;
    color: inherit;
}

.stTabs [data-baseweb="tab"]:hover {
    background: #E7E1D0;
}

.stTabs [aria-selected="true"] {
    background: var(--ink) !important;
    color: var(--card) !important;
}

[data-testid="stCode"] {
    border: 2px solid var(--ink);
    border-radius: 0;
}

pre,
code {
    background: #fff !important;
    color: var(--ink) !important;
    font-family: var(--mono) !important;
}

.wrap {
    max-height: 380px;
    overflow: auto;
    border: 2px solid var(--ink);
    margin: .2rem 0 .6rem;
    background: #fff;
}

.tb {
    width: 100%;
    border-collapse: collapse;
    font: .84rem var(--mono);
}

.tb th {
    position: sticky;
    top: 0;
    background: var(--ink);
    color: #fff;
    text-align: left;
    padding: 8px 12px;
    font: 700 .88rem var(--mono);
    letter-spacing: .03em;
    white-space: nowrap;
}

.tb td {
    padding: 6px 12px;
    border-bottom: 1px solid var(--ln);
    white-space: nowrap;
}

.tb tr:nth-child(even) td {
    background: #F1EDE2;
}

.tb tr:hover td {
    background: #E7E1D0;
}

.tb tr.cur td {
    background: rgba(230, 57, 70, .16);
    box-shadow: inset 0 -2px 0 var(--ac);
    font-weight: 700;
}

.tb tr.err td {
    background: rgba(230, 57, 70, .2);
    font-weight: 700;
}

.tb .st {
    font-weight: 700;
}

.mk {
    display: inline-block;
    min-width: 2.3em;
}

.s,
.f,
.ok {
    font-weight: 700;
}

.e {
    color: #A09A8C;
}

.bad {
    color: var(--ac);
    font-weight: 700;
}

.bd {
    display: inline-block;
    padding: 0 9px;
    border: 2px solid;
    font-size: .68rem;
    font-weight: 700;
    letter-spacing: .1em;
}

.bd.new {
    background: var(--ink);
    color: #fff;
    border-color: var(--ink);
}

.bd.old {
    color: var(--mut);
    border-color: var(--ln);
}

.lg {
    font-size: .74rem;
    color: var(--mut);
    margin: .2rem 0 .8rem;
}

.lg span {
    margin: 0 .3rem 0 1rem;
    color: var(--ink);
    font-weight: 700;
}

.lg span:first-child {
    margin-left: 0;
}

.chips {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin: .5rem 0;
}

.chip {
    border: 2px solid var(--ink);
    background: #fff;
    padding: 2px 10px;
    font-size: .78rem;
}

.chip b {
    font-weight: 700;
}

.chip.cur {
    background: var(--ac);
    color: #fff;
    font-weight: 700;
}

.ar {
    font-weight: 700;
}

.vd {
    position: relative;
    display: inline-block;
    font-family: var(--dsp);
    font-size: 1.7rem;
    letter-spacing: .06em;
    padding: .2rem 1.5rem;
    margin: .4rem 28px 1.3rem 0;
    border: 3px solid var(--ink);
    border-radius: 22px;
    background: #fff;
    color: var(--ink);
    --vb: #fff;
}

.vd::before {
    content: "";
    position: absolute;
    left: 24px;
    bottom: -18px;
    border: 10px solid transparent;
    border-top: 16px solid var(--ink);
    border-bottom: 0;
}

.vd::after {
    content: "";
    position: absolute;
    left: 27px;
    bottom: -12px;
    border: 7px solid transparent;
    border-top: 12px solid var(--vb);
    border-bottom: 0;
}

.vd.ok {
    background: var(--ac);
    color: #fff;
    --vb: var(--ac);
}

.vd.no {
    color: var(--ac);
}

.fl {
    margin: .5rem 0 0;
    padding-bottom: 1rem;
}

.fl b {
    display: block;
    font: 700 .8rem var(--mono);
}

.fl span {
    display: block;
    font: .72rem var(--mono);
    color: var(--mut);
    line-height: 1.4;
    overflow-wrap: anywhere;
}

.note {
    border: 2px solid var(--ink);
    border-left: 8px solid var(--ink);
    background: #fff;
    padding: .5rem .8rem;
    margin: .3rem 0 .6rem;
    box-shadow: 3px 3px 0 var(--ink);
    font: .76rem var(--mono);
    line-height: 1.4;
}

.note b {
    display: block;
    font-family: var(--dsp);
    font-size: 1.05rem;
    letter-spacing: .06em;
    margin-bottom: .1rem;
}
</style>"""

CELL_STATUS_CLASSES = {
    "∅": "e",
    "✓": "ok",
    "✗": "bad",
    "terima": "ok",
    "tolak": "bad",
}


def head(title: str, meta: str = "", rule: bool = True) -> None:
    border_cls = "" if rule else " nb"
    meta_html = f"<em>{escape_html(meta)}</em>" if meta else ""
    st.markdown(
        f'<div class="ph{border_cls}"><span>{escape_html(title)}</span>{meta_html}</div>',
        unsafe_allow_html=True,
    )


def rule() -> None:
    st.markdown('<div class="rule"></div>', unsafe_allow_html=True)


def field(label: str, desc: str) -> None:
    st.markdown(
        f'<div class="fl"><b>{escape_html(label)}</b><span>{escape_html(desc)}</span></div>',
        unsafe_allow_html=True,
    )


def note(text: str, title: str = "") -> None:
    title_html = f"<b>{escape_html(title)}</b>" if title else ""
    st.markdown(
        f'<div class="note">{title_html}{escape_html(text)}</div>',
        unsafe_allow_html=True,
    )


def sub(text: str) -> None:
    st.markdown(f'<div class="sub">{escape_html(text)}</div>', unsafe_allow_html=True)


def _render_cell(cell: Any) -> str:
    if isinstance(cell, tuple):
        label, is_start, is_final = cell
        markers = ""
        if is_start:
            markers += '<span class="s">→</span>'
        if is_final:
            markers += '<span class="f">*</span>'
        return f'<td class="st"><span class="mk">{markers}</span>{escape_html(label)}</td>'

    text = str(cell)
    if text in ("baru", "sudah ada"):
        badge_cls = "new" if text == "baru" else "old"
        return f'<td><span class="bd {badge_cls}">{text.upper()}</span></td>'

    css_class = CELL_STATUS_CLASSES.get(text)
    if css_class:
        return f'<td class="{css_class}">{escape_html(text)}</td>'
    return f"<td>{escape_html(text)}</td>"


def table_html(
    header: Sequence[str],
    rows: Sequence[Sequence[Any]],
    cur: Iterable[int] = (),
    err: Iterable[int] = (),
) -> None:
    active_rows = set(cur)
    error_rows = set(err)

    header_html = "".join(f"<th>{escape_html(col)}</th>" for col in header)

    body_rows = []
    for idx, row in enumerate(rows):
        row_cls = "cur" if idx in active_rows else ("err" if idx in error_rows else "")
        cells_html = "".join(_render_cell(cell) for cell in row)
        body_rows.append(f'<tr class="{row_cls}">{cells_html}</tr>')

    body_html = "".join(body_rows)
    st.markdown(
        f'<div class="wrap"><table class="tb"><tr>{header_html}</tr>{body_html}</table></div>',
        unsafe_allow_html=True,
    )


def legend() -> None:
    st.markdown(
        '<div class="lg">'
        '<span class="s">→</span>state awal'
        '<span class="f">*</span>state final'
        '<span class="e">∅</span>himpunan kosong (dead state)'
        "</div>",
        unsafe_allow_html=True,
    )


def chips(items: Sequence[str], cur: int | None = None) -> None:
    chips_html = "".join(
        f'<span class="chip{" cur" if idx == cur else ""}">{item}</span>'
        for idx, item in enumerate(items)
    )
    st.markdown(f'<div class="chips">{chips_html}</div>', unsafe_allow_html=True)


def verdict(parts: Sequence[tuple[str, bool]]) -> None:
    bubbles_html = "".join(
        f'<span class="vd {"ok" if is_accepted else "no"}">{escape_html(text)}</span>'
        for text, is_accepted in parts
    )
    st.markdown(bubbles_html, unsafe_allow_html=True)


def delta_data(nfa: Any) -> tuple[list[str], list[list[Any]]]:
    symbols = list(nfa.sigma)
    if nfa.has_eps():
        symbols.append(EPS)

    rows = []
    for state in sorted(nfa.Q, key=nk):
        state_cell = (state, state == nfa.q0, state in nfa.F)
        transitions = [fmt(nfa.delta.get((state, sym), set())) for sym in symbols]
        rows.append([state_cell] + transitions)

    return ["δ"] + symbols, rows


def log_data(
    log: Sequence[tuple[Any, ...]],
    names: dict[Any, str],
    dfa: Any,
) -> tuple[list[str], list[list[Any]]]:
    rows = []
    for iteration, state_set, symbol, parts, _move, target_set, is_new in log:
        state_label = (
            f"{names[state_set]}={fmt(state_set)}",
            state_set == dfa.q0,
            state_set in dfa.F,
        )
        move_str = " ∪ ".join(fmt(part) for part in parts) or "∅"
        status_str = "baru" if is_new else "sudah ada"

        rows.append([
            iteration,
            state_label,
            symbol,
            move_str,
            fmt(target_set),
            names[target_set],
            status_str,
        ])

    header = ["Iter", "S", "a", "move(S,a)", "ε-closure", "T", "Status"]
    return header, rows


def dfa_data(dfa: Any, names: dict[Any, str]) -> tuple[list[str], list[list[Any]]]:
    rows = []
    for state_set in dfa.order:
        state_cell = (
            f"{names[state_set]}={fmt(state_set)}",
            state_set == dfa.q0,
            state_set in dfa.F,
        )
        transitions = [names[dfa.delta[(state_set, sym)]] for sym in dfa.sigma]
        rows.append([state_cell] + transitions)

    return ["δ_D"] + list(dfa.sigma), rows