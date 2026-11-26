"""
simulador_lora.py
Simula el envío de un paquete JSON por un enlace LoRa (DATOS SIMULADOS,
no son mediciones físicas).

- Retardo fijo de transmisión: 0.5 s (time.sleep)
- Probabilidad de pérdida de paquete: 2 %
- Si el envío es exitoso, el paquete se guarda en datos_recibidos.json
"""

import json
import os
import random
import time
from datetime import datetime

ARCHIVO_SALIDA = "datos_recibidos.json"
RETARDO_SEGUNDOS = 0.5
PROB_PERDIDA = 0.02  # 2 %


def crear_paquete(numero: int) -> dict:
    """Genera un paquete ficticio de signos vitales."""
    return {
        "id_paquete": f"PKT-{numero:03d}",
        "id_paciente": f"PAC-{random.randint(1, 20):03d}",
        "sistolica": random.randint(100, 170),
        "diastolica": random.randint(60, 105),
        "timestamp_envio": datetime.now().isoformat(timespec="seconds"),
        "origen": "simulacion",
    }


def enviar_paquete(paquete: dict) -> bool:
    """Simula el envío. Devuelve True si llega, False si se pierde."""
    print(f"[ENVIO] {paquete['id_paquete']} -> transmitiendo...")
    time.sleep(RETARDO_SEGUNDOS)
    if random.random() < PROB_PERDIDA:
        print(f"[PERDIDO] {paquete['id_paquete']} no llegó al receptor.")
        return False
    print(f"[OK] {paquete['id_paquete']} recibido.")
    return True


def guardar_paquete(paquete: dict) -> None:
    """Agrega el paquete recibido a la lista del archivo JSON."""
    datos = []
    if os.path.exists(ARCHIVO_SALIDA):
        with open(ARCHIVO_SALIDA, "r", encoding="utf-8") as f:
            try:
                datos = json.load(f)
            except json.JSONDecodeError:
                datos = []
    datos.append(paquete)
    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)


def main(total_paquetes: int = 10) -> None:
    enviados = recibidos = perdidos = 0
    for i in range(1, total_paquetes + 1):
        paquete = crear_paquete(i)
        enviados += 1
        if enviar_paquete(paquete):
            paquete["timestamp_recepcion"] = datetime.now().isoformat(timespec="seconds")
            guardar_paquete(paquete)
            recibidos += 1
        else:
            perdidos += 1

    print("\n--- RESUMEN (simulación) ---")
    print(f"Enviados : {enviados}")
    print(f"Recibidos: {recibidos}")
    print(f"Perdidos : {perdidos}")
    print(f"Tasa de pérdida: {perdidos / enviados * 100:.1f} %")


if __name__ == "__main__":
    main()
