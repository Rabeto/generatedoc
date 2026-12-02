from django.contrib import admin
from .models import Organization


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "created_at")
    # Open the edit page from the name rather than from the technical id.
    list_display_links = ("name",)
