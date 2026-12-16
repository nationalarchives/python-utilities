# Wagtail

## Notifications

> Added in `v1.11.0`.

`TNAWagtailNotifications` retrieves notifications from a Wagtail API. The API base URL must be non-empty or the constructor raises `ValueError`. An API key is optional.

```python
import os

from tna_utilities.wagtail.notifications import TNAWagtailNotifications

notifications = TNAWagtailNotifications(
    os.environ["WAGTAIL_API_URL"],
    os.environ["WAGTAIL_API_KEY"],
)

all_notifications = notifications.get_all()
global_alert = notifications.global_notification()
mourning_notice = notifications.mourning_notice()
```

The client sends a GET request to `globals/notifications`.

When an API key is provided, it adds an `Authorization: Token <api_key>` header. Keep the API key in configuration or a secret store rather than in source code. For an API that does not require authentication, omit the key:

```python
notifications = TNAWagtailNotifications(
    "https://wagtail.nationalarchives.gov.uk/api/v2"
)
```

The API response is expected to contain `global_alert` and `mourning_notice` objects, for example:

```json
{
  "global_alert": {
    "title": "Catalogue issues",
    "message": "<p>We are currently experiencing intermittent technical issues with our catalogue, Discovery. We apologise for any inconvenience caused.</p>",
    "alert_level": "low",
    "cascade": false,
    "uid": 1796488455766
  },
  "mourning_notice": null
}
```

`get_all()` returns a dictionary containing both notifications (which may be `null`).

`global_notification()` returns its `global_alert` value, and `mourning_notice()` returns its `mourning_notice` value; either returns `None` when its key is absent or its value is `null`.

For the example response, `global_notification()` returns the alert object, including its HTML `message`, and `mourning_notice()` returns `None`. The values are returned as received, without processing the message HTML.

Each method call makes a new request, although the underlying API client is reused. If you need both values from the same response, call `get_all()` once and read the keys from the returned dictionary. API and network errors propagate to the caller; see [API error handling](./api.md#handling-errors).
