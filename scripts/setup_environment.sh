#!/usr/bin/env bash
# setup_environment.sh
# 7006SCN Machine Learning and Big Data — Environment Setup Script
# Usage: bash scripts/setup_environment.sh (from project root)

set -e

# Get the script directory and project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

echo "=============================================="
echo "7006SCN Environment Setup"
echo "=============================================="
echo "Project root: $PROJECT_ROOT"

# --- Python version check ---
PYTHON_MIN="3.9"
python3 -c "import sys; v=sys.version_info; exit(0 if (v.major,v.minor)>=(3,9) else 1)" \
  && echo "[OK] Python >= 3.9" \
  || { echo "[FAIL] Python 3.9+ required"; exit 1; }

# --- Conda environment ---
if command -v conda &>/dev/null; then
  echo "Creating conda environment from environment.yml ..."
  conda env create -f "$PROJECT_ROOT/environment.yml" --name 7006scn 2>/dev/null \
    || conda env update -f "$PROJECT_ROOT/environment.yml" --name 7006scn
  echo "[OK] Conda env '7006scn' ready"
else
  echo "Conda not found — using pip ..."
  pip install -r "$PROJECT_ROOT/requirements.txt" --quiet
fi

# --- Java check (required by PySpark) ---
if command -v java &>/dev/null; then
  JAVA_VER=$(java -version 2>&1 | awk -F '"' '/version/ {print $2}')
  echo "[OK] Java found: $JAVA_VER"
else
  echo "[WARN] Java not found. PySpark requires Java 8 or 11."
  echo "       Install: sudo apt-get install openjdk-11-jdk"
fi

# --- JAVA_HOME ---
if [ -z "$JAVA_HOME" ]; then
  JAVA_PATH=$(which java 2>/dev/null || echo "")
  if [ -n "$JAVA_PATH" ]; then
    export JAVA_HOME=$(dirname $(dirname $(readlink -f "$JAVA_PATH")))
    echo "  JAVA_HOME auto-set to: $JAVA_HOME"
  fi
fi

# --- Spark config ---
SPARK_CONFIG="$PROJECT_ROOT/config/spark_config.yaml"
if [ -f "$SPARK_CONFIG" ]; then
  echo "[OK] Spark config found: $SPARK_CONFIG"
else
  echo "[WARN] spark_config.yaml not found — using Spark defaults"
fi

# --- Data directories ---
mkdir -p "$PROJECT_ROOT/data"/{raw,processed,samples,schemas}
echo "[OK] Data directories created"

# --- Jupyter kernel ---
if command -v jupyter &>/dev/null; then
  python3 -m ipykernel install --user --name=7006scn --display-name "7006SCN (Python 3)" 2>/dev/null \
    && echo "[OK] Jupyter kernel registered" \
    || echo "[WARN] Could not register Jupyter kernel"
fi

echo ""
echo "=============================================="
echo "Setup complete!"
echo ""
echo "To activate the environment:"
echo "  conda activate 7006scn"
echo ""
echo "To run the pipeline:"
echo "  python scripts/run_pipeline.py --stage all"
echo ""
echo "To open notebooks:"
echo "  jupyter lab notebooks/"
echo "=============================================="
