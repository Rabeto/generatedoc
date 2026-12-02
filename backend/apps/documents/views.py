# TODO CANDIDAT : viewsets/vues DRF pour :
#   - CRUD sur DocumentTemplate (limité à l'organisation de l'utilisateur connecté)
#   - Un endpoint de génération, ex: POST /api/documents/templates/<id>/generate/
#     qui reçoit les valeurs des variables et renvoie le(s) fichier(s) généré(s)
#   - Liste/historique des GeneratedDocument (avec filtres par template, par date...)
#
# Rappel sécurité : filtrez toujours les querysets sur
# `self.request.user.organization` pour respecter l'isolation multi-tenant.

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import DocumentTemplate
from .permissions import HasOrganization
from .serializers import DocumentTemplateSerializer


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
