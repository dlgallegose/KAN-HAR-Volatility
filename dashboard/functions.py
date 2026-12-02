"""
functions.py -- KAN vs HAR volatility dashboard

Helpers that index.qmd imports, kept here so each chart cell stays short.
Same habit as the course labs: one docstring per reused function, and a
quick assert-based sanity check after each function on a case whose right
answer is known before the function touches the project data.

Inputs:  the CSV files in data/, written by code/export_dashboard_data.py.
Outputs: plotly figures and pandas tables shown by index.qmd.

index.qmd imports them with:

    from functions import load_data, market_dropdown_figure, qlike_table, ...
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

DATA_DIR = Path(__file__).parent / "data"

MARKETS = {"ES": "E-mini S&P 500", "GC": "Gold", "CL": "Crude oil", "NG": "Natural gas", "C": "Corn"}
SHORT = {"ES": "E-mini", "GC": "Gold", "CL": "Crude oil", "NG": "Nat. gas", "C": "Corn"}
MODELS = ["LeanKAN", "MLP twin", "Lev. HAR", "HAR", "GARCH"]

# Chart colors follow the paper's figures: blue is the KAN, orange the MLP twin, near-black leverage HAR,
# gray the realized outcome, and one fixed color per market. BLUE keeps its name so the chart cells read the same.
INK, MUTED, RULE, GRID = "#15191d", "#5a6168", "#d6d9d2", "#e9ebe7"
BLUE, ORANGE, TEAL, GRAY = "#2166ac", "#e07b39", "#7a5195", "#a3a8ad"
BLACK, SOFT, BAND = "#1d1f22", "#9ec3e6", "#eceee9"
UNBOUNDED, RIVAL = "#6b7785", "#cdd1d6"
MARKET_COLORS = {"ES": "#2f6eb5", "GC": "#e0803c", "CL": "#3a9a5b", "NG": "#c99a1e", "C": "#8a5fb8"}
# One y scale for every market and for data and forecasts, so the charts compare at a glance.
LOGRV_RANGE = [-3.2, 7.8]
FONT = "IBM Plex Sans, system-ui, -apple-system, Segoe UI, sans-serif"


def load_data():
    """Read every dashboard CSV from data/ into a dict of DataFrames.

    Returns
    -------
    dict
        Keys: rv, logrv, returns (weekly series, one column per market),
        summary, properties, forecasts, q1, resid, q2, q3_crypto, q3_futures.
    """
    def weekly(name):
        return pd.read_csv(DATA_DIR / name, index_col="week", parse_dates=True)

    return {
        "rv": weekly("rv_weekly.csv"),
        "logrv": weekly("logrv_weekly.csv"),
        "returns": weekly("returns_weekly.csv"),
        "summary": pd.read_csv(DATA_DIR / "logrv_summary.csv"),
        "properties": pd.read_csv(DATA_DIR / "logrv_properties.csv"),
        "forecasts": pd.read_csv(DATA_DIR / "forecasts_weekly.csv", parse_dates=["week"]),
        "q1": pd.read_csv(DATA_DIR / "q1_accuracy.csv"),
        "resid": pd.read_csv(DATA_DIR / "q1_residual_test.csv"),
        "q2": pd.read_csv(DATA_DIR / "q2_warning.csv"),
        "q3_crypto": pd.read_csv(DATA_DIR / "q3_blowups_crypto.csv"),
        "q3_futures": pd.read_csv(DATA_DIR / "q3_blowups_futures.csv"),
    }


def style(fig, height=None, ytitle="", xtitle="", legend=True):
    """Apply the dashboard look to a plotly figure: Plex Sans, white card, recessive grid, legend on top."""
    fig.update_layout(
        template="plotly_white",
        font=dict(family=FONT, size=12, color=INK),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        margin=dict(l=56, r=16, t=48, b=40),
        hovermode="x unified",
        hoverlabel=dict(font=dict(family=FONT, size=12), bgcolor="#ffffff", bordercolor=RULE),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.03, x=1, xanchor="right", font=dict(size=11.5)),
    )
    if height:
        fig.update_layout(height=height)
    fig.update_xaxes(title=xtitle, showgrid=False, linecolor=RULE, ticks="outside", tickcolor=RULE,
                     tickfont=dict(color=MUTED))
    fig.update_yaxes(title=ytitle, gridcolor=GRID, zeroline=False, linecolor=RULE, tickfont=dict(color=MUTED))
    return fig


def market_dropdown_figure(traces_by_market, ytitle, xtitle="", first="ES", log_y=False, yrange=None):
    """One figure with a market menu: each market owns a group of traces, and the menu shows one group at a time.

    Parameters
    ----------
    traces_by_market : dict
        Market code -> list of plotly traces for that market.
    ytitle, xtitle : str
        Axis titles.
    first : str, default "ES"
        Market shown when the page opens.
    log_y : bool, default False
        Log scale on the y axis.
    yrange : list, optional
        Fixed y range shared by every market (log10 units when log_y), so switching markets keeps the scale.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    fig = go.Figure()
    owner = []
    for m, traces in traces_by_market.items():
        for t in traces:
            # A trace marked "hidden" starts switched off in the legend; every other market's traces are off.
            t.visible = ("legendonly" if t.meta == "hidden" else True) if m == first else False
            fig.add_trace(t)
            owner.append(m)
    buttons = []
    for m in traces_by_market:
        vis = []
        for tr, o in zip(fig.data, owner):
            if o != m:
                vis.append(False)
            else:
                vis.append("legendonly" if getattr(tr, "meta", None) == "hidden" else True)
        buttons.append(dict(label=SHORT.get(m, m), method="update", args=[{"visible": vis}]))
    fig.update_layout(updatemenus=[dict(
        type="buttons", buttons=buttons, direction="right", x=0, xanchor="left", y=1.03, yanchor="bottom",
        pad=dict(t=0, b=0, l=0, r=0), active=list(traces_by_market).index(first), showactive=True,
        bgcolor="#ffffff", bordercolor=RULE, font=dict(size=11.5, color=INK))])
    style(fig, ytitle=ytitle, xtitle=xtitle)
    if log_y:
        ticks = [0.05, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1000]
        fig.update_yaxes(type="log", tickvals=ticks, ticktext=[f"{t:g}" for t in ticks])
    if yrange is not None:
        fig.update_yaxes(range=yrange, autorange=False)
    return fig


def line(x, y, name, color, width=2.0, hidden=False, dash=None):
    """A thin plotly line trace. hidden=True starts it switched off in the legend (click to show)."""
    return go.Scatter(x=x, y=y, name=name, mode="lines", line=dict(color=color, width=width, dash=dash),
                      visible="legendonly" if hidden else None, meta="hidden" if hidden else None,
                      hovertemplate="%{y:.2f}")


def qlike_table(q1, sample="all"):
    """Mean QLIKE per market and model for one sample, with the lowest loss per market marked.

    QLIKE is RV/h - log(RV/h) - 1, so lower is better. Returns a DataFrame with one row per market,
    the five models as columns and a 'Best' column naming the lowest.
    """
    d = q1[q1["sample"] == sample].set_index("market").loc[list(MARKETS)]
    t = d[MODELS].copy()
    t.index = [MARKETS[m] for m in t.index]
    t["Best"] = t[MODELS].idxmin(axis=1)
    return t


# --- Quick sanity check -----------------------------------------------------
# A toy table where the right answer is known: model B has the lowest loss in
# market ES and model A in market GC. qlike_table must name them.
_toy = pd.DataFrame({"market": ["ES", "GC", "CL", "NG", "C"], "sample": "all",
                     "LeanKAN": [0.3, 0.1, 0.2, 0.2, 0.2], "MLP twin": [0.4, 0.2, 0.2, 0.2, 0.2],
                     "Lev. HAR": [0.2, 0.3, 0.1, 0.1, 0.1], "HAR": [0.5, 0.5, 0.5, 0.5, 0.5],
                     "GARCH": [0.6, 0.6, 0.6, 0.6, 0.6]})
_toy_best = qlike_table(_toy)["Best"]
assert _toy_best["E-mini S&P 500"] == "Lev. HAR", "qlike_table picked the wrong best model"
assert _toy_best["Gold"] == "LeanKAN", "qlike_table picked the wrong best model"


def blowup_counts(df):
    """Total blow-up days per model, summed over coins or markets and windows."""
    return df.groupby("model")["blowup_days"].sum().astype(int)


# --- Quick sanity check -----------------------------------------------------
_toy_b = pd.DataFrame({"model": ["A", "A", "B"], "blowup_days": [2, 3, 0]})
assert blowup_counts(_toy_b).to_dict() == {"A": 5, "B": 0}, "blowup_counts summed wrong"


def fmt(x, nd=3):
    """Format a number for a table cell; very small p-values in scientific notation."""
    if pd.isna(x):
        return ""
    if isinstance(x, (int, np.integer)):
        return f"{x:,}"
    if abs(x) < 10 ** (-nd) and x != 0:
        return f"{x:.1e}"
    return f"{x:.{nd}f}"
