from google.adk.agents import Agent

from .settings import MODEL, MODEL_CONFIG

from .prompts import (
    SYSTEM_PROMPT,
    DYNAMIC_PROMPT,
    TOOL_RULES,
)

from .tools import lookup


root_agent = Agent(

    # Agent identity.
    name="it_helpdesk",

    # Configured Gemini model.
    model=MODEL,

    # Agent capability.
    description="Enterprise IT support assistant.",

    # Stable business rules and available operations.
    static_instruction=SYSTEM_PROMPT + TOOL_RULES,

    # Dynamic session-specific instructions.
    instruction=DYNAMIC_PROMPT,

    # Include previous conversation context.
    include_contents="default",

    # Model configuration.
    generate_content_config=MODEL_CONFIG,

    # Feature - Ticket lookup: the agent can call these Python functions.
    tools=[lookup],

    # Feature - Last answer: the reply is saved in session state.
    output_key="answer",
)
