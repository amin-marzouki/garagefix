from django.contrib import messages
from django.db.models import Avg, Count, F, ProtectedError, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from atelier.models import Client, Mecanicien, OrdreReparation, Vehicule

from .forms import PieceForm, ServiceForm
from .models import Piece, Service


# =====================================================================
# Tableau de bord : les fonctions ORM du résumé Django
# =====================================================================

def tableau_de_bord(request):
    ordres_actifs = OrdreReparation.objects.exclude(statut="livree")                       # exclude()
    ordres_finis = OrdreReparation.objects.filter(statut__in=["terminee", "livree"])      # filter()
    pieces_en_alerte = Piece.objects.filter(quantite__lte=F("seuil_alerte"))             # F() = comparer 2 champs

    libelles_statut = dict(OrdreReparation.STATUT_CHOICES)
    ordres_par_statut = [
        (libelles_statut[ligne["statut"]], ligne["nb"])
        for ligne in OrdreReparation.objects.values("statut").annotate(nb=Count("id")).order_by("statut")
    ]                                                                                       # values() + annotate()

    context = {
        "nb_clients": Client.objects.count(),
        "nb_vehicules": Vehicule.objects.count(),
        "nb_ordres_actifs": ordres_actifs.count(),
        "chiffre_affaires": sum(ordre.total() for ordre in ordres_finis),
        "ordres_par_statut": ordres_par_statut,
        "mecaniciens": Mecanicien.objects.annotate(nb_reparations=Count("reparations"))
                                         .order_by("-nb_reparations"),                    # annotate() + order_by()
        "top_services": Service.objects.annotate(nb=Count("ordres")).order_by("-nb")[:5],
        "prix_moyen_service": Service.objects.aggregate(moyenne=Avg("prix"))["moyenne"],   # aggregate()
        "total_pieces_stock": Piece.objects.aggregate(total=Sum("quantite"))["total"] or 0,
        "alerte_stock": pieces_en_alerte.exists(),                                         # exists()
        "pieces_en_alerte": pieces_en_alerte,
        "ruptures": Piece.objects.raw("SELECT * FROM gestion_piece WHERE quantite = 0"),   # raw()
        "marques": Vehicule.objects.order_by("marque")
                                   .values_list("marque", flat=True).distinct(),          # values_list() + distinct()
        "derniers_ordres": ordres_actifs[:5],
    }
    return render(request, "gestion/tableau_de_bord.html", context)


# =====================================================================
# Services (catalogue)
# =====================================================================

class ServiceListView(ListView):
    model = Service
    context_object_name = "services"
    template_name = "gestion/service_list.html"

    def get_queryset(self):
        return Service.objects.annotate(nb_utilisations=Count("ordres"))


class ServiceCreateView(CreateView):
    model = Service
    form_class = ServiceForm
    template_name = "form.html"
    extra_context = {"titre": "Nouveau service"}
    success_url = reverse_lazy("gestion:service_list")


class ServiceUpdateView(UpdateView):
    model = Service
    form_class = ServiceForm
    pk_url_kwarg = "pk"
    template_name = "form.html"
    extra_context = {"titre": "Modifier le service"}
    success_url = reverse_lazy("gestion:service_list")


class ServiceDeleteView(DeleteView):
    model = Service
    pk_url_kwarg = "pk"
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("gestion:service_list")


# =====================================================================
# Stock de pièces
# =====================================================================

class PieceListView(ListView):
    model = Piece
    context_object_name = "pieces"
    template_name = "gestion/piece_list.html"

    def get_queryset(self):
        pieces = Piece.objects.all()
        recherche = self.request.GET.get("q", "")
        if recherche:
            pieces = pieces.filter(nom__icontains=recherche)
        if self.request.GET.get("alerte"):
            pieces = pieces.filter(quantite__lte=F("seuil_alerte"))
        return pieces


class PieceCreateView(CreateView):
    model = Piece
    form_class = PieceForm
    template_name = "form.html"
    extra_context = {"titre": "Nouvelle pièce"}
    success_url = reverse_lazy("gestion:piece_list")


class PieceUpdateView(UpdateView):
    model = Piece
    form_class = PieceForm
    pk_url_kwarg = "pk"
    template_name = "form.html"
    extra_context = {"titre": "Modifier la pièce"}
    success_url = reverse_lazy("gestion:piece_list")


class PieceDeleteView(DeleteView):
    model = Piece
    pk_url_kwarg = "pk"
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("gestion:piece_list")

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Impossible : cette pièce est utilisée dans un ordre de réparation.")
            return redirect("gestion:piece_list")


def reapprovisionner(request, pk):
    """Méthode 1 du TP Formulaires : formulaire écrit à la main en HTML, lu avec request.POST."""
    piece = get_object_or_404(Piece, pk=pk)
    if request.method == "POST":
        quantite = request.POST.get("quantite", "")   # "quantite" = attribut name de l'<input> HTML
        if quantite.isdigit() and int(quantite) > 0:
            piece.quantite = piece.quantite + int(quantite)
            piece.save()
            messages.success(request, f"{quantite} × {piece.nom} ajoutée(s) au stock.")
            return redirect("gestion:piece_list")
        return render(request, "gestion/reapprovisionner.html",
                      {"piece": piece, "erreur": "Entrez un nombre entier supérieur à 0."})
    return render(request, "gestion/reapprovisionner.html", {"piece": piece})
