from .api import SimpleJsonApiClient


class WagtailNotificationClient(SimpleJsonApiClient):
    """
    Client for interacting with Wagtail notifications API.

    :param api_url: The base URL of the Wagtail API.
    :param api_key: The generated API key for authentication with the Wagtail API.
    """

    def __init__(
        self,
        api_url: str,
        api_key: str,
    ):
        super().__init__(api_url)
        self.add_default_header("Authorization", f"Token {api_key}")

    def retrieve_notifications(self, timeout: int = 10) -> dict:
        """
        Retrieve notifications from the Wagtail API.

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the notification data.
        """
        return self.get("/globals/notifications", timeout=timeout)
