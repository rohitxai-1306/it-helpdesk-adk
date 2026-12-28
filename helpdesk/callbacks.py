def count_visits(callback_context):

    # Read current ADK session state.
    state = callback_context.state

    # Feature - Callback: counts how many times the agent was started in this chat.
    state["visits"] = state.get("visits", 0) + 1

    # Continue normal agent execution.
    return None
