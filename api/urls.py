from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("clients", views.ClientViewSet, basename="client")
router.register("vehicules", views.VehiculeViewSet, basename="vehicule")
router.register("mecaniciens", views.MecanicienViewSet, basename="mecanicien")
router.register("services", views.ServiceViewSet, basename="service")
router.register("pieces", views.PieceViewSet, basename="piece")
router.register("ordres", views.OrdreReparationViewSet, basename="ordre")

urlpatterns = [
    path("statistiques/", views.StatistiquesView.as_view(), name="statistiques"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("", include(router.urls)),
]
