"""Mapa 2 - coropleta por departamento con geopandas.
Límites: GADM 4.1 (nivel 1). Variable: compromisos abiertos por departamento."""
import unicodedata, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def clave(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return s.upper().replace(" ", "").strip()

dep = gpd.read_file("datos/gadm41_PER_1.json")
print("Polígonos GADM:", len(dep))
# GADM separa Lima departamento y Lima provincia: se unen para tener 25 departamentos
dep["NAME_1"] = dep["NAME_1"].replace({"LimaProvince": "Lima"})
dep = dep.dissolve(by="NAME_1", as_index=False)
dep["clave"] = dep["NAME_1"].map(clave)
print("Departamentos tras unir Lima:", len(dep))

df = pd.read_csv("datos/compromisos-dialogo.csv", sep=";", encoding="latin-1")
df.columns = df.columns.str.strip()
df["clave"] = df["REGIÓN"].map(clave)
n = df.groupby("clave").size().rename("compromisos").reset_index()
sin_pareja = sorted(set(n["clave"]) - set(dep["clave"]))
print("Regiones del CSV sin pareja en el mapa:", sin_pareja)

mapa = dep.merge(n, on="clave", how="left")
print("Compromisos en el CSV:", len(df), "| en el mapa:", int(mapa["compromisos"].sum()))
print("Departamentos con al menos un compromiso:", int(mapa["compromisos"].notna().sum()), "de", len(mapa))
print(mapa.dropna(subset=["compromisos"]).sort_values("compromisos", ascending=False)[["NAME_1", "compromisos"]].head(6).to_string(index=False))

fig, ax = plt.subplots(figsize=(7, 9))
mapa.plot(column="compromisos", cmap="YlOrBr", scheme="quantiles", k=4, legend=True, edgecolor="white", linewidth=0.6, ax=ax,
          missing_kwds={"color": "#E5E7EB", "label": "Sin compromisos registrados"},
          legend_kwds={"title": "Compromisos abiertos", "loc": "lower left", "fmt": "{:.0f}"})
ax.set_title("Compromisos abiertos en espacios de diálogo, por departamento", fontsize=12)
ax.set_axis_off()
fig.text(0.5, 0.03, "Fuente: PCM (datos abiertos, junio 2026) y GADM 4.1", ha="center", fontsize=8, color="#555")
fig.savefig("salidas/mapa2_coropleta.png", dpi=200, bbox_inches="tight")
print("Guardado: salidas/mapa2_coropleta.png")
