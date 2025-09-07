from django.contrib import admin
from django.urls import path, include
from .views import index, load_icon
from accounts import views as accounts_views

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # API endpoints
    path("accounts/", include("accounts.urls")),
    path("predictor/", include("diseasepredictor.urls")),

    # Frontend routes (React / placeholder index)
    path("", index, name="home"),
    path("contactdoctor/", index, name="contactdoctor"),
    path("dashboard/", index, name="dashboard"),

    # Doctors public page (simple site listing)
    path("doctors/", accounts_views.doctors_page, name="doctors_page"),

    # Static assets / icons
    path("icon.svg", load_icon, name="icon"),
]

