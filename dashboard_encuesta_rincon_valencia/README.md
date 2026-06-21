# Dashboard Encuesta · Conjunto Rincón de Valencia

Proyecto en Streamlit para visualizar la **Encuesta de Convivencia, Seguridad y Bienestar Comunitario** del Conjunto Rincón de Valencia.

El dashboard está preparado para:

- Cargar datos desde Google Sheets.
- Cargar un archivo local Excel o CSV.
- Filtrar por manzana, modalidad y tipo de residencia.
- Calcular participación frente al total esperado de viviendas.
- Visualizar resultados por las 8 secciones temáticas de la encuesta.
- Analizar preguntas de selección única y selección múltiple.
- Revisar respuestas abiertas.
- Descargar datos filtrados en CSV o Excel.

## 1. Estructura del proyecto

```text
dashboard_encuesta_rincon_valencia/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── data/
│   └── sample_data.csv
└── src/
    ├── __init__.py
    ├── config.py
    ├── data_loader.py
    ├── transform.py
    └── components.py
```

## 2. Instalación local en Visual Studio Code

Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
python -m venv .venv
```

En Windows:

```bash
.venv\Scripts\activate
```

En macOS/Linux:

```bash
source .venv/bin/activate
```

Instala las dependencias:

```bash
pip install -r requirements.txt
```

Ejecuta el dashboard:

```bash
streamlit run app.py
```

## 3. Conexión con Google Sheets

El archivo ya trae preconfigurado el enlace suministrado:

```text
https://docs.google.com/spreadsheets/d/1-e8Kcvn0BD6x--fkoFDUKKsAovD5PG75wU4gOnpuBaA/edit?usp=sharing
```

Para que funcione, el Google Sheet debe estar compartido con esta configuración:

```text
Cualquier persona con el enlace puede ver
```

Si Google no permite la descarga, el dashboard mostrará un mensaje de error. En ese caso puedes descargar el archivo como Excel y usar la opción **Subir archivo local**.

## 4. Guardar el enlace en secrets

Opcionalmente, copia este archivo:

```text
.streamlit/secrets.toml.example
```

y renómbralo como:

```text
.streamlit/secrets.toml
```

Luego edita el valor de `GOOGLE_SHEET_URL`.

El archivo `secrets.toml` está ignorado por Git para evitar publicar enlaces o credenciales privadas.

## 5. Ajustar el total de viviendas

El valor por defecto es **211 viviendas**. Puedes modificarlo desde la barra lateral del dashboard o en `src/config.py`:

```python
TOTAL_VIVIENDAS_ESPERADAS = 211
```

## 6. Personalización de colores

La paleta está en `src/config.py`:

```python
COLORS = {
    "background": "#0B0A08",
    "wine": "#7B1E2B",
    "gold": "#D8A03D",
    "ochre": "#B9792A",
    "beige": "#F3E1C3",
    "green": "#2E7D68",
}
```

El diseño está inspirado en el referente visual compartido: fondo oscuro, vino tinto, ocre, dorado, beige y verde institucional.

## 7. Ajuste de preguntas

El mapeo de preguntas está en `src/config.py`, dentro de `QUESTION_MAP`.

El dashboard busca las columnas por palabras clave para evitar errores cuando Google Forms exporta preguntas con textos largos.

Si alguna pregunta aparece como **No encontrada**, revisa el expander **Revisión técnica de columnas detectadas** en la pestaña **Resumen general** y ajusta las palabras clave en `QUESTION_MAP`.

## 8. Preguntas de selección múltiple

Las preguntas de selección múltiple se cuentan usando opciones conocidas guardadas en `MULTI_OPTIONS`.

Esto es importante porque algunas opciones contienen comas internas; por eso no se recomienda separar respuestas únicamente por coma.

## 9. Subir a GitHub

Desde la carpeta del proyecto:

```bash
git init
git add .
git commit -m "Dashboard encuesta Rincon de Valencia"
```

Luego crea el repositorio en GitHub y sigue las instrucciones de conexión remota que te indique GitHub.
