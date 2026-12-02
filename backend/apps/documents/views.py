# TODO CANDIDAT : viewsets/vues DRF pour :
#   - CRUD sur DocumentTemplate (limité à l'organisation de l'utilisateur connecté)
#   - Un endpoint de génération, ex: POST /api/documents/templates/<id>/generate/
#     qui reçoit les valeurs des variables et renvoie le(s) fichier(s) généré(s)
#   - Liste/historique des GeneratedDocument (avec filtres par template, par date...)
#
# Rappel sécurité : filtrez toujours les querysets sur
# `self.request.user.organization` pour respecter l'isolation multi-tenant.

from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import DocumentTemplate, GeneratedDocument
from .permissions import HasOrganization
from .serializers import (
    DocumentTemplateSerializer,
    GenerateDocumentSerializer,
    GeneratedDocumentSerializer,
)
from .services import build_pdf, render_content


class DocumentTemplateViewSet(viewsets.ModelViewSet):
    """CRUD on the document templates of the current user's organization.

    Templates of other organizations are excluded from the queryset, so any
    access to them by id returns 404 (their existence is not disclosed).
    """

    serializer_class = DocumentTemplateSerializer
    permission_classes = [IsAuthenticated, HasOrganization]
    filterset_fields = ["category"]
    search_fields = ["name", "content"]
    ordering_fields = ["name", "created_at", "updated_at"]

    def get_queryset(self):
        return DocumentTemplate.objects.filter(
            organization=self.request.user.organization
        ).select_related("owner")

    def perform_create(self, serializer):
        serializer.save(
            organization=self.request.user.organization, owner=self.request.user
        )

    @action(detail=True, methods=["post"])
    def generate(self, request, pk=None):
        """Fill the template with the submitted values, render a PDF and
        store it in the organization's history."""
        # Scoped by get_queryset(): another tenant's template returns 404.
        template = self.get_object()
        input_serializer = GenerateDocumentSerializer(
            data=request.data, context={"template": template}
        )
        input_serializer.is_valid(raise_exception=True)
        values = input_serializer.validated_data["values"]

        content = render_content(template.content, values)
        pdf = build_pdf(template.name, content, timezone.localtime())

        document = GeneratedDocument(
            organization=request.user.organization,
            template=template,
            template_name=template.name,
            content=content,
            values=values,
            generated_by=request.user,
        )
        # The file is written before the row; remove it if the insert fails
        # so no orphan PDF is left in storage.
        document.file.save("document.pdf", ContentFile(pdf), save=False)
        try:
            with transaction.atomic():
                document.save()
        except Exception:
            document.file.delete(save=False)
            raise

        output = GeneratedDocumentSerializer(document, context={"request": request})
        return Response(output.data, status=status.HTTP_201_CREATED)
