"""
================================================================================
modelo/reglas.py
Capa Modelo: reglas de negocio y validaciones de entrada (lógica pura,
sin interfaz de usuario). Aquí vive todo el "qué se acepta y qué no".
================================================================================
"""

import re

# ----------------------------- Constantes de configuración -----------------------------

# Umbrales de referencia para la alerta de presión arterial (en mmHg).
# Regla implementada: se activa si sistólica > 140 O diastólica > 90.
UMBRAL_SISTOLICA = 140
UMBRAL_DIASTOLICA = 90

# Rangos fisiológicos plausibles: permiten rechazar datos numéricos imposibles.
RANGO_SISTOLICA = (70, 250)    # (mínimo, máximo) aceptado
RANGO_DIASTOLICA = (40, 150)

# Patrón que acepta formatos como "120/80", "120 / 80" o "120 sobre 80".
PATRON_PRESION = re.compile(r"(\d{2,3})\s*(?:/|sobre|sobre\s+|ó|o)\s*(\d{2,3})",
                            re.IGNORECASE)

# Respuestas del paciente que equivalen a "no brinda información útil".
RESPUESTAS_SIN_INFO = {"no", "no se", "nose", "no lo sé", "ns", "n/a",
                       "ninguno", "no sé", "no tengo"}


# ============================ Funciones de validación ============================
# Cada función devuelve una tupla con el resultado y el mensaje de ayuda.

def validar_nombre(texto: str):
    """Valida que el nombre no esté vacío y tenga una longitud mínima.
    Devuelve (válido, nombre_limpio, mensaje_error)."""
    nombre = texto.strip()
    if not nombre:
        return False, None, (
            "No recibí ningún nombre. Por favor, escribe tu nombre para continuar.")
    if len(nombre) < 3:
        return False, None, (
            "El nombre parece demasiado corto. Por favor, ingresa tu nombre completo.")
    return True, nombre, ""


def validar_sintomas(texto: str):
    """Valida que los síntomas no estén vacíos ni sean una respuesta no informativa.
    Cuando la descripción es muy breve, la acepta pero agrega una observación de calidad.
    Devuelve (válido, sintomas_limpios, observacion)."""
    sintomas = texto.strip()
    if not sintomas:
        return False, None, (
            "No se describieron síntomas. Cuéntame brevemente qué molestias presentas.")
    if sintomas.lower() in RESPUESTAS_SIN_INFO:
        return False, None, (
            "Para una mejor captura, describe tus síntomas "
            "(por ejemplo: dolor de cabeza, fiebre, tos, mareo).")
    # Observación de calidad de dato si la descripción es breve o ambigua
    # (hasta 3 palabras). No bloquea el registro: lo marca para revisión.
    observacion = ""
    if len(sintomas.split()) <= 3:
        observacion = ("Síntomas descritos de forma breve o ambigua; conviene ampliar "
                       "la descripción durante la valoración presencial.")
    return True, sintomas, observacion


def parsear_presion(texto: str):
    """Convierte el texto de la presión arterial en dos números válidos.
    Devuelve (válido, sistolica, diastolica, mensaje_error)."""
    coincidencia = PATRON_PRESION.search(texto.strip().lower())
    if not coincidencia:
        return False, None, None, (
            "No entendí la presión arterial. Escríbela como sistólica/diastólica, "
            "por ejemplo: 120/80.")

    sistolica = int(coincidencia.group(1))
    diastolica = int(coincidencia.group(2))

    # Validación de rangos fisiológicos plausibles.
    if not (RANGO_SISTOLICA[0] <= sistolica <= RANGO_SISTOLICA[1]):
        return False, None, None, (
            f"El valor sistólico ingresado ({sistolica} mmHg) no es válido. "
            "Verifica el número e inténtalo de nuevo.")
    if not (RANGO_DIASTOLICA[0] <= diastolica <= RANGO_DIASTOLICA[1]):
        return False, None, None, (
            f"El valor diastólico ingresado ({diastolica} mmHg) no es válido. "
            "Verifica el número e inténtalo de nuevo.")
    if diastolica >= sistolica:
        return False, None, None, (
            "La presión diastólica debe ser menor que la sistólica. "
            "Revisa el formato, ejemplo correcto: 120/80.")

    return True, sistolica, diastolica, ""


def clasificar_presion(sistolica: int, diastolica: int):
    """Aplica la regla de negocio: 'alerta' si supera 140/90; en caso contrario 'normal'.
    La frontera exacta 140/90 NO dispara la alerta (la regla es 'mayor que')."""
    if sistolica > UMBRAL_SISTOLICA or diastolica > UMBRAL_DIASTOLICA:
        return "alerta"
    return "normal"
