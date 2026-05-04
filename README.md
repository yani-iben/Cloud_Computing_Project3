
# Telehealth Market Analytics Pipeline

An automated data engineering pipeline designed to track, store, and visualize real-time bidding metrics for healthcare-related keywords using AWS Lambda, S3, and Chalice.

## 1. Data Source & Motivation
* **Source:** Google Ads Keyword Research API (RapidAPI).
* **Objective:** Track **Cost-Per-Click (CPC)** and **Competition Index** for high-intent keywords like "Virtual Health." 
* **Motivation:** Monitoring these metrics allows healthcare marketing analysts to optimize ad spend and identify intraday market volatility.

## 2. Sampling & Storage
* **Frequency:** Sampled every **6 hours** via AWS EventBridge.
* **Storage Schema:** **AWS S3 Data Lake** using semi-structured JSON.
* **Naming Convention:** `keyword_YYYYMMDD_HHMM.json`.
* **Fields:** Includes `low_bid`, `high_bid`, `competition_index`, and `captured_at`.

## 3. API Resources
| Endpoint | Method | Returns |
| :--- | :--- | :--- |
| `/` | `GET` | API status and metadata. |
| `/current` | `GET` | Most recent bidding metrics. |
| `/plot` | `GET` | Interactive **Chart.js** dashboard with 16-point historical trend. |

## 4. Stretch Goals
* **Decoupled Visualization:** Implemented client-side rendering with Chart.js to reduce server load and cloud credits.
* **Resilient ETL Logic:** Built-in validation that filters malformed S3 objects to maintain dashboard stability.
* **Intraday Granularity:** Captured high-frequency fluctuations to establishes a more robust time-series baseline.

## 5. Live Deployment
The live dashboard can be accessed at:
`https://3fusoou0w3.execute-api.us-east-1.amazonaws.com/api/plot`