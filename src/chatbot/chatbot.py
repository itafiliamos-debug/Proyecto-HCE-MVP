"""Captura estructurada de datos clínicos conectada a SQLite para el MVP HCE."""

import streamlit as st

from src.chatbot.modelo import datos
from src.chatbot.vista.interfaz import render_chatbot_com
from src.persistencia.pacientes import listar_pacientes
from src.procesamiento.reglas_clinicas import CATALOGO_SINTOMAS


def guardar_registro(registro: dict) -> dict:
    """Persiste un registro proveniente del formulario en la base HCE."""
    return datos.guardar_registro(registro)


def _reiniciar_formulario(primera_opcion_paciente: str) -> None:
    """Callback ejecutado antes de renderizar widgets para limpiar el formulario."""
    st.session_state["form_sistolica"] = 120
    st.session_state["form_diastolica"] = 80
    st.session_state["form_sintomas_agregados"] = []
    st.session_state["form_sintoma_actual"] = CATALOGO_SINTOMAS[0]
    st.session_state["form_paciente_seleccionado"] = primera_opcion_paciente
    st.session_state.pop("ultimo_registro_formulario", None)


def render_chatbot():
    st.subheader("Captura de información")

    pacientes = listar_pacientes()
    if not pacientes:
        st.warning(
            "No hay pacientes registrados en la base de datos. "
            "Ejecuta la carga inicial o registra uno desde el Chatbot."
        )
        return

    if "form_sintomas_agregados" not in st.session_state:
        st.session_state["form_sintomas_agregados"] = []

    mapa_pacientes = {
        f"{p['nombre']} ({p['id_paciente']})": p for p in pacientes
    }
    opciones = list(mapa_pacientes.keys())

    # Fila 1: Selección de paciente, ID automático y botón Nuevo registro
    col_sel, col_id, col_btn = st.columns([2, 1.2, 0.9], vertical_alignment="bottom")
    with col_sel:
        seleccion = st.selectbox(
            "Nombre del paciente",
            options=opciones,
            key="form_paciente_seleccionado",
        )
    paciente_actual = mapa_pacientes[seleccion]

    with col_id:
        st.text_input(
            "ID Paciente (asignado automáticamente)",
            value=paciente_actual["id_paciente"],
            disabled=True,
        )

    with col_btn:
        st.button(
            "🔄 Nuevo registro",
            use_container_width=True,
            on_click=_reiniciar_formulario,
            args=(opciones[0],),
        )

    # Fila 2: Selección incremental de síntomas mediante lista desplegable
    with st.container(border=True):
        st.markdown("**Síntomas o motivo de consulta**")
        col_sint, col_add = st.columns([3, 1], vertical_alignment="bottom")

        with col_sint:
            sintoma_elegido = st.selectbox(
                "Selecciona un síntoma de la lista",
                options=CATALOGO_SINTOMAS,
                key="form_sintoma_actual",
            )

        with col_add:
            if st.button("➕ Agregar síntoma", use_container_width=True):
                agregados = st.session_state["form_sintomas_agregados"]
                sin_sintomas = CATALOGO_SINTOMAS[0]

                if sintoma_elegido == sin_sintomas:
                    st.session_state["form_sintomas_agregados"] = [sin_sintomas]
                else:
                    if sin_sintomas in agregados:
                        agregados.remove(sin_sintomas)
                    if sintoma_elegido not in agregados:
                        agregados.append(sintoma_elegido)
                st.rerun()

        agregados = st.session_state["form_sintomas_agregados"]
        if agregados:
            st.caption("Síntomas seleccionados para este registro:")
            for idx, item in enumerate(agregados):
                c_txt, c_del = st.columns([5, 0.7], vertical_alignment="center")
                c_txt.markdown(f"• **{item}**")
                if c_del.button("✕", key=f"quitar_sintoma_{idx}", help="Quitar síntoma"):
                    st.session_state["form_sintomas_agregados"].pop(idx)
                    st.rerun()
        else:
            st.caption(
                "Elige un síntoma en el desplegable y pulsa **➕ Agregar síntoma** "
                "(puedes agregar varios antes de guardar)."
            )

    # Fila 3: Signos vitales y guardado
    with st.form("captura_hce"):
        c1, c2 = st.columns(2)
        sistolica = c1.number_input(
            "Sistólica (mmHg)", 40, 260, 120, key="form_sistolica"
        )
        diastolica = c2.number_input(
            "Diastólica (mmHg)", 20, 160, 80, key="form_diastolica"
        )

        enviar = st.form_submit_button("Guardar registro", type="primary")

    if enviar:
        if int(diastolica) >= int(sistolica):
            st.error("La presión diastólica debe ser menor que la sistólica.")
            return

        lista_sintomas = list(st.session_state.get("form_sintomas_agregados", []))
        if not lista_sintomas:
            lista_sintomas = [st.session_state.get("form_sintoma_actual", CATALOGO_SINTOMAS[0])]

        sintomas_texto = "; ".join(lista_sintomas)

        payload = {
            "id_paciente": paciente_actual["id_paciente"],
            "nombre": paciente_actual["nombre"],
            "presion_sistolica": int(sistolica),
            "presion_diastolica": int(diastolica),
            "sintomas": sintomas_texto,
            "observacion": "",
            "origen": "Formulario clínico",
        }

        registro_guardado = guardar_registro(payload)
        st.session_state["ultimo_registro_formulario"] = registro_guardado

    ultimo = st.session_state.get("ultimo_registro_formulario")
    if ultimo:
        color = ultimo.get("semaforo_color", "VERDE")
        emoji = ultimo.get("semaforo_emoji", "🟢")
        titulo = (
            f"{emoji} Registro guardado para **{ultimo['nombre']}** ({ultimo['id_paciente']}) — "
            f"Estado: **{ultimo['estado_revision']}**"
        )

        if color == "ROJO":
            st.error(
                f"{titulo}\n\n"
                f"**Síntomas:** {ultimo['sintomas']}\n\n"
                f"**Pauta al paciente:** {ultimo['pauta_paciente']}\n\n"
                f"**Protocolo automático:** {ultimo['accion_automatica']}"
            )
        elif color == "AMARILLO":
            st.warning(
                f"{titulo}\n\n"
                f"**Síntomas:** {ultimo['sintomas']}\n\n"
                f"**Pauta al paciente:** {ultimo['pauta_paciente']}\n\n"
                f"**Protocolo automático:** {ultimo['accion_automatica']}"
            )
        else:
            st.success(
                f"{titulo}\n\n"
                f"**Síntomas:** {ultimo['sintomas']}\n\n"
                f"**Observación:** {ultimo['observacion']}\n\n"
                f"**Pauta al paciente:** {ultimo['pauta_paciente']}"
            )

        with st.expander("📋 Ver detalle técnico del registro guardado"):
            st.json(ultimo)


def ejecutar_chatbot():
    """Ejecuta la interfaz conversacional del chatbot."""
    render_chatbot_com()


__all__ = ["render_chatbot", "ejecutar_chatbot", "guardar_registro"]