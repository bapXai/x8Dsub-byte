#!/usr/bin/env python3
import json
import time
import uuid
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"
DEFAULT_PORT = 666


class OpenAIChatHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_POST(self):
        if self.path == "/v1/chat/completions":
            self.handle_chat_completions()
        else:
            self.send_error(404, "Not Found")

    def handle_chat_completions(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        try:
            payload = json.loads(body.decode("utf-8"))
        except Exception:
            self.send_error(400, "Invalid JSON")
            return

        messages = payload.get("messages", [])
        model = payload.get("model", "x8d-sub-byte-chat")
        response_text = self.generate_chat_response(messages)

        response = {
            "id": f"chatcmpl-{uuid.uuid4().hex}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": response_text},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": len(response_text.split()),
                "completion_tokens": len(response_text.split()),
                "total_tokens": len(response_text.split()) * 2,
            },
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode("utf-8"))

    def generate_chat_response(self, messages):
        if not messages:
            return "Hello from x8D Chat. Send a prompt to begin a conversation."

        last_user = None
        for message in reversed(messages):
            if message.get("role") == "user":
                last_user = message.get("content", "")
                break

        if not last_user:
            return "I am ready to chat. Please send a user message."

        return (
            f"x8D says: I received your message — '{last_user}'. "
            "This is an OpenAI-compatible chat endpoint running on port 666. "
            "Ask follow-up questions and I will reply in the same format."
        )


def run_server(port=DEFAULT_PORT):
    server_address = ("0.0.0.0", port)
    httpd = ThreadingHTTPServer(server_address, OpenAIChatHandler)
    print(f"OpenAI-compatible x8D chat endpoint listening on http://0.0.0.0:{port}")
    print(f"OpenAI-compatible UI available at http://0.0.0.0:{port}/")
    httpd.serve_forever()


if __name__ == "__main__":
    run_server()
