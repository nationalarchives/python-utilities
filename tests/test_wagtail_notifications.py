import unittest
from unittest import mock

from tna_utilities.wagtail.notifications import TNAWagtailNotifications

API_URL = "https://wagtail.example.com/api/v2"
API_KEY = "test-api-key"
API_RESPONSE = {
    "results": {
        "global_alert": {
            "title": "Catalogue issues",
            "message": (
                "<p>We are currently experiencing intermittent technical issues with "
                "our catalogue, Discovery. We apologise for any inconvenience caused.</p>"
            ),
            "alert_level": "low",
            "cascade": False,
            "uid": 1796488455766,
        },
        "mourning_notice": None,
    }
}


class TestTNAWagtailNotifications(unittest.TestCase):
    def test_api_url_is_required(self):
        with self.assertRaisesRegex(ValueError, "API URL is required"):
            TNAWagtailNotifications("", API_KEY)

    def test_get_all_without_api_key_does_not_add_authorization(self):
        for args in ((API_URL,), (API_URL, "")):
            with (
                self.subTest(args=args),
                mock.patch(
                    "tna_utilities.wagtail.notifications.SimpleJsonApiClient"
                ) as mock_api_client,
            ):
                client = mock_api_client.return_value
                client.get.return_value = API_RESPONSE
                notifications = TNAWagtailNotifications(*args)

                self.assertEqual(notifications.get_all(), API_RESPONSE["results"])
                mock_api_client.assert_called_once_with(API_URL)
                client.add_default_header.assert_not_called()
                client.get.assert_called_once_with("notifications")

    @mock.patch(
        "tna_utilities.wagtail.notifications.SimpleJsonApiClient",
    )
    def test_get_all_creates_authenticated_client_and_reuses_it(
        self,
        mock_api_client,
    ):
        client = mock_api_client.return_value
        client.get.return_value = API_RESPONSE
        notifications = TNAWagtailNotifications(API_URL, API_KEY)

        first = notifications.get_all()
        second = notifications.get_all()

        mock_api_client.assert_called_once_with(API_URL)
        client.add_default_header.assert_called_once_with(
            "Authorization",
            f"Token {API_KEY}",
        )
        self.assertEqual(
            client.get.call_args_list,
            [
                mock.call("notifications"),
                mock.call("notifications"),
            ],
        )
        self.assertEqual(first, API_RESPONSE["results"])
        self.assertEqual(second, API_RESPONSE["results"])

    def test_get_all_uses_existing_client(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        notifications.client = mock.Mock()
        notifications.client.get.return_value = API_RESPONSE

        result = notifications.get_all()

        notifications.client.get.assert_called_once_with("notifications")
        self.assertEqual(result, API_RESPONSE["results"])

    def test_get_all_returns_empty_dict_without_results(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        notifications.client = mock.Mock()
        notifications.client.get.return_value = {}

        self.assertEqual(notifications.get_all(), {})

    def test_global_notification(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        notifications.client = mock.Mock()
        notifications.client.get.return_value = API_RESPONSE

        self.assertEqual(
            notifications.global_notification(), API_RESPONSE["results"]["global_alert"]
        )
        notifications.client.get.assert_called_once_with("notifications")

    def test_global_notification_returns_none_when_missing(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        notifications.get_all = mock.Mock(return_value={})

        self.assertIsNone(notifications.global_notification())

    def test_mourning_notice(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        mourning_notice = {"text": "In mourning"}
        notifications.get_all = mock.Mock(
            return_value={"mourning_notice": mourning_notice},
        )

        self.assertIs(notifications.mourning_notice(), mourning_notice)
        notifications.get_all.assert_called_once_with()

    def test_mourning_notice_returns_none_when_missing(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        notifications.get_all = mock.Mock(return_value={})

        self.assertIsNone(notifications.mourning_notice())

    def test_mourning_notice_returns_none_when_null(self):
        notifications = TNAWagtailNotifications(API_URL, API_KEY)
        notifications.client = mock.Mock()
        notifications.client.get.return_value = API_RESPONSE

        self.assertIsNone(notifications.mourning_notice())
        notifications.client.get.assert_called_once_with("notifications")


if __name__ == "__main__":
    unittest.main()
