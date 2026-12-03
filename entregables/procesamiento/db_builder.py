import sqlite3
from datetime import datetime

conn = sqlite3.connect('entregables/procesamiento/dataBase.db')
cursor = conn.cursor()

def create_tables():    # Checks is Db an tables are created
    queries = ["""
    CREATE TABLE IF NOT EXISTS Pacientes (
    Documento TEXT PRIMARY KEY,
    Nombre VARCHAR(100),
    Edad INTEGER,
    Telefono INTEGER,
    Correo VARCHAR(100),
    PesoKG REAL,
    Sexo TEXT CHECK (Sexo IN ('Male', 'Female')),
    Embarazo_actual BOOLEAN
    );""",

    """
    CREATE TABLE IF NOT EXISTS Paciente_Metrica_actual (
    Documento TEXT PRIMARY KEY,
    ID_ultima_metrica INTEGER,
    FOREIGN KEY (Documento) REFERENCES Pacientes(Documento),
    FOREIGN KEY (ID_ultima_metrica) REFERENCES Metricas(ID)
    );""",

    """CREATE TABLE IF NOT EXISTS Metricas (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Fecha DATETIME,
    Presion_arterial_mmHg INTEGER,
    Presion_Sistolica_mmHg INTEGER,
    Frecuencia_cardiaca_lpm INTEGER
    );""",

    """CREATE TABLE IF NOT EXISTS Metricas_paciente (
    ID INTEGER,
    Documento TEXT,
    PRIMARY KEY (ID, Documento),
    FOREIGN KEY (ID) REFERENCES Metricas(ID),
    FOREIGN KEY (Documento) REFERENCES Pacientes(Documento)
    );""",

    """CREATE TABLE IF NOT EXISTS Alertas (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Fecha_hora DATETIME,
    Nivel_Alerta TEXT CHECK (Nivel_Alerta IN ('Pendiente', 'Referido'))
    );""",

    """CREATE TABLE IF NOT EXISTS Alerta_Metrica_Paciente (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,
    MetricaID INTEGER,
    PacienteID TEXT,
    Metrica VARCHAR(50),
    Valor INTEGER,
    Rango_Referencia VARCHAR(50),
    FOREIGN KEY (MetricaID) REFERENCES Metricas(ID),
    FOREIGN KEY (PacienteID) REFERENCES Pacientes(Documento)
    );""" 
    ]

    for query in queries:
        cursor.execute(query)

def add_test_data():

    # -----------------------------------------
    # ------------ Patients -------------------
    # -----------------------------------------

    # Documento, Nombre, Edad, Telefono, Correo

    patients = [
    ('P001', 'Ana Torres', 20, '000-000-0001', 'ana.torres@example.com', 58.5, 'Female', False),
    ('P002', 'Carlos Méndez', 50, '000-000-0002', 'carlos.mendez@example.com', 82.0, 'Male', False),
    ('P003', 'Luz Ramírez', 25, '000-000-0003', 'luz.ramirez@example.com', 62.3, 'Female', True),
    ('P004', 'Jorge Castillo', 31, '000-000-0004', 'jorge.castillo@example.com', 76.5, 'Male', False),
    ('P005', 'Marta Rojas', 28, '000-000-0005', 'marta.rojas@example.com', 65.0, 'Female', False),
    ('P006', 'Pedro Vargas', 21, '000-000-0006', 'pedro.vargas@example.com', 70.2, 'Male', False),
    ('P007', 'Sofía Herrera', 34, '000-000-0007', 'sofia.herrera@example.com', 60.8, 'Female', True),
    ('P008', 'Luis Moreno', 78, '000-000-0008', 'luis.moreno@example.com', 68.0, 'Male', False),
    ('P009', 'Elena Castro', 21, '000-000-0009', 'elena.castro@example.com', 55.4, 'Female', False),
    ('P0010', 'Miguel Ortiz', 26, '000-000-0010', 'miguel.ortiz@example.com', 79.3, 'Male', False),
    ('P0011', 'Rosa Jiménez', 36, '000-000-0011', 'rosa.jimenez@example.com', 67.2, 'Female', False),
    ('P0012', 'Andrés Silva', 35, '000-000-0012', 'andres.silva@example.com', 84.5, 'Male', False),
    ('P0013', 'Claudia Reyes', 27, '000-000-0013', 'claudia.reyes@example.com', 59.7, 'Female', True),
    ('P0014', 'Fernando León', 50, '000-000-0014', 'fernando.leon@example.com', 88.0, 'Male', False),
    ('P0015', 'Patricia Gómez', 40, '000-000-0015', 'patricia.gomez@example.com', 71.5, 'Female', False),
    ('P0016', 'Ricardo Díaz', 34, '000-000-0016', 'ricardo.diaz@example.com', 77.8, 'Male', False),
    ('P0017', 'Carmen López', 35, '000-000-0017', 'carmen.lopez@example.com', 63.4, 'Female', True),
    ('P0018', 'Óscar Peña', 28, '000-000-0018', 'oscar.pena@example.com', 73.6, 'Male', False),
    ('P0019', 'Beatriz Ruiz', 34, '000-000-0019', 'beatriz.ruiz@example.com', 66.1, 'Female', False),
    ('P0020', 'Daniel Navarro', 29, '000-000-0020', 'daniel.navarro@example.com', 81.2, 'Male', False)
]

    # Insert patients data in DB
    cursor.executemany("""
        INSERT OR IGNORE INTO Pacientes
        (Documento, Nombre, Edad, Telefono, Correo, PesoKG, Sexo, Embarazo_actual)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, patients)

    # -----------------------------------------
    # ------------ Metrics --------------------
    # -----------------------------------------

    # ID_Paciente, Fecha, Sistólica, Diastólica, Frecuencia cardíaca

    metrics = [
        ('P001', '20/10/2026 08:00', 118, 76, 72),
        ('P002', '20/10/2026 08:05', 145, 92, 88),
        ('P003', '20/10/2026 08:10', 158, 98, 96),
        ('P004', '20/10/2026 08:15', 122, 80, 75),
        ('P005', '20/10/2026 08:20', 130, 84, 82),
        ('P006', '20/10/2026 08:25', 142, 90, 91),
        ('P007', '20/10/2026 08:30', 110, 70, 68),
        ('P008', '20/10/2026 08:35', 125, 82, 78),
        ('P009', '20/10/2026 08:40', 135, 86, 85),
        ('P010', '20/10/2026 08:45', 116, 74, 70),
        ('P011', '20/10/2026 08:50', 150, 95, 98),
        ('P012', '20/10/2026 08:55', 165, 102, 102),
        ('P013', '20/10/2026 09:00', 128, 82, 80),
        ('P014', '20/10/2026 09:05', 120, 78, 74),
        ('P015', '20/10/2026 09:10', 139, 88, 89),
        ('P016', '20/10/2026 09:15', 112, 72, 69),
        ('P017', '20/10/2026 09:20', 126, 80, 77),
        ('P018', '20/10/2026 09:25', 148, 94, 94),
        ('P019', '20/10/2026 09:30', 119, 76, 73),
        ('P020', '20/10/2026 09:35', 144, 89, 87)
    ]

    metric_records = []
    patient_metric_records = []
    latest_metrics = []

    for metric_id, metric in enumerate(metrics, start=1):

        patient_id, date, systolic, diastolic, heart_rate = metric

        # Convert to datetime SQlite format
        formatted_date = datetime.strptime(
            date, '%d/%m/%Y %H:%M'
        ).strftime('%Y-%m-%d %H:%M:%S')

        # Metrics registers
        metric_records.append((
            metric_id,
            formatted_date,
            diastolic,
            systolic,
            heart_rate
        ))

        # Relation from metrics to patients
        patient_metric_records.append((
            metric_id,
            patient_id
        ))

        # Record last metric
        latest_metrics.append((
            patient_id,
            metric_id
        ))

        # Insert metrics data
        cursor.executemany("""
        INSERT OR IGNORE INTO Metricas
        (ID, Fecha, Presion_arterial_mmHg,
        Presion_Sistolica_mmHg, Frecuencia_cardiaca_lpm)
        VALUES (?, ?, ?, ?, ?)
        """, metric_records)

        # Insertar relaciones entre pacientes y métricas
        cursor.executemany("""
            INSERT OR IGNORE INTO Metricas_paciente
            (ID, Documento)
            VALUES (?, ?)
        """, patient_metric_records)


        # Update last recorded metric
        cursor.executemany("""
        INSERT INTO Paciente_Metrica_actual
        (Documento, ID_ultima_metrica)
        VALUES (?, ?)
        ON CONFLICT(Documento)
        DO UPDATE SET ID_ultima_metrica = excluded.ID_ultima_metrica
        """, latest_metrics)

        conn.commit()

        print("Datos de prueba insertados correctamente.")

create_tables()
add_test_data()