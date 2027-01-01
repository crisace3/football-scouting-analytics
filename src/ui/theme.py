"""Visual identity: style sheet and small HTML components. All dynamic text is escaped."""
from html import escape

import streamlit as st

from src.analytics import PRIORITY_LABELS, position_label

PRIORITY_TONE = {"priority_watch": "gold", "watch": "green", "monitor": "grey",
                 "insufficient_evidence": "amber", "not_a_fit": "red"}

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');
:root{--bg:#0a0c0f;--panel:#12161c;--panel2:#171c24;--line:#262d37;--ivory:#ede8dd;--muted:#8d95a1;--gold:#c8a45d;--gold2:#e5cd95;--green:#66b395;--amber:#d39d48;--red:#c46d63}
.stApp{background:radial-gradient(1200px 500px at 85% -10%,rgba(200,164,93,.07),transparent 60%),var(--bg);font-family:'Inter',sans-serif}
.stApp p,.stApp label,.stApp li,.stApp input,.stApp textarea,.stApp button{font-family:'Inter',sans-serif}
.block-container{max-width:1320px;padding-top:3.2rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:transparent}
.st-key-topbar{border-bottom:1px solid var(--line);margin-bottom:18px;gap:.4rem}
.st-key-topbar [data-testid="stRadio"],.st-key-topbar [data-testid="stElementContainer"]:has([data-testid="stRadio"]){width:100%}
.st-key-topbar [role="radiogroup"]{gap:2px;flex-wrap:wrap}
.st-key-topbar [role="radiogroup"] label{margin:0;padding:9px 12px;border-bottom:2px solid transparent}
.st-key-topbar [data-testid="stRadioOption"]>div>div:first-child:not([data-testid]){display:none}
.st-key-topbar [role="radiogroup"] label p{font-size:.8rem;letter-spacing:.04em;color:var(--muted);white-space:nowrap}
.st-key-topbar [role="radiogroup"] label:hover p{color:var(--ivory)}
.st-key-topbar [role="radiogroup"] label:has(input:checked){border-bottom-color:var(--gold);background:linear-gradient(0deg,rgba(200,164,93,.13),transparent)}
.st-key-topbar [role="radiogroup"] label:has(input:checked) p{color:var(--gold2);font-weight:600}
.sc-menu{min-height:74px}.sc-menu b{display:block;font:600 1.45rem 'Cormorant Garamond',serif;color:var(--ivory);margin-bottom:4px}
.sc-menu span{display:block;font:400 .8rem 'Inter',sans-serif;color:var(--muted)}
h1,h2,h3,h4{font-family:'Cormorant Garamond',serif!important;font-weight:600!important;color:var(--ivory)!important;letter-spacing:.005em}
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"]>button{border-radius:2px;border:1px solid rgba(200,164,93,.55);background:transparent;color:var(--gold2);font-size:.78rem;letter-spacing:.08em;text-transform:uppercase}
.stButton>button:hover,.stDownloadButton>button:hover,[data-testid="stFormSubmitButton"]>button:hover{background:var(--gold);color:#0a0c0f;border-color:var(--gold)}
.stButton>button:disabled{opacity:.35}
[data-testid="stForm"],[data-testid="stExpander"] details{border:1px solid var(--line);border-radius:3px;background:rgba(18,22,28,.6)}
[data-testid="stTabs"] button p{font-size:.76rem;letter-spacing:.12em;text-transform:uppercase}
[data-testid="stDataFrame"]{border:1px solid var(--line)}
.sc-brand b{display:inline-block;font:600 1.45rem 'Cormorant Garamond',serif;color:var(--ivory);margin-right:14px}
.sc-brand span{display:inline-block;font-size:.6rem;letter-spacing:.3em;color:var(--gold);text-transform:uppercase}
.sc-head{border-bottom:1px solid var(--line);padding:0 0 18px;margin-bottom:22px;position:relative}
.sc-head:after{content:"";position:absolute;left:0;bottom:-1px;width:72px;height:1px;background:var(--gold)}
.sc-kicker{font-size:.62rem;letter-spacing:.3em;text-transform:uppercase;color:var(--gold)}
.sc-title{font:600 clamp(2rem,3.6vw,2.9rem) 'Cormorant Garamond',serif;color:var(--ivory);line-height:1.1;margin:6px 0 4px}
.sc-sub{color:var(--muted);font-size:.86rem}
.sc-section{display:flex;align-items:center;gap:14px;margin:28px 0 12px;font-size:.64rem;letter-spacing:.28em;text-transform:uppercase;color:var(--gold)}
.sc-section:after{content:"";flex:1;height:1px;background:var(--line)}
.sc-kpis{display:flex;flex-wrap:wrap;gap:1px;margin-bottom:14px;background:var(--line);border:1px solid var(--line)}
.sc-kpi{flex:1 1 150px;background:var(--panel);padding:16px 18px}
.sc-kpi small{display:block;font-size:.58rem;letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.sc-kpi strong{display:block;font:600 2.05rem 'Cormorant Garamond',serif;color:var(--ivory);line-height:1.25}
.sc-head,.sc-kpis,.sc-cards,.sc-profile,.sc-note,.sc-list,.sc-bar,.sc-pitch,.sc-section,.sc-footer,.sc-brand span{font-family:'Inter',sans-serif}
.stApp [data-tag],.stApp [data-tag] *{color:#0a0c0f!important}
.sc-kpi em{font-style:normal;font-size:.7rem;color:var(--muted)}
.sc-cards{margin-bottom:14px;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.sc-card{background:linear-gradient(160deg,var(--panel2),var(--panel));border:1px solid var(--line);border-top:1px solid rgba(200,164,93,.55);padding:16px}
.sc-row{display:flex;gap:13px;align-items:center}
.sc-mono{width:44px;height:44px;flex:none;border:1px solid var(--gold);border-radius:50%;display:flex;align-items:center;justify-content:center;font:600 1.05rem 'Cormorant Garamond',serif;color:var(--gold2)}
.sc-name{font:600 1.18rem 'Cormorant Garamond',serif;color:var(--ivory);line-height:1.15}
.sc-meta{font-size:.72rem;color:var(--muted);margin-top:2px}
.sc-figures{display:flex;justify-content:space-between;margin:14px 0 10px;border-top:1px solid var(--line);padding-top:11px}
.sc-figures div{font-size:.55rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.sc-figures b{display:block;font:600 1.3rem 'Cormorant Garamond',serif;color:var(--ivory);letter-spacing:0}
.sc-badge{display:inline-block;padding:3px 9px;font-size:.58rem;letter-spacing:.16em;text-transform:uppercase;border:1px solid currentColor}
.sc-gold{color:var(--gold2)}.sc-green{color:var(--green)}.sc-grey{color:var(--muted)}.sc-amber{color:var(--amber)}.sc-red{color:var(--red)}
.sc-profile{display:flex;gap:22px;align-items:center;flex-wrap:wrap;background:linear-gradient(110deg,#1a1f27,#10141a 60%,#17140e);border:1px solid var(--line);padding:24px 28px;margin-bottom:12px}
.sc-profile .sc-mono{width:86px;height:86px;font-size:2rem}
.sc-profile .sc-name{font-size:2.3rem}
.sc-profile .sc-meta{font-size:.82rem;margin-bottom:9px}
.sc-note{border-left:2px solid var(--gold);padding:8px 14px;color:var(--muted);font-size:.8rem;background:rgba(200,164,93,.05);margin:8px 0}
.sc-list{list-style:none;padding:0;margin:0}
.sc-list li{border-bottom:1px solid var(--line);padding:9px 0;font-size:.84rem;color:var(--ivory);margin:0}
.sc-bar{display:grid;grid-template-columns:minmax(120px,1.3fr) 70px 3fr 44px;gap:12px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line);font-size:.8rem}
.sc-bar span{color:var(--muted)}.sc-bar b{color:var(--ivory);font-weight:500;text-align:right}
.sc-bar.wide{grid-template-columns:minmax(110px,1fr) minmax(130px,1.4fr) 2fr 44px}.sc-bar.wide b:first-of-type{text-align:left}
.sc-track{height:4px;background:#232a34}.sc-fill{height:4px;background:linear-gradient(90deg,#8d7440,var(--gold2))}
.sc-pitchbox{container-type:inline-size}
.sc-pitch{position:relative;width:100%;aspect-ratio:16/10.5;border:1px solid rgba(237,232,221,.2);background:repeating-linear-gradient(90deg,#0f1713 0 10%,#111b16 10% 20%)}
.sc-pitch i{position:absolute;border:1px solid rgba(237,232,221,.16);display:block}
.sc-slot{position:absolute;box-sizing:border-box;transform:translate(-50%,-50%);width:16%;background:rgba(10,12,15,.94);border:1px solid var(--line);border-top:2px solid var(--gold);padding:7px 9px}
.sc-slot h5{margin:0 0 3px;padding:0;font-size:.52rem;letter-spacing:.09em;text-transform:uppercase;color:var(--gold);font-family:'Inter',sans-serif}
.sc-slot div{display:flex;justify-content:space-between;gap:6px;font-size:.63rem;color:var(--ivory);white-space:nowrap}
.sc-slot div span:first-child{overflow:hidden;text-overflow:ellipsis}.sc-slot div span:last-child{color:var(--muted)}
.sc-footer{border-top:1px solid var(--line);margin-top:44px;padding-top:14px;font-size:.58rem;letter-spacing:.24em;text-transform:uppercase;color:#6c737e}
@container (max-width:880px){.sc-pitch{aspect-ratio:auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;padding:8px}.sc-pitch i{display:none}.sc-slot{position:static;transform:none;width:auto;min-width:0}}
/* last on purpose: the "font" shorthand above resets numeric variants */
.sc-title,.sc-profile .sc-name,.sc-kpi strong,.sc-figures b,.sc-name,.sc-mono,.sc-brand b{font-variant-numeric:lining-nums tabular-nums}
</style>"""


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def inject():
    html(CSS)


def initials(name):
    parts = [p for p in str(name or "").split() if p]
    return ((parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")) if parts else "?").upper()


def fmt(value, digits=0, suffix=""):
    return "—" if value is None else f"{value:.{digits}f}{suffix}"


def brand():
    html('<div class="sc-brand"><b>Scouting Intelligence</b><span>Red de captación</span></div>')


def menu_entry(title, text):
    html(f'<div class="sc-menu"><b>{escape(title)}</b><span>{escape(text)}</span></div>')


def header(kicker, title, subtitle=""):
    html(f'<div class="sc-head"><div class="sc-kicker">{escape(kicker)}</div><div class="sc-title">{escape(title)}</div><div class="sc-sub">{escape(subtitle)}</div></div>')


def section(title):
    html(f'<div class="sc-section">{escape(title)}</div>')


def note(text):
    html(f'<div class="sc-note">{escape(text)}</div>')


def kpis(items):
    """items: (label, value, hint)."""
    cells = "".join(f'<div class="sc-kpi"><small>{escape(str(a))}</small><strong>{escape(str(b))}</strong><em>{escape(str(c))}</em></div>' for a, b, c in items)
    html(f'<div class="sc-kpis">{cells}</div>')


def badge(priority):
    return f'<span class="sc-badge sc-{PRIORITY_TONE.get(priority, "grey")}">{escape(PRIORITY_LABELS.get(priority, "Monitorizar"))}</span>'


def meta_line(r):
    parts = [position_label(r.get("position")), r.get("team") or "Sin equipo", f'{r["age"]} años' if r.get("age") else None]
    return " · ".join(str(p) for p in parts if p)


def card_markup(r, figures, extra=""):
    body = "".join(f'<div>{escape(label)}<b>{escape(value)}</b></div>' for label, value in figures)
    return (f'<div class="sc-card"><div class="sc-row"><div class="sc-mono">{escape(initials(r["name"]))}</div>'
            f'<div><div class="sc-name">{escape(r["name"])}</div><div class="sc-meta">{escape(meta_line(r))}</div></div></div>'
            f'<div class="sc-figures">{body}</div>{extra or badge(r.get("priority"))}</div>')


def cards(records):
    markup = "".join(card_markup(r, [("Índice", fmt(r.get("index"), 2)), ("Minutos", fmt(r.get("minutes"))),
                                     ("G + A", fmt((r.get("goals") or 0) + (r.get("assists") or 0)) if r.get("goals") is not None else "—")])
                     for r in records)
    html(f'<div class="sc-cards">{markup}</div>')


def profile_header(r):
    foot = f'Pie: {r.get("foot")}' if r.get("foot") else None
    meta = " · ".join(p for p in (meta_line(r), r.get("competition"), foot, f'Rol: {r["role"]}' if r.get("role") else None) if p)
    html(f'<div class="sc-profile"><div class="sc-mono">{escape(initials(r["name"]))}</div><div><div class="sc-name">{escape(r["name"])}</div>'
         f'<div class="sc-meta">{escape(meta)}</div>{badge(r.get("priority"))}</div></div>')


def bullet_list(items, empty="Sin información registrada."):
    if not items:
        note(empty)
        return
    html('<ul class="sc-list">' + "".join(f"<li>{escape(str(i))}</li>" for i in items) + "</ul>")


def bars(rows, wide=False):
    """rows: (label, value text, 0-100 or None, right text). ``wide`` leaves room for names."""
    kind = "sc-bar wide" if wide else "sc-bar"
    markup = "".join(
        f'<div class="{kind}"><span>{escape(label)}</span><b>{escape(value)}</b><div class="sc-track">'
        f'<div class="sc-fill" style="width:{max(0, min(100, fill or 0)):.0f}%"></div></div><b>{escape(right)}</b></div>'
        for label, value, fill, right in rows)
    html(markup)


PITCH_SPOTS = {"POR": (8.4, 50), "DFC": (25.5, 50), "LI": (30, 17), "LD": (30, 83), "MCD": (42.5, 50),
               "MC": (57, 26), "MP": (66, 60), "EI": (80, 15), "ED": (80, 85), "DC": (91.4, 50)}
PITCH_LINES = ('<i style="left:50%;top:0;bottom:0;width:0"></i><i style="left:0;top:22%;width:14%;height:56%"></i>'
               '<i style="right:0;top:22%;width:14%;height:56%"></i><i style="left:42%;top:38%;width:16%;height:24%;border-radius:50%"></i>')


def pitch(slots):
    """slots: {position: [(name, value text)]}."""
    out = []
    for code, (x, y) in PITCH_SPOTS.items():
        rows = "".join(f'<div title="{escape(n)}"><span>{escape(n)}</span><span>{escape(v)}</span></div>' for n, v in slots.get(code, []))
        rows = rows or "<div><span>Sin candidatos</span><span></span></div>"
        out.append(f'<div class="sc-slot" style="left:{x}%;top:{y}%"><h5>{escape(position_label(code))}</h5>{rows}</div>')
    html(f'<div class="sc-pitchbox"><div class="sc-pitch">{PITCH_LINES}{"".join(out)}</div></div>')


def footer(updated):
    html(f'<div class="sc-footer">Scouting Intelligence · Documento de uso privado{" · Actualizado " + escape(updated) if updated else ""}</div>')
