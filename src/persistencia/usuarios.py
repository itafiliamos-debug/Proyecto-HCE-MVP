"""Gestión segura de usuarios y autenticación en SQLite (PBKDF2-HMAC-SHA256)."""

import hashlib
import hmac
import os
import uuid
from datetime import datetime

from src.persistencia.conexion import obtener_conexion

ITERACIONES_PBKDF2 = 310_000
ROLES_VALIDOS = ("Administración", "Medicina", "Enfermería", "Soporte Técnico IoT")

USUARIOS_INICIALES = [
    ("medico@hce.edu.co", "Dr. Andrés Martínez", "Medicina", "123456"),
    ("enfermeria@hce.edu.co", "Enf. Laura Gómez", "Enfermería", "123456"),
    ("admin@hce.edu.co", "Coordinación HCE", "Administración", "123456"),
]


def _generar_hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    """Deriva un hash PBKDF2-HMAC-SHA256 con sal aleatoria de 16 bytes."""
    if not isinstance(password, str) or len(password) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")

    salt_bytes = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        ITERACIONES_PBKDF2,
    )
    return dk.hex(), salt_bytes.hex()


def _verificar_password(password: str, password_hash: str, salt_hex: str) -> bool:
    """Verifica la contraseña en tiempo constante para evitar ataques de temporización."""
    hash_calculado, _ = _generar_hash_password(password, salt_hex=salt_hex)
    return hmac.compare_digest(hash_calculado, password_hash)


def registrar_usuario(
    correo: str,
    nombre: str,
    rol: str,
    password: str,
) -> dict:
    """Crea un nuevo usuario con contraseña encriptada (hash + sal) en SQLite."""
    correo_limpio = correo.strip().lower()
    nombre_limpio = " ".join(nombre.strip().split())

    if "@" not in correo_limpio or "." not in correo_limpio:
        raise ValueError("Ingresa un correo electrónico válido.")
    if not nombre_limpio:
        raise ValueError("El nombre completo es obligatorio.")
    if rol not in ROLES_VALIDOS:
        raise ValueError(f"Perfil no válido. Debe ser uno de: {', '.join(ROLES_VALIDOS)}.")

    password_hash, salt_hex = _generar_hash_password(password)
    id_usuario = f"USR-{uuid.uuid4().hex[:8].upper()}"
    fecha_creacion = datetime.now().isoformat(timespec="seconds")

    with obtener_conexion() as conexion:
        existe = conexion.execute(
            "SELECT 1 FROM usuarios WHERE correo = ?",
            (correo_limpio,),
        ).fetchone()
        if existe:
            raise ValueError("Ya existe un usuario registrado con ese correo electrónico.")

        conexion.execute(
            """
            INSERT INTO usuarios (
                id_usuario,
                correo,
                nombre,
                rol,
                password_hash,
                salt,
                fecha_creacion,
                activo
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                id_usuario,
                correo_limpio,
                nombre_limpio,
                rol,
                password_hash,
                salt_hex,
                fecha_creacion,
            ),
        )

    return {
        "id_usuario": id_usuario,
        "correo": correo_limpio,
        "nombre": nombre_limpio,
        "rol": rol,
        "fecha_creacion": fecha_creacion,
        "activo": 1,
    }


def autenticar_usuario(correo: str, password: str) -> dict | None:
    """Valida credenciales contra SQLite y actualiza el último acceso si son correctas."""
    correo_limpio = correo.strip().lower()
    if not correo_limpio or not password:
        return None

    with obtener_conexion() as conexion:
        fila = conexion.execute(
            """
            SELECT id_usuario, correo, nombre, rol, password_hash, salt, activo
            FROM usuarios
            WHERE correo = ?
            """,
            (correo_limpio,),
        ).fetchone()

        if not fila or int(fila["activo"]) != 1:
            return None

        try:
            es_valida = _verificar_password(
                password,
                fila["password_hash"],
                fila["salt"],
            )
        except ValueError:
            return None

        if not es_valida:
            return None

        ahora = datetime.now().isoformat(timespec="seconds")
        conexion.execute(
            "UPDATE usuarios SET ultimo_acceso = ? WHERE id_usuario = ?",
            (ahora, fila["id_usuario"]),
        )

    return {
        "id_usuario": fila["id_usuario"],
        "correo": fila["correo"],
        "nombre": fila["nombre"],
        "rol": fila["rol"],
        "ultimo_acceso": ahora,
    }


def listar_usuarios() -> list[dict]:
    """Devuelve los usuarios registrados sin exponer hashes ni sales."""
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            """
            SELECT
                id_usuario,
                correo,
                nombre,
                rol,
                fecha_creacion,
                ultimo_acceso,
                activo
            FROM usuarios
            ORDER BY fecha_creacion ASC
            """
        ).fetchall()

    return [dict(fila) for fila in filas]


def asegurar_usuarios_iniciales() -> int:
    """Inserta los 3 usuarios base con contraseña encriptada si aún no existen."""
    insertados = 0
    for correo, nombre, rol, clave in USUARIOS_INICIALES:
        with obtener_conexion() as conexion:
            existe = conexion.execute(
                "SELECT 1 FROM usuarios WHERE correo = ?",
                (correo,),
            ).fetchone()
        if not existe:
            registrar_usuario(correo=correo, nombre=nombre, rol=rol, password=clave)
            insertados += 1
    return insertados