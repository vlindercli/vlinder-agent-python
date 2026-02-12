"""Hello Agent — a starter Vlinder agent in Python.

Demonstrates the state machine pattern: KV storage (to remember names)
and inference (for fun facts). Each service call is a separate step —
the platform executes it and calls the agent back with the result.
"""

from vlinder import Agent

agent = Agent()


@agent.on_invoke
def handle_invoke(ctx):
    text = ctx.input.strip().lower()

    if text.startswith("my name is "):
        name = ctx.input.strip()[len("my name is "):]
        ctx.state["cmd"] = "save_name"
        ctx.state["name"] = name
        ctx.kv_put("/user/name", name)

    elif text in ("who am i", "who am i?", "what is my name", "what is my name?"):
        ctx.state["cmd"] = "recall_name"
        ctx.kv_get("/user/name")

    elif text in ("surprise me", "surprise me!"):
        ctx.state["cmd"] = "fun_fact"
        ctx.infer("phi3", "Tell me a short, surprising fun fact in one sentence.")

    else:
        ctx.state["cmd"] = "greet"
        ctx.kv_get("/user/name")


@agent.on_kv_put
def handle_kv_put(ctx):
    if ctx.state["cmd"] == "save_name":
        ctx.complete(f"Nice to meet you, {ctx.state['name']}! I'll remember that.")


@agent.on_kv_get
def handle_kv_get(ctx):
    cmd = ctx.state["cmd"]
    name = ctx.data.decode() if ctx.data else ""

    if cmd == "recall_name":
        if name:
            ctx.complete(f"You're {name}!")
        else:
            ctx.complete("I don't know your name yet. Tell me with: my name is <name>")

    elif cmd == "greet":
        if name:
            ctx.complete(f"Hello, {name}! Say 'surprise me' for a fun fact, or tell me something.")
        else:
            ctx.complete("Hello! Tell me your name with: my name is <name>")


@agent.on_infer
def handle_infer(ctx):
    ctx.complete(ctx.text)


@agent.on_error
def handle_error(ctx):
    cmd = ctx.state.get("cmd", "")
    if cmd == "fun_fact":
        ctx.complete(f"I tried to think of something fun but hit an error: {ctx.message}")
    elif cmd in ("recall_name", "greet"):
        ctx.complete("Hello! Tell me your name with: my name is <name>")
    else:
        ctx.complete(f"Error: {ctx.message}")


if __name__ == "__main__":
    agent.run()
