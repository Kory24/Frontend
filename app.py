import streamlit as st
import pandas as pd
import requests
import base64
import time

st.title("📊 Análisis Exploratorio con API Django")

file = st.file_uploader("Sube tu dataset (.csv, .xls, .xlsx)", type=["csv", "xls", "xlsx"])

if file is not None:
    max_retries = 5       # Número máximo de intentos
    retry_delay = 5       # Segundos entre cada intento
    attempt = 0
    success = False

    progress_bar = st.progress(0)
    status_text = st.empty()
    countdown_text = st.empty()

    while attempt < max_retries and not success:
        try:
            response = requests.post(
                "https://mi-django-api-273836288681.us-central1.run.app/api/full-analysis/",
                files={"file": file}
            )
            response.raise_for_status()  # Lanza error si status != 200
            success = True
        except requests.exceptions.ConnectionError:
            attempt += 1
            status_text.warning(f"No se pudo conectar al servidor. Reintentando ({attempt}/{max_retries})...")

            # Countdown visual
            for i in range(retry_delay, 0, -1):
                countdown_text.info(f"Siguiente intento en {i} segundos...")
                progress = int(((attempt - 1 + (retry_delay - i + 1)/retry_delay) / max_retries) * 100)
                progress_bar.progress(progress)
                time.sleep(1)

            countdown_text.empty()  # Limpia el texto del countdown
        except requests.exceptions.HTTPError as e:
            status_text.error(f"Error HTTP: {e}")
            break
        except Exception as e:
            status_text.error(f"Ocurrió un error inesperado: {e}")
            break

    if success:
        progress_bar.progress(100)
        status_text.success("Conexión exitosa con el servidor!")
        
        data = response.json()
        
        # Resumen básico
        st.subheader("📊 Resumen del dataset")
        st.write(f"- Total filas: {data['summary']['filas']}")
        st.write(f"- Total columnas: {data['summary']['columnas']}")
        st.dataframe(pd.DataFrame(data['summary']['primeras_filas']))
        
        # Valores nulos
        st.subheader("🔎 Valores nulos por columna")
        st.dataframe(pd.DataFrame(data["null_summary"]))
        st.image(base64.b64decode(data["null_plot"]), caption="Porcentaje de valores nulos por columna")
        st.image(base64.b64decode(data["total_null_plot"]), caption=f"Porcentaje total de nulos: {data['porcentaje_nulos_total']}%")
        
        # Filas duplicadas
        st.subheader("🔁 Filas duplicadas")
        st.write(f"Total duplicados: {data['duplicados']}")
        st.image(base64.b64decode(data["duplicated_plot"]))
        
        # Estadísticas descriptivas
        st.subheader("📈 Estadísticas descriptivas")
        st.dataframe(pd.DataFrame(data["descriptivas"]))
        
        # Distribución tipos de datos
        st.subheader("📂 Distribución de tipos de datos")
        st.image(base64.b64decode(data["dtypes_plot"]))
        
        
    else:
        status_text.error("No se pudo conectar al servidor después de varios intentos.")
        progress_bar.empty()
