from rest_framework.permissions import BasePermission


class HasOrganization(BasePermission):
    """Allow access only to users attached to an organization (tenant).

    Every documents query is scoped to request.user.organization, so a user
    without one (e.g. a superuser created from the CLI) must not get through.
    """

    message = "Your account is not attached to any organization."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.organization_id)
