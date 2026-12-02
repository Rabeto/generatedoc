import shutil
import tempfile

from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from apps.documents.models import DocumentTemplate
from apps.organizations.models import Organization
from apps.users.models import User

DEBT_CONTENT = (
    "Je soussigné {{ nom_client }}, domicilié à {{ adresse }}, reconnais devoir "
    "la somme de {{ montant }} euros.\n\nSignature : {{ nom_client }}"
)
DEBT_VALUES = {"nom_client": "Jean Dupont", "adresse": "12 rue de Paris", "montant": "1500"}


class TenantAPITestCase(APITestCase):
    """Two tenants (A and B), one user each, a user without organization,
    and an isolated MEDIA_ROOT so generated files never touch real storage."""

    @classmethod
    def setUpClass(cls):
        cls._media_root = tempfile.mkdtemp(prefix="docgen-tests-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_root)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_root, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        cls.org_a = Organization.objects.create(name="Cabinet A")
        cls.org_b = Organization.objects.create(name="Cabinet B")
        cls.alice = User.objects.create_user("alice", password="x", organization=cls.org_a)
        cls.bob = User.objects.create_user("bob", password="x", organization=cls.org_b)
        cls.orphan = User.objects.create_user("orphan", password="x")

    def setUp(self):
        self.client_a = self.authenticated_client(self.alice)
        self.client_b = self.authenticated_client(self.bob)

    @staticmethod
    def authenticated_client(user):
        client = APIClient()
        client.force_authenticate(user)
        return client

    def create_template(self, organization=None, **kwargs):
        organization = organization or self.org_a
        defaults = {
            "name": "Reconnaissance de dette",
            "content": DEBT_CONTENT,
            "owner": self.alice if organization == self.org_a else self.bob,
        }
        defaults.update(kwargs)
        return DocumentTemplate.objects.create(organization=organization, **defaults)
