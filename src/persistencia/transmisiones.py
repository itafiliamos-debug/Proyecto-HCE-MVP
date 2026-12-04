"""Funciones de persistencia para transmisiones IoT LoRa en la base HCE."""

from src.persistencia.conexion import obtener_conexion


def registrar_transmision(
    id_paquete: str,
    id_ejecucion: str,
    id_paciente: str,
    estado: str,
    timestamp_envio: str,
    timestamp_recepcion: str | None = None,
    latencia_ms: float | None = None,
    detalle_error: str | None = None,
) -> None:
    """Guarda el evento de transmisión de un paquete LoRa."""
    with obtener_conexion() as conexion:
        conexion.execute(
            """
            INSERT OR IGNORE INTO transmisiones (
                id_paquete,
                id_ejecucion,
                id_paciente,
                estado,
                timestamp_envio,
                timestamp_recepcion,
                latencia_ms,
                detalle_error
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                id_paquete,
                id_ejecucion,
                id_paciente,
                estado,
                timestamp_envio,
                timestamp_recepcion,
                latencia_ms,
                detalle_error,
            ),
        )


def listar_transmisiones(
    id_ejecucion: str | None = None,
    solo_recibidos: bool = False,
) -> list[dict]:
    """Consulta las transmisiones registradas con signos vitales y nombre del paciente."""
    consulta = """
        SELECT
            t.id_transmision,
            t.id_paquete,
            t.id_ejecucion,
            t.id_paciente,
            p.nombre AS nombre_paciente,
            t.estado,
            t.timestamp_envio,
            t.timestamp_recepcion,
            t.latencia_ms,
            t.detalle_error,
            m.sistolica,
            m.diastolica
        FROM transmisiones t
        JOIN pacientes p ON p.id_paciente = t.id_paciente
        LEFT JOIN mediciones m ON m.id_registro = t.id_paquete
        WHERE 1 = 1
    """
    parametros: list = []

    if id_ejecucion:
        consulta += " AND t.id_ejecucion = ?"
        parametros.append(id_ejecucion)

    if solo_recibidos:
        consulta += " AND t.estado = 'RECIBIDO'"

    consulta += " ORDER BY t.id_transmision DESC"

    with obtener_conexion() as conexion:
        filas = conexion.execute(consulta, parametros).fetchall()

    return [dict(fila) for fila in filas]