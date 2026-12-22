# GarageFix – mini-ERP pour garage automobile

Application Django interne pour gérer un garage : clients, véhicules, mécaniciens,
ordres de réparation, catalogue de services, stock de pièces et tableau de bord.

Projet réalisé avec uniquement les notions des TP Django (TEK-UP) :
modèles et relations, ORM, admin, formulaires (3 méthodes + crispy-forms),
envoi d'e-mail et vues basées sur les classes (CRUD).

## Installation (Windows / PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py demo              # données de démonstration (facultatif)
python manage.py createsuperuser   # pour accéder à /admin/
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000/ (tableau de bord) et http://127.0.0.1:8000/admin/.

## Fonctionnalités

| Module | Ce qu'on peut faire |
|---|---|
| Ordres de réparation | Créer un ordre pour un véhicule, affecter un mécanicien, cocher les services, ajouter des pièces du stock, suivre le statut (En attente → En cours → Terminée → Livrée), total calculé automatiquement |
| Clients | CRUD, fiche client avec ses véhicules et l'historique des réparations, envoi d'un e-mail au client |
| Véhicules | CRUD, recherche par immatriculation |
| Mécaniciens | Création (User + profil), modification, nombre de réparations |
| Services | Catalogue des prestations avec prix et durée |
| Stock | CRUD des pièces, réapprovisionnement, alertes quand le stock passe sous le seuil |
| Tableau de bord | Chiffre d'affaires, ordres par statut, charge des mécaniciens, services les plus demandés, alertes et ruptures de stock |
| E-mail | Le client reçoit « votre véhicule est prêt » quand l'ordre passe à **Terminée** |

## Où trouver chaque notion des TP

| Notion (PDF) | Où dans le projet |
|---|---|
| One-to-Many (`ForeignKey`) | `Vehicule.client`, `OrdreReparation.vehicule`, `PieceUtilisee.piece` – `atelier/models.py` |
| One-to-One (`OneToOneField`) | `Mecanicien.user` → `User` – `atelier/models.py` |
| Many-to-Many (`ManyToManyField`) | `OrdreReparation.services` – `atelier/models.py` |
| `null`, `blank`, `default`, `unique`, `choices`, `help_text`, `validators` | `atelier/models.py`, `gestion/models.py` (ex. `annee` avec `MinValueValidator(1950)`) |
| ORM : `filter`, `exclude`, `annotate(Count)`, `aggregate(Avg)`, `values`, `values_list`, `distinct`, `order_by`, `exists`, `raw` | `tableau_de_bord()` – `gestion/views.py` |
| `bulk_create` | `atelier/management/commands/demo.py` |
| Admin (`admin.site.register`) | `atelier/admin.py`, `gestion/admin.py` |
| Formulaire méthode 1 (HTML + `request.POST`) | Réapprovisionner une pièce – `gestion/templates/gestion/reapprovisionner.html` + `reapprovisionner()` |
| Formulaire méthode 2 (`forms.Form` + `cleaned_data`) | `MecanicienForm`, `MessageClientForm` – `atelier/forms.py` |
| Formulaire méthode 3 (`ModelForm`) | `ClientForm`, `VehiculeForm`, `OrdreReparationForm`, `PieceUtiliseeForm`, `ServiceForm`, `PieceForm` |
| crispy-forms (`{{ form\|crispy }}`) | `templates/form.html`, `ordre_detail.html`, `message_client.html` |
| Envoi d'e-mail (`send_mail`, `BadHeaderError`) | `message_client()` et `envoyer_email_vehicule_pret()` – `atelier/views.py` |
| CBV : `ListView`, `CreateView`, `UpdateView`, `DeleteView` (+ `DetailView`) | `atelier/views.py`, `gestion/views.py` |
| `reverse_lazy`, `pk_url_kwarg`, `context_object_name`, `template_name` | toutes les CBV |
| `app_name` + `{% url 'app:nom' %}` | `atelier/urls.py`, `gestion/urls.py` |

## Répartition du travail (2 étudiants)

**Étudiant A – Atelier** (application `atelier`)
- Modèles `Client`, `Vehicule`, `Mecanicien`, `OrdreReparation`, `PieceUtilisee`
- Pages clients, véhicules, mécaniciens et ordres (CBV)
- Formulaires méthode 2 (nouveau mécanicien, message au client)
- E-mail « véhicule prêt »

**Étudiant B – Gestion** (application `gestion`)
- Modèles `Service`, `Piece`
- Pages services et stock (CBV), réapprovisionnement (méthode 1)
- Tableau de bord (fonctions ORM)
- Gabarits communs (`templates/`), crispy-forms, administration

**Ensemble** : données de démo, tests manuels, README, présentation.

## API REST et Swagger (hors programme des TP)

L'application `api` expose les mêmes données en JSON avec Django REST Framework.
La documentation interactive est générée par drf-spectacular :

| Adresse | Contenu |
|---|---|
| http://127.0.0.1:8000/api/docs/ | Swagger UI : tester chaque route avec **Try it out** puis **Execute** |
| http://127.0.0.1:8000/api/redoc/ | Documentation ReDoc |
| http://127.0.0.1:8000/api/schema/ | Schéma OpenAPI 3 (YAML) |

| Route | Méthodes | Rôle |
|---|---|---|
| `/api/clients/` (`?q=`) | GET, POST, PUT, PATCH, DELETE | Clients |
| `/api/vehicules/` (`?client=`) | GET, POST, PUT, PATCH, DELETE | Véhicules |
| `/api/mecaniciens/` | GET | Mécaniciens (lecture seule) |
| `/api/services/` | GET, POST, PUT, PATCH, DELETE | Catalogue |
| `/api/pieces/` (`?alerte=true`) | GET, POST, PUT, PATCH, DELETE | Stock (suppression d'une pièce utilisée → 409) |
| `/api/pieces/{id}/reapprovisionner/` | POST `{"quantite": 10}` | Ajoute au stock |
| `/api/ordres/` (`?statut=`) | GET, POST, PUT, PATCH, DELETE | Ordres ; `PATCH {"statut": "terminee"}` envoie l'e-mail au client |
| `/api/ordres/{id}/ajouter-piece/` | POST `{"piece": 8, "quantite": 2}` | Sort une pièce du stock (400 si stock insuffisant) |
| `/api/statistiques/` | GET | Chiffres du tableau de bord |

Comme les pages, l'API est ouverte sans connexion : à protéger avant toute mise en ligne.
Vérifier le schéma : `python manage.py spectacular --validate --file schema.yml`.

## Envoyer de vrais e-mails avec Brevo

Par défaut les e-mails s'affichent dans le terminal du serveur. Pour les envoyer
vraiment, créer un compte Brevo (ex-Sendinblue), valider une adresse d'expéditeur,
puis, dans le terminal avant `runserver` :

```powershell
$env:EMAIL_HOST_USER = "votre-identifiant@smtp-brevo.com"
$env:EMAIL_HOST_PASSWORD = "votre-cle-smtp"
$env:DEFAULT_FROM_EMAIL = "GarageFix <adresse-validee@exemple.com>"
python manage.py runserver
```

Le mot de passe n'est jamais écrit dans `settings.py`.

## Structure

```
garagefix/        réglages (settings.py) et URLs principales
atelier/          clients, véhicules, mécaniciens, ordres de réparation
gestion/          services, stock de pièces, tableau de bord
api/              API REST (serializers, viewsets) + Swagger
templates/        base.html, form.html, confirm_delete.html (communs)
```
