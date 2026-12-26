# Module 06: Runner and Events

**Version:** 5.0 (Programmatic agent execution)

## Business requirement

Execute our agent directly from Python and inspect what happens internally.

## Architecture

```mermaid
sequenceDiagram
    participant P as Python
    participant R as Runner
    participant S as Session service
    participant A as Agent
    participant G as Gemini

    P->>R: User message
    R->>S: Load or create session
    R->>A: Execute agent
    A->>G: Model request
    G-->>A: Generated response
    A-->>R: Events
    R->>S: Save events
    R-->>P: Return events
```

## Create `helpdesk/runner.py`

```python
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from .agent import root_agent
from .settings import APP_NAME


# Temporary conversation storage.
session_service = InMemorySessionService()


runner = Runner(

    # Application namespace.
    app_name=APP_NAME,

    # Agent to execute.
    agent=root_agent,

    # Conversation storage.
    session_service=session_service,

    # Automatically create missing sessions.
    auto_create_session=True,
)
```

## Create `helpdesk/events.py`

```python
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
```

## Create `main.py`

```python
import asyncio

from helpdesk.runner import runner

from helpdesk.messages import create_message

from helpdesk.events import get_text, event_details


async def ask_agent(question):

    # Convert employee input into ADK Content.
    message = create_message(question)

    async for event in runner.run_async(

        # Current employee identifier.
        user_id="Rohit",

        # Current conversation identifier.
        session_id="chat_001",

        # New user message.
        new_message=message,
    ):

        # Inspect every execution event.
        print(event_details(event))

        # Display the completed response.
        if event.is_final_response():
            print("Assistant:", get_text(event))


async def main():

    try:
        await ask_agent("What is a VPN?")

    finally:
        # Release runner resources.
        await runner.close()


if __name__ == "__main__":
    asyncio.run(main())
```

## Execute

```bat
python main.py
```

## Test scenarios

| Test | Expected result |
|---|---|
| Normal question | Model response |
| Inspect author | Agent identifier |
| Inspect invocation ID | Execution grouping |
| Inspect state | Saved answer |
| Inspect token usage | Available token metadata |
| Empty question | Input validation error |
| Invalid API configuration | Execution error |

## Learning checkpoint

A message is the input. Events describe what happened during execution.
