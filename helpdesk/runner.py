from google.adk.runners import Runner

from .app import create_app


def create_runner(db, mode="Desk", memory=None, files=None, compact=False, cache=False, plugins=None):

    # Create application configuration.
    app = create_app(mode=mode, compact=compact, cache=cache, plugins=plugins)

    return Runner(

        # Complete ADK application.
        app=app,

        # Persistent conversation storage.
        session_service=db,

        # Optional cross-conversation memory.
        memory_service=memory,

        # Optional artifact storage.
        artifact_service=files,

        # Automatically create missing sessions.
        auto_create_session=True,
    )
