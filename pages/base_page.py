"""
Base Page Object - HTTP Methods
"""

import requests
import logging

logger = logging.getLogger(__name__)


class BasePage:
    def __init__(self, session=None):
        if session is None:
            self.session = requests.Session()
            self.session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
        else:
            self.session = session

    def set_auth_token(self, token: str):
        """Set authorization header with token"""
        self.session.headers.update({
            'Authorization': f'Bearer {token}'
        })
        logger.info(f"Auth token set")
    
    def get_session(self):
        """Return current session"""
        return self.session
    
    def get(self, url: str, **kwargs):
        """GET request"""
        logger.debug(f"GET {url}")
        response = self.session.get(url, **kwargs)
        logger.debug(f"Response: {response.status_code}")
        return response
    
    def post(self, url: str, data: dict = None, **kwargs):
        """POST request"""
        logger.debug(f"POST {url}")
        response = self.session.post(url, json=data, **kwargs)
        logger.debug(f"Response: {response.status_code}")
        return response