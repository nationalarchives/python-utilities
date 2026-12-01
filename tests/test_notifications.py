from unittest import TestCase, mock

from tna_utilities.notifications import WagtailNotificationClient


class TestWagtailNotificationClient(TestCase):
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
