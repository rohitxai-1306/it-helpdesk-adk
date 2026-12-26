import asyncio

import re

from datetime import datetime

import streamlit as st

from helpdesk.database import create_chat, create_database, get_chat, list_chats

from helpdesk.runner import create_runner

from helpdesk.messages import create_message

from helpdesk.events import get_text, event_details


# Temporary demonstration employee.
USER_ID = "Rohit"


def next_chat_id(chats):

    # One higher than the largest chat-N saved so far.
    numbers = [
        int(saved.id.removeprefix("chat-"))
        for saved in chats
        if re.fullmatch(r"chat-\d+", saved.id)
    ]

    return f"chat-{max(numbers, default=0) + 1}"


async def load_data(chat_id):

    # A new connection each time, because every asyncio.run uses a new event loop.
    db = create_database()

    try:
        chats = await list_chats(db, USER_ID)
        # Without a chosen chat, start the next numbered one.
        chat_id = chat_id or next_chat_id(chats)
        chat = await get_chat(db, USER_ID, chat_id)
        return chats, chat_id, chat

    finally:
        await db.close()


async def ask(question):

    message = create_message(question)
    db = create_database()
    runner = create_runner(db)
    answer = ""
    ui.events = []

    try:
        # Save a new chat only when its first question is sent.
        if not await get_chat(db, USER_ID, ui.chat_id):
            await create_chat(db, USER_ID, ui.chat_id)

        async for event in runner.run_async(

            # Temporary demonstration employee.
            user_id=USER_ID,

            # Reuse the current chat ID.
            session_id=ui.chat_id,

            # Convert text into a user message.
            new_message=message,
        ):

            ui.events.append(event_details(event))

            if event.error_code:
                raise RuntimeError(event.error_message or event.error_code)

            if event.is_final_response() and get_text(event):
                answer = get_text(event)

        return answer

    finally:
        await runner.close()
        await db.close()


def open_chat(chat_id):

    ui.chat_id = chat_id
    ui.events = []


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
    open_chat(None)


chats, ui.chat_id, chat = asyncio.run(load_data(ui.chat_id))


# Create an independent conversation.
st.sidebar.button("New chat", on_click=open_chat, args=(next_chat_id(chats),))


st.sidebar.write("Chat ID", ui.chat_id)


# Saved conversations, most recently used first.
st.sidebar.subheader("Saved chats")

for saved in sorted(chats, key=lambda s: s.last_update_time, reverse=True):
    # Show the chat number with the date and time it was last used.
    updated = datetime.fromtimestamp(saved.last_update_time)
    label = f"{saved.id} · {updated:%d %b %Y, %H:%M}"

    st.sidebar.button(
        f"**{label}**" if saved.id == ui.chat_id else label,
        key=f"chat_{saved.id}",
        type="tertiary",
        on_click=open_chat,
        args=(saved.id,),
    )


# Display previous messages from the database.
for event in chat.events if chat else []:

    text = get_text(event)

    if text:
        role = "user" if event.author == "user" else "assistant"
        st.chat_message(role).markdown(text)


# Accept a new employee question.
question = st.chat_input("Ask an IT question...", submit_mode="disable")


if question and question.strip():

    st.chat_message("user").markdown(question)

    try:
        with st.spinner("Thinking..."):
            asyncio.run(ask(question))

    except Exception as error:
        st.error(f"The assistant could not answer: {error}")

    else:
        # Redraw from the database so the sidebar is up to date.
        st.rerun()


# Display execution information.
st.sidebar.subheader("Last execution")

st.sidebar.json(ui.events)
