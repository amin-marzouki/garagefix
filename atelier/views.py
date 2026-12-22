from datetime import date

from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import BadHeaderError, send_mail
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import (
    ClientForm,
    MecanicienForm,
    MessageClientForm,
    OrdreReparationForm,
    PieceUtiliseeForm,
    VehiculeForm,
)
from .models import Client, Mecanicien, OrdreReparation, PieceUtilisee, Vehicule


# =====================================================================
# Clients  (CBV : ListView, DetailView, CreateView, UpdateView, DeleteView)
# =====================================================================

class ClientListView(ListView):
    model = Client
    context_object_name = "clients"
    template_name = "atelier/client_list.html"

    def get_queryset(self):
        # annotate() : nombre de véhicules de chaque client
        clients = Client.objects.annotate(nb_vehicules=Count("vehicules"))
        recherche = self.request.GET.get("q", "")
        if recherche:
            clients = clients.filter(nom__icontains=recherche)
        return clients


class ClientDetailView(DetailView):
    model = Client
    context_object_name = "client"
    template_name = "atelier/client_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # filter() à travers une relation : les ordres de tous les véhicules du client
        context["ordres"] = OrdreReparation.objects.filter(vehicule__client=self.object)
        return context


class ClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = "form.html"
    extra_context = {"titre": "Nouveau client"}

    def get_success_url(self):
        return reverse("atelier:client_detail", args=[self.object.pk])


class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    pk_url_kwarg = "pk"
    template_name = "form.html"
    extra_context = {"titre": "Modifier le client"}

    def get_success_url(self):
        return reverse("atelier:client_detail", args=[self.object.pk])


class ClientDeleteView(DeleteView):
    model = Client
    pk_url_kwarg = "pk"
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("atelier:client_list")
    extra_context = {"avertissement": "Ses véhicules et leurs ordres de réparation seront aussi supprimés."}


def message_client(request, pk):
    """Méthode 2 (forms.Form) + envoi d'e-mail, comme contactView dans le TP sendemail."""
    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        form = MessageClientForm(request.POST)
        if form.is_valid():
            sujet = form.cleaned_data["sujet"]
            message = form.cleaned_data["message"]
            try:
                send_mail(sujet, message, None, [client.email])
            except BadHeaderError:
                messages.error(request, "En-tête d'e-mail invalide : message non envoyé.")
            except OSError:
                messages.error(request, "Le serveur d'e-mail est injoignable : message non envoyé.")
            else:
                messages.success(request, f"Message envoyé à {client.email}.")
            return redirect("atelier:client_detail", pk=client.pk)
    else:
        form = MessageClientForm()
    return render(request, "atelier/message_client.html", {"form": form, "client": client})


# =====================================================================
# Véhicules
# =====================================================================

class VehiculeListView(ListView):
    model = Vehicule
    context_object_name = "vehicules"
    template_name = "atelier/vehicule_list.html"

    def get_queryset(self):
        vehicules = Vehicule.objects.all()
        recherche = self.request.GET.get("q", "")
        if recherche:
            vehicules = vehicules.filter(immatriculation__icontains=recherche)
        return vehicules


class VehiculeCreateView(CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = "form.html"
    extra_context = {"titre": "Nouveau véhicule"}
    success_url = reverse_lazy("atelier:vehicule_list")

    def get_initial(self):
        # /atelier/vehicules/nouveau/?client=3 pré-remplit le propriétaire
        return {"client": self.request.GET.get("client")}


class VehiculeUpdateView(UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    pk_url_kwarg = "pk"
    template_name = "form.html"
    extra_context = {"titre": "Modifier le véhicule"}
    success_url = reverse_lazy("atelier:vehicule_list")


class VehiculeDeleteView(DeleteView):
    model = Vehicule
    pk_url_kwarg = "pk"
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("atelier:vehicule_list")
    extra_context = {"avertissement": "Ses ordres de réparation seront aussi supprimés."}


# =====================================================================
# Mécaniciens
# =====================================================================

class MecanicienListView(ListView):
    model = Mecanicien
    context_object_name = "mecaniciens"
    template_name = "atelier/mecanicien_list.html"

    def get_queryset(self):
        return Mecanicien.objects.annotate(nb_reparations=Count("reparations"))


def mecanicien_create(request):
    """Méthode 2 (forms.Form) : on crée le User puis le Mecanicien (One-to-One)."""
    if request.method == "POST":
        form = MecanicienForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                first_name=form.cleaned_data["prenom"],
                last_name=form.cleaned_data["nom"],
            )
            Mecanicien.objects.create(
                user=user,
                specialite=form.cleaned_data["specialite"],
                telephone=form.cleaned_data["telephone"],
            )
            messages.success(request, f"Mécanicien {user.get_full_name()} ajouté.")
            return redirect("atelier:mecanicien_list")
    else:
        form = MecanicienForm()
    return render(request, "form.html", {"form": form, "titre": "Nouveau mécanicien"})


class MecanicienUpdateView(UpdateView):
    model = Mecanicien
    fields = ["specialite", "telephone", "actif"]   # comme dans le TP CBV : fields = [...]
    pk_url_kwarg = "pk"
    template_name = "form.html"
    extra_context = {"titre": "Modifier le mécanicien"}
    success_url = reverse_lazy("atelier:mecanicien_list")


class MecanicienDeleteView(DeleteView):
    model = Mecanicien
    pk_url_kwarg = "pk"
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("atelier:mecanicien_list")
    extra_context = {"avertissement": "Ses ordres de réparation resteront, sans mécanicien affecté."}


# =====================================================================
# Ordres de réparation
# =====================================================================

class OrdreListView(ListView):
    model = OrdreReparation
    context_object_name = "ordres"
    template_name = "atelier/ordre_list.html"

    def get_queryset(self):
        ordres = OrdreReparation.objects.all()
        statut = self.request.GET.get("statut", "")
        if statut:
            ordres = ordres.filter(statut=statut)
        return ordres

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statuts"] = OrdreReparation.STATUT_CHOICES
        context["statut_choisi"] = self.request.GET.get("statut", "")
        return context


class OrdreCreateView(CreateView):
    model = OrdreReparation
    form_class = OrdreReparationForm
    template_name = "form.html"
    extra_context = {"titre": "Nouvel ordre de réparation"}

    def get_initial(self):
        # /atelier/ordres/nouveau/?vehicule=5 pré-remplit le véhicule
        return {"vehicule": self.request.GET.get("vehicule")}

    def get_success_url(self):
        return reverse("atelier:ordre_detail", args=[self.object.pk])


class OrdreUpdateView(UpdateView):
    model = OrdreReparation
    form_class = OrdreReparationForm
    pk_url_kwarg = "pk"
    template_name = "form.html"
    extra_context = {"titre": "Modifier l'ordre de réparation"}

    def form_valid(self, form):
        ordre = form.instance
        if ordre.statut == "livree" and not ordre.date_sortie:
            ordre.date_sortie = date.today()
        response = super().form_valid(form)   # enregistre l'ordre
        # Le statut vient de passer à "Terminée" : on prévient le client par e-mail
        if "statut" in form.changed_data and ordre.statut == "terminee":
            envoyer_email_vehicule_pret(self.request, ordre)
        return response

    def get_success_url(self):
        return reverse("atelier:ordre_detail", args=[self.object.pk])


class OrdreDeleteView(DeleteView):
    model = OrdreReparation
    pk_url_kwarg = "pk"
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("atelier:ordre_list")


def ordre_detail(request, pk):
    """Détail d'un ordre + ajout d'une pièce (ModelForm) qui sort la pièce du stock."""
    ordre = get_object_or_404(OrdreReparation, pk=pk)
    if request.method == "POST":
        form = PieceUtiliseeForm(request.POST)
        if form.is_valid():
            ligne = form.save(commit=False)
            ligne.ordre = ordre
            ligne.save()
            piece = ligne.piece
            piece.quantite = piece.quantite - ligne.quantite   # sortie de stock
            piece.save()
            messages.success(request, f"{ligne} ajoutée à l'ordre.")
            return redirect("atelier:ordre_detail", pk=ordre.pk)
    else:
        form = PieceUtiliseeForm()
    return render(request, "atelier/ordre_detail.html", {"ordre": ordre, "form": form})


def retirer_piece(request, pk, ligne_pk):
    """Retire une pièce d'un ordre et la remet en stock."""
    ligne = get_object_or_404(PieceUtilisee, pk=ligne_pk, ordre_id=pk)
    if request.method == "POST":
        piece = ligne.piece
        piece.quantite = piece.quantite + ligne.quantite   # retour en stock
        piece.save()
        ligne.delete()
        messages.info(request, f"{ligne} retirée de l'ordre et remise en stock.")
    return redirect("atelier:ordre_detail", pk=pk)


# =====================================================================
# E-mail « véhicule prêt »
# =====================================================================

def email_vehicule_pret(ordre):
    """Envoie l'e-mail « véhicule prêt » au client (utilisé aussi par l'API)."""
    vehicule = ordre.vehicule
    client = vehicule.client
    sujet = f"GarageFix – votre véhicule {vehicule.immatriculation} est prêt"
    message = (
        f"Bonjour {client.prenom},\n\n"
        f"La réparation de votre {vehicule.marque} {vehicule.modele} ({vehicule.immatriculation}) est terminée.\n"
        f"Montant total : {ordre.total():.3f} DT.\n\n"
        "Vous pouvez venir récupérer votre véhicule aux horaires d'ouverture du garage.\n\n"
        "L'équipe GarageFix"
    )
    send_mail(sujet, message, None, [client.email])


def envoyer_email_vehicule_pret(request, ordre):
    client = ordre.vehicule.client
    try:
        email_vehicule_pret(ordre)
    except BadHeaderError:
        messages.error(request, "En-tête d'e-mail invalide : le client n'a pas été prévenu.")
    except OSError:
        messages.error(request, "Le serveur d'e-mail est injoignable : le client n'a pas été prévenu.")
    else:
        messages.success(request, f"E-mail « véhicule prêt » envoyé à {client.email}.")
