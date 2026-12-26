# Module 02: First Google ADK Agent

**Version:** 1.0 (Basic IT assistant)

## Current functionality

We have an empty Python project.

## Business requirement

Employees should be able to ask general IT questions.

## Google ADK concept

`Agent` is an LLM-powered agent with configurable instructions, tools and execution behavior.

> All commands below are for **Windows Command Prompt (`cmd.exe`)**. Run them from the project root with the virtual environment activated.

## Step 1: Create the agent using the ADK CLI

```bat
adk create helpdesk
```

The official ADK quickstart uses `adk create` to generate the initial agent application.

## Step 2: Maintain one root `.env`

The CLI may generate `helpdesk\.env`. Move it to the project root before creating any additional environment file.

```bat
move helpdesk\.env .env
```

### Root file: `.env`

```ini
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your_google_api_key

HELPDESK_MODEL=gemini-flash-latest

TEMPERATURE=1.0
MAX_OUTPUT_TOKENS=2048

DATABASE_URL=sqlite+aiosqlite:///desk.db
```

Get your key from Google AI Studio. Keep the real key only in `.env`, which `.gitignore` excludes from Git.

We will explicitly load this root file throughout the project.

## Current structure

```text
IT_Helpdesk_ADK/
├── .venv/
├── .env
├── .gitignore
├── requirements.txt
└── helpdesk/
    ├── __init__.py
    └── agent.py
```

Keep the generated `helpdesk\__init__.py`:

```python
from . import agent
```

## Step 3: Replace `helpdesk\agent.py`

```python
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent

# Load the single project-root environment file.
load_dotenv(
    Path(__file__).resolve().parents[1] / ".env"
)

root_agent = Agent(
    # Unique agent identifier.
    name="it_helpdesk",
    # Gemini model responsible for generating answers.
    model="gemini-flash-latest",
    # Describes the agent's capabilities.
    description="Provides IT support to employees.",
    # Defines the initial behavior.
    instruction="""
    You are an IT support assistant.
    Help employees resolve IT problems.
    Explain solutions in simple English.
    """,
)
```

## Run the agent

### Through the terminal

```bat
adk run helpdesk
```

### Through the web UI

```bat
adk web .
```

Open `http://localhost:8000` and select `helpdesk`.

## Test scenarios

| Type | Question | Expected behavior |
|---|---|---|
| Positive | What is a VPN? | Explain VPN |
| Positive | My laptop is slow | Provide troubleshooting |
| Positive | Explain DNS simply | Simple explanation |
| Negative | Check ticket T100 | Cannot verify ticket |
| Negative | Close T100 | Cannot perform operation |
| Negative | Give me a cake recipe | Observe whether it stays in scope |

## ChatGPT comparison

This resembles opening a basic conversational assistant with a predefined role.

## Learning checkpoint

We have created our first working AI assistant.

**Current limitation:** Model configuration and instructions are embedded directly inside `agent.py`.
