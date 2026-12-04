
"""Conexión e inicialización de la base de datos central HCE."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "hce.db"


@contextmanager
def obtener_conexion():
    """Abre una conexión SQLite y garantiza su cierre."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conexion = sqlite3.connect(DB_PATH, timeout=30)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")

    try:
        yield conexion
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def inicializar_bd():
    """Crea las tablas y relaciones de la plataforma HCE."""

    with obtener_conexion() as conexion:

        conexion.executescript("""
            CREATE TABLE IF NOT EXISTS pacientes (
                id_paciente TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                nombre_normalizado TEXT NOT NULL,
                fecha_registro TEXT NOT NULL,
                activo INTEGER NOT NULL DEFAULT 1
            );

            CREATE INDEX IF NOT EXISTS idx_pacientes_nombre
            ON pacientes(nombre_normalizado);

            CREATE TABLE IF NOT EXISTS mediciones (
                id_medicion INTEGER PRIMARY KEY AUTOINCREMENT,
                id_registro TEXT NOT NULL UNIQUE,
                id_paciente TEXT NOT NULL,
                sistolica INTEGER NOT NULL,
                diastolica INTEGER NOT NULL,
                sintomas TEXT,
                fecha_hora TEXT NOT NULL,
                origen TEXT NOT NULL,
                estado_revision TEXT,
                observacion TEXT,

                FOREIGN KEY (id_paciente)
                REFERENCES pacientes(id_paciente)
            );

            CREATE INDEX IF NOT EXISTS idx_mediciones_paciente
            ON mediciones(id_paciente);

            CREATE INDEX IF NOT EXISTS idx_mediciones_fecha
            ON mediciones(fecha_hora);

            CREATE TABLE IF NOT EXISTS transmisiones (
                id_transmision INTEGER PRIMARY KEY AUTOINCREMENT,
                id_paquete TEXT NOT NULL UNIQUE,
                id_ejecucion TEXT NOT NULL,
                id_paciente TEXT NOT NULL,
                estado TEXT NOT NULL,
                timestamp_envio TEXT NOT NULL,
                timestamp_recepcion TEXT,
                latencia_ms REAL,
                detalle_error TEXT,

                FOREIGN KEY (id_paciente)
                REFERENCES pacientes(id_paciente)
            );

            CREATE TABLE IF NOT EXISTS alertas (
                id_alerta INTEGER PRIMARY KEY AUTOINCREMENT,
                id_medicion INTEGER NOT NULL,
                id_paciente TEXT NOT NULL,
                nivel TEXT NOT NULL,
                motivo TEXT NOT NULL,
                estado TEXT NOT NULL DEFAULT 'PENDIENTE',
                fecha_generacion TEXT NOT NULL,

                FOREIGN KEY (id_medicion)
                REFERENCES mediciones(id_medicion),

                FOREIGN KEY (id_paciente)
                REFERENCES pacientes(id_paciente)
            );

            CREATE INDEX IF NOT EXISTS idx_alertas_paciente
            ON alertas(id_paciente);

            CREATE INDEX IF NOT EXISTS idx_alertas_estado
            ON alertas(estado);

            CREATE TABLE IF NOT EXISTS usuarios (
                id_usuario TEXT PRIMARY KEY,
                correo TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                rol TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                fecha_creacion TEXT NOT NULL,
                ultimo_acceso TEXT,
                activo INTEGER NOT NULL DEFAULT 1
            );

            CREATE INDEX IF NOT EXISTS idx_usuarios_correo
            ON usuarios(correo);
        """)