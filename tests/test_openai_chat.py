import json
import threading
import time
import unittest
import urllib.request
from openai_chat_server import run_server

TEST_PORT = 6666


class TestOpenAIChatServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server_thread = threading.Thread(target=run_server, kwargs={"port": TEST_PORT}, daemon=True)
        cls.server_thread.start()
        time.sleep(0.5)

    def test_chat_completion_endpoint(self):
        payload = {
            "model": "x8d-sub-byte-chat",
            "messages": [
                {"role": "system", "content": "You are x8D Chat."},
                {"role": "user", "content": "Hello, x8D!"},
            ],
        }
        req = urllib.request.Request(
            f"http://127.0.0.1:{TEST_PORT}/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=10) as resp:
            self.assertEqual(resp.status, 200)
            data = json.load(resp)

        self.assertEqual(data["object"], "chat.completion")
        self.assertEqual(data["model"], "x8d-sub-byte-chat")
        self.assertIn("choices", data)
        self.assertEqual(data["choices"][0]["message"]["role"], "assistant")
        self.assertTrue(data["choices"][0]["message"]["content"])


if __name__ == "__main__":
    unittest.main()
