import math
import time
from copy import deepcopy
from threading import Lock

from .api import SimpleJsonApiClient

# Predefined Wagtail API URLs for different environments.
WAGTAIL_API_URLS = {
    "develop": "https://dev-wagtail.nationalarchives.gov.uk/api",
    "staging": "https://staging-wagtail.nationalarchives.gov.uk/api",
    "production": "https://wagtail.nationalarchives.gov.uk/api",
    "local": "http://localhost:8000/api",
}


class WagtailNotificationClient(SimpleJsonApiClient):
    """
    Client for interacting with Wagtail notifications API.

    :param api_environment: A Wagtail environment name, defaulting to production.
    :param api_key: The required API key for authentication with the Wagtail API.
    :param api_version: The API version number, defaulting to 2.
    :param api_url_override: An explicit base API URL, overriding the environment and version.
    :param cache_ttl: Optional cache lifetime in seconds. By default, caching is disabled.
    :param cache_key_override: An explicit cache key, overriding "{environment}-wagtail-notifications-{version}".
    :raises ValueError: If the API key is missing or the environment, version, cache TTL or cache key is invalid.
    """

    def __init__(
        self,
        api_environment: str = "production",
        api_key: str | None = None,
        *,
        api_version: int = 2,
        api_url_override: str | None = None,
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
        cache_key = (
            cache_key_override
            if cache_key_override is not None
            else f"{api_environment}-wagtail-notifications-{api_version}"
        )

        if api_url_override is not None:
            base_url = api_url_override
        elif api_environment in WAGTAIL_API_URLS:
            if (
                not isinstance(api_version, int)
                or isinstance(api_version, bool)
                or api_version < 1
            ):
                raise ValueError("api_version must be a positive integer")
            base_url = f"{WAGTAIL_API_URLS[api_environment]}/v{api_version}"
        else:
            raise ValueError(
                "Unrecognised Wagtail environment; expected develop, staging, "
                "or production"
            )

        super().__init__(base_url)
        self.add_default_header("Authorization", f"Token {api_key}")
        self.api_version = api_version
        self._cache_ttl = cache_ttl
        self.cache_key = cache_key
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

    def retrieve_notifications(self, timeout: int = 10) -> dict:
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

        Without caching, call `retrieve_notifications` to obtain both values in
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
        return self.retrieve_notifications(timeout=timeout)["global_alert"]

    def get_mourning_notice(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current mourning notice.

        Without caching, call `retrieve_notifications` to obtain both values in
        one API request.

        Example response:
            {
                "title": "Notice title",
                "message": "<p>Notice message</p>"
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the mourning notice data.
        """
        return self.retrieve_notifications(timeout=timeout)["mourning_notice"]
