from datetime import date

from django.core.mail import BadHeaderError
from django.db.models import Avg, Count, F, ProtectedError
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from atelier.models import Client, Mecanicien, OrdreReparation, Vehicule
from atelier.views import email_vehicule_pret
from gestion.models import Piece, Service

from .serializers import (
    ClientSerializer,
    MecanicienSerializer,
    OrdreReparationSerializer,
    PieceSerializer,
    PieceUtiliseeSerializer,
    ReapprovisionnementSerializer,
    ServiceSerializer,
    StatistiquesSerializer,
    VehiculeSerializer,
)


@extend_schema_view(list=extend_schema(parameters=[
    OpenApiParameter("q", str, description="Recherche par nom (contient)"),
]))
class ClientViewSet(viewsets.ModelViewSet):
    """Clients du garage."""

    serializer_class = ClientSerializer

    def get_queryset(self):
        clients = Client.objects.all()
        recherche = self.request.query_params.get("q")
        if recherche:
            clients = clients.filter(nom__icontains=recherche)
        return clients


@extend_schema_view(list=extend_schema(parameters=[
    OpenApiParameter("client", int, description="Véhicules d'un client (id)"),
]))
class VehiculeViewSet(viewsets.ModelViewSet):
    """Véhicules (chacun appartient à un client)."""

    serializer_class = VehiculeSerializer

    def get_queryset(self):
        vehicules = Vehicule.objects.all()
        client = self.request.query_params.get("client")
        if client:
            vehicules = vehicules.filter(client_id=client)
        return vehicules


class MecanicienViewSet(viewsets.ReadOnlyModelViewSet):
    """Mécaniciens (lecture seule : la création passe par l'écran Mécaniciens)."""

    queryset = Mecanicien.objects.all()
    serializer_class = MecanicienSerializer


class ServiceViewSet(viewsets.ModelViewSet):
    """Catalogue des services."""

    queryset = Service.objects.all()
    serializer_class = ServiceSerializer


@extend_schema_view(list=extend_schema(parameters=[
    OpenApiParameter("alerte", bool, description="true = seulement les pièces sous le seuil d'alerte"),
]))
class PieceViewSet(viewsets.ModelViewSet):
    """Stock de pièces."""

    serializer_class = PieceSerializer

    def get_queryset(self):
        pieces = Piece.objects.all()
        if self.request.query_params.get("alerte") in ("true", "1"):
            pieces = pieces.filter(quantite__lte=F("seuil_alerte"))
        return pieces

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Impossible : cette pièce est utilisée dans un ordre de réparation."},
                status=status.HTTP_409_CONFLICT,
            )

    @extend_schema(request=ReapprovisionnementSerializer, responses=PieceSerializer)
    @action(detail=True, methods=["post"])
    def reapprovisionner(self, request, pk=None):
        """Ajoute au stock la quantité reçue."""
        piece = self.get_object()
        serializer = ReapprovisionnementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        piece.quantite = piece.quantite + serializer.validated_data["quantite"]
        piece.save()
        return Response(PieceSerializer(piece).data)


@extend_schema_view(list=extend_schema(parameters=[
    OpenApiParameter("statut", str, enum=[s for s, _ in OrdreReparation.STATUT_CHOICES],
                     description="Filtrer par statut"),
]))
class OrdreReparationViewSet(viewsets.ModelViewSet):
    """Ordres de réparation. Passer le statut à « terminee » envoie l'e-mail au client."""

    serializer_class = OrdreReparationSerializer

    def get_queryset(self):
        ordres = OrdreReparation.objects.all()
        statut = self.request.query_params.get("statut")
        if statut:
            ordres = ordres.filter(statut=statut)
        return ordres

    def perform_update(self, serializer):
        ancien_statut = serializer.instance.statut
        en_plus = {}
        if (serializer.validated_data.get("statut") == "livree"
                and not serializer.instance.date_sortie
                and not serializer.validated_data.get("date_sortie")):
            en_plus["date_sortie"] = date.today()
        ordre = serializer.save(**en_plus)
        # Le statut vient de passer à « terminee » : on prévient le client
        if ordre.statut == "terminee" and ancien_statut != "terminee":
            try:
                email_vehicule_pret(ordre)
            except (BadHeaderError, OSError):
                pass   # l'ordre reste enregistré même si l'e-mail ne part pas

    @extend_schema(request=PieceUtiliseeSerializer, responses=OrdreReparationSerializer)
    @action(detail=True, methods=["post"], url_path="ajouter-piece")
    def ajouter_piece(self, request, pk=None):
        """Sort une pièce du stock et l'ajoute à l'ordre (refusé si le stock est insuffisant)."""
        ordre = self.get_object()
        serializer = PieceUtiliseeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ligne = serializer.save(ordre=ordre)
        piece = ligne.piece
        piece.quantite = piece.quantite - ligne.quantite
        piece.save()
        return Response(OrdreReparationSerializer(ordre).data, status=status.HTTP_201_CREATED)


class StatistiquesView(APIView):
    """Les chiffres du tableau de bord."""

    @extend_schema(responses=StatistiquesSerializer)
    def get(self, request):
        ordres_finis = OrdreReparation.objects.filter(statut__in=["terminee", "livree"])
        par_statut = OrdreReparation.objects.values("statut").annotate(nb=Count("id")).order_by("statut")
        data = {
            "nb_clients": Client.objects.count(),
            "nb_vehicules": Vehicule.objects.count(),
            "nb_ordres_actifs": OrdreReparation.objects.exclude(statut="livree").count(),
            "chiffre_affaires": sum(ordre.total() for ordre in ordres_finis),
            "ordres_par_statut": {ligne["statut"]: ligne["nb"] for ligne in par_statut},
            "prix_moyen_service": Service.objects.aggregate(moyenne=Avg("prix"))["moyenne"],
            "pieces_en_alerte": Piece.objects.filter(quantite__lte=F("seuil_alerte")),
        }
        return Response(StatistiquesSerializer(data).data)
