# Module 05: Messages

**Version:** 4.0 (Programmatic input)

## Business requirement

The application must accept employee questions through Python so that we can eventually connect Streamlit.

## Google ADK concept

A normal string becomes a `Content` object containing one or more `Part` objects.

## Create `helpdesk/messages.py`

```python
from google.genai import types


def create_message(question: str):

    # Reject empty application input.
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    # Create an individual text part.
    part = types.Part.from_text(
        text=question
    )

    # Create the complete user message.
    return types.Content(

        # Identifies the sender.
        role="user",

        # Supports one or more content parts.
        parts=[part],
    )
```

## Terminal practice

Start Python from Command Prompt:

```bat
python
```

```python
from helpdesk.messages import create_message

message = create_message("What is a VPN?")

print(message.model_dump_json(
    indent=4,
    exclude_none=True
))
```

Expected:

```json
{
    "role": "user",
    "parts": [
        {
            "text": "What is a VPN?"
        }
    ]
}
```

## Negative test

```python
create_message("   ")
```

Expected:

```text
ValueError: Question cannot be empty.
```

## Message capabilities

| Content type | Purpose |
|---|---|
| Text | Employee question |
| Inline data | Images and binary files |
| Function call | Requested tool operation |
| Function response | Tool execution result |

## ChatGPT comparison

Sending a message containing text and attachments.

## Learning checkpoint

We can convert application input into an ADK-compatible message.
