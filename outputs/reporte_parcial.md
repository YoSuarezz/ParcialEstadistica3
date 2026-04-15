# Reporte Parcial Estadistica III

## 1) Dataset seleccionado
- Dataset: Hotel Booking Demand (Kaggle)
- Registros iniciales: 119390
- Variables iniciales: 32

## 2) Carga y exploracion inicial
- Variables numericas: 20
- Variables categoricas: 12
- Duplicados iniciales: 31994

## 3) Manejo de nulos
- Columnas eliminadas por >50% de nulos:
  - company
- Estrategias de imputacion aplicadas:
  - children: imputacion_mediana=0.0
  - country: imputacion_desconocido
  - agent: imputacion_mediana=14.0

## 4) Duplicados
- Filas eliminadas por duplicacion: 32001

## 5) Outliers
- lead_time: filas removidas=2396
- adr: filas removidas=2350
- stays_in_weekend_nights: filas removidas=211
- stays_in_week_nights: filas removidas=2552
- adults: filas removidas=0
- children: filas removidas=0
- babies: filas removidas=0
- days_in_waiting_list: filas removidas=0

## 6) Coherencia
- invalid_total_people_rows: 140
- invalid_total_nights_rows: 585
- invalid_negative_adr_rows: 1
- invalid_checkout_date_rows: 0

## 7) Comparacion inicial vs final
| metric            |   initial |   final |   delta |
|:------------------|----------:|--------:|--------:|
| rows              |    119390 |   79154 |  -40236 |
| columns           |        32 |      37 |       5 |
| total_null_values |    129425 |       0 | -129425 |
| duplicated_rows   |     31994 |       0 |  -31994 |

## 8) Dataset final
- Registros finales: 79154
- Variables finales: 37