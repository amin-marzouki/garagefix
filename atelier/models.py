from datetime import date

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


class Client(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField("Prénom", max_length=100)
    email = models.EmailField("E-mail", unique=True)
    telephone = models.CharField("Téléphone", max_length=20, help_text="Ex : 22 123 456")
    adresse = models.TextField(blank=True)
    date_creation = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Vehicule(models.Model):
    CARBURANT_CHOICES = [
        ("essence", "Essence"),
        ("diesel", "Diesel"),
        ("hybride", "Hybride"),
        ("electrique", "Électrique"),
    ]

    # One-to-Many : un client peut avoir plusieurs véhicules
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="vehicules")
    immatriculation = models.CharField(max_length=20, unique=True, help_text="Ex : 123 TU 4567")
    marque = models.CharField(max_length=50)
    modele = models.CharField("Modèle", max_length=50)
    annee = models.PositiveIntegerField("Année", validators=[MinValueValidator(1950)])
    carburant = models.CharField(max_length=10, choices=CARBURANT_CHOICES, default="essence")
    kilometrage = models.PositiveIntegerField("Kilométrage", default=0)

    class Meta:
        ordering = ["marque", "modele"]
        verbose_name = "véhicule"

    def __str__(self):
        return f"{self.marque} {self.modele} ({self.immatriculation})"


class Mecanicien(models.Model):
    SPECIALITE_CHOICES = [
        ("mecanique", "Mécanique générale"),
        ("electricite", "Électricité auto"),
        ("carrosserie", "Carrosserie"),
        ("pneumatique", "Pneumatique"),
    ]

    # One-to-One : un mécanicien = un utilisateur Django
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialite = models.CharField("Spécialité", max_length=20, choices=SPECIALITE_CHOICES)
    telephone = models.CharField("Téléphone", max_length=20, blank=True)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["user__last_name", "user__first_name"]
        verbose_name = "mécanicien"

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class OrdreReparation(models.Model):
    STATUT_CHOICES = [
        ("en_attente", "En attente"),
        ("en_cours", "En cours"),
        ("terminee", "Terminée"),
        ("livree", "Livrée au client"),
    ]
    COULEURS_STATUT = {
        "en_attente": "secondary",
        "en_cours": "warning",
        "terminee": "success",
        "livree": "primary",
    }

    vehicule = models.ForeignKey(Vehicule, on_delete=models.CASCADE, related_name="reparations", verbose_name="Véhicule")
    mecanicien = models.ForeignKey(
        Mecanicien, on_delete=models.SET_NULL, null=True, blank=True, related_name="reparations",
        verbose_name="Mécanicien",
    )
    # Many-to-Many : un ordre contient plusieurs services, un service sert dans plusieurs ordres
    services = models.ManyToManyField("gestion.Service", blank=True, related_name="ordres")
    description_panne = models.TextField("Description de la panne")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="en_attente")
    date_entree = models.DateField("Date d'entrée", default=date.today)
    date_sortie = models.DateField("Date de sortie", null=True, blank=True)

    class Meta:
        ordering = ["-date_entree", "-id"]
        verbose_name = "ordre de réparation"
        verbose_name_plural = "ordres de réparation"

    def __str__(self):
        return f"Ordre n°{self.pk} – {self.vehicule.immatriculation}"

    def couleur_statut(self):
        return self.COULEURS_STATUT.get(self.statut, "secondary")

    def total_services(self):
        return sum(service.prix for service in self.services.all())

    def total_pieces(self):
        return sum(ligne.sous_total() for ligne in self.pieces_utilisees.all())

    def total(self):
        return self.total_services() + self.total_pieces()


class PieceUtilisee(models.Model):
    """Pièce sortie du stock pour un ordre de réparation (avec sa quantité)."""

    ordre = models.ForeignKey(OrdreReparation, on_delete=models.CASCADE, related_name="pieces_utilisees")
    # PROTECT : on ne peut pas supprimer du stock une pièce déjà utilisée dans un ordre
    piece = models.ForeignKey("gestion.Piece", on_delete=models.PROTECT, related_name="utilisations", verbose_name="Pièce")
    quantite = models.PositiveIntegerField("Quantité", default=1, validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "pièce utilisée"
        verbose_name_plural = "pièces utilisées"

    def __str__(self):
        return f"{self.quantite} × {self.piece.nom}"

    def sous_total(self):
        return self.quantite * self.piece.prix_unitaire
