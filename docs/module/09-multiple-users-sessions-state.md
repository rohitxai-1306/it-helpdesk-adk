# Module 09: Multiple users, sessions and state

> Commands are for **Windows Command Prompt (`cmd.exe`)**.

**Version:** 8.0 (Personalized conversational assistant)

### 9.1 Current application functionality

Until Module 08, we have implemented:

- Google ADK agent.
- Model configuration.
- Professional prompt engineering.
- Messages and events.
- Basic Streamlit interface.
- SQLite persistent sessions.
- Automatic session creation.

### 9.2 New business requirement

The customer says:

> Multiple employees will use this application. Each employee should have independent conversations, personalized response preferences and access to previous conversations. Employees should also be able to create new chats.

### 9.3 Existing implementation problem

- User ID is hardcoded.
- Session ID is hardcoded.
- Employees cannot select previous conversations.
- User preferences are unavailable in the UI.
- Multiple questions require repeated execution.

### 9.4 Google ADK concepts

| Concept | Purpose |
|---|---|
| `user_id` | Identify an employee |
| `session_id` | Identify a conversation |
| `create_session()` | Create a conversation |
| `get_session()` | Retrieve a conversation |
| `list_sessions()` | Retrieve employee conversations |
| `state` | Store application information |
| `state_delta` | Update state during execution |
| `user:` | Share state across one user's conversations |
| `app:` | Share application-level information |
| `temp:` | Store invocation-specific information |

## 9.5 Internal architecture

```mermaid
flowchart TD
    A["IT Helpdesk Application"]

    A --> B["Rohit"]
    A --> C["Maya"]

    B --> D["Chat 001"]
    B --> E["Chat 002"]

    C --> F["Chat 001"]
    C --> G["Chat 002"]

    D --> H["VPN conversation"]
    E --> I["Laptop conversation"]

    F --> J["Printer conversation"]
    G --> K["Software conversation"]

    H --> DB["SQLite"]
    I --> DB
    J --> DB
    K --> DB
```

## 9.6 Files to create or modify

| File | Action |
|---|---|
| `helpdesk/database.py` | Reuse Module 08 |
| `helpdesk/runner.py` | Reuse Module 08 |
| `helpdesk/conversation.py` | Create |
| `ui.py` | Replace |
| `main.py` | Update |

---

## 9.7 Create `helpdesk/conversation.py`

```python
from .messages import create_message

from .events import get_text, event_details


# =====================================================
# EXECUTE A SINGLE QUESTION
# =====================================================

async def ask(
    runner,
    user,
    chat,
    question,
    style="Concise",
):

    # Convert the user's question into ADK Content.
    message = create_message(question)

    # Store the final answer.
    answer = ""

    # Store all execution events.
    events = []


    async for event in runner.run_async(

        # Employee identifier.
        user_id=user,

        # Conversation identifier.
        session_id=chat,

        # New question.
        new_message=message,

        # Update user-specific preferences.
        state_delta={
            "user:style": style
        },
    ):

        # Store event information for debugging.
        events.append(event_details(event))


        # Handle execution errors.
        if event.error_code:

            raise RuntimeError(
                event.error_message
                or event.error_code
            )


        # Read the completed response.
        if event.is_final_response():

            text = get_text(event)

            if text:

                answer = text


    return answer, events


# =====================================================
# EXECUTE MULTIPLE QUESTIONS
# =====================================================

async def ask_many(
    runner,
    user,
    chat,
    questions,
):

    # Process questions sequentially.
    # Each question uses the updated conversation.

    for question in questions:

        answer, events = await ask(
            runner=runner,
            user=user,
            chat=chat,
            question=question,
        )

        print("User:", question)

        print("Assistant:", answer)

        print("Events:", len(events))
```

---

## 9.8 Update `main.py`

```python
import asyncio

from helpdesk.database import create_database

from helpdesk.runner import create_runner

from helpdesk.conversation import ask_many


async def main():

    # Open persistent SQLite storage.
    async with create_database() as db:

        # Create the execution engine.
        runner = create_runner(db)

        try:

            questions = [
                "My name is Rohit.",
                "My laptop has 16 GB RAM.",
                "What is my name?",
                "How much RAM does my laptop have?",
                "Suggest ways to improve its performance.",
            ]


            await ask_many(
                runner=runner,
                user="Rohit",
                chat="conversation_001",
                questions=questions,
            )

        finally:

            await runner.close()


if __name__ == "__main__":

    asyncio.run(main())
```

### Execute

```bat
python main.py
```

Observe the follow-up responses.

---

## 9.9 Replace `ui.py`

```python
import asyncio

from uuid import uuid4

import streamlit as st

from helpdesk.runner import create_runner

from helpdesk.database import (
    create_database,
    create_chat,
    get_chat,
    list_chats,
)

from helpdesk.conversation import ask

from helpdesk.events import get_text, event_details


st.set_page_config(
    page_title="IT Helpdesk",
    page_icon="💻",
    layout="wide",
)


st.title("💻 Enterprise IT Helpdesk")

ui = st.session_state


async def page(db):

    # Select a simulated employee.
    user = st.sidebar.selectbox(
        "Employee",
        ["Rohit", "Maya"],
    )


    # Select the response preference.
    style = st.sidebar.selectbox(
        "Response style",
        ["Concise", "Detailed"],
    )


    # Retrieve all conversations for this employee.
    sessions = await list_chats(db, user)

    chats = sorted(
        session.id for session in sessions
    )


    # Create the first conversation or a new chat.
    if st.sidebar.button("New chat") or not chats:

        # Generate a unique chat identifier.
        chat = uuid4().hex[:10]

        await create_chat(db, user, chat)

        chats.append(chat)

        ui[user] = chat


    # Display previous conversations.
    chat = st.sidebar.selectbox(
        "Saved conversations",
        sorted(chats),
        key=user,
    )


    # Retrieve the current conversation.
    session = await get_chat(db, user, chat)


    # Display stored state.
    st.sidebar.subheader("Session state")

    st.sidebar.json(dict(session.state))


    # Display historical messages.
    for event in session.events:

        text = get_text(event)

        if text and not event.partial:

            role = (
                "user"
                if event.author == "user"
                else "assistant"
            )

            st.chat_message(role).markdown(text)


    # Display execution information.
    with st.sidebar.expander("Execution events"):

        for event in session.events:

            st.json(event_details(event))


    # Accept a new question.
    question = st.chat_input(
        "Ask your IT assistant..."
    )


    if question:

        st.chat_message("user").write(question)

        runner = create_runner(db)

        try:

            with st.spinner("Thinking..."):

                answer, events = await ask(
                    runner=runner,
                    user=user,
                    chat=chat,
                    question=question,
                    style=style,
                )


            st.chat_message("assistant").markdown(answer)

        finally:

            await runner.close()


        # Reload updated conversation history.
        return True


    return False


async def main():

    async with create_database() as db:

        return await page(db)


if asyncio.run(main()):

    st.rerun()
```

## 9.10 Execution

```bat
streamlit run ui.py
```

## 9.11 Positive and negative testing

| Test | Action | Expected result |
|---|---|---|
| TC-01 | Select Rohit | Rohit's conversations appear |
| TC-02 | Create new chat | New session ID |
| TC-03 | Mention laptop RAM | Information in conversation |
| TC-04 | Ask how much RAM | Previous context understood |
| TC-05 | Select Maya | Separate conversations |
| TC-06 | Restart Streamlit | Saved history available |
| TC-07 | Change response style | Updated user state |
| TC-08 | Open new chat | Previous chat-specific context excluded |
| TC-09 | Switch employee | Independent user state |

### ChatGPT comparison

| ChatGPT feature | Our implementation |
|---|---|
| User account | `user_id` |
| New chat | `create_session()` |
| Conversation history | `list_sessions()` |
| Open previous chat | `get_session()` |
| Personal preferences | `user:style` |

**Learning checkpoint:** You can now implement persistent, multi-user, multi-turn conversations.

