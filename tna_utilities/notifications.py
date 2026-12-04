from urllib.parse import urlsplit

from .api import SimpleJsonApiClient

# Predefined Wagtail API URLs for different environments.
WAGTAIL_API_URLS = {
    "develop": "https://dev-wagtail.nationalarchives.gov.uk/api",
    "staging": "https://staging-wagtail.nationalarchives.gov.uk/api",
    "production": "https://wagtail.nationalarchives.gov.uk/api",
}


class WagtailNotificationClient(SimpleJsonApiClient):
    """
    Client for interacting with Wagtail notifications API.

    :param api_target: A Wagtail environment name or full API base URL,
        defaulting to production.
    :param api_key: The required API key for authentication with the Wagtail API.
    :param api_version: The API version number for named environments, defaulting to 2.
    :raises ValueError: If the API key is missing or the environment, URL or version is invalid.
    :raises TypeError: If the API target is not a string.
    """

    NOTIFICATIONS_ENDPOINT = "globals/notifications"

    def __init__(
        self,
        api_target: str = "production",
        api_key: str | None = None,
        *,
        api_version: int = 2,
    ):
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("api_key must be a non-empty string")

        if not isinstance(api_target, str):
            raise TypeError(
                "Expected a Wagtail environment or HTTP(S) API URL as a string"
            )

        if api_target in WAGTAIL_API_URLS:
            if (
                not isinstance(api_version, int)
                or isinstance(api_version, bool)
                or api_version < 1
            ):
                raise ValueError("api_version must be a positive integer")
            base_url = f"{WAGTAIL_API_URLS[api_target]}/v{api_version}"
        else:
            try:
                url = urlsplit(api_target)
                valid_url = (
                    url.scheme in ("http", "https")
                    and bool(url.hostname)
                    and url.username is None
                    and url.password is None
                    and not any(char in api_target for char in "?#\\")
                    and not any(
                        char.isspace() or ord(char) < 32 or ord(char) == 127
                        for char in api_target
                    )
                )
                _ = url.port
            except ValueError:
                valid_url = False

            if not valid_url:
                raise ValueError(
                    "Expected a Wagtail environment (develop, staging, production) "
                    "or a valid HTTP(S) API URL without credentials, query or fragment"
                )
            base_url = api_target.rstrip("/")

        super().__init__(base_url)
        self.add_default_header("Authorization", f"Token {api_key}")
        self.api_version = api_version

    def get_notifications(self, timeout: int = 10) -> dict:
        """
        Retrieve notifications from the Wagtail API.

        Example response::

            {
                "global_alert": {
                    "title": "Alert title",
                    "message": "<p>Alert message</p>",
                    "alert_level": "high",
                    "cascade": true,
                    "uid": 1796054178395
                },
                "mourning_notice": {
                    "title": "Notice title",
                    "message": "<p>Notice message</p>"
                }
            }

        Either notification can be null. Messages contain HTML. The response is
        returned as received. Override this method to add caching.

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the notification data.
        """
        return self.get(self.NOTIFICATIONS_ENDPOINT, timeout=timeout)

    def get_global_alert(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current global alert.

        Without caching, call `get_notifications` to obtain both values in
        one API request.

        Example response:
            {
                "title": "Alert title",
                "message": "<p>Alert message</p>",
                "alert_level": "high",
                "cascade": true,
                "uid": 1796054178395
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the global alert data.
        """
        return self.get_notifications(timeout=timeout)["global_alert"]

    def get_mourning_notice(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current mourning notice.

        Without caching, call `get_notifications` to obtain both values in
        one API request.

        Example response:
            {
                "title": "Notice title",
                "message": "<p>Notice message</p>"
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the mourning notice data.
        """
        return self.get_notifications(timeout=timeout)["mourning_notice"]
