from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import kagglehub
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


DATASET_REF = "jessemostipak/hotel-booking-demand"
CSV_NAME = "hotel_bookings.csv"


def ensure_dirs(base_dir: Path) -> dict[str, Path]:
    outputs = base_dir / "outputs"
    figures = outputs / "figures"
    outputs.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    return {"outputs": outputs, "figures": figures}


def load_hotel_dataset() -> pd.DataFrame:
    """Download and load dataset from KaggleHub with robust fallback paths."""
    dataset_dir = Path(kagglehub.dataset_download(DATASET_REF))

    candidate_paths = [
        dataset_dir / CSV_NAME,
        dataset_dir / f"{CSV_NAME}.zip",
    ]

    chosen: Path | None = None
    for path in candidate_paths:
        if path.exists():
            chosen = path
            break

    if chosen is None:
        found = ", ".join(p.name for p in dataset_dir.glob("*"))
        raise FileNotFoundError(
            f"No se encontro {CSV_NAME} en {dataset_dir}. Archivos encontrados: {found}"
        )

    if chosen.suffix == ".zip":
        # pandas can read zipped CSV directly when compression='zip'.
        df = pd.read_csv(chosen, compression="zip", encoding="latin1")
    else:
        try:
            df = pd.read_csv(chosen, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(chosen, encoding="latin1")

    return df


def profile_dataset(df: pd.DataFrame) -> dict[str, Any]:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "numeric_columns": len(numeric_cols),
        "categorical_columns": len(categorical_cols),
        "dtypes": {k: str(v) for k, v in df.dtypes.items()},
        "null_by_column": df.isna().sum().to_dict(),
        "duplicates": int(df.duplicated().sum()),
        "describe_numeric": df.describe(include=[np.number]).to_dict(),
    }


def drop_high_null_columns(df: pd.DataFrame, threshold: float = 0.5) -> tuple[pd.DataFrame, list[str]]:
    null_ratio = df.isna().mean()
    cols_to_drop = null_ratio[null_ratio > threshold].index.tolist()
    return df.drop(columns=cols_to_drop), cols_to_drop


def impute_missing_values(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, str]]:
    strategy_used: dict[str, str] = {}
    result = df.copy()

    for col in result.columns:
        if result[col].isna().sum() == 0:
            continue

        if pd.api.types.is_numeric_dtype(result[col]):
            median_value = result[col].median()
            if pd.isna(median_value):
                median_value = 0
            result[col] = result[col].fillna(median_value)
            strategy_used[col] = f"imputacion_mediana={median_value}"
        else:
            result[col] = result[col].fillna("desconocido")
            strategy_used[col] = "imputacion_desconocido"

    return result, strategy_used


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    before = len(df)
    cleaned = df.drop_duplicates().copy()
    removed = before - len(cleaned)
    return cleaned, removed


def fix_data_types(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    if "reservation_status_date" in result.columns:
        result["reservation_status_date"] = pd.to_datetime(
            result["reservation_status_date"], errors="coerce"
        )

    return result


def normalize_categoricals(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    object_cols = result.select_dtypes(include=["object", "string"]).columns

    for col in object_cols:
        result[col] = (
            result[col]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )

    return result


def remove_outliers_iqr(df: pd.DataFrame, columns: list[str]) -> tuple[pd.DataFrame, dict[str, int]]:
    result = df.copy()
    removed_by_col: dict[str, int] = {}

    for col in columns:
        if col not in result.columns:
            continue
        if not pd.api.types.is_numeric_dtype(result[col]):
            continue

        q1 = result[col].quantile(0.25)
        q3 = result[col].quantile(0.75)
        iqr = q3 - q1

        if iqr == 0 or pd.isna(iqr):
            removed_by_col[col] = 0
            continue

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        before = len(result)
        result = result[(result[col] >= lower) & (result[col] <= upper)].copy()
        removed_by_col[col] = before - len(result)

    return result, removed_by_col


def validate_coherence(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    result = df.copy()
    report: dict[str, int] = {}

    if {"adults", "children", "babies"}.issubset(result.columns):
        total_people = result["adults"] + result["children"] + result["babies"]
        invalid = (total_people <= 0) | total_people.isna()
        report["invalid_total_people_rows"] = int(invalid.sum())
        result = result.loc[~invalid].copy()

    if {"stays_in_weekend_nights", "stays_in_week_nights"}.issubset(result.columns):
        total_nights = result["stays_in_weekend_nights"] + result["stays_in_week_nights"]
        invalid = (total_nights <= 0) | total_nights.isna()
        report["invalid_total_nights_rows"] = int(invalid.sum())
        result = result.loc[~invalid].copy()

    if "adr" in result.columns:
        invalid = result["adr"] < 0
        report["invalid_negative_adr_rows"] = int(invalid.sum())
        result = result.loc[~invalid].copy()

    if {
        "arrival_date_year",
        "arrival_date_month",
        "arrival_date_day_of_month",
        "reservation_status_date",
        "reservation_status",
    }.issubset(result.columns):
        # Build arrival_date and validate logical order for checked-out reservations.
        arrival_raw = (
            result["arrival_date_day_of_month"].astype(int).astype(str)
            + " "
            + result["arrival_date_month"].astype(str).str.title()
            + " "
            + result["arrival_date_year"].astype(int).astype(str)
        )
        result["arrival_date"] = pd.to_datetime(arrival_raw, errors="coerce")

        checkout_mask = result["reservation_status"].astype(str).str.lower().eq("check-out")
        invalid_checkout = checkout_mask & (result["reservation_status_date"] < result["arrival_date"])
        report["invalid_checkout_date_rows"] = int(invalid_checkout.sum())
        result = result.loc[~invalid_checkout].copy()

    return result, report


def create_derived_variables(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    if {"stays_in_weekend_nights", "stays_in_week_nights"}.issubset(result.columns):
        result["total_nights"] = (
            result["stays_in_weekend_nights"] + result["stays_in_week_nights"]
        )

    if {"adults", "children", "babies"}.issubset(result.columns):
        result["total_guests"] = result["adults"] + result["children"] + result["babies"]

    if {"adr", "total_nights"}.issubset(result.columns):
        result["estimated_revenue"] = result["adr"] * result["total_nights"]

    if "lead_time" in result.columns:
        result["lead_time_segment"] = pd.cut(
            result["lead_time"],
            bins=[-1, 7, 30, 90, 180, np.inf],
            labels=["muy_corto", "corto", "medio", "largo", "muy_largo"],
        )

    if "arrival_date_month" in result.columns:
        month_to_season = {
            "january": "invierno",
            "february": "invierno",
            "march": "primavera",
            "april": "primavera",
            "may": "primavera",
            "june": "verano",
            "july": "verano",
            "august": "verano",
            "september": "otono",
            "october": "otono",
            "november": "otono",
            "december": "invierno",
        }
        result["season"] = (
            result["arrival_date_month"].astype(str).str.lower().map(month_to_season)
        )

    return result


def build_comparison_summary(initial: pd.DataFrame, final: pd.DataFrame) -> pd.DataFrame:
    summary = pd.DataFrame(
        {
            "metric": [
                "rows",
                "columns",
                "total_null_values",
                "duplicated_rows",
            ],
            "initial": [
                int(initial.shape[0]),
                int(initial.shape[1]),
                int(initial.isna().sum().sum()),
                int(initial.duplicated().sum()),
            ],
            "final": [
                int(final.shape[0]),
                int(final.shape[1]),
                int(final.isna().sum().sum()),
                int(final.duplicated().sum()),
            ],
        }
    )
    summary["delta"] = summary["final"] - summary["initial"]
    return summary


def save_figures(initial: pd.DataFrame, final: pd.DataFrame, figures_dir: Path) -> None:
    sns.set_theme(style="whitegrid")

    # 1) Null values before vs after
    nulls = pd.DataFrame(
        {
            "stage": ["inicial", "final"],
            "null_values": [initial.isna().sum().sum(), final.isna().sum().sum()],
        }
    )
    plt.figure(figsize=(8, 5))
    sns.barplot(data=nulls, x="stage", y="null_values", hue="stage", dodge=False, legend=False)
    plt.title("Comparacion de valores nulos")
    plt.xlabel("Etapa")
    plt.ylabel("Total de nulos")
    plt.tight_layout()
    plt.savefig(figures_dir / "01_nulos_inicial_vs_final.png", dpi=200)
    plt.close()

    # 2) ADR distribution before vs after
    if "adr" in initial.columns and "adr" in final.columns:
        plt.figure(figsize=(10, 5))
        sns.kdeplot(initial["adr"].dropna(), label="Inicial", fill=True, alpha=0.25)
        sns.kdeplot(final["adr"].dropna(), label="Final", fill=True, alpha=0.25)
        plt.title("Distribucion ADR: inicial vs final")
        plt.xlabel("ADR")
        plt.ylabel("Densidad")
        plt.legend()
        plt.tight_layout()
        plt.savefig(figures_dir / "02_distribucion_adr_inicial_vs_final.png", dpi=200)
        plt.close()

    # 3) Cancellations by hotel type in final dataset
    if {"hotel", "is_canceled"}.issubset(final.columns):
        plot_df = final.copy()
        plot_df["is_canceled"] = plot_df["is_canceled"].astype(int)
        agg = plot_df.groupby("hotel", as_index=False)["is_canceled"].mean()
        agg["cancel_rate_pct"] = agg["is_canceled"] * 100

        plt.figure(figsize=(9, 5))
        sns.barplot(data=agg, x="hotel", y="cancel_rate_pct", hue="hotel", dodge=False, legend=False)
        plt.title("Tasa de cancelacion por tipo de hotel (dataset final)")
        plt.xlabel("Hotel")
        plt.ylabel("Cancelacion (%)")
        plt.tight_layout()
        plt.savefig(figures_dir / "03_cancelacion_por_hotel.png", dpi=200)
        plt.close()


def write_markdown_report(
    output_path: Path,
    profile_initial: dict[str, Any],
    profile_final: dict[str, Any],
    dropped_cols: list[str],
    impute_strategy: dict[str, str],
    duplicates_removed: int,
    outliers_report: dict[str, int],
    coherence_report: dict[str, int],
    comparison: pd.DataFrame,
) -> None:
    lines = []
    lines.append("# Reporte Parcial Estadistica III")
    lines.append("")
    lines.append("## 1) Dataset seleccionado")
    lines.append("- Dataset: Hotel Booking Demand (Kaggle)")
    lines.append(f"- Registros iniciales: {profile_initial['rows']}")
    lines.append(f"- Variables iniciales: {profile_initial['columns']}")
    lines.append("")
    lines.append("## 2) Carga y exploracion inicial")
    lines.append(f"- Variables numericas: {profile_initial['numeric_columns']}")
    lines.append(f"- Variables categoricas: {profile_initial['categorical_columns']}")
    lines.append(f"- Duplicados iniciales: {profile_initial['duplicates']}")
    lines.append("")
    lines.append("## 3) Manejo de nulos")
    lines.append("- Columnas eliminadas por >50% de nulos:")
    if dropped_cols:
        lines.extend([f"  - {c}" for c in dropped_cols])
    else:
        lines.append("  - Ninguna")
    lines.append("- Estrategias de imputacion aplicadas:")
    if impute_strategy:
        for col, strategy in impute_strategy.items():
            lines.append(f"  - {col}: {strategy}")
    else:
        lines.append("  - No se requirio imputacion")
    lines.append("")
    lines.append("## 4) Duplicados")
    lines.append(f"- Filas eliminadas por duplicacion: {duplicates_removed}")
    lines.append("")
    lines.append("## 5) Outliers")
    for col, removed in outliers_report.items():
        lines.append(f"- {col}: filas removidas={removed}")
    lines.append("")
    lines.append("## 6) Coherencia")
    for key, value in coherence_report.items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append("## 7) Comparacion inicial vs final")
    lines.append(comparison.to_markdown(index=False))
    lines.append("")
    lines.append("## 8) Dataset final")
    lines.append(f"- Registros finales: {profile_final['rows']}")
    lines.append(f"- Variables finales: {profile_final['columns']}")

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    dirs = ensure_dirs(base_dir)

    print("[1/10] Cargando dataset desde KaggleHub...")
    df_initial = load_hotel_dataset()

    print("[2/10] Perfil inicial...")
    profile_initial = profile_dataset(df_initial)

    print("[3/10] Eliminando columnas con >50% de nulos...")
    df_step, dropped_cols = drop_high_null_columns(df_initial, threshold=0.5)

    print("[4/10] Imputando valores faltantes...")
    df_step, impute_strategy = impute_missing_values(df_step)

    print("[5/10] Eliminando duplicados...")
    df_step, duplicates_removed = remove_duplicates(df_step)

    print("[6/10] Corrigiendo tipos de datos...")
    df_step = fix_data_types(df_step)

    print("[7/10] Normalizando variables categoricas...")
    df_step = normalize_categoricals(df_step)

    print("[8/10] Eliminando outliers (IQR)...")
    outlier_cols = [
        "lead_time",
        "adr",
        "stays_in_weekend_nights",
        "stays_in_week_nights",
        "adults",
        "children",
        "babies",
        "days_in_waiting_list",
    ]
    df_step, outliers_report = remove_outliers_iqr(df_step, outlier_cols)

    print("[9/10] Validando coherencia y creando variables derivadas...")
    df_step, coherence_report = validate_coherence(df_step)
    df_final = create_derived_variables(df_step)

    print("[10/10] Guardando resultados...")
    profile_final = profile_dataset(df_final)
    comparison = build_comparison_summary(df_initial, df_final)

    (dirs["outputs"] / "dataset_inicial_muestra.csv").write_text(
        df_initial.head(200).to_csv(index=False), encoding="utf-8"
    )
    df_final.to_csv(dirs["outputs"] / "dataset_final_limpio.csv", index=False)
    comparison.to_csv(dirs["outputs"] / "comparacion_inicial_vs_final.csv", index=False)

    with (dirs["outputs"] / "perfil_inicial.json").open("w", encoding="utf-8") as f:
        json.dump(profile_initial, f, ensure_ascii=False, indent=2, default=str)

    with (dirs["outputs"] / "perfil_final.json").open("w", encoding="utf-8") as f:
        json.dump(profile_final, f, ensure_ascii=False, indent=2, default=str)

    write_markdown_report(
        output_path=dirs["outputs"] / "reporte_parcial.md",
        profile_initial=profile_initial,
        profile_final=profile_final,
        dropped_cols=dropped_cols,
        impute_strategy=impute_strategy,
        duplicates_removed=duplicates_removed,
        outliers_report=outliers_report,
        coherence_report=coherence_report,
        comparison=comparison,
    )

    save_figures(df_initial, df_final, dirs["figures"])

    print("Proceso terminado.")
    print(f"Dataset final: {dirs['outputs'] / 'dataset_final_limpio.csv'}")
    print(f"Reporte: {dirs['outputs'] / 'reporte_parcial.md'}")


if __name__ == "__main__":
    main()
