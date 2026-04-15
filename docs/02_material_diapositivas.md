# Material listo para copiar en diapositivas

Usa 10 diapositivas. Este texto ya esta preparado para pegar.

## Diapositiva 1 - Titulo
Parcial Estadistica III
Limpieza y validacion de datos con Hotel Booking Demand
Nombre, curso, fecha

## Diapositiva 2 - Objetivo
- Aplicar flujo completo de limpieza y validacion de datos.
- Cumplir todos los numerales del enunciado.
- Comparar dataset inicial vs dataset final para justificar decisiones.

## Diapositiva 3 - Dataset elegido
- Fuente: Kaggle (Hotel Booking Demand).
- Tamano inicial: 119390 registros y 32 variables.
- Mezcla de variables numericas y categoricas.
- Cumple requisito de 1000+ registros y 20+ variables.

## Diapositiva 4 - Exploracion inicial
- Se reviso `head`, `info`, `describe`.
- Se identificaron nulos y duplicados.
- Se detecto necesidad de normalizacion en variables categoricas.

## Diapositiva 5 - Manejo de nulos
- Regla aplicada: eliminar columnas con mas del 50% de nulos.
- Columna eliminada: `company`.
- Imputacion restante:
  - Numericas: mediana.
  - Categoricas: `desconocido`.

## Diapositiva 6 - Duplicados y tipos
- Se eliminaron filas duplicadas.
- Se estandarizo tipo fecha en `reservation_status_date`.
- Se verifico consistencia de tipos numericos para analisis.

## Diapositiva 7 - Normalizacion y outliers
- Estandarizacion de texto: minusculas, trim y espacios consistentes.
- Outliers detectados y tratados con criterio IQR en variables clave.
- Se justifico la eliminacion para evitar sesgo en distribuciones.

## Diapositiva 8 - Coherencia de datos
Reglas validadas:
- Total de huespedes > 0.
- Total de noches > 0.
- ADR no negativo.
- Coherencia de fechas para reservas tipo check-out.

## Diapositiva 9 - Variables derivadas
Variables creadas:
- `total_nights`
- `total_guests`
- `estimated_revenue`
- `lead_time_segment`
- `season`

Aporte: mejor interpretacion del comportamiento de reservas.

## Diapositiva 10 - Comparacion final y cierre
- Inicial: 119390 filas, 32 columnas, nulos y duplicados presentes.
- Final: 79154 filas, 37 columnas, nulos = 0, duplicados = 0.
- Conclusion: se obtuvo un dataset mas confiable para analisis estadistico.

## Imagenes sugeridas por slide
- Slide 5: `outputs/figures/01_nulos_inicial_vs_final.png`
- Slide 7: `outputs/figures/02_distribucion_adr_inicial_vs_final.png`
- Slide 10: `outputs/figures/03_cancelacion_por_hotel.png`
