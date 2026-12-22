"""
Data Cleaning & Visualization Project — Interactive Dashboard
================================================================
A Streamlit dashboard built on top of the cleaned dataset produced by
Data_Cleaning_Visualization.ipynb. The dashboard adapts to whatever
columns are actually present in output/cleaned_data.csv rather than
assuming a fixed schema, so it keeps working if the underlying
dataset changes.

Run with:
    streamlit run dashboard.py
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# ----------------------------------------------------------------
# Page configuration
# ----------------------------------------------------------------
st.set_page_config(
    page_title="Data Cleaning & Visualization Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = "output/cleaned_data.csv"
INSIGHTS_PATH = "output/key_insights.txt"

sns.set_style("whitegrid")


# ----------------------------------------------------------------
# Data loading (cached so the app stays responsive)
# ----------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path)
    # Parse any column that looks like a date so filters/trend charts work automatically
    for col in df.columns:
        if "date" in col.lower():
            try:
                df[col] = pd.to_datetime(df[col], errors="coerce")
            except Exception:
                pass
    return df


@st.cache_data
def load_insights(path: str):
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return [line.strip() for line in f.readlines() if line.strip()]


def get_column_groups(df: pd.DataFrame):
    """Classify columns automatically instead of hardcoding names."""
    date_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c not in date_cols]
    categorical_cols = [
        c for c in df.columns
        if c not in numeric_cols + date_cols and df[c].nunique(dropna=True) <= 50
    ]
    return numeric_cols, categorical_cols, date_cols


df_full = load_data(DATA_PATH)

if df_full.empty:
    st.error(
        f"Could not find `{DATA_PATH}`. Run the notebook "
        "`Data_Cleaning_Visualization.ipynb` first to generate the cleaned dataset."
    )
    st.stop()

numeric_cols, categorical_cols, date_cols = get_column_groups(df_full)

# ----------------------------------------------------------------
# Sidebar — interactive filters (auto-built from available columns)
# ----------------------------------------------------------------
st.sidebar.title("🔎 Filters")
df = df_full.copy()

for col in categorical_cols:
    options = sorted(df_full[col].dropna().unique().tolist())
    if 1 < len(options) <= 30:
        selected = st.sidebar.multiselect(f"{col}", options, default=options)
        if selected:
            df = df[df[col].isin(selected)]

for col in date_cols:
    min_d, max_d = df_full[col].min(), df_full[col].max()
    if pd.notna(min_d) and pd.notna(max_d) and min_d < max_d:
        date_range = st.sidebar.date_input(f"{col} range", (min_d.date(), max_d.date()))
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
            df = df[(df[col] >= start) & (df[col] <= end)]

st.sidebar.markdown("---")
st.sidebar.download_button(
    label="⬇️ Download Cleaned CSV",
    data=df_full.to_csv(index=False).encode("utf-8"),
    file_name="cleaned_data.csv",
    mime="text/csv",
)

# ----------------------------------------------------------------
# Header
# ----------------------------------------------------------------
st.title("📊 Data Cleaning & Visualization Dashboard")
st.caption(
    "An interactive view of the cleaned dataset — explore KPIs, distributions, "
    "category comparisons, correlations and trends using the filters on the left."
)

if df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

# ----------------------------------------------------------------
# Dataset overview
# ----------------------------------------------------------------
st.subheader("Dataset Overview")
with st.expander("Preview filtered data", expanded=False):
    st.dataframe(df.head(50), use_container_width=True)

# ----------------------------------------------------------------
# KPI cards
# ----------------------------------------------------------------
st.subheader("Key Performance Indicators")

total_records = len(df)
total_columns = df.shape[1]
missing_values = int(df.isnull().sum().sum())
duplicate_records = int(df.duplicated().sum())

kpi_cols = st.columns(4)
kpi_cols[0].metric("Total Records", f"{total_records:,}")
kpi_cols[1].metric("Columns", f"{total_columns}")
kpi_cols[2].metric("Missing Values", f"{missing_values:,}")
kpi_cols[3].metric("Duplicate Records", f"{duplicate_records:,}")

# Dataset-specific KPIs, added automatically only if the relevant columns exist
extra_kpis = []
if "Sales" in df.columns:
    extra_kpis.append(("Total Sales", f"{df['Sales'].sum():,.0f}"))
if "Profit" in df.columns:
    extra_kpis.append(("Total Profit", f"{df['Profit'].sum():,.0f}"))
if "Profit" in df.columns and "Sales" in df.columns and df["Sales"].sum() != 0:
    margin = df["Profit"].sum() / df["Sales"].sum() * 100
    extra_kpis.append(("Overall Profit Margin", f"{margin:.2f}%"))
if "CustomerRating" in df.columns:
    extra_kpis.append(("Avg. Customer Rating", f"{df['CustomerRating'].mean():.2f} / 5"))

if extra_kpis:
    extra_cols = st.columns(len(extra_kpis))
    for c, (label, value) in zip(extra_cols, extra_kpis):
        c.metric(label, value)

st.markdown("---")

# ----------------------------------------------------------------
# Interactive charts
# ----------------------------------------------------------------
st.subheader("Interactive Charts")

chart_tabs = st.tabs(["Distributions", "Category Comparison", "Correlation", "Trend"])

# --- Tab 1: Distributions ---
with chart_tabs[0]:
    if numeric_cols:
        col_choice = st.selectbox("Choose a numerical column", numeric_cols, key="dist_col")
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.histplot(df[col_choice].dropna(), kde=True, ax=ax, color="#4C72B0")
        ax.set_title(f"Distribution of {col_choice}", fontweight="bold")
        st.pyplot(fig)
        st.caption(f"Shows how {col_choice} values are spread across the filtered records.")
    else:
        st.info("No numerical columns available to plot.")

# --- Tab 2: Category comparison ---
with chart_tabs[1]:
    if categorical_cols and numeric_cols:
        c1, c2 = st.columns(2)
        cat_choice = c1.selectbox("Categorical column", categorical_cols, key="cat_col")
        num_choice = c2.selectbox("Numerical column (aggregated by sum)", numeric_cols, key="cat_num_col")
        agg = df.groupby(cat_choice)[num_choice].sum().sort_values(ascending=False)
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.barplot(x=agg.values, y=agg.index, ax=ax, color="#55A868")
        ax.set_title(f"Total {num_choice} by {cat_choice}", fontweight="bold")
        ax.set_xlabel(f"Total {num_choice}")
        st.pyplot(fig)
        st.caption(f"Top: {agg.idxmax()} ({agg.max():,.0f}) | Bottom: {agg.idxmin()} ({agg.min():,.0f})")
    else:
        st.info("Need at least one categorical and one numerical column for this chart.")

# --- Tab 3: Correlation heatmap ---
with chart_tabs[2]:
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax, square=True)
        ax.set_title("Correlation Heatmap", fontweight="bold")
        st.pyplot(fig)
        st.caption("Correlation coefficients between all numerical variables in the filtered data.")
    else:
        st.info("Need at least two numerical columns to compute correlations.")

# --- Tab 4: Trend ---
with chart_tabs[3]:
    if date_cols and numeric_cols:
        d1, d2 = st.columns(2)
        date_choice = d1.selectbox("Date column", date_cols, key="trend_date_col")
        num_choice_trend = d2.selectbox("Numerical column", numeric_cols, key="trend_num_col")
        trend_df = df.dropna(subset=[date_choice]).copy()
        trend_df["_period"] = trend_df[date_choice].dt.to_period("M").astype(str)
        monthly = trend_df.groupby("_period")[num_choice_trend].sum().sort_index()
        fig, ax = plt.subplots(figsize=(10, 4.5))
        ax.plot(monthly.index, monthly.values, marker="o", color="#C44E52", linewidth=2)
        ax.set_title(f"Monthly {num_choice_trend} Trend", fontweight="bold")
        plt.xticks(rotation=45, ha="right")
        st.pyplot(fig)
        st.caption(f"Peak month: {monthly.idxmax()} ({monthly.max():,.0f})")
    else:
        st.info("No date column detected — trend analysis is unavailable for this dataset.")

st.markdown("---")

# ----------------------------------------------------------------
# Data summary
# ----------------------------------------------------------------
st.subheader("Data Summary")
st.dataframe(df[numeric_cols].describe().T if numeric_cols else pd.DataFrame(), use_container_width=True)

st.markdown("---")

# ----------------------------------------------------------------
# Key insights
# ----------------------------------------------------------------
st.subheader("Key Insights")
insights = load_insights(INSIGHTS_PATH)
if insights:
    for line in insights:
        st.markdown(f"- {line.split('. ', 1)[-1] if '. ' in line[:4] else line}")
else:
    st.info("Run the notebook to generate `output/key_insights.txt`.")

st.markdown("---")
st.caption("Built with Streamlit · Pandas · Matplotlib · Seaborn")
