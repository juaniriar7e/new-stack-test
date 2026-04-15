# scripts/setup_iceberg.py
from pyiceberg.catalog import load_catalog

# Inicializamos un catálogo local basado en el sistema de archivos
catalog = load_catalog(
    "local",
    **{
        "type": "rest",  # O "sql" si prefieres usar tu Postgres como catálogo
        "uri": "http://localhost:8181",  # Asumiendo un servidor REST local o configuración de archivos
        "warehouse": "path/to/your/warehouse",
    },
)
