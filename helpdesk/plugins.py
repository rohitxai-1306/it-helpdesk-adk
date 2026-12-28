from google.adk.plugins.base_plugin import BasePlugin


# Feature - Audit plugin: watches every event in the app.
class AuditPlugin(BasePlugin):

    def __init__(self):

        # Unique plugin identifier.
        super().__init__(name="audit")

        # Record current execution authors.
        self.authors = []

    async def on_event_callback(self, *, invocation_context, event):

        # Record the event source without logging message contents.
        self.authors.append(event.author)

        # Preserve the original event.
        return None
