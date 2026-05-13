import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------
# PAGE CONFIG
# ---------------------------------
st.set_page_config(
    page_title="Hotel Analytics Pro",
    page_icon="🏨",
    layout="wide"
)

# ---------------------------------
# CUSTOM CSS
# ---------------------------------
st.markdown("""
<style>
header {visibility:hidden;}
#MainMenu {visibility:hidden;}
footer {visibility:hidden;}

.stApp{
    background: linear-gradient(135deg,#0f172a,#1e293b,#334155);
    color:white;
}

.block-container{
    padding-top:1rem;
    padding-left:2rem;
    padding-right:2rem;
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background:#111827;
}

/* Sidebar text visibility */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {
    color: white !important;
}

/* Dropdown styling */
.stSelectbox div[data-baseweb="select"] > div {
    color: black !important;
    background-color: white !important;
    border-radius: 10px;
}

/* Header box */
.hero{
    background: rgba(255,255,255,0.08);
    padding:30px;
    border-radius:20px;
    text-align:center;
    margin-bottom:25px;
}

/* KPI cards */
[data-testid="stMetric"]{
    background: linear-gradient(135deg,#2563eb,#1d4ed8);
    padding:25px;
    border-radius:18px;
    color:white !important;
    box-shadow:0 8px 20px rgba(0,0,0,0.3);
}

/* KPI text */
[data-testid="stMetricLabel"]{
    color:white !important;
}

[data-testid="stMetricValue"]{
    color:white !important;
}

/* Charts */
div[data-testid="stPlotlyChart"]{
    background: rgba(255,255,255,0.06);
    padding:15px;
    border-radius:20px;
    margin-bottom:20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------
# LOAD DATA
# ---------------------------------
df = pd.read_csv("hotel_bookings.csv")

# Convert USD → INR
rate = 83
df["revenue_inr"] = df["revenue"] * rate
df["adr_inr"] = df["adr"] * rate


# ---------------------------------
# CHART STYLE FUNCTION
# ---------------------------------
def style_chart(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="white",
            size=14
        ),
        title_font=dict(
            color="white",
            size=20
        ),
        legend=dict(
            font=dict(
                color="white",
                size=14
            )
        ),
        xaxis=dict(
            title_font=dict(color="white"),
            tickfont=dict(color="white")
        ),
        yaxis=dict(
            title_font=dict(color="white"),
            tickfont=dict(color="white")
        )
    )
    return fig


# ---------------------------------
# SIDEBAR FILTERS
# ---------------------------------
st.sidebar.title("🔍 Filters")

hotel = st.sidebar.selectbox(
    "Hotel Type",
    ["All"] + list(df["hotel_type"].unique())
)

season = st.sidebar.selectbox(
    "Season",
    ["All"] + list(df["arrival_season"].unique())
)

room = st.sidebar.selectbox(
    "Room Type",
    ["All"] + list(df["room_type"].unique())
)

filtered = df.copy()

if hotel != "All":
    filtered = filtered[
        filtered["hotel_type"] == hotel
    ]

if season != "All":
    filtered = filtered[
        filtered["arrival_season"] == season
    ]

if room != "All":
    filtered = filtered[
        filtered["room_type"] == room
    ]

# ---------------------------------
# HEADER
# ---------------------------------
st.markdown("""
<div class='hero'>
<h1>🏨 HOTEL BOOKING ANALYTICS</h1>
<h3>Executive Intelligence Dashboard</h3>
</div>
""", unsafe_allow_html=True)

# ---------------------------------
# KPI SECTION
# ---------------------------------
c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Bookings",
    f"{len(filtered):,}"
)

c2.metric(
    "Cancellation Rate",
    f"{filtered['is_cancelled'].mean()*100:.2f}%"
)

c3.metric(
    "Revenue",
    f"₹ {filtered['revenue_inr'].sum():,.0f}"
)

c4.metric(
    "Avg ADR",
    f"₹ {filtered['adr_inr'].mean():,.0f}"
)

st.write("")

# ---------------------------------
# CHART ROW 1
# ---------------------------------
col1, col2 = st.columns(2)

monthly = (
    filtered.groupby("arrival_month")
    .size()
    .reset_index(name="Bookings")
)

fig1 = px.line(
    monthly,
    x="arrival_month",
    y="Bookings",
    markers=True,
    title="📈 Monthly Booking Trend"
)

fig1 = style_chart(fig1)

col1.plotly_chart(
    fig1,
    use_container_width=True
)

cancel = (
    filtered.groupby("hotel_type")["is_cancelled"]
    .mean()
    .reset_index()
)

fig2 = px.pie(
    cancel,
    names="hotel_type",
    values="is_cancelled",
    title="❌ Cancellation Share"
)

fig2 = style_chart(fig2)

col2.plotly_chart(
    fig2,
    use_container_width=True
)

# ---------------------------------
# CHART ROW 2
# ---------------------------------
col3, col4 = st.columns(2)

fig3 = px.box(
    filtered,
    x="room_type",
    y="adr_inr",
    color="room_type",
    title="💰 ADR by Room Type"
)

fig3 = style_chart(fig3)

col3.plotly_chart(
    fig3,
    use_container_width=True
)

segment = (
    filtered.groupby("market_segment")["revenue_inr"]
    .sum()
    .reset_index()
)

fig4 = px.bar(
    segment,
    x="market_segment",
    y="revenue_inr",
    color="market_segment",
    title="📊 Revenue by Segment"
)

fig4 = style_chart(fig4)

col4.plotly_chart(
    fig4,
    use_container_width=True
)

# ---------------------------------
# CHART ROW 3
# ---------------------------------
col5, col6 = st.columns(2)

country = (
    filtered.groupby("country")
    .size()
    .nlargest(10)
    .reset_index(name="Bookings")
)

fig5 = px.bar(
    country,
    x="country",
    y="Bookings",
    title="🌍 Top Booking Countries"
)

fig5 = style_chart(fig5)

col5.plotly_chart(
    fig5,
    use_container_width=True
)

lead = px.histogram(
    filtered,
    x="lead_time",
    nbins=30,
    title="⏳ Lead Time Distribution"
)

lead = style_chart(lead)

col6.plotly_chart(
    lead,
    use_container_width=True
)