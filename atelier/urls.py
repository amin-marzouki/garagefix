from django.urls import path

from . import views

app_name = "atelier"   # permet d'écrire {% url 'atelier:client_list' %} et reverse_lazy('atelier:...')

urlpatterns = [
    # Clients
    path("clients/", views.ClientListView.as_view(), name="client_list"),
    path("clients/nouveau/", views.ClientCreateView.as_view(), name="client_create"),
    path("clients/<int:pk>/", views.ClientDetailView.as_view(), name="client_detail"),
    path("clients/<int:pk>/modifier/", views.ClientUpdateView.as_view(), name="client_update"),
    path("clients/<int:pk>/supprimer/", views.ClientDeleteView.as_view(), name="client_delete"),
    path("clients/<int:pk>/message/", views.message_client, name="message_client"),
    # Véhicules
    path("vehicules/", views.VehiculeListView.as_view(), name="vehicule_list"),
    path("vehicules/nouveau/", views.VehiculeCreateView.as_view(), name="vehicule_create"),
    path("vehicules/<int:pk>/modifier/", views.VehiculeUpdateView.as_view(), name="vehicule_update"),
    path("vehicules/<int:pk>/supprimer/", views.VehiculeDeleteView.as_view(), name="vehicule_delete"),
    # Mécaniciens
    path("mecaniciens/", views.MecanicienListView.as_view(), name="mecanicien_list"),
    path("mecaniciens/nouveau/", views.mecanicien_create, name="mecanicien_create"),
    path("mecaniciens/<int:pk>/modifier/", views.MecanicienUpdateView.as_view(), name="mecanicien_update"),
    path("mecaniciens/<int:pk>/supprimer/", views.MecanicienDeleteView.as_view(), name="mecanicien_delete"),
    # Ordres de réparation
    path("ordres/", views.OrdreListView.as_view(), name="ordre_list"),
    path("ordres/nouveau/", views.OrdreCreateView.as_view(), name="ordre_create"),
    path("ordres/<int:pk>/", views.ordre_detail, name="ordre_detail"),
    path("ordres/<int:pk>/modifier/", views.OrdreUpdateView.as_view(), name="ordre_update"),
    path("ordres/<int:pk>/supprimer/", views.OrdreDeleteView.as_view(), name="ordre_delete"),
    path("ordres/<int:pk>/pieces/<int:ligne_pk>/retirer/", views.retirer_piece, name="retirer_piece"),
]
