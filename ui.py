import asyncio

import json

import re

import time

from datetime import datetime

import streamlit as st

from helpdesk.settings import APP_NAME

from helpdesk.runner import create_runner

from helpdesk.database import create_database, create_chat, get_chat, list_chats

from helpdesk.conversation import ask

from helpdesk.events import get_text, event_details

from helpdesk.memory import create_memory, remember

from helpdesk.artifacts import create_files, load_note

from helpdesk.plugins import AuditPlugin

from helpdesk.human_loop import pending_request


st.set_page_config(page_title="Enterprise IT Helpdesk", page_icon=":material/support_agent:", layout="centered")

ui = st.session_state

ASSISTANT = ":material/support_agent:"

USER = ":material/person:"


# Friendly names for the tool steps shown under each answer.
STEP_LABELS = {
    "lookup": "Looked up the ticket",
    "health": "Checked the VPN service",
    "coach": "Asked the VPN specialist",
    "load_memory": "Searched earlier chats",
    "save_note": "Saved note.txt",
    "close_ticket": "Requested to close the ticket",
    "review": "Started a background review",
    "adk_request_confirmation": "Asked for your approval",
}

# What each agent mode does, shown in an empty chat.
MODE_HELP = {
    "Desk": "Ask about IT issues, check your tickets or the VPN service.",
    "Search": "Get answers from public documentation with Google Search.",
    "JSON": "Send a ticket ID and an issue to get them back as JSON.",
}


def suggestions(mode, user):

    # Feature - Suggestions: one click starts a chat, using this employee's own tickets.
    first, second = ("T100", "T101") if user == "Rohit" else ("T200", "T201")

    if mode == "Search":
        return {
            ":material/travel_explore: VPN error 809": "What does VPN error 809 mean?",
            ":material/dns: Flush the DNS cache": "How do I flush the DNS cache on Windows 11?",
        }

    if mode == "JSON":
        return {":material/data_object: Extract a ticket": f"Ticket {first}. My VPN connection is failing."}

    return {
        ":material/confirmation_number: Check a ticket": f"Check ticket {first}.",
        ":material/vpn_lock: VPN status": "Is the VPN service up?",
        ":material/description: Save a VPN note": "Create a VPN troubleshooting report and save it as a downloadable note.",
        ":material/task_alt: Close a ticket": f"Close ticket {second}.",
        ":material/manage_search: Review a ticket": f"Start a background review of ticket {first}.",
    }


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


# =====================================================
# TOOL STEPS
# =====================================================

def add_steps(steps, event):

    # Feature - Tool steps: each tool call becomes a step, and its result is attached to it.
    for call in event.get_function_calls():
        steps.append({"id": call.id, "name": call.name, "label": STEP_LABELS.get(call.name, call.name), "input": call.args, "result": None, "state": "complete"})

    for result in event.get_function_responses():

        response = result.response or {}

        # The first close_ticket answer only asks for approval, so it is not a real result.
        if "requires confirmation" in str(response.get("error", "")):
            continue

        step = next((step for step in steps if step["id"] == result.id), None)

        if step is None:
            continue

        step["result"] = response
        step["state"] = "error" if "error" in response else "complete"

        # The employee's reply to an approval or review.
        if step["name"] == "adk_request_confirmation":
            step["label"] = "You approved the request" if response.get("confirmed") else "You denied the request"

        if step["name"] == "close_ticket" and response.get("status") == "Closed":
            step["label"] = "Closed the ticket"

        if step["name"] == "review" and response.get("status") == "completed":
            step["label"] = "Background review completed"


def draw_steps(steps):

    count = len(steps)

    with st.status(f"Used {count} tool{'s' if count != 1 else ''}", type="compact", state="complete"):
        for step in steps:
            with st.status(step["label"], type="step", state=step["state"]):
                st.json({"input": step["input"], "result": step["result"]}, expanded=1)


def draw_answer(text):

    # Feature - JSON answers: structured output is shown as data, not plain text.
    try:
        data = json.loads(text)
    except ValueError:
        data = None

    if isinstance(data, dict):
        st.json(data)
    else:
        st.markdown(text)


# =====================================================
# EXECUTION INSPECTOR
# =====================================================

@st.dialog("Execution inspector", width="large", position="right", icon=":material/query_stats:")
def show_inspector():

    user, mode, chat, session = ui.inspect

    # Feature - Token usage: totals reported by Gemini for this chat.
    usages = [event.usage_metadata for event in session.events if event.usage_metadata]

    with st.grid(3):
        st.metric("Input tokens", f"{sum(usage.prompt_token_count or 0 for usage in usages):,}", border=True)
        st.metric("Output tokens", f"{sum(usage.candidates_token_count or 0 for usage in usages):,}", border=True)
        st.metric("Cached tokens", f"{sum(usage.cached_content_token_count or 0 for usage in usages):,}", border=True)

    with st.expander("Session information", icon=":material/info:"):
        st.json({"Application": APP_NAME, "Employee": user, "Session": chat, "Mode": mode, "Events": len(session.events)})

    # Feature - Transparency: shows what the agent has stored for this chat.
    with st.expander("Session state", icon=":material/data_object:", expanded=True):
        st.json(dict(session.state))

    # Feature - Plugin activity: authors of the events in the last answer.
    with st.expander("Plugin activity", icon=":material/extension:"):
        st.caption("Event authors from the last answer in this browser tab.")
        st.write(ui.get("audit", []))

    # Feature - Debugging: shows tool calls, results and token usage, newest first.
    st.subheader("Execution events")

    for event in reversed(session.events):
        with st.expander(f"{event.author} · {event.id[:8]}"):
            st.json(event_details(event))


def open_inspector():
    show_inspector()


# =====================================================
# SIDEBAR
# =====================================================

def open_chat(key, chat):
    ui[key] = chat


def pick_suggestion(key, options):

    # Move the chosen suggestion into the question, and clear the pills so it is sent only once.
    ui.picked = options[ui[key]]
    ui[key] = None


async def sidebar(db):

    with st.sidebar:

        # Feature - Multiple users: pick which employee is using the app.
        user = st.segmented_control("Employee", ["Rohit", "Maya"], default="Rohit", required=True, key="employee")

        # Retrieve all conversations for this employee.
        sessions = await list_chats(db, user)

        updated = {session.id: session.last_update_time for session in sessions}

        if not updated:
            await create_chat(db, user, "chat-1")
            updated["chat-1"] = time.time()

        key = f"chat_{user}"

        if ui.get(key) not in updated:
            ui[key] = max(updated, key=chat_number)

        session = await get_chat(db, user, ui[key])

        # Feature - New chat: starts chat-1, chat-2, and so on. An empty chat is reused instead.
        if st.button("New chat", icon=":material/edit_square:", type="primary", width="stretch", key="new_chat") and session.events:

            chat = f"chat-{max(map(chat_number, updated), default=0) + 1}"

            await create_chat(db, user, chat)

            updated[chat] = time.time()
            ui[key] = chat
            session = await get_chat(db, user, chat)

        # Feature - Saved conversations: reopen an earlier chat by number, date and time.
        st.caption("Recent chats")

        with st.container(gap=None, height=260):
            for chat_id in sorted(updated, key=chat_number, reverse=True):
                label = f"{chat_id} · {datetime.fromtimestamp(updated[chat_id]):%d %b, %H:%M}"
                st.button(f"**{label}**" if chat_id == ui[key] else label, type="tertiary", wrap=False, key=f"open_{user}_{chat_id}", on_click=open_chat, args=(key, chat_id))

        # Feature - Agent mode: helpdesk, Google Search or ticket JSON.
        mode = st.segmented_control("Agent mode", ["Desk", "Search", "JSON"], default="Desk", required=True, key="mode")

        # Feature - Response style: choose short or detailed answers.
        style = st.segmented_control("Response style", ["Concise", "Detailed"], default="Concise", required=True, key="style")

        with st.expander("Advanced", icon=":material/tune:"):

            # Feature - Streaming: show the answer while it is being written.
            stream = st.toggle("Streaming", value=True, key="streaming")

            # Feature - Context options: switch compaction and caching on to compare them.
            compact = st.toggle("Context compaction", key="compaction", disabled=mode != "Desk", help="Summarize older messages every 3 questions.") and mode == "Desk"

            cache = st.toggle("Context caching", key="caching", disabled=mode != "Desk", help="Add a large demo manual that Gemini can cache.") and mode == "Desk"

            # Feature - Remember now: index this chat without sending a message.
            if st.button("Remember this chat", icon=":material/bookmark_add:", width="stretch", key="remember"):
                await remember(get_memory(), session)
                st.toast("Chat saved to memory.", icon=":material/check:")

    return user, ui[key], session, mode, style, stream, compact, cache


# =====================================================
# CONVERSATION
# =====================================================

def draw_history(events):

    steps = []

    for event in events:

        # Feature - Summary marker: shows where older messages were summarized.
        compaction = event.actions.compaction

        if compaction:
            with st.expander("Conversation summarized", icon=":material/compress:"):
                st.markdown("".join(part.text or "" for part in compaction.compacted_content.parts))
            continue

        add_steps(steps, event)

        text = get_text(event)

        if not text or event.partial:
            continue

        if event.author == "user":
            st.chat_message("user", avatar=USER).markdown(text)
            continue

        with st.chat_message("assistant", avatar=ASSISTANT):
            if steps:
                draw_steps(steps)
            draw_answer(text)

        steps = []

    # Tools that ran without an answer yet, such as a pending approval.
    if steps:
        with st.chat_message("assistant", avatar=ASSISTANT):
            draw_steps(steps)


def draw_welcome(user, chat, mode):

    with st.container(horizontal_alignment="center"):
        st.subheader(f"Hi {user}, how can I help?")
        st.caption(MODE_HELP[mode])

    options = suggestions(mode, user)

    key = f"suggest_{user}_{chat}_{mode}"

    st.pills("Suggestions", list(options), label_visibility="collapsed", key=key, on_change=pick_suggestion, args=(key, options))


def draw_pending(call):

    # Feature - Human in the loop: an approval or review must be answered first.
    if call.name == "review":

        with st.card("Background review running", icon=":material/hourglass_top:", border=True):
            st.markdown(f"Ticket **{call.args.get('ticket_id', '')}** is being reviewed. Mark it complete when the job has finished.")

            if st.button("Mark review complete", icon=":material/done_all:", type="primary", key=call.id):
                return {"status": "completed", "finding": "VPN service is available"}

        return None

    request = call.args["originalFunctionCall"]

    with st.card("Approval needed", icon=":material/gpp_maybe:", border=True):
        st.markdown(f"The assistant wants to close ticket **{request['args'].get('ticket_id', '')}**. This changes its status to Closed.")

        with st.container(horizontal=True):

            if st.button("Approve", icon=":material/check:", type="primary", key=f"yes-{call.id}"):
                return {"confirmed": True}

            if st.button("Deny", icon=":material/close:", key=f"no-{call.id}"):
                return {"confirmed": False}

    return None


async def page(db):

    user, chat, session, mode, style, stream, compact, cache = await sidebar(db)

    # Remember what the inspector should show.
    ui.inspect = (user, mode, chat, session)

    with st.container(horizontal=True, vertical_alignment="center"):
        st.title("IT helpdesk", icon=":material/support_agent:")
        st.button("Inspector", icon=":material/query_stats:", on_click=open_inspector, key="inspector")

    st.markdown(f":blue-badge[:material/person: {user}] :gray-badge[:material/chat: {chat}] :violet-badge[{mode} mode]")

    # Display historical messages, or a welcome screen in an empty chat.
    if any(get_text(event) for event in session.events if event.author == "user"):
        draw_history(session.events)
    else:
        draw_welcome(user, chat, mode)

    # Feature - Download: offers the note saved in this chat.
    note = await load_note(get_files(), user, chat)

    if note:
        with st.container(border=True, horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
            st.markdown(":material/description: **note.txt** is ready")
            st.download_button("Download", note, file_name="note.txt", mime="text/plain", icon=":material/download:", key=f"note-{chat}")

    call = pending_request(session.events)

    question = draw_pending(call) if call else None

    # Accept a new question. It is turned off while an approval or review is waiting.
    placeholder = "Answer the request above to continue" if call else "Ask your IT assistant..."

    text = st.chat_input(placeholder, submit_mode="disable", disabled=bool(call), key="question")

    text = text or ui.pop("picked", None)

    if text and text.strip() and not call:
        question = text
        st.chat_message("user", avatar=USER).markdown(text)

    if not question:
        return False

    # A pending action belongs to the helpdesk agent, not the JSON agent.
    mode = "Desk" if call else mode

    memory = get_memory()

    audit = AuditPlugin()

    runner = create_runner(db, mode=mode, memory=memory, files=get_files(), compact=compact, cache=cache, plugins=[audit])

    with st.chat_message("assistant", avatar=ASSISTANT):

        # Feature - Live steps: each tool appears while the agent is working.
        thinking = st.status(":shimmer[Thinking]", type="compact")

        # Streaming response placeholder.
        box = st.empty()

        live = []

        def show_step(event):
            before = len(live)
            add_steps(live, event)
            for step in live[before:]:
                thinking.status(step["label"], type="step", state="complete")

        start = time.monotonic()

        try:
            await ask(runner=runner, user=user, chat=chat, question=question, style=style, stream=stream, call=call, box=box, on_event=show_step)

        except Exception as error:
            thinking.update(label="Stopped", state="error")
            st.error(str(error), title="The assistant could not answer")
            return False

        finally:
            await runner.close()

        thinking.update(label=f"Finished in {time.monotonic() - start:.0f} seconds", state="complete")

    ui.audit = audit.authors

    # Feature - Remember: save this chat so other chats can search it.
    await remember(memory, await get_chat(db, user, chat))

    # Reload updated conversation history.
    return True


async def main():

    async with create_database() as db:
        return await page(db)


if asyncio.run(main()):
    st.rerun()
