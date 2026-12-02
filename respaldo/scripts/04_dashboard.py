"""Paso 9 - un tablero (dashboard) en un solo HTML con los mapas, todos con zoom.
Puntos, mapa de calor, coropleta por departamento y celdas + indicadores por distrito de Apurímac."""
import unicodedata, numpy as np, pandas as pd, geopandas as gpd, rasterio, folium, branca.colormap as bc
from folium.plugins import MarkerCluster, HeatMap
from rasterio.mask import mask
from rasterstats import zonal_stats
from matplotlib import cm

def clave(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace(" ", "").strip()

# ---------- datos
df = pd.read_csv("datos/compromisos-dialogo.csv", sep=";", encoding="latin-1"); df.columns = df.columns.str.strip()
for c in ("LONGITUD", "LATITUD"):
    df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ".").str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")
df.loc[df["LATITUD"] > 0, "LATITUD"] *= -1          # supuesto documentado: faltaba el signo menos
df["clave"] = df["REGIÓN"].map(clave)

dep = gpd.read_file("datos/gadm41_PER_1.json")
dep["NAME_1"] = dep["NAME_1"].replace({"LimaProvince": "Lima"})
dep = dep.dissolve(by="NAME_1", as_index=False)
dep["clave"] = dep["NAME_1"].map(clave)
dep = dep.merge(df.groupby("clave").size().rename("compromisos").reset_index(), on="clave", how="left")
dep["geometry"] = dep.geometry.simplify(0.01, preserve_topology=True)

apu = gpd.read_file("datos/gadm41_PER_3.json")
apu = apu[apu["NAME_1"] == "Apurímac"].reset_index(drop=True)
for a in (2000, 2020):
    apu[f"pob_{a}"] = [round(d["sum"] or 0) for d in zonal_stats(apu, f"datos/per_ppp_{a}_1km_Aggregated.tif", stats=["sum"], nodata=-99999)]
apu["cambio_pct"] = ((apu["pob_2020"] / apu["pob_2000"] - 1) * 100).round(1)
with rasterio.open("datos/per_ppp_2020_1km_Aggregated.tif") as src:
    rec, tr = mask(src, [apu.union_all()], crop=True, nodata=src.nodata)
celdas = rec[0].astype(float); celdas[celdas < 0] = np.nan
alto, ancho = celdas.shape
limites = [[tr.f + tr.e * alto, tr.c], [tr.f, tr.c + tr.a * ancho]]
v = np.log10(celdas + 1) / np.nanmax(np.log10(celdas + 1))
rgba = cm.get_cmap("magma")(np.nan_to_num(v)); rgba[np.isnan(celdas), 3] = 0

# ---------- mapa 1: puntos
m1 = folium.Map(location=[-9.5, -75], zoom_start=5)
grupo = MarkerCluster().add_to(m1)
for _, r in df.iterrows():
    folium.CircleMarker([r["LATITUD"], r["LONGITUD"]], radius=6, weight=1, color="#0E7C86", fill=True, fill_opacity=0.8,
                        popup=folium.Popup(f"<b>{str(r['NOMBRE DEL CASO']).strip()[:90]}</b><br>{r['REGIÓN']} · {r['PROVINCIA']}<br>{r['TIPO DE COMPROMISO']}", max_width=300)).add_to(grupo)

# ---------- mapa de calor: los mismos puntos, vistos como concentración
mc = folium.Map(location=[-9.5, -75], zoom_start=5)
HeatMap(df[["LATITUD", "LONGITUD"]].values.tolist(), radius=24, blur=18, min_opacity=0.4).add_to(mc)

# ---------- mapa 2: coropleta
m2 = folium.Map(location=[-9.5, -75], zoom_start=5)
esc2 = bc.LinearColormap(["#CDEBEC", "#2E97A0", "#0B5D66"], vmin=0, vmax=float(dep["compromisos"].max()), caption="Compromisos abiertos")
folium.GeoJson(dep[["NAME_1", "compromisos", "geometry"]].fillna({"compromisos": -1}),
               style_function=lambda f: {"fillColor": "#D9DEE4" if f["properties"]["compromisos"] < 0 else esc2(f["properties"]["compromisos"]),
                                         "color": "white", "weight": 1, "fillOpacity": 0.85},
               tooltip=folium.GeoJsonTooltip(["NAME_1", "compromisos"], aliases=["Departamento", "Compromisos (-1 = sin registro)"])).add_to(m2)
esc2.add_to(m2)

# ---------- mapa 3: celdas y distritos
centro = [float(apu.union_all().centroid.y), float(apu.union_all().centroid.x)]
m3 = folium.Map(location=centro, zoom_start=8)
folium.raster_layers.ImageOverlay(rgba, bounds=limites, opacity=0.8, name="Población 2020 por celda de 1 km").add_to(m3)
esc3 = bc.LinearColormap(["#B5521D", "#EDEFF1", "#1F5FA8"], vmin=-60, vmax=60, caption="Cambio de población 2000-2020 (%)")
folium.GeoJson(apu[["NAME_2", "NAME_3", "pob_2000", "pob_2020", "cambio_pct", "geometry"]], name="Cambio por distrito", show=False,
               style_function=lambda f: {"fillColor": esc3(max(-60, min(60, f["properties"]["cambio_pct"]))), "color": "white", "weight": 1, "fillOpacity": 0.85},
               tooltip=folium.GeoJsonTooltip(["NAME_3", "NAME_2", "pob_2000", "pob_2020", "cambio_pct"], aliases=["Distrito", "Provincia", "Población 2000", "Población 2020", "Cambio (%)"])).add_to(m3)
folium.GeoJson(apu[["NAME_3", "geometry"]], name="Límites de distritos", style_function=lambda f: {"fill": False, "color": "white", "weight": 0.6}).add_to(m3)
esc3.add_to(m3); folium.LayerControl(collapsed=False).add_to(m3)

# ---------- tablero
import html as _h
def marco(m):
    """Cada mapa va en su propio marco, con el mapa completo adentro."""
    return f'<iframe title="mapa" srcdoc="{_h.escape(m.get_root().render())}" style="width:100%;height:520px;border:0;border-radius:10px"></iframe>'

pierden = int((apu["cambio_pct"] < 0).sum())
cifras = [(f"{len(df)}", "compromisos abiertos en espacios de diálogo"), (f"{int(dep['compromisos'].notna().sum())} de {len(dep)}", "departamentos con algún compromiso"),
          (f"{apu.pob_2020.sum():,.0f}".replace(",", " "), "habitantes estimados en Apurímac, 2020"), (f"{pierden} de {len(apu)}", "distritos de Apurímac que perdieron población")]
pagina = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tablero de mapas</title><style>
body{{margin:0;font-family:system-ui,Arial,sans-serif;background:#F6F8F7;color:#14263F}}
header{{background:#0F2D52;color:#F4F7FA;padding:28px 24px}} header h1{{margin:0 0 6px;font-size:30px}} header p{{margin:0;color:#BFD0E0}}
main{{max-width:1200px;margin:0 auto;padding:24px}} .cifras{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:24px}}
.cifra{{background:#fff;border:1px solid #D2DCE5;border-radius:12px;padding:14px 16px}} .cifra b{{display:block;font-size:30px}} .cifra span{{font-size:14px;color:#55627A}}
section{{background:#fff;border:1px solid #D2DCE5;border-radius:14px;padding:18px;margin-bottom:24px}} h2{{margin:0 0 4px;font-size:22px}} section p{{margin:0 0 12px;color:#55627A}}
footer{{max-width:1200px;margin:0 auto;padding:0 24px 32px;font-size:13px;color:#55627A}}</style></head><body>
<header><h1>Tablero de mapas: diálogo y población</h1><p>Cuatro mapas con zoom: puntos, calor, polígonos y celdas. Hecho con folium, geopandas y rasterio.</p></header><main>
<div class="cifras">{''.join(f'<div class="cifra"><b>{a}</b><span>{b}</span></div>' for a, b in cifras)}</div>
<section><h2>1 · Dónde están los compromisos</h2><p>Un punto por compromiso. Acerquen el mapa y toquen un punto.</p>{marco(m1)}</section>
<section><h2>2 · Dónde se concentran: mapa de calor</h2><p>Los mismos 506 puntos. Cuanto más cálido el color, más compromisos alrededor. Al acercarse, la mancha se separa.</p>{marco(mc)}</section>
<section><h2>3 · Compromisos por departamento</h2><p>Pasen el cursor por un departamento. En gris, sin compromisos registrados.</p>{marco(m2)}</section>
<section><h2>4 · Apurímac: población por celda y cambio por distrito</h2><p>Usen el control de capas para cambiar entre la grilla de 1 km y el cambio 2000-2020 por distrito.</p>{marco(m3)}</section>
</main><footer>Fuentes: PCM (datos abiertos, junio 2026), GADM 4.1 y WorldPop (1 km). WorldPop es una estimación, no un censo.</footer></body></html>"""
open("salidas/dashboard.html", "w", encoding="utf-8").write(pagina)
import os; print("Guardado: salidas/dashboard.html,", round(os.path.getsize("salidas/dashboard.html") / 1e6, 2), "MB |", cifras)
