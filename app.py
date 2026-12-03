import streamlit as st

from src.visualizacion.dashboard import render_dashboard


# ==========================================
# CONFIGURACION DE LA PLATAFORMA
# ==========================================

st.set_page_config(
    page_title="Plataforma HCE - MVP",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# PANTALLA PRINCIPAL
# ==========================================

def main():

    st.title("🏥 Plataforma HCE - MVP")

    st.subheader(
        "Historia Clínica Electrónica Interoperable "
        "con Chatbot Predictivo"
    )

    st.write(
        "Plataforma académica para apoyar el seguimiento "
        "de pacientes de comunidades rurales mediante "
        "información simulada."
    )

    st.divider()

    st.sidebar.title("Menú principal")

    opcion = st.sidebar.selectbox(
        "Seleccione un módulo:",
        [
            "Inicio",
            "Captura de información",
            "Comunicación IoT",
            "Procesamiento y alertas",
            "Visualización clínica"
        ]
    )

    if opcion == "Inicio":

        st.header("Bienvenido a la plataforma")

        st.info(
            "Seleccione un módulo en el menú de la izquierda."
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📝 Captura de información")
            st.write("Registro de información de pacientes.")

            st.subheader("📡 Comunicación IoT")
            st.write("Conexión con dispositivos simulados.")

        with col2:
            st.subheader("🧠 Procesamiento y alertas")
            st.write("Organización de los datos y alertas.")

            st.subheader("🩺 Visualización clínica")
            st.write("Consulta del Dashboard Médico.")

    elif opcion == "Captura de información":

        st.header("📝 Captura de información")
        st.info("Este módulo está pendiente de integración.")

    elif opcion == "Comunicación IoT":

        st.header("📡 Comunicación IoT")
        st.info("El módulo de comunicación LoRa está pendiente.")

    elif opcion == "Procesamiento y alertas":

        st.header("🧠 Procesamiento y alertas")
        st.info("Este módulo está pendiente de integración.")

    elif opcion == "Visualización clínica":

        render_dashboard()

    st.divider()

    st.caption(
        "Proyecto académico | Plataforma HCE Interoperable | MVP - Versión 0.1"
    )


# ==========================================
# EJECUTAR LA PLATAFORMA
# ==========================================

if __name__ == "__main__":
    main()