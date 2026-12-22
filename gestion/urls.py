from django.urls import path

from . import views

app_name = "gestion"

urlpatterns = [
    path("", views.tableau_de_bord, name="tableau_de_bord"),
    # Services
    path("services/", views.ServiceListView.as_view(), name="service_list"),
    path("services/nouveau/", views.ServiceCreateView.as_view(), name="service_create"),
    path("services/<int:pk>/modifier/", views.ServiceUpdateView.as_view(), name="service_update"),
    path("services/<int:pk>/supprimer/", views.ServiceDeleteView.as_view(), name="service_delete"),
    # Stock de pièces
    path("stock/", views.PieceListView.as_view(), name="piece_list"),
    path("stock/nouveau/", views.PieceCreateView.as_view(), name="piece_create"),
    path("stock/<int:pk>/modifier/", views.PieceUpdateView.as_view(), name="piece_update"),
    path("stock/<int:pk>/supprimer/", views.PieceDeleteView.as_view(), name="piece_delete"),
    path("stock/<int:pk>/reapprovisionner/", views.reapprovisionner, name="reapprovisionner"),
]
