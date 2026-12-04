"""Script de carga inicial de los 20 pacientes base en data/hce.db.

Ejecución desde la raíz del proyecto:
    python -m src.persistencia.semilla
"""

from src.persistencia.conexion import inicializar_bd, obtener_conexion
from src.persistencia.pacientes import normalizar_nombre
from src.persistencia.usuarios import asegurar_usuarios_iniciales

PACIENTES_INICIALES = [
    ("PAC-001", "María Fernanda Gómez"),
    ("PAC-002", "Carlos Andrés Rodríguez"),
    ("PAC-003", "Laura Sofía Martínez"),
    ("PAC-004", "Juan Sebastián López"),
    ("PAC-005", "Ana María Hernández"),
    ("PAC-006", "Diego Alejandro Ramírez"),
    ("PAC-007", "Valentina Torres Castro"),
    ("PAC-008", "Andrés Felipe Morales"),
    ("PAC-009", "Camila Andrea Vargas"),
    ("PAC-010", "Jorge Enrique Sánchez"),
    ("PAC-011", "Paula Andrea Díaz"),
    ("PAC-012", "Luis Eduardo Moreno"),
    ("PAC-013", "Natalia Rojas Jiménez"),
    ("PAC-014", "Ricardo Alberto Ruiz"),
    ("PAC-015", "Diana Carolina Ortiz"),
    ("PAC-016", "Oscar Javier Mendoza"),
    ("PAC-017", "Julieth Tatiana Silva"),
    ("PAC-018", "Héctor Fabio Navarro"),
    ("PAC-019", "Daniela Alejandra Reyes"),
    ("PAC-020", "Mauricio Esteban Pardo"),
]


def cargar_pacientes_iniciales() -> int:
    """Inicializa la BD e inserta los 20 pacientes si aún no existen."""
    inicializar_bd()
    insertados = 0

    with obtener_conexion() as conexion:
        for id_paciente, nombre in PACIENTES_INICIALES:
            cursor = conexion.execute(
                """
                INSERT OR IGNORE INTO pacientes (
                    id_paciente,
                    nombre,
                    nombre_normalizado,
                    fecha_registro,
                    activo
                )
                VALUES (?, ?, ?, datetime('now', 'localtime'), 1)
                """,
                (id_paciente, nombre, normalizar_nombre(nombre)),
            )
            insertados += cursor.rowcount

    return insertados


if __name__ == "__main__":
    nuevos_pac = cargar_pacientes_iniciales()
    nuevos_usr = asegurar_usuarios_iniciales()
    print(
        f"Base de datos lista. Pacientes nuevos: {nuevos_pac} (total base: 20) | "
        f"Usuarios nuevos encriptados: {nuevos_usr} (total base: 3)."
    )