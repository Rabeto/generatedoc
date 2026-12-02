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

---

## 🛠️ Réalisation — choix techniques

### Lancer le projet et les tests

```bash
cp backend/.env.example backend/.env
docker compose up --build
docker compose exec backend python manage.py test   # 40 tests
```

> Sous Windows, si une modification de code n'est pas prise en compte
> (rechargement automatique non déclenché à travers le volume Docker) :
> `docker compose restart backend` ou `docker compose restart frontend`.

### API (`/api/documents/`)

| Méthode | URL | Rôle |
|---|---|---|
| GET / POST | `templates/` | liste (pagination, `?search=`, `?category=`, `?ordering=`) / création |
| GET / PUT / PATCH / DELETE | `templates/{id}/` | détail / modification / suppression |
| POST | `templates/{id}/generate/` | génère le PDF à partir de `{"values": {...}}` |
| GET | `generated/` | historique (`?template=`, `?created_after=`, `?created_before=`, `?search=`) |
| GET | `generated/{id}/` | détail d'un document généré |
| GET | `generated/{id}/download/` | téléchargement authentifié du PDF |

Erreurs : `400` (validation, ex. `{"values": {"missing": ["adresse"]}}`),
`401` (non connecté), `403` (utilisateur sans organisation),
`404` (ressource inexistante **ou d'une autre organisation**), `405` (historique en lecture seule).

### Modélisation

- **`DocumentTemplate`** : organisation, auteur, nom, catégorie, contenu.
  Les variables ne sont pas stockées : elles sont **calculées** à partir du
  texte (`{{ nom }}`, regex `\{\{\s*(\w+)\s*\}\}`, ordre d'apparition, sans doublon).
- **`GeneratedDocument`** : porte **sa propre organisation** et une **copie**
  du nom du modèle, du texte final et des valeurs saisies. L'historique reste
  ainsi exact et isolé même si le modèle est modifié ou supprimé
  (`on_delete=SET_NULL`).
- PDF stockés sous un nom aléatoire (`generated/<organisation>/<uuid>.pdf`),
  index `(organization, -created_at)` pour l'historique.
- Nom d'organisation **unique sans tenir compte de la casse** (contrainte en base).

### Génération PDF : ReportLab

| Option | Pourquoi |
|---|---|
| **ReportLab** ✅ | Python pur (installation par `pip`, aucun paquet système), mise en page automatique (paragraphes, sauts de page), bibliothèque mature |
| WeasyPrint ❌ | nécessite Pango/Cairo dans l'image Docker |
| docxtpl + docx2pdf ❌ | conversion via Word/LibreOffice ; moteur Jinja exposé au texte saisi par l'utilisateur |

Version **4.5.1** : ReportLab 5 exige `Pillow>=13`, incompatible avec
`Pillow==10.4.0` fourni par le squelette.

### Sécurité

- **Isolation multi-tenant** : chaque `get_queryset()` est filtré sur
  `request.user.organization` ; `organization` et `owner` sont fixés côté
  serveur, jamais lus dans la requête. Un accès à une ressource d'une autre
  organisation renvoie `404`.
- **Inscription** : le squelette utilisait `get_or_create` sur le nom de
  l'organisation, ce qui permettait de **rejoindre un cabinet existant** en
  tapant son nom. Corrigé : une inscription crée toujours une nouvelle
  organisation (refus d'un nom existant, création atomique, contrainte unique en base).
- **Fichiers** : `/media/` n'est plus servi publiquement ; le seul accès aux
  PDF est l'endpoint `download/`, authentifié et filtré par organisation.
- **Injection** : le texte des modèles n'est jamais évalué par un moteur de
  templates (substitution par regex) ; il est échappé avant ReportLab.
- **Validation** : variables manquantes ou vides refusées, clés inconnues
  ignorées, tailles maximales (contenu 50 000, valeur 2 000 caractères).
- **Frontend** : le JWT n'est envoyé qu'à l'API (jamais aux endpoints publics
  ni à un autre domaine) ; un token expiré est renouvelé automatiquement et
  la requête rejouée.

### Frontend (Angular 18)

- Composants standalone, **signals**, `OnPush`, nouveau control flow (`@if`, `@for`).
- **Modèles** : liste avec recherche et pagination, formulaire typé
  (Reactive Forms), insertion de `{{ variable }}` **à la position du curseur**,
  détection des variables en direct.
- **Documents** : `FormGroup` **construit dynamiquement** (un champ par
  variable du modèle), aperçu en direct du document, génération puis
  téléchargement automatique, historique filtrable (modèle, période,
  recherche) avec téléchargement.
- États gérés partout : chargement, vide, erreur avec « Réessayer », succès.

### Tests

40 tests backend : détection et rendu des variables, PDF, CRUD, **isolation
entre organisations**, génération (dont le nettoyage du fichier si
l'enregistrement en base échoue), historique, téléchargement, `/media/`
fermé, faille d'inscription (y compris inscriptions simultanées).

### Limites et améliorations possibles

- **Typage des variables** : aujourd'hui toutes les variables sont du texte
  libre. Permettre de choisir leur type (texte, date, nombre, montant, e-mail,
  liste de choix…), par exemple avec une syntaxe `{{ date_pret:date }}` ou un
  réglage par variable dans le modèle, afin d'afficher le bon champ dans le
  formulaire (sélecteur de date, champ numérique…), de valider la saisie côté
  frontend et backend, et de formater la valeur dans le PDF (date en
  `JJ/MM/AAAA`, montant `12 500,00 €`).
- **Catégories dans une table séparée** : la catégorie est aujourd'hui un
  texte libre sur le modèle (risque de doublons comme « Contrat » /
  « contrats »). Une table `Category` propre à chaque organisation (clé
  étrangère depuis `DocumentTemplate`, nom unique par organisation) permettrait
  de gérer la liste des catégories, de proposer un menu déroulant dans le
  formulaire et de filtrer de façon fiable.
- Génération **asynchrone** (Celery + Redis) pour de gros documents ou des volumes importants.
- Stockage objet (S3) avec URL signées et durée de vie courte.
- Rôles au sein d'une organisation et **invitations** pour rejoindre un cabinet.
- Versionnement des modèles, export `.docx`, police TTF embarquée pour les alphabets non latins.
- Tests frontend (unitaires et end-to-end) et intégration continue.
- Production : `DEBUG=0`, `gunicorn`, `DJANGO_SECRET_KEY` longue et aléatoire
  (la clé de `.env.example` est trop courte pour signer les JWT en HS256 :
  avertissement `InsecureKeyLengthWarning` en développement).
- Corrigé au passage : `entrypoint.sh` est converti en fins de ligne Unix
  au build de l'image (sinon le conteneur ne démarre pas après un clone sous Windows).