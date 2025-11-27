import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import time

# ==========================================
# CONFIGURACIÓN DE LA PÁGINA
# ==========================================
st.set_page_config(
    page_title="Monitor de Aula IA",
    page_icon="🎓",
    layout="wide"
)

# Título y Diseño
st.title("🎓 Sistema de Análisis de Comportamiento en Aula")
st.markdown("---")

# ==========================================
# 1. CONEXIÓN A LA BASE DE DATOS
# ==========================================
def cargar_datos():
    # Conectamos a la misma BD que llena el otro programa
    conn = sqlite3.connect("tesis.db")
    
    # Leemos todo en un DataFrame de Pandas (como un Excel superpoderoso)
    df = pd.read_sql_query("SELECT * FROM registros", conn)
    conn.close()
    
    # Unimos fecha y hora para poder graficar en el tiempo
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["fecha"] + " " + df["hora"])
    
    return df

# Botón de actualizar manual (aunque Streamlit se actualiza al interactuar)
if st.button("Actualizar Datos"):
    st.rerun()

# Cargamos los datos
df = cargar_datos()

if df.empty:
    st.warning("Aún no hay datos en la base de datos. Ejecuta el sistema de cámara primero.")
    st.stop()

# ==========================================
# 2. BARRA LATERAL (FILTROS)
# ==========================================
st.sidebar.header("Filtros")

# Filtro por Alumno
lista_alumnos = df["alumno"].unique()
alumno_seleccionado = st.sidebar.selectbox("Seleccionar Alumno:", ["Todos"] + list(lista_alumnos))

# Filtro por Fecha
lista_fechas = df["fecha"].unique()
fecha_seleccionada = st.sidebar.selectbox("Seleccionar Fecha:", lista_fechas)

# Aplicamos filtros
df_filtrado = df[df["fecha"] == fecha_seleccionada]

if alumno_seleccionado != "Todos":
    df_filtrado = df_filtrado[df_filtrado["alumno"] == alumno_seleccionado]

# ==========================================
# 3. MÉTRICAS PRINCIPALES (KPIs)
# ==========================================
# Dividimos la pantalla en 4 columnas
col1, col2, col3, col4 = st.columns(4)

total_registros = len(df_filtrado)
conteo_estados = df_filtrado["estado"].value_counts()

# Calculamos porcentajes (manejando errores si está vacío)
atentos = conteo_estados.get("ATENTO", 0)
distraidos = conteo_estados.get("DISTRAIDO", 0)
durmiendo = conteo_estados.get("DURMIENDO", 0)

pct_atencion = round((atentos / total_registros) * 100, 1) if total_registros > 0 else 0

with col1:
    st.metric(label="Registros Analizados", value=total_registros)
with col2:
    st.metric(label="Nivel de Atención Global", value=f"{pct_atencion}%", delta_color="normal")
with col3:
    st.metric(label="Alertas de Sueño", value=durmiendo, delta_color="inverse")
with col4:
    st.metric(label="Momentos de Distracción", value=distraidos)

st.markdown("---")

# ==========================================
# 4. GRÁFICOS INTERACTIVOS
# ==========================================
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("Distribución de Comportamiento")
    # Gráfico de Pastel (Pie Chart)
    if total_registros > 0:
        fig_pastel = px.pie(
            df_filtrado, 
            names="estado", 
            title=f"Estado de {alumno_seleccionado}",
            color="estado",
            color_discrete_map={
                "ATENTO": "green",
                "DISTRAIDO": "orange",
                "DURMIENDO": "red"
            }
        )
        st.plotly_chart(fig_pastel, use_container_width=True)
    else:
        st.info("Sin datos para gráfico.")

with col_graf2:
    st.subheader("Tendencia de Fatiga (Ojos)")
    # Gráfico de Línea del EAR (Apertura de ojos) en el tiempo
    if total_registros > 0:
        fig_linea = px.line(
            df_filtrado, 
            x="timestamp", 
            y="ear", 
            color="alumno",
            title="Apertura de Ojos en el tiempo (EAR)",
            labels={"ear": "Apertura Ojos (0.0 = Cerrado)", "timestamp": "Hora"}
        )
        # Agregamos una línea roja que indica el umbral de sueño
        fig_linea.add_hline(y=0.22, line_dash="dash", line_color="red", annotation_text="Umbral Sueño")
        st.plotly_chart(fig_linea, use_container_width=True)
    else:
        st.info("Sin datos para gráfico.")

# ==========================================
# 5. TABLA DE DATOS RAW
# ==========================================
with st.expander("Ver Tabla de Datos Detallada"):
    st.dataframe(df_filtrado.sort_values(by="timestamp", ascending=False))