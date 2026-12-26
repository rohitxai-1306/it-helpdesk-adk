# Build Log: IT Helpdesk ADK

A step-by-step record of how this project was built. Add an entry for every file created or changed.

Commands are for **Windows Command Prompt (`cmd.exe`)**, run from the project root.

> Steps 1 to 5 were run outside this log. Their commands are reconstructed from the module documents and the files in the project, so they may differ from what was typed. Entries have no dates because none were recorded before this log started.

## Project setup

### Step 1: Initialise the project

```bat
uv init
uv venv --python 3.12
.venv\Scripts\activate.bat
```

Files: `pyproject.toml`, `.python-version`, `README.md`, `main.py`, `.gitignore`, `.venv\`

### Step 2: Add and install dependencies

Created `requirements.txt` (`google-adk[db]==2.17.1`, `streamlit==1.69.0`, `python-dotenv`, `pydantic`, `aiosqlite`).

```bat
uv pip install -r requirements.txt
```

### Step 3: Create the agent

```bat
adk create helpdesk
```

Files: `helpdesk\__init__.py`, `helpdesk\agent.py`

### Step 4: Keep one `.env` in the project root

```bat
move helpdesk\.env .env
```

### Step 5: Run the first agent

```bat
adk run helpdesk
adk web .
```

## Changes

| Step | File | Action | What changed | Check |
|---|---|---|---|---|
| 6 | `.env` | Changed | Added comments, then grouped settings into Google Cloud, Model and Database sections | Values unchanged |
| 7 | `helpdesk\agent.py` | Changed | Model name read from `GEMINI_MODEL` | Not run |
| 8 | `helpdesk\settings.py` | Created | `APP_NAME`, `MODEL`, `DATABASE_URL`, `MODEL_CONFIG` | Agent imports |
| 9 | `helpdesk\agent.py` | Changed | Uses `MODEL` and `MODEL_CONFIG` from settings | Agent imports |
| 10 | `helpdesk\settings.py` | Changed | Put each setting on a single line | Agent imports |
| 11 | `helpdesk\prompts.py` | Created | `SYSTEM_PROMPT`, `DYNAMIC_PROMPT`, `TOOL_RULES` | Agent imports |
| 12 | `helpdesk\agent.py` | Changed | Uses the prompts; added `output_key="answer"` | Agent imports |
| 13 | `helpdesk\messages.py` | Created | `create_message()` | Valid and blank input tested |
| 14 | `helpdesk\runner.py` | Created | `Runner` with in-memory sessions | Loads |
| 15 | `helpdesk\events.py` | Created | `get_text()`, `event_details()` | Tested on a sample event |
| 16 | `main.py` | Changed | Sends one question through the runner | Gemini answered, no errors |
| 17 | `helpdesk\database.py` | Created | `create_database()`, `create_chat()`, `get_chat()`, `list_chats()` using SQLite | Create, read and list tested on a temporary database |
| 18 | `helpdesk\runner.py` | Changed | `create_runner(db)` replaces the in-memory runner | Used by `main.py` |
| 19 | `main.py` | Changed | Creates the database and runner, so sessions are saved | Gemini answered on a temporary database |
| 20 | `ui.py` | Created | Module 07 Streamlit app with in-memory sessions | Written outside this log |
| 21 | `ui.py` | Changed | Saves chats in the database, lists saved chats, shows errors | Tested with a fake model and temporary database |
| 22 | `main.py` | Changed | Creates the chat with employee details on the first run | Tested with a fake model, run twice |
| 23 | `ui.py` | Changed | Chats are named `chat-1`, `chat-2`, and so on | Tested with a fake model |
| 24 | `main.py` | Changed | Uses `chat-1` instead of `chat_001` | Tested with a fake model |
| 25 | `desk.db` | Changed | Renamed two saved chats to `chat-1` and `chat-2`, after a backup | Saved messages still load |
| 26 | `ui.py` | Changed | Saved chats show the date and time they were last used | Labels checked on a copy of the database |
| 27 | `.gitignore` | Changed | Excludes `.env`, databases and tool caches from Git | `.env` and `desk.db` are no longer staged |
| 28 | Git | Changed | First commit on `master` | Scanned for secrets |
| 29 | GitHub | Changed | Created the public repository `rohitxai-1306/it-helpdesk-adk` and pushed `master` | `git push -u origin master` |
| 30 | `docs\module\09` to `17`, `docs\final-structure-and-testing.md` | Created | Module documents for Part 2 (code not applied to the project) | Text split from the source material |
| 31 | `helpdesk\conversation.py` | Created | `ask()` and `ask_many()`, saving the response style in state | Tested with a fake model and temporary database |
| 32 | `helpdesk\conversation.py` | Changed | Put the `ask` and `ask_many` parameters on one line | File imports |
| 33 | `main.py` | Changed | Asks five follow-up questions with `ask_many()` | Tested with a fake model |
| 34 | `ui.py` | Changed | Rohit and Maya, response style, saved conversations, session state and events (Module 09) | Tested with a fake model on a copy of the database |
| 35 | Git | Changed | Committed and pushed Module 09 and the Part 2 documents to `master` | Scanned for secrets |

Run the current application:

```bat
python main.py
streamlit run ui.py
```

## Documents

| File | Content |
|---|---|
| `docs\project-roadmap.md` | Module roadmap, 00 to 17 |
| `docs\module\00-project-requirement-gathering.md` | Requirements, processes, architecture |
| `docs\module\01-project-setup-and-skeleton.md` | Environment setup |
| `docs\module\02-first-adk-agent.md` | First agent |
| `docs\module\03-agent-configuration.md` | Settings and configuration |
| `docs\module\04-prompt-engineering.md` | Prompts |
| `docs\module\05-messages.md` | Messages |
| `docs\module\06-runner-and-events.md` | Runner and events |
| `docs\module\07-streamlit-integration.md` | Streamlit UI |
| `docs\build-log.md` | This log |
