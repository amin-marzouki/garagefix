from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("atelier/", include("atelier.urls")),   # clients, véhicules, mécaniciens, ordres
    path("api/", include("api.urls")),           # API REST + Swagger (/api/docs/)
    path("", include("gestion.urls")),           # tableau de bord, services, stock
]
