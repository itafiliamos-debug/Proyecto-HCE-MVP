"""Paquete de persistencia centralizada SQLite para la plataforma HCE."""

from src.persistencia.conexion import inicializar_bd, obtener_conexion

__all__ = ["inicializar_bd", "obtener_conexion"]