from rest_framework import serializers

from atelier.models import Client, Mecanicien, OrdreReparation, PieceUtilisee, Vehicule
from gestion.models import Piece, Service


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ["id", "nom", "prenom", "email", "telephone", "adresse", "date_creation"]


class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicule
        fields = ["id", "client", "immatriculation", "marque", "modele", "annee", "carburant", "kilometrage"]


class MecanicienSerializer(serializers.ModelSerializer):
    nom_complet = serializers.CharField(source="__str__", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Mecanicien
        fields = ["id", "nom_complet", "username", "specialite", "telephone", "actif"]


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["id", "nom", "description", "prix", "duree_minutes"]


class PieceSerializer(serializers.ModelSerializer):
    en_alerte = serializers.BooleanField(read_only=True)

    class Meta:
        model = Piece
        fields = ["id", "reference", "nom", "categorie", "prix_unitaire", "quantite",
                  "seuil_alerte", "fournisseur", "en_alerte"]


class ReapprovisionnementSerializer(serializers.Serializer):
    quantite = serializers.IntegerField(min_value=1, help_text="Quantité reçue du fournisseur.")


class PieceUtiliseeSerializer(serializers.ModelSerializer):
    """Une pièce sortie du stock pour un ordre."""

    sous_total = serializers.DecimalField(max_digits=12, decimal_places=3, read_only=True)

    class Meta:
        model = PieceUtilisee
        fields = ["id", "piece", "quantite", "sous_total"]

    def validate(self, data):
        piece = data["piece"]
        if data["quantite"] > piece.quantite:
            raise serializers.ValidationError(
                {"quantite": f"Stock insuffisant : il reste {piece.quantite} pièce(s)."}
            )
        return data


class OrdreReparationSerializer(serializers.ModelSerializer):
    pieces_utilisees = PieceUtiliseeSerializer(many=True, read_only=True)
    total_services = serializers.DecimalField(max_digits=12, decimal_places=3, read_only=True)
    total_pieces = serializers.DecimalField(max_digits=12, decimal_places=3, read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=3, read_only=True)

    class Meta:
        model = OrdreReparation
        fields = ["id", "vehicule", "mecanicien", "services", "description_panne", "statut",
                  "date_entree", "date_sortie", "pieces_utilisees",
                  "total_services", "total_pieces", "total"]

    def validate(self, data):
        entree = data.get("date_entree", getattr(self.instance, "date_entree", None))
        sortie = data.get("date_sortie", getattr(self.instance, "date_sortie", None))
        if entree and sortie and sortie < entree:
            raise serializers.ValidationError(
                {"date_sortie": "La date de sortie doit être après la date d'entrée."}
            )
        return data


class StatistiquesSerializer(serializers.Serializer):
    """Les chiffres du tableau de bord."""

    nb_clients = serializers.IntegerField()
    nb_vehicules = serializers.IntegerField()
    nb_ordres_actifs = serializers.IntegerField()
    chiffre_affaires = serializers.DecimalField(max_digits=14, decimal_places=3)
    ordres_par_statut = serializers.DictField(child=serializers.IntegerField())
    prix_moyen_service = serializers.DecimalField(max_digits=12, decimal_places=3, allow_null=True)
    pieces_en_alerte = PieceSerializer(many=True)
