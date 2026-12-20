# Delhi Air Intelligence
### AI-Based Air Pollution Forecasting and Pollution Hotspot Detection System – Delhi

An end-to-end machine learning project that analyses historical PM2.5 concentrations, estimates next-hour pollution, projects monthly concentrations for 2027, and identifies relative pollution hotspots across ten Delhi monitoring stations.

**Developer:** Vishnu Suddamalla  
**Live application:** [Open the Streamlit dashboard](https://delhi-air-pollution-forecasting-q6kryppu8zug9xqnzyrcgr.streamlit.app/) (access may depend on sharing settings)

![Illustrative Delhi Air Intelligence banner](app/assets/home_banner.png)

*AI-generated illustration; not an image of measured air quality.*

## Project Highlights

| Indicator | Result |
|---|---:|
| Original measurements | 7,969,331 |
| Observed PM2.5 records | 708,075 |
| Hourly grid records | 781,259 |
| Monitoring stations | 10 |
| Data period | 2017 – 8 November 2026 |
| 2027 projections | 120 station-months |
| Pre-deployment audit checks passed | 52 / 52 |

## Dashboard Features

- **Home:** project summary, source information and navigation.
- **Historical Analysis:** station and year filters, annual trends, monthly and seasonal patterns, station comparisons and downloadable records.
- **Hourly Prediction:** historical next-hour estimates from the enhanced Random Forest model, comparison with observed values, absolute errors and selectable comparison windows.
- **2027 Forecast:** station-specific monthly projections, indicative uncertainty ranges, component comparisons, heatmaps and downloadable forecasts.
- **Hotspot Detection:** historical and projected relative hotspots, three interactive Folium maps and station-level comparisons.
- **Model Performance:** baseline comparisons, station-wise metrics, historical backtesting, clustering evaluation and audit reports.
- **About Project:** objectives, sources, workflow, methods, limitations and development reports.

The Hourly Prediction, 2027 Forecast and Hotspot Detection pages include a browser-based English text-to-speech assistant with Listen and Stop controls.

## Data Sources and Preparation

| Source | Role |
|---|---|
| XKDR | Primary source of historical and recent air pollution observations used for modeling. |
| CPCB | Reference measurements used for cross-source verification, including a direct comparison at one station. |
| OpenCity | Additional historical records used for cross-source consistency checks. |

Overlapping observations were not blindly combined. Coverage, duplicate timestamps, missing values, extreme readings and possible saturation were examined before modeling. Gaps remain represented as missing values in the hourly grid. Limited forward-fill (up to three hours) was used for selected PM2.5 features, and imputed values were flagged.

## Machine Learning Workflow

```mermaid
flowchart TD
    A[Source verification and coverage checks] --> B[Data cleaning and exploratory analysis]
    B --> C[Station-wise feature engineering]
    C --> D[Chronological supervised learning]
    C --> E[Coverage-qualified monthly aggregation]
    D --> F[Random Forest next-hour model]
    E --> G[Expanding-window monthly backtesting]
    G --> H[Hybrid 2027 monthly projections]
    E --> I[Historical seasonal features]
    I --> J[K-Means clustering and PCA]
    H --> K[Projected hotspot comparison]
    J --> K
    F --> L[Streamlit dashboard and voice assistant]
    H --> L
    K --> M[Folium maps]
    M --> L
    L --> N[GitHub and Streamlit Community Cloud]
```

### Supervised learning

- Candidate methods included persistence, Linear Regression, Random Forest and XGBoost.
- The enhanced Random Forest uses 37 features, including calendar variables, current and lagged PM2.5, rolling statistics, and lagged pollutant and meteorological observations.
- Hourly split: training 2017–2023, validation 2024–2025 and test 2026. Model selection used validation MAE.
- Monthly aggregation retained station-months meeting the 80% observation coverage requirement.
- Feature generation and preprocessing were checked for chronological separation and training-only imputer statistics.

### 2027 forecasting

The final monthly projection combines two approaches selected through expanding-window historical backtesting (2021–2025):

**Hybrid projection = 0.25 × Random Forest prediction + 0.75 × seasonal baseline**

This produces twelve projections for each of ten stations. The indicative lower and upper ranges are based on historical residual quantiles, not guaranteed prediction intervals.

### Unsupervised learning and hotspot detection

Seasonal PM2.5 features were standardized using comparable historical months. K-Means clustering with **K = 2** and a **silhouette score of 0.4061** was selected for the final analysis. PCA supports visualization of the clusters; the clustering itself uses standardized seasonal features.

The following monitoring stations were historical relative hotspots and remain projected relative hotspots in 2027:

- Rohini
- Bawana
- Anand Vihar

These are station-level relative pollution groups, not area-wide air quality safety categories. Three Folium maps show historical hotspots, projected hotspots and their comparison.

![Historical PM2.5 trends by month](visualizations/monthly_pm25.png)

## Verified Model Results

| Evaluation | MAE (µg/m³) | RMSE (µg/m³) | R² |
|---|---:|---:|---:|
| Enhanced Random Forest — hourly 2026 test | 14.0666 | 24.6566 | 0.8930 |
| Original monthly Random Forest — 2026 test | 11.8872 | — | 0.8865 |

- **Hourly:** 70,350 eligible 2026 test records; 8.07% aggregate MAE reduction versus the persistence baseline; 10/10 stations improved.
- **Original monthly:** 94 eligible 2026 station-months.
- **Final monthly hybrid chronological audit:** 9/10 stations outperformed the seasonal baseline. Alipur did not.
- **2027 reproducibility:** all 120 stored projections reproduced to numerical rounding precision.
- **Pre-deployment audit:** 52 checks passed, 0 failed.

MAE and RMSE measure forecast error (lower is better). R² describes explained variance relative to the reference mean and is not a percentage accuracy score. The audit pass rate measures the specified verification checks, not future prediction accuracy.

## Repository Structure

```text
Delhi-Air-Pollution-Forecasting/
├── app/
│   ├── app.py
│   └── assets/
├── data/
│   ├── processed/
│   │   ├── delhi_pm25_cleaned.csv
│   │   ├── station_metadata.csv
│   │   └── ml_ready/
│   │       ├── feature_config.json
│   │       ├── monthly_forecasting.parquet
│   │       └── test.parquet
│   ├── forecasts/
│   ├── hotspots/
│   └── validation/
├── maps/
├── models/
│   ├── best_next_hour_model.joblib
│   ├── best_monthly_model.joblib
│   ├── final_2027_hybrid_model.joblib
│   └── pollution_hotspot_model.joblib
├── notebooks/
├── reports/
├── visualizations/
├── .gitignore
├── requirements.txt
└── README.md
```

Raw data, the large intermediate hourly CSV, and hourly training/validation Parquet files are retained locally and excluded from Git. The published repository is intended to support dashboard inference and review of the development workflow; complete retraining requires restoring the source datasets and intermediate artifacts. Dataset access and redistribution rights should be confirmed before changing repository or app sharing settings.

## Run Locally

Clone the repository (GitHub access may be required):

```bash
git clone https://github.com/vishnusuddamalla/Delhi-Air-Pollution-Forecasting.git
cd Delhi-Air-Pollution-Forecasting
```

Create and activate a Python environment. Local testing was performed with Python 3.10 and the pinned package versions:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app/app.py
```

The Streamlit Community Cloud deployment uses the main branch and the entry point `app/app.py`. Voice playback requires a compatible browser with speech synthesis support. External basemap tiles require a network connection.

## Technology Stack

| Area | Tools |
|---|---|
| Data processing | Python, Pandas, NumPy, PyArrow |
| Machine learning | Scikit-learn, XGBoost (development), Joblib |
| Visualization | Matplotlib, Seaborn, Plotly |
| Geospatial analysis | Folium |
| Application | Streamlit, browser Speech Synthesis |
| Development and deployment | Google Colab, VS Code, Git, GitHub, Streamlit Community Cloud |

## Limitations and Future Improvements

- The 2026 dataset ends on 8 November, and station/date coverage varies. Recorded timestamps are retained without asserting a confirmed timezone.
- The hourly page demonstrates prediction on historical test records, not live sensor forecasting. The model underestimated all eight extreme test observations.
- Some 2026 observations had previously been examined; the audit is not a completely untouched external evaluation. Leakage checks support but cannot prove the absence of all leakage.
- Monthly projections rely on calendar/station variables and seasonal history, not future weather, emissions, or policy information. The hybrid model improves modestly over the baseline overall but is not uniformly superior.
- Actual 2027 accuracy and uncertainty coverage cannot be evaluated until future observations become available.
- Hotspot analysis covers ten stations and incomplete common seasonal coverage. Lower relative pollution does not imply safe air quality.
- Map tiles, fonts and browser voice support may vary by environment.
- Future work: additional stations, verified real-time feeds, extreme-event modeling, external meteorological predictors, and independent evaluation with observed 2027 data.

## Acknowledgements

XKDR, CPCB and OpenCity for the datasets used in this academic/portfolio project. Source data remains subject to its original terms; this repository does not claim ownership of third-party data. Dashboard banner artwork is illustrative and AI-generated.

**Author:** Vishnu Suddamalla  
[GitHub profile](https://github.com/vishnusuddamalla)
