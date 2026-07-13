"""
Dealer Pricing Intelligence — a BI Analyst portfolio demo built to
demonstrate dealer-facing pricing/inventory analytics workflows.

This app is intentionally structured to mirror the job's actual workflow:
a dealer brings a vague question, a BI analyst turns it into requirements,
documents the data model, and ships a dashboard the dealer can act on.

Data is fully synthetic (see data_gen.py) -- no real dealer data is used.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from data_gen import generate_inventory

st.set_page_config(
    page_title="Dealer Pricing Intelligence | BI Demo",
    page_icon="🚗",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Light styling
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fb;
        border: 1px solid #e6e8eb;
        border-radius: 10px;
        padding: 14px 18px;
    }
    .req-box, .req-box * {
        background-color: #f0f4fa;
        color: #1a1a1a !important;
    }
    .req-box {
        border-left: 4px solid #2563eb;
        padding: 14px 18px;
        border-radius: 6px;
        margin-bottom: 10px;
    }
    .quote-box, .quote-box * {
        background-color: #fff8e6;
        color: #1a1a1a !important;
    }
    .quote-box {
        border-left: 4px solid #e0a800;
        padding: 14px 18px;
        border-radius: 6px;
        font-style: italic;
        margin-bottom: 14px;
    }
    .badge-over { color: #b42318; font-weight: 600; }
    .badge-under { color: #067647; font-weight: 600; }
    .badge-market { color: #475467; font-weight: 600; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    return generate_inventory(n=650, seed=42)


df = load_data()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🚗 Dealer Pricing Intelligence")
st.caption(
    "A BI Analyst portfolio demo — simulated dealer inventory data, "
    "no real dealer information."
)

tab_ask, tab_dict, tab_dash, tab_ai = st.tabs([
    "1️⃣ The Ask → Requirements",
    "2️⃣ Data Dictionary",
    "3️⃣ Live Dashboard",
    "4️⃣ How I Used AI to Build This",
])

# ---------------------------------------------------------------------------
# TAB 2 — Data Dictionary
# ---------------------------------------------------------------------------
with tab_dict:
    st.header("Data sources & business logic")
    st.write(
        "Documenting this is its own job responsibility, not an afterthought — so the GM's "
        "team, and any analyst who inherits this report, understands exactly what each number means "
        "and where it comes from."
    )

    st.markdown("#### Source")
    st.markdown(
        "- **Table:** `inventory_snapshot` (simulated stand-in for a dealer inventory "
        "management platform's unit-level feed)\n"
        "- **Grain:** one row per VIN, refreshed daily as of the snapshot date\n"
        "- **Population:** used vehicles currently in stock or sold within the trailing period"
    )

    st.markdown("#### Field definitions")
    dict_df = pd.DataFrame([
        ("vin", "Unique vehicle identifier", "Primary key"),
        ("segment / make / model / trim", "Vehicle classification", "Source: inventory system"),
        ("acquired_date", "Date the unit entered dealer inventory", "Start of aging clock"),
        ("acquisition_cost", "What the dealer paid to acquire the unit", "Used for gross profit calc"),
        ("appraisal_value", "Internal appraisal at intake", "Reference only, not used in pricing KPIs"),
        ("market_comp_price", "Market comp benchmark price for equivalent units", "External/market benchmark, analogous to competitive pricing data from a dealer inventory platform"),
        ("list_price", "Dealer's current advertised price", "Set by dealer, editable"),
        ("price_to_market_pct", "(list_price / market_comp_price − 1) × 100", "Business logic — the core pricing-discipline metric"),
        ("price_position", "Overpriced (>+3%), Underpriced (<−3%), At Market (between)", "Business logic — thresholds set with GM input, tunable"),
        ("days_in_inventory", "Days since acquired_date (or days to sell, if sold)", "Aging clock"),
        ("aging_bucket", "0-15 / 16-30 / 31-45 / 46-60 / 60+ days", "Business logic — standard dealer aging buckets"),
        ("status", "In Stock or Sold", "Current lifecycle state"),
        ("sale_price / sale_date", "Final sale terms, populated only if sold", "Null for in-stock units"),
        ("gross_profit", "sale_price − acquisition_cost", "Business logic — sold units only"),
        ("dealer_lot", "Physical lot location", "Source: inventory system"),
    ], columns=["Field", "Definition", "Notes"])
    st.dataframe(dict_df, use_container_width=True, hide_index=True)

    st.markdown("#### Business logic notes")
    st.markdown("""
- **Why ±3% for pricing position?** A tolerance band avoids flagging units that are essentially
  at-market due to routine variance. This threshold is a parameter, not a constant — it should be
  revisited with the GM if it doesn't match how they think about pricing.
- **Why days-to-sell instead of days-in-inventory for sold units?** Once a unit sells, its aging
  clock stops; using days-in-inventory would understate how long overpriced units actually sat.
- **Known limitation:** `market_comp_price` is a simulated benchmark for this demo. In production
  this would map to a real dealer inventory platform's live competitive market data feed.
    """)

# ---------------------------------------------------------------------------
# TAB 1 — The Ask -> Requirements
# ---------------------------------------------------------------------------
with tab_ask:
    st.header("From a vague dealer question to a concrete data product")
    st.write(
        "This is the part of the job that doesn't show up in a dashboard screenshot: "
        "a dealer brings you a fuzzy concern, and it's on the BI Analyst to ask the right "
        "questions, scope what's actually answerable, and translate it into something "
        "engineering-clean and dealer-usable."
    )

    st.markdown("#### The dealer's opening message")
    st.markdown("""
    <div class="quote-box">
    "Hey — I feel like our used SUVs are just sitting on the lot too long. Are we pricing
    them wrong, or is it something else? Can you pull something together for me?"<br>
    <span style="font-style:normal; font-size: 0.85em; color:#666;">— General Manager, mid-size dealer group</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### Clarifying questions I'd ask before building anything")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
- What does "too long" mean to you — a specific day count, or just a feeling?
- Is this every SUV, or specific models/trims?
- Are you comparing to your own history, or to what other dealers are getting?
- Do you want this as a one-time answer, or something you'll check weekly?
        """)
    with col2:
        st.markdown("""
- Is the goal to reprice faster, buy differently at auction, or both?
- Does "pricing wrong" mean vs. market comps, or vs. what you paid for the unit?
- Who else needs to see this — just you, or your used-car sales managers too?
- Any lots/locations that should be called out separately?
        """)

    st.markdown("#### Turning that into requirements")
    st.markdown("""
    <div class="req-box">
    <b>Problem statement:</b> Used SUV inventory is aging past target turn, and it's unclear
    whether pricing discipline (vs. market comps) is the driver.<br><br>
    <b>In scope:</b>
    <ul>
      <li>Compare list price to market comp price, by segment/model/trim</li>
      <li>Surface units aging past 30/45/60 days, flagged by pricing position</li>
      <li>Show the relationship between price-to-market gap and days to sell (using sold units)</li>
      <li>Break out by lot, since the GM mentioned multiple locations</li>
    </ul>
    <b>Out of scope (for v1):</b> acquisition/auction sourcing decisions, reconditioning cost analysis —
    flagged as a good v2 follow-up once pricing discipline is addressed.<br><br>
    <b>Cadence:</b> Self-service dashboard the GM and used-car managers can check weekly, not a one-off report.<br><br>
    <b>Definition of done:</b> The GM can look at the SUV segment and immediately see (a) how many units
    are overpriced vs. market, (b) how that correlates with aging, and (c) which specific VINs need
    a pricing decision this week.
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "➡️ The **Live Dashboard** tab is the resulting data product. The **Data Dictionary** tab "
        "documents the logic behind every metric so the GM's team (and future analysts) trust and "
        "understand what they're looking at.",
        icon="➡️",
    )

# ---------------------------------------------------------------------------
# TAB 3 — Live Dashboard
# ---------------------------------------------------------------------------
with tab_dash:
    st.header("Used Inventory Pricing & Aging Dashboard")
    st.caption("Answers the GM's original question: is pricing discipline driving SUV aging?")

    # --- Filters -----------------------------------------------------------
    f1, f2, f3 = st.columns([2, 2, 1.3])
    with f1:
        segments = st.multiselect(
            "Segment", options=sorted(df["segment"].unique()),
            default=sorted(df["segment"].unique()),
        )
    with f2:
        lots = st.multiselect(
            "Lot", options=sorted(df["dealer_lot"].unique()),
            default=sorted(df["dealer_lot"].unique()),
        )
    with f3:
        status_filter = st.selectbox("Status", ["All", "In Stock", "Sold"])

    fdf = df[df["segment"].isin(segments) & df["dealer_lot"].isin(lots)]
    if status_filter != "All":
        fdf = fdf[fdf["status"] == status_filter]

    if fdf.empty:
        st.warning("No units match the current filters.")
        st.stop()

    # --- KPI row -------------------------------------------------------------
    in_stock = fdf[fdf["status"] == "In Stock"]
    sold = fdf[fdf["status"] == "Sold"]

    pct_overpriced = (in_stock["price_position"] == "Overpriced").mean() * 100 if len(in_stock) else 0
    avg_days_overpriced = in_stock.loc[in_stock["price_position"] == "Overpriced", "days_in_inventory"].mean()
    avg_days_market = in_stock.loc[in_stock["price_position"] == "At Market", "days_in_inventory"].mean()
    avg_gross = sold["gross_profit"].mean() if len(sold) else np.nan

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Units in view", f"{len(fdf):,}", help="In stock + sold, matching filters")
    k2.metric(
        "% of in-stock overpriced vs. market",
        f"{pct_overpriced:.0f}%",
        help="list_price > market_comp_price by more than 3%",
    )
    k3.metric(
        "Avg days in inventory: overpriced vs. at-market",
        f"{avg_days_overpriced:,.0f} vs {avg_days_market:,.0f} days" if pd.notna(avg_days_overpriced) and pd.notna(avg_days_market) else "N/A",
    )
    k4.metric(
        "Avg gross profit (sold units)",
        f"${avg_gross:,.0f}" if pd.notna(avg_gross) else "N/A",
    )

    st.divider()

    # --- Chart row 1: pricing position mix by segment, and aging by position
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pricing position by segment")
        mix = (
            in_stock.groupby(["segment", "price_position"]).size()
            .reset_index(name="units")
        )
        fig = px.bar(
            mix, x="segment", y="units", color="price_position",
            color_discrete_map={"Overpriced": "#b42318", "At Market": "#475467", "Underpriced": "#067647"},
            barmode="stack",
            category_orders={"price_position": ["Overpriced", "At Market", "Underpriced"]},
        )
        fig.update_layout(legend_title_text="", height=380)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "This is the direct answer to 'are we pricing SUVs wrong': SUVs show a "
            "materially higher share of overpriced units than other segments."
        )

    with c2:
        st.subheader("Days in inventory by pricing position")
        aging_order = ["0-15 days", "16-30 days", "31-45 days", "46-60 days", "60+ days"]
        aging_mix = (
            in_stock.groupby(["aging_bucket", "price_position"]).size()
            .reset_index(name="units")
        )
        fig2 = px.bar(
            aging_mix, x="aging_bucket", y="units", color="price_position",
            category_orders={"aging_bucket": aging_order, "price_position": ["Overpriced", "At Market", "Underpriced"]},
            color_discrete_map={"Overpriced": "#b42318", "At Market": "#475467", "Underpriced": "#067647"},
            barmode="stack",
        )
        fig2.update_layout(legend_title_text="", height=380)
        st.plotly_chart(fig2, use_container_width=True)
        st.caption("Overpriced units are disproportionately represented in the 46+ day buckets.")

    # --- Chart row 2: price gap vs days to sell (sold units), scatter --------
    st.subheader("Does pricing gap actually predict time to sell?")
    if len(sold) > 5:
        fig3 = px.scatter(
            sold, x="price_to_market_pct", y="days_in_inventory", color="segment",
            labels={"price_to_market_pct": "List price vs. market comp (%)", "days_in_inventory": "Days to sell"},
            opacity=0.6,
        )
        # Manual OLS trendline via numpy (avoids the statsmodels/scipy dependency,
        # which is a common memory/segfault culprit on constrained cloud environments)
        x_vals = sold["price_to_market_pct"].to_numpy()
        y_vals = sold["days_in_inventory"].to_numpy()
        slope, intercept = np.polyfit(x_vals, y_vals, 1)
        x_line = np.linspace(x_vals.min(), x_vals.max(), 50)
        y_line = slope * x_line + intercept
        fig3.add_trace(go.Scatter(
            x=x_line, y=y_line, mode="lines", name="Trend",
            line=dict(color="black", width=2, dash="dot"),
        ))
        fig3.add_vline(x=0, line_dash="dash", line_color="gray")
        fig3.update_layout(height=400)
        st.plotly_chart(fig3, use_container_width=True)
        st.caption(
            "Each point is a sold unit. The upward trend confirms the GM's instinct: units listed "
            "further above market comp price consistently took longer to sell."
        )
    else:
        st.info("Not enough sold units in the current filter to plot this relationship.")

    # --- Action table ----------------------------------------------------
    st.subheader("Units needing a pricing decision this week")
    action_df = in_stock[
        (in_stock["price_position"] == "Overpriced") & (in_stock["days_in_inventory"] >= 30)
    ].sort_values("days_in_inventory", ascending=False)

    st.write(
        f"**{len(action_df)} unit(s)** are both overpriced vs. market and have been sitting 30+ days — "
        "the highest-priority repricing candidates."
    )
    display_cols = [
        "vin", "segment", "make", "model", "trim", "year", "dealer_lot",
        "list_price", "market_comp_price", "price_to_market_pct", "days_in_inventory",
    ]
    st.dataframe(
        action_df[display_cols].rename(columns={
            "price_to_market_pct": "price_vs_market_%",
        }).style.format({
            "list_price": "${:,.0f}",
            "market_comp_price": "${:,.0f}",
            "price_vs_market_%": "{:+.1f}%",
        }),
        use_container_width=True,
        hide_index=True,
        height=320,
    )

# ---------------------------------------------------------------------------
# TAB 4 — AI-Assisted Build Process
# ---------------------------------------------------------------------------
with tab_ai:
    st.header("How I used AI for product discovery & rapid prototyping")
    st.write(
        "The JD specifically calls out using AI tools to go from a dealer question to a working "
        "dashboard concept faster. Here's the actual workflow I used to build this demo — same "
        "approach I'd bring to a real dealer requirement."
    )

    st.markdown("#### Step 1 — Turn a vague ask into a scoped requirement")
    st.markdown(
        "I used Claude to pressure-test the dealer's question before writing any code: what's "
        "actually measurable here, what clarifying questions would a BI analyst ask, what's in "
        "vs. out of scope for a first version. That's the content behind the **The Ask → Requirements** tab."
    )

    st.markdown("#### Step 2 — Prototype the data model before the visuals")
    st.markdown(
        "Rather than jumping straight to charts, I had Claude help me design a synthetic dataset "
        "with realistic, deliberate signal in it (e.g., SUVs skew overpriced, overpriced units "
        "age longer) so the dashboard would have a real story to tell — mirroring how I'd validate "
        "a data model against a hypothesis before trusting it with a real dealer."
    )

    st.markdown("#### Step 3 — Iterate on the dashboard fast")
    st.markdown(
        "Built and refined this Streamlit app iteratively with Claude — filters, KPI framing, and "
        "the scatter plot testing whether price gap actually predicts days-to-sell (it does), which "
        "is the specific analytical claim the GM's question was really asking about."
    )

    st.markdown("#### Why this matters for the role")
    st.markdown("""
- Shows I can use AI tools (ChatGPT/Claude/Copilot) hands-on for prototyping — a **preferred qualification** in the JD
- Demonstrates the full loop: ambiguous ask → requirements → documented data model → dashboard → actionable output
- All of this is transferable to any BI stack (Power BI/Tableau, Snowflake) — the workflow doesn't change, just the tools
    """)

    st.success(
        "This entire demo — data generation, dashboard, and documentation — was built collaboratively "
        "with Claude as a BI Analyst portfolio piece.",
        icon="✅",
    )

st.divider()
st.caption(
    "BI Analyst portfolio demo. "
    "All data is synthetic and does not reflect any real dealer, customer, or company information."
)