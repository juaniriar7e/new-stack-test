-- models/silver_ventas.sql
-- Transformación de la capa Bronze (Iceberg) a Silver (Analítica)

WITH raw_data AS (
    /* Apuntamos al warehouse de Iceberg. 
       Iceberg guarda los datos en data/warehouse/lab_cerveza/ventas_raw/data/
    */
    SELECT * FROM read_parquet('/home/jpablo/data-engineering-lab/labs/lab1/data/warehouse/lab_cerveza/ventas_raw/data/*.parquet')
)

SELECT 
    fecha,
    producto_id,
    precio,
    ventas_unidades,
    promocion,
    -- Regla de negocio: Calcular ingresos y redondear
    ROUND(precio * ventas_unidades, 2) AS ingresos_totales,
    -- Flag para identificar registros con alta demanda
    CASE 
        WHEN ventas_unidades > 150 THEN 1 
        ELSE 0 
    END AS es_outlier_demanda
FROM raw_data
WHERE precio > 0 -- Calidad de datos: Filtro de seguridad
