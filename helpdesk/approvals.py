from uuid import uuid4

from google.adk.tools import ToolContext, FunctionTool, LongRunningFunctionTool

from .tools import lookup, set_ticket_status


def close_ticket(ticket_id: str, tool_context: ToolContext) -> dict:

    """Close an employee-owned training ticket."""

    # Revalidate the ticket and employee.
    row = lookup(ticket_id, tool_context)

    if "error" not in row:

        # Update the ticket record that support staff and other systems read.
        set_ticket_status(row["id"], tool_context.user_id, "Closed")

        # Save the approved change across this employee's conversations.
        tool_context.state["user:" + row["id"]] = "Closed"
        row["status"] = "Closed"

    return row


def review(ticket_id: str, tool_context: ToolContext) -> dict:

    """Start a simulated background ticket review."""

    row = lookup(ticket_id, tool_context)

    if "error" in row:
        return row

    # Simulate an external background job.
    return {"job": uuid4().hex, "ticket": row["id"], "status": "pending"}


def approval_tools():

    return [

        # Feature - Human approval: the ticket is closed only after the employee approves.
        FunctionTool(func=close_ticket, require_confirmation=True),

        # Feature - Long-running job: the result arrives later.
        LongRunningFunctionTool(func=review),
    ]
