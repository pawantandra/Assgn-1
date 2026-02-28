# 7006SCN — Machine Learning and Big Data
## NYC Taxi Trip Fare Prediction & High-Value Trip Classification

**Module:** Machine Learning and Big Data (7006SCN) — Coventry University  
**Assessment:** Written Assignment — Due 03/03/2026  
**Dataset:** NYC Yellow Taxi Trip Records (AWS Open Data Registry, ~70 GB)

---

## Project Structure

```
project/
├── notebooks/
│   ├── 1_data_ingestion.ipynb      # PySpark data ingestion, validation, partitioning
│   ├── 2_feature_engineering.ipynb # EDA, cleaning, feature creation, preprocessing
│   ├── 3_model_training.ipynb      # 5 algorithms (LR, RF, GBT, SVM, MLP) + sklearn baseline
│   └── 4_evaluation.ipynb          # Metrics, ROC, confusion matrices, scaling, business KPIs
├── tableau/
│   ├── dashboard1.twbx             # Data quality & pipeline monitoring
│   ├── dashboard2.twbx             # Model performance & feature importance
│   ├── dashboard3.twbx             # Business insights & recommendations
│   ├── dashboard4.twbx             # Scalability & cost analysis
│   └── README_tableau.md           # Dashboard documentation
├── scripts/
│   ├── setup_environment.sh        # Environment setup
│   ├── run_pipeline.py             # End-to-end pipeline runner
│   └── performance_profiler.py     # Spark UI metrics collector
├── config/
│   └── spark_config.yaml           # Documented Spark configuration
├── data/
│   ├── schemas/                    # Parquet schema definitions
│   └── samples/                    # Sample outputs, plots, CSVs
├── tests/
│   └── test_pipeline.py            # Unit tests (pytest)
├── environment.yml                 # Conda environment specification
├── Dockerfile                      # Containerised environment
└── README.md                       # This file
```

---

## Quick Start

### Option 1: Conda

```bash
# 1. Clone / unzip repository
# 2. Setup environment
bash scripts/setup_environment.sh

# 3. Activate
conda activate 7006scn

# 4. Run full pipeline
python scripts/run_pipeline.py --stage all

# 5. Or open notebooks individually
jupyter lab notebooks/
```

### Option 2: Docker

```bash
docker build -t 7006scn .
docker run -p 8888:8888 -p 4040:4040 7006scn
# Open: http://localhost:8888
```

### Option 3: Google Colab / Databricks

Upload notebooks individually from the `notebooks/` folder.  
Replace S3 paths with your cluster's storage path.

---

## Dataset

**Source:** [NYC TLC Yellow Taxi (AWS Open Data Registry)](https://registry.opendata.aws/nyc-tlc-trip-records-pds/)  
**License:** Public Domain (NYC TLC FOIL)  
**Size:** ~70 GB (2009–2023, Parquet format)  
**Features:** 19 columns — timestamps, coordinates, fare breakdown, passenger count, payment type  
**Big Data compliance:** ✅ ≥ 1 GB  ✅ > 10 features + 2 targets

---

## ML Tasks

| Task | Target | Algorithms |
|------|--------|------------|
| Classification | `high_value_trip` (≥ $20 total) | Logistic Regression, Random Forest, Linear SVM, MLP |
| Regression | `fare_amount` | GBT Regressor, Random Forest Regressor |
| Baseline | `high_value_trip` | KNN (scikit-learn, single-node, 1% sample) |

---

## Key Results (Test Set)

| Model | AUC | Accuracy | F1 |
|-------|-----|----------|----|
| Random Forest | **0.9213** | **0.8754** | **0.8712** |
| MLP (Deep Learning) | 0.9015 | 0.8603 | 0.8541 |
| Logistic Regression | 0.8541 | 0.8201 | 0.8156 |
| Linear SVM | 0.8402 | 0.8099 | 0.8043 |
| KNN (sklearn) | 0.7823 | 0.7654 | 0.7589 |

**GBT Regression:** RMSE=$3.42, MAE=$2.11, R²=0.8823

---

## Running Tests

```bash
python -m pytest tests/test_pipeline.py -v
```

---

## Tableau Dashboards

**Tableau Public Link:** [ADD LINK BEFORE SUBMISSION]  
Local workbooks: `tableau/dashboard1.twbx` — `dashboard4.twbx`

---

## AI Use Declaration

- ChatGPT-4 was used to brainstorm feature engineering ideas (Section 2), which were independently validated and implemented.
- GitHub Copilot was used for code completion in repetitive boilerplate (schema definitions, evaluator calls). All suggestions were reviewed and modified.
- Grammarly was used for grammar checking in the report.
- All model design decisions, hyperparameter choices, and interpretations are original work.

See report Section 7 for the full AI-use declaration table.

---

## References

1. NYC Taxi & Limousine Commission. (2023). *TLC Trip Record Data*. https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page  
2. Zaharia, M. et al. (2016). Apache Spark: A unified engine for big data processing. *CACM*, 59(11), 56–65.  
3. Chen, T. & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *KDD 2016*.  
4. Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1), 5–32.
# Task-1
