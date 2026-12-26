# Module 03: Agent Configuration

**Version:** 2.0 (Configurable assistant)

## Business requirement

The customer wants to control response length, model selection, conversation history and response behavior.

## Internal architecture

```mermaid
flowchart TD
    E["Root .env"] --> S["settings.py"]
    S --> A["agent.py"]
    A --> G["Gemini"]
    G --> R["Response"]
    R --> ST["Session state"]
```

## Files

| File | Action |
|---|---|
| `helpdesk/settings.py` | Create |
| `helpdesk/agent.py` | Replace |
| `.env` | Keep existing |

## Create `helpdesk/settings.py`

```python
import os

from dotenv import load_dotenv

from google.genai import types


# Load the environment variables from the .env file.
load_dotenv()


# Application namespace for ADK sessions.
APP_NAME = "helpdesk"


# Read Gemini model from environment.
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")


# SQLite connection URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///desk.db")


# Configure Gemini generation behavior.
MODEL_CONFIG = types.GenerateContentConfig(

    # Controls sampling randomness.
    temperature=float(os.getenv("TEMPERATURE", "1.0")),

    # Limits generation token usage.
    max_output_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "2048")),

    # Request one generated candidate.
    candidate_count=1,
)
```

## Replace `helpdesk/agent.py`

```python
from google.adk.agents import Agent

from .settings import MODEL, MODEL_CONFIG


root_agent = Agent(

    # Unique agent identifier.
    name="it_helpdesk",

    # Read model selection from settings.py.
    model=MODEL,

    # Useful for identifying this agent's capabilities.
    description="Enterprise IT support assistant.",

    # Stable rules sent literally to the model.
    static_instruction="""
    You are a professional IT support engineer.

    Never request passwords.

    Never invent ticket information.
    """,

    # Dynamic instructions populated using state.
    # The ? allows optional missing state values.
    instruction="""
    Employee name: {employee_name?}

    Preferred style: {user:style?}

    Explain the solution clearly.
    """,

    # Include relevant conversation history.
    # Use "none" for independent requests.
    include_contents="default",

    # Apply Gemini generation settings.
    generate_content_config=MODEL_CONFIG,

    # Save the final answer in session state.
    output_key="answer",
)
```

## Additional model parameters to explore

Introduce these individually inside `GenerateContentConfig` when supported by the selected model.

```python
# Optional configuration examples.

# top_p=0.95,
# Probability-based token sampling.

# top_k=40,
# Limit the number of candidate tokens.

# stop_sequences=["END"],
# Stop generation at a specified sequence.

# seed=42,
# Request more repeatable sampling where supported.

# response_mime_type="application/json",
# Request JSON-formatted output.
```

We will configure streaming through `RunConfig` in Module 17.

## Testing

Restart the web UI (Command Prompt):

```bat
adk web .
```

| Test | Action | Expected result |
|---|---|---|
| Model configuration | Ask a normal question | Successful response |
| Output key | Inspect state | `answer` appears |
| History enabled | Mention 16 GB RAM and ask again | Remembers context |
| History disabled | Temporarily use `"none"` | Previous message excluded |
| Optional state | Leave employee name empty | Runs successfully |
| Required state | Temporarily remove `?` | Missing-state behavior |
| Output limit | Change tokens to 256 | Shorter or truncated generation |
| Invalid model | Temporarily use invalid name | Model execution error |

Restore the original working settings after testing.

## ChatGPT comparison

Model selection, custom instructions and conversation context.

## Learning checkpoint

The agent's behavior is configurable independently of its main implementation.
