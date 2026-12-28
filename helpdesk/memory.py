from google.adk.memory import InMemoryMemoryService

from .settings import APP_NAME


def create_memory():

    # Feature - Temporary memory: kept in RAM, so it is cleared when the app stops.
    return InMemoryMemoryService()


async def remember(memory, session):

    # Feature - Save to memory: indexes the selected conversation.
    await memory.add_session_to_memory(session)


async def search_memory(memory, user, question):

    # Feature - Private memory search: returns only this employee's memories for this app.
    result = await memory.search_memory(app_name=APP_NAME, user_id=user, query=question)

    return result.memories
