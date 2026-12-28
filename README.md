# Enterprise IT Helpdesk AI Assistant

A training project that builds an IT helpdesk assistant with [Google ADK](https://google.github.io/adk-docs/), Gemini and Streamlit, one module at a time.

Employees can ask IT questions, check their own support tickets, check VPN service status and continue earlier conversations. All employees and tickets are fictional.

## Features

| Feature | Description |
|---|---|
| Chat interface | Streamlit app with a response style (Concise or Detailed) |
| Multiple users | Separate conversations for each employee (Rohit, Maya) |
| Saved conversations | Stored in SQLite as `chat-1`, `chat-2`, ... with date and time |
| Ticket lookup | Reads tickets from the database; employees see only their own |
| VPN tools | Service status check and a troubleshooting specialist agent |
| Memory search | The agent can search earlier chats with `load_memory` |
| Visibility | Session state, tool calls and token usage shown in the sidebar |

## How it works

```text
Streamlit (ui.py)  or  command line (main.py)
        |
     Runner  ---- session service (SQLite) and memory service (in RAM)
        |
       App
        |
   it_helpdesk agent  ---- Gemini
        |
        +-- lookup       ticket details from the database
        +-- health       VPN service status
        +-- coach        VPN troubleshooting specialist
        +-- load_memory  search past conversations
```

## Requirements

- Windows with Command Prompt
- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- A Google Cloud project with access to Gemini, and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install)

## Setup

Run these commands in **Command Prompt** (`cmd.exe`).

### 1. Get the code and install the packages

```bat
git clone https://github.com/rohitxai-1306/it-helpdesk-adk.git
cd it-helpdesk-adk
uv venv --python 3.12
.venv\Scripts\activate.bat
uv pip install -r requirements.txt
```

### 2. Sign in to Google Cloud

```bat
gcloud auth application-default login
```

### 3. Create the `.env` file

Create a file named `.env` in the project root:

```ini
GOOGLE_GENAI_USE_ENTERPRISE=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=global

GEMINI_MODEL=gemini-flash-latest
TEMPERATURE=1.0
MAX_OUTPUT_TOKENS=2048

DATABASE_URL=sqlite+aiosqlite:///desk.db
```

Git ignores `.env`. Never commit it.

### 4. Load the sample tickets

```bat
python -m scripts.ticket_data
```

| Ticket | Employee | Issue | Priority | Status |
|---|---|---|---|---|
| T100 | Rohit | VPN connection issue | High | Open |
| T101 | Rohit | Outlook synchronization | Medium | In Progress |
| T102 | Rohit | Laptop performance | Low | Resolved |
| T200 | Maya | Printer offline | Medium | Open |
| T201 | Maya | Software installation | Low | Pending |

## Run

| Command | What it does |
|---|---|
| `streamlit run ui.py` | Opens the helpdesk chat in the browser |
| `python main.py` | Asks five sample follow-up questions in the terminal |
| `adk web .` | Opens the ADK developer UI |

## Try it

| Ask | Expected result |
|---|---|
| `Check ticket T100.` (as Rohit) | Ticket details with status Open |
| `Check ticket T200.` (as Rohit) | Ticket unavailable, because it belongs to Maya |
| `Is the VPN service up?` | Uses the `health` tool |
| `My VPN fails with error 809.`, then in a new chat: `What VPN error did I mention earlier?` | Searches memory |

## Project structure

```text
it-helpdesk-adk/
├── helpdesk/
│   ├── agent.py          # Builds the agent and registers its tools
│   ├── app.py            # ADK App
│   ├── conversation.py   # Sends questions and collects answers
│   ├── database.py       # Saved sessions
│   ├── events.py         # Reads answers, tool calls and token usage
│   ├── memory.py         # Memory service
│   ├── messages.py       # Turns text into ADK messages
│   ├── prompts.py        # Agent instructions
│   ├── run_config.py     # Limits for each request
│   ├── runner.py         # ADK Runner
│   ├── settings.py       # Settings from .env
│   └── tools.py          # Ticket lookup, VPN tools and specialists
├── scripts/
│   └── ticket_data.py    # Loads the sample tickets
├── docs/                 # Module guides, roadmap and build log
├── main.py               # Command line example
├── ui.py                 # Streamlit app
└── requirements.txt
```

## Current limitations

- There is no sign-in. The employee is picked from a list, so this is not ready for real data.
- Memory is kept in RAM. It is cleared when the app restarts, and an older chat becomes searchable only after a new message is sent in it.
- VPN status comes from training code, not a real monitoring service.
- In `adk web`, the user is not Rohit or Maya, so ticket lookup reports the ticket as unavailable.

## Roadmap

Modules 00 to 12 are built. Module 13 is partly built (memory). Modules 14 to 17 (compaction and caching, artifacts, plugins and approvals, streaming and testing) are planned.

## Documentation

- [Project roadmap](docs/project-roadmap.md)
- [Module guides](docs/module/)
- [Build log](docs/build-log.md)
