# import_training_csv.py
import os, sys, csv, pathlib
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Backend.settings")

try:
    import django
    django.setup()
except Exception as e:
    print("Django setup failed:", e)
    sys.exit(1)

# adjust app model import if needed
from accounts.models import SymptomsDiseases

# locate Training.csv in predictor app folder
proj_root = pathlib.Path().resolve()
csv_paths = [
    proj_root / "predictor" / "Training.csv",
    proj_root / "diseasepredictor" / "Training.csv",
    proj_root / "Training.csv",
]

csv_path = None
for p in csv_paths:
    if p.exists():
        csv_path = p
        break

if csv_path is None:
    print("Could not find Training.csv in any of:", csv_paths)
    sys.exit(1)

print("Using Training.csv at:", csv_path)

# read and insert
with open(csv_path, "r", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    headers = next(reader, None)
    # assume last column is prognosis, others are symptom columns (binary ints)
    count = 0
    for row in reader:
        if not row or all(c.strip()=="" for c in row):
            continue
        symptom_values = [int(v) for v in row[:-1]]
        prognosis = row[-1]
        # build field mapping: assume model fields order matches CSV order except 'id' & 'prognosis'
        field_names = [field.name for field in SymptomsDiseases._meta.get_fields() if field.name not in ("id","prognosis")]
        if len(field_names) != len(symptom_values):
            print("WARNING: field count mismatch:", len(field_names), "vs", len(symptom_values))
            # try to zip to min length
        field_values = dict(zip(field_names, symptom_values))
        SymptomsDiseases.objects.create(prognosis=prognosis, **field_values)
        count += 1

print("Inserted rows:", count)
