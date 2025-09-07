from django.conf import settings
from django.db import models
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, Group, Permission
from django.contrib.postgres.fields import ArrayField
from django.db.models import JSONField


class AppUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("An email is required.")
        if not password:
            raise ValueError("A password is required.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        from .models import PatientProfile
        PatientProfile.objects.create(user=user)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class AppUser(AbstractBaseUser, PermissionsMixin):
    user_id = models.AutoField(primary_key=True)
    email = models.EmailField(max_length=50, unique=True)
    username = models.CharField(max_length=50, blank=True, default="")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    # Override PermissionsMixin M2M fields to avoid reverse name clashes with auth.User
    groups = models.ManyToManyField(
        Group,
        related_name="appuser_set",
        blank=True,
        help_text="The groups this user belongs to.",
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name="appuser_set",
        blank=True,
        help_text="Specific permissions for this user.",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = AppUserManager()

    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"
        swappable = "AUTH_USER_MODEL"

    def __str__(self):
        return self.username or self.email


class PatientProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    age = models.IntegerField(default=0)
    sex = models.CharField(max_length=20, default="Not to say")
    first_name = models.CharField(max_length=20, default="a")
    last_name = models.CharField(max_length=20, default="a")

    medical_history = ArrayField(models.CharField(max_length=200), blank=True, default=list)
    dob_day = models.IntegerField(default=0)
    dob_month = models.IntegerField(default=0)
    dob_year = models.IntegerField(default=0)
    height = models.IntegerField(default=0)
    weight = models.IntegerField(default=0)

    current_med = ArrayField(models.CharField(max_length=200), blank=True, default=list)
    exercise = models.CharField(max_length=200, default="no exercise")
    diet = models.CharField(max_length=200, default="no diet")
    smoke_cons = models.CharField(max_length=200, default="no smoking")
    alcohol_cons = models.CharField(max_length=200, default="no alcohol")

    bp_log = JSONField(default=dict)
    blood_glucose = JSONField(default=dict)
    new_patient = models.BooleanField(default=True)

    def __str__(self):
        return f"PatientProfile: {self.user.email}"


class DoctorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200, default="NA")
    speciality = models.CharField(max_length=200, default="NA")
    sex = models.CharField(max_length=200, default="NA")
    experience = models.IntegerField(default=0)
    work_address = models.CharField(max_length=200, default="NA")
    mobile_no = models.CharField(max_length=200, default="NA")
    image_link = models.URLField(max_length=200, blank=True, null=True)
    profile_link = models.URLField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"Dr. {self.name} ({self.speciality})"


class SymptomsDiseases(models.Model):
    itching = models.IntegerField(default=0)
    skin_rash = models.IntegerField(default=0)
    shivering = models.IntegerField(default=0)
    chills = models.IntegerField(default=0)
    joint_pain = models.IntegerField(default=0)
    stomach_pain = models.IntegerField(default=0)
    acidity = models.IntegerField(default=0)
    ulcers_on_tongue = models.IntegerField(default=0)
    muscle_wasting = models.IntegerField(default=0)
    vomiting = models.IntegerField(default=0)
    burning_micturition = models.IntegerField(default=0)
    spotting_urination = models.IntegerField(default=0)
    fatigue = models.IntegerField(default=0)
    weight_gain = models.IntegerField(default=0)
    anxiety = models.IntegerField(default=0)
    cold_hands_and_feets = models.IntegerField(default=0)
    mood_swings = models.IntegerField(default=0)
    weight_loss = models.IntegerField(default=0)
    restlessness = models.IntegerField(default=0)
    lethargy = models.IntegerField(default=0)
    patches_in_throat = models.IntegerField(default=0)
    irregular_sugar_level = models.IntegerField(default=0)
    cough = models.IntegerField(default=0)
    high_fever = models.IntegerField(default=0)
    sunken_eyes = models.IntegerField(default=0)
    breathlessness = models.IntegerField(default=0)
    sweating = models.IntegerField(default=0)
    dehydration = models.IntegerField(default=0)
    indigestion = models.IntegerField(default=0)
    headache = models.IntegerField(default=0)
    yellowish_skin = models.IntegerField(default=0)
    dark_urine = models.IntegerField(default=0)
    nausea = models.IntegerField(default=0)
    loss_of_appetite = models.IntegerField(default=0)
    pain_behind_the_eyes = models.IntegerField(default=0)
    back_pain = models.IntegerField(default=0)
    constipation = models.IntegerField(default=0)
    abdominal_pain = models.IntegerField(default=0)
    diarrhoea = models.IntegerField(default=0)
    mild_fever = models.IntegerField(default=0)
    yellow_urine = models.IntegerField(default=0)
    yellowing_of_eyes = models.IntegerField(default=0)
    acute_liver_failure = models.IntegerField(default=0)
    fluid_overload = models.IntegerField(default=0)
    swelling_of_stomach = models.IntegerField(default=0)
    swelled_lymph_nodes = models.IntegerField(default=0)
    malaise = models.IntegerField(default=0)
    blurred_and_distorted_vision = models.IntegerField(default=0)
    phlegm = models.IntegerField(default=0)
    throat_irritation = models.IntegerField(default=0)
    redness_of_eyes = models.IntegerField(default=0)
    sinus_pressure = models.IntegerField(default=0)
    runny_nose = models.IntegerField(default=0)
    congestion = models.IntegerField(default=0)
    chest_pain = models.IntegerField(default=0)
    weakness_in_limbs = models.IntegerField(default=0)
    fast_heart_rate = models.IntegerField(default=0)
    pain_during_bowel_movements = models.IntegerField(default=0)
    pain_in_anal_region = models.IntegerField(default=0)
    bloody_stool = models.IntegerField(default=0)
    irritation_in_anus = models.IntegerField(default=0)
    neck_pain = models.IntegerField(default=0)
    dizziness = models.IntegerField(default=0)
    cramps = models.IntegerField(default=0)
    bruising = models.IntegerField(default=0)
    obesity = models.IntegerField(default=0)
    swollen_legs = models.IntegerField(default=0)
    swollen_blood_vessels = models.IntegerField(default=0)
    puffy_face_and_eyes = models.IntegerField(default=0)
    enlarged_thyroid = models.IntegerField(default=0)
    brittle_nails = models.IntegerField(default=0)
    swollen_extremeties = models.IntegerField(default=0)
    excessive_hunger = models.IntegerField(default=0)
    extra_marital_contacts = models.IntegerField(default=0)
    drying_and_tingling_lips = models.IntegerField(default=0)
    slurred_speech = models.IntegerField(default=0)
    knee_pain = models.IntegerField(default=0)
    hip_joint_pain = models.IntegerField(default=0)
    muscle_weakness = models.IntegerField(default=0)
    stiff_neck = models.IntegerField(default=0)
    swelling_joints = models.IntegerField(default=0)
    movement_stiffness = models.IntegerField(default=0)
    spinning_movements = models.IntegerField(default=0)
    loss_of_balance = models.IntegerField(default=0)
    unsteadiness = models.IntegerField(default=0)
    weakness_of_one_body_side = models.IntegerField(default=0)
    loss_of_smell = models.IntegerField(default=0)
    bladder_discomfort = models.IntegerField(default=0)
    foul_smell_of_urine = models.IntegerField(default=0)
    continuous_feel_of_urine = models.IntegerField(default=0)
    passage_of_gases = models.IntegerField(default=0)
    internal_itching = models.IntegerField(default=0)
    toxic_look = models.IntegerField(default=0)
    depression = models.IntegerField(default=0)
    irritability = models.IntegerField(default=0)
    muscle_pain = models.IntegerField(default=0)
    altered_sensorium = models.IntegerField(default=0)
    red_spots_over_body = models.IntegerField(default=0)
    belly_pain = models.IntegerField(default=0)
    abnormal_menstruation = models.IntegerField(default=0)
    dischromic_patches = models.IntegerField(default=0)
    watering_from_eyes = models.IntegerField(default=0)
    increased_appetite = models.IntegerField(default=0)
    polyuria = models.IntegerField(default=0)
    family_history = models.IntegerField(default=0)
    mucoid_sputum = models.IntegerField(default=0)
    rusty_sputum = models.IntegerField(default=0)
    lack_of_concentration = models.IntegerField(default=0)
    visual_disturbances = models.IntegerField(default=0)
    receiving_blood_transfusion = models.IntegerField(default=0)
    receiving_unsterile_injections = models.IntegerField(default=0)
    coma = models.IntegerField(default=0)
    stomach_bleeding = models.IntegerField(default=0)
    distention_of_abdomen = models.IntegerField(default=0)
    history_of_alcohol_consumption = models.IntegerField(default=0)
    blood_in_sputum = models.IntegerField(default=0)
    prominent_veins_on_calf = models.IntegerField(default=0)
    palpitations = models.IntegerField(default=0)
    painful_walking = models.IntegerField(default=0)
    pus_filled_pimples = models.IntegerField(default=0)
    blackheads = models.IntegerField(default=0)
    scurring = models.IntegerField(default=0)
    skin_peeling = models.IntegerField(default=0)
    silver_like_dusting = models.IntegerField(default=0)
    small_dents_in_nails = models.IntegerField(default=0)
    inflammatory_nails = models.IntegerField(default=0)
    blister = models.IntegerField(default=0)
    red_sore_around_nose = models.IntegerField(default=0)
    yellow_crust_ooze = models.IntegerField(default=0)

    prognosis = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.prognosis} (ID: {self.id})"


class Predicted_Diseases(models.Model):
    diseases = ArrayField(models.CharField(max_length=100), default=list, blank=True)
    diseases_prob = ArrayField(models.FloatField(), default=list, blank=True)
    consult_doctor = models.CharField(max_length=100, default="Other")

    def __str__(self):
        top = ", ".join(self.diseases[:3]) if isinstance(self.diseases, list) else ""
        return f"{self.consult_doctor}: {top}"
