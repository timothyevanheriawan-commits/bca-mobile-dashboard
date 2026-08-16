# BCA Mobile Dashboard

An interactive dashboard analyzing user reviews of the BCA mobile banking app — topic
modeling, sentiment breakdown, spike detection, and review impact scoring over time.

## Data disclosure

**This repo contains the dashboard and its pre-computed inputs, not the pipeline that
produced them.** The topic-modeling and sentiment-classification step that turned raw
review text into `dashboard_*.csv` was run elsewhere and isn't versioned here — there's no
notebook or script in this repo to audit the methodology from. That's a real gap, disclosed
rather than glossed over: treat the findings below as dashboard output to explore, not as a
result you can independently reproduce from this repo alone.

What's also currently undocumented: the exact source of the review text (Google Play Store
export, scrape, or Kaggle dataset), and which sentiment/topic model was used. The topic
label format (e.g. `0_mantap_bca_gangguan_jam`) is consistent with BERTopic's default naming
convention, but that's an inference from the data, not a confirmed fact from the repo.

## Dataset

- 2,100 reviews, spanning **October 28, 2024 to October 2, 2025** (~1 year)
- Reviews are in Indonesian
- 41 topics identified (topic `-1` is BERTopic's standard "outlier/no clear topic" bucket
  in this labeling convention), each with a short auto-generated name and a
  human-readable topic name (e.g. `Verifikasi Ulang Terus`, `Gagal QRIS dan Saldo Terpotong`)
- Each review is tagged with a topic, a sentiment (Positif/Netral/Negatif), and a timestamp

## What the dashboard shows

- **Sentiment breakdown** per topic (`dashboard_sentiment.csv`) — positive/neutral/negative
  counts and negative-% per topic
- **Rating/volume trend over time** (`dashboard_trend.csv`) — monthly topic frequency
- **Spike detection** (`dashboard_spike.csv`) — month-over-month % jumps in a topic's volume
  (e.g. `Force Close / Aplikasi Keluar` +333.3% in Nov 2024)
- **Review impact scoring** (`dashboard_impact.csv`) — a weighted score combining sentiment
  and frequency per topic

## Snapshot (from the dashboard data, for context — not a substitute for opening the app)

Among topics with at least 100 reviews:

- **Most negative:** `Verifikasi Ulang Terus` (repeated re-verification prompts) — 88.4%
  negative across 172 reviews; `Review Umum (Buka Aplikasi)` — 79.0% negative across 518
  reviews; `Masalah SMS dan OTP` — 75.5% negative across 294 reviews.
- **Most discussed:** `BCA Mobile Mantap/Stabil` (general "works fine" reviews) — 1,742
  reviews, 26.5% negative; `Indikator Merah/Koneksi` (connection issues) — 579 reviews,
  32.1% negative.
- Read together: the highest-volume topic is mildly positive, but three of the five most
  negative topics involve authentication (re-verification, OTP, login) rather than app
  performance — a plausible place to look first if prioritizing fixes, though this hasn't
  been tested for significance and topic assignment itself isn't verified in this repo.

## Known limitations

- The topic-modeling/sentiment pipeline isn't in this repo — findings can't be independently
  re-derived from what's here, only explored via the dashboard
- Review data source/provenance isn't documented
- No significance testing on any of the sentiment or trend differences shown
- Topic `-1` (unclassified reviews) is excluded from the "most negative/discussed" snapshot
  above since it isn't a coherent topic

## Tech stack

Python, Streamlit (dashboard UI), Pandas / NumPy, Plotly (visualizations)

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL Streamlit prints (usually http://localhost:8501).

## Repository structure

```
app.py                      Streamlit dashboard
styles.py                   dashboard theming/components
dashboard_reviews.csv       raw-ish review text, topic, sentiment, timestamp per review
dashboard_sentiment.csv     sentiment counts per topic
dashboard_trend.csv         monthly topic frequency over time
dashboard_spike.csv         month-over-month topic volume spikes
dashboard_impact.csv        weighted impact score per topic
requirements.txt
```

## Future work

- Add the notebook/script that produced the topic and sentiment labels, so the methodology
  can be audited rather than taken on faith
- Document the review data source and collection method
- Track sentiment/topic shift around specific app version releases, if version metadata is
  available in the raw review data
- Add significance testing to the spike-detection output before treating any single spike as
  a real signal rather than noise
