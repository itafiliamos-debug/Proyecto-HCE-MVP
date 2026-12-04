"""
================================================================================
controlador/conversacion.py
Capa Controlador: máquina de estados del chat (nombre -> [confirmar_paciente]
-> síntomas -> presión -> finalizado). Coordina Modelo (SQLite y semáforo) con Vista.
================================================================================
"""

import streamlit as st

from src.persistencia.pacientes import (
    buscar_pacientes_por_nombre,
    registrar_paciente,
)
from src.procesamiento.reglas_clinicas import evaluar_signos_vitales
from ..modelo import datos, reglas


# ============================ Estado de la conversación ============================

def registrar_mensaje(rol: str, texto: str):
    """Agrega un mensaje al historial visible del chat.
    Rol: 'usuario' o 'bot'."""
    st.session_state.mensajes.append({"rol": rol, "texto": texto})


def inicializar_estado():
    """Crea las variables de sesión en la primera carga y muestra el saludo."""
    if "paso" not in st.session_state:
        st.session_state.paso = "nombre"
        st.session_state.datos = {}
        st.session_state.mensajes = []
        saludo = (
            "¡Hola! 👋 Soy el asistente de registro clínico del sistema de "
            "Historia Clínica Electrónica.\n\n"
            "Te haré 3 preguntas básicas para registrar tu visita: tu nombre, "
            "tus síntomas y tu presión arterial.\n\n"
            "Para comenzar, ¿cuál es tu nombre completo?"
        )
        registrar_mensaje("bot", saludo)


def reiniciar_registro():
    """Limpia la sesión para capturar un paciente nuevo."""
    st.session_state.paso = "nombre"
    st.session_state.datos = {}
    st.session_state.mensajes = []
    saludo = (
        "Registro anterior finalizado. 👋 Nuevo registro iniciado.\n\n"
        "¿Cuál es el nombre completo del paciente?"
    )
    registrar_mensaje("bot", saludo)


# ============================ Mensajes derivados del registro ============================

def construir_resumen(registro: dict) -> str:
    """Arma el mensaje final con el resumen del registro guardado."""
    emoji = registro.get("semaforo_emoji", "🟢")
    color = registro.get("semaforo_color", "VERDE")
    resumen = (
        "📋 **Resumen del registro clínico**\n"
        f"• **ID Registro:** {registro['id_registro']}\n"
        f"• **ID Paciente:** {registro['id_paciente']}\n"
        f"• **Nombre:** {registro['nombre']}\n"
        f"• **Síntomas:** {registro['sintomas']}\n"
        f"• **Presión arterial:** {registro['presion_sistolica']}/"
        f"{registro['presion_diastolica']} mmHg\n"
        f"• **Clasificación:** {emoji} {color} ({registro['estado_revision']})\n"
        f"• **Fecha y hora:** {registro['fecha_hora']}\n"
        f"• **Observación y gestión:** {registro['observacion']}"
    )
    return resumen


# ============================ Lógica principal (máquina de estados) ============================

def procesar_entrada(texto_usuario: str):
    """Según el paso actual, valida la respuesta del paciente y avanza la
    conversación conectada a la base de datos SQLite."""
    paso = st.session_state.paso

    # ---- Paso 1: Nombre y reconocimiento de paciente -----------------------
    if paso == "nombre":
        registrar_mensaje("usuario", texto_usuario)
        valido, nombre, error = reglas.validar_nombre(texto_usuario)
        if not valido:
            registrar_mensaje("bot", error)
            return

        coincidencias = buscar_pacientes_por_nombre(nombre)

        if not coincidencias:
            paciente = registrar_paciente(nombre)
            st.session_state.datos["id_paciente"] = paciente["id_paciente"]
            st.session_state.datos["nombre"] = paciente["nombre"]
            registrar_mensaje(
                "bot",
                f"Te he registrado como paciente nuevo con el ID **{paciente['id_paciente']}**.\n\n"
                f"Gracias, {paciente['nombre']}. ¿Cuáles son tus síntomas principales en este momento?"
            )
            st.session_state.paso = "sintomas"
        else:
            st.session_state.datos["nombre_buscado"] = nombre
            st.session_state.datos["coincidencias"] = coincidencias
            principal = coincidencias[0]
            detalle_extra = (
                f" (se encontraron {len(coincidencias)} registros con ese nombre; "
                f"el más reciente es **{principal['id_paciente']}**)"
                if len(coincidencias) > 1
                else f" con el ID **{principal['id_paciente']}** (registrado el {principal['fecha_registro']})"
            )
            registrar_mensaje(
                "bot",
                f"Encontré un paciente registrado como **{principal['nombre']}**{detalle_extra}.\n\n"
                "¿Eres tú este paciente? Responde **Sí** para usar tu historial existente "
                "o **No** para crearte un registro nuevo."
            )
            st.session_state.paso = "confirmar_paciente"

    # ---- Paso 1B: Confirmación de identidad si el nombre ya existe ---------
    elif paso == "confirmar_paciente":
        registrar_mensaje("usuario", texto_usuario)
        respuesta = texto_usuario.strip().lower()

        if respuesta in {"si", "sí", "s", "yes", "soy yo", "correcto"}:
            paciente = st.session_state.datos["coincidencias"][0]
            st.session_state.datos["id_paciente"] = paciente["id_paciente"]
            st.session_state.datos["nombre"] = paciente["nombre"]
            st.session_state.datos.pop("coincidencias", None)
            st.session_state.datos.pop("nombre_buscado", None)
            registrar_mensaje(
                "bot",
                f"Perfecto, continuamos con tu ficha **{paciente['id_paciente']}** ({paciente['nombre']}).\n\n"
                "¿Cuáles son tus síntomas principales en este momento?"
            )
            st.session_state.paso = "sintomas"

        elif respuesta in {"no", "n", "nuevo", "no soy yo"}:
            nombre_nuevo = st.session_state.datos["nombre_buscado"]
            paciente = registrar_paciente(nombre_nuevo, forzar_nuevo=True)
            st.session_state.datos["id_paciente"] = paciente["id_paciente"]
            st.session_state.datos["nombre"] = paciente["nombre"]
            st.session_state.datos.pop("coincidencias", None)
            st.session_state.datos.pop("nombre_buscado", None)
            registrar_mensaje(
                "bot",
                f"De acuerdo, te he creado una ficha nueva con el ID **{paciente['id_paciente']}**.\n\n"
                "¿Cuáles son tus síntomas principales en este momento?"
            )
            st.session_state.paso = "sintomas"

        else:
            registrar_mensaje(
                "bot",
                "Por favor responde **Sí** si corresponde a tu ficha existente, "
                "o **No** si deseas registrarte como un paciente nuevo."
            )

    # ---- Paso 2: Síntomas --------------------------------------------------
    elif paso == "sintomas":
        registrar_mensaje("usuario", texto_usuario)
        valido, sintomas, observacion = reglas.validar_sintomas(texto_usuario)
        if not valido:
            registrar_mensaje("bot", observacion)
            return
        st.session_state.datos["sintomas"] = sintomas
        st.session_state.datos["observacion"] = observacion
        registrar_mensaje(
            "bot",
            "Gracias. Ahora ingresa tu presión arterial en formato "
            "sistólica/diastólica (ejemplo: 120/80)."
        )
        st.session_state.paso = "presion"

    # ---- Paso 3: Presión arterial y evaluación con semáforo ----------------
    elif paso == "presion":
        registrar_mensaje("usuario", texto_usuario)
        valido, sistolica, diastolica, error = reglas.parsear_presion(texto_usuario)
        if not valido:
            registrar_mensaje("bot", error)
            return

        sintomas_actuales = st.session_state.datos.get("sintomas", "")
        evaluacion = evaluar_signos_vitales(
            sistolica=sistolica,
            diastolica=diastolica,
            sintomas=sintomas_actuales,
            origen="chatbot",
        )

        st.session_state.datos["presion_sistolica"] = sistolica
        st.session_state.datos["presion_diastolica"] = diastolica
        st.session_state.datos["origen"] = "Chatbot conversacional"

        if evaluacion["color"] == "ROJO":
            mensaje_orientacion = (
                f"🔴 **ALERTA ROJA — RIESGO CRÍTICO DETECTADO**\n\n"
                f"{evaluacion['causa']}\n\n"
                f"**Pautas inmediatas para el paciente:** {evaluacion['pauta_paciente']}\n\n"
                f"**Protocolo ejecutado:** {evaluacion['accion_automatica']}\n\n"
                "*Nota: Esta alerta activa asistencia prioritaria en el prototipo y no reemplaza la valoración médica.*"
            )
        elif evaluacion["color"] == "AMARILLO":
            mensaje_orientacion = (
                f"🟡 **ALERTA AMARILLA — PRECAUCIÓN MÉDICA**\n\n"
                f"{evaluacion['causa']}\n\n"
                f"**Pautas recomendadas:** {evaluacion['pauta_paciente']}\n\n"
                f"**Protocolo ejecutado:** {evaluacion['accion_automatica']}\n\n"
                "*Nota: Se requiere valoración por un profesional de la salud.*"
            )
        else:
            mensaje_orientacion = (
                f"🟢 **ESTADO NORMAL — SIN RIESGO**\n\n"
                f"{evaluacion['causa']}\n\n"
                f"**Recomendación:** {evaluacion['pauta_paciente']}"
            )

        registrar_mensaje("bot", mensaje_orientacion)

        registro = datos.guardar_registro(st.session_state.datos.copy())
        registrar_mensaje("bot", construir_resumen(registro))
        st.session_state.paso = "finalizado"