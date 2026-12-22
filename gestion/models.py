from django.core.validators import MinValueValidator
from django.db import models


class Service(models.Model):
    """Catalogue des prestations du garage (vidange, freins, diagnostic...)."""

    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        validators=[MinValueValidator(0)],
        help_text="Prix en DT (main d'œuvre comprise).",
    )
    duree_minutes = models.PositiveIntegerField(
        "Durée (minutes)", default=60, help_text="Durée estimée en minutes."
    )

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Piece(models.Model):
    """Pièce de rechange en stock."""

    CATEGORIE_CHOICES = [
        ("moteur", "Moteur"),
        ("freinage", "Freinage"),
        ("filtration", "Filtration"),
        ("electricite", "Électricité"),
        ("pneus", "Pneus"),
        ("carrosserie", "Carrosserie"),
    ]

    reference = models.CharField("Référence", max_length=30, unique=True)
    nom = models.CharField(max_length=100)
    categorie = models.CharField("Catégorie", max_length=20, choices=CATEGORIE_CHOICES)
    prix_unitaire = models.DecimalField(
        "Prix unitaire", max_digits=10, decimal_places=3, validators=[MinValueValidator(0)],
        help_text="Prix en DT.",
    )
    quantite = models.PositiveIntegerField("Quantité", default=0, help_text="Quantité en stock.")
    seuil_alerte = models.PositiveIntegerField(
        "Seuil d'alerte", default=5,
        help_text="Une alerte s'affiche quand le stock est inférieur ou égal à ce seuil.",
    )
    fournisseur = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "pièce"

    def __str__(self):
        return f"{self.nom} ({self.reference})"

    @property
    def en_alerte(self):
        return self.quantite <= self.seuil_alerte
