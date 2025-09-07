# predictor/urls.py
from django.urls import path
from .views import predict, insert_patient_data, train, PredictionView

urlpatterns = [
    # New POST endpoint (no path param)
    path("prediction/", PredictionView.as_view(), name="prediction"),

    # Existing GET endpoint with <str:symptoms> in path
    path("prediction/<str:symptoms>/", predict, name="predict"),

    path("insertpd/", insert_patient_data, name="insert-patient-data"),
    path("train/", train, name="train"),
]
