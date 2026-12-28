from google.adk.agents import Agent

from google.adk.tools import load_memory

from .settings import MODEL, MODEL_CONFIG

from .prompts import (
    SYSTEM_PROMPT,
    DYNAMIC_PROMPT,
    TOOL_RULES,
)

from .tools import (
    DeskTools,
    handle_tool_error,
    vpn_specialist,
    search_agent,
)


def build_agent(mode="Desk", cache=False):

    # Independent Google Search agent.
    if mode == "Search":
        return search_agent()

    return Agent(

        # Agent identity.
        name="it_helpdesk",

        # Configured Gemini model.
        model=MODEL,

        # Business capability.
        description="Enterprise IT helpdesk assistant.",

        # Stable prompt and tool instructions.
        static_instruction=SYSTEM_PROMPT + TOOL_RULES,

        # Session-specific instructions.
        instruction=DYNAMIC_PROMPT,

        # Conversation history.
        include_contents="default",

        # Generation settings.
        generate_content_config=MODEL_CONFIG,

        # Feature - Multiple tools: ticket lookup, VPN status, a VPN specialist and memory search.
        tools=[
            DeskTools(),
            vpn_specialist(),
            load_memory,
        ],

        # Handle external tool failures.
        on_tool_error_callback=handle_tool_error,

        # Feature - Last answer: the reply is saved in session state.
        output_key="answer",
    )


# Main entry point for ADK Web.
root_agent = build_agent()
