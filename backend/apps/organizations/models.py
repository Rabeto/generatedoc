from django.db import models


class Organization(models.Model):
    """A tenant: a law firm, fund, family office, etc.

    All templates and generated documents belong to an Organization so
    that data is isolated between tenants (multi-tenant SaaS).
    """

    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
