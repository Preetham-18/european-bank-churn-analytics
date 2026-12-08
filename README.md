# European Banking Churn Analytics

[![Python](https://img.shields.io/badge/Python-3.10%2B-0B5C7A)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B)](https://streamlit.io/)
[![Dataset](https://img.shields.io/badge/Records-10%2C000%20Accounts-D4AF37)](#data)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

**A segmentation-driven customer churn and deposit-risk analytics framework for European retail banking, evaluating attrition across geography, demographics, product holdings, and account balances across France, Germany, and Spain.**
Built as Project 2 of the Unified Mentor machine learning and data analytics internship.

| | |
|---|---|
| **Live dashboard** | [european-bank-churn-analytics.streamlit.app](https://european-bank-churn-analytics.streamlit.app/) |
| **Research paper** | [docs/European_Bank_Churn_Research_Paper.pdf](docs/European_Bank_Churn_Research_Paper.pdf) |
| **Executive summary** | [docs/Executive_Summary.md](docs/Executive_Summary.md) |

![Dashboard Overview](docs/images/dashboard-overview.png)

## The problem

Retail banks track headline churn rates, yet aggregate percentages hide where revenue and deposit liquidity are actually leaking. Without cohort-level segmentation, leadership cannot continuously answer four operational questions:

1. Which geographic markets and demographic cohorts are driving disproportionate attrition?
2. Is churn concentrated among low-balance accounts or high-value depositors?
3. How do engagement status and product bundling affect customer retention?
4. How much deposit capital can be protected through targeted retention interventions?

Picture a bank managing three regional vaults—France, Germany, and Spain. An overall leak rate of 20% sounds manageable until you discover that one vault is leaking twice as fast as the others while holding nearly double the cash per customer. This project isolates where those leaks occur, quantifies the capital at risk, and models retention ROI.

## Key findings

- **One in five customers exited, putting €185.59M at risk.** Overall portfolio churn stands at **20.37%** (**2,037 of 10,000** accounts), representing **24.26%** of total retail deposits (**€185,588,094.63**).
- **Germany is the primary regional liquidity risk.** German customers churn at **32.44%** (Geographic Risk Index **1.59x**)—more than double Spain (**16.67%**) and France (**16.15%**)—while carrying nearly twice the average balance (**€119,730** vs. **~€62,000**).
- **High-value depositors drive nearly 60% of all exits.** Customers with balances above **€100,000** churn at **25.23%** (**1,211 accounts**, or **59.45%** of total churn), whereas zero-balance accounts (`€0`) churn at **13.82%**.
- **Attrition peaks sharply in the 46–60 age band.** Churn climbs from **7.56%** (`<30`) and **15.30%** (`30–45`) to **51.12%** (`46–60`), before easing to **24.78%** (`60+`). Female customers also exit at a higher rate (**25.07%**) than male customers (**16.46%**).
- **Two products is the retention sweet spot; over-bundling fails.** Customers holding **2 products** churn at just **7.58%**, compared to **27.71%** for 1 product, **82.71%** for 3 products, and **100.00%** for 4 products (60 of 60).
- **Engagement outweighs credit score and tenure.** Inactive members churn at **26.85%** versus **14.27%** for active members (**+12.58 percentage points**), while credit score bands (`19.86%–22.02%`) and tenure groups (`19.51%–21.15%`) remain comparatively flat.

Full methodology, cohort tables, and policy recommendations are detailed in the [executive summary](docs/Executive_Summary.md) and [research paper](docs/European_Bank_Churn_Research_Paper.pdf).

## Dashboard

| Regional Map & Risk Engine | Cohort Sunburst & Matrix | High-Value ROI Simulator |
|---|---|---|
| ![Regional Map](docs/images/regional-map.png) | ![Cohort Matrix](docs/images/cohort-matrix.png) | ![ROI Simulator](docs/images/roi-simulator.png) |

- **Live KPI strip & risk signals:** Dynamically updates portfolio churn rate, deposits at risk (`€M`), high-value churn ratio, engagement drop gap, and peak geographic risk index.
- **Horizontal Glass Ribbon filter bar:** Instant cohort slicing across Country, Age Band, Balance Tier, and Engagement Status with one-click reset.
- **Segmented pill chart switchers:** Toggle in place between a **European Choropleth Map**, **Country Risk Bars**, and **Churn Share Donut** on the left, and an interactive **Cohort Sunburst**, **Age × Country Heatmap**, and **Product Bundling Alert** on the right.
- **Retention ROI Simulator & drill-down:** Interactive slider modeling protected deposits (`€M`) and saved accounts across retention lift scenarios (`5%–50%`), paired with a Salary vs. Balance scatter plot and one-click CSV export of high-value churners.

## The five KPIs

| KPI | Definition |
|---|---|
| Overall Churn Rate | Percentage of total customers in the active slice who exited (`Exited = 1`) |
| Segment Churn Rate | Attrition rate (`%`) and share of total exits (`%`) computed within each cohort dimension |
| High-Value Churn Ratio | Churn rate (`%`) among premium depositors holding account balances above `€100,000` |
| Geographic Risk Index | Regional churn rate divided by overall portfolio churn rate (`> 1.0` indicates elevated regional risk) |
| Engagement Drop Indicator | Percentage-point spread between inactive member churn rate and active member churn rate |

| Metric | France | Germany | Spain | Overall Portfolio |
|---|---|---|---|---|
| Total customers | 5,014 | 2,509 | 2,477 | 10,000 |
| Churned customers | 810 | 814 | 413 | 2,037 |
| Churn rate (%) | 16.15% | 32.44% | 16.67% | 20.37% |
| Geographic Risk Index | 0.79x | 1.59x | 0.82x | 1.00x |
| Average balance (€) | €62,092.64 | €119,730.12 | €61,818.15 | €76,485.89 |
| Share of total churn (%) | 39.76% | 39.96% | 20.27% | 100.00% |

## How it works

```text
Raw CSV (data/European_Bank.csv)
  -> strip column whitespace -> validate 10,000 rows, 0 nulls, 0 duplicate IDs
  -> verify binary flags {0, 1} -> drop Surname & single-year Year (2025) column
  -> derive 5 segmentation dimensions (Geography, Age, Credit Score, Tenure, Balance)
  -> compute KPIs, risk indices & deposit exposure (src/kpi_engine.py)
  -> CLI EDA verification (eda_report.py) & interactive Streamlit studio (app.py)
```

Key design decisions:

- **Zero-balance accounts are preserved as a distinct behavioral tier.** Exactly 3,617 customers hold `Balance = €0.00` (concentrated in France and Spain). Rather than treating zero balances as missing values, they are isolated into a dedicated `Zero-balance` segment (`13.82%` churn), revealing lower attrition than funded accounts.
- **Non-analytical identifiers and constant fields are excluded.** `Surname` (which contains source encoding artifacts) and `Year` (constant `2025` across all rows) are removed after validation so cohort aggregations remain clean.
- **Non-overlapping interval binning.** Age (`<30`, `30–45`, `46–60`, `60+`), Credit Score (`<580`, `580–700`, `>700`), Tenure (`0–2`, `3–6`, `7–10` yrs), and Balance (`0`, `1–100k`, `>100k`) use strict `pd.cut` boundaries so every customer maps to exactly one cohort.
- **Decoupled analytics engine.** All data validation (`src/data_processor.py`) and KPI math (`src/kpi_engine.py`) are separated from the Streamlit UI (`app.py`) and verified directly via `eda_report.py`.

## Project structure

```text
european-bank-churn-analytics/
├── data/
│   └── European_Bank.csv              # 10,000 retail banking customer records
├── docs/
│   ├── Executive_Summary.md           # Stakeholder policy & retention brief
│   ├── European_Bank_Churn_Research_Paper.pdf
│   └── images/
│       ├── dashboard-overview.png     # Full dashboard hero screenshot
│       ├── regional-map.png           # Europe choropleth & risk engine
│       ├── cohort-matrix.png          # Sunburst & Age x Country heatmap
│       └── roi-simulator.png          # High-value ROI simulator & scatter
├── src/
│   ├── data_processor.py              # Ingestion, validation & 5-dimension segmentation
│   └── kpi_engine.py                  # Core KPIs, segment summaries & deposit risk
├── app.py                             # Interactive Streamlit FinTech dashboard
├── eda_report.py                      # CLI exploratory data analysis & KPI verification
├── requirements.txt                   # Runtime dependencies
└── README.md
```

## Quick start

```bash
git clone https://github.com/Preetham-18/european-bank-churn-analytics.git
cd european-bank-churn-analytics

python -m venv venv
venv\Scripts\activate                  # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

python eda_report.py                   # prints full validation & KPI tables
streamlit run app.py                   # launches dashboard at http://localhost:8501
```

## Data

The dataset (`data/European_Bank.csv`) contains 10,000 anonymized retail banking customer records across France, Germany, and Spain supplied with the internship project brief.

| Column | Meaning |
|---|---|
| Year | Reporting cohort year (`2025` across all records; dropped after validation) |
| CustomerId | Unique customer account identifier |
| Surname | Customer surname (dropped during cleaning) |
| CreditScore | Customer creditworthiness score (`350–850`) |
| Geography | Country of residence (`France`, `Germany`, `Spain`) |
| Gender | Customer gender (`Male`, `Female`) |
| Age | Customer age in years (`18–92`) |
| Tenure | Relationship duration with the bank in years (`0–10`) |
| Balance | Current account deposit balance (`€`) |
| NumOfProducts | Number of bank products held (`1–4`) |
| HasCrCard | Credit card ownership indicator (`1 = Yes`, `0 = No`) |
| IsActiveMember | Active engagement indicator (`1 = Active`, `0 = Inactive`) |
| EstimatedSalary | Estimated annual customer salary (`€`) |
| Exited | Target churn indicator (`1 = Churned`, `0 = Retained`) |

## Limitations

- **Single-year cross-sectional snapshot:** All 10,000 records belong to the `2025` reporting cohort, which captures structural segment risk well but cannot measure multi-year seasonality or post-intervention retention lift.
- **Observational variables only:** The dataset lacks exit-survey reasons, fee schedules, digital login timestamps, and competitor rate benchmarks, so findings identify *who* is churning rather than proving root-cause drivers.
- **Small sample sizes in extreme product tiers:** While the 82.71% and 100.00% churn rates for 3-product (`n = 266`) and 4-product (`n = 60`) holders are operationally critical, sample counts in those upper tiers are much smaller than the 1- and 2-product cohorts.

## Tech stack

Python, pandas, NumPy, Plotly, Streamlit, Git and GitHub.

<details>
<summary><b>8-day build log</b></summary>

| Day | What was built |
|---|---|
| 1 | Project architecture, virtual environment, data validation & 5-dimension segmentation (`src/data_processor.py`) |
| 2 | Core KPI engine (`src/kpi_engine.py`) and CLI EDA verification script (`eda_report.py`) |
| 3 | FinTech dark-navy & gold Streamlit dashboard (`app.py`) with horizontal glass ribbon filters |
| 4 | Segmented pill chart switchers, European choropleth map, cohort sunburst, heatmap & Retention ROI Simulator |
| 5 | GitHub repository setup (`Preetham-18/european-bank-churn-analytics`) and Streamlit Community Cloud deployment |
| 6 | Stakeholder Executive Summary (`docs/Executive_Summary.md`) and Research Paper compilation |
| 7 | Project walkthrough & internship reflection video recordings |
| 8 | End-to-end link verification and final submission |

</details>

## Author

**Preetham K P**, Machine Learning Intern, Unified Mentor Pvt. Ltd.

## License

Released under the [MIT License](LICENSE).