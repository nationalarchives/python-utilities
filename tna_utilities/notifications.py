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

    :param api_environment: A Wagtail environment name, defaulting to production.
    :param api_key: The required API key for authentication with the Wagtail API.
    :param api_version: The API version number, defaulting to 2.
    :param api_override_url: An explicit base API URL, overriding the environment and version.
    :raises ValueError: If the API key is missing or the environment or version is invalid.
    """

    def __init__(
        self,
        api_environment: str = "production",
        api_key: str | None = None,
        *,
        api_version: int = 2,
        api_override_url: str | None = None,
    ):
        if not api_key:
            raise ValueError("api_key is required")

        if api_override_url is not None:
            base_url = api_override_url
        elif api_environment in WAGTAIL_API_URLS:
            if (
                not isinstance(api_version, int)
                or isinstance(api_version, bool)
                or api_version < 1
            ):
                raise ValueError("api_version must be a positive integer")
            base_url = f"{WAGTAIL_API_URLS[api_environment]}/v{api_version}"
        else:
            raise ValueError(
                "Unrecognised Wagtail environment; expected develop, staging, "
                "or production"
            )

        super().__init__(base_url)
        self.add_default_header("Authorization", f"Token {api_key}")
        self.api_version = api_version

    def retrieve_notifications(self, timeout: int = 10) -> dict:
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
        returned as received.

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the notification data.
        """
        return self.get("/globals/notifications", timeout=timeout)

    def get_global_alert(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current global alert.

        If the application needs both the global alert and the mourning notice,
        it should call `retrieve_notifications` directly to avoid multiple API requests.

        Example response:
            {
                "global_alert": {
                    "title": "Alert title",
                    "message": "<p>Alert message</p>",
                    "alert_level": "high",
                    "cascade": true,
                    "uid": 1796054178395
                }
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the global alert data.
        """
        return self.retrieve_notifications(timeout=timeout)["global_alert"]

    def get_mourning_notice(self, timeout: int = 10) -> dict | None:
        """Retrieve and return the current mourning notice.

        If the application needs both the global alert and the mourning notice,
        it should call `retrieve_notifications` directly to avoid multiple API requests.

        Example response:
            {
                "mourning_notice": {
                    "title": "Notice title",
                    "message": "<p>Notice message</p>"
                }
            }

        :param timeout: The timeout for the API request in seconds.
        :return: A dictionary containing the mourning notice data.
        """
        return self.retrieve_notifications(timeout=timeout)["mourning_notice"]
