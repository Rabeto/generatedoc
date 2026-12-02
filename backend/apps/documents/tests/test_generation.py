import os
from unittest import mock

from django.conf import settings
from django.db import IntegrityError
from rest_framework import status

from apps.documents.models import GeneratedDocument

from .base import DEBT_VALUES, TenantAPITestCase


def generate_url(template_id):
    return f"/api/documents/templates/{template_id}/generate/"


def stored_files():
    root = settings.MEDIA_ROOT
    return [os.path.join(d, f) for d, _, files in os.walk(root) for f in files]


class GenerateDocumentTests(TenantAPITestCase):
    def setUp(self):
        super().setUp()
        self.template = self.create_template()

    def test_generates_and_stores_a_pdf(self):
        payload = {"values": {**DEBT_VALUES, "unknown": "ignored"}}
        response = self.client_a.post(generate_url(self.template.id), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        document = GeneratedDocument.objects.get(pk=response.data["id"])
        self.assertEqual(document.organization, self.org_a)
        self.assertEqual(document.generated_by, self.alice)
        self.assertEqual(document.template_name, "Reconnaissance de dette")
        self.assertEqual(document.values, DEBT_VALUES)
        self.assertIn("Je soussigné Jean Dupont", document.content)
        self.assertIn("Signature : Jean Dupont", document.content)
        with document.file.open("rb") as pdf:
            self.assertTrue(pdf.read().startswith(b"%PDF"))
        self.assertTrue(response.data["download_url"].endswith(f"/generated/{document.id}/download/"))

    def test_missing_or_blank_values_return_400_with_the_list(self):
        payload = {"values": {"nom_client": "Jean", "adresse": "   "}}
        response = self.client_a.post(generate_url(self.template.id), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["values"]["missing"], ["adresse", "montant"])
        self.assertFalse(GeneratedDocument.objects.exists())

    def test_invalid_payloads_return_400(self):
        cases = {
            "no body": {},
            "values not an object": {"values": "text"},
            "value too long": {"values": {**DEBT_VALUES, "adresse": "x" * 2001}},
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                response = self.client_a.post(generate_url(self.template.id), payload, format="json")
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_other_tenant_cannot_generate_from_the_template(self):
        response = self.client_b.post(
            generate_url(self.template.id), {"values": DEBT_VALUES}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(GeneratedDocument.objects.exists())

    def test_pdf_file_is_removed_when_the_database_insert_fails(self):
        files_before = stored_files()
        with mock.patch.object(GeneratedDocument, "save", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.client_a.post(
                    generate_url(self.template.id), {"values": DEBT_VALUES}, format="json"
                )

        self.assertEqual(stored_files(), files_before)
