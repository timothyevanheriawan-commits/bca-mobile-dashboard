# BCA Mobile Dashboard

An interactive analytics dashboard analyzing **2,100 user reviews of the BCA mobile banking app**. The project explores sentiment, recurring user issues, topic frequency, sudden spikes in complaints, and topic-level impact over time.

Built with **Python, Pandas, Plotly, and Streamlit**.

## Key Findings

The dashboard highlights several recurring issues in BCA Mobile user feedback:

* **Repeated verification prompts were highly negative:** `Verifikasi Ulang Terus` recorded **88.4% negative sentiment** across 172 reviews.
* **SMS and OTP problems were also strongly negative:** `Masalah SMS dan OTP` recorded **75.5% negative sentiment** across 294 reviews.
* **General app-opening complaints had high volume and negativity:** `Review Umum (Buka Aplikasi)` recorded **79.0% negative sentiment** across 518 reviews.
* **App stability generated the most discussion:** `BCA Mobile Mantap/Stabil` was the largest topic with **1,742 reviews**, of which 26.5% were negative.
* **Connection issues were another major discussion area:** `Indikator Merah/Koneksi` appeared in 579 reviews, with 32.1% negative sentiment.
* A notable pattern is that several of the most negative topics involve **authentication and access**—particularly re-verification, OTP, and login—rather than general app performance.

These findings are **descriptive rather than causal**. The repository does not currently include statistical significance testing or the original topic-modeling and sentiment-classification pipeline.

## Dashboard Preview

> Add a screenshot of the Streamlit dashboard here.

<!-- Example:
![BCA Mobile Dashboard](assets/dashboard-preview.png)
-->

## What the Dashboard Shows

### Sentiment Analysis

Breaks down positive, neutral, and negative reviews by topic using `dashboard_sentiment.csv`.

Key metrics include:

* Review count by sentiment
* Negative-review percentage
* Sentiment distribution across topics

### Topic Trends

Tracks how frequently topics appear over time using `dashboard_trend.csv`.

This makes it possible to identify topics that become more or less prominent across the review period.

### Spike Detection

Identifies month-over-month increases in topic volume using `dashboard_spike.csv`.

For example, `Force Close / Aplikasi Keluar` experienced a **333.3% increase in review volume in November 2024**.

A spike indicates an unusual change in discussion volume, not necessarily a statistically significant product issue.

### Review Impact Scoring

Ranks topics using a weighted score combining **review frequency and sentiment** from `dashboard_impact.csv`.

This provides a prioritization signal for identifying issues that are both frequently discussed and associated with negative sentiment.

## Dataset

* **2,100 reviews**
* **October 28, 2024 – October 2, 2025**
* Reviews written in **Indonesian**
* **41 identified topics**
* Each review contains a topic, sentiment label, and timestamp
* Topic `-1` represents reviews that were not assigned to a coherent topic and is excluded from the topic-level findings above

## Data & Methodology Note

This repository contains the **dashboard and its pre-computed analytical outputs**, rather than the original NLP pipeline.

The topic-modeling and sentiment-classification process that produced the `dashboard_*.csv` files was performed separately and is not currently versioned in this repository. As a result, the analytical results **cannot be fully reproduced from the repository alone**.

The exact review data source and collection method are also not currently documented, and the original topic-modeling and sentiment-classification configurations are unavailable.

This limitation is disclosed intentionally so that the dashboard results are not presented as independently reproducible when they are not.

## Limitations

* The original topic-modeling and sentiment-classification pipeline is not included.
* The source and collection method of the review dataset are not documented.
* No statistical significance testing is currently applied to sentiment differences or detected spikes.
* Topic `-1` is excluded from topic-level rankings because it represents unclassified/outlier reviews.
* Topic labels and sentiment classifications should therefore be interpreted as **analytical outputs**, not ground-truth classifications.

## Tech Stack

* **Python**
* **Streamlit** — interactive dashboard
* **Pandas / NumPy** — data processing
* **Plotly** — visualization

## Setup

Clone the repository and install the required dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard:

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit, usually:

```text
http://localhost:8501
```

## Repository Structure

```text
app.py                      Streamlit dashboard
styles.py                   Dashboard styling/components
dashboard_reviews.csv       Review text, topic, sentiment, and timestamp
dashboard_sentiment.csv     Sentiment counts by topic
dashboard_trend.csv         Monthly topic frequency
dashboard_spike.csv         Month-over-month topic volume changes
dashboard_impact.csv        Weighted topic impact scores
requirements.txt            Python dependencies
```

## Future Improvements

* Add the original topic-modeling and sentiment-classification pipeline for full reproducibility.
* Document the review data source and collection methodology.
* Track topic and sentiment changes around specific BCA Mobile app releases when version metadata is available.
* Add statistical significance testing to distinguish meaningful changes from potential noise.
* Evaluate topic and sentiment classification quality using manually labeled samples.

## Project Goal

The project demonstrates how **unstructured customer feedback can be transformed into structured analytical signals** for product and business decision-making.

The dashboard is intended to help identify:

**What are users complaining about? → How negative are those complaints? → How frequently do they occur? → Which issues may deserve further investigation?**
