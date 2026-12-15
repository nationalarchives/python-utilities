# Content

## `tna_html()`

> Added in `v1.11.0`.

`tna_utilities.content.tna_html(html)` transforms HTML to TNA-specific markup (see the function for list of conversions applied).

The function can be registered as a Jinja filter.

It does **not** sanitise HTML or automatically mark the output as safe. Autoescaping remains enabled - only use ` | safe` for trusted or previously sanitised HTML.

### Jinja

Register the function on your existing environment:

```python
from tna_utilities.content import tna_html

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
from tna_utilities.content import tna_html

app.add_template_filter(tna_html)
```

Use the same Jinja syntax shown above, in HTML.
