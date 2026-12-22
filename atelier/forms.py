from django import forms
from django.contrib.auth.models import User

from gestion.models import Piece

from .models import Client, Mecanicien, OrdreReparation, PieceUtilisee, Vehicule

# Rappel du TP Formulaires :
#   Méthode 1 : formulaire écrit en HTML + request.POST   -> gestion/templates/gestion/reapprovisionner.html
#   Méthode 2 : classe forms.Form + cleaned_data          -> MecanicienForm, MessageClientForm
#   Méthode 3 : classe ModelForm + form.save()            -> ClientForm, VehiculeForm, ...


# ---------- Méthode 3 : ModelForm ----------

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ["nom", "prenom", "email", "telephone", "adresse"]
        widgets = {"adresse": forms.Textarea(attrs={"rows": 3})}


class VehiculeForm(forms.ModelForm):
    class Meta:
        model = Vehicule
        fields = ["client", "immatriculation", "marque", "modele", "annee", "carburant", "kilometrage"]


class OrdreReparationForm(forms.ModelForm):
    class Meta:
        model = OrdreReparation
        fields = ["vehicule", "mecanicien", "services", "description_panne", "statut", "date_entree", "date_sortie"]
        widgets = {
            "services": forms.CheckboxSelectMultiple,
            "description_panne": forms.Textarea(attrs={"rows": 3}),
            # format ISO obligatoire pour les champs <input type="date">
            "date_entree": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "date_sortie": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # On ne propose que les mécaniciens actifs
        self.fields["mecanicien"].queryset = Mecanicien.objects.filter(actif=True)

    def clean(self):
        cleaned_data = super().clean()
        entree = cleaned_data.get("date_entree")
        sortie = cleaned_data.get("date_sortie")
        if entree and sortie and sortie < entree:
            self.add_error("date_sortie", "La date de sortie doit être après la date d'entrée.")
        return cleaned_data


class PieceUtiliseeForm(forms.ModelForm):
    class Meta:
        model = PieceUtilisee
        fields = ["piece", "quantite"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # On ne propose que les pièces disponibles, avec le stock restant
        self.fields["piece"].queryset = Piece.objects.filter(quantite__gt=0)
        self.fields["piece"].label_from_instance = lambda p: f"{p} – {p.quantite} en stock"

    def clean(self):
        cleaned_data = super().clean()
        piece = cleaned_data.get("piece")
        quantite = cleaned_data.get("quantite")
        if piece and quantite and quantite > piece.quantite:
            self.add_error("quantite", f"Stock insuffisant : il reste {piece.quantite} pièce(s).")
        return cleaned_data


# ---------- Méthode 2 : forms.Form ----------

class MecanicienForm(forms.Form):
    """Crée en une fois un User Django + son profil Mecanicien (relation One-to-One)."""

    prenom = forms.CharField(max_length=150, label="Prénom")
    nom = forms.CharField(max_length=150)
    username = forms.CharField(max_length=150, label="Nom d'utilisateur")
    email = forms.EmailField(required=False)
    specialite = forms.ChoiceField(choices=Mecanicien.SPECIALITE_CHOICES, label="Spécialité")
    telephone = forms.CharField(max_length=20, required=False, label="Téléphone")

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Ce nom d'utilisateur existe déjà.")
        return username


class MessageClientForm(forms.Form):
    """Comme le ContactForm de l'application sendemail du TP."""

    sujet = forms.CharField(max_length=150, required=True)
    message = forms.CharField(widget=forms.Textarea, required=True)
