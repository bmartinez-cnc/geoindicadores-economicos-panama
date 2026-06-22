import streamlit as st
import pandas as pd
import plotly.express as px
import json

# =====================================================
# CONFIGURACIÓN
# =====================================================

st.set_page_config(
    page_title="Panama Indicadores ",
    layout="wide"
)

st.title("📊 Panama Spatial Insights")
st.markdown("Observatorio Territorial Provincial")

# =====================================================
# CARGAR DATOS
# =====================================================

with open("panama_provincias.geojson", encoding="utf-8") as f:
    geojson = json.load(f)

df = pd.read_excel("data/indicadores_panama.xlsx")

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.header("⚙️ Configuración")

indicador = st.sidebar.selectbox(
    "Seleccionar indicador",
    [
        "Desempleo (%)",
        "Empleo",
        "Informalidad (%)",
        "Años de escolaridad esperados"
    ]
)

# =====================================================
# KPIs
# =====================================================

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Desempleo Promedio",
    f"{df['Desempleo (%)'].mean():.1f}%"
)

k2.metric(
    "Empleo Total",
    f"{df['Empleo'].sum():,.0f}"
)

k3.metric(
    "Informalidad Promedio",
    f"{df['Informalidad (%)'].mean():.1f}%"
)

k4.metric(
    "Escolaridad Promedio",
    f"{df['Años de escolaridad esperados'].mean():.1f}"
)

st.divider()

# =====================================================
# LAYOUT PRINCIPAL
# =====================================================

col1, col2 = st.columns([3, 1])

# =====================================================
# MAPA
# =====================================================

with col1:

    st.subheader(f"🗺️ Mapa Provincial - {indicador}")

    fig = px.choropleth_mapbox(
        df,
        geojson=geojson,
        locations="Provincia",
        featureidkey="properties.name",
        color=indicador,
        color_continuous_scale="Viridis",
        mapbox_style="carto-positron",
        zoom=5.8,
        center={"lat": 8.5, "lon": -80.0},
        opacity=0.8,
        hover_name="Provincia",
        hover_data={
            "Desempleo (%)": True,
            "Empleo": True,
            "Informalidad (%)": True,
            "Años de escolaridad esperados": True
        }
    )

    fig.update_layout(
        margin={"r":0,"t":0,"l":0,"b":0},
        height=700
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================================
# RANKING
# =====================================================

with col2:

    st.subheader("🏆 Ranking")

    ranking = (
        df[
            ["Provincia", indicador]
        ]
        .sort_values(
            indicador,
            ascending=False
        )
    )

    st.dataframe(
        ranking,
        use_container_width=True,
        hide_index=True
    )

# =====================================================
# TOP Y BOTTOM
# =====================================================

c1, c2 = st.columns(2)

with c1:

    st.subheader("📈 Provincias con valores más altos")

    top3 = (
        df[
            ["Provincia", indicador]
        ]
        .sort_values(
            indicador,
            ascending=False
        )
        .head(3)
    )

    st.dataframe(
        top3,
        use_container_width=True,
        hide_index=True
    )

with c2:

    st.subheader("📉 Provincias con valores más bajos")

    bottom3 = (
        df[
            ["Provincia", indicador]
        ]
        .sort_values(
            indicador,
            ascending=True
        )
        .head(3)
    )

    st.dataframe(
        bottom3,
        use_container_width=True,
        hide_index=True
    )

# =====================================================
# GRÁFICO DE BARRAS
# =====================================================

st.subheader(f"📊 Comparación Provincial - {indicador}")

fig_bar = px.bar(
    df.sort_values(
        indicador,
        ascending=False
    ),
    x="Provincia",
    y=indicador,
    text=indicador
)

fig_bar.update_layout(
    height=500
)

st.plotly_chart(
    fig_bar,
    use_container_width=True
)

