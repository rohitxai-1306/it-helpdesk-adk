from google.adk.sessions import DatabaseSessionService

from .settings import APP_NAME, DATABASE_URL


def create_database():

    # Persistent ADK session storage.
    return DatabaseSessionService(db_url=DATABASE_URL)


async def create_chat(db, user, chat):

    return await db.create_session(

        # Application namespace.
        app_name=APP_NAME,

        # Employee owning this chat.
        user_id=user,

        # Unique conversation identifier.
        session_id=chat,

        # Initial conversation state.
        state={
            "employee_name": user,
            "department": "IT",
        },
    )


async def get_chat(db, user, chat):

    return await db.get_session(
        app_name=APP_NAME,
        user_id=user,
        session_id=chat,
    )


async def list_chats(db, user):

    result = await db.list_sessions(
        app_name=APP_NAME,
        user_id=user,
    )

    return result.sessions
