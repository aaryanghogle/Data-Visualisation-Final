"""
viz_style.py
------------
Shared visual language for the whole project (notebook + Streamlit dashboard),
so every chart looks like it belongs to the same story.

Design rules applied everywhere:
  - Okabe-Ito colorblind-safe palette (CVD-safe throughout)
  - Muted grey for context, one highlight colour for the focal series
  - White background, minimal gridlines, no chart-junk
  - High contrast crisp black fonts (#111111) for all axis titles & labels
"""

import plotly.graph_objects as go

# --- Okabe-Ito colorblind-safe palette ---------------------------------
GREY = "#767D85"          # darker grey for better contrast
BLUE = "#0072B2"          # primary highlight
ORANGE = "#E69F00"
VERMILLION = "#D55E00"
GREEN = "#009E73"
SKY = "#56B4E9"
YELLOW = "#F0E442"
PURPLE = "#CC79A7"
INK = "#111111"           # crisp black text for 100% legibility

PALETTE = [BLUE, ORANGE, GREEN, VERMILLION, SKY, PURPLE, YELLOW]

FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def base_layout(title: str, subtitle: str = "", height: int = 480, width: int = None):
    """Return a Plotly layout dict implementing house style with high contrast and clean non-overlapping spacing."""
    full_title = f"<b>{title}</b>"
    if subtitle:
        full_title += f"<br><span style='font-size:13px;color:#4B5563;font-weight:normal'>{subtitle}</span>"
    
    layout = dict(
        title=dict(
            text=full_title,
            x=0.01,
            y=0.98,
            xanchor="left",
            yanchor="top",
            font=dict(size=17, color=INK, family=FONT_FAMILY)
        ),
        font=dict(family=FONT_FAMILY, size=13, color=INK),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        height=height,
        margin=dict(l=70, r=50, t=95, b=75),
        legend=dict(
            orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0,
            font=dict(size=11, color=INK, family=FONT_FAMILY),
            bgcolor="rgba(255,255,255,0)"
        ),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, font_family=FONT_FAMILY, font_color=INK),
    )
    if width is not None:
        layout["width"] = width
    return layout


def style_axes(fig, xgrid=False, ygrid=True, x_title="", y_title=""):
    fig.update_xaxes(
        showgrid=xgrid, gridcolor="#E5E7EB", zeroline=False,
        showline=True, linecolor="#4B5563", linewidth=1.2,
        title=dict(text=x_title, font=dict(size=13, color=INK, family=FONT_FAMILY)),
        tickfont=dict(size=12, color=INK, family=FONT_FAMILY),
    )
    fig.update_yaxes(
        showgrid=ygrid, gridcolor="#E5E7EB", zeroline=False,
        showline=False, linecolor="#4B5563",
        title=dict(text=y_title, font=dict(size=13, color=INK, family=FONT_FAMILY)),
        tickfont=dict(size=12, color=INK, family=FONT_FAMILY),
    )
    return fig


def apply_style(fig: go.Figure, title: str, subtitle: str = "", x_title: str = "",
                 y_title: str = "", height: int = 480, width: int = None,
                 xgrid: bool = False, ygrid: bool = True) -> go.Figure:
    fig.update_layout(**base_layout(title, subtitle, height, width))
    style_axes(fig, xgrid=xgrid, ygrid=ygrid, x_title=x_title, y_title=y_title)
    return fig


def add_note(fig: go.Figure, text: str, x=1, y=-0.16, align="right"):
    """Small source/definition note in the bottom corner."""
    fig.add_annotation(
        text=text, xref="paper", yref="paper", x=x, y=y,
        showarrow=False, font=dict(size=11, color="#4B5563", family=FONT_FAMILY),
        align=align, xanchor="right" if align == "right" else "left",
    )
    return fig

