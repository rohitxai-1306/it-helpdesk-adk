# Module 17: Streaming and final application integration

**Version:** 16.0 (Final application)

We will now connect every functionality to Streamlit.

## 17.1 Replace `helpdesk/conversation.py`

```python
from .messages import (
    create_message,
    create_tool_response,
)

from .events import get_text, event_details

from .run_config import execution


async def ask(
    runner,
    user,
    chat,
    question,
    style="Concise",
    stream=False,
    call=None,
    box=None,
):

    # Normal question or pending tool response.
    if call is None:

        message = create_message(question)

    else:

        message = create_tool_response(
            call,
            question,
        )


    answer = ""

    partial_text = ""

    events = []


    async for event in runner.run_async(

        # Current employee.
        user_id=user,

        # Current conversation.
        session_id=chat,

        # User message or approval response.
        new_message=message,

        # Update employee preference.
        state_delta={
            "user:style": style
        },

        # Configure streaming and model limits.
        run_config=execution(stream),
    ):

        # Record each execution event.
        events.append(event_details(event))


        if event.error_code:

            raise RuntimeError(
                event.error_message or event.error_code
            )


        text = get_text(event)


        # Update the UI as text arrives.
        if event.partial and text:

            partial_text += text

            if box is not None:

                box.markdown(partial_text)


        # Capture the completed answer.
        elif event.is_final_response() and text:

            answer = text

            if box is not None:

                box.markdown(answer)


    return answer or partial_text, events


async def ask_many(runner, user, chat, questions):

    for question in questions:

        answer, events = await ask(
            runner,
            user,
            chat,
            question,
        )

        print("User:", question)

        print("Assistant:", answer)
```

---

## 17.2 Replace `ui.py` — Final Streamlit application

```python
import asyncio

from uuid import uuid4

import streamlit as st

from helpdesk.settings import APP_NAME

from helpdesk.database import (
    create_database,
    create_chat,
    get_chat,
    list_chats,
)

from helpdesk.runner import create_runner

from helpdesk.conversation import ask

from helpdesk.events import get_text, event_details

from helpdesk.memory import create_memory, remember

from helpdesk.artifacts import create_files

from helpdesk.plugins import AuditPlugin

from helpdesk.human_loop import pending_request


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Enterprise IT Helpdesk",
    page_icon="💻",
    layout="wide",
)


st.title("💻 Enterprise IT Helpdesk")

st.caption("Google ADK · Gemini · Streamlit")


# =====================================================
# INITIALIZE TEMPORARY SERVICES
# =====================================================

ui = st.session_state


if "memory" not in ui:

    ui.memory = create_memory()

    ui.files = create_files()

    ui.audit = []


async def page(db):

    side = st.sidebar

    side.header("Settings")


    # =================================================
    # USER AND MODEL CONFIGURATION
    # =================================================

    user = side.selectbox(
        "User",
        ["Rohit", "Maya"],
    )


    mode = side.radio(
        "Agent mode",
        ["Desk", "Search", "JSON"],
    )


    style = side.selectbox(
        "Response style",
        ["Concise", "Detailed"],
    )


    stream = side.checkbox(
        "Streaming",
        value=True,
    )


    compact = side.checkbox(
        "Context compaction",
        disabled=mode != "Desk",
    ) and mode == "Desk"


    cache = side.checkbox(
        "Context caching",
        disabled=mode != "Desk",
    ) and mode == "Desk"


    # =================================================
    # SAVED CONVERSATIONS
    # =================================================

    sessions = await list_chats(db, user)


    chats = sorted(
        session.id
        for session in sessions
        if session.id.startswith(mode + "-")
    )


    key = user + mode


    if side.button("New chat") or not chats:

        chat = mode + "-" + uuid4().hex[:10]

        await create_chat(db, user, chat)

        chats.append(chat)

        ui[key] = chat


    chat = side.selectbox(
        "Saved conversations",
        sorted(chats),
        key=key,
    )


    session = await get_chat(db, user, chat)

    events = session.events


    # =================================================
    # MEMORY
    # =================================================

    if mode == "Desk":

        if side.button("Remember chat"):

            await remember(ui.memory, session)

            side.success("Conversation indexed.")


    # =================================================
    # ARTIFACT DOWNLOAD
    # =================================================

    note = await ui.files.load_artifact(
        app_name=APP_NAME,
        user_id=user,
        session_id=chat,
        filename="note.txt",
    )


    if note:

        side.download_button(
            label="Download note",
            data=note.inline_data.data,
            file_name="note.txt",
            mime="text/plain",
        )


    # =================================================
    # MAIN INTERFACE
    # =================================================

    left, right = st.columns([3, 2])


    # =================================================
    # EXECUTION INSPECTOR
    # =================================================

    with right:

        st.subheader("🔍 Execution inspector")


        with st.expander("Session information"):

            st.write("Application", APP_NAME)

            st.write("Employee", user)

            st.write("Session", chat)

            st.write("Mode", mode)

            st.write("Events", len(events))


        with st.expander(
            "Session state",
            expanded=True,
        ):

            st.json(dict(session.state))


        with st.expander("Plugin activity"):

            st.caption("Last execution in this browser tab")

            st.write(ui.audit)


        with st.expander("Token usage"):

            input_tokens = 0

            output_tokens = 0

            cached_tokens = 0


            for event in events:

                usage = event.usage_metadata

                if usage:

                    input_tokens += (
                        usage.prompt_token_count or 0
                    )

                    output_tokens += (
                        usage.candidates_token_count or 0
                    )

                    cached_tokens += (
                        usage.cached_content_token_count or 0
                    )


            # Observed metadata for learning purposes.
            st.metric("Input tokens", input_tokens)

            st.metric("Output tokens", output_tokens)

            st.metric("Cached tokens", cached_tokens)


        st.markdown("#### Execution events")


        for event in reversed(events):

            label = f"{event.author} · {event.id[:8]}"

            with st.expander(label):

                st.json(event_details(event))


    # =================================================
    # CONVERSATION AREA
    # =================================================

    with left:

        st.subheader("Conversation")


        for event in events:

            text = get_text(event)

            if text and not event.partial:

                role = (
                    "user"
                    if event.author == "user"
                    else "assistant"
                )

                st.chat_message(role).markdown(text)


        # Find an unresolved tool operation.
        call = pending_request(events)

        value = None


        # =================================================
        # HUMAN APPROVAL AND BACKGROUND REVIEW
        # =================================================

        if call:

            st.warning("An operation requires attention.")

            st.json(call.args)


            if call.name == "review":

                if st.button("Complete review"):

                    value = {
                        "status": "completed",
                        "finding": "VPN service is available",
                    }


            elif st.button("Approve"):

                value = {
                    "confirmed": True
                }


            elif st.button("Deny"):

                value = {
                    "confirmed": False
                }


        else:

            value = st.chat_input(
                "Ask your IT helpdesk assistant..."
            )


        # =================================================
        # EXECUTE THE AGENT
        # =================================================

        if value is not None:

            if isinstance(value, str):

                if not value.strip():

                    st.warning("Enter a question.")

                    return False

                st.chat_message("user").write(value)


            # Streaming response placeholder.
            box = st.chat_message("assistant").empty()


            # Application-wide event monitoring.
            audit = AuditPlugin()


            runner = create_runner(
                db=db,
                mode=mode,
                memory=ui.memory,
                files=ui.files,
                compact=compact,
                cache=cache,
                plugins=[audit],
            )


            try:

                with st.spinner("Processing..."):

                    answer, current_events = await ask(
                        runner=runner,
                        user=user,
                        chat=chat,
                        question=value,
                        style=style,
                        stream=stream,
                        call=call,
                        box=box,
                    )


                ui.audit = audit.authors

                return True


            except Exception as error:

                st.error(
                    f"Execution failed: {type(error).__name__}"
                )

                return False


            finally:

                await runner.close()


    return False


# =====================================================
# APPLICATION ENTRY POINT
# =====================================================

async def main():

    async with create_database() as db:

        return await page(db)


if asyncio.run(main()):

    st.rerun()
```

