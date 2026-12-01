# Test technique — Développeur Full-Stack Senior (Angular / Django)

Bienvenue ! Ce test simule le cœur de métier d'une plateforme d'automatisation
de documents : la génération de documents à partir de modèles
réutilisables contenant des variables.

## ⚠️ Note importante

Afin de préserver l’objectif de ce test, nous vous invitons à ne pas utiliser
d’outils d’IA générative pendant la réalisation du projet. L’objectif est
d’évaluer votre propre capacité à analyser, concevoir et développer une
solution de bout en bout.

Même s’il n’existe pas de moyen parfaitement fiable de détecter de façon
certaines l’usage d’une IA, cette consigne est attendue pour garantir une
évaluation honnête et comparable des candidats.

## 🏢 Contexte

Nous éditons une plateforme SaaS d'**automatisation de documents** destinée
à des professionnels du droit et de la finance (cabinets d'avocats, fonds
d'investissement, family offices, banques privées, cabinets comptables).

Le problème que nous résolvons : dans ces métiers, une grande partie du
temps est perdue à rédiger, adapter et faire signer des documents qui se
ressemblent tous à 90 % (contrats, actes, courriers types, reconnaissances
de dette, etc.). Notre plateforme permet à un utilisateur non-technique de
**créer un modèle** de document une seule fois avec des zones variables,
puis de **générer** en quelques clics un document final personnalisé en
remplissant simplement un formulaire — sans jamais retoucher le texte à la
main — et de **retrouver l'historique** de tous les documents générés.

Ce test vous met dans la peau d'un développeur qui implémente cette brique,
la plus représentative de notre métier.

## 🧭 Parcours utilisateur attendu à la fin du test

1. L'utilisateur se connecte (déjà fonctionnel).
2. Écran **"Modèles"** : il voit les modèles de son cabinet, peut en créer
   un nouveau en rédigeant un texte libre avec des variables, par exemple :

   > *"Je soussigné {{ nom_client }}, domicilié à {{ adresse }}, reconnais
   > devoir la somme de {{ montant }} euros à la date du {{ date }}."*

   Les variables sont détectées automatiquement dans le texte.
3. Écran **"Documents"** : il choisit un modèle, et un **formulaire est
   généré automatiquement** avec un champ par variable détectée.
4. Il remplit le formulaire, clique sur **"Générer"** : l'application
   produit un fichier **PDF** téléchargeable.
5. Il retrouve ce document dans un **historique**, avec possibilité de le
   retélécharger plus tard.
6. Un utilisateur d'un autre cabinet ne doit **jamais** voir les modèles ou
   documents d'un cabinet différent du sien.

## 🎯 Objectif du test

Le squelette du projet (authentification, structure backend/frontend,
Docker) est **déjà fonctionnel**. Votre mission : implémenter le module
**"Modèles & Génération de documents"** décrit ci-dessous, côté backend
et côté frontend.

## 🧱 Stack imposée

- **Backend** : Django + Django REST Framework, PostgreSQL
- **Frontend** : Angular (standalone components, Reactive Forms, RxJS)
- **Infra** : Docker / docker-compose

## 🚀 Démarrage rapide

```bash
git clone <ce-repo>
cd docify-test
cp backend/.env.example backend/.env   # required: read by docker-compose
docker compose up --build
```

- Frontend : http://localhost:4200
- Backend / API : http://localhost:8000/api
- Admin Django : http://localhost:8000/admin (`admin` / `admin1234`, créé
  automatiquement au démarrage)

Un compte de démo est créé automatiquement (voir `entrypoint.sh`). Vous
pouvez aussi vous inscrire via l'écran `/register` du frontend, qui crée
au passage une nouvelle "organisation" (tenant).

## 📦 Ce qui est déjà fourni (ne pas re-développer)

- **Backend**
  - `apps/users` : authentification JWT complète (inscription, connexion,
    refresh token, endpoint `/me`)
  - `apps/organizations` : modèle `Organization` (tenant), chaque
    utilisateur y est rattaché
  - Configuration DRF de base (pagination, JWT, CORS, filtres)
- **Frontend**
  - Authentification complète (login, register, guard de route,
    intercepteur HTTP qui ajoute le token JWT à chaque requête)
  - Layout principal (`layout/shell.component.ts`) avec navigation
  - Routing déjà en place, y compris les routes `templates` et
    `documents` qui pointent vers des composants **stub à compléter**
  - Fichiers d'environnement (`environments/`) déjà configurés

## 🧩 Ce que vous devez implémenter

### 1. Backend — `backend/apps/documents/`

Tous les fichiers de cette app contiennent des commentaires `TODO CANDIDAT`
détaillant ce qui est attendu :

- `models.py` : modélisation de `DocumentTemplate` et `GeneratedDocument`
  (une proposition de modélisation est donnée en commentaire, libre à vous
  de l'adapter)
- `serializers.py` : sérialisation, avec détection des variables d'un
  template
- `views.py` : endpoints CRUD sur les templates + endpoint de génération
  de document
- `urls.py` : routes de l'app

**Points d'attention particuliers :**
- Isolation multi-tenant stricte (un utilisateur ne doit jamais pouvoir
  lire/modifier les templates ou documents d'une autre organisation)
- Génération réelle d'un fichier **PDF** téléchargeable (choisissez et
  justifiez la librairie de votre choix, par exemple `reportlab` ou
  `weasyprint`)
- Gestion propre des erreurs (variable requise manquante, template
  introuvable, etc.)

### 2. Frontend — `frontend/src/app/features/templates` et `.../documents`

- `templates.component.ts` : liste des modèles, formulaire de
  création/édition avec insertion de variables `{{ variable }}` et
  détection en direct des variables présentes dans le texte
- `documents.component.ts` : sélection d'un template, génération
  **dynamique** d'un formulaire (Reactive Forms) à partir des variables
  du template choisi, génération + téléchargement du document, et
  historique des documents déjà générés

N'hésitez pas à créer les fichiers annexes dont vous avez besoin
(services HTTP, modèles TypeScript, sous-composants, etc.) dans ces
mêmes dossiers ou dans `core/`.

## ✅ Critères d'évaluation

| Qualité du code | lisibilité, organisation, respect des conventions Django/Angular |
| Modélisation de données | pertinence du schéma, migrations propres |
| API design | endpoints RESTful cohérents, gestion des erreurs et des permissions |
| Sécurité | isolation multi-tenant effective, validation des entrées |
| Frontend | formulaires dynamiques, gestion d'état, UX |
| Git | historique de commits clair et progressif|

## 📝 Livraison

- Vous disposez d'1 jour pour finaliser le projet et livrer votre travail.
- Poussez votre travail sur un dépôt Git public (GitHub/GitLab).
- Envoyez le lien du dépôt par e-mail, ainsi qu'une capture d'écran du projet final.

Bonne chance !

