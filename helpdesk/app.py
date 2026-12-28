from google.adk.apps.app import App

from .settings import APP_NAME

from .agent import build_agent


# Feature - Application setup: one place for the agent and app-wide plugins.
def create_app(mode="Desk", compact=False, cache=False, plugins=None):

    return App(

        # Application namespace.
        name=APP_NAME,

        # Selected root agent.
        root_agent=build_agent(mode, cache),

        # Application-wide lifecycle extensions.
        plugins=plugins or [],
    )
