def pending_request(events):

    # Feature - Pending actions: finds an approval or review that is still waiting.
    waiting = {}

    for event in events:

        # Identify pending tool calls.
        for call in event.get_function_calls():
            if call.name in ("review", "adk_request_confirmation"):
                waiting[call.id] = call

        # Inspect completed function responses.
        for result in event.get_function_responses():

            # A pending review still requires completion.
            if result.name == "review" and result.response.get("status") == "pending":
                continue

            # Remove completed operations.
            waiting.pop(result.id, None)

    return next(iter(waiting.values()), None)
