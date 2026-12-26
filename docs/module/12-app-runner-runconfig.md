# Module 12: App, Runner and RunConfig

> Commands are for **Windows Command Prompt (`cmd.exe`)**.

**Version:** 11.0 (Controlled application execution)

### Business requirement

We need centralized application configuration, model execution limits and optional services.

| Component | Responsibility |
|---|---|
| Agent | Defines assistant behavior |
| App | Defines application-wide configuration |
| Runner | Executes application |
| RunConfig | Configures individual execution |

## 12.1 Create `helpdesk/app.py`

```python
from google.adk.apps.app import App

from .settings import APP_NAME

from .agent import build_agent


def create_app(
    mode="Desk",
    compact=False,
    cache=False,
    plugins=None,
):

    return App(

        # Application namespace.
        name=APP_NAME,

        # Selected root agent.
        root_agent=build_agent(mode, cache),

        # Application-wide lifecycle extensions.
        plugins=plugins or [],
    )
```

## 12.2 Create `helpdesk/run_config.py`

```python
from google.adk.agents.run_config import (
    RunConfig,
    StreamingMode,
)


def execution(stream=False):

    return RunConfig(

        # Maximum model calls in one invocation.
        max_llm_calls=10,

        # Enable incremental or complete responses.
        streaming_mode=(
            StreamingMode.SSE
            if stream
            else StreamingMode.NONE
        ),

        # Disable automatic input-file storage.
        save_input_blobs_as_artifacts=False,
    )
```

## 12.3 Replace `helpdesk/runner.py`

```python
from google.adk.runners import Runner

from .app import create_app


def create_runner(
    db,
    mode="Desk",
    memory=None,
    files=None,
    compact=False,
    cache=False,
    plugins=None,
):

    # Create application configuration.
    app = create_app(
        mode=mode,
        compact=compact,
        cache=cache,
        plugins=plugins,
    )


    return Runner(

        # Complete ADK application.
        app=app,

        # Persistent conversation storage.
        session_service=db,

        # Optional cross-conversation memory.
        memory_service=memory,

        # Optional artifact storage.
        artifact_service=files,

        # Automatically create missing sessions.
        auto_create_session=True,
    )
```

## 12.4 Update `helpdesk/conversation.py`

Add the import:

```python
from .run_config import execution
```

Inside `runner.run_async()` add:

```python
# Configure this individual execution.
run_config=execution(stream=False),
```

## Tests

```bat
python main.py

streamlit run ui.py
```

| Test | Expected behavior |
|---|---|
| Existing questions | Continue working |
| Existing ticket functions | Continue working |
| Saved conversations | Continue working |
| Missing sessions | Automatically created |
| Excessive model calls | Limited by RunConfig |

**Learning checkpoint:** Agent intelligence, application configuration and execution configuration are now separated.

