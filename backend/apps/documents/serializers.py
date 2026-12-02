# TODO CANDIDAT : serializers pour DocumentTemplate et GeneratedDocument.
# Pensez notamment à :
#   - exposer la liste des variables détectées dans un template (via une
#     méthode/serializer field calculée, ex: SerializerMethodField)
#   - valider que toutes les variables requises sont fournies lors de la
#     génération d'un document

from rest_framework import serializers
from rest_framework.reverse import reverse
from .models import DocumentTemplate, GeneratedDocument

# Upper bounds to reject abusive payloads early.
MAX_CONTENT_LENGTH = 50_000
MAX_VALUE_LENGTH = 2_000


class DocumentTemplateSerializer(serializers.ModelSerializer):
    variables = serializers.ListField(
        child=serializers.CharField(), read_only=True
    )
    owner_username = serializers.SerializerMethodField()

    class Meta:
        model = DocumentTemplate
        fields = (
            "id",
            "name",
            "category",
            "content",
            "variables",
            "owner",
            "owner_username",
            "organization",
            "created_at",
            "updated_at",
        )
        # Tenant and author are always set server-side from request.user,
        # never trusted from the request body.
        read_only_fields = ("owner", "organization", "created_at", "updated_at")
        extra_kwargs = {"content": {"max_length": MAX_CONTENT_LENGTH}}

    def get_owner_username(self, obj) -> str | None:
        return obj.owner.username if obj.owner else None


class GenerateDocumentSerializer(serializers.Serializer):
    """Input of the generation endpoint: one value per template variable.

    Expects the template in the serializer context: context={"template": ...}.
    """

    values = serializers.DictField(
        child=serializers.CharField(
            max_length=MAX_VALUE_LENGTH, allow_blank=True, trim_whitespace=True
        )
    )

    def validate_values(self, values: dict) -> dict:
        variables = self.context["template"].variables
        missing = [name for name in variables if not values.get(name)]
        if missing:
            raise serializers.ValidationError(
                {"missing": missing, "detail": "Some variables have no value."}
            )
        # Keep only the template variables, silently dropping unknown keys.
        return {name: values[name] for name in variables}


class GeneratedDocumentSerializer(serializers.ModelSerializer):
    generated_by_username = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = GeneratedDocument
        fields = (
            "id",
            "template",
            "template_name",
            "content",
            "values",
            "generated_by",
            "generated_by_username",
            "created_at",
            "download_url",
        )
        read_only_fields = fields

    def get_generated_by_username(self, obj) -> str | None:
        return obj.generated_by.username if obj.generated_by else None

    def get_download_url(self, obj) -> str | None:
        # Authenticated download endpoint, never the raw /media/ file URL.
        if obj.pk is None:
            return None
        return reverse(
            "generated-document-download",
            args=[obj.pk],
            request=self.context.get("request"),
        )
