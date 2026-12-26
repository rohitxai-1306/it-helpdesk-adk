# Module 14: Context compaction and caching

**Version:** 13.0 (Context optimization)

### Business requirement

The application must efficiently handle long conversations and repeated reference documents.

## 14.1 Context compaction

Compaction summarizes older conversation events.

### Create `helpdesk/compaction.py`

```python
from google.adk.apps.app import EventsCompactionConfig


def create_compaction():

    return EventsCompactionConfig(

        # Invocation window for summarization.
        compaction_interval=3,

        # Preserve one overlapping invocation.
        overlap_size=1,
    )
```

## 14.2 Context caching

### Create `helpdesk/caching.py`

```python
from google.adk.agents.context_cache_config import (
    ContextCacheConfig,
)


def create_cache():

    return ContextCacheConfig(

        # Use previous prompt size for eligibility.
        min_tokens=4096,

        # Cache lifetime in seconds.
        ttl_seconds=600,

        # Maximum cache reuse interval.
        cache_intervals=5,
    )


def training_manual():

    # Stable fictional reference document.
    # Used to demonstrate repeated large context.

    return "\n".join(
        f"Demo device {number} belongs to "
        f"training group {number % 5}."
        for number in range(600)
    )
```

## Update `helpdesk/agent.py`

Add:

```python
from .caching import training_manual
```

Inside `build_agent()`:

```python
# Add optional stable reference content.
manual = training_manual() if cache else ""
```

Replace:

```python
static_instruction=SYSTEM_PROMPT + TOOL_RULES,
```

With:

```python
static_instruction=(
    SYSTEM_PROMPT
    + TOOL_RULES
    + "\n"
    + manual
),
```

## Replace `helpdesk/app.py`

```python
from google.adk.apps.app import App

from .settings import APP_NAME

from .agent import build_agent

from .compaction import create_compaction

from .caching import create_cache


def create_app(
    mode="Desk",
    compact=False,
    cache=False,
    plugins=None,
):

    return App(
        name=APP_NAME,
        root_agent=build_agent(mode, cache),
        plugins=plugins or [],

        # Optional conversation summarization.
        events_compaction_config=(
            create_compaction()
            if compact else None
        ),

        # Optional model input caching.
        context_cache_config=(
            create_cache()
            if cache else None
        ),
    )
```

## Testing scenarios

| Test | Expected |
|---|---|
| Enable compaction and send five messages | Inspect summary events |
| Disable compaction | Standard history |
| Enable caching | Large reference manual included |
| Ask about device 20 | Group 0 |
| Ask about device 22 | Group 2 |
| Inspect cached tokens | Provider-dependent cache usage |

Actual cache hits depend on provider eligibility. Zero cached tokens can be valid.

**Learning checkpoint:** Compaction reduces conversation context through summarization. Caching reuses eligible repeated model input.

