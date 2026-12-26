# Chile 3D · Atlas, maquetas y amenazas

![GeoIAN](https://img.shields.io/badge/GeoIAN-An%C3%A1lisis%20Geoespacial-21A9D8) ![Datos](https://img.shields.io/badge/datos-USGS%20%C2%B7%20NOAA%20%C2%B7%20NASA-E8772A)

Mapa web 3D de Chile con 52 hitos: la cumbre más alta de cada región, paisajes naturales y sitios patrimoniales. Cada hito tiene ficha, archivo de imágenes, maqueta 3D tipo diorama y un **módulo de gestión del riesgo de desastres**.

**Demo:** https://ayam-arias.github.io/chile-3d/ · enlace directo a un hito: `#barrio-historico-de-valparaiso`

## Funciones
- Mapa 3D de Chile sobre DEM con imagen satelital, buscador, filtros y recorrido por las cumbres.
- **Globo terráqueo manipulable** (MapLibre GL JS 5): se gira e inclina con clic derecho o Ctrl + arrastrar, tiene botones de giro ±45° y alterna con mapa plano.
- **Vista cenital**: vista vertical con el norte arriba y la rotación bloqueada; se mantiene al volar a cada hito.
- **16 regiones de Chile** con límites, nombre y número romano. Al hacer clic en una región se filtran sus hitos.
- **Música según la zona observada**: composición original generada en tiempo real con instrumentos sintetizados. Altiplano: quena, charango y bombo. Desierto: quena y viento. Norte Chico: charango. Centro: guitarra de tonada en 6/8. Sur: marimba, lluvia y aves. Patagonia: acordeón en vals y viento. Rapa Nui: ukelele y olas.
- **Vegetación por bioma en la maqueta**: sin bosque en el desierto de Atacama ni en la puna (solo oasis y tola o yareta), cactáceas en el Norte Chico, bosque esclerófilo en el centro, bosque siempreverde con araucarias en el sur, lenga en Patagonia y matorral en la estepa. En modo satélite, el verdor se filtra por tono para descartar lagunas y relaves turquesa.
- Ficha por hito con resumen e imagen de Wikipedia y archivo de Wikimedia Commons (filtro de imágenes anteriores a 1980).
- Maqueta 3D: DEM con ortoimagen, corte geológico, bosque 3D, ríos por acumulación de flujo D8, luz según la hora y sonido ambiente.
- **Capas de amenaza en el mapa:** sismos (USGS, filtro de magnitud, color por profundidad), run-ups de tsunami (NOAA NCEI), remociones en masa (NASA COOLR), focos de calor activos (NASA FIRMS), volcanes y puntos de encuentro por tsunami (SENAPRED), con ventana emergente por evento.
- **Relaves y concesiones mineras:** 828 depósitos de relaves (Sernageomin, 2026), con los 333 que están a menos de 2 km de un río o lago, y 104.396 concesiones: por comuna de lejos y una por una de cerca (Sernageomin, 21-04-2026). Los datos y el método están en [geo-los-bronces](https://github.com/ayam-arias/geo-los-bronces). Una concesión no es una mina ni indica contaminación.
- **SENAPRED en cada ficha:** consulta en vivo al Visor Chile Preparado: si el hito está en área de evacuación por tsunami, punto de encuentro más cercano, peligro volcánico, volcanes activos cercanos y recurrencia de incendios.
- **Probabilidad de recurrencia por hito:** sismos M ≥ 6, 7 y 8, tsunamis con run-up ≥ 1 m y ≥ 5 m, y remociones en masa. Incluye tasa anual, periodo de retorno, probabilidad en 10 y 50 años, nivel semafórico y gráfico de Gutenberg-Richter.
- **Escenarios 3D en la maqueta:**
  - susceptibilidad de laderas por pendiente;
  - trayectorias de aluviones (flujos de detritos) por la red D8;
  - aludes con zonas de inicio, trayectoria y llegada;
  - inundación por tsunami (bañera conectada) con cota regulable y subida animada;
  - nube de hipocentros bajo el bloque a escala 1:1, que muestra la subducción de la placa de Nazca;
  - **SENAPRED**: áreas de evacuación por tsunami, puntos de encuentro y peligro volcánico oficiales sobre el DEM;
  - **Incendios**: recurrencia oficial de incendios forestales y focos FIRMS de los últimos 7 días en el bloque.
- Captura PNG de la maqueta, tecla Esc y enlace directo por `#hito`.

## Casos: Los Bronces y el río Mapocho
Pestaña **Casos**, con enlace directo `#caso-los-bronces`. Situación al 23-12-2026.
- **Mapa:** ruta del agua por tramos (104 km), seis descargas, trece muestras, agua del tranque Pérez Caldera en 13 fechas, plantas de agua potable, faena, estaciones DGA, áreas protegidas y glaciares. Cada elemento muestra su fuente.
- **Línea de tiempo** del 28-10 al 23-12-2026 y recorrido de la cámara río abajo.
- **Gráficos:** superficie y cotas del tranque, manganeso frente a la norma de riego, perfil del cauce y comparador Sentinel-2.
- **Aguas abajo:** humedal del Maipo, migración de la gaviota de Franklin y zona de influencia del río en el mar (sin contaminación confirmada). La línea hasta el mar y la ruta migratoria son esquemáticas.
- **Maqueta 3D:** escenario "Los Bronces" en los hitos de la mina y de Los Almendros.

`data/los_bronces.json` se genera con `scripts/caso_los_bronces.py` a partir de las capas GeoJSON del estudio. No se actualiza con el cron. Es un trabajo independiente con datos públicos; no es un documento oficial.

## Metodología (resumen)
| Amenaza | Fuente | Método |
|---|---|---|
| Sismos | USGS ComCat, radio 300 km, M ≥ 5 desde 1973 y M ≥ 7 desde 1900 | Desagrupamiento de réplicas (Gardner y Knopoff, 1974). Valor b por máxima verosimilitud (Aki, 1965) con corrección de Utsu (1965). Tasas de Gutenberg-Richter contrastadas con la tasa observada desde 1900. |
| Tsunamis | NOAA NCEI Global Historical Tsunami Database, radio 50 km, desde 1900 | Eventos distintos con run-up ≥ 1 m y ≥ 5 m, con validez probable o definitiva. |
| Remociones | NASA COOLR / Global Landslide Catalog, radio 50 km, desde 2007 | Frecuencia de reportes. El catálogo subregistra zonas remotas (Kirschbaum et al., 2010). |
| Incendios | NASA FIRMS VIIRS 375 m (S-NPP, NOAA-20, NOAA-21), 7 días | Focos de calor a menos de 25 km; actualización horaria por GitHub Actions. |
| SENAPRED | Visor Chile Preparado (servicios ArcGIS públicos, 2024) | Consulta espacial en vivo (punto en polígono y distancia) para cada hito. |
| Caso Los Bronces | Copernicus Sentinel-1 y Sentinel-2, DEM GLO-30, OpenStreetMap, SMA, DGA, Sernageomin, SBAP | Agua del tranque: radar VV con umbral de Otsu y NDWI > 0,15. Cauce: OpenStreetMap y flujo D8. |
| Escenarios 3D | DEM SRTM (AWS Terrain Tiles) | Clases de pendiente; D8 con inicio ≥ 20° (VanDine, 1985, en Imaizumi et al., 2017); aludes entre 30° y 45° con llegada bajo 15° (Schweizer et al., 2021); tsunami por inundación 4-conexa desde el mar. |

La probabilidad se calcula con un proceso de Poisson: **P = 1 − e^(−λt)**. Este supuesto fue validado para la subducción chilena por Poulos et al. (2019). Niveles: muy alta ≥ 63 %, alta 30–63 %, media 10–30 %, baja < 10 %.

> El visor estima la **amenaza**, no el **riesgo**: el riesgo depende además de la exposición, la vulnerabilidad y la capacidad (UNDRR, 2017). Es un modelo de divulgación y docencia; no reemplaza las Cartas de Inundación por Tsunami (CITSU) del SHOA ni la información de SERNAGEOMIN, el CSN o SENAPRED.

**Limitaciones:** las magnitudes del catálogo USGS son de tipos mixtos. El desagrupamiento por ventanas también retira parte de la sismicidad independiente. El modelo GR no trunca una magnitud máxima. El SRTM tiene un error vertical de unos 6 a 9 m, por lo que las cotas costeras bajas son orientativas.

## Datos y actualización
La cascada de datos es: `data/*.json` del repositorio → API en vivo → aviso.
- `scripts/pipeline.py` descarga los catálogos y reescribe un archivo solo si cambió.
- `.github/workflows/update.yml` actualiza los focos FIRMS cada hora y todos los catálogos cada lunes; también se ejecuta a pedido (*Actions → Actualizar catálogos de amenazas → Run workflow*). Hace commit solo si hay cambios.
- FIRMS funciona sin clave con los archivos públicos. Si agregas el secreto `FIRMS_MAP_KEY` (*Settings → Secrets and variables → Actions*), el pipeline usa la API de área de FIRMS.
- SENAPRED se consulta en vivo desde el navegador (sus servicios permiten CORS).

## Stack
MapLibre GL JS 5.24.1 · Three.js r128 · Python 3.12 (biblioteca estándar) · GitHub Actions · GitHub Pages.

## Referencias
- Luebert, F., & Pliscoff, P. (2006). *Sinopsis bioclimática y vegetacional de Chile*. Editorial Universitaria.
- Max F. Findel. (2021). *Chile map GeoJSON* [Conjunto de datos, CC0, basado en OpenStreetMap]. https://github.com/maxfindel/chile-map-geojson
- Aki, K. (1965). Maximum likelihood estimate of b in the formula log N = a − bM and its confidence limits. *Bulletin of the Earthquake Research Institute*, 43, 237–239.
- Gardner, J. K., & Knopoff, L. (1974). Is the sequence of earthquakes in Southern California, with aftershocks removed, Poissonian? *Bulletin of the Seismological Society of America*, 64(5), 1363–1367.
- BioBioChile. (2026, 19 de diciembre). *Arsénico y tranque a un metro de rebalsar: esto revelan los archivos de la crisis de Anglo American*. https://www.biobiochile.cl/especial/bbcl-investiga/noticias/articulos/2026/12/19/arsenico-y-tranque-a-un-metro-de-rebalsar-esto-revelan-los-archivos-de-la-crisis-de-anglo-american.shtml
- Cossio López, H. (2026, 22 de diciembre). *Peligro de colapso: tranque de relave de Anglo American llega a su capacidad máxima*. El Mostrador. https://www.elmostrador.cl/juego-limpio/2026/12/22/peligro-de-colapso-tranque-de-relave-de-anglo-american-llega-a-su-capacidad-maxima/
- Superintendencia del Medio Ambiente. (2026, 17 de diciembre). *Formulación de cargos, Rol D-310-2026*. https://snifa.sma.gob.cl/General/Descargar/2060100101657
- Imaizumi, F., Hayakawa, Y. S., Hotta, N., Tsunetaka, H., Ohsaka, O., & Tsuchiya, S. (2017). Relationship between the accumulation of sediment storage and debris-flow characteristics in a debris-flow initiation zone, Ohya landslide body, Japan. *Natural Hazards and Earth System Sciences*, 17, 1923–1938.
- Kirschbaum, D. B., Adler, R., Hong, Y., Hill, S., & Lerner-Lam, A. (2010). A global landslide catalog for hazard applications: Method, results, and limitations. *Natural Hazards*, 52, 561–575. https://doi.org/10.1007/s11069-009-9401-4
- NOAA National Centers for Environmental Information. (s. f.). *NCEI/WDS Global Historical Tsunami Database*. https://doi.org/10.7289/V5PN93H7
- Poulos, A., Monsalve, M., Zamora, N., & de la Llera, J. C. (2019). An updated recurrence model for Chilean subduction seismicity and statistical validation of its Poisson nature. *Bulletin of the Seismological Society of America*, 109(1), 66–74. https://doi.org/10.1785/0120170160
- Rodríguez, E., Morris, C. S., & Belz, J. E. (2006). A global assessment of the SRTM performance. *Photogrammetric Engineering & Remote Sensing*, 72(3), 249–260.
- Schroeder, W., Oliva, P., Giglio, L., & Csiszar, I. A. (2014). The new VIIRS 375 m active fire detection data product: Algorithm description and initial assessment. *Remote Sensing of Environment, 143*, 85–96. https://doi.org/10.1016/j.rse.2013.12.008
- Schweizer, J., Bartelt, P., & van Herwijnen, A. (2021). Snow avalanches. En J. F. Shroder & W. Haeberli (Eds.), *Snow and ice-related hazards, risks, and disasters* (2.ª ed.). Elsevier.
- Servicio Nacional de Prevención y Respuesta ante Desastres. (2024). *Visor Chile Preparado* [Servicios de mapas]. https://www.visorchilepreparado.cl/
- United Nations Office for Disaster Risk Reduction. (2017). *The Sendai Framework terminology on disaster risk reduction*. https://www.undrr.org/terminology
- U.S. Geological Survey. (s. f.). *ANSS Comprehensive Earthquake Catalog (ComCat)*. https://earthquake.usgs.gov/fdsnws/event/1/
- Utsu, T. (1965). A method for determining the value of b in a formula log n = a − bM showing the magnitude-frequency relation for earthquakes. *Geophysical Bulletin of Hokkaido University*, 13, 99–103.

## Uso de IA

Parte del código y de los textos se desarrolló con asistencia de Claude (Anthropic). El autor es responsable del contenido.

## Cómo citar

Arias-Carrasco, I. (2026). *Chile 3D: atlas, maquetas y amenazas* [Software]. GitHub. https://github.com/ayam-arias/chile-3d

GitHub también entrega la cita en APA y BibTeX con el botón "Cite this repository".

---

Desarrollado por **GeoIAN** · Ian Arias Carrasco · [GitHub](https://github.com/ayam-arias) · [LinkedIn](https://www.linkedin.com/in/ian-arias/) · [Portafolio](https://ayam-arias.github.io)
