import os
import unittest
from unittest.mock import patch

from bridge import app


class BridgeAuthTest(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_missing_token(self):
        with patch.dict(os.environ, {"ZEMALA_API_TOKEN": "test-secret"}):
            response = self.client.post(
                "/observe",
                json={}
            )
        self.assertIn(response.status_code, (401, 403))

    def test_invalid_token(self):
        with patch.dict(os.environ, {"ZEMALA_API_TOKEN": "test-secret"}):
            response = self.client.post(
                "/observe",
                headers={"Authorization": "Bearer invalid-token"},
                json={}
            )
        self.assertIn(response.status_code, (401, 403))

    def test_valid_token(self):
        with patch.dict(os.environ, {"ZEMALA_API_TOKEN": "test-secret"}):
            response = self.client.post(
                "/observe",
                headers={"Authorization": "Bearer test-secret"},
                json={}
            )
        self.assertNotIn(response.status_code, (401, 403))


if __name__ == "__main__":
    unittest.main(verbosity=2)
