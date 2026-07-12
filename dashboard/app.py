"""
Food Delivery Analytics Dashboard — Swiggy Restaurant Dataset
Run with: uv run streamlit run dashboard/app.py
"""
import os
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Food Delivery Analytics", layout="wide", page_icon="🍔")

# Resolve path relative to this file so it works regardless of cwd
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed", "swiggy_clean.csv")

@st.cache_data
def load_data():
    # Standardize column names to lowercase with underscores
    df = pd.read_csv(DATA_PATH)
    df.columns = [col.lower().replace(" ", "_") for col in df.columns]
    return df

df = load_data()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=list(df["city"].unique()))
cuisines = st.sidebar.multiselect("Cuisine", sorted(df["primary_cuisine"].unique()), default=list(df["primary_cuisine"].unique()))
price_range = st.sidebar.slider("Price range (cost for two, Rs.)", int(df["price"].min()), int(df["price"].max()),
                                 (int(df["price"].min()), int(df["price"].max())))

fdf = df[
    (df["city"].isin(cities)) &
    (df["primary_cuisine"].isin(cuisines)) &
    (df["price"].between(*price_range))
]

st.title("🍔 Food Delivery Analytics — Swiggy Restaurant Dataset")
st.caption(f"{len(fdf):,} restaurants shown out of {len(df):,} total (based on current filters)")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Executive Summary", "🚴 Delivery Performance", "🍽️ Cuisine & Pricing", "🔎 Explorer"])

# ---------------- TAB 1: EXECUTIVE SUMMARY ----------------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Restaurants", f"{len(fdf):,}")
    c2.metric("Avg. Price (for two)", f"Rs.{fdf['price'].mean():.0f}")
    c3.metric("Avg. Rating", f"{fdf['avg_ratings'].mean():.2f} ⭐")
    c4.metric("Avg. Delivery Time", f"{fdf['delivery_time'].mean():.0f} min")

    col1, col2 = st.columns(2)
    with col1:
        city_counts = fdf["city"].value_counts().reset_index()
        city_counts.columns = ["city", "count"]
        fig = px.bar(city_counts, x="city", y="count", title="Restaurants per City", color="count",
                     color_continuous_scale="Reds")
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig = px.histogram(fdf, x="avg_ratings", nbins=20, title="Rating Distribution", color_discrete_sequence=["#2ecc71"])
        st.plotly_chart(fig, width="stretch")

    st.subheader("Top 10 Restaurants by Popularity Score")
    top10 = fdf.sort_values("popularity_score", ascending=False).head(10)[
        ["restaurant", "city", "avg_ratings", "total_ratings", "price", "popularity_score"]
    ]
    st.dataframe(top10, width="stretch", hide_index=True)

# ---------------- TAB 2: DELIVERY PERFORMANCE ----------------
with tab2:
    col1, col2 = st.columns(2)
    with col1:
        city_delivery = fdf.groupby("city")["delivery_time"].mean().sort_values().reset_index()
        fig = px.bar(city_delivery, x="delivery_time", y="city", orientation="h",
                     title="Avg Delivery Time by City (fastest to slowest)", color="delivery_time",
                     color_continuous_scale="RdYlGn_r")
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig = px.box(fdf, x="city", y="delivery_time", title="Delivery Time Spread by City")
        st.plotly_chart(fig, width="stretch")

    fig = px.scatter(fdf.sample(min(1500, len(fdf))), x="delivery_time", y="avg_ratings",
                      color="city", opacity=0.5, title="Delivery Time vs. Rating",
                      trendline="ols" if len(fdf) > 5 else None)
    st.plotly_chart(fig, width="stretch")

    st.subheader("Delivery Time Outliers (>1.5x their City's median)")
    city_med = fdf.groupby("city")["delivery_time"].median()
    fdf2 = fdf.copy()
    fdf2["city_median"] = fdf2["city"].map(city_med)
    outliers = fdf2[fdf2["delivery_time"] > 1.5 * fdf2["city_median"]].sort_values("delivery_time", ascending=False)
    st.dataframe(outliers[["restaurant", "city", "delivery_time", "city_median"]].head(20),
                 width="stretch", hide_index=True)

# ---------------- TAB 3: CUISINE & PRICING ----------------
with tab3:
    col1, col2 = st.columns(2)
    with col1:
        cuisine_counts = fdf["primary_cuisine"].value_counts().head(10).reset_index()
        cuisine_counts.columns = ["cuisine", "count"]
        fig = px.bar(cuisine_counts, x="count", y="cuisine", orientation="h", title="Top Cuisines by Count")
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig = px.pie(fdf, names="price_tier", title="Price Tier Distribution", hole=0.4)
        st.plotly_chart(fig, width="stretch")

    fig = px.scatter(fdf.sample(min(1500, len(fdf))), x="price", y="avg_ratings", color="primary_cuisine",
                      opacity=0.5, title="Price vs. Rating by Cuisine")
    st.plotly_chart(fig, width="stretch")

    st.subheader("Cuisine Value Leaderboard (rating per Rs.100 spent)")
    cuisine_value = fdf.groupby("primary_cuisine").agg(
        restaurant_count=("restaurant", "count"),
        avg_price=("price", "mean"),
        avg_rating=("avg_ratings", "mean"),
    ).reset_index()
    cuisine_value = cuisine_value[cuisine_value["restaurant_count"] >= 5]
    cuisine_value["rating_per_100rs"] = (cuisine_value["avg_rating"] / (cuisine_value["avg_price"] / 100)).round(3)
    cuisine_value = cuisine_value.sort_values("rating_per_100rs", ascending=False)
    st.dataframe(cuisine_value, width="stretch", hide_index=True)

# ---------------- TAB 4: EXPLORER ----------------
with tab4:
    st.subheader("Raw Filtered Data")
    st.dataframe(fdf, width="stretch", hide_index=True)
    csv = fdf.to_csv(index=False).encode('utf-8')
    st.download_button("Download filtered data as CSV", csv, "filtered_restaurants.csv", "text/csv")