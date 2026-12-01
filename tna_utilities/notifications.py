from urllib.parse import urlsplit

from .api import SimpleJsonApiClient

# Predefined Wagtail API URLs for different environments.
WAGTAIL_API_URLS = {
    "develop": "https://dev-wagtail.nationalarchives.gov.uk/api/v2",
    "staging": "https://staging-wagtail.nationalarchives.gov.uk/api/v2",
    "production": "https://wagtail.nationalarchives.gov.uk/api/v2",
    "local": "http://localhost:8000/api/v2",
}


class WagtailNotificationClient(SimpleJsonApiClient):
    """
    Client for interacting with Wagtail notifications API.

    :param api_environment: A Wagtail environment name, defaulting to production.
        An explicit URL is also accepted for existing positional calls.
    :param api_key: The required API key for authentication with the Wagtail API.
    :param api_url: An explicit base API URL, overriding the environment URL.
    :raises ValueError: If the API key is missing or the environment or URL is invalid.
    """

    def __init__(
        self,
        api_environment: str = "production",
        api_key: str | None = None,
        *,
        api_url: str | None = None,
    ):
        if api_key is None:
            raise ValueError("api_key is required")

        if api_environment in WAGTAIL_API_URLS:
            if api_url is None:
                api_url = WAGTAIL_API_URLS[api_environment]
        elif api_url is None:
            api_url = api_environment
        else:
            raise ValueError(
                "Unrecognised Wagtail environment; expected develop, staging, "
                "production, or local"
            )

        parsed_url = urlsplit(api_url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            raise ValueError(
                "Expected a Wagtail environment (develop, staging, production, "
                "local) or an HTTP(S) API URL"
            )
        super().__init__(api_url)
        self.add_default_header("Authorization", f"Token {api_key}")

    def retrieve_notifications(self, timeout: int = 10) -> dict:
        """
        Retrieve notifications from the Wagtail API.

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the notification data.
        """
        return self.get("/globals/notifications", timeout=timeout)
