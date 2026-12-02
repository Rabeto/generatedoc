from django.utils import timezone
from rest_framework import status

from apps.documents.models import GeneratedDocument

from .base import DEBT_VALUES, TenantAPITestCase

LIST_URL = "/api/documents/generated/"


class HistoryTestCase(TenantAPITestCase):
    def generate(self, template, client=None, values=None):
        client = client or self.client_a
        response = client.post(
            f"/api/documents/templates/{template.id}/generate/",
            {"values": values or DEBT_VALUES},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return GeneratedDocument.objects.get(pk=response.data["id"])


class HistoryListTests(HistoryTestCase):
    def setUp(self):
        super().setUp()
        self.debt = self.create_template()
        self.letter = self.create_template(name="Courrier type", content="Bonjour {{ nom }}")
        self.first = self.generate(self.debt)
        self.second = self.generate(self.letter, values={"nom": "Martin"})

    def test_lists_own_documents_newest_first(self):
        response = self.client_a.get(LIST_URL)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([d["id"] for d in response.data["results"]], [self.second.id, self.first.id])

    def test_filters(self):
        today = timezone.localdate().isoformat()
        cases = {
            "template": ({"template": self.debt.id}, [self.first.id]),
            "created_after today": ({"created_after": today}, [self.second.id, self.first.id]),
            "created_before 2000": ({"created_before": "2000-01-01"}, []),
            "search": ({"search": "courrier"}, [self.second.id]),
        }
        for label, (params, expected) in cases.items():
            with self.subTest(filter=label):
                response = self.client_a.get(LIST_URL, params)
                self.assertEqual([d["id"] for d in response.data["results"]], expected)

    def test_invalid_date_filter_returns_400(self):
        response = self.client_a.get(LIST_URL, {"created_after": "not-a-date"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_history_is_read_only(self):
        detail = f"{LIST_URL}{self.first.id}/"

        self.assertEqual(self.client_a.post(LIST_URL, {}).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(self.client_a.delete(detail).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_history_is_kept_when_the_template_is_deleted(self):
        self.debt.delete()
        response = self.client_a.get(f"{LIST_URL}{self.first.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["template"])
        self.assertEqual(response.data["template_name"], "Reconnaissance de dette")


class HistoryIsolationTests(HistoryTestCase):
    def setUp(self):
        super().setUp()
        self.document_a = self.generate(self.create_template())

    def test_other_tenant_sees_nothing(self):
        list_response = self.client_b.get(LIST_URL)
        detail = self.client_b.get(f"{LIST_URL}{self.document_a.id}/")
        download = self.client_b.get(f"{LIST_URL}{self.document_a.id}/download/")

        self.assertEqual(list_response.data["count"], 0)
        self.assertEqual(detail.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(download.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_without_organization_is_forbidden(self):
        response = self.authenticated_client(self.orphan).get(LIST_URL)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class DownloadTests(HistoryTestCase):
    def setUp(self):
        super().setUp()
        self.document = self.generate(self.create_template())
        self.url = f"{LIST_URL}{self.document.id}/download/"

    def test_downloads_the_pdf_as_an_attachment(self):
        response = self.client_a.get(self.url)
        content = b"".join(response.streaming_content)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")
        expected_name = f"reconnaissance-de-dette-{timezone.localdate():%Y-%m-%d}.pdf"
        self.assertEqual(response["Content-Disposition"], f'attachment; filename="{expected_name}"')
        self.assertTrue(content.startswith(b"%PDF"))

    def test_missing_file_returns_404(self):
        self.document.file.delete(save=False)

        response = self.client_a.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_media_files_are_not_publicly_served(self):
        response = self.client.get(f"/media/{self.document.file.name}")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
