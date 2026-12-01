from django import template

from tna_utilities.html import tna_html

register = template.Library()
register.filter("tna_html", tna_html)
