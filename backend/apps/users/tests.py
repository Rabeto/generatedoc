from django.db import IntegrityError, transaction
from django.utils.crypto import get_random_string
from rest_framework import serializers, status
from rest_framework.test import APITestCase

from apps.organizations.models import Organization
from apps.users.models import User
from apps.users.serializers import RegisterSerializer

REGISTER_URL = "/api/auth/register/"
PASSWORD = get_random_string(20)


def payload(username, organization_name):
    return {
        "username": username,
        "email": f"{username}@example.com",
        "password": PASSWORD,
        "organization_name": organization_name,
    }


class RegistrationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.existing = Organization.objects.create(name="Demo Organization")

    def test_sign_up_creates_a_new_organization(self):
        response = self.client.post(REGISTER_URL, payload("eve", "Cabinet Eve"), format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="eve")
        self.assertEqual(user.organization.name, "Cabinet Eve")
        self.assertNotEqual(user.organization, self.existing)

    def test_cannot_join_an_existing_organization_by_name(self):
        for name in ("Demo Organization", "demo organization", "  DEMO Organization  "):
            with self.subTest(name=name):
                response = self.client.post(REGISTER_URL, payload("mallory", name), format="json")

                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("organization_name", response.data)
        self.assertFalse(User.objects.filter(username="mallory").exists())
        self.assertEqual(self.existing.members.count(), 0)

    def test_concurrent_sign_up_is_caught_by_the_database_constraint(self):
        # Simulates two requests that both passed validation: create() runs
        # without validate_organization_name and must still refuse.
        data = {
            "username": "race",
            "email": "race@example.com",
            "password": PASSWORD,
            "organization_name": "DEMO ORGANIZATION",
        }
        with self.assertRaises(serializers.ValidationError) as error:
            RegisterSerializer().create(data)

        self.assertIn("organization_name", error.exception.detail)
        self.assertFalse(User.objects.filter(username="race").exists())
        self.assertEqual(Organization.objects.count(), 1)

    def test_new_user_can_log_in(self):
        self.client.post(REGISTER_URL, payload("eve", "Cabinet Eve"), format="json")

        response = self.client.post(
            "/api/auth/login/", {"username": "eve", "password": PASSWORD}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["user"]["organization_name"], "Cabinet Eve")


class OrganizationConstraintTests(APITestCase):
    def test_organization_names_are_unique_case_insensitively(self):
        Organization.objects.create(name="Cabinet Test")

        with self.assertRaises(IntegrityError), transaction.atomic():
            Organization.objects.create(name="CABINET TEST")
