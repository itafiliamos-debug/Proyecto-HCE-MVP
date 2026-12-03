from metrics_data import get_age_range


# --------------------------------------------------
# METRICS ANALYSIS
# --------------------------------------------------

def analyze_metrics(data, age):

    age_group, reference = get_age_range(age)

    metrics = {
        "systolic_pressure": (
            data["systolic"], reference["systolic"]
        ),
        "diastolic_pressure": (
            data["diastolic"], reference["diastolic"]
        ),
        "heart_rate": (
            data["heart_rate"], reference["heart_rate"]
        )
    }

    results = []

    for metric_name, (value, reference_range) in metrics.items():

        minimum, maximum = reference_range
        out_of_range = not minimum <= value <= maximum

        results.append({
            "metric_name": metric_name,
            "value": value,
            "reference_range": f"{minimum}-{maximum}",
            "status": "ALERT" if out_of_range else "NORMAL"
        })

    alert_count = sum(
        result["status"] == "ALERT"
        for result in results
    )

    if alert_count == 0:
        general_status = "NEGATIVO"

    elif alert_count == 1:
        general_status = "PENDIENTE"

    else:
        general_status = "POSITIVO"

    return results, general_status


# --------------------------------------------------
# ALERT GENERATION
# --------------------------------------------------

def generate_alerts(results, general_status):

    alerts = []

    # Adaptar el estado general a los valores permitidos
    # por el CHECK de la tabla Alertas en SQLite.

    if general_status == "PENDIENTE":
        alert_level = "Pendiente"

    elif general_status == "POSITIVO":
        alert_level = "Referido"

    else:
        return alerts

    for result in results:

        if result["status"] != "ALERT":
            continue

        alert = {
            "metric": result["metric_name"],
            "value": result["value"],
            "reference_range": result["reference_range"],
            "level": alert_level
        }

        alerts.append(alert)

    return alerts
