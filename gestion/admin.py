from django.contrib import admin

from .models import Piece, Service


class ServiceAdmin(admin.ModelAdmin):
    list_display = ("nom", "prix", "duree_minutes")
    search_fields = ("nom",)


class PieceAdmin(admin.ModelAdmin):
    list_display = ("reference", "nom", "categorie", "prix_unitaire", "quantite", "seuil_alerte")
    list_filter = ("categorie",)
    search_fields = ("reference", "nom")


admin.site.register(Service, ServiceAdmin)
admin.site.register(Piece, PieceAdmin)
