from pages.base_page import BasePage
from config import ENDPOINTS, CREDENTIALS, save_token, get_saved_token
import logging

logger = logging.getLogger(__name__)

class LoginPage(BasePage):
    """Login operations"""

    def __init__(self):
        super().__init__()
        self.token = None

    def login(self):
        # Use saved token if available
        saved_token = get_saved_token()
        if saved_token:
            self.token = saved_token
            self.set_auth_token(saved_token)
            logger.info("Using saved token")
            return {
                "success": True,
                "token": saved_token
            }

        logger.info(f"Logging in as: {CREDENTIALS['email']}")

        # Login request
        response = self.post(ENDPOINTS["login"], data=CREDENTIALS)
        logger.info(f"Login response: {response.status_code} {response.text}")

        if response.status_code != 200:
            logger.error(f"Login failed: {response.status_code}")
            return {
                "success": False,
                "token": None
            }

        data = response.json()

        # Extract token from correct path
        self.token = data.get("data", {}).get("access_token")

        if not self.token:
            logger.error(f"Token not found in response: {data}")
            return {
                "success": False,
                "token": None
            }

        save_token(self.token)
        self.set_auth_token(self.token)
        logger.info("[OK] Login successful - Token saved")

        return {
            "success": True,
            "token": self.token
        }
