# TODO CANDIDAT : déclarez ici les routes de l'app documents
# (ex: via un DefaultRouter DRF si vous utilisez des ViewSets).
from django.urls import path

urlpatterns = []

from django.urls import include
from rest_framework.routers import DefaultRouter

from .views import DocumentTemplateViewSet

router = DefaultRouter()
router.register("templates", DocumentTemplateViewSet, basename="template")

urlpatterns += [path("", include(router.urls))]
