from pathlib import Path
import pandas as pd
import pyodbc

BASE_DIR = Path(r"C:\BeatMetrics_BI")

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=BeatMetrics_BI;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()
cursor.fast_executemany = True

# Limpiar en orden inverso a FK para recargar limpio
for tabla in [
    "Hechos_Reproducciones",
    "Dim_Dispositivo",
    "Dim_Region",
    "Dim_Cancion",
    "Dim_Artista",
    "Dim_Tiempo",
]:
    cursor.execute(f"DELETE FROM {tabla};")
conn.commit()

# 1. Cargar primero las dimensiones
df_tiempo = pd.read_csv(BASE_DIR / "Dim_Tiempo.csv", encoding="utf-8")
cursor.executemany(
    "INSERT INTO Dim_Tiempo (Id_Tiempo, Fecha, Anio, Mes, Nombre_Mes, Trimestre, Dia_Semana, Es_Fin_Semana) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
    df_tiempo.itertuples(index=False, name=None),
)

df_artista = pd.read_csv(BASE_DIR / "Dim_Artista.csv", encoding="utf-8")
cursor.executemany(
    "INSERT INTO Dim_Artista (Id_Artista, Nombre_Artista, Pais_Origen, Sello_Discografico) VALUES (?, ?, ?, ?)",
    df_artista.itertuples(index=False, name=None),
)

df_cancion = pd.read_csv(BASE_DIR / "Dim_Cancion.csv", encoding="utf-8")
cursor.executemany(
    "INSERT INTO Dim_Cancion (Id_Cancion, Titulo_Cancion, Album, Genero, Anio_Lanzamiento, Duracion_Segundos) VALUES (?, ?, ?, ?, ?, ?)",
    df_cancion.itertuples(index=False, name=None),
)

df_region = pd.read_csv(BASE_DIR / "Dim_Region.csv", encoding="utf-8")
cursor.executemany(
    "INSERT INTO Dim_Region (Id_Region, Pais, Region_Geografica, Idioma_Principal) VALUES (?, ?, ?, ?)",
    df_region.itertuples(index=False, name=None),
)

df_dispositivo = pd.read_csv(BASE_DIR / "Dim_Dispositivo.csv", encoding="utf-8")
cursor.executemany(
    "INSERT INTO Dim_Dispositivo (Id_Dispositivo, Tipo_Dispositivo, Sistema_Operativo, Tipo_Plan) VALUES (?, ?, ?, ?)",
    df_dispositivo.itertuples(index=False, name=None),
)

# 2. Cargar de ultimo la tabla de hechos
df_hechos = pd.read_csv(BASE_DIR / "Hechos_Reproducciones.csv", encoding="utf-8")
cursor.executemany(
    """
    INSERT INTO Hechos_Reproducciones (
        Id_Reproduccion, Id_Tiempo, Id_Cancion, Id_Artista, Id_Region, Id_Dispositivo,
        Cantidad_Reproducciones, Segundos_Escuchados, Cantidad_Saltos, Cantidad_Likes, Ingreso_Estimado_USD
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    df_hechos.itertuples(index=False, name=None),
)

conn.commit()

rango = cursor.execute(
    """
    SELECT MIN(t.Anio), MAX(t.Anio), COUNT(*)
    FROM Hechos_Reproducciones h
    JOIN Dim_Tiempo t ON h.Id_Tiempo = t.Id_Tiempo
    """
).fetchone()

print(f"Carga completa -> Años: {rango[0]} a {rango[1]} | Filas en Hechos: {rango[2]}")
cursor.close()
conn.close()