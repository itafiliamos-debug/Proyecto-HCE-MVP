# --- METRICS RANGES ---

AGE_RANGES = {
    "newborn": {
        "age": (0, 0.08),
        "systolic": (65, 85),
        "diastolic": (35, 55),
        "heart_rate": (100, 160),
    },
    "infant": {
        "age": (0.08, 1),
        "systolic": (72, 104),
        "diastolic": (37, 56),
        "heart_rate": (80, 140),
    },
    "toddler": {
        "age": (1, 3),
        "systolic": (86, 106),
        "diastolic": (42, 63),
        "heart_rate": (80, 130),
    },
    "preschool": {
        "age": (3, 5),
        "systolic": (89, 112),
        "diastolic": (46, 72),
        "heart_rate": (80, 110),
    },
    "school_age": {
        "age": (6, 12),
        "systolic": (97, 115),
        "diastolic": (57, 76),
        "heart_rate": (70, 100),
    },
    "adolescent": {
        "age": (13, 17),
        "systolic": (110, 131),
        "diastolic": (64, 83),
        "heart_rate": (60, 100),
    },
    "adult": {
        "age": (18, 120),
        "systolic": (90, 120),
        "diastolic": (60, 80),
        "heart_rate": (60, 100),
    }
}

DATA_LIMITS = {
    "systolic": (40, 250),
    "diastolic": (20, 150),
    "heart_rate": (20, 250),
}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------


def get_age_range(age):
    "Returns group_name, (Age_values)"

    for group_name, values in AGE_RANGES.items():

        minimum, maximum = values["age"]

        if minimum <= age < maximum:
            return group_name, values

    raise ValueError(
        "No reference range available for this age."
    )


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

def check_data_limits(value, metric_name):

    if metric_name not in DATA_LIMITS:
        raise ValueError(
            f"Unknown metric: {metric_name}"
        )

    minimum, maximum = DATA_LIMITS[metric_name]

    if not minimum <= value <= maximum:
        raise ValueError(
            f"{metric_name}: value is outside plausible "
            f"data limits ({minimum}-{maximum})."
        )


# --------------------------------------------------
# ID GENERATION
# --------------------------------------------------

def generate_id(cursor, table_name, prefix=None):

    allowed_tables = {
        "Metricas": "M",
        "Alertas": "A"
    }

    if table_name not in allowed_tables:
        raise ValueError(f"Unknown table: {table_name}")

    prefix = prefix or allowed_tables[table_name]

    cursor.execute(
        f"SELECT COALESCE(MAX(ID), 0) + 1 FROM {table_name}"
    )

    next_id = cursor.fetchone()[0]

    return f"{prefix}{next_id:03d}"
