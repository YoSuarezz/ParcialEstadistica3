# Guion hablado (10 minutos)

## Minuto 1 - Introduccion
Hoy presento el parcial de Estadistica III usando el dataset Hotel Booking Demand. Este dataset cumple los requisitos de cantidad de registros y numero de variables, y permite aplicar limpieza y validacion completas.

## Minuto 2 - Objetivo
El objetivo fue transformar datos crudos en datos confiables para analisis. No solo describi el dataset, sino que justifique cada decision de limpieza.

## Minuto 3 - Exploracion inicial
Inicie revisando estructura, tipos de datos, valores faltantes, duplicados y estadisticos descriptivos. Esta fase permitio detectar problemas clave desde el principio.

## Minuto 4 - Nulos
Aplique una regla clara: columnas con mas del 50 por ciento de nulos se eliminaron. En el resto, use imputacion por mediana para numericas y categoria desconocido para texto.

## Minuto 5 - Duplicados y tipos
Detecte filas duplicadas y las elimine para evitar distorsion en resultados. Tambien corregi tipos de datos, especialmente fechas, para asegurar coherencia en el analisis.

## Minuto 6 - Normalizacion
Estandarice variables categoricas para evitar que una misma categoria apareciera escrita de formas diferentes. Esto mejora la calidad de tablas y graficos.

## Minuto 7 - Outliers
Use el metodo de rango intercuartil para detectar y tratar outliers en variables numericas clave. Se aplico con criterio para reducir sesgo sin perder informacion util.

## Minuto 8 - Coherencia
Valide reglas logicas de negocio: numero de huespedes positivo, noches positivas, ADR no negativo y coherencia temporal en reservas.

## Minuto 9 - Variables derivadas
Cree variables nuevas como total de noches, total de huespedes, ingreso estimado, segmento de anticipacion y temporada. Estas variables mejoran la interpretacion final.

## Minuto 10 - Cierre
Comparando dataset inicial y final, se redujeron problemas de calidad y se obtuvo una base mas solida para conclusiones estadisticas. El valor del trabajo fue justificar tecnicamente cada decision.
