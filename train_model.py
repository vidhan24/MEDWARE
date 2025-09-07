# train_model.py
"""
Standalone trainer for your project.

Place this file in the Django project root (same folder as manage.py)
Activate your venv and run:
    python train_model.py

It will:
 - setup Django
 - locate SymptomsDiseases model from accounts or diseasepredictor apps
 - read DB rows, train SVC(probability=True) with StandardScaler + RandomOverSampler
 - save (model, scaler) to predictor/model.pkl
 - print scaler.n_features_in_ and model classes count
"""
import os
import sys
import pathlib
import pickle

# Set DJANGO_SETTINGS_MODULE to your project settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Backend.settings")

try:
    import django
    django.setup()
except Exception as e:
    print("ERROR: Django setup failed:", e)
    sys.exit(1)

# imports that require Django setup
import pandas as pd
import numpy as np
try:
    from imblearn.over_sampling import RandomOverSampler
except Exception as e:
    print("ERROR: imbalanced-learn not installed. Install with:\n  python -m pip install imbalanced-learn")
    sys.exit(1)
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# Try to import model from apps (accounts first, then diseasepredictor)
SymptomsDiseases = None
candidates = ["accounts", "diseasepredictor", "predictor", "disease_predictor"]
for app in candidates:
    try:
        module = __import__(f"{app}.models", fromlist=["SymptomsDiseases"])
        if hasattr(module, "SymptomsDiseases"):
            SymptomsDiseases = getattr(module, "SymptomsDiseases")
            print(f"Found SymptomsDiseases in app: {app}")
            break
    except Exception:
        # ignore import errors here (app may not exist)
        pass

if SymptomsDiseases is None:
    print("ERROR: Could not find SymptomsDiseases model in apps:", candidates)
    print("Ensure the model class is named SymptomsDiseases inside one of these apps.")
    sys.exit(1)

# Load rows from DB
try:
    df = pd.DataFrame.from_records(SymptomsDiseases.objects.all().values())
except Exception as e:
    print("ERROR: Failed to query SymptomsDiseases table:", e)
    sys.exit(1)

if df.empty:
    print("ERROR: No rows found in SymptomsDiseases table. Populate DB (insert_patient_data) or load Training.csv.")
    sys.exit(1)

# Ensure id column dropped if present; assume last column is prognosis/label
if "id" in df.columns:
    df = df.drop("id", axis=1)

print("Training rows:", df.shape[0], "columns:", df.shape[1])

# split features and labels
X = df[df.columns[:-1]].values
y = df[df.columns[-1]].values
print("Raw X shape:", X.shape)

# scale + optional oversample
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
ros = RandomOverSampler()
X_res, y_res = ros.fit_resample(X_scaled, y)
print("After oversample X shape:", X_res.shape)

# train the SVC
model = SVC(probability=True)
model.fit(X_res, y_res)
print("Training done. Number of classes:", len(getattr(model, "classes_", [])))

# save model to predictor/model.pkl (create predictor/ if missing)
proj_root = pathlib.Path().resolve()
save_dir = proj_root / "predictor"
save_dir.mkdir(parents=True, exist_ok=True)
save_path = save_dir / "model.pkl"
with open(save_path, "wb") as f:
    pickle.dump((model, scaler), f)

print("Saved model to:", save_path)
print("scaler.n_features_in_ =", getattr(scaler, "n_features_in_", X.shape[1]))
print("Done.")
