import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_plotly_events import plotly_events

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(layout="wide")
st.title("📊 Executive Sales Dashboard (Drill-Down Enabled)")

# -----------------------------
# DARK THEME STYLE
# -----------------------------
st.markdown("""
<style>
body { background-color: #0e1117; color: white; }
.block-container { padding-top: 1rem; }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# LOAD DATA
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_excel("sample_-_superstore-2.xls")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Year"] = df["Order Date"].dt.year
    return df

df = load_data()

# -----------------------------
# SESSION STATE FOR DRILL
# -----------------------------
if "region" not in st.session_state:
    st.session_state.region = None

if "state" not in st.session_state:
    st.session_state.state = None

# -----------------------------
# KPI SECTION
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
orders = df["Order ID"].nunique()
customers = df["Customer Name"].nunique()

col1.metric("Sales", f"${total_sales:,.0f}")
col2.metric("Profit", f"${total_profit:,.0f}")
col3.metric("Orders", orders)
col4.metric("Customers", customers)

st.markdown("---")

# =============================
# DRILL 1: REGION → STATE → CITY
# =============================
st.subheader("Sales Geography Drill Down")

geo_col1, geo_col2 = st.columns([2,1])

# -------- LEVEL 1: REGION --------
if st.session_state.region is None:

    region_sales = df.groupby("Region")["Sales"].sum().reset_index()

    fig = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        template="plotly_dark",
        title="Click a Region to Drill Down"
    )

    selected = plotly_events(fig, click_event=True)

    if selected:
        st.session_state.region = region_sales.iloc[selected[0]["pointIndex"]]["Region"]
        st.rerun()

# -------- LEVEL 2: STATE --------
elif st.session_state.state is None:

    filtered = df[df["Region"] == st.session_state.region]

    state_sales = filtered.groupby("State")["Sales"].sum().reset_index()

    st.write(f"### Region: {st.session_state.region}")

    fig = px.bar(
        state_sales,
        x="State",
        y="Sales",
        template="plotly_dark",
        title="Click a State to Drill Down"
    )

    selected = plotly_events(fig, click_event=True)

    if selected:
        st.session_state.state = state_sales.iloc[selected[0]["pointIndex"]]["State"]
        st.rerun()

    if st.button("⬅ Back to Regions"):
        st.session_state.region = None
        st.rerun()

# -------- LEVEL 3: CITY --------
else:

    filtered = df[
        (df["Region"] == st.session_state.region) &
        (df["State"] == st.session_state.state)
    ]

    city_sales = filtered.groupby("City")["Sales"].sum().reset_index()

    st.write(f"### Region: {st.session_state.region}")
    st.write(f"### State: {st.session_state.state}")

    fig = px.bar(
        city_sales,
        x="City",
        y="Sales",
        template="plotly_dark",
        title="City Level Sales"
    )

    st.plotly_chart(fig, use_container_width=True)

    if st.button("⬅ Back to States"):
        st.session_state.state = None
        st.rerun()

st.markdown("---")

# =============================
# DRILL 2: CATEGORY → SUBCATEGORY
# =============================
st.subheader("Product Drill Down")

if "category" not in st.session_state:
    st.session_state.category = None

# CATEGORY LEVEL
if st.session_state.category is None:

    cat_sales = df.groupby("Category")["Sales"].sum().reset_index()

    fig = px.bar(
        cat_sales,
        x="Category",
        y="Sales",
        template="plotly_dark",
        title="Click Category to Drill Down"
    )

    selected = plotly_events(fig, click_event=True)

    if selected:
        st.session_state.category = cat_sales.iloc[selected[0]["pointIndex"]]["Category"]
        st.rerun()

# SUB-CATEGORY LEVEL
else:

    filtered = df[df["Category"] == st.session_state.category]

    sub_sales = filtered.groupby("Sub-Category")["Sales"].sum().reset_index()

    st.write(f"### Category: {st.session_state.category}")

    fig = px.bar(
        sub_sales,
        x="Sub-Category",
        y="Sales",
        template="plotly_dark",
    )

    st.plotly_chart(fig, use_container_width=True)

    if st.button("⬅ Back to Categories"):
        st.session_state.category = None
        st.rerun()

