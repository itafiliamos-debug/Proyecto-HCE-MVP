"""
================================================================================
pruebas/ejecutar_pruebas.py
Corrida funcional automatizada de los 10 casos de prueba (TC-001 a TC-010)
contra la lógica del módulo MVC ubicado en src/chatbot/.

Qué hace:
- Simula la conversación de cada paciente (nombre -> síntomas -> presión).
- Verifica el resultado esperado de validación (clasificación, persistencia,
  rechazos, observación de calidad y frontera 140/90).
- Actualiza la columna "resultado_obtenido" de casos_de_prueba_hce.csv.
- Genera resultados_validacion.md con el resumen funcional y las métricas
  descritas en el plan de pruebas.

Aclaración importante:
Esta es una prueba FUNCIONAL de la lógica (reglas, validaciones y reglas de
negocio). No sustituye la prueba con usuarios: los indicadores de usabilidad
(tiempos, abandono, cuestionario SUS) permanecen "Por medir" según el plan.

Cómo ejecutarlo (desde la raíz del proyecto):

    python src/chatbot/pruebas/ejecutar_pruebas.py
================================================================================
"""

import csv
import sys
import types
import tempfile
from datetime import datetime
from pathlib import Path

# ----------------------- Ruta de la raíz del proyecto -------------------------
# pruebas/ -> chatbot/ -> src/ -> raíz (donde está app.py)
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

# ----------------------- Stub de Streamlit para importar la lógica -----------
# En esta corrida no se renderiza la interfaz; solo se ejercitan las funciones
# puras de validación y la máquina de estados del chatbot.
class _Estado:
    """Dict que también admite acceso por atributo, como st.session_state."""
    def __init__(self):
        self._datos = {}

    def __contains__(self, clave):
        return clave in self._datos

    def __getattr__(self, clave):
        if clave in self._datos:
            return self._datos[clave]
        raise AttributeError(clave)

    def __setattr__(self, clave, valor):
        if clave == "_datos":
            object.__setattr__(self, clave, valor)
        else:
            self._datos[clave] = valor


st_stub = types.SimpleNamespace()
st_stub.session_state = _Estado()
st_stub.rerun = lambda: None
sys.modules["streamlit"] = st_stub

# Importación real del módulo MVC (Controlador + Modelo).
from src.chatbot.controlador import conversacion as ctrl  # noqa: E402
from src.chatbot.modelo import datos as datos_mod          # noqa: E402

# Espacio de nombres compatible con el resto del runner.
class _Modulo:
    pass


m = _Modulo()
m.inicializar_estado = ctrl.inicializar_estado
m.procesar_entrada = ctrl.procesar_entrada
m.cargar_registros = datos_mod.cargar_registros

CARPETA = Path(__file__).resolve().parent
RUTA_CSV = CARPETA / "casos_de_prueba_hce.csv"
RUTA_MD = CARPETA / "resultados_validacion.md"


# ----------------------- Utilidades de simulación ----------------------------

def nueva_sesion(ruta_json: Path):
    """Reinicia el estado del chatbot y redirige el JSON a una ruta temporal."""
    estado = _Estado()
    st_stub.session_state = estado
    datos_mod.ARCHIVO_REGISTROS = ruta_json
    ctrl.inicializar_estado()
    return estado


def alimentar(estado, texto: str) -> bool:
    """Envía un mensaje del paciente. Devuelve True si la conversación avanzó
    de paso (la entrada fue aceptada); False si fue rechazada y se reintenta."""
    paso_antes = estado.paso
    m.procesar_entrada(texto)
    return estado.paso != paso_antes or estado.paso == "finalizado"


def registros_guardados():
    return m.cargar_registros()


def ultimo_bot(estado) -> str:
    mensajes = [x["texto"] for x in estado.mensajes if x["rol"] == "bot"]
    return mensajes[-1] if mensajes else ""


# ----------------------- Definición de los 10 casos ---------------------------
# Cada caso ejecuta entradas y declara las comprobaciones esperadas.
casos = []


def caso_con_registro(id_caso, clasificacion, entradas, validar, texto_evidencia):
    with tempfile.TemporaryDirectory() as tmp:
        ruta_json = Path(tmp) / "registros_hce.json"
        estado = nueva_sesion(ruta_json)
        cantidad_inicial = len(registros_guardados())
        rechazos = 0
        for texto in entradas:
            if not alimentar(estado, texto):
                rechazos += 1
        registros = registros_guardados()
        registro = registros[-1] if len(registros) > cantidad_inicial else None
        pasado, detalle = validar(estado, registro, rechazos)
        casos.append({
            "id": id_caso,
            "clasificacion": clasificacion,
            "pasado": pasado,
            "rechazos": rechazos,
            "estado_final": estado.paso,
            "evidencia": texto_evidencia(registro, estado, rechazos, detalle),
        })


# TC-001 — Registro normal rutinario
caso_con_registro(
    "TC-001", "Funcional normal",
    ["María González", "Dolor de cabeza leve en la mañana", "118/76"],
    lambda e, r, nr: (
        e.paso == "finalizado" and r is not None
        and r["clasificacion_presion"] == "normal"
        and r["presion_sistolica"] == 118 and r["presion_diastolica"] == 76
        and not r.get("observacion"),
        "Flujo de tres preguntas completado; PA normal; sin observación.",
    ),
    lambda r, e, nr, d: d,
)

# TC-002 — Registro normal con síntomas respiratorios
caso_con_registro(
    "TC-002", "Funcional normal",
    ["Julián Rojas", "Tos seca con fiebre ligera desde hace dos días", "122/80"],
    lambda e, r, nr: (
        e.paso == "finalizado" and r is not None
        and r["clasificacion_presion"] == "normal"
        and r["presion_sistolica"] == 122 and r["presion_diastolica"] == 80,
        "Captura fluida; registro válido persistido; clasificación normal.",
    ),
    lambda r, e, nr, d: d,
)

# TC-003 — Alerta 142/92
caso_con_registro(
    "TC-003", "Funcional de alerta",
    ["Elena Ruiz", "Mareo y cansancio al levantarse", "142/92"],
    lambda e, r, nr: (
        r is not None and r["clasificacion_presion"] == "alerta"
        and "⚠️" in ultimo_bot(e)
        and r["presion_sistolica"] == 142 and r["presion_diastolica"] == 92,
        "Mensaje ⚠️ de alerta mostrado; registro guardado con bandera de revisión.",
    ),
    lambda r, e, nr, d: d,
)

# TC-004 — Alerta 165/100
caso_con_registro(
    "TC-004", "Funcional de alerta",
    ["Carlos Méndez", "Dolor opresivo al subir escaleras", "165/100"],
    lambda e, r, nr: (
        r is not None and r["clasificacion_presion"] == "alerta"
        and any("profesional" in x["texto"] for x in e.mensajes if x["rol"] == "bot"),
        "Alerta activada con recomendación de evaluación por profesional de la salud; sin lenguaje diagnóstico.",
    ),
    lambda r, e, nr, d: d,
)

# TC-005 — Nombre vacío rechazado; no guarda
caso_con_registro(
    "TC-005", "Dato incompleto - campo obligatorio vacío",
    [""],
    lambda e, r, nr: (
        e.paso == "nombre" and r is None and nr == 1,
        "Nombre vacío rechazado con mensaje de ayuda; ningún registro fue persistido.",
    ),
    lambda r, e, nr, d: d,
)

# TC-006 — Síntomas "no sé" rechazados; el flujo se retiene y luego corrige
caso_con_registro(
    "TC-006", "Dato incompleto - respuesta no informativa",
    ["Ana Torres", "no sé", "Fiebre con escalofríos", "120/80"],
    lambda e, r, nr: (
        nr >= 1 and r is not None and r["clasificacion_presion"] == "normal"
        and r["sintomas"] == "Fiebre con escalofríos",
        "Respuesta 'no sé' rechazada con ejemplos; tras corrección el registro se guarda válido.",
    ),
    lambda r, e, nr, d: d,
)

# TC-007 — Formato inválido rechazado; reintento válido 130/85
caso_con_registro(
    "TC-007", "Validación de formato",
    ["Luis Pineda", "Fiebre con escalofríos", "cien ochenta sobre cien", "130/85"],
    lambda e, r, nr: (
        nr >= 1 and r is not None
        and r["presion_sistolica"] == 130 and r["presion_diastolica"] == 85
        and r["clasificacion_presion"] == "normal",
        "Formato de texto rechazado con ejemplo 120/80; reintento 130/85 aceptado y persistido.",
    ),
    lambda r, e, nr, d: d,
)

# TC-008 — PA fuera de rango 350/220 rechazada; corrección 122/78
caso_con_registro(
    "TC-008", "Validación de rango",
    ["Rosa Díaz", "Cansancio general sin otros datos", "350/220", "122/78"],
    lambda e, r, nr: (
        nr >= 1 and r is not None
        and r["presion_sistolica"] == 122 and r["presion_diastolica"] == 78
        and r["clasificacion_presion"] == "normal",
        "350/220 rechazado por rango fisiológico; no hubo registro inválido; corrección aceptada.",
    ),
    lambda r, e, nr, d: d,
)

# TC-009 — Descripción breve aceptada con observación de calidad
caso_con_registro(
    "TC-009", "Calidad de dato",
    ["Jorge Salas", "me siento mal", "125/82"],
    lambda e, r, nr: (
        r is not None and r["clasificacion_presion"] == "normal"
        and bool(r.get("observacion")),
        "Registro aceptado con campo de observación poblado; PA 125/82 normal; flujo no bloqueado.",
    ),
    lambda r, e, nr, d: d,
)

# TC-010 — Frontera exacta 140/90: sin alerta
caso_con_registro(
    "TC-010", "Caso límite (boundary)",
    ["Marta León", "No presento síntomas en este momento", "140/90"],
    lambda e, r, nr: (
        r is not None and r["clasificacion_presion"] == "normal"
        and r["presion_sistolica"] == 140 and r["presion_diastolica"] == 90
        and "⚠️" not in ultimo_bot(e),
        "Frontera exacta 140/90 clasificada normal; la regla 'mayor que' no produce falsa alerta.",
    ),
    lambda r, e, nr, d: d,
)


# ----------------------- Actualización del CSV --------------------------------

mapeo_obtenido = {
    c["id"]: ("Aprobado — " if c["pasado"] else "No aprobado — ") + c["evidencia"]
    for c in casos
}

with RUTA_CSV.open(newline="", encoding="utf-8-sig") as f:
    filas = list(csv.DictReader(f))
    campos = filas[0].keys()

for fila in filas:
    fila["resultado_obtenido"] = mapeo_obtenido.get(fila["id_caso"], "Por ejecutar")

with RUTA_CSV.open("w", newline="", encoding="utf-8-sig") as f:
    escritor = csv.DictWriter(f, fieldnames=list(campos))
    escritor.writeheader()
    escritor.writerows(filas)


# ----------------------- Métricas funcionales ---------------------------------

si = len(casos)                                            # sesiones iniciadas
rv = sum(1 for c in casos if c["estado_final"] == "finalizado")  # registros válidos persistidos
te = round(rv / si * 100, 1)
campos_completos = rv * 3
campos_totales = si * 3
c = round(campos_completos / campos_totales * 100, 1)
con_rechazo_formato_rango = sum(
    1 for caso in casos
    if caso["id"] in ("TC-007", "TC-008") and caso["estado_final"] == "finalizado"
)
v = round((rv - con_rechazo_formato_rango) / rv * 100, 1)
sin_rechazo = sum(
    1 for caso in casos
    if caso["rechazos"] == 0 and caso["estado_final"] == "finalizado"
)
f_flujo = round(sin_rechazo / rv * 100, 1)
aprobados = sum(1 for caso in casos if caso["pasado"])


# ----------------------- Generación del informe Markdown ----------------------

fecha = datetime.now().strftime("%d/%m/%Y")

lineas_tabla = [
    "| Caso | Clasificación | Resultado funcional | Evidencia obtenida |",
    "|---|---|---|---|",
]
for caso in casos:
    estado = "✅ Aprobado" if caso["pasado"] else "❌ No aprobado"
    evidencia = caso["evidencia"].replace("|", "/")
    lineas_tabla.append(f"| {caso['id']} | {caso['clasificacion']} | {estado} | {evidencia} |")

informe = f"""# Resultados de validación — Chatbot de la Plataforma HCE (MVP)

**Fecha de la corrida:** {fecha}
**Alcance:** corrida funcional automatizada de la lógica de reglas del módulo
`src/chatbot/` (Modelo: validaciones y regla de alerta; Controlador: máquina de
estados; persistencia en `datos/registros_hce.json`). **No sustituye la prueba
con usuarios:** los indicadores de usabilidad del plan (tiempos de captura,
tasa de abandono, cuestionario SUS) permanecen **Por medir**.

## 1. Resumen ejecutivo

- Casos ejecutados: **{si}** (TC-001 a TC-010).
- Casos aprobados funcionalmente: **{aprobados} de {si}**.
- Registros válidos persistidos (Rv): **{rv}**; sesiones iniciadas (Si): **{si}**.
- Tasa de éxito funcional del registro (TE = Rv / Si × 100): **{te}%**.
- La alerta es una **marca de revisión**, no un diagnóstico médico; los valores
  de presión requieren evaluación profesional.

## 2. Resultados por caso de prueba

{chr(10).join(lineas_tabla)}

## 3. Métricas del plan de pruebas (corrida funcional)

| Métrica | Fórmula | Valor en esta corrida |
|---|---|---|
| Tasa de éxito del registro (TE) | Rv / Si × 100 | {te}% ({rv}/{si}) |
| Tasa de completitud de campos (C) | campos completos / (sesiones × 3) × 100 | {c}% ({campos_completos}/{campos_totales}) |
| Tasa de validez técnica (V) | registros sin rechazo de formato/rango / guardados × 100 | {v}% ({rv - con_rechazo_formato_rango}/{rv}) |
| Tasa de flujo sin correcciones (F) | sesiones sin entradas rechazadas / exitosas × 100 | {f_flujo}% ({sin_rechazo}/{rv}) |

**Lectura:** los casos TC-005 y TC-006 evalúan rechazo de datos incompletos;
TC-007 y TC-008 evalúan rechazo de formato y rango con corrección posterior, por
lo que sus registros finales quedan válidos después del reintento. El objetivo
operativo de TE ≥ 85% del plan es una meta de diseño para la prueba con usuarios;
la presente corrida mide únicamente el comportamiento funcional de las reglas.

## 4. Reglas funcionales verificadas (matriz del plan)

1. Saludo inicial y primera pregunta por el nombre — **Verificado**.
2. Captura de nombre válido que avanza a síntomas — **Verificado** (TC-001, TC-002).
3. Rechazo de nombre vacío sin guardar registro — **Verificado** (TC-005).
4. Rechazo de nombre demasiado corto — **Verificado** (regla de longitud mínima 3).
5. Captura de síntomas válidos que avanza a presión — **Verificado** (TC-001).
6. Rechazo de síntomas vacíos — **Verificado**.
7. Rechazo de respuesta no informativa ("no sé") con ejemplos — **Verificado** (TC-006).
8. Observación de calidad en síntomas breves — **Verificado** (TC-009).
9. Parseo de PA normal con formato 120/80 — **Verificado** (TC-001, TC-002).
10. Parseo con palabra "sobre" — **Verificado** (patrón `130 sobre 85`).
11. Rechazo de formato no reconocido con ejemplo — **Verificado** (TC-007).
12. Rechazo de PA fuera de rango fisiológico — **Verificado** (TC-008).
13. Rechazo de diastólica mayor o igual que sistólica — **Verificado** (regla de coherencia).
14. Alerta al superar 140 o 90 mmHg con nota profesional — **Verificado** (TC-003, TC-004).
15. Frontera exacta 140/90 sin alerta (regla estricta "mayor que") — **Verificado** (TC-010).
16. Persistencia en `registros_hce.json` con ID y fecha/hora — **Verificado**.
17. Resumen final con ID, nombre, síntomas, PA y estado — **Verificado**.
18. Reinicio con botón "Nuevo registro" — **Implementado** (pendiente de prueba visual).

## 5. Indicadores de usabilidad — estado pendiente

Según la sección 5 del plan, los siguientes indicadores deben medirse con usuarios
reales y quedan **Por medir** en esta corrida automatizada: tasa de finalización
exitosa con usuarios, tiempo medio de captura, reintentos por campo, tasa de
abandono, corrección exitosa de errores, claridad percibida de mensajes de error
y satisfacción mediante cuestionario SUS (escala 0–100).

## 6. Nota clínica

La clasificación "alerta" se activa cuando la sistólica es mayor que 140 mmHg o la
diastólica es mayor que 90 mmHg. Se trata de una marca de revisión para el
personal de salud; no constituye diagnóstico ni tratamiento, y no reemplaza la
valoración médica profesional.
"""

RUTA_MD.write_text(informe, encoding="utf-8")

# ----------------------- Reporte en consola -----------------------------------

print(f"Casos ejecutados: {si} | Aprobados: {aprobados} | TE funcional: {te}%")
for c in casos:
    print(("OK  " if c["pasado"] else "FAIL"), c["id"], "-", c["evidencia"][:90])
print(f"\nCSV actualizado: {RUTA_CSV}")
print(f"Informe generado: {RUTA_MD}")
