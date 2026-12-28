from google.adk.artifacts import InMemoryArtifactService

from google.adk.tools import ToolContext

from google.genai import types

from .settings import APP_NAME


def create_files():

    # Feature - Temporary files: versioned storage in RAM, cleared when the app stops.
    return InMemoryArtifactService()


async def save_note(text: str, tool_context: ToolContext) -> dict:

    """Save a troubleshooting note for download."""

    # Convert generated text into file content.
    part = types.Part.from_bytes(data=text.encode("utf-8"), mime_type="text/plain")

    # Feature - Downloadable note: saved as an artifact of the current chat.
    version = await tool_context.save_artifact(filename="note.txt", artifact=part)

    return {"filename": "note.txt", "version": version}


async def load_note(files, user, chat):

    # Latest note of this employee's chat, or None.
    part = await files.load_artifact(app_name=APP_NAME, user_id=user, session_id=chat, filename="note.txt")

    return part.inline_data.data if part else None
