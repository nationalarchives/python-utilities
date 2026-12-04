import importlib.util
import unittest

HAS_DJANGO = importlib.util.find_spec("django") is not None

if HAS_DJANGO:
    from django.template import Context, Engine


@unittest.skipUnless(HAS_DJANGO, "Django is not installed")
class TestDjangoHtmlFilter(unittest.TestCase):
    def setUp(self):
        self.engine = Engine(
            libraries={
                "tna_utilities": "tna_utilities.django.templatetags.tna_utilities",
            }
        )

    def test_escapes_output_by_default(self):
        template = self.engine.from_string(
            "{% load tna_utilities %}{{ content|tna_html }}"
        )
        self.assertEqual(
            template.render(Context({"content": "<b>Title</b>"})),
            "&lt;strong&gt;Title&lt;/strong&gt;",
        )

    def test_renders_trusted_html(self):
        template = self.engine.from_string(
            "{% load tna_utilities %}{{ content|tna_html|safe }}"
        )
        self.assertEqual(
            template.render(Context({"content": "<b>Title</b>"})),
            "<strong>Title</strong>",
        )

    def test_empty_input(self):
        template = self.engine.from_string(
            "{% load tna_utilities %}{{ content|tna_html }}"
        )
        self.assertEqual(template.render(Context({"content": ""})), "")
