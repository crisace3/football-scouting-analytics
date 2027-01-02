"""Aspecto de la app de clubes."""
from html import escape

import streamlit as st

NAVY = "#0B1726"
GREEN = "#0F7A52"
MUTED = "#5B6677"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="st-"]:not([data-testid="stIconMaterial"]) {{ font-family: 'Manrope', sans-serif; }}
[data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
[data-testid="stHeader"] {{ background: {NAVY}; }}
[data-testid="stHeader"] a, [data-testid="stHeader"] a *, [data-testid="stHeader"] button, [data-testid="stHeader"] button *,
[data-testid="stHeader"] [data-testid="stTopNavSection"], [data-testid="stHeader"] [data-testid="stTopNavSection"] * {{ color: #fff !important; font-weight: 600; }}
[data-testid="stMarkdownContainer"] {{ margin-bottom: 0; }}
.block-container {{ padding: 4.4rem 2rem 1.5rem; max-width: 1500px; }}
[data-testid="stVerticalBlock"] {{ gap: .7rem; }}
.club-bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 14px; background: #fff; border: 1px solid #e3e7ee;
  border-radius: 14px; padding: 10px 18px; }}
.crest {{ width: 46px; height: 46px; border-radius: 12px; background: {NAVY}; color: #7ff0bd; display: flex;
  align-items: center; justify-content: center; font-weight: 800; letter-spacing: .04em; }}
.club-name {{ font-size: 20px; font-weight: 800; line-height: 1.2; }}
.sub {{ font-size: 12px; color: {MUTED}; }}
.title {{ font-size: 22px; font-weight: 800; letter-spacing: -.01em; margin: 0; }}
.section {{ font-size: 12px; font-weight: 800; color: {MUTED}; text-transform: uppercase; letter-spacing: .08em; margin-top: 4px; }}
.tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(80px, 1fr)); gap: 8px; }}
.tile {{ background: #e9f5ef; border-left: 4px solid {GREEN}; border-radius: 10px; padding: 8px 12px; }}
.tile b {{ font-size: 22px; font-weight: 800; display: block; line-height: 1.2; color: {NAVY}; }}
.tile span {{ font-size: 11px; color: {MUTED}; }}
.match {{ background: {NAVY}; color: #fff; border-radius: 16px; padding: 18px 20px; }}
.match .team {{ color: #7ff0bd; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: .08em; }}
.match .rival {{ font-size: 22px; font-weight: 800; margin: 4px 0; }}
.match .when {{ font-size: 13px; color: #c5cfdd; }}
.attrs {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px 16px; }}
.attr {{ font-size: 12px; }}
.attr div.row {{ display: flex; justify-content: space-between; gap: 6px; }}
.track {{ height: 6px; background: #e7eaf0; border-radius: 3px; }}
.track i {{ display: block; height: 6px; border-radius: 3px; }}
.chip {{ display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; margin: 0 6px 6px 0; }}
.chip.good {{ background: #e2f4ea; color: #0b5c3d; }}
.chip.bad {{ background: #fbe6e6; color: #8f1d1d; }}
/* tarjetas blancas */
[class*="st-key-card"] {{ background: #fff; border-radius: 16px; box-shadow: 0 2px 10px rgba(11,23,38,.07); }}
/* botones de cabecera */
.st-key-logout button {{ background: #c62828; border-color: #c62828; color: #fff; font-weight: 700; }}
.st-key-logout button:hover {{ background: #a51f1f; border-color: #a51f1f; color: #fff; }}
/* tarjetas de equipo */
[class*="st-key-card_team"] {{ padding: 8px; gap: 2px; }}
.team-head {{ border-radius: 12px; padding: 8px 12px; color: #fff; }}
.team-head.juvenil {{ background: linear-gradient(135deg, {NAVY}, #173152); }}
.team-head.cadete {{ background: linear-gradient(135deg, #0b3b33, #0f5a48); }}
.team-head.infantil {{ background: linear-gradient(135deg, #0f6b47, #12935f); }}
.team-head .name {{ font-size: 18px; font-weight: 800; }}
.team-head .nums {{ display: flex; flex-wrap: wrap; gap: 0 10px; margin-top: 2px; font-size: 11px; color: #cfe9dd; }}
.team-head .nums b {{ font-size: 16px; color: #fff; margin-right: 3px; }}
.team-head .best {{ margin-top: 2px; font-size: 12px; color: #7ff0bd; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
/* clasificaciones y listas */
.rank {{ display: flex; align-items: center; gap: 10px; background: #fff; border-radius: 12px; padding: 7px 12px;
  margin-bottom: 6px; box-shadow: 0 1px 5px rgba(11,23,38,.07); }}
.rank .pos {{ width: 26px; height: 26px; flex: none; border-radius: 50%; background: #e9eef4; display: flex; align-items: center;
  justify-content: center; font-size: 12px; font-weight: 800; }}
.rank.top .pos {{ background: {GREEN}; color: #fff; }}
.rank .who {{ flex: 1; min-width: 0; font-size: 13px; font-weight: 700; }}
.rank .who .track {{ margin-top: 3px; }}
.rank .who small {{ color: {MUTED}; font-weight: 500; }}
.rank .num {{ text-align: center; min-width: 38px; font-size: 10px; color: {MUTED}; }}
.rank .num b {{ display: block; font-size: 18px; color: {NAVY}; }}
/* plantilla */
[class*="st-key-grid"] [data-testid="stVerticalBlock"] {{ gap: 6px; }}
[class*="st-key-pl_"] button {{ justify-content: flex-start; text-align: left; background: #fff; border: 1px solid #e3e7ee;
  border-left: 5px solid {GREEN}; border-radius: 12px; padding: 5px 12px; min-height: 50px; }}
[class*="st-key-pl_"] button div {{ width: 100%; justify-content: flex-start; text-align: left; }}
[class*="st-key-pl_"] [data-testid="stBaseButton-primary"] .stMarkdownBadge {{ background: {GREEN} !important; }}
[class*="st-key-pl_"] button p {{ text-align: left; font-size: 13px; line-height: 1.35; }}
[class*="st-key-pl_"] [data-testid="stBaseButton-primary"] {{ background: {NAVY}; border-color: {NAVY}; border-left-color: #7ff0bd; }}
[class*="st-key-pl_"] [data-testid="stBaseButton-primary"] * {{ color: #fff !important; }}
/* ficha */
.player-head {{ display: flex; align-items: center; gap: 12px; background: {NAVY}; color: #fff; border-radius: 12px; padding: 10px 14px; }}
.player-head .dorsal {{ width: 44px; height: 44px; flex: none; border-radius: 12px; background: {GREEN}; display: flex;
  align-items: center; justify-content: center; font-size: 20px; font-weight: 800; }}
.player-head .name {{ font-size: 20px; font-weight: 800; line-height: 1.2; }}
.player-head .sub {{ color: #b9c6d8; }}
.game {{ display: grid; grid-template-columns: 34px 1fr auto auto; align-items: center; gap: 8px; padding: 5px 8px;
  border-radius: 8px; font-size: 12px; background: #f3f6f9; margin-bottom: 4px; }}
.game .j {{ font-weight: 800; color: {MUTED}; }}
.badge {{ padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; white-space: nowrap; }}
.badge.titular {{ background: {GREEN}; color: #fff; }}
.badge.suplente {{ background: #fdf0c8; color: #7a5b00; }}
.badge.no {{ background: #e4e8ee; color: {MUTED}; }}
/* partidos */
.fixtures {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }}
.fixture {{ background: #fff; border-radius: 16px; overflow: hidden; box-shadow: 0 2px 10px rgba(11,23,38,.08); }}
.fixture .head {{ display: flex; justify-content: space-between; padding: 8px 14px; color: #fff; font-size: 12px; font-weight: 800; }}
.fixture.home .head {{ background: {GREEN}; }}
.fixture.away .head {{ background: {NAVY}; }}
.fixture .body {{ padding: 10px 14px; font-size: 13px; }}
.fixture .rival {{ font-size: 19px; font-weight: 800; }}
.fixture a {{ display: inline-block; margin-top: 8px; color: {GREEN}; font-weight: 700; text-decoration: none; }}
/* campo del planificador */
.st-key-pitch {{ border-radius: 18px; padding: 14px 12px; border: 3px solid rgba(255,255,255,.75);
  background: repeating-linear-gradient(180deg, #13744c 0 70px, #0f6b47 70px 140px); }}
[class*="st-key-slot_"] {{ background: rgba(11,23,38,.88); border-radius: 12px; padding: 6px 8px 8px; gap: 4px; }}
.slot-name {{ color: #7ff0bd; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: .08em; text-align: center; }}
[class*="st-key-slot_"] [role="group"] {{ min-height: 28px; height: 28px; background: #fff; }}
[class*="st-key-slot_"] input {{ font-size: 12px; padding-top: 0; padding-bottom: 0; }}
.st-key-pitch {{ gap: 8px; }}
[class*="st-key-slot_"] {{ gap: 3px; padding: 4px 8px 6px; }}
.tiles.line {{ display: flex; flex-wrap: wrap; }}
.tiles.line .tile {{ display: flex; align-items: baseline; gap: 6px; padding: 3px 12px; }}
.tiles.line .tile b {{ font-size: 16px; }}
[data-testid="stBaseButton-tertiary"] p {{ font-size: 12px; color: {MUTED}; }}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def crest(name):
    return escape("".join(word[0] for word in name.split())[:3].upper())


def color(value):
    if value <= 2:
        return "#8f1d1d"
    if value <= 4:
        return "#d9686b"
    if value <= 6:
        return "#c99a0c"
    return "#3f9b62" if value <= 9 else "#1f6b34"


def tiles(items, line=False):
    return f'<div class="tiles{" line" if line else ""}">' + "".join(
        f'<div class="tile"><b>{value}</b><span>{escape(label)}</span></div>' for label, value in items) + "</div>"
