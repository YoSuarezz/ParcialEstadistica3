# Parcial Estadistica III - Hotel Booking Demand

Proyecto listo para ejecutar en local, validar resultados y preparar la presentacion final.

## Objetivo
Este repositorio implementa de punta a punta el parcial:
- Carga de dataset (KaggleHub)
- Exploracion inicial
- Limpieza (nulos, duplicados, tipos, normalizacion)
- Outliers
- Validacion de coherencia
- Variables derivadas
- Comparacion dataset inicial vs final
- Export de evidencias para el informe y diapositivas

## Requisitos
- Python 3.10+
- Internet para descargar el dataset de KaggleHub la primera vez

## Instalacion rapida
### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python parcial_hotel_pipeline.py
```

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python parcial_hotel_pipeline.py
```

## Que genera el pipeline
Al ejecutar el script principal se crea la carpeta `outputs/` con:
- `dataset_final_limpio.csv`
- `comparacion_inicial_vs_final.csv`
- `reporte_parcial.md`
- `perfil_inicial.json`
- `perfil_final.json`
- `figures/01_nulos_inicial_vs_final.png`
- `figures/02_distribucion_adr_inicial_vs_final.png`
- `figures/03_cancelacion_por_hotel.png`

## Flujo de trabajo recomendado para un companero
1. Clonar este repo.
2. Crear y activar entorno virtual.
3. Instalar dependencias.
4. Ejecutar `parcial_hotel_pipeline.py`.
5. Validar que exista `outputs/reporte_parcial.md`.
6. Usar `docs/` para copiar contenido directo a diapositivas.

## Documentacion para exposicion
- Paso a paso tecnico: `docs/01_paso_a_paso_local.md`
- Material copy-paste para diapositivas: `docs/02_material_diapositivas.md`
- Guion hablado de 10 minutos: `docs/03_guion_10_minutos.md`
- Prompt para generar PPT en otra IA: `docs/04_prompt_para_generar_ppt.md`
- Checklist para subir a GitHub: `docs/05_checklist_github.md`

## Comando de verificacion rapida
```powershell
python -c "from pathlib import Path; req=['outputs/reporte_parcial.md','outputs/dataset_final_limpio.csv','outputs/comparacion_inicial_vs_final.csv']; print(all(Path(p).exists() for p in req))"
```

Si imprime `True`, la ejecucion minima esta completa.
