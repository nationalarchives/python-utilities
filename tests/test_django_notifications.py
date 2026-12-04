import importlib.util
import unittest
from unittest import mock

HAS_DJANGO = importlib.util.find_spec("django") is not None

if HAS_DJANGO:
    import django
    from django import conf
    from django.test import override_settings

    from tna_utilities.django import DjangoWagtailNotificationClient


def setUpModule():
    if HAS_DJANGO:
        if not conf.settings.configured:
            conf.settings.configure(SECRET_KEY="test-secret", INSTALLED_APPS=[])
        django.setup()


@unittest.skipUnless(HAS_DJANGO, "Django is not installed")
class TestDjangoNotifications(unittest.TestCase):
    def setUp(self):
        self.enterContext(
            override_settings(
                CACHES={
                    "default": {
                        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                        "LOCATION": "test-django-notifications",
                    }
                }
            )
        )

    @mock.patch("requests.get")
    def test_clients_share_cache_until_ttl_expires(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "Alert"}, "mourning_notice": None},
            {"global_alert": {"title": "Updated"}, "mourning_notice": None},
        ]
        first = DjangoWagtailNotificationClient(
            api_key="token", cache_ttl=10, cache_key_override="test-notifications"
        )
        second = DjangoWagtailNotificationClient(
            api_key="token", cache_ttl=10, cache_key_override="test-notifications"
        )

        with mock.patch("django.core.cache.backends.locmem.time.time") as clock:
            clock.return_value = 100
            alert = first.get_global_alert()
            alert["title"] = "Changed locally"
            self.assertEqual(second.get_global_alert(), {"title": "Alert"})
            self.assertEqual(mock_get.call_count, 1)

            clock.return_value = 110
            self.assertEqual(second.get_global_alert(), {"title": "Updated"})
            self.assertEqual(first.get_global_alert(), {"title": "Updated"})
            self.assertEqual(mock_get.call_count, 2)

    @mock.patch("requests.get")
    def test_cache_keys_are_isolated_and_caching_is_optional(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": str(i)}, "mourning_notice": None}
            for i in range(4)
        ]
        first = DjangoWagtailNotificationClient(
            api_key="token", cache_ttl=10, cache_key_override="first"
        )
        second = DjangoWagtailNotificationClient(
            api_key="token", cache_ttl=10, cache_key_override="second"
        )
        uncached = DjangoWagtailNotificationClient(
            api_key="token", cache_key_override="first"
        )

        self.assertEqual(first.get_global_alert(), {"title": "0"})
        self.assertEqual(second.get_global_alert(), {"title": "1"})
        self.assertEqual(first.get_global_alert(), {"title": "0"})
        self.assertEqual(uncached.get_global_alert(), {"title": "2"})
        self.assertEqual(uncached.get_global_alert(), {"title": "3"})
        self.assertEqual(mock_get.call_count, 4)
