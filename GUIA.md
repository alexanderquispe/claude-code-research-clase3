# Guía paso a paso — Clase 3

Diez pasos. En cada uno: el **pedido** para copiar en Claude Cowork, **qué va a pasar** y **qué revisar** para saber que salió bien.

Hagan primero la versión mínima de cada mapa. Si les queda tiempo, elijan **una** variante.

| Bloque | Pasos | Tiempo |
|---|---|---|
| Durante la exposición | 1 y 2 | |
| 1 · Puntos | 3 a 5 | 30 min |
| 2 · Polígonos | 6 y 7 | 20 min |
| 3 · Celdas | 8 | 20 min |
| 4 · Tablero y publicación | 9 y 10 | 20 min |

---

## Paso 1 · Creen su repositorio desde cero

```
Crea en Documentos/GitHub una carpeta llamada mapas-[apellido] y conviértela en un repositorio de Git. Crea las carpetas datos, scripts y mapas, y un .gitignore que deje fuera la carpeta datos y el entorno de Python. Guarda la primera versión.
```

**Revisen:** en VS Code están las carpetas `datos`, `scripts` y `mapas`; el `.gitignore` nombra `datos/` y `.venv`.

## Paso 2 · Instalen las librerías de mapas

```
Crea un entorno de Python dentro de esta carpeta e instala geopandas, folium, rasterio, rasterstats, mapclassify y matplotlib. Prueba que todas cargan, anota lo instalado en requirements.txt y dime cuánto ocupó.
```

**Revisen:** Cowork muestra que las seis cargaron sin error y existe `requirements.txt`.
**Si rasterio falla:** «instala rasterio desde un paquete ya compilado, sin compilar GDAL». Si sigue fallando, pidan que use Python 3.12.

## Paso 3 · Descarguen los datos de la fuente original

```
Escribe scripts/descargar_datos.py y ejecútalo. Debe bajar estos cinco archivos a la carpeta datos/ y descomprimir los .zip:

1. https://www.datosabiertos.gob.pe/sites/default/files/Compromisos%20Abiertos%20en%20Espacios%20de%20Dialogo_Jun2026.csv
2. https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_PER_1.json.zip
3. https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_PER_3.json.zip
4. https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/2000/PER/per_ppp_2000_1km_Aggregated.tif
5. https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/2020/PER/per_ppp_2020_1km_Aggregated.tif

Al terminar dime el tamaño de cada archivo. Si alguno no baja, dime cuál y por qué.
```

**Qué va a pasar:** WorldPop es lento; puede tardar varios minutos. Sigan con el paso 4 mientras tanto.
**Revisen:** cinco archivos en `datos/`. Los dos `.tif` deben pesar unos 7 MB cada uno: uno más chico es una descarga cortada.
**Si un sitio rechaza la descarga:** abran el enlace en su navegador y guarden el archivo en `datos/`.

## Paso 4 · Su primer mapa: puntos que se pueden tocar

```
Con el CSV de compromisos haz un mapa interactivo con folium: un punto por compromiso, con un popup que muestre el caso, la región y el tipo de compromiso. Usa OpenStreetMap de fondo. Guárdalo en mapas/mapa1_puntos.html y dime cuántas filas tiene el CSV y cuántos puntos pusiste en el mapa.
```

**Revisen:** abran el HTML con doble clic; se abre en el navegador y los puntos responden al clic.
**Variantes:** agrupar los puntos cercanos en círculos con número · un color por tipo de compromiso o por nivel de gobierno · una capa de mapa de calor.

## Paso 5 · Verifiquen las coordenadas (no se salta)

```
Revisa las coordenadas del CSV. Dime cuántas filas no se pudieron leer como número y por qué, y cuántos puntos caen fuera del Perú, con su región y sus coordenadas tal como están escritas. No corrijas nada todavía.
```

**Qué va a pasar:** Claude devuelve las filas con problemas. **Ustedes** deciden qué se corrige; recién entonces lo piden, y que quede anotado en el README.
**Revisen:** filas del CSV = puntos en el mapa + filas excluidas. Después de corregir, ningún punto queda fuera del Perú.
**Al terminar:** «guarda la versión con el mensaje mapa de puntos verificado».

## Paso 6 · Su segundo mapa: una coropleta

```
Con geopandas, cuenta los compromisos por departamento y únelos a los límites de GADM nivel 1. Haz un mapa del Perú coloreado por número de compromisos, con leyenda, título y fuente, y los departamentos sin datos en gris. Guárdalo en mapas/mapa2_coropleta.png a 200 puntos por pulgada.
```

**Variantes:** solo los compromisos a cargo del gobierno nacional · dos mapas lado a lado, con cuatro grupos iguales y con cuatro tramos iguales · los puntos del paso 4 encima de la coropleta.

## Paso 7 · Verifiquen el cruce (no se salta)

```
Muéstrame cómo uniste las dos tablas. ¿Cuántos compromisos hay en el CSV y cuántos quedaron en el mapa? ¿Qué regiones del CSV no encontraron pareja? ¿Cuántos polígonos trae GADM y cuántos departamentos hay en el mapa final?
```

**Revisen:** el total del mapa es igual al del CSV; la lista de regiones sin pareja está vacía; el mapa tiene 25 departamentos.
**Si el mapa sale todo en gris:** falló el cruce de nombres. Los dos archivos no los escriben igual.
**Al terminar:** «guarda la versión con el mensaje coropleta verificada».

## Paso 8 · Su tercer mapa: indicadores de una región

Elijan **un** departamento, de preferencia uno que conozcan.

```
Trabaja solo con el departamento de [su departamento]. Recorta primero los dos rasters de WorldPop a esa región. Calcula por distrito la población de 2000 y de 2020, el cambio porcentual y la densidad. Guarda la tabla en mapas/indicadores.csv y un mapa del cambio por distrito en mapas/mapa3_raster.png.
```

**Qué va a pasar:** debe tardar segundos. Si pasa de un minuto, deténganlo y pregunten: «¿recortaste el raster antes de calcular?».
**Revisen:** ¿la población total de 2020 se parece a la que conocen de su región? Pidan los cinco distritos que más crecieron y los cinco que más cayeron: ¿tienen sentido?
**Variantes:** compromisos por cada 10 000 habitantes, usando esta población · el mapa de la grilla recortada, en escala logarítmica.
**Al terminar:** «guarda la versión con el mensaje indicadores por distrito».

## Paso 9 · Junten todo en un tablero

El producto final es **un tablero (dashboard)**: una sola página con sus mapas, todos con zoom como en Google Maps. Así se ve el del instructor: <https://alexanderquispe.github.io/claude-code-research-clase3/respaldo/salidas/dashboard.html>

```
Arma un tablero en un solo archivo index.html, en la raíz del repositorio, usando folium. Debe tener un título, cuatro cifras clave arriba y mis mapas, uno debajo del otro, todos con zoom y OpenStreetMap de fondo: 1) los puntos de compromisos; 2) un mapa de calor de esos mismos puntos, para ver dónde se concentran; 3) la coropleta por departamento, que muestre el dato al pasar el cursor; 4) mi región, con la grilla de población como una capa y el cambio por distrito como otra capa que se prende y se apaga. Al pie, las fuentes. Ábrelo en mi navegador.
```

**Qué va a pasar:** Claude reutiliza los datos ya limpios de los pasos anteriores y genera una página que se abre con doble clic.
**Revisen:** todos los mapas responden a la rueda del ratón y a los botones + y −; las cifras de arriba coinciden con las que verificaron en los pasos 5, 7 y 8; en el tercer mapa las capas se prenden y se apagan.
**Si un mapa sale en blanco:** «el mapa 2 no se ve en el tablero, revísalo».

## Paso 10 · Publiquen y entreguen

```
Escribe un README.md que explique qué hay en este repositorio: el tablero, los tres mapas, las fuentes con su dirección y fecha de descarga, y los errores que encontré al verificar. Guarda la versión, publica el repositorio en mi cuenta de GitHub como público y activa GitHub Pages desde la rama main para que el tablero se vea en un enlace. Dame los dos enlaces: el del repositorio y el del tablero.
```

**Revisen:** el enlace del tablero abre en una ventana privada (puede tardar un par de minutos la primera vez); no hay ningún `.tif` ni la carpeta `.venv` en el repositorio. Lean el README antes de publicar: lo firman ustedes.

**Entrega:** peguen sus dos enlaces en el [issue de entrega](https://github.com/alexanderquispe/claude-code-research-clase3/issues/1).
