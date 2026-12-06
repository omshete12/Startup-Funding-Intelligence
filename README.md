<div align="center">

# 🚀 Startup Funding Intelligence

### Exploring India's startup funding landscape through data analysis and interactive analytics

<p>
  <a href="https://startup-funding-intelligence.streamlit.app/">
    <img src="https://img.shields.io/badge/🚀_Live_Dashboard-Open_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Dashboard">
  </a>
  <a href="https://github.com/omshete12/Startup-Funding-Intelligence">
    <img src="https://img.shields.io/badge/GitHub-View_Repository-181717?style=for-the-badge&logo=github" alt="GitHub Repository">
  </a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Pandas-Data_Analysis-150458?style=flat-square&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/Plotly-Interactive_Charts-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Project-Data_Analytics-18A999?style=flat-square" alt="Data Analytics">
</p>

**Startup Funding Intelligence** is an end-to-end data analytics project that examines historical funding activity in the Indian startup ecosystem. It combines data cleaning, exploratory data analysis, funding-pattern analysis and an interactive Streamlit dashboard.

</div>

---

## 📌 Project Overview

The project explores startup funding records from **2015 to 2020** to understand how recorded funding activity varies across time, industries, cities, investment types and individual startups.

The analysis focuses on questions such as:

- How did recorded startup funding activity change over the years?
- Which industries received the most funding records and disclosed capital?
- Which Indian cities emerged as prominent startup funding hubs in this dataset?
- Which investment types appeared most frequently?
- How concentrated was disclosed funding among individual startups?
- How do undisclosed and lower-bound funding amounts affect the analysis?

### Project at a glance

| Metric | Result |
|---|---:|
| Funding records | **3,044** |
| Original dataset columns | **10** |
| Cleaned dataset columns | **13** |
| Records with positive numeric funding amounts | **2,073** |
| Records without a numeric funding amount | **971** |
| Total disclosed numeric funding | **$38.14 billion** |
| Median disclosed funding amount | **$1.75 million** |
| Average disclosed funding amount | **$18.40 million** |
| Original distinct startup names | **2,459** |
| Standardised startup names in cleaned data | **2,453** |
| Period covered | **2015–2020** |

> **Important:** These figures describe the records available in this dataset, not the complete Indian startup funding market. Funding amounts that were not disclosed cannot be included in monetary calculations. The dashboard includes lower-bound amounts by default; a sidebar control allows them to be excluded from monetary metrics.

---

## 🌐 Live Dashboard

**[Open Startup Funding Intelligence](https://startup-funding-intelligence.streamlit.app/)**

The dashboard is built with Streamlit and Plotly. It provides interactive charts, global filters, startup-level exploration and downloadable filtered data.

### Dashboard sections

| Section | What it covers |
|---|---|
| **Executive Overview** | Key metrics, funding activity over time, leading industries, leading locations and automatically generated observations |
| **Funding Trends** | Yearly funding records, disclosed funding trends, monthly funding and year-over-year comparisons |
| **Industry Intelligence** | Industry-level funding records, disclosed funding, startup participation and sector comparisons |
| **Geographic Intelligence** | City-level funding activity, disclosed funding and location-type distribution |
| **Investment Analysis** | Investment-type mix by record count and disclosed funding |
| **Startup Intelligence** | Searchable startup profiles, funding summaries, funding timelines and top-startup comparisons |
| **Data Explorer** | Searchable filtered records, data-quality summary and CSV export |

### Interactive capabilities

- Global filters for funding year, industry, city, investment type and location type.
- Searchable multiselect filters.
- Dynamic Plotly charts with hover details and chart controls.
- Dark and light appearance options.
- A control to include or exclude lower-bound funding amounts from monetary metrics.
- Search for individual startups and inspect their recorded funding.
- Search the filtered dataset across startup, industry, city, investor and investment type.
- Download the currently filtered records as a CSV file.

---

## 🧭 Project Workflow

```mermaid
flowchart TD
    A["Raw startup funding dataset"] --> B["Initial data inspection"]
    B --> C["Data quality assessment"]
    C --> D["Data cleaning and standardisation"]
    D --> E["Funding amount and date conversion"]
    E --> F["Exploratory data analysis"]
    F --> G["Funding trend analysis"]
    F --> H["Industry and geographic analysis"]
    F --> I["Investment type and startup analysis"]
    G --> J["Cleaned CSV dataset"]
    H --> J
    I --> J
    J --> K["Streamlit + Plotly dashboard"]
    K --> L["Interactive exploration and CSV export"]
```

### Main stages

1. **Data understanding:** inspected dataset dimensions, columns, data types, missing values and category distributions.
2. **Data cleaning:** handled inconsistent text, missing values, malformed dates and non-numeric funding values.
3. **Standardisation:** normalised selected industry, city, investment-type and startup-name values.
4. **Feature preparation:** created cleaned date, funding-year, numeric funding and lower-bound indicator fields.
5. **Exploratory analysis:** examined funding activity by year, industry, city, investment type and startup.
6. **Dashboard development:** built an interactive application to explore the cleaned dataset.

---

## 📂 Dataset

The project uses an Indian startup funding dataset sourced from **Kaggle**. Dataset attribution is to the Kaggle contributor **SRK**.

The original dataset contains **3,044 records and 10 columns**, covering funding activity recorded between 2015 and 2020.

### Original dataset fields

| Column | Description |
|---|---|
| `Sr No` | Record number |
| `Date dd/mm/yyyy` | Original funding date |
| `Startup Name` | Name of the startup |
| `Industry Vertical` | Industry category |
| `SubVertical` | More specific industry classification |
| `City Location` | City recorded for the startup |
| `Investors Name` | Investor or investor names |
| `InvestmentnType` | Type of investment |
| `Amount in USD` | Funding amount as originally recorded |
| `Remarks` | Additional notes, where available |

### Cleaned dataset fields

The cleaned file contains 13 columns:

| Column | Description |
|---|---|
| `Sr No` | Original record number |
| `funding_date` | Parsed funding date |
| `Startup Name` | Original startup name |
| `industry` | Cleaned and standardised industry |
| `SubVertical` | Sub-industry information |
| `city` | Cleaned and standardised city |
| `location_type` | Indicates single-location or multiple-location records |
| `investors` | Cleaned investor information |
| `investment_type` | Standardised investment category |
| `funding_amount_usd` | Numeric funding amount in USD |
| `amount_is_lower_bound` | Boolean indicator for amounts originally marked with a plus sign |
| `funding_year` | Year extracted from the funding date |
| `startup_name_standardized` | Standardised startup name used for grouping |

---

## 🧹 Data Cleaning and Preparation

The raw dataset required several cleaning steps before meaningful analysis could be performed.

### 1. Funding amount cleaning

The original `Amount in USD` column contained values in text format, including:

- Comma-separated numeric values.
- Values containing a `+` suffix.
- `undisclosed`.
- `unknown`.
- `n/a`.
- Missing values.

The cleaning process:

- Removed comma separators from numeric strings.
- Identified values containing `+` and retained this information in `amount_is_lower_bound`.
- Removed the plus sign before numeric conversion.
- Converted valid values to numeric USD amounts.
- Treated `undisclosed`, `unknown` and `n/a` as missing funding values.

**Why the lower-bound flag matters:** an amount recorded with a plus sign represents a lower-bound value, not necessarily an exact funding amount. The project retains this distinction instead of silently treating every value as exact.

### 2. Date cleaning

The original date column contained inconsistent formats and malformed entries. The preparation process:

- Removed unwanted whitespace and encoding artifacts.
- Corrected identified date-format inconsistencies.
- Parsed dates using the day/month/year format.
- Created a standardised `funding_date` field.
- Extracted `funding_year` for time-based analysis.

### 3. Industry standardisation

- Removed leading and trailing whitespace.
- Standardised text casing.
- Normalised selected category variations.
- Preserved missing industry values rather than treating them as real categories.

### 4. City standardisation

Selected city aliases were consolidated to improve geographic comparisons.

Examples:

| Original value | Standardised value |
|---|---|
| Bangalore | Bengaluru |
| Gurgaon | Gurugram |
| Kormangala | Bengaluru |

Records containing multiple locations were identified using the `location_type` field.

### 5. Startup name standardisation

Selected spelling and naming variations were consolidated to reduce duplicate startup groups. Both the original startup name and the standardised name are retained in the cleaned dataset.

---

## 📊 Exploratory Data Analysis — Key Findings

The following findings are based on the cleaned dataset and the analysis performed in the notebook.

### 1. Funding activity varied considerably over time

| Year | Funding records |
|---:|---:|
| 2015 | 936 |
| 2016 | 993 |
| 2017 | 687 |
| 2018 | 310 |
| 2019 | 111 |
| 2020 | 7 |

Recorded funding activity was highest in 2016. The number of records declined substantially after 2017.

### 2. Seed and Private Equity dominated investment records

| Investment type | Share of all funding records |
|---|---:|
| Seed | 45.93% |
| Private Equity | 44.78% |
| Seed / Angel | 4.73% |
| Debt | 0.95% |
| Series A | 0.79% |

Seed and Private Equity together represented approximately **90.71%** of the funding records in the dataset.

### 3. Funding activity was geographically concentrated

Among records with available city information:

| City | Share of records with recorded city |
|---|---:|
| Bengaluru | 29.47% |
| Mumbai | 19.83% |
| New Delhi | 14.80% |
| Gurugram | 11.91% |

Together, these four cities represented approximately **76.01%** of records with available city information.

### 4. Funding amounts were highly right-skewed

| Statistic | Value |
|---|---:|
| Mean disclosed funding | $18.40 million |
| Median disclosed funding | $1.75 million |
| First quartile (Q1) | $486,000 |
| Third quartile (Q3) | $8 million |
| Maximum recorded amount | $3.9 billion |
| Upper outliers identified using IQR | 285 |

The mean is substantially higher than the median because a relatively small number of very large funding records influence the overall distribution.

### 5. Disclosed funding was concentrated among a small number of startups

| Startup group | Share of total disclosed funding |
|---|---:|
| Top 5 startups | 38.70% |
| Top 10 startups | 46.89% |

This indicates that a relatively small group of startups accounts for a substantial share of the disclosed funding recorded in the dataset.

> **Interpretation note:** These are descriptive findings from the available records. They should not be interpreted as complete market shares or proof of causation. Missing funding amounts, reporting coverage and the historical period can affect the observed patterns.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| **Python** | Data preparation and application development |
| **Pandas** | Data cleaning, transformation and analysis |
| **Jupyter Notebook** | Dataset understanding and exploratory analysis |
| **Plotly** | Interactive charts and visual analytics |
| **Streamlit** | Interactive dashboard and web application |
| **Git & GitHub** | Version control and project hosting |
| **Streamlit Community Cloud** | Dashboard deployment |

---

## 🗂️ Repository Structure

```text
Startup-Funding-Intelligence/
│
├── 01_dataset_understanding.ipynb
│
├── app.py
│
├── requirements.txt
│
├── startup_funding.csv
│
├── startup_funding_cleaned.csv
│
└── README.md
```

| File | Purpose |
|---|---|
| `01_dataset_understanding.ipynb` | Initial inspection, cleaning and exploratory analysis |
| `app.py` | Streamlit dashboard application |
| `requirements.txt` | Python package dependencies |
| `startup_funding.csv` | Original raw dataset |
| `startup_funding_cleaned.csv` | Prepared dataset used by the dashboard |
| `README.md` | Project documentation |

---

## ▶️ Run the Project Locally

### 1. Clone the repository

```bash
git clone https://github.com/omshete12/Startup-Funding-Intelligence.git
```

### 2. Move into the project directory

```bash
cd Startup-Funding-Intelligence
```

### 3. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Streamlit application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

### Dependencies

```text
streamlit
pandas
plotly
```

---

## ⚠️ Limitations

- The dataset covers historical records from 2015 to 2020; it does not represent current funding activity.
- Some funding amounts are undisclosed or missing.
- Amounts marked with `+` are lower-bound values. They are retained with a separate indicator, but summing them as numeric values does not make them exact deal amounts.
- Industry and city labels may contain inconsistencies that cannot always be resolved reliably from the source data.
- Some records contain multiple locations, which limits direct city-level interpretation.
- The dataset is observational. The analysis describes patterns and associations; it does not establish causal relationships.
- Results depend on the coverage and accuracy of the original Kaggle dataset.

---

## 🔮 Future Improvements

- Add a dedicated startup comparison feature for comparing multiple companies side by side.
- Add more advanced year-over-year and sector-growth analysis.
- Improve investor-level network and participation analysis.
- Add geographic mapping and richer location-based exploration.
- Add downloadable analytical reports.
- Expand data validation and automated data-quality checks.
- Add more detailed comparisons of exact and lower-bound disclosed funding.

---

## 🎯 What I Learned

Through this project, I worked on:

- Understanding a real-world tabular dataset before analysis.
- Identifying and handling missing and inconsistent data.
- Cleaning numeric values stored as text.
- Parsing and standardising date fields.
- Standardising industry, city and startup categories.
- Performing exploratory data analysis.
- Analysing distributions, outliers and funding concentration.
- Building interactive dashboards with Streamlit and Plotly.
- Making analytical results accessible through a deployed web application.

---

## 📚 Dataset Attribution

The original Indian startup funding dataset was obtained from **Kaggle**, uploaded by **SRK**.

The dataset is used here for educational and analytical purposes. Please refer to the original Kaggle dataset page for its licence and usage conditions.

---

<div align="center">

### If you find this project useful, feel free to explore the repository.

**Built with Python, Pandas, Plotly and Streamlit.**

[Live Dashboard](https://startup-funding-intelligence.streamlit.app/) · [GitHub Repository](https://github.com/omshete12/Startup-Funding-Intelligence)

</div>
