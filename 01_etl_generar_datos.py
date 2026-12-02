import random
from datetime import date, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(r"C:\BeatMetrics_BI")
STAGING_DIR = BASE_DIR / "staging"
STAGING_DIR.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)
random.seed(42)

meses_es = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
    5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
    9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
}
dias_es = {
    0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
    4: "Viernes", 5: "Sábado", 6: "Domingo"
}

# 1. Dim_Tiempo: 10 años historicos (2017-01-01 a 2026-12-31)
fecha_inicio = date(2017, 1, 1)
fecha_fin = date(2026, 12, 31)
total_dias = (fecha_fin - fecha_inicio).days + 1

dim_tiempo = pd.DataFrame([
    {
        "Id_Tiempo": int((fecha_inicio + timedelta(days=i)).strftime("%Y%m%d")),
        "Fecha": (fecha_inicio + timedelta(days=i)).isoformat(),
        "Anio": (fecha_inicio + timedelta(days=i)).year,
        "Mes": (fecha_inicio + timedelta(days=i)).month,
        "Nombre_Mes": meses_es[(fecha_inicio + timedelta(days=i)).month],
        "Trimestre": ((fecha_inicio + timedelta(days=i)).month - 1) // 3 + 1,
        "Dia_Semana": dias_es[(fecha_inicio + timedelta(days=i)).weekday()],
        "Es_Fin_Semana": 1 if (fecha_inicio + timedelta(days=i)).weekday() >= 5 else 0
    }
    for i in range(total_dias)
])

# 2. Dim_Artista
dim_artista = pd.DataFrame([
    (1, "Nova Pulse", "Estados Unidos", "Pulse Records"),
    (2, "Cumbia del Sur", "Argentina", "Ritmo Austral"),
    (3, "Kairo Beats", "Reino Unido", "Northside Audio"),
    (4, "Solstice Echo", "Canadá", "Maple Sound"),
    (5, "Frecuencia Urbana", "México", "Distrito Sonoro"),
    (6, "Aurelia Strings", "España", "Ibérica Clásica"),
    (7, "Tokyo Driftwave", "Japón", "Kana Synth"),
    (8, "Andes Groove", "Colombia", "Trópico Lab")
], columns=["Id_Artista", "Nombre_Artista", "Pais_Origen", "Sello_Discografico"])

# 3. Dim_Cancion
generos = ["Electronic", "Pop", "Cumbia", "Indie", "Hip-Hop", "Ambient", "Rock"]
dim_cancion = pd.DataFrame([
    {
        "Id_Cancion": cid,
        "Titulo_Cancion": f"Track {cid:02d} - {generos[(cid - 1) % len(generos)]}",
        "Album": f"Álbum {(cid - 1) // 3 + 1}",
        "Genero": generos[(cid - 1) % len(generos)],
        "Anio_Lanzamiento": int(rng.integers(2015, 2027)),
        "Duracion_Segundos": int(rng.integers(145, 295))
    }
    for cid in range(1, 31)
])

# 4. Dim_Region
dim_region = pd.DataFrame([
    (1, "Estados Unidos", "Norteamérica", "Inglés"),
    (2, "México", "Norteamérica", "Español"),
    (3, "Argentina", "Sudamérica", "Español"),
    (4, "Colombia", "Sudamérica", "Español"),
    (5, "España", "Europa", "Español"),
    (6, "Reino Unido", "Europa", "Inglés"),
    (7, "Alemania", "Europa", "Alemán"),
    (8, "Japón", "Asia-Pacífico", "Japonés")
], columns=["Id_Region", "Pais", "Region_Geografica", "Idioma_Principal"])

# 5. Dim_Dispositivo
dim_dispositivo = pd.DataFrame([
    (1, "Smartphone", "Android", "Gratis"),
    (2, "Smartphone", "Android", "Premium"),
    (3, "Smartphone", "iOS", "Premium"),
    (4, "Desktop", "Windows", "Gratis"),
    (5, "Desktop", "Windows", "Premium"),
    (6, "Tablet", "iPadOS", "Familiar")
], columns=["Id_Dispositivo", "Tipo_Dispositivo", "Sistema_Operativo", "Tipo_Plan"])

# 6. Hechos_Reproducciones (15,000 registros distribuidos en los 10 anios)
n_hechos = 15000
t_sel = dim_tiempo.sample(n=n_hechos, replace=True, random_state=42).reset_index(drop=True)
c_sel = dim_cancion.sample(n=n_hechos, replace=True, random_state=101).reset_index(drop=True)
r_sel = dim_region.sample(n=n_hechos, replace=True, random_state=202).reset_index(drop=True)
d_sel = dim_dispositivo.sample(n=n_hechos, replace=True, random_state=303).reset_index(drop=True)

hechos_rows = []
for idx in range(n_hechos):
    t_row = t_sel.iloc[idx]
    c_row = c_sel.iloc[idx]
    r_row = r_sel.iloc[idx]
    d_row = d_sel.iloc[idx]

    # Crecimiento historico gradual de 2017 a 2026 + estacionalidad mensual y fin de semana
    factor_anio = 0.72 + 0.06 * (int(t_row["Anio"]) - 2017)
    factor_mes = 1.0 + 0.16 * np.sin((int(t_row["Mes"]) - 1) * np.pi / 6.0)
    factor_finde = 1.15 if int(t_row["Es_Fin_Semana"]) == 1 else 0.95
    pop_cancion = float(rng.lognormal(mean=0.0, sigma=0.55))

    repro = max(1, int(round(rng.poisson(lam=14 * factor_anio * factor_mes * factor_finde * pop_cancion))))
    ratio_escucha = float(np.clip(rng.normal(loc=0.76, scale=0.13), 0.35, 0.98))
    segundos = int(round(repro * int(c_row["Duracion_Segundos"]) * ratio_escucha))
    saltos = max(0, int(round(repro * float(np.clip(rng.normal(loc=0.19, scale=0.08), 0.02, 0.55)))))
    likes = max(0, int(round(repro * float(np.clip(rng.normal(loc=0.08, scale=0.04), 0.0, 0.28)))))
    tarifa = 0.0042 if d_row["Tipo_Plan"] != "Gratis" else 0.0014
    ingreso = round(repro * tarifa * float(rng.uniform(0.82, 1.24)), 4)

    hechos_rows.append({
        "Id_Reproduccion": idx + 1,
        "Id_Tiempo": int(t_row["Id_Tiempo"]),
        "Id_Cancion": int(c_row["Id_Cancion"]),
        "Id_Artista": int(c_row["Id_Cancion"] % len(dim_artista)) + 1,
        "Id_Region": int(r_row["Id_Region"]),
        "Id_Dispositivo": int(d_row["Id_Dispositivo"]),
        "Cantidad_Reproducciones": repro,
        "Segundos_Escuchados": segundos,
        "Cantidad_Saltos": saltos,
        "Cantidad_Likes": likes,
        "Ingreso_Estimado_USD": ingreso
    })

dim_hechos = pd.DataFrame(hechos_rows)

# --- TRANSFORMACION Y CALIDAD DE DATOS ---
dim_tiempo = dim_tiempo.drop_duplicates(subset=["Id_Tiempo"]).dropna()
dim_artista = dim_artista.drop_duplicates(subset=["Id_Artista"]).dropna()
dim_cancion = dim_cancion[dim_cancion["Duracion_Segundos"] > 0].drop_duplicates(subset=["Id_Cancion"]).dropna()
dim_region = dim_region.drop_duplicates(subset=["Id_Region"]).dropna()
dim_dispositivo = dim_dispositivo.drop_duplicates(subset=["Id_Dispositivo"]).dropna()

valid_t = set(dim_tiempo["Id_Tiempo"])
valid_c = set(dim_cancion["Id_Cancion"])
valid_a = set(dim_artista["Id_Artista"])
valid_r = set(dim_region["Id_Region"])
valid_d = set(dim_dispositivo["Id_Dispositivo"])

dim_hechos = dim_hechos[
    dim_hechos["Id_Tiempo"].isin(valid_t)
    & dim_hechos["Id_Cancion"].isin(valid_c)
    & dim_hechos["Id_Artista"].isin(valid_a)
    & dim_hechos["Id_Region"].isin(valid_r)
    & dim_hechos["Id_Dispositivo"].isin(valid_d)
    & (dim_hechos["Cantidad_Reproducciones"] > 0)
    & (dim_hechos["Segundos_Escuchados"] >= 0)
    & (dim_hechos["Cantidad_Saltos"] >= 0)
    & (dim_hechos["Ingreso_Estimado_USD"] >= 0)
].drop_duplicates(subset=["Id_Reproduccion"]).copy()

for nombre, df in [
    ("Dim_Tiempo", dim_tiempo),
    ("Dim_Artista", dim_artista),
    ("Dim_Cancion", dim_cancion),
    ("Dim_Region", dim_region),
    ("Dim_Dispositivo", dim_dispositivo),
    ("Hechos_Reproducciones", dim_hechos)
]:
    df.to_csv(STAGING_DIR / f"{nombre}_stg.csv", index=False, encoding="utf-8")
    df.to_csv(BASE_DIR / f"{nombre}.csv", index=False, encoding="utf-8")

print(f"ETL 10 años (2017-2026) completado. Filas en Hechos_Reproducciones: {len(dim_hechos)}")