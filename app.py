import os
import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt

# ------------------------------
# Page Configuration
# ------------------------------
st.set_page_config(
    page_title="Stock Market Trend Dashboard",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Stock Market Trend Dashboard")
st.write("Interactive dashboard for analyzing historical stock market trends.")

# ------------------------------
# Load Dataset
# ------------------------------
@st.cache_data
def load_data():
    paths_to_try = [
        "markettrend.csv",
        "project.ipynb/markettrend.csv",
        os.path.join(os.path.dirname(__file__), "markettrend.csv"),
        os.path.join(os.path.dirname(__file__), "project.ipynb", "markettrend.csv")
    ]
    
    market = pd.DataFrame()
    for path in paths_to_try:
        if os.path.exists(path):
            try:
                market = pd.read_csv(path)
                break
            except Exception:
                pass
                
    if market.empty:
        try:
            market = pd.read_csv("markettrend.csv")
        except FileNotFoundError:
            st.error("❌ markettrend.csv not found.")
            return pd.DataFrame()

    # Ensure Date column exists and is parsed
    if "Date" in market.columns:
        market["Date"] = pd.to_datetime(market["Date"])
        
    # Ensure year and month columns exist dynamically if missing or formatted
    if "year" in market.columns and hasattr(market["year"], "dt"):
        market["Year_Val"] = market["year"].dt.year
    elif "year" in market.columns:
        market["Year_Val"] = market["year"]
    elif "Date" in market.columns:
        market["Year_Val"] = market["Date"].dt.year
    else:
        market["Year_Val"] = 2023

    if "month" not in market.columns:
        if "Date" in market.columns:
            market["month"] = market["Date"].dt.strftime('%B')
        else:
            market["month"] = "January"
            
    return market

market = load_data()

if market.empty:
    st.stop()

# ------------------------------
# Sidebar Filters
# ------------------------------
st.sidebar.header("Filter Options")

# Safely extract unique years
unique_years = sorted(list(market["Year_Val"].unique()))
date_filter = st.sidebar.multiselect(
    "Select Year",
    options=unique_years,
    default=unique_years
)

unique_months = sorted(list(market["month"].unique()))
open_filter = st.sidebar.multiselect(
    "Select month",
    options=unique_months,
    default=unique_months
)

filtered_market = market[
    (market["Year_Val"].isin(date_filter)) &
    (market["month"].isin(open_filter))
]

# ------------------------------
# Dataset
# ------------------------------
st.subheader("Dataset")

st.dataframe(filtered_market, use_container_width=True)

# ------------------------------
# KPI Cards
# ------------------------------
st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

if not filtered_market.empty:
    col1.metric(
        "Highest Price",
        round(filtered_market["High_Price"].max(), 2) if "High_Price" in filtered_market.columns else 0.0
    )

    col2.metric(
        "Lowest Price",
        round(filtered_market["Low_Price"].min(), 2) if "Low_Price" in filtered_market.columns else 0.0
    )

    col3.metric(
        "Average Close Price",
        round(filtered_market["Close_Price"].mean(), 2) if "Close_Price" in filtered_market.columns else 0.0
    )

    col4.metric(
        "Average Volume",
        int(filtered_market["Volume"].mean()) if "Volume" in filtered_market.columns else 0
    )

# ------------------------------
# Closing Price Line Chart
# ------------------------------
st.subheader("Closing Price Trend")

if "Close_Price" in filtered_market.columns and "Date" in filtered_market.columns:
    fig = px.line(
        filtered_market,
        x="Date",
        y="Close_Price",
        markers=True,
        title="Closing Price Over Time"
    )
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# Volume Bar Chart
# ------------------------------
st.subheader("Volume Trend")

if "Volume" in filtered_market.columns and "Date" in filtered_market.columns:
    fig = px.bar(
        filtered_market,
        x="Date",
        y="Volume",
        title="Trading Volume"
    )
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# Scatter Plot
# ------------------------------
st.subheader("Volume vs Closing Price")

if "Volume" in filtered_market.columns and "Close_Price" in filtered_market.columns:
    fig = px.scatter(
        filtered_market,
        x="Volume",
        y="Close_Price",
        color="Close_Price",
        title="Volume vs Closing Price"
    )
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# Histogram
# ------------------------------
st.subheader("Distribution of Closing Prices")

if "Close_Price" in filtered_market.columns:
    fig = px.histogram(
        filtered_market,
        x="Close_Price",
        nbins=20,
        title="Closing Price Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# Box Plot
# ------------------------------
st.subheader("Close Price Box Plot")

if "Close_Price" in filtered_market.columns:
    fig = px.box(
        filtered_market,
        y="Close_Price",
        title="Box Plot of Closing Prices"
    )
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# Correlation Heatmap
# ------------------------------
st.subheader("Correlation Heatmap")

fig, ax = plt.subplots(figsize=(8, 5))

sns.heatmap(
    filtered_market.corr(numeric_only=True),
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    ax=ax
)

st.pyplot(fig)

# ------------------------------
# Download Button
# ------------------------------
csv = filtered_market.to_csv(index=False)

st.download_button(
    label="📥 Download Filtered Dataset",
    data=csv,
    file_name="filtered_market_data.csv",
    mime="text/csv"
)
