# TODO CANDIDAT (optionnel) : enregistrez vos modèles dans l'admin Django
# pour faciliter vos tests manuels pendant le développement.
from django.contrib import admin

from .models import DocumentTemplate, GeneratedDocument


@admin.register(DocumentTemplate)
class DocumentTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "organization", "owner", "updated_at")
    list_filter = ("organization", "category")
    search_fields = ("name", "content")
    readonly_fields = ("variables", "created_at", "updated_at")


@admin.register(GeneratedDocument)
class GeneratedDocumentAdmin(admin.ModelAdmin):
    list_display = ("template_name", "organization", "generated_by", "created_at")
    list_filter = ("organization",)
    search_fields = ("template_name",)
    readonly_fields = ("created_at",)
