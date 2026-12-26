# Module 11: Advanced tools

**Version:** 10.0 (Multiple tools and specialists)

### Business requirement

Employees should be able to:

- Check VPN availability.
- Retrieve ticket information.
- Consult specialist agents.
- Search public documentation.
- Handle external service failures.

## 11.1 Create `helpdesk/advanced_tools.py`

```python
import asyncio

from google.adk.tools import FunctionTool

from google.adk.tools.base_toolset import BaseToolset

from .tools import lookup


# =====================================================
# ASYNCHRONOUS TOOL
# =====================================================

async def health() -> dict:

    """Check simulated VPN service availability."""

    # Simulate an external service request.
    await asyncio.sleep(0.2)

    return {
        "service": "VPN",
        "status": "available",
    }


# =====================================================
# TOOLSET
# =====================================================

class DeskTools(BaseToolset):

    async def get_tools(
        self,
        readonly_context=None,
    ):

        # readonly_context can support tool filtering.

        return [

            # Normal Python function.
            FunctionTool(func=lookup),

            # Asynchronous Python function.
            FunctionTool(func=health),
        ]


# =====================================================
# TOOL ERROR HANDLING
# =====================================================

def handle_tool_error(
    tool,
    args,
    tool_context,
    error,
):

    # Handle expected external service failures.
    if isinstance(error, (TimeoutError, ConnectionError)):

        return {
            "error": "Service unavailable. Try again later."
        }

    # Preserve unexpected programming errors.
    return None
```

## 11.2 Create `helpdesk/specialists.py`

```python
from google.adk.agents import Agent

from google.adk.tools import AgentTool, google_search

from .settings import MODEL


# =====================================================
# AGENT AS A TOOL
# =====================================================

def vpn_specialist():

    coach = Agent(

        # Specialist agent identifier.
        name="coach",

        # Selected language model.
        model=MODEL,

        # Helps the parent select this specialist.
        description="VPN troubleshooting specialist.",

        # Specialist responsibilities.
        instruction="""

        Provide two safe VPN troubleshooting checks.

        Explain each check clearly.

        Never request employee credentials.

        """,
    )

    # Return the specialist as a callable tool.
    return AgentTool(agent=coach)


# =====================================================
# BUILT-IN GOOGLE SEARCH
# =====================================================

def search_agent():

    return Agent(
        name="search",
        model=MODEL,
        description="Searches public documentation.",
        instruction="""

        Search authoritative public documentation.

        Explain the answer in simple English.

        Provide source links.

        """,

        # Built-in Gemini search tool.
        tools=[google_search],
    )
```

## 11.3 Update `helpdesk/prompts.py`

Append:

```python
TOOL_RULES += """

health:
Check VPN service availability.

coach:
Consult a VPN troubleshooting specialist.

Use one tool at a time for this training project.

Explain errors without inventing successful results.

"""
```

## 11.4 Replace `helpdesk/agent.py`

```python
from google.adk.agents import Agent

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


def build_agent(mode="Desk", cache=False):

    # Independent Google Search agent.
    if mode == "Search":

        return search_agent()


    # Register related and specialist tools.
    tools = [
        DeskTools(),
        vpn_specialist(),
    ]


    return Agent(
        name="it_helpdesk",
        model=MODEL,
        description="Enterprise IT helpdesk assistant.",
        static_instruction=SYSTEM_PROMPT + TOOL_RULES,
        instruction=DYNAMIC_PROMPT,
        include_contents="default",
        generate_content_config=MODEL_CONFIG,

        # Multiple tool types.
        tools=tools,

        # Handle external tool failures.
        on_tool_error_callback=handle_tool_error,
        output_key="answer",
    )


# Main entry point for ADK Web.
root_agent = build_agent()
```

## 11.5 Architecture

```mermaid
flowchart TD

    A["Employee"] --> B["Helpdesk Agent"]

    B --> C{"Select operation"}

    C --> D["DeskTools"]

    C --> E["AgentTool"]

    C --> F["Search mode"]

    D --> G["Ticket lookup"]

    D --> H["Async VPN health"]

    E --> I["VPN specialist"]

    F --> J["Google Search"]
```

## Testing

| Question | Expected tool |
|---|---|
| Check ticket T100 | `lookup` |
| Is VPN available? | `health` |
| Check T100 and VPN availability | Multiple tools |
| Consult the VPN specialist | `coach` |
| Check T999 | Controlled error |

Search mode will be connected to the Streamlit mode selector during final integration.

**Learning checkpoint:** You understand normal functions, asynchronous functions, toolsets, built-in tools, specialist agents and tool errors.

