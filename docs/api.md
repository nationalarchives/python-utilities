# API

## `SimpleJsonApiClient`

### Simple example

```python
from tna_utilities.api import SimpleJsonApiClient

# Create an API client with a base URL
client = SimpleJsonApiClient("https://wagtail.nationalarchives.gov.uk/api/v2")

# Get the data from the /pages/ endpoint
pages = client.get("pages")

# Get the data from the /global-notifications/ endpoint
global_notifications = client.get("global-notifications")
```

### Handling errors

```python
from tna_utilities.api import SimpleJsonApiClient

client = SimpleJsonApiClient("https://wagtail.nationalarchives.gov.uk/api/v2")

try:
    pages = client.get("pages")
except Exception as error:
    print(f"An error occurred with the API: {error}")
    pages = []
```

You can catch and handle some of the more common exceptions:

- `tna_utilities.api.ResourceForbiddenError`
- `tna_utilities.api.ResourceNotFoundError`
- `tna_utilities.api.ResourceUnauthorizedError`

You can also catch [exceptions raised by `requests`](https://requests.readthedocs.io/en/latest/_modules/requests/exceptions/).

```python
from requests import Timeout
from tna_utilities.api import SimpleJsonApiClient

client = SimpleJsonApiClient("https://wagtail.nationalarchives.gov.uk/api/v2")

try:
    pages = client.get("pages")
except Timeout:
    print("The request timed out")
    pages = []
```

### Headers

```python
from tna_utilities.api import SimpleJsonApiClient

# Set a default header for any request from the client
client = SimpleJsonApiClient(
    "https://wagtail.nationalarchives.gov.uk/api/v2",
    default_headers={"Host": "my.test.client.com"},
)

# Append a default header to all requests
client.add_default_header("Authorization", "Token abc123")

# Add a specific header to the GET request
#   Host: my.test.client.com
#   Authorization: Token abc123
#   Pragma: no-cache
pages = client.get("pages", headers={"Pragma": "no-cache"})

#   Host: my.test.client.com
#   Authorization: Token abc123
global_notifications = client.get("global-notifications")
```

### Query parameters

```python
from tna_utilities.api import SimpleJsonApiClient

# Append a default query parameter to all requests
client = SimpleJsonApiClient(
    "https://wagtail.nationalarchives.gov.uk/api/v2", default_params={"format": "json"}
)

# Append a default query parameter to all requests
client.add_default_parameter("limit", "100")

# https://wagtail.nationalarchives.gov.uk/api/v2/pages/?format=json&limit=100&offset=400
pages = client.get("pages", params={"offset": "400"})
```

## `WagtailNotificationClient`

`WagtailNotificationClient` adds the API key as a default token authorization
header for all requests. Choose `develop`, `staging`, or `production` to use the
corresponding Wagtail API URL. The environment defaults to `production` and
the positive integer `api_version` defaults to `2`.

```python
from tna_utilities.notifications import WagtailNotificationClient

# Use the default production environment.
client = WagtailNotificationClient(api_key="your-api-key")

# Or select an environment explicitly.
client = WagtailNotificationClient(api_target="develop", api_key="your-api-key")
notifications = client.get_notifications()
alert = notifications["global_alert"]
notice = notifications["mourning_notice"]

# Or retrieve just one notification.
alert = client.get_global_alert()

# Alternatively, provide a custom HTTP(S) base URL.
client = WagtailNotificationClient(
    api_target="http://localhost:8000/api/v2", api_key="your-api-key"
)
```

Use a URL for local development; `local` is not a predefined environment.
The URL must include its API version; `api_version` applies only to named
environments. URLs must use HTTP or HTTPS and cannot include credentials, a query
or a fragment. The client appends `/globals/notifications` and still sends the
API key. Both individual getters return the relevant object or `None`. Each
call on this client fetches a fresh response; use `get_notifications()` to
obtain both values in one request. Each method accepts a request `timeout` in
seconds.

An unrecognised environment or invalid URL, an invalid version for a named
environment, and a missing or empty API key raise `ValueError`.

### Caching notifications

The client does not cache responses. To add caching, subclass it and override
`get_notifications(timeout=10)`, calling `super().get_notifications(timeout)`
on a cache miss. Both individual getters use this method, so they also benefit
from the override. The [Django client](./django.md#wagtail-notifications)
provides optional caching using Django's default cache.
