# Module 13: Memory and context

**Version:** 12.0 (Cross-conversation knowledge)

### Business requirement

An employee wants to ask:

> What VPN issue did I discuss in my previous conversation?

A new session does not automatically retrieve all earlier conversations.

We introduce a memory service.

## Architecture

```mermaid
flowchart TD

    A["Conversation 1"]

    A --> B["Discuss VPN ticket"]

    B --> C["Remember chat"]

    C --> D["Memory service"]

    E["Conversation 2"]

    E --> F["Ask about earlier issue"]

    F --> G["load_memory tool"]

    G --> D

    D --> H["Relevant information"]

    H --> I["Personalized response"]
```

## Create `helpdesk/memory.py`

```python
from google.adk.memory import InMemoryMemoryService

from .settings import APP_NAME


def create_memory():

    # Create a temporary memory service.
    return InMemoryMemoryService()


async def remember(memory, session):

    # Index the selected conversation.
    await memory.add_session_to_memory(session)


async def search_memory(memory, user, question):

    result = await memory.search_memory(

        # Current application namespace.
        app_name=APP_NAME,

        # Retrieve this employee's information only.
        user_id=user,

        # Memory search query.
        query=question,
    )

    return result.memories
```

## Update `helpdesk/agent.py`

Add:

```python
from google.adk.tools import load_memory
```

Update the tools list.

```python
tools = [
    DeskTools(),
    vpn_specialist(),

    # Retrieve previously indexed conversations.
    load_memory,
]
```

## Update `helpdesk/prompts.py`

Append:

```python
TOOL_RULES += """

When employees ask about previous conversations,
use load_memory.

If relevant information is unavailable,
explain that you cannot retrieve it.

Never invent remembered information.

"""
```

## Memory comparison

| Feature | Purpose |
|---|---|
| Session | Current conversation |
| State | Specific stored values |
| Memory | Retrieve information across conversations |
| Context | Information available during model execution |
| Artifact | Generated or uploaded file |

The final UI will provide a **Remember chat** button.

### Test scenarios

| Scenario | Expected |
|---|---|
| Index VPN conversation | Memory saved |
| Ask in new chat | Earlier information retrieved |
| Switch employee | Separate memory |
| Ask about unknown information | No invented memory |
| End browser session | Temporary memory may reset |

**Learning checkpoint:** Persistent sessions and long-term knowledge retrieval are different capabilities.

