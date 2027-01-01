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
.tile {{ background: #f4f6fa; border-radius: 10px; padding: 8px 12px; }}
.tile b {{ font-size: 22px; font-weight: 800; display: block; line-height: 1.2; }}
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


def tiles(items):
    return '<div class="tiles">' + "".join(
        f'<div class="tile"><b>{value}</b><span>{escape(label)}</span></div>' for label, value in items) + "</div>"
