# Ziptto Night Owl – Data Analytics Project

**End-to-End Data Analytics | Python | SQL | Streamlit | Experiment Analysis**

##  Project Overview

Ziptto is a 10-minute grocery delivery platform operating across four cities. The company introduced midnight-to-4 AM delivery and waived delivery fees for a randomly selected group of users.

The objective of this project is to analyze night-time business performance, understand unit economics, evaluate the free-delivery experiment, and provide data-driven recommendations to the CFO.

##  Business Objectives

- Analyze order performance across four cities.
- Compare day and night business performance.
- Calculate GMV, AOV, and contribution margin.
- Evaluate delivery performance and refund rates.
- Analyze customer repeat behavior.
- Measure the impact of free delivery using statistical tests.
- Build an interactive business intelligence dashboard.

##  Technologies Used

- **Python:** Data cleaning, analysis and statistical testing
- **Pandas & NumPy:** Data manipulation
- **SQL & SQLite:** Business analysis and querying
- **Matplotlib, Seaborn & Plotly:** Data visualization
- **Streamlit:** Interactive dashboard
- **SciPy:** Statistical analysis
- **Git & GitHub:** Version control

##  Project Structure

```text
Ziptto_Night_Owl/
│
├── data/
│   ├── raw/
│   └── cleaned/
│
├── notebooks/
│   ├── 03_data_validation.py
│   ├── 04_refund_investigation.py
│   ├── 05_refund_linkage_check.py
│   ├── 06_duplicate_refund_analysis.py
│   ├── 07_order_duplicate_audit.py
│   └── 12_run_sql_analysis.py
│
├── dashboard/
│   └── app.py
│
├── zippto_night_owl.db
├── requirements.txt
└── README.md
```

##  Data Cleaning & Validation

The project involved cleaning and validating more than 340K raw order records.

Key activities:

- Removed exact duplicate rows.
- Excluded test records.
- Standardized city names.
- Converted UTC timestamps to IST where applicable.
- Classified day and night orders.
- Investigated duplicate order IDs.
- Linked refund records with original delivered orders.
- Validated customer, store, rider and experiment data.

### Data Quality Summary

| Metric | Result |
|---|---:|
| Raw order rows | 340,249 |
| Exact duplicate rows removed | 1,133 |
| Test rows excluded | 911 |
| Analysis-ready delivered orders | 316,981 |
| Refund rows | 10,086 |
| Customers | 42,000 |
| Stores | 28 |
| Riders | 240 |

##  Key Business Findings

- Night orders accounted for approximately **16.89%** of orders since launch.
- Night AOV: **₹475.08**
- Day AOV: **₹575.30**
- Night on-time delivery rate: **80.31%**
- Day on-time delivery rate: **66.58%**
- Night repeat customer rate: **85.72%**
- Night contribution margin per order: **-₹22.78**
- Day contribution margin per order: **₹97.17**

Night-time demand shows strong repeat behavior, but night operations face profitability challenges.

##  Free Delivery Experiment

The free-delivery experiment was evaluated by comparing control and treatment groups.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Night orders per assigned user | 0.6501 | 0.7467 |
| Variable contribution per night order | ₹61.99 | ₹37.26 |

**Key findings:**

- Night orders per assigned user increased by approximately **14.85%**.
- The increase in night-order frequency was statistically significant.
- Conversion-rate difference was not statistically significant (p = 0.3773).
- Variable contribution per night order decreased under free delivery.

##  Business Recommendation

Free delivery should not be rolled out universally.

A targeted strategy is recommended:

- Evaluate profitability city by city.
- Focus on improving night-time contribution margins.
- Identify high-value repeat customers.
- Optimize delivery and operating costs.
- Run further experiments before expanding free delivery.

##  Interactive Dashboard

The Streamlit dashboard provides:

- Orders and GMV analysis
- AOV and contribution margin
- Day vs Night comparison
- City-level performance
- On-time delivery and refund analysis
- Customer repeat-rate analysis
- Experiment performance
- Interactive filters by city, period, hour band, week and experiment group
- Ask the Data Chat feature

**Live Dashboard:** https://ziptto-night-owl-en2applpxltqfobnetp9alh.streamlit.app/

##  Run the Project Locally

### 1. Clone the repository

```bash
git clone https://github.com/honey616/Ziptto-Night-Owl.git
cd Ziptto-Night-Owl
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

##  Deliverables

- Data cleaning and validation pipeline
- SQL business analysis
- Statistical experiment evaluation
- Interactive Streamlit dashboard
- CFO recommendation memo
- AI usage and validation reflection

##  Author

**Honey Upadhyay**

**Skills:** Python | SQL | Data Analytics | Machine Learning | Streamlit | Statistical Analysis

---

*This project was developed as part of the India AI Open – Data Analyst (Gen AI) Build Challenge.*
