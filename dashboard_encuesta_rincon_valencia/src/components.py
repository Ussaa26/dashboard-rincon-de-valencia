"""Componentes visuales reutilizables del dashboard."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import COLORS


def inject_global_styles() -> None:
    """Inyecta CSS para lograr el estilo institucional oscuro/vino/ocre."""
    st.markdown(
        f"""
        <style>
        :root {{
            --bg: {COLORS['background']};
            --panel: {COLORS['panel']};
            --panel-alt: {COLORS['panel_alt']};
            --wine: {COLORS['wine']};
            --wine-dark: {COLORS['wine_dark']};
            --gold: {COLORS['gold']};
            --ochre: {COLORS['ochre']};
            --beige: {COLORS['beige']};
            --cream: {COLORS['cream']};
            --green: {COLORS['green']};
            --muted: {COLORS['muted']};
        }}

        .stApp {{
            background:
                radial-gradient(circle at 15% 0%, rgba(123, 30, 43, 0.28), transparent 30%),
                radial-gradient(circle at 80% 10%, rgba(216, 160, 61, 0.18), transparent 35%),
                linear-gradient(135deg, var(--bg) 0%, #15100D 55%, #0B0A08 100%);
            color: var(--cream);
        }}

        .block-container {{
            padding-top: 1.4rem;
            padding-bottom: 2rem;
            max-width: 1500px;
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #140F0D 0%, #241914 100%);
            border-right: 1px solid rgba(216, 160, 61, 0.25);
        }}

        [data-testid="stSidebar"] * {{
            color: var(--cream);
        }}

        .hero-card {{
            background: linear-gradient(135deg, rgba(123, 30, 43, .95), rgba(34, 26, 20, .96));
            border: 1px solid rgba(216, 160, 61, .35);
            box-shadow: 0 18px 55px rgba(0, 0, 0, .35);
            border-radius: 26px;
            padding: 26px 30px;
            margin-bottom: 18px;
            position: relative;
            overflow: hidden;
        }}

        .hero-card::after {{
            content: "";
            position: absolute;
            right: -120px;
            top: -110px;
            width: 260px;
            height: 260px;
            border-radius: 50%;
            background: rgba(216, 160, 61, .16);
        }}

        .hero-title {{
            font-size: clamp(28px, 4vw, 46px);
            font-weight: 900;
            color: var(--cream);
            letter-spacing: -0.8px;
            margin: 0;
            line-height: 1.04;
        }}

        .hero-subtitle {{
            font-size: 17px;
            color: var(--beige);
            margin-top: 10px;
            max-width: 900px;
        }}

        .pill {{
            display: inline-block;
            padding: 7px 13px;
            border-radius: 999px;
            background: rgba(216, 160, 61, .18);
            border: 1px solid rgba(216, 160, 61, .32);
            color: var(--beige);
            font-weight: 700;
            font-size: 13px;
            margin-bottom: 12px;
        }}

        .kpi-card {{
            background: linear-gradient(180deg, rgba(255, 247, 232, .98), rgba(243, 225, 195, .96));
            border-radius: 22px;
            padding: 22px;
            box-shadow: 0 14px 35px rgba(0,0,0,.22);
            border-left: 9px solid var(--wine);
            min-height: 132px;
        }}

        .kpi-number {{
            color: var(--wine);
            font-size: 36px;
            line-height: 1;
            font-weight: 900;
            margin-bottom: 8px;
        }}

        .kpi-label {{
            color: #493528;
            font-size: 14px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: .4px;
        }}

        .kpi-note {{
            color: #6D5546;
            font-size: 13px;
            margin-top: 8px;
        }}

        .section-title {{
            color: var(--cream);
            font-size: 26px;
            font-weight: 900;
            margin-top: 8px;
            margin-bottom: 2px;
        }}

        .section-caption {{
            color: var(--muted);
            font-size: 15px;
            margin-bottom: 12px;
        }}

        .question-card {{
            background: rgba(23, 18, 14, .82);
            border: 1px solid rgba(216, 160, 61, .20);
            border-radius: 22px;
            padding: 18px 18px 10px 18px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, .22);
            margin-bottom: 16px;
        }}

        .question-title {{
            color: var(--beige);
            font-weight: 850;
            font-size: 18px;
            margin-bottom: 8px;
        }}

        div[data-testid="stMetric"] {{
            background: rgba(255, 247, 232, .96);
            padding: 16px 18px;
            border-radius: 18px;
            border-bottom: 4px solid var(--gold);
        }}

        div[data-testid="stMetric"] label, div[data-testid="stMetric"] div {{
            color: #3F2E25 !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            flex-wrap: wrap;
        }}

        .stTabs [data-baseweb="tab"] {{
            background: rgba(255, 247, 232, .09);
            border-radius: 999px;
            border: 1px solid rgba(216, 160, 61, .22);
            color: var(--cream);
            padding: 8px 16px;
        }}

        .stTabs [aria-selected="true"] {{
            background: var(--wine) !important;
            color: #fff !important;
            border: 1px solid rgba(216, 160, 61, .55) !important;
        }}

        .stDataFrame, .stTable {{
            background-color: rgba(255, 247, 232, .98);
            border-radius: 18px;
        }}

        .small-warning {{
            background: rgba(216,160,61,.12);
            color: var(--beige);
            padding: 12px 14px;
            border-radius: 14px;
            border: 1px solid rgba(216,160,61,.26);
            margin-bottom: 12px;
        }}

        h1, h2, h3 {{ color: var(--cream); }}
        p, li, span {{ color: inherit; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero() -> None:
    """Encabezado principal."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="pill">Conjunto Rincón de Valencia · Encuesta comunitaria</div>
            <h1 class="hero-title">Dashboard de Convivencia, Seguridad y Bienestar Comunitario</h1>
            <div class="hero-subtitle">
                Visualización de participación, tranquilidad, ruido, mascotas, residuos, movilidad,
                cultura de convivencia y participación en la actualización normativa.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(value: str, label: str, note: str = "") -> None:
    """Tarjeta KPI con estilo institucional."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-number">{value}</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, caption: str = "") -> None:
    """Título de sección."""
    st.markdown(f"<div class='section-title'>{title}</div>", unsafe_allow_html=True)
    if caption:
        st.markdown(f"<div class='section-caption'>{caption}</div>", unsafe_allow_html=True)


def make_bar_chart(table: pd.DataFrame, title: str, orientation: str = "auto"):
    """Crea un gráfico de barras con Plotly."""
    if table is None or table.empty:
        return None

    data = table.copy()
    data["Etiqueta"] = data["Respuesta"].astype(str)

    if orientation == "auto":
        horizontal = len(data) > 5 or data["Etiqueta"].str.len().max() > 28
    else:
        horizontal = orientation == "h"

    color_sequence = [
        COLORS["gold"],
        COLORS["wine"],
        COLORS["green"],
        COLORS["ochre"],
        COLORS["teal"],
        COLORS["danger"],
    ]

    if horizontal:
        data = data.sort_values("Cantidad", ascending=True)
        fig = px.bar(
            data,
            x="Cantidad",
            y="Etiqueta",
            orientation="h",
            text="Porcentaje",
            color="Etiqueta",
            color_discrete_sequence=color_sequence,
            title=title,
        )
        fig.update_traces(texttemplate="%{text}%", textposition="outside", cliponaxis=False)
        fig.update_layout(yaxis_title="", xaxis_title="Cantidad de respuestas", showlegend=False)
    else:
        fig = px.bar(
            data,
            x="Etiqueta",
            y="Cantidad",
            text="Porcentaje",
            color="Etiqueta",
            color_discrete_sequence=color_sequence,
            title=title,
        )
        fig.update_traces(texttemplate="%{text}%", textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_title="", yaxis_title="Cantidad de respuestas", showlegend=False)

    fig.update_layout(
        title_font=dict(size=18, color=COLORS["cream"]),
        font=dict(color=COLORS["cream"]),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=55, b=25),
        xaxis=dict(gridcolor="rgba(255,255,255,.12)", zerolinecolor="rgba(255,255,255,.18)"),
        yaxis=dict(gridcolor="rgba(255,255,255,.08)", zerolinecolor="rgba(255,255,255,.18)"),
        hoverlabel=dict(bgcolor=COLORS["panel"], font_color=COLORS["cream"]),
    )
    return fig


def make_pie_chart(table: pd.DataFrame, title: str):
    """Crea un gráfico de torta/dona."""
    if table is None or table.empty:
        return None

    fig = px.pie(
        table,
        names="Respuesta",
        values="Cantidad",
        hole=0.45,
        title=title,
        color_discrete_sequence=[COLORS["gold"], COLORS["wine"], COLORS["green"], COLORS["ochre"], COLORS["teal"]],
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(
        title_font=dict(size=18, color=COLORS["cream"]),
        font=dict(color=COLORS["cream"]),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color=COLORS["cream"])),
        margin=dict(l=10, r=10, t=55, b=10),
    )
    return fig


def render_question(df: pd.DataFrame, q: dict, table: pd.DataFrame, prefer_pie: bool = False) -> None:
    """Renderiza una pregunta con gráfico y tabla."""
    st.markdown("<div class='question-card'>", unsafe_allow_html=True)
    st.markdown(f"<div class='question-title'>{q.get('code', '')} · {q.get('label', '')}</div>", unsafe_allow_html=True)

    if not q.get("found"):
        st.warning("No se encontró una columna asociada a esta pregunta. Revisa los nombres del archivo exportado.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    if table.empty:
        st.info("No hay respuestas disponibles para esta pregunta con los filtros seleccionados.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    col_chart, col_table = st.columns([2.2, 1])
    with col_chart:
        if prefer_pie and len(table) <= 4:
            fig = make_pie_chart(table, "Distribución de respuestas")
        else:
            fig = make_bar_chart(table, "Distribución de respuestas")
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    with col_table:
        st.dataframe(table, use_container_width=True, hide_index=True)

    st.markdown("</div>", unsafe_allow_html=True)
