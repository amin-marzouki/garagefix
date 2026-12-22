"""Charge des données de démonstration :  python manage.py demo"""

from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from atelier.models import Client, Mecanicien, OrdreReparation, PieceUtilisee, Vehicule
from gestion.models import Piece, Service


class Command(BaseCommand):
    help = "Charge des données de démonstration (services, stock, clients, véhicules, mécaniciens, ordres)."

    def handle(self, *args, **options):
        if Service.objects.exists() or Client.objects.exists():
            self.stdout.write(self.style.WARNING("La base contient déjà des données : rien n'a été ajouté."))
            return

        # bulk_create() : plusieurs objets en une seule requête (résumé ORM)
        Service.objects.bulk_create([
            Service(nom="Vidange + filtre à huile", prix=Decimal("60"), duree_minutes=45,
                    description="Huile moteur et filtre à huile neufs."),
            Service(nom="Plaquettes de frein avant", prix=Decimal("80"), duree_minutes=60),
            Service(nom="Diagnostic électronique", prix=Decimal("50"), duree_minutes=30,
                    description="Lecture des codes défaut avec la valise."),
            Service(nom="Révision complète", prix=Decimal("220"), duree_minutes=180),
            Service(nom="Montage et équilibrage pneus", prix=Decimal("40"), duree_minutes=45),
            Service(nom="Remplacement batterie", prix=Decimal("30"), duree_minutes=20),
            Service(nom="Réparation carrosserie", prix=Decimal("300"), duree_minutes=240),
        ])
        Piece.objects.bulk_create([
            Piece(reference="FH-1001", nom="Filtre à huile", categorie="filtration", prix_unitaire=Decimal("18.500"), quantite=25, seuil_alerte=10, fournisseur="AutoParts Tunis"),
            Piece(reference="HM-5W30", nom="Huile moteur 5W30 (1 L)", categorie="moteur", prix_unitaire=Decimal("32"), quantite=40, seuil_alerte=15, fournisseur="Lubrif Sfax"),
            Piece(reference="PF-2002", nom="Plaquettes de frein avant", categorie="freinage", prix_unitaire=Decimal("95"), quantite=6, seuil_alerte=5, fournisseur="AutoParts Tunis"),
            Piece(reference="BT-60AH", nom="Batterie 60 Ah", categorie="electricite", prix_unitaire=Decimal("260"), quantite=3, seuil_alerte=3, fournisseur="ElecAuto"),
            Piece(reference="PN-19565", nom="Pneu 195/65 R15", categorie="pneus", prix_unitaire=Decimal("185"), quantite=12, seuil_alerte=8, fournisseur="Pneus Plus"),
            Piece(reference="FA-3003", nom="Filtre à air", categorie="filtration", prix_unitaire=Decimal("28"), quantite=0, seuil_alerte=5, fournisseur="AutoParts Tunis"),
            Piece(reference="BG-4004", nom="Bougie d'allumage", categorie="moteur", prix_unitaire=Decimal("15"), quantite=30, seuil_alerte=10, fournisseur="AutoParts Tunis"),
            Piece(reference="AM-H7", nom="Ampoule H7", categorie="electricite", prix_unitaire=Decimal("9.500"), quantite=2, seuil_alerte=6, fournisseur="ElecAuto"),
        ])
        services = {s.nom: s for s in Service.objects.all()}
        pieces = {p.reference: p for p in Piece.objects.all()}

        # Mécaniciens : un User + un profil (One-to-One)
        mecaniciens = []
        for username, prenom, nom, specialite in [
            ("karim.j", "Karim", "Jaziri", "mecanique"),
            ("mehdi.s", "Mehdi", "Saidi", "electricite"),
            ("nour.h", "Nour", "Hamdi", "carrosserie"),
        ]:
            user = User.objects.create_user(username=username, first_name=prenom, last_name=nom)
            mecaniciens.append(Mecanicien.objects.create(user=user, specialite=specialite, telephone="71 000 000"))
        karim, mehdi, nour = mecaniciens

        # Clients et véhicules (One-to-Many)
        sami = Client.objects.create(nom="Ben Ali", prenom="Sami", email="sami.benali@example.com", telephone="22 123 456", adresse="Rue de Marseille, Tunis")
        amira = Client.objects.create(nom="Trabelsi", prenom="Amira", email="amira.trabelsi@example.com", telephone="98 456 789", adresse="Ariana")
        youssef = Client.objects.create(nom="Gharbi", prenom="Youssef", email="youssef.gharbi@example.com", telephone="55 321 654")
        leila = Client.objects.create(nom="Mansour", prenom="Leila", email="leila.mansour@example.com", telephone="20 987 654", adresse="La Marsa")

        v1 = Vehicule.objects.create(client=sami, immatriculation="215 TU 4521", marque="Peugeot", modele="208", annee=2019, carburant="essence", kilometrage=68000)
        v2 = Vehicule.objects.create(client=sami, immatriculation="198 TU 1203", marque="Renault", modele="Kangoo", annee=2016, carburant="diesel", kilometrage=154000)
        v3 = Vehicule.objects.create(client=amira, immatriculation="230 TU 7788", marque="Kia", modele="Picanto", annee=2022, carburant="essence", kilometrage=21000)
        v4 = Vehicule.objects.create(client=youssef, immatriculation="176 TU 9090", marque="Volkswagen", modele="Golf 7", annee=2015, carburant="diesel", kilometrage=187000)
        v5 = Vehicule.objects.create(client=leila, immatriculation="241 TU 3344", marque="Toyota", modele="Yaris Hybride", annee=2023, carburant="hybride", kilometrage=12000)

        # Ordres de réparation (Many-to-Many avec les services) + pièces utilisées
        aujourd_hui = date.today()
        ordres = [
            (v1, karim, "livree", 12, ["Vidange + filtre à huile"], [("FH-1001", 1), ("HM-5W30", 4)], "Vidange des 60 000 km."),
            (v4, karim, "terminee", 3, ["Plaquettes de frein avant", "Diagnostic électronique"], [("PF-2002", 1)], "Bruit au freinage et voyant moteur allumé."),
            (v2, mehdi, "en_cours", 1, ["Remplacement batterie", "Diagnostic électronique"], [("BT-60AH", 1)], "Le véhicule ne démarre plus le matin."),
            (v3, nour, "en_cours", 2, ["Réparation carrosserie"], [], "Pare-chocs arrière enfoncé après un accrochage."),
            (v5, None, "en_attente", 0, ["Révision complète"], [], "Révision annuelle."),
            (v1, mehdi, "en_attente", 0, ["Montage et équilibrage pneus"], [("PN-19565", 2)], "Changer les 2 pneus avant."),
        ]
        for vehicule, mecanicien, statut, jours, noms_services, lignes, panne in ordres:
            ordre = OrdreReparation.objects.create(
                vehicule=vehicule, mecanicien=mecanicien, statut=statut, description_panne=panne,
                date_entree=aujourd_hui - timedelta(days=jours),
                date_sortie=aujourd_hui - timedelta(days=jours - 1) if statut == "livree" else None,
            )
            ordre.services.set([services[nom] for nom in noms_services])
            for reference, quantite in lignes:
                piece = pieces[reference]
                PieceUtilisee.objects.create(ordre=ordre, piece=piece, quantite=quantite)
                piece.quantite -= quantite
                piece.save()

        self.stdout.write(self.style.SUCCESS(
            f"Données de démo chargées : {Client.objects.count()} clients, {Vehicule.objects.count()} véhicules, "
            f"{Mecanicien.objects.count()} mécaniciens, {OrdreReparation.objects.count()} ordres, "
            f"{Service.objects.count()} services, {Piece.objects.count()} pièces."
        ))
