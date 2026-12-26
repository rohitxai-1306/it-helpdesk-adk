from google.adk.runners import Runner

from .agent import root_agent

from .settings import APP_NAME


def create_runner(db):

    return Runner(

        # Application namespace.
        app_name=APP_NAME,

        # Existing helpdesk agent.
        agent=root_agent,

        # SQLite session storage.
        session_service=db,

        # Create a missing session when needed.
        auto_create_session=True,
    )
