"""Hello Agent — a starter Vlinder agent in Python.

Demonstrates all bridge helper functions. The main logic uses KV storage
(to remember the user's name) and inference (for fun facts). The remaining
helpers are defined so you can see how to call every service.
"""

import base64
import json
import os
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler

BRIDGE_URL = os.environ.get("VLINDER_BRIDGE_URL", "http://host.containers.internal:9000")

# ---------------------------------------------------------------------------
# Bridge helpers — one function per SDK operation
# ---------------------------------------------------------------------------

def bridge_call(path: str, body: dict) -> str:
    """POST JSON to a bridge endpoint and return the response body."""
    data = json.dumps(body).encode()
    req = urllib.request.Request(
        f"{BRIDGE_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode()


def infer(prompt: str, max_tokens: int = 256) -> str:
    """Ask the LLM for a completion."""
    return bridge_call("/infer", {"model": "phi3", "prompt": prompt, "max_tokens": max_tokens})


def embed(text: str) -> str:
    """Get an embedding vector for text."""
    return bridge_call("/embed", {"model": "phi3", "text": text})


def kv_get(path: str) -> str:
    """Read a value from KV storage."""
    return bridge_call("/kv/get", {"path": path})


def kv_put(path: str, content: str) -> str:
    """Write a value to KV storage (content is base64-encoded)."""
    encoded = base64.b64encode(content.encode()).decode()
    return bridge_call("/kv/put", {"path": path, "content": encoded})


def kv_list(prefix: str) -> str:
    """List keys in KV storage under a prefix."""
    return bridge_call("/kv/list", {"path": prefix})


def kv_delete(path: str) -> str:
    """Delete a key from KV storage."""
    return bridge_call("/kv/delete", {"path": path})


def vector_store(key: str, vector: list[float], metadata: str) -> str:
    """Store a vector with metadata."""
    return bridge_call("/vector/store", {"key": key, "vector": vector, "metadata": metadata})


def vector_search(vector: list[float], limit: int = 5) -> str:
    """Search for similar vectors."""
    return bridge_call("/vector/search", {"vector": vector, "limit": limit})


def vector_delete(key: str) -> str:
    """Delete a stored vector."""
    return bridge_call("/vector/delete", {"key": key})


def delegate(agent: str, input_text: str) -> str:
    """Delegate work to another agent."""
    return bridge_call("/delegate", {"agent": agent, "input": input_text})


def wait(handle: str) -> str:
    """Wait for a delegation result."""
    return bridge_call("/wait", {"handle": handle})


# ---------------------------------------------------------------------------
# Agent logic
# ---------------------------------------------------------------------------

def handle_message(user_input: str) -> str:
    """Process a user message and return a response."""
    text = user_input.strip().lower()

    # Remember the user's name
    if text.startswith("my name is "):
        name = user_input.strip()[len("my name is "):]
        kv_put("/user/name", name)
        return f"Nice to meet you, {name}! I'll remember that."

    # Recall the user's name
    if text in ("who am i", "who am i?", "what is my name", "what is my name?"):
        try:
            name = kv_get("/user/name")
            return f"You're {name}!"
        except Exception:
            return "I don't know your name yet. Tell me with: my name is <name>"

    # Ask the LLM for a fun fact
    if text in ("surprise me", "surprise me!"):
        try:
            fact = infer("Tell me a short, surprising fun fact in one sentence.")
            return fact
        except Exception as e:
            return f"I tried to think of something fun but hit an error: {e}"

    # Default greeting
    try:
        name = kv_get("/user/name")
        return f"Hello, {name}! Say 'surprise me' for a fun fact, or tell me something."
    except Exception:
        return "Hello! Tell me your name with: my name is <name>"


class AgentHandler(BaseHTTPRequestHandler):
    """HTTP handler for the Vlinder agent protocol."""

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode() if length > 0 else ""
        response = handle_message(body)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(response.encode())

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Suppress default logging


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), AgentHandler)
    print("Hello Agent listening on :8080")
    server.serve_forever()
