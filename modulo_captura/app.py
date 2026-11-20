
import streamlit as st

# ==========================================
# PLATAFORMA DE HISTORIA CLÍNICA ELECTRÓNICA
# MVP - Versión inicial
# ==========================================

# Configuración general de la aplicación
st.set_page_config(
    page_title="Plataforma HCE - MVP",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():

    # Encabezado principal
    st.title("🏥 Plataforma HCE - MVP")

    st.subheader(
        "Historia Clínica Electrónica Interoperable "
        "con Chatbot Predictivo"
    )

    st.divider()

    # Presentación
    st.markdown("""
    Bienvenido a la plataforma de Historia Clínica Electrónica.

    Este proyecto busca desarrollar un prototipo funcional que
    permita centralizar información clínica, integrar datos
    provenientes de dispositivos simulados y generar alertas
    mediante herramientas de procesamiento inteligente.
    """)

    # Navegación inicial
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

    # Contenido según la opción seleccionada
    if opcion == "Inicio":
        st.info("Seleccione un módulo en el menú lateral para comenzar.")

    elif opcion == "Captura de información":
        st.warning("Módulo de chatbot: pendiente de integración.")

    elif opcion == "Comunicación IoT":
        st.warning("Módulo de comunicación LoRa: pendiente de integración.")

    elif opcion == "Procesamiento y alertas":
        st.warning("Módulo de procesamiento: pendiente de integración.")

    elif opcion == "Visualización clínica":
        st.warning("Módulo de visualización: pendiente de integración.")

    st.divider()

    # Pie de página
    st.caption(
        "Proyecto académico | Plataforma HCE Interoperable | "
        "MVP - Versión 0.1"
    )


if __name__ == "__main__":
    main()
