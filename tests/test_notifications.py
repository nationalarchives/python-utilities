from unittest import TestCase, mock

from tna_utilities.notifications import WagtailNotificationClient


class TestWagtailNotificationClient(TestCase):
    @mock.patch("requests.get")
    def test_environment_urls(self, mock_get):
        mock_get.return_value.status_code = 200
        environments = {
            "develop": "https://dev-wagtail.nationalarchives.gov.uk/api/v2",
            "staging": "https://staging-wagtail.nationalarchives.gov.uk/api/v2",
            "production": "https://wagtail.nationalarchives.gov.uk/api/v2",
            "local": "http://localhost:8000/api/v2",
        }
        for environment, url in environments.items():
            with self.subTest(environment=environment):
                client = WagtailNotificationClient(environment, "token")
                self.assertEqual(client.api_url, url)
                client.retrieve_notifications()
                self.assertEqual(
                    mock_get.call_args.args[0], f"{url}/globals/notifications"
                )
                self.assertEqual(
                    mock_get.call_args.kwargs["headers"]["Authorization"], "Token token"
                )

    def test_explicit_api_url_keyword(self):
        client = WagtailNotificationClient(
            api_url="https://example.com/api/", api_key="token"
        )
        self.assertEqual(client.api_url, "https://example.com/api")

    def test_api_url_overrides_named_environment(self):
        client = WagtailNotificationClient(api_environment="develop", api_key="token")
        self.assertEqual(
            client.api_url, "https://dev-wagtail.nationalarchives.gov.uk/api/v2"
        )
        client = WagtailNotificationClient(
            api_environment="develop",
            api_key="token",
            api_url="https://example.com/api",
        )
        self.assertEqual(client.api_url, "https://example.com/api")

    def test_unknown_environment_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "environment"):
            WagtailNotificationClient("development", "token")

        with self.assertRaisesRegex(ValueError, "environment"):
            WagtailNotificationClient(
                api_environment="development",
                api_key="token",
                api_url="https://example.com/api",
            )

    def test_api_key_is_required_and_environment_defaults_to_production(self):
        with self.assertRaisesRegex(ValueError, "api_key is required"):
            WagtailNotificationClient()
        client = WagtailNotificationClient(api_key="token")
        self.assertEqual(
            client.api_url, "https://wagtail.nationalarchives.gov.uk/api/v2"
        )

    def test_invalid_api_url_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "HTTP"):
            WagtailNotificationClient(api_key="token", api_url="not-a-url")

    @mock.patch("requests.post")
    @mock.patch("requests.get")
    def test_authorization_is_a_default_header(self, mock_get, mock_post):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"notifications": []}
        mock_post.return_value.status_code = 200
        client = WagtailNotificationClient("https://example.com/api", "token")

        self.assertEqual(client.retrieve_notifications(), {"notifications": []})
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
        client = WagtailNotificationClient("https://example.com/api", "token")

        client.get("/other", headers={"Authorization": "Token other"})

        self.assertEqual(
            mock_get.call_args.kwargs["headers"]["Authorization"], "Token other"
        )
        self.assertEqual(client.headers["Authorization"], "Token token")
