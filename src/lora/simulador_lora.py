"""
simulador_lora.py
Simula el envío de un paquete JSON por un enlace LoRa (DATOS SIMULADOS,
no son mediciones físicas).

- Retardo fijo de transmisión: 0.5 s (time.sleep)
- Probabilidad de pérdida de paquete: 2 %
- Si el envío es exitoso, el paquete se guarda en datos_recibidos.json
"""


"""
simulador_lora.py

Simulador académico de comunicación IoT mediante LoRa.
Los datos son ficticios y no corresponden a mediciones físicas.
"""

import json
import random
import time
from datetime import datetime
from pathlib import Path

# Ruta raíz del proyecto
ROOT = Path(__file__).resolve().parents[2]
ARCHIVO_SALIDA = ROOT / "datos_recibidos.json"

RETARDO_SEGUNDOS = 0.5
PROB_PERDIDA = 0.02


def crear_paquete(numero: int, id_ejecucion: str) -> dict:
    """Genera un paquete ficticio de signos vitales."""

    return {
        "id_paquete": f"PKT-{id_ejecucion}-{numero:03d}",
        "id_ejecucion": id_ejecucion,
        "id_paciente": f"PAC-{random.randint(1, 20):03d}",
        "sistolica": random.randint(100, 170),
        "diastolica": random.randint(60, 105),
        "timestamp_envio": datetime.now().isoformat(
            timespec="milliseconds"
        ),
        "origen": "simulacion",
    }


def enviar_paquete(paquete: dict) -> tuple:
    """Simula la transmisión y devuelve recepción y latencia."""

    print(f"[ENVIO] {paquete['id_paquete']} -> transmitiendo...")

    inicio = time.perf_counter()
    time.sleep(RETARDO_SEGUNDOS)

    latencia_ms = round(
        (time.perf_counter() - inicio) * 1000, 2
    )

    if random.random() < PROB_PERDIDA:
        print(f"[PERDIDO] {paquete['id_paquete']} no llegó.")
        return False, latencia_ms

    paquete["timestamp_recepcion"] = datetime.now().isoformat(
        timespec="milliseconds"
    )
    paquete["latencia_ms"] = latencia_ms

    print(f"[OK] {paquete['id_paquete']} recibido.")

    return True, latencia_ms


def guardar_paquete(paquete: dict) -> None:
    """Agrega el paquete recibido al archivo JSON."""

    ARCHIVO_SALIDA.parent.mkdir(parents=True, exist_ok=True)

    datos = []

    if ARCHIVO_SALIDA.exists():
        try:
            with open(ARCHIVO_SALIDA, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)

            if not isinstance(datos, list):
                datos = []

        except (json.JSONDecodeError, OSError):
            datos = []

    datos.append(paquete)

    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)


def main(total_paquetes: int = 10) -> dict:
    """Ejecuta una simulación y devuelve sus métricas."""

    if total_paquetes < 1:
        raise ValueError("El número de paquetes debe ser mayor que cero.")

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
            perdidos += 1

    tasa_perdida = round((perdidos / enviados) * 100, 2)
    tasa_entrega = round((recibidos / enviados) * 100, 2)
    latencia_promedio = round(
        sum(latencias) / len(latencias), 2
    )

    resumen = {
        "id_ejecucion": id_ejecucion,
        "enviados": enviados,
        "recibidos": recibidos,
        "perdidos": perdidos,
        "tasa_perdida": tasa_perdida,
        "tasa_entrega": tasa_entrega,
        "latencia_promedio_ms": latencia_promedio,
        "archivo_salida": str(ARCHIVO_SALIDA),
    }

    print("\n--- RESUMEN DE SIMULACIÓN LoRa ---")
    print(f"Enviados: {enviados}")
    print(f"Recibidos: {recibidos}")
    print(f"Perdidos: {perdidos}")
    print(f"Tasa de pérdida: {tasa_perdida}%")
    print(f"Tasa de entrega: {tasa_entrega}%")
    print(f"Latencia promedio: {latencia_promedio} ms")
    print(f"Archivo: {ARCHIVO_SALIDA}")

    return resumen


if __name__ == "__main__":
    main()
