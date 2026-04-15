import polars as pl
import duckdb
from pyiceberg.catalog import load_catalog

# 1. Conectar al catálogo de Iceberg
catalog = load_catalog(
    "local",
    **{
        "type": "sql",
        "uri": "sqlite:////home/jpablo/data-engineering-lab/labs/lab1/data/iceberg_catalog.db",
        "warehouse": "file:///home/jpablo/data-engineering-lab/labs/lab1/data/warehouse",
    },
)

# 2. Extraer de DuckDB (Donde dbt dejó el Silver procesado)
con = duckdb.connect(
    "/home/jpablo/data-engineering-lab/labs/lab1/data/cerveza_db.duckdb"
)
df_silver = con.execute("SELECT * FROM silver_ventas").pl()

# 3. Feature Engineering (Wide Table)
df_gold_ds = df_silver.with_columns(
    [
        pl.col("ventas_unidades").shift(1).alias("ventas_lag_1"),
        pl.col("ventas_unidades")
        .rolling_mean(window_size=7)
        .alias("ventas_rolling_avg_7d"),
    ]
).drop_nulls()

# 4. Persistencia en Iceberg (Gold DS)
table_name = "lab_cerveza.wide_table_ml"
arrow_table = df_gold_ds.to_arrow()

try:
    table = catalog.load_table(table_name)
    # En un lab real podrías hacer overwrite o append
    table.append(arrow_table)
except:
    table = catalog.create_table(table_name, schema=arrow_table.schema)
    table.append(arrow_table)

print(f"Gold DS: Wide Table persistida en Iceberg como {table_name}")
