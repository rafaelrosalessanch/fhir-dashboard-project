import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Configuración de página
st.set_page_config(page_title="FHIR Dashboard", layout="wide", page_icon="🏥")

# Título y Descripción
st.title("🏥 FHIR Dashboard")
st.markdown("Panel de control para la visualización de datos clínicos procesados (Patient, Observation, Encounter).")

# Carga de datos
def load_data():
    patients_path = os.path.join("data_processed", "patients.csv")
    observations_path = os.path.join("data_processed", "observations.csv")
    encounters_path = os.path.join("data_processed", "encounters.csv")
    
    # Manejar existencia de archivos
    df_patients = pd.read_csv(patients_path) if os.path.exists(patients_path) else pd.DataFrame()
    df_observations = pd.read_csv(observations_path) if os.path.exists(observations_path) else pd.DataFrame()
    df_encounters = pd.read_csv(encounters_path) if os.path.exists(encounters_path) else pd.DataFrame()
        
    return df_patients, df_observations, df_encounters

df_patients, df_observations, df_encounters = load_data()

tab1, tab2 = st.tabs(["📊 Dashboard General", "👥 Lista de Pacientes"])

with tab1:
    # -----------------
    # KPIs Principales
    # -----------------
    st.subheader("Métricas Generales")
    col1, col2, col3, col4 = st.columns(4)

    total_patients = len(df_patients) if not df_patients.empty else 0
    total_observations = len(df_observations) if not df_observations.empty else 0
    total_encounters = len(df_encounters) if not df_encounters.empty else 0
    avg_obs_per_patient = total_observations / total_patients if total_patients > 0 else 0

    col1.metric("👩‍⚕️ Total Pacientes", total_patients)
    col2.metric("📋 Total Observaciones", total_observations)
    col3.metric("🏥 Total Encuentros", total_encounters)
    col4.metric("📊 Promedio Obs/Paciente", round(avg_obs_per_patient, 2))

    st.divider()

    # -----------------
    # Gráficos Superiores
    # -----------------
    col5, col6 = st.columns(2)

    with col5:
        st.subheader("Pacientes por Género")
        if not df_patients.empty and 'gender' in df_patients.columns:
            # Limpiar datos e ignorar na
            gender_data = df_patients.dropna(subset=['gender'])
            if not gender_data.empty:
                fig_gender = px.pie(gender_data, names='gender', hole=0.4, 
                                    color_discrete_sequence=px.colors.qualitative.Pastel)
                st.plotly_chart(fig_gender, use_container_width=True)
            else:
                st.info("Los géneros no están definidos en los pacientes encontrados.")
        else:
            st.info("No hay datos de pacientes disponibles.")

    with col6:
        st.subheader("Encuentros por Clase")
        if not df_encounters.empty and 'encounter_class' in df_encounters.columns:
            enc_counts = df_encounters['encounter_class'].value_counts().reset_index()
            enc_counts.columns = ['encounter_class', 'count']
            fig_enc = px.bar(enc_counts, x='encounter_class', y='count', 
                             color='encounter_class', 
                             color_discrete_sequence=px.colors.qualitative.Set2)
            fig_enc.update_layout(xaxis_title="Clase de Encuentro", yaxis_title="Cantidad")
            st.plotly_chart(fig_enc, use_container_width=True)
        else:
            st.info("No hay datos de encuentros disponibles.")

    st.divider()

    # -----------------
    # Gráficos Inferiores
    # -----------------
    col7, col8 = st.columns(2)

    with col7:
        st.subheader("Observaciones por Tipo (Top 10)")
        if not df_observations.empty and 'observation_type' in df_observations.columns:
            obs_counts = df_observations['observation_type'].value_counts().reset_index().head(10)
            obs_counts.columns = ['observation_type', 'count']
            fig_obs = px.bar(obs_counts, y='observation_type', x='count', orientation='h',
                             color='count', color_continuous_scale='Blues')
            fig_obs.update_layout(yaxis={'categoryorder':'total ascending'}, 
                                  yaxis_title="Tipo de Observación", xaxis_title="Cantidad")
            st.plotly_chart(fig_obs, use_container_width=True)
        else:
            st.info("No hay datos de tipo de observaciones disponibles.")

    with col8:
        st.subheader("Timeline de Encuentros")
        if not df_encounters.empty and 'start' in df_encounters.columns:
            df_time = df_encounters.copy()
            df_time['start_date'] = pd.to_datetime(df_time['start'], errors='coerce').dt.date
            df_time = df_time.dropna(subset=['start_date'])
            
            if not df_time.empty:
                timeline_counts = df_time.groupby('start_date').size().reset_index(name='count')
                timeline_counts = timeline_counts.sort_values('start_date')
                fig_time = px.line(timeline_counts, x='start_date', y='count', markers=True)
                fig_time.update_traces(line_color='#FF7F50')
                fig_time.update_layout(xaxis_title="Fecha de Inicio", yaxis_title="Cantidad de Encuentros")
                st.plotly_chart(fig_time, use_container_width=True)
            else:
                st.info("No hay datos válidos (con fecha de inicio) para dibujar la línea de tiempo.")
        else:
            st.info("No hay datos de tiempo disponibles.")


with tab2:
    st.subheader("Información Detallada de Pacientes")
    st.markdown("Listado de los pacientes incluyendo la cantidad de encuentros asociados a cada uno.")
    
    if not df_patients.empty:
        # Calcular el número de encuentros por paciente
        if not df_encounters.empty and 'patient_reference' in df_encounters.columns:
            # Los references vienen típicamente como "Patient/123", limpiar o mantener según match
            enc_counts = df_encounters.groupby("patient_reference").size().reset_index(name="total_encounters")
            # Extraer id asumiendo "Patient/..."
            enc_counts["patient_id_clean"] = enc_counts["patient_reference"].str.replace("Patient/", "", regex=False)
            
            df_patients["patient_id_str"] = df_patients["patient_id"].astype(str)
            df_patients_view = pd.merge(df_patients, enc_counts, left_on="patient_id_str", right_on="patient_id_clean", how="left")
            df_patients_view["total_encounters"] = df_patients_view["total_encounters"].fillna(0).astype(int)
        else:
            df_patients_view = df_patients.copy()
            df_patients_view["total_encounters"] = 0
            
        # Seleccionar y renombrar las columnas a presentar
        cols_to_show = ["first_name", "last_name", "gender", "birth_date", "total_encounters"]
        available_cols = [c for c in cols_to_show if c in df_patients_view.columns]
        
        rename_dict = {
            "first_name": "Nombre",
            "last_name": "Apellido",
            "gender": "Género",
            "birth_date": "Fecha de Nacimiento",
            "total_encounters": "Total Encuentros"
        }
        
        display_df = df_patients_view[available_cols].rename(columns=rename_dict)
        
        # Mostrar el DataFrame de forma interactiva (se puede sortear en el UI nativo de Streamlit)
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("No hay datos de pacientes para mostrar.")
