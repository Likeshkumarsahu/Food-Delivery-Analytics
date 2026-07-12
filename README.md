# Swiggy Data Analytics

Just playing around with some food delivery data to see what insights we can pull from the [Swiggy Restaurant Dataset](https://www.kaggle.com/datasets/abhijitdahatonde/swiggy-restuarant-dataset).
It covers roughly 8,600+ restaurants across a few Indian cities, including stuff like price, ratings, cuisine, and delivery time.

## What I wanted to find out
1. Which cities have the fastest/slowest delivery times?
2. Does paying more for food actually mean better ratings?
3. Which cuisines give you the best bang for your buck?
4. Are there any hidden gems (high rating but low volume)?
5. Which areas are totally saturated with restaurants?

## Project Layout
```
food-delivery-analytics/
├── data/
│   ├── raw/swiggy.csv          <- Download the Kaggle CSV and drop it here
│   └── processed/swiggy_clean.csv
├── notebooks/
│   ├── data_cleaning.ipynb
│   ├── eda_analysis.ipynb
│   └── sql_analysis.ipynb
├── sql/
│   └── analysis_queries.sql
├── dashboard/
│   └── app.py                  <- Simple Streamlit UI
├── reports/
│   ├── figures/                <- Generated charts
│   └── insights.md
└── README.md
```

## Setup
If you want to run this yourself, I used `uv` for the virtual env:
```bash
cd food-delivery-analytics
uv venv
source .venv/bin/activate
uv pip install pandas numpy matplotlib seaborn duckdb streamlit plotly faker
```

## Running the Code

### 1. Data Download
Grab the CSV from Kaggle:
https://www.kaggle.com/datasets/abhijitdahatonde/swiggy-restuarant-dataset

Save it as `data/raw/swiggy.csv`. 

### 2. Cleaning
Open up `notebooks/data_cleaning.ipynb` and run it. It'll handle missing values, drop duplicates, cap outliers, and add a few tier-based features. The output gets dumped into `data/processed/swiggy_clean.csv`.

### 3. EDA
Check out `notebooks/eda_analysis.ipynb`. It generates a bunch of charts in `reports/figures/` to give a quick overview of what the dataset looks like.

### 4. SQL Analysis
Run `notebooks/sql_analysis.ipynb`. This uses DuckDB to query the CSV file directly (super handy so you don't have to spin up Postgres). The queries themselves are in `sql/analysis_queries.sql`.

### 5. Dashboard
If you want a quick UI to explore the data:
```bash
streamlit run dashboard/app.py
```

## Notes
Keep in mind this is restaurant-level data, not order-level. We don't have user purchase history, cart abandonment, or CLV stuff. It's strictly about the restaurant landscape (pricing, delivery times, popularity).
