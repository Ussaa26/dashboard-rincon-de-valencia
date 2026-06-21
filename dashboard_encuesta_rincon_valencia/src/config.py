"""
Configuración central del dashboard.
Aquí se define el enlace base, la paleta visual y la estructura de la encuesta.
"""

DEFAULT_GOOGLE_SHEET_URL = "https://docs.google.com/spreadsheets/d/1-e8Kcvn0BD6x--fkoFDUKKsAovD5PG75wU4gOnpuBaA/edit?usp=sharing"

TOTAL_VIVIENDAS_ESPERADAS = 211

# Paleta inspirada en el referente visual compartido: vino tinto, ocres, beige, verde y fondo oscuro.
COLORS = {
    "background": "#0B0A08",
    "panel": "#17120E",
    "panel_alt": "#221A14",
    "wine": "#7B1E2B",
    "wine_dark": "#4B1117",
    "gold": "#D8A03D",
    "ochre": "#B9792A",
    "beige": "#F3E1C3",
    "cream": "#FFF7E8",
    "green": "#2E7D68",
    "teal": "#276D74",
    "muted": "#CDBB9E",
    "danger": "#B84A3A",
}

SECTION_ORDER = [
    "Resumen general",
    "Información general",
    "Ambiente y tranquilidad",
    "Hábitos de descanso y tranquilidad",
    "Ruido, tranquilidad y zonas comunes",
    "Manejo de mascotas",
    "Manejo de residuos y disposición de basuras",
    "Seguridad y movilidad",
    "Cultura de convivencia",
    "Participación comunitaria",
    "Respuestas abiertas",
    "Base de datos",
]

# Cada pregunta se identifica con palabras clave para encontrar la columna real exportada por Google Forms.
# Esto evita depender al 100% de que el nombre de la columna sea idéntico.
QUESTION_MAP = {
    "Información general": [
        {"code": "modalidad", "label": "Modalidad de la encuesta", "keywords": ["modalidad", "encuesta"]},
        {"code": "manzana", "label": "Ubicación de la casa (manzana)", "keywords": ["ubicacion", "casa", "manzana"]},
        {"code": "tipo_residencia", "label": "Tipo de residencia", "keywords": ["tipo", "residencia"]},
        {"code": "tiempo_residencia", "label": "Tiempo de residencia", "keywords": ["tiempo", "residencia", "conjunto"]},
    ],
    "Ambiente y tranquilidad": [
        {"code": "1.1", "label": "Nivel de tranquilidad dentro del conjunto", "keywords": ["1.1", "tranquilidad", "conjunto", "general"]},
        {"code": "1.2", "label": "Nivel de tranquilidad en su manzana", "keywords": ["1.2", "tranquilidad", "manzana"]},
    ],
    "Hábitos de descanso y tranquilidad": [
        {"code": "2.1", "label": "Momentos en los que requiere condiciones de tranquilidad", "keywords": ["2.1", "momentos", "tranquilidad", "trabajo", "estudio"], "multi": True},
    ],
    "Ruido, tranquilidad y zonas comunes": [
        {"code": "3.1", "label": "Tipos de ruido más frecuentes", "keywords": ["3.1", "tipos", "ruido", "frecuencia"], "multi": True},
        {"code": "3.2", "label": "Frecuencia de situaciones de ruido", "keywords": ["3.2", "frecuencia", "ruido"]},
        {"code": "3.3", "label": "Horarios en los que se presenta el ruido", "keywords": ["3.3", "horarios", "presentan"], "multi": True},
        {"code": "3.4", "label": "Afectación al bienestar, descanso o calidad de vida", "keywords": ["3.4", "afectan", "bienestar", "descanso"]},
        {"code": "3.5", "label": "Adecuación de horarios de salones y polideportivo", "keywords": ["3.5", "horarios", "salones", "polideportivo"]},
        {"code": "3.6", "label": "Situaciones observadas en salones o polideportivo", "keywords": ["3.6", "situaciones", "salones", "polideportivo"], "multi": True},
        {"code": "3.7", "label": "Necesidad de revisar horarios", "keywords": ["3.7", "revisar", "ajustar", "horarios"]},
        {"code": "3.8", "label": "Medidas necesarias para regular ruido y zonas comunes", "keywords": ["3.8", "medidas", "regular", "ruido"], "multi": True},
    ],
    "Manejo de mascotas": [
        {"code": "4.1", "label": "Situaciones relacionadas con mascotas", "keywords": ["4.1", "mascotas", "presentan"], "multi": True},
        {"code": "4.2", "label": "Frecuencia de situaciones relacionadas con mascotas", "keywords": ["4.2", "frecuencia", "mascotas"]},
        {"code": "4.3", "label": "Cumplimiento de normas sobre manejo de mascotas", "keywords": ["4.3", "cumple", "normas", "mascotas"]},
    ],
    "Manejo de residuos y disposición de basuras": [
        {"code": "5.1", "label": "Situaciones relacionadas con manejo de residuos", "keywords": ["5.1", "residuos", "observado"], "multi": True},
        {"code": "5.2", "label": "Frecuencia de situaciones relacionadas con residuos", "keywords": ["5.2", "frecuencia", "residuos"]},
        {"code": "5.3", "label": "Cumplimiento de normas sobre residuos y reciclaje", "keywords": ["5.3", "cumple", "residuos", "reciclaje"]},
    ],
    "Seguridad y movilidad": [
        {"code": "6.1", "label": "Situaciones de seguridad, movilidad o parqueaderos", "keywords": ["6.1", "seguridad", "movilidad", "parqueaderos"], "multi": True},
        {"code": "6.2", "label": "Frecuencia de situaciones de seguridad y movilidad", "keywords": ["6.2", "frecuencia", "situaciones"]},
        {"code": "6.3", "label": "Efectos del uso inadecuado de parqueaderos y vías", "keywords": ["6.3", "genera", "parqueaderos", "vias"], "multi": True},
        {"code": "6.4", "label": "Percepción de seguridad dentro del conjunto", "keywords": ["6.4", "percepcion", "seguridad"]},
    ],
    "Cultura de convivencia": [
        {"code": "7.1", "label": "Situaciones relacionadas con convivencia", "keywords": ["7.1", "convivencia", "observado"], "multi": True},
        {"code": "7.2", "label": "Frecuencia de situaciones de convivencia", "keywords": ["7.2", "frecuencia", "situaciones"]},
        {"code": "7.3", "label": "Necesidad de fortalecer cultura de respeto y convivencia", "keywords": ["7.3", "fortalecer", "respeto", "convivencia"]},
        {"code": "7.4", "label": "Disposición a participar en campañas de convivencia", "keywords": ["7.4", "participar", "campanas", "convivencia"]},
        {"code": "7.5", "label": "Estrategias para mejorar la convivencia", "keywords": ["7.5", "estrategia", "mejorar", "convivencia"], "multi": True},
        {"code": "7.6", "label": "Causas principales de los problemas de convivencia", "keywords": ["7.6", "principales", "problemas", "convivencia"], "multi": True},
    ],
    "Participación comunitaria": [
        {"code": "8.1", "label": "Priorización en la actualización del Reglamento y Manual", "keywords": ["8.1", "priorizadas", "reglamento", "manual"]},
        {"code": "8.2", "label": "Formas de participación en la actualización normativa", "keywords": ["8.2", "participar", "construccion", "actualizacion"], "multi": True},
        {"code": "8.3", "label": "Recomendaciones adicionales", "keywords": ["8.3", "recomendaciones", "adicionales"], "open": True},
    ],
}

# Opciones conocidas para preguntas de selección múltiple.
# Se cuentan por coincidencia de texto y no por split simple, porque algunas opciones contienen comas.
MULTI_OPTIONS = {
    "2.1": ["Mañana", "Tarde", "Noche", "Madrugada", "Fines de semana", "No requiere condiciones especiales", "Otros"],
    "3.1": [
        "Música a alto volumen",
        "Reuniones, fiestas o celebraciones ruidosas en viviendas",
        "Ruido generado por actividades en salones comunales",
        "Ruido generado por actividades en el polideportivo",
        "Gritos, discusiones o comportamientos que afectan la tranquilidad",
        "Ruido de mascotas",
        "Ruido de vehículos, motocicletas, bicicletas o patinetas",
        "Ruido por obras, mantenimientos o reparaciones",
        "No he observado situaciones de ruido relevantes",
        "Otros",
    ],
    "3.3": ["En la mañana", "En la tarde", "En la noche", "En la madrugada", "Fines de semana", "Festivos", "Otros"],
    "3.6": [
        "Uso fuera del horario permitido",
        "Música o ruido a alto volumen",
        "Reuniones o actividades que afectan el descanso de los residentes",
        "Falta de limpieza o entrega inadecuada del espacio",
        "Presencia de menores sin supervisión",
        "Uso inadecuado del espacio o de los implementos",
        "Conflictos entre residentes por el uso del espacio",
        "No he observado situaciones relevantes",
        "Otros",
    ],
    "3.8": [
        "Definir horarios claros",
        "Exigir autorización previa para eventos",
        "Establecer niveles máximos de ruido",
        "Fortalecer el control por parte de la administración y vigilancia",
        "Aplicar llamados de atención o sanciones según el Manual de Convivencia",
        "Realizar campañas pedagógicas sobre convivencia y descanso",
        "Otros",
    ],
    "4.1": [
        "Mascotas sin supervisión o libres en zonas comunes",
        "La no recolección de excrementos por parte de los propietarios o responsables",
        "Ruidos asociados a mascotas",
        "Manejo inadecuado de perros de manejo especial",
        "Ninguna",
        "Otros",
    ],
    "5.1": [
        "Disposición inadecuada de residuos en zonas comunes",
        "Uso inadecuado del shut o cuarto de basuras",
        "Falta de separación de residuos",
        "Ninguna",
        "Otros",
    ],
    "6.1": [
        "Exceso de velocidad dentro del conjunto",
        "Uso inadecuado de parqueaderos privados",
        "Parqueo de vehículos en vías internas o zonas comunes",
        "Parqueo prolongado en zonas no autorizadas",
        "Vehículos que dificultan la movilidad o el tránsito peatonal",
        "Uso de parqueaderos de visitantes por residentes de manera permanente",
        "Percepción de control insuficiente en el ingreso de visitantes o personas externas",
        "Menores sin supervisión de adultos en zonas comunes",
        "Uso inadecuado de bicicletas, motos, patinetas y vehículos",
        "Ninguna",
        "Otros",
    ],
    "6.3": [
        "Afectación a la movilidad",
        "Riesgos de seguridad",
        "Conflictos entre vecinos",
        "Deterioro de zonas comunes",
        "Sensación de desorden en las zonas comunes",
        "Deterioro de vías, andenes o zonas comunes por uso inadecuado de vehículos",
        "No genera afectaciones relevantes",
    ],
    "7.1": [
        "Uso de lenguaje irrespetuoso entre residentes",
        "Situaciones de conflicto o confrontación entre vecinos",
        "Falta de respeto hacia el personal de vigilancia",
        "Falta de respeto hacia la administración del conjunto",
        "Negligencia hacia los llamados de convivencia",
        "Ninguna",
        "Otros",
    ],
    "7.5": ["Campañas pedagógicas", "Mayor control de la administración", "Aplicación de sanciones", "Actividades comunitarias", "Mejor comunicación", "Sensibilización y normas claras"],
    "7.6": ["Falta de cultura ciudadana", "Desconocimiento de las normas", "Falta de control", "Falta de aplicación de sanciones", "Vacíos en el reglamento", "Falta de comunicación", "Otros"],
    "8.2": [
        "Participando en mesas de trabajo presenciales",
        "Participando en reuniones virtuales",
        "Enviando sugerencias, observaciones o propuestas por escrito",
        "Como líder o representante de manzana",
        "Apoyando actividades pedagógicas o comunitarias",
        "Recibiendo información sobre los avances del proceso",
        "No deseo participar por el momento",
    ],
}
