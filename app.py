
import streamlit as st


# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="Plataforma HCE - MVP",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# IMPORTACIÓN DE ESTILOS Y ESTRUCTURA
# ==========================================

from src.ui.estilos import aplicar_estilos_generales
from src.ui.layout import render_layout
from src.ui.login import render_login

# ==========================================
# IMPORTACIÓN DE MÓDULOS
# ==========================================

from src.lora.interfaz_lora import render_lora
from src.chatbot.chatbot import (
    render_chatbot,
    ejecutar_chatbot
)
from src.persistencia.conexion import inicializar_bd
from src.procesamiento.procesamiento import render_procesamiento
from src.visualizacion.dashboard import render_dashboard

# ==========================================
# NAVEGACIÓN DESDE LAS TARJETAS
# ==========================================

def seleccionar_modulo(destino):
    """
    Actualiza la navegación antes de que Streamlit
    vuelva a construir el widget del menú lateral.
    """
    st.session_state["hce_navegacion"] = destino


# ==========================================
# PANTALLA DE INICIO
# ==========================================

def render_inicio():

    st.subheader("Plataforma de Historia Clínica Electrónica")

    st.caption(
        """
        Bienvenido al entorno de gestión y seguimiento de información
        clínica del proyecto HCE.

        Desde esta plataforma puedes explorar los módulos de captura,
        comunicación IoT, procesamiento de datos y visualización clínica.
        """
    )

    st.divider()

    st.subheader("Componentes de la plataforma")
    st.caption("Selecciona una tarjeta para ingresar al módulo correspondiente.")

    modulos = [
        {
            "nombre": "Chatbot",
            "descripcion": "Registro de información clínica.",
            "destino": "Chatbot",
            "clave": "chatbot"
        },
        {
            "nombre": "Comunicación IoT",
            "descripcion": "Simulación de transmisión mediante LoRa.",
            "destino": "Comunicación IoT",
            "clave": "iot"
        },
        {
            "nombre": "Procesamiento y alertas",
            "descripcion": "Análisis de datos y generación de alertas.",
            "destino": "Procesamiento y alertas",
            "clave": "procesamiento"
        },
        {
            "nombre": "Visualización clínica",
            "descripcion": "Indicadores y seguimiento de registros.",
            "destino": "Visualización clínica",
            "clave": "visualizacion"
        }
    ]

    columnas = st.columns(4)

    for columna, modulo in zip(columnas, modulos):

        with columna:

            with st.container(key=f"inicio_tarjeta_{modulo['clave']}"):

                etiqueta = (
                    f"**{modulo['nombre']}**\n\n"
                    f"{modulo['descripcion']}\n\n"
                )

                st.button(
                    etiqueta,
                    key=f"btn_inicio_{modulo['clave']}",
                    on_click=seleccionar_modulo,
                    args=(modulo["destino"],),
                    use_container_width=True
                )

    st.divider()

    st.caption(
        "Este sistema corresponde a un prototipo académico MVP. "
        "Los registros y resultados son simulados y no deben utilizarse "
        "para tomar decisiones clínicas reales."
        "Versión 2.1.0 - 2026 | Desarrollado por **JASONHERO**"
    )


# ==========================================
# FUNCIÓN PRINCIPAL
# ==========================================

def main():
    inicializar_bd()

    aplicar_estilos_generales()

    if not st.session_state.get("autenticado", False):
        render_login()
        return

    opcion = render_layout()

    # Firma en la parte inferior de la barra lateral
    st.sidebar.markdown("---")
    st.sidebar.caption("Desarrollado por **JASONHERO** • v2.1.0")

    if opcion == "Inicio":

        render_inicio()

    elif opcion == "Chatbot":

        tipo_captura = st.radio(
            "Selecciona el tipo de captura",
            [
                "Formulario",
                "Chatbot"
            ],
            horizontal=True,
            key="tipo_captura_hce"
        )

        if tipo_captura == "Formulario":
            render_chatbot()

        elif tipo_captura == "Chatbot":
            ejecutar_chatbot()              

    elif opcion == "Comunicación IoT":

        render_lora()

    elif opcion == "Procesamiento y alertas":

        render_procesamiento()

    elif opcion == "Visualización clínica":

        render_dashboard()


# ==========================================
# EJECUCIÓN
# ==========================================

if __name__ == "__main__":
    main()
