# Matriz de confusión – simulación con 20 registros ficticios

**Responsable:** Juan

## 1. Distribución de las etiquetas de referencia

Para la simulación se plantea un conjunto de 20 registros ficticios, distribuidos de la siguiente manera:

- 15 registros con etiqueta de referencia **normal**.
- 5 registros con etiqueta de referencia **hipertensión**.

Estas etiquetas representan la clasificación asignada para el ejercicio académico. No corresponden a diagnósticos médicos reales.

## 2. Matriz de confusión

La matriz permite comparar la etiqueta de referencia con la clasificación obtenida por el algoritmo.

|  | Predicho: hipertensión | Predicho: normal |
|---|---:|---:|
| **Real: hipertensión** | VP = Pendiente de ejecución | FN = Pendiente de ejecución |
| **Real: normal** | FP = Pendiente de ejecución | VN = Pendiente de ejecución |

**Importante:** los valores de VP, FN, FP y VN deben calcularse después de ejecutar el algoritmo sobre los 20 registros y comparar sus predicciones con las etiquetas de referencia individuales. La distribución 15/5, por sí sola, no permite obtener estos cuatro valores.

Para realizar una comparación coherente, la predicción binaria debe basarse en las mediciones de presión arterial y no únicamente en el estado general de alertas, ya que este último también puede cambiar por alteraciones de frecuencia cardíaca.

## 3. Indicadores de evaluación

Una vez completada la matriz, se calculan los siguientes indicadores:

- **Sensibilidad:** proporción de registros de hipertensión correctamente identificados.

  `Sensibilidad = VP / (VP + FN)`

- **Especificidad:** proporción de registros normales correctamente identificados.

  `Especificidad = VN / (VN + FP)`

- **Precisión positiva:** proporción de predicciones de hipertensión que realmente corresponden a esa categoría.

  `Precisión positiva = VP / (VP + FP)`

- **Exactitud:** proporción total de predicciones correctas.

  `Exactitud = (VP + VN) / 20`

Los resultados deben expresarse en porcentaje. Si el denominador de alguna fórmula es cero, el indicador correspondiente debe reportarse como no calculable.

## 4. Limitaciones de evaluar con 20 registros

La evaluación presenta limitaciones importantes debido al tamaño y a la naturaleza del conjunto de datos. En primer lugar, una muestra de 20 registros es demasiado pequeña para establecer conclusiones sólidas sobre el desempeño del algoritmo. Además, los datos son sintéticos y no representan necesariamente la diversidad de condiciones fisiológicas, edades, antecedentes médicos y situaciones que pueden presentarse en una población real.

La distribución de 15 registros normales y 5 con hipertensión también genera un desbalance entre las categorías. Por esta razón, la exactitud no debe interpretarse como único indicador de desempeño. Es necesario analizar conjuntamente la sensibilidad, la especificidad y la precisión positiva.

Los resultados obtenidos únicamente permiten ilustrar el funcionamiento de la evaluación en un entorno controlado. No demuestran validez clínica, capacidad diagnóstica ni efectividad en una población real.

## 5. Importancia de evitar falsos positivos, falsos negativos y diagnósticos automatizados

En los sistemas de apoyo al seguimiento de pacientes, los falsos positivos pueden ocasionar alertas innecesarias, preocupación en los usuarios y utilización adicional de recursos de atención. Por otra parte, los falsos negativos representan un riesgo importante, debido a que pueden impedir la identificación oportuna de una medición que requiere revisión profesional. Por esta razón, la evaluación del algoritmo debe considerar tanto su capacidad para identificar situaciones potencialmente relevantes como su capacidad para evitar alertas incorrectas. Asimismo, las decisiones relacionadas con la salud no deben delegarse exclusivamente a un sistema automatizado. La Organización Mundial de la Salud (2021) destaca la importancia de preservar la autonomía humana, la transparencia y la supervisión en el uso de inteligencia artificial aplicada a la salud. En consecuencia, el prototipo debe limitarse a identificar valores fuera de los rangos configurados, generar alertas informativas y facilitar el seguimiento, dejando la interpretación clínica y cualquier diagnóstico bajo responsabilidad del personal de salud.

### Referencias

National Institute for Health and Care Excellence. (2019). *Hypertension in adults: Diagnosis and management (NICE Guideline NG136).* https://www.nice.org.uk/guidance/ng136

World Health Organization. (2021). *Ethics and governance of artificial intelligence for health: WHO guidance.* https://www.who.int/publications/i/item/9789240029200