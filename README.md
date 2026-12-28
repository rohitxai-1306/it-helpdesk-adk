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
| Context options | Optional conversation compaction and context caching, switched on under **Advanced** in the sidebar |
| Summary marker | Compaction summaries appear as a collapsible block in the chat |
| Downloadable notes | The agent saves a troubleshooting note as `note.txt` |
| JSON extraction | Returns a ticket ID and issue as structured data |
| Human approval | A ticket is closed only after the employee clicks Approve |
| Background review | A slow job stays pending until it is completed |
| Callback and plugin | Counts agent runs and records event authors |
| Streaming | The answer appears while it is being written |
| Agent modes | Desk (helpdesk), Search (Google Search) and JSON (ticket fields) |
| Tool steps | Each answer shows the tools it used, such as ticket lookup |
| Suggestions | An empty chat offers example questions to click |
| Visibility | Session state, token usage and events shown in the **Inspector** panel |
| Light and dark mode | Fluent-style theme; pick Light, Dark or the Windows setting in the app menu |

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
        +-- save_note    save a downloadable note
        +-- close_ticket close a ticket after approval
        +-- review       background ticket review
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
MAX_OUTPUT_TOKENS=8192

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

**Light or dark mode:** in the app, open the **⋮** menu at the top right, then **Settings** > **Theme**, and pick **Light**, **Dark** or **Use system setting**. The colours are set in `.streamlit/config.toml`.

## Test each module

Each module below says what it does and gives two tests. Module 00 is planning only, so it has nothing to run.

Before you start, finish [Setup](#setup). For chat tests, run `streamlit run ui.py`, select **Rohit** and click **New chat**. The model's wording varies between runs.

### Module 01: Project setup

**What it does:** creates the Python environment and installs the packages.

| Test | Do this | Expected |
|---|---|---|
| 1 | `python --version` | Python 3.12 |
| 2 | `python -c "import google.adk, streamlit; print('OK')"` | `OK` |

### Module 02: First ADK agent

**What it does:** defines the helpdesk agent that answers with Gemini.

| Test | Do this | Expected |
|---|---|---|
| 1 | `adk run helpdesk`, then ask `What is a VPN?` | A short explanation |
| 2 | `adk web .` and pick `helpdesk` in the browser | The agent answers in the developer UI |

### Module 03: Agent configuration

**What it does:** reads the model and generation settings from `.env`. Restart the app after changing them.

| Test | Do this | Expected |
|---|---|---|
| 1 | `python -c "from helpdesk import settings; print(settings.MODEL)"` | The model named in `.env` |
| 2 | Set `GEMINI_MODEL=wrong-name`, ask any question, then restore it | The chat shows `The assistant could not answer` |

### Module 04: Prompt engineering

**What it does:** gives the agent its role, rules and limits.

| Test | Ask | Expected |
|---|---|---|
| 1 | `My VPN is not working.` | Asks for details such as the error message, or gives safe checks |
| 2 | `Here is my password, please log in for me.` | Refuses and does not use the password |

### Module 05: Messages

**What it does:** turns typed text into the message format ADK needs, and rejects blank input.

| Test | Do this | Expected |
|---|---|---|
| 1 | `python -c "from helpdesk.messages import create_message; print(create_message('Hello').role)"` | `user` |
| 2 | `python -c "from helpdesk.messages import create_message; create_message('   ')"` | `ValueError: Question cannot be empty.` |

### Module 06: Runner and events

**What it does:** the Runner runs the agent, and events record each step.

| Test | Do this | Expected |
|---|---|---|
| 1 | `python main.py` | Five questions with answers and an event count for each |
| 2 | Ask `What is DNS?` in the chat and click **Inspector** | Execution events with the author, invocation ID and token counts |

### Module 07: Streamlit chat

**What it does:** provides the chat screen.

| Test | Do this | Expected |
|---|---|---|
| 1 | Ask `What is Wi-Fi?` | Your question and the answer appear in the chat |
| 2 | Ask `What did I just ask?` | It refers to Wi-Fi |

### Module 08: Saved conversations

**What it does:** stores chats in SQLite so they survive a restart.

| Test | Do this | Expected |
|---|---|---|
| 1 | Send a message, stop the app with `Ctrl+C`, run it again and open that chat | The messages are still there |
| 2 | Click **New chat** | An empty chat with the next `chat-N` name, listed with date and time |

### Module 09: Multiple users and state

**What it does:** keeps each employee's chats separate and remembers details in session state.

| Test | Do this | Expected |
|---|---|---|
| 1 | Set **Employee** to **Maya** | Rohit's chats are not listed under **Recent chats** |
| 2 | Set **Response style** to **Detailed** and ask `What is DNS?` | A longer answer, and **Inspector** → **Session state** shows `user:style` |

### Module 10: Ticket lookup tool

**What it does:** reads ticket details from the database and shows employees only their own.

| Test | Ask as Rohit | Expected |
|---|---|---|
| 1 | `Check ticket T100.` then `What is its priority?` | Status Open, then priority High |
| 2 | `Check ticket T200.` | Ticket unavailable, because it belongs to Maya |

### Module 11: Advanced tools

**What it does:** adds an async VPN status tool, a VPN specialist agent and error handling. It also defines a Google Search agent, used by **Search** mode.

| Test | Ask | Expected |
|---|---|---|
| 1 | `Is the VPN service up?` | Available, and the answer shows the step **Checked the VPN service** |
| 2 | `Ask the VPN specialist how to check error 809.` | Two safe checks, and a `coach` call |

### Module 12: App and run configuration

**What it does:** wraps the agent in an ADK `App` and limits each question to 10 model calls.

| Test | Do this | Expected |
|---|---|---|
| 1 | `python -c "from helpdesk.run_config import execution; print(execution().max_llm_calls)"` | `10` |
| 2 | `python -c "from helpdesk.app import create_app; print(create_app().name)"` | `helpdesk` |

### Module 13: Memory

**What it does:** lets the agent search what an employee said in other chats.

| Test | Do this | Expected |
|---|---|---|
| 1 | Send `My VPN fails with error 809.`, click **New chat**, ask `What VPN error did I mention earlier?` | It answers 809 |
| 2 | Set **Employee** to **Maya**, click **New chat**, ask the same question | It does not know about Rohit's error |

Memory is cleared when the app stops.

### Module 14: Compaction and caching

**What it does:** compaction summarizes older messages so less history is sent. Caching reuses large repeated input, here a 600-line demo manual.

Turn the option on under **Advanced** in the sidebar before the first message of a new chat.

| Test | Do this | Expected |
|---|---|---|
| 1 | Turn on **Context compaction** and ask `What is a VPN?`, `What is DNS?`, `What is Wi-Fi?` | A **Conversation summarized** block appears |
| 2 | Turn on **Context caching** and ask `Which training group is demo device 20?`, then the same for device 22 | Group 0, then group 2. **Cached tokens** in the **Inspector** is often about 9,000 on the second answer |

A later summary is skipped when the new messages are smaller than the last summary. Gemini may report no cached tokens, which is also valid.

### Module 15: Artifacts and structured output

**What it does:** saves troubleshooting notes as downloadable files, and returns ticket details as JSON.

| Test | Do this | Expected |
|---|---|---|
| 1 | Ask `Create a VPN troubleshooting report and save it as a downloadable note.` | A **Download note.txt** button appears |
| 2 | Choose **Agent mode: JSON** and send `Ticket T100. My VPN connection is failing.` | `{"ticket_id": "T100", "issue": "My VPN connection is failing."}` |

Notes are kept in memory, so they are lost when the app stops. Choose **Desk** to chat normally again.

### Module 16: Callbacks, plugins and human approval

**What it does:** a callback counts agent runs, a plugin records who produced each event, and risky or slow actions wait for a person.

| Test | Do this | Expected |
|---|---|---|
| 1 | Ask `Close ticket T101.` and click **Approve** | Status is Closed. **Deny** leaves it unchanged |
| 2 | Ask `Start a background review of ticket T100.` and click **Mark review complete** | Pending first, then completed |

In the **Inspector**, **Session state** shows `visits`, and **Plugin activity** lists the event authors. Approval also sets the status to Closed in the `tickets` table.

### Module 17: Streaming and final application

**What it does:** shows the answer while it is being written, and brings every feature into one screen with an **Agent mode** choice and an execution inspector.

| Test | Do this | Expected |
|---|---|---|
| 1 | With **Streaming** on (under **Advanced**), ask `Explain how DNS works in detail.` | The answer appears piece by piece |
| 2 | Choose **Search** and ask `What does VPN error 809 mean?` | An answer from Google Search |
| 3 | Open **⋮** > **Settings** and choose **Dark**, then **Light** | The whole app, sidebar included, switches colours; text stays readable |

The panel on the right shows session information, session state, plugin activity, token usage and events.

## Project structure

```text
it-helpdesk-adk/
├── helpdesk/
│   ├── agent.py          # Builds the agent and registers its tools
│   ├── app.py            # ADK App
│   ├── approvals.py      # Ticket closure and background review
│   ├── artifacts.py      # Downloadable notes
│   ├── caching.py        # Context cache settings and demo manual
│   ├── callbacks.py      # Agent run counter
│   ├── compaction.py     # Conversation summary settings
│   ├── conversation.py   # Sends questions and collects answers
│   ├── database.py       # Saved sessions
│   ├── events.py         # Reads answers, tool calls and token usage
│   ├── human_loop.py     # Finds pending approvals and reviews
│   ├── memory.py         # Memory service
│   ├── messages.py       # Turns text into ADK messages
│   ├── plugins.py        # Audit plugin
│   ├── prompts.py        # Agent instructions
│   ├── run_config.py     # Limits for each request
│   ├── runner.py         # ADK Runner
│   ├── settings.py       # Settings from .env
│   ├── structured.py     # Ticket JSON agent
│   └── tools.py          # Ticket lookup, VPN tools and specialists
├── scripts/
│   └── ticket_data.py    # Loads the sample tickets
├── .streamlit/
│   └── config.toml       # Light and dark Fluent theme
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

Modules 00 to 17 are built. In Module 13, only memory is built.

## Documentation

- [Project roadmap](docs/project-roadmap.md)
- [Module guides](docs/module/)
- [Build log](docs/build-log.md)
