# Module 00: Project Requirement Gathering

## 0.1 Business requirement

### Project name

**Enterprise IT Helpdesk AI Assistant**

### Customer requirement

An organization has thousands of employees working across multiple departments. Employees frequently contact the IT support team about:

- VPN connectivity
- Laptop performance
- Outlook synchronization
- Password reset procedures
- Software installation
- Internet connectivity
- Ticket status
- Hardware issues
- Access requests

The organization wants an AI-powered conversational assistant that can answer employee questions, retrieve ticket information, provide troubleshooting guidance and perform authorized support operations.

The assistant should maintain conversation history and provide a familiar conversational experience.

## 0.2 Existing business process (AS-IS)

```mermaid
flowchart TD
    A["Employee encounters IT issue"]
    A --> B["Email or contact helpdesk"]
    B --> C["Support engineer receives request"]
    C --> D["Understand employee problem"]
    D --> E["Check ticketing application"]
    E --> F["Search troubleshooting documentation"]
    F --> G{"Solution available?"}
    G -->|Yes| H["Provide solution"]
    G -->|No| I["Escalate to specialist"]
    I --> H
    H --> J["Update ticket"]
    J --> K["Notify employee"]
```

## 0.3 Existing problems

| Problem | Business impact |
|---|---|
| Repeated employee questions | Increased support workload |
| Manual ticket checking | Delayed responses |
| Repeated troubleshooting | Reduced productivity |
| Different answers from engineers | Inconsistent support |
| Limited working hours | Delayed assistance |
| Manual report generation | Additional effort |
| Multiple disconnected systems | Longer resolution time |
| Missing conversation context | Repeated explanations |
| Uncontrolled automation | Operational risk |

## 0.4 Proposed business process (TO-BE)

```mermaid
flowchart TD
    U["Employee"] --> UI["AI Helpdesk Interface"]
    UI --> A["IT Helpdesk Agent"]
    A --> C{"Understand request"}
    C --> Q["General IT question"]
    C --> T["Ticket operation"]
    C --> N["Network issue"]
    C --> R["Report request"]
    Q --> L["Generate guidance"]
    T --> API["Ticket tools"]
    N --> S["VPN specialist"]
    R --> F["Artifact generation"]
    API --> H{"Approval required?"}
    H -->|Yes| P["Human confirmation"]
    H -->|No| E["Execute operation"]
    P -->|Approved| E
    P -->|Denied| X["Cancel operation"]
    L --> O["Final response"]
    E --> O
    X --> O
    S --> O
    F --> O
    O --> UI
```

## 0.5 Functional requirements

| ID | Requirement | Example |
|---|---|---|
| FR-01 | Answer general IT questions | What is VPN? |
| FR-02 | Troubleshoot technical issues | My laptop is slow |
| FR-03 | Maintain conversations | Explain my previous issue |
| FR-04 | Support multiple users | Rohit and Maya |
| FR-05 | Create new conversations | New Chat |
| FR-06 | Retrieve previous chats | Open saved conversation |
| FR-07 | Check ticket status | Check T100 |
| FR-08 | Retrieve ticket priority | What is its priority? |
| FR-09 | Remember preferences | Explain in simple English |
| FR-10 | Perform multiple tool operations | Check ticket and VPN |
| FR-11 | Consult specialists | Ask network specialist |
| FR-12 | Search public documentation | Search Google |
| FR-13 | Request approval | Close T100 |
| FR-14 | Perform background operations | Investigate T100 |
| FR-15 | Generate downloadable files | Save troubleshooting note |
| FR-16 | Generate structured output | Extract ticket JSON |
| FR-17 | Stream responses | Display text gradually |
| FR-18 | Display execution details | Inspect events and state |
| FR-19 | Retrieve earlier knowledge | Remember previous issue |
| FR-20 | Restrict ticket access | Employee-owned tickets only |

## 0.6 Non-functional requirements

| Requirement | Implementation approach |
|---|---|
| Security | Authenticated identity and authorization in production |
| Reliability | Validation and error handling |
| Maintainability | Separate Python modules |
| Performance | Async operations and context optimization |
| Observability | Callbacks, events and plugins |
| Persistence | SQLite during development |
| Testability | Deterministic offline tests |
| Configurability | Root-level `.env` |
| Scalability | Replace local services with managed services later |
| Usability | Streamlit conversational interface |
| Cost management | Token monitoring and execution limits |

## 0.7 Sample ticket data

We will use fictional employee records throughout the project.

| Ticket | Employee | Issue | Priority | Status |
|---|---|---|---|---|
| T100 | Rohit | VPN connection issue | High | Open |
| T101 | Rohit | Outlook synchronization | Medium | In Progress |
| T102 | Rohit | Laptop performance | Low | Resolved |
| T200 | Maya | Printer offline | Medium | Open |
| T201 | Maya | Software installation | Low | Pending |

Initially, the agent cannot access this information. We will connect these records during Module 10.

## 0.8 Technology stack

| Layer | Technology |
|---|---|
| Programming | Python 3.12 |
| Package management | UV |
| Agent framework | Google ADK |
| LLM | Gemini |
| Development UI | ADK Web |
| Application UI | Streamlit |
| Session database | SQLite |
| Memory | ADK `InMemoryMemoryService` |
| Artifact storage | ADK `InMemoryArtifactService` |
| Data validation | Pydantic |
| Async execution | Asyncio |
| Configuration | Python dotenv |
| Testing | Unittest and Streamlit AppTest |

## 0.9 Solution architecture

```mermaid
flowchart TD
    U["Employee"] --> UI["Streamlit"]
    UI --> M["Message"]
    M --> R["ADK Runner"]
    RC["RunConfig"] --> R
    R --> APP["ADK App"]
    APP --> PL["Plugins"]
    APP --> AG["Root Agent"]
    AG --> PR["Prompts"]
    AG --> CB["Callbacks"]
    AG --> GM["Gemini"]
    GM --> D{"Tool required?"}
    D -->|Yes| TS["Toolset"]
    TS --> TT["Ticket tools"]
    TS --> VT["VPN tools"]
    TS --> AT["Agent as tool"]
    TS --> HT["Human approval"]
    TS --> FT["File tools"]
    TT --> TR["Tool results"]
    VT --> TR
    AT --> TR
    HT --> TR
    FT --> TR
    TR --> GM
    D -->|No| EV["Response events"]
    EV --> UI
    R --> SS["Session service"]
    SS --> DB["SQLite"]
    R --> MEM["Memory service"]
    R --> ART["Artifact service"]
    APP --> CC["Context caching"]
    APP --> CP["Context compaction"]
```
