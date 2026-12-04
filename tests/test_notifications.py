from unittest import TestCase, mock

import requests

from tna_utilities.notifications import WagtailNotificationClient


class TestWagtailNotificationClient(TestCase):
    @mock.patch("requests.get")
    def test_environment_urls(self, mock_get):
        mock_get.return_value.status_code = 200
        environments = {
            "develop": "https://dev-wagtail.nationalarchives.gov.uk/api/v2",
            "staging": "https://staging-wagtail.nationalarchives.gov.uk/api/v2",
            "production": "https://wagtail.nationalarchives.gov.uk/api/v2",
        }
        for environment, url in environments.items():
            with self.subTest(environment=environment):
                client = WagtailNotificationClient(environment, "token")
                self.assertEqual(client.api_url, url)
                client.get_notifications()
                self.assertEqual(
                    mock_get.call_args.args[0], f"{url}/globals/notifications"
                )
                self.assertEqual(
                    mock_get.call_args.kwargs["headers"]["Authorization"], "Token token"
                )

    def test_invalid_environment_or_url_is_rejected(self):
        for value in (
            "development",
            "local",
            "ftp://example.com/api",
            "http://",
            "https://example.com:invalid/api",
            "https://user:password@example.com/api",
            "https://example.com/api?query=value",
            "https://example.com/api#fragment",
            "https://example.com/api?",
            "https://example.com/api with spaces",
            "https://example.com\\other/api",
            "https://example.com/\x00",
            None,
        ):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(ValueError, "environment"),
            ):
                WagtailNotificationClient(value, "token")

    def test_api_key_is_required_and_environment_defaults_to_production(self):
        with self.assertRaisesRegex(ValueError, "api_key is required"):
            WagtailNotificationClient()
        with self.assertRaisesRegex(ValueError, "api_key is required"):
            WagtailNotificationClient(api_key="")
        client = WagtailNotificationClient(api_key="token")
        self.assertEqual(
            client.api_url, "https://wagtail.nationalarchives.gov.uk/api/v2"
        )

    def test_api_version(self):
        client = WagtailNotificationClient("staging", "token", api_version=3)
        self.assertEqual(
            client.api_url, "https://staging-wagtail.nationalarchives.gov.uk/api/v3"
        )
        for version in (0, -1, "2", True):
            with (
                self.subTest(version=version),
                self.assertRaisesRegex(ValueError, "api_version"),
            ):
                WagtailNotificationClient(api_key="token", api_version=version)

    @mock.patch("requests.get")
    def test_custom_urls_include_version_and_ignore_api_version(self, mock_get):
        mock_get.return_value.status_code = 200
        for url in ("http://localhost:8000/api/v2/", "https://example.com/api/v2"):
            with self.subTest(url=url):
                client = WagtailNotificationClient(
                    api_target=url, api_key="token", api_version=0
                )
                client.get_notifications()
                self.assertEqual(
                    mock_get.call_args.args[0],
                    f"{url.rstrip('/')}/globals/notifications",
                )
                self.assertEqual(
                    mock_get.call_args.kwargs["headers"]["Authorization"], "Token token"
                )

    @mock.patch("requests.get")
    def test_custom_urls_have_distinct_shared_cache_keys(self, mock_get):
        entries = {}

        class SharedCacheClient(WagtailNotificationClient):
            def cache_get(self, key):
                return entries.get(key)

            def cache_set(self, key, value, ttl):
                entries[key] = value

        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "First"}},
            {"global_alert": {"title": "Second"}},
        ]
        first = SharedCacheClient("http://localhost:8000/api/v2", "token", cache_ttl=10)
        same = SharedCacheClient(
            "http://localhost:8000/api/v2/", "token", cache_ttl=10, api_version=3
        )
        second = SharedCacheClient("https://example.com/api/v2", "token", cache_ttl=10)
        self.assertEqual(first.get_global_alert(), {"title": "First"})
        self.assertEqual(same.get_global_alert(), {"title": "First"})
        self.assertEqual(second.get_global_alert(), {"title": "Second"})
        self.assertEqual(mock_get.call_count, 2)
        self.assertNotEqual(first.cache_key, second.cache_key)
        self.assertEqual(len(entries), 2)

    @mock.patch("requests.get")
    def test_get_notifications_uses_cache_and_forwards_timeout(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"global_alert": None}
        client = WagtailNotificationClient(api_key="token", cache_ttl=10)

        self.assertEqual(client.get_notifications(timeout=5), {"global_alert": None})
        self.assertEqual(mock_get.call_args.kwargs["timeout"], 5)
        self.assertEqual(client.get_notifications(), {"global_alert": None})
        mock_get.assert_called_once()

    def test_get_notifications_override_is_used_by_individual_getters(self):
        class CustomClient(WagtailNotificationClient):
            def get_notifications(self, timeout=10):
                return {"global_alert": timeout, "mourning_notice": None}

        client = CustomClient(api_key="token")
        self.assertEqual(client.get_notifications(timeout=5)["global_alert"], 5)
        self.assertEqual(client.get_global_alert(timeout=7), 7)
        self.assertIsNone(client.get_mourning_notice())

    @mock.patch("requests.get")
    def test_individual_getters_fetch_fresh_notifications(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "Alert"}, "mourning_notice": None},
            {"global_alert": None, "mourning_notice": {"title": "Notice"}},
            {"global_alert": None, "mourning_notice": {"title": "Notice"}},
            {"global_alert": {"title": "New alert"}, "mourning_notice": None},
        ]
        client = WagtailNotificationClient(api_key="token")

        self.assertEqual(client.get_global_alert(timeout=5), {"title": "Alert"})
        self.assertEqual(mock_get.call_args.kwargs["timeout"], 5)
        self.assertIsNone(client.get_global_alert())
        self.assertEqual(client.get_mourning_notice(timeout=7), {"title": "Notice"})
        self.assertEqual(mock_get.call_args.kwargs["timeout"], 7)
        self.assertIsNone(client.get_mourning_notice())
        self.assertEqual(mock_get.call_count, 4)

    @mock.patch("tna_utilities.notifications.time.monotonic")
    @mock.patch("requests.get")
    def test_cached_notifications_expire_and_are_isolated_from_mutation(
        self, mock_get, mock_clock
    ):
        mock_clock.return_value = 100
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "Alert"}, "mourning_notice": None},
            {"global_alert": {"title": "New alert"}, "mourning_notice": None},
        ]
        client = WagtailNotificationClient(api_key="token", cache_ttl=10)

        alert = client.get_global_alert()
        alert["title"] = "Changed locally"
        mock_clock.return_value = 109.9
        self.assertEqual(client.get_global_alert(), {"title": "Alert"})
        self.assertIsNone(client.get_mourning_notice())
        self.assertEqual(mock_get.call_count, 1)

        mock_clock.return_value = 110
        self.assertEqual(client.get_global_alert(), {"title": "New alert"})
        self.assertEqual(mock_get.call_count, 2)

    @mock.patch("tna_utilities.notifications.time.monotonic")
    @mock.patch("requests.get")
    def test_cache_does_not_store_failures_or_serve_expired_results(
        self, mock_get, mock_clock
    ):
        mock_clock.return_value = 100
        response = mock.Mock(status_code=200)
        response.json.return_value = {"global_alert": None, "mourning_notice": None}
        mock_get.side_effect = [response, requests.ConnectionError("offline"), response]
        client = WagtailNotificationClient(api_key="token", cache_ttl=10)

        client.get_notifications()
        mock_clock.return_value = 110
        with self.assertRaises(requests.ConnectionError):
            client.get_notifications()
        self.assertEqual(client.get_notifications(), response.json.return_value)
        self.assertEqual(mock_get.call_count, 3)

    @mock.patch("tna_utilities.notifications.time.monotonic")
    @mock.patch("requests.get")
    def test_shared_cache_uses_environment_version_and_writers_ttl(
        self, mock_get, mock_clock
    ):
        entries = {}

        class SharedCacheClient(WagtailNotificationClient):
            def cache_get(self, key):
                entry = entries.get(key)
                if entry is not None and mock_clock() < entry[1]:
                    return entry[0]
                return None

            def cache_set(self, key, value, ttl):
                entries[key] = (value, mock_clock() + ttl)

        mock_clock.return_value = 100
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.side_effect = [
            {"global_alert": {"title": "Alert"}, "mourning_notice": None},
            {"global_alert": {"title": "New alert"}, "mourning_notice": None},
            {"global_alert": {"title": "Other alert"}, "mourning_notice": None},
            {"global_alert": {"title": "Staging"}, "mourning_notice": None},
            {"global_alert": {"title": "Version 3"}, "mourning_notice": None},
        ]
        client = SharedCacheClient(api_key="secret", cache_ttl=10)
        other = SharedCacheClient(api_key="other", cache_ttl=20)

        first_alert = client.get_global_alert()
        self.assertEqual(first_alert, {"title": "Alert"})
        first_alert["title"] = "Changed locally"
        cached_alert = other.get_global_alert()
        self.assertEqual(cached_alert, {"title": "Alert"})
        cached_alert["title"] = "Also changed locally"
        self.assertEqual(client.get_global_alert(), {"title": "Alert"})
        self.assertEqual(mock_get.call_count, 1)
        self.assertEqual(list(entries), ["production-wagtail-notifications-2"])
        self.assertEqual(entries["production-wagtail-notifications-2"][1], 110)

        mock_clock.return_value = 110
        self.assertEqual(other.get_global_alert(), {"title": "New alert"})
        self.assertEqual(client.get_global_alert(), {"title": "New alert"})
        self.assertEqual(entries["production-wagtail-notifications-2"][1], 130)
        self.assertEqual(mock_get.call_count, 2)

        custom = SharedCacheClient(
            api_key="secret", cache_ttl=10, cache_key_override="custom-notifications"
        )
        same_custom = SharedCacheClient(
            api_key="other", cache_ttl=10, cache_key_override="custom-notifications"
        )
        self.assertEqual(custom.get_global_alert(), {"title": "Other alert"})
        self.assertEqual(same_custom.get_global_alert(), {"title": "Other alert"})
        self.assertEqual(entries["custom-notifications"][1], 120)
        self.assertEqual(mock_get.call_count, 3)

        staging = SharedCacheClient("staging", api_key="secret", cache_ttl=10)
        version3 = SharedCacheClient(api_key="secret", api_version=3, cache_ttl=10)
        self.assertEqual(staging.get_global_alert(), {"title": "Staging"})
        self.assertEqual(version3.get_global_alert(), {"title": "Version 3"})
        self.assertIn("staging-wagtail-notifications-2", entries)
        self.assertIn("production-wagtail-notifications-3", entries)
        self.assertEqual(mock_get.call_count, 5)

    @mock.patch("requests.get")
    def test_subclass_cache_hooks_are_not_called_without_ttl(self, mock_get):
        class CustomClient(WagtailNotificationClient):
            def cache_get(self, key):
                raise AssertionError("cache_get should not be called")

            def cache_set(self, key, value, ttl):
                raise AssertionError("cache_set should not be called")

        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"global_alert": None}
        client = CustomClient(api_key="token")
        self.assertIsNone(client.get_global_alert())

    def test_cache_configuration_is_validated(self):
        for ttl in (0, -1, True, float("inf"), float("nan"), "10"):
            with self.subTest(ttl=ttl), self.assertRaisesRegex(ValueError, "cache_ttl"):
                WagtailNotificationClient(api_key="token", cache_ttl=ttl)
        for key in ("", 123):
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(ValueError, "cache_key_override"),
            ):
                WagtailNotificationClient(api_key="token", cache_key_override=key)

    def test_cache_backend_errors_are_not_suppressed(self):
        class CustomClient(WagtailNotificationClient):
            def cache_get(self, key):
                raise RuntimeError("cache unavailable")

        client = CustomClient(api_key="token", cache_ttl=10)
        with self.assertRaisesRegex(RuntimeError, "cache unavailable"):
            client.get_notifications()

    @mock.patch("requests.get")
    def test_subclass_cache_set_errors_are_not_suppressed(self, mock_get):
        class CustomClient(WagtailNotificationClient):
            def cache_set(self, key, value, ttl):
                raise RuntimeError("cache unavailable")

        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"global_alert": None}
        client = CustomClient(api_key="token", cache_ttl=10)
        with self.assertRaisesRegex(RuntimeError, "cache unavailable"):
            client.get_notifications()

    @mock.patch("requests.get")
    def test_missing_notification_key_is_not_silently_ignored(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {}
        client = WagtailNotificationClient(api_key="token")
        with self.assertRaises(KeyError):
            client.get_mourning_notice()

    @mock.patch("requests.get")
    def test_failed_first_request_can_be_retried(self, mock_get):
        response = mock.Mock(status_code=200)
        response.json.return_value = {
            "global_alert": None,
            "mourning_notice": {"title": "Notice"},
        }
        mock_get.side_effect = [requests.ConnectionError("offline"), response, response]
        client = WagtailNotificationClient(api_key="token")

        with self.assertRaises(requests.ConnectionError):
            client.get_mourning_notice()
        self.assertEqual(client.get_mourning_notice(), {"title": "Notice"})
        self.assertIsNone(client.get_global_alert())
        self.assertEqual(mock_get.call_count, 3)

    @mock.patch("requests.post")
    @mock.patch("requests.get")
    def test_authorization_is_a_default_header(self, mock_get, mock_post):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"notifications": []}
        mock_post.return_value.status_code = 200
        client = WagtailNotificationClient("https://example.com/api", api_key="token")

        self.assertEqual(client.get_notifications(), {"notifications": []})
        client.post("/other")

        expected_headers = {
            "Cache-Control": "no-cache",
            "Accept": "application/json",
            "Authorization": "Token token",
        }
        self.assertEqual(
            mock_get.call_args.args[0], "https://example.com/api/globals/notifications"
        )
        self.assertEqual(mock_get.call_args.kwargs["headers"], expected_headers)
        self.assertEqual(mock_post.call_args.kwargs["headers"], expected_headers)

    @mock.patch("requests.get")
    def test_request_can_override_authorization(self, mock_get):
        mock_get.return_value.status_code = 200
        client = WagtailNotificationClient("https://example.com/api", api_key="token")

        client.get("/other", headers={"Authorization": "Token other"})

        self.assertEqual(
            mock_get.call_args.kwargs["headers"]["Authorization"], "Token other"
        )
        self.assertEqual(client.headers["Authorization"], "Token token")
