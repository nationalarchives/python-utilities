# HTML

`tna_utilities.html.tna_html(html)` transforms HTML to TNA-specific markup (see the function for list of conversions applied).

The same function can be registered as a filter in Jinja or Django templates.
It does **not** sanitise HTML or automatically mark the output as safe.
Autoescaping remains enabled - only use `|safe` for trusted or previously
sanitised HTML.

## Jinja

Register the function on your existing environment:

```python
from tna_utilities.html import tna_html

env.filters["tna_html"] = tna_html
```

```jinja
{{ content|tna_html }}
```

To render trusted HTML rather than display escaped markup:

```jinja
{{ content|tna_html|safe }}
```

### Flask

Register the same function in your application factory or during application
setup:

```python
from tna_utilities.html import tna_html

app.add_template_filter(tna_html)
```

Use the same Jinja syntax shown above.

## Django templates

For Django's `DjangoTemplates` backend, add `"tna_utilities.django"` to your
existing `INSTALLED_APPS` to enable automatic template tag library discovery:

```python
INSTALLED_APPS = [
    # Your existing apps...
    "tna_utilities.django",
]
```

Load the library in each template that uses the filter:

```django
{% load tna_utilities %}
{{ content|tna_html }}
```

For trusted HTML, use `{{ content|tna_html|safe }}` as in Jinja.

Alternatively, to register the library without adding an installed app, add
the following to the `OPTIONS` of your existing `DjangoTemplates` backend in
`TEMPLATES` (merge with any existing `libraries`):

```python
"libraries": {
    "tna_utilities": "tna_utilities.django.templatetags.tna_utilities",
},
```
