from google.adk.agents import Agent

from google.adk.tools import load_memory

from .settings import MODEL, MODEL_CONFIG

from .caching import training_manual

from .artifacts import save_note

from .structured import structured_agent

from .callbacks import count_visits

from .approvals import approval_tools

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

    # Independent structured output agent.
    if mode == "JSON":
        return structured_agent()

    # Add optional stable reference content.
    manual = training_manual() if cache else ""

    return Agent(

        # Agent identity.
        name="it_helpdesk",

        # Configured Gemini model.
        model=MODEL,

        # Business capability.
        description="Enterprise IT helpdesk assistant.",

        # Stable prompt and tool instructions.
        static_instruction=SYSTEM_PROMPT + TOOL_RULES + "\n" + manual,

        # Session-specific instructions.
        instruction=DYNAMIC_PROMPT,

        # Conversation history.
        include_contents="default",

        # Generation settings.
        generate_content_config=MODEL_CONFIG,

        # Feature - Multiple tools: ticket lookup, VPN status, a VPN specialist, memory search, notes and approvals.
        tools=[
            DeskTools(),
            vpn_specialist(),
            load_memory,
            save_note,

            # Approval and long-running operations.
            *approval_tools(),
        ],

        # Feature - Callback: runs each time before the agent starts.
        before_agent_callback=count_visits,

        # Handle external tool failures.
        on_tool_error_callback=handle_tool_error,

        # Feature - Last answer: the reply is saved in session state.
        output_key="answer",
    )


# Main entry point for ADK Web.
root_agent = build_agent()
