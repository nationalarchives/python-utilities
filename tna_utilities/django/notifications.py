from django.core.cache import cache

from tna_utilities.notifications import WagtailNotificationClient


class DjangoWagtailNotificationClient(WagtailNotificationClient):
    """Wagtail notification client using Django's default cache."""

    def cache_get(self, key: str) -> dict | None:
        return cache.get(key)

    def cache_set(self, key: str, value: dict, ttl: float) -> None:
        cache.set(key, value, timeout=ttl)
