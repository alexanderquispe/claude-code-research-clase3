"""Mapa 1 - puntos interactivos con folium.
Compromisos abiertos en espacios de diálogo (PCM, datos abiertos)."""
import pandas as pd, folium
from folium.plugins import MarkerCluster, HeatMap

df = pd.read_csv("datos/compromisos-dialogo.csv", sep=";", encoding="latin-1")
df.columns = df.columns.str.strip()
print("Filas leídas:", len(df))
# Las coordenadas vienen como texto y con errores de digitación: se limpian y se cuenta todo
for c in ("LONGITUD", "LATITUD"):
    limpio = df[c].astype(str).str.replace(",", ".").str.replace(r"[^0-9.\-]", "", regex=True)
    print(f"{c}: valores con caracteres extraños:", int((limpio != df[c].astype(str).str.replace(',', '.')).sum()))
    df[c] = pd.to_numeric(limpio, errors="coerce")
print("Sin coordenadas tras limpiar:", int(df[["LONGITUD", "LATITUD"]].isna().any(axis=1).sum()))
dentro = df["LONGITUD"].between(-81.5, -68.5) & df["LATITUD"].between(-18.5, 0.1)
fuera = df[~dentro]
print("Puntos que caen fuera del Perú:", len(fuera))
print(fuera.groupby(["REGIÓN", "LONGITUD", "LATITUD"]).size().to_string())
# Supuesto explícito: a esas latitudes les falta el signo menos (todo el Perú está al sur del ecuador)
df.loc[~dentro & (df["LATITUD"] > 0), "LATITUD"] *= -1
dentro = df["LONGITUD"].between(-81.5, -68.5) & df["LATITUD"].between(-18.5, 0.1)
pts = df[dentro].copy()
print("Puntos en el mapa:", len(pts), "de", len(df), "| Lugares distintos:", pts[["LONGITUD", "LATITUD"]].drop_duplicates().shape[0])

m = folium.Map(location=[-9.5, -75], zoom_start=6)
color = {"PIP": "#0E7C86", "ACTIVIDAD": "#C05621"}
grupo = MarkerCluster(name="Compromisos").add_to(m)
for _, r in pts.iterrows():
    folium.CircleMarker(
        [r["LATITUD"], r["LONGITUD"]], radius=6, weight=1,
        color=color.get(r["TIPO DE COMPROMISO"], "#555"), fill=True, fill_opacity=0.8,
        popup=folium.Popup(f"<b>{str(r['NOMBRE DEL CASO']).strip()[:90]}</b><br>{r['REGIÓN']} · {r['PROVINCIA']}<br>"
                           f"Tipo: {r['TIPO DE COMPROMISO']}<br>Responsable: {r['NIVEL DE GOBIERNO RESPONSABLE FINAL']}", max_width=320),
    ).add_to(grupo)
HeatMap(pts[["LATITUD", "LONGITUD"]].values.tolist(), name="Mapa de calor", show=False, radius=18).add_to(m)
folium.LayerControl().add_to(m)
m.save("salidas/mapa1_compromisos.html")
print("Guardado: salidas/mapa1_compromisos.html")
