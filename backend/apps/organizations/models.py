from django.db import models
from django.db.models.functions import Lower


class Organization(models.Model):
    """A tenant: a law firm, fund, family office, etc.

    All templates and generated documents belong to an Organization so
    that data is isolated between tenants (multi-tenant SaaS).
    """

    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        # One tenant per name, case-insensitively, enforced by the database
        # so that concurrent sign-ups cannot create (or join) a duplicate.
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique_organization_name_ci",
                violation_error_message="An organization with this name already exists.",
            )
        ]

    def __str__(self):
        return self.name
