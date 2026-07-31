# BCA Mobile Dashboard

An interactive dashboard analyzing user reviews of the BCA mobile banking
app — sentiment, rating trends, spikes, and review impact over time.

## Features

- Sentiment breakdown of app reviews
- Rating trend over time
- Spike detection (unusual jumps in review volume or sentiment)
- Review impact scoring

## Stack

- Python
- Streamlit (dashboard UI)
- Pandas / NumPy (data processing)
- Plotly (visualizations)

## Setup

1. **Install dependencies**

pip install -r requirements.txt


2. **Run the dashboard**

streamlit run app.py


3. Open the local URL Streamlit prints (usually <http://localhost:8501>).

## Data

CSV files (`dashboard_reviews.csv`, `dashboard_sentiment.csv`,
`dashboard_trend.csv`, `dashboard_spike.csv`, `dashboard_impact.csv`) contain
the review data and pre-computed metrics the dashboard visualizes.
