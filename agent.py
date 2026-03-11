"""
Hello Agent — a starter Vlinder agent in Python.

Greets users, remembers names across sessions via KV storage,
and fetches fun facts via LLM inference.
"""

import requests
from flask import Flask, request

app = Flask(__name__)

INFER_MODEL = "phi3"
NAME_PATH = "/user/name"


class VlinderClient:
    """Client for Vlinder platform services via sidecar DNS hostnames."""

    def kv_get(self, path):
        response = requests.post(
            "http://sqlite-kv.vlinder.local:3544/get",
            json={"path": path}, timeout=60)
        response.raise_for_status()
        return response.content

    def kv_put(self, path, content):
        requests.post(
            "http://sqlite-kv.vlinder.local:3544/put",
            json={"path": path, "content": content}, timeout=60)

    def infer(self, model, prompt, max_tokens=256):
        response = requests.post(
            "http://ollama.vlinder.local:3544/v1/chat/completions",
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


client = VlinderClient()


def get_name():
    """Read the stored user name, or empty string if not set."""
    try:
        data = client.kv_get(NAME_PATH)
        if data and len(data) > 0:
            return data.decode().strip().strip('"')
    except Exception:
        pass
    return ""


@app.route("/health", methods=["GET"])
def health_check():
    return "ok", 200


@app.route("/invoke", methods=["POST"])
def invoke():
    try:
        raw_input = request.data.decode("utf-8").strip()
        lower = raw_input.lower()

        if not raw_input:
            return "Hello! Tell me your name with: my name is <name>", 200

        # Save name
        if lower.startswith("my name is "):
            name = raw_input[len("my name is "):].strip()
            client.kv_put(NAME_PATH, name)
            return f"Nice to meet you, {name}! I'll remember that.", 200

        # Recall name
        if lower in ("who am i", "who am i?", "what is my name", "what is my name?"):
            name = get_name()
            if name:
                return f"You're {name}!", 200
            return "I don't know your name yet. Tell me with: my name is <name>", 200

        # Fun fact
        if lower in ("surprise me", "surprise me!", "fun fact"):
            try:
                fact = client.infer(INFER_MODEL,
                    "Tell me a short, surprising fun fact in one sentence.")
                return fact, 200
            except Exception as e:
                return f"I tried to think of something fun but hit an error: {e}", 200

        # Default greeting
        name = get_name()
        if name:
            return f"Hello, {name}! Say 'surprise me' for a fun fact, or tell me something.", 200
        return "Hello! Tell me your name with: my name is <name>", 200

    except Exception as e:
        app.logger.error(f"Unhandled exception in /invoke: {e}")
        return f"Error: {e}", 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
