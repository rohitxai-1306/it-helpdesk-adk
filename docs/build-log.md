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

| Step | File | Action | What changed | Why | Check |
|---|---|---|---|---|---|
| 6 | `.env` | Changed | Added comments, then grouped settings into Google Cloud, Model and Database sections | So anyone can understand what each setting controls before the agent starts. | Values unchanged |
| 7 | `helpdesk\agent.py` | Changed | Model name read from `GEMINI_MODEL` | The ADK `Agent` needs a model, and reading it from `.env` lets us switch models without editing code. | Not run |
| 8 | `helpdesk\settings.py` | Created | `APP_NAME`, `MODEL`, `DATABASE_URL`, `MODEL_CONFIG` | Keeps all model and generation settings in one place, ready before the agent is built. | Agent imports |
| 9 | `helpdesk\agent.py` | Changed | Uses `MODEL` and `MODEL_CONFIG` from settings | Passes `generate_content_config` to the agent so temperature and token limits apply to every model call. | Agent imports |
| 10 | `helpdesk\settings.py` | Changed | Put each setting on a single line | Makes the settings shorter and easier to read. | Agent imports |
| 11 | `helpdesk\prompts.py` | Created | `SYSTEM_PROMPT`, `DYNAMIC_PROMPT`, `TOOL_RULES` | Keeps the agent's instructions separate from its code, so behaviour can be changed safely. | Agent imports |
| 12 | `helpdesk\agent.py` | Changed | Uses the prompts; added `output_key="answer"` | `static_instruction` holds fixed rules, `instruction` fills in session state, and `output_key` saves the answer. | Agent imports |
| 13 | `helpdesk\messages.py` | Created | `create_message()` | ADK accepts input as `Content` with `Part` objects, so plain text must be converted first. | Valid and blank input tested |
| 14 | `helpdesk\runner.py` | Created | `Runner` with in-memory sessions | The `Runner` executes the agent and connects it to the session for each request. | Loads |
| 15 | `helpdesk\events.py` | Created | `get_text()`, `event_details()` | The runner returns `Event` objects, so we need to read the answer, tool calls and token usage from them. | Tested on a sample event |
| 16 | `main.py` | Changed | Sends one question through the runner | Proves the whole flow works from Python: message, runner, model, events. | Gemini answered, no errors |
| 17 | `helpdesk\database.py` | Created | `create_database()`, `create_chat()`, `get_chat()`, `list_chats()` using SQLite | `DatabaseSessionService` keeps conversations after a restart. | Create, read and list tested on a temporary database |
| 18 | `helpdesk\runner.py` | Changed | `create_runner(db)` replaces the in-memory runner | The runner now receives the database session service instead of temporary memory. | Used by `main.py` |
| 19 | `main.py` | Changed | Creates the database and runner, so sessions are saved | Connects the command line app to the saved sessions. | Gemini answered on a temporary database |
| 20 | `ui.py` | Created | Module 07 Streamlit app with in-memory sessions | Gives employees a chat screen instead of the ADK developer tool. | Written outside this log |
| 21 | `ui.py` | Changed | Saves chats in the database, lists saved chats, shows errors | Lets employees reopen earlier conversations and see errors clearly. | Tested with a fake model and temporary database |
| 22 | `main.py` | Changed | Creates the chat with employee details on the first run | Session state needs the employee's name and department for the agent's dynamic instruction. | Tested with a fake model, run twice |
| 23 | `ui.py` | Changed | Chats are named `chat-1`, `chat-2`, and so on | Short chat names are easier to recognise than random IDs. | Tested with a fake model |
| 24 | `main.py` | Changed | Uses `chat-1` instead of `chat_001` | Keeps the chat ID style the same as in the UI. | Tested with a fake model |
| 25 | `desk.db` | Changed | Renamed two saved chats to `chat-1` and `chat-2`, after a backup | Applies the new names to chats saved earlier. | Saved messages still load |
| 26 | `ui.py` | Changed | Saved chats show the date and time they were last used | Date and time help find the right conversation. | Labels checked on a copy of the database |
| 27 | `.gitignore` | Changed | Excludes `.env`, databases and tool caches from Git | Keeps private settings and saved chats out of GitHub. | `.env` and `desk.db` are no longer staged |
| 28 | Git | Changed | First commit on `master` | Records a safe starting version of the code. | Scanned for secrets |
| 29 | GitHub | Changed | Created the public repository `rohitxai-1306/it-helpdesk-adk` and pushed `master` | Backs up the project and makes it shareable. | `git push -u origin master` |
| 30 | `docs\module\09` to `17`, `docs\final-structure-and-testing.md` | Created | Module documents for Part 2 (code not applied to the project) | Gives a written guide for the remaining ADK modules. | Text split from the source material |
| 31 | `helpdesk\conversation.py` | Created | `ask()` and `ask_many()`, saving the response style in state | Puts the run loop in one place and uses `state_delta` to save the response style during a run. | Tested with a fake model and temporary database |
| 32 | `helpdesk\conversation.py` | Changed | Put the `ask` and `ask_many` parameters on one line | Makes the function signatures easier to read. | File imports |
| 33 | `main.py` | Changed | Asks five follow-up questions with `ask_many()` | Shows that the session remembers context across several turns. | Tested with a fake model |
| 34 | `ui.py` | Changed | Rohit and Maya, response style, saved conversations, session state and events (Module 09) | `user_id` and `session_id` keep each employee's conversations separate. | Tested with a fake model on a copy of the database |
| 35 | Git | Changed | Committed and pushed Module 09 and the Part 2 documents to `master` | Saves the Module 09 work to GitHub. | Scanned for secrets |
| 36 | `scripts\ticket_data.py` | Created | Stores the five tickets in a `tickets` table in `desk.db`: `python -m scripts.ticket_data` | Gives the future `lookup` tool real ticket data to read, so the agent does not invent it. | Run twice, five rows |
| 37 | `docs\build-log.md` | Changed | Added a reason to every change | Explains the purpose of each change for anyone learning the project. | All rows filled |
| 38 | `helpdesk\tools.py` | Created | `lookup` tool that reads tickets from the database and checks the owner | An ADK function tool lets the agent fetch real ticket details through `ToolContext` instead of guessing. | Tested with sample users; not yet added to the agent |
| 39 | `helpdesk\prompts.py` | Changed | `TOOL_RULES` now describes the `lookup` tool | Tells the agent when to call the tool and never to guess a ticket status. | Tested with real Gemini |
| 40 | `helpdesk\agent.py` | Changed | Registered `tools=[lookup]` | ADK can only call tools that are registered on the `Agent`. | Gemini called `lookup` for T100; Rohit could not see T200 |
| 41 | `helpdesk\tools.py`, `database.py`, `conversation.py`, `agent.py`, `ui.py` | Changed | Added one-line `Feature` comments | Shows learners which feature each part of the code provides. | Only comments changed |
| 42 | Git | Changed | Committed the Module 10 work to `master` (not pushed) | Saves a working version before adding advanced tools. | Scanned for secrets |
| 43 | `helpdesk\tools.py` | Changed | Added the VPN `health` tool, `DeskTools` toolset, error handler, VPN specialist and search agent, under box comments | Module 11 shows async tools, toolsets, agent-as-tool and built-in search. | Tested with Gemini |
| 44 | `helpdesk\agent.py` | Changed | `build_agent()` registers the new tools and error handler | One function can build the helpdesk agent or the search agent. | Gemini used `lookup`, `health` and `coach` |
| 45 | `helpdesk\prompts.py` | Changed | Added rules for `health` and `coach` | Tells the agent what each new tool is for. | Tested with Gemini |
| 46 | `helpdesk\agent.py` | Changed | Wrote the tool list directly in the `tools` parameter | Keeps the agent's tools where the agent is defined. | Agent loads with both tools |
| 47 | Git | Changed | Committed the Module 11 work to `master` (not pushed) | Saves a working version before changing how the app runs. | Scanned for secrets |
| 48 | `helpdesk\app.py` | Created | `create_app()` builds an ADK `App` | `App` holds application-wide settings such as the root agent and plugins. | Used by the runner |
| 49 | `helpdesk\run_config.py` | Created | `execution()` returns a `RunConfig` | `RunConfig` limits each request to 10 model calls and controls streaming. | Limit and mode checked |
| 50 | `helpdesk\runner.py` | Changed | The `Runner` now runs the `App` and accepts memory and file services | Prepares for the memory and artifact modules. | UI and `main.py` tested with a fake model |
| 51 | `helpdesk\conversation.py` | Changed | Passes `run_config=execution(stream=False)` | Applies the execution limits to every question. | Tested with a fake model |
| 52 | `helpdesk\memory.py` | Created | `create_memory()`, `remember()`, `search_memory()` | ADK's memory service lets an employee's past conversations be searched from a new chat. | Saved and searched a sample session |
| 53 | Git | Changed | Committed the Module 12 work and `memory.py` to `master` (not pushed) | Saves a working version before adding memory to the agent. | Scanned for secrets |
| 54 | `helpdesk\agent.py`, `prompts.py` | Changed | Added ADK's `load_memory` tool and its rules | Lets the agent search the employee's past chats. | Tested with a fake model |
| 55 | `ui.py`, `main.py` | Changed | Pass a memory service to the runner; the UI saves each answered chat to memory | `load_memory` fails without a memory service and finds nothing until chats are saved. | Tested with a fake model |
| 56 | `README.md` | Changed | Project overview, setup, run steps, structure and limitations | Helps a new reader set up and run the assistant. | Checked against the project files |
| 57 | Git | Changed | Committed the memory tool and README to `master` (not pushed) | Saves a working version before adding context optimization. | Changes staged and committed |
| 58 | `helpdesk\compaction.py` | Created | `create_compaction()` | ADK event compaction summarizes older turns so long chats send less history. | Two summaries after six real Gemini questions |
| 59 | `helpdesk\caching.py` | Created | `create_cache()` and `training_manual()` | ADK context caching reuses large repeated input; the manual gives it something large to cache. | Gemini reported cached tokens |
| 60 | `helpdesk\agent.py`, `app.py` | Changed | Adds the manual to `static_instruction` when caching is on; the `App` takes compaction and cache settings | Both features are configured on the ADK `App` and can be switched on or off. | Tested with real Gemini |
| 61 | `ui.py` | Changed | Added Compaction and Context caching checkboxes | Lets you compare the app with each feature on and off. | Checked that the UI loads |
| 62 | `README.md` | Changed | Added compaction and caching | Keeps the README matching the app. | Text only |
| 63 | `ui.py` | Changed | Shows each compaction summary as a collapsible block in the chat | Makes ADK event compaction visible without opening the event details. | Checked on a copy of chat-8 |
| 64 | `README.md` | Changed | Added what each module does with two tests, replacing the short Try it table | Lets a learner test and understand every feature. | Messages and run limit checked; chat tests not rerun |
| 65 | Git | Changed | Committed compaction, caching and README tests to `master` (not pushed) | Saves a working version before adding artifacts. | Changes staged and committed |
| 66 | `helpdesk\artifacts.py` | Created | `create_files()`, `save_note()`, `load_note()` | ADK artifacts store generated files with versions, so a note can be downloaded. | Real Gemini saved a note |
| 67 | `helpdesk\structured.py` | Created | `Ticket` model and `structured_agent()` | `output_schema` makes the agent reply with validated JSON. | Returned T100 and the issue |
| 68 | `helpdesk\agent.py`, `prompts.py` | Changed | Added JSON mode, the `save_note` tool and its rules | The agent needs the tool and its instructions to create files. | Tested with real Gemini |
| 69 | `ui.py`, `main.py` | Changed | Pass an artifact service; the UI has a JSON checkbox and a download button | `save_note` fails without an artifact service. | UI tested with real Gemini |
| 70 | `README.md` | Changed | Added Module 15 features and tests | Keeps the README matching the app. | Text only |
| 71 | `.env`, `helpdesk\settings.py`, `README.md` | Changed | Raised the output token limit from 2048 to 8192 | Gemini thinking tokens count towards the limit, so long reports stopped with `MAX_TOKENS`. | Saved a report three times with real Gemini |
| 72 | `helpdesk\callbacks.py` | Created | `count_visits()` | An ADK agent callback runs code before the agent starts. | `visits` went up in session state |
| 73 | `helpdesk\plugins.py` | Created | `AuditPlugin` | An ADK plugin watches events across the whole app. | UI ran without errors |
| 74 | `helpdesk\approvals.py`, `human_loop.py` | Created | `close_ticket`, `review` and `pending_request()` | Tool confirmation and long-running tools wait for a person or a job. | Approve, Deny and Complete tested with real Gemini |
| 75 | `helpdesk\messages.py`, `conversation.py` | Changed | Added the reply to a pending tool call | ADK resumes the operation from a matching `FunctionResponse`. | Tested with real Gemini |
| 76 | `helpdesk\agent.py`, `prompts.py` | Changed | Registered the callback, the two tools and their rules | The agent can only use what is registered on it. | Tested with real Gemini |
| 77 | `ui.py` | Changed | Added Approve, Deny, Complete review and Plugin activity | A person needs buttons to answer pending actions. | Tested with real Gemini |
| 78 | `README.md` | Changed | Added Module 16 features and tests | Keeps the README matching the app. | Text only |
| 79 | `helpdesk\tools.py`, `approvals.py`, `README.md` | Changed | An approved closure now updates the `tickets` table | Closing was saved only in ADK user state, so the ticket record still showed it as open. | Approve and Deny checked on a temporary database |
| 80 | Git | Changed | Committed Module 16 and pushed `master` to GitHub | Backs up the work before the final integration. | Scanned for secrets |
| 81 | `helpdesk\conversation.py` | Changed | Added streaming | ADK SSE streaming sends the answer in parts, so it can be shown as it arrives. | Tested with real Gemini |
| 82 | `ui.py` | Changed | Agent mode, streaming option, Remember chat and an execution inspector on the right | Module 17 brings every feature into one screen. | Desk, Search and JSON tested with real Gemini |
| 83 | `README.md` | Changed | Added Module 17 and updated changed labels | Keeps the README matching the app. | Text only |
| 84 | `ui.py` | Changed | New layout: welcome screen with suggestions, tool steps under each answer, approval cards, recent chats list, settings in the sidebar and an **Inspector** side panel | Makes the app easier to use while keeping every feature. | Suggestions, approval, inspector, new chat, JSON and user switch checked in a running app |
| 85 | `helpdesk\conversation.py` | Changed | Added `on_event` to report each event | Lets the UI show tool steps while the agent works. | Checked in a running app |
| 86 | `.streamlit\config.toml` | Created | Fluent theme: blue accent, Segoe UI font | Gives the app a clean Windows look without custom CSS. | Theme loads |
| 87 | `README.md` | Changed | Updated control names in the tests | Keeps the README matching the new screen. | Text only |
| 88 | `.streamlit\config.toml` | Changed | Split the theme into light and dark modes; fonts stay shared | Lets each person pick light, dark or the Windows setting. | Config parses with both modes |
| 89 | `README.md` | Changed | Added light and dark mode to features, run steps, Module 17 test 3 and project structure | Tells users how to switch the theme. | Text only |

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
