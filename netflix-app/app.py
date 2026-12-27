import random
from html import escape

import streamlit as st
from model import load_data, recommend, shared_words

st.set_page_config(page_title="Your next Netflix binge", page_icon="🍿", layout="wide")

df, X, words = st.cache_resource(load_data)()

# ---------- Theme: change these colours to make it yours ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=League+Gothic&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap');
:root { --board: #c8a27a; --ink: #14100c; --sheet: #f8f6f0; --yellow: #eef224; --head: "League Gothic", Impact, sans-serif; --text: "Newsreader", Georgia, serif; }
.stApp { background: var(--board); color: var(--ink); font-family: var(--text); }
header[data-testid="stHeader"] { background: transparent; }
header[data-testid="stHeader"] * { color: var(--ink) !important; }
.block-container { max-width: 1280px; padding-top: 4rem; }
.hero h1 { font-family: var(--head); font-weight: 400; font-size: clamp(4.4rem, 11.2vw, 9.2rem); line-height: .9; letter-spacing: .005em; text-transform: uppercase; color: var(--ink); margin: 0; padding: 0; }
[data-testid="stWidgetLabel"] p { color: var(--ink); font: 500 1.1rem var(--text); }
[data-testid="stSelectbox"] [data-baseweb="select"] > div, [data-testid="stSelectbox"] [role="group"] { background: var(--sheet); border: 1px solid var(--ink); border-radius: 0; min-height: 3.2rem; padding-left: .5rem; padding-right: .5rem; }
[data-testid="stSelectbox"] input, [data-testid="stSelectbox"] [data-baseweb="select"] div { color: var(--ink); font: 500 1.1rem var(--text); }
[data-testid="stSelectbox"] svg { fill: var(--ink); }
[data-baseweb="popover"] ul, [data-baseweb="popover"] > div, [data-testid="stSelectboxVirtualDropdown"], [role="listbox"] { background: var(--sheet) !important; border-radius: 0 !important; }
[role="option"], [role="option"] * { color: var(--ink) !important; font-family: var(--text); }
[role="option"]:hover, [role="option"][aria-selected="true"], [role="option"][data-focused="true"] { background: var(--yellow) !important; }
[data-testid="stButton"] button, [data-testid="stButtonGroup"] button { background: var(--sheet); border: 0 !important; border-radius: 0 !important; box-shadow: 4px 4px 0 var(--ink); min-height: 3.1rem; padding: 0 1.2rem; transition: transform .12s, box-shadow .12s; }
[data-testid="stButton"] button { background: var(--yellow); }
[data-testid="stButton"] button p, [data-testid="stButtonGroup"] button p { color: var(--ink); font: 500 1.1rem var(--text); }
[data-testid="stButton"] button:hover, [data-testid="stButtonGroup"] button:hover { transform: translate(1px, 1px); box-shadow: 3px 3px 0 var(--ink); }
[data-testid="stButton"] button:active, [data-testid="stButtonGroup"] button:active { transform: translate(4px, 4px); box-shadow: none; }
[data-testid="stButton"] button:focus-visible, [data-testid="stButtonGroup"] button:focus-visible { outline: 3px solid var(--ink); outline-offset: 3px; }
[data-testid="stButtonGroup"] > div { gap: .8rem; }
[data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[data-testid$="Active"] { background: var(--ink) !important; }
[data-testid="stButtonGroup"] button[aria-checked="true"] p, [data-testid="stButtonGroup"] button[aria-pressed="true"] p, [data-testid="stButtonGroup"] button[data-testid$="Active"] p { color: var(--sheet); }
.shelf { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1.4rem; padding: 1.6rem .4rem 2.5rem; }
.film { perspective: 700px; }
.poster { container-type: inline-size; position: relative; aspect-ratio: 3 / 5; background: var(--sheet); color: var(--ink); transform-origin: 50% 0; rotate: var(--tilt, 0deg); transition: transform .18s ease-in, rotate .18s ease-in; }
.poster::before, .poster::after { content: ""; position: absolute; inset: 0; z-index: -1; transition: opacity .2s ease-out; }
.poster::before { box-shadow: 0 2px 5px rgba(20,16,12,.35); }
.poster::after { box-shadow: 0 26px 30px -4px rgba(20,16,12,.5); opacity: 0; }
.film:hover .poster { transform: rotateX(12deg); rotate: 0deg; transition: transform .2s ease-out; animation: swing .45s ease-out; }
.film:hover .poster::after { opacity: 1; }
.film:active .poster { transform: none; transition-duration: .1s; }
.film:active .poster::after { opacity: 0; }
@keyframes swing { 0% { rotate: var(--tilt, 0deg); } 50% { rotate: var(--past, 1deg); } 100% { rotate: 0deg; } }
.score { position: absolute; top: 7cqw; left: 9cqw; font-family: var(--head); font-size: 50cqw; line-height: .85; }
.score small { display: block; font: 500 max(8cqw, 14px)/1.2 var(--text); margin-top: 4cqw; }
.name { position: absolute; left: 9cqw; right: 7cqw; bottom: 8cqw; font-family: var(--head); line-height: .92; text-transform: uppercase; }
.meta { font-weight: 500; font-size: 1.05rem; margin: 1.3rem 0 .2rem; }
.why { font-size: 1rem; line-height: 1.35; margin: 0 0 .5rem; }
.why b { font-weight: 500; background: var(--sheet); padding: 0 .25em; box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.about { font-size: 1.05rem; line-height: 1.4; margin: 0; }
.p0 { --tilt: -1.5deg; background: var(--yellow); }
.p2 { --tilt: 1.2deg; --past: -1deg; }
.p3 { --past: -1deg; background: var(--ink); color: var(--board); }
.p4 { --tilt: -1deg; }
@media (max-width: 900px) { .shelf { grid-template-columns: repeat(5, 62vw); overflow-x: auto; scroll-snap-type: x proximity; } .film { scroll-snap-align: start; } }
@media (prefers-reduced-motion: reduce) { .film, .film .poster { animation: none !important; } .film:hover .poster { transform: none; rotate: var(--tilt, 0deg); } }
</style>
""", unsafe_allow_html=True)

# ---------- Heading and search box ----------
st.html('<div class="hero"><h1>Your next Netflix binge</h1></div>')



def surprise():
    st.session_state["pick"] = random.choice(df.index.tolist())


search, button = st.columns([3, 1], vertical_alignment="bottom")
row = search.selectbox(
    "Pick a title you liked and get five more like it",
    df.index,
    key="pick",
    format_func=lambda i: f"{df.at[i, 'title']} ({df.at[i, 'release_year']})",
)
button.button("Surprise me", on_click=surprise)

KINDS = {"Everything": None, "Movies": "Movie", "TV shows": "TV Show"}
choice = st.segmented_control("Show me", list(KINDS), default="Everything") or "Everything"


# ---------- Posters ----------
def title_size(title):
    """Shrink long titles, or titles with a long word, so they fit the poster."""
    longest_word = max(len(w) for w in title.split())
    return min(34, 195 / longest_word, 135 / len(title) ** 0.55)


# The animation name changes with every new pick, so the posters deal in again
deal = f"deal{row}-{list(KINDS).index(choice)}"
html = f"""<style>
@keyframes {deal} {{ from {{ opacity: 0; transform: translateY(70px) rotate(7deg); }} }}
</style><div class="shelf">"""

for n, (i, r) in enumerate(recommend(df, X, row, kind=KINDS[choice]).iterrows()):
    title = str(r["title"])
    shared = ", ".join(shared_words(X, words, row, i))
    why = f'<p class="why">Shared words: <b>{escape(shared)}</b></p>' if shared else ""
    html += f"""
<div class="film" style="animation: {deal} .7s cubic-bezier(.2,.9,.3,1.1) {n * 0.1}s backwards">
  <div class="poster p{n}">
    <div class="score">{round(r['score'] * 100)}<small>out of 100 similar</small></div>
    <div class="name" style="font-size: {title_size(title):.1f}cqw">{escape(title)}</div>
  </div>
  <div class="meta">{r['type']}, {r['release_year']}</div>
  {why}
  <p class="about">{escape(str(r['description']))}</p>
</div>"""

st.html(html + "</div>")
