# EDA-Capstone-Project
Data cleaning and exploratory data analysis of 2M+ e-commerce orders (2022–2024) using Python, Pandas, Matplotlib, and Seaborn to uncover return patterns, logistics delays, and profit drivers.

# E-Commerce Transaction Data Cleaning & EDA (2022–2024)

End-to-end data cleaning and exploratory data analysis (EDA) of **2,030,000 e-commerce transactions** across 30 attributes using Python. This project resolves data quality anomalies and uncovers actionable business insights across returns, delivery logistics, payment modes, regional revenue, category margins, customer lifetime value, and seasonal trends.

## Repository Structure

```text
├── capstone_eda.ipynb                      # Complete data cleaning & EDA notebook (Sections A–H)
├── scripts/
│   └── data_cleaning.py                    # Modular 4-phase data cleaning pipeline
├── visualizations/                         # High-resolution charts for Sections A–G
│   ├── section_a_return_analysis.png
│   ├── section_b_delivery_performance.png
│   ├── section_c_payment_analysis.png
│   ├── section_d_regional_performance.png
│   ├── section_e_category_performance.png
│   ├── section_f_customer_segmentation.png
│   └── section_g_monthly_trend.png
└── reports/
    ├── Data Cleaning Report.pdf            # Before/after audit & data quality summary
    ├── Exploratory Data Analysis Report.pdf # Detailed analysis across Sections A–H
    ├── Executive Summary.pdf               # Core metrics & 90-day action plan
    └── EDA Charts Summary.pdf              # Compiled visual portfolio (Sections A–G)
```

# Data Cleaning Pipeline
Raw Dataset: 2,030,000 rows × 30 columns

Cleaned Dataset: 1,997,286 rows × 30 columns (96.91% retention)

# Key Transformations:

- Removed 30,000 duplicate order IDs and 32,714 rows with invalid delivery dates (delivery_date < order_date).

- Standardized mixed date formats (YYYY-MM-DD, DD/MM/YYYY, MM-DD-YYYY) and state abbreviations.

- Recalculated 280,722 mismatched price totals, 90,557 GST entries, and 30,059 shipping fees.

# Key Business Insights
- 17-Day Return Window: Overall return rate is ~15.0% across categories; 80% of all returns occur within 17 days of delivery, with zero correlation (0.0000) to seller ratings.

- ₹1.67M/Year COD-to-UPI Savings: Orders are evenly split (~20% each) across payment modes. Shifting just 20% of annual COD orders (22,245 orders) to UPI saves ₹1.11M–₹2.22M per year (avg. ₹1.67M/year).

- 9-Day Delivery Bottleneck: Median delivery time is 9 days across both same-state and interstate shipments (with ~38% on-time delivery against a 90% SLA target).

- Revenue vs. Margin: Electronics, Beauty, and Furniture lead top-line revenue (~₹154–155 Cr each), while Clothing (42.3%) and Beauty (41.6%) deliver the highest net profit margins.

- Quarterly Stability: Quarterly revenue holds consistently between ₹96.8 Cr and ₹99.5 Cr across 2022–2024, with a predictable February seasonal dip.

# Tech Stack
- Language: Python 3

- Libraries: Pandas, NumPy, Matplotlib, Seaborn

- Environment: Google Colab, GitHub
