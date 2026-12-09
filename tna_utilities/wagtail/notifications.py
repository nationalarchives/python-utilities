from ..api import SimpleJsonApiClient


class TNAWagtailNotifications:
    api_url: str = ""
    api_key: str = ""
    notifications_endpoint: str = "notifications"
    endpoint: str = "globals/notifications"
    client: SimpleJsonApiClient | None = None

    def __init__(self, api_url, api_key=""):
        if not api_url:
            raise ValueError("API URL is required")
        self.api_url = api_url
        self.api_key = api_key

    def get_all(self):
        if not self.client:
            self.client = SimpleJsonApiClient(self.api_url)
            if self.api_key:
                self.client.add_default_header("Authorization", f"Token {self.api_key}")

        response = self.client.get(self.notifications_endpoint)
        return response.get("results", {})

    def global_notification(self):
        notifications = self.get_all()
        return notifications.get("global_alert")

    def mourning_notice(self):
        notifications = self.get_all()
        return notifications.get("mourning_notice")
