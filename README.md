# Hello Agent (Python)

A starter Vlinder agent that greets users, remembers names across sessions, and
fetches fun facts from an LLM.

## Quick start

```bash
# Build the container image
./build.sh

# Run with vlinder
vlinder agent run -p .
```

## How it works

The agent is an HTTP server on port 8080. Vlinder sends user messages as POST
requests and reads the plain-text response.

To call platform services (inference, storage, etc.) the agent makes HTTP calls
to the **bridge** — a sidecar URL provided via `VLINDER_BRIDGE_URL`.

## Bridge helpers

`agent.py` defines helper functions for every bridge operation:

| Function | Endpoint | Description |
|----------|----------|-------------|
| `infer(prompt, max_tokens)` | `/infer` | LLM completion |
| `embed(text)` | `/embed` | Text embedding |
| `kv_get(path)` | `/kv/get` | Read KV value |
| `kv_put(path, content)` | `/kv/put` | Write KV value (base64) |
| `kv_list(prefix)` | `/kv/list` | List KV keys |
| `kv_delete(path)` | `/kv/delete` | Delete KV key |
| `vector_store(key, vector, metadata)` | `/vector/store` | Store vector |
| `vector_search(vector, limit)` | `/vector/search` | Search vectors |
| `vector_delete(key)` | `/vector/delete` | Delete vector |
| `delegate(agent, input)` | `/delegate` | Delegate to agent |
| `wait(handle)` | `/wait` | Wait for result |

## Customising

1. Edit `agent.py` — change `handle_message()` to implement your logic
2. Update `agent.toml` — change the name, description, models, and services
3. Rebuild with `./build.sh`
