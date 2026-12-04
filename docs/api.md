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
API key. Both individual getters return the relevant object or `None`. By
default, each call fetches a fresh response; use `get_notifications()` to
obtain both values in one request. Each method accepts a request `timeout` in
seconds.

An unrecognised environment or invalid URL, an invalid version for a named
environment, and a missing or empty API key raise `ValueError`.

### Caching notifications

Set `cache_ttl` to a positive number of seconds to enable caching:

```python
client = WagtailNotificationClient(api_key="your-api-key", cache_ttl=30)
alert = client.get_global_alert()
notice = client.get_mourning_notice()  # Reuses the same response for up to 30 seconds.
```

Choose the TTL according to how quickly notification changes must appear.
Successful responses, including responses with no notifications, are cached;
request failures are not. Expired results are not served on errors. Cached
values are copied so caller modifications do not alter the cache.

The default cache is in memory, belongs to the client instance, and is not shared
between processes. Reuse the client to benefit from it. For Django applications,
use `DjangoWagtailNotificationClient` to cache using Django's default cache:

```python
from tna_utilities.django import DjangoWagtailNotificationClient

client = DjangoWagtailNotificationClient(api_key="your-api-key", cache_ttl=30)
```

The Django cache is shared across processes only if its configured backend
supports it, such as Redis. For another cache backend, subclass the generic
client and override both `cache_get(key: str) -> dict | None`
(returning `None` for a miss or expired entry) and
`cache_set(key: str, value: dict, ttl: float) -> None` (expiring the value within
`ttl` seconds).

The cache methods are only called when `cache_ttl` is set. Cache backend errors
propagate to the caller.

For named environments, the default key is
`{environment}-wagtail-notifications-{api_version}`, for example
`production-wagtail-notifications-2`. For custom URLs, the key includes a
SHA-256 hash of the URL after removing trailing slashes, so different URLs
have separate cache entries. Set `cache_key_override` to a non-empty string to
use a different key:

```python
client = DjangoWagtailNotificationClient(
    "staging",
    api_key="your-api-key",
    cache_ttl=30,
    cache_key_override="wagtail-notifications-staging",
)
```

Only share a key between clients whose API URLs, credentials, headers and
parameters can safely return the same notifications. Use separate keys,
namespaces or Redis databases for different access permissions. Changing a
client's configuration does not invalidate its cached response.

With a shared cache, the TTL belongs to whichever client last populated the
entry; another client's configured TTL does not shorten it. The cached data is
not encrypted by the client. A shared backend must handle concurrent access;
concurrent misses from separate clients or processes may make duplicate requests.
