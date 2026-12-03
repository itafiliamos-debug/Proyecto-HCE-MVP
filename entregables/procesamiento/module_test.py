
from user_interact import patient

# Create patient object
current_patient = patient("P001")

# Set measurements
current_patient.set_metrics([
    145,    # Systolic pressure
    92,     # Diastolic pressure
    88,     # Heart rate
])

# Analyze and save information
metric_id = current_patient.set_metrics_analytics()

print("Patient:", current_patient.get_patient_info())
print("General status:", current_patient.get_general_status())
print("Analysis:", current_patient.get_metrics_results())
print("Alerts:", current_patient.get_alerts())
