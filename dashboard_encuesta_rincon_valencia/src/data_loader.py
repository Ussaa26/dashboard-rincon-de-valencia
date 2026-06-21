"""Funciones de carga de datos desde Google Sheets, Excel local o CSV."""
from __future__ import annotations

import re
from io import BytesIO
from typing import Union

import pandas as pd
import requests


class DataLoadError(Exception):
    """Error controlado para mostrar mensajes claros en Streamlit."""


def extract_google_sheet_id(url: str) -> str:
    """Extrae el ID de un Google Sheet desde una URL compartida."""
    if not url:
        raise DataLoadError("No se recibió un enlace de Google Sheets.")

    patterns = [
        r"/spreadsheets/d/([a-zA-Z0-9_-]+)",
        r"id=([a-zA-Z0-9_-]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    raise DataLoadError("No se pudo extraer el ID del Google Sheet. Revisa el enlace compartido.")


def build_export_url(url: str) -> str:
    """Construye la URL de exportación a XLSX de un Google Sheet público o compartido por enlace."""
    sheet_id = extract_google_sheet_id(url)
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"


def _validate_excel_response(content: bytes) -> None:
    """Valida que la respuesta descargada parezca un archivo Excel."""
    if not content:
        raise DataLoadError("La descarga llegó vacía.")

    # Los XLSX son archivos ZIP y suelen empezar con PK.
    if not content[:2] == b"PK":
        preview = content[:200].decode("utf-8", errors="ignore").lower()
        if "html" in preview or "google" in preview:
            raise DataLoadError(
                "Google devolvió una página web y no el Excel. "
                "Verifica que el archivo esté compartido como 'Cualquier persona con el enlace puede ver'."
            )
        raise DataLoadError("El contenido descargado no parece ser un archivo Excel válido.")


def get_sheet_names_from_google(url: str) -> list[str]:
    """Obtiene los nombres de hojas disponibles en el Google Sheet."""
    export_url = build_export_url(url)
    response = requests.get(export_url, timeout=30)
    if response.status_code != 200:
        raise DataLoadError(f"No se pudo descargar el archivo. Código HTTP: {response.status_code}")

    _validate_excel_response(response.content)
    excel = pd.ExcelFile(BytesIO(response.content), engine="openpyxl")
    return excel.sheet_names


def load_from_google_sheet(url: str, sheet_name: Union[str, int] = 0) -> pd.DataFrame:
    """Carga datos desde Google Sheets usando exportación XLSX."""
    export_url = build_export_url(url)
    response = requests.get(export_url, timeout=30)
    if response.status_code != 200:
        raise DataLoadError(f"No se pudo descargar el archivo. Código HTTP: {response.status_code}")

    _validate_excel_response(response.content)
    return pd.read_excel(BytesIO(response.content), sheet_name=sheet_name, engine="openpyxl")


def load_from_uploaded_file(uploaded_file) -> pd.DataFrame:
    """Carga datos desde un archivo subido a Streamlit: XLSX, XLS o CSV."""
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    if filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file, engine="openpyxl")

    raise DataLoadError("Formato no soportado. Sube un archivo .xlsx, .xls o .csv.")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Limpieza básica de nombres de columnas y valores de texto."""
    if df is None or df.empty:
        return pd.DataFrame()

    df = df.copy()
    df.columns = [
        str(col)
        .replace("\n", " ")
        .replace("\r", " ")
        .strip()
        for col in df.columns
    ]

    # Elimina columnas completamente vacías.
    df = df.dropna(axis=1, how="all")

    for col in df.select_dtypes(include="object").columns:
        df[col] = (
            df[col]
            .astype("string")
            .str.replace("\n", " ", regex=False)
            .str.replace("\r", " ", regex=False)
            .str.strip()
        )

        # Devuelve strings vacíos o textos tipo nan a NA real.
        df[col] = df[col].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "NaN": pd.NA})

    return df
