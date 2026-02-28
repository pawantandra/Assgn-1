# Startup Guide — 7006SCN ML Pipeline

Commands to set up and run the NYC Taxi Trip Fare Prediction & Classification application.

---

## Prerequisites

- **Python** 3.9+ (3.10 recommended)
- **Java** 8 or 11 (required for PySpark)
- **Conda** (optional; use pip if not installed)
- **Docker** (optional; for containerised run)

---

## Option 1: Conda (recommended)

From the **project root**:

```bash
# 1. Set up environment (creates conda env, data dirs, Jupyter kernel)
bash scripts/setup_environment.sh

# 2. Activate the environment
conda activate 7006scn

# 3. Run the full pipeline (ingestion → features → training → evaluation)
python scripts/run_pipeline.py --stage all
```

**Run a single stage:**

```bash
python scripts/run_pipeline.py --stage ingestion    # data ingestion only
python scripts/run_pipeline.py --stage features     # feature engineering only
python scripts/run_pipeline.py --stage training     # model training only
python scripts/run_pipeline.py --stage evaluation   # evaluation only
```

**Open Jupyter Lab (notebooks):**

```bash
conda activate 7006scn
jupyter lab notebooks/
```

---

## Option 2: Pip only (no Conda)

From the **project root**:

```bash
# 1. Create a virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Ensure Java is installed and JAVA_HOME is set (for PySpark)
# e.g. macOS: brew install openjdk@11
#      Linux: sudo apt-get install openjdk-11-jdk

# 4. Run the full pipeline
python scripts/run_pipeline.py --stage all
```

**Open Jupyter Lab:**

```bash
jupyter lab notebooks/
```

---

## Option 3: Docker

From the **project root**:

```bash
# 1. Build the image
docker build -t 7006scn .

# 2. Run the container (Jupyter Lab on port 8888, Spark UI on 4040)
docker run -p 8888:8888 -p 4040:4040 7006scn
```

Then open **http://localhost:8888** in your browser and use the notebooks from the UI.

---

## Run tests

With the environment activated (Conda or venv):

```bash
python -m pytest tests/test_pipeline.py -v
```

---

## Quick reference

| Goal              | Command |
|-------------------|--------|
| One-time setup    | `bash scripts/setup_environment.sh` |
| Activate (Conda)  | `conda activate 7006scn` |
| Full pipeline     | `python scripts/run_pipeline.py --stage all` |
| Single stage      | `python scripts/run_pipeline.py --stage <ingestion\|features\|training\|evaluation>` |
| Jupyter Lab       | `jupyter lab notebooks/` |
| Run tests         | `python -m pytest tests/test_pipeline.py -v` |
| Docker run        | `docker build -t 7006scn .` then `docker run -p 8888:8888 -p 4040:4040 7006scn` |
