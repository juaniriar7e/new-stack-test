from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

# Variables de entorno para mantener el DAG limpio
LAB_PATH = "/home/jpablo/data-engineering-lab/labs/lab1"
VENV_PATH = "/home/jpablo/data-engineering-lab/shared_venv/bin/activate"

default_args = {
    "owner": "jpablo",
    "depends_on_past": False,
    "start_date": datetime(2026, 4, 14),
    "retries": 0,  # En desarrollo preferimos ver el error inmediato
}

with DAG(
    "pipeline_fullstack_lab1",
    default_args=default_args,
    description="Pipeline End-to-End: Ingesta Iceberg, dbt-DuckDB y Gold DS",
    schedule=None,
    catchup=False,
    tags=["learning", "iceberg", "fullstack"],
) as dag:
    # 1. Tarea de Ingesta (Data Engineering / Iceberg Bronze)
    # Crea el namespace, la tabla y carga los datos crudos
    task_ingesta = BashOperator(
        task_id="ingesta_iceberg_bronze",
        bash_command=f". {VENV_PATH} && cd {LAB_PATH} && python scripts/ingest.py",
    )

    # 2. Tarea de Transformación (Analytics Engineering / Silver)
    # Ejecuta el SQL que limpia la data de Iceberg y la mete en DuckDB
    task_dbt = BashOperator(
        task_id="transformacion_dbt_silver",
        bash_command=f". {VENV_PATH} && cd {LAB_PATH} && dbt run --profiles-dir .",
    )

    # 3. Tarea de Enriquecimiento y DS (Data Science / Iceberg Gold)
    # Genera la Wide Table con Lags y Ventanas, persistiendo en el Lakehouse
    task_ds = BashOperator(
        task_id="feature_engineering_gold_ds",
        bash_command=f". {VENV_PATH} && cd {LAB_PATH} && python scripts/ds_pipeline.py",
    )

    # Definición de dependencias
    task_ingesta >> task_dbt >> task_ds
