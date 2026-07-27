"""
app.py — Europe's Transfer Market, 1992-2022
Interactive Streamlit dashboard (companion to analysis.ipynb)
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

from viz_style import apply_style, add_note, GREY, BLUE, ORANGE, VERMILLION, GREEN, SKY, PURPLE, INK

st.set_page_config(
    page_title="Europe's Transfer Market · 1992–2022",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

from pathlib import Path

# ---------------------------------------------------------------- data ----
DATA_PATH = Path(__file__).parent / "transfers_clean.parquet"

@st.cache_data
def load_data():
    df = pd.read_parquet(DATA_PATH)
    df["season_start_year"] = df["season_start_year"].astype(int)
    return df

df = load_data()

# --------------------------------------------------------- global styles --
st.markdown(
    """
    <style>
    .stMetric { background-color: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 10px; padding: 12px 16px; }
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] > div,
    div[data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] {
        color: #334155 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] > div {
        color: #0072B2 !important;
        font-size: 26px !important;
        font-weight: 700 !important;
    }
    h1, h2, h3, h4, h5 { color: #111111 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------- sidebar ----
st.sidebar.title("⚽ Filters")
st.sidebar.caption("Filters apply across every tab — explore a league, an era, or the whole market.")

leagues = sorted(df.league_name.unique().tolist())
sel_leagues = st.sidebar.multiselect("League(s)", leagues, default=leagues)

yr_min, yr_max = int(df.season_start_year.min()), int(df.season_start_year.max())
sel_years = st.sidebar.slider("Season range", yr_min, yr_max, (yr_min, yr_max))

sel_window = st.sidebar.multiselect("Transfer window", ["Summer", "Winter"], default=["Summer", "Winter"])

fee_only = st.sidebar.checkbox("Disclosed-fee transfers only (for € figures)", value=True,
                                help="≈81% of transfers have no disclosed fee (loans, free transfers, undisclosed). "
                                     "Turn this off to include transfer *volume* regardless of fee.")

st.sidebar.divider()
st.sidebar.markdown(
    "**About this data**  \n"
    "~177k Transfermarkt transfer records, 1992–2022, across 9 major European leagues. "
    "[Source](https://github.com/ewenme/transfers) · [Full analysis notebook](../notebook/analysis.html)"
)

# ------------------------------------------------------------- filtering --
mask = (
    df.league_name.isin(sel_leagues)
    & df.season_start_year.between(sel_years[0], sel_years[1])
    & df.transfer_period.isin(sel_window)
)
fdf = df[mask].copy()
fdf_fee = fdf[fdf.fee_type == "Fee disclosed"] if True else fdf  # disclosed-fee subset always available

# ------------------------------------------------------------- header -----
st.title("Europe's Transfer Market, 1992–2022")
st.caption("Interactive companion to the full analysis notebook · Data Visualization Final Project · Summer 2026")

# ------------------------------------------------------------- KPI row ----
in_fee = fdf_fee[fdf_fee.transfer_movement == "in"]
total_spend = in_fee.fee_eur_m.sum()
n_transfers = len(fdf)
n_disclosed = len(in_fee)
avg_fee = in_fee.fee_eur_m.mean() if len(in_fee) else np.nan
top_deal = in_fee.loc[in_fee.fee_eur_m.idxmax()] if len(in_fee) else None

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Disclosed Spend (€)", f"€{total_spend:,.0f}m")
k2.metric("Total Transfer Volume", f"{n_transfers:,}")
k3.metric("Average Disclosed Fee", f"€{avg_fee:,.1f}m" if pd.notna(avg_fee) else "—")
k4.metric("Record Single Deal",
          f"€{top_deal.fee_eur_m:,.0f}m" if top_deal is not None else "—",
          help=f"{top_deal.player_name} → {top_deal.club_name} ({top_deal.season})" if top_deal is not None else None)

st.divider()

# =================================================================== TABS
tab1, tab2, tab3, tab4 = st.tabs(["📈 Market Overview", "🏟️ Clubs", "🧑‍🤝‍🧑 Players & Positions", "🌍 Market Structure"])

# ------------------------------------------------------------ TAB 1 -------
with tab1:
    st.subheader("How has spending evolved across leagues?")
    left, right = st.columns([2.2, 1])

    with left:
        yearly = in_fee.groupby(["season_start_year", "league_name"], observed=True)["fee_eur_m"].sum().reset_index()
        if len(yearly):
            fig = go.Figure()
            top_league = (yearly.groupby("league_name", observed=True).fee_eur_m.sum().idxmax()
                          if len(yearly) else None)
            for lg in yearly.league_name.unique():
                d = yearly[yearly.league_name == lg].sort_values("season_start_year")
                is_hl = lg == top_league
                fig.add_trace(go.Scatter(x=d.season_start_year, y=d.fee_eur_m, mode="lines", name=lg,
                                          line=dict(color=BLUE if is_hl else GREY, width=3 if is_hl else 1.3),
                                          opacity=1 if is_hl else 0.5))
            apply_style(fig, f"Season-by-season transfer spend{' — ' + top_league + ' leads' if top_league else ''}",
                        "Total disclosed transfer spend per season, selected leagues", height=450, width=None,
                        x_title="Season start year", y_title="Spend (€m)")
            fig.update_layout(
                margin=dict(l=70, r=140, t=95, b=60),
                legend=dict(orientation="v", x=1.02, y=1, xanchor="left", yanchor="top", font=dict(size=11, color="#111111"))
            )
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No data for the current filter selection.")

    with right:
        st.markdown("#### Top 5 leagues by total spend")
        top5 = (in_fee.groupby("league_name", observed=True).fee_eur_m.sum()
                .sort_values(ascending=False).head(5))
        for lg, val in top5.items():
            st.markdown(f"**{lg}** — €{val:,.0f}m")
        st.markdown("")
        st.markdown("#### Blockbuster share (≥€20m deals)")
        if len(in_fee):
            blockbuster_share = in_fee.loc[in_fee.fee_eur_m >= 20, "fee_eur_m"].sum() / in_fee.fee_eur_m.sum() * 100
            st.metric("Share of total spend", f"{blockbuster_share:.1f}%")
        st.caption("Adjust the season range in the sidebar to see how this share has changed over time.")

# ------------------------------------------------------------ TAB 2 -------
with tab2:
    st.subheader("Which clubs buy, and which clubs sell?")

    n_clubs = st.slider("Clubs to show on each side (net spend leaderboard)", 5, 20, 10, key="netclubs")
    in_sum = fdf_fee[fdf_fee.transfer_movement == "in"].groupby("club_name", observed=True)["fee_eur_m"].sum()
    out_sum = fdf_fee[fdf_fee.transfer_movement == "out"].groupby("club_name", observed=True)["fee_eur_m"].sum()
    net = (in_sum.subtract(out_sum, fill_value=0)).sort_values()

    if len(net):
        combo = pd.concat([net.head(n_clubs), net.tail(n_clubs)]).drop_duplicates().reset_index()
        combo.columns = ["club_name", "net_spend"]
        combo = combo.sort_values("net_spend")
        colors = [VERMILLION if v < 0 else BLUE for v in combo.net_spend]
        max_abs = max(abs(combo.net_spend.min()), abs(combo.net_spend.max())) * 1.35

        fig2 = go.Figure(go.Bar(
            x=combo.net_spend, y=combo.club_name, orientation="h", marker_color=colors,
            text=[f"€{v:,.0f}m" for v in combo.net_spend], textposition="outside",
            cliponaxis=False, textfont=dict(color="#111111", size=12)
        ))
        apply_style(fig2, "Net transfer spend by club (fee in − fee out)", "Filtered to current sidebar selection",
                    height=max(420, 26 * len(combo)), width=None, x_title="Net spend (€m)", y_title="")
        fig2.update_xaxes(range=[-max_abs, max_abs])
        fig2.update_layout(margin=dict(l=160, r=80, t=90, b=60))
        fig2.add_vline(x=0, line_color="#4B5563", line_width=1.5)
        st.plotly_chart(fig2, width="stretch")
    else:
        st.info("No disclosed-fee transfers in the current filter selection.")

    st.markdown("#### Do big spenders also sell a lot? (club-season level)")
    club_season = fdf_fee.groupby(["club_name", "season", "transfer_movement"], observed=True)["fee_eur_m"].sum().reset_index()
    if len(club_season):
        piv = club_season.pivot_table(index=["club_name", "season"], columns="transfer_movement",
                                       values="fee_eur_m", fill_value=0).reset_index()
        piv = piv[(piv.get("in", 0) > 0) | (piv.get("out", 0) > 0)]
        if {"in", "out"}.issubset(piv.columns) and len(piv):
            fig3 = px.scatter(piv, x="in", y="out", opacity=0.5, hover_data=["club_name", "season"])
            fig3.update_traces(marker=dict(size=7, color=BLUE, line=dict(width=0.5, color="#004C75")))
            max_v = max(piv["in"].max(), piv["out"].max(), 1)
            fig3.add_trace(go.Scatter(x=[0, max_v], y=[0, max_v], mode="lines",
                                       line=dict(color=GREY, width=1.5, dash="dot"), showlegend=False))
            apply_style(fig3, "Club spend vs. sales, one dot per club-season", "", height=450, width=None,
                        x_title="Spend on incoming transfers (€m)", y_title="Revenue from outgoing transfers (€m)")
            st.plotly_chart(fig3, width="stretch")

# ------------------------------------------------------------ TAB 3 -------
with tab3:
    st.subheader("Age, position, and market value")

    pos_groups = ["Goalkeeper", "Defender", "Midfielder", "Attacker"]
    sel_positions = st.multiselect("Position group(s)", pos_groups, default=pos_groups)

    fee_age = fdf_fee[(fdf_fee.transfer_movement == "in") & fdf_fee.age.notna()
                       & fdf_fee.position_group.isin(sel_positions)]
    age_curve = fee_age.groupby(["position_group", "age"], observed=True)["fee_eur_m"].median().reset_index()
    age_curve = age_curve[(age_curve.age >= 17) & (age_curve.age <= 35)]

    group_colors = {"Attacker": ORANGE, "Midfielder": BLUE, "Defender": GREEN, "Goalkeeper": GREY}
    if len(age_curve):
        fig4 = go.Figure()
        for grp in sel_positions:
            d = age_curve[age_curve.position_group == grp].sort_values("age")
            if len(d):
                fig4.add_trace(go.Scatter(x=d.age, y=d.fee_eur_m, mode="lines", name=grp,
                                           line=dict(color=group_colors.get(grp, BLUE), width=3)))
        apply_style(fig4, "Median disclosed transfer fee by age", "Selected position groups, current filters",
                    height=430, width=None, x_title="Player age", y_title="Median fee (€m)")
        st.plotly_chart(fig4, width="stretch")
    else:
        st.info("No data for the current filter + position selection.")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Age distribution at transfer")
        age_df = fdf[(fdf.transfer_movement == "in") & fdf.age.notna() & fdf.position_group.isin(sel_positions)]
        if len(age_df):
            fig5 = px.box(age_df, x="position_group", y="age", category_orders={"position_group": pos_groups},
                          color="position_group", color_discrete_map=group_colors)
            apply_style(fig5, "", "", height=380, width=None, y_title="Age at transfer")
            fig5.update_layout(showlegend=False)
            st.plotly_chart(fig5, width="stretch")
    with right:
        st.markdown("#### Fee growth since the 1990s")
        early = fdf_fee[(fdf_fee.transfer_movement == "in") & fdf_fee.season_start_year.between(1994, 1998)]
        late = fdf_fee[(fdf_fee.transfer_movement == "in") & fdf_fee.season_start_year.between(2018, 2022)]
        if len(early) and len(late):
            ea = early.groupby("position_group", observed=True)["fee_eur_m"].mean()
            la = late.groupby("position_group", observed=True)["fee_eur_m"].mean()
            growth = (la / ea).reindex([p for p in pos_groups if p in sel_positions]).dropna().reset_index()
            growth.columns = ["position_group", "multiple"]
            if len(growth):
                fig6 = go.Figure(go.Bar(
                    x=growth.position_group, y=growth.multiple,
                    marker_color=[group_colors.get(p, BLUE) for p in growth.position_group],
                    text=[f"×{v:.1f}" for v in growth.multiple], textposition="outside",
                    cliponaxis=False, textfont=dict(color="#111111", size=12)
                ))
                apply_style(fig6, "", "1994–98 vs 2018–22 average fee", height=380, width=None, y_title="Growth (×)")
                fig6.update_yaxes(range=[0, growth.multiple.max() * 1.25])
                st.plotly_chart(fig6, width="stretch")
        else:
            st.caption("Not enough data in both eras for the current filters.")

# ------------------------------------------------------------ TAB 4 -------
with tab4:
    st.subheader("How the market itself has changed")

    st.markdown("#### Loan reliance by league and era")
    loanish = fdf.copy()
    loanish = loanish[loanish.transfer_movement == "in"]
    loanish["is_loan"] = loanish.fee_type == "Loan"
    loanish["period"] = pd.cut(loanish.season_start_year, bins=[1991, 1999, 2006, 2013, 2022],
                                labels=["1992–99", "2000–06", "2007–13", "2014–22"])
    heat = loanish.groupby(["league_name", "period"], observed=True)["is_loan"].mean().reset_index()
    heat["pct"] = heat.is_loan * 100
    if len(heat):
        pivot = heat.pivot(index="league_name", columns="period", values="pct")
        fig7 = go.Figure(go.Heatmap(
            z=pivot.values, x=[str(c) for c in pivot.columns], y=pivot.index,
            colorscale=[[0, "#F8FAFC"], [1, BLUE]],
            text=[[f"{v:.0f}%" if pd.notna(v) else "" for v in row] for row in pivot.values],
            texttemplate="%{text}", textfont=dict(size=12, color="#111111"),
            colorbar=dict(title="% loans", tickfont=dict(color="#111111", size=11)),
        ))
        apply_style(fig7, "", "Share of incoming transfers that are loans", height=380, width=None, ygrid=False)
        st.plotly_chart(fig7, width="stretch")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Spending concentration (top-5 clubs)")
        def top5_share(g):
            ct = g.groupby("club_name", observed=True)["fee_eur_m"].sum().sort_values(ascending=False)
            return ct.head(5).sum() / ct.sum() * 100 if ct.sum() else np.nan
        conc = in_fee.copy()
        conc["period"] = pd.cut(conc.season_start_year, bins=[1991, 2001, 2011, 2022],
                                 labels=["1992–2001", "2002–2011", "2012–2022"])
        if len(conc):
            cs = conc.groupby(["league_name", "period"], observed=True).apply(top5_share, include_groups=False).reset_index(name="share")
            fig8 = px.bar(cs, x="league_name", y="share", color="period", barmode="group",
                          color_discrete_sequence=[GREY, SKY, BLUE])
            apply_style(fig8, "", "Top-5 club share of league spend", height=400, width=None, y_title="Share (%)")
            fig8.update_xaxes(tickangle=-30)
            fig8.update_layout(
                margin=dict(l=60, r=30, t=75, b=95),
                legend=dict(orientation="h", yanchor="top", y=-0.36, xanchor="left", x=0, font=dict(size=11, color="#111111"))
            )
            st.plotly_chart(fig8, width="stretch")
    with right:
        st.markdown("#### Net transfer spend by country")
        country_in = in_fee.groupby("country", observed=True)["fee_eur_m"].sum()
        country_out = fdf_fee[fdf_fee.transfer_movement == "out"].groupby("country", observed=True)["fee_eur_m"].sum()
        country_net = (country_in.subtract(country_out, fill_value=0)).sort_values()
        if len(country_net):
            c_max = max(abs(country_net.min()), abs(country_net.max())) * 1.35
            fig9 = go.Figure(go.Bar(
                x=country_net.values, y=country_net.index, orientation="h",
                marker_color=[VERMILLION if v < 0 else BLUE for v in country_net.values],
                text=[f"€{v:,.0f}m" for v in country_net.values], textposition="outside",
                cliponaxis=False, textfont=dict(color="#111111", size=12)
            ))
            apply_style(fig9, "", "Fee in − fee out, by league country", height=380, width=None, x_title="Net spend (€m)")
            fig9.update_xaxes(range=[-c_max, c_max])
            fig9.update_layout(margin=dict(l=140, r=80, t=60, b=60))
            fig9.add_vline(x=0, line_color="#4B5563", line_width=1.5)
            st.plotly_chart(fig9, width="stretch")

st.divider()
st.caption(
    "Built with Plotly + Streamlit · Data: Transfermarkt via github.com/ewenme/transfers · "
    "Full write-up and all 12 analytical questions are in the companion Jupyter notebook."
)
