"""
=====================================================================
 TODO CANDIDAT — Module "Templates & Génération de documents"
=====================================================================

C'est ici que se trouve le cœur du test technique. Rien n'est encore
implémenté : à vous de modéliser, exposer une API DRF, et brancher le
frontend Angular fourni.

Objectif fonctionnel :
  - Un utilisateur peut créer un "modèle de document" (DocumentTemplate)
    contenant du texte avec des variables, ex :
        "Je soussigné {{ nom_client }}, domicilié à {{ adresse }},
         reconnais devoir la somme de {{ montant }} euros à la date
         du {{ date }}."
  - Le système doit être capable de détecter automatiquement les
    variables présentes dans le texte du template (regex sur
    {{ variable }}).
  - Un utilisateur peut ensuite "générer" un document à partir d'un
    template : il remplit un formulaire avec les valeurs des
    variables, et reçoit en retour un fichier généré (.docx et/ou
    .pdf — voir README pour le choix retenu).
  - Chaque document généré doit être conservé (GeneratedDocument) avec
    un historique consultable.
  - Isolation multi-tenant : un utilisateur ne doit voir/manipuler
    que les templates et documents de SA organisation
    (request.user.organization).

Suggestion de modèles (libre à vous d'adapter) :

    class DocumentTemplate(models.Model):
        organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="templates")
        owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
        name = models.CharField(max_length=255)
        category = models.CharField(max_length=100, blank=True)
        content = models.TextField()  # le texte du template avec {{ variables }}
        created_at = models.DateTimeField(auto_now_add=True)
        updated_at = models.DateTimeField(auto_now=True)

    class GeneratedDocument(models.Model):
        template = models.ForeignKey(DocumentTemplate, on_delete=models.CASCADE, related_name="generated_documents")
        generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
        values = models.JSONField()  # les valeurs saisies pour chaque variable
        file_docx = models.FileField(upload_to="generated/docx/", null=True, blank=True)
        file_pdf = models.FileField(upload_to="generated/pdf/", null=True, blank=True)
        created_at = models.DateTimeField(auto_now_add=True)

Pistes pour la génération de fichiers :
  - `docxtpl` (déjà dans requirements.txt) permet de générer un .docx
    à partir d'un template Word contenant des jinja-like {{ variables }}.
    Alternative plus simple pour ce test : générer le .docx directement
    avec `python-docx` en remplaçant le texte, ou même plus simple
    encore, écrire un texte brut converti en .docx via `docxtpl` avec
    un template minimal généré à la volée.
  - Pour le .pdf, `docx2pdf` (conversion via LibreOffice/MS Word) a été
    volontairement écarté du squelette (dépendance système trop lourde
    à installer). Utilisez une alternative comme `reportlab` ou
    `weasyprint` (pure Python, pas de dépendance système), à ajouter
    vous-même dans requirements.txt.

Vous êtes libres d'adapter cette proposition de modélisation tant que
le comportement fonctionnel ci-dessus est respecté.
"""

# from django.conf import settings
# from django.db import models
# from apps.organizations.models import Organization
#
# class DocumentTemplate(models.Model):
#     ...
#
# class GeneratedDocument(models.Model):
#     ...


import uuid

from django.conf import settings
from django.db import models

from apps.organizations.models import Organization

from .services import extract_variables


class DocumentTemplate(models.Model):
    """A reusable document body containing {{ variables }}, owned by a tenant."""

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="templates"
    )
    # Keep the template if its author is deleted.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="document_templates",
    )
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=100, blank=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name

    @property
    def variables(self) -> list[str]:
        return extract_variables(self.content)


def generated_document_upload_to(instance, filename):
    # Random file name so documents cannot be guessed from their URL.
    return f"generated/{instance.organization_id}/{uuid.uuid4().hex}.pdf"


class GeneratedDocument(models.Model):
    """A document produced from a template, kept for the history."""

    # Denormalized tenant so history stays scoped even if the template is deleted.
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="generated_documents"
    )
    template = models.ForeignKey(
        DocumentTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_documents",
    )
    # Snapshots: the history must stay readable after the template changes.
    template_name = models.CharField(max_length=255)
    content = models.TextField()
    values = models.JSONField(default=dict)
    file = models.FileField(upload_to=generated_document_upload_to)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_documents",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["organization", "-created_at"])]

    def __str__(self):
        return f"{self.template_name} ({self.created_at:%Y-%m-%d %H:%M})"
