import os
import unittest
from unittest.mock import patch

import bridge


class ObserveIntegrationTest(unittest.TestCase):

    def setUp(self):
        bridge.app.config["TESTING"] = True
        self.client = bridge.app.test_client()

    def test_missing_token_does_not_write(self):
        with patch.dict(
            os.environ,
            {"ZEMALA_API_TOKEN": "test-secret"}
        ):
            with patch.object(
                bridge, "write_observation"
            ) as writer:
                response = self.client.post(
                    "/observe",
                    json={}
                )

        self.assertEqual(response.status_code, 401)
        writer.assert_not_called()

    def test_invalid_token_does_not_write(self):
        with patch.dict(
            os.environ,
            {"ZEMALA_API_TOKEN": "test-secret"}
        ):
            with patch.object(
                bridge, "write_observation"
            ) as writer:
                response = self.client.post(
                    "/observe",
                    headers={
                        "Authorization": "Bearer invalid-token"
                    },
                    json={}
                )

        self.assertIn(response.status_code, (401, 403))
        writer.assert_not_called()

    def test_valid_token_and_payload_calls_writer(self):
        valid_payload = {
            "event_type": "SECURITY_TEST",
            "timestamp": "2026-11-28T08:00:00",
            "source": "isolated-test",
            "payload": {
                "test": True
            },
            "type": "SECURITY_TEST",
            "chat_bridge_turn": "integration-test-001",
            "user": "test-user",
            "text": "ZEMALA positive integration test"
        }

        with patch.dict(
            os.environ,
            {"ZEMALA_API_TOKEN": "test-secret"}
        ):
            with patch.object(
                bridge, "write_observation"
            ) as writer:
                writer.return_value = {"hash": "mock-hash"}
                response = self.client.post(
                    "/observe",
                    headers={
                        "Authorization": "Bearer test-secret"
                    },
                    json=valid_payload
                )

        self.assertEqual(response.status_code, 200)
        writer.assert_called_once_with(valid_payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
