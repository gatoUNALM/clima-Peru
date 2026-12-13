
# CLIMA PERÚ

## Análisis del riesgo climático para actividades al aire libre

Proyecto integrador del curso Lenguaje de Programación II.

**Universidad Nacional Agraria La Molina**  
**Semestre:** 2026-II

## 1. Integrantes y responsabilidades

| Integrante | Responsabilidad |
|---|---|
| Eduardo Suero Peqqueña | Líder e integración final |
| Fabrizzio Torres Montesinos | Obtención de datos |
| Alex Bustamante Bustamante | Procesamiento de datos |
| Cielo Azaldi Pinchi | Visualización de resultados |

## 2. Problemática

Las condiciones meteorológicas pueden afectar la realización
de actividades deportivas, recreativas y laborales al aire
libre en diferentes ciudades del Perú.

### Pregunta de investigación

¿En qué ciudades y horas conviene evitar actividades
al aire libre?

## 3. Objetivo

Identificar las ciudades y horarios con mayor frecuencia
de condiciones climáticas desfavorables mediante la obtención,
procesamiento y visualización de datos meteorológicos.

## 4. Usuario objetivo

Personas y organizaciones que planifican actividades al aire
libre y necesitan información para seleccionar horarios
con menor frecuencia histórica de riesgo climático.

## 5. Fuente de datos

- API pública: Open-Meteo.
- Sitio web: https://open-meteo.com/
- Formato de datos: JSON.
- Periodo: septiembre a noviembre de 2026.
- Ciudades analizadas: 14.
- Registros horarios: 30 576.

La información detallada sobre las fuentes se encuentra
en `docs/fuentes_datos.md`.

## 6. Tecnologías utilizadas

- Python: lenguaje de programación.
- Requests: consumo de servicios web.
- Pandas: procesamiento e integración de datos.
- Matplotlib: visualización de resultados.
- Re: validación mediante expresiones regulares.
- Unittest: pruebas de funcionamiento.
- Jupyter Notebook: integración del proyecto.
- Git y GitHub: gestión colaborativa.

## 7. Metodología

El proyecto se divide en cuatro etapas:

1. Obtención de datos meteorológicos mediante una API.
2. Validación, limpieza y procesamiento de datos.
3. Generación de gráficos e interpretación de resultados.
4. Integración de los módulos en un notebook principal.

### Criterios de riesgo climático

| Factor | Umbral |
|---|---|
| Calor | Sensación térmica >= 32 °C |
| Frío | Sensación térmica <= 5 °C |
| Lluvia | Precipitación >= 2.5 mm/h |
| Viento | Velocidad >= 40 km/h |

Una hora se considera de riesgo cuando cumple al menos
uno de los criterios establecidos.

## 8. Estructura del repositorio

    clima-Peru/
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── docs/
    ├── resultados/
    ├── src/
    │   ├── __init__.py
    │   ├── config.py
    │   ├── obtencion.py
    │   ├── procesamiento.py
    │   └── visualizacion.py
    ├── tests/
    │   ├── test_obtencion.py
    │   └── test_visualizacion.py
    ├── main.ipynb
    ├── requirements.txt
    └── README.md

## 9. Instalación

Clonar el repositorio:

    git clone https://github.com/gatoUNALM/clima-Peru.git

Ingresar a la carpeta del proyecto:

    cd clima-Peru

Instalar las dependencias:

    python -m pip install -r requirements.txt

Instalar Jupyter:

    python -m pip install notebook ipykernel

## 10. Ejecución del proyecto

### Obtención de datos

    
### Obtención de datos históricos

    python -m src.obtencion --modo historico --inicio 2026-09-01 --fin 2026-11-30

### Obtención de pronósticos

    python -m src.obtencion --modo pronostico

### Parámetros disponibles

| Parámetro | Descripción |
|---|---|
| --modo | Histórico o pronóstico |
| --inicio | Fecha inicial del análisis histórico |
| --fin | Fecha final del análisis histórico |
| --ciudades | Ciudades que se desean consultar |

Para consultar todas las opciones disponibles:

    python -m src.obtencion --help

El notebook principal utiliza el archivo JSON histórico
almacenado en el repositorio, por lo que no requiere
realizar una nueva consulta a la API.


### Procesamiento de datos

    python -m src.procesamiento

### Visualización de resultados

    python -m src.visualizacion

### Notebook principal

Abrir el archivo `main.ipynb` en Visual Studio Code
o Jupyter Notebook y ejecutar todas las celdas en orden.

El notebook utiliza los datos históricos almacenados
en el repositorio para facilitar la reproducibilidad
del análisis.

### Pruebas de funcionamiento

    python -m unittest discover -s tests -v

## 11. Resultados

### Riesgo climático por ciudad

![Riesgo por ciudad](resultados/riesgo_ciudades.png)

Iquitos y Pucallpa presentan una mayor frecuencia
histórica de condiciones climáticas desfavorables.

### Riesgo climático por ciudad y hora

![Mapa de calor](resultados/mapa_calor.png)

Permite identificar los horarios con mayor frecuencia
de riesgo en cada ciudad.

### Riesgo climático por región

![Riesgo por región](resultados/riesgo_regiones.png)

La Selva presenta una mayor frecuencia de horas
de riesgo entre las regiones analizadas.

### Factores de riesgo climático

![Factores de riesgo](resultados/factores_riesgo.png)

El calor predomina en la Costa y la Selva,
mientras que en la Sierra predomina el frío.

## 12. Conclusiones

El prototipo permite identificar ciudades y horarios
con mayor frecuencia histórica de riesgo climático,
generando información útil para la planificación
de actividades al aire libre.

## 13. Limitaciones

- Se analizaron únicamente 14 ciudades.
- El periodo de estudio comprende tres meses.
- Los umbrales fueron establecidos por el equipo.
- Los resultados no constituyen pronósticos ni
  alertas meteorológicas oficiales.

## 14. Uso de inteligencia artificial

Se utilizó inteligencia artificial como herramienta
de apoyo para la comprensión, desarrollo, depuración
y documentación del código.

Los integrantes son responsables de la revisión,
verificación y comprensión de sus aportes.
