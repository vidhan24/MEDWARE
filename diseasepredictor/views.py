# predictor/views.py

import os
import csv
import pickle

from django.shortcuts import render
from django.db import transaction

import numpy as np
import pandas as pd

from imblearn.over_sampling import RandomOverSampler
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from accounts.models import SymptomsDiseases, Predicted_Diseases
from accounts.serializers import PredictionSerializer

BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
TRAINING_CSV = os.path.join(BASE_DIR, "Training.csv")


# ---------------- Insert Training Data into Database ---------------- #
def insert_patient_data(request):
    """
    Insert rows from Training.csv into SymptomsDiseases model.
    Expects Training.csv where last column is prognosis and others are integer symptom flags.
    """
    data_path = TRAINING_CSV
    with open(data_path, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader)  # skip header row
        with transaction.atomic():
            for row in reader:
                symptom_values = [int(value) for value in row[:-1]]
                prognosis = row[-1]

                field_names = [
                    field.name for field in SymptomsDiseases._meta.get_fields()
                    if field.name not in ("id", "prognosis")
                ]
                field_values = dict(zip(field_names, symptom_values))

                SymptomsDiseases.objects.create(prognosis=prognosis, **field_values)
    return render(request, "index.html")


# ---------------- Scale Dataset ---------------- #
def scale_dataset(dataframe, oversample=False):
    """
    Returns (data, X, y, scaler)
    where data is stacked array [X | y]
    """
    X = dataframe[dataframe.columns[:-1]].values
    y = dataframe[dataframe.columns[-1]].values
    scaler = StandardScaler()
    X = scaler.fit_transform(X)
    if oversample:
        ros = RandomOverSampler()
        X, y = ros.fit_resample(X, y)
    data = np.hstack((X, np.reshape(y, (-1, 1))))
    return data, X, y, scaler


# ---------------- Train SVM Model ---------------- #
def train(request):
    """
    Train an SVM on the data in SymptomsDiseases and save (model, scaler) to MODEL_PATH.
    """
    data = pd.DataFrame.from_records(SymptomsDiseases.objects.all().values()).drop("id", axis=1)
    if data.shape[0] == 0:
        # nothing to train on
        return render(request, "index.html", {"error": "No training data found."})

    _, X, Y, scaler = scale_dataset(data, oversample=True)

    svm_model = SVC(probability=True)
    svm_model = svm_model.fit(X, Y)

    with open(MODEL_PATH, "wb") as f:
        pickle.dump((svm_model, scaler), f)

    return render(request, "index.html")


# ---------------- Helper: load model ---------------- #
def load_model():
    """
    Loads and returns (svm_model, scaler).
    Raises FileNotFoundError if model file missing, or Exception for other errors.
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Run the train view first.")
    with open(MODEL_PATH, "rb") as f:
        obj = pickle.load(f)
        if isinstance(obj, tuple) and len(obj) == 2:
            svm_model, scaler = obj
            return svm_model, scaler
        else:
            raise ValueError("Model file format unexpected. Expected a (model, scaler) tuple.")


# ---------------- Helper: determine consult doctor ---------------- #
def map_doctor(predicted_disease):
    Rheumatologist = ["Osteoarthristis", "Arthritis"]
    Cardiologist = ["Heart attack", "Bronchial Asthma", "Hypertension"]
    ENT_specialist = ["(vertigo) Paroymsal Positional Vertigo", "Hypothyroidism"]
    Neurologist = ["Varicose veins", "Paralysis (brain hemorrhage)", "Migraine"]
    Allergist_Immunologist = ["Allergy", "Pneumonia", "AIDS", "Common Cold", "Tuberculosis", "Malaria"]
    Urologist = ["Urinary tract infection", "Dimorphic hemmorhoids(piles)"]
    Dermatologist = ["Acne", "Chicken pox", "Fungal infection", "Psoriasis", "Impetigo"]
    Gastroenterologist = ["Peptic ulcer diseae", "GERD", "Chronic cholestasis", "Alcoholic hepatitis", "Jaundice", "Hepatitis B", "Hepatitis C", "Hepatitis E"]

    if predicted_disease in Rheumatologist:
        return "Rheumatologist"
    if predicted_disease in Cardiologist:
        return "Cardiologist"
    if predicted_disease in ENT_specialist:
        return "ENT Specialist"
    if predicted_disease in Neurologist:
        return "Neurologist"
    if predicted_disease in Allergist_Immunologist:
        return "Allergist/Immunologist"
    if predicted_disease in Urologist:
        return "Urologist"
    if predicted_disease in Dermatologist:
        return "Dermatologist"
    if predicted_disease in Gastroenterologist:
        return "Gastroenterologist"
    return "Other"


# ---------------- Core prediction logic (used by both endpoints) ---------------- #
def run_prediction_logic(symptoms_array):
    """
    symptoms_array: 1D array-like of numeric features matching training order & length.
    Returns a dict with results and top-5 lists.
    """
    svm_model, scaler = load_model()

    x = np.array(symptoms_array).reshape(1, -1)

    # validate shape
    if hasattr(scaler, "n_features_in_"):
        expected = int(scaler.n_features_in_)
        if x.shape[1] != expected:
            raise ValueError(f"Input feature length {x.shape[1]} does not match expected {expected}.")
    # transform and predict
    x_scaled = scaler.transform(x)
    prediction = svm_model.predict(x_scaled)               # array shape (1,)
    probas = svm_model.predict_proba(x_scaled)             # shape (1, n_classes)

    # top 5 probable diseases (handle case if <5 classes)
    n_classes = probas.shape[1]
    k = min(5, n_classes)
    topk_indices = np.argsort(probas, axis=1)[:, -k:][0][::-1]  # descending
    topk_probs = probas[0][topk_indices]
    topk_labels = svm_model.classes_[topk_indices]

    predicted_disease = topk_labels[0] if len(topk_labels) > 0 else None

    consultdoctor = map_doctor(predicted_disease) if predicted_disease else "Other"

    return {
        "predicted_disease": str(predicted_disease),
        "top_k_labels": [str(l) for l in topk_labels.tolist()],
        "top_k_probs": [float(p) for p in topk_probs.tolist()],
        "consult_doctor": consultdoctor,
    }


# ---------------- Predict API (backwards-compatible function) ---------------- #
@api_view(["GET", "POST"])
def predict(request, symptoms: str = None):
    """
    Backwards-compatible endpoint used at /predictor/prediction/<str:symptoms>/.
    - If called as GET with 'symptoms' path param (comma-separated numeric values), it will parse them.
    - If called as POST it will accept JSON { "symptoms": [...], "age":..., "gender":... }.
    The function runs the prediction logic, stores result in Predicted_Diseases, and returns serializer data.
    """
    try:
        # Determine input features
        if request.method == "GET":
            if not symptoms:
                return Response({"error": "No symptoms in path"}, status=status.HTTP_400_BAD_REQUEST)
            # Expecting comma-separated numeric values in path
            try:
                # allow separators like "," or "%2C"
                symptom_list = [float(s) for s in symptoms.split(",") if s != ""]
            except Exception:
                return Response({"error": "Invalid symptoms format in path. Use comma-separated numeric values."},
                                status=status.HTTP_400_BAD_REQUEST)
        else:  # POST
            body_symptoms = request.data.get("symptoms")
            if not body_symptoms:
                return Response({"error": "No symptoms provided in request body"}, status=status.HTTP_400_BAD_REQUEST)
            # Accept list-like numeric input
            try:
                symptom_list = [float(x) for x in body_symptoms]
            except Exception:
                return Response({"error": "Invalid symptoms data. Provide a list of numeric feature values."},
                                status=status.HTTP_400_BAD_REQUEST)

        # run core prediction
        result = run_prediction_logic(symptom_list)

    except FileNotFoundError as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        # unexpected
        return Response({"error": f"Prediction failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Persist predicted diseases (replace previous entries)
    try:
        Predicted_Diseases.objects.all().delete()
        Predicted_Diseases.objects.create(
            diseases=result["top_k_labels"],
            diseases_prob=result["top_k_probs"],
            consult_doctor=result["consult_doctor"],
        )
    except Exception as e:
        # log but don't fail the response
        # In production you might log to file; here return still with result
        print("Warning: failed to save Predicted_Diseases:", e)

    # Return all predicted records (many=True) to match previous behavior
    qs = Predicted_Diseases.objects.all()
    serializer = PredictionSerializer(qs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# ---------------- New Class-based API for POST /prediction/ ---------------- #
class PredictionView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """
        POST JSON body: { "symptoms": [...], "age": ..., "gender": ... }
        """
        body_symptoms = request.data.get("symptoms")
        if not body_symptoms:
            return Response({"error": "No symptoms provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            symptom_list = [float(x) for x in body_symptoms]
        except Exception:
            return Response({"error": "Invalid symptoms data. Provide a list of numeric feature values."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            result = run_prediction_logic(symptom_list)
        except FileNotFoundError as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"Prediction failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Save result
        try:
            Predicted_Diseases.objects.all().delete()
            Predicted_Diseases.objects.create(
                diseases=result["top_k_labels"],
                diseases_prob=result["top_k_probs"],
                consult_doctor=result["consult_doctor"],
            )
        except Exception as e:
            print("Warning: failed to save Predicted_Diseases:", e)

        qs = Predicted_Diseases.objects.all()
        serializer = PredictionSerializer(qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def get(self, request, *args, **kwargs):
        return Response({"detail": "Use POST with JSON body to get prediction."}, status=status.HTTP_200_OK)
