FROM apache/airflow:2.10.3-python3.12

# Project code runs in its own venv so its dependency pins never collide with
# Airflow's own (docs/ROADMAP.md phase 2: "a separate virtual environment for
# project code"). DAG files only import forecasting.* to read the DAG definition;
# the actual task body runs inside this venv via @task.external_python.
USER root
RUN python -m venv /opt/venvs/forecasting

COPY pyproject.toml README.md /tmp/project/
COPY src /tmp/project/src
RUN /opt/venvs/forecasting/bin/pip install --no-cache-dir /tmp/project \
    && rm -rf /tmp/project

USER airflow
