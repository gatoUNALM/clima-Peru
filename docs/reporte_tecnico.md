
# Reporte técnico – CLIMA PERÚ

## 1. Introducción

El proyecto desarrolla un prototipo funcional en Python
para identificar ciudades y horarios con condiciones
meteorológicas desfavorables para la realización de
actividades al aire libre en el Perú.

## 2. Objetivo

Identificar las ciudades y horarios con mayor frecuencia
histórica de riesgo climático mediante el consumo de
servicios web, procesamiento y visualización de datos.

## 3. Fuente de información

Se utilizó la API pública de Open-Meteo para obtener
información meteorológica de 14 ciudades del Perú,
correspondiente al periodo de septiembre a noviembre
de 2026.

Se analizaron 30 576 registros horarios en formato JSON.

## 4. Metodología

### 4.1. Obtención

Se utilizó la librería requests para realizar solicitudes
HTTP a la API y almacenar los datos obtenidos.

### 4.2. Procesamiento

Mediante pandas se realizaron operaciones de carga,
selección, limpieza, transformación, agrupación
e integración de datos.

Se incorporó una expresión regular para validar
el formato de las fechas antes de su transformación.

### 4.3. Evaluación del riesgo

Se establecieron cuatro criterios de riesgo:

- Calor: sensación térmica >= 32 °C.
- Frío: sensación térmica <= 5 °C.
- Lluvia: precipitación >= 2.5 mm/h.
- Viento: velocidad >= 40 km/h.

Una hora se considera de riesgo cuando cumple
al menos uno de estos criterios.

### 4.4. Visualización

Se desarrollaron cuatro gráficos mediante Matplotlib:

- Porcentaje de riesgo por ciudad.
- Mapa de calor por ciudad y hora.
- Porcentaje de riesgo por región.
- Comparación de factores de riesgo.

### 4.5. Integración

Se integraron las funciones de procesamiento y
visualización en el archivo main.ipynb, utilizando
los datos históricos almacenados en el repositorio.

## 5. Resultados

Iquitos y Pucallpa presentan una mayor frecuencia
histórica de condiciones climáticas desfavorables.

La Selva presenta el mayor riesgo entre las regiones
analizadas. El calor predomina en la Costa y la Selva,
mientras que el frío predomina en la Sierra.

El mapa de calor permite identificar los horarios
menos favorables en cada ciudad.

## 6. Verificación

Se ejecutaron pruebas mediante unittest para comprobar
la carga de datos, la validez de los porcentajes y
la generación de las visualizaciones.

También se verificó la ejecución del notebook principal.

## 7. Trabajo colaborativo

Se utilizó Git y GitHub para distribuir responsabilidades,
gestionar ramas independientes, registrar commits
e integrar los aportes de los integrantes.

## 8. Limitaciones

El análisis comprende únicamente 14 ciudades y tres
meses de información meteorológica.

Los criterios de riesgo fueron definidos por el equipo
y no constituyen alertas meteorológicas oficiales.

## 9. Conclusión

El prototipo permite transformar datos meteorológicos
en información útil para identificar ciudades y horarios
con mayor frecuencia histórica de riesgo, facilitando
la planificación de actividades al aire libre.
