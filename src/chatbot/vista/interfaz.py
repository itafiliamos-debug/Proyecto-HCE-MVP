"""
================================================================================
vista/interfaz.py
Capa Vista: dibuja la interfaz con Streamlit. No contiene reglas clínicas ni
persistencia; delega en el Controlador y en el Modelo.
================================================================================
"""

import streamlit as st

from ..controlador import conversacion
from ..modelo.datos import cargar_registros


def render_chatbot_com():
    """Punto de entrada de la aplicación: titula la página, dibuja el historial
    del chat y maneja la caja de entrada."""
    st.subheader("🩺 Registro clínico básico")
    st.caption(
        "Asistente de captura para la Historia Clínica Electrónica. "
        "Este formulario no reemplaza la valoración médica profesional."
    )

    conversacion.inicializar_estado()

    # Botón para iniciar un registro nuevo.
    col_izq, col_der = st.columns([4, 1])
    with col_der:
        if st.button("🔄 Nuevo registro"):
            conversacion.reiniciar_registro()
            st.rerun()

    # Renderizar el historial de mensajes (roles estándar de Streamlit:
    # "user" para el paciente y "assistant" para el bot).
    for mensaje in st.session_state.mensajes:
        rol_visible = "user" if mensaje["rol"] == "usuario" else "assistant"
        with st.chat_message(rol_visible):
            st.markdown(mensaje["texto"])

    # Caja de entrada mientras el registro no esté finalizado.
    if st.session_state.paso != "finalizado":
        entrada = st.chat_input("Escribe tu respuesta aquí...")
        if entrada:
            conversacion.procesar_entrada(entrada)
            st.rerun()
    else:
        st.info("✅ Registro finalizado. Pulsa 'Nuevo registro' para capturar otro paciente.")
        with st.expander("🗄️ Ver mediciones registradas en la base de datos HCE"):
            st.dataframe(cargar_registros(), use_container_width=True, hide_index=True)
