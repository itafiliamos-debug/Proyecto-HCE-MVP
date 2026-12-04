"""Reglas clínicas por semáforo conectadas a SQLite; no realiza diagnósticos."""

from datetime import datetime
import pandas as pd
import streamlit as st

from src.persistencia.alertas import listar_alertas, registrar_alerta
from src.persistencia.mediciones import (
    actualizar_revision_medicion,
    listar_mediciones,
)
from src.procesamiento.reglas_clinicas import (
    evaluar_signos_vitales,
    inferir_sintoma_clave_lora,
)


def cargar_registros() -> list[dict]:
    """Consulta todas las mediciones almacenadas en la base de datos HCE."""
    return listar_mediciones()


def evaluar_registro(registro: dict) -> dict:
    """Evalúa una medición con el semáforo clínico (Verde, Amarillo, Rojo)."""
    try:
        sistolica = int(registro["sistolica"])
        diastolica = int(registro["diastolica"])
    except (KeyError, TypeError, ValueError):
        return {
            **registro,
            "estado_revision": "DATOS_INCOMPLETOS",
            "observacion": "Faltan valores numéricos para evaluar.",
        }

    origen = registro.get("origen", "chatbot")
    sintomas = (registro.get("sintomas") or "").strip()

    if origen in {"simulacion", "IoT LoRa (Simulación)"} and (
        not sintomas or sintomas == "Monitoreo continuo IoT LoRa"
    ):
        sintomas = inferir_sintoma_clave_lora(sistolica, diastolica)

    evaluacion = evaluar_signos_vitales(
        sistolica=sistolica,
        diastolica=diastolica,
        sintomas=None if sintomas == "—" else sintomas,
        origen=origen,
    )

    observacion_actual = (registro.get("observacion") or "").strip()
    observacion_final = evaluacion["observacion"]
    if (
        "Nota de captura:" in observacion_actual
        and "Nota de captura:" not in observacion_final
    ):
        nota_extra = observacion_actual.split("Nota de captura:", 1)[1].strip()
        observacion_final = f"{observacion_final} | Nota de captura: {nota_extra}"

    return {
        **registro,
        "sintomas": sintomas if sintomas else "—",
        "estado_revision": evaluacion["estado_revision"],
        "observacion": observacion_final,
        "nivel_alerta": evaluacion["nivel_alerta"],
        "requiere_alerta": evaluacion["requiere_alerta"],
        "causa": evaluacion["causa"],
        "accion_automatica": evaluacion["accion_automatica"],
        "timestamp_procesamiento": datetime.now().isoformat(timespec="seconds"),
    }


def ejecutar_procesamiento() -> list[dict]:
    """Evalúa todas las mediciones en SQLite, actualiza su estado y registra alertas."""
    resultados = []

    for registro in cargar_registros():
        evaluado = evaluar_registro(registro)
        id_medicion = evaluado.get("id_medicion")

        if id_medicion is not None:
            actualizar_revision_medicion(
                id_medicion=id_medicion,
                estado_revision=evaluado["estado_revision"],
                observacion=evaluado["observacion"],
            )

            if evaluado.get("requiere_alerta"):
                registrar_alerta(
                    id_medicion=id_medicion,
                    id_paciente=evaluado["id_paciente"],
                    nivel=evaluado["nivel_alerta"],
                    motivo=f"{evaluado['causa']} {evaluado['accion_automatica']}",
                    estado="ATENDIDA",
                )

        resultados.append(evaluado)

    return resultados


def cargar_resultados() -> list[dict]:
    """Devuelve las mediciones desde SQLite; si alguna aún no tiene clasificación válida, la procesa."""
    registros = cargar_registros()
    if not registros:
        return []

    estados_validos = {"NORMAL", "PRECAUCION_ATENDIDA", "EMERGENCIA_ATENDIDA"}
    if any(r.get("estado_revision") not in estados_validos for r in registros):
        return ejecutar_procesamiento()

    return registros


def _resaltar_fila_riesgo(fila: pd.Series) -> list[str]:
    """Colorea la fila según el estado del semáforo clínico."""
    estado = str(fila.get("estado_revision", ""))
    if estado == "EMERGENCIA_ATENDIDA":
        return ["background-color: #FEE2E2; color: #7F1D1D; font-weight: 600;"] * len(fila)
    if estado == "PRECAUCION_ATENDIDA":
        return ["background-color: #FEF3C7; color: #78350F; font-weight: 600;"] * len(fila)
    if estado == "NORMAL":
        return ["background-color: #DCFCE7; color: #14532D;"] * len(fila)
    return [""] * len(fila)


def render_procesamiento():
    st.subheader("Procesamiento y alertas")
    st.caption(
        "Clasificación clínica por semáforo (Verde / Amarillo / Rojo) conectada a SQLite; "
        "no constituye diagnóstico médico."
    )

    if st.button("Procesar registros", type="primary"):
        resultados = ejecutar_procesamiento()
        st.success(f"Procesamiento terminado: {len(resultados)} registro(s) evaluados en SQLite.")

    resultados = cargar_resultados()
    alertas = listar_alertas()

    if not resultados:
        st.warning(
            "No hay registros en la base de datos. "
            "Primero agrega datos en Captura o ejecuta el simulador LoRa."
        )
        return

    # 1. Panel de notificaciones resaltadas por color
    st.markdown("#### Notificaciones y estado de atención de alertas")

    alertas_rojas = [a for a in alertas if a.get("nivel") == "ROJA"]
    alertas_amarillas = [a for a in alertas if a.get("nivel") == "AMARILLA"]
    sin_riesgo = [r for r in resultados if r.get("estado_revision") == "NORMAL"]

    c1, c2, c3 = st.columns(3)
    c1.metric("🔴 Emergencias críticas (Atendidas)", len(alertas_rojas))
    c2.metric("🟡 Precaución médica (Atendidas)", len(alertas_amarillas))
    c3.metric("🟢 Sin riesgo (Normal)", len(sin_riesgo))

    if alertas:
        for alerta in alertas[:6]:
            encabezado = (
                f"**{alerta['nombre_paciente']} ({alerta['id_paciente']})** · "
                f"PA: **{alerta['sistolica']}/{alerta['diastolica']} mmHg** · "
                f"Origen: `{alerta['origen']}` · Estado: **{alerta['estado']}**"
            )
            if alerta["nivel"] == "ROJA":
                st.error(f"🔴 **ALERTA ROJA** — {encabezado}\n\n{alerta['motivo']}")
            else:
                st.warning(f"🟡 **ALERTA AMARILLA** — {encabezado}\n\n{alerta['motivo']}")
    else:
        st.success("🟢 Todos los registros evaluados se encuentran dentro de parámetros normales.")

    st.divider()

    # 2. Tabla completa de mediciones con resaltado por color
    st.markdown("#### Mediciones procesadas (Semáforo clínico)")
    df = pd.DataFrame(resultados)
    columnas = [
        c
        for c in [
            "id_paciente",
            "nombre_paciente",
            "sistolica",
            "diastolica",
            "sintomas",
            "origen",
            "estado_revision",
            "observacion",
            "fecha_hora",
        ]
        if c in df.columns
    ]
    st.dataframe(
        df[columnas].style.apply(_resaltar_fila_riesgo, axis=1),
        use_container_width=True,
        hide_index=True,
    )