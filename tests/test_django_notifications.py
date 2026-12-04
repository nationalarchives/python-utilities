import importlib.util
import unittest
from unittest import mock

HAS_DJANGO = importlib.util.find_spec("django") is not None

if HAS_DJANGO:
    import django
    from django import conf
    from django.core.cache import cache
    from django.test import override_settings

    from tna_utilities.django import DjangoWagtailNotificationClient


def setUpModule():
    if HAS_DJANGO:
        if not conf.settings.configured:
            conf.settings.configure(SECRET_KEY="test-secret", INSTALLED_APPS=[])
        django.setup()


@unittest.skipUnless(HAS_DJANGO, "Django is not installed")
class TestDjangoNotifications(unittest.TestCase):
    @mock.patch("requests.get")
    def test_client_fetches_each_time_without_caching(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"global_alert": None}
        client = DjangoWagtailNotificationClient(api_key="token")

        client.get_global_alert()
        client.get_global_alert()
        self.assertEqual(mock_get.call_count, 2)

    @mock.patch("requests.get")
    def test_django_cache_is_shared_and_isolates_urls(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "First"}, "mourning_notice": None},
            {"global_alert": {"title": "Second"}, "mourning_notice": None},
            {"global_alert": {"title": "Updated"}, "mourning_notice": None},
        ]
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                    "LOCATION": "test-notifications-hook",
                }
            }
        ):
            cache.clear()
            first = DjangoWagtailNotificationClient(
                "http://localhost:8000/api/v2", "token", cache_ttl=10
            )
            same = DjangoWagtailNotificationClient(
                "http://localhost:8000/api/v2/", "token", cache_ttl=10
            )
            second = DjangoWagtailNotificationClient(
                "https://example.com/api/v2", "token", cache_ttl=10
            )
            with mock.patch("django.core.cache.backends.locmem.time.time") as clock:
                clock.return_value = 100
                alert = first.get_global_alert(timeout=5)
                self.assertEqual(alert, {"title": "First"})
                alert["title"] = "Modified"
                self.assertEqual(mock_get.call_args.kwargs["timeout"], 5)
                self.assertEqual(same.get_global_alert(), {"title": "First"})
                self.assertIsNone(first.get_mourning_notice())
                self.assertEqual(second.get_global_alert(), {"title": "Second"})
                self.assertEqual(mock_get.call_count, 2)
                clock.return_value = 110
                self.assertEqual(same.get_global_alert(), {"title": "Updated"})
                self.assertEqual(mock_get.call_count, 3)

    def test_cache_configuration_is_validated(self):
        for ttl in (0, -1, True, float("inf"), float("nan"), "10"):
            with self.subTest(ttl=ttl), self.assertRaisesRegex(ValueError, "cache_ttl"):
                DjangoWagtailNotificationClient(api_key="token", cache_ttl=ttl)
        for key in ("", 123):
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(ValueError, "cache_key_override"),
            ):
                DjangoWagtailNotificationClient(api_key="token", cache_key_override=key)

    @mock.patch("requests.get")
    def test_environment_and_version_use_separate_cache_entries(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "Production"}},
            {"global_alert": {"title": "Staging"}},
            {"global_alert": {"title": "Version 3"}},
        ]
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                    "LOCATION": "test-notifications-environments",
                }
            }
        ):
            cache.clear()
            production = DjangoWagtailNotificationClient(api_key="token", cache_ttl=10)
            staging = DjangoWagtailNotificationClient(
                "staging", api_key="token", cache_ttl=10
            )
            version3 = DjangoWagtailNotificationClient(
                api_key="token", api_version=3, cache_ttl=10
            )
            self.assertEqual(production.get_global_alert(), {"title": "Production"})
            self.assertEqual(staging.get_global_alert(), {"title": "Staging"})
            self.assertEqual(version3.get_global_alert(), {"title": "Version 3"})
            self.assertEqual(production.get_global_alert(), {"title": "Production"})
            self.assertEqual(mock_get.call_count, 3)

    @mock.patch("requests.get")
    def test_cache_key_override_and_failed_request(self, mock_get):
        response = mock.Mock(status_code=200)
        response.json.return_value = {"global_alert": None}
        mock_get.side_effect = [ConnectionError("offline"), response]
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                    "LOCATION": "test-notifications-errors",
                }
            }
        ):
            cache.clear()
            client = DjangoWagtailNotificationClient(
                api_key="token", cache_ttl=10, cache_key_override="custom-key"
            )
            with self.assertRaisesRegex(ConnectionError, "offline"):
                client.get_notifications()
            self.assertIsNone(cache.get("custom-key"))
            self.assertEqual(client.get_notifications(), {"global_alert": None})
            self.assertEqual(cache.get("custom-key"), {"global_alert": None})

    @mock.patch("requests.get")
    def test_concurrent_cache_population_returns_existing_value(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"global_alert": {"title": "Fetched"}}
        other_value = {"global_alert": {"title": "Other client"}}

        def concurrent_add(backend, key, value, timeout, version):
            backend.set(key, other_value, timeout=timeout, version=version)
            return False

        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                    "LOCATION": "test-notifications-concurrent",
                }
            }
        ):
            cache.clear()
            client = DjangoWagtailNotificationClient(api_key="token", cache_ttl=10)
            with mock.patch(
                "django.core.cache.backends.locmem.LocMemCache.add",
                autospec=True,
                side_effect=concurrent_add,
            ):
                self.assertEqual(client.get_notifications(), other_value)
            self.assertEqual(cache.get(client.cache_key), other_value)
            mock_get.assert_called_once()
