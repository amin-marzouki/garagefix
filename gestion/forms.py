from django import forms

from .models import Piece, Service

# Méthode 3 du TP Formulaires : ModelForm


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ["nom", "description", "prix", "duree_minutes"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class PieceForm(forms.ModelForm):
    class Meta:
        model = Piece
        fields = ["reference", "nom", "categorie", "prix_unitaire", "quantite", "seuil_alerte", "fournisseur"]
