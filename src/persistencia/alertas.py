"""Funciones de persistencia para alertas clínicas en la base HCE."""

from datetime import datetime
from src.persistencia.conexion import obtener_conexion


def registrar_alerta(
    id_medicion: int,
    id_paciente: str,
    nivel: str,
    motivo: str,
    estado: str = "ATENDIDA",
) -> dict:
    """Crea o actualiza una alerta vinculada a una medición en la base HCE."""
    with obtener_conexion() as conexion:
        existente = conexion.execute(
            """
            SELECT id_alerta, id_medicion, id_paciente, nivel, motivo, estado, fecha_generacion
            FROM alertas
            WHERE id_medicion = ?
            """,
            (int(id_medicion),),
        ).fetchone()

        if existente:
            conexion.execute(
                """
                UPDATE alertas
                SET nivel = ?, motivo = ?, estado = ?
                WHERE id_medicion = ?
                """,
                (nivel, motivo, estado, int(id_medicion)),
            )
            fila = conexion.execute(
                """
                SELECT id_alerta, id_medicion, id_paciente, nivel, motivo, estado, fecha_generacion
                FROM alertas
                WHERE id_medicion = ?
                """,
                (int(id_medicion),),
            ).fetchone()
            return dict(fila)

        fecha_generacion = datetime.now().isoformat(timespec="seconds")
        cursor = conexion.execute(
            """
            INSERT INTO alertas (
                id_medicion,
                id_paciente,
                nivel,
                motivo,
                estado,
                fecha_generacion
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                int(id_medicion),
                id_paciente,
                nivel,
                motivo,
                estado,
                fecha_generacion,
            ),
        )

        fila = conexion.execute(
            """
            SELECT id_alerta, id_medicion, id_paciente, nivel, motivo, estado, fecha_generacion
            FROM alertas
            WHERE id_alerta = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    return dict(fila)


def listar_alertas(estado: str | None = None) -> list[dict]:
    """Lista las alertas clínicas con información del paciente y la medición."""
    consulta = """
        SELECT
            a.id_alerta,
            a.id_medicion,
            a.id_paciente,
            p.nombre AS nombre_paciente,
            m.sistolica,
            m.diastolica,
            m.sintomas,
            m.origen,
            a.nivel,
            a.motivo,
            a.estado,
            a.fecha_generacion
        FROM alertas a
        JOIN pacientes p ON p.id_paciente = a.id_paciente
        JOIN mediciones m ON m.id_medicion = a.id_medicion
        WHERE 1 = 1
    """
    parametros: list = []

    if estado:
        consulta += " AND a.estado = ?"
        parametros.append(estado)

    consulta += " ORDER BY a.id_alerta DESC"

    with obtener_conexion() as conexion:
        filas = conexion.execute(consulta, parametros).fetchall()

    return [dict(fila) for fila in filas]