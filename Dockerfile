FROM python:3.10-slim

# Install Java (required by PySpark)
RUN apt-get update && apt-get install -y \
    openjdk-11-jre-headless \
    wget curl git \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

WORKDIR /app

# Copy requirements and install Python deps
COPY environment.yml /tmp/environment.yml
RUN pip install --no-cache-dir \
    pyspark==3.5.0 \
    pyarrow==14.0.0 \
    scikit-learn==1.3.0 \
    numpy==1.26.0 \
    pandas==2.1.0 \
    matplotlib==3.8.0 \
    seaborn==0.13.0 \
    jupyterlab==4.0.0 \
    boto3 \
    s3fs \
    pyyaml \
    tqdm

# Copy project
COPY . /app/

# Expose Jupyter and Spark UI ports
EXPOSE 8888 4040

# Default: start JupyterLab
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--notebook-dir=/app/notebooks"]
