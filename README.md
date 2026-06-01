# 🚚 Truck Delay Classification — End-to-End ML Pipeline

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-1.5.3-150458?logo=pandas)
![AWS](https://img.shields.io/badge/Cloud-AWS_RDS_%26_SageMaker-FF9900?logo=amazon-aws)
![Hopsworks](https://img.shields.io/badge/Feature_Store-Hopsworks-E91E63)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

> **Part 1 of 3** — Data ingestion, exploratory data analysis, and feature engineering pipeline for predicting whether a truck shipment will arrive on time or be delayed.

---

## 📌 Business Problem

Late truck deliveries cost logistics companies in penalties, customer churn, and idle resources. This project builds a production-grade ML pipeline that **classifies shipments as on-time or delayed** before the truck leaves the depot — enabling proactive rerouting, staffing decisions, and customer communication.

**Impact of accurate delay prediction:**

- Reduce operational costs from missed SLAs
- Improve customer satisfaction through reliable ETAs
- Optimise route planning around traffic and weather patterns

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                             │
│  ┌──────────────┐          ┌──────────────┐                    │
│  │  PostgreSQL  │          │    MySQL      │                    │
│  │  (AWS RDS)   │          │  (AWS RDS)   │                    │
│  │  • Routes    │          │  • Drivers   │                    │
│  │  • Rt Weather│          │  • Trucks    │                    │
│  └──────┬───────┘          │  • Traffic   │                    │
│         │                  │  • Schedule  │                    │
│         │                  │  • Wt Weather│                    │
│         │                  └──────┬───────┘                    │
└─────────┼────────────────────────┼────────────────────────────┘
          │    Python (psycopg2 / pymysql)
          ▼                        ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AWS SAGEMAKER NOTEBOOK                        │
│                                                                  │
│  1. EDA  →  2. Preprocessing  →  3. Feature Engineering         │
│                                                                  │
│  Key engineered features:                                        │
│  • Route-avg weather (6h windows)                                │
│  • Origin / destination city weather at departure & arrival      │
│  • Route traffic density & accident flag                         │
│  • is_midnight (overnight shipment indicator)                    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              HOPSWORKS FEATURE STORE                             │
│              Feature Group: final_data (v1)                      │
│              ~50 engineered features · online enabled            │
└─────────────────────────────────────────────────────────────────┘
                           │
                      [Part 2 & 3]
                    Model Training →
                    CI/CD Pipeline
```

---

## 📂 Repository Structure

```
truck-delay-pipeline/
├── notebooks/
│   └── Truck_Delay_Classification.ipynb   # Main analysis notebook
├── src/
│   ├── data_loader.py        # DB connectors + CSV fallback loader
│   ├── preprocessing.py      # Cleaning & type conversions
│   ├── feature_engineering.py# All merge & feature creation logic
│   └── eda_utils.py          # Reusable EDA helper functions
├── sql/
│   ├── analysis_mysql.sql    # MySQL exploratory queries
│   └── analysis_postgres.sql # PostgreSQL exploratory queries
├── data/
│   └── sample/               # Small sample CSVs for local runs
├── .github/
│   └── workflows/
│       └── lint.yml          # CI: flake8 + notebook linting
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📊 Dataset

Seven interrelated tables spanning logistics, weather, and traffic domains:


| Table                 | Source DB  | Rows (approx.) | Description                                      |
| --------------------- | ---------- | -------------- | ------------------------------------------------ |
| `truck_schedule_data` | MySQL      | ~13 K          | Trips with departure, arrival, **delay label**   |
| `city_weather`        | MySQL      | ~3.5 M         | Hourly weather per city                          |
| `traffic_details`     | MySQL      | ~91 M          | Hourly vehicle counts & accident flags per route |
| `drivers_details`     | MySQL      | ~1 K           | Driver demographics, ratings, driving style      |
| `truck_details`       | MySQL      | ~1 K           | Truck age, capacity, fuel type                   |
| `routes_details`      | PostgreSQL | ~1 K           | Origin → destination distances & avg hours       |
| `routes_weather`      | PostgreSQL | ~29 M          | 6-hourly weather per route                       |


---

## 🔍 Key EDA Findings


| Feature         | Observation                      | Implication                             |
| --------------- | -------------------------------- | --------------------------------------- |
| Driver age      | ~Normal, centred 45–50 yrs       | Fatigue risk for longer routes          |
| Experience      | Right-skewed (5–50 yrs)          | Pair senior drivers with complex routes |
| Ratings         | Significant below-5 proportion   | Training opportunity                    |
| Average speed   | **Bimodal** at ~45 mph & ~60 mph | Two distinct driving style clusters     |
| Truck fuel type | Diesel dominant                  | Maintenance schedules differ by type    |
| Delay rate      | ~34% of scheduled trips          | Class imbalance to handle in Part 2     |


---

## ⚙️ Feature Engineering Highlights

### 1 · Route Weather (6-hour windows)

Departure and arrival times are floored/ceiled to 6-hour buckets, date ranges exploded, then merged with `routes_weather`. Aggregated per trip: avg temp, wind, precipitation, humidity, visibility, pressure, and modal weather description.

### 2 · Origin & Destination City Weather

Schedule times rounded to the nearest hour and joined with `city_weather` twice — once for the origin at departure, once for the destination at estimated arrival.

### 3 · Traffic Density & Accident Flag

Schedule times rounded to the nearest hour, then a full hourly date range is exploded and left-joined with `traffic_details`. Aggregated: mean vehicle count and whether **any accident** occurred during the trip window.

### 4 · Overnight Flag (`is_midnight`)

Binary feature: 1 if departure date ≠ arrival date, capturing overnight shipments that carry higher delay risk.

### Final Feature Matrix

~50 features covering route characteristics, weather at origin/destination/en-route, traffic conditions, truck specs, and driver profile — stored as a versioned Hopsworks feature group.

---

## 🛠️ Tech Stack


| Layer          | Tool                        |
| -------------- | --------------------------- |
| Language       | Python 3.10, SQL            |
| Data wrangling | Pandas, NumPy               |
| Visualisation  | Matplotlib, Seaborn         |
| Databases      | PostgreSQL, MySQL (AWS RDS) |
| DB connectors  | psycopg2, PyMySQL           |
| Notebook env   | AWS SageMaker               |
| Feature store  | Hopsworks                   |
| CI             | GitHub Actions (flake8)     |


---

## 🚀 Running Locally (CSV Mode — no AWS required)

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/truck-delay-pipeline.git
cd truck-delay-pipeline

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Place the CSV training data in data/ (see Data section above)
#    Or use the sample CSVs in data/sample/ for a quick smoke-test

# 5. Launch the notebook
jupyter notebook notebooks/Truck_Delay_Classification.ipynb
```

> **AWS / Hopsworks setup** — If you want to run the full cloud pipeline, see the [Setup Guide](docs/setup.md) for instructions on creating the RDS instances and Hopsworks project.

---

## 📄 License

[MIT](LICENSE) — free to use and adapt for personal and commercial projects.