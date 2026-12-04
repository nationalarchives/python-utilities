import math
from copy import deepcopy
from functools import partial
from hashlib import sha256

from django.core.cache import cache

from tna_utilities.notifications import WAGTAIL_API_URLS, WagtailNotificationClient


class DjangoWagtailNotificationClient(WagtailNotificationClient):
    """Wagtail notification client with optional Django cache support.

    :param cache_ttl: Optional cache lifetime in seconds. By default, caching is disabled.
    :param cache_key_override: An explicit cache key, overriding the default key.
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
        super().__init__(api_target, api_key, api_version=api_version)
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

        if api_target in WAGTAIL_API_URLS:
            default_cache_key = f"{api_target}-wagtail-notifications-{api_version}"
        else:
            url_hash = sha256(self.api_url.encode("utf-8")).hexdigest()
            default_cache_key = f"wagtail-notifications-url-{url_hash}"

        self._cache_ttl = cache_ttl
        self.cache_key = (
            cache_key_override if cache_key_override is not None else default_cache_key
        )

    def get_notifications(self, timeout: int = 10) -> dict:
        if self._cache_ttl is None:
            return super().get_notifications(timeout=timeout)

        return deepcopy(
            cache.get_or_set(
                self.cache_key,
                partial(super().get_notifications, timeout=timeout),
                timeout=self._cache_ttl,
            )
        )
