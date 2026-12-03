import sqlite3
from datetime import datetime

from db_builder import conn, cursor   # Import db access and checks if DB is already created

def get_patient(patient_id):

    cursor.execute("""
        SELECT Documento, Nombre, Edad, Telefono, Correo,
               PesoKG, Sexo, Embarazo_actual
        FROM Pacientes
        WHERE Documento = ?
    """, (patient_id,))

    patient = cursor.fetchone()

    if patient is None:
        print(f"El paciente {patient_id} no existe.")
        return None

    return {
        "documento": patient[0],
        "nombre": patient[1],
        "edad": patient[2],
        "telefono": patient[3],
        "correo": patient[4],
        "peso": patient[5],
        "sexo": patient[6],
        "embarazo": patient[7]
    }

def add_patient(patient_data):

    try:
        cursor.execute("""
            INSERT INTO Pacientes
            (Documento, Nombre, Edad, Telefono, Correo,
             PesoKG, Sexo, Embarazo_actual)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            patient_data["documento"],
            patient_data["nombre"],
            patient_data["edad"],
            patient_data["telefono"],
            patient_data["correo"],
            patient_data["peso"],
            patient_data["sexo"],
            patient_data["embarazo"]
        ))

        conn.commit()
        return patient_data["documento"]

    except sqlite3.IntegrityError as error:
        conn.rollback()
        print(f"No fue posible registrar el paciente: {error}")
        return False


def add_patient_metrics(patient_id, metrics, alerts=None):

    # 1. Buscar paciente
    patient = get_patient(patient_id)

    if patient is None:
        print("No se pueden registrar métricas: paciente inexistente.")
        return False

    if alerts is None:
        alerts = []

    try:
        with conn:

            # 2. Convertir fecha
            date = metrics["date_time"]

            if isinstance(date, datetime):
                formatted_date = date.strftime("%Y-%m-%d %H:%M:%S")
            else:
                formatted_date = datetime.strptime(
                    date, "%d/%m/%Y %H:%M"
                ).strftime("%Y-%m-%d %H:%M:%S")

            # 3. Insertar métricas
            cursor.execute("""
                INSERT INTO Metricas
                (Fecha, Presion_arterial_mmHg,
                Presion_Sistolica_mmHg,
                Frecuencia_cardiaca_lpm)
                VALUES (?, ?, ?, ?)
            """, (
                formatted_date,
                metrics["diastolic"],
                metrics["systolic"],
                metrics["heart_rate"]
            ))

            metric_id = cursor.lastrowid

            # 4. Relacionar métrica con paciente
            cursor.execute("""
                INSERT INTO Metricas_paciente
                (ID, Documento)
                VALUES (?, ?)
            """, (metric_id, patient_id))

            # 5. Actualizar última métrica del paciente
            cursor.execute("""
                INSERT INTO Paciente_Metrica_actual
                (Documento, ID_ultima_metrica)
                VALUES (?, ?)
                ON CONFLICT(Documento)
                DO UPDATE SET
                    ID_ultima_metrica = excluded.ID_ultima_metrica
            """, (patient_id, metric_id))

            # 6. Registrar alertas
            for alert in alerts:

                level = alert["level"]

                if level not in ("Pendiente", "Referido"):
                    raise ValueError(
                        f"Nivel de alerta no permitido: {level}"
                    )

                # Insertar alerta principal
                cursor.execute("""
                    INSERT INTO Alertas
                    (Fecha_hora, Nivel_Alerta)
                    VALUES (?, ?)
                """, (formatted_date, level))

                alert_id = cursor.lastrowid

                # Insertar detalle de la alerta
                cursor.execute("""
                    INSERT INTO Alerta_Metrica_Paciente
                    (MetricaID, PacienteID, Metrica, Valor, Rango_Referencia)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    metric_id,
                    patient_id,
                    alert["metric"],
                    alert["value"],
                    alert["reference_range"]
                ))

        print(f"Métrica {metric_id} registrada correctamente.")
        print(f"Paciente: {patient['nombre']}")
        print(f"Alertas registradas: {len(alerts)}")

        return metric_id

    except (sqlite3.Error, ValueError, KeyError) as error:
        print(f"Error al registrar información: {error}")
        return False