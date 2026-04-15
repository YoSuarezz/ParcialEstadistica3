Write-Host "[1/4] Activando entorno virtual..."
if (-not (Test-Path ".venv\Scripts\Activate.ps1")) {
    Write-Host "No existe .venv. Creando entorno virtual..."
    python -m venv .venv
}

. .\.venv\Scripts\Activate.ps1

Write-Host "[2/4] Instalando dependencias..."
pip install -r requirements.txt

Write-Host "[3/4] Ejecutando pipeline..."
python parcial_hotel_pipeline.py

Write-Host "[4/4] Verificando salidas..."
$required = @(
    "outputs/reporte_parcial.md",
    "outputs/dataset_final_limpio.csv",
    "outputs/comparacion_inicial_vs_final.csv"
)

$missing = @()
foreach ($item in $required) {
    if (-not (Test-Path $item)) {
        $missing += $item
    }
}

if ($missing.Count -eq 0) {
    Write-Host "OK: Todo listo."
} else {
    Write-Host "Faltan archivos:"
    $missing | ForEach-Object { Write-Host " - $_" }
}
