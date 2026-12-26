# Module 15: Artifacts and structured output

**Version:** 14.0 (Files and JSON generation)

### Business requirement

Employees want downloadable troubleshooting reports.

Other backend applications require structured ticket information.

## 15.1 Create `helpdesk/artifacts.py`

```python
from google.adk.artifacts import InMemoryArtifactService

from google.adk.tools import ToolContext

from google.genai import types


def create_files():

    # Temporary versioned artifact storage.
    return InMemoryArtifactService()


async def save_note(
    text: str,
    tool_context: ToolContext,
) -> dict:

    """Save a troubleshooting note for download."""


    # Convert generated text into file content.
    part = types.Part.from_bytes(
        data=text.encode("utf-8"),
        mime_type="text/plain",
    )


    # Save the artifact within the current session.
    version = await tool_context.save_artifact(
        filename="note.txt",
        artifact=part,
    )


    return {
        "filename": "note.txt",
        "version": version,
    }
```

## 15.2 Create `helpdesk/structured.py`

```python
from pydantic import BaseModel, Field

from google.adk.agents import Agent

from .settings import MODEL


class Ticket(BaseModel):

    # Expected ticket identifier.
    ticket_id: str = Field(
        description="Ticket identifier such as T100"
    )

    # Expected issue description.
    issue: str = Field(
        description="Employee's technical issue"
    )


def structured_agent():

    return Agent(
        name="extract",
        model=MODEL,

        # Independent classification request.
        include_contents="none",
        instruction="""

        Extract the supplied ticket ID and issue.

        Use only the supplied information.

        """,

        # Enforce a structured response.
        output_schema=Ticket,

        # Save the parsed response into state.
        output_key="record",
    )
```

## Update `helpdesk/agent.py`

Add:

```python
from .artifacts import save_note

from .structured import structured_agent
```

Inside `build_agent()`:

```python
if mode == "JSON":

    return structured_agent()
```

Add to the tools list:

```python
save_note,
```

## Update `helpdesk/prompts.py`

```python
TOOL_RULES += """

Use save_note to generate downloadable
troubleshooting notes.

Only report successful file creation
after receiving the tool result.

"""
```

## Testing

### Artifact

```text
Create a VPN troubleshooting report
and save it as a downloadable note.
```

### Structured output

```text
Ticket T100. My VPN connection is failing.
```

Expected:

```json
{
    "ticket_id": "T100",
    "issue": "My VPN connection is failing."
}
```

**Learning checkpoint:** An artifact stores generated files. A structured output provides validated application data.

