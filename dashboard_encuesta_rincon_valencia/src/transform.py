"""Transformaciones y utilidades de análisis para la encuesta."""
from __future__ import annotations

import re
import unicodedata
from typing import Optional

import pandas as pd

from src.config import MULTI_OPTIONS, QUESTION_MAP


def normalize_text(text: object) -> str:
    """Normaliza texto para búsqueda: minúsculas, sin tildes y espacios limpios."""
    if text is None:
        return ""
    text = str(text).lower().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9ñáéíóúü\s\.]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def find_column(df: pd.DataFrame, keywords: list[str]) -> Optional[str]:
    """Encuentra una columna cuyo nombre contenga todas las palabras clave normalizadas."""
    normalized_cols = {col: normalize_text(col) for col in df.columns}
    normalized_keywords = [normalize_text(k) for k in keywords if str(k).strip()]

    # Primer intento: todas las palabras clave.
    for col, norm_col in normalized_cols.items():
        if all(key in norm_col for key in normalized_keywords):
            return col

    # Segundo intento: por código de pregunta, si existe.
    code_keywords = [k for k in normalized_keywords if re.fullmatch(r"\d+\.\d+", k)]
    for code in code_keywords:
        for col, norm_col in normalized_cols.items():
            if norm_col.startswith(code) or code in norm_col:
                return col

    # Tercer intento: al menos dos palabras clave significativas.
    significant = [k for k in normalized_keywords if len(k) > 3 and not re.fullmatch(r"\d+\.\d+", k)]
    for col, norm_col in normalized_cols.items():
        hits = sum(1 for key in significant if key in norm_col)
        if hits >= min(2, len(significant)) and hits > 0:
            return col

    return None


def resolve_questions(df: pd.DataFrame) -> dict[str, list[dict]]:
    """Asocia las preguntas configuradas con las columnas reales del archivo."""
    resolved: dict[str, list[dict]] = {}
    for section, questions in QUESTION_MAP.items():
        resolved[section] = []
        for q in questions:
            col = find_column(df, q.get("keywords", []))
            item = q.copy()
            item["column"] = col
            item["found"] = col is not None
            resolved[section].append(item)
    return resolved


def get_manzana_column(df: pd.DataFrame, resolved: dict[str, list[dict]]) -> Optional[str]:
    """Devuelve la columna de manzana, si fue encontrada."""
    for q in resolved.get("Información general", []):
        if q.get("code") == "manzana":
            return q.get("column")
    return None


def get_timestamp_column(df: pd.DataFrame) -> Optional[str]:
    """Detecta una columna de marca temporal o fecha de envío."""
    candidates = [
        "marca temporal",
        "timestamp",
        "fecha",
        "hora",
    ]
    for col in df.columns:
        norm = normalize_text(col)
        if any(c in norm for c in candidates):
            return col
    return None


def value_counts_table(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Calcula conteo y porcentaje para una pregunta de selección única."""
    if not column or column not in df.columns:
        return pd.DataFrame(columns=["Respuesta", "Cantidad", "Porcentaje"])

    serie = df[column].dropna()
    if serie.empty:
        return pd.DataFrame(columns=["Respuesta", "Cantidad", "Porcentaje"])

    table = serie.value_counts(dropna=True).reset_index()
    table.columns = ["Respuesta", "Cantidad"]
    table["Porcentaje"] = (table["Cantidad"] / table["Cantidad"].sum() * 100).round(1)
    return table


def multi_select_counts(df: pd.DataFrame, column: str, code: str) -> pd.DataFrame:
    """Cuenta respuestas de selección múltiple usando opciones conocidas.

    Google Forms separa respuestas múltiples con coma; sin embargo, varias opciones del formulario
    también incluyen comas internas. Por eso se usa búsqueda por opción conocida en vez de split simple.
    """
    if not column or column not in df.columns:
        return pd.DataFrame(columns=["Respuesta", "Cantidad", "Porcentaje"])

    serie = df[column].dropna().astype(str)
    if serie.empty:
        return pd.DataFrame(columns=["Respuesta", "Cantidad", "Porcentaje"])

    options = MULTI_OPTIONS.get(code, [])
    rows = []

    if options:
        normalized_series = serie.map(normalize_text)
        for option in options:
            option_norm = normalize_text(option)
            count = normalized_series.str.contains(re.escape(option_norm), na=False).sum()
            if count > 0:
                rows.append({"Respuesta": option, "Cantidad": int(count)})
    else:
        # Fallback para columnas no configuradas.
        exploded = serie.str.split(r",\s*", regex=True).explode().str.strip()
        exploded = exploded[exploded.notna() & (exploded != "")]
        rows = exploded.value_counts().reset_index().rename(columns={"index": "Respuesta", 0: "Cantidad"}).to_dict("records")

    table = pd.DataFrame(rows)
    if table.empty:
        return pd.DataFrame(columns=["Respuesta", "Cantidad", "Porcentaje"])

    total_respondents = len(serie)
    table["Porcentaje"] = (table["Cantidad"] / total_respondents * 100).round(1)
    table = table.sort_values("Cantidad", ascending=False).reset_index(drop=True)
    return table


def question_table(df: pd.DataFrame, q: dict) -> pd.DataFrame:
    """Devuelve la tabla de resultados adecuada para cada tipo de pregunta."""
    column = q.get("column")
    if q.get("multi"):
        return multi_select_counts(df, column, q.get("code", ""))
    return value_counts_table(df, column)


def filter_by_manzana(df: pd.DataFrame, manzana_column: Optional[str], selected: list[str]) -> pd.DataFrame:
    """Filtra el DataFrame por manzanas seleccionadas."""
    if not manzana_column or manzana_column not in df.columns or not selected:
        return df.copy()
    return df[df[manzana_column].astype(str).isin(selected)].copy()


def participation_by_manzana(df: pd.DataFrame, manzana_column: Optional[str]) -> pd.DataFrame:
    """Conteo de respuestas por manzana."""
    if not manzana_column or manzana_column not in df.columns:
        return pd.DataFrame(columns=["Manzana", "Respuestas"])
    out = df[manzana_column].dropna().astype(str).value_counts().reset_index()
    out.columns = ["Manzana", "Respuestas"]
    return out.sort_values("Manzana")


def open_responses(df: pd.DataFrame, resolved: dict[str, list[dict]]) -> pd.DataFrame:
    """Construye una tabla de respuestas abiertas encontradas."""
    open_questions = []
    for section, questions in resolved.items():
        for q in questions:
            if q.get("open") and q.get("column") in df.columns:
                open_questions.append((section, q["label"], q["column"]))

    rows = []
    for section, label, col in open_questions:
        serie = df[col].dropna().astype(str).str.strip()
        serie = serie[serie != ""]
        for answer in serie:
            rows.append({"Sección": section, "Pregunta": label, "Respuesta": answer})

    return pd.DataFrame(rows, columns=["Sección", "Pregunta", "Respuesta"])


def unanswered_columns_report(resolved: dict[str, list[dict]]) -> pd.DataFrame:
    """Reporte de preguntas configuradas que no se encontraron en el archivo."""
    rows = []
    for section, questions in resolved.items():
        for q in questions:
            rows.append({
                "Sección": section,
                "Código": q.get("code"),
                "Pregunta": q.get("label"),
                "Columna encontrada": q.get("column") or "No encontrada",
                "Estado": "OK" if q.get("found") else "Revisar",
            })
    return pd.DataFrame(rows)
