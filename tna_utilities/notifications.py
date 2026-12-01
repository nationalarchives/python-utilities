from .api import SimpleJsonApiClient


class WagtailNotificationClient(SimpleJsonApiClient):
    def __init__(self, api_url, api_key):
        super().__init__(api_url)
        self.api_key = api_key
        self.add_default_header("Authorization", f"Token {self.api_key}")

    def retrieve_notifications(self) -> dict:
        return self.get("/globals/notifications")
