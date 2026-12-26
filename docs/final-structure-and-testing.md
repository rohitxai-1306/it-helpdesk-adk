# Final project structure, execution and testing

## Final project structure

After completing Modules 00–17, your project should contain:

```text
IT_Helpdesk_ADK/
│
├── .venv/
├── .env
├── .gitignore
├── requirements.txt
├── main.py
├── ui.py
├── desk.db
│
└── helpdesk/
    ├── __init__.py
    ├── settings.py
    ├── prompts.py
    ├── agent.py
    ├── messages.py
    ├── events.py
    ├── database.py
    ├── conversation.py
    ├── data.py
    ├── tools.py
    ├── advanced_tools.py
    ├── specialists.py
    ├── app.py
    ├── runner.py
    ├── run_config.py
    ├── memory.py
    ├── compaction.py
    ├── caching.py
    ├── artifacts.py
    ├── structured.py
    ├── callbacks.py
    ├── plugins.py
    ├── approvals.py
    └── human_loop.py
```

## Final application execution

From your project root:

```bat
.venv\Scripts\activate.bat
```

Install dependencies if needed:

```bat
uv pip install -r requirements.txt
```

### Native Google ADK interface

```bat
adk web .
```

### Custom Streamlit interface

```bat
streamlit run ui.py
```

## Complete practical testing journey

Perform the following exercises in order.

| No. | Action | Google ADK functionality |
|---|---|---|
| 01 | Select Rohit | User identity |
| 02 | Click New chat | Session creation |
| 03 | Ask what VPN is | Basic agent |
| 04 | Change response style | Dynamic instructions |
| 05 | Check T100 | Function tool |
| 06 | Inspect the event | Function arguments |
| 07 | Inspect returned data | Function response |
| 08 | Inspect session state | ToolContext |
| 09 | Ask its priority | Multi-turn conversation |
| 10 | Check VPN availability | Async tool |
| 11 | Consult VPN specialist | AgentTool |
| 12 | Check T999 | Error handling |
| 13 | Check T200 as Rohit | Ownership validation |
| 14 | Remember chat | Memory indexing |
| 15 | Create new chat | Independent conversation |
| 16 | Retrieve previous VPN ticket | Memory retrieval |
| 17 | Close T100 | Tool confirmation |
| 18 | Deny closure | Human rejection |
| 19 | Request closure again | Confirmation |
| 20 | Approve closure | Authorized execution |
| 21 | Check T100 | Updated state |
| 22 | Start review for T100 | Long-running tool |
| 23 | Complete review | Deferred response |
| 24 | Save troubleshooting note | Artifact generation |
| 25 | Download note | Artifact retrieval |
| 26 | Select JSON mode | Structured output |
| 27 | Select Search mode | Built-in tool |
| 28 | Enable streaming | Partial responses |
| 29 | Enable compaction | History summarization |
| 30 | Enable caching | Context optimization |
| 31 | Inspect plugin activity | Application monitoring |
| 32 | Inspect visits | Agent callback |
| 33 | Switch to Maya | User isolation |
| 34 | Restart application | Persistent sessions |

## Status of this code

The source material says the teaching code in Modules 09 to 17 still needs integrated testing with a Gemini API key. It has not been run in this project.

The project uses fictional ticket records, simulated background processing and temporary memory and artifact services. These can later be replaced with ServiceNow, Azure Service Bus, Azure Blob Storage and persistent enterprise memory services.
