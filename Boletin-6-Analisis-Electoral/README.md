# Analizador Electoral Pro

Aplicación de escritorio en Python y CustomTkinter para explorar resultados electorales del Congreso, auditar el reparto D’Hondt y visualizar pactos parlamentarios.

## Ejecución

```bash
pip install -r requirements.txt
python codigo/principal.py
```

## Resolución y visualización recomendada

- Resolución objetivo: **1920x1080**.
- Resolución mínima funcional: **1360x900**.
- La ventana intenta abrirse maximizada y reparte el contenido para que casi todos los elementos principales se vean de un vistazo.

## Dónde se visualiza cada funcionalidad

- **Cuadro de Mando**: donuts, barras comparativas, filtros por ámbito, comunidad y circunscripción.
- **Participación**: participación, nulos, blancos y CERA por territorio.
- **D’Hondt**: auditoría del reparto oficial, tabla de cocientes y análisis del último escaño.
- **Eficiencia**: coste por escaño, territorios baratos y lectura de eficiencia electoral.
- **Candidaturas**: mapa de presencia territorial por circunscripción o CCAA y cobertura de cada candidatura.
- **Rarezas**: casos estadísticos poco frecuentes y mínimos votos positivos.
- **Pactómetro**: barra de coalición, arco parlamentario, selector de partidos e identificación ideológica **izquierda / derecha / centro / territorial**.

## Estructura orientada a objetos usada

El proyecto sigue un diseño de **programación orientada a objetos** dividido en capas:

- **Dominio (`codigo/dominio.py`)**
  - Modela entidades del problema: `Partido`, `ResultadoPartido`, `Circunscripcion`, `ComunidadAutonoma`, `Nacion` y `EleccionCongreso`.
  - Aquí vive el estado principal del sistema y parte del comportamiento natural de cada entidad.

- **Factoria y acceso a datos (`codigo/factoria.py`)**
  - `DescubridorLibroExcel` localiza el Excel válido.
  - `Factoria` transforma el Excel en objetos de dominio y construye el dataset cargado en memoria.

- **Servicios de negocio (`codigo/servicios.py`)**
  - `TerritoryAggregationService`: agrega circunscripciones en CCAA y nación.
  - `ConsistencyValidator`: valida coherencia interna del dataset.
  - `DhondtService`: simula y audita el reparto D’Hondt.
  - `ElectionAnalyticsService`: calcula métricas y rankings.
  - `PactometroService`: calcula coaliciones, mayorías e ideología visible en el pactómetro.
  - `ChartService`: prepara los datasets de los gráficos.

- **Componentes visuales (`codigo/componentes.py`)**
  - Reúne widgets reutilizables: gráficos, mapas, listas, barra de poder y arco parlamentario.

- **Interfaz (`codigo/interfaz.py`)**
  - `AplicacionAnalizadorElectoral` compone las vistas, conecta eventos y sincroniza estado de la UI.

- **Entrada (`codigo/principal.py`)**
  - Lanza la aplicación y carga el contexto general.

## Cómo comprobar que es POO

El código usa claramente programación orientada a objetos porque:

- encapsula datos y comportamiento dentro de clases;
- usa composición entre objetos de dominio y widgets;
- separa responsabilidades por tipos de clase;
- reutiliza componentes visuales mediante herencia de widgets;
- organiza la lógica de negocio en servicios independientes.

## Comentarios del código

Las clases y funciones del código fuente incluyen comentarios/docstrings en español para indicar su responsabilidad principal y el papel que cumplen dentro del sistema.
