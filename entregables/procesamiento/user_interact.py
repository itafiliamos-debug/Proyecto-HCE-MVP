
# --------------------------------------------------
# USER INTERACTION
# --------------------------------------------------

from datetime import datetime

import db_manager
import metrics_data as data
import metrics_analytics as analytics


class patient:

    def __init__(self, ID: str, test=False):

        self.__ID = ID
        self.__name = None
        self.__age = 0
        self.__email = None
        self.__phone = None
        self.__weight = None
        self.__sex = None
        self.__pregnancy = None

        self.__metrics = {}
        self.__alerts = []
        self.__results = []
        self.__general_status = None

        self.__test = test

        self.__create_patient()

    # --------------------------------------------------
    # PATIENT INFORMATION
    # --------------------------------------------------

    def __create_patient(self):

        patient_data = db_manager.get_patient(self.__ID)

        if patient_data is None:
            raise ValueError(
                f"Patient {self.__ID} does not exist in the database."
            )

        self.__name = patient_data["nombre"]
        self.__age = patient_data["edad"]
        self.__phone = patient_data["telefono"]
        self.__email = patient_data["correo"]
        self.__weight = patient_data["peso"]
        self.__sex = patient_data["sexo"]
        self.__pregnancy = patient_data["embarazo"]

    # --------------------------------------------------
    # SET METRICS
    # --------------------------------------------------

    def set_metrics(self, metrics: list):

        """
        Metrics format:
        [
            systolic,
            diastolic,
            heart_rate,
        ]
        """

        if len(metrics) != 3:
            raise ValueError(
                "Six metric values are required."
            )

        self.__metrics = {
            "systolic": metrics[0],
            "diastolic": metrics[1],
            "heart_rate": metrics[2],
        }

    # --------------------------------------------------
    # METRICS VALIDATION AND ANALYSIS
    # --------------------------------------------------

    def set_metrics_analytics(self):

        if not self.__metrics:
            raise ValueError(
                "No metrics have been provided."
            )

        # Validate metric values
        for metric_name, value in self.__metrics.items():

            data.check_data_limits(value, metric_name)

        # Analyze metrics according to patient's age
        self.__results, self.__general_status = (
            analytics.analyze_metrics(
                self.__metrics,
                self.__age
            )
        )

        # Generate alerts
        self.__alerts = analytics.generate_alerts(
            self.__results,
            self.__general_status
        )

        # Test mode: analyze without saving
        if self.__test:
            return self.__general_status

        # Prepare data for database storage
        metrics_to_save = {
            **self.__metrics,
            "date_time": datetime.now()
        }

        # Save metrics and alerts in SQLite
        metric_id = db_manager.add_patient_metrics(
            self.__ID,
            metrics_to_save,
            self.__alerts
        )

        return metric_id

    # --------------------------------------------------
    # GETTERS
    # --------------------------------------------------

    def get_patient_info(self):

        return {
            "ID": self.__ID,
            "name": self.__name,
            "age": self.__age,
            "phone": self.__phone,
            "email": self.__email,
            "weight": self.__weight,
            "sex": self.__sex,
            "pregnancy": self.__pregnancy
        }

    def get_metrics_results(self):
        return self.__results

    def get_alerts(self):
        return self.__alerts

    def get_general_status(self):
        return self.__general_status
