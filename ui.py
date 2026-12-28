import asyncio

import re

from datetime import datetime

import streamlit as st

from helpdesk.runner import create_runner

from helpdesk.database import create_database, create_chat, get_chat, list_chats

from helpdesk.conversation import ask

from helpdesk.events import get_text, event_details

from helpdesk.memory import create_memory, remember

from helpdesk.artifacts import create_files, load_note

from helpdesk.plugins import AuditPlugin

from helpdesk.human_loop import pending_request


st.set_page_config(
    page_title="IT Helpdesk",
    page_icon="💻",
    layout="wide",
)


st.title("💻 Enterprise IT Helpdesk")

ui = st.session_state


def chat_number(chat_id):

    # The N in chat-N, or 0 for any other ID.
    match = re.fullmatch(r"chat-(\d+)", chat_id)
    return int(match.group(1)) if match else 0


# Feature - Shared memory: one memory service is kept while the app is running.
@st.cache_resource
def get_memory():
    return create_memory()


# Feature - Shared files: one artifact service is kept while the app is running.
@st.cache_resource
def get_files():
    return create_files()


async def page(db):

    # Feature - Multiple users: pick which employee is using the app.
    user = st.sidebar.selectbox("Employee", ["Rohit", "Maya"])

    # Feature - Response style: choose short or detailed answers.
    style = st.sidebar.selectbox("Response style", ["Concise", "Detailed"])

    # Feature - Context options: switch compaction and caching on to compare them.
    compact = st.sidebar.checkbox("Compaction")

    cache = st.sidebar.checkbox("Context caching")

    # Feature - JSON mode: returns the ticket ID and issue as structured data.
    mode = "JSON" if st.sidebar.checkbox("Extract ticket as JSON") else "Desk"

    # Retrieve all conversations for this employee.
    sessions = await list_chats(db, user)

    # Show each chat with the date and time it was last used.
    labels = {
        session.id: f"{session.id} · "
        f"{datetime.fromtimestamp(session.last_update_time):%d %b %Y, %H:%M}"
        for session in sessions
    }

    # Feature - New chat: starts a separate conversation named chat-1, chat-2, and so on.
    if st.sidebar.button("New chat") or not labels:

        # The next number after the largest chat-N.
        chat = f"chat-{max(map(chat_number, labels), default=0) + 1}"

        await create_chat(db, user, chat)

        labels[chat] = f"{chat} · {datetime.now():%d %b %Y, %H:%M}"

        ui[user] = chat

    # Feature - Saved conversations: reopen an earlier chat by number, date and time.
    chat = st.sidebar.selectbox(
        "Saved conversations",
        sorted(labels, key=chat_number, reverse=True),
        format_func=labels.get,
        key=user,
    )

    # Retrieve the current conversation.
    session = await get_chat(db, user, chat)

    # Feature - Transparency: shows what the agent has stored for this chat.
    st.sidebar.subheader("Session state")

    st.sidebar.json(dict(session.state))

    # Feature - Plugin activity: authors of the events in the last answer.
    with st.sidebar.expander("Plugin activity"):
        st.write(ui.get("audit", []))

    # Display historical messages.
    for event in session.events:

        # Feature - Summary marker: shows where older messages were summarized.
        compaction = event.actions.compaction

        if compaction:
            with st.expander("Conversation summarized", icon=":material/compress:"):
                st.markdown("".join(part.text or "" for part in compaction.compacted_content.parts))

        text = get_text(event)

        if text and not event.partial:
            role = "user" if event.author == "user" else "assistant"
            st.chat_message(role).markdown(text)

    # Feature - Debugging: shows tool calls, results and token usage.
    with st.sidebar.expander("Execution events"):

        for event in session.events:
            st.json(event_details(event))

    # Feature - Download: offers the note saved in this chat.
    note = await load_note(get_files(), user, chat)

    if note:
        st.download_button("Download note.txt", note, file_name="note.txt", mime="text/plain")

    # Feature - Human in the loop: an approval or review must be answered first.
    call = pending_request(session.events)

    question = None

    if call and call.name == "review":

        st.warning("A background review is pending.")
        st.json(call.args)

        if st.button("Complete review", key=call.id):
            question = {"status": "completed", "finding": "VPN service is available"}

    elif call:

        st.warning("This action needs your approval.")
        st.json(call.args["originalFunctionCall"]["args"])

        if st.button("Approve", key=f"yes-{call.id}"):
            question = {"confirmed": True}

        if st.button("Deny", key=f"no-{call.id}"):
            question = {"confirmed": False}

    else:

        # Accept a new question.
        text = st.chat_input("Ask your IT assistant...", submit_mode="disable")

        if text and text.strip():
            question = text
            st.chat_message("user").write(text)

    if question:

        # A pending action belongs to the helpdesk agent, not the JSON agent.
        mode = "Desk" if call else mode

        memory = get_memory()

        audit = AuditPlugin()

        runner = create_runner(db, mode=mode, memory=memory, files=get_files(), compact=compact, cache=cache, plugins=[audit])

        try:
            with st.spinner("Thinking..."):
                answer, events = await ask(
                    runner=runner,
                    user=user,
                    chat=chat,
                    question=question,
                    style=style,
                    call=call,
                )

            ui.audit = audit.authors

            st.chat_message("assistant").markdown(answer)

            # Feature - Remember: save this chat so other chats can search it.
            await remember(memory, await get_chat(db, user, chat))

        except Exception as error:
            st.error(f"The assistant could not answer: {error}")
            return False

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
