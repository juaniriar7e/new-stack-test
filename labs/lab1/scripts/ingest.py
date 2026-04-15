import polars as pl
from pyiceberg.catalog import load_catalog
import numpy as np
from datetime import datetime, timedelta
import os

# 1. Configurar Catálogo Local de Iceberg
# Usamos un archivo sqlite local para guardar la metadata del Lakehouse
catalog = load_catalog(
    "local",
    **{
        "type": "sql",
        "uri": "sqlite:////home/jpablo/data-engineering-lab/labs/lab1/data/iceberg_catalog.db",
        "warehouse": "file:///home/jpablo/data-engineering-lab/labs/lab1/data/warehouse",
    },
)

# 2. Crear el namespace si no existe
if "lab_cerveza" not in catalog.list_namespaces():
    catalog.create_namespace("lab_cerveza")

# 3. Generar Datos Sintéticos con Polars
np.random.seed(42)
days = 100
start_date = datetime(2026, 1, 1)
dates = [start_date + timedelta(days=i) for i in range(days)]

df = pl.DataFrame(
    {
        "fecha": dates,
        "producto_id": [1] * days,
        "precio": np.random.uniform(10, 15, days),
        "ventas_unidades": np.random.randint(50, 200, days),
        "promocion": np.random.choice([0, 1], days),
    }
)

# 4. Persistencia en Iceberg (Bronze)
# Convertimos de Polars a PyArrow (lenguaje universal de Iceberg)
table_name = "lab_cerveza.ventas_raw"
arrow_table = df.to_arrow()

if table_name in [
    f"{n[0]}.{t[1]}"
    for t in catalog.list_tables("lab_cerveza")
    for n in [("lab_cerveza",)]
]:
    table = catalog.load_table(table_name)
    table.append(arrow_table)
else:
    table = catalog.create_table(table_name, schema=arrow_table.schema)
    table.append(arrow_table)

print(f"Bronze: Datos cargados en tabla Iceberg: {table_name}")
