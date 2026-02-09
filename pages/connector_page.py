import logging
from .base_page import BasePage
from config import ENDPOINTS

logger = logging.getLogger(__name__)


class ConnectorPage(BasePage):
    """Connector operations"""

    def __init__(self, session=None):
        super().__init__(session=session)

    def get_connector(self, connector_key: str):
        response = self.get(ENDPOINTS["read_connectors"])

        if response.status_code != 200:
            return {
                "connector_id": None,
                "status": "error",
                "is_connected": False
            }

        config_connectors = response.json().get("data", {}).get("config_connectors", [])
        if not config_connectors:
            return {
                "connector_id": None,
                "status": "not_found",
                "is_connected": False
            }

        connector = next(
            (c for c in config_connectors if c.get("key") == connector_key),
            None
        )

        if not connector:
            return {
                "connector_id": None,
                "status": "not_found",
                "is_connected": False
            }

        user_connector = connector.get("user_connector", {})
        is_connected = user_connector.get("enabled", False)
        connector_id = user_connector.get("id") or connector.get("id")

        return {
            "connector_id": connector_id,
            "status": "connected" if is_connected else "disconnected",
            "is_connected": is_connected
        }
