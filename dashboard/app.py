
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# THEME
# ==================================================

BG = "#0b1120"
CARD = "#111c31"
BLUE = "#3b82f6"
TEAL = "#14b8a6"
PURPLE = "#8b5cf6"
TEXT = "#e2e8f0"
GRID = "#263b63"


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #e2e8f0;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

[data-testid="stHeader"] {
    background: #0b1120;
}

[data-testid="stSidebar"] {
    background-color: #111c31;
    border-right: 1px solid #263b63;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label {
    color: #cbd5e1;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #172554, #172033);
    border: 1px solid #334b78;
    border-radius: 14px;
    padding: 16px;
    min-height: 105px;
}

[data-testid="stMetricLabel"] {
    color: #93c5fd !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 24px !important;
    font-weight: 750 !important;
}

[data-testid="stPlotlyChart"] {
    background-color: #111c31;
    border: 1px solid #263b63;
    border-radius: 14px;
    padding: 8px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #263b63;
    border-radius: 10px;
}

[data-testid="stTabs"] button {
    color: #cbd5e1;
    font-weight: 600;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: #60a5fa;
}

hr {
    border-color: #263b63;
}

.footer {
    text-align: center;
    color: #64748b;
    padding: 15px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data
def load_data():

    project_root = Path(__file__).resolve().parent.parent

    file_path = project_root / "data" / "Sample - Superstore.csv"

    data = pd.read_csv(file_path, encoding="cp1252")

    data["Order Date"] = pd.to_datetime(data["Order Date"])
    data["Ship Date"] = pd.to_datetime(data["Ship Date"])

    data["Order Year"] = data["Order Date"].dt.year

    return data


df = load_data()


# ==================================================
# CHART STYLING
# ==================================================

def style_chart(fig, height=350):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(
            family="Arial",
            color=TEXT,
            size=12
        ),
        height=height,
        margin=dict(l=25, r=25, t=35, b=35),
        hoverlabel=dict(
            bgcolor="#1e293b",
            font_color="#ffffff"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=GRID
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=GRID,
        zeroline=False
    )

    return fig


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("📊 Retail Analytics")
st.sidebar.caption("Business Intelligence Dashboard")
st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_category = st.sidebar.selectbox(
    "Select Category",
    ["All"] + sorted(df["Category"].unique().tolist())
)

st.sidebar.divider()
st.sidebar.caption("Dataset: Sample Superstore")
st.sidebar.caption("Python | Pandas | Plotly | Streamlit")


# ==================================================
# APPLY FILTERS
# ==================================================

filtered_df = df.copy()

if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["Order Date"].dt.date >= start_date)
        & (filtered_df["Order Date"].dt.date <= end_date)
    ]

if selected_category != "All":

    filtered_df = filtered_df[
        filtered_df["Category"] == selected_category
    ]


# ==================================================
# HEADER
# ==================================================

st.title("📊 Retail Sales Analytics")

st.caption(
    "Explore sales performance, profitability "
    "and customer trends through interactive insights."
)

st.divider()


# ==================================================
# KPI CALCULATIONS
# ==================================================

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_customers = filtered_df["Customer ID"].nunique()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales != 0 else 0
)


# ==================================================
# BUSINESS OVERVIEW
# ==================================================

st.subheader("Business Overview")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("💰 Total Sales", f"${total_sales:,.0f}")
c2.metric("📈 Total Profit", f"${total_profit:,.0f}")
c3.metric("📦 Total Orders", f"{total_orders:,}")
c4.metric("👥 Customers", f"{total_customers:,}")
c5.metric("🎯 Profit Margin", f"{profit_margin:.2f}%")

st.divider()


# ==================================================
# DASHBOARD TABS
# ==================================================

overview_tab, category_tab, discount_tab, insights_tab = st.tabs([
    "📈 Overview",
    "📦 Category Analysis",
    "💰 Discount Analysis",
    "💡 Business Insights"
])


if filtered_df.empty:

    st.warning(
        "No records found for the selected filters. "
        "Please change your date range or category."
    )

else:

    # ==================================================
    # TAB 1: OVERVIEW
    # ==================================================

    with overview_tab:

        st.subheader("Sales Performance Over Time")

        monthly_sales = (
            filtered_df
            .set_index("Order Date")
            .resample("MS")["Sales"]
            .sum()
            .reset_index()
        )

        fig_monthly = px.line(
            monthly_sales,
            x="Order Date",
            y="Sales",
            markers=True,
            color_discrete_sequence=[BLUE],
            labels={
                "Order Date": "Month",
                "Sales": "Sales ($)"
            }
        )

        fig_monthly.update_traces(
            line=dict(width=3),
            marker=dict(size=7)
        )

        fig_monthly = style_chart(fig_monthly, 400)

        st.plotly_chart(
            fig_monthly,
            use_container_width=True
        )

        st.subheader("Yearly Sales Performance")

        yearly_sales = (
            filtered_df
            .groupby("Order Year", as_index=False)["Sales"]
            .sum()
        )

        fig_yearly = px.bar(
            yearly_sales,
            x="Order Year",
            y="Sales",
            color_discrete_sequence=[TEAL],
            text_auto=",.0f"
        )

        fig_yearly = style_chart(fig_yearly, 330)

        st.plotly_chart(
            fig_yearly,
            use_container_width=True
        )


    # ==================================================
    # TAB 2: CATEGORY ANALYSIS
    # ==================================================

    with category_tab:

        st.subheader("Category Performance")

        category_data = (
            filtered_df
            .groupby("Category", as_index=False)
            .agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum")
            )
        )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Sales by Category")

            fig_sales = px.bar(
                category_data,
                x="Category",
                y="Sales",
                color="Category",
                color_discrete_sequence=[BLUE, TEAL, PURPLE],
                text_auto=",.0f"
            )

            fig_sales = style_chart(fig_sales, 350)
            fig_sales.update_layout(showlegend=False)

            st.plotly_chart(
                fig_sales,
                use_container_width=True
            )

        with col2:

            st.markdown("#### Profit by Category")

            fig_profit = px.bar(
                category_data,
                x="Category",
                y="Profit",
                color="Category",
                color_discrete_sequence=[TEAL, BLUE, PURPLE],
                text_auto=",.0f"
            )

            fig_profit = style_chart(fig_profit, 350)
            fig_profit.update_layout(showlegend=False)

            st.plotly_chart(
                fig_profit,
                use_container_width=True
            )

        st.divider()

        st.subheader("Sub-Category Profitability")

        subcategory_data = (
            filtered_df
            .groupby("Sub-Category", as_index=False)["Profit"]
            .sum()
            .sort_values("Profit")
        )

        fig_subcategory = px.bar(
            subcategory_data,
            x="Profit",
            y="Sub-Category",
            orientation="h",
            color="Profit",
            color_continuous_scale=[
                "#ef4444",
                "#64748b",
                "#14b8a6"
            ]
        )

        fig_subcategory = style_chart(
            fig_subcategory,
            520
        )

        fig_subcategory.update_layout(
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig_subcategory,
            use_container_width=True
        )

        with st.expander("View Sub-Category Details"):

            st.dataframe(
                subcategory_data,
                use_container_width=True,
                hide_index=True
            )


    # ==================================================
    # TAB 3: DISCOUNT ANALYSIS
    # ==================================================

    with discount_tab:

        st.subheader("Discount Performance")

        discount_data = (
            filtered_df
            .groupby("Discount", as_index=False)
            .agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum")
            )
            .sort_values("Discount")
        )

        col1, col2 = st.columns([1.3, 1])

        with col1:

            st.markdown("#### Profit by Discount Level")

            fig_discount = px.bar(
                discount_data,
                x="Discount",
                y="Profit",
                color="Profit",
                color_continuous_scale=[
                    "#ef4444",
                    "#64748b",
                    "#14b8a6"
                ]
            )

            fig_discount = style_chart(
                fig_discount,
                400
            )

            fig_discount.update_layout(
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig_discount,
                use_container_width=True
            )

        with col2:

            st.markdown("#### Discount Details")

            display_discount = discount_data.copy()

            display_discount["Discount"] = (
                display_discount["Discount"].map(
                    lambda value: f"{value:.0%}"
                )
            )

            st.dataframe(
                display_discount,
                use_container_width=True,
                hide_index=True
            )


    # ==================================================
    # TAB 4: BUSINESS INSIGHTS
    # ==================================================

    with insights_tab:

        st.subheader("Key Business Insights")

        category_profit = (
            filtered_df
            .groupby("Category")["Profit"]
            .sum()
        )

        subcategory_profit = (
            filtered_df
            .groupby("Sub-Category")["Profit"]
            .sum()
        )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Category Insights")

            st.info(
                f"🏆 Most profitable category: "
                f"**{category_profit.idxmax()}**"
            )

            st.warning(
                f"📉 Lowest-profit category: "
                f"**{category_profit.idxmin()}**"
            )

            st.info(
                f"🌟 Most profitable sub-category: "
                f"**{subcategory_profit.idxmax()}**"
            )

            st.warning(
                f"⚠️ Lowest-profit sub-category: "
                f"**{subcategory_profit.idxmin()}**"
            )

        with col2:

            st.markdown("#### Performance Summary")

            average_order_value = (
                total_sales / total_orders
                if total_orders else 0
            )

            st.metric(
                "Profit Margin",
                f"{profit_margin:.2f}%"
            )

            st.metric(
                "Total Transactions",
                f"{total_orders:,}"
            )

            st.metric(
                "Average Order Value",
                f"${average_order_value:,.2f}"
            )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    '<div class="footer">'
    'Retail Sales Analytics | Python • Pandas • Plotly • Streamlit'
    '</div>',
    unsafe_allow_html=True
)
