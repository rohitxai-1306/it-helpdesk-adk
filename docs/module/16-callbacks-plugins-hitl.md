# Module 16: Callbacks, plugins and human-in-the-loop

**Version:** 15.0 (Controlled execution)

### Business requirement

The company wants to monitor execution and prevent ticket closure without employee confirmation.

## 16.1 Create `helpdesk/callbacks.py`

```python
def count_visits(callback_context):

    # Read current ADK session state.
    state = callback_context.state

    # Count agent entries.
    state["visits"] = state.get("visits", 0) + 1

    # Continue normal agent execution.
    return None
```

## 16.2 Create `helpdesk/plugins.py`

```python
from google.adk.plugins.base_plugin import BasePlugin


class AuditPlugin(BasePlugin):

    def __init__(self):

        # Unique plugin identifier.
        super().__init__(name="audit")

        # Record current execution authors.
        self.authors = []


    async def on_event_callback(
        self,
        *,
        invocation_context,
        event,
    ):

        # Record the event source without
        # logging message contents.

        self.authors.append(event.author)

        # Preserve the original event.
        return None
```

## 16.3 Create `helpdesk/approvals.py`

```python
from uuid import uuid4

from google.adk.tools import (
    ToolContext,
    FunctionTool,
    LongRunningFunctionTool,
)

from .tools import lookup


def close_ticket(
    ticket_id: str,
    tool_context: ToolContext,
) -> dict:

    """Close an employee-owned training ticket."""


    # Revalidate the ticket and employee.
    row = lookup(ticket_id, tool_context)


    if "error" not in row:

        # Save the approved change across
        # this employee's conversations.

        tool_context.state[
            "user:" + row["id"]
        ] = "Closed"

        row["status"] = "Closed"


    return row


def review(
    ticket_id: str,
    tool_context: ToolContext,
) -> dict:

    """Start a simulated background ticket review."""


    row = lookup(ticket_id, tool_context)

    if "error" in row:

        return row


    # Simulate an external background job.
    return {
        "job": uuid4().hex,
        "ticket": row["id"],
        "status": "pending",
    }


def approval_tools():

    return [
        FunctionTool(

            # Operation being protected.
            func=close_ticket,

            # Require explicit human approval.
            require_confirmation=True,
        ),
        LongRunningFunctionTool(

            # Operation completed later.
            func=review,
        ),
    ]
```

## 16.4 Update `helpdesk/messages.py`

Append:

```python
def create_tool_response(call, result):

    # Match the original pending operation.
    response = types.FunctionResponse(
        id=call.id,
        name=call.name,
        response=result,
    )


    return types.Content(
        role="user",
        parts=[
            types.Part(
                function_response=response
            )
        ],
    )
```

## 16.5 Create `helpdesk/human_loop.py`

```python
def pending_request(events):

    # Track unresolved operations.
    waiting = {}


    for event in events:

        # Identify pending tool calls.
        for call in event.get_function_calls():

            if call.name in (
                "review",
                "adk_request_confirmation",
            ):

                waiting[call.id] = call


        # Inspect completed function responses.
        for result in event.get_function_responses():

            # A pending review still requires completion.
            if (
                result.name == "review"
                and result.response.get("status") == "pending"
            ):

                continue


            # Remove completed operations.
            waiting.pop(result.id, None)


    return next(iter(waiting.values()), None)
```

## 16.6 Update `helpdesk/prompts.py`

Append:

```python
TOOL_RULES += """

Use close_ticket only when the employee
explicitly requests ticket closure.

Never approve a request yourself.

Wait for human confirmation.

Use review to start a background investigation.

Never report a pending investigation as completed.

"""
```

## 16.7 Final version of `helpdesk/agent.py`

Replace the complete file so all our accumulated changes are included.

```python
from google.adk.agents import Agent

from google.adk.tools import load_memory

from .settings import MODEL, MODEL_CONFIG

from .prompts import (
    SYSTEM_PROMPT,
    DYNAMIC_PROMPT,
    TOOL_RULES,
)

from .advanced_tools import (
    DeskTools,
    handle_tool_error,
)

from .specialists import (
    vpn_specialist,
    search_agent,
)

from .structured import structured_agent

from .artifacts import save_note

from .callbacks import count_visits

from .approvals import approval_tools

from .caching import training_manual


def build_agent(mode="Desk", cache=False):

    # Independent Google Search mode.
    if mode == "Search":

        return search_agent()


    # Independent JSON extraction mode.
    if mode == "JSON":

        return structured_agent()


    # Optional large stable reference content.
    manual = training_manual() if cache else ""


    tools = [

        # Ticket and VPN tools.
        DeskTools(),

        # Agent as a tool.
        vpn_specialist(),

        # Cross-session memory retrieval.
        load_memory,

        # Artifact generation.
        save_note,

        # Approval and long-running operations.
        *approval_tools(),
    ]


    return Agent(

        # Technical identifier.
        name="it_helpdesk",

        # Configured Gemini model.
        model=MODEL,

        # Business capability.
        description="Enterprise IT support assistant.",

        # Stable instructions and reference content.
        static_instruction=(
            SYSTEM_PROMPT
            + TOOL_RULES
            + "\n"
            + manual
        ),

        # Dynamic state-based instructions.
        instruction=DYNAMIC_PROMPT,

        # Include conversation history.
        include_contents="default",

        # Model settings.
        generate_content_config=MODEL_CONFIG,

        # Registered tools.
        tools=tools,

        # Agent lifecycle callback.
        before_agent_callback=count_visits,

        # Tool error handling.
        on_tool_error_callback=handle_tool_error,

        # Persist final response.
        output_key="answer",
    )


# ADK Web entry point.
root_agent = build_agent()
```

