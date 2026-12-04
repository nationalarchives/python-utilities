import math
import time
from copy import deepcopy
from hashlib import sha256
from threading import Lock
from urllib.parse import urlsplit

from .api import SimpleJsonApiClient

# Predefined Wagtail API URLs for different environments.
WAGTAIL_API_URLS = {
    "develop": "https://dev-wagtail.nationalarchives.gov.uk/api",
    "staging": "https://staging-wagtail.nationalarchives.gov.uk/api",
    "production": "https://wagtail.nationalarchives.gov.uk/api",
}


class WagtailNotificationClient(SimpleJsonApiClient):
    """
    Client for interacting with Wagtail notifications API.

    :param api_target: A Wagtail environment name or full API base URL,
        defaulting to production.
    :param api_key: The required API key for authentication with the Wagtail API.
    :param api_version: The API version number for named environments, defaulting to 2.
    :param cache_ttl: Optional cache lifetime in seconds. By default, caching is disabled.
    :param cache_key_override: An explicit cache key, overriding the default key.
    :raises ValueError: If the API key is missing or the environment, URL, version, cache TTL or cache key is invalid.
    """

    def __init__(
        self,
        api_target: str = "production",
        api_key: str | None = None,
        *,
        api_version: int = 2,
        cache_ttl: float | None = None,
        cache_key_override: str | None = None,
    ):
        if not api_key:
            raise ValueError("api_key is required")

        if cache_ttl is not None and (
            isinstance(cache_ttl, bool)
            or not isinstance(cache_ttl, (int, float))
            or not math.isfinite(cache_ttl)
            or cache_ttl <= 0
        ):
            raise ValueError("cache_ttl must be a positive number")

        if cache_key_override is not None and (
            not isinstance(cache_key_override, str) or not cache_key_override
        ):
            raise ValueError("cache_key_override must be a non-empty string")
        if not isinstance(api_target, str):
            raise TypeError(
                "Expected a Wagtail environment or HTTP(S) API URL as a string"
            )
        if api_target in WAGTAIL_API_URLS:
            if (
                not isinstance(api_version, int)
                or isinstance(api_version, bool)
                or api_version < 1
            ):
                raise ValueError("api_version must be a positive integer")
            base_url = f"{WAGTAIL_API_URLS[api_target]}/v{api_version}"
            default_cache_key = f"{api_target}-wagtail-notifications-{api_version}"
        else:
            try:
                url = urlsplit(api_target)
                valid_url = (
                    url.scheme in ("http", "https")
                    and bool(url.hostname)
                    and url.username is None
                    and url.password is None
                    and not any(char in api_target for char in "?#\\")
                    and not any(
                        char.isspace() or ord(char) < 32 or ord(char) == 127
                        for char in api_target
                    )
                )
                _ = url.port
            except ValueError:
                valid_url = False
            if not valid_url:
                raise ValueError(
                    "Expected a Wagtail environment (develop, staging, production) "
                    "or a valid HTTP(S) API URL without credentials, query or fragment"
                )
            base_url = api_target.rstrip("/")
            url_hash = sha256(base_url.encode("utf-8")).hexdigest()
            default_cache_key = f"wagtail-notifications-url-{url_hash}"

        super().__init__(base_url)
        self.add_default_header("Authorization", f"Token {api_key}")
        self.api_version = api_version
        self._cache_ttl = cache_ttl
        self.cache_key = (
            cache_key_override if cache_key_override is not None else default_cache_key
        )
        self._cache_entry: tuple[str, dict, float] | None = None
        self._cache_lock = Lock()

    def cache_get(self, key: str) -> dict | None:
        """Return a cached value, or None if it is missing or expired.

        Override this method and `cache_set` to use another cache backend.
        """
        if self._cache_entry is not None:
            cached_key, value, expires_at = self._cache_entry
            if cached_key == key and time.monotonic() < expires_at:
                return value
        return None

    def cache_set(self, key: str, value: dict, ttl: float) -> None:
        """Store a cached value for at most ttl seconds.

        Override this method and `cache_get` to use another cache backend.
        """
        self._cache_entry = (key, value, time.monotonic() + ttl)

    def get_notifications(self, timeout: int = 10) -> dict:
        """
        Retrieve notifications from the Wagtail API.

        Example response::

            {
                "global_alert": {
                    "title": "Alert title",
                    "message": "<p>Alert message</p>",
                    "alert_level": "high",
                    "cascade": true,
                    "uid": 1796054178395
                },
                "mourning_notice": {
                    "title": "Notice title",
                    "message": "<p>Notice message</p>"
                }
            }

        Either notification can be null. Messages contain HTML. The response is
        returned as received.

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the notification data.
        """
        if self._cache_ttl is None:
            return self.get("/globals/notifications", timeout=timeout)

        with self._cache_lock:
            key = self.cache_key
            cached = self.cache_get(key)
            if cached is not None:
                return deepcopy(cached)

            notifications = self.get("/globals/notifications", timeout=timeout)
            self.cache_set(key, deepcopy(notifications), self._cache_ttl)
            return notifications

    def get_global_alert(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current global alert.

        Without caching, call `get_notifications` to obtain both values in
        one API request.

        Example response:
            {
                "title": "Alert title",
                "message": "<p>Alert message</p>",
                "alert_level": "high",
                "cascade": true,
                "uid": 1796054178395
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the global alert data.
        """
        return self.get_notifications(timeout=timeout)["global_alert"]

    def get_mourning_notice(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current mourning notice.

        Without caching, call `get_notifications` to obtain both values in
        one API request.

        Example response:
            {
                "title": "Notice title",
                "message": "<p>Notice message</p>"
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the mourning notice data.
        """
        return self.get_notifications(timeout=timeout)["mourning_notice"]
