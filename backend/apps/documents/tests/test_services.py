from datetime import datetime

from django.test import SimpleTestCase

from apps.documents.services import build_pdf, extract_variables, render_content


class ExtractVariablesTests(SimpleTestCase):
    def test_returns_variables_in_order_without_duplicates(self):
        content = "{{ b }} then {{ a }} then {{ b }} again"
        self.assertEqual(extract_variables(content), ["b", "a"])

    def test_accepts_optional_whitespace_inside_braces(self):
        self.assertEqual(extract_variables("{{x}} {{ y }} {{   z   }}"), ["x", "y", "z"])

    def test_ignores_invalid_names(self):
        content = "{{ nom client }} {{ }} {{ nom-client }} {nom} {{ valid_name1 }}"
        self.assertEqual(extract_variables(content), ["valid_name1"])

    def test_empty_content(self):
        self.assertEqual(extract_variables(""), [])
        self.assertEqual(extract_variables(None), [])


class RenderContentTests(SimpleTestCase):
    def test_replaces_every_occurrence(self):
        rendered = render_content("{{ nom }} et {{nom}}", {"nom": "Dupont"})
        self.assertEqual(rendered, "Dupont et Dupont")

    def test_leaves_unknown_variables_untouched(self):
        self.assertEqual(render_content("{{ inconnue }}", {}), "{{ inconnue }}")

    def test_values_are_not_evaluated_as_templates(self):
        # A value must be inserted literally, never re-processed or executed.
        values = {"nom": "{{ montant }} {% if True %}x{% endif %}", "montant": "999"}
        rendered = render_content("{{ nom }}", values)
        self.assertEqual(rendered, "{{ montant }} {% if True %}x{% endif %}")


class BuildPdfTests(SimpleTestCase):
    generated_at = datetime(2026, 12, 2, 10, 30)

    def test_returns_a_pdf(self):
        pdf = build_pdf("Titre", "Corps du document.", self.generated_at)
        self.assertTrue(pdf.startswith(b"%PDF"))

    def test_escapes_markup_and_special_characters(self):
        # Unescaped "<" or "&" would make ReportLab's paragraph parser fail.
        body = "Jean <b>Dupont</b> & Fils < 100 % > « ok » €\n\nSecond paragraph"
        pdf = build_pdf("Titre <i> & co", body, self.generated_at)
        self.assertTrue(pdf.startswith(b"%PDF"))

    def test_long_body_spans_several_pages(self):
        body = "\n\n".join(["Lorem ipsum dolor sit amet. " * 20] * 30)
        pdf = build_pdf("Long", body, self.generated_at)
        self.assertGreater(pdf.count(b"/Type /Page\n"), 1)
