from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.staticfiles.storage import staticfiles_storage

# Serve React index.html for frontend routes
def index(request):
    return render(request, "index.html")

# Serve app icon
def load_icon(request):
    icon_path = staticfiles_storage.path("icon.svg")
    with open(icon_path, "rb") as f:
        return HttpResponse(f.read(), content_type="image/svg+xml")
