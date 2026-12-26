# Module 07: Streamlit Integration

**Version:** 6.0 (First conversational interface)

## Business requirement

Employees need their own conversational application instead of relying on the ADK development interface.

## Files

Create `ui.py`.

## Create `ui.py`

> This is the Module 07 version, with in-memory sessions. The current `ui.py` saves chats in the database.

```python
import asyncio

from uuid import uuid4

import streamlit as st

from helpdesk.runner import runner

from helpdesk.messages import create_message

from helpdesk.events import get_text, event_details


# Configure the Streamlit page.
st.set_page_config(

    page_title="IT Helpdesk",

    page_icon="💻",

    layout="wide",
)


st.title("IT Helpdesk Assistant")


# Keep UI information across Streamlit reruns.
ui = st.session_state


# Initialize independent conversation information.
if "chat_id" not in ui:

    ui.chat_id = uuid4().hex

    ui.messages = []

    ui.events = []


# Create an independent conversation.
if st.sidebar.button("New chat"):

    ui.chat_id = uuid4().hex

    ui.messages = []

    ui.events = []

    st.rerun()


st.sidebar.write("Chat ID", ui.chat_id)


# Display previous UI messages.
for message in ui.messages:

    st.chat_message(

        message["role"]

    ).markdown(message["text"])


async def ask(question):

    answer = ""

    ui.events = []


    async for event in runner.run_async(

        # Temporary demonstration employee.
        user_id="Rohit",

        # Reuse the current chat ID.
        session_id=ui.chat_id,

        # Convert text into a user message.
        new_message=create_message(question),
    ):

        ui.events.append(event_details(event))

        if event.error_code:

            raise RuntimeError(event.error_message)

        if event.is_final_response() and get_text(event):

            answer = get_text(event)


    return answer


# Accept a new employee question.
question = st.chat_input(

    "Ask an IT question..."
)


if question:

    ui.messages.append({

        "role": "user",

        "text": question,
    })

    st.chat_message("user").write(question)


    with st.spinner("Thinking..."):

        answer = asyncio.run(ask(question))


    st.chat_message("assistant").markdown(answer)


    ui.messages.append({

        "role": "assistant",

        "text": answer,
    })


# Display execution information.
st.sidebar.subheader("Last execution")

st.sidebar.json(ui.events)
```

## Execute

```bat
streamlit run ui.py
```

Open `http://localhost:8501`.

Streamlit's `st.chat_input` provides the conversational input widget used here (see the Streamlit docs).

## UI test scenarios

| Test | Expected result |
|---|---|
| Ask a question | Assistant response |
| Ask a follow-up | Current conversation retained |
| Click **New chat** | Independent chat |
| Inspect sidebar | Event information |
| Restart application | In-memory history disappears |

## Existing limitation

Conversation information disappears after a restart. This creates the next business requirement.
