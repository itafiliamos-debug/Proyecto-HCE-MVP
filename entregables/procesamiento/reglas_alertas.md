# Reglas de validación y mecanismo de alertas

**Responsable:** Juan

## 1. Reglas de validación de datos recibidos

El sistema recibe tres mediciones fisiológicas: presión arterial sistólica, presión arterial diastólica y frecuencia cardíaca. Antes de realizar el análisis, los valores deben superar las validaciones de integridad y plausibilidad definidas en el módulo `metrics_data.py`.

| Campo | Regla | Acción si falla |
|---|---|---|
| `systolic` | Debe ser un valor numérico entre 40 y 250 mmHg. | Rechazar el dato y generar un mensaje de validación. |
| `diastolic` | Debe ser un valor numérico entre 20 y 150 mmHg. | Rechazar el dato y generar un mensaje de validación. |
| `heart_rate` | Debe ser un valor numérico entre 20 y 250 lpm. | Rechazar el dato y generar un mensaje de validación. |
| Todos los campos | No deben estar vacíos ni contener texto u otros valores no numéricos. | Impedir el análisis hasta recibir valores válidos. |
| Relación sistólica/diastólica | La presión sistólica debe ser mayor que la diastólica. | Rechazar el registro por inconsistencia entre mediciones. |
| Identificador del paciente | Debe corresponder a un paciente registrado en SQLite. | No guardar las mediciones y notificar que el paciente no existe. |
| Fecha y hora | Debe ser un objeto `datetime` o tener el formato esperado por el sistema. | Rechazar el registro si no puede convertirse correctamente. |

Los límites anteriores corresponden a controles de plausibilidad de entrada (`DATA_LIMITS`), no a rangos que determinen por sí mismos un diagnóstico. Para el análisis, el módulo `metrics_analytics.py` compara las mediciones con los rangos de referencia definidos en función de la edad del paciente.

Como referencia de la configuración utilizada para adultos, el sistema contempla los siguientes intervalos:

| Medición | Rango de referencia utilizado |
|---|---:|
| Presión sistólica | 90–120 mmHg |
| Presión diastólica | 60–80 mmHg |
| Frecuencia cardíaca | 60–100 lpm |

Estos valores forman parte de la simulación académica y no sustituyen los criterios de evaluación de un profesional de salud.

## 2. Estructura SQLite

La persistencia se realiza mediante SQLite. La estructura relacional permite almacenar los datos de los pacientes, sus mediciones, la relación entre ambos y las alertas generadas por el análisis.

### Tablas principales

- **Pacientes:** almacena la información de identificación y caracterización de cada paciente.
- **Metricas:** almacena los valores fisiológicos y la fecha de registro.
- **Metricas_paciente:** relaciona cada medición con el paciente correspondiente.
- **Paciente_Metrica_actual:** conserva la referencia a la última medición registrada para cada paciente.
- **Alertas:** almacena la fecha y el nivel de cada alerta.
- **Alerta_Metrica_Paciente:** registra el detalle de la medición que originó la alerta, su valor y el rango de referencia.

### Esquema relacional simplificado

```text
Pacientes
   |
   | Documento
   |
   +------ Metricas_paciente ------ Metricas
   |                                  |
   |                                  |
   +------ Paciente_Metrica_actual ---+
   |
   +------ Alerta_Metrica_Paciente --- Metricas
                    |
                    +--- Detalle de la alerta

Alertas
   |
   +--- Registro del nivel y fecha de alerta
```

Las relaciones utilizan claves primarias y foráneas para mantener la integridad referencial. La conexión activa las restricciones de claves foráneas mediante `PRAGMA foreign_keys = ON`.

## 3. Generación y registro de alertas

El mecanismo de alertas se basa en reglas determinísticas. Una vez recibidas las mediciones, el módulo de análisis compara cada valor con su rango de referencia correspondiente y asigna uno de los siguientes estados:

- **NORMAL:** la medición se encuentra dentro del rango establecido.
- **ALERT:** la medición se encuentra fuera del rango establecido y requiere revisión.

Después de evaluar las tres mediciones, el sistema determina un estado general:

| Cantidad de mediciones fuera de rango | Estado general | Nivel de alerta |
|---:|---|---|
| 0 | `NEGATIVO` | No genera alerta. |
| 1 | `PENDIENTE` | `Pendiente` |
| 2 o más | `POSITIVO` | `Referido` |

Cuando se genera una alerta, el sistema registra la fecha, el nivel de alerta, el paciente relacionado, la medición que originó el evento, el valor recibido y su rango de referencia.

Las alertas se redactan como **situaciones que requieren evaluación profesional**, nunca como diagnósticos médicos. Los estados `PENDIENTE` y `POSITIVO` son etiquetas internas de clasificación del prototipo y no representan una confirmación clínica.

## 4. Sistema basado en reglas vs. IA predictiva

El prototipo implementa un sistema basado en reglas, en el cual las mediciones recibidas se comparan con rangos previamente establecidos. Este enfoque permite obtener resultados determinísticos, reproducibles y fáciles de explicar, debido a que cada alerta puede relacionarse directamente con una condición de validación.

En contraste, un sistema de inteligencia artificial predictiva utiliza datos de entrenamiento para identificar patrones y estimar la probabilidad de determinados eventos. Su implementación requiere conjuntos de datos suficientes, representativos y correctamente etiquetados, además de procesos de entrenamiento, validación y evaluación.

Para el alcance actual del proyecto se seleccionó un sistema basado en reglas porque permite demostrar el procesamiento, la validación, la generación de alertas y el almacenamiento de información sin atribuir al prototipo capacidades predictivas que todavía no han sido desarrolladas ni validadas.

**Limitación:** el sistema es una simulación académica y no está diseñado para diagnosticar enfermedades, recomendar tratamientos ni reemplazar la valoración de profesionales de salud. Una medición aislada de presión arterial no es suficiente para confirmar hipertensión; las guías clínicas contemplan mediciones repetidas y, según el caso, confirmación mediante monitoreo fuera del consultorio (National Institute for Health and Care Excellence [NICE], 2019).

### Referencias

National Institute for Health and Care Excellence. (2019). *Hypertension in adults: Diagnosis and management (NICE Guideline NG136).* https://www.nice.org.uk/guidance/ng136

World Health Organization. (2021). *Ethics and governance of artificial intelligence for health: WHO guidance.* https://www.who.int/publications/i/item/9789240029200