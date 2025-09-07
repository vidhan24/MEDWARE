from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import AppUser, PatientProfile, DoctorProfile, SymptomsDiseases, Predicted_Diseases


@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    list_display = ("user_id", "email", "username", "is_active", "is_staff", "is_superuser")
    list_filter = ("is_active", "is_staff", "is_superuser")
    search_fields = ("email", "username")
    ordering = ("user_id",)

    fieldsets = (
        (None, {"fields": ("email", "username", "password")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "username", "password1", "password2", "is_staff", "is_superuser"),
            },
        ),
    )


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "first_name", "last_name", "age", "sex", "new_patient")
    search_fields = ("user__email", "first_name", "last_name")


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "speciality", "experience", "sex", "mobile_no")
    search_fields = ("name", "speciality", "mobile_no")


@admin.register(SymptomsDiseases)
class SymptomsDiseasesAdmin(admin.ModelAdmin):
    list_display = ("id", "prognosis")
    search_fields = ("prognosis",)


@admin.register(Predicted_Diseases)
class PredictedDiseasesAdmin(admin.ModelAdmin):
    list_display = ("id", "consult_doctor")
    search_fields = ("consult_doctor",)

