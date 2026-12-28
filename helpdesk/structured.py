from pydantic import BaseModel, Field

from google.adk.agents import Agent

from .settings import MODEL


class Ticket(BaseModel):

    # Expected ticket identifier.
    ticket_id: str = Field(description="Ticket identifier such as T100")

    # Expected issue description.
    issue: str = Field(description="Employee's technical issue")


def structured_agent():

    return Agent(

        name="extract",

        model=MODEL,

        # Independent classification request.
        include_contents="none",

        instruction="""

        Extract the supplied ticket ID and issue.

        Use only the supplied information.

        """,

        # Feature - Structured output: the reply must match the Ticket fields.
        output_schema=Ticket,

        # Save the parsed response into state.
        output_key="record",
    )
