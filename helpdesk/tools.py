import asyncio

import sqlite3

from contextlib import closing

from google.adk.agents import Agent

from google.adk.tools import AgentTool, FunctionTool, ToolContext, google_search

from google.adk.tools.base_toolset import BaseToolset

from .settings import DATABASE_URL, MODEL


# =====================================================
# TICKET LOOKUP
# =====================================================

# sqlite+aiosqlite:///desk.db  ->  desk.db
DATABASE_FILE = DATABASE_URL.split(":///", 1)[1]


# Feature - Verified data: ticket details come from the database, not from the model.
def find_ticket(ticket_id):

    # Read one ticket from the tickets table (see scripts/ticket_data.py).
    with closing(sqlite3.connect(DATABASE_FILE)) as db:
        return db.execute(
            "SELECT employee, issue, priority, status "
            "FROM tickets WHERE ticket_id = ?",
            (ticket_id,),
        ).fetchone()


# Feature - Ticket update: writes the new status to the tickets table.
def set_ticket_status(ticket_id, employee, status):

    with closing(sqlite3.connect(DATABASE_FILE)) as db:

        # "with db" saves the change, or undoes it if something fails.
        with db:
            db.execute("UPDATE tickets SET status = ? WHERE ticket_id = ? AND employee = ?", (status, ticket_id, employee))


def lookup(ticket_id: str, tool_context: ToolContext) -> dict:

    """
    Retrieve an employee-owned IT support ticket
    using its ticket ID.
    """

    # Feature - Forgiving input: " t100 " works the same as "T100".
    key = ticket_id.strip().upper()

    # Retrieve the ticket.
    row = find_ticket(key)

    # Feature - User-level access: employees can see only their own tickets.
    if not row or row[0] != tool_context.user_id:
        return {"error": "Ticket unavailable."}

    # Access current ADK session state.
    state = tool_context.state

    # Feature - Follow-up questions: remembers the ticket for "what is its priority?".
    state["ticket"] = key

    # Feature - Personal updates: a status saved for this employee replaces the original.
    status = state.get("user:" + key, row[3])

    # Return verified information.
    return {
        "id": key,
        "issue": row[1],
        "priority": row[2],
        "status": status,
    }


# =====================================================
# ADVANCED TOOLS
# =====================================================

# =====================================================
# ASYNCHRONOUS TOOL
# =====================================================

# Feature - VPN status: an async tool lets the app keep working while it waits.
async def health() -> dict:

    """Check simulated VPN service availability."""

    # Simulate an external service request.
    await asyncio.sleep(0.2)

    return {
        "service": "VPN",
        "status": "available",
    }


# =====================================================
# TOOLSET
# =====================================================

# Feature - Toolset: keeps related helpdesk tools together.
class DeskTools(BaseToolset):

    async def get_tools(self, readonly_context=None):

        # readonly_context can support tool filtering.
        return [

            # Normal Python function.
            FunctionTool(func=lookup),

            # Asynchronous Python function.
            FunctionTool(func=health),
        ]


# =====================================================
# TOOL ERROR HANDLING
# =====================================================

# Feature - Safe failures: a service outage becomes a polite message, not a crash.
def handle_tool_error(tool, args, tool_context, error):

    # Handle expected external service failures.
    if isinstance(error, (TimeoutError, ConnectionError)):
        return {"error": "Service unavailable. Try again later."}

    # Preserve unexpected programming errors.
    return None


# =====================================================
# SPECIALISTS
# =====================================================

# =====================================================
# AGENT AS A TOOL
# =====================================================

# Feature - VPN specialist: the main agent can ask an expert agent for help.
def vpn_specialist():

    coach = Agent(

        # Specialist agent identifier.
        name="coach",

        # Selected language model.
        model=MODEL,

        # Helps the parent select this specialist.
        description="VPN troubleshooting specialist.",

        # Specialist responsibilities.
        instruction="""

        Provide two safe VPN troubleshooting checks.

        Explain each check clearly.

        Never request employee credentials.

        """,
    )

    # Return the specialist as a callable tool.
    return AgentTool(agent=coach)


# =====================================================
# BUILT-IN GOOGLE SEARCH
# =====================================================

# Feature - Web search: answers from public documentation with source links.
def search_agent():

    return Agent(

        name="search",

        model=MODEL,

        description="Searches public documentation.",

        instruction="""

        Search authoritative public documentation.

        Explain the answer in simple English.

        Provide source links.

        """,

        # Built-in Gemini search tool.
        tools=[google_search],
    )
