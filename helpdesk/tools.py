import sqlite3

from contextlib import closing

from google.adk.tools import ToolContext

from .settings import DATABASE_URL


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
