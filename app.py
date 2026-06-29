# =====================================================
# Panama Spatial Insights - app.py
# =====================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import json

# =====================================================
# CONFIGURACIÓN DE PÁGINA
# =====================================================

st.set_page_config(
    page_title="Panama Spatial Insights",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CARGA DE DATOS
# =====================================================

@st.cache_data
def load_data():
    # Cargar datos principales
    df = pd.read_excel("datos_icpp.xlsx")
    
    # Variables seleccionadas
    variables = [
        "Provincia",
        "PIB_pc",
        "Tasa_Desocu",
        "Inf_Prov",
        "Edu_Nivel",
        "Dens_Pob",
        "PLS1",
        "PIB_Part"
    ]
    
    df = df[variables].dropna().copy()
    
    return df

@st.cache_data
def load_geojson():
    with open("panama_provincias.geojson", encoding="utf-8") as f:
        return json.load(f)

# Cargar todo
df = load_data()
geojson = load_geojson()

# =====================================================
# MOTOR DE CORRELACIONES + INTERPRETACIÓN
# =====================================================

def generar_interpretacion(df, provincia_seleccionada, indicador_seleccionado):
    """
    Genera texto interpretativo basado en correlaciones del sistema
    """
    
    variables = [
        "PIB_pc",
        "Tasa_Desocu",
        "Inf_Prov",
        "Edu_Nivel",
        "Dens_Pob",
        "PLS1",
        "PIB_Part"
    ]
    
    # Datos de la provincia seleccionada
    row = df[df["Provincia"] == provincia_seleccionada].iloc[0]
    
    # Matriz de correlación
    corr = df[variables].corr()
    
    # ---- 1. CORRELACIONES FUERTES DEL SISTEMA ----
    relaciones = []
    for v1 in variables:
        for v2 in variables:
            if v1 >= v2:
                continue
            r = corr.loc[v1, v2]
            if abs(r) >= 0.6:
                relaciones.append({
                    "var1": v1,
                    "var2": v2,
                    "r": r,
                    "tipo": "positiva" if r > 0 else "negativa",
                    "fuerza": "fuerte" if abs(r) > 0.8 else "moderada"
                })
    
    # ---- 2. INTERPRETACIÓN DE LA PROVINCIA ----
    
    # Mapeo de nombres amigables
    nombres = {
        "PIB_pc": "PIB per cápita",
        "Tasa_Desocu": "tasa de desempleo",
        "Inf_Prov": "informalidad laboral",
        "Edu_Nivel": "nivel de escolaridad",
        "Dens_Pob": "densidad de población",
        "PLS1": "participación del sector primario",
        "PIB_Part": "participación en el PIB nacional"
    }
    
    # Valor de la provincia en el indicador seleccionado
    valor_indicador = row[indicador_seleccionado]
    
    # Posición relativa (percentil) de la provincia
    percentil = (df[indicador_seleccionado] < valor_indicador).mean() * 100
    
    # Texto base según posición
    if percentil > 75:
        posicion_texto = "se encuentra entre las provincias con mayor valor"
    elif percentil > 50:
        posicion_texto = "se ubica por encima del valor medio"
    elif percentil > 25:
        posicion_texto = "se ubica por debajo del valor medio"
    else:
        posicion_texto = "se encuentra entre las provincias con menor valor"
    
    # ---- 3. CONSTRUCCIÓN DEL TEXTO ----
    
    texto = f"**Provincia: {provincia_seleccionada}**\n\n"
    
    # Primera oración: posición de la provincia
    texto += f"La provincia de {provincia_seleccionada} {posicion_texto} en el indicador **{nombres.get(indicador_seleccionado, indicador_seleccionado)}** "
    texto += f"({valor_indicador:.2f}).\n\n"
    
    # Segunda parte: relaciones del sistema
    if relaciones:
        texto += "El análisis de correlaciones muestra que, dentro del sistema territorial panameño:\n\n"
        
        # Relaciones más relevantes
        for rel in relaciones[:4]:  # máximo 4 relaciones
            var1 = nombres.get(rel["var1"], rel["var1"])
            var2 = nombres.get(rel["var2"], rel["var2"])
            
            if rel["tipo"] == "positiva":
                direccion = "aumentan conjuntamente"
            else:
                direccion = "varían en dirección opuesta"
            
            texto += f"- Existe una correlación **{rel['tipo']} {rel['fuerza']}** entre {var1} y {var2} "
            texto += f"(r = {rel['r']:.2f}), lo que indica que ambas variables {direccion} dentro del conjunto de datos.\n"
        
        texto += "\n"
    
    # Tercera parte: contexto de la provincia
    texto += "Estas asociaciones describen relaciones estadísticas observadas en el sistema territorial "
    texto += "y no implican necesariamente causalidad. La posición de cada provincia en el mapa refleja "
    texto += "su perfil relativo dentro de la estructura económica y social de Panamá."
    
    return texto

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("### ⚙️ Configuración")
    
    # Selección de provincia
    provincia_seleccionada = st.selectbox(
        "Provincia",
        df["Provincia"].tolist()
    )
    
    # Selección de indicador
    indicador_seleccionado = st.selectbox(
        "Indicador",
        [
            "PIB_pc",
            "Tasa_Desocu",
            "Inf_Prov",
            "Edu_Nivel",
            "Dens_Pob",
            "PLS1",
            "PIB_Part"
        ],
        format_func=lambda x: {
            "PIB_pc": "PIB per cápita",
            "Tasa_Desocu": "Tasa de desempleo",
            "Inf_Prov": "Informalidad laboral",
            "Edu_Nivel": "Nivel de escolaridad",
            "Dens_Pob": "Densidad de población",
            "PLS1": "Sector primario",
            "PIB_Part": "Participación PIB"
        }[x]
    )
    
    # Botón Analizar
    analizar = st.button("🔍 Analizar", use_container_width=True)

# =====================================================
# LAYOUT PRINCIPAL
# =====================================================

# Si no se ha presionado Analizar, mostramos un mensaje
if not analizar:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info("👈 Selecciona una provincia, un indicador y presiona **Analizar** para visualizar el mapa y la interpretación territorial.")
    
    with col2:
        st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Flag_of_Panama.svg/1280px-Flag_of_Panama.svg.png", width=150)

else:
    # =====================================================
    # MAPA
    # =====================================================
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader(f"🗺️ {indicador_seleccionado}")
        
        # Mapa coroplético
        fig = px.choropleth_mapbox(
            df,
            geojson=geojson,
            locations="Provincia",
            featureidkey="properties.name",
            color=indicador_seleccionado,
            color_continuous_scale="Viridis",
            mapbox_style="carto-positron",
            zoom=5.8,
            center={"lat": 8.5, "lon": -80.0},
            opacity=0.8,
            hover_name="Provincia",
            hover_data={
                "PIB_pc": ":.0f",
                "Tasa_Desocu": ":.1f",
                "Inf_Prov": ":.1f",
                "Edu_Nivel": ":.2f",
                "Dens_Pob": ":.1f",
                "PLS1": ":.1f",
                "PIB_Part": ":.1f"
            }
        )
        
        fig.update_layout(
            margin={"r": 0, "t": 0, "l": 0, "b": 0},
            height=600
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # =====================================================
    # INTERPRETACIÓN TERRITORIAL
    # =====================================================
    
    with col2:
        st.subheader("📝 Interpretación Territorial")
        
        # Generar texto interpretativo
        texto = generar_interpretacion(df, provincia_seleccionada, indicador_seleccionado)
        
        st.markdown(texto)
        
        # Mostrar el valor del indicador de forma discreta
        valor = df[df["Provincia"] == provincia_seleccionada][indicador_seleccionado].iloc[0]
        st.caption(f"📊 {indicador_seleccionado}: {valor:.2f}")

# =====================================================
# FOOTER
# =====================================================

st.divider()
st.caption("🇵🇦 Panama Spatial Insights · Análisis territorial basado en correlaciones estadísticas")