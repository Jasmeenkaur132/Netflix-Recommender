from html import escape

import streamlit as st
from model import load_data, recommend

st.set_page_config(page_title="Your next Netflix binge", page_icon="🍿", layout="wide")

df, X = st.cache_resource(load_data)()

# ---------- Theme: change these colours to make it yours ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&display=swap');
:root { --bg: #f1eaff; --blush: #ffe3ec; --sky: #dcebff; --ink: #46386b; --paper: #fffdfa; }
.stApp { background: linear-gradient(160deg, var(--blush), var(--bg) 45%, var(--sky)); color: var(--ink); }
header[data-testid="stHeader"] { background: transparent; }
header[data-testid="stHeader"] * { color: var(--ink) !important; }
.block-container { max-width: 1240px; padding-top: 4.5rem; }
.hero h1 { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: clamp(2.9rem, 9vw, 7rem); line-height: .92; letter-spacing: -.035em; color: var(--ink); margin: 0; padding: 0; }
.popcorn { display: inline-block; animation: bob 2.6s ease-in-out infinite; }
[data-testid="stWidgetLabel"] p { color: var(--ink); font-size: 1.05rem; }
[data-testid="stSelectbox"] { max-width: 620px; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div, [data-testid="stSelectbox"] [role="group"] { background: var(--paper); border: 1.5px solid #b9a8e0; border-radius: 999px; min-height: 3.2rem; padding-left: .7rem; padding-right: .7rem; }
[data-testid="stSelectbox"] input, [data-testid="stSelectbox"] [data-baseweb="select"] div { color: var(--ink); font-size: 1.05rem; }
[data-testid="stSelectbox"] svg { fill: var(--ink); }
[data-baseweb="popover"] ul, [data-baseweb="popover"] > div, [data-testid="stSelectboxVirtualDropdown"], [role="listbox"] { background: var(--paper) !important; }
[role="option"], [role="option"] * { color: var(--ink) !important; }
[role="option"]:hover, [role="option"][aria-selected="true"], [role="option"][data-focused="true"] { background: #efe7ff !important; }
.shelf { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.3rem; padding: 1.2rem 0 2rem; }
.poster { container-type: inline-size; position: relative; aspect-ratio: 2 / 3; overflow: hidden; border-radius: 18px; background: var(--back); color: var(--type); transition: transform .3s, box-shadow .3s; }
.film:hover .poster { transform: translateY(-10px) rotate(-2deg); box-shadow: 0 22px 34px rgba(70,56,107,.22); }
.art { position: absolute; animation: float 7s ease-in-out infinite alternate; }
.name { position: absolute; left: 8cqw; right: 8cqw; bottom: 8cqw; font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; line-height: .98; letter-spacing: -.02em; }
.meta { font-weight: 600; font-size: .9rem; margin: .9rem 0 .35rem; }
.about { font-size: .95rem; line-height: 1.45; margin: 0; }
.p0 { --back: #ffd3c9; --type: #7a3b45; } .p0 .art { width: 90%; aspect-ratio: 1; top: -8%; right: -22%; border-radius: 50%; background: #fff0c2; }
.p1 { --back: #d9ccff; --type: #46386b; } .p1 .art { width: 120%; aspect-ratio: 1; top: -32%; left: -10%; border-radius: 50%; background: repeating-radial-gradient(circle, #f3b9dc 0 6%, #d9ccff 6% 12%); }
.p2 { --back: #ffeab8; --type: #77502a; } .p2 .art { width: 150%; aspect-ratio: 1; top: -40%; left: -25%; border-radius: 50%; background: repeating-conic-gradient(#ffc9a8 0 15deg, #ffeab8 15deg 30deg); }
.p3 { --back: #cfe6d6; --type: #2f5a4c; } .p3 .art { width: 76%; aspect-ratio: 1; top: 8%; left: 12%; border-radius: 50% 50% 0 0; background: linear-gradient(#fff3cf 0 33%, #ffd3b8 33% 66%, #f7b5b5 66%); }
.p4 { --back: #ffd0e2; --type: #7a3560; } .p4 .art { width: 84%; aspect-ratio: 1; top: 7%; left: 8%; background: repeating-conic-gradient(#b9b3f2 0 25%, transparent 0 50%) 0 0 / 50% 50%; }
@keyframes bob { 50% { transform: translateY(-8px) rotate(8deg); } }
@keyframes float { to { transform: translateY(6%) rotate(10deg); } }
@media (max-width: 900px) { .shelf { grid-template-columns: repeat(5, 62vw); overflow-x: auto; scroll-snap-type: x proximity; } .film { scroll-snap-align: start; } }
@media (prefers-reduced-motion: reduce) { .popcorn, .art, .film { animation: none !important; } }
</style>
""", unsafe_allow_html=True)

# ---------- Heading and search box ----------
st.html('<div class="hero"><h1>Your next<br>Netflix binge&nbsp;<span class="popcorn">🍿</span></h1></div>')

row = st.selectbox(
    "Pick a title you liked and get five more like it",
    df.index,
    format_func=lambda i: f"{df.at[i, 'title']} ({df.at[i, 'release_year']})",
)


# ---------- Posters ----------
def title_size(title):
    """Shrink long titles, or titles with a long word, so they fit the poster."""
    longest_word = max(len(w) for w in title.split())
    return min(20, 130 / longest_word, 95 / len(title) ** 0.55)


# The animation name includes the row number, so it replays for every new pick
html = f"""<style>
@keyframes deal{row} {{ from {{ opacity: 0; transform: translateY(70px) rotate(7deg); }} }}
</style><div class="shelf">"""

for n, (_, r) in enumerate(recommend(df, X, row).iterrows()):
    title = str(r["title"])
    html += f"""
<div class="film" style="animation: deal{row} .7s cubic-bezier(.2,.9,.3,1.1) {n * 0.1}s backwards">
  <div class="poster p{n}">
    <div class="art"></div>
    <div class="name" style="font-size: {title_size(title):.1f}cqw">{escape(title)}</div>
  </div>
  <div class="meta">{r['type']}, {r['release_year']}<br>{round(r['score'] * 100)}/100 similar</div>
  <p class="about">{escape(str(r['description']))}</p>
</div>"""

st.html(html + "</div>")