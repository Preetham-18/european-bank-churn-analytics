import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.data_processor import load_and_validate_data
from src.kpi_engine import compute_core_kpis, segment_churn_summary

# ---------------------------------------------------------
# 1. PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="EuroBank | Churn Intelligence",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------
# 2. CUSTOM CSS: GLASS RIBBON FILTERS & SEGMENTED PILL SWITCHERS
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap');

    /* Hide sidebar & default Streamlit chrome */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {display: none !important;}
    #MainMenu, footer, header {visibility: hidden;}

    .stApp {
        background: radial-gradient(circle at 10% 0%, #162038 0%, #090E1A 50%, #050811 100%);
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }
    .block-container {
        padding-top: 1.5rem !important;
        max-width: 1380px;
    }
    h1, h2, h3, .hero-title {
        font-family: 'Space Grotesk', sans-serif !important;
    }

    /* Top Brand Bar */
    .brand-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 24px;
        background: linear-gradient(90deg, rgba(212,175,55,0.14) 0%, rgba(15,23,42,0.85) 65%);
        border: 1px solid rgba(212,175,55,0.3);
        border-radius: 16px;
        margin-bottom: 14px;
    }
    .brand-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 24px;
        font-weight: 700;
        color: #F8FAFC;
    }
    .brand-sub {
        font-size: 13px;
        color: #94A3B8;
    }
    .live-pill {
        background: rgba(16, 185, 129, 0.15);
        border: 1px solid rgba(16, 185, 129, 0.4);
        color: #34D399;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }

    /* Filter Ribbon Container */
    .filter-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: #F4D06F;
        font-weight: 600;
        margin-bottom: 6px;
    }
    div[data-baseweb="select"] > div {
        background-color: rgba(15, 23, 42, 0.9) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 10px !important;
        color: #F8FAFC !important;
    }

    /* TRANSFORM st.radio INTO SLEEK SEGMENTED PILL BUTTONS (NO RADIO DOTS) */
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        display: flex;
        flex-direction: row;
        flex-wrap: wrap;
        gap: 6px;
        background: rgba(15, 23, 42, 0.9);
        padding: 5px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        width: fit-content;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label {
        background: transparent;
        border-radius: 8px;
        padding: 7px 15px;
        margin: 0 !important;
        cursor: pointer;
        transition: all 0.18s ease;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {
        background: rgba(255, 255, 255, 0.07);
    }
    /* Hide the circular radio button dot completely */
    div[data-testid="stRadio"] > div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label p {
        color: #CBD5E1 !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }
    /* Active selected pill */
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(135deg, #D4AF37 0%, #F59E0B 100%) !important;
        box-shadow: 0 3px 12px rgba(212, 175, 55, 0.35);
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) p {
        color: #090E1A !important;
        font-weight: 700 !important;
    }

    /* Metric Strip Cards */
    .kpi-tile {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-top: 3px solid #D4AF37;
        border-radius: 12px;
        padding: 14px 18px;
    }
    .kpi-tile.alert {
        border-top-color: #E63946;
    }
    .kpi-title {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #94A3B8;
    }
    .kpi-num {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 26px;
        font-weight: 700;
        color: #F8FAFC;
        margin: 4px 0;
    }
    .kpi-sub {
        font-size: 12px;
        color: #CBD5E1;
    }

    /* Chart Panel Header */
    .panel-box {
        background: rgba(15, 23, 42, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        padding: 16px 20px;
        margin-top: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_data():
    df, _ = load_and_validate_data("data/European_Bank.csv")
    return df


df = get_data()

# Initialize clean filter state
for key in ["f_geo", "f_age", "f_bal", "f_act"]:
    if key not in st.session_state:
        st.session_state[key] = "All"

# ---------------------------------------------------------
# 3. BRAND HEADER
# ---------------------------------------------------------
st.markdown(
    """
    <div class="brand-bar">
        <div>
            <div class="brand-title">🏛️ EUROBANK • CHURN INTELLIGENCE STUDIO</div>
            <div class="brand-sub">Customer Segmentation, Deposit Risk Exposure & Retention Modeling</div>
        </div>
        <div class="live-pill">● 10,000 Accounts Verified</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 4. NEW FILTER SEGMENT TEMPLATE (HORIZONTAL GLASS RIBBON)
# ---------------------------------------------------------
st.markdown('<div class="filter-label">🎛️ Smart Cohort Filter Ribbon</div>', unsafe_allow_html=True)
fc1, fc2, fc3, fc4, fc5 = st.columns([1.2, 1.2, 1.4, 1.2, 0.7])

with fc1:
    geo_choice = st.selectbox(
        "Region", ["All"] + sorted(df["Geography"].unique().tolist()), key="f_geo", label_visibility="collapsed"
    )
with fc2:
    age_choice = st.selectbox(
        "Age Band", ["All"] + df["AgeGroup"].cat.categories.tolist(), key="f_age", label_visibility="collapsed"
    )
with fc3:
    bal_choice = st.selectbox(
        "Balance Tier", ["All"] + df["BalanceSegment"].cat.categories.tolist(), key="f_bal", label_visibility="collapsed"
    )
with fc4:
    act_choice = st.selectbox(
        "Engagement", ["All", "Active", "Inactive"], key="f_act", label_visibility="collapsed"
    )
with fc5:
    def reset_filters():
        for key in ["f_geo", "f_age", "f_bal", "f_act"]:
            st.session_state[key] = "All"
    st.button("↺ Reset", on_click=reset_filters, use_container_width=True)

# Apply filters
filtered_df = df.copy()
if geo_choice != "All":
    filtered_df = filtered_df[filtered_df["Geography"] == geo_choice]
if age_choice != "All":
    filtered_df = filtered_df[filtered_df["AgeGroup"].astype(str) == age_choice]
if bal_choice != "All":
    filtered_df = filtered_df[filtered_df["BalanceSegment"].astype(str) == bal_choice]
if act_choice != "All":
    filtered_df = filtered_df[filtered_df["ActivityStatus"] == act_choice]

if filtered_df.empty:
    st.warning("No accounts match this filter combination. Click **↺ Reset** above.")
    st.stop()

kpis = compute_core_kpis(filtered_df)
top_geo = max(kpis["geographic_risk_index"], key=kpis["geographic_risk_index"].get)
top_geo_idx = kpis["geographic_risk_index"][top_geo]

# ---------------------------------------------------------
# 5. COMPACT KPI STRIP
# ---------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(
        f"""<div class="kpi-tile alert">
            <div class="kpi-title">Portfolio Churn Rate</div>
            <div class="kpi-num">{kpis['overall_churn_rate']}%</div>
            <div class="kpi-sub">{kpis['churned_customers']:,} exited / {kpis['total_customers']:,} total</div>
        </div>""",
        unsafe_allow_html=True,
    )
with m2:
    st.markdown(
        f"""<div class="kpi-tile alert">
            <div class="kpi-title">Deposits at Risk</div>
            <div class="kpi-num">€{kpis['churned_balance']/1e6:.2f}M</div>
            <div class="kpi-sub">{kpis['balance_at_risk_pct']}% of filtered deposits</div>
        </div>""",
        unsafe_allow_html=True,
    )
with m3:
    st.markdown(
        f"""<div class="kpi-tile">
            <div class="kpi-title">High-Value Churn (&gt;€100k)</div>
            <div class="kpi-num">{kpis['high_value_churn_ratio']}%</div>
            <div class="kpi-sub">Inactive vs Active gap: +{kpis['engagement_drop_indicator']}%</div>
        </div>""",
        unsafe_allow_html=True,
    )
with m4:
    st.markdown(
        f"""<div class="kpi-tile">
            <div class="kpi-title">Peak Geographic Risk</div>
            <div class="kpi-num">{top_geo}</div>
            <div class="kpi-sub">Risk Index: {top_geo_idx}x baseline</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.write("")


def dark_chart(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#E2E8F0"),
        height=height,
        margin=dict(l=15, r=15, t=45, b=15),
    )
    return fig


# ---------------------------------------------------------
# 6. NEW CHART CHANGE SEGMENT TEMPLATE (PILL SWITCHERS PER PANEL)
# ---------------------------------------------------------
col_left, col_right = st.columns([1.15, 1])

# === LEFT PANEL: REGIONAL & FINANCIAL RISK SWITCHER ===
with col_left:
    st.markdown("#### 🌍 Regional & Financial Risk Engine")
    left_chart_mode = st.radio(
        "Left Chart Switcher",
        ["🗺️ Europe Choropleth Map", "📊 Country Risk Bars", "🍩 Churn Share Donut"],
        horizontal=True,
        label_visibility="collapsed",
    )

    geo_df = segment_churn_summary(filtered_df, "Geography")
    geo_df["Risk_Index"] = geo_df["Geography"].map(kpis["geographic_risk_index"])

    if left_chart_mode == "🗺️ Europe Choropleth Map":
        fig = px.choropleth(
            geo_df,
            locations="Geography",
            locationmode="country names",
            color="Churn_Rate_%",
            hover_name="Geography",
            hover_data={"Total_Customers": True, "Churned_Customers": True, "Risk_Index": True},
            color_continuous_scale=["#1E3A5F", "#D4AF37", "#E63946"],
            scope="europe",
            title="Regional Churn Exposure (%)",
        )
        fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(dark_chart(fig), use_container_width=True)

    elif left_chart_mode == "📊 Country Risk Bars":
        fig = px.bar(
            geo_df,
            x="Geography",
            y="Churn_Rate_%",
            text="Churn_Rate_%",
            color="Churn_Rate_%",
            color_continuous_scale=["#38BDF8", "#D4AF37", "#E63946"],
            title="Churn Rate (%) & Risk Index by Country",
            hover_data=["Risk_Index", "Avg_Balance"],
        )
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(dark_chart(fig), use_container_width=True)

    else:
        fig = px.pie(
            geo_df,
            names="Geography",
            values="Churned_Customers",
            hole=0.58,
            color="Geography",
            color_discrete_map={"Germany": "#E63946", "France": "#D4AF37", "Spain": "#38BDF8"},
            title="Share of Total Churned Customers by Country",
        )
        fig.update_traces(textinfo="label+percent")
        st.plotly_chart(dark_chart(fig), use_container_width=True)

# === RIGHT PANEL: COHORT & BEHAVIORAL SWITCHER ===
with col_right:
    st.markdown("#### 🧬 Cohort & Product Anomaly Explorer")
    right_chart_mode = st.radio(
        "Right Chart Switcher",
        ["☀️ Cohort Sunburst", "🔥 Age × Country Heatmap", "📦 Product Bundling Alert"],
        horizontal=True,
        label_visibility="collapsed",
    )

    if right_chart_mode == "☀️ Cohort Sunburst":
        sun_df = (
            filtered_df.groupby(["Geography", "AgeGroup", "Gender"], observed=False)
            .agg(Customers=("CustomerId", "count"), Churn_Rate=("Exited", lambda x: round(x.mean() * 100, 2)))
            .reset_index()
        )
        sun_df = sun_df[sun_df["Customers"] > 0]
        fig = px.sunburst(
            sun_df,
            path=["Geography", "AgeGroup", "Gender"],
            values="Customers",
            color="Churn_Rate",
            color_continuous_scale=["#1D4ED8", "#D4AF37", "#E63946"],
            title="Click Any Slice to Drill Into Demographic Sub-Cohorts",
        )
        st.plotly_chart(dark_chart(fig), use_container_width=True)

    elif right_chart_mode == "🔥 Age × Country Heatmap":
        heat_df = (
            filtered_df.groupby(["Geography", "AgeGroup"], observed=False)["Exited"]
            .mean()
            .mul(100)
            .round(2)
            .unstack()
        )
        fig = px.imshow(
            heat_df,
            text_auto=True,
            color_continuous_scale=["#0F172A", "#D4AF37", "#E63946"],
            title="Churn Rate (%) Matrix: Country vs Age Band",
            labels=dict(x="Age Band", y="Country", color="Churn %"),
        )
        st.plotly_chart(dark_chart(fig), use_container_width=True)

    else:
        prod_df = segment_churn_summary(filtered_df, "NumOfProducts")
        fig = px.bar(
            prod_df,
            x="NumOfProducts",
            y="Churn_Rate_%",
            text="Churn_Rate_%",
            color="Churn_Rate_%",
            color_continuous_scale=["#34D399", "#D4AF37", "#E63946"],
            title="Churn Rate by Product Count (2 Products = Optimal Retention)",
        )
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_layout(xaxis_type="category", coloraxis_showscale=False)
        st.plotly_chart(dark_chart(fig), use_container_width=True)

# ---------------------------------------------------------
# 7. BOTTOM WORKSPACE: HIGH-VALUE DRILL-DOWN & ROI SIMULATOR
# ---------------------------------------------------------
st.divider()
bottom_mode = st.radio(
    "Bottom Workspace Switcher",
    ["🎯 Retention ROI Simulator & Scatter", "📋 High-Value Churned Accounts Table"],
    horizontal=True,
    label_visibility="collapsed",
)

hv_churners = filtered_df[(filtered_df["IsHighValue"] == 1) & (filtered_df["Exited"] == 1)].sort_values(
    by="Balance", ascending=False
)

if bottom_mode == "🎯 Retention ROI Simulator & Scatter":
    s1, s2 = st.columns([1, 1.5])
    with s1:
        save_pct = st.slider("Simulate High-Value Retention Lift (%)", 5, 50, 20, 5)
        saved_eur = hv_churners["Balance"].sum() * (save_pct / 100)
        saved_users = int(len(hv_churners) * (save_pct / 100))
        st.success(
            f"**Projected Impact:** Retaining **{save_pct}%** of high-value churners protects **€{saved_eur/1e6:.2f}M** in deposits (**~{saved_users:,} premium accounts**)."
        )
        bal_df = segment_churn_summary(filtered_df, "BalanceSegment")
        st.dataframe(bal_df[["BalanceSegment", "Total_Customers", "Churn_Rate_%", "Share_of_Total_Churn_%"]], hide_index=True, use_container_width=True)

    with s2:
        sample_df = filtered_df.sample(min(len(filtered_df), 1500), random_state=42)
        fig_scat = px.scatter(
            sample_df,
            x="EstimatedSalary",
            y="Balance",
            color=sample_df["Exited"].map({1: "Churned", 0: "Retained"}),
            color_discrete_map={"Churned": "#E63946", "Retained": "#38BDF8"},
            opacity=0.65,
            title="Salary vs Account Balance (Churned vs Retained)",
            labels={"color": "Status"},
        )
        st.plotly_chart(dark_chart(fig_scat, height=340), use_container_width=True)

else:
    cols = ["CustomerId", "Geography", "Gender", "Age", "Tenure", "Balance", "NumOfProducts", "ActivityStatus", "EstimatedSalary"]
    st.dataframe(hv_churners[cols], use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Export High-Value Churners CSV",
        data=hv_churners[cols].to_csv(index=False).encode("utf-8"),
        file_name="eurobank_high_value_churners.csv",
        mime="text/csv",
    )