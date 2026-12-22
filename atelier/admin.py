from django.contrib import admin

from .models import Client, Mecanicien, OrdreReparation, PieceUtilisee, Vehicule

admin.site.site_header = "GarageFix – Administration"
admin.site.site_title = "GarageFix"


class ClientAdmin(admin.ModelAdmin):
    list_display = ("nom", "prenom", "email", "telephone")
    search_fields = ("nom", "prenom", "email")


class VehiculeAdmin(admin.ModelAdmin):
    list_display = ("immatriculation", "marque", "modele", "client", "annee", "carburant")
    list_filter = ("carburant", "marque")
    search_fields = ("immatriculation", "marque", "modele")


class MecanicienAdmin(admin.ModelAdmin):
    list_display = ("__str__", "specialite", "telephone", "actif")
    list_filter = ("specialite", "actif")


class OrdreReparationAdmin(admin.ModelAdmin):
    list_display = ("__str__", "vehicule", "mecanicien", "statut", "date_entree", "date_sortie")
    list_filter = ("statut", "mecanicien")
    filter_horizontal = ("services",)


class PieceUtiliseeAdmin(admin.ModelAdmin):
    list_display = ("ordre", "piece", "quantite")


admin.site.register(Client, ClientAdmin)
admin.site.register(Vehicule, VehiculeAdmin)
admin.site.register(Mecanicien, MecanicienAdmin)
admin.site.register(OrdreReparation, OrdreReparationAdmin)
admin.site.register(PieceUtilisee, PieceUtiliseeAdmin)
