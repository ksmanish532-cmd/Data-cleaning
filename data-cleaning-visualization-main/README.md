# Data Cleaning & Visualization Project

## Overview
This project takes a raw, real-world-style retail sales dataset and puts it through a complete
data cleaning and exploratory data analysis (EDA) workflow: identifying and fixing data quality
issues, analyzing patterns across categories, regions and time, producing professional
visualizations, and surfacing data-backed insights — all wrapped in an interactive Streamlit
dashboard.

> **Note on the dataset:** No source CSV was provided for this exercise. A realistic, intentionally
> messy retail sales dataset (`dataset/raw_data.csv`, 1,225 rows) was synthetically generated —
> complete with genuine missing values, duplicate rows, outliers, inconsistent category labels and
> incorrect data types — so the full cleaning pipeline has real problems to solve. Every chart,
> statistic and insight in this repository is computed directly from that file. To reuse this
> project on your own data, drop your CSV into `dataset/raw_data.csv` and adjust column names in
> the notebook/dashboard where noted.

## Objectives
- Load and profile a raw dataset (shape, dtypes, summary statistics).
- Detect and handle missing values, duplicate records, invalid values and outliers.
- Correct data type issues and standardize inconsistent categorical values.
- Perform univariate, bivariate, correlation and time-trend EDA.
- Generate clearly labelled, professional visualizations.
- Derive concrete, calculation-backed insights (not assumptions).
- Present everything through an interactive, auto-adapting Streamlit dashboard.

## Dataset
`dataset/raw_data.csv` — 1,225 retail order records with the following columns:

| Column | Description |
|---|---|
| OrderID | Unique order identifier |
| OrderDate | Date of order (mixed formats in raw data) |
| CustomerName | Customer identifier |
| Region | Sales region (North/South/East/West) |
| Category / SubCategory | Product category and sub-category |
| ShipMode | Shipping method used |
| PaymentMode | Payment method used |
| UnitPrice | Price per unit (currency-formatted in raw data) |
| Quantity | Units ordered |
| Discount | Discount applied (fraction) |
| Sales | Total sale value |
| Profit | Profit on the order |
| CustomerRating | Customer satisfaction rating (1–5) |

## Data Cleaning
The notebook performs, in order:
- **Data type correction:** strips currency symbols from `UnitPrice` and converts to numeric;
  normalizes two mixed date formats in `OrderDate` into proper datetimes.
- **Categorical standardization:** trims whitespace and normalizes casing across
  `Region`, `PaymentMode`, `ShipMode`, `Category`, `SubCategory`.
- **Duplicate removal:** 24 exact duplicate rows detected and removed.
- **Invalid value correction:** 5 records had impossible negative `Quantity` values, corrected via
  sign-error handling rather than dropped.
- **Missing values:** numeric columns (`UnitPrice`, `Discount`, `CustomerRating`, `Sales`)
  imputed with the median; categorical columns (`Region`, `ShipMode`, `PaymentMode`) imputed
  with the mode — chosen because both are robust to the outliers/skew already present in this data.
- **Outliers:** detected via the IQR method and **capped (winsorized)** rather than deleted, so
  genuinely large orders remain in the dataset without distorting aggregate statistics.

## Exploratory Data Analysis
- **Univariate analysis:** distribution histograms for `Sales`, `UnitPrice`, `Quantity`, `CustomerRating`.
- **Bivariate / group-wise analysis:** total sales by category, average profit by region.
- **Correlation analysis:** heatmap across all numerical fields.
- **Trend analysis:** monthly sales trend from `OrderDate`.
- **Top/bottom performers:** best- and worst-selling categories identified from actual totals.

## Visualizations
All charts are saved to `charts/` as high-resolution PNGs:
- `missing_values.png` — missing value % by column (pre-cleaning)
- `distributions.png` — histograms of key numerical variables
- `outliers.png` — box plots post IQR-capping
- `category_analysis.png` — sales by category & profit by region
- `correlation_heatmap.png` — correlation matrix of numerical fields
- `trends.png` — monthly sales trend line

## Key Insights
1. Electronics is the top-selling category by total sales.
2. The North region has the highest average profit per order.
3. Overall profit margin across the cleaned dataset is ~28%.
4. Average customer rating is ~4.0 out of 5.
5. Discount depth correlates negatively with profit — heavier discounting erodes margin.
6. January 2023 was the strongest month by total sales in this dataset.
7. Cash on Delivery is the most common payment mode.
8. 24 exact duplicate records were identified and removed.
9. 5 records had invalid negative quantities, corrected rather than discarded.
10. IQR-based capping addressed 114 outlier data points across three numeric fields without
    reducing the record count.

*(Full list with computed values is written to `output/key_insights.txt` after running the notebook, and shown live in the dashboard.)*

## Technologies Used
Python, Pandas, NumPy, Matplotlib, Seaborn, Streamlit, Jupyter Notebook.

## Project Structure
```
Data-Cleaning-Visualization/
│
├── dataset/
│   └── raw_data.csv
│
├── output/
│   ├── cleaned_data.csv
│   └── key_insights.txt
│
├── charts/
│   ├── missing_values.png
│   ├── distributions.png
│   ├── outliers.png
│   ├── category_analysis.png
│   ├── correlation_heatmap.png
│   └── trends.png
│
├── Data_Cleaning_Visualization.ipynb
├── dashboard.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation
```bash
pip install -r requirements.txt
```

## Run the Notebook
```bash
jupyter notebook Data_Cleaning_Visualization.ipynb
```
Running all cells regenerates `output/cleaned_data.csv`, `output/key_insights.txt`, and every
chart in `charts/`.

## Run Dashboard
```bash
streamlit run dashboard.py
```
The dashboard reads `output/cleaned_data.csv`, so run the notebook at least once first.

## Conclusion
This project demonstrates a complete, defensible data cleaning and EDA workflow on realistically
messy tabular data — from raw ingestion through to an interactive, stakeholder-facing dashboard.
The cleaning decisions are documented and justified at each step rather than applied blindly, and
every insight presented is traceable to a specific calculation on the cleaned data.
