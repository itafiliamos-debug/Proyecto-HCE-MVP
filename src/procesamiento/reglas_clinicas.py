"""Motor centralizado de clasificación clínica por semáforo (Verde, Amarillo, Rojo).

Uso académico/demostrativo para la plataforma HCE MVP; no constituye diagnóstico médico.
"""

CATALOGO_SINTOMAS = [
    "Sin síntomas reportados (control preventivo)",
    "Dolor de cabeza leve (cefalea)",
    "Dolor de cabeza intenso o pulsátil",
    "Mareo o sensación de inestabilidad",
    "Fatiga o cansancio general",
    "Palpitaciones o pulso acelerado",
    "Zumbido en los oídos (tinnitus)",
    "Náuseas o malestar general",
    "Dolor u opresión en el pecho",
    "Falta de aire o dificultad para respirar",
    "Visión borrosa",
    "Entumecimiento o debilidad en extremidades",
    "Sensación de desmayo o síncope",
]

SINTOMAS_ALARMA = (
    "pecho",
    "opresion",
    "opresión",
    "aire",
    "ahogo",
    "desmayo",
    "síncope",
    "sincope",
    "vision borrosa",
    "visión borrosa",
    "entumecimiento",
    "confusion",
    "confusión",
    "intenso",
    "pulsátil",
)


def _contiene_sintoma_alarma(sintomas: str | None) -> bool:
    if not sintomas:
        return False
    texto = sintomas.strip().lower()
    return any(palabra in texto for palabra in SINTOMAS_ALARMA)


def inferir_sintoma_clave_lora(sistolica: int, diastolica: int) -> str:
    """Devuelve '—' en valores normales o un síntoma clave asociado cuando LoRa detecta alteración."""
    if sistolica >= 180 or diastolica >= 120:
        return "Posible crisis hipertensiva (dolor de cabeza intenso / opresión en el pecho)"
    if sistolica < 90 or diastolica < 60:
        return "Posible hipotensión severa (mareo intenso / sensación de desmayo)"
    if sistolica >= 130 or diastolica >= 85:
        return "Posible dolor de cabeza leve o fatiga por tensión elevada"
    return "—"


def evaluar_signos_vitales(
    sistolica: int,
    diastolica: int,
    sintomas: str | None = None,
    origen: str = "chatbot",
) -> dict:
    """Evalúa presión arterial y síntomas bajo el semáforo clínico Verde / Amarillo / Rojo."""
    sistolica = int(sistolica)
    diastolica = int(diastolica)
    sintoma_alarma = _contiene_sintoma_alarma(sintomas)

    # 1. ROJO: Crisis hipertensiva, hipotensión severa o amarillo + síntomas de alarma
    es_crisis_alta = sistolica >= 180 or diastolica >= 120
    es_hipotension = sistolica < 90 or diastolica < 60
    es_amarillo_con_alarma = (sistolica >= 130 or diastolica >= 85) and sintoma_alarma

    if es_crisis_alta or es_hipotension or es_amarillo_con_alarma:
        if es_hipotension:
            causa = f"Hipotensión severa detectada ({sistolica}/{diastolica} mmHg)."
        elif es_crisis_alta:
            causa = f"Crisis hipertensiva detectada ({sistolica}/{diastolica} mmHg)."
        else:
            causa = (
                f"Tensión elevada ({sistolica}/{diastolica} mmHg) "
                "acompañada de síntomas de alarma."
            )

        pauta_paciente = (
            "Permanece en reposo absoluto y acompañado, evita conducir o hacer esfuerzos "
            "y mantén despejado el acceso a tu domicilio."
        )
        accion_automatica = (
            "ATENDIDA — Ambulancia y equipo de asistencia médica despachados a residencia."
        )
        return {
            "color": "ROJO",
            "emoji": "🔴",
            "estado_revision": "EMERGENCIA_ATENDIDA",
            "nivel_alerta": "ROJA",
            "requiere_alerta": True,
            "causa": causa,
            "pauta_paciente": pauta_paciente,
            "accion_automatica": accion_automatica,
            "observacion": f"{causa} Pauta: {pauta_paciente} Acción: {accion_automatica}",
        }

    # 2. AMARILLO: Fuera de parámetros normales (130-179 sistólica o 85-119 diastólica)
    if sistolica >= 130 or diastolica >= 85:
        causa = f"Presión arterial fuera de parámetros normales ({sistolica}/{diastolica} mmHg)."
        pauta_paciente = (
            "Reposa sentado durante 5 minutos, evita cafeína o esfuerzos físicos "
            "y realiza una nueva toma de control."
        )
        accion_automatica = (
            "ATENDIDA — Paciente remitido y cita médica prioritaria agendada."
        )
        return {
            "color": "AMARILLO",
            "emoji": "🟡",
            "estado_revision": "PRECAUCION_ATENDIDA",
            "nivel_alerta": "AMARILLA",
            "requiere_alerta": True,
            "causa": causa,
            "pauta_paciente": pauta_paciente,
            "accion_automatica": accion_automatica,
            "observacion": f"{causa} Pauta: {pauta_paciente} Acción: {accion_automatica}",
        }

    # 3. VERDE: Dentro de parámetros normales (90-129 sistólica y 60-84 diastólica)
    return {
        "color": "VERDE",
        "emoji": "🟢",
        "estado_revision": "NORMAL",
        "nivel_alerta": "VERDE",
        "requiere_alerta": False,
        "causa": f"Valores dentro del rango saludable ({sistolica}/{diastolica} mmHg).",
        "pauta_paciente": (
            "Tus signos vitales están estables. Mantén hidratación adecuada, "
            "actividad física regular y tus controles preventivos."
        ),
        "accion_automatica": "Sin intervención requerida.",
        "observacion": "No presenta riesgo",
    }