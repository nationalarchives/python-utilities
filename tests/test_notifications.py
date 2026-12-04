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
        ):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(ValueError, "environment"),
            ):
                WagtailNotificationClient(value, "token")

        with self.assertRaisesRegex(TypeError, "environment"):
            WagtailNotificationClient(None, "token")

    def test_api_key_is_required_and_environment_defaults_to_production(self):
        with self.assertRaisesRegex(ValueError, "api_key must be a non-empty string"):
            WagtailNotificationClient()
        for key in ("", " \t", 123):
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(
                    ValueError, "api_key must be a non-empty string"
                ),
            ):
                WagtailNotificationClient(api_key=key)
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
