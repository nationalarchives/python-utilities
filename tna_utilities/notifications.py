from .api import SimpleJsonApiClient


class WagtailNotificationClient(SimpleJsonApiClient):
    """
    Client for interacting with Wagtail notifications API.

    :param api_url: The base URL of the Wagtail API.
    :param api_key: The generated API key for authentication with the Wagtail API.
    :param default_headers: Optional override for default headers to include in every request.
    :param default_params: Optional default query parameters to include in every request.
    """

    def __init__(
        self,
        api_url: str,
        api_key: str,
        default_headers: dict | None = None,
        default_params: dict | None = None,
    ):
        super().__init__(
            api_url, default_headers=default_headers, default_params=default_params
        )
        self.add_default_header("Authorization", f"Token {api_key}")

    def retrieve_notifications(self) -> dict:
        return self.get("/globals/notifications")
