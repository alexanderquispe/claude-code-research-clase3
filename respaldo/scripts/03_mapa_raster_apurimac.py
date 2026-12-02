"""Mapa 3 - raster: población de WorldPop (grilla de 1 km) recortada a Apurímac.
Indicadores por distrito: población 2000 y 2020, cambio y densidad."""
import numpy as np, pandas as pd, geopandas as gpd, rasterio, matplotlib
from rasterio.mask import mask
from rasterstats import zonal_stats
matplotlib.use("Agg")
import matplotlib.pyplot as plt

dist = gpd.read_file("datos/gadm41_PER_3.json")
apu = dist[dist["NAME_1"] == "Apurímac"].copy().reset_index(drop=True)
print("Distritos de Apurímac en GADM:", len(apu), "| Provincias:", apu["NAME_2"].nunique())

for anio in (2000, 2020):
    ruta = f"datos/per_ppp_{anio}_1km_Aggregated.tif"
    with rasterio.open(ruta) as src:
        if anio == 2000:
            print("Raster del Perú:", src.shape, "celdas | CRS:", src.crs)
        recorte, transf = mask(src, [apu.union_all()], crop=True, nodata=src.nodata)
        perfil = src.profile | {"height": recorte.shape[1], "width": recorte.shape[2], "transform": transf, "compress": "deflate"}
        with rasterio.open(f"salidas/apurimac_pob_{anio}.tif", "w", **perfil) as dst:
            dst.write(recorte)
        if anio == 2000:
            print("Raster recortado a Apurímac:", recorte.shape[1:], "celdas")
    z = zonal_stats(apu, f"salidas/apurimac_pob_{anio}.tif", stats=["sum"], nodata=-99999)
    apu[f"pob_{anio}"] = [d["sum"] or 0 for d in z]

apu["area_km2"] = apu.to_crs(32718).area / 1e6
apu["cambio_pct"] = (apu["pob_2020"] / apu["pob_2000"] - 1) * 100
apu["densidad_2020"] = apu["pob_2020"] / apu["area_km2"]
print(f"Población de Apurímac: {apu.pob_2000.sum():,.0f} (2000) -> {apu.pob_2020.sum():,.0f} (2020)")
print(f"Área total: {apu.area_km2.sum():,.0f} km2")
cols = ["NAME_2", "NAME_3", "pob_2000", "pob_2020", "cambio_pct", "densidad_2020"]
orden = apu.sort_values("cambio_pct", ascending=False)
print("\nLos 5 distritos que más crecieron:"); print(orden[cols].head(5).round(1).to_string(index=False))
print("\nLos 5 que más población perdieron:"); print(orden[cols].tail(5).round(1).to_string(index=False))
print(f"\nDistritos que perdieron población: {(apu.cambio_pct < 0).sum()} de {len(apu)}")
apu.drop(columns="geometry")[["NAME_2", "NAME_3", "area_km2", "pob_2000", "pob_2020", "cambio_pct", "densidad_2020"]].round(2).to_csv("salidas/indicadores_apurimac.csv", index=False)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6))
with rasterio.open("salidas/apurimac_pob_2020.tif") as src:
    datos = src.read(1).astype(float); datos[datos < 0] = np.nan
    b = src.bounds
im = a1.imshow(np.log10(datos + 1), cmap="magma", extent=[b.left, b.right, b.bottom, b.top])
apu.boundary.plot(ax=a1, color="white", linewidth=0.3)
a1.set_title("Población 2020 por celda de 1 km (escala logarítmica)"); a1.set_axis_off()
fig.colorbar(im, ax=a1, shrink=0.6, label="log10(personas + 1)")
lim = 60
apu.plot(column="cambio_pct", cmap="RdBu", vmin=-lim, vmax=lim, legend=True, edgecolor="white", linewidth=0.4, ax=a2,
         legend_kwds={"shrink": 0.6, "label": "Cambio de población 2000-2020 (%)"})
a2.set_title("Cambio de población por distrito, 2000-2020"); a2.set_axis_off()
fig.text(0.5, 0.03, "Fuente: WorldPop (1 km, sin ajustar) y GADM 4.1", ha="center", fontsize=8, color="#555")
fig.savefig("salidas/mapa3_raster_apurimac.png", dpi=200, bbox_inches="tight")
print("Guardado: salidas/mapa3_raster_apurimac.png, salidas/indicadores_apurimac.csv")
