"""Funciones para registrar y reconocer pacientes en la base HCE."""

import unicodedata
import uuid

from src.persistencia.conexion import obtener_conexion


def normalizar_nombre(nombre: str) -> str:
    """Normaliza un nombre para facilitar búsquedas sin diferencias de escritura."""
    if not isinstance(nombre, str) or not nombre.strip():
        raise ValueError("El nombre del paciente es obligatorio.")

    nombre = " ".join(nombre.strip().split()).casefold()
    nombre = unicodedata.normalize("NFKD", nombre)

    return "".join(
        caracter
        for caracter in nombre
        if not unicodedata.combining(caracter)
    )


def listar_pacientes(solo_activos: bool = True) -> list[dict]:
    """Devuelve todos los pacientes registrados ordenados alfabéticamente."""
    consulta = """
        SELECT id_paciente, nombre, fecha_registro, activo
        FROM pacientes
    """
    if solo_activos:
        consulta += " WHERE activo = 1"
    consulta += " ORDER BY nombre ASC"

    with obtener_conexion() as conexion:
        registros = conexion.execute(consulta).fetchall()

    return [dict(registro) for registro in registros]


def buscar_pacientes_por_nombre(nombre: str) -> list[dict]:
    """Busca pacientes por nombre normalizado."""
    nombre_normalizado = normalizar_nombre(nombre)

    with obtener_conexion() as conexion:
        registros = conexion.execute(
            """
            SELECT id_paciente, nombre, fecha_registro, activo
            FROM pacientes
            WHERE nombre_normalizado = ?
            ORDER BY fecha_registro DESC
            """,
            (nombre_normalizado,),
        ).fetchall()

    return [dict(registro) for registro in registros]


def obtener_paciente_por_id(id_paciente: str) -> dict | None:
    """Obtiene un paciente por su identificador único."""
    with obtener_conexion() as conexion:
        registro = conexion.execute(
            """
            SELECT id_paciente, nombre, fecha_registro, activo
            FROM pacientes
            WHERE id_paciente = ?
            """,
            (id_paciente.strip(),),
        ).fetchone()

    return dict(registro) if registro else None


def registrar_paciente(nombre: str, forzar_nuevo: bool = False) -> dict:
    """Registra un paciente con un identificador único."""
    nombre_limpio = " ".join(nombre.strip().split())
    nombre_normalizado = normalizar_nombre(nombre_limpio)

    if not forzar_nuevo:
        existentes = buscar_pacientes_por_nombre(nombre_limpio)
        if existentes:
            raise ValueError(
                "Ya existe un paciente con ese nombre. "
                "Busca y verifica su identidad antes de registrarlo nuevamente."
            )

    id_paciente = f"PAC-{uuid.uuid4().hex[:10].upper()}"

    with obtener_conexion() as conexion:
        conexion.execute(
            """
            INSERT INTO pacientes (
                id_paciente,
                nombre,
                nombre_normalizado,
                fecha_registro,
                activo
            )
            VALUES (?, ?, ?, datetime('now', 'localtime'), 1)
            """,
            (id_paciente, nombre_limpio, nombre_normalizado),
        )

        registro = conexion.execute(
            """
            SELECT id_paciente, nombre, fecha_registro, activo
            FROM pacientes
            WHERE id_paciente = ?
            """,
            (id_paciente,),
        ).fetchone()

    return dict(registro)