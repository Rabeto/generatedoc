from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.users.urls")),
    path("api/organizations/", include("apps.organizations.urls")),
    path("api/documents/", include("apps.documents.urls")),
]

# MEDIA_ROOT is intentionally not served: generated documents are private
# and only downloadable through the authenticated, tenant-scoped endpoint
# /api/documents/generated/<id>/download/.
