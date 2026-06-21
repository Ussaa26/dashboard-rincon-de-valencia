from __future__ import annotations

from io import BytesIO
from datetime import datetime

import pandas as pd
import streamlit as st

from src.components import hero, inject_global_styles, kpi_card, render_question, section_header, make_bar_chart
from src.config import DEFAULT_GOOGLE_SHEET_URL, QUESTION_MAP, SECTION_ORDER, TOTAL_VIVIENDAS_ESPERADAS
from src.data_loader import (
    DataLoadError,
    clean_dataframe,
    get_sheet_names_from_google,
    load_from_google_sheet,
    load_from_uploaded_file,
)
from src.transform import (
    filter_by_manzana,
    get_manzana_column,
    get_timestamp_column,
    open_responses,
    participation_by_manzana,
    question_table,
    resolve_questions,
    unanswered_columns_report,
    value_counts_table,
)


st.set_page_config(
    page_title="Dashboard Encuesta · Rincón de Valencia",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_styles()
hero()


def get_secret_url() -> str:
    """Lee URL desde secrets si existe; de lo contrario usa la URL por defecto."""
    try:
        return st.secrets.get("GOOGLE_SHEET_URL", DEFAULT_GOOGLE_SHEET_URL)
    except Exception:
        return DEFAULT_GOOGLE_SHEET_URL


@st.cache_data(show_spinner="Consultando hojas disponibles...")
def cached_sheet_names(url: str) -> list[str]:
    return get_sheet_names_from_google(url)


@st.cache_data(show_spinner="Cargando base de datos...")
def cached_google_data(url: str, sheet_name: str | int) -> pd.DataFrame:
    df_raw = load_from_google_sheet(url, sheet_name=sheet_name)
    return clean_dataframe(df_raw)


@st.cache_data(show_spinner="Preparando archivo de descarga...")
def dataframe_to_excel_bytes(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="datos_filtrados")
    return output.getvalue()


# =========================
# Sidebar: carga y filtros
# =========================

st.sidebar.markdown("## Fuente de datos")
source_mode = st.sidebar.radio(
    "Selecciona el origen de la información",
    ["Google Sheets", "Subir archivo local"],
    horizontal=False,
)

if st.sidebar.button("🔄 Actualizar datos", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

url = get_secret_url()
selected_sheet = 0
uploaded_file = None
load_error = None

if source_mode == "Google Sheets":
    url = st.sidebar.text_area(
        "Enlace de Google Sheets",
        value=url,
        height=85,
        help="El archivo debe estar compartido como 'Cualquier persona con el enlace puede ver'.",
    )

    try:
        sheets = cached_sheet_names(url)
        if sheets:
            selected_sheet = st.sidebar.selectbox("Hoja del archivo", sheets, index=0)
        else:
            selected_sheet = 0
    except Exception as exc:
        load_error = exc
        selected_sheet = 0
else:
    uploaded_file = st.sidebar.file_uploader("Sube un archivo .xlsx, .xls o .csv", type=["xlsx", "xls", "csv"])

st.sidebar.markdown("## Parámetros")
total_viviendas = st.sidebar.number_input(
    "Total de viviendas esperadas",
    min_value=1,
    value=TOTAL_VIVIENDAS_ESPERADAS,
    step=1,
    help="Se usa para calcular el porcentaje de participación.",
)

# =========================
# Carga de datos
# =========================

try:
    if source_mode == "Google Sheets":
        if load_error is not None:
            raise load_error
        df = cached_google_data(url, selected_sheet)
    else:
        if uploaded_file is None:
            st.info("Sube un archivo local o selecciona Google Sheets para iniciar el dashboard.")
            st.stop()
        df = clean_dataframe(load_from_uploaded_file(uploaded_file))
except Exception as exc:
    message = str(exc)
    st.error(f"No fue posible cargar los datos: {message}")
    st.markdown(
        """
        <div class="small-warning">
        Revisa que el Google Sheet esté compartido con permiso de lectura para cualquier persona con el enlace.
        También puedes descargarlo como Excel y cargarlo desde la opción <b>Subir archivo local</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

if df.empty:
    st.warning("La base cargada no contiene registros.")
    st.stop()

resolved = resolve_questions(df)
manzana_col = get_manzana_column(df, resolved)
timestamp_col = get_timestamp_column(df)

# Permitir selección manual si no se detectó manzana.
st.sidebar.markdown("## Filtros")
if manzana_col is None:
    manzana_col = st.sidebar.selectbox(
        "Columna de manzana no detectada. Selecciónala manualmente",
        [None] + list(df.columns),
        format_func=lambda x: "No aplicar" if x is None else x,
    )

selected_manzanas = []
if manzana_col and manzana_col in df.columns:
    available_manzanas = sorted(df[manzana_col].dropna().astype(str).unique().tolist())
    selected_manzanas = st.sidebar.multiselect(
        "Filtrar por manzana",
        available_manzanas,
        default=available_manzanas,
    )

# Filtros adicionales para modalidad y tipo de residencia.
df_filtered = filter_by_manzana(df, manzana_col, selected_manzanas)

for q_code, label in [("modalidad", "Modalidad"), ("tipo_residencia", "Tipo de residencia")]:
    col_found = None
    for q in resolved.get("Información general", []):
        if q.get("code") == q_code:
            col_found = q.get("column")
            break
    if col_found and col_found in df_filtered.columns:
        values = sorted(df_filtered[col_found].dropna().astype(str).unique().tolist())
        selected = st.sidebar.multiselect(f"Filtrar por {label.lower()}", values, default=values)
        if selected:
            df_filtered = df_filtered[df_filtered[col_found].astype(str).isin(selected)]

st.sidebar.caption(f"Registros filtrados: {len(df_filtered):,} de {len(df):,}")

# =========================
# Tabs del dashboard
# =========================

tabs = st.tabs(SECTION_ORDER)
tab_map = dict(zip(SECTION_ORDER, tabs))

# =========================
# Resumen general
# =========================

with tab_map["Resumen general"]:
    section_header(
        "Resumen general",
        "Indicadores principales de participación y lectura inicial de la encuesta.",
    )

    total_respuestas = len(df_filtered)
    participation = (total_respuestas / total_viviendas * 100) if total_viviendas else 0
    manzanas_con_respuesta = df_filtered[manzana_col].dropna().nunique() if manzana_col and manzana_col in df_filtered.columns else 0

    last_update = "No disponible"
    if timestamp_col and timestamp_col in df_filtered.columns:
        parsed_dates = pd.to_datetime(df_filtered[timestamp_col], errors="coerce")
        if parsed_dates.notna().any():
            last_update = parsed_dates.max().strftime("%d/%m/%Y %I:%M %p")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card(f"{total_respuestas:,}", "Respuestas", "Encuestas registradas con los filtros actuales")
    with c2:
        kpi_card(f"{participation:.1f}%", "Participación", f"Sobre {total_viviendas:,} viviendas esperadas")
    with c3:
        kpi_card(f"{manzanas_con_respuesta:,}", "Manzanas", "Manzanas con al menos una respuesta")
    with c4:
        kpi_card(last_update, "Última actualización", "Según marca temporal, si existe")

    st.markdown("---")
    col_left, col_right = st.columns([1.15, 1])

    with col_left:
        if manzana_col:
            part = participation_by_manzana(df_filtered, manzana_col)
            part_table = part.rename(columns={"Respuestas": "Cantidad"})
            part_table["Porcentaje"] = (part_table["Cantidad"] / max(total_respuestas, 1) * 100).round(1)
            fig = make_bar_chart(part_table.rename(columns={"Manzana": "Respuesta"}), "Participación por manzana", orientation="h")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No se detectó la columna de manzana.")

    with col_right:
        st.markdown("### Lecturas rápidas")
        quick_questions = [
            ("6.4", "Percepción de seguridad"),
            ("3.4", "Afectación por ruido"),
            ("8.1", "Priorización en Reglamento y Manual"),
        ]
        for code, title in quick_questions:
            q_found = None
            for questions in resolved.values():
                for q in questions:
                    if q.get("code") == code:
                        q_found = q
                        break
                if q_found:
                    break
            if q_found and q_found.get("column") in df_filtered.columns:
                table = question_table(df_filtered, q_found)
                st.markdown(f"**{title}**")
                st.dataframe(table.head(5), hide_index=True, use_container_width=True)

    with st.expander("Revisión técnica de columnas detectadas"):
        st.dataframe(unanswered_columns_report(resolved), use_container_width=True, hide_index=True)

# =========================
# Información general
# =========================

with tab_map["Información general"]:
    section_header(
        "Información general",
        "Caracterización de modalidad, manzana, tipo y tiempo de residencia.",
    )
    for q in resolved.get("Información general", []):
        if q.get("code") == "tiempo_residencia":
            # El tiempo de residencia puede llegar como texto libre; se muestra tabla de valores más frecuentes.
            table = value_counts_table(df_filtered, q.get("column")) if q.get("found") else pd.DataFrame()
        else:
            table = question_table(df_filtered, q)
        render_question(df_filtered, q, table, prefer_pie=True)

# =========================
# Secciones temáticas
# =========================

for section in [
    "Ambiente y tranquilidad",
    "Hábitos de descanso y tranquilidad",
    "Ruido, tranquilidad y zonas comunes",
    "Manejo de mascotas",
    "Manejo de residuos y disposición de basuras",
    "Seguridad y movilidad",
    "Cultura de convivencia",
    "Participación comunitaria",
]:
    with tab_map[section]:
        section_header(section, "Resultados filtrados por las opciones seleccionadas en el panel lateral.")
        for q in resolved.get(section, []):
            if q.get("open"):
                continue
            table = question_table(df_filtered, q)
            render_question(df_filtered, q, table, prefer_pie=not q.get("multi", False))

# =========================
# Respuestas abiertas
# =========================

with tab_map["Respuestas abiertas"]:
    section_header(
        "Respuestas abiertas",
        "Recomendaciones adicionales registradas por los residentes.",
    )
    open_df = open_responses(df_filtered, resolved)
    if open_df.empty:
        st.info("No se encontraron respuestas abiertas con los filtros seleccionados.")
    else:
        search_text = st.text_input("Buscar palabra o frase en recomendaciones")
        display_open = open_df.copy()
        if search_text:
            mask = display_open.apply(lambda row: search_text.lower() in " ".join(row.astype(str)).lower(), axis=1)
            display_open = display_open[mask]
        st.dataframe(display_open, use_container_width=True, hide_index=True)
        st.download_button(
            "Descargar respuestas abiertas en CSV",
            data=display_open.to_csv(index=False).encode("utf-8-sig"),
            file_name="respuestas_abiertas.csv",
            mime="text/csv",
            use_container_width=True,
        )

# =========================
# Base de datos
# =========================

with tab_map["Base de datos"]:
    section_header(
        "Base de datos",
        "Vista completa de los registros filtrados y opciones de descarga.",
    )
    st.dataframe(df_filtered, use_container_width=True, hide_index=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.download_button(
            "Descargar CSV filtrado",
            data=df_filtered.to_csv(index=False).encode("utf-8-sig"),
            file_name="encuesta_filtrada.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_b:
        st.download_button(
            "Descargar Excel filtrado",
            data=dataframe_to_excel_bytes(df_filtered),
            file_name="encuesta_filtrada.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

st.caption(
    f"Dashboard generado el {datetime.now().strftime('%d/%m/%Y %I:%M %p')} · "
    "Diseño institucional inspirado en la paleta visual suministrada."
)
