# Module 10: Function tools and ToolContext

> Commands are for **Windows Command Prompt (`cmd.exe`)**.

**Version:** 9.0 (Enterprise ticket integration)

### 10.1 Current application functionality

Our agent understands employee questions and maintains conversations.

However, ask:

```text
What is the current status of ticket T100?
```

The agent cannot verify it.

### 10.2 Business requirement

> Connect the assistant to the IT ticketing system so employees can retrieve their ticket information.

### 10.3 Google ADK concept

We will introduce:

- Function calling.
- FunctionTool.
- ToolContext.
- Tool arguments.
- Tool responses.
- State updates.
- Business error handling.
- Employee ownership validation.

## 10.4 Internal architecture

```mermaid
sequenceDiagram

    participant U as Employee
    participant A as Agent
    participant G as Gemini
    participant T as Python Tool
    participant D as Ticket Data

    U->>A: Check T100

    A->>G: Question and tool definitions

    G-->>A: Select lookup

    A->>T: Execute lookup

    T->>D: Retrieve ticket

    D-->>T: Ticket information

    T-->>A: Verified result

    A->>G: Tool response

    G-->>U: Formatted answer
```

## 10.5 Files to modify

| File | Action |
|---|---|
| `helpdesk/data.py` | Create |
| `helpdesk/tools.py` | Create |
| `helpdesk/prompts.py` | Update |
| `helpdesk/agent.py` | Update |
| `ui.py` | Unchanged |

---

## 10.6 Create `helpdesk/data.py`

```python
# Simulated enterprise ticket database.
#
# Each ticket contains:
# Employee, Issue, Priority, Status.

TICKETS = {
    "T100": (
        "Rohit",
        "VPN connection issue",
        "High",
        "Open",
    ),
    "T101": (
        "Rohit",
        "Outlook synchronization",
        "Medium",
        "In Progress",
    ),
    "T102": (
        "Rohit",
        "Laptop performance",
        "Low",
        "Resolved",
    ),
    "T200": (
        "Maya",
        "Printer offline",
        "Medium",
        "Open",
    ),
    "T201": (
        "Maya",
        "Software installation",
        "Low",
        "Pending",
    ),
}
```

## 10.7 Create `helpdesk/tools.py`

```python
from google.adk.tools import ToolContext

from .data import TICKETS


def lookup(
    ticket_id: str,
    tool_context: ToolContext,
) -> dict:

    """
    Retrieve an employee-owned IT support ticket
    using its ticket ID.
    """


    # Normalize user input.
    # t100 becomes T100.

    key = ticket_id.strip().upper()


    # Retrieve the ticket.
    row = TICKETS.get(key)


    # Validate existence and employee ownership.
    # Runtime identity comes from ADK.

    if not row or row[0] != tool_context.user_id:

        return {
            "error": "Ticket unavailable."
        }


    # Access current ADK session state.
    state = tool_context.state


    # Remember the latest valid ticket ID.
    state["ticket"] = key


    # Retrieve the current ticket status.
    # An approved status change can override
    # the original demonstration value.

    status = state.get(
        "user:" + key,
        row[3],
    )


    # Return verified information.
    return {
        "id": key,
        "issue": row[1],
        "priority": row[2],
        "status": status,
    }
```

### Important ToolContext functionality

| Functionality | Application |
|---|---|
| `tool_context.user_id` | Identify employee |
| `tool_context.state` | Read and update state |
| `tool_context.save_artifact()` | Save generated files |
| `tool_context.load_artifact()` | Retrieve files |
| `tool_context.search_memory()` | Search memory |
| `tool_context.request_confirmation()` | Request human approval |
| `tool_context.actions` | Access execution actions |

---

## 10.8 Update `helpdesk/prompts.py`

Replace the existing `TOOL_RULES`.

```python
TOOL_RULES = """

# AVAILABLE TOOLS

lookup:
Retrieve ticket details using a ticket ID.


# TOOL INSTRUCTIONS

Always use lookup when the employee
requests ticket information.

Never guess the ticket status.

When the employee refers to the previous ticket,
use the current ticket stored in session state.

If no ticket ID is available,
ask the employee to provide it.

If a ticket is unavailable,
explain that its details cannot be retrieved.

"""
```

## 10.9 Update `helpdesk/agent.py`

Add:

```python
from .tools import lookup
```

Inside `Agent()` add:

```python
# Register the ticket retrieval function.
tools=[lookup],
```

### Updated agent

```python
from google.adk.agents import Agent

from .settings import MODEL, MODEL_CONFIG

from .prompts import (
    SYSTEM_PROMPT,
    DYNAMIC_PROMPT,
    TOOL_RULES,
)

from .tools import lookup


root_agent = Agent(

    # Agent identity.
    name="it_helpdesk",

    # Configured Gemini model.
    model=MODEL,

    # Business capability.
    description="Enterprise IT support assistant.",

    # Stable prompt and tool instructions.
    static_instruction=SYSTEM_PROMPT + TOOL_RULES,

    # Session-specific instructions.
    instruction=DYNAMIC_PROMPT,

    # Conversation history.
    include_contents="default",

    # Generation settings.
    generate_content_config=MODEL_CONFIG,

    # Available Python functions.
    tools=[lookup],

    # Persist the final response.
    output_key="answer",
)
```

## 10.10 Testing

```bat
streamlit run ui.py
```

Ask:

```text
Check ticket T100.
```

Inspect the execution events.

### Expected function call

```json
{
    "name": "lookup",
    "args": {
        "ticket_id": "T100"
    }
}
```

### Expected function response

```json
{
    "id": "T100",
    "issue": "VPN connection issue",
    "priority": "High",
    "status": "Open"
}
```

### Expected session state

```json
{
    "employee_name": "Rohit",
    "department": "IT",
    "ticket": "T100",
    "user:style": "Concise"
}
```

## Test scenarios

| User | Question | Expected |
|---|---|---|
| Rohit | Check T100 | Open |
| Rohit | Check T101 | In Progress |
| Rohit | Check T102 | Resolved |
| Rohit | Check T200 | Unavailable |
| Maya | Check T200 | Open |
| Maya | Check T100 | Unavailable |
| Rohit | Check T999 | Unavailable |
| Rohit | Check t100 | Normalized successfully |

**Learning checkpoint:** The agent can now retrieve verified information using Python functions.

