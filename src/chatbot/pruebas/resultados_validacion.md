# Resultados de validación — Chatbot de la Plataforma HCE (MVP)

**Fecha de la corrida:** 01/12/2026
**Alcance:** corrida funcional automatizada de la lógica de reglas del módulo
`src/chatbot/` (Modelo: validaciones y regla de alerta; Controlador: máquina de
estados; persistencia en `datos/registros_hce.json`). **No sustituye la prueba
con usuarios:** los indicadores de usabilidad del plan (tiempos de captura,
tasa de abandono, cuestionario SUS) permanecen **Por medir**.

## 1. Resumen ejecutivo

- Casos ejecutados: **10** (TC-001 a TC-010).
- Casos aprobados funcionalmente: **10 de 10**.
- Registros válidos persistidos (Rv): **9**; sesiones iniciadas (Si): **10**.
- Tasa de éxito funcional del registro (TE = Rv / Si × 100): **90.0%**.
- La alerta es una **marca de revisión**, no un diagnóstico médico; los valores
  de presión requieren evaluación profesional.

## 2. Resultados por caso de prueba

| Caso | Clasificación | Resultado funcional | Evidencia obtenida |
|---|---|---|---|
| TC-001 | Funcional normal | ✅ Aprobado | Flujo de tres preguntas completado; PA normal; sin observación. |
| TC-002 | Funcional normal | ✅ Aprobado | Captura fluida; registro válido persistido; clasificación normal. |
| TC-003 | Funcional de alerta | ✅ Aprobado | Mensaje ⚠️ de alerta mostrado; registro guardado con bandera de revisión. |
| TC-004 | Funcional de alerta | ✅ Aprobado | Alerta activada con recomendación de evaluación por profesional de la salud; sin lenguaje diagnóstico. |
| TC-005 | Dato incompleto - campo obligatorio vacío | ✅ Aprobado | Nombre vacío rechazado con mensaje de ayuda; ningún registro fue persistido. |
| TC-006 | Dato incompleto - respuesta no informativa | ✅ Aprobado | Respuesta 'no sé' rechazada con ejemplos; tras corrección el registro se guarda válido. |
| TC-007 | Validación de formato | ✅ Aprobado | Formato de texto rechazado con ejemplo 120/80; reintento 130/85 aceptado y persistido. |
| TC-008 | Validación de rango | ✅ Aprobado | 350/220 rechazado por rango fisiológico; no hubo registro inválido; corrección aceptada. |
| TC-009 | Calidad de dato | ✅ Aprobado | Registro aceptado con campo de observación poblado; PA 125/82 normal; flujo no bloqueado. |
| TC-010 | Caso límite (boundary) | ✅ Aprobado | Frontera exacta 140/90 clasificada normal; la regla 'mayor que' no produce falsa alerta. |

## 3. Métricas del plan de pruebas (corrida funcional)

| Métrica | Fórmula | Valor en esta corrida |
|---|---|---|
| Tasa de éxito del registro (TE) | Rv / Si × 100 | 90.0% (9/10) |
| Tasa de completitud de campos (C) | campos completos / (sesiones × 3) × 100 | 90.0% (27/30) |
| Tasa de validez técnica (V) | registros sin rechazo de formato/rango / guardados × 100 | 77.8% (7/9) |
| Tasa de flujo sin correcciones (F) | sesiones sin entradas rechazadas / exitosas × 100 | 66.7% (6/9) |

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
