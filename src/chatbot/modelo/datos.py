"""
================================================================================
modelo/datos.py
Capa Modelo: persistencia de registros clínicos en la base de datos SQLite HCE.
Utiliza el motor centralizado de semáforo clínico (Verde, Amarillo, Rojo).
================================================================================
"""

from datetime import datetime
import uuid

from src.persistencia.alertas import registrar_alerta
from src.persistencia.mediciones import listar_mediciones, registrar_medicion
from src.persistencia.pacientes import (
    buscar_pacientes_por_nombre,
    registrar_paciente,
)
from src.procesamiento.reglas_clinicas import evaluar_signos_vitales


def cargar_registros() -> list[dict]:
    """Consulta las mediciones registradas en la base de datos HCE."""
    return listar_mediciones()


def generar_id_registro(prefijo: str = "HCE") -> str:
    """Genera un identificador único para cada registro clínico."""
    fecha = datetime.now().strftime("%Y%m%d%H%M%S")
    sufijo = uuid.uuid4().hex[:4].upper()
    return f"{prefijo}-{fecha}-{sufijo}"


def guardar_registro(datos: dict) -> dict:
    """Persiste una medición en SQLite vinculada a un paciente existente o nuevo.
    Evalúa el semáforo clínico y registra alerta automática si corresponde."""
    id_paciente = datos.get("id_paciente")
    nombre = datos.get("nombre", "").strip()

    if not id_paciente:
        existentes = buscar_pacientes_por_nombre(nombre)
        if existentes:
            paciente = existentes[0]
        else:
            paciente = registrar_paciente(nombre)
        id_paciente = paciente["id_paciente"]
        nombre = paciente["nombre"]

    sistolica = int(datos["presion_sistolica"])
    diastolica = int(datos["presion_diastolica"])
    sintomas = (datos.get("sintomas") or "").strip()
    origen = datos.get("origen", "chatbot")

    evaluacion = evaluar_signos_vitales(
        sistolica=sistolica,
        diastolica=diastolica,
        sintomas=sintomas,
        origen=origen,
    )

    nota_calidad = (datos.get("observacion") or "").strip()
    observacion_final = evaluacion["observacion"]
    if nota_calidad and "Síntomas descritos de forma breve" in nota_calidad:
        observacion_final = f"{observacion_final} | Nota de captura: {nota_calidad}"

    id_registro = generar_id_registro("HCE")
    fecha_hora = datetime.now().isoformat(timespec="seconds")

    medicion = registrar_medicion(
        id_registro=id_registro,
        id_paciente=id_paciente,
        sistolica=sistolica,
        diastolica=diastolica,
        origen=origen,
        sintomas=sintomas if sintomas else "Sin síntomas reportados",
        fecha_hora=fecha_hora,
        estado_revision=evaluacion["estado_revision"],
        observacion=observacion_final,
    )

    if evaluacion["requiere_alerta"]:
        registrar_alerta(
            id_medicion=medicion["id_medicion"],
            id_paciente=id_paciente,
            nivel=evaluacion["nivel_alerta"],
            motivo=f"{evaluacion['causa']} {evaluacion['accion_automatica']}",
            estado="ATENDIDA",
        )

    return {
        **datos,
        "id_medicion": medicion["id_medicion"],
        "id_registro": medicion["id_registro"],
        "id_paciente": id_paciente,
        "nombre": nombre,
        "sintomas": medicion["sintomas"],
        "origen": origen,
        "fecha_hora": medicion["fecha_hora"],
        "semaforo_color": evaluacion["color"],
        "semaforo_emoji": evaluacion["emoji"],
        "estado_revision": evaluacion["estado_revision"],
        "pauta_paciente": evaluacion["pauta_paciente"],
        "accion_automatica": evaluacion["accion_automatica"],
        "observacion": observacion_final,
    }