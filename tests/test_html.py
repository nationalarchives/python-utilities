import unittest

from flask import Flask, render_template_string
from jinja2 import Environment

from tna_utilities.html import tna_html


class TestHtml(unittest.TestCase):
    def test_transformations(self):
        self.assertEqual(
            tna_html(
                '<ul><li data-block-key="abc"><b>Title</b><br/>'
                '<a href="https://example.com/">Link</a>'
                '<footnote id="note-1">[1]</footnote></li></ul>'
            ),
            '<ul class="tna-ul"><li><strong>Title</strong><br>'
            '<a rel="noreferrer nofollow noopener" href="https://example.com/">'
            'Link</a><sup data-footnoteid="note-1">'
            '<a rel="noreferrer nofollow noopener" href="#footnote-note-1" '
            'class="tna-footnote" title="Footnote 1">[1]</a></sup></li></ul>',
        )


class TestJinjaHtmlFilter(unittest.TestCase):
    def setUp(self):
        self.env = Environment(autoescape=True)
        self.env.filters["tna_html"] = tna_html

    def test_escapes_output_by_default(self):
        template = self.env.from_string("{{ content|tna_html }}")
        self.assertEqual(
            template.render(content="<b>Title</b>"),
            "&lt;strong&gt;Title&lt;/strong&gt;",
        )

    def test_renders_trusted_html(self):
        template = self.env.from_string("{{ content|tna_html|safe }}")
        self.assertEqual(
            template.render(content="<b>Title</b>"), "<strong>Title</strong>"
        )

    def test_empty_input(self):
        template = self.env.from_string("{{ content|tna_html }}")
        self.assertEqual(template.render(content=""), "")

    def test_flask_registration(self):
        app = Flask(__name__)
        app.add_template_filter(tna_html)
        with app.app_context():
            self.assertEqual(
                render_template_string(
                    "{{ content|tna_html|safe }}", content="<b>Title</b>"
                ),
                "<strong>Title</strong>",
            )
