def get_text(event):

    # Some events contain only execution information.
    if not event.content:
        return ""

    # Extract user-visible response text.
    return "".join(
        part.text
        for part in event.content.parts or []
        if part.text and not part.thought
    )


def event_details(event):

    # Convert important execution information
    # into a UI-friendly dictionary.
    usage = event.usage_metadata

    return {

        # Unique event identifier.
        "event_id": event.id,

        # Groups events from one execution.
        "invocation_id": event.invocation_id,

        # Agent or component that created the event.
        "author": event.author,

        # Indicates streaming content.
        "partial": event.partial,

        # Indicates a final response.
        "final": event.is_final_response(),

        # State modifications.
        "state_changes": event.actions.state_delta,

        # Requested tool operations.
        "tool_calls": [
            call.model_dump(mode="json", exclude_none=True)
            for call in event.get_function_calls()
        ],

        # Returned tool results.
        "tool_results": [
            result.model_dump(mode="json", exclude_none=True)
            for result in event.get_function_responses()
        ],

        # Input token consumption.
        "input_tokens": usage.prompt_token_count if usage else None,

        # Generated token consumption.
        "output_tokens": usage.candidates_token_count if usage else None,

        # Cached input token consumption.
        "cached_tokens": usage.cached_content_token_count if usage else None,

        # Indicates conversation summarization.
        "compaction": bool(event.actions.compaction),

        # Execution error information.
        "error": event.error_message,
    }
