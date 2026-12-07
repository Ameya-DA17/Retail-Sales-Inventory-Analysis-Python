# 🛒 Retail Sales & Inventory Analysis — Python

An end-to-end **data analysis** project in Python for **UrbanShelf Retail**, a fictional supermarket chain with 10 stores, 6 cities and 105 products. It takes three years of raw, messy sales and inventory data (**1 million+ rows, 8 tables**), cleans it, explores it, and finds out **where, when and why the business loses money**.

> **Data note:** the dataset is **simulated** to behave like real retail data: seasonality, festivals, weather, promotions, stockouts, supplier delays and messy records. The company and every name in it are fictional.

Run it in your browser, with no installation needed:
[![Notebook 1](https://img.shields.io/badge/Open%20in%20Colab-Notebook%201-F9AB00?logo=googlecolab)](https://colab.research.google.com/github/Ameya-DA17/Retail-Sales-Inventory-Analysis-Python/blob/main/notebooks/01_Data_Exploration_and_Cleaning.ipynb)
[![Notebook 2](https://img.shields.io/badge/Open%20in%20Colab-Notebook%202-F9AB00?logo=googlecolab)](https://colab.research.google.com/github/Ameya-DA17/Retail-Sales-Inventory-Analysis-Python/blob/main/notebooks/02_EDA_and_Business_Analysis.ipynb)

![Revenue trend](images/01_revenue_trend.png)

---

## 🎯 Business questions

1. How big is the business, and is it really growing?
2. When does demand peak: by season, weekday, festival and weather?
3. Which stores, categories and products matter most?
4. Do promotions pay for themselves? How price-sensitive is each category?
5. How much revenue is lost to empty shelves, and how much stock is thrown away?
6. Which suppliers can be relied on?

## 📌 Headline findings

| | |
|---|---|
| 💰 **Revenue** | ₹37.7 Cr in 2025, **+11.9% YoY** (bootstrap 95% CI: 9.9% to 14.6%) |
| 📦 **Lost sales** | **₹2.1 Cr** of demand went unserved in 2025 (5.5% of revenue) |
| 🗑️ **Waste** | **₹22.5 L** of perishables expired in 2025 |
| 📉 **Stockouts** | Days with an empty shelf rose from **5.9% → 11.4%** in 2 years |
| 🏷️ **Promotions** | Shelves run empty **2.3× more often** during promotions, and deep discounts almost never pay back |
| 🚚 **Suppliers** | On-time-in-full ranges from **43% to 83%** |

---

## 🗂️ Project structure

```
├── data/raw/                        # 8 tables (gzip CSV): 1.02M daily sales rows, 163K purchase orders,
│                                    # products, stores, suppliers, promotions, weather, holidays
├── notebooks/
│   ├── 01_Data_Exploration_and_Cleaning.ipynb
│   └── 02_EDA_and_Business_Analysis.ipynb
├── src/utils.py                     # shared chart style and ₹ (lakh/crore) formatting
├── images/                          # every chart below + interactive Plotly treemap
└── requirements.txt
```

### The data model

| Table | Rows | What it holds |
|---|---|---|
| `sales_daily` | 1,018,732 | Date × store × product: units, price, discount, promotion, **opening/received/wasted/closing stock** |
| `purchase_orders` | 162,663 | Every order to a supplier: order, expected and received dates, quantities |
| `products` | 105 | Category, brand, MRP, cost, shelf life, supplier, case pack |
| `stores` | 10 | City, region, format (Hypermarket / Supermarket / Express), size |
| `suppliers` | 8 | Promised lead time, payment terms |
| `promotions` | 1,767 | Product, type, dates, discount |
| `weather` | 6,576 | Daily temperature and rainfall per city |
| `holidays` | 33 | Diwali, Holi, Eid, Ganesh Chaturthi, Christmas and more |

---

## 📓 Notebook 1 · Data exploration & cleaning

**Exploration:** shapes, data types, `info()`, `describe()`, cardinality and referential-integrity checks between the tables.

**Data-quality audit** with a reusable function (missing values, duplicate rows, duplicate keys per table). Every fix is recorded in a cleaning log:

| Issue found | Rows | Fix |
|---|---|---|
| Inconsistent store IDs (`'s03 '` vs `'S03'`) | 1,019 | Trim + upper-case |
| Inconsistent categories (`'dairy '`, `'BEVERAGES'`) | 3 | Trim + title-case |
| Same city spelled two ways (Bangalore / Bengaluru) | 1 | Standardised |
| Exact duplicate sales rows (double upload) | 2,033 | Removed |
| Negative and impossible `units_sold` values | 660 | **Rebuilt from the stock ledger** (opening + received − sold − wasted = closing) instead of deleted |
| Missing selling prices | 4,066 | Derived from regular price × (1 − discount) |
| Missing product costs | 3 | Category median margin |
| Missing temperatures | 60 | Interpolated within each city |
| Purchase orders with no receipt date | 150 | Separated "in transit" from "not recorded" |

**Memory optimisation:** categoricals and integer downcasting shrink the sales table from **103 MB to 32 MB (−69%)**.

**Feature engineering:** revenue, cost of goods, gross profit, waste cost, stockout flag, calendar fields, holidays and weather, joined across tables. Clean data is saved as **Parquet**.

---

## 📓 Notebook 2 · EDA & business analysis

### NumPy on real data
- Vectorised maths vs a Python loop on 1 million rows: **~28× faster**.
- Boolean masks, `np.where`, `np.select`, percentiles.
- **Broadcasting**: profit under 5 discount levels × 3 demand responses in one line.
- **Bootstrap confidence interval**: 10,000 resamples to test whether 2025 growth is real.

### SQL inside Python (SQLite)
The data is loaded into an in-memory SQL database and queried with:
- **CTE + `LAG()`** for year-on-year growth by category
- **`RANK() OVER (PARTITION BY store_id …)`** for the top 3 products in every store
- a **3-table `JOIN` + `CASE WHEN`** for the stockout rate by supplier

### When does demand happen?

| Seasonality by category | Diwali build-up |
|---|---|
| ![](images/02_seasonality_heatmap.png) | ![](images/03_diwali_uplift.png) |

| Weekday & payday effect | Temperature effect |
|---|---|
| ![](images/10_weekday_payday.png) | ![](images/11_temperature_effect.png) |

- Beverages peak at **1.27×** and frozen at **1.55×** normal in summer. Snacks run up to **77% above normal** in the week before Diwali.
- Weekends sell **12–20% more**, and the first five days of the month (payday) are higher.
- Each **+1 °C** adds about **3% to beverage** and **5% to frozen** sales (Pearson r = 0.43 and 0.53).

### Where does the money come from?

| Category mix: revenue vs margin | Pareto & ABC-XYZ classification |
|---|---|
| ![](images/04_category_mix.png) | ![](images/05_abc_xyz.png) |

- Staples and dairy bring volume at thin margins; personal care earns the richest margin.
- **45% of store-products generate 80% of revenue.** ABC (value) × XYZ (demand stability) shows where stock control matters most.
- Express stores earn the most revenue per square foot. An **interactive Plotly treemap** (category → sub-category → product) is in `images/interactive_revenue_treemap.html`.

### Do promotions pay off?

![](images/06_promo_uplift.png)

- Uplift is measured against a clean baseline: the same product's previous 28 normal days.
- **Hypothesis test:** deep discounts (21–40%) lift volume more than shallow ones (≤10%): median +50% vs +18%. Confirmed by a **Mann-Whitney U test** (p ≈ 10⁻⁷⁰) and **Welch's t-test**.
- But **almost no deep-discount promotion adds gross profit**, and shelves run empty **2.3× more often** on promotion days.

**Price elasticity** (log-log regression with fixed effects, statsmodels): the % change in sales for a 1% change in price.

| Category | Elasticity | 95% CI | Naive regression (biased) |
|---|---|---|---|
| Snacks | **−2.68** | [−2.86, −2.50] | −0.87 |
| Beverages | **−2.51** | [−2.60, −2.42] | −0.57 |
| Frozen | **−2.44** | [−2.60, −2.28] | −0.52 |
| Household | −2.28 | [−2.38, −2.17] | −0.21 |
| Personal Care | −1.75 | [−1.88, −1.62] | −0.83 |
| Staples | −1.68 | [−1.77, −1.59] | −0.09 |
| Fresh Produce | −1.54 | [−1.67, −1.41] | −0.62 |
| Dairy | **−1.15** | [−1.22, −1.08] | −0.73 |

A naive regression badly underestimates price sensitivity, because prices rose every year *while* the business grew. Comparing each product only with itself within the same month removes that bias.

### Stockouts, lost sales and waste

| Stockouts by category and month | Lost sales vs waste |
|---|---|
| ![](images/07_stockouts.png) | ![](images/08_lost_sales_vs_waste.png) |

- Sales data only shows what was on the shelf. **True demand on stockout days is estimated** from each product's recent normal days, adjusted for weekday.
- Lost sales grew from **₹88 L (2023) to ₹2.1 Cr (2025)** as the business outgrew its old reorder levels.
- A **chi-square test** shows the stockout rate depends on store format: Express stores are worst at 11%.

### Supplier performance

![](images/09_supplier_lead_times.png)

| Supplier | Avg lead time | On time | In full | **OTIF** |
|---|---|---|---|---|
| Coolwave Beverages | 4.7 days | 46% | 93% | **43%** |
| Glow & Care Consumer | 6.2 days | 55% | 94% | 52% |
| PolarBite Frozen Foods | 3.2 days | 59% | 90% | 53% |
| SparkleHome Products | 5.2 days | 57% | 95% | 54% |
| Annapurna Agro Traders | 4.2 days | 60% | 97% | 58% |
| CrunchTime Foods | 3.7 days | 76% | 96% | 73% |
| GreenLeaf Farm Fresh | 1.8 days | 84% | 90% | 76% |
| Sahyadri Dairy Co-op | 1.7 days | 88% | 95% | **83%** |

Lead times are longest in Oct–Nov (Mann-Whitney test), exactly when festival demand peaks.

---

## 🚀 Recommendations

1. **Build festival stock about 3 weeks before Diwali,** and raise summer stock for beverages and frozen.
2. **Re-think promotions:** keep discounts ≤ 10% on low-elasticity categories (dairy, staples), use deep discounts only on elastic ones, and **stock up before every promotion**.
3. **Reset outdated reorder levels,** starting with the new store S10 (~30% stockout rate) and high-value A-class items.
4. **Hold suppliers to OTIF targets,** and plan with their real festive-season lead times.
5. **Order perishables little and often** to cut waste on paneer, curd and fresh produce.

*Next phase (in progress): demand forecasting and a data-driven reorder policy.*

---

## 🛠️ Tech stack

**Python** · pandas · NumPy · Matplotlib · Seaborn · Plotly · SciPy (hypothesis tests) · Statsmodels (regression) · SQLite (SQL in Python) · PyArrow (Parquet) · Jupyter

**Concepts:** data cleaning & validation · memory optimisation · feature engineering · SQL window functions · seasonality analysis · Pareto & ABC-XYZ · hypothesis testing (Mann-Whitney U, Welch's t-test, chi-square) · bootstrap confidence intervals · price elasticity · lost-sales estimation · supplier OTIF

## ▶️ How to run

**In the browser:** click an **Open in Colab** badge above, then **Runtime ▸ Run all**. The first cell downloads the data, and notebook 2 runs notebook 1 for you if needed.

**On your computer:**
```bash
pip install -r requirements.txt
cd notebooks
jupyter notebook        # run 01, then 02 (02 runs 01 automatically if you forget)
```

---

👤 **Ameya Vaidya** — Data Analyst · [LinkedIn](https://www.linkedin.com/in/vaidya-ameya) · [GitHub](https://github.com/Ameya-DA17)
