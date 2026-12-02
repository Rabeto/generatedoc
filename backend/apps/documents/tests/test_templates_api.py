from rest_framework import status
from rest_framework.test import APIClient

from apps.documents.models import DocumentTemplate

from .base import TenantAPITestCase

LIST_URL = "/api/documents/templates/"


def detail_url(template_id):
    return f"{LIST_URL}{template_id}/"


class TemplateCrudTests(TenantAPITestCase):
    def test_create_sets_organization_and_owner_from_the_authenticated_user(self):
        payload = {
            "name": "Courrier",
            "content": "Bonjour {{ nom }}",
            "organization": self.org_b.id,
            "owner": self.bob.id,
        }
        response = self.client_a.post(LIST_URL, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        template = DocumentTemplate.objects.get(pk=response.data["id"])
        self.assertEqual(template.organization, self.org_a)
        self.assertEqual(template.owner, self.alice)
        self.assertEqual(response.data["variables"], ["nom"])

    def test_create_rejects_blank_name_and_content(self):
        response = self.client_a.post(LIST_URL, {"name": " ", "content": ""}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertIn("content", response.data)

    def test_partial_update_recomputes_variables(self):
        template = self.create_template()
        response = self.client_a.patch(
            detail_url(template.id), {"content": "{{ x }} et {{ y }}"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["variables"], ["x", "y"])

    def test_organization_cannot_be_changed_by_update(self):
        template = self.create_template()
        self.client_a.patch(detail_url(template.id), {"organization": self.org_b.id}, format="json")

        template.refresh_from_db()
        self.assertEqual(template.organization, self.org_a)

    def test_delete(self):
        template = self.create_template()
        response = self.client_a.delete(detail_url(template.id))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(DocumentTemplate.objects.filter(pk=template.id).exists())

    def test_search_and_category_filter(self):
        self.create_template(name="Reconnaissance de dette", category="Dette")
        self.create_template(name="Mise en demeure", category="Courrier", content="{{ a }}")

        search = self.client_a.get(LIST_URL, {"search": "demeure"})
        category = self.client_a.get(LIST_URL, {"category": "Dette"})

        self.assertEqual([t["name"] for t in search.data["results"]], ["Mise en demeure"])
        self.assertEqual([t["name"] for t in category.data["results"]], ["Reconnaissance de dette"])


class TemplateTenantIsolationTests(TenantAPITestCase):
    def setUp(self):
        super().setUp()
        self.template_a = self.create_template()

    def test_list_only_contains_own_organization_templates(self):
        self.create_template(organization=self.org_b, name="Modèle de B")

        response = self.client_a.get(LIST_URL)

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.template_a.id)

    def test_other_tenant_gets_404_on_every_detail_action(self):
        url = detail_url(self.template_a.id)
        requests = {
            "retrieve": lambda: self.client_b.get(url),
            "update": lambda: self.client_b.put(url, {"name": "x", "content": "x"}, format="json"),
            "partial_update": lambda: self.client_b.patch(url, {"name": "x"}, format="json"),
            "destroy": lambda: self.client_b.delete(url),
        }
        for action, send in requests.items():
            with self.subTest(action=action):
                self.assertEqual(send().status_code, status.HTTP_404_NOT_FOUND)

        self.template_a.refresh_from_db()
        self.assertEqual(self.template_a.name, "Reconnaissance de dette")

    def test_user_without_organization_is_forbidden(self):
        response = self.authenticated_client(self.orphan).get(LIST_URL)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_anonymous_user_is_unauthorized(self):
        response = APIClient().get(LIST_URL)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
