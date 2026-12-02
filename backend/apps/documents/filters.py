import django_filters

from .models import GeneratedDocument


class GeneratedDocumentFilter(django_filters.FilterSet):
    """History filters: ?template=<id>&created_after=YYYY-MM-DD&created_before=YYYY-MM-DD"""

    # Bounds are inclusive and compared on the local date of generation.
    created_after = django_filters.DateFilter(
        field_name="created_at", lookup_expr="date__gte"
    )
    created_before = django_filters.DateFilter(
        field_name="created_at", lookup_expr="date__lte"
    )

    class Meta:
        model = GeneratedDocument
        fields = ["template", "created_after", "created_before"]
