"""
simulador_lora.py

Simulador académico de comunicación IoT mediante LoRa conectado a SQLite.
Los datos son ficticios y no corresponden a mediciones físicas.
"""

import random
import time
from datetime import datetime

from src.persistencia.alertas import registrar_alerta
from src.persistencia.conexion import inicializar_bd
from src.persistencia.mediciones import registrar_medicion
from src.persistencia.semilla import cargar_pacientes_iniciales
from src.persistencia.transmisiones import registrar_transmision
from src.procesamiento.reglas_clinicas import (
    evaluar_signos_vitales,
    inferir_sintoma_clave_lora,
)

RETARDO_SEGUNDOS = 0.5
PROB_PERDIDA = 0.02
ORIGEN_LORA = "IoT LoRa (Simulación)"


def crear_paquete(numero: int, id_ejecucion: str) -> dict:
    """Genera un paquete ficticio de signos vitales con escenarios normal, precaución y crítico."""
    return {
        "id_paquete": f"PKT-{id_ejecucion}-{numero:03d}",
        "id_ejecucion": id_ejecucion,
        "id_paciente": f"PAC-{random.randint(1, 20):03d}",
        "sistolica": random.randint(85, 190),
        "diastolica": random.randint(55, 122),
        "timestamp_envio": datetime.now().isoformat(timespec="milliseconds"),
        "origen": ORIGEN_LORA,
    }


def enviar_paquete(paquete: dict) -> tuple[bool, float]:
    """Simula la transmisión y devuelve (recibido, latencia_ms)."""
    print(f"[ENVIO] {paquete['id_paquete']} -> transmitiendo...")

    inicio = time.perf_counter()
    time.sleep(RETARDO_SEGUNDOS)

    latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)

    if random.random() < PROB_PERDIDA:
        print(f"[PERDIDO] {paquete['id_paquete']} no llegó.")
        return False, latencia_ms

    paquete["timestamp_recepcion"] = datetime.now().isoformat(timespec="milliseconds")
    paquete["latencia_ms"] = latencia_ms

    print(f"[OK] {paquete['id_paquete']} recibido.")
    return True, latencia_ms


def guardar_paquete(paquete: dict) -> None:
    """Registra en SQLite un paquete recibido: telemetría, medición clínica y alerta."""
    registrar_transmision(
        id_paquete=paquete["id_paquete"],
        id_ejecucion=paquete["id_ejecucion"],
        id_paciente=paquete["id_paciente"],
        estado="RECIBIDO",
        timestamp_envio=paquete["timestamp_envio"],
        timestamp_recepcion=paquete["timestamp_recepcion"],
        latencia_ms=paquete["latencia_ms"],
        detalle_error=None,
    )

    sintoma_inferido = inferir_sintoma_clave_lora(
        paquete["sistolica"],
        paquete["diastolica"],
    )
    evaluacion = evaluar_signos_vitales(
        sistolica=paquete["sistolica"],
        diastolica=paquete["diastolica"],
        sintomas=None if sintoma_inferido == "—" else sintoma_inferido,
        origen=ORIGEN_LORA,
    )

    medicion = registrar_medicion(
        id_registro=paquete["id_paquete"],
        id_paciente=paquete["id_paciente"],
        sistolica=paquete["sistolica"],
        diastolica=paquete["diastolica"],
        origen=ORIGEN_LORA,
        sintomas=sintoma_inferido,
        fecha_hora=paquete["timestamp_recepcion"],
        estado_revision=evaluacion["estado_revision"],
        observacion=evaluacion["observacion"],
    )

    if evaluacion["requiere_alerta"]:
        registrar_alerta(
            id_medicion=medicion["id_medicion"],
            id_paciente=paquete["id_paciente"],
            nivel=evaluacion["nivel_alerta"],
            motivo=f"{evaluacion['causa']} {evaluacion['accion_automatica']}",
            estado="ATENDIDA",
        )


def main(total_paquetes: int = 10) -> dict:
    """Ejecuta una simulación LoRa y devuelve sus métricas."""
    if total_paquetes < 1:
        raise ValueError("El número de paquetes debe ser mayor que cero.")

    inicializar_bd()
    cargar_pacientes_iniciales()

    id_ejecucion = datetime.now().strftime("%Y%m%d%H%M%S%f")

    enviados = 0
    recibidos = 0
    perdidos = 0
    latencias = []

    for numero in range(1, total_paquetes + 1):
        paquete = crear_paquete(numero, id_ejecucion)
        enviados += 1

        recibido, latencia = enviar_paquete(paquete)
        latencias.append(latencia)

        if recibido:
            guardar_paquete(paquete)
            recibidos += 1
        else:
            registrar_transmision(
                id_paquete=paquete["id_paquete"],
                id_ejecucion=paquete["id_ejecucion"],
                id_paciente=paquete["id_paciente"],
                estado="PERDIDO",
                timestamp_envio=paquete["timestamp_envio"],
                timestamp_recepcion=None,
                latencia_ms=latencia,
                detalle_error="Pérdida simulada en enlace LoRa (2%).",
            )
            perdidos += 1

    tasa_perdida = round((perdidos / enviados) * 100, 2)
    tasa_entrega = round((recibidos / enviados) * 100, 2)
    latencia_promedio = round(sum(latencias) / len(latencias), 2)

    resumen = {
        "id_ejecucion": id_ejecucion,
        "enviados": enviados,
        "recibidos": recibidos,
        "perdidos": perdidos,
        "tasa_perdida": tasa_perdida,
        "tasa_entrega": tasa_entrega,
        "latencia_promedio_ms": latencia_promedio,
        "destino_bd": "data/hce.db",
    }

    return resumen


if __name__ == "__main__":
    main()