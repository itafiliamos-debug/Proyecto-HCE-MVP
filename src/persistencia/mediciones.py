"""Funciones de persistencia para mediciones clínicas en la base HCE."""

from datetime import datetime
from src.persistencia.conexion import obtener_conexion


def registrar_medicion(
    id_registro: str,
    id_paciente: str,
    sistolica: int,
    diastolica: int,
    origen: str,
    sintomas: str | None = None,
    fecha_hora: str | None = None,
    estado_revision: str | None = None,
    observacion: str | None = None,
) -> dict:
    """Inserta una medición clínica y devuelve el registro creado con datos del paciente."""
    timestamp = fecha_hora or datetime.now().isoformat(timespec="seconds")

    with obtener_conexion() as conexion:
        conexion.execute(
            """
            INSERT INTO mediciones (
                id_registro,
                id_paciente,
                sistolica,
                diastolica,
                sintomas,
                fecha_hora,
                origen,
                estado_revision,
                observacion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                id_registro,
                id_paciente,
                int(sistolica),
                int(diastolica),
                sintomas,
                timestamp,
                origen,
                estado_revision,
                observacion,
            ),
        )

        fila = conexion.execute(
            """
            SELECT
                m.id_medicion,
                m.id_registro,
                m.id_paciente,
                COALESCE(p.nombre, 'Paciente ' || m.id_paciente) AS nombre_paciente,
                m.sistolica,
                m.diastolica,
                m.sintomas,
                m.fecha_hora,
                m.origen,
                m.estado_revision,
                m.observacion
            FROM mediciones m
            LEFT JOIN pacientes p ON p.id_paciente = m.id_paciente
            WHERE m.id_registro = ?
            """,
            (id_registro,),
        ).fetchone()

    return dict(fila)


def listar_mediciones(
    id_paciente: str | None = None,
    origen: str | None = None,
    limite: int | None = None,
) -> list[dict]:
    """Consulta mediciones ordenadas de la más reciente a la más antigua."""
    consulta = """
        SELECT
            m.id_medicion,
            m.id_registro,
            m.id_paciente,
            COALESCE(p.nombre, 'Paciente ' || m.id_paciente) AS nombre_paciente,
            m.sistolica,
            m.diastolica,
            m.sintomas,
            m.fecha_hora,
            m.origen,
            m.estado_revision,
            m.observacion
        FROM mediciones m
        LEFT JOIN pacientes p ON p.id_paciente = m.id_paciente
        WHERE 1 = 1
    """
    parametros: list = []

    if id_paciente:
        consulta += " AND m.id_paciente = ?"
        parametros.append(id_paciente)

    if origen:
        consulta += " AND m.origen = ?"
        parametros.append(origen)

    consulta += " ORDER BY m.id_medicion DESC"

    if limite is not None:
        consulta += " LIMIT ?"
        parametros.append(int(limite))

    with obtener_conexion() as conexion:
        filas = conexion.execute(consulta, parametros).fetchall()

    return [dict(fila) for fila in filas]


def actualizar_revision_medicion(
    id_medicion: int,
    estado_revision: str,
    observacion: str,
) -> None:
    """Actualiza el estado de revisión y observación tras aplicar reglas."""
    with obtener_conexion() as conexion:
        conexion.execute(
            """
            UPDATE mediciones
            SET estado_revision = ?,
                observacion = ?
            WHERE id_medicion = ?
            """,
            (estado_revision, observacion, int(id_medicion)),
        )