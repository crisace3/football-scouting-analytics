"""Plotly figures sharing one visual language."""
import textwrap

import plotly.graph_objects as go

GOLD, IVORY, MUTED, LINE = "#c8a45d", "#ede8dd", "#8d95a1", "#262d37"
SERIES = ["#c8a45d", "#7fa7c9", "#66b395", "#c4796f"]


def _base(fig, height):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color=IVORY, size=12),
                      margin=dict(l=50, r=50, t=30, b=40),
                      legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
                      hoverlabel=dict(bgcolor="#171c24", bordercolor=GOLD, font_color=IVORY))
    return fig


def _wrap(label, width=16):
    """Break long axis names so the radar does not clip them."""
    return "<br>".join(textwrap.wrap(str(label), width, break_long_words=False)) or str(label)


def radar(axes, series, maximum, height=390):
    """series: [(name, [values aligned with axes])]. Missing values are drawn at zero."""
    axes = [_wrap(a) for a in axes]
    fig = go.Figure()
    for i, (name, values) in enumerate(series):
        color = SERIES[i % len(SERIES)]
        shown = [v or 0 for v in values]
        fig.add_trace(go.Scatterpolar(r=shown + shown[:1], theta=list(axes) + list(axes)[:1], name=name,
                                      line=dict(color=color, width=2), fill="toself",
                                      fillcolor="rgba({},{},{},.12)".format(*(int(color[j:j + 2], 16) for j in (1, 3, 5)))))
    fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)",
                                 radialaxis=dict(range=[0, maximum], gridcolor=LINE, tickfont=dict(size=9, color=MUTED), linecolor=LINE),
                                 angularaxis=dict(gridcolor=LINE, linecolor=LINE, tickfont=dict(size=10))),
                      showlegend=len(series) > 1)
    _base(fig, height)
    fig.update_layout(margin=dict(l=90, r=90))
    return fig


def scatter(rows, x_label, y_label, x_mid, y_mid, labelled=8):
    """rows: dicts with x, y, name, hover. Labels the players furthest up both axes."""
    xs, ys = [r["x"] for r in rows], [r["y"] for r in rows]
    span = lambda v, values: (v - min(values)) / ((max(values) - min(values)) or 1)
    top = {r["name"] for r in sorted(rows, key=lambda r: span(r["x"], xs) + span(r["y"], ys), reverse=True)[:labelled]}
    fig = go.Figure(go.Scatter(
        x=xs, y=ys, mode="markers+text", text=[r["name"] if r["name"] in top else "" for r in rows],
        textposition="top center", textfont=dict(size=10, color=IVORY), customdata=[r["hover"] for r in rows],
        hovertemplate="%{customdata}<extra></extra>",
        marker=dict(size=10, color=[GOLD if r["name"] in top else "rgba(141,149,161,.55)" for r in rows],
                    line=dict(width=1, color="#0a0c0f"))))
    fig.add_vline(x=x_mid, line=dict(color=LINE, dash="dot"))
    fig.add_hline(y=y_mid, line=dict(color=LINE, dash="dot"))
    fig.update_xaxes(title=x_label, gridcolor="rgba(38,45,55,.5)", zeroline=False)
    fig.update_yaxes(title=y_label, gridcolor="rgba(38,45,55,.5)", zeroline=False)
    return _base(fig, 560)


def hbar(labels, values, height=320):
    fig = go.Figure(go.Bar(x=values, y=labels, orientation="h", marker_color=GOLD, text=values, textposition="outside",
                           cliponaxis=False, hovertemplate="%{y}: %{x}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", automargin=True)
    fig.update_xaxes(visible=False)
    fig.update_layout(bargap=.45)
    return _base(fig, height)
