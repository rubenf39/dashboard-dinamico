import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de la página
st.set_page_config(page_title="Dynamic Data Dashboard", layout="wide")

# --- Botón de Salida en la Sidebar ---
st.sidebar.title("Menú Principal")
if st.sidebar.button("❌ Cerrar Aplicación"):
    st.sidebar.warning("La aplicación se ha detenido. Puedes cerrar esta pestaña del navegador.")
    # Esto detiene la ejecución del script de Python
    st.stop()

st.title("📊 Dynamic Data Dashboard")
st.subheader("Sube tu archivo CSV o Excel para analizar tus datos al instante")

# --- Lógica de Carga de Archivos ---
uploaded_file = st.sidebar.file_uploader("Carga tu archivo aquí", type=['csv', 'xlsx'])

if uploaded_file is not None:
    try:
        # Leer el archivo según la extensión
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        # Limpieza básica de columnas
        df.columns = [c.strip().replace(' ', '_').lower() for c in df.columns]
        
        # Intentar convertir fechas automáticamente
        for col in df.columns:
            if 'date' in col.lower() or 'fecha' in col.lower():
                df[col] = pd.to_datetime(df[col], errors='ignore')

        # --- Sidebar de Filtros ---
        st.sidebar.header("Configuración del Dashboard")
        
        # Identificar tipos de columnas
        cols_num = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
        cols_cat = df.select_dtypes(include=['object', 'category']).columns.tolist()
        cols_date = df.select_dtypes(include=['datetime64']).columns.tolist()

        if len(df.columns) > 0:
            # Selecciones para gráficos
            selected_cat = st.sidebar.selectbox("Columna de Categoría (Eje X)", cols_cat if cols_cat else df.columns)
            selected_val = st.sidebar.selectbox("Métrica de Valor (Eje Y)", cols_num if cols_num else df.columns)
            
            # Filtro global dinámico
            if cols_cat:
                unique_cats = df[selected_cat].unique()
                filtro_val = st.sidebar.multiselect(f"Filtrar por {selected_cat}", options=unique_cats, default=unique_cats[:1] if len(unique_cats) > 0 else None)
                if filtro_val:
                    df = df[df[selected_cat].isin(filtro_val)]

            # --- Layout Principal: KPIs ---
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            if cols_num:
                col1.metric("Total Sum", f"{df[selected_val].sum():,.2f}")
                col2.metric("Promedio", f"{df[selected_val].mean():,.2f}")
                col3.metric("Registros", len(df))
            else:
                st.warning("No se detectaron columnas numéricas para calcular KPIs.")

            # --- Pestañas de Análisis ---
            tab1, tab2, tab3 = st.tabs(["📈 Gráficos Interactivos", "📑 Vista de Datos", "📊 Estadísticas"])

            with tab1:
                c1, c2 = st.columns(2)
                
                with c1:
                    st.write(f"#### Distribución de {selected_val} por {selected_cat}")
                    fig_bar = px.bar(df, x=selected_cat, y=selected_val, color=selected_cat, template="plotly_white")
                    st.plotly_chart(fig_bar, use_container_width=True)

                with c2:
                    st.write(f"#### Composición (Pie Chart)")
                    fig_pie = px.pie(df, names=selected_cat, values=selected_val, hole=0.4)
                    st.plotly_chart(fig_pie, use_container_width=True)

                if cols_date:
                    st.write("#### Evolución Temporal")
                    fig_line = px.line(df, x=cols_date[0], y=selected_val, markers=True)
                    st.plotly_chart(fig_line, use_container_width=True)

            with tab2:
                st.write("### Datos Crudos")
                st.dataframe(df, use_container_width=True)

            with tab3:
                st.write("### Resumen Estadístico")
                st.write(df.describe())
        else:
            st.error("El archivo parece estar vacío.")

    except Exception as e:
        st.error(f"Error al procesar el archivo: {e}")
else:
    st.info("A la espera de un archivo... Por favor, sube un CSV o Excel en la barra lateral.")