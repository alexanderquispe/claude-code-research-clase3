# Clase 3 — Mapas: puntos, polígonos y celdas

Curso **Claude Code for Research** (Q-LAB, PUCP). Tercera clase: hacer tres tipos de mapa con **folium**, **geopandas** y **rasterio**, pidiéndoselo todo a Claude Cowork, y publicar el resultado en un repositorio.

El trabajo es **individual** y **desde cero**: no hay zip de insumos. Cada participante crea su repositorio, descarga los datos de la fuente original y arma sus mapas.

## Qué van a hacer

| Mapa | Tipo de dato | Librería | Resultado |
|---|---|---|---|
| 1 | Puntos: una coordenada por fila | folium | Un mapa interactivo en HTML |
| 2 | Polígonos: un contorno por departamento | geopandas | Una coropleta en PNG |
| 3 | Celdas: una grilla de 1 km sobre el territorio | rasterio | Indicadores de población por distrito de **una región** y su mapa |

El producto final es **un tablero**: una sola página con los tres mapas y un mapa de calor, todos con zoom, publicada con GitHub Pages. **[Vean el del instructor](https://alexanderquispe.github.io/claude-code-research-clase3/respaldo/salidas/dashboard.html)**.

## Cómo empezar

1. Abran Claude Cowork con acceso a su carpeta de Documentos.
2. Sigan la **[guía paso a paso](GUIA.md)**: diez pasos, cada uno con el pedido para copiar y lo que deben revisar.
3. Al terminar, peguen sus enlaces en el **[issue de entrega](https://github.com/alexanderquispe/claude-code-research-clase3/issues/1)**.

## De dónde sale cada dato

Ninguna fuente pide registro. Los enlaces son de descarga directa.

| Qué | Quién lo publica | Peso | Enlace |
|---|---|---|---|
| Compromisos abiertos en espacios de diálogo (506 filas con coordenadas) | PCM, portal de datos abiertos | 0,2 MB | <https://www.datosabiertos.gob.pe/sites/default/files/Compromisos%20Abiertos%20en%20Espacios%20de%20Dialogo_Jun2026.csv> |
| Límites de departamentos del Perú | GADM 4.1, nivel 1 | 0,2 MB | <https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_PER_1.json.zip> |
| Límites de distritos del Perú | GADM 4.1, nivel 3 | 1 MB | <https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_PER_3.json.zip> |
| Población en grilla de 1 km, año 2000 | WorldPop | 7 MB | <https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/2000/PER/per_ppp_2000_1km_Aggregated.tif> |
| Población en grilla de 1 km, año 2020 | WorldPop | 7 MB | <https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/2020/PER/per_ppp_2020_1km_Aggregated.tif> |

Para explorar más: <https://gadm.org/download_country.html> (todos los países) y <https://hub.worldpop.org> (otros años y resoluciones).

## Qué hay en este repositorio

| Archivo o carpeta | Contenido |
|---|---|
| [`GUIA.md`](GUIA.md) | Los diez pasos del ejercicio, con los pedidos listos para copiar |
| [`respaldo/`](respaldo) | Programas y resultados del instructor, para quien se quede atascado. Vienen **sin verificar**, a propósito |

## Fuentes y licencias

- **Compromisos en espacios de diálogo:** Secretaría de Gestión Social y Diálogo, PCM, vía [datosabiertos.gob.pe](https://www.datosabiertos.gob.pe). Descargado el 2 de diciembre de 2026.
- **WorldPop:** población estimada a 1 km, sin ajustar a Naciones Unidas (CC BY 4.0). Es un modelo, no un censo. <https://www.worldpop.org>
- **GADM 4.1:** límites administrativos, de uso libre para fines académicos y no comerciales. Su licencia no permite redistribuirlos, por eso **no están en este repositorio**: cada uno los descarga de la fuente. No son la cartografía oficial del INEI. <https://gadm.org/license.html>
