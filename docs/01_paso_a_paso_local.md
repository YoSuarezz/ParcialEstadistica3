# Paso a paso local (para cualquier companero)

## 1) Clonar y abrir proyecto
1. Clona el repositorio.
2. Abre la carpeta del proyecto en VS Code.

## 2) Configurar entorno Python
### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3) Ejecutar pipeline
```bash
python parcial_hotel_pipeline.py
```

## 4) Comprobar salida
Revisa que existan estos archivos:
- `outputs/reporte_parcial.md`
- `outputs/dataset_final_limpio.csv`
- `outputs/comparacion_inicial_vs_final.csv`
- `outputs/figures/01_nulos_inicial_vs_final.png`
- `outputs/figures/02_distribucion_adr_inicial_vs_final.png`
- `outputs/figures/03_cancelacion_por_hotel.png`

## 5) Que hacer si falla KaggleHub
- Verifica conexion a internet.
- Ejecuta de nuevo el pipeline.
- Si persiste, descarga `hotel_bookings.csv` manualmente y ajusta la funcion `load_hotel_dataset` para leer localmente.

## 6) Evidencia minima para presentar
- Reporte: `outputs/reporte_parcial.md`
- Comparacion antes vs despues: `outputs/comparacion_inicial_vs_final.csv`
- Graficos: carpeta `outputs/figures/`

## 7) Ejecucion automatica en Windows
Tambien puedes correr:
```powershell
.\run_pipeline.ps1
```
